"""Tests for fanopt.bo.backbone (qLogNEHVI + TuRBO). Requires botorch."""

from __future__ import annotations

import importlib.util
import inspect

import numpy as np
import pytest

if importlib.util.find_spec("botorch") is None:  # pragma: no cover - env-dependent
    pytest.skip("botorch not installed", allow_module_level=True)

import torch
from botorch.test_functions import Branin, BraninCurrin
from botorch.test_functions.synthetic import Hartmann
from torch.quasirandom import SobolEngine

from fanopt.bo import backbone as bb

# --- objective transforms ---


def test_to_maximization_flips_minimize_objectives():
    y = np.array([[10.0, 2.0, 3.0]])
    out = bb.to_maximization(y, signs=(1.0, -1.0, -1.0))
    assert out[0, 0] == 10.0
    assert out[0, 1] == -2.0
    assert out[0, 2] == -3.0


def test_to_maximization_rejects_wrong_width():
    with pytest.raises(ValueError, match="objectives"):
        bb.to_maximization(np.zeros((2, 2)), signs=(1.0, -1.0, -1.0))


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


# Each loop set is one test, so that its loops run once: pytest-xdist workers do not share a cache, and
# as separate tests the same loops were re-run in several workers (12-26 s each on the GitHub runner).
#
# The known optimum is BraninCurrin's maximum hypervolume, 59.36, which nothing can exceed. With 30
# noise-free evaluations the loop must reach 45 of it on each seed, and beat 30 quasi-random points of
# the same seed (2_bo.md headline 2: worst of eight 49.9, and 8 of 8). Over seeds 0-19 on the Linux
# runner the loop reached 54.0-57.0 and beat Sobol 20 times of 20 (2026-12-19).
def test_loops_reach_most_of_the_known_hypervolume_and_beat_sobol_on_branin_currin():
    reached = [_true_hypervolume_after_loop(seed, noise_fraction=0.0) for seed in (0, 1, 2)]
    sobol = [_true_hypervolume_of_sobol(seed) for seed in (0, 1, 2)]
    assert all(45.0 <= hv <= _BC_MAX_HV for hv in reached)
    assert all(hv > quasi_random for hv, quasi_random in zip(reached, sobol, strict=True))


# With noise of 10 % of each objective's spread on every evaluation, judged on noise-free values:
# the search must beat 30 quasi-random points of the same seed on at least two seeds of three, and the
# mean true hypervolume must still reach 35 of 59.36. Both bars are over the seeds, not on each one,
# because a single noisy run can collapse: 2_bo.md headline 2 saw one seed in eight fall to 16.8
# (mean 42.7), and on the Linux runner one run in 20 at fuller acquisition settings ended at 0.0. At
# these settings, seeds 0-19 on the Linux runner reached 47.4-55.9 and beat Sobol 20 times of 20
# (2026-12-19).
def test_noisy_loops_beat_sobol_and_keep_most_of_the_hypervolume_on_branin_currin():
    reached = [_true_hypervolume_after_loop(seed, noise_fraction=0.1) for seed in (0, 1, 2)]
    sobol = [_true_hypervolume_of_sobol(seed) for seed in (0, 1, 2)]
    wins = sum(hv > quasi_random for hv, quasi_random in zip(reached, sobol, strict=True))
    assert wins >= 2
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


# --- Added with the single-objective path on 2026-12-19 (ADR-0013 decision 4; kept-code plan 3.1).
# Known answers are published values of BoTorch's test functions, or worked by hand. Every objective
# here is one number chosen only to test the path; nothing says the project's objective is one number. ---

# Branin's published global minimum and its three minimisers (botorch.test_functions.Branin).
_BRANIN_MIN = 0.397887
_BRANIN_MINIMISERS = np.array([[-np.pi, 12.275], [np.pi, 2.275], [9.42478, 2.475]])
# Hand: Branin at the corner (-5, 0) of the box, its largest value there:
# (0 - 5.1 * 25 / (4 pi^2) - 25 / pi - 6)^2 + 10 * (1 - 1 / (8 pi)) * cos(-5) + 10 = 295.405 + 2.724 + 10.
_BRANIN_MAX_IN_BOX = 308.129
# Hartmann's six-input function: published global minimum on the unit cube.
_HARTMANN6 = Hartmann(dim=6)
_HARTMANN6_MIN = -3.32237


def _hartmann6(x: np.ndarray) -> np.ndarray:
    return _HARTMANN6(torch.as_tensor(x)).numpy()[:, None]


# name: (function, low, high, quasi-random starting designs, proposals)
_SINGLE_CASES = {
    "branin": (_branin, _BOX_LOW, _BOX_HIGH, 6, 24),
    "branin, 12 proposals": (_branin, _BOX_LOW, _BOX_HIGH, 6, 12),
    "hartmann6": (_hartmann6, np.zeros(6), np.ones(6), 12, 30),
}


def _branin_noise_sd(noise_fraction: float) -> float:
    return noise_fraction * float(_branin(_in_box(_sobol(512, seed=999))).std())


def _designs_visited_by_single_objective_loop(
    name: str,
    seed: int,
    noise_fraction: float = 0.0,
    sign: float = -1.0,
    trust_region: bool = False,
) -> np.ndarray:
    """Quasi-random designs, then fit-and-propose steps on one objective whose direction is ``sign``.

    With ``trust_region`` the loop keeps a state by the TuRBO rule: a reading better than every earlier
    one is a success, and a state that reports a restart is replaced by a new one.
    """
    f, low, high, n_start, n_proposals = _SINGLE_CASES[name]
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    noise_sd = _branin_noise_sd(noise_fraction) if noise_fraction else 0.0
    x = low + _sobol(n_start, seed=seed, dim=len(low)) * (high - low)
    readings = f(x) + noise_sd * rng.normal(size=(n_start, 1))
    tr = bb.TrustRegionState(dim=len(low)) if trust_region else None
    for _ in range(n_proposals):
        y = bb.to_maximization(readings, signs=(sign,))
        cand = bb.propose_candidates(
            bb.fit_gp(x, y, low, high),
            x,
            y,
            low,
            high,
            tr_state=tr,
            num_restarts=4,
            raw_samples=32,
            mc_samples=32,
        )
        reading = f(cand) + noise_sd * rng.normal(size=(1, 1))
        if tr is not None:
            tr.update(improved=bool(sign * reading[0, 0] > y.max()))
            if tr.restart_triggered:
                tr = bb.TrustRegionState(dim=len(low))
        x = np.vstack([x, cand])
        readings = np.vstack([readings, reading])
    return x


def _lowest_true_value(name: str, x: np.ndarray) -> float:
    return float(_SINGLE_CASES[name][0](x).min())


def _regrets_of_loops_and_of_sobol(name: str, minimum: float, seeds, **loop_options):
    """Per seed: lowest noise-free value visited minus the known minimum, for the loop and for Sobol."""
    loops = [
        _lowest_true_value(name, _designs_visited_by_single_objective_loop(name, s, **loop_options))
        for s in seeds
    ]
    sobol = [_lowest_true_value_of_sobol(name, s) for s in seeds]
    return np.array(loops) - minimum, np.array(sobol) - minimum


def _lowest_true_value_of_sobol(name: str, seed: int) -> float:
    _, low, high, n_start, n_proposals = _SINGLE_CASES[name]
    x = low + _sobol(n_start + n_proposals, seed=seed, dim=len(low)) * (high - low)
    return _lowest_true_value(name, x)


# Before this change a one-column y raised "supports m>=2 outcomes" (2_bo.md headline 1). One objective
# has no reference point, so none is passed; the batch of 2 with a pending point must be inside the box.
def test_one_objective_is_proposed_without_a_reference_point():
    torch.manual_seed(0)
    x = _in_box(_sobol(10, seed=0))
    y = bb.to_maximization(_branin(x), signs=(-1.0,))
    cand = bb.propose_candidates(
        bb.fit_gp(x, y, _BOX_LOW, _BOX_HIGH),
        x,
        y,
        _BOX_LOW,
        _BOX_HIGH,
        batch_size=2,
        X_pending=_in_box(_sobol(1, seed=1)),
        num_restarts=4,
        raw_samples=32,
        mc_samples=32,
    )
    assert cand.shape == (2, 2)
    assert np.all((cand >= _BOX_LOW) & (cand <= _BOX_HIGH))


# A hypervolume is measured from a reference point: two objectives without one cannot be proposed for.
def test_two_objectives_without_a_reference_point_are_rejected():
    x = _in_box(_sobol(10, seed=0))
    y = _branin_currin_max(x)
    with pytest.raises(ValueError, match="ref_point"):
        bb.propose_candidates(bb.fit_gp(x, y, _BOX_LOW, _BOX_HIGH), x, y, _BOX_LOW, _BOX_HIGH)


# Why the loop tests below assert on several seeds at once. A seed does not fix the path a loop takes:
# the same seed gave different designs on macOS (arm64) and on GitHub's Linux runner (x86-64). So each
# test runs a few seeds and asserts on what holds over the distribution of outcomes, measured on
# 2026-12-19 with seeds 0-19 on both machines, at these acquisition settings and at fuller ones. The
# figures are beside each test and in the kept-code plan, section 3.1. Each set of loops is run by one
# test only, because a second test would run it again in another pytest-xdist worker.
#
# Regret = lowest noise-free value among the designs visited, minus the published minimum.


# Branin, 6 quasi-random designs + 24 proposals, no noise; published minimum 0.397887 at three
# published minimisers. Measured regret per seed, 100 runs: median 0.010-0.024, largest 0.063 (macOS)
# and 0.114 (Linux); distance from the best design visited to the nearest minimiser at most 0.29 in
# box units on both (the box is 15 by 15 and the minimisers are at least 6 apart).
# Thirty quasi-random points of seeds 0-2 have regret 3.11, 2.62, 3.71 (fixed numbers).
# Bars, over three seeds: median regret below 0.1 (a search that ignores its model scores about 3);
# at least two end within 0.5 of a published minimiser; at least two beat the quasi-random points;
# nothing is below the published minimum.
def test_single_objective_loops_find_the_branin_minimum():
    seeds = (0, 1, 2)
    visited = [_designs_visited_by_single_objective_loop("branin", seed) for seed in seeds]
    regret = np.array([_lowest_true_value("branin", x) for x in visited]) - _BRANIN_MIN
    sobol_regret = (
        np.array([_lowest_true_value_of_sobol("branin", seed) for seed in seeds]) - _BRANIN_MIN
    )
    best_designs = [x[int(np.argmin(_branin(x)[:, 0]))] for x in visited]
    distance = np.array(
        [np.linalg.norm(_BRANIN_MINIMISERS - best, axis=1).min() for best in best_designs]
    )
    assert regret.min() >= -1e-6
    assert np.median(regret) < 0.1
    assert (distance < 0.5).sum() >= 2
    assert (regret < sobol_regret).sum() >= 2


# The same with noise of 10 % of Branin's spread on every reading (sd about 5, against a minimum of
# 0.4). Measured regret per seed, 80 runs: median 0.11-0.13, upper quartile 0.20-0.28, largest 0.74
# (macOS), 0.74 at these settings and 1.36 at fuller ones (Linux): one run in 80 beyond 1.0.
# Bars, over three seeds: median regret below 1.0 (quasi-random: about 3); at least two beat the
# quasi-random points, which needs a regret below 2.6.
def test_noisy_single_objective_loops_still_reach_the_branin_minimum():
    regret, sobol_regret = _regrets_of_loops_and_of_sobol(
        "branin", _BRANIN_MIN, (0, 1, 2), noise_fraction=0.1
    )
    assert np.median(regret) < 1.0
    assert (regret < sobol_regret).sum() >= 2


# Hartmann-6: six inputs, 12 quasi-random designs + 30 proposals, no noise; published minimum -3.32237.
# Measured regret per seed, 120 runs: median 0.08-0.14, upper quartile 0.15-0.21; and a tail: 1 or 2
# seeds in 20 end 0.5 to 2.1 away, on both machines and at every acquisition setting, with no failure
# reported by the inner optimizer (9 of 120 runs beyond 0.5). So a bar on each seed cannot hold; the
# median of five is beyond 0.5 only if three of five land in that tail (about 0.4 % at 9 in 120).
# Fewer proposals were tried to save time (12 + 24): the tail grows to 2 or 3 in 20, so 30 are kept.
# Forty-two quasi-random points of seeds 0-4 have regret 1.83, 0.84, 1.74, 1.73, 2.02.
# Bars, over five seeds: median regret below 0.5; at least three beat the quasi-random points; nothing
# is below the published minimum.
def test_single_objective_loops_find_the_hartmann6_minimum():
    regret, sobol_regret = _regrets_of_loops_and_of_sobol(
        "hartmann6", _HARTMANN6_MIN, (0, 1, 2, 3, 4)
    )
    assert regret.min() >= -1e-5
    assert np.median(regret) < 0.5
    assert (regret < sobol_regret).sum() >= 3


# The stated direction is honoured both ways: the same function with the sign +1 is driven to its
# largest value on the box (hand: 308.129 at the corner (-5, 0)), not to the minimum the tests above
# reach with the sign -1. Measured highest value per seed, 40 runs: 308.129 in 38; 212.8, a lower
# peak, in 2 (Linux). Thirty quasi-random points reach 166 to 230.
# Bars, over five seeds: the median is beyond 300, and nothing is beyond the hand value.
def test_single_objective_loops_maximise_when_the_sign_says_so():
    highest = np.array(
        [
            _branin(_designs_visited_by_single_objective_loop("branin", seed, sign=1.0)).max()
            for seed in (0, 1, 2, 3, 4)
        ]
    )
    assert highest.max() <= _BRANIN_MAX_IN_BOX + 1e-3
    assert np.median(highest) > 300.0


@pytest.fixture(scope="module")
def repeated_case():
    """20 designs each read three times with noise of 10 % of Branin's spread, one objective, fitted."""
    x = np.repeat(_in_box(_sobol(20, seed=0)), 3, axis=0)
    injected_sd = _branin_noise_sd(0.1)
    readings = _branin(x) + np.random.default_rng(0).normal(0.0, injected_sd, (60, 1))
    y = bb.to_maximization(readings, signs=(-1.0,))
    return {
        "x": x,
        "y": y,
        "injected_sd": injected_sd,
        "model": bb.fit_gp(x, y, _BOX_LOW, _BOX_HIGH),
    }


# Repeated readings of one design differ only by the noise, whose sd is known because it was injected:
# the model's inferred noise sd must be within a factor of 2 of it.
def test_single_objective_fit_recovers_the_noise_from_repeated_designs(repeated_case):
    model = repeated_case["model"]
    inferred_sd = float(model.likelihood.noise.sqrt() * model.outcome_transform.stdvs)
    assert 0.5 < inferred_sd / repeated_case["injected_sd"] < 2.0


# Designs that appear three times in the data must not stop a proposal from being made, inside the box.
def test_single_objective_accepts_repeated_designs(repeated_case):
    torch.manual_seed(0)
    cand = bb.propose_candidates(
        repeated_case["model"],
        repeated_case["x"],
        repeated_case["y"],
        _BOX_LOW,
        _BOX_HIGH,
        num_restarts=4,
        raw_samples=32,
        mc_samples=32,
    )
    assert cand.shape == (1, 2) and np.all((cand >= _BOX_LOW) & (cand <= _BOX_HIGH))


# The direction of every objective is the caller's to state: there is no built-in table to fall back on.
def test_to_maximization_requires_signs():
    with pytest.raises(TypeError, match="signs"):
        bb.to_maximization(np.array([[2.0]]))


# Hand: one objective to minimise, 2 * (-1).
def test_to_maximization_with_one_minimised_objective():
    assert bb.to_maximization(np.array([[2.0]]), signs=(-1.0,)).tolist() == [[-2.0]]


# The table that named the retired objectives and their directions is gone from the module.
def test_module_has_no_built_in_objective_signs():
    assert not hasattr(bb, "OBJECTIVE_SIGNS") and "OBJECTIVE_SIGNS" not in bb.__all__


# --- Added with the trust-region fix on 2026-12-19 (ADR-0013 decision 4; kept-code plan 3.2). ---


def _to_unit(x: np.ndarray) -> np.ndarray:
    return (x - _BOX_LOW) / (_BOX_HIGH - _BOX_LOW)


def _branin_to_maximise(n: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Quasi-random Branin readings with the sign +1: the model's preferred point is the far corner (-5, 0)."""
    x = _in_box(_sobol(n, seed=seed))
    return x, bb.to_maximization(_branin(x), signs=(1.0,))


def _proposal_offsets_from_best(x, y, tr_state) -> np.ndarray:
    """Largest coordinate distance (unit square) from the best observed design, for three proposals."""
    model = bb.fit_gp(x, y, _BOX_LOW, _BOX_HIGH)
    best = _to_unit(x)[int(np.argmax(y[:, 0]))]
    offsets = []
    for seed in (0, 1, 2):
        cand = bb.propose_candidates(
            model,
            x,
            y,
            _BOX_LOW,
            _BOX_HIGH,
            tr_state=tr_state,
            num_restarts=4,
            raw_samples=32,
            mc_samples=32,
            seed=seed,
        )
        offsets.append(float(np.abs(_to_unit(cand) - best).max()))
    return np.array(offsets)


# ADR-0013 decision 4: the trust region is off by default.
def test_trust_region_argument_defaults_to_none():
    assert inspect.signature(bb.propose_candidates).parameters["tr_state"].default is None


# With no state the proposal is free to leave the neighbourhood of the best design: here the best
# reading is near (7, 13) and the largest value of the function is at the far corner, so the proposal
# must land more than half the box away (a state of the default length 0.8 would hold it within 0.4).
def test_trust_region_is_off_unless_a_state_is_passed():
    x, y = _branin_to_maximise(8, seed=3)
    assert _proposal_offsets_from_best(x, y, tr_state=None).max() > 0.5


# By construction of a box of side `length` centred on the best observed design, no coordinate of the
# proposal is more than length / 2 from it. The lengths follow the published TuRBO rule from 0.2:
# unchanged, doubled after 3 successes, halved after ceil(dim / batch) = 2 failures. The model prefers
# a point beyond the box, so of three proposals the farthest lies in the box's outer quarter: the box
# in use is the one the state describes, grown or shrunk, not a fixed one.
@pytest.mark.parametrize(
    ("updates", "length"), [((), 0.2), ((True, True, True), 0.4), ((False, False), 0.1)]
)
def test_single_objective_trust_region_is_centred_on_the_best_point(updates, length):
    x, y = _branin_to_maximise(8, seed=2)
    tr = bb.TrustRegionState(dim=2, length=0.2)
    for improved in updates:
        tr.update(improved=improved)
    assert tr.length == pytest.approx(length)
    offsets = _proposal_offsets_from_best(x, y, tr)
    assert offsets.max() <= length / 2 + 1e-9
    assert offsets.max() > 0.75 * length / 2


# The vetting's failure case (2_bo.md headline 2): two objectives and a trust region. The box was
# centred on the best design for objective 0 alone and the search failed in about half the runs
# (true hypervolume 0.0 to 55.6 of 59.36 over six seeds). With several objectives there is no single
# best design, so the call is refused before anything is proposed.
def test_trust_region_with_two_objectives_is_rejected():
    x = _in_box(_sobol(8, seed=0))
    y = _branin_currin_max(x)
    model = bb.fit_gp(x, y, _BOX_LOW, _BOX_HIGH)
    with pytest.raises(ValueError, match="trust region needs exactly one objective"):
        bb.propose_candidates(
            model, x, y, _BOX_LOW, _BOX_HIGH, _BC_REF, tr_state=bb.TrustRegionState(dim=2)
        )


# A failure tolerance stated by the caller is kept; only an unstated one is derived from dim / batch.
def test_tr_keeps_a_failure_tolerance_that_was_given():
    assert bb.TrustRegionState(dim=10, batch_size=1, failure_tol=3).failure_tol == 3


# The argument that chose which objective to centre on is gone: it cannot be asked for by name.
def test_propose_no_longer_takes_an_incumbent_objective():
    assert "incumbent_objective" not in inspect.signature(bb.propose_candidates).parameters


# The region must not break the case it is defined for: noise-free Branin, with a state updated by
# the TuRBO rule, 6 quasi-random designs + 12 proposals. Measured regret per seed, 60 runs on macOS
# and Linux: median 0.024-0.028, 19 in 20 below 0.14, largest 0.41 on both.
# Bar: the median regret of three seeds below 0.5, and nothing below the published minimum.
def test_single_objective_loops_with_a_trust_region_still_find_branin():
    regret, _ = _regrets_of_loops_and_of_sobol(
        "branin, 12 proposals", _BRANIN_MIN, (0, 1, 2), trust_region=True
    )
    assert regret.min() >= -1e-6
    assert np.median(regret) < 0.5


# --- Added with the seed argument on 2026-12-19 (ADR-0013 decision 4; kept-code plan 3.3).
# What must hold is stated by the argument itself: same data and same seed, same proposal. ---


def _seeded_proposal(n_objectives: int, seed: int, global_seed: int) -> np.ndarray:
    """One proposal from 8 fixed designs, after torch's global generator is set to ``global_seed``."""
    x = _in_box(_sobol(8, seed=0))
    if n_objectives == 1:
        y, ref = bb.to_maximization(_branin(x), signs=(-1.0,)), None
    else:
        y, ref = _branin_currin_max(x), _BC_REF
    model = bb.fit_gp(x, y, _BOX_LOW, _BOX_HIGH)
    torch.manual_seed(global_seed)
    return bb.propose_candidates(
        model,
        x,
        y,
        _BOX_LOW,
        _BOX_HIGH,
        ref,
        batch_size=2,
        num_restarts=4,
        raw_samples=32,
        mc_samples=32,
        seed=seed,
    )


# Exact equality, for one objective and for two: the seed alone fixes the proposal, although torch's
# global generator holds something different before each call (2_bo.md headline 8: it did not).
@pytest.mark.parametrize("n_objectives", [1, 2])
def test_same_seed_gives_the_same_proposal_whatever_the_global_generator_holds(n_objectives):
    first = _seeded_proposal(n_objectives, seed=7, global_seed=1)
    second = _seeded_proposal(n_objectives, seed=7, global_seed=2)
    assert np.array_equal(first, second)


# A seed that changed nothing would pass the test above: two seeds must give two proposals.
@pytest.mark.parametrize("n_objectives", [1, 2])
def test_different_seeds_give_different_proposals(n_objectives):
    first = _seeded_proposal(n_objectives, seed=7, global_seed=1)
    second = _seeded_proposal(n_objectives, seed=8, global_seed=1)
    assert not np.array_equal(first, second)


# A seeded call borrows the global generator and puts it back: the caller's next draw is the one it
# would have had without the call.
def test_a_seeded_proposal_leaves_the_global_generator_as_it_was():
    torch.manual_seed(5)
    expected = torch.rand(3)
    _seeded_proposal(2, seed=7, global_seed=5)
    assert torch.equal(torch.rand(3), expected)


# The seed is optional: without one the call draws from the global generator, as before the argument.
def test_seed_argument_defaults_to_none():
    assert inspect.signature(bb.propose_candidates).parameters["seed"].default is None


def _seeded_loop_history(global_seed: int) -> np.ndarray:
    """6 quasi-random designs and ten seeded proposals on two objectives; every design visited."""
    torch.manual_seed(global_seed)
    x = _in_box(_sobol(6, seed=0))
    y = _branin_currin_max(x)
    for step in range(10):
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
            seed=100 + step,
        )
        x = np.vstack([x, cand])
        y = np.vstack([y, _branin_currin_max(cand)])
    return x


# End to end: two runs of a loop whose every proposal is seeded visit exactly the same sixteen designs,
# whatever the global generator held when each run started.
def test_a_seeded_loop_reproduces_its_whole_history():
    assert np.array_equal(_seeded_loop_history(global_seed=1), _seeded_loop_history(global_seed=2))
