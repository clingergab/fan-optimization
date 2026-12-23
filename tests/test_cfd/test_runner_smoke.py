"""Real SU2 runs of a few time steps (ADR-0015 rows S1, S2, S13, S17, S20). Needs SU2 and gmsh.

Skipped where SU2 is not installed (tests/test_cfd/su2_env.py says how it is found). These check
the rendered settings against the solver itself: that it accepts them, that forces are in newtons,
and that the wall moves as fanopt.cfd.results assumes at each row of the history.
"""

from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import pytest

if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
    pytest.skip("gmsh not installed", allow_module_level=True)

import gmsh
import numpy as np

from fanopt.cfd.configs import (
    SPIKE_WORKING_TURBULENCE_MODEL,
    PitchingCase,
    PlungingCheckCase2D,
    render_pitching_case,
    render_plunging_check_case_2d,
)
from fanopt.cfd.plate_mesh import build_plate_mesh
from fanopt.cfd.results import blade_angle, motion_of_case, read_history
from fanopt.cfd.runner import RunManifest, run_case
from tests.test_cfd.su2_env import SU2_CFD_PATH

if SU2_CFD_PATH is None:  # pragma: no cover - env-dependent
    pytest.skip("SU2_CFD not installed (set FANOPT_SU2_CFD)", allow_module_level=True)

assert SU2_CFD_PATH is not None  # for the type checker, which does not know pytest.skip
SOLVER: Path = SU2_CFD_PATH

STEPS = 4
BLADE_CASE = PitchingCase(
    mesh_filename="tiny.su2",
    axis_below_pin_m=0.1,
    swing_angle_deg=40.0,
    pace_per_s=2.0,
    down_and_ups=2,
    wall_marker="blade",
    farfield_marker="farfield",
    surface_output_every_steps=3,
    turbulence_model=SPIKE_WORKING_TURBULENCE_MODEL,
    stop_after_steps=STEPS,
)
PLATE_CASE = PlungingCheckCase2D(
    mesh_filename="plate.su2",
    amplitude_m=0.05,
    period_s=0.5,
    cycles=2,
    wall_marker="plate",
    farfield_marker="farfield",
    surface_output_every_steps=3,
    turbulence_model=SPIKE_WORKING_TURBULENCE_MODEL,
    stop_after_steps=STEPS,
)


def _tiny_blade_mesh(path: Path) -> None:
    """A 100 x 30 x 4 mm slab from x = 10 mm, in a 0.5 m sphere: about 6,000 coarse cells."""
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        ball = occ.addSphere(0, 0, 0, 0.5)
        slab = occ.addBox(0.01, -0.015, -0.002, 0.1, 0.03, 0.004)
        occ.cut([(3, ball)], [(3, slab)])
        occ.synchronize()
        wall: list[int] = []
        far: list[int] = []
        for _, tag in gmsh.model.getEntities(2):
            box = gmsh.model.getBoundingBox(2, tag)
            (far if max(abs(v) for v in box) > 0.2 else wall).append(tag)
        gmsh.model.addPhysicalGroup(2, wall, name="blade")
        gmsh.model.addPhysicalGroup(2, far, name="farfield")
        gmsh.model.addPhysicalGroup(3, [v for _, v in gmsh.model.getEntities(3)], name="air")
        field = gmsh.model.mesh.field
        distance = field.add("Distance")
        field.setNumbers(distance, "SurfacesList", wall)
        threshold = field.add("Threshold")
        field.setNumber(threshold, "InField", distance)
        field.setNumber(threshold, "SizeMin", 0.008)
        field.setNumber(threshold, "SizeMax", 0.2)
        field.setNumber(threshold, "DistMin", 0.01)
        field.setNumber(threshold, "DistMax", 0.4)
        field.setAsBackgroundMesh(threshold)
        for option in ("MeshSizeFromPoints", "MeshSizeFromCurvature", "MeshSizeExtendFromBoundary"):
            gmsh.option.setNumber(f"Mesh.{option}", 0)
        gmsh.model.mesh.generate(3)
        gmsh.write(str(path))
    finally:
        gmsh.finalize()


def _table(path: Path) -> dict[str, np.ndarray]:
    with open(path, encoding="utf-8") as handle:
        names = [name.strip().strip('"') for name in handle.readline().split(",")]
    data = np.loadtxt(path, delimiter=",", skiprows=1, ndmin=2)
    return {name: data[:, i] for i, name in enumerate(names)}


@pytest.fixture(scope="module")
def blade_run(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, RunManifest]:
    folder = tmp_path_factory.mktemp("blade")
    _tiny_blade_mesh(folder / "source.su2")
    manifest = run_case(
        folder / "run", render_pitching_case(BLADE_CASE), folder / "source.su2", SOLVER, 1
    )
    return folder / "run", manifest


@pytest.fixture(scope="module")
def plate_run(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, RunManifest]:
    folder = tmp_path_factory.mktemp("plate")
    record = build_plate_mesh(folder / "source.su2", edge_size_m=0.002)
    manifest = run_case(
        folder / "run",
        render_plunging_check_case_2d(PLATE_CASE),
        folder / "source.su2",
        SOLVER,
        1,
        mesh_record=record,
    )
    return folder / "run", manifest


def test_su2_accepts_the_pitching_settings(blade_run: tuple[Path, RunManifest]) -> None:
    """S1 and S13: SU2 runs the rendered settings to "Exit Success"."""
    assert "Exit Success (SU2_CFD)" in (blade_run[0] / "log.txt").read_text()


def test_su2_writes_a_row_for_every_step(blade_run: tuple[Path, RunManifest]) -> None:
    """S20: the history holds the force and moment at every time step."""
    assert read_history(blade_run[0] / "history.csv").force_n.shape == (STEPS, 3)


def test_su2_reference_force_is_one_newton(blade_run: tuple[Path, RunManifest]) -> None:
    """S2: SU2's own reference force is 1, so its force coefficients are newtons."""
    assert _table(blade_run[0] / "history.csv")["RefForce"] == pytest.approx(np.ones(STEPS))


def test_su2_density_is_airs(blade_run: tuple[Path, RunManifest]) -> None:
    """S1 and S18: the solver reports the fluid it ran in; its density is air's, in kg/m^3."""
    log = (blade_run[0] / "log.txt").read_text()
    row = next(line for line in log.splitlines() if "Density|" in line and "kg/m^3" in line)
    assert float(row.split("|")[2]) == pytest.approx(1.177)


def test_su2_saves_surface_pressure_at_intervals(blade_run: tuple[Path, RunManifest]) -> None:
    """S20: a surface file at the first step, every third step, and the last."""
    assert blade_run[1].surface_pressure_files == [
        "surface_flow_00000.csv",
        "surface_flow_00003.csv",
    ]


def test_surface_file_holds_pressure(blade_run: tuple[Path, RunManifest]) -> None:
    """S20: the surface files hold the pressure on the blade."""
    assert "Pressure" in _table(blade_run[0] / "surface_flow_00003.csv")


def test_manifest_of_a_real_run_has_mesh_quality(blade_run: tuple[Path, RunManifest]) -> None:
    """S20: SU2 8.0.1 prints the mesh quality table this module reads."""
    quality = blade_run[1].mesh_quality
    assert quality is not None and set(quality) == {
        "Orthogonality Angle (deg.)",
        "CV Face Area Aspect Ratio",
        "CV Sub-Volume Ratio",
    }


def test_manifest_of_a_real_run_has_the_convergence_record(
    blade_run: tuple[Path, RunManifest],
) -> None:
    """S3: every step's inner iterations, each above the solver's minimum of 4."""
    convergence = blade_run[1].convergence
    assert convergence is not None and min(convergence["inner_iterations_used"]) > 4


def test_wall_is_where_the_reader_puts_it_at_each_row(blade_run: tuple[Path, RunManifest]) -> None:
    """S13 and S21: at history row 3 the wall is at the reader's theta for row 3.

    This fixes the units of PITCHING_AMPL (degrees), the sign of the swing, the axis position and
    which time a history row belongs to: SU2 places the mesh at row * time step.
    """
    surface = _table(blade_run[0] / "surface_flow_00003.csv")
    theta, _ = blade_angle(motion_of_case(BLADE_CASE), STEPS)
    far_from_axis = surface["x"] > 0.05
    measured = np.arctan2(-surface["z"], surface["x"] + BLADE_CASE.axis_below_pin_m)
    assert np.median(measured[far_from_axis]) == pytest.approx(theta[3], rel=1e-6)


def test_wall_moves_at_the_readers_rate_at_each_row(blade_run: tuple[Path, RunManifest]) -> None:
    """S13 and S21: at row 3 the wall's velocity is the reader's d(theta)/dt about the axis.

    A rigid turn about +y through the axis gives v = rate * (z, 0, -(x + d)).
    """
    surface = _table(blade_run[0] / "surface_flow_00003.csv")
    _, rate = blade_angle(motion_of_case(BLADE_CASE), STEPS)
    arm = surface["x"] + BLADE_CASE.axis_below_pin_m
    measured = -(surface["Grid_Velocity_z"] * arm - surface["Grid_Velocity_x"] * surface["z"]).sum()
    assert measured / (arm**2 + surface["z"] ** 2).sum() == pytest.approx(rate[3], rel=1e-6)


def test_su2_accepts_the_plate_check_settings(plate_run: tuple[Path, RunManifest]) -> None:
    """S17: SU2 runs the 2D check's settings to "Exit Success"."""
    assert "Exit Success (SU2_CFD)" in (plate_run[0] / "log.txt").read_text()


def test_plate_run_keeps_the_mesh_builders_record(plate_run: tuple[Path, RunManifest]) -> None:
    """S20: the mesh builder's record is in the run's manifest."""
    record = plate_run[1].mesh_record
    assert record is not None and record["edge_size_m"] == 0.002


def test_plate_moves_as_the_fit_assumes(plate_run: tuple[Path, RunManifest]) -> None:
    """S17: at row 3 the plate's velocity is -A w cos(w * 3 time steps) along x, as the fit takes."""
    rate = 2.0 * math.pi / PLATE_CASE.period_s
    expected = -PLATE_CASE.amplitude_m * rate * math.cos(rate * 3 * PLATE_CASE.period_s / 200)
    surface = _table(plate_run[0] / "surface_flow_00003.csv")
    assert surface["Grid_Velocity_x"] == pytest.approx(np.full(len(surface["x"]), expected))
