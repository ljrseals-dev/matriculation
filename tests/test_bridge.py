# SPDX-License-Identifier: MIT
"""Tests.

MIT License — see LICENSE.
"""
import numpy as np
import pytest

from bridge import (
    BridgeConfig, TransferenceConfig,
    CohortScheduler, TransferenceGate,
    run_bridge, InMemoryArealClient, InMemoryFirstGraph,
)


def _names(cohorts):
    return {c.name for c in cohorts}


def test_scheduler_transference_due():
    s = CohortScheduler(BridgeConfig())
    assert not s.transference_due(0)
    assert not s.transference_due(23)
    assert s.transference_due(24)
    assert not s.transference_due(25)
    assert s.transference_due(27)
    assert s.transference_due(30)
    assert s.transference_due(33)
    assert s.transference_due(36)


def test_scheduler_active_cohorts():
    s = CohortScheduler(BridgeConfig())
    assert _names(s.active_cohorts(0)) == {"SENIOR"}
    assert _names(s.active_cohorts(6)) == {"SENIOR"}
    assert _names(s.active_cohorts(12)) == {"SENIOR", "JUNIOR"}
    assert _names(s.active_cohorts(30)) == {"SENIOR", "JUNIOR"}
    assert _names(s.active_cohorts(36)) == {"SENIOR", "JUNIOR"}


def test_gate_opens_on_similar():
    gate = TransferenceGate(TransferenceConfig(
        similarity_threshold=0.5, max_divergence=1.0))
    emb = np.ones((1, 4))
    logits = np.array([[1.0, 0.0]])
    sim, div, open_ = gate.score(emb, emb, logits, logits)
    assert sim == pytest.approx(1.0)
    assert div == pytest.approx(0.0)
    assert open_ is True


def test_gate_closes_on_divergent():
    gate = TransferenceGate(TransferenceConfig(
        similarity_threshold=0.5, max_divergence=0.1))
    emb_s = np.array([[1.0, 0.0]])
    emb_j = np.array([[-1.0, 0.0]])
    logits_s = np.array([[10.0, 0.0]])
    logits_j = np.array([[0.0, 10.0]])
    _, _, open_ = gate.score(emb_s, emb_j, logits_s, logits_j)
    assert open_ is False


def test_pipeline_end_to_end():
    cfg = BridgeConfig()
    history = run_bridge(
        cfg, InMemoryArealClient(cfg, seed=42), InMemoryFirstGraph(cfg, seed=43),
        months=36,
    )
    assert len(history) == 37
    due = [r for r in history if r.transference_due]
    assert len(due) == 5  # months 24, 27, 30, 33, 36
    assert all(r.gate_open is None for r in history if not r.transference_due)
    assert all(r.gate_open is not None for r in due)
    assert all(r.junior_loss is not None and r.junior_loss >= 0.0 for r in due)


def test_u_only_fallback_runs():
    """AC4: unencumbered core runs end-to-end with transference disabled."""
    cfg = BridgeConfig()
    cfg.transference.transfer_start_month = 10_000
    history = run_bridge(
        cfg, InMemoryArealClient(cfg), InMemoryFirstGraph(cfg), months=36,
    )
    assert len(history) == 37
    assert all(not r.transference_due for r in history)
    assert all(r.gate_open is None for r in history)
