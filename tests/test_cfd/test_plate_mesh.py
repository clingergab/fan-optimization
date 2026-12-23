"""Tests for fanopt.cfd.plate_mesh: the 2D solver-check mesh of ADR-0015 rows S12 and S17.

Requires gmsh. Each docstring names the row it protects (CLAUDE.md 5.4, point 9).
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

import pytest

if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
    pytest.skip("gmsh not installed", allow_module_level=True)

from fanopt.cfd.plate_mesh import PLATE_EDGE_SIZE_M, build_plate_mesh
from fanopt.cfd.runner import mesh_size

COARSE_EDGE_M = 0.002


@pytest.fixture(scope="module")
def coarse(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, dict[str, Any]]:
    path = tmp_path_factory.mktemp("plate") / "plate.su2"
    return path, build_plate_mesh(path, COARSE_EDGE_M)


def test_mesh_is_two_dimensional(coarse: tuple[Path, dict[str, Any]]) -> None:
    """S12: the plate check is the one 2D case."""
    assert mesh_size(coarse[0]).dimensions == 2


def test_mesh_has_the_two_markers(coarse: tuple[Path, dict[str, Any]]) -> None:
    """S17: the plate and the far boundary are named for the case."""
    assert set(mesh_size(coarse[0]).marker_faces) == {"plate", "farfield"}


def test_plate_edges_are_the_size_asked_for(coarse: tuple[Path, dict[str, Any]]) -> None:
    """S17: the plate's outline, 84 mm round, is cut at the edge size: 42 edges at 2 mm."""
    assert mesh_size(coarse[0]).marker_faces["plate"] == 42


def test_record_counts_the_cells(coarse: tuple[Path, dict[str, Any]]) -> None:
    """S20: the builder's record of the mesh size matches the file."""
    assert coarse[1]["triangles"] == mesh_size(coarse[0]).cells


def test_record_holds_mesh_quality(coarse: tuple[Path, dict[str, Any]]) -> None:
    """S20: the mesh's quality is recorded; no triangle here is badly shaped."""
    assert 0.5 < coarse[1]["quality_min"] <= coarse[1]["quality_mean"] <= 1.0


def test_record_says_it_is_a_solver_check(coarse: tuple[Path, dict[str, Any]]) -> None:
    """S12: a 2D mesh is labelled as a solver check."""
    assert "solver check" in str(coarse[1]["kind"])


def test_fine_mesh_is_the_spikes(tmp_path: Path) -> None:
    """S17: "on the spike's fine mesh": 0.5 mm cells, 168 edges on the plate, 34,384 triangles.

    The triangle count may differ a little between builds of Gmsh; the edge count may not.
    """
    record = build_plate_mesh(tmp_path / "fine.su2")
    assert (
        record["edge_size_m"],
        mesh_size(tmp_path / "fine.su2").marker_faces["plate"],
        record["triangles"],
    ) == (PLATE_EDGE_SIZE_M, 168, pytest.approx(34384, rel=0.02))


@pytest.mark.parametrize("edge_size_m", [0.0, -0.001, 0.003])
def test_bad_edge_size_is_refused(tmp_path: Path, edge_size_m: float) -> None:
    """S17: the cells at the plate cannot be larger than the plate is thick."""
    with pytest.raises(ValueError, match="edge_size_m"):
        build_plate_mesh(tmp_path / "bad.su2", edge_size_m)
