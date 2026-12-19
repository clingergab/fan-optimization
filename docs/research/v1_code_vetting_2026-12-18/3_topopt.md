# V1 code vetting — 3. Structural layer (`fanopt.topopt`, `bo/structural.py`, `bo/inertia.py`)

Date: 2026-12-18. Read-only review of branch `main` at `48999f9`. Nothing in the repo was edited.

Scratch scripts (outside the repo) are in
`/private/tmp/claude-501/-Users-gclinger-Projects-fan-optimization/30658b6c-b719-4407-b793-a6805e2e67a3/scratchpad/vet3/`
(`t1_core.py` … `t10_pmap.py`). Each was run as
`PYTHONPATH=/Users/gclinger/Projects/fan-optimization/src /usr/local/bin/python3 <script>`.

Evidence labels used below: **[run]** = I ran it and quote the number; **[read]** = from reading the
code or a saved file; **[suspect]** = not checked.

## 1. Summary

| Module | Verdict | Action |
|---|---|---|
| `topopt/fea.py` | CORRECT-BUT-V1-BOUND | Fix under an ADR: keep the assembly/solve, replace linear tetrahedra for bending (quadratic tets or a shell), add mass matrix, modal and buckling solves |
| `topopt/material.py` | VERIFIED | Reuse as is; add infill homogenization and PLA/PETG/TPU constants beside it |
| `topopt/design_domain.py` | DEFECT (material frames transposed) | Fix under an ADR; filter and volumes are verified and reusable |
| `topopt/simp.py` | CORRECT-BUT-V1-BOUND | Keep `oc_update_unstructured` for benchmarks only; the new constrained problem needs a different optimizer; structured half goes with `solver.py` |
| `topopt/blade_topopt.py` | DEFECT | Rewrite the optimization driver under an ADR; keep the batch/resume/durable-write plumbing |
| `topopt/loadcases.py` | CORRECT-BUT-V1-BOUND | Fix under an ADR (pivot, gravity, centripetal, dynamics, load weights) |
| `topopt/blade_fea_mesh.py` | CORRECT-BUT-V1-BOUND | Fix under an ADR (clamp radius, skin tagging, element order) |
| `topopt/pressure_map.py` | RETIRE | No live caller; rewrite when a trusted aero solver exists |
| `topopt/plate_bending.py` | VERIFIED | Reuse as a flat-plate reference only (it is not a shell) |
| `topopt/solver.py` | RETIRE | No live caller; move to `fanopt/v1/` or delete |
| `topopt/loads.py` | RETIRE | Only three constants are still imported; move those, then move to `fanopt/v1/` |
| `bo/structural.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/` with the Phase-4 objective chain |
| `bo/inertia.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/`; `NEUTRAL_LAYER4` is still imported by `cfd/phase5.py` |

Test count **[run]**: `/usr/local/bin/python3 -m pytest tests/test_topopt --collect-only -q | tail -1`
→ `171 tests collected`. With `tests/test_bo/test_structural.py` (6) and `tests/test_bo/test_inertia.py`
(2): 179, all passing (91 s).

Headline findings:

1. The linear-tetrahedron FEA is implemented correctly but is far too stiff in bending at the meshes used.
   A 2 mm cantilever gives 26 % of the beam-theory deflection at 1.5 mm mesh and 75 % at 0.6 mm (§3).
2. The V1 tip-deflection screen (1 mm) could not pass at any volume fraction: the **uncarved solid**
   design-00 blade already deflects 8.7 mm under the inertial case at 1.0 mm mesh (§4.5).
3. The optimizer holds the inertial load at full-solid mass. Voided interior elements keep their full
   mass on 1e-9 stiffness, so the inertial compliance rises 2,400× when the interior is emptied (§4.5).
   The loop is therefore penalised for doing the one thing it was asked to do.
4. The per-element material frames are passed to the rotation in the transposed convention. The weak
   axis ends up along global y for every element, not along the local width (§4.3).
5. The inertial load pivots about the pin, while the project's inertia figure pivots about the wrist
   5 cm below it. Pivoting at the wrist raises the design-00 inertial deflection by 29 % (§4.6).

## 2. What V1 actually ran (from the saved outputs)

**[read]** `data/stage4_to/stage4_summary.json`, `stage4_rescreen_summary.json`,
`notebooks/colab_stage4_blade_to.ipynb` lines 112–120:

- Mesh 0.6 mm (about 620–650 k tets per blade), frozen skin 0.5 mm, filter radius 2.0 mm, 40 iterations.
- All 8 designs: `converged=False`, `screen_passed=False`, accepted volume fraction 0.6, about 28 %
  of the volume removed, 20.2–21.1 g per blade.
- Design 00 ladder: tip deflection 12.1 / 10.5 / 10.0 / 9.8 mm at volume fractions 0.25 / 0.35 / 0.45 /
  0.60. More material barely changes it.
- Compliance fell only from 0.0041 to 0.0032 over the 40 iterations.
- The "9.8 mm inertial" figure quoted in `docs/V2_plan.md:92` is the screen with the inertial load at
  **full-solid** mass. The later rescreen with the carved mass gives **5.6 mm** for the same design. The
  1.3 mm aero figure is the 10 Pa placeholder on the top face.

## 3. Finite-element accuracy (the number that matters)

### 3.1 Cantilever against beam theory **[run: `t2_beam.py`]**

Box cantilever meshed with gmsh at the same sizing rule as `build_blade_fea_mesh`
(`MeshSizeMax = h`, `MeshSizeMin = h/2`), E = 1.3 GPa, clamped at x = 0. Theory is Euler–Bernoulli plus
the Timoshenko shear term. Values are FE ÷ theory for tip deflection.

| Length × width × thickness (mm) | ν | h (mm) | Tets | End load | Uniform body load |
|---|---|---|---|---|---|
| 100 × 6 × 2 | 0 | 1.5 | 2,548 | 0.314 | 0.319 |
| 100 × 6 × 2 | 0 | 1.0 | 6,756 | 0.601 | 0.601 |
| 100 × 6 × 2 | 0 | 0.6 | 29,497 | 0.783 | 0.784 |
| 100 × 6 × 2 | 0 | 0.4 | 92,732 | 0.882 | 0.882 |
| 100 × 6 × 2 | 0.38 | 1.5 | 2,548 | 0.263 | 0.266 |
| 100 × 6 × 2 | 0.38 | 1.0 | 6,756 | 0.565 | 0.563 |
| 100 × 6 × 2 | 0.38 | 0.6 | 29,497 | 0.750 | 0.748 |
| 100 × 6 × 2 | 0.38 | 0.4 | 92,732 | 0.854 | 0.852 |
| 100 × 6 × 4 | 0.38 | 1.5 | 3,862 | 0.621 | 0.620 |
| 100 × 6 × 4 | 0.38 | 1.0 | 12,518 | 0.804 | 0.802 |
| 100 × 6 × 4 | 0.38 | 0.6 | 53,997 | 0.912 | 0.910 |
| 50 × 6 × 1.2 | 0.38 | 1.5 | 1,328 | 0.222 | 0.224 |
| 50 × 6 × 1.2 | 0.38 | 0.6 | 9,634 | 0.564 | 0.561 |
| 50 × 6 × 0.5 | 0.38 | 0.6 | 6,718 | 0.196 | 0.198 |
| 50 × 6 × 0.5 | 0.38 | 0.3 | 33,210 | 0.411 | 0.412 |

- It converges toward theory from below, so the code is right and the element is the problem.
- The error is set by elements through the thickness: about 1 → 20 % of the true deflection; 2 → 56 %;
  3 → 75 %; 5 → 85 %; 7 → 91 %.
- ν = 0.38 costs a further 3–5 points against ν = 0 (volumetric locking on top of shear locking).
- A 0.5 mm wall at 0.6 mm mesh (the V1 frozen skin) is **five times too stiff** in its own bending.

Stress from the same runs is not converged. Peak element σxx at quarter span ÷ theory ranged 0.41–1.37;
the global peak von Mises ÷ root-fibre theory ranged 0.42–1.26 for the 2 mm beam and 1.7–3.0 for the
one-element-thick wall.

### 3.2 The real design-00 blade **[run: `t5_blade.py`]**

Design 00 (`ffe19f9e…`) decoded from `data/campaign_trapezoid`, meshed by `build_blade_fea_mesh`,
**fully solid**, V1 load cases, PETG constants, clamp at r ≤ 20 mm.

| h (mm) | Tets | Inertial u_max (mm) | Aero 10 Pa u_max (mm) | Click u_max (mm) | Inertial peak von Mises (MPa) | 99.9th percentile (MPa) |
|---|---|---|---|---|---|---|
| 3.0 | 20,204 | 2.99 | 0.39 | 0.93 | 2.38 | 1.05 |
| 2.0 | 45,112 | 5.15 | 0.68 | 1.17 | 2.37 | 1.80 |
| 1.5 | 72,706 | 7.12 | 0.93 | 1.39 | 4.36 | 2.14 |
| 1.0 | 180,938 | 8.69 | 1.14 | 1.68 | 3.92 | 2.36 |

- Fitting u(h) = u∞ − c·h^p to the last three rows gives p ≈ 1.6–1.7 and u∞ ≈ 10.4 mm (my extrapolation).
- So the solid blade reads about 68 % of converged at 1.5 mm, 84 % at 1.0 mm, and an extrapolated 93 % at
  0.6 mm. I did not run 0.6 mm (about 30 GB).
- The peak von Mises sits at r = 21–43 mm, next to the clamp edge at 20 mm. It is a clamp artefact and
  moves with the mesh.

### 3.3 Can V1's deflection and stress numbers be trusted?

- **Deflection, as a solution of the V1 model:** a lower bound. About 7 % low where the section is still
  solid (extrapolated). Unquantified, and worse, where the carved result leaves a single ragged layer of
  linear tets as the skin (five times too stiff in local bending in the coupon above).
- **Deflection, as a prediction of the printed fan:** not to better than a factor of about 2–3, my
  estimate. The model is solid PETG clamped at 20 mm and pivoted at the pin; the print is PLA at 15 %
  infill, 20 % thinner (0.8³ = 0.51 on bending stiffness alone), held at the boss, swung from the wrist.
- **Stress:** peak values are single-element, clamp-edge numbers that are not mesh-converged. Treat as
  order of magnitude only. The hand estimate of the thinned blade's safety factor in
  `print_guide.md` §4c inherits this.
- **The ranking "inertial ≫ aero"** holds in every run (about 7.6 : 1 on the solid blade), but the aero
  side is a 10 Pa placeholder, so the ratio is not a physical result.

## 4. Module by module

### 4.1 `topopt/fea.py` — CORRECT-BUT-V1-BOUND

**Does:** linear-elastic P1-tet assembly (scikit-fem) with a per-element 6×6 stiffness, SIMP scaling,
one-factorization multi-load solve, element strains, stresses and strain energies.
**Callers:** `blade_topopt.py` only.

Checks **[run: `t1_core.py`]** on a distorted 2-refinement cube with a transversely isotropic material:

| Check | Result |
|---|---|
| Symmetry, max \|K − Kᵀ\| ÷ max \|K\| | 6e-17 |
| Smallest ÷ largest eigenvalue | −1.8e-16 (positive semi-definite) |
| Zero-energy modes | exactly 6 |
| Three translations and three rotations, max \|K·u\| ÷ max \|K\| | 3.7e-16 |
| Patch test, random linear field: strain error | 2e-18; interior residual 7e-15 |
| Σ element energies vs uᵀKu (links the B-matrix path to the skfem assembly) | 3e-16 |
| Same with random densities, penal 3 | 1.6e-16 |

Bound to V1 / must change:
- Linear tetrahedra (§3). Thin skins, seam gaps of 0.3–0.5 mm and buckling cannot be resolved with them
  at any mesh the project can afford.
- No mass matrix, no eigen-solve, no geometric stiffness. Frequency and buckling have no code at all.
- `element_stresses` (line 227) uses the full-density stiffness on every element, so stress in grey or
  void elements is fictitious.
- `support_node_ids` clamps all three DOFs; rollers or symmetry need `dataclasses.replace` on the model.

### 4.2 `topopt/material.py` — VERIFIED

**Does:** orthotropic / transversely isotropic / isotropic 6×6 stiffness, Bond rotation, max-stress
failure helpers. **Callers:** `fea.py` (`rotate_stiffness`), `blade_topopt.py`
(`transversely_isotropic_stiffness`, `in_plane_shear_modulus`). The failure helpers
(`failure_index`, `weak_axis_normal_stress`, `interlaminar_shear`) have **no caller** in `src/` or
`scripts/` **[read: grep]**.

Checks **[run: `t1_core.py`]**: isotropic C against the Lamé form, error 2e-16; `rotate_stiffness`
against an explicit fourth-order tensor rotation with a random rotation (rows = new axes in old),
error 4.5e-16.

Fits the new direction as a building block. It does not contain an infill-aware model; that is new work.
Constants are injected, so PLA or PETG is a caller choice.

### 4.3 `topopt/design_domain.py` — DEFECT

**Does:** tet centroids and volumes, unstructured cone filter, frozen-skin classifier, per-element
material frames. **Callers:** `blade_topopt.py`; `scripts/build_print_blades.py`
(`tet_centroids_and_volumes`).

Verified **[run: `t4_loads_simp.py`]**: filter against a brute-force dense build, max error 4e-17; rows
sum to 1. The filter is not volume-preserving (ΣV·Wx ÷ ΣV·x = 0.978 on a random field), which is normal
for this filter and handled by the bisection.

**Defect — frames are transposed.** `_frame_from_radial` (line 148–158) returns rows = material axes in
global coordinates. `fea.build_fea_model` (line 126) passes that to `rotate_stiffness`, whose
convention (`material.py:107`) is rows = new axes expressed in the old frame. Going material → global
needs the transpose. Reproduction **[run: `t1_core.py`]**:

```python
Cti = transversely_isotropic_stiffness(1.3e9, 1.0e9, 0.38, 0.38, 0.3e9)
fr  = revolution_material_frames(np.array([[0.0, 0.1, 0.0]]))[0]   # element at θ = 90°
Cg  = rotate_stiffness(Cti, fr)      # what build_fea_model does
```

Directional modulus from `inv(Cg)`: along the local width (should be the weak 1.0 GPa) = 1.3 GPa; along
the local radial (should be 1.3 GPa) = 1.0 GPa; along global y = 1.0 GPa at θ = 0°, 30° and 90°. The
weak axis never follows the element.

Impact on V1: small, because the blade spans about ±6.65° and E_z/E_xy = 0.77. It becomes a real error
as soon as the frames are reused for a different print orientation or a stronger anisotropy.
The four frame tests only look at θ = 0 or at the frame itself, never at the resulting stiffness.

Bound to V1: `classify_frozen_skin` (line 133–145) measures distance to the nearest surface **node**,
not to the surface, so the skin thickness depends on the mesh. On a structured 1 mm mesh with a 1.1 mm
skin it froze exactly the tets with a face on the surface (720 of 6,480) **[run: `t9_void.py`]**.
Whether the V1 0.5 mm skin at 0.6 mm mesh is a complete layer is **[suspect]**.

### 4.4 `topopt/simp.py` — CORRECT-BUT-V1-BOUND

**Does:** SIMP modulus, structured cone filter, optimality-criteria update (structured and
unstructured). **Callers:** `oc_update_unstructured` ← `blade_topopt.py`. Everything else ←
`solver.py` only (dead).

Checks on `oc_update_unstructured` with a real filter and a frozen skin **[run: `t4_loads_simp.py`]**:

| Target volume fraction | Filtered design volume after one step | Same with sensitivities × 1e-12 |
|---|---|---|
| 0.60 | 0.6000 | 0.6000 |
| 0.40 | 0.4000 | 0.4000 |
| 0.25 | 0.2500 | 0.2500 |
| 0.10 | 0.1953 | 0.1953 |
| 0.02 | 0.1953 | 0.1953 |

- Volume is conserved and the earlier fixed-bounds bug stays fixed (identical result across 12 orders of
  magnitude of load).
- Below the floor set by the skin bleeding through the filter (0.195 here) the target is unreachable.
  The update returns x = 0 and says nothing.

MBB benchmark **[run: `t6_mbb.py`]**: half MBB beam, 60 × 20 × 1 slab of 7,200 tets, volume fraction 0.5,
penal 3, filter radius 2.4, E = 1, ν = 0.3, unit load, using the repo's FEA, filter and OC update in a
loop that mirrors the driver.
- Topology: the classic one (top and bottom chords, two diagonals meeting mid-span, strut to the support).
- Compliance 229.85 at 40 iterations, 227.75 at 200, monotone after iteration 3, volume 0.5002.
- The reference I compare against is about 233.7 for `top88` with the density filter; that figure is from
  memory, not looked up. Mine is 2.5 % lower, the direction expected from stiffer elements.
- Not converged by the driver's own criterion (max change < 0.01) after 200 iterations; 39 % of elements
  still grey. So "not converged at 40 iterations" in V1 is this algorithm's normal behaviour.

Bound to V1: OC handles one volume constraint and a compliance objective. Minimum inertia under mass,
stiffness, stress and buckling constraints needs a general constrained optimizer.

### 4.5 `topopt/blade_topopt.py` — DEFECT

**Does:** builds the per-design problem, runs the compliance loop, screens the result, batch and
rescreen drivers. **Callers:** `scripts/run_phase2_blade_to.py`, `scripts/rescreen_blade_to.py`,
`notebooks/colab_stage4_blade_to.ipynb`.

Verified **[run: `t4_loads_simp.py`]**: the analytic sensitivity matches central finite differences of
the loop's own objective to 4–5 digits on 8 random design elements (for example −2.78232e-10 against
−2.78228e-10). No such test exists in the suite.

Defects, each reproduced:

1. **Phantom inertial mass on void elements** (`_load_cases`, line 274–299; loop line 329).
   60 × 12 × 6 mm slab, 6,480 tets **[run: `t9_void.py`]**:

   | Density field | Inertial compliance in the loop | Inertial u_max in the loop |
   |---|---|---|
   | Full solid | 9.80e-08 | 0.0044 mm |
   | Interior at 0.3 | 4.62e-07 | 0.020 mm |
   | Skin only, interior at ρ_min | 2.37e-04 | 32.2 mm |

   The loop's objective is dominated by mass that the carved part would not have. The docstring calls
   the fixed load a "conservative upper bound".
   Finite differences of the true objective (load following density) differ from the loop's gradient by
   about 2× and change sign on 1 of the 8 sampled elements (−3.13e-11 used, +1.17e-10 true).

2. **The screen cannot pass.** The uncarved solid design-00 blade deflects 8.69 mm in the inertial case
   at 1.0 mm mesh (§3.2) against `DEFAULT_U_TIP_LIMIT_M = 1.0e-3` (line 114). The ladder
   (line 459–483) assumes adding material fixes a failure; the V1 trace shows 12.1 → 9.8 mm from 0.25 to
   0.60. Every design falling back to 0.6 was decided before the run started.

3. **Unreachable volume fraction reported as converged.** Same small problem, target 0.05
   **[run: `t4_loads_simp.py`]**: `design_volume_fraction = 0.1953`, `converged = True`,
   `iterations = 2`. Reproduce with
   `run_blade_topology_optimization(dataclasses.replace(prob, volfrac=0.05))`.

4. **Compliance history starts from an inconsistent point.** At target 0.25 the driver ended at
   1.707e-07 after starting at 1.416e-07, non-monotone. The first entry is evaluated before the volume
   constraint is applied (uniform x plus skin bleed). `test_to_reduces_compliance` compares exactly
   these two numbers.

Hidden V1 assumptions **[read]**:
- Compliance at a fixed volume fraction; four loads summed with weight 1.0 each
  (`loadcases.LoadCase.weight`), so the objective is about 98 % inertial on the test slab.
- Aero load: uniform `DEFAULT_AERO_PRESSURE_PA = 10.0` on the **top face only** (line 259–262). The
  pressure mapper is never called.
- Stress screen: all-element von Mises (line 456) against `SIGMA_Y_PETG_Z_PA / 2` = 15 MPa. PETG, weak
  axis, isotropic criterion, void elements included (12× the solid-only value on the test slab).
- `u_tip_max_m` is the largest nodal displacement anywhere, not at the tip, and includes nodes in void.
- Mass is `RHO_PETG_KG_PER_M3 × retained volume` (line 410): solid PETG, no infill, no PLA.
- Frozen aero skin, 20 mm clamp, click force 0.275 N in +y over a 10 mm tip band.
- After 40 iterations on the test slab 57–58 % of design elements are grey; the print rebuild thresholds
  them.

Reusable: `_fsync_path`, `_write_json_durable`, the resume logic, `_align_density` and the batch
drivers. Their tests are behavioural and sound.

### 4.6 `topopt/loadcases.py` — CORRECT-BUT-V1-BOUND

**Does:** nodal force fields for pressure, inertial body load and click load.
**Callers:** `blade_topopt.py`. `tip_force_from_wrist_torque` has no caller **[read: grep]**.

Checks **[run: `t4_loads_simp.py`]**, box 200 × 30 × 3 mm from x = 0.02 to 0.22 m, ρ = 1270:

| Quantity | Code | Hand |
|---|---|---|
| α_max | 110.2395 rad/s² | θ₀(2πf)² = 110.2395 |
| Total inertial force (z) | 0.302409 N | m·α·x_cm = 0.302409 N |
| Moment about the pin (y) | −0.0446884 N·m | −α·I_y = −0.0446912 N·m (0.006 %) |
| Uniform 10 Pa on the closed surface | net 1.7e-20 N | 0 |
| Surface area | 0.01338 m² | 0.01338 m² |
| 10 Pa on the top face | −0.0600 N | −p·A = −0.0600 N |

Bound to V1:
- **Pivot at the pin** (line 134, `α × r` with r from the origin). `compute_i_wrist_kgm2` pivots at the
  wrist, 5 cm below. Shifting the pivot to the wrist on the solid design-00 blade at 1.5 mm mesh:
  7.12 → 9.18 mm, total force 0.429 → 0.591 N **[run: `t8_freq.py`]**.
- Turning point of a pure 2 Hz, ±40° sinusoid only. No centripetal term, no gravity, no faster-down
  stroke.
- Quasi-static. A Rayleigh estimate on that same mesh gives a first bending frequency of 9.8 Hz, an upper
  bound; scaled by the mesh stiffness error it is about 8 Hz for solid PETG clamped at 20 mm (my
  estimate). The thinned, infilled, boss-held print will be lower. No modal code exists.
- Return stroke is the productive pressure mirrored; equal weights.

### 4.7 `topopt/blade_fea_mesh.py` — CORRECT-BUT-V1-BOUND

**Does:** STEP → gmsh tets, then geometric tags for aero skin, clamp nodes and click band.
**Callers:** `blade_topopt.py`, `scripts/build_print_blades.py`, both TO scripts.

Checked **[run: `t5_blade.py`]**: units are metres end to end (x −0.006 … 0.220, y ±0.0255,
z −0.023 … 0.022); design-00 solid volume 2.310e-05 m³ = 29.3 g at PETG density; total inertial force
0.4293 N at every mesh size; 628 of 6,745 nodes clamped at 3 mm mesh.

Bound to V1 **[read]**:
- Clamp = every node with r ≤ `HUB_RADIUS_M` = 20 mm (line 53, 134). Already logged as retired in
  `docs/V2_backlog.md:297`. It shortens the cantilever, so deflections are understated again.
- Aero skin = facets whose normal is z-dominant and r ≥ 20 mm (line 118). Edge flanks are never skin, so
  the edge ribs are carvable. Behaviour on steeply bowed regions is **[suspect]**.
- Click band = outer 10 mm, documented as an approximation.
- Linear tets, `MeshSizeMin = h/2`.

### 4.8 `topopt/pressure_map.py` — RETIRE

**Does:** reads an SU2 surface CSV and maps pressure to facet centres by nearest neighbour or
inverse distance. **Callers:** none in `src/`, `scripts/` or `notebooks/` **[read: grep]**; only its
test file imports it.

Check **[run: `t10_pmap.py`]**, flat 200 × 30 mm plate, linear pressure field: total force error 0.00 %
from a uniform sample grid; +0.21 % (k = 1) and −0.56 % (k = 3) from a grid clustered at one edge. It is
not conservative by construction, and curved surfaces were not tested.

Its only data source is the V1 SU2 surface output, which the architecture review found was not run in
air. Nothing to carry over.

### 4.9 `topopt/plate_bending.py` — VERIFIED

**Does:** 4-node Reissner–Mindlin plate, selective reduced integration.
**Callers:** `solver.py` (dead), `bo/structural.py`.

Checks **[run: `t3_plate.py`]**, centre deflection coefficient w·D/(q·a⁴):

| Case | t/a | n = 8 | 16 | 32 | 64 | Kirchhoff |
|---|---|---|---|---|---|---|
| Clamped square | 0.01 | 0.001253 | 0.001264 | 0.001267 | 0.001268 | 0.001265 |
| Clamped square | 0.0001 | 0.001251 | 0.001262 | 0.001264 | 0.001265 | 0.001265 |
| Simply supported | 0.01 | 0.004044 | 0.004059 | 0.004063 | 0.004064 | 0.004062 |
| Simply supported | 0.0001 | 0.004041 | 0.004057 | 0.004061 | 0.004062 | 0.004062 |

- No locking down to t/a = 1e-4. At t/a = 0.1 it gives 0.001504 and 0.004273, the thick-plate values.
- Cantilever strip, ν = 0, uniform load, meshes 10×2 to 165×6: tip deflection ÷ beam theory = 1.0000.
- Rigid rotations: zero energy to 1e-23.
- The single element has 5 zero-energy modes, not 3 (two hourglass modes, standard for this
  integration). Harmless in the meshes above; a risk in low-density regions.

It is a flat plate: no membrane action, no curvature. It cannot stand in for a shell model of a bowed
blade.

### 4.10 `topopt/solver.py`, `topopt/loads.py` — RETIRE

**Does:** the pre-redesign 2D rib optimization on a 165 × 6 plate mesh. **Callers** **[read: grep]**:
`solver.py` ← tests only (a stale `scripts/__pycache__/run_phase2_to.cpython-311.pyc` is the only trace
of its script). `loads.py` ← `solver.py`, plus three constants imported by `blade_topopt.py`
(`DEFAULT_AERO_PRESSURE_PA`, `EMIN_FACTOR`, `SIMP_PENALTY`).

Not independently re-verified beyond its parts (plate element §4.9). Geometry is the retired
165 mm × 4→6 mm rib; load is the 10 Pa placeholder.

### 4.11 `bo/structural.py` — CORRECT-BUT-V1-BOUND

**Does:** panel tip deflection of a flat clamped plate strip under 10 Pa, as a Pareto axis.
**Callers:** `bo/cfd_objective.py` → `scripts/run_phase4_bo.py` (the pre-redesign Phase-4 path).

Check **[run: `t7_bo.py`]**: uniform 3 mm panel → 0.675 mm; beam theory 0.684 mm; plate-strip limit
0.585 mm. The 12.8 mm strip sits where expected. Mesh 20×6 → 80×24 changes it by 0.3 %.

Bound to V1: `Layer1Params` geometry (camber, twist, Fourier edges), 10 Pa placeholder, solid PETG,
flat plate, `L_BLADE_M = 0.200`.

### 4.12 `bo/inertia.py` — CORRECT-BUT-V1-BOUND

**Does:** fan inertia about the wrist axis from CadQuery solids. **Callers:** `bo/cfd_objective.py`;
`NEUTRAL_LAYER4` ← `cfd/phase5.py`, `notebooks/render_failed_blades.ipynb`.

Check **[run: `t7_bo.py`]**: `compute_i_wrist_kgm2` on an offset box = 6.50405862e-04 kg·m², hand
integral 6.50405862e-04. The quantity is what the new objective needs.

Bound to V1: old `Layer1Params` generator, solid PETG density, blade count as a variable, wrist fixed at
`D_HANDLE_M` = 5 cm, no held-weight (first moment) output.
`physical/print_effort.py` already has an as-printed version; that file is outside my area.

## 5. Tests

| File | Tests | Independent expectation? |
|---|---|---|
| `test_fea.py` | 12 | Partly. Two patch tests (axis-aligned only), translation rigid mode, symmetry, energy sum. The cantilever test asserts only that the deflection is positive |
| `test_material.py` | 20 | Yes for closed forms and round trips. No check against a tensor rotation |
| `test_plate_bending.py` | 10 | One analytic case (clamped plate, 3 % tolerance); rest structural |
| `test_simp.py` | 19 | Properties (volume target, move limits, scale invariance). Sound |
| `test_design_domain.py` | 15 | Filter against a reference loop: yes. Frames: only at θ = 0 |
| `test_loadcases.py` | 12 | Total force for pressure and inertia: yes. No moment check |
| `test_pressure_map.py` | 7 | Parsing and nearest-neighbour picks; no force conservation |
| `test_blade_fea_mesh.py` | 11 | Tagging on hand-built facets: yes. Real mesh: shape only |
| `test_blade_topopt.py` | 47 | Mostly pins behaviour: fields present, plumbing, resume. No analytic or finite-difference check |
| `test_loads.py` | 10 | Pins the retired rib setup |
| `test_solver.py` | 8 | Pins the retired rib loop |
| `test_bo/test_structural.py` | 6 | Monotonicity and linearity only |
| `test_bo/test_inertia.py` | 2 | Positive, and more blades → more inertia |

### Tests that pin behaviour the new direction changes

`test_blade_topopt.py`:
- `test_to_reduces_compliance` — compliance as the objective (and compares unequal volumes, §4.5 item 4).
- `test_to_hits_design_volume_target_when_converged` — fixed volume fraction 0.4.
- `test_to_flags_convergence_and_stops_early` — max-change convergence rule.
- `test_to_keeps_frozen_skin_solid`, `test_build_problem_freezes_the_surface_not_the_core`,
  `test_build_problem_partitions_frozen_and_design`, `test_rescreen_repins_skin_solid` — frozen aero skin.
- `test_build_problem_rho_min_matches_emin` — void floor 1e-9.
- `test_passes_screen_requires_both_limits` — 1 mm and 15 MPa screen.
- `test_screen_ladder_accepts_most_aggressive_that_passes`, `test_screen_ladder_climbs_until_it_passes`,
  `test_screen_ladder_all_fail_returns_safest_flagged`, `test_screened_real_design_records_ladder_meta`
  — the volume-fraction ladder and its fallback.
- `test_carved_density_lightens_only_the_inertial_load`, `test_carved_density_leaves_aero_load_unchanged`
  — the fixed-load / carved-load split.
- `test_to_records_all_four_loads_in_breakdown`, `test_screen_result_reports_all_screen_fields`,
  `test_solid_only_stress_recorded_per_load`, `test_batch_sidecar_persists_per_load_breakdown` — the
  four named load cases.

`test_loadcases.py`:
- `test_angular_acceleration_magnitude_is_alpha_max`, `test_angular_acceleration_points_negative_y` —
  2 Hz, ±40° sinusoid about −y.
- `test_tip_force_uses_wrist_lever_arm_not_blade` — 0.27 m lever arm (pins 3.7037).
- `test_return_stroke_reverses_productive` — mirrored return stroke.
- `test_assemble_returns_four_named_cases`, `test_click_load_*` — the four-case set and the click load.
- `test_inertial_load_direction_from_alpha_cross_r` — pivot at the origin (the pin).

`test_blade_fea_mesh.py`:
- `test_hub_support_nodes_within_radius` — 20 mm clamp.
- `test_classify_aero_skin_splits_top_bottom_excludes_hub_and_edges` — z-dominant skin outside 20 mm.
- `test_click_region_facets_selects_tip_band` — tip click band.
- `_gentle_design` fixture uses `blade_count: 8`.

`test_design_domain.py`:
- `test_revolution_weak_axis_is_tangential_on_x`, `test_global_frame_matches_centreline_revolution_frame`
  — weak axis = blade width (on-edge print). They pass while the stiffness is wrong off the centreline.

`test_loads.py` (all 10) and `test_solver.py` (all 8) — the retired 165 × 6 rib problem, two load cases at
weight 0.5, default volume fraction 0.40.

`test_bo/test_structural.py::test_default_pressure_is_nominal` — the 10 Pa placeholder.
`test_bo/test_inertia.py::test_more_blades_more_inertia` — blade count as a variable.

### Behaviours with no test

- Tet FEA deflection or stress against any analytic solution; mesh convergence; rigid rotations;
  positive semi-definiteness; a patch test with a general (non-axis-aligned) field.
- Finite-difference check of the blade driver's sensitivities.
- The rotated stiffness of an off-centreline element.
- Inertial moment about the pivot; pivot location.
- Unreachable volume fraction; behaviour of void regions under body load.
- Whether the screen limits are attainable for a solid blade.
- Force conservation of the pressure mapping; a simply supported plate; plate hourglass modes.
- Units end to end on a real blade (metres, kilograms, pascals).

## 6. Not verified

- The 0.6 mm V1 meshes themselves: not re-run (memory). The 93 % figure is an extrapolation from 2.0,
  1.5 and 1.0 mm.
- FE accuracy of the **carved** V1 blades (single-layer skins over grey cores). Needs a quadratic-tet or
  shell reference on one saved density field. The density `.npy` files are not in the repo, only the
  JSON summaries.
- Whether the V1 frozen skin is a complete layer at 0.5 mm skin / 0.6 mm mesh.
- Aero-skin classification on steep parts of a bowed blade.
- Stress accuracy beyond "not converged".
- `solver.py` end to end (dead code; only its parts were checked).
- The `top88` reference compliance (quoted from memory).
- PLA and infill properties: there are none in the code to check. `schema.py` holds PETG elastic
  constants and a PLA density only.
- `fan_i_wrist_kgm2` on the legacy generator geometry (8 blades → 6.59e-03 kg·m², 12 → 7.87e-03);
  only the underlying box integral was checked.
- Buckling, modal response, seam-gap opening, layer anisotropy of infilled walls: no code exists.
