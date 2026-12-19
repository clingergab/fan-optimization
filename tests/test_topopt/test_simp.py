"""Tests for fanopt.topopt.simp (SIMP interpolation, density filter, OC update)."""

from __future__ import annotations

import warnings

import numpy as np
import pytest
from scipy.sparse import identity

from fanopt.topopt import plate_bending
from fanopt.topopt.design_domain import build_density_filter_unstructured
from fanopt.topopt.simp import (
    apply_filter,
    build_density_filter,
    oc_update,
    oc_update_unstructured,
    simp_modulus,
)


def test_simp_modulus_solid_is_e0():
    assert simp_modulus(np.array([1.0]), 3.0, 1300e6, 1.3)[0] == pytest.approx(1300e6)


def test_simp_modulus_void_is_emin():
    assert simp_modulus(np.array([0.0]), 3.0, 1300e6, 1.3)[0] == pytest.approx(1.3)


def test_simp_modulus_penalizes_intermediate():
    # rho=0.5, p=3 -> E ~ emin + 0.125*(e0-emin); penalization pushes below linear.
    e = simp_modulus(np.array([0.5]), 3.0, 1.0, 0.0)[0]
    assert e == pytest.approx(0.125)


def test_filter_row_sums_unity():
    hs = build_density_filter(5, 8, 1.5)
    assert np.allclose(np.asarray(hs.sum(axis=1)).ravel(), 1.0)


def test_filter_preserves_uniform_field():
    hs = build_density_filter(5, 8, 1.5)
    x = np.full((5, 8), 0.4)
    assert np.allclose(apply_filter(hs, x), 0.4)


def test_filter_rejects_nonpositive_rmin():
    with pytest.raises(ValueError, match="rmin must be"):
        build_density_filter(4, 4, 0.0)


def test_filter_smooths_a_spike():
    hs = build_density_filter(5, 5, 2.0)
    x = np.zeros((5, 5))
    x[2, 2] = 1.0
    xf = apply_filter(hs, x)
    assert xf[2, 2] < 1.0  # spike spread
    assert xf[2, 3] > 0.0  # neighbor gained material


def _uniform_problem(nely=4, nelx=6, volfrac=0.4):
    x = np.full((nely, nelx), volfrac)
    free = np.ones((nely, nelx), dtype=bool)
    active = np.ones((nely, nelx), dtype=bool)
    hs = build_density_filter(nely, nelx, 1.5)
    dc = -np.ones((nely, nelx))  # uniform sensitivity
    dv = np.ones((nely, nelx))
    return x, dc, dv, hs, free, active


def test_oc_update_hits_volume_target():
    x, dc, dv, hs, free, active = _uniform_problem()
    x_new = oc_update(x, dc, dv, hs, volfrac=0.4, free=free, active=active)
    assert apply_filter(hs, x_new)[active].sum() == pytest.approx(0.4 * active.sum(), rel=1e-3)


def test_oc_update_respects_move_and_bounds():
    x, dc, dv, hs, free, active = _uniform_problem()
    x_new = oc_update(x, dc, dv, hs, volfrac=0.4, free=free, active=active, move=0.1)
    assert x_new.min() >= 0.0
    assert x_new.max() <= 1.0
    assert np.abs(x_new - x).max() <= 0.1 + 1e-9


def test_oc_update_is_scale_invariant_in_sensitivity():
    # Compliance-minimization is scale-invariant: multiplying the compliance
    # sensitivity by any positive constant (e.g. a larger load) must give the SAME
    # density update. A regression guard for the fixed-bisection-bounds bug that broke
    # low-compliance problems (a stiff panel under light load).
    x, _, dv, hs, free, active = _uniform_problem()
    dc = -(np.arange(x.size, dtype=float).reshape(x.shape) + 1.0)  # non-uniform
    x_small = oc_update(x, dc * 1e-9, dv, hs, volfrac=0.4, free=free, active=active)
    x_large = oc_update(x, dc * 1e6, dv, hs, volfrac=0.4, free=free, active=active)
    assert np.abs(x_small - x_large).max() < 1e-9


def test_oc_update_leaves_preserved_fixed():
    nely, nelx = 4, 6
    x = np.full((nely, nelx), 0.4)
    preserved = np.zeros((nely, nelx), dtype=bool)
    preserved[0, :] = True
    x[preserved] = 1.0
    active = np.ones((nely, nelx), dtype=bool)
    free = active & ~preserved
    hs = build_density_filter(nely, nelx, 1.5)
    x_new = oc_update(
        x, -np.ones_like(x), np.ones_like(x), hs, volfrac=0.5, free=free, active=active
    )
    assert np.allclose(x_new[preserved], 1.0)


# --- unstructured (3D tet) OC update -------------------------------------------------


def _unstructured_case(n=6, n_design=4, volfrac=0.4):
    """Flat n-element case: first n_design are carvable, the rest are frozen skin (ρ=1)."""
    x = np.full(n, volfrac)
    design = np.zeros(n, dtype=bool)
    design[:n_design] = True
    x[~design] = 1.0
    volumes = np.ones(n)
    filt = identity(n, format="csr")  # identity filter isolates the OC math
    dc = -np.ones(n)  # uniform compliance sensitivity
    return x, dc, volumes, filt, design


def test_oc_unstructured_hits_volume_weighted_target():
    x, dc, volumes, filt, design = _unstructured_case()
    x_new = oc_update_unstructured(x, dc, volumes, filt, volfrac=0.4, design_mask=design)
    vol = (volumes * x_new)[design].sum()
    assert vol == pytest.approx(0.4 * volumes[design].sum(), rel=1e-3)


def test_oc_unstructured_weights_by_volume():
    # Two design elements, equal (uniform) sensitivity but unequal volume. The volume
    # target must be met by MASS (V·ρ), so the big element cannot simply mirror the small.
    x = np.array([0.5, 0.5])
    volumes = np.array([1.0, 4.0])
    filt = identity(2, format="csr")
    design = np.array([True, True])
    x_new = oc_update_unstructured(x, -np.ones(2), volumes, filt, volfrac=0.4, design_mask=design)
    assert (volumes * x_new).sum() == pytest.approx(0.4 * volumes.sum(), rel=1e-3)


def test_oc_unstructured_leaves_frozen_fixed():
    x, dc, volumes, filt, design = _unstructured_case()
    x_new = oc_update_unstructured(x, dc, volumes, filt, volfrac=0.4, design_mask=design)
    assert np.allclose(x_new[~design], 1.0)  # frozen skin untouched


def test_oc_unstructured_respects_move_limit():
    x, dc, volumes, filt, design = _unstructured_case()
    x_new = oc_update_unstructured(x, dc, volumes, filt, volfrac=0.4, design_mask=design, move=0.1)
    assert np.abs(x_new - x)[design].max() <= 0.1 + 1e-9
    assert x_new.min() >= 0.0 and x_new.max() <= 1.0


def test_oc_unstructured_scale_invariant():
    x, _, volumes, filt, design = _unstructured_case()
    dc = -(np.arange(6, dtype=float) + 1.0)
    a = oc_update_unstructured(x, dc * 1e-9, volumes, filt, volfrac=0.4, design_mask=design)
    b = oc_update_unstructured(x, dc * 1e6, volumes, filt, volfrac=0.4, design_mask=design)
    assert np.abs(a - b).max() < 1e-9


def test_oc_unstructured_empty_design_returns_unchanged():
    # A fully-frozen mesh (no carvable elements) must not crash on b.max() of an empty array.
    x = np.array([1.0, 1.0, 1.0])
    out = oc_update_unstructured(
        x,
        -np.ones(3),
        np.ones(3),
        identity(3, format="csr"),
        volfrac=0.4,
        design_mask=np.zeros(3, dtype=bool),
    )
    assert np.array_equal(out, x)


def test_oc_unstructured_volume_sensitivity_changes_direction():
    # A larger volume-sensitivity on element 0 makes it "cost more" per unit density, so it
    # gets less material than element 1 despite equal compliance sensitivity.
    x = np.full(2, 0.5)
    design = np.array([True, True])
    out = oc_update_unstructured(
        x,
        -np.ones(2),
        np.ones(2),
        identity(2, format="csr"),
        volfrac=0.5,
        design_mask=design,
        volume_sensitivity=np.array([4.0, 1.0]),
    )
    assert out[0] < out[1]


def test_oc_unstructured_moves_material_to_sensitive_elements():
    # Element 0 far more compliance-sensitive than element 1 -> gets more material.
    x = np.full(4, 0.5)
    design = np.array([True, True, False, False])
    x[~design] = 1.0
    x_new = oc_update_unstructured(
        x,
        np.array([-10.0, -1.0, 0.0, 0.0]),
        np.ones(4),
        identity(4, format="csr"),
        volfrac=0.5,
        design_mask=design,
    )
    assert x_new[0] > x_new[1]


# --- Added by the kept-code work on 2026-12-19 (plan section 2.6; simp.py is frozen) ---------


def test_structured_filter_weights_of_three_cells_in_a_row():
    # Weights max(0, 1.5 − distance), rows normalised. End cell: (1.5, 0.5, 0) / 2.0.
    # Middle cell: (0.5, 1.5, 0.5) / 2.5.
    hs = build_density_filter(1, 3, 1.5).toarray()
    expected = [[0.75, 0.25, 0.0], [0.2, 0.6, 0.2], [0.0, 0.25, 0.75]]
    assert hs == pytest.approx(np.array(expected), rel=1e-12, abs=1e-15)


def test_structured_filter_leaves_out_cells_beyond_the_radius():
    # 5 × 5 grid, radius 2.2, centre cell (index 12). Cells a knight's move away are at
    # √5 ≈ 2.236 and the corners at 2√2 ≈ 2.83: both beyond the radius, so weight zero.
    row = build_density_filter(5, 5, 2.2).toarray()[12]
    knights_and_corners = [1, 3, 5, 9, 15, 19, 21, 23, 0, 4, 20, 24]
    assert np.all(row[knights_and_corners] == 0.0)


def test_structured_filter_centre_row_of_a_five_by_five_grid_by_hand():
    # Radius 2.2: self 2.2, four at distance 1 → 1.2, four at √2 → 2.2 − √2, four at 2 → 0.2.
    # Row sum 2.2 + 4.8 + 4(2.2 − √2) + 0.8 = 16.6 − 4√2; the cell two to the left gets 0.2 of it.
    row = build_density_filter(5, 5, 2.2).toarray()[12]
    assert row[10] == pytest.approx(0.2 / (16.6 - 4.0 * np.sqrt(2.0)), rel=1e-12)


def test_simp_modulus_slope_matches_finite_differences():
    # dE/dρ = p·ρ^(p−1)·(E0 − Emin) = 3 · 0.37² · (1300e6 − 1.3) = 533,909,999.466 (example
    # moduli). For a cubic the central difference is off by exactly h²·(E0 − Emin): 2.4e-8 of
    # the slope at h = 1e-4.
    h = 1.0e-4
    e_plus = simp_modulus(np.array([0.37 + h]), 3.0, 1300e6, 1.3)[0]
    e_minus = simp_modulus(np.array([0.37 - h]), 3.0, 1300e6, 1.3)[0]
    assert (e_plus - e_minus) / (2.0 * h) == pytest.approx(533_909_999.466, rel=1e-6)


# Two equal cells at x = 0.3, sensitivities −4 and −1, no filtering, volume fraction 0.3.
# The optimality-criteria rule x_new = x·(B/λ)^½ with B ∝ −∂C/∂x gives x_new in the ratio
# √4 : √1 = 2 : 1; the volume constraint makes them sum to 0.6: (0.4, 0.2), inside the move
# limit 0.2. The multiplier is bisected to 1e-6, so x is good to about 1e-6.


def test_oc_update_of_two_cells_obeys_the_optimality_condition():
    everything = np.ones((1, 2), dtype=bool)
    x_new = oc_update(
        np.array([[0.3, 0.3]]),
        np.array([[-4.0, -1.0]]),
        np.ones((1, 2)),
        identity(2, format="csr"),
        volfrac=0.3,
        free=everything,
        active=everything,
    )
    assert x_new.ravel() == pytest.approx([0.4, 0.2], rel=1e-5)


def test_oc_update_unstructured_of_two_cells_obeys_the_optimality_condition():
    x_new = oc_update_unstructured(
        np.array([0.3, 0.3]),
        np.array([-4.0, -1.0]),
        np.ones(2),
        identity(2, format="csr"),
        volfrac=0.3,
        design_mask=np.ones(2, dtype=bool),
    )
    assert x_new == pytest.approx([0.4, 0.2], rel=1e-5)


def test_oc_update_with_no_sensitivity_stays_finite_and_within_the_move_limit():
    x = np.full((2, 3), 0.5)
    everything = np.ones((2, 3), dtype=bool)
    x_new = oc_update(
        x,
        np.zeros((2, 3)),
        np.ones((2, 3)),
        identity(6, format="csr"),
        volfrac=0.3,
        free=everything,
        active=everything,
        move=0.2,
    )
    assert np.all(np.isfinite(x_new)) and np.abs(x_new - x).max() <= 0.2 + 1e-12


def test_oc_update_unstructured_with_no_sensitivity_stays_finite_and_within_the_move_limit():
    x = np.full(6, 0.5)
    x_new = oc_update_unstructured(
        x,
        np.zeros(6),
        np.ones(6),
        identity(6, format="csr"),
        volfrac=0.3,
        design_mask=np.ones(6, dtype=bool),
        move=0.2,
    )
    assert np.all(np.isfinite(x_new)) and np.abs(x_new - x).max() <= 0.2 + 1e-12


def test_oc_unstructured_conserves_filtered_volume_through_a_real_filter():
    # A seeded cloud with unequal volumes and a cone filter. The start x = 0.5 already has the
    # target filtered volume (filter rows sum to 1), so the target is reachable; the update must
    # land on Σ V·(W x) = 0.5 · Σ V. Multiplier bisected to 1e-6, so the volume is good to ~1e-6.
    rng = np.random.default_rng(4)
    centroids = rng.uniform(0.0, 1.0, size=(60, 3))
    volumes = rng.uniform(0.5, 2.0, size=60)
    w = build_density_filter_unstructured(centroids, 0.35, volumes)
    x_new = oc_update_unstructured(
        np.full(60, 0.5),
        -rng.uniform(0.1, 1.0, size=60),
        volumes,
        w,
        volfrac=0.5,
        design_mask=np.ones(60, dtype=bool),
        volume_sensitivity=w.T @ volumes,
    )
    assert float(volumes @ (w @ x_new)) == pytest.approx(0.5 * volumes.sum(), rel=1e-5)


def test_plate_compliance_sensitivity_matches_finite_differences():
    """dC/dρ_e = −p·ρ^(p−1)·(E0 − Emin)·u_eᵀ K_unit u_e, against a central difference of C = fᵀu.

    6 × 4 plate clamped on one edge, point load on the far edge, seeded densities 0.3–1, example
    moduli. The difference never uses the formula. Step 1e-4: truncation is of order h² = 1e-8,
    round-off of the solves about 1e-6, so 1e-4 is a wide margin; a wrong exponent or sign is
    an error of order one.
    """
    nelx, nely, d, nu, t = 6, 4, 0.1, 0.3, 0.02
    penal, e0, emin = 3.0, 1300e6, 1.3
    mesh = plate_bending.PlateMesh(nelx, nely, d, d)
    rho = np.random.default_rng(5).uniform(0.3, 1.0, size=(nely, nelx))
    f = np.zeros(mesh.n_dofs)
    f[plate_bending.DOF_PER_NODE * mesh.node_id(nelx, nely // 2)] = 1.0
    fixed = np.array([3 * mesh.node_id(0, iy) + c for iy in range(nely + 1) for c in range(3)])

    def solve(density):
        k = plate_bending.assemble_global_stiffness(
            mesh, simp_modulus(density, penal, e0, emin), nu, t
        )
        return plate_bending.solve_displacements(k, f, fixed)

    u = solve(rho)
    ke_unit = plate_bending.element_stiffness_unit(nu, t, d, d)
    h = 1.0e-4
    formula, difference = [], []
    for ey in range(nely):
        for ex in range(nelx):
            u_e = u[mesh.element_dofs(ex, ey)]
            slope = penal * rho[ey, ex] ** (penal - 1) * (e0 - emin)
            formula.append(-slope * (u_e @ ke_unit @ u_e))
            step = np.zeros_like(rho)
            step[ey, ex] = h
            difference.append((f @ solve(rho + step) - f @ solve(rho - step)) / (2.0 * h))
    assert formula == pytest.approx(difference, rel=1e-4)


# --- Added on 2026-12-19 (plan section 4.2, conflict 2; the operator's answer: record it) -----
# Known limitation of the frozen module, recorded so that it cannot change unnoticed. These are
# not pass marks: an update that cannot reach its target ought to say so. They change with the
# structure ADR (ADR-0013 decision 3), not before.


def test_oc_update_returns_silently_when_the_target_is_unreachable_known_limitation():
    # Four equal cells, two preserved at 1: the volume fraction cannot go below 2/4 = 0.5.
    # Asked for 0.1, the step empties the free cells and returns: 0.50, no error, no warning.
    x = np.array([[1.0, 1.0, 0.15, 0.15]])
    free = np.array([[False, False, True, True]])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        x_new = oc_update(
            x,
            -np.ones((1, 4)),
            np.ones((1, 4)),
            identity(4, format="csr"),
            volfrac=0.1,
            free=free,
            active=np.ones((1, 4), dtype=bool),
        )
    assert x_new.mean() == pytest.approx(0.5, abs=1e-4)


def test_oc_update_unstructured_returns_silently_when_the_target_is_unreachable_known_limitation():
    # A frozen cell at 1 (volume 3) one unit from a design cell (volume 1), cone filter of radius
    # 1.5. The design cell's weights are (1.5 − 1)·3 and 1.5·1, equal, so its filtered density is
    # ρ̃ = 0.5·1 + 0.5·x ≥ 0.5: the frozen cell bleeds through the filter. Asked for 0.1, the step
    # empties the design cell and returns: 0.50, no error, no warning.
    volumes = np.array([3.0, 1.0])
    w = build_density_filter_unstructured(np.array([[0.0, 0, 0], [1.0, 0, 0]]), 1.5, volumes)
    design = np.array([False, True])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        x_new = oc_update_unstructured(
            np.array([1.0, 0.15]),
            -np.ones(2),
            volumes,
            w,
            volfrac=0.1,
            design_mask=design,
        )
    assert (w @ x_new)[design] == pytest.approx([0.5], abs=1e-4)
