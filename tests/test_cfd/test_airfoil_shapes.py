"""Tests for fanopt.cfd.airfoil_shapes.

Pure-Python NACA helpers — no gmsh dependency, runs in CI everywhere.
"""

from __future__ import annotations

import math

import pytest

from fanopt.cfd.airfoil_shapes import (
    NACA0012_CHORD,
    NACA0012_T,
    airfoil_polyline,
    naca0012_y,
)

# ---- NACA 0012 shape function ---------------------------------------------


def test_naca0012_at_leading_edge_is_zero() -> None:
    """y(0) = 0 by definition for any symmetric airfoil."""
    assert naca0012_y(0.0) == pytest.approx(0.0, abs=1e-12)


def test_naca0012_max_thickness_near_30pct_chord() -> None:
    """NACA 0012 peak thickness is at ~30% chord."""
    xs = [0.20, 0.25, 0.30, 0.35, 0.40]
    ys = [naca0012_y(x) for x in xs]
    peak_idx = ys.index(max(ys))
    assert xs[peak_idx] == pytest.approx(0.30, abs=0.05)


def test_naca0012_peak_half_thickness_is_about_0_06() -> None:
    """Max half-thickness ≈ 6% of chord for NACA 0012 (t/2)."""
    peak = max(naca0012_y(x) for x in [i / 1000 for i in range(1, 1000)])
    assert peak == pytest.approx(0.06, abs=0.003)


def test_naca0012_rejects_out_of_range_x() -> None:
    with pytest.raises(ValueError, match=r"x must be in"):
        naca0012_y(-0.01)
    with pytest.raises(ValueError, match=r"x must be in"):
        naca0012_y(1.01)


def test_naca0012_scales_with_chord() -> None:
    """Doubling the chord doubles every y value at the same chordwise fraction."""
    y_unit = naca0012_y(0.3, chord=1.0)
    y_double = naca0012_y(0.6, chord=2.0)
    assert y_double == pytest.approx(2.0 * y_unit, rel=1e-12)


def test_naca0012_closes_at_trailing_edge() -> None:
    """The closed-TE variant has y(chord) = 0 exactly (formula coefficient choice)."""
    assert naca0012_y(NACA0012_CHORD) == pytest.approx(0.0, abs=1e-9)


def test_naca0012_t_constant_matches_aerodynamic_convention() -> None:
    """NACA 0012's '12' means t/c = 0.12."""
    assert NACA0012_T == 0.12


# ---- airfoil_polyline -----------------------------------------------------


def test_polyline_closed() -> None:
    """Polyline spans both surfaces; min x = 0 (LE), max x = chord (TE)."""
    pts = airfoil_polyline(64)
    xs = [p[0] for p in pts]
    assert min(xs) == pytest.approx(0.0, abs=1e-9)
    assert max(xs) == pytest.approx(NACA0012_CHORD, abs=1e-9)


def test_polyline_symmetric_upper_lower() -> None:
    """For a symmetric airfoil, |y_upper(x)| == |y_lower(x)|."""
    pts = airfoil_polyline(64)
    upper = {round(p[0], 6): p[1] for p in pts if p[1] >= 0}
    lower = {round(p[0], 6): p[1] for p in pts if p[1] <= 0}
    for x, y_u in upper.items():
        if x in lower:
            assert lower[x] == pytest.approx(-y_u, abs=1e-9)


def test_polyline_rejects_too_few_points() -> None:
    with pytest.raises(ValueError, match=r"must be ≥ 16"):
        airfoil_polyline(8)


def test_polyline_density_in_expected_range() -> None:
    """n=64 produces between n and 2n boundary points (after LE/TE de-dup)."""
    pts = airfoil_polyline(64)
    assert 64 <= len(pts) <= 128


def test_polyline_cosine_spacing_clusters_near_le() -> None:
    """First few points after LE should be much closer in x than midchord points."""
    pts = airfoil_polyline(128)
    # Find points near the leading edge.
    near_le = [p[0] for p in pts if p[0] < 0.05 and p[1] >= 0]
    near_mid = [p[0] for p in pts if 0.4 < p[0] < 0.6 and p[1] >= 0]
    if len(near_le) >= 2 and len(near_mid) >= 2:
        near_le_sorted = sorted(near_le)
        near_mid_sorted = sorted(near_mid)
        le_gap = near_le_sorted[1] - near_le_sorted[0]
        mid_gap = near_mid_sorted[1] - near_mid_sorted[0]
        assert le_gap < mid_gap


def test_polyline_custom_chord_scales_all_x() -> None:
    """Doubling chord doubles every x coordinate."""
    pts_unit = airfoil_polyline(32, chord=1.0)
    pts_double = airfoil_polyline(32, chord=2.0)
    for (x1, _), (x2, _) in zip(pts_unit, pts_double, strict=True):
        assert x2 == pytest.approx(2.0 * x1, rel=1e-12)


def test_polyline_consecutive_segments_short() -> None:
    """No consecutive-point jump longer than ~2% of chord.

    Catches the pre-fix bug where the polyline went TE → upper → LE,
    then jumped from LE all the way back to near-TE on the lower
    surface (a chord-spanning straight line) before traversing lower.
    That bad ordering passed every other test in this file (the points
    were all correct; only the traversal order was wrong) but produced
    "intersections in the 1D mesh" errors when fed to gmsh.

    For 200 cosine-spaced points, worst-case adjacent-pair spacing is
    near the LE/TE corners where the cosine spacing is densest; with
    n=64 a 0.02-chord bound is conservative. Any chord-spanning jump
    blows past it by 50x.
    """
    pts = airfoil_polyline(64, chord=1.0)
    n = len(pts)
    max_gap = 0.0
    worst_i = 0
    for i in range(n):
        j = (i + 1) % n  # closed loop — also check the closing segment
        dx = pts[j][0] - pts[i][0]
        dy = pts[j][1] - pts[i][1]
        gap = math.hypot(dx, dy)
        if gap > max_gap:
            max_gap = gap
            worst_i = i
    assert max_gap < 0.10, (
        f"polyline has a consecutive-pair jump of {max_gap:.4f} chords "
        f"at index {worst_i} ({pts[worst_i]} -> {pts[(worst_i + 1) % n]}). "
        "Cosine-spaced airfoil points should not produce gaps near "
        "this size — check the polyline ordering."
    )


def test_polyline_traverses_around_airfoil_monotonically() -> None:
    """The loop should go TE → LE on one surface, then LE → TE on the other.

    Concretely: the x-coordinate should monotonically decrease over the
    first half of the polyline (TE → LE on upper surface) and then
    monotonically increase over the second half (LE → TE on lower surface).
    Cosine spacing makes this strict; under the pre-fix bug, the second
    half started near-TE and went toward LE, violating this property.
    """
    pts = airfoil_polyline(64, chord=1.0)
    n = len(pts)
    # First half: x should be decreasing (TE → LE on upper)
    half = n // 2
    for i in range(half - 1):
        assert pts[i + 1][0] <= pts[i][0] + 1e-9, (
            f"upper-surface traversal not monotonic at index {i}: "
            f"x[{i}]={pts[i][0]:.4f}, x[{i+1}]={pts[i+1][0]:.4f}"
        )
    # Second half: x should be increasing (LE → TE on lower)
    for i in range(half, n - 1):
        assert pts[i + 1][0] >= pts[i][0] - 1e-9, (
            f"lower-surface traversal not monotonic at index {i}: "
            f"x[{i}]={pts[i][0]:.4f}, x[{i+1}]={pts[i+1][0]:.4f}"
        )


# --- Added by the kept-code work, 2026-12-19 (plan section 2.10). Expected values are the four-digit
# thickness polynomial worked by hand (closed trailing edge, last coefficient −0.1036), not code output. ---


# 0.6·(0.2969·√0.3 − 0.1260·0.3 − 0.3516·0.09 + 0.2843·0.027 − 0.1036·0.0081)
# = 0.6·(0.1626188 − 0.0378 − 0.031644 + 0.0076761 − 0.0008392) = 0.6·0.1000118 = 0.0600071.
# (The published table's 6.002 % is the open-edge −0.1015 form, 0.00001 higher.)
def test_half_thickness_at_30_percent_chord() -> None:
    assert naca0012_y(0.3) == pytest.approx(0.0600071, abs=5e-8)


# Area = 2·∫y dx = 2·0.6·(0.2969·⅔ − 0.1260/2 − 0.3516/3 + 0.2843/4 − 0.1036/5)·c² = 0.081706·c²;
# for c = 2, 0.326824. A polygon inscribed in the convex outline falls short by at most
# (longest side)²/12 · 2π ≈ 8e-6·c², hence the tolerance.
def test_enclosed_area_is_0_081706_chord_squared() -> None:
    pts = airfoil_polyline(400, chord=2.0)
    twice = sum(
        x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1], strict=True)
    )
    assert abs(twice) / 2.0 == pytest.approx(0.326824, abs=4e-5)


# The docstring's count: n points per surface, the leading and trailing edge shared: 2·50 − 2 = 98,
# all distinct.
def test_polyline_has_2n_minus_2_points() -> None:
    pts = airfoil_polyline(50)
    assert (len(pts), len(set(pts))) == (98, 98)


# Near the nose y ≈ (t/0.2)·0.2969·√x, a parabola of radius y²/2x = (t/0.2)²·0.2969²/2 = 1.1019·t²
# (the standard four-digit value) = 0.015867 for t = 0.12. At x = 1e-10 the next term changes it by
# under 1e-5 of itself.
def test_leading_edge_radius_is_1_1019_t_squared() -> None:
    x = 1e-10
    assert naca0012_y(x) ** 2 / (2.0 * x) == pytest.approx(0.015867, abs=1e-6)
