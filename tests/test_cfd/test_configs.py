"""Tests for fanopt.cfd.configs: the SU2 settings of ADR-0015 rows S1, S2, S3, S4, S5, S12, S13, S20.

Each test's docstring names the row it protects (CLAUDE.md 5.4, point 9).
"""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from fanopt.cfd.configs import (
    AIR_DENSITY_KG_M3,
    AIR_VISCOSITY_PA_S,
    INNER_ITERATION_CAP,
    SPIKE_WORKING_TURBULENCE_MODEL,
    STEPS_PER_DOWN_AND_UP,
    TEMPLATE_DIR,
    PitchingCase,
    PlungingCheckCase2D,
    read_settings,
    render_pitching_case,
    render_plunging_check_case_2d,
)

CASE = PitchingCase(
    mesh_filename="fan.su2",
    axis_below_pin_m=0.1,
    swing_angle_deg=40.0,
    pace_per_s=2.0,
    down_and_ups=3,
    wall_marker="fan_surface",
    farfield_marker="farfield",
    surface_output_every_steps=20,
    turbulence_model=SPIKE_WORKING_TURBULENCE_MODEL,
)
CHECK_CASE = PlungingCheckCase2D(
    mesh_filename="plate.su2",
    amplitude_m=0.05,
    period_s=0.5,
    cycles=4,
    wall_marker="plate",
    farfield_marker="farfield",
    surface_output_every_steps=50,
    turbulence_model=SPIKE_WORKING_TURBULENCE_MODEL,
)


def _settings(case: PitchingCase = CASE) -> dict[str, str]:
    return read_settings(render_pitching_case(case))


def _numbers(value: str) -> list[float]:
    return [float(v) for v in value.strip("() ").replace(",", " ").split()]


def test_air_density_constant_is_airs() -> None:
    """S1: the locked density is air's at about 27 C."""
    assert pytest.approx(1.177) == AIR_DENSITY_KG_M3


def test_air_viscosity_constant_is_airs() -> None:
    """S1: the locked viscosity is air's at about 27 C."""
    assert pytest.approx(1.846e-5) == AIR_VISCOSITY_PA_S


def test_rendered_density_is_airs() -> None:
    """S1 and S18: the density the solver is given is air's (V1 ran in the wrong fluid)."""
    assert float(_settings()["INC_DENSITY_INIT"]) == pytest.approx(1.177)


def test_rendered_viscosity_is_airs() -> None:
    """S1: the viscosity the solver is given is air's."""
    assert float(_settings()["MU_CONSTANT"]) == pytest.approx(1.846e-5)


def test_solver_is_the_incompressible_one() -> None:
    """S1: SU2's incompressible solver."""
    assert _settings()["SOLVER"] == "INC_NAVIER_STOKES"


def test_density_is_held_constant() -> None:
    """S1: the density is fixed, not computed from a gas law."""
    assert _settings()["INC_DENSITY_MODEL"] == "CONSTANT"


@pytest.mark.parametrize("key", ["MACH_NUMBER", "FREESTREAM_PRESSURE", "MACH_MOTION"])
def test_no_compressible_setting_is_written(key: str) -> None:
    """S1: nothing of V1's compressible set-up is used."""
    assert key not in _settings()


def test_reference_force_is_one_newton() -> None:
    """S2: 0.5 * reference density * reference speed squared * REF_AREA is 1, so CF is in N."""
    s = _settings()
    force = (
        0.5 * float(s["INC_DENSITY_REF"]) * float(s["INC_VELOCITY_REF"]) ** 2 * float(s["REF_AREA"])
    )
    assert force == pytest.approx(1.0)


def test_reference_length_is_one_metre() -> None:
    """S2: with REF_LENGTH 1 the moment coefficients are in N m."""
    assert float(_settings()["REF_LENGTH"]) == pytest.approx(1.0)


def test_reference_values_are_used_as_given() -> None:
    """S2: SU2 is told to use the reference values of one, not its own scaling."""
    assert _settings()["INC_NONDIM"] == "REFERENCE_VALUES"


def test_convergence_is_watched_on_pressure() -> None:
    """S3: each step is checked on the pressure residual."""
    assert _settings()["CONV_FIELD"] == "REL_RMS_PRESSURE"


def test_convergence_needs_three_orders() -> None:
    """S3: the pressure residual must fall by three orders of magnitude within the step."""
    assert float(_settings()["CONV_RESIDUAL_MINVAL"]) == pytest.approx(-3.0)


def test_inner_iteration_cap_defaults_to_150() -> None:
    """S3: the cap is the spike's converged rerun's, 150."""
    assert (INNER_ITERATION_CAP, int(_settings()["INNER_ITER"])) == (150, 150)


def test_inner_iteration_cap_can_be_raised() -> None:
    """S3: the cap is "set high enough", so a run may raise it."""
    assert int(_settings(replace(CASE, inner_iteration_cap=300))["INNER_ITER"]) == 300


def test_history_holds_iterations_and_forces() -> None:
    """S3 and S20: inner iterations and forces are written at every step."""
    assert {"ITER", "AERO_COEFF"} <= set(
        _settings()["HISTORY_OUTPUT"].strip("() ").replace(",", " ").split()
    )


def test_time_step_is_a_200th_of_a_down_and_up() -> None:
    """S4: the time step is 1/200 of a down-and-up."""
    assert float(_settings()["TIME_STEP"]) == pytest.approx(1.0 / (2.0 * 200))


def test_steps_per_down_and_up_constant() -> None:
    """S4: the locked value."""
    assert STEPS_PER_DOWN_AND_UP == 200


def test_time_iterations_cover_every_down_and_up() -> None:
    """S4: the run has 200 steps for each down-and-up asked for."""
    assert int(_settings()["TIME_ITER"]) == 600


def test_max_time_is_the_whole_run() -> None:
    """S4 and S13: three down-and-ups at two a second last 1.5 s."""
    assert float(_settings()["MAX_TIME"]) == pytest.approx(1.5)


def test_time_marching_is_second_order() -> None:
    """S4: the time step was found sufficient with second-order dual time stepping."""
    assert _settings()["TIME_MARCHING"] == "DUAL_TIME_STEPPING-2ND_ORDER"


def test_stop_after_steps_shortens_the_run_only() -> None:
    """S4: a run stopped early keeps its time step."""
    s = _settings(replace(CASE, stop_after_steps=5))
    assert (int(s["TIME_ITER"]), float(s["TIME_STEP"])) == (5, pytest.approx(0.0025))


def test_turbulence_model_is_the_callers() -> None:
    """S5 (a working assumption): the setting written is the one the caller named."""
    assert _settings()["KIND_TURB_MODEL"] == "NONE"


def test_turbulence_model_has_no_default() -> None:
    """S5 is not decided: a case cannot be made without naming the turbulence setting."""
    with pytest.raises(TypeError):
        PitchingCase(  # type: ignore[call-arg]
            mesh_filename="fan.su2",
            axis_below_pin_m=0.0,
            swing_angle_deg=40.0,
            pace_per_s=2.0,
            down_and_ups=2,
            wall_marker="fan_surface",
            farfield_marker="farfield",
            surface_output_every_steps=20,
        )


def test_unrendered_turbulence_model_is_refused() -> None:
    """S5: a model this module has no checked settings for is not written."""
    with pytest.raises(ValueError, match="turbulence_model"):
        render_pitching_case(replace(CASE, turbulence_model="SST"))


def test_swing_angle_is_written_in_degrees() -> None:
    """S13: PITCHING_AMPL is in degrees (written in radians it would be 57 times too small)."""
    assert _numbers(_settings()["PITCHING_AMPL"]) == pytest.approx([0.0, 40.0, 0.0])


def test_pace_is_written_in_radians_a_second() -> None:
    """S13: PITCHING_OMEGA is 2 pi times the pace; negative, so the angle starts towards +."""
    assert _numbers(_settings()["PITCHING_OMEGA"]) == pytest.approx([0.0, -4.0 * math.pi, 0.0])


def test_axis_is_placed_below_the_pin() -> None:
    """S13: the turning axis passes the given distance below the pin, on -x."""
    assert _numbers(_settings()["MOTION_ORIGIN"]) == pytest.approx([-0.1, 0.0, 0.0])


def test_axis_at_the_pin_is_the_origin() -> None:
    """S13: an axis at the pin is written as zero, not minus zero."""
    assert _settings(replace(CASE, axis_below_pin_m=0.0))["MOTION_ORIGIN"] == "0.0 0.0 0.0"


def test_motion_is_rigid() -> None:
    """S13: the blade is swung as a rigid body."""
    assert _settings()["GRID_MOVEMENT"] == "RIGID_MOTION"


def test_wall_marker_is_monitored() -> None:
    """S20: forces are summed over the wall marker given."""
    assert _settings()["MARKER_MONITORING"] == "( fan_surface )"


def test_wall_marker_is_a_no_slip_wall() -> None:
    """S13: the blade is a wall."""
    assert _settings()["MARKER_HEATFLUX"] == "( fan_surface, 0.0 )"


def test_farfield_marker_is_written() -> None:
    """S13: the outer boundary is the marker given."""
    assert _settings()["MARKER_FAR"] == "( farfield )"


def test_mesh_file_name_is_written() -> None:
    """S20: the settings name the mesh."""
    assert _settings()["MESH_FILENAME"] == "fan.su2"


def test_surface_output_is_a_csv_of_the_wall() -> None:
    """S20: the pressure on the blade surface is saved."""
    assert _settings()["OUTPUT_FILES"] == "( SURFACE_CSV )"


def test_surface_output_cadence_is_written() -> None:
    """S20: at the interval the caller gave."""
    assert _settings()["OUTPUT_WRT_FREQ"] == "( 20 )"


def test_surface_output_holds_the_solution() -> None:
    """S20: the surface file holds pressure (part of SU2's SOLUTION group)."""
    assert "SOLUTION" in _settings()["VOLUME_OUTPUT"]


def test_nothing_is_left_unrendered() -> None:
    """S24: every template variable is filled."""
    assert "{{" not in render_pitching_case(CASE)


def test_template_dir_holds_the_templates() -> None:
    """S24: the settings are a template under configs/su2."""
    assert (TEMPLATE_DIR / "inc_unsteady_pitching.cfg.j2").is_file()


def test_missing_template_dir_fails() -> None:
    """S24: rendering from a folder with no template is an error, not an empty file."""
    with pytest.raises(Exception, match="inc_unsteady_pitching"):
        render_pitching_case(CASE, template_dir=TEMPLATE_DIR / "absent")


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"mesh_filename": "../fan.su2"}, "mesh_filename"),
        ({"mesh_filename": "fan.msh"}, "mesh_filename"),
        ({"wall_marker": "fan surface"}, "wall_marker"),
        ({"farfield_marker": ""}, "farfield_marker"),
        ({"farfield_marker": "fan_surface"}, "differ"),
        ({"axis_below_pin_m": math.nan}, "axis_below_pin_m"),
        ({"swing_angle_deg": 0.0}, "swing_angle_deg"),
        ({"swing_angle_deg": 180.0}, "degrees"),
        ({"pace_per_s": -1.0}, "pace_per_s"),
        ({"pace_per_s": math.inf}, "pace_per_s"),
        ({"down_and_ups": 0}, "cycles"),
        ({"down_and_ups": 2.0}, "cycles"),
        ({"down_and_ups": True}, "cycles"),
        ({"steps_per_down_and_up": 4}, "steps per cycle"),
        ({"inner_iteration_cap": 4}, "inner_iteration_cap"),
        ({"surface_output_every_steps": 0}, "surface_output_every_steps"),
        ({"stop_after_steps": 0}, "stop_after_steps"),
        ({"stop_after_steps": 601}, "stop_after_steps"),
    ],
)
def test_bad_input_is_refused(change: dict[str, object], message: str) -> None:
    """S13: every input of a run is checked before a settings file is written."""
    with pytest.raises(ValueError, match=message):
        render_pitching_case(replace(CASE, **change))  # type: ignore[arg-type]


def test_check_case_is_labelled_a_solver_check() -> None:
    """S12: a 2D run is labelled as a solver check."""
    assert "SOLVER CHECK ONLY, IN 2D" in render_plunging_check_case_2d(CHECK_CASE)


def test_check_case_amplitude_is_in_metres() -> None:
    """S17: PLUNGING_AMPL is the travel each way, in metres."""
    s = read_settings(render_plunging_check_case_2d(CHECK_CASE))
    assert _numbers(s["PLUNGING_AMPL"]) == pytest.approx([0.05, 0.0, 0.0])


def test_check_case_rate_is_in_radians_a_second() -> None:
    """S17: PLUNGING_OMEGA is 2 pi over the period."""
    s = read_settings(render_plunging_check_case_2d(CHECK_CASE))
    assert _numbers(s["PLUNGING_OMEGA"]) == pytest.approx([4.0 * math.pi, 0.0, 0.0])


def test_check_case_time_step() -> None:
    """S4 and S17: the check uses the same 200 steps to a cycle."""
    s = read_settings(render_plunging_check_case_2d(CHECK_CASE))
    assert (float(s["TIME_STEP"]), int(s["TIME_ITER"])) == (pytest.approx(0.0025), 800)


def test_check_case_shares_the_design_runs_settings() -> None:
    """S17: the check tests the set-up the design runs use, so all else is the same."""
    different = {
        "GRID_MOVEMENT",
        "MOTION_ORIGIN",
        "PITCHING_OMEGA",
        "PITCHING_AMPL",
        "PLUNGING_OMEGA",
        "PLUNGING_AMPL",
        "TIME_STEP",
        "MAX_TIME",
        "TIME_ITER",
        "MESH_FILENAME",
        "OUTPUT_WRT_FREQ",
        "MARKER_HEATFLUX",
        "MARKER_MONITORING",
        "MARKER_PLOTTING",
    }
    design, check = _settings(), read_settings(render_plunging_check_case_2d(CHECK_CASE))
    assert {k: v for k, v in design.items() if k not in different} == {
        k: v for k, v in check.items() if k not in different
    }


@pytest.mark.parametrize(
    ("change", "message"),
    [({"amplitude_m": 0.0}, "amplitude_m"), ({"period_s": -0.5}, "period_s")],
)
def test_bad_check_input_is_refused(change: dict[str, object], message: str) -> None:
    """S17: the check case's inputs are checked too."""
    with pytest.raises(ValueError, match=message):
        render_plunging_check_case_2d(replace(CHECK_CASE, **change))  # type: ignore[arg-type]


def test_read_settings_drops_comments() -> None:
    """S20: the settings read back are the settings, not the comments beside them."""
    assert read_settings("% A= 1\nB= 2 % two\n\nnot a setting\n") == {"B": "2"}
