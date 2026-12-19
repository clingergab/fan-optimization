"""Tests for fanopt.topopt.plate_bending (the Reissner-Mindlin Q4 plate element)."""

from __future__ import annotations

import numpy as np
import pytest

from fanopt.topopt.plate_bending import (
    DOF_PER_NODE,
    PlateMesh,
    assemble_global_stiffness,
    element_stiffness_unit,
    solve_displacements,
)


def test_element_stiffness_symmetric():
    ke = element_stiffness_unit(nu=0.3, t=0.002, dx=0.001, dy=0.001)
    assert np.allclose(ke, ke.T)


def test_element_stiffness_shape():
    ke = element_stiffness_unit(nu=0.3, t=0.002, dx=0.001, dy=0.001)
    assert ke.shape == (12, 12)


def test_element_is_positive_semidefinite():
    ke = element_stiffness_unit(nu=0.3, t=0.002, dx=0.001, dy=0.001)
    eig = np.linalg.eigvalsh(ke)
    assert eig.min() > -1e-9 * ke.max()


def test_rigid_body_translation_has_zero_energy():
    # Uniform transverse translation (w=1, rotations=0) is a rigid-body mode:
    # no curvature, no shear -> zero strain energy.
    ke = element_stiffness_unit(nu=0.3, t=0.002, dx=0.001, dy=0.001)
    d = np.zeros(12)
    d[0::3] = 1.0  # all four w-DOFs = 1
    assert float(d @ ke @ d) == pytest.approx(0.0, abs=1e-12 * ke.max())


def test_mesh_node_and_dof_counts():
    mesh = PlateMesh(nelx=4, nely=3, dx=1.0, dy=1.0)
    assert mesh.n_nodes == 5 * 4
    assert mesh.n_dofs == 5 * 4 * DOF_PER_NODE


def test_mesh_element_dofs_length():
    mesh = PlateMesh(nelx=4, nely=3, dx=1.0, dy=1.0)
    assert mesh.element_dofs(0, 0).shape == (12,)


def test_assemble_scales_with_modulus():
    mesh = PlateMesh(nelx=3, nely=3, dx=1.0, dy=1.0)
    k1 = assemble_global_stiffness(mesh, np.ones((3, 3)), nu=0.3, t=0.01)
    k2 = assemble_global_stiffness(mesh, np.full((3, 3), 2.0), nu=0.3, t=0.01)
    assert np.allclose((k2 - 2.0 * k1).toarray(), 0.0, atol=1e-12)


def test_assemble_rejects_shape_mismatch():
    mesh = PlateMesh(nelx=3, nely=3, dx=1.0, dy=1.0)
    with pytest.raises(ValueError, match="e_elem must be"):
        assemble_global_stiffness(mesh, np.ones((2, 2)), nu=0.3, t=0.01)


def test_solve_no_free_dofs_returns_zeros():
    mesh = PlateMesh(nelx=2, nely=2, dx=1.0, dy=1.0)
    k = assemble_global_stiffness(mesh, np.ones((2, 2)), nu=0.3, t=0.01)
    f = np.ones(mesh.n_dofs)
    u = solve_displacements(k, f, np.arange(mesh.n_dofs))
    assert np.allclose(u, 0.0)


def test_clamped_square_plate_matches_analytic():
    """Uniform-load clamped square plate: w_max = 0.00126·q·a⁴/D (Timoshenko)."""
    n, a, t, e, nu, q = 20, 1.0, 0.01, 1.0, 0.3, 1.0
    dxy = a / n
    mesh = PlateMesh(n, n, dxy, dxy)
    k = assemble_global_stiffness(mesh, np.full((n, n), e), nu, t)
    f = np.zeros(mesh.n_dofs)
    for ey in range(n):
        for ex in range(n):
            for nd in mesh.element_nodes(ex, ey):
                f[DOF_PER_NODE * nd] += q * dxy * dxy / 4.0
    fixed = []
    for ix in range(n + 1):
        for iy in range(n + 1):
            if ix in (0, n) or iy in (0, n):
                nid = mesh.node_id(ix, iy)
                fixed += [3 * nid, 3 * nid + 1, 3 * nid + 2]
    u = solve_displacements(k, f, np.array(fixed))
    w_center = u[3 * mesh.node_id(n // 2, n // 2)]
    d = e * t**3 / (12 * (1 - nu**2))
    w_analytic = 0.00126 * q * a**4 / d
    assert w_center == pytest.approx(w_analytic, rel=0.03)


# --- Added by the kept-code work on 2026-12-19 (plan section 2.7) ----------------------------


def _uniform_load(mesh: PlateMesh, q: float) -> np.ndarray:
    """Lumped nodal forces of a uniform pressure: a quarter of each element's load per corner."""
    f = np.zeros(mesh.n_dofs)
    for ey in range(mesh.nely):
        for ex in range(mesh.nelx):
            for nd in mesh.element_nodes(ex, ey):
                f[DOF_PER_NODE * nd] += q * mesh.dx * mesh.dy / 4.0
    return f


def _navier_centre_coefficient() -> float:
    """w_centre·D/(q·a⁴) of a simply supported square plate under uniform load (Navier series).

    (16/π⁶) Σ_{m,n odd} (−1)^((m+n)/2 − 1) / (m·n·(m² + n²)²) = 0.0040624, the 0.00406 of
    Timoshenko & Woinowsky-Krieger, Theory of Plates and Shells, table 8.
    """
    odd = np.arange(1, 100, 2)
    m, n = np.meshgrid(odd, odd)
    terms = (-1.0) ** ((m + n) // 2 - 1) / (m * n * (m**2 + n**2) ** 2)
    return float(16.0 / np.pi**6 * terms.sum())


def test_simply_supported_square_plate_matches_the_navier_series():
    # 16 × 16 elements, t/a = 0.01, ν = 0.3. Supports: w = 0 and the rotation along the edge
    # = 0 on all four edges. Tolerance 0.5 %: the second-order mesh error of a bilinear element is
    # of order (π/16)²/12 = 0.3 %, and shear deformation adds about (t/a)² = 0.01 %.
    n, a, t, e, nu, q = 16, 1.0, 0.01, 1.0, 0.3, 1.0
    mesh = PlateMesh(n, n, a / n, a / n)
    k = assemble_global_stiffness(mesh, np.full((n, n), e), nu, t)
    fixed = []
    for ix in range(n + 1):
        for iy in range(n + 1):
            nid = mesh.node_id(ix, iy)
            if ix in (0, n):
                fixed += [3 * nid, 3 * nid + 2]
            if iy in (0, n):
                fixed += [3 * nid, 3 * nid + 1]
    u = solve_displacements(k, _uniform_load(mesh, q), np.unique(fixed))
    d = e * t**3 / (12 * (1 - nu**2))
    w_centre = u[3 * mesh.node_id(n // 2, n // 2)]
    assert w_centre == pytest.approx(_navier_centre_coefficient() * q * a**4 / d, rel=5e-3)


def test_cantilever_strip_matches_timoshenko_beam_theory_exactly():
    """ν = 0 strip under uniform load: tip w = qL⁴/(8EI) + qL²/(2κGA), per unit width.

    Exact to round-off, not just converged: with one-point shear each element carries the
    exact shear force and the exact mid-element moment of the lumped loads, which exceeds the
    distributed-load moment by qh²/8; summing, Σ[(k+½)³ + ¼(k+½)] over k = 0..n−1 is n⁴/4,
    which is qL⁴/(8EI) with no remainder.
    """
    nelx, nely, length, width, t, e, q = 10, 2, 1.0, 0.2, 0.05, 3.0, 2.0
    mesh = PlateMesh(nelx, nely, length / nelx, width / nely)
    k = assemble_global_stiffness(mesh, np.full((nely, nelx), e), 0.0, t)
    fixed = np.array([3 * mesh.node_id(0, iy) + c for iy in range(nely + 1) for c in range(3)])
    u = solve_displacements(k, _uniform_load(mesh, q), fixed)
    tip = u[[3 * mesh.node_id(nelx, iy) for iy in range(nely + 1)]]
    ei, ga = e * t**3 / 12.0, (e / 2.0) * t
    kappa = 5.0 / 6.0  # shear correction of a rectangular section, stated here on purpose
    theory = q * length**4 / (8.0 * ei) + q * length**2 / (2.0 * kappa * ga)
    assert tip == pytest.approx(theory, rel=1e-9)


@pytest.mark.parametrize("axis", [0, 1])
def test_rigid_rotation_of_the_element_has_no_energy(axis):
    # Tilted flat plate: w = x with θx = −1 (or w = y with θy = −1) has no curvature and no
    # shear strain (γ = w,x + θx), so no strain energy.
    dx, dy = 0.3, 0.2
    ke = element_stiffness_unit(nu=0.3, t=0.02, dx=dx, dy=dy)
    corners = np.array([[0.0, 0.0], [dx, 0.0], [dx, dy], [0.0, dy]])
    d = np.zeros(12)
    d[0::3] = corners[:, axis]
    d[1 + axis :: 3] = -1.0
    assert float(d @ ke @ d) == pytest.approx(0.0, abs=1e-12 * ke.max())


def test_element_has_two_hourglass_modes_known_limitation():
    """A limitation, recorded: one element has five zero-energy modes, not the three rigid ones.

    Count: 12 degrees of freedom; the 2 × 2 bending rule resists 8 − 3 = 5 rotation patterns
    (all but two uniform rotations and the in-plane twist), the one-point shear rule gives 2
    more constraints: rank 7, so 5 zero modes. Two are spurious (hourglass). Standard for
    selective reduced integration; the vetting calls it "a risk in low-density regions"
    (docs/research/v1_code_vetting_2026-12-18/3_topopt.md §4.9).
    """
    ke = element_stiffness_unit(nu=0.3, t=0.05, dx=1.0, dy=0.7)
    eig = np.linalg.eigvalsh(ke)
    assert int((np.abs(eig) < 1e-9 * eig.max()).sum()) == 5
