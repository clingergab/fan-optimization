"""Tests for fanopt.bo.selection (Pareto mask, diverse subset, rank agreement)."""

from __future__ import annotations

import numpy as np
import pytest

from fanopt.bo import selection
from fanopt.bo.selection import ranking_agreement


def test_non_dominated_mask_basic():
    y_max = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5], [-1.0, -1.0]])
    mask = selection.non_dominated_mask(y_max)
    assert mask[0] and mask[1]
    assert not mask[3]  # dominated by all


def test_non_dominated_single_point():
    assert selection.non_dominated_mask(np.array([[1.0, 2.0, 3.0]])).tolist() == [True]


def test_identical_rankings_preserved():
    v = [1.0, 2.0, 3.0, 4.0, 5.0]
    a = ranking_agreement(v, v)
    assert a.kendall_tau == pytest.approx(1.0)
    assert a.ranking_preserved is True


def test_reversed_rankings_not_preserved():
    a = ranking_agreement([1.0, 2.0, 3.0, 4.0], [4.0, 3.0, 2.0, 1.0])
    assert a.kendall_tau == pytest.approx(-1.0)
    assert a.ranking_preserved is False


def test_agreement_drops_nonfinite_pairs():
    a = ranking_agreement([1.0, np.nan, 3.0, 4.0], [1.0, 2.0, 3.0, 4.0])
    assert a.n == 3  # the NaN pair dropped


def test_agreement_needs_two_pairs():
    a = ranking_agreement([1.0, np.nan], [np.nan, 2.0])
    assert a.n == 0 and a.ranking_preserved is None


# --- New known-answer tests (ADR-0013 step 1). Hand cases from
# docs/research/v1_code_vetting_2026-12-18/2_bo.md §2.1, §2.8 and §2.14. ---


def test_non_dominated_mask_hand_case_flags_both_duplicates():
    # (2,2) and (1,1) are beaten by (3,3); the two (3,3) rows do not dominate each other.
    y_max = np.array([[1, 5], [2, 4], [3, 3], [2, 2], [1, 1], [3, 3], [0, 6]], dtype=float)
    expected = [True, True, True, False, False, True, True]
    assert selection.non_dominated_mask(y_max).tolist() == expected


def test_select_diverse_picks_the_far_corners_of_five_hand_points():
    # Seeds from (1,1), the farthest from the centroid; then (0,0), then (1,0).
    x = np.array([[0.0, 0.0], [0.1, 0.0], [1.0, 1.0], [0.5, 0.5], [1.0, 0.0]])
    picked = selection.select_diverse(x, [0, 1, 2, 3, 4], 3, span_bounds=(np.zeros(2), np.ones(2)))
    assert picked == [2, 0, 4]


_COARSE_7 = [1.0, 2.0, 3.0, 4.0, 5.0, 7.0, 6.0]
_FINE_7 = [2.0, 1.0, 3.0, 5.0, 4.0, 6.0, 7.0]


def test_kendall_tau_of_seven_points_with_three_swaps():
    assert ranking_agreement(_COARSE_7, _FINE_7).kendall_tau == pytest.approx(0.7143, abs=5e-5)


def test_spearman_rho_of_seven_points_with_three_swaps():
    assert ranking_agreement(_COARSE_7, _FINE_7).spearman_rho == pytest.approx(0.8929, abs=5e-5)


def test_rank_statistics_with_ties():
    a = ranking_agreement([1.0, 1.0, 2.0, 3.0, 3.0], [1.0, 2.0, 2.0, 3.0, 1.0])
    assert (a.kendall_tau, a.spearman_rho) == pytest.approx((0.25, 0.25))


# --- Added by the kept-code work on 2026-12-19 (ADR-0014 row F9). ---


# Choosing zero designs, or choosing from none, can only give the empty list.
@pytest.mark.parametrize(("indices", "k"), [([], 3), ([0, 1, 2], 0)])
def test_select_diverse_of_nothing_is_empty(indices, k):
    x = np.array([[0.0, 0.0], [0.5, 0.5], [1.0, 1.0]])
    assert selection.select_diverse(x, indices, k, span_bounds=(np.zeros(2), np.ones(2))) == []


# With 2 candidates and 5 wanted there is nothing to choose between: both come back, order kept.
def test_select_diverse_returns_all_when_fewer_than_k():
    x = np.array([[0.0, 0.0], [0.5, 0.5], [1.0, 1.0]])
    picked = selection.select_diverse(x, [2, 0], 5, span_bounds=(np.zeros(2), np.ones(2)))
    assert picked == [2, 0]


# Hand: the second axis has bounds 5 to 5, so only the first counts. Centroid (0 + 1 + 0.4) / 3 = 0.467;
# farthest from it is 1.0 (0.533), and farthest from 1.0 is 0.0. A division by the zero span would be NaN.
def test_select_diverse_ignores_an_axis_with_no_span():
    x = np.array([[0.0, 5.0], [1.0, 5.0], [0.4, 5.0]])
    bounds = (np.array([0.0, 5.0]), np.array([1.0, 5.0]))
    assert selection.select_diverse(x, [0, 1, 2], 2, span_bounds=bounds) == [1, 0]


# Hand: against 1..5, (2, 1, 4, 3, 5) has 8 concordant and 2 discordant pairs, tau = 6 / 10 = 0.6. The
# docstring's rule is tau >= threshold: not preserved at 0.7, preserved at 0.6 (equality) and at 0.5.
@pytest.mark.parametrize(("threshold", "preserved"), [(0.7, False), (0.6, True), (0.5, True)])
def test_ranking_preserved_uses_the_threshold_given(threshold, preserved):
    a = ranking_agreement(
        [1.0, 2.0, 3.0, 4.0, 5.0], [2.0, 1.0, 4.0, 3.0, 5.0], tau_threshold=threshold
    )
    assert a.ranking_preserved is preserved
