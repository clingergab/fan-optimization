"""The oscillating-plate known-answer check of ADR-0015 row S17. A 2D SOLVER CHECK, not design data.

A thin flat plate moved to and fro across its own plane in still air, compared with the measurements
of Keulegan and Carpenter (1958, J. Res. NBS 60, table 4). Row S12: 2D is used here and only here.
The force per metre of span on the moving plate is modelled as
F = -0.5 rho D C_d |U| U - C_a rho (pi D^2 / 4) dU/dt, with U the plate's velocity.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from fanopt.cfd.configs import AIR_DENSITY_KG_M3, PlungingCheckCase2D

PLATE_WIDTH_M = 0.04
PLATE_THICKNESS_M = 0.002
PLATE_PERIOD_S = 0.5
PLATE_KEULEGAN_CARPENTER_NUMBER = 10.0
PLATE_CYCLES = 12
PLATE_WALL_MARKER = "plate"
PLATE_FARFIELD_MARKER = "farfield"

# Keulegan and Carpenter's plate at KC 10.3 (drag) and the middle of KC 10.3 and 10.5 (added mass,
# 2.08 and 2.25), as quoted in spikes/2026-12-solver-go-no-go/README.md.
PUBLISHED_DRAG_COEFFICIENT = 4.61
PUBLISHED_ADDED_MASS_COEFFICIENT = 2.165
DRAG_TOLERANCE_FRACTION = 0.15
ADDED_MASS_TOLERANCE_FRACTION = 0.25

FIRST_CYCLE_USED = 2


@dataclass(frozen=True)
class PlateCoefficients:
    """Drag and added-mass coefficients (no units), averaged over `cycles_used` cycles."""

    drag_coefficient: float
    added_mass_coefficient: float
    cycles_used: int
    drag_standard_error: float
    added_mass_standard_error: float


def plate_amplitude_m(keulegan_carpenter_number: float, plate_width_m: float) -> float:
    """The travel each way: KC = 2 pi A / D."""
    return keulegan_carpenter_number * plate_width_m / (2.0 * math.pi)


def plate_check_case(
    mesh_filename: str, surface_output_every_steps: int, turbulence_model: str
) -> PlungingCheckCase2D:
    """The case of row S17: the spike's plate at KC 10, with this module's solver settings."""
    return PlungingCheckCase2D(
        mesh_filename=mesh_filename,
        amplitude_m=plate_amplitude_m(PLATE_KEULEGAN_CARPENTER_NUMBER, PLATE_WIDTH_M),
        period_s=PLATE_PERIOD_S,
        cycles=PLATE_CYCLES,
        wall_marker=PLATE_WALL_MARKER,
        farfield_marker=PLATE_FARFIELD_MARKER,
        surface_output_every_steps=surface_output_every_steps,
        turbulence_model=turbulence_model,
    )


def fit_plate_coefficients(
    force_x_n_per_m: NDArray[np.float64],
    steps_per_cycle: int,
    amplitude_m: float,
    period_s: float,
    plate_width_m: float,
    first_cycle: int = FIRST_CYCLE_USED,
) -> PlateCoefficients:
    """Fourier averages of the two coefficients, cycle by cycle, as Keulegan and Carpenter took them.

    Cycles are counted from 1 and the first is never used (row S6). SU2's plunging motion gives the
    plate the velocity U = -U_m cos(w t); row k of the history (from 0) is at k time steps.
    """
    if first_cycle < FIRST_CYCLE_USED:
        raise ValueError(f"cycles are used from cycle {FIRST_CYCLE_USED} onwards (ADR-0015 S6)")
    cycles = len(force_x_n_per_m) // steps_per_cycle
    if cycles < first_cycle:
        raise ValueError(f"the history holds {cycles} whole cycles; cycle {first_cycle} is needed")
    rate_rad_s = 2.0 * math.pi / period_s
    peak_speed_m_s = amplitude_m * rate_rad_s
    phase = rate_rad_s * np.arange(cycles * steps_per_cycle) * period_s / steps_per_cycle
    force = np.asarray(force_x_n_per_m, dtype=np.float64)[: cycles * steps_per_cycle]
    step = 2.0 * math.pi / steps_per_cycle
    drag_scale = 0.5 * AIR_DENSITY_KG_M3 * plate_width_m * peak_speed_m_s**2
    inertia_scale = (
        AIR_DENSITY_KG_M3 * math.pi * plate_width_m**2 / 4.0 * peak_speed_m_s * rate_rad_s
    )
    in_step_with_speed = (force * np.cos(phase)).reshape(cycles, steps_per_cycle).sum(axis=1)
    in_step_with_travel = (force * np.sin(phase)).reshape(cycles, steps_per_cycle).sum(axis=1)
    drag = (3.0 / 8.0) * in_step_with_speed[first_cycle - 1 :] * step / drag_scale
    added_mass = -in_step_with_travel[first_cycle - 1 :] * step / (math.pi * inertia_scale)
    used = len(drag)
    return PlateCoefficients(
        drag_coefficient=float(drag.mean()),
        added_mass_coefficient=float(added_mass.mean()),
        cycles_used=used,
        drag_standard_error=float(drag.std() / math.sqrt(used)),
        added_mass_standard_error=float(added_mass.std() / math.sqrt(used)),
    )


def within_published(coefficients: PlateCoefficients) -> tuple[bool, bool]:
    """Row S17: (drag within 15 % of the published value, added mass within 25 %)."""
    drag_off = abs(coefficients.drag_coefficient / PUBLISHED_DRAG_COEFFICIENT - 1.0)
    added_mass_off = abs(
        coefficients.added_mass_coefficient / PUBLISHED_ADDED_MASS_COEFFICIENT - 1.0
    )
    return drag_off <= DRAG_TOLERANCE_FRACTION, added_mass_off <= ADDED_MASS_TOLERANCE_FRACTION
