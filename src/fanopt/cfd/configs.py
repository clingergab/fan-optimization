"""Render SU2 settings for the incompressible unsteady set-up of ADR-0015 (rows S1 to S4, S13).

The templates are `configs/su2/*.cfg.j2`. Frame of the pitching case: the pin is the mesh's origin,
the blade lies along +x from it, and the turning axis is parallel to y.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

import jinja2

AIR_DENSITY_KG_M3 = 1.177
AIR_VISCOSITY_PA_S = 1.846e-5
STEPS_PER_DOWN_AND_UP = 200
INNER_ITERATION_CAP = 150
PRESSURE_RESIDUAL_DROP_ORDERS = 3
CONVERGENCE_START_ITERATION = 3

# ADR-0015 row S5 is a working assumption, not a decision: callers name this value themselves.
SPIKE_WORKING_TURBULENCE_MODEL = "NONE"
RENDERABLE_TURBULENCE_MODELS = ("NONE",)

TEMPLATE_DIR = Path(__file__).resolve().parents[3] / "configs" / "su2"
PITCHING_TEMPLATE = "inc_unsteady_pitching.cfg.j2"
PLUNGING_2D_CHECK_TEMPLATE = "inc_unsteady_plunging_2d_check.cfg.j2"

_MARKER_NAME = re.compile(r"[A-Za-z0-9_]+")
_MESH_FILE_NAME = re.compile(r"[A-Za-z0-9_.\-]+\.su2")
_SETTING_LINE = re.compile(r"^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$")


@dataclass(frozen=True)
class PitchingCase:
    """One swung-blade run: what ADR-0015 row S13 says is given to every run."""

    mesh_filename: str
    axis_below_pin_m: float
    swing_angle_deg: float
    pace_per_s: float
    down_and_ups: int
    wall_marker: str
    farfield_marker: str
    surface_output_every_steps: int
    turbulence_model: str
    steps_per_down_and_up: int = STEPS_PER_DOWN_AND_UP
    inner_iteration_cap: int = INNER_ITERATION_CAP
    stop_after_steps: int | None = None


@dataclass(frozen=True)
class PlungingCheckCase2D:
    """A 2D body moved to and fro along x: a solver check only (ADR-0015 rows S12, S17)."""

    mesh_filename: str
    amplitude_m: float
    period_s: float
    cycles: int
    wall_marker: str
    farfield_marker: str
    surface_output_every_steps: int
    turbulence_model: str
    steps_per_cycle: int = STEPS_PER_DOWN_AND_UP
    inner_iteration_cap: int = INNER_ITERATION_CAP
    stop_after_steps: int | None = None


def _positive(name: str, value: float) -> float:
    if not (math.isfinite(value) and value > 0):
        raise ValueError(f"{name} must be a positive number, got {value!r}")
    return float(value)


def _whole_number(name: str, value: int, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be a whole number of at least {minimum}, got {value!r}")
    return value


def _common_context(
    *,
    mesh_filename: str,
    period_s: float,
    cycles: int,
    steps_per_cycle: int,
    inner_iteration_cap: int,
    stop_after_steps: int | None,
    wall_marker: str,
    farfield_marker: str,
    surface_output_every_steps: int,
    turbulence_model: str,
) -> dict[str, object]:
    if not _MESH_FILE_NAME.fullmatch(mesh_filename):
        raise ValueError(f"mesh_filename must be a bare .su2 file name, got {mesh_filename!r}")
    for name, marker in (("wall_marker", wall_marker), ("farfield_marker", farfield_marker)):
        if not _MARKER_NAME.fullmatch(marker):
            raise ValueError(f"{name} must be letters, digits and underscores, got {marker!r}")
    if wall_marker == farfield_marker:
        raise ValueError("wall_marker and farfield_marker must differ")
    if turbulence_model not in RENDERABLE_TURBULENCE_MODELS:
        raise ValueError(
            f"no template for turbulence_model {turbulence_model!r};"
            f" this module renders {RENDERABLE_TURBULENCE_MODELS}"
        )
    _whole_number("the number of cycles", cycles, 1)
    _whole_number("steps per cycle", steps_per_cycle, 8)
    _whole_number("inner_iteration_cap", inner_iteration_cap, CONVERGENCE_START_ITERATION + 2)
    _whole_number("surface_output_every_steps", surface_output_every_steps, 1)
    steps = cycles * steps_per_cycle
    if stop_after_steps is not None:
        _whole_number("stop_after_steps", stop_after_steps, 1)
        if stop_after_steps > steps:
            raise ValueError(f"stop_after_steps {stop_after_steps} is past the run's {steps} steps")
        steps = stop_after_steps
    return {
        "mesh_filename": mesh_filename,
        "turbulence_model": turbulence_model,
        "steps_per_cycle": steps_per_cycle,
        "time_step_s": repr(period_s / steps_per_cycle),
        "max_time_s": repr(cycles * period_s),
        "time_iterations": steps,
        "inner_iteration_cap": inner_iteration_cap,
        "residual_drop_orders": PRESSURE_RESIDUAL_DROP_ORDERS,
        "convergence_start_iteration": CONVERGENCE_START_ITERATION,
        "air_density_kg_m3": repr(AIR_DENSITY_KG_M3),
        "air_viscosity_pa_s": repr(AIR_VISCOSITY_PA_S),
        "wall_marker": wall_marker,
        "farfield_marker": farfield_marker,
        "surface_output_every_steps": surface_output_every_steps,
    }


def _render(template_dir: Path, template: str, context: dict[str, object]) -> str:
    environment = jinja2.Environment(
        loader=jinja2.FileSystemLoader(str(template_dir)),
        undefined=jinja2.StrictUndefined,
        keep_trailing_newline=True,
        autoescape=False,
    )
    return environment.get_template(template).render(context)


def render_pitching_case(case: PitchingCase, template_dir: Path = TEMPLATE_DIR) -> str:
    """The SU2 settings text for a swung-blade run (ADR-0015 rows S1 to S4, S13)."""
    if not math.isfinite(case.axis_below_pin_m):
        raise ValueError(f"axis_below_pin_m must be finite, got {case.axis_below_pin_m!r}")
    swing_angle_deg = _positive("swing_angle_deg", case.swing_angle_deg)
    if swing_angle_deg >= 180.0:
        raise ValueError(f"swing_angle_deg is in degrees and below 180, got {swing_angle_deg!r}")
    pace_per_s = _positive("pace_per_s", case.pace_per_s)
    context = _common_context(
        mesh_filename=case.mesh_filename,
        period_s=1.0 / pace_per_s,
        cycles=case.down_and_ups,
        steps_per_cycle=case.steps_per_down_and_up,
        inner_iteration_cap=case.inner_iteration_cap,
        stop_after_steps=case.stop_after_steps,
        wall_marker=case.wall_marker,
        farfield_marker=case.farfield_marker,
        surface_output_every_steps=case.surface_output_every_steps,
        turbulence_model=case.turbulence_model,
    )
    context.update(
        down_and_ups=case.down_and_ups,
        pace_per_s=repr(pace_per_s),
        swing_angle_deg=repr(swing_angle_deg),
        axis_below_pin_m=repr(float(case.axis_below_pin_m)),
        motion_origin_x_m=repr(-float(case.axis_below_pin_m) + 0.0),
        pitching_omega_rad_s=repr(-2.0 * math.pi * pace_per_s),
    )
    return _render(template_dir, PITCHING_TEMPLATE, context)


def render_plunging_check_case_2d(
    case: PlungingCheckCase2D, template_dir: Path = TEMPLATE_DIR
) -> str:
    """The SU2 settings text for the 2D solver check (ADR-0015 rows S12, S17). Not design data."""
    amplitude_m = _positive("amplitude_m", case.amplitude_m)
    period_s = _positive("period_s", case.period_s)
    context = _common_context(
        mesh_filename=case.mesh_filename,
        period_s=period_s,
        cycles=case.cycles,
        steps_per_cycle=case.steps_per_cycle,
        inner_iteration_cap=case.inner_iteration_cap,
        stop_after_steps=case.stop_after_steps,
        wall_marker=case.wall_marker,
        farfield_marker=case.farfield_marker,
        surface_output_every_steps=case.surface_output_every_steps,
        turbulence_model=case.turbulence_model,
    )
    context.update(
        cycles=case.cycles,
        period_s=repr(period_s),
        amplitude_m=repr(amplitude_m),
        plunging_omega_rad_s=repr(2.0 * math.pi / period_s),
    )
    return _render(template_dir, PLUNGING_2D_CHECK_TEMPLATE, context)


def read_settings(config_text: str) -> dict[str, str]:
    """The settings of an SU2 config text as written, comments dropped."""
    settings: dict[str, str] = {}
    for line in config_text.splitlines():
        found = _SETTING_LINE.match(line.split("%", 1)[0])
        if found:
            settings[found.group(1)] = found.group(2)
    return settings
