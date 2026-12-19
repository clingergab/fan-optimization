"""Tests for the anisotropic linear-elastic FEA. Requires scikit-fem."""

from __future__ import annotations

import importlib.util

import numpy as np
import pytest

if importlib.util.find_spec("skfem") is None:
    pytest.skip("scikit-fem required", allow_module_level=True)

from skfem import MeshTet

from fanopt.topopt.design_domain import (
    build_density_filter_unstructured,
    revolution_material_frames,
    tet_centroids_and_volumes,
)
from fanopt.topopt.fea import (
    assemble_global_stiffness,
    build_fea_model,
    compliance,
    element_strain_energies,
    element_strains,
    element_stresses,
    solve_displacements,
    solve_displacements_multi,
)
from fanopt.topopt.material import isotropic_stiffness, transversely_isotropic_stiffness

_C_ISO = isotropic_stiffness(1.0e9, 0.3)


def _cube(refine: int = 2) -> tuple[np.ndarray, np.ndarray]:
    m = MeshTet().refined(refine)
    return m.p.T.copy(), m.t.T.copy()


def _nodal_field_to_dofs(model, field: np.ndarray) -> np.ndarray:
    u = np.zeros(model.n_dofs)
    nd = model.basis.nodal_dofs
    for c in range(3):
        u[nd[c]] = field[:, c]
    return u


def test_volumes_sum_to_unit_cube():
    nodes, tets = _cube(2)
    model = build_fea_model(nodes, tets, _C_ISO, np.array([], dtype=int))
    assert model.volumes.sum() == pytest.approx(1.0)


def test_patch_uniaxial_strain_reproduced_exactly():
    nodes, tets = _cube(1)
    model = build_fea_model(nodes, tets, _C_ISO, np.array([], dtype=int))
    field = np.zeros_like(nodes)
    field[:, 0] = 0.01 * nodes[:, 0]  # u_x = 0.01 x → ε_xx = 0.01
    eps = element_strains(model, _nodal_field_to_dofs(model, field))
    assert np.allclose(eps, [0.01, 0, 0, 0, 0, 0], atol=1e-12)


def test_patch_shear_strain_reproduced_exactly():
    nodes, tets = _cube(1)
    model = build_fea_model(nodes, tets, _C_ISO, np.array([], dtype=int))
    field = np.zeros_like(nodes)
    field[:, 0] = 0.02 * nodes[:, 1]  # u_x = 0.02 y → engineering γ_xy = 0.02 (slot 5)
    eps = element_strains(model, _nodal_field_to_dofs(model, field))
    assert np.allclose(eps[:, 5], 0.02, atol=1e-12) and np.allclose(eps[:, :5], 0.0, atol=1e-12)


def test_stress_equals_C_times_strain():
    nodes, tets = _cube(1)
    model = build_fea_model(nodes, tets, _C_ISO, np.array([], dtype=int))
    field = np.zeros_like(nodes)
    field[:, 0] = 0.01 * nodes[:, 0]
    u = _nodal_field_to_dofs(model, field)
    sig = element_stresses(model, u)
    assert np.allclose(sig[0], _C_ISO @ np.array([0.01, 0, 0, 0, 0, 0]))


def test_stiffness_is_symmetric():
    nodes, tets = _cube(2)
    model = build_fea_model(nodes, tets, _C_ISO, np.array([], dtype=int))
    k = assemble_global_stiffness(model)
    assert abs(k - k.T).max() < 1.0  # Pa-scale noise on ~1e9 entries


def test_rigid_translation_has_no_strain_energy():
    nodes, tets = _cube(2)
    model = build_fea_model(nodes, tets, _C_ISO, np.array([], dtype=int))
    k = assemble_global_stiffness(model)
    trans = np.zeros_like(nodes)
    trans[:, 0] = 1.0  # uniform +x translation
    ku = k @ _nodal_field_to_dofs(model, trans)
    assert np.abs(ku).max() < 1.0  # negligible vs ~1e9 stiffness


def test_cantilever_deflects_in_load_direction():
    nodes, tets = _cube(3)
    support = np.nonzero(nodes[:, 0] < 1e-9)[0]
    model = build_fea_model(nodes, tets, _C_ISO, support)
    forces = np.zeros_like(nodes)
    tip = np.nonzero(nodes[:, 0] > 1 - 1e-9)[0]
    forces[tip, 2] = 1.0 / len(tip)  # +z shear at the far face
    u, f = solve_displacements(model, forces)
    tip_dz = u[model.basis.nodal_dofs[2, tip]].mean()
    assert tip_dz > 0.0
    assert compliance(u, f) > 0.0


def test_multi_solve_matches_single_solve_per_load():
    # Factorize-once/back-substitute must reproduce the per-load direct solve exactly.
    nodes, tets = _cube(3)
    support = np.nonzero(nodes[:, 0] < 1e-9)[0]
    model = build_fea_model(nodes, tets, _C_ISO, support)
    tip = np.nonzero(nodes[:, 0] > 1 - 1e-9)[0]
    loads = []
    for axis in (0, 1, 2):
        fce = np.zeros_like(nodes)
        fce[tip, axis] = 1.0 / len(tip)
        loads.append(fce)
    k = assemble_global_stiffness(model)
    multi = solve_displacements_multi(model, loads, k)
    for fce, (u_m, _) in zip(loads, multi, strict=True):
        u_s, _ = solve_displacements(model, fce, k)
        assert np.allclose(u_m, u_s, atol=1e-10)


def test_element_energies_sum_to_compliance():
    nodes, tets = _cube(2)
    support = np.nonzero(nodes[:, 0] < 1e-9)[0]
    model = build_fea_model(nodes, tets, _C_ISO, support)
    forces = np.zeros_like(nodes)
    tip = np.nonzero(nodes[:, 0] > 1 - 1e-9)[0]
    forces[tip, 2] = 1.0 / len(tip)
    u, f = solve_displacements(model, forces)
    assert element_strain_energies(model, u).sum() == pytest.approx(compliance(u, f), rel=1e-6)


def test_material_frames_identity_matches_global():
    nodes, tets = _cube(1)
    frames = np.broadcast_to(np.eye(3), (len(tets), 3, 3)).copy()
    with_frames = build_fea_model(
        nodes, tets, _C_ISO, np.array([], dtype=int), material_frames=frames
    )
    global_frame = build_fea_model(nodes, tets, _C_ISO, np.array([], dtype=int))
    assert np.allclose(with_frames.base_stiffness, global_frame.base_stiffness)


def test_density_scales_stiffness_by_penal_power():
    nodes, tets = _cube(2)
    model = build_fea_model(nodes, tets, _C_ISO, np.array([], dtype=int))
    k_full = assemble_global_stiffness(model)
    k_half = assemble_global_stiffness(model, density=0.5 * np.ones(len(tets)), penal=3.0)
    assert abs(k_half - 0.125 * k_full).max() < 1.0  # 0.5^3 = 0.125


def test_weak_build_axis_is_more_compliant_than_strong():
    # Transversely isotropic: axis-3 (z) weak (E_z<E_xy). Pull the cube axially along z
    # (weak) vs x (strong); equal load, identical geometry → z is more compliant.
    nodes, tets = _cube(2)
    c = transversely_isotropic_stiffness(1.30e9, 1.00e9, 0.38, 0.38, 0.28e9)

    def axial_compliance(axis: int) -> float:
        support = np.nonzero(nodes[:, axis] < 1e-9)[0]
        model = build_fea_model(nodes, tets, c, support)
        forces = np.zeros_like(nodes)
        far = np.nonzero(nodes[:, axis] > 1 - 1e-9)[0]
        forces[far, axis] = 1.0 / len(far)
        u, f = solve_displacements(model, forces)
        return compliance(u, f)

    assert axial_compliance(2) > axial_compliance(0)


# --- Added by the kept-code work on 2026-12-19 (plan section 2.5; fea.py is frozen) ---------
# Statements that are exactly true of linear tetrahedra. Nothing here asserts that a bending
# answer is right: this element is too stiff in bending (ADR-0013 decision 3).

# Example transversely isotropic constants (Pa); any admissible set would do.
_C_TI = transversely_isotropic_stiffness(1.30e9, 1.00e9, 0.38, 0.30, 0.28e9)


def _distorted_cube() -> tuple[np.ndarray, np.ndarray]:
    """Unit cube, 125 nodes (spacing 0.25), inner nodes moved by up to 0.04 (seeded)."""
    nodes, tets = _cube(2)
    inner = np.all((nodes > 1e-9) & (nodes < 1 - 1e-9), axis=1)
    nodes[inner] += np.random.default_rng(7).uniform(-0.04, 0.04, size=(int(inner.sum()), 3))
    return nodes, tets


def _box(lengths, divisions) -> tuple[np.ndarray, np.ndarray]:
    axes = [np.linspace(0.0, length, n + 1) for length, n in zip(lengths, divisions, strict=True)]
    m = MeshTet.init_tensor(*axes)
    return np.ascontiguousarray(m.p.T), np.ascontiguousarray(m.t.T)


def _face_traction_forces(nodes, tets, axis: int, coord: float, traction) -> np.ndarray:
    """Consistent nodal forces of a uniform traction on the face ``x[axis] == coord``.

    A linear triangle under uniform traction puts (area / 3) · traction on each corner.
    """
    corners = ([0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3])
    faces = np.concatenate([tets[:, c] for c in corners])
    on_face = np.all(np.abs(nodes[faces][:, :, axis] - coord) < 1e-12, axis=1)
    forces = np.zeros_like(nodes)
    for tri in faces[on_face]:
        a, b, c = nodes[tri]
        forces[tri] += 0.5 * np.linalg.norm(np.cross(b - a, c - a)) / 3.0 * np.asarray(traction)
    return forces


def _linear_field():
    """A seeded general displacement gradient A (u = A·x) and its Voigt strain sym(A)."""
    a = np.random.default_rng(11).uniform(-1.0, 1.0, size=(3, 3))
    voigt = np.array(
        [a[0, 0], a[1, 1], a[2, 2], a[1, 2] + a[2, 1], a[0, 2] + a[2, 0], a[0, 1] + a[1, 0]]
    )
    return a, voigt


def test_patch_general_linear_field_strain_is_exact_on_a_distorted_mesh():
    # Patch test: u = A·x is in the element space, so every element strain is sym(A) exactly.
    nodes, tets = _distorted_cube()
    model = build_fea_model(nodes, tets, _C_TI, np.array([], dtype=int))
    a, voigt = _linear_field()
    eps = element_strains(model, _nodal_field_to_dofs(model, nodes @ a.T))
    assert np.abs(eps - voigt).max() < 1e-12


def test_patch_linear_field_leaves_inner_nodes_in_equilibrium():
    # Uniform strain in a uniform material is a uniform stress: div σ = 0, so K·u vanishes at
    # every node that is not on the boundary.
    nodes, tets = _distorted_cube()
    model = build_fea_model(nodes, tets, _C_TI, np.array([], dtype=int))
    a, _ = _linear_field()
    k = assemble_global_stiffness(model)
    u = _nodal_field_to_dofs(model, nodes @ a.T)
    inner = np.all((nodes > 1e-9) & (nodes < 1 - 1e-9), axis=1)
    residual = (k @ u)[model.basis.nodal_dofs[:, inner]]
    assert np.abs(residual).max() < 1e-12 * abs(k).max() * np.abs(u).max()


def test_patch_energy_is_volume_times_energy_density():
    # uᵀKu = V · εᵀCε for a uniform strain; V = 1 for the unit cube.
    nodes, tets = _distorted_cube()
    model = build_fea_model(nodes, tets, _C_TI, np.array([], dtype=int))
    a, voigt = _linear_field()
    u = _nodal_field_to_dofs(model, nodes @ a.T)
    k = assemble_global_stiffness(model)
    assert float(u @ (k @ u)) == pytest.approx(1.0 * voigt @ _C_TI @ voigt, rel=1e-10)


@pytest.mark.parametrize("axis", [0, 1, 2])
def test_rigid_rotation_produces_no_force(axis):
    # Small rigid rotation u = ω × x has zero linear strain, so K·u = 0.
    nodes, tets = _distorted_cube()
    model = build_fea_model(nodes, tets, _C_TI, np.array([], dtype=int))
    omega = np.zeros(3)
    omega[axis] = 1.0
    u = _nodal_field_to_dofs(model, np.cross(omega, nodes))
    k = assemble_global_stiffness(model)
    assert np.abs(k @ u).max() < 1e-12 * abs(k).max() * np.abs(u).max()


def test_stiffness_is_symmetric_to_round_off_with_an_anisotropic_material():
    # K = Σ ∫ BᵀCB with symmetric C is symmetric.
    nodes, tets = _distorted_cube()
    model = build_fea_model(nodes, tets, _C_TI, np.array([], dtype=int))
    k = assemble_global_stiffness(model)
    assert abs(k - k.T).max() < 1e-12 * abs(k).max()


def test_free_body_stiffness_has_no_negative_eigenvalue():
    # uᵀKu is a strain energy with a positive-definite C: never negative.
    nodes, tets = _distorted_cube()
    model = build_fea_model(nodes, tets, _C_TI, np.array([], dtype=int))
    eig = np.linalg.eigvalsh(assemble_global_stiffness(model).toarray())
    assert eig.min() > -1e-9 * eig.max()


def test_free_body_has_exactly_six_zero_energy_modes():
    # An unsupported connected solid has three translations and three rotations, nothing else.
    nodes, tets = _distorted_cube()
    model = build_fea_model(nodes, tets, _C_TI, np.array([], dtype=int))
    eig = np.linalg.eigvalsh(assemble_global_stiffness(model).toarray())
    assert int((np.abs(eig) < 1e-9 * eig.max()).sum()) == 6


def test_element_energies_match_the_assembled_stiffness_at_any_density():
    # uᵀK(ρ)u = Σ ρ_e^p · V_e εᵀCε for ANY u: ties the B-matrix path to the assembled matrix.
    nodes, tets = _distorted_cube()
    model = build_fea_model(nodes, tets, _C_TI, np.array([], dtype=int))
    rng = np.random.default_rng(3)
    rho = rng.uniform(0.2, 1.0, size=len(tets))
    u = rng.uniform(-1.0, 1.0, size=model.n_dofs)
    k = assemble_global_stiffness(model, density=rho, penal=3.0)
    expected = float((rho**3 * element_strain_energies(model, u)).sum())
    assert float(u @ (k @ u)) == pytest.approx(expected, rel=1e-10)


def _bar_in_tension():
    """1 × 0.2 × 0.1 m bar, E = 2 GPa, ν = 0, clamped at x = 0, 50 kPa pulling the end face."""
    nodes, tets = _box((1.0, 0.2, 0.1), (10, 2, 1))
    support = np.nonzero(nodes[:, 0] < 1e-12)[0]
    model = build_fea_model(nodes, tets, isotropic_stiffness(2.0e9, 0.0), support)
    forces = _face_traction_forces(nodes, tets, 0, 1.0, [50.0e3, 0.0, 0.0])
    u, f = solve_displacements(model, forces)
    return nodes, model, u, f


def test_bar_in_tension_stretches_by_sigma_l_over_e():
    # Hooke: with ν = 0 the clamp does not disturb uniaxial stress, u_x = σx/E is linear and so
    # exact for this element. End displacement σL/E = 50e3 · 1 / 2e9 = 2.5e-5 m.
    nodes, model, u, _ = _bar_in_tension()
    end = np.nonzero(nodes[:, 0] > 1.0 - 1e-12)[0]
    assert u[model.basis.nodal_dofs[0, end]] == pytest.approx(2.5e-5, rel=1e-9)


def test_bar_in_tension_carries_the_applied_stress_in_every_element():
    # σ_xx = 50 kPa everywhere, all other components zero.
    _, model, u, _ = _bar_in_tension()
    expected = np.tile([50.0e3, 0.0, 0.0, 0.0, 0.0, 0.0], (len(model.tets), 1))
    assert element_stresses(model, u) == pytest.approx(expected, rel=1e-9, abs=5.0e-5)


def test_bar_in_tension_work_equals_force_times_end_displacement():
    # fᵀu = F · δ with F = σA = 50e3 · 0.02 = 1000 N and δ = 2.5e-5 m: 0.025 J.
    _, _, u, f = _bar_in_tension()
    assert compliance(u, f) == pytest.approx(0.025, rel=1e-9)


def _loaded_cantilever_cube():
    nodes, tets = _cube(2)
    support = np.nonzero(nodes[:, 0] < 1e-9)[0]
    model = build_fea_model(nodes, tets, _C_TI, support)
    forces = _face_traction_forces(nodes, tets, 0, 1.0, [3.0e3, -2.0e3, 5.0e3])
    return nodes, model, forces, support


def test_supported_nodes_do_not_move():
    _, model, forces, _ = _loaded_cantilever_cube()
    u, _ = solve_displacements(model, forces)
    assert np.all(u[model.support_dofs] == 0.0)


def test_supported_nodes_do_not_move_in_the_multi_load_solve():
    _, model, forces, _ = _loaded_cantilever_cube()
    ((u, _),) = solve_displacements_multi(model, [forces], assemble_global_stiffness(model))
    assert np.all(u[model.support_dofs] == 0.0)


def test_total_reaction_balances_total_applied_load():
    # Reactions are K·u − f at the supports; statics requires Σ reaction = −Σ load, per axis.
    # The load is the traction (3, −2, 5) kPa on a unit face.
    _, model, forces, support = _loaded_cantilever_cube()
    u, f = solve_displacements(model, forces)
    reaction = (assemble_global_stiffness(model) @ u - f)[model.basis.nodal_dofs[:, support]]
    assert reaction.sum(axis=1) == pytest.approx([-3.0e3, 2.0e3, -5.0e3], rel=1e-9)


def test_free_nodes_are_in_equilibrium_after_a_solve():
    _, model, forces, _ = _loaded_cantilever_cube()
    u, f = solve_displacements(model, forces)
    residual = assemble_global_stiffness(model) @ u - f
    free = np.setdiff1d(np.arange(model.n_dofs), model.support_dofs)
    assert np.abs(residual[free]).max() < 1e-9 * np.abs(f).max()


def test_cantilever_approaches_beam_theory_from_below_under_refinement():
    """A trend, not an accuracy claim: this element is too stiff in bending.

    10 × 1 × 1 beam, E = 1, ν = 0, clamped at x = 0, end shear P spread over the end face;
    meshes of 20×2×2, 40×4×4 and 80×8×8 divisions. Beam theory (Timoshenko):
    δ = PL³/(3EI) + PL/(κGA), I = 1/12, G = E/2, A = 1, κ = 5/6. A displacement-based
    element can only be too stiff, so the work-conjugate deflection fᵀu/P stays under the
    theory and rises toward it as the mesh is refined. No value of the ratio is asserted.
    """
    load = 1.0e-3
    theory = load * 10.0**3 / (3.0 * 1.0 / 12.0) + load * 10.0 / ((5.0 / 6.0) * 0.5 * 1.0)
    ratios = []
    for nx, n in ((20, 2), (40, 4), (80, 8)):
        nodes, tets = _box((10.0, 1.0, 1.0), (nx, n, n))
        support = np.nonzero(nodes[:, 0] < 1e-12)[0]
        model = build_fea_model(nodes, tets, isotropic_stiffness(1.0, 0.0), support)
        forces = _face_traction_forces(nodes, tets, 0, 10.0, [0.0, 0.0, load])
        u, f = solve_displacements(model, forces)
        ratios.append(compliance(u, f) / load / theory)
    assert 0.0 < ratios[0] < ratios[1] < ratios[2] < 1.0


# --- Added by the kept-code work on 2026-12-19 (plan section 2.6) ----------------------------
# The sensitivity chain of the tetrahedral path. The plan lists these under simp.py; they are
# here because they need scikit-fem and this is the file that gates on it.


def _sensitivity_cantilever():
    """1 × 0.3 × 0.2 cantilever (360 tets), ν = 0.3, end shear; compliance as a function of ρ."""
    nodes, tets = _box((1.0, 0.3, 0.2), (10, 3, 2))
    support = np.nonzero(nodes[:, 0] < 1e-12)[0]
    model = build_fea_model(nodes, tets, isotropic_stiffness(1.0, 0.3), support)
    forces = _face_traction_forces(nodes, tets, 0, 1.0, [0.0, 0.0, 1.0])

    def solve(rho):
        k = assemble_global_stiffness(model, density=rho, penal=3.0)
        return solve_displacements(model, forces, k)

    return nodes, tets, model, solve


# Both tests: central difference with step 1e-4 on 12 seeded elements. Truncation is of order
# h² = 1e-8 and the round-off of two solves about 1e-6 of the slope, so 1e-4 is a wide margin;
# a wrong exponent, sign or filter transpose is an error of order one. The difference never
# uses the formula.


def test_compliance_sensitivity_matches_finite_differences_on_the_tet_path():
    # C = fᵀu with K(ρ) = Σ ρ_e^p K_e: dC/dρ_e = −p·ρ_e^(p−1)·u_eᵀK_e u_e (self-adjoint).
    _, tets, model, solve = _sensitivity_cantilever()
    rng = np.random.default_rng(5)
    rho = rng.uniform(0.3, 1.0, size=len(tets))
    u, _ = solve(rho)
    formula = -3.0 * rho**2 * element_strain_energies(model, u)
    chosen = rng.choice(len(tets), size=12, replace=False)
    difference = []
    for e in chosen:
        step = np.zeros(len(tets))
        step[e] = 1.0e-4
        up, down = solve(rho + step), solve(rho - step)
        difference.append((compliance(*up) - compliance(*down)) / 2.0e-4)
    assert formula[chosen] == pytest.approx(np.array(difference), rel=1e-4)


def test_filtered_sensitivity_matches_finite_differences():
    # With ρ = W·x (the unstructured density filter), the chain rule gives dC/dx = Wᵀ·dC/dρ.
    nodes, tets, model, solve = _sensitivity_cantilever()
    centroids, volumes = tet_centroids_and_volumes(nodes, tets)
    w = build_density_filter_unstructured(centroids, 0.15, volumes)
    rng = np.random.default_rng(6)
    x = rng.uniform(0.3, 1.0, size=len(tets))
    u, _ = solve(w @ x)
    formula = w.T @ (-3.0 * (w @ x) ** 2 * element_strain_energies(model, u))
    chosen = rng.choice(len(tets), size=12, replace=False)
    difference = []
    for e in chosen:
        step = np.zeros(len(tets))
        step[e] = 1.0e-4
        up, down = solve(w @ (x + step)), solve(w @ (x - step))
        difference.append((compliance(*up) - compliance(*down)) / 2.0e-4)
    assert formula[chosen] == pytest.approx(np.array(difference), rel=1e-4)


# --- Added with the material-frame fix on 2026-12-19 (plan section 3.5; ADR-0013 decision 4) --
# The check of design_domain's frames on the live path into this module's assembly. It is here
# because it needs scikit-fem and this is the file that gates on it. fea.py is not changed.


@pytest.mark.parametrize(("angle_deg", "modulus_along_y"), [(0.0, 1.0e9), (90.0, 1.3e9)])
def test_fea_model_uses_the_frames_so_that_a_bar_along_y_is_weak_at_theta_zero_and_strong_at_ninety(
    angle_deg, modulus_along_y
):
    # A 0.1 × 1 × 0.1 m bar along y, clamped at y = 0, 50 kPa pulling the end face. Every
    # element is given the frame of an element at angle θ about +z. At θ = 0 the bar's axis is
    # that element's width (weak, E_z = 1.0 GPa); at θ = 90° it is its radial direction (strong,
    # E_p = 1.3 GPa). With both Poisson ratios zero the clamp does not disturb uniaxial stress,
    # so the end moves by σL/E exactly (Hooke; a linear field is exact for this element):
    # 5.0e-5 m and 50e3 / 1.3e9 = 3.846e-5 m. Example constants, not a material datum.
    stiffness = transversely_isotropic_stiffness(1.3e9, 1.0e9, 0.0, 0.0, 0.28e9)
    t = np.radians(angle_deg)
    frame = revolution_material_frames(np.array([[0.1 * np.cos(t), 0.1 * np.sin(t), 0.0]]))[0]
    nodes, tets = _box((0.1, 1.0, 0.1), (1, 10, 1))
    support = np.nonzero(nodes[:, 1] < 1e-12)[0]
    frames = np.broadcast_to(frame, (len(tets), 3, 3))
    model = build_fea_model(nodes, tets, stiffness, support, material_frames=frames)
    forces = _face_traction_forces(nodes, tets, 1, 1.0, [0.0, 50.0e3, 0.0])
    u, _ = solve_displacements(model, forces)
    end = np.nonzero(nodes[:, 1] > 1.0 - 1e-12)[0]
    expected = 50.0e3 * 1.0 / modulus_along_y
    assert u[model.basis.nodal_dofs[1, end]] == pytest.approx(expected, rel=1e-9)


# --- Added on 2026-12-19 (plan sections 2.5 and 4.1; the operator's answer: state it openly) --
# The frozen module's known bending error, as a pair: the error as it is, and the right answer
# as a strict expected failure. fea.py is not changed.


def _thin_cantilever_deflection_over_beam_theory() -> float:
    """Tip deflection ÷ beam theory for a thin strip bent about its weak axis.

    100 × 6 × 2 mm, E = 1.3 GPa, ν = 0 (example values), clamped at x = 0, end shear P spread
    over the end face along the 2 mm thickness; 50 × 3 × 2 divisions (1,800 elements, two
    through the thickness). Textbook value (Timoshenko beam): δ = PL³/(3EI) + PL/(κGA) with
    I = b·t³/12 = 0.006 · 0.002³ / 12 = 4e-12 m⁴, A = b·t = 1.2e-5 m², G = E/2, κ = 5/6.
    For P = 1 N: 1 · 0.1³ / (3 · 1.3e9 · 4e-12) + 1 · 0.1 / ((5/6) · 0.65e9 · 1.2e-5)
    = 0.0641026 + 0.0000154 = 0.0641179 m. The deflection read off the model is the
    work-conjugate one, fᵀu / P.
    """
    length, width, thickness, modulus, load = 0.1, 0.006, 0.002, 1.3e9, 1.0
    inertia = width * thickness**3 / 12.0
    area = width * thickness
    theory = load * length**3 / (3.0 * modulus * inertia) + load * length / (
        (5.0 / 6.0) * (modulus / 2.0) * area
    )
    nodes, tets = _box((length, width, thickness), (50, 3, 2))
    support = np.nonzero(nodes[:, 0] < 1e-12)[0]
    model = build_fea_model(nodes, tets, isotropic_stiffness(modulus, 0.0), support)
    forces = _face_traction_forces(nodes, tets, 0, length, [0.0, 0.0, load / area])
    u, f = solve_displacements(model, forces)
    return compliance(u, f) / load / theory


def test_thin_cantilever_stiffness_error_is_recorded_known_limitation():
    """A recorded error, not a pass mark. Beam theory says 1.0.

    Linear tetrahedra read 0.355 of it at two elements through the thickness (3_topopt.md
    §3.1: 0.26–0.85 at the meshes V1 used). This test exists so the error cannot change
    unnoticed. When the structure ADR replaces the element this test is removed, not loosened.
    The band ±0.01 is the plan's (measured 0.3546); it keeps the record apart from any ratio a
    bending-capable element would give.
    """
    assert _thin_cantilever_deflection_over_beam_theory() == pytest.approx(0.355, abs=0.01)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason=(
        "ADR-0013 decision 3: linear tetrahedra are too stiff in bending; fea.py is frozen "
        "until the structure ADR (still to come) replaces the element. When this passes, "
        "remove the mark and the recorded-error test beside it."
    ),
)
def test_thin_cantilever_matches_beam_theory():
    """The right answer: tip deflection within 5 % of Timoshenko beam theory."""
    assert _thin_cantilever_deflection_over_beam_theory() == pytest.approx(1.0, rel=0.05)
