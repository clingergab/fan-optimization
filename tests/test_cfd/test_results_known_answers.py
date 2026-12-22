"""Known-answer checks of fanopt.cfd.results against saved SU2 runs (CLAUDE.md 5.5).

They protect ADR-0015 rows S3, S6, S8, S13a, S14, S18 and S21; each docstring names its row. The
histories and where they came from are in tests/test_cfd/data/README.md. The saved runs fail row
S3 (cap of 60 inner iterations), so they are read without that check: they test the reader and the
physics it should show, and are not results. Figures marked "spike" are the solver spike's own;
its powers were worked out one time step late and are 1.1 to 1.3 % above this reader's.
"""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from fanopt.cfd.results import (
    FIRST_LARGER,
    FailedRunError,
    RunHistory,
    RunNumbers,
    SwingMotion,
    compare_numbers,
    force_across_face_n,
    numbers_without_convergence_check,
    read_history,
    run_results,
    scale_force_to_pace,
    scale_power_to_pace,
)

DATA = Path(__file__).parent / "data"
SWING_RAD = math.radians(39.998183678082775)
AT_PIN_2 = SwingMotion(SWING_RAD, 2.0, 200, 0.0)
AT_PIN_3 = SwingMotion(SWING_RAD, 3.0, 200, 0.0)
BELOW_PIN_2 = SwingMotion(SWING_RAD, 2.0, 200, 0.1)
SAVED_RUN_CAP = 60

FLAT = read_history(DATA / "flat_blade_pin_2_a_second_history.csv")
FLAT_FAST = read_history(DATA / "flat_blade_pin_3_a_second_history.csv")
FLAT_AXIS_BELOW = read_history(DATA / "flat_blade_axis_100mm_below_pin_history.csv")
BENT = read_history(DATA / "bent_tip_blade_pin_history.csv")


def _second(history: RunHistory, motion: SwingMotion) -> RunNumbers:
    return numbers_without_convergence_check(history, motion, 2, 2)


def test_flat_blade_peak_force_is_the_spikes() -> None:
    """S21: 17.20 mN (spike)."""
    assert _second(FLAT, AT_PIN_2).together.peak_force_across_face_n == pytest.approx(
        17.20e-3, rel=1e-3
    )


def test_flat_blade_forward_push_is_the_spikes() -> None:
    """S21: 2.098 mN (spike)."""
    assert _second(FLAT, AT_PIN_2).together.forward_push_n == pytest.approx(2.098e-3, rel=1e-3)


def test_flat_blade_power_is_near_the_spikes() -> None:
    """S21: 11.38 mW (spike), within the 1.3 % its late clock added."""
    assert _second(FLAT, AT_PIN_2).together.power_w == pytest.approx(11.38e-3, rel=0.02)


def test_flat_blade_force_across_face_averages_to_zero() -> None:
    """S18: a flat blade swung evenly both ways; under 0.1 % of the peak."""
    across = force_across_face_n(FLAT, AT_PIN_2)[200:400]
    assert abs(across.mean()) < 1e-3 * abs(across).max()


def test_flat_blade_strokes_push_equally() -> None:
    """S18 and S21: the down and up strokes of a flat blade give the same forward push."""
    numbers = _second(FLAT, AT_PIN_2)
    assert numbers.down.forward_push_n == pytest.approx(numbers.up.forward_push_n, rel=0.005)


def test_flat_blade_strokes_take_equal_power() -> None:
    """S18 and S21: and the same power."""
    numbers = _second(FLAT, AT_PIN_2)
    assert numbers.down.power_w == pytest.approx(numbers.up.power_w, rel=0.005)


def test_flat_blade_strokes_peak_equally() -> None:
    """S18 and S21: and the same peak force, within 1 %."""
    numbers = _second(FLAT, AT_PIN_2)
    assert numbers.down.peak_force_across_face_n == pytest.approx(
        numbers.up.peak_force_across_face_n, rel=0.01
    )


@pytest.mark.parametrize("number", ["peak_force_across_face_n", "forward_push_n", "power_w"])
def test_successive_down_and_ups_repeat(number: str) -> None:
    """S18: the third down-and-up gives the second's numbers within 1 %."""
    second = numbers_without_convergence_check(FLAT, AT_PIN_2, 2, 2).together
    third = numbers_without_convergence_check(FLAT, AT_PIN_2, 3, 3).together
    assert getattr(third, number) == pytest.approx(getattr(second, number), rel=0.01)


def test_first_down_and_up_differs() -> None:
    """S6: from still air the forward push is about 20 % higher than on the second."""
    first, second = -FLAT.force_n[:200, 0].mean(), -FLAT.force_n[200:400, 0].mean()
    assert first / second == pytest.approx(1.2, abs=0.03)


def test_result_over_several_down_and_ups_lies_between_them() -> None:
    """S6: from the second onwards, the mean power is between the second's and the third's."""
    powers = [
        numbers_without_convergence_check(FLAT, AT_PIN_2, a, b).together.power_w
        for a, b in ((3, 3), (2, 3), (2, 2))
    ]
    assert powers == sorted(powers)


def test_saved_run_fails_the_convergence_check() -> None:
    """S3: with 40 % of its steps at the cap of 60, the saved run gives no numbers."""
    with pytest.raises(FailedRunError) as caught:
        run_results(FLAT, AT_PIN_2, SAVED_RUN_CAP)
    assert caught.value.record.fraction_of_steps_at_cap == pytest.approx(0.397, abs=0.001)


@pytest.mark.parametrize("number", ["peak_force_across_face_n", "forward_push_n"])
def test_forces_scale_with_the_square_of_the_pace(number: str) -> None:
    """S13a: the run at 2 a second, scaled to 3, is the run made at 3 a second within 0.5 %."""
    slow = getattr(_second(FLAT, AT_PIN_2).together, number)
    fast = getattr(_second(FLAT_FAST, AT_PIN_3).together, number)
    assert scale_force_to_pace(slow, 2.0, 3.0) == pytest.approx(fast, rel=0.005)


def test_power_scales_with_the_cube_of_the_pace() -> None:
    """S13a: 3.375 times the power at one and a half times the pace, within 0.5 %."""
    slow = _second(FLAT, AT_PIN_2).together.power_w
    fast = _second(FLAT_FAST, AT_PIN_3).together.power_w
    assert scale_power_to_pace(slow, 2.0, 3.0) == pytest.approx(fast, rel=0.005)


def test_fast_run_forces_are_the_spikes() -> None:
    """S13a: 38.68 mN and 4.734 mN at 3 a second (spike)."""
    fast = _second(FLAT_FAST, AT_PIN_3).together
    assert (fast.peak_force_across_face_n, fast.forward_push_n) == pytest.approx(
        (38.68e-3, 4.734e-3), rel=1e-3
    )


def test_moved_axis_power_is_near_the_spikes() -> None:
    """S14 and S21: 42.27 mW with the axis 100 mm below the pin (spike), within 2 %.

    Without the axis term (moment about the pin) the same history gives a different power; see
    the next test.
    """
    assert _second(FLAT_AXIS_BELOW, BELOW_PIN_2).together.power_w == pytest.approx(
        42.27e-3, rel=0.02
    )


def test_moved_axis_power_needs_the_axis_term() -> None:
    """S14: read as if the axis were at the pin, the moved-axis run's power is far off."""
    wrong = _second(FLAT_AXIS_BELOW, AT_PIN_2).together.power_w
    assert abs(wrong / 42.27e-3 - 1.0) > 0.2


def test_moved_axis_forces_are_the_spikes() -> None:
    """S14 and S21: 41.45 mN and 4.245 mN (spike)."""
    moved = _second(FLAT_AXIS_BELOW, BELOW_PIN_2).together
    assert (moved.peak_force_across_face_n, moved.forward_push_n) == pytest.approx(
        (41.45e-3, 4.245e-3), rel=1e-3
    )


def test_moving_the_axis_nearly_quadruples_the_power() -> None:
    """S14: the axis cannot be scaled out; 3.7 times the power (spike)."""
    at_pin = _second(FLAT, AT_PIN_2).together.power_w
    below = _second(FLAT_AXIS_BELOW, BELOW_PIN_2).together.power_w
    assert below / at_pin == pytest.approx(3.7, abs=0.05)


def test_bent_tip_pushes_on_the_down_stroke() -> None:
    """S21: 3.91 mN on the stroke with d(theta)/dt > 0 (spike)."""
    assert _second(BENT, AT_PIN_2).down.forward_push_n == pytest.approx(3.91e-3, rel=0.005)


def test_bent_tip_does_not_push_on_the_up_stroke() -> None:
    """S21: -0.06 mN on the return stroke (spike)."""
    assert _second(BENT, AT_PIN_2).up.forward_push_n == pytest.approx(-0.06e-3, abs=0.01e-3)


def test_bent_tip_push_together() -> None:
    """S21: 1.92 mN over the down-and-up (spike)."""
    assert _second(BENT, AT_PIN_2).together.forward_push_n == pytest.approx(1.92e-3, rel=0.005)


def test_bent_tip_sideways_force() -> None:
    """S18: a blade that is not flat does not average to zero sideways: mean Fz -0.43 mN."""
    assert BENT.force_n[200:400, 2].mean() == pytest.approx(-0.43e-3, rel=0.01)


def test_bent_tip_is_told_apart_from_flat() -> None:
    """S8: push and power both fall by more than a 5 % mesh error."""
    comparison = compare_numbers(
        _second(FLAT, AT_PIN_2).together, _second(BENT, AT_PIN_2).together, 0.05
    )
    assert (comparison.forward_push, comparison.power) == (FIRST_LARGER, FIRST_LARGER)
