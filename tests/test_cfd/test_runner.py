"""Tests for fanopt.cfd.runner with SU2 replaced at the subprocess boundary.

They protect ADR-0015 rows S3, S20 and S23; each docstring names its row (CLAUDE.md 5.4, point 9).
The real solver is run by test_runner_smoke.py where it is installed.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from fanopt.cfd import runner
from fanopt.cfd.configs import SPIKE_WORKING_TURBULENCE_MODEL, PitchingCase, render_pitching_case
from fanopt.cfd.runner import (
    MeshSize,
    RunManifest,
    SolverFailedError,
    mesh_quality_from_log,
    mesh_size,
    run_case,
    solver_command,
)

SOLVER = Path("/opt/su2/bin/SU2_CFD")
MPIRUN = Path("/opt/mpi/bin/mpirun")
MESH_TEXT = """NDIME= 2
NELEM= 2
5 0 1 2 0
5 0 2 3 1
NPOIN= 4
0.0 0.0 0
1.0 0.0 1
1.0 1.0 2
0.0 1.0 3
NMARK= 2
MARKER_TAG= fan_surface
MARKER_ELEMS= 1
3 0 1
MARKER_TAG= farfield
MARKER_ELEMS= 3
3 1 2
3 2 3
3 3 0
"""
QUALITY_TABLE = """Computing mesh quality statistics for the dual control volumes.
+--------------------------------------------------------------+
|           Mesh Quality Metric|        Minimum|        Maximum|
+--------------------------------------------------------------+
|    Orthogonality Angle (deg.)|        76.9742|        89.6645|
|     CV Face Area Aspect Ratio|              1|        5.79806|
|           CV Sub-Volume Ratio|              1|    1.24452e+03|
+--------------------------------------------------------------+
"""
HISTORY_HEADER = '"Time_Iter","Inner_Iter","CMx","CMy","CMz","CFx","CFy","CFz"'
CONFIG = render_pitching_case(
    PitchingCase(
        mesh_filename="fan.su2",
        axis_below_pin_m=0.1,
        swing_angle_deg=40.0,
        pace_per_s=2.0,
        down_and_ups=2,
        wall_marker="fan_surface",
        farfield_marker="farfield",
        surface_output_every_steps=20,
        turbulence_model=SPIKE_WORKING_TURBULENCE_MODEL,
    )
)


class FakeSolver:
    """Stands in for subprocess.run: leaves the files SU2 would leave, and records the call."""

    def __init__(self, return_code: int = 0, inner: tuple[int, ...] = (30, 44, 149)) -> None:
        self.return_code = return_code
        self.inner = inner
        self.calls: list[dict[str, Any]] = []

    def __call__(self, command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        self.calls.append({"command": command, **kwargs})
        folder = Path(kwargs["cwd"])
        kwargs["stdout"].write(QUALITY_TABLE)
        if self.inner:
            rows = [f"{k}, {i}, 0, -1e-3, 0, 1e-3, 0, 2e-3" for k, i in enumerate(self.inner)]
            (folder / "history.csv").write_text("\n".join([HISTORY_HEADER, *rows]) + "\n")
            (folder / "surface_flow_00020.csv").write_text('"PointID","Pressure"\n0, 0.1\n')
            (folder / "surface_flow_00000.csv").write_text('"PointID","Pressure"\n0, 0.0\n')
        return subprocess.CompletedProcess(command, self.return_code)


@pytest.fixture
def mesh(tmp_path: Path) -> Path:
    path = tmp_path / "source_mesh.su2"
    path.write_text(MESH_TEXT)
    return path


@pytest.fixture
def solver(monkeypatch: pytest.MonkeyPatch) -> FakeSolver:
    fake = FakeSolver()
    monkeypatch.setattr(runner.subprocess, "run", fake)
    return fake


def _run(tmp_path: Path, mesh: Path, **changes: Any) -> RunManifest:
    arguments: dict[str, Any] = {
        "run_dir": tmp_path / "run",
        "config_text": CONFIG,
        "mesh_path": mesh,
        "solver_path": SOLVER,
        "processes": 1,
    }
    return run_case(**{**arguments, **changes})


def test_command_on_one_process_is_the_solver_alone() -> None:
    """S23: one process needs no mpirun."""
    assert solver_command(SOLVER, "case.cfg", 1, None) == [str(SOLVER), "case.cfg"]


def test_command_on_several_processes_goes_through_mpirun() -> None:
    """S23: the solver runs on ordinary processors, several to a run."""
    assert solver_command(SOLVER, "case.cfg", 5, MPIRUN) == [
        str(MPIRUN),
        "-n",
        "5",
        str(SOLVER),
        "case.cfg",
    ]


def test_command_with_mpirun_given_uses_it_for_one_process() -> None:
    """S23: a build that needs mpirun can be run on one process through it."""
    assert solver_command(SOLVER, "case.cfg", 1, MPIRUN)[:3] == [str(MPIRUN), "-n", "1"]


def test_several_processes_without_mpirun_are_refused() -> None:
    """S23: the runner does not go looking for an mpirun."""
    with pytest.raises(ValueError, match="mpirun_path"):
        solver_command(SOLVER, "case.cfg", 2, None)


def test_no_processes_is_refused() -> None:
    """S23: at least one process."""
    with pytest.raises(ValueError, match="at least 1"):
        solver_command(SOLVER, "case.cfg", 0, None)


def test_mesh_size_reads_the_counts(mesh: Path) -> None:
    """S20: the mesh's size is read from the mesh itself."""
    assert mesh_size(mesh) == MeshSize(
        dimensions=2, cells=2, points=4, marker_faces={"fan_surface": 1, "farfield": 3}
    )


def test_mesh_size_refuses_a_file_that_is_not_a_mesh(tmp_path: Path) -> None:
    """S20: a file with no cell count is not recorded as a mesh."""
    (tmp_path / "not_a_mesh.su2").write_text("NDIME= 3\nNothing else\nMore\n")
    with pytest.raises(ValueError, match="NELEM"):
        mesh_size(tmp_path / "not_a_mesh.su2")


def test_mesh_quality_is_read_from_the_solvers_log() -> None:
    """S20: SU2's own mesh quality table, where it printed one."""
    assert mesh_quality_from_log(QUALITY_TABLE) == {
        "Orthogonality Angle (deg.)": {"minimum": 76.9742, "maximum": 89.6645},
        "CV Face Area Aspect Ratio": {"minimum": 1.0, "maximum": 5.79806},
        "CV Sub-Volume Ratio": {"minimum": 1.0, "maximum": 1244.52},
    }


def test_mesh_quality_is_none_when_the_log_has_no_table() -> None:
    """S20: "where available": a log without the table gives None, not made-up numbers."""
    assert mesh_quality_from_log("Error in the mesh file.\n") is None


def test_run_starts_the_solver_in_the_run_folder(
    tmp_path: Path, mesh: Path, solver: FakeSolver
) -> None:
    """S23: SU2 is started once, on the settings file, inside the run's folder."""
    _run(tmp_path, mesh)
    call = solver.calls[0]
    assert (call["command"], call["cwd"]) == ([str(SOLVER), "case.cfg"], tmp_path / "run")


def test_run_passes_processes_to_mpirun(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S23: the number of processes asked for is the number started."""
    _run(tmp_path, mesh, processes=5, mpirun_path=MPIRUN)
    assert solver.calls[0]["command"][:3] == [str(MPIRUN), "-n", "5"]


def test_run_saves_the_full_settings(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S20: the full solver settings are saved as they were run."""
    _run(tmp_path, mesh)
    assert (tmp_path / "run" / "case.cfg").read_text() == CONFIG


def test_run_saves_the_mesh_under_the_settings_name(
    tmp_path: Path, mesh: Path, solver: FakeSolver
) -> None:
    """S20: the geometry as simulated is saved in the run folder."""
    _run(tmp_path, mesh)
    assert (tmp_path / "run" / "fan.su2").read_text() == MESH_TEXT


def test_run_saves_the_solvers_log(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S20: what SU2 printed is kept."""
    _run(tmp_path, mesh)
    assert (tmp_path / "run" / "log.txt").read_text() == QUALITY_TABLE


def test_manifest_lists_the_history(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S20: the force and moment at every step."""
    assert _run(tmp_path, mesh).history_file == "history.csv"


def test_manifest_lists_the_surface_pressure_files(
    tmp_path: Path, mesh: Path, solver: FakeSolver
) -> None:
    """S20: the pressure on the blade surface at intervals, in step order."""
    assert _run(tmp_path, mesh).surface_pressure_files == [
        "surface_flow_00000.csv",
        "surface_flow_00020.csv",
    ]


def test_manifest_holds_the_mesh_size(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S20: the mesh's size."""
    assert _run(tmp_path, mesh).mesh_size.cells == 2


def test_manifest_holds_the_mesh_quality(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S20: the mesh's quality, from SU2's log."""
    quality = _run(tmp_path, mesh).mesh_quality
    assert quality is not None and quality["CV Sub-Volume Ratio"]["maximum"] == 1244.52


def test_manifest_holds_the_builders_record(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S20: the geometry and mesh record of whoever built the mesh travels with the run."""
    record = {"cell_size_at_blade_m": 0.002, "shape": "flat"}
    assert _run(tmp_path, mesh, mesh_record=record).mesh_record == record


def test_manifest_says_when_no_builders_record_was_given(
    tmp_path: Path, mesh: Path, solver: FakeSolver
) -> None:
    """S20: a missing record is None, not an empty one that looks filled in."""
    assert _run(tmp_path, mesh).mesh_record is None


def test_manifest_holds_every_steps_inner_iterations(
    tmp_path: Path, mesh: Path, solver: FakeSolver
) -> None:
    """S3 and S20: the convergence record, step by step."""
    convergence = _run(tmp_path, mesh).convergence
    assert convergence is not None and convergence["inner_iterations_used"] == [31, 45, 150]


def test_manifest_holds_the_convergence_verdict(
    tmp_path: Path, mesh: Path, solver: FakeSolver
) -> None:
    """S3: one step in three at the cap of 150 is a failed run, and the manifest says so."""
    convergence = _run(tmp_path, mesh).convergence
    assert convergence is not None and (
        convergence["passed"],
        convergence["inner_iteration_cap"],
        convergence["fraction_of_steps_at_cap"],
    ) == (False, 150, pytest.approx(1 / 3))


def test_manifest_holds_the_wall_time(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S20: the time the run took."""
    assert _run(tmp_path, mesh).wall_time_s >= 0.0


def test_manifest_is_written_to_the_run_folder(
    tmp_path: Path, mesh: Path, solver: FakeSolver
) -> None:
    """S20: the manifest on disk is the manifest returned."""
    manifest = _run(tmp_path, mesh, mesh_record={"shape": "flat"})
    saved = json.loads((tmp_path / "run" / "manifest.json").read_text())
    assert (
        saved["mesh_size"]["marker_faces"],
        saved["convergence"]["steps"],
        saved["command"],
    ) == (
        {"fan_surface": 1, "farfield": 3},
        3,
        manifest.command,
    )


def test_failed_solver_raises(tmp_path: Path, mesh: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """S20: a run SU2 ended in error is not returned as a run."""
    monkeypatch.setattr(runner.subprocess, "run", FakeSolver(return_code=1, inner=()))
    with pytest.raises(SolverFailedError, match="return code 1"):
        _run(tmp_path, mesh)


def test_failed_solver_still_leaves_a_manifest(
    tmp_path: Path, mesh: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """S20: what a failed run left is recorded: no history, no convergence record."""
    monkeypatch.setattr(runner.subprocess, "run", FakeSolver(return_code=1, inner=()))
    with pytest.raises(SolverFailedError) as caught:
        _run(tmp_path, mesh)
    saved = json.loads((tmp_path / "run" / "manifest.json").read_text())
    assert (saved["return_code"], saved["history_file"], saved["convergence"]) == (
        caught.value.manifest.return_code,
        None,
        None,
    )


def test_run_folder_in_use_is_refused(tmp_path: Path, mesh: Path, solver: FakeSolver) -> None:
    """S20: a run never overwrites another run's record."""
    _run(tmp_path, mesh)
    with pytest.raises(FileExistsError, match="new folder"):
        _run(tmp_path, mesh)


def test_refused_run_does_not_start_the_solver(
    tmp_path: Path, mesh: Path, solver: FakeSolver
) -> None:
    """S20: nothing runs when the folder is in use."""
    _run(tmp_path, mesh)
    with pytest.raises(FileExistsError):
        _run(tmp_path, mesh)
    assert len(solver.calls) == 1


@pytest.mark.parametrize(
    "config_text", ["SOLVER= INC_NAVIER_STOKES\n", "MESH_FILENAME= ../elsewhere/fan.su2\n"]
)
def test_settings_must_name_the_mesh_as_a_bare_file(
    tmp_path: Path, mesh: Path, solver: FakeSolver, config_text: str
) -> None:
    """S20: the mesh the settings name is the copy in the run folder."""
    with pytest.raises(ValueError, match="bare file name"):
        _run(tmp_path, mesh, config_text=config_text)
