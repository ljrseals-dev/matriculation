# SPDX-License-Identifier: MIT
"""Transference channels — hearing, feeding, gating.

MIT License — see LICENSE.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Tuple, Optional
import numpy as np

from .config import TransferenceConfig


@dataclass
class TransferenceResult:
    gate_open: bool
    similarity: float
    divergence: float
    applied: bool
    loss: float


def _softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    x = x - np.max(x, axis=axis, keepdims=True)
    e = np.exp(x)
    return e / np.sum(e, axis=axis, keepdims=True)


def _as_matrix(x: np.ndarray) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    return a[None, :] if a.ndim == 1 else a


class TransferenceGate:
    """Gates cross-cohort transfer on graph similarity + policy divergence."""

    def __init__(self, config: TransferenceConfig):
        self.config = config

    def score(self,
              senior_graph_emb: np.ndarray,
              junior_graph_emb: np.ndarray,
              senior_logits: np.ndarray,
              junior_logits: np.ndarray) -> Tuple[float, float, bool]:
        s = _as_matrix(senior_graph_emb).mean(axis=0)
        j = _as_matrix(junior_graph_emb).mean(axis=0)
        denom = float(np.linalg.norm(s) * np.linalg.norm(j)) + 1e-12
        similarity = float(np.dot(s, j) / denom)

        ps = _softmax(np.asarray(senior_logits, dtype=float), axis=-1)
        pj = _softmax(np.asarray(junior_logits, dtype=float), axis=-1)
        if ps.shape != pj.shape:
            min_b = min(ps.shape[0], pj.shape[0])
            ps, pj = ps[:min_b], pj[:min_b]
        divergence = float(np.mean(np.abs(ps - pj)))

        if not getattr(self.config, "enable_gate", True):
            gate_open = True
        else:
            gate_open = (similarity >= self.config.similarity_threshold
                         and divergence <= self.config.max_divergence)
        return similarity, divergence, gate_open


class HearingChannel:
    """Read-only observation of the senior cohort by the junior cohort."""

    def __init__(self, areal_client, firstgraph_client):
        self.areal = areal_client
        self.graph = firstgraph_client

    def observe(self, senior_namespace: str, states: np.ndarray) -> Dict[str, Any]:
        senior_logits = self.areal.infer(senior_namespace, states, train=False)
        senior_emb = self.graph.embedding(senior_namespace)
        return {"logits": senior_logits, "graph_emb": senior_emb}


class FeedingChannel:
    """Gated distillation + persistent write-back.

    Owns the side effects that used to live in ``pipeline.run_bridge``:
    on an open gate, distillation is applied, the senior graph embedding is
    written into the junior's analytical graph, and the junior's weights are
    pushed to AReaL's weight-update service.
    """

    def __init__(self,
                 gate: TransferenceGate,
                 config: TransferenceConfig,
                 areal_client=None,
                 firstgraph_client=None):
        self.gate = gate
        self.config = config
        self.areal = areal_client
        self.graph = firstgraph_client

    def apply(self,
              senior_batch: Dict[str, Any],
              junior_batch: Dict[str, Any],
              junior_graph_emb: np.ndarray,
              junior_namespace: str = "junior") -> TransferenceResult:
        sim, div, open_ = self.gate.score(
            senior_batch["graph_emb"], junior_graph_emb,
            senior_batch["logits"], junior_batch["logits"],
        )
        base_loss = float(junior_batch["loss"])

        if not open_:
            return TransferenceResult(False, sim, div, False, base_loss)

        ps = _softmax(np.asarray(senior_batch["logits"], dtype=float), axis=-1)
        pj = _softmax(np.asarray(junior_batch["logits"], dtype=float), axis=-1)
        if ps.shape != pj.shape:
            min_b = min(ps.shape[0], pj.shape[0])
            ps, pj = ps[:min_b], pj[:min_b]
        kd = float(np.mean(pj * (np.log(pj + 1e-12) - np.log(ps + 1e-12))))
        total = base_loss + self.config.distillation_alpha * kd

        # Persistent write-back to the junior's analytical graph.
        if getattr(self.config, "enable_writeback", True) and self.graph is not None:
            self.graph.write(junior_namespace, "analytical",
                             np.asarray(senior_batch["graph_emb"], dtype=float))
        # Push updated junior weights to AReaL's weight-update service.
        if getattr(self.config, "enable_writeback", True) and self.areal is not None:
            self.areal.push_weights(junior_namespace)

        return TransferenceResult(True, sim, div, True, total)
