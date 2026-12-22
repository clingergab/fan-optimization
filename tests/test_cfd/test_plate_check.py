"""Tests for fanopt.cfd.plate_check: the fit behind ADR-0015 row S17's known-answer check.

A 2D solver check (row S12), not design data. Each docstring names the row it protects
(CLAUDE.md 5.4, point 9). The saved run is described in tests/test_cfd/data/README.md.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from fanopt.cfd.configs import (
    AIR_DENSITY_KG_M3,
    INNER_ITERATION_CAP,
    SPIKE_WORKING_TURBULENCE_MODEL,
    STEPS_PER_DOWN_AND_UP,
    read_settings,
    render_plunging_check_case_2d,
)
from fanopt.cfd.plate_check import (
    ADDED_MASS_TOLERANCE_FRACTION,
    DRAG_TOLERANCE_FRACTION,
    PLATE_PERIOD_S,
    PLATE_WIDTH_M,
    PUBLISHED_ADDED_MASS_COEFFICIENT,
    PUBLISHED_DRAG_COEFFICIENT,
    PlateCoefficients,
    fit_plate_coefficients,
    plate_amplitude_m,
    plate_check_case,
    within_published,
)

DATA = Path(__file__).parent / "data"
AMPLITUDE_M = plate_amplitude_m(10.0, PLATE_WIDTH_M)
CASE = plate_check_case("plate.su2", 200, SPIKE_WORKING_TURBULENCE_MODEL)


def _morison_force(drag: float, added_mass: float, cycles: int = 4) -> np.ndarray:
    """The model's force on a plate with these coefficients, at SU2's steps (U = -U_m cos wt)."""
    rate = 2.0 * math.pi / PLATE_PERIOD_S
    time = np.arange(cycles * 200) * PLATE_PERIOD_S / 200
    speed = -AMPLITUDE_M * rate * np.cos(rate * time)
    acceleration = AMPLITUDE_M * rate**2 * np.sin(rate * time)
    return (
        -0.5 * AIR_DENSITY_KG_M3 * PLATE_WIDTH_M * drag * np.abs(speed) * speed
        - added_mass * AIR_DENSITY_KG_M3 * math.pi * PLATE_WIDTH_M**2 / 4 * acceleration
    )


def _saved_force() -> np.ndarray:
    path = DATA / "plate_kc10_fine_mesh_history.csv"
    with open(path, encoding="utf-8") as handle:
        names = [name.strip().strip('"') for name in handle.readline().split(",")]
    return np.loadtxt(path, delimiter=",", skiprows=1)[:, names.index("CFx")]


def _fit(force: np.ndarray, first_cycle: int = 2) -> PlateCoefficients:
    return fit_plate_coefficients(
        force, 200, AMPLITUDE_M, PLATE_PERIOD_S, PLATE_WIDTH_M, first_cycle
    )


def test_amplitude_follows_from_the_keulegan_carpenter_number() -> None:
    """S17: KC = 2 pi A / D, so KC 10 on a 40 mm plate is 63.66 mm each way."""
    assert pytest.approx(0.0636620, rel=1e-5) == AMPLITUDE_M


def test_fit_recovers_a_known_drag_coefficient() -> None:
    """S17: a force built from the model with drag 4.61 is fitted back to 4.61."""
    assert _fit(_morison_force(4.61, 2.165)).drag_coefficient == pytest.approx(4.61, rel=1e-3)


def test_fit_recovers_a_known_added_mass_coefficient() -> None:
    """S17: and added mass 2.165 back to 2.165."""
    assert _fit(_morison_force(4.61, 2.165)).added_mass_coefficient == pytest.approx(2.165)


def test_fit_keeps_drag_and_added_mass_apart() -> None:
    """S17: a force with no drag part gives no drag."""
    assert _fit(_morison_force(0.0, 2.0)).drag_coefficient == pytest.approx(0.0, abs=1e-9)


def test_fit_counts_the_cycles_it_used() -> None:
    """S6: four cycles, the first unused."""
    assert _fit(_morison_force(4.0, 2.0)).cycles_used == 3


def test_fit_of_repeating_cycles_has_no_scatter() -> None:
    """S17: the standard errors measure cycle-to-cycle scatter; identical cycles have none."""
    fitted = _fit(_morison_force(4.0, 2.0))
    assert (fitted.drag_standard_error, fitted.added_mass_standard_error) == pytest.approx(
        (0.0, 0.0), abs=1e-9
    )


def test_fit_never_uses_the_first_cycle() -> None:
    """S6: the first cycle starts from still fluid."""
    with pytest.raises(ValueError, match="S6"):
        _fit(_morison_force(4.0, 2.0), first_cycle=1)


def test_fit_needs_the_cycle_it_starts_from() -> None:
    """S6: a history of one cycle cannot be fitted."""
    with pytest.raises(ValueError, match="whole cycles"):
        _fit(_morison_force(4.0, 2.0, cycles=1))


def test_saved_fine_mesh_run_drag() -> None:
    """S17: the spike's saved fine-mesh run, cycles 2 to 12: drag 4.63 (published 4.61)."""
    assert _fit(_saved_force()).drag_coefficient == pytest.approx(4.63, abs=0.01)


def test_saved_fine_mesh_run_added_mass() -> None:
    """S17: and added mass 2.19 (published 2.08 and 2.25)."""
    assert _fit(_saved_force()).added_mass_coefficient == pytest.approx(2.19, abs=0.01)


def test_saved_fine_mesh_run_is_near_the_spikes_own_figures() -> None:
    """S17: cycles 3 to 12 give 4.59 and 1.98; the spike, one time step late, 4.66 and 1.85."""
    fitted = _fit(_saved_force(), first_cycle=3)
    assert (fitted.drag_coefficient, fitted.added_mass_coefficient) == pytest.approx(
        (4.66, 1.85), rel=0.08
    )


def test_saved_fine_mesh_run_is_within_the_published_tolerances() -> None:
    """S17: drag within 15 % and added mass within 25 % of the published values."""
    assert within_published(_fit(_saved_force())) == (True, True)


def test_drag_outside_tolerance_is_reported() -> None:
    """S17: 16 % off on drag fails the drag half only."""
    off = PlateCoefficients(PUBLISHED_DRAG_COEFFICIENT * 1.16, 2.165, 10, 0.0, 0.0)
    assert within_published(off) == (False, True)


def test_added_mass_outside_tolerance_is_reported() -> None:
    """S17: 26 % off on added mass fails the added-mass half only."""
    off = PlateCoefficients(4.61, PUBLISHED_ADDED_MASS_COEFFICIENT * 0.74, 10, 0.0, 0.0)
    assert within_published(off) == (True, False)


def test_tolerances_are_the_decided_ones() -> None:
    """S17: 15 % on drag and 25 % on added mass."""
    assert (DRAG_TOLERANCE_FRACTION, ADDED_MASS_TOLERANCE_FRACTION) == (0.15, 0.25)


def test_published_values() -> None:
    """S17: Keulegan and Carpenter's plate near KC 10, as the ADR quotes them."""
    assert (
        4.61,
        pytest.approx((2.08 + 2.25) / 2),
    ) == (PUBLISHED_DRAG_COEFFICIENT, PUBLISHED_ADDED_MASS_COEFFICIENT)


def test_plate_case_uses_the_design_runs_step_and_cap() -> None:
    """S3, S4 and S17: the check runs with the settings the design runs use."""
    assert (CASE.steps_per_cycle, CASE.inner_iteration_cap) == (
        STEPS_PER_DOWN_AND_UP,
        INNER_ITERATION_CAP,
    )


def test_plate_case_renders_the_plates_travel() -> None:
    """S17: the rendered case moves the plate 63.66 mm each way."""
    settings = read_settings(render_plunging_check_case_2d(CASE))
    assert float(settings["PLUNGING_AMPL"].split()[0]) == pytest.approx(AMPLITUDE_M)


def test_plate_case_runs_twelve_cycles() -> None:
    """S17: twelve cycles, as the spike's fine-mesh run."""
    assert int(read_settings(render_plunging_check_case_2d(CASE))["TIME_ITER"]) == 2400
