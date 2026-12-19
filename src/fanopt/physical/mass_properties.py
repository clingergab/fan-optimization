"""As-printed blade mass, and the inertia and centre of mass of the open fan about the wrist.

A blade is a sheet of cells (:class:`BladeSheet`); each piece of the sheet is priced with a wall + core
areal density fitted to slicer weights (:func:`fit_print_mass_model`).

The fan is the blade repeated ``blade_count`` times about the pin (z axis), spread evenly about +x; the
wrist axis is +y through ``(−wrist_offset_m, 0, 0)``.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares

__all__ = [
    "BladeSheet",
    "PrintMassModel",
    "mean_thickness_m",
    "areal_density_kg_m2",
    "blade_mass_kg",
    "fit_print_mass_model",
    "fan_inertia_wrist_kgm2",
    "fan_com_wrist_m",
]


@dataclass(frozen=True)
class BladeSheet:
    """One blade as cells: planform centre ``(x, y)``, mid-surface ``z``, true wall, surface area."""

    x_m: np.ndarray
    y_m: np.ndarray
    z_m: np.ndarray
    thickness_m: np.ndarray
    area_m2: np.ndarray


@dataclass(frozen=True)
class PrintMassModel:
    """Areal density ``ρ · (min(t, wall) + core · max(t − wall, 0))`` plus a per-blade ``base_kg``.

    ``wall_m`` is the solid shell through the wall (both faces together, incl. any gap fill);
    ``core_fraction`` the effective fill of the rest; ``base_kg`` what the sheet leaves out (hub, boss,
    edge walls) and sits at the pin.
    """

    wall_m: float
    core_fraction: float
    base_kg: float
    rho_kg_m3: float


def mean_thickness_m(sheet: BladeSheet) -> float:
    """Area-weighted mean true wall."""
    return float((sheet.thickness_m * sheet.area_m2).sum() / sheet.area_m2.sum())


def areal_density_kg_m2(thickness_m: np.ndarray, model: PrintMassModel) -> np.ndarray:
    """Printed mass per unit area of a wall of ``thickness_m``."""
    t = np.asarray(thickness_m, dtype=float)
    solid = np.minimum(t, model.wall_m) + model.core_fraction * np.maximum(t - model.wall_m, 0.0)
    return model.rho_kg_m3 * solid


def _cell_mass_kg(sheet: BladeSheet, model: PrintMassModel) -> np.ndarray:
    return areal_density_kg_m2(sheet.thickness_m, model) * sheet.area_m2


def blade_mass_kg(sheet: BladeSheet, model: PrintMassModel) -> float:
    """One printed blade."""
    return model.base_kg + float(_cell_mass_kg(sheet, model).sum())


def fit_print_mass_model(
    sheets: Sequence[BladeSheet], masses_kg: Sequence[float], *, rho_kg_m3: float
) -> PrintMassModel:
    """Least-squares fit of wall, core fraction and base mass to weighed (or sliced) blades."""
    if len(sheets) != len(masses_kg):
        raise ValueError(f"{len(sheets)} sheets but {len(masses_kg)} masses")
    if len(sheets) < 3:
        raise ValueError(f"need at least 3 blades to fit 3 parameters, got {len(sheets)}")
    target = np.asarray(masses_kg, dtype=float)

    def residual(p: np.ndarray) -> np.ndarray:
        m = PrintMassModel(wall_m=p[0], core_fraction=p[1], base_kg=p[2], rho_kg_m3=rho_kg_m3)
        return np.array([blade_mass_kg(s, m) for s in sheets]) - target

    t_mean = float(np.mean([mean_thickness_m(s) for s in sheets]))
    fit = least_squares(
        residual,
        x0=np.array([0.5 * t_mean, 0.15, 0.0]),
        bounds=(np.array([0.0, 0.0, 0.0]), np.array([10.0 * t_mean, 1.0, float(target.max())])),
    )
    return PrintMassModel(
        wall_m=float(fit.x[0]),
        core_fraction=float(fit.x[1]),
        base_kg=float(fit.x[2]),
        rho_kg_m3=rho_kg_m3,
    )


def _blade_angles_rad(blade_count: int, pitch_rad: float) -> np.ndarray:
    return (np.arange(blade_count) - (blade_count - 1) / 2.0) * pitch_rad


def _fan_points(
    sheet: BladeSheet, blade_count: int, pitch_rad: float, wrist_offset_m: float
) -> tuple[np.ndarray, np.ndarray]:
    """Lever along the wrist's x (``x + offset``) and z for every cell of every blade, shape (n, cells)."""
    phi = _blade_angles_rad(blade_count, pitch_rad)[:, None]
    lever = sheet.x_m[None, :] * np.cos(phi) - sheet.y_m[None, :] * np.sin(phi) + wrist_offset_m
    z = np.broadcast_to(sheet.z_m[None, :], lever.shape)
    return lever, z


def fan_inertia_wrist_kgm2(
    sheet: BladeSheet,
    model: PrintMassModel,
    *,
    blade_count: int,
    pitch_rad: float,
    wrist_offset_m: float,
) -> float:
    """Moment of inertia of the open fan about the wrist axis; each blade's base mass sits at the pin."""
    lever, z = _fan_points(sheet, blade_count, pitch_rad, wrist_offset_m)
    m = _cell_mass_kg(sheet, model)[None, :]
    return float((m * (lever**2 + z**2)).sum() + blade_count * model.base_kg * wrist_offset_m**2)


def fan_com_wrist_m(
    sheet: BladeSheet,
    model: PrintMassModel,
    *,
    blade_count: int,
    pitch_rad: float,
    wrist_offset_m: float,
) -> float:
    """Distance of the open fan's centre of mass from the wrist, along the handle (+x)."""
    lever, _ = _fan_points(sheet, blade_count, pitch_rad, wrist_offset_m)
    m = _cell_mass_kg(sheet, model)[None, :]
    total = float(m.sum()) * blade_count + blade_count * model.base_kg
    return (float((m * lever).sum()) + blade_count * model.base_kg * wrist_offset_m) / total
