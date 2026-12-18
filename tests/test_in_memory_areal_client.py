# SPDX-License-Identifier: MIT
"""Hardened InMemoryArealClient tests.

MIT License — see LICENSE.
"""
import numpy as np
import pytest

from bridge.areal_client import InMemoryArealClient, ArealClient, TrainStepResult


# ---- minimal config stub (matches what InMemoryArealClient expects) -------

class _NS:
    def __init__(self, namespace: str):
        self.namespace = namespace


class _Cfg:
    def __init__(self, senior="senior", junior="junior",
                 state_dim=4, action_dim=2, batch_size=8):
        self.senior = _NS(senior)
        self.junior = _NS(junior)
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.batch_size = batch_size


@pytest.fixture
def cfg():
    return _Cfg()


@pytest.fixture
def client(cfg):
    return InMemoryArealClient(cfg, seed=0)


# ---- protocol -------------------------------------------------------------

def test_is_areal_client(client):
    assert isinstance(client, ArealClient)


def test_protocol_does_not_check_signatures():
    # runtime_checkable only checks attribute *presence*, not signatures.
    # A class with callables of the wrong arity still passes isinstance.
    class Fake:
        def infer(self): pass
        def train_step(self): pass
        def push_weights(self): pass
        def staleness(self): pass
    assert isinstance(Fake(), ArealClient)


# ---- construction / config ----------------------------------------------

def test_constructor_rejects_duplicate_namespaces():
    with pytest.raises(ValueError, match="must differ"):
        InMemoryArealClient(_Cfg(senior="x", junior="x"))


def test_constructor_rejects_missing_config_attr():
    class BadCfg:
        senior = _NS("a")
        junior = _NS("b")
        state_dim = 4
        action_dim = 2
        # no batch_size

    with pytest.raises(AttributeError, match="batch_size"):
        InMemoryArealClient(BadCfg())


def test_senior_and_junior_start_near_identical(client, cfg):
    diff = client.weight_diff(cfg.senior.namespace, cfg.junior.namespace)
    senior_norm = np.linalg.norm(client.weights[cfg.senior.namespace])
    assert 0 < diff < 0.2 * senior_norm  # near, but not identical


# ---- infer ----------------------------------------------------------------

def test_infer_shape(client, cfg):
    x = np.zeros((3, cfg.state_dim))
    out = client.infer(cfg.senior.namespace, x)
    assert out.shape == (3, cfg.action_dim)


def test_infer_rejects_wrong_state_dim(client, cfg):
    x = np.zeros((3, cfg.state_dim + 1))
    with pytest.raises(ValueError, match="states must be"):
        client.infer(cfg.senior.namespace, x)


def test_infer_rejects_unknown_namespace(client):
    with pytest.raises(KeyError, match="unknown namespace"):
        client.infer("nope", np.zeros((1, 4)))


def test_infer_train_flag_is_ignored(client, cfg):
    x = np.arange(cfg.state_dim, dtype=float).reshape(1, cfg.state_dim)
    a = client.infer(cfg.senior.namespace, x, train=False)
    b = client.infer(cfg.senior.namespace, x, train=True)
    np.testing.assert_array_equal(a, b)


# ---- train_step -----------------------------------------------------------

def test_train_step_returns_typed_dict(client, cfg):
    r = client.train_step(cfg.senior.namespace, month=0)
    assert set(r.keys()) >= {"states", "logits", "loss", "month", "namespace", "version"}
    assert r["states"].shape == (cfg.batch_size, cfg.state_dim)
    assert r["logits"].shape == (cfg.batch_size, cfg.action_dim)
    assert isinstance(r["loss"], float)
    assert r["month"] == 0
    assert r["namespace"] == cfg.senior.namespace
    assert r["version"] == 1


def test_train_step_drifts_weights(client, cfg):
    ns = cfg.senior.namespace
    before = client.snapshot(ns)
    client.train_step(ns, month=0)
    after = client.weights[ns]
    assert not np.array_equal(before, after)


def test_train_step_rejects_negative_month(client, cfg):
    with pytest.raises(ValueError, match="non-negative int"):
        client.train_step(cfg.senior.namespace, month=-1)


def test_train_step_rejects_bool_month(client, cfg):
    # True is an int subclass; explicitly disallowed.
    with pytest.raises(ValueError):
        client.train_step(cfg.senior.namespace, month=True)


# ---- staleness (the H1 bug) ----------------------------------------------

def test_staleness_grows_with_training(client, cfg):
    ns = cfg.senior.namespace
    assert client.staleness(ns) == 0.0
    for m in range(3):
        client.train_step(ns, month=m)
        assert client.staleness(ns) == float(m + 1)


def test_staleness_resets_on_push(client, cfg):
    ns = cfg.senior.namespace
    for m in range(3):
        client.train_step(ns, month=m)
    assert client.staleness(ns) == 3.0
    assert client.push_weights(ns) is True
    assert client.staleness(ns) == 0.0


def test_staleness_is_per_namespace(client, cfg):
    senior, junior = cfg.senior.namespace, cfg.junior.namespace
    client.train_step(senior, month=0)
    client.train_step(senior, month=1)
    client.train_step(junior, month=0)
    assert client.staleness(senior) == 2.0
    assert client.staleness(junior) == 1.0


# ---- push_weights ---------------------------------------------------------

def test_push_weights_does_not_mutate_weights(client, cfg):
    """Document that push is a version marker, not a replication."""
    ns = cfg.senior.namespace
    client.train_step(ns, month=0)
    before = client.snapshot(ns)
    client.push_weights(ns)
    after = client.weights[ns]
    np.testing.assert_array_equal(before, after)


def test_push_weights_failure_injection(client, cfg):
    ns = cfg.senior.namespace
    client.train_step(ns, month=0)
    client.fail_next_push()
    assert client.push_weights(ns) is False
    assert client.staleness(ns) == 1.0  # unchanged on failure
    assert client.push_weights(ns) is True
    assert client.staleness(ns) == 0.0


# ---- transfer (helper, not protocol) -------------------------------------

def test_transfer_copies_weights(client, cfg):
    s, j = cfg.senior.namespace, cfg.junior.namespace
    client.transfer(s, j)
    assert client.weight_diff(s, j) == 0.0


def test_transfer_after_drift_is_nonzero_diff(client, cfg):
    s, j = cfg.senior.namespace, cfg.junior.namespace
    client.transfer(s, j)
    client.train_step(j, month=0)
    assert client.weight_diff(s, j) > 0.0


# ---- determinism ----------------------------------------------------------

def test_same_seed_same_weights(cfg):
    a = InMemoryArealClient(cfg, seed=42)
    b = InMemoryArealClient(cfg, seed=42)
    np.testing.assert_array_equal(a.weights[cfg.senior.namespace],
                                  b.weights[cfg.senior.namespace])


def test_different_seed_different_weights(cfg):
    a = InMemoryArealClient(cfg, seed=1)
    b = InMemoryArealClient(cfg, seed=2)
    assert not np.array_equal(a.weights[cfg.senior.namespace],
                              b.weights[cfg.senior.namespace])


# ---- repr -----------------------------------------------------------------

def test_repr_contains_key_info(client, cfg):
    r = repr(client)
    assert cfg.senior.namespace in r
    assert cfg.junior.namespace in r
    assert "state_dim" in r
