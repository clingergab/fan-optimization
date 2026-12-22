"""Tests for fanopt.cfd.results on made-up histories with exact answers.

They protect ADR-0015 rows S2, S3, S6, S8, S13a, S18 and S21; each docstring names its row
(CLAUDE.md 5.4, point 9). The made-up blade feels a force across its face of c * d(theta)/dt, acting
a distance ARM_M from the pin, and a steady force along -x: every number then has a formula.
"""

from __future__ import annotations

import dataclasses
import math
from pathlib import Path

import numpy as np
import pytest

from fanopt.cfd.configs import SPIKE_WORKING_TURBULENCE_MODEL, PitchingCase
from fanopt.cfd.results import (
    FIRST_LARGER,
    NOT_TOLD_APART,
    SECOND_LARGER,
    FailedRunError,
    RunHistory,
    StrokeNumbers,
    SwingMotion,
    blade_angle,
    compare_numbers,
    compare_values,
    convergence_record,
    force_across_face_n,
    motion_of_case,
    numbers_without_convergence_check,
    power_into_air_w,
    read_history,
    results_at_pace,
    run_results,
    scale_force_to_pace,
    scale_power_to_pace,
)

MOTION = SwingMotion(
    swing_angle_rad=math.radians(40.0),
    pace_per_s=2.0,
    steps_per_down_and_up=200,
    axis_below_pin_m=0.1,
)
ARM_M = 0.15
DOWN_N_S = 2.0e-3
UP_N_S = 1.0e-3
PUSH_N = 3.0e-3
PEAK_RATE_RAD_S = math.radians(40.0) * 2.0 * math.pi * 2.0
HEADER = '"Time_Iter","Outer_Iter","Inner_Iter", "CMx" , "CMy" , "CMz" , "CFx" , "CFy" , "CFz" '


def _history(
    down_and_ups: int = 3,
    used: int = 40,
    first_down_and_up_factor: float = 1.0,
    push_n: float = PUSH_N,
) -> RunHistory:
    steps = down_and_ups * MOTION.steps_per_down_and_up
    theta, rate = blade_angle(MOTION, steps)
    across = np.where(rate > 0, DOWN_N_S, UP_N_S) * rate
    across[: MOTION.steps_per_down_and_up] *= first_down_and_up_factor
    force = np.column_stack(
        [across * np.sin(theta) - push_n, np.zeros(steps), across * np.cos(theta)]
    )
    moment = np.column_stack([np.zeros(steps), -ARM_M * across, np.zeros(steps)])
    return RunHistory(force, moment, np.full(steps, used, dtype=np.int64))


def _write(path: Path, rows: list[str], header: str = HEADER) -> Path:
    path.write_text("\n".join([header, *rows]) + "\n")
    return path


def _row(step: int, inner: int = 30) -> str:
    return f"{step}, 0, {inner}, 1e-6, -2e-3, 3e-6, 4e-3, 5e-6, -6e-3"


def test_read_history_force_is_in_newtons_by_axis(tmp_path: Path) -> None:
    """S2 and S18: the force read is CFx, CFy, CFz, held under a name that carries its unit."""
    history = read_history(_write(tmp_path / "history.csv", [_row(0), _row(1)]))
    assert history.force_n[1] == pytest.approx([4e-3, 5e-6, -6e-3])


def test_read_history_moment_is_about_the_pin(tmp_path: Path) -> None:
    """S2 and S18: the moment read is CMx, CMy, CMz, in N m."""
    history = read_history(_write(tmp_path / "history.csv", [_row(0), _row(1)]))
    assert history.moment_about_pin_nm[0] == pytest.approx([1e-6, -2e-3, 3e-6])


def test_read_history_counts_inner_iterations_from_one(tmp_path: Path) -> None:
    """S3: SU2 writes the last inner iteration's index from zero; one more were used."""
    history = read_history(_write(tmp_path / "history.csv", [_row(0, 30), _row(1, 149)]))
    assert history.inner_iterations_used.tolist() == [31, 150]


def test_read_history_reads_a_single_step(tmp_path: Path) -> None:
    """S20: a run of one step is still read as a table."""
    assert read_history(_write(tmp_path / "history.csv", [_row(0)])).force_n.shape == (1, 3)


def test_read_history_refuses_a_missing_column(tmp_path: Path) -> None:
    """S20: a history without the moment is not a record of the run."""
    path = _write(tmp_path / "history.csv", ["0, 0, 30"], '"Time_Iter","Outer_Iter","Inner_Iter"')
    with pytest.raises(ValueError, match="CFx"):
        read_history(path)


def test_read_history_refuses_an_empty_run(tmp_path: Path) -> None:
    """S20: a header with no steps is not a run."""
    with pytest.warns(UserWarning), pytest.raises(ValueError, match="no time steps"):
        read_history(_write(tmp_path / "history.csv", []))


def test_read_history_refuses_a_restart(tmp_path: Path) -> None:
    """S6: rows are placed in time by their count from the start; a restart would be misplaced."""
    with pytest.raises(ValueError, match="restart"):
        read_history(_write(tmp_path / "history.csv", [_row(400), _row(401)]))


def test_units_are_in_every_result_name() -> None:
    """S18: every result carries its unit."""
    fields = [f.name for f in dataclasses.fields(StrokeNumbers)]
    assert fields == ["peak_force_across_face_n", "forward_push_n", "power_w"]


def test_motion_of_case_turns_degrees_into_radians() -> None:
    """S13: the swing stored with a result is the one the run was given."""
    case = PitchingCase(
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
    assert motion_of_case(case) == MOTION


def test_angle_starts_flat() -> None:
    """S13: row 0 is computed with the mesh at time zero, where the blade is flat."""
    assert blade_angle(MOTION, 1)[0][0] == pytest.approx(0.0)


def test_angle_peaks_a_quarter_of_the_way_through() -> None:
    """S13: the swing reaches its angle each way after a quarter of a down-and-up, row 50."""
    assert blade_angle(MOTION, 51)[0][50] == pytest.approx(math.radians(40.0))


def test_rate_at_the_start_is_the_peak_rate() -> None:
    """S13: d(theta)/dt at row 0 is the angle times 2 pi times the pace."""
    assert blade_angle(MOTION, 1)[1][0] == pytest.approx(PEAK_RATE_RAD_S)


def test_force_across_face_is_recovered_from_room_forces() -> None:
    """S21: N = Fx sin(theta) + Fz cos(theta), with the steady axial force projected in."""
    theta, rate = blade_angle(MOTION, 600)
    expected = np.where(rate > 0, DOWN_N_S, UP_N_S) * rate - PUSH_N * np.sin(theta)
    assert force_across_face_n(_history(), MOTION) == pytest.approx(expected, abs=1e-12)


def test_power_uses_the_moment_about_the_axis() -> None:
    """S21 and S14: at row 0 the power is c * rate^2 * (arm + axis distance below the pin)."""
    expected = DOWN_N_S * PEAK_RATE_RAD_S**2 * (ARM_M + 0.1)
    assert power_into_air_w(_history(), MOTION)[0] == pytest.approx(expected)


def test_down_stroke_power() -> None:
    """S21: mean power on the down stroke is c_down * (arm + d) * peak rate^2 / 2."""
    numbers = numbers_without_convergence_check(_history(), MOTION)
    expected = DOWN_N_S * (ARM_M + 0.1) * PEAK_RATE_RAD_S**2 / 2
    assert numbers.down.power_w == pytest.approx(expected)


def test_up_stroke_power() -> None:
    """S21: the up stroke is the half with d(theta)/dt < 0, with its own coefficient."""
    numbers = numbers_without_convergence_check(_history(), MOTION)
    expected = UP_N_S * (ARM_M + 0.1) * PEAK_RATE_RAD_S**2 / 2
    assert numbers.up.power_w == pytest.approx(expected)


def test_power_together_is_the_mean_of_the_strokes() -> None:
    """S21: the strokes last equally long, so the two together average them."""
    numbers = numbers_without_convergence_check(_history(), MOTION)
    assert numbers.together.power_w == pytest.approx(
        (numbers.down.power_w + numbers.up.power_w) / 2
    )


def test_down_stroke_peak_force() -> None:
    """S21: the peak force across the face on the down stroke is c_down times the peak rate."""
    numbers = numbers_without_convergence_check(_history(push_n=0.0), MOTION)
    assert numbers.down.peak_force_across_face_n == pytest.approx(DOWN_N_S * PEAK_RATE_RAD_S)


def test_up_stroke_peak_force() -> None:
    """S21: the up stroke's peak is a size, reported positive."""
    numbers = numbers_without_convergence_check(_history(push_n=0.0), MOTION)
    assert numbers.up.peak_force_across_face_n == pytest.approx(UP_N_S * PEAK_RATE_RAD_S)


def test_peak_together_is_the_larger_stroke() -> None:
    """S21: the peak over both strokes is the larger of the two."""
    numbers = numbers_without_convergence_check(_history(), MOTION)
    assert numbers.together.peak_force_across_face_n == pytest.approx(
        numbers.down.peak_force_across_face_n
    )


def test_forward_push_together() -> None:
    """S21: the forward push is minus the mean of Fx; the swinging part averages to nothing."""
    numbers = numbers_without_convergence_check(_history(), MOTION)
    assert numbers.together.forward_push_n == pytest.approx(PUSH_N, abs=1e-9)


def test_stroke_is_set_by_direction_not_by_halves_of_time() -> None:
    """S21: a push made only while d(theta)/dt > 0 is all on the down stroke.

    Split by halves of the time, each half would show half of it (the spike's first reading of
    the bent-tip run made that mistake).
    """
    _, rate = blade_angle(MOTION, 400)
    force = np.column_stack([np.where(rate > 1e-9, -PUSH_N, 0.0), np.zeros(400), np.zeros(400)])
    history = RunHistory(force, np.zeros((400, 3)), np.full(400, 40, dtype=np.int64))
    numbers = numbers_without_convergence_check(history, MOTION)
    assert (numbers.down.forward_push_n, numbers.up.forward_push_n) == pytest.approx(
        (PUSH_N, 0.0), abs=0.011 * PUSH_N
    )


def test_first_down_and_up_is_not_used() -> None:
    """S6: a first down-and-up ten times as strong changes nothing in the result."""
    plain = numbers_without_convergence_check(_history(), MOTION)
    assert numbers_without_convergence_check(
        _history(first_down_and_up_factor=10.0), MOTION
    ) == pytest.approx(plain)


def test_first_down_and_up_cannot_be_asked_for() -> None:
    """S6: results are taken from the second down-and-up onwards."""
    with pytest.raises(ValueError, match="S6"):
        numbers_without_convergence_check(_history(), MOTION, first_down_and_up=1)


def test_a_single_later_down_and_up_can_be_read() -> None:
    """S18: successive down-and-ups can be read one at a time to see that they repeat."""
    second = numbers_without_convergence_check(_history(), MOTION, 2, 2)
    assert numbers_without_convergence_check(_history(), MOTION, 3, 3).together.power_w == (
        pytest.approx(second.together.power_w)
    )


@pytest.mark.parametrize(("first", "last"), [(2, 4), (3, 2)])
def test_down_and_ups_not_in_the_history_are_refused(first: int, last: int) -> None:
    """S6: a down-and-up that was not run, or a range that ends before it starts, is an error."""
    with pytest.raises(ValueError, match="whole down-and-ups"):
        numbers_without_convergence_check(_history(), MOTION, first, last)


def test_one_down_and_up_is_not_enough() -> None:
    """S6: a run of one down-and-up has no result."""
    with pytest.raises(ValueError, match="1 whole down-and-ups"):
        numbers_without_convergence_check(_history(down_and_ups=1), MOTION)


def test_convergence_record_keeps_every_step() -> None:
    """S3: the record holds the inner iterations of every step."""
    used = np.array([40, 60, 150, 35])
    assert convergence_record(used, 150).inner_iterations_used.tolist() == [40, 60, 150, 35]


def test_convergence_fraction_at_cap() -> None:
    """S3: the share of steps that used every inner iteration allowed."""
    used = np.array([150] * 3 + [40] * 17)
    assert convergence_record(used, 150).fraction_of_steps_at_cap == pytest.approx(0.15)


def test_convergence_median() -> None:
    """S3: the typical step is the median step."""
    assert convergence_record(np.array([10, 40, 150]), 150).median_inner_iterations == 40.0


def test_run_with_exactly_five_percent_at_cap_passes() -> None:
    """S3: "more than 5 %" fails; 5 % does not."""
    assert convergence_record(np.array([150] * 5 + [40] * 95), 150).passed


def test_run_with_more_than_five_percent_at_cap_fails() -> None:
    """S3: more than 5 % of steps at the cap marks the run failed."""
    assert not convergence_record(np.array([150] * 6 + [40] * 94), 150).passed


def test_run_whose_typical_step_stops_at_the_minimum_fails() -> None:
    """S3: V1's fault; the fewest SU2 can use here is CONV_STARTITER + 1 = 4."""
    assert not convergence_record(np.array([4, 4, 4, 30]), 150).passed


def test_minimum_flag_is_recorded() -> None:
    """S3: the record says why the run failed."""
    assert convergence_record(np.array([4, 4, 4, 30]), 150).typical_step_at_minimum


def test_run_one_iteration_above_the_minimum_passes() -> None:
    """S3: a typical step of five inner iterations is not "at the minimum"."""
    assert convergence_record(np.array([5, 5, 5]), 150).passed


def test_convergence_of_no_steps_is_refused() -> None:
    """S3: a verdict needs steps."""
    with pytest.raises(ValueError, match="no time steps"):
        convergence_record(np.array([], dtype=np.int64), 150)


def test_run_results_of_a_converged_run() -> None:
    """S3, S6, S21: a converged run's results are the numbers from the second down-and-up on."""
    results = run_results(_history(), MOTION, 150)
    assert results.numbers == numbers_without_convergence_check(_history(), MOTION)


def test_run_results_store_the_swing() -> None:
    """S13: axis position, swing angle and pace are stored with the result."""
    assert run_results(_history(), MOTION, 150).motion == MOTION


def test_run_results_store_the_convergence_record() -> None:
    """S3 and S20: the record travels with the numbers."""
    assert run_results(_history(), MOTION, 150).convergence.passed


def test_run_results_say_which_down_and_ups_were_used() -> None:
    """S6: from the second to the last whole one."""
    results = run_results(_history(), MOTION, 150)
    assert (results.first_down_and_up, results.last_down_and_up) == (2, 3)


def test_failed_run_gives_no_numbers() -> None:
    """S3: a failed run's numbers are not used: asking for them raises."""
    with pytest.raises(FailedRunError, match="S3"):
        run_results(_history(used=150), MOTION, 150)


def test_failed_run_error_carries_the_record() -> None:
    """S3: the failure can be inspected."""
    with pytest.raises(FailedRunError) as caught:
        run_results(_history(used=4), MOTION, 150)
    assert caught.value.record.typical_step_at_minimum


def test_force_scales_with_pace_squared() -> None:
    """S13a: one and a half times the pace gives 2.25 times the force."""
    assert scale_force_to_pace(4.0, 2.0, 3.0) == pytest.approx(9.0)


def test_power_scales_with_pace_cubed() -> None:
    """S13a: one and a half times the pace gives 3.375 times the power."""
    assert scale_power_to_pace(8.0, 2.0, 3.0) == pytest.approx(27.0)


def test_results_at_pace_scale_every_stroke() -> None:
    """S13a: every force by the square and every power by the cube, on each stroke."""
    base = run_results(_history(), MOTION, 150)
    scaled = results_at_pace(base, 3.0).numbers
    expected = [
        [s.peak_force_across_face_n * 2.25, s.forward_push_n * 2.25, s.power_w * 3.375]
        for s in (base.numbers.down, base.numbers.up, base.numbers.together)
    ]
    assert [
        [s.peak_force_across_face_n, s.forward_push_n, s.power_w]
        for s in (scaled.down, scaled.up, scaled.together)
    ] == pytest.approx(np.array(expected))


def test_results_at_pace_record_the_new_pace() -> None:
    """S13a and S13: scaled results say which pace they are for."""
    assert results_at_pace(run_results(_history(), MOTION, 150), 3.0).motion.pace_per_s == 3.0


def test_results_at_pace_agree_with_the_formulas_at_that_pace() -> None:
    """S13a: for a force that goes with speed squared, scaling equals rerunning (peak force)."""
    base = SwingMotion(math.radians(40.0), 2.0, 200, 0.0)
    fast = dataclasses.replace(base, pace_per_s=3.0)

    def quadratic(motion: SwingMotion) -> RunHistory:
        theta, rate = blade_angle(motion, 400)
        across = 1e-4 * rate * np.abs(rate)
        force = np.column_stack([across * np.sin(theta), np.zeros(400), across * np.cos(theta)])
        moment = np.column_stack([np.zeros(400), -ARM_M * across, np.zeros(400)])
        return RunHistory(force, moment, np.full(400, 40, dtype=np.int64))

    scaled = results_at_pace(run_results(quadratic(base), base, 150), 3.0).numbers.together
    rerun = run_results(quadratic(fast), fast, 150).numbers.together
    assert (scaled.peak_force_across_face_n, scaled.power_w) == pytest.approx(
        (rerun.peak_force_across_face_n, rerun.power_w)
    )


@pytest.mark.parametrize("pace", [0.0, -1.0, math.nan])
def test_results_at_a_bad_pace_are_refused(pace: float) -> None:
    """S13a: a pace is a positive number."""
    with pytest.raises(ValueError, match="pace_per_s"):
        results_at_pace(run_results(_history(), MOTION, 150), pace)


def test_values_closer_than_the_mesh_error_are_not_told_apart() -> None:
    """S8: 4 % apart with a 5 % mesh error."""
    assert compare_values(1.00, 1.04, 0.05) == NOT_TOLD_APART


def test_first_value_larger_by_more_than_the_mesh_error() -> None:
    """S8: 10 % apart with a 5 % mesh error."""
    assert compare_values(1.10, 1.00, 0.05) == FIRST_LARGER


def test_second_value_larger_by_more_than_the_mesh_error() -> None:
    """S8: the other way round."""
    assert compare_values(1.00, 1.10, 0.05) == SECOND_LARGER


def test_equal_values_are_not_told_apart_even_with_no_mesh_error() -> None:
    """S8: equal numbers are never ranked."""
    assert compare_values(0.0, 0.0, 0.0) == NOT_TOLD_APART


def test_values_of_opposite_sign_are_compared_by_size() -> None:
    """S8: the mesh error is taken of the larger of the two sizes."""
    assert compare_values(-0.06e-3, 3.91e-3, 0.05) == SECOND_LARGER


@pytest.mark.parametrize("error", [-0.01, math.nan, math.inf])
def test_a_bad_mesh_error_is_refused(error: float) -> None:
    """S8: the mesh error is a measured, finite fraction."""
    with pytest.raises(ValueError, match="mesh_error_fraction"):
        compare_values(1.0, 2.0, error)


def test_compare_numbers_reports_each_number() -> None:
    """S8: two designs can be apart on one number and not on another."""
    first = StrokeNumbers(peak_force_across_face_n=17.2e-3, forward_push_n=2.10e-3, power_w=11e-3)
    second = StrokeNumbers(peak_force_across_face_n=16.3e-3, forward_push_n=1.92e-3, power_w=11e-3)
    comparison = compare_numbers(first, second, 0.05)
    assert dataclasses.astuple(comparison) == (FIRST_LARGER, FIRST_LARGER, NOT_TOLD_APART)
