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
