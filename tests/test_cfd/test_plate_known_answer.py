"""ADR-0015 row S17: the oscillating plate, run in full and compared with the published experiment.

A 2D SOLVER CHECK (row S12), not design data. It takes hours, so it is marked slow and is skipped
unless FANOPT_RUN_SLOW=1 and SU2 is installed (tests/test_cfd/su2_env.py); it is run on request
and before any campaign. To keep the run folder, give pytest a --basetemp.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
    pytest.skip("gmsh not installed", allow_module_level=True)

from fanopt.cfd.configs import SPIKE_WORKING_TURBULENCE_MODEL, render_plunging_check_case_2d
from fanopt.cfd.plate_check import (
    PLATE_WIDTH_M,
    PlateCoefficients,
    fit_plate_coefficients,
    plate_check_case,
    within_published,
)
from fanopt.cfd.plate_mesh import build_plate_mesh
from fanopt.cfd.results import read_history
from fanopt.cfd.runner import RunManifest, run_case
from tests.test_cfd.su2_env import MPIRUN_PATH, RUN_SLOW, SU2_CFD_PATH, SU2_PROCESSES

if not RUN_SLOW or SU2_CFD_PATH is None:  # pragma: no cover - env-dependent
    pytest.skip(
        "the full plate run is made on request (FANOPT_RUN_SLOW=1)", allow_module_level=True
    )

pytestmark = pytest.mark.slow

assert SU2_CFD_PATH is not None  # for the type checker, which does not know pytest.skip
SOLVER: Path = SU2_CFD_PATH

CASE = plate_check_case("plate.su2", 200, SPIKE_WORKING_TURBULENCE_MODEL)


@pytest.fixture(scope="module")
def plate_run(tmp_path_factory: pytest.TempPathFactory) -> tuple[RunManifest, PlateCoefficients]:
    folder = tmp_path_factory.mktemp("plate_known_answer")
    record = build_plate_mesh(folder / "plate_fine.su2")
    manifest = run_case(
        folder / "run",
        render_plunging_check_case_2d(CASE),
        folder / "plate_fine.su2",
        SOLVER,
        SU2_PROCESSES,
        MPIRUN_PATH,
        mesh_record=record,
    )
    history = read_history(folder / "run" / "history.csv")
    coefficients = fit_plate_coefficients(
        history.force_n[:, 0], CASE.steps_per_cycle, CASE.amplitude_m, CASE.period_s, PLATE_WIDTH_M
    )
    print(f"\nplate run in {folder / 'run'}: {coefficients}, {manifest.wall_time_s:.0f} s")
    return manifest, coefficients


def test_plate_drag_is_within_15_percent_of_published(
    plate_run: tuple[RunManifest, PlateCoefficients],
) -> None:
    """S17: the drag coefficient is within 15 % of Keulegan and Carpenter's."""
    assert within_published(plate_run[1])[0], plate_run[1]


def test_plate_added_mass_is_within_25_percent_of_published(
    plate_run: tuple[RunManifest, PlateCoefficients],
) -> None:
    """S17: the added-mass coefficient is within 25 % of Keulegan and Carpenter's."""
    assert within_published(plate_run[1])[1], plate_run[1]


def test_plate_run_passes_the_convergence_check(
    plate_run: tuple[RunManifest, PlateCoefficients],
) -> None:
    """S3: the check run is itself a run, and must not be a failed one."""
    convergence = plate_run[0].convergence or {}
    assert convergence.get("passed"), {
        k: v for k, v in convergence.items() if k != "inner_iterations_used"
    }
