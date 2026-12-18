# SPDX-License-Identifier: MIT
"""first-graph client interface + in-memory dual-graph reference.

MIT License — see LICENSE.
"""
from __future__ import annotations
from typing import Protocol, Dict, Tuple, runtime_checkable, Optional
import numpy as np

from .config import BridgeConfig


@runtime_checkable
class FirstGraphClient(Protocol):
    def embedding(self, namespace: str, graph: str = "analytical") -> np.ndarray: ...
    def write(self, namespace: str, graph: str, embedding: np.ndarray) -> None: ...


class InMemoryFirstGraph:
    """In-memory dual-graph store (analytical + affective).

    The junior's analytical embedding starts correlated with the senior's so
    that the transference gate begins in an open state, matching the
    intended "junior learns from senior" narrative.
    """

    def __init__(self, config: BridgeConfig, dim: Optional[int] = None, seed: int = 0):
        self.config = config
        self.dim = dim if dim is not None else config.embedding_dim
        rng = np.random.default_rng(seed)

        senior_ns = config.senior.namespace
        junior_ns = config.junior.namespace

        senior_analytical = rng.standard_normal(self.dim)
        senior_affective = rng.standard_normal(self.dim)

        junior_analytical = 0.95 * senior_analytical + 0.1 * rng.standard_normal(self.dim)
        junior_affective = 0.95 * senior_affective + 0.1 * rng.standard_normal(self.dim)

        self.store: Dict[Tuple[str, str], np.ndarray] = {
            (senior_ns, "analytical"): senior_analytical,
            (senior_ns, "affective"): senior_affective,
            (junior_ns, "analytical"): junior_analytical,
            (junior_ns, "affective"): junior_affective,
        }

    def embedding(self, namespace: str, graph: str = "analytical") -> np.ndarray:
        return self.store[(namespace, graph)].copy()

    def write(self, namespace: str, graph: str, embedding: np.ndarray) -> None:
        old = self.store[(namespace, graph)]
        self.store[(namespace, graph)] = 0.9 * old + 0.1 * np.asarray(embedding)
