"""Tests for fanopt.physical.mass_properties (as-printed mass, wrist inertia, centre of mass)."""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from fanopt.physical.mass_properties import (
    BladeSheet,
    PrintMassModel,
    areal_density_kg_m2,
    blade_mass_kg,
    fan_com_wrist_m,
    fan_inertia_wrist_kgm2,
    fit_print_mass_model,
    mean_thickness_m,
)

_MODEL = PrintMassModel(wall_m=1.6e-3, core_fraction=0.15, base_kg=0.002, rho_kg_m3=1240.0)


def _one_cell(x=0.1, y=0.0, z=0.01, t=1.0e-3, area=1.0e-4) -> BladeSheet:
    return BladeSheet(*(np.array([v]) for v in (x, y, z, t, area)))


_SOLID = PrintMassModel(wall_m=1.0, core_fraction=1.0, base_kg=0.0, rho_kg_m3=1000.0)


def test_wall_thinner_than_the_shell_is_solid():
    assert areal_density_kg_m2(np.array([1.0e-3]), _MODEL)[0] == pytest.approx(1240.0 * 1.0e-3)


def test_wall_thicker_than_the_shell_adds_sparse_core():
    rho = areal_density_kg_m2(np.array([2.6e-3]), _MODEL)[0]
    assert rho == pytest.approx(1240.0 * (1.6e-3 + 0.15 * 1.0e-3))


def test_blade_mass_adds_the_base():
    assert blade_mass_kg(_one_cell(), _SOLID) == pytest.approx(1000.0 * 1.0e-3 * 1.0e-4)


def test_inertia_of_one_cell_is_mass_times_lever_squared():
    i = fan_inertia_wrist_kgm2(
        _one_cell(), _SOLID, blade_count=1, pitch_rad=0.0, wrist_offset_m=0.05
    )
    assert i == pytest.approx(1.0e-4 * (0.15**2 + 0.01**2))


def test_inertia_counts_the_base_at_the_pin():
    model = replace(_SOLID, base_kg=0.002)
    i = fan_inertia_wrist_kgm2(
        _one_cell(), model, blade_count=1, pitch_rad=0.0, wrist_offset_m=0.05
    )
    assert i == pytest.approx(1.0e-4 * (0.15**2 + 0.01**2) + 0.002 * 0.05**2)


def test_spread_blades_sit_closer_to_the_wrist():
    i = fan_inertia_wrist_kgm2(
        _one_cell(z=0.0), _SOLID, blade_count=2, pitch_rad=math.pi / 2, wrist_offset_m=0.05
    )
    assert i == pytest.approx(2 * 1.0e-4 * (0.1 * math.cos(math.pi / 4) + 0.05) ** 2)


def test_com_of_one_cell_is_its_lever():
    c = fan_com_wrist_m(_one_cell(), _SOLID, blade_count=1, pitch_rad=0.0, wrist_offset_m=0.05)
    assert c == pytest.approx(0.15)


def test_com_is_pulled_toward_the_pin_by_the_base():
    model = replace(_SOLID, base_kg=1.0e-4)
    c = fan_com_wrist_m(_one_cell(), model, blade_count=1, pitch_rad=0.0, wrist_offset_m=0.05)
    assert c == pytest.approx(0.10)


# --- New known-answer tests (ADR-0013 step 1). Expected values: the analytic column of the table in
# docs/research/v1_code_vetting_2026-12-18/5_physical_utils.md §2.1. ---

_UNIT = PrintMassModel(wall_m=1.0, core_fraction=0.0, base_kg=0.0, rho_kg_m3=1000.0)
_SPAN_M = (0.02, 0.22)
_WALL_M = 0.002
_ROD_WIDTH_M = 0.001
_ROD_MASS_KG = 1000.0 * _WALL_M * _ROD_WIDTH_M * (_SPAN_M[1] - _SPAN_M[0])
# Example inputs only: the count and pitch the vetting report's analytic values were worked for.
# Not defaults.
_FAN = {"blade_count": 12, "pitch_rad": math.radians(13.3), "wrist_offset_m": 0.05}


def _rod(n=4000) -> BladeSheet:
    """Uniform rod along x over ``_SPAN_M``."""
    dx = (_SPAN_M[1] - _SPAN_M[0]) / n
    x = _SPAN_M[0] + dx * (np.arange(n) + 0.5)
    zero = np.zeros(n)
    return BladeSheet(x, zero, zero, np.full(n, _WALL_M), np.full(n, dx * _ROD_WIDTH_M))


def _trapezoid(z_m=0.0, n_radial=800, n_tangential=60) -> BladeSheet:
    """Uniform flat plate over ``_SPAN_M``, half-width 6 mm at the root growing to 30 mm at the tip."""
    dr = (_SPAN_M[1] - _SPAN_M[0]) / n_radial
    r = _SPAN_M[0] + dr * (np.arange(n_radial) + 0.5)
    half = 0.006 + (0.03 - 0.006) * (r - _SPAN_M[0]) / (_SPAN_M[1] - _SPAN_M[0])
    v = -1.0 + (2.0 / n_tangential) * (np.arange(n_tangential) + 0.5)
    x = np.repeat(r, n_tangential)
    return BladeSheet(
        x_m=x,
        y_m=(half[:, None] * v[None, :]).ravel(),
        z_m=np.full(x.size, z_m),
        thickness_m=np.full(x.size, _WALL_M),
        area_m2=np.repeat(dr * 2.0 * half / n_tangential, n_tangential),
    )


def test_rod_inertia_about_the_pin_is_m_l2_over_12_plus_m_xbar2():
    i = fan_inertia_wrist_kgm2(_rod(), _UNIT, blade_count=1, pitch_rad=0.0, wrist_offset_m=0.0)
    assert i == pytest.approx(_ROD_MASS_KG * (0.2**2 / 12.0 + 0.12**2), rel=1e-7)


def test_rod_inertia_follows_the_parallel_axis_shift():
    i = fan_inertia_wrist_kgm2(_rod(), _UNIT, blade_count=1, pitch_rad=0.0, wrist_offset_m=0.05)
    assert i == pytest.approx(_ROD_MASS_KG * (0.2**2 / 12.0 + 0.17**2), rel=1e-7)


def test_trapezoid_plate_inertia_about_the_pin():
    i = fan_inertia_wrist_kgm2(
        _trapezoid(), _UNIT, blade_count=1, pitch_rad=0.0, wrist_offset_m=0.0
    )
    assert i == pytest.approx(3.321600e-4, rel=2e-6)


def test_trapezoid_plate_inertia_about_the_wrist():
    i = fan_inertia_wrist_kgm2(
        _trapezoid(), _UNIT, blade_count=1, pitch_rad=0.0, wrist_offset_m=0.05
    )
    assert i == pytest.approx(5.729600e-4, rel=2e-6)


def test_fan_of_twelve_trapezoids_inertia():
    assert fan_inertia_wrist_kgm2(_trapezoid(), _UNIT, **_FAN) == pytest.approx(
        4.428937e-3, rel=3e-6
    )


def test_fan_of_twelve_trapezoids_centre_of_mass():
    assert fan_com_wrist_m(_trapezoid(), _UNIT, **_FAN) == pytest.approx(0.1507266, rel=1e-6)


def test_lifting_the_plate_adds_mass_times_height_squared():
    pin = {"blade_count": 1, "pitch_rad": 0.0, "wrist_offset_m": 0.0}
    added = fan_inertia_wrist_kgm2(_trapezoid(z_m=0.01), _UNIT, **pin) - fan_inertia_wrist_kgm2(
        _trapezoid(), _UNIT, **pin
    )
    assert added == pytest.approx(1.44e-6, rel=1e-6)


def test_base_mass_at_the_pin_adds_n_m_d_squared():
    with_base = replace(_UNIT, base_kg=0.003)
    added = fan_inertia_wrist_kgm2(_trapezoid(), with_base, **_FAN) - fan_inertia_wrist_kgm2(
        _trapezoid(), _UNIT, **_FAN
    )
    assert added == pytest.approx(9.0e-5, rel=1e-6)


# --- Added by the kept-code work on 2026-12-19 (ADR-0014 row F9). Each expected value is worked by hand
# from the model stated in the module docstring: rho * (min(t, wall) + core * max(t - wall, 0)) * area + base. ---


def _slab(thickness_m: float) -> BladeSheet:
    """One flat cell of 0.01 m^2."""
    return _one_cell(t=thickness_m, area=1.0e-2)


# Masses typed in from the formula by hand for wall 2 mm, core 0.25, base 1 g, rho 1000 kg/m^3:
# 1 mm -> 10 g + 1 g; 1.5 mm -> 15 + 1; 3 mm -> (2 + 0.25) * 10 + 1; 4 mm -> 25 + 1; 6 mm -> 30 + 1.
_FIT_WALLS_M = (1.0e-3, 1.5e-3, 3.0e-3, 4.0e-3, 6.0e-3)
_FIT_MASSES_KG = (0.011, 0.016, 0.0235, 0.026, 0.031)


def _hand_built_fit() -> PrintMassModel:
    return fit_print_mass_model(
        [_slab(t) for t in _FIT_WALLS_M], list(_FIT_MASSES_KG), rho_kg_m3=1000.0
    )


# Hand: (1 mm * 1 + 3 mm * 3) / (1 + 3) = 2.5 mm; the unweighted mean would be 2 mm.
def test_mean_thickness_is_weighted_by_area():
    zero = np.zeros(2)
    sheet = BladeSheet(zero, zero, zero, np.array([1.0e-3, 3.0e-3]), np.array([1.0, 3.0]))
    assert mean_thickness_m(sheet) == pytest.approx(2.5e-3)


# Hand: one solid cell 1000 kg/m^3 * 1 mm * 1 cm^2 = 0.1 g, plus a 2 g base = 2.1 g.
def test_blade_mass_includes_the_base_mass():
    model = replace(_SOLID, base_kg=0.002)
    assert blade_mass_kg(_one_cell(), model) == pytest.approx(0.0021)


# Hand: at t = wall the core term is zero, so the density is rho * wall = 1240 * 1.6 mm.
def test_areal_density_at_exactly_the_wall_is_solid():
    assert areal_density_kg_m2(np.array([1.6e-3]), _MODEL)[0] == pytest.approx(1240.0 * 1.6e-3)


# The five masses above are exact for (2 mm, 0.25, 1 g), and two walls below and three above 2 mm
# determine the three unknowns uniquely, so a least-squares fit must return them. Tolerance 0.1 %.
def test_fit_recovers_a_hand_built_wall():
    assert _hand_built_fit().wall_m == pytest.approx(2.0e-3, rel=1e-3)


# Same construction as the wall test. Tolerance 0.001 absolute on a fraction of 0.25.
def test_fit_recovers_a_hand_built_core_fraction():
    assert _hand_built_fit().core_fraction == pytest.approx(0.25, abs=1e-3)


# Same construction as the wall test. Tolerance 1 % of the 1 g base.
def test_fit_recovers_a_hand_built_base_mass():
    assert _hand_built_fit().base_kg == pytest.approx(1.0e-3, rel=1e-2)


# The density is an input of the fit, not a fitted quantity, so it is returned unchanged.
def test_fit_keeps_the_density_it_was_given():
    assert _hand_built_fit().rho_kg_m3 == 1000.0


# One mass per sheet is the definition of the fit's data; 3 sheets against 2 masses is malformed.
def test_fit_rejects_unequal_numbers_of_sheets_and_masses():
    with pytest.raises(ValueError, match="3 sheets but 2 masses"):
        fit_print_mass_model([_slab(t) for t in _FIT_WALLS_M[:3]], [0.011, 0.016], rho_kg_m3=1000.0)


# Three unknowns (wall, core, base) cannot be determined from two blades.
def test_fit_needs_three_blades():
    with pytest.raises(ValueError, match="at least 3 blades"):
        fit_print_mass_model([_slab(1.0e-3), _slab(3.0e-3)], [0.011, 0.0235], rho_kg_m3=1000.0)


# Hand: rods at -90 and +90 degrees lie on the wrist axis (+y through the pin) and add nothing, so the
# three-rod inertia is that of the one rod at 0 degrees, m * (L^2 / 12 + xbar^2), L = 0.2, xbar = 0.12.
def test_blades_lying_along_the_wrist_axis_add_no_inertia():
    i = fan_inertia_wrist_kgm2(
        _rod(), _UNIT, blade_count=3, pitch_rad=math.pi / 2, wrist_offset_m=0.0
    )
    assert i == pytest.approx(_ROD_MASS_KG * (0.2**2 / 12.0 + 0.12**2), rel=1e-7)
