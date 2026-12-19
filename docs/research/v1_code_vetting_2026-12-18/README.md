# V1 code vetting ledger — 2026-12-18

> **Note added 2026-12-18, corrected 2026-12-19.** The vetting below was written before the retirement of
> V1 was decided. [ADR-0013](../../adr/0013-v1-retirement.md) then decided what happens to each module
> (accepted by the operator in its amended text on 2026-12-19).
> [ADR-0014](../../adr/0014-direction-baseline.md), the direction baseline, is proposed and awaits the
> operator's acceptance. What that changes on this page:
>
> - **The ledger tables are kept current** (this is the working ledger of `CLAUDE.md` §7.6). Each row
>   now gives the module's outcome under ADR-0013. Where the vetting recommended something else, the
>   ADR's outcome is what the row says.
> - **"Move to `fanopt/v1/`" is withdrawn everywhere.** ADR-0013 decision 1 deletes removed code from
>   `main` instead; it is preserved at the tag `v1-final`. The six area reports (`1_cfd.md` to
>   `6_tests_scripts_crosscutting.md`) are dated reports and still say "`fanopt/v1/`"; read that as
>   "removed".
> - **Paths in the area reports are as of 2026-12-18.** Documents they name (`report-final.md`,
>   `plan_R11.md`, `locks_index.md`, `effective_spec.yaml` and others) are now under `docs/archive/`, and
>   most code paths they name are removed from `main`.
> - **Where ADR-0013 overrides the vetting:** it kept 2 scripts and no notebooks (the vetting suggested 8
>   and 2); it counts 69 test files, about 1,170 tests, removed with their modules (the vetting's group I
>   said about 60 files, about 920 tests); it removed `blade_tail.py` although verified; and its own order
>   of work replaces the section "Order of work this implies". The headline's test counts and coverage
>   describe the suite before the removal.

The record required by `CLAUDE.md` §7.6: no module carried over from V1 is built on in new work until its
row here says **kept — verified** or **kernels extracted here**. (A module written new under an accepted
ADR has no row here; it is governed by `CLAUDE.md` §5.) Each area was reviewed by an independent reviewer told not to trust the existing tests and to
check the code against something outside it (analytic results, hand calculations, conservation and
symmetry properties, known-answer benchmarks, the saved data).

| File | Area |
|---|---|
| `1_cfd.md` | `src/fanopt/cfd/`, `configs/su2/` |
| `2_bo.md` | `src/fanopt/bo/` |
| `3_topopt.md` | `src/fanopt/topopt/`, `bo/structural.py`, `bo/inertia.py` |
| `4_geometry_print.md` | `src/fanopt/geometry/`, the two codecs |
| `5_physical_utils.md` | `src/fanopt/physical/`, `src/fanopt/utils/`, the campaign ledger |
| `6_tests_scripts_crosscutting.md` | the test suite as a whole, `scripts/`, `notebooks/`, config, cross-cutting checks |

Each report gives, per module, the check that was run, the evidence, the tests that pin superseded or
wrong behaviour, and what could not be verified. This file is the summary and the working ledger.

**Verdicts** (what the vetting found): `verified` (independently checked, correct, fits the new
direction) · `V1-bound` (does what it says but encodes a V1 decision that has changed) · `defect` (wrong,
with a reproduction in the report) · `unverified` · `retire` (dead, superseded or leftover).

**Outcomes** (what ADR-0013 did with the module): kept — verified · kept frozen until a named change ·
kept with a named fix · kernels extracted to a new module · removed. They are defined at the top of the
ledger.

**Update rule:** the row is changed in the same commit that fixes, re-vets, moves or removes the module.

## Headline

As found on 2026-12-18, before the removal:

- **Suite:** 2,011 tests collected; 97.5 % line coverage. About 16 % of tests compare against an
  independently known answer; about 46 % pin what the code already does; about 46 % cover code that is
  dead or V1-only. No test runs the solver. No CI ran at the time of vetting; CI was added the same day
  and now runs the suite on every push to `main` and every pull request. One test (`test_distributed_campaign.py:280`) is
  flaky.
- **Nothing in the simulation layer can be reused as a wind simulation.** About 40 tests assert that the
  faulty settings are present.
- **The optimizer has defects of its own**, separate from the simulation it was fed.
- **The fold check could not fail, and the blade it checked was not the blade that was printed.**
- **The structural step's pass/fail screen could not be passed**, so its fallback was decided before it ran.
- **What is sound:** mass, inertia and centre-of-mass arithmetic; Pareto and hypervolume; the finite-element
  core as mathematics (though linear tetrahedra are too stiff in bending at the meshes used); the plate
  element; the voxel rebuild and STL writer; the print files themselves; the campaign ledger's counts.

## Spot-checks by the coordinating session

Claims re-checked directly in the repo before this ledger was written:

| Claim | Check | Result |
|---|---|---|
| Valid designs at the thickness bounds are rejected by `blade.feasible` | Decoded every BO-sourced NaN row of the campaign ledger and called `feasible` | 29 of 29 rejected (610 BO rows) |
| The 0.6d spike recorded a failed physics check as a pass | Read `data/spike_0_6d/results.json` (now `docs/archive/v1_data/spike_0_6d/results.json`) | `closed_form_factor_f1 = 1.11e12` against a tolerance of 2; `closed_form_advisory_ok = false`; `overall_passed = true` |
| The trust region is centred on one objective's best point | Read `bo/backbone.py:291` | Confirmed (`argmax(y[:, incumbent_objective])`) |
| The overhang check is inverted | Read `geometry/manufacturability_cad.py:109-121` | Confirmed: flags a down-facing normal only when its downward component is small, so a flat ledge passes |
| `fan_pose` uses 13.3° per seam | Read imports and `schema.py:239` | Confirmed (`INTER_BLADE_ANGLE_DEG = 13.3`); 13.09 is not in `src/` |
| The anemometer proxy is not a force | Read `physical/anemometer.py:173-179` | Confirmed: returns ρ·v·A |
| The V1 reference state, early-stopping inner solver and linear score | Checked on 2026-12-18 during the review | Confirmed (review README, Finding 1) |

Not re-checked here: the trust-region benchmark numbers, the transposed material frames, the phantom
inertial load, the print-mesh interference, the linear-tetrahedron accuracy table, and the force-sign
reading of `CFz`. They stand on the reports' own reproductions.

## Ledger

Each row keeps the vetting verdict of 2026-12-18 and gives the module's **outcome under ADR-0013**:

- **kept — verified**: on `main`; may be built on as it is.
- **kept frozen until …**: on `main` and correct, but nothing new is built on it until the named change is
  made under the named ADR.
- **kept with fix …**: on `main`; the named fix is its own change with a known-answer test (ADR-0013
  decision 4). Until the row says the fix has landed, it has not, and the module is not built on. When
  the fix lands, the row becomes **kept — verified** with the date of the fix.
- **kernels extracted here**: a new module that holds verified functions moved out of a removed V1
  module. It may be built on, within the known gaps the row lists.
- **kernels extracted to …**: the verified functions were moved to the named new module; the rest of the
  module was removed.
- **removed**: deleted from `main`; preserved at the tag `v1-final`.

### Simulation — `src/fanopt/cfd/` and the SU2 templates

| Module | Vetting verdict | Outcome under ADR-0013 |
|---|---|---|
| `airfoil_mesh.py`, `airfoil_shapes.py` | verified | **Kept — verified** (geometry only) |
| `mesh.py` | V1-bound | **Kept frozen until** its domain size, resolution and whole-fan handling are changed under the simulation ADR. Whether it survives that ADR or is rewritten is open |
| `correlation.py` | V1-bound | **Kept — verified** (fix landed 2026-12-19). `correlate`, `CorrelationResult` and `R2_RETENTION_THRESHOLD` were removed (a proxy that ranks designs in the opposite order passed the gate); the three statistics `pearson_r2`, `kendall_tau`, `spearman_rho` are unchanged, with hand-worked tests, and a test that the removed names are gone. Coverage 100 % |
| `configs.py` and templates `fan3d_unsteady`, `slice_unsteady`, `thin_plate_2d_pitching` | defect | **Removed** (tag `v1-final`). The replacement is written under the simulation ADR from the solver spike's corrected case |
| `j_fan.py` | defect | **Removed** (tag `v1-final`). Its cycle-averaging arithmetic was not carried over |
| `parsers.py` | defect | **Removed** (tag `v1-final`). A replacement must return residuals and iteration counts |
| `phase5.py` | defect | **Removed** (tag `v1-final`) |
| `config_hash.py` | defect | **Removed** (tag `v1-final`) |
| `spike_0_6d.py` | defect | **Removed** (tag `v1-final`), including the closed form and projection |
| `naca_benchmark.py` | defect (minor) | **Removed** (tag `v1-final`); the one-step time offset was not fixed |
| `blade_aero_3d.py`, `blade_verify.py` | V1-bound | **Removed** (tag `v1-final`) |
| `phase3.py` | V1-bound | **Removed** (tag `v1-final`). `find_su2` / `run_su2` are to be rewritten, not lifted, because the replacement has to check convergence, which the original never did (ADR-0013 decision 19) |
| `mesh_2d_slice.py`, `panel_slice.py`, `spike_0_6c.py`, `runner.py`, templates `fan3d_steady`, `slice_steady` | retire | **Removed** (tag `v1-final`) |
| template `oscillating_airfoil_benchmark` | unverified | **Removed** (tag `v1-final`) with the other five templates; never verified |

### Optimization — `src/fanopt/bo/`

| Module | Vetting verdict | Outcome under ADR-0013 |
|---|---|---|
| `selection.py` (new, 2026-12-18) | verified kernels | **Kernels extracted here** from `results.py` and `redo_validation.py`: `non_dominated_mask`, `select_diverse`, `ranking_agreement`. Coverage 96 %. Known gap: `select_diverse` now requires its `span_bounds` argument (the default came from the removed V1 codec), and four of its old tests, which needed that codec for inputs, were not carried over. It imports `kendall_tau` and `spearman_rho` from `cfd/correlation.py`; that module's fix landed on 2026-12-19 and left both functions unchanged, so this import is settled (`selection.py` and its tests were not touched; coverage 100 %) |
| `backbone.py` | defect | **Kept — verified** (fix landed 2026-12-19, in three changes). (1) A single-objective path: `propose_candidates` uses qLogNEI for one objective, tested against the published minima of Branin and Hartmann-6, with and without noise, and against quasi-random points; the built-in sign table is removed (`to_maximization` requires `signs`). (2) The trust region: off unless a state is passed; centred on the best observed design; refused with `ValueError` for two or more objectives, the case that failed in the benchmark; `incumbent_objective` removed. (3) Seeding: a `seed` argument makes a proposal depend on the data and the seed only. The multi-objective path without the new arguments is unchanged. Coverage 100 %. Known gaps, none of them in ADR-0013's fix list: `TrustRegionState.restart_triggered` is read by nothing in the module (the caller must act on it); the trust region is not reliable under noise, since it is centred on the best noisy reading; no function recommends by the model's mean; `sanitize_objectives` fits a penalty as data |
| `results.py` | V1-bound | **Kernels extracted to `bo/selection.py`** (`non_dominated_mask`, `select_diverse`); the rest removed (tag `v1-final`) |
| `redo_validation.py` | V1-bound | **Kernels extracted to `bo/selection.py`** (`ranking_agreement`); the rest removed (tag `v1-final`) |
| `blade_codec.py` | defect (via `blade.feasible`) | **Removed** (tag `v1-final`). A new codec comes with the new blade |
| `blade_campaign.py` | defect | **Removed** (tag `v1-final`). Failure penalties escalated; not reproducible |
| `distributed_campaign.py` | defect | **Removed** (tag `v1-final`). A failed row masked a later good one; stale-claim race; flaky heartbeat |
| `blade_objective_3d.py`, `blade_results.py`, `campaign_analysis.py` | V1-bound | **Removed** (tag `v1-final`) |
| `structural.py`, `inertia.py` | V1-bound / unverified | **Removed** (tag `v1-final`) |
| `codec.py`, `objective.py`, `cfd_objective.py`, `orchestration.py` | retire | **Removed** (tag `v1-final`) |
| `architecture.py`, `spike_0_7b.py`, `spike_0_7c.py` | retire | **Removed** (tag `v1-final`) |
| `architecture_bandit.py`, `multi_fidelity.py`, `pareto.py`, `saasbo.py`, `turbo.py` | retire | **Removed** (tag `v1-final`); empty stubs |

### Structure — `src/fanopt/topopt/`

| Module | Vetting verdict | Outcome under ADR-0013 |
|---|---|---|
| `material.py` | verified | **Kept — verified.** The infill model is new work beside it |
| `plate_bending.py` | verified | **Kept — verified,** as a flat-plate reference only |
| `fea.py` | V1-bound | **Kept frozen until** it has an element that is not too stiff in bending (linear tetrahedra read 0.26–0.85 of beam theory at the meshes used) and mass-matrix, modal and buckling solves, under the structure ADR. Correct as mathematics. Since 2026-12-19 (the operator's answer to plan question 4.1) the bending error is stated in its tests, with no source change: `test_thin_cantilever_stiffness_error_is_recorded_known_limitation` records 0.355 of Timoshenko beam theory for a 100 × 6 × 2 mm cantilever at two elements through the thickness, and `test_thin_cantilever_matches_beam_theory` asserts the right answer (1.0 within 5 %) as a strict expected failure, so the suite reports it the day the element is replaced |
| `simp.py` | V1-bound | **Kept frozen:** for benchmarks only. The minimum-inertia formulation needs a new optimizer, under the structure ADR. Known limitation, recorded 2026-12-19 by the operator's answer to plan question 4.2 and not fixed: asked for a volume fraction it cannot reach, `oc_update` and `oc_update_unstructured` drive the free elements to about zero and return with no error and no warning (a target of 0.1 against a floor of 0.5 gives 0.50). It is stated in both docstrings and held by two tests named `…_known_limitation`; the caller has to check the volume reached |
| `design_domain.py` | defect | **Kept — verified** (fix landed 2026-12-19, ADR-0013 decision 4): the material frames now follow the element. `_frame_from_radial` returns the material axes as columns, which is the rotation `rotate_stiffness` expects; `fea.py` was not changed. Checked through the stiffness: the modulus along an element's radial direction and along the revolution axis is the in-plane constant, and along its width the weak one, at 0°, 30°, 90° and 200°; a hand-built stiffness for an element at 90° agrees with `build_fea_model` to round-off. Two tests that pinned the row layout of the frame array now read columns (`test_revolution_weak_axis_is_tangential_on_x`, `test_revolution_radial_axis_points_outward`). Filter and volumes are sound. Still open, not part of this fix: `classify_frozen_skin` measures distance to the nearest surface node, so the skin depends on the mesh |
| `blade_topopt.py` | defect | **Removed** (tag `v1-final`). The defects found: the inertial load was held at the full-solid mass, and an unreachable target was reported as converged. Its batch, resume and durable-write plumbing was not carried over; it is rewritten with the new structural driver (ADR-0013 decision 19) |
| `loadcases.py` | V1-bound | **Removed** (tag `v1-final`). What a replacement has to get right, from the vetting: the pivot, gravity, the centripetal term, and the measured stroke |
| `blade_fea_mesh.py` | V1-bound | **Removed** (tag `v1-final`). What was tied to V1, from the vetting: the 20 mm clamp, the skin tagging, and the element order |
| `pressure_map.py`, `solver.py`, `loads.py` | retire | **Removed** (tag `v1-final`) |

### Geometry and print — `src/fanopt/geometry/`

| Module | Vetting verdict | Outcome under ADR-0013 |
|---|---|---|
| `voxel_mesh.py` (new, 2026-12-18) | verified kernels | **Kernels extracted here** from `print_blade.py`: the voxel rebuild and marching-cubes mesh core, with no import of the V1 detent or tail. Coverage 99 %. Known gap: it rasterizes and meshes, but the thresholding step that turns the rasterized field into a solid sat inside V1-specific code and was not extracted; a caller has to supply it |
| `thickness_squeeze.py` | verified | **Kept — verified** |
| `to_stl.py` | `write_binary_stl` verified; `carved_blade_mesh` and `laplacian_smooth` defect | **Kept — verified** (fix made 2026-12-19): `carved_blade_mesh` and `laplacian_smooth` (they inflated volume by 1.28×) are removed, with their scipy and scikit-image imports and their six tests; `write_binary_stl` is the module's only function. Was: kept with fix (ADR-0013 decision 4). Also 2026-12-19: `write_binary_stl` refuses to overwrite an existing file |
| `bambu_3mf.py` | V1-bound | **Kept frozen until** it sets a per-part extruder for two materials, under the architecture ADR. Its overwrite guard is part of the removal change. Fixed 2026-12-19, status unchanged: `write_bambu_project` and `with_project_settings` write to a temporary name and rename, so a failed write leaves no file for the guard to protect |
| `print_plate.py` | V1-bound | **Kept frozen until** it has a bed-fit and overlap check, under the architecture ADR. Fixed 2026-12-19, status unchanged: `write_plate` writes to a temporary name and renames, so a failed write leaves no file for its overwrite guard to protect |
| `print_blade.py` | V1-bound | **Kernels extracted to `geometry/voxel_mesh.py`;** the rest removed (tag `v1-final`); side walls, tip cap and leveling change with the new blade |
| `blade_tail.py` | verified | **Removed** (tag `v1-final`) although verified: it is a tail for the V1 blade outline and has no use without that blade. The tail as an idea returns in the architecture ADR (ADR-0013 decision 19) |
| `fan_pose.py` | V1-bound | **Removed** (tag `v1-final`) |
| `blade.py` | V1-bound, defect in `feasible` | **Removed** (tag `v1-final`); the tolerance was not fixed |
| `blade_cad.py` (including `carved_blade_with_boss`) | V1-bound; defect in `carved_blade_with_boss` | **Removed** (tag `v1-final`); the solid build was not carried over |
| `schema.py` | V1-bound | **Removed** (tag `v1-final`). It disagreed with `blade.py` (200 mm / 10 blades against 220 mm / 12) |
| `fan_seal.py` | V1-bound | **Removed** (tag `v1-final`) |
| `meridian_flatten.py`, `rib_detent.py`, `blade_detent.py` | V1-bound | **Removed** (tag `v1-final`) |
| `fan_assembly.py` | retire (inertia maths verified) | **Removed** (tag `v1-final`). Its `compute_*` inertia functions were not lifted: `physical/mass_properties.py` covers the need (ADR-0013 decision 19) |
| `manufacturability.py`, `manufacturability_cad.py` | defect | **Removed** (tag `v1-final`). Inverted overhang check; filter ignored its input |
| `blade_viz.py` | defect (minor) | **Removed** (tag `v1-final`) |
| `envelope`, `fields`, `primitives`, `generator` and their `_cad` modules, `assembly_cad.py`, `spike_0_7a.py` | retire | **Removed** (tag `v1-final`); the old plano-convex blade |

### Physical and utilities — `src/fanopt/physical/`, `src/fanopt/utils/`

| Module | Vetting verdict | Outcome under ADR-0013 |
|---|---|---|
| `physical/mass_properties.py` (new, 2026-12-18) | verified kernels | **Kernels extracted here** from `print_effort.py`: the as-printed mass, inertia and centre-of-mass arithmetic and the mass-model fit, with no import of the V1 blade. Coverage 79 %, **below the 80 % bar**. Known gaps: `blade_sheet`, which built the model's input from a V1 blade, could not be extracted, so nothing on `main` can turn a blade into that input until the new geometry exists; the mass-model fit and the slicer-table check are untested. These gaps are closed by the ADR that introduces the new geometry |
| `print_effort.py` | V1-bound | **Kernels extracted to `physical/mass_properties.py`;** the effort and re-rank functions removed (tag `v1-final`). Effort is defined by the objective ADR |
| `fab_noise.py` | V1-bound | **Kept — verified** (fix landed 2026-12-19, ADR-0013 decision 4): only `coefficient_of_variation_pct` remains, unchanged. The V1 gate (`analyze_fab_noise`, `BladeMeasurements`, `PerMeasurementCV`, `FabNoiseResult`, `CV_GATE_PCT`, `N_BLADES_REQUIRED`) is removed with its 13 tests; the 5 tests of the calculation are unchanged, beside a hand-worked case (3.5699 %). How repeated readings are summarised and judged is for a measurement ADR |
| `utils/ledger.py` | defect | **Kept — verified** (fix landed 2026-12-19, ADR-0013 decision 4): a value that rounds to zero hashes as +0.0; in `dedupe_by_design_hash` a failed or rejected row never replaces a good one of the same design; numpy integers and floats in `params` and `artifacts` are written as Python numbers; a last line with no newline that does not parse is skipped (a complete bad line still raises); `read_rows` checks `schema_version` (`expected_schema_version=None` switches the check off) and `LedgerRow.to_dict` rejects a version other than the current one. Also fixed, approved by the operator on 2026-12-19 beside the five: time stamps are compared as instants, not as text (a stamp with no offset is read as UTC). No existing test changed. Consequence for the kept V1 record: re-hashed at the tag `v1-final`, 245 of the 838 rows in `data/campaign_trapezoid/` (245 of 805 designs) would get a different hash from the one stored, because their decoded `panel_offsets_m` hold −0.0 or a value that rounds to it; no two designs merge (805 identities before and after). Nothing on `main` recomputes those hashes. Known and left: `1` and `1.0` hash differently; non-finite floats are written as bare `NaN` tokens; `LedgerRow`, `Tier` and `FailureCode` are the V1 row schema, unchanged (a measurement ledger is a new schema under its ADR) |
| `imu.py` | V1-bound | **Removed** (tag `v1-final`). No bias handling, coarse frequency, no up/down split |
| `anemometer.py` | defect | **Removed** (tag `v1-final`). It named ρ·v·A as newtons |
| `acoustic.py` | defect | **Removed** (tag `v1-final`). Its peak finder reported tones in white noise |
| `inertia.py`, `calibration.py`, `click_rig.py`, `utils/compute_probe.py` | V1-bound | **Removed** (tag `v1-final`) |
| `utils/drive_io.py`, `utils/slicing.py`, `utils/logging.py`, `utils/colab.py` | retire | **Removed** (tag `v1-final`) |

Coverage figures for the three new modules were measured on 2026-12-18 with their own 53 tests (35
carried over unchanged from the modules they came from, 18 new known-answer tests).

**Totals** (ADR-0013): of the 94 modules vetted, 16 stay on `main` (5 kept — verified; 5 kept frozen; 6
kept with a fix), 4 had their kernels extracted into the 3 new modules and were then removed, and 74 were
removed.

**State on 2026-12-19,** after the kept-code fixes (`docs/research/kept_code_2026-12-19/`): of those 16,
11 are kept — verified and 5 are kept frozen (`cfd/mesh.py`, `topopt/fea.py`, `topopt/simp.py`,
`geometry/bambu_3mf.py`, `geometry/print_plate.py`); none is waiting on a fix. With the 3 new modules,
19 modules are on `main`.

### Scripts, notebooks, data

- **Scripts (45):** 2 are kept, `make_bambu_template.py` and `make_print_plate.py`, which wrap kept print
  modules. Fixed 2026-12-19: `make_print_plate.py` no longer defaults `--copies` to V1's 12; the caller
  gives it. Nor does it default `--pitch-mm` to V1's 16 mm row spacing any longer (2026-12-19): that is required too. The other 43 are removed (tag `v1-final`). The vetting had suggested keeping 8; ADR-0013
  decisions 8 and 19 give the reason for each one not kept.
- **Notebooks (22):** all removed (tag `v1-final`), with `notebooks/README.md`. The vetting had suggested
  keeping 2. Two notebooks pushed PASS markers to `main` with a stored secret. ADR-0013
  decision 9 names that secret as something for the operator to deal with; the operator's answer
  (2026-12-18): "if we need a new token we can create one, the old one will expire...". No action is
  asked.
- **Spike PASS files** (`data/spike_0_6c`, `data/spike_0_6d`) and `data/phase3_sweep/`: withdrawn and
  moved to `docs/archive/v1_data/`, with a README there. The 0.6d result records a factor of 1.1e12
  against the analytic value as an advisory failure with an overall pass.
- **`effective_spec.yaml`** (now `docs/archive/effective_spec.yaml`) disagreed with the code on mass cap,
  blade count, length, rib width, Mach, Reynolds and more, and named an enforcing test that did not exist.
- **Environment:** at the time of vetting, CadQuery and Gmsh were imported by 15 modules but were in no
  `pyproject.toml` extra; `environment.yml` was not what ran; there was no lock file; the SU2 version was
  unrecorded. `environment.yml` is removed under ADR-0013 decision 20, and `constraints-ci.txt` records
  the environment the tests run in.

## What the models missed, and the check that would catch it

| Seen on the printed fan | Why the code did not predict it | Check to add |
|---|---|---|
| Seams gap by millimetres | Predicted seam gap is 0.01 mm: no tolerance, hub tilt or bending in the model | Tolerance-aware gap on the print mesh, including tilt at the hub |
| A tip lifts 5 mm | No out-of-plane stiffness check; thinning to 80 % halves bending stiffness unchecked | Stiffness figure after every thickness change |
| Folded stack does not sit flat | The fold gate checked an envelope, not the print mesh; the print mesh interferes by 0.42 mm at the tip | Mesh interference at the printed spacing |
| Opens to about 146° | No hard stop; pose code uses 13.3° while the print is built at 13.09° (cause not established) | Open-angle stack-up with tolerances |
| Simulated wind not trustworthy | No test runs the solver or reads its log | Known-answer solver tests (below) |

## Known-answer tests each area needs first

- **Simulation:** fluid density in the solver log is 1.1–1.3 kg/m³; inner iterations exceed the minimum;
  flat-plate drag and added mass against published values, as gates not advisories; zero mean signed force
  for a symmetric blade; a real two-mesh refinement.
- **Optimization:** recover a known optimum on a benchmark, with noise and with duplicates, beating random
  search; reproducibility from a seed.
- **Structure:** cantilever deflection against beam theory on the live finite-element path; sensitivities
  against finite differences for the real objective.
- **Geometry:** closed-form mass and inertia of a flat trapezoid; interference on the print mesh; feasibility
  exactly at the bounds.
- **Physical:** mass against the weighed fan; inertia against the pendulum measurement.

## Existing tests that would have to change

Under `CLAUDE.md` §5.4 each group below changes only by a recorded decision. The full list, test by test,
is in `6_tests_scripts_crosscutting.md` §7.3 and in each area report.

| Group | What the tests pin | Decision needed |
|---|---|---|
| A | Mach 1e-9, `FREESTREAM_PRESS_EQ_ONE`, wrist-lever Mach and Reynolds, the reversed sign lock, a single 2 Hz sine | Simulation ADR |
| B | Signed cycle-mean `CFz`, user at +z, isolated blade × 12, the advisory status of the analytic check | Objective ADR |
| C | 12 blades, 220 mm (and 200 mm / 10 in `schema.py`), 13.3°, 33 knobs, the trapezoid, the 90 mm cap | Architecture ADR |
| D | Compliance objective, fixed volume fraction, frozen skin, the 1 mm / 15 MPa screen, the 20 mm clamp | Structure ADR |
| E | ±40° at 2 Hz effort, push-only and push-plus-brake work, wrist 50 mm behind the pin | Objective ADR |
| F | One evaluation per design (dedup), noise-free objectives | Optimization ADR |
| G | ρ·v·A as the anemometer proxy; the nine-point grid | Measurement ADR |
| H | Defect fixes: `feasible` tolerance, ledger hashing and dedup, penalty escalation, overhang check, heartbeat race | One ADR or operator sign-off per fix |
| I | About 60 test files (about 920 tests) that exist only for dead or retired code. *ADR-0013's count, from the import graph: 69 files, about 1,170 tests, removed with their modules* | Listed deletion, with the modules (done under ADR-0013) |

## Order of work this implies

*Superseded by the order in ADR-0013 ("Order of carrying it out"). Step 1 and step 3's CI are done, and
step 4 was carried out as a removal.*

1. Withdraw the two spike PASS files and stop the test that writes into `data/`.
2. Fix the flaky heartbeat test and the `feasible` tolerance (each a small, recorded decision).
3. Stand up CI and record the environment (lock file, SU2 version).
4. Remove dead and V1-only code (preserved at tag `v1-final`), with the tests listed.
5. Settle one set of geometry constants.
6. Write the objective, simulation, architecture, structure and optimization ADRs; each one names the
   tests in its group above.
7. Rebuild each area against its known-answer tests before any module is reused.

## Not vetted

- No solver run was made by the reviewers; the solver spike (`spikes/2026-12-solver-go-no-go/`) is the
  first corrected run.
- The 838 campaign configs and logs are not in the repo.
- Blades 02 and 03, the legacy generators, several superseded chains and some test bodies were read at
  the level of names and key assertions, not line by line.
- Physical properties of PLA at 15 % infill, buckling, modal response and seam-gap opening have no code
  to vet.
