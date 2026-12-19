"""Tests for fanopt.bo.backbone (qLogNEHVI + TuRBO). Requires botorch."""

from __future__ import annotations

import importlib.util

import numpy as np
import pytest

if importlib.util.find_spec("botorch") is None:  # pragma: no cover - env-dependent
    pytest.skip("botorch not installed", allow_module_level=True)

from fanopt.bo import backbone as bb

# --- objective transforms ---


def test_to_maximization_flips_minimize_objectives():
    y = np.array([[10.0, 2.0, 3.0]])
    out = bb.to_maximization(y)
    assert out[0, 0] == 10.0
    assert out[0, 1] == -2.0
    assert out[0, 2] == -3.0


def test_to_maximization_rejects_wrong_width():
    with pytest.raises(ValueError, match="objectives"):
        bb.to_maximization(np.zeros((2, 2)))


def test_normalize_objectives_centers_and_scales():
    y = np.array([[1e12, 1.0], [2e12, 2.0], [3e12, 3.0]])
    y_norm, loc, scale = bb.normalize_objectives(y)
    assert np.allclose(y_norm.mean(axis=0), 0.0, atol=1e-9)
    assert np.allclose(bb.apply_objective_norm(y, loc, scale), y_norm)


def test_normalize_handles_zero_variance_column():
    y = np.array([[5.0, 1.0], [5.0, 2.0]])  # column 0 constant → scale would be 0
    y_norm, _, _ = bb.normalize_objectives(y)
    assert np.all(np.isfinite(y_norm))


def test_sanitize_replaces_non_finite_with_penalty():
    y = np.array([[1.0, 2.0], [np.nan, 3.0], [np.inf, 1.0]])
    out = bb.sanitize_objectives(y)
    assert np.all(np.isfinite(out))
    assert out[1, 0] < 1.0 and out[2, 0] < 1.0  # penalized below the min finite


def test_sanitize_is_noop_when_all_finite():
    y = np.array([[1.0, 2.0], [3.0, 4.0]])
    assert np.array_equal(bb.sanitize_objectives(y), y)


# --- Pareto / hypervolume ---


def test_pareto_mask_picks_non_dominated():
    y_max = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5], [-1.0, -1.0]])
    mask = bb.pareto_mask(y_max)
    assert mask[0] and mask[1]
    assert not mask[3]  # dominated by everything


def test_hypervolume_positive_and_monotone():
    ref = np.array([-1.0, -1.0])
    small = bb.hypervolume(np.array([[0.0, 0.0]]), ref)
    bigger = bb.hypervolume(np.array([[0.0, 0.0], [0.5, 0.5]]), ref)
    assert small > 0.0
    assert bigger >= small


def test_hypervolume_empty_is_zero():
    assert bb.hypervolume(np.empty((0, 2)), np.array([-1.0, -1.0])) == 0.0


# --- trust region ---


def test_tr_grows_on_success_streak():
    tr = bb.TrustRegionState(dim=10, batch_size=1, length=0.4)
    for _ in range(tr.success_tol):
        tr.update(improved=True)
    assert tr.length == pytest.approx(0.8)


def test_tr_shrinks_on_failure_streak():
    tr = bb.TrustRegionState(dim=4, batch_size=4, length=0.8)  # failure_tol = 1
    tr.update(improved=False)
    assert tr.length == pytest.approx(0.4)


def test_tr_sets_restart_when_too_small():
    tr = bb.TrustRegionState(dim=1, batch_size=1)
    tr.length = 1.5 * tr.length_min  # one halving drops below length_min
    tr.failure_tol = 1
    tr.update(improved=False)
    assert tr.restart_triggered
