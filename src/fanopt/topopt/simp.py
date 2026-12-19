"""SIMP material interpolation, density filter, and OC update for the rib TO
(report-final.md §3.1.1 / §3.1.4).

- ``simp_modulus`` — ``E_eff(ρ) = E_min + ρ^p (E0 − E_min)`` (§3.1.1).
- ``build_density_filter`` — row-normalized linear (cone) filter of radius
  ``r_min`` so the physical density ``ρ̃ = Hs · x`` is mesh-independent and
  checkerboard-free (§3.1.4).
- ``oc_update`` — optimality-criteria design update with a bisection on the
  Lagrange multiplier to hit the volume target, respecting the ``active`` /
  ``preserved`` masks (§9.2).

All arrays are ``(nely, nelx)`` unless noted; the filter works on the flattened
grid (C order).
"""

from __future__ import annotations

import numpy as np
from scipy.sparse import csr_matrix

__all__ = [
    "simp_modulus",
    "build_density_filter",
    "apply_filter",
    "oc_update",
    "oc_update_unstructured",
]


def simp_modulus(rho: np.ndarray, penal: float, e0: float, emin: float) -> np.ndarray:
    """``E_eff = E_min + ρ^p (E0 − E_min)`` (elementwise)."""
    return emin + rho**penal * (e0 - emin)


def build_density_filter(nely: int, nelx: int, rmin: float) -> csr_matrix:
    """Row-normalized cone filter ``Hs`` (``(n_e, n_e)`` sparse).

    ``ρ̃ = Hs · x``. Weight between elements = ``max(0, r_min − dist)`` on the
    element-center grid (unit element spacing), then each row normalized to sum
    1 so a uniform field is unchanged.
    """
    if rmin <= 0:
        raise ValueError(f"rmin must be > 0; got {rmin}")
    n_e = nelx * nely
    ceil_r = int(np.ceil(rmin)) - 1
    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
    for ey in range(nely):
        for ex in range(nelx):
            e = ey * nelx + ex
            for jy in range(max(ey - ceil_r, 0), min(ey + ceil_r + 1, nely)):
                for jx in range(max(ex - ceil_r, 0), min(ex + ceil_r + 1, nelx)):
                    w = rmin - np.hypot(ex - jx, ey - jy)
                    if w > 0:
                        rows.append(e)
                        cols.append(jy * nelx + jx)
                        vals.append(w)
    h = csr_matrix((vals, (rows, cols)), shape=(n_e, n_e))
    row_sums = np.asarray(h.sum(axis=1)).ravel()
    inv = csr_matrix((1.0 / row_sums, (range(n_e), range(n_e))), shape=(n_e, n_e))
    return (inv @ h).tocsr()


def apply_filter(hs: csr_matrix, x: np.ndarray) -> np.ndarray:
    """Physical density ``ρ̃ = Hs · x`` (x is ``(nely, nelx)``; result same shape)."""
    shape = x.shape
    return (hs @ x.ravel()).reshape(shape)


def oc_update(
    x: np.ndarray,
    dc: np.ndarray,
    dv: np.ndarray,
    hs: csr_matrix,
    *,
    volfrac: float,
    free: np.ndarray,
    active: np.ndarray,
    move: float = 0.2,
    eta: float = 0.5,
) -> np.ndarray:
    """One optimality-criteria step on the design variables.

    ``dc``/``dv`` are ∂C/∂x and ∂V/∂x (already filter-chained). ``free`` is the
    boolean mask of updatable elements (active AND not preserved); ``active`` is
    the full design domain. Non-free elements keep their current value
    (preserved = 1, inactive = 0). The bisection finds the multiplier so the
    filtered volume ``Σ ρ̃`` over the **whole active domain** hits
    ``volfrac · n_active`` — the free elements absorb the preserved (ρ=1) mass.

    Known limitation (recorded, not fixed: frozen under ADR-0013 decision 3): when the
    target cannot be reached (for example ``volfrac`` below the preserved fraction) the
    step drives the free elements to about zero and returns with no error and no warning.
    The caller has to compare the filtered volume with the target itself.
    """
    xf = x[free]
    dcf = dc[free]
    dvf = dv[free]
    # OC scaling uses −dc/dv (both should drive material where compliance-sensitive).
    b = np.maximum(-dcf / np.maximum(dvf, 1e-12), 0.0)
    # Normalize by the sensitivity scale so the fixed multiplier-bisection bounds below
    # are scale-invariant. Without this, a low-compliance problem (e.g. a stiff panel
    # under light load) has its true multiplier fall below l1 and the bisection
    # saturates → garbage update. Normalizing leaves the result identical whenever the
    # un-normalized bisection already bracketed correctly (so the rib TO is unchanged).
    bmax = b.max()
    if bmax > 0.0:
        b = b / bmax
    target = volfrac * active.sum()

    l1, l2 = 1e-9, 1e9
    x_new = x.copy()
    while (l2 - l1) / (l1 + l2) > 1e-6:
        lmid = 0.5 * (l1 + l2)
        xe = xf * (b / lmid) ** eta
        xe = np.clip(xe, np.maximum(xf - move, 0.0), np.minimum(xf + move, 1.0))
        x_new[free] = xe
        vol = apply_filter(hs, x_new)[active].sum()  # whole-domain physical volume
        if vol > target:
            l1 = lmid
        else:
            l2 = lmid
    return x_new


def oc_update_unstructured(
    x: np.ndarray,
    dc: np.ndarray,
    volumes: np.ndarray,
    filter_matrix: csr_matrix,
    *,
    volfrac: float,
    design_mask: np.ndarray,
    move: float = 0.2,
    eta: float = 0.5,
    volume_sensitivity: np.ndarray | None = None,
) -> np.ndarray:
    """One optimality-criteria step on an unstructured (tet) mesh — volume-weighted.

    The 3D-solid analogue of :func:`oc_update`. Elements have unequal volumes, so both
    the OC ratio and the volume constraint weight each element by ``volumes[e]`` (a plain
    element count would bias material toward the small tets). ``x``/``dc``/``volumes`` are
    flat ``(n,)``; ``dc = ∂C/∂x`` (already filter-chained). ``design_mask`` is the carvable
    set — non-design elements (the frozen aero skin) keep their current value. The
    bisection finds the Lagrange multiplier so the **filtered physical** volume
    ``Σ V_e ρ̃_e`` over the design region hits ``volfrac · Σ_design V_e``.

    ``volume_sensitivity`` is the filter-consistent ``∂V/∂x = Wᵀ V`` used in the OC ratio;
    pass it so the update direction matches the filtered volume (top88 form). Defaults to the
    raw element volumes (exact for an identity/unfiltered mesh). An empty design set returns
    ``x`` unchanged (a fully-frozen mesh has nothing to update).

    Known limitation (recorded, not fixed: frozen under ADR-0013 decision 3): when the
    target cannot be reached (for example ``volfrac`` below the floor that frozen elements
    put on the design region through the filter) the step drives the design elements to
    about zero and returns with no error and no warning. The caller has to compare the
    filtered volume with the target itself.
    """
    free = np.asarray(design_mask, dtype=bool)
    if not free.any():
        return x.copy()
    dv = volumes if volume_sensitivity is None else volume_sensitivity
    xf, dcf = x[free], dc[free]
    vf = volumes[free]  # true element volumes → the volume constraint + target
    sens = dv[free]  # filter-consistent ∂V/∂x → only the OC ratio denominator
    # OC ratio B_e = −(∂C/∂x)/(∂V/∂x).
    b = np.maximum(-dcf / np.maximum(sens, 1e-12), 0.0)
    # Normalize by the sensitivity scale so the fixed multiplier bounds are scale-invariant
    # (same fix as oc_update — a low-load design otherwise saturates the bisection).
    bmax = b.max()
    if bmax > 0.0:
        b = b / bmax
    target = volfrac * float(vf.sum())

    l1, l2 = 1e-9, 1e9
    x_new = x.copy()
    while (l2 - l1) / (l1 + l2) > 1e-6:
        lmid = 0.5 * (l1 + l2)
        xe = xf * (b / lmid) ** eta
        xe = np.clip(xe, np.maximum(xf - move, 0.0), np.minimum(xf + move, 1.0))
        x_new[free] = xe
        rho = filter_matrix @ x_new  # filtered physical density
        vol = float((volumes * rho)[free].sum())
        if vol > target:
            l1 = lmid
        else:
            l2 = lmid
    return x_new
