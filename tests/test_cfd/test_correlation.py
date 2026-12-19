"""Tests for fanopt.cfd.correlation: Pearson r², Kendall τ, Spearman ρ."""

from __future__ import annotations

import numpy as np
import pytest

from fanopt.cfd import correlation
from fanopt.cfd.correlation import (
    kendall_tau,
    pearson_r2,
    spearman_rho,
)


def test_perfect_linear_correlation_r2_is_one():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    y = 3.0 * x + 5.0
    assert pearson_r2(x, y) == pytest.approx(1.0)


def test_r2_is_scale_invariant():
    # steady ~ O(10), unsteady ~ O(1e14): R² must ignore the scale gap.
    x = np.array([1.0, 2.0, 3.0, 4.0])
    y = x * 1e14
    assert pearson_r2(x, y) == pytest.approx(1.0)


def test_uncorrelated_low_r2():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    y = np.array([2.0, 1.0, 4.0, 3.0])
    assert pearson_r2(x, y) < 0.5


def test_constant_series_is_zero_r2():
    assert pearson_r2(np.array([1.0, 2.0, 3.0]), np.array([5.0, 5.0, 5.0])) == 0.0


def test_pearson_rejects_mismatched_shapes():
    with pytest.raises(ValueError, match="equal-length"):
        pearson_r2(np.array([1.0, 2.0]), np.array([1.0]))


def test_pearson_rejects_single_point():
    with pytest.raises(ValueError, match="at least 2"):
        pearson_r2(np.array([1.0]), np.array([1.0]))


def test_kendall_tau_monotone_is_one():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert kendall_tau(x, x**2) == pytest.approx(1.0)


def test_kendall_tau_reversed_is_minus_one():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert kendall_tau(x, -x) == pytest.approx(-1.0)


def test_kendall_tau_constant_is_zero():
    assert kendall_tau(np.array([1.0, 2.0, 3.0]), np.array([5.0, 5.0, 5.0])) == 0.0


def test_spearman_rho_monotone_is_one():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert spearman_rho(x, x**3) == pytest.approx(1.0)  # monotone but nonlinear


def test_spearman_rho_reversed_is_minus_one():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert spearman_rho(x, -x) == pytest.approx(-1.0)


def test_spearman_rho_constant_is_zero():
    assert spearman_rho(np.array([1.0, 2.0, 3.0]), np.array([5.0, 5.0, 5.0])) == 0.0


def test_spearman_rejects_single_point():
    with pytest.raises(ValueError, match="at least 2"):
        spearman_rho(np.array([1.0]), np.array([1.0]))


# --- Added by the kept-code work on 2026-12-19 (ADR-0014 row F9). ---

_X5 = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
_Y5 = np.array([2.0, 1.0, 4.0, 3.0, 5.0])


# Hand: of the 10 pairs, (1,2) and (3,4) are discordant: tau = (8 - 2) / 10.
def test_kendall_tau_of_five_points_by_hand():
    assert kendall_tau(_X5, _Y5) == pytest.approx(0.6)


# Hand: rank differences (1, -1, 1, -1, 0), sum of squares 4: rho = 1 - 6 * 4 / (5 * 24).
def test_spearman_rho_of_five_points_by_hand():
    assert spearman_rho(_X5, _Y5) == pytest.approx(0.8)


# Hand: both series are permutations of 1..5, so Pearson r equals Spearman rho = 0.8 and r^2 = 0.64.
def test_pearson_r2_of_five_points_by_hand():
    assert pearson_r2(_X5, _Y5) == pytest.approx(0.64)


# A rank correlation of one point is undefined (no pairs), as for the other two statistics.
def test_kendall_tau_rejects_a_single_point():
    with pytest.raises(ValueError, match="at least 2"):
        kendall_tau(np.array([1.0]), np.array([1.0]))


# r = -1 for y = -x by definition, so r^2 = 1: r^2 alone cannot tell agreement from exact reversal.
def test_r2_of_an_opposite_ranking_is_one():
    assert pearson_r2(_X5, -_X5) == pytest.approx(1.0)


# --- Added with the removal of `correlate` on 2026-12-19 (ADR-0013 decision 4; kept-code plan 3.4). ---


# ADR-0013 decision 4 keeps the three statistics and nothing else: the public list is exactly those.
def test_module_exports_only_the_three_statistics():
    assert sorted(correlation.__all__) == ["kendall_tau", "pearson_r2", "spearman_rho"]


# The removed gate passed a proxy that ranks designs in exactly the opposite order (r² = 1, τ = −1).
# None of its three names may come back, in the public list or outside it.
@pytest.mark.parametrize("name", ["correlate", "CorrelationResult", "R2_RETENTION_THRESHOLD"])
def test_the_removed_gate_is_not_in_the_module(name):
    assert not hasattr(correlation, name)
