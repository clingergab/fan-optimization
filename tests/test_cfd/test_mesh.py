"""Tests for fanopt.cfd.mesh (3D external-flow volume mesher). Requires gmsh."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
    pytest.skip("gmsh not installed", allow_module_level=True)

import gmsh
import numpy as np

from fanopt.cfd.mesh import (
    FAN_SURFACE_MARKER,
    FARFIELD_MARKER,
    VolumeMeshParams,
    build_volume_mesh,
)
from tests.test_cfd.su2_text import read_su2


def _make_box_step(path: Path) -> Path:
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add("body")
        gmsh.model.occ.addBox(0.0, 0.0, 0.0, 0.02, 0.02, 0.003)
        gmsh.model.occ.synchronize()
        gmsh.write(str(path))
    finally:
        gmsh.finalize()
    return path


def _make_surface_step(path: Path) -> Path:
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add("surf")
        gmsh.model.occ.addRectangle(0.0, 0.0, 0.0, 0.02, 0.02)  # 2D only, no solid
        gmsh.model.occ.synchronize()
        gmsh.write(str(path))
    finally:
        gmsh.finalize()
    return path


_COARSE = VolumeMeshParams(wall_mesh_size_m=0.006, farfield_mesh_size_m=0.05)


# --- param validation (pure) ---


def test_params_reject_negative_pad():
    with pytest.raises(ValueError, match="padding must be positive"):
        VolumeMeshParams(pad_lateral_m=-0.1)


def test_params_reject_farfield_smaller_than_wall():
    with pytest.raises(ValueError, match="farfield_mesh_size_m must be >="):
        VolumeMeshParams(wall_mesh_size_m=0.05, farfield_mesh_size_m=0.01)


def test_params_reject_nonpositive_size():
    with pytest.raises(ValueError, match="mesh sizes must be positive"):
        VolumeMeshParams(wall_mesh_size_m=0.0)


# --- meshing ---


def test_build_volume_mesh_produces_valid_mesh(tmp_path):
    step = _make_box_step(tmp_path / "body.step")
    res = build_volume_mesh(step, _COARSE, tmp_path / "vol.su2")
    assert res.n_nodes > 0
    assert res.n_elements > 0
    assert res.path.exists()
    assert int(res.meta["n_bodies"]) == 1


def test_both_markers_tagged(tmp_path):
    step = _make_box_step(tmp_path / "body.step")
    res = build_volume_mesh(step, _COARSE, tmp_path / "vol.su2")
    assert FAN_SURFACE_MARKER in res.markers
    assert FARFIELD_MARKER in res.markers


def test_step_without_solids_raises(tmp_path):
    step = _make_surface_step(tmp_path / "surf.step")
    with pytest.raises(RuntimeError, match="no 3D solids"):
        build_volume_mesh(step, _COARSE, tmp_path / "vol.su2")


# --- Added by the kept-code work, 2026-12-19 (plan sections 2.10 and 4.5). The written mesh is read back
# with tests/test_cfd/su2_text.py; expected values are closed forms of the inputs. The plate, the paddings
# and the cell sizes are example inputs, all passed explicitly, so no default of this frozen module is
# pinned (ADR-0013 decision 3). The mesher pads the body's bounding box by 1e-7 m per side before adding
# the paddings, which moves the box-derived figures by about 1e-6 of their value: hence rel=1e-5. ---

_PLATE_M = (0.2, 0.04, 0.004)
_PLATE_PARAMS = VolumeMeshParams(
    pad_upstream_m=0.15,
    pad_downstream_m=0.30,
    pad_lateral_m=0.15,
    wall_mesh_size_m=0.008,
    farfield_mesh_size_m=0.06,
    wall_refine_distance_m=0.02,
)


def _make_plate_step(path: Path) -> Path:
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add("plate")
        gmsh.model.occ.addBox(0.0, 0.0, 0.0, *_PLATE_M)
        gmsh.model.occ.synchronize()
        gmsh.write(str(path))
    finally:
        gmsh.finalize()
    return path


@pytest.fixture(scope="module")
def plate_mesh(tmp_path_factory):
    """(points, tetrahedra, {marker: triangles}) of the flow around the plate with one corner at 0."""
    d = tmp_path_factory.mktemp("plate")
    build_volume_mesh(_make_plate_step(d / "plate.step"), _PLATE_PARAMS, d / "plate.su2")
    return read_su2(d / "plate.su2")


def _triangle_area(points: np.ndarray, tris: np.ndarray) -> float:
    q = points[tris]
    return float(np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1).sum() / 2.0)


def _edge_use_counts(tris: np.ndarray) -> set[int]:
    edges = np.sort(np.vstack([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), axis=1)
    return set(np.unique(edges, axis=0, return_counts=True)[1].tolist())


# Box minus body: (0.2 + 0.30)·(0.04 + 0.30)·(0.004 + 0.45) − 0.2·0.04·0.004
# = 0.5·0.34·0.454 − 0.000032 = 0.077148 m³; flat faces, so the tetrahedra fill it exactly.
def test_fluid_volume_is_the_box_minus_the_body(plate_mesh):
    points, tets, _markers = plate_mesh
    t = points[tets]
    six_v = np.einsum("ij,ij->i", t[:, 1] - t[:, 0], np.cross(t[:, 2] - t[:, 0], t[:, 3] - t[:, 0]))
    assert float(np.abs(six_v).sum() / 6.0) == pytest.approx(0.077148, rel=1e-5)


# Surface of the plate: 2·(0.2·0.04 + 0.2·0.004 + 0.04·0.004) = 2·(0.008 + 0.0008 + 0.00016)
# = 0.017920 m². The body is not padded, so only rounding in the written text remains (rel=1e-9).
def test_wall_marker_area_is_the_body_surface(plate_mesh):
    points, _tets, markers = plate_mesh
    assert _triangle_area(points, markers[FAN_SURFACE_MARKER]) == pytest.approx(0.017920, rel=1e-9)


# Surface of the 0.5 × 0.34 × 0.454 m box: 2·(0.5·0.34 + 0.5·0.454 + 0.34·0.454)
# = 2·(0.17 + 0.227 + 0.15436) = 1.102720 m².
def test_farfield_marker_area_is_the_box_surface(plate_mesh):
    points, _tets, markers = plate_mesh
    assert _triangle_area(points, markers[FARFIELD_MARKER]) == pytest.approx(1.102720, rel=1e-5)


# A closed triangulated surface has every edge in exactly two triangles; the two surfaces (plate, box)
# are the only boundaries of the fluid, so the file holds those two markers and no other.
def test_both_marker_surfaces_are_closed(plate_mesh):
    _points, _tets, markers = plate_mesh
    uses = {name: _edge_use_counts(tris) for name, tris in markers.items()}
    assert uses == {FAN_SURFACE_MARKER: {2}, FARFIELD_MARKER: {2}}


# Body 0…0.2, 0…0.04, 0…0.004 m; lateral padding 0.15 on x and y, 0.15 below and 0.30 above on z:
# x −0.15…0.35, y −0.15…0.19, z −0.15…0.304. abs=1e-6 covers the 1e-7 m bounding-box padding.
def test_farfield_extents_are_the_body_plus_the_padding(plate_mesh):
    points, _tets, markers = plate_mesh
    box = points[np.unique(markers[FARFIELD_MARKER])]
    extents = [*box.min(axis=0), *box.max(axis=0)]
    assert extents == pytest.approx([-0.15, -0.15, -0.15, 0.35, 0.19, 0.304], abs=1e-6)
