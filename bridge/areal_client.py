# SPDX-License-Identifier: MIT
"""AReaL service client interface + in-memory reference.

MIT License — see LICENSE.
"""
from __future__ import annotations

from typing import Protocol, Dict, Any, TypedDict, runtime_checkable, TYPE_CHECKING, Optional
import numpy as np

if TYPE_CHECKING:
    from .config import BridgeConfig


@runtime_checkable
class ArealClient(Protocol):
    """Interface to AReaL's decomposed services."""
    def infer(self, namespace: str, states: np.ndarray, train: bool = False) -> np.ndarray: ...
    def train_step(self, namespace: str, month: int) -> Dict[str, Any]: ...
    def push_weights(self, namespace: str) -> bool: ...
    def staleness(self, namespace: str) -> float: ...


class TrainStepResult(TypedDict):
    """Contract of `train_step`'s return value. Superset-compatible."""
    states: np.ndarray
    logits: np.ndarray
    loss: float
    month: int
    namespace: str
    version: int


class InMemoryArealClient:
    """Deterministic in-memory reference implementation.

    Semantics:
      * `infer` computes `states @ W[namespace]` and, when `train=True`,
        also returns nothing extra (documented no-op in the reference).
      * `train_step` increments `version[namespace]`, drifts W by
        `drift_scale * N(0, 1)`, and returns diagnostics.
      * `staleness` = `version[ns] - pushed_at[ns]` — i.e. how many
        training steps have been observed since the last `push_weights`.
      * `push_weights` marks the current version as served (does NOT
        mutate W; use `transfer(src, dst)` for weight replication).
    """

    def __init__(
        self,
        config: "BridgeConfig",
        seed: int = 0,
        state_dim: Optional[int] = None,
        action_dim: Optional[int] = None,
        drift_scale: float = 0.001,
    ):
        self.config = config
        self._validate_config()
        self.rng = np.random.default_rng(seed)
        self.state_dim = state_dim if state_dim is not None else config.state_dim
        self.action_dim = action_dim if action_dim is not None else config.action_dim
        self.drift_scale = drift_scale

        senior_ns = config.senior.namespace
        junior_ns = config.junior.namespace
        if senior_ns == junior_ns:
            raise ValueError(
                f"senior and junior namespaces must differ, both={senior_ns!r}"
            )

        base = self.rng.standard_normal((self.state_dim, self.action_dim))
        self.weights: Dict[str, np.ndarray] = {
            senior_ns: base.copy(),
            junior_ns: base + 0.05 * self.rng.standard_normal(
                (self.state_dim, self.action_dim)
            ),
        }
        self._versions: Dict[str, int] = {senior_ns: 0, junior_ns: 0}
        self._pushed_at: Dict[str, int] = {senior_ns: 0, junior_ns: 0}
        self._month: Dict[str, int] = {senior_ns: -1, junior_ns: -1}
        self._fail_next_push = False

    # ---- internal helpers -------------------------------------------------

    def _validate_config(self) -> None:
        cfg = self.config
        for attr in ("state_dim", "action_dim", "batch_size", "senior", "junior"):
            if not hasattr(cfg, attr):
                raise AttributeError(f"BridgeConfig missing required attr {attr!r}")
        if cfg.senior.namespace == cfg.junior.namespace:
            raise ValueError(
                f"senior and junior namespaces must differ, both={cfg.senior.namespace!r}"
            )

    def _ns(self, namespace: str) -> None:
        if namespace not in self.weights:
            raise KeyError(
                f"unknown namespace {namespace!r}; known: {sorted(self.weights)}"
            )

    # ---- ArealClient protocol --------------------------------------------

    def infer(
        self, namespace: str, states: np.ndarray, train: bool = False
    ) -> np.ndarray:
        self._ns(namespace)
        x = np.asarray(states)
        if x.ndim != 2 or x.shape[1] != self.state_dim:
            raise ValueError(
                f"states must be (B, {self.state_dim}), got shape {x.shape}"
            )
        # NOTE: `train` is accepted for protocol compatibility and ignored
        # by the reference. Real clients may keep activations / log-probs.
        return x @ self.weights[namespace]

    def train_step(self, namespace: str, month: int) -> TrainStepResult:
        self._ns(namespace)
        if not isinstance(month, int) or isinstance(month, bool) or month < 0:
            raise ValueError(f"month must be a non-negative int, got {month!r}")
        self._month[namespace] = month

        states = self.rng.standard_normal(
            (self.config.batch_size, self.state_dim)
        )
        logits = states @ self.weights[namespace]
        loss = float(np.mean(logits ** 2) * 0.01)

        self.weights[namespace] = (
            self.weights[namespace]
            + self.drift_scale * self.rng.standard_normal(self.weights[namespace].shape)
        )
        self._versions[namespace] += 1

        return TrainStepResult(
            states=states,
            logits=logits,
            loss=loss,
            month=month,
            namespace=namespace,
            version=self._versions[namespace],
        )

    def push_weights(self, namespace: str) -> bool:
        self._ns(namespace)
        if self._fail_next_push:
            self._fail_next_push = False
            return False
        self._pushed_at[namespace] = self._versions[namespace]
        return True

    def staleness(self, namespace: str) -> float:
        self._ns(namespace)
        return float(self._versions[namespace] - self._pushed_at[namespace])

    # ---- helpers (not part of protocol; safe to use in tests) ------------

    def transfer(self, src: str, dst: str) -> None:
        """Replicate weights from `src` to `dst` (used to model transfer)."""
        self._ns(src)
        self._ns(dst)
        self.weights[dst] = self.weights[src].copy()

    def weight_diff(self, a: str, b: str) -> float:
        """Frobenius norm of `W[a] - W[b]`."""
        self._ns(a)
        self._ns(b)
        return float(np.linalg.norm(self.weights[a] - self.weights[b]))

    def version(self, namespace: str) -> int:
        self._ns(namespace)
        return self._versions[namespace]

    def snapshot(self, namespace: str) -> np.ndarray:
        """Copy of current weights — safe to hold across mutations."""
        self._ns(namespace)
        return self.weights[namespace].copy()

    def fail_next_push(self) -> None:
        """Test hook: next `push_weights` returns False."""
        self._fail_next_push = True

    def __repr__(self) -> str:
        return (
            f"InMemoryArealClient(namespaces={sorted(self.weights)}, "
            f"state_dim={self.state_dim}, action_dim={self.action_dim})"
        )
