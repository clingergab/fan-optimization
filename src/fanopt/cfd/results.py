"""Read a swung-blade run and work out its numbers (ADR-0015 rows S3, S6, S8, S13a, S21).

Conventions, stated once. Forces are SU2's, in the room's frame, in newtons; moments are in
newton-metres about the pin (the mesh's origin), which travels with the mesh. The blade's angle is
theta(t) = A sin(2 pi pace t) about +y. Row k of the history (counted from 0) is computed with the
mesh at theta(k time steps) and moving at d(theta)/dt there: SU2 8.0.1 places the mesh at
TimeIter * dt before it solves the step. DOWN stroke: d(theta)/dt > 0, the tip moving towards -z.
UP stroke: d(theta)/dt < 0. A stroke is set by that sign, not by halves of the time. There is no
gravity in the run: "down" is this label.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from fanopt.cfd.configs import CONVERGENCE_START_ITERATION, PitchingCase

MAX_FRACTION_OF_STEPS_AT_CAP = 0.05
FIRST_DOWN_AND_UP_USED = 2

NOT_TOLD_APART = "not told apart"
FIRST_LARGER = "first larger"
SECOND_LARGER = "second larger"

_HISTORY_COLUMNS = ("Time_Iter", "Inner_Iter", "CFx", "CFy", "CFz", "CMx", "CMy", "CMz")


@dataclass(frozen=True)
class SwingMotion:
    """The swing a run was made with (ADR-0015 row S13); stored with its results."""

    swing_angle_rad: float
    pace_per_s: float
    steps_per_down_and_up: int
    axis_below_pin_m: float


@dataclass(frozen=True)
class RunHistory:
    """Per time step: force (N, room frame), moment about the pin (N m), inner iterations used."""

    force_n: NDArray[np.float64]
    moment_about_pin_nm: NDArray[np.float64]
    inner_iterations_used: NDArray[np.int64]


@dataclass(frozen=True)
class ConvergenceRecord:
    """ADR-0015 row S3: the inner iterations each step used, and whether the run may be used."""

    inner_iterations_used: NDArray[np.int64]
    inner_iteration_cap: int
    fraction_of_steps_at_cap: float
    median_inner_iterations: float
    typical_step_at_minimum: bool
    passed: bool


@dataclass(frozen=True)
class StrokeNumbers:
    """The three numbers of ADR-0015 row S21, in newtons and watts."""

    peak_force_across_face_n: float
    forward_push_n: float
    power_w: float


@dataclass(frozen=True)
class RunNumbers:
    """Row S21: the three numbers for the down stroke, the up stroke, and the two together."""

    down: StrokeNumbers
    up: StrokeNumbers
    together: StrokeNumbers


@dataclass(frozen=True)
class RunResults:
    """A converged run's numbers with the swing and the convergence record they came from."""

    motion: SwingMotion
    numbers: RunNumbers
    convergence: ConvergenceRecord
    first_down_and_up: int
    last_down_and_up: int


@dataclass(frozen=True)
class NumbersComparison:
    """Row S8, for each of the three numbers: NOT_TOLD_APART, FIRST_LARGER or SECOND_LARGER."""

    peak_force_across_face: str
    forward_push: str
    power: str


class FailedRunError(RuntimeError):
    """The run fails ADR-0015 row S3 and its numbers are not used. Carries the record."""

    def __init__(self, record: ConvergenceRecord) -> None:
        self.record = record
        super().__init__(
            f"run failed the convergence check of ADR-0015 row S3:"
            f" {record.fraction_of_steps_at_cap * 100:.1f} % of steps stopped at the cap of"
            f" {record.inner_iteration_cap} inner iterations"
            f" (limit {MAX_FRACTION_OF_STEPS_AT_CAP * 100:.0f} %);"
            f" the median step used {record.median_inner_iterations:g}"
            f" (the fewest the solver can use is {CONVERGENCE_START_ITERATION + 1})"
        )


def motion_of_case(case: PitchingCase) -> SwingMotion:
    """The swing of a rendered case, in the reader's terms."""
    return SwingMotion(
        swing_angle_rad=math.radians(case.swing_angle_deg),
        pace_per_s=case.pace_per_s,
        steps_per_down_and_up=case.steps_per_down_and_up,
        axis_below_pin_m=case.axis_below_pin_m,
    )


def read_history(path: Path) -> RunHistory:
    """Read SU2's history.csv of a run started from rest (not a restart)."""
    with open(path, encoding="utf-8") as handle:
        names = [name.strip().strip('"') for name in handle.readline().split(",")]
    missing = [name for name in _HISTORY_COLUMNS if name not in names]
    if missing:
        raise ValueError(f"{path} has no column {missing}")
    table = np.loadtxt(path, delimiter=",", skiprows=1, ndmin=2)
    if table.shape[0] == 0:
        raise ValueError(f"{path} holds no time steps")
    column = {name: table[:, names.index(name)] for name in _HISTORY_COLUMNS}
    if not np.array_equal(column["Time_Iter"], np.arange(table.shape[0])):
        raise ValueError(f"{path} does not count time steps 0, 1, 2, ...; a restart is not read")
    return RunHistory(
        force_n=np.column_stack([column["CFx"], column["CFy"], column["CFz"]]),
        moment_about_pin_nm=np.column_stack([column["CMx"], column["CMy"], column["CMz"]]),
        # SU2 writes the index of the step's last inner iteration, counted from zero.
        inner_iterations_used=column["Inner_Iter"].astype(np.int64) + 1,
    )


def convergence_record(
    inner_iterations_used: NDArray[np.int64], inner_iteration_cap: int
) -> ConvergenceRecord:
    """ADR-0015 row S3, over every step of the run.

    A step "at the cap" used every inner iteration allowed. The solver does not test convergence
    before iteration index CONV_STARTITER, so the fewest a step can use is that plus one; the
    typical (median) step "stops at the minimum" when it used no more than that.
    """
    used = np.asarray(inner_iterations_used, dtype=np.int64)
    if used.size == 0:
        raise ValueError("no time steps to check")
    fraction_at_cap = float(np.mean(used >= inner_iteration_cap))
    median = float(np.median(used))
    at_minimum = median <= CONVERGENCE_START_ITERATION + 1
    return ConvergenceRecord(
        inner_iterations_used=used,
        inner_iteration_cap=inner_iteration_cap,
        fraction_of_steps_at_cap=fraction_at_cap,
        median_inner_iterations=median,
        typical_step_at_minimum=at_minimum,
        passed=fraction_at_cap <= MAX_FRACTION_OF_STEPS_AT_CAP and not at_minimum,
    )


def blade_angle(motion: SwingMotion, steps: int) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """theta (rad) and d(theta)/dt (rad/s) at the first `steps` rows of a history."""
    rate_rad_s = 2.0 * math.pi * motion.pace_per_s
    time_s = np.arange(steps) / (motion.pace_per_s * motion.steps_per_down_and_up)
    return (
        motion.swing_angle_rad * np.sin(rate_rad_s * time_s),
        motion.swing_angle_rad * rate_rad_s * np.cos(rate_rad_s * time_s),
    )


def force_across_face_n(history: RunHistory, motion: SwingMotion) -> NDArray[np.float64]:
    """The force along the blade's own +z at every step: N = Fx sin(theta) + Fz cos(theta)."""
    theta, _ = blade_angle(motion, history.force_n.shape[0])
    return history.force_n[:, 0] * np.sin(theta) + history.force_n[:, 2] * np.cos(theta)


def power_into_air_w(history: RunHistory, motion: SwingMotion) -> NDArray[np.float64]:
    """Power the hand puts into the air at every step: minus the moment about the axis times rate.

    The moment about the turning axis is CMy - d * N for an axis a distance d below the pin.
    """
    _, rate = blade_angle(motion, history.force_n.shape[0])
    across_n = force_across_face_n(history, motion)
    moment_about_axis_nm = history.moment_about_pin_nm[:, 1] - motion.axis_below_pin_m * across_n
    return -moment_about_axis_nm * rate


def _stroke_numbers(
    across_n: NDArray[np.float64],
    force_x_n: NDArray[np.float64],
    power_w: NDArray[np.float64],
    weight: NDArray[np.float64],
) -> StrokeNumbers:
    return StrokeNumbers(
        peak_force_across_face_n=float(np.abs(across_n[weight > 0]).max()),
        forward_push_n=-float((weight * force_x_n).sum() / weight.sum()),
        power_w=float((weight * power_w).sum() / weight.sum()),
    )


def numbers_without_convergence_check(
    history: RunHistory,
    motion: SwingMotion,
    first_down_and_up: int = FIRST_DOWN_AND_UP_USED,
    last_down_and_up: int | None = None,
) -> RunNumbers:
    """The numbers of row S21 over whole down-and-ups, counted from 1, WITHOUT the check of row S3.

    For diagnosis and for checks of this reader; `run_results` is the route to numbers that are
    used. Nothing is read from the first down-and-up (row S6). A step at which the blade is at
    rest at the end of a stroke counts half to each stroke.
    """
    steps_each = motion.steps_per_down_and_up
    complete = history.force_n.shape[0] // steps_each
    last = complete if last_down_and_up is None else last_down_and_up
    if first_down_and_up < FIRST_DOWN_AND_UP_USED:
        raise ValueError(
            f"results are taken from down-and-up {FIRST_DOWN_AND_UP_USED} onwards (ADR-0015 S6)"
        )
    if last < first_down_and_up or last > complete:
        raise ValueError(
            f"the history holds {complete} whole down-and-ups;"
            f" cannot read {first_down_and_up} to {last}"
        )
    rows = slice((first_down_and_up - 1) * steps_each, last * steps_each)
    _, rate = blade_angle(motion, history.force_n.shape[0])
    rate = rate[rows]
    across = force_across_face_n(history, motion)[rows]
    power = power_into_air_w(history, motion)[rows]
    force_x = history.force_n[rows, 0]
    at_rest = 1e-9 * np.abs(rate).max()
    down = np.where(rate > at_rest, 1.0, np.where(rate < -at_rest, 0.0, 0.5))
    return RunNumbers(
        down=_stroke_numbers(across, force_x, power, down),
        up=_stroke_numbers(across, force_x, power, 1.0 - down),
        together=_stroke_numbers(across, force_x, power, np.ones_like(down)),
    )


def run_results(history: RunHistory, motion: SwingMotion, inner_iteration_cap: int) -> RunResults:
    """A run's numbers (rows S6, S21). Raises FailedRunError if the run fails row S3."""
    record = convergence_record(history.inner_iterations_used, inner_iteration_cap)
    if not record.passed:
        raise FailedRunError(record)
    numbers = numbers_without_convergence_check(history, motion)
    return RunResults(
        motion=motion,
        numbers=numbers,
        convergence=record,
        first_down_and_up=FIRST_DOWN_AND_UP_USED,
        last_down_and_up=history.force_n.shape[0] // motion.steps_per_down_and_up,
    )


def scale_force_to_pace(force_n: float, pace_from_per_s: float, pace_to_per_s: float) -> float:
    """A force at another pace (row S13a): forces go with the square of the pace."""
    return force_n * (pace_to_per_s / pace_from_per_s) ** 2


def scale_power_to_pace(power_w: float, pace_from_per_s: float, pace_to_per_s: float) -> float:
    """A power at another pace (row S13a): power goes with the cube of the pace."""
    return power_w * (pace_to_per_s / pace_from_per_s) ** 3


def _stroke_at_pace(numbers: StrokeNumbers, pace_from: float, pace_to: float) -> StrokeNumbers:
    return StrokeNumbers(
        peak_force_across_face_n=scale_force_to_pace(
            numbers.peak_force_across_face_n, pace_from, pace_to
        ),
        forward_push_n=scale_force_to_pace(numbers.forward_push_n, pace_from, pace_to),
        power_w=scale_power_to_pace(numbers.power_w, pace_from, pace_to),
    )


def results_at_pace(results: RunResults, pace_per_s: float) -> RunResults:
    """A run's results worked out for another pace, same swing angle and axis (row S13a)."""
    if not (math.isfinite(pace_per_s) and pace_per_s > 0):
        raise ValueError(f"pace_per_s must be a positive number, got {pace_per_s!r}")
    pace_from = results.motion.pace_per_s
    return replace(
        results,
        motion=replace(results.motion, pace_per_s=pace_per_s),
        numbers=RunNumbers(
            down=_stroke_at_pace(results.numbers.down, pace_from, pace_per_s),
            up=_stroke_at_pace(results.numbers.up, pace_from, pace_per_s),
            together=_stroke_at_pace(results.numbers.together, pace_from, pace_per_s),
        ),
    )


def compare_values(first: float, second: float, mesh_error_fraction: float) -> str:
    """Row S8: two values that differ by less than the measured mesh error are not told apart.

    The mesh error is a fraction of a value (0.05 for 5 %), taken of the larger of the two.
    """
    if not (math.isfinite(mesh_error_fraction) and mesh_error_fraction >= 0):
        raise ValueError(f"mesh_error_fraction must be zero or more, got {mesh_error_fraction!r}")
    if first == second or abs(first - second) < mesh_error_fraction * max(abs(first), abs(second)):
        return NOT_TOLD_APART
    return FIRST_LARGER if first > second else SECOND_LARGER


def compare_numbers(
    first: StrokeNumbers, second: StrokeNumbers, mesh_error_fraction: float
) -> NumbersComparison:
    """Row S8 for each of the three numbers of two designs run on the same mesh recipe."""
    return NumbersComparison(
        peak_force_across_face=compare_values(
            first.peak_force_across_face_n, second.peak_force_across_face_n, mesh_error_fraction
        ),
        forward_push=compare_values(
            first.forward_push_n, second.forward_push_n, mesh_error_fraction
        ),
        power=compare_values(first.power_w, second.power_w, mesh_error_fraction),
    )
