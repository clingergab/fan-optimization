"""Tests for fanopt.bo.backbone (qLogNEHVI + TuRBO). Requires botorch."""

from __future__ import annotations

import functools
import importlib.util

import numpy as np
import pytest

if importlib.util.find_spec("botorch") is None:  # pragma: no cover - env-dependent
    pytest.skip("botorch not installed", allow_module_level=True)

import torch
from botorch.test_functions import Branin, BraninCurrin
from torch.quasirandom import SobolEngine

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


# --- Added by the kept-code work on 2026-12-19 (ADR-0014 rows F9 and F10): known-answer tests on neutral
# inputs. The benchmarks are BoTorch's published test functions, not project values. No test here passes a
# trust region or a single objective to propose_candidates. ---

_BOX_LOW = np.array([-5.0, 0.0])
_BOX_HIGH = np.array([10.0, 15.0])
_BRANIN = Branin()
_BRANIN_CURRIN = BraninCurrin(negate=True)
# BraninCurrin's standard reference point (18, 6) and its maximum hypervolume, in the maximization frame.
_BC_REF = np.array([-18.0, -6.0])
_BC_MAX_HV = 59.36011874867746


def _sobol(n: int, seed: int, dim: int = 2) -> np.ndarray:
    return SobolEngine(dim, scramble=True, seed=seed).draw(n, dtype=torch.double).numpy()


def _in_box(unit: np.ndarray) -> np.ndarray:
    return _BOX_LOW + unit * (_BOX_HIGH - _BOX_LOW)


def _branin(x: np.ndarray) -> np.ndarray:
    return _BRANIN(torch.as_tensor(x)).numpy()[:, None]


def _branin_currin_max(x: np.ndarray) -> np.ndarray:
    """Both objectives negated (to maximize); BraninCurrin is defined on the box scaled to the unit square."""
    unit = (x - _BOX_LOW) / (_BOX_HIGH - _BOX_LOW)
    return _BRANIN_CURRIN(torch.as_tensor(unit)).numpy()


def _posterior(model, x: np.ndarray, low: np.ndarray, high: np.ndarray):
    with torch.no_grad():
        post = model.posterior(torch.as_tensor((x - low) / (high - low)))
    return post.mean.numpy(), post.variance.sqrt().numpy()


@pytest.fixture(scope="module")
def branin_case():
    """A fit to 60 noise-free Branin points, with 200 held-out points and the fit's predictions there."""
    x = _in_box(_sobol(60, seed=0))
    y = _branin(x)
    x_held = _in_box(_sobol(200, seed=1000))
    model = bb.fit_gp(x, y, _BOX_LOW, _BOX_HIGH)
    mean_held, sd_held = _posterior(model, x_held, _BOX_LOW, _BOX_HIGH)
    return {
        "x": x,
        "y": y,
        "spread": float(y.std()),
        "model": model,
        "x_held": x_held,
        "y_held": _branin(x_held),
        "mean_held": mean_held,
        "sd_held": sd_held,
    }


# Hand, for a margin of a tenth: lo - 0.1 * (hi - lo) per column = (0 - 0.1 * 1, 0 - 0.1 * 2). Also
# 2_bo.md section 2.1.
def test_infer_reference_point_is_min_minus_a_tenth_of_the_span():
    ref = bb.infer_reference_point(np.array([[0.0, 0.0], [1.0, 2.0]]), margin_frac=0.1)
    assert ref.tolist() == pytest.approx([-0.1, -0.2])


# The docstring's contract: the point is dominated by every observation. A single row has no span of
# its own, and the point must still lie strictly below it on every objective.
def test_infer_reference_point_of_one_row_is_strictly_below_it():
    y = np.array([[3.0, -2.0]])
    assert np.all(bb.infer_reference_point(y) < y[0])


# The docstring's contract: the worst point still contributes positive hypervolume, even when alone.
def test_infer_reference_point_of_one_row_leaves_it_a_positive_hypervolume():
    y = np.array([[3.0, -2.0]])
    assert bb.hypervolume(y, bb.infer_reference_point(y)) > 0.0


# Hand: three unit-wide strips of height 3, 2 and 1 above the origin. Also 2_bo.md section 2.1.
def test_hypervolume_of_a_three_step_staircase_is_six():
    y = np.array([[1.0, 3.0], [2.0, 2.0], [3.0, 1.0]])
    assert bb.hypervolume(y, np.zeros(2)) == pytest.approx(6.0)


# Hand, inclusion-exclusion: 1*2*3 + 3*1*1 - (overlap 1*1*1) = 8.
def test_hypervolume_of_two_overlapping_boxes():
    y = np.array([[1.0, 2.0, 3.0], [3.0, 1.0, 1.0]])
    assert bb.hypervolume(y, np.zeros(3)) == pytest.approx(8.0)


# By definition a point that does not dominate the reference encloses no volume.
def test_hypervolume_of_a_point_below_the_reference_is_zero():
    assert bb.hypervolume(np.array([[-1.0, -1.0]]), np.zeros(2)) == 0.0


# Hand: (0.5, 0.5) is beaten by neither corner (each is worse on one axis); (-1, -1) by all three.
def test_pareto_mask_hand_case_all_four_flags():
    y_max = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5], [-1.0, -1.0]])
    assert bb.pareto_mask(y_max).tolist() == [True, True, True, False]


# Hand: 1, 2, 3 has mean 2 and population sd sqrt(2/3), so the z-scores are -sqrt(3/2), 0, +sqrt(3/2).
def test_normalize_objectives_gives_unit_spread():
    y_norm, _, _ = bb.normalize_objectives(np.array([[1.0], [2.0], [3.0]]))
    assert y_norm[:, 0].tolist() == pytest.approx([-np.sqrt(1.5), 0.0, np.sqrt(1.5)])


# Same hand case: the returned location and scale are the mean 2 and the population sd sqrt(2/3).
def test_normalize_objectives_returns_the_mean_and_population_sd():
    _, loc, scale = bb.normalize_objectives(np.array([[1.0], [2.0], [3.0]]))
    assert (loc[0], scale[0]) == pytest.approx((2.0, np.sqrt(2.0 / 3.0)))


# The known answer is the function: a model of noise-free data must pass within 5 % of the data's
# spread (its sd) of every training value.
def test_fit_gp_reproduces_noise_free_branin_at_the_training_points(branin_case):
    mean, _ = _posterior(branin_case["model"], branin_case["x"], _BOX_LOW, _BOX_HIGH)
    assert np.abs(mean - branin_case["y"]).max() < 0.05 * branin_case["spread"]


# The known answer is the function: root-mean-square error at 200 points the fit never saw, under 15 %
# of the spread (a model that predicts the mean everywhere scores 100 %).
def test_fit_gp_predicts_noise_free_branin_at_held_out_points(branin_case):
    rmse = np.sqrt(np.mean((branin_case["mean_held"] - branin_case["y_held"]) ** 2))
    assert rmse < 0.15 * branin_case["spread"]


# A calibrated Gaussian posterior puts 95 % of held-out values inside +-2 sd; the bar is 85 %.
def test_fit_gp_uncertainty_covers_held_out_points(branin_case):
    inside = (
        np.abs(branin_case["mean_held"] - branin_case["y_held"]) <= 2.0 * branin_case["sd_held"]
    )
    assert inside.mean() >= 0.85


# The noise is injected with a known sd (10 % and 30 % of the spread); the model's inferred noise sd,
# converted back from standardized units, must be within a factor of 2 of it on each of four seeds.
@pytest.mark.parametrize("noise_fraction", [0.1, 0.3])
def test_fit_gp_recovers_the_noise_level(branin_case, noise_fraction):
    injected_sd = noise_fraction * branin_case["spread"]
    ratios = []
    for seed in range(4):
        noise = np.random.default_rng(seed).normal(0.0, injected_sd, branin_case["y"].shape)
        model = bb.fit_gp(branin_case["x"], branin_case["y"] + noise, _BOX_LOW, _BOX_HIGH)
        inferred_sd = float(model.likelihood.noise.sqrt() * model.outcome_transform.stdvs)
        ratios.append(inferred_sd / injected_sd)
    assert min(ratios) > 0.5 and max(ratios) < 2.0


# Changing the unit of length (m to mm) of points and bounds together describes the same data, so the
# predictions must not move. Tolerance: a millionth of the spread, for rounding in the scaled inputs.
def test_fit_gp_does_not_depend_on_the_units_of_the_inputs(branin_case):
    k = 1000.0
    model_mm = bb.fit_gp(k * branin_case["x"], branin_case["y"], k * _BOX_LOW, k * _BOX_HIGH)
    mean_mm, _ = _posterior(model_mm, k * branin_case["x_held"], k * _BOX_LOW, k * _BOX_HIGH)
    assert np.abs(mean_mm - branin_case["mean_held"]).max() < 1e-6 * branin_case["spread"]


# Hand: a box of side 0.4 about (0.9, 0.1) is (0.7, -0.1) to (1.1, 0.3), clamped to the unit square.
# This checks the clamp only, not where the box is centred.
def test_trust_region_box_is_clamped_to_the_unit_cube():
    centre = torch.tensor([0.9, 0.1], dtype=torch.double)
    box = bb._trust_region_bounds(centre, bb.TrustRegionState(dim=2, length=0.4))
    assert box.tolist() == [pytest.approx([0.7, 0.0]), pytest.approx([1.0, 0.3])]


# A proposal is a design to build: a batch of 3 in 2 dimensions has shape (3, 2), and every coordinate
# must lie inside the bounds it was asked for, pending points or not. The box is moved 1000 and 2000
# away from the origin so that a wrong mapping back from the unit square cannot land inside it.
def test_propose_returns_points_inside_the_original_box():
    torch.manual_seed(0)
    shift = np.array([1000.0, 2000.0])
    low, high = _BOX_LOW + shift, _BOX_HIGH + shift
    x = _in_box(_sobol(10, seed=0))
    y = _branin_currin_max(x)
    cand = bb.propose_candidates(
        bb.fit_gp(x + shift, y, low, high),
        x + shift,
        y,
        low,
        high,
        _BC_REF,
        batch_size=3,
        X_pending=_in_box(_sobol(2, seed=1)) + shift,
        num_restarts=4,
        raw_samples=32,
        mc_samples=32,
    )
    assert cand.shape == (3, 2)
    assert np.all((cand >= low) & (cand <= high))


def _branin_currin_noise_sd(noise_fraction: float) -> np.ndarray:
    return noise_fraction * _branin_currin_max(_in_box(_sobol(512, seed=999))).std(axis=0)


@functools.cache
def _true_hypervolume_after_loop(seed: int, noise_fraction: float) -> float:
    """6 Sobol designs then 24 fit-and-propose steps; hypervolume of the noise-free values visited."""
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    noise_sd = _branin_currin_noise_sd(noise_fraction)
    x = _in_box(_sobol(6, seed=seed))
    y = _branin_currin_max(x) + noise_sd * rng.normal(size=(6, 2))
    for _ in range(24):
        cand = bb.propose_candidates(
            bb.fit_gp(x, y, _BOX_LOW, _BOX_HIGH),
            x,
            y,
            _BOX_LOW,
            _BOX_HIGH,
            _BC_REF,
            num_restarts=4,
            raw_samples=32,
            mc_samples=32,
        )
        x = np.vstack([x, cand])
        y = np.vstack([y, _branin_currin_max(cand) + noise_sd * rng.normal(size=(1, 2))])
    return bb.hypervolume(_branin_currin_max(x), _BC_REF)


def _true_hypervolume_of_sobol(seed: int) -> float:
    return bb.hypervolume(_branin_currin_max(_in_box(_sobol(30, seed=seed))), _BC_REF)


# The known optimum is BraninCurrin's maximum hypervolume, 59.36, which nothing can exceed. With 30
# noise-free evaluations the loop must reach 45 of it on each seed (2_bo.md headline 2: worst of eight 49.9).
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_loop_reaches_most_of_the_known_hypervolume_on_branin_currin(seed):
    assert 45.0 <= _true_hypervolume_after_loop(seed, noise_fraction=0.0) <= _BC_MAX_HV


# A search that uses its model must beat 30 quasi-random points of the same seed (2_bo.md: 8 of 8).
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_loop_beats_the_same_number_of_sobol_points_on_branin_currin(seed):
    assert _true_hypervolume_after_loop(seed, noise_fraction=0.0) > _true_hypervolume_of_sobol(seed)


# With noise of 10 % of each objective's spread on every evaluation, the search must still beat 30
# quasi-random points of the same seed, judged on noise-free values (2_bo.md headline 2: 8 of 8).
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_noisy_loop_beats_the_same_number_of_sobol_points_on_branin_currin(seed):
    assert _true_hypervolume_after_loop(seed, noise_fraction=0.1) > _true_hypervolume_of_sobol(seed)


# Under the same noise the mean true hypervolume over three seeds must still reach 35 of 59.36. The
# bar is on the mean because 2_bo.md headline 2 saw one seed in eight fall to 16.8 (mean 42.7).
def test_loop_survives_ten_percent_noise_on_branin_currin():
    reached = [_true_hypervolume_after_loop(seed, noise_fraction=0.1) for seed in (0, 1, 2)]
    assert np.mean(reached) >= 35.0


@pytest.fixture(scope="module")
def saas_case():
    """A sparse-axis fit to y = sin(3 * x0) in six dimensions: 24 points, 32 warm-up steps."""
    x = _sobol(24, seed=0, dim=6)
    y = np.sin(3.0 * x[:, :1])
    model = bb.fit_saas_gp(
        x, y, np.zeros(6), np.ones(6), warmup_steps=32, num_samples=16, thinning=4
    )
    return {"y": y, "model": model}


# Only input 0 enters the function, so the fitted lengthscale of input 0 must be the shortest, and at
# least 10 times shorter than any other (median over the posterior samples).
def test_fit_saas_gp_finds_the_one_input_that_matters(saas_case):
    lengthscales = saas_case["model"].models[0].covar_module.base_kernel.lengthscale
    median = np.median(lengthscales.detach().numpy().reshape(-1, 6), axis=0)
    assert 10.0 * median[0] < median[1:].min()


# The known answer is the function: root-mean-square error at 200 held-out points under 5 % of the spread.
def test_fit_saas_gp_predicts_the_function_at_held_out_points(saas_case):
    x_held = _sobol(200, seed=100, dim=6)
    with torch.no_grad():
        mean = saas_case["model"].posterior(torch.as_tensor(x_held)).mixture_mean.numpy()
    rmse = np.sqrt(np.mean((mean - np.sin(3.0 * x_held[:, :1])) ** 2))
    assert rmse < 0.05 * saas_case["y"].std()
