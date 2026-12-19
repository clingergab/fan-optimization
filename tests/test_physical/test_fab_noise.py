"""Unit tests for fanopt.physical.fab_noise: the coefficient of variation."""

from __future__ import annotations

import pytest

from fanopt.physical import fab_noise
from fanopt.physical.fab_noise import coefficient_of_variation_pct

# ─────────────────────────────────────────────────────────────────────
# coefficient_of_variation_pct — analytic-known values
# ─────────────────────────────────────────────────────────────────────


def test_coefficient_of_variation_known_values() -> None:
    """Two anchors: zero spread → 0%; 8/10/12 → 20%.

    For [8, 10, 12]: mean = 10, sample std (ddof=1) = sqrt(((-2)² + 0² + 2²) / 2)
                              = sqrt(8 / 2) = 2.0 → CV = 100 * 2.0 / 10 = 20.0%.
    """
    assert coefficient_of_variation_pct([10.0, 10.0, 10.0]) == pytest.approx(0.0, abs=1e-12)
    assert coefficient_of_variation_pct([8.0, 10.0, 12.0]) == pytest.approx(20.0, abs=1e-9)


def test_cv_raises_on_zero_mean() -> None:
    """mean = 0 → ValueError (division would explode)."""
    with pytest.raises(ValueError, match="mean must be > 0"):
        coefficient_of_variation_pct([-1.0, 0.0, 1.0])


def test_cv_raises_on_negative_mean() -> None:
    """mean < 0 → ValueError (CV is undefined for negative-mean quantities)."""
    with pytest.raises(ValueError, match="mean must be > 0"):
        coefficient_of_variation_pct([-2.0, -1.0, -3.0])


def test_cv_raises_on_single_value() -> None:
    """N < 2 → ValueError (sample std needs ≥ 2)."""
    with pytest.raises(ValueError, match="need ≥ 2 values"):
        coefficient_of_variation_pct([5.0])


def test_cv_raises_on_empty() -> None:
    with pytest.raises(ValueError, match="need ≥ 2 values"):
        coefficient_of_variation_pct([])


# --- Added by the kept-code work, 2026-12-19 (plan section 2.11). ---


# By hand: mean 10.1; deviations −0.1, +0.4, −0.3; squares sum to 0.26; sample variance 0.26/2 = 0.13;
# √0.13 = 0.360555; 100·0.360555/10.1 = 3.5699 % (5_physical_utils.md §2.8 has the same figure).
def test_cv_of_three_readings_by_hand() -> None:
    assert coefficient_of_variation_pct([10.0, 10.5, 9.8]) == pytest.approx(3.5699, abs=1e-4)


# --- Added with the removal of the V1 gate, 2026-12-19 (plan section 3.8; ADR-0013 decision 4). ---


def test_module_exports_only_the_cv() -> None:
    """ADR-0013 decision 4: "Keep `coefficient_of_variation_pct` only"."""
    defined_here = {
        name
        for name, obj in vars(fab_noise).items()
        if getattr(obj, "__module__", None) == fab_noise.__name__
    }
    assert fab_noise.__all__ == ["coefficient_of_variation_pct"]
    assert defined_here == {"coefficient_of_variation_pct"}
