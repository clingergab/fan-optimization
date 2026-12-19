"""Tests for fanopt.cfd.airfoil_mesh (2D NACA-airfoil-in-farfield mesher). Needs gmsh."""

from __future__ import annotations

import importlib.util

import numpy as np
import pytest

if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
    pytest.skip("gmsh not installed", allow_module_level=True)

from fanopt.cfd.airfoil_mesh import (
    AIRFOIL_MARKER,
    FARFIELD_MARKER,
    AirfoilMeshParams,
    build_airfoil_mesh,
)
from fanopt.cfd.airfoil_shapes import airfoil_polyline
from tests.test_cfd.su2_text import read_su2

# Coarse case keeps the mesh cheap; the numbers only need to be structurally sane.
_COARSE = AirfoilMeshParams(
    farfield_radius_chords=8.0, wall_mesh_size_m=0.02, farfield_mesh_size_m=1.0
)


def _poly() -> np.ndarray:
    return np.array(airfoil_polyline(40, chord=1.0), dtype=float)


# --- param validation ---


def test_params_reject_tiny_farfield():
    with pytest.raises(ValueError, match="farfield_radius_chords"):
        AirfoilMeshParams(farfield_radius_chords=1.0)


def test_params_reject_wall_coarser_than_farfield():
    with pytest.raises(ValueError, match="wall_mesh_size_m must be"):
        AirfoilMeshParams(wall_mesh_size_m=1.0, farfield_mesh_size_m=0.5)


def test_params_reject_nonpositive_refine_distance():
    with pytest.raises(ValueError, match="wall_refine_distance_m"):
        AirfoilMeshParams(wall_refine_distance_m=0.0)


def test_build_rejects_open_polyline_shape():
    with pytest.raises(ValueError, match="polyline must be"):
        build_airfoil_mesh(np.zeros((2, 2)), _COARSE, "/tmp/none.su2")


# --- mesh generation ---


def test_build_writes_mesh_file(tmp_path):
    out = tmp_path / "airfoil.su2"
    res = build_airfoil_mesh(_poly(), _COARSE, out)
    assert out.exists()
    assert res.n_nodes > 0
    assert res.n_elements > 0


def test_build_tags_airfoil_and_farfield_markers(tmp_path):
    res = build_airfoil_mesh(_poly(), _COARSE, tmp_path / "a.su2")
    assert set(res.markers) == {AIRFOIL_MARKER, FARFIELD_MARKER}


def test_build_records_farfield_radius_in_meta(tmp_path):
    res = build_airfoil_mesh(_poly(), _COARSE, tmp_path / "a.su2", chord_m=2.0)
    assert res.meta["farfield_radius_m"] == pytest.approx(8.0 * 2.0)
    assert res.meta["chord_m"] == pytest.approx(2.0)


# --- Added by the kept-code work, 2026-12-19 (plan section 2.10). The written mesh is read back with
# tests/test_cfd/su2_text.py; expected values are closed forms of the inputs. Radius 8 and the coarse
# sizes are example inputs, passed explicitly. ---


@pytest.fixture(scope="module")
def coarse_mesh(tmp_path_factory):
    """(points, triangles, {marker: edges}) of the coarse NACA 0012 mesh, chord 1, far-field radius 8."""
    out = tmp_path_factory.mktemp("airfoil") / "coarse.su2"
    build_airfoil_mesh(_poly(), _COARSE, out)
    return read_su2(out)


def _shoelace(xy: np.ndarray) -> float:
    x, y = xy[:, 0], xy[:, 1]
    return 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))


def _loop_area(points: np.ndarray, edges: np.ndarray) -> float:
    """Area inside a closed chain of boundary edges, walked node to node whatever their direction."""
    nbrs: dict[int, list[int]] = {}
    for a, b in edges.tolist():
        nbrs.setdefault(a, []).append(b)
        nbrs.setdefault(b, []).append(a)
    loop = [int(edges[0, 0]), int(edges[0, 1])]
    while len(loop) < len(edges):
        loop.append(next(n for n in nbrs[loop[-1]] if n != loop[-2]))
    return _shoelace(points[loop])


def _perimeter(xy: np.ndarray) -> float:
    return float(np.linalg.norm(np.roll(xy, -1, axis=0) - xy, axis=1).sum())


# The class's own rule: an element size of zero cannot mesh anything.
def test_params_reject_a_non_positive_mesh_size():
    with pytest.raises(ValueError, match="mesh sizes must be positive"):
        AirfoilMeshParams(wall_mesh_size_m=0.0)


# Triangles that tile the fluid without gap or overlap add up to the area inside the outer boundary
# minus the area inside the input polyline (shoelace formula on each).
def test_mesh_area_is_the_far_polygon_minus_the_airfoil_polygon(coarse_mesh):
    points, tris, markers = coarse_mesh
    p = points[tris]
    d1, d2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    area = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum()
    expected = _loop_area(points, markers[FARFIELD_MARKER]) - _shoelace(_poly())
    assert area == pytest.approx(expected, rel=1e-9)


# π·8² − 0.0817 (the NACA 0012 section area) = 200.980. A circle meshed at size 1 has at least
# 2π·8/1 ≈ 50 chords, and an N-gon falls short of its circle by (2π/N)²/6 ≤ 0.27 %: hence 0.5 %.
def test_mesh_area_is_the_disc_minus_the_section(coarse_mesh):
    points, tris, _markers = coarse_mesh
    p = points[tris]
    d1, d2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    area = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum()
    assert area == pytest.approx(np.pi * 8.0**2 - 0.0817, rel=0.005)


# The far field is a circle of radius 8 chords about the pitch axis, (0.25, 0) by default.
def test_farfield_nodes_lie_on_the_circle_about_the_pitch_axis(coarse_mesh):
    points, _tris, markers = coarse_mesh
    r = np.linalg.norm(points[np.unique(markers[FARFIELD_MARKER])] - [0.25, 0.0], axis=1)
    assert (r.min(), r.max()) == pytest.approx((8.0, 8.0), abs=1e-9)


# Asked for a pitch axis at x = 0.4, the circle of radius 2 · 1 is centred there.
def test_farfield_centre_follows_the_motion_origin(tmp_path):
    params = AirfoilMeshParams(
        farfield_radius_chords=2.0, wall_mesh_size_m=0.05, farfield_mesh_size_m=0.5
    )
    out = tmp_path / "moved.su2"
    build_airfoil_mesh(_poly(), params, out, motion_origin_x_m=0.4)
    points, _tris, markers = read_su2(out)
    r = np.linalg.norm(points[np.unique(markers[FARFIELD_MARKER])] - [0.4, 0.0], axis=1)
    assert (r.min(), r.max()) == pytest.approx((2.0, 2.0), abs=1e-9)


# The wall is the input polyline: however its segments are subdivided, their lengths add up to the
# polyline's perimeter.
def test_wall_length_is_the_polyline_perimeter(coarse_mesh):
    points, _tris, markers = coarse_mesh
    e = points[markers[AIRFOIL_MARKER]]
    assert np.linalg.norm(e[:, 1] - e[:, 0], axis=1).sum() == pytest.approx(
        _perimeter(_poly()), rel=1e-9
    )


# A closed loop uses each of its nodes in exactly two edges; a gap would leave a node used once.
@pytest.mark.parametrize("marker", [AIRFOIL_MARKER, FARFIELD_MARKER])
def test_both_boundaries_are_closed_loops(coarse_mesh, marker):
    _points, _tris, markers = coarse_mesh
    _nodes, uses = np.unique(markers[marker], return_counts=True)
    assert set(uses.tolist()) == {2}
