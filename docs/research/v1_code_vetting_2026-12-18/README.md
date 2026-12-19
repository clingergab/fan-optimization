# V1 code vetting ledger — 2026-12-18

The record required by `CLAUDE.md` §7.6: no V1 module is built on in V2 work until its row here says
`verified`. Each area was reviewed by an independent reviewer told not to trust the existing tests and to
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

**Verdicts:** `verified` (independently checked, correct, fits the new direction) · `V1-bound` (does what
it says but encodes a V1 decision that has changed) · `defect` (wrong, with a reproduction in the report)
· `unverified` · `retire` (dead, superseded or leftover).

**Update rule:** the row is changed in the same commit that fixes, re-vets or moves the module.

## Headline

- **Suite:** 2,011 tests collected; 97.5 % line coverage. About 16 % of tests compare against an
  independently known answer; about 46 % pin what the code already does; about 46 % cover code that is
  dead or V1-only. No test runs the solver. No CI runs. One test (`test_distributed_campaign.py:280`) is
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
| The 0.6d spike recorded a failed physics check as a pass | Read `data/spike_0_6d/results.json` | `closed_form_factor_f1 = 1.11e12` against a tolerance of 2; `closed_form_advisory_ok = false`; `overall_passed = true` |
| The trust region is centred on one objective's best point | Read `bo/backbone.py:291` | Confirmed (`argmax(y[:, incumbent_objective])`) |
| The overhang check is inverted | Read `geometry/manufacturability_cad.py:109-121` | Confirmed: flags a down-facing normal only when its downward component is small, so a flat ledge passes |
| `fan_pose` uses 13.3° per seam | Read imports and `schema.py:239` | Confirmed (`INTER_BLADE_ANGLE_DEG = 13.3`); 13.09 is not in `src/` |
| The anemometer proxy is not a force | Read `physical/anemometer.py:173-179` | Confirmed: returns ρ·v·A |
| The V1 reference state, early-stopping inner solver and linear score | Checked on 2026-12-18 during the review | Confirmed (review README, Finding 1) |

Not re-checked here: the trust-region benchmark numbers, the transposed material frames, the phantom
inertial load, the print-mesh interference, the linear-tetrahedron accuracy table, and the force-sign
reading of `CFz`. They stand on the reports' own reproductions.

## Ledger

### Simulation — `src/fanopt/cfd/`, `configs/su2/`

| Module | Verdict | Action |
|---|---|---|
| `configs.py` and templates `fan3d_unsteady`, `slice_unsteady`, `thin_plate_2d_pitching` | defect | Rewrite under an ADR from the solver spike's corrected case; old ones to `fanopt/v1/` |
| `j_fan.py` | defect | Rewrite; only the cycle-averaging arithmetic is reusable |
| `parsers.py` | defect | Rewrite small; must return residuals and iteration counts |
| `phase5.py` | defect | Move to `fanopt/v1/` |
| `config_hash.py` | defect | Delete, or hash the rendered config text |
| `spike_0_6d.py` | defect | Delete the gate; keep the closed form and projection |
| `naca_benchmark.py` | defect (minor) | Fix the one-step time offset; check convergence on a real run |
| `blade_aero_3d.py`, `blade_verify.py` | V1-bound | Move to `fanopt/v1/`; split out shard reading |
| `mesh.py` | V1-bound | Fix under an ADR (domain size, resolution, whole fan) |
| `phase3.py` | V1-bound | Extract `find_su2` / `run_su2` with convergence checks; rest to `fanopt/v1/` |
| `correlation.py` | V1-bound | Reuse the three rank statistics; delete `correlate` |
| `airfoil_mesh.py`, `airfoil_shapes.py` | verified | Reuse (geometry only) |
| `mesh_2d_slice.py`, `panel_slice.py`, `spike_0_6c.py`, `runner.py`, templates `fan3d_steady`, `slice_steady` | retire | Move to `fanopt/v1/` or delete |
| template `oscillating_airfoil_benchmark` | unverified | One real run with the residual history read |

### Optimization — `src/fanopt/bo/`

| Module | Verdict | Action |
|---|---|---|
| `backbone.py` | defect | Fix under an ADR: single-objective path, trust region, seeding; hypervolume, Pareto and `fit_gp` are sound |
| `blade_codec.py` | defect (via `blade.feasible`) | Move to `fanopt/v1/`; new codec for the new blade |
| `blade_campaign.py` | defect | Move to `fanopt/v1/`; rewrite the loop (failure penalties escalate; not reproducible) |
| `distributed_campaign.py` | defect | Move to `fanopt/v1/`; a failed row masks a later good one; stale-claim race; flaky heartbeat |
| `blade_objective_3d.py`, `blade_results.py`, `campaign_analysis.py` | V1-bound | Move to `fanopt/v1/` |
| `results.py` | V1-bound | Lift `non_dominated_mask` and `select_diverse`; rest to `fanopt/v1/` |
| `redo_validation.py` | V1-bound | Keep `ranking_agreement` |
| `structural.py`, `inertia.py` | V1-bound / unverified | Retire with the 2D chain |
| `codec.py`, `objective.py`, `cfd_objective.py`, `orchestration.py` | retire | Superseded 2D-slice chain |
| `architecture.py`, `spike_0_7b.py`, `spike_0_7c.py` | retire | No live caller |
| `architecture_bandit.py`, `multi_fidelity.py`, `pareto.py`, `saasbo.py`, `turbo.py` | retire | Empty stubs |

### Structure — `src/fanopt/topopt/`

| Module | Verdict | Action |
|---|---|---|
| `fea.py` | V1-bound | Correct as mathematics; replace linear tetrahedra for bending; add mass matrix, modal and buckling solves, under an ADR |
| `material.py` | verified | Reuse; the infill model is new work beside it |
| `plate_bending.py` | verified | Reuse as a flat-plate reference only |
| `design_domain.py` | defect | Material frames transposed; filter and volumes reusable |
| `blade_topopt.py` | defect | Rewrite the driver under an ADR (inertial load held at full-solid mass; unreachable target reported as converged); keep batch, resume and durable-write plumbing |
| `simp.py` | V1-bound | Keep for benchmarks; the new formulation needs a new optimizer |
| `loadcases.py` | V1-bound | Fix under an ADR (pivot, gravity, centripetal term, measured stroke) |
| `blade_fea_mesh.py` | V1-bound | Fix under an ADR (20 mm clamp, skin tagging, element order) |
| `pressure_map.py`, `solver.py`, `loads.py` | retire | No live caller; `loads.py` after moving three constants |

### Geometry and print — `src/fanopt/geometry/`

| Module | Verdict | Action |
|---|---|---|
| `to_stl.write_binary_stl`, `thickness_squeeze.py`, `blade_tail.py` | verified | Reuse |
| `print_blade.py` | V1-bound | Reuse the voxel and mesh core; side walls, tip cap and leveling change with the new blade |
| `bambu_3mf.py` | V1-bound | Reuse for single material; per-part extruder for two materials under an ADR; add an overwrite guard |
| `print_plate.py` | V1-bound | Reuse; add a bed-fit and overlap check |
| `fan_pose.py` | V1-bound | Pitch and count become arguments |
| `blade.py` | V1-bound, defect in `feasible` | Fix the tolerance, then move to `fanopt/v1/` |
| `blade_cad.py` | V1-bound | Keep the solid build; the fold gate is rewritten as an interference check on the print mesh |
| `schema.py` | V1-bound | Split under an ADR; it disagrees with `blade.py` (200 mm / 10 blades against 220 mm / 12) |
| `fan_seal.py` | V1-bound | Rewrite |
| `meridian_flatten.py`, `rib_detent.py`, `blade_detent.py` | V1-bound | Move to `fanopt/v1/` |
| `fan_assembly.py` | retire (inertia maths verified) | Lift the `compute_*` functions if wanted |
| `to_stl.carved_blade_mesh`, `to_stl.laplacian_smooth`, `blade_cad.carved_blade_with_boss` | defect | Delete (inflates volume by 1.28×) |
| `manufacturability.py`, `manufacturability_cad.py` | defect | Delete (inverted overhang check; filter ignores its input) |
| `blade_viz.py` | defect (minor) | Delete or rebuild |
| `envelope`, `fields`, `primitives`, `generator` and their `_cad` modules, `assembly_cad.py`, `spike_0_7a.py` | retire | Old plano-convex blade |

### Physical and utilities — `src/fanopt/physical/`, `src/fanopt/utils/`

| Module | Verdict | Action |
|---|---|---|
| `print_effort.py` | V1-bound | Mass, inertia and centre-of-mass kernels are correct and reusable; the effort and re-rank functions are replaced under the objective ADR |
| `imu.py` | V1-bound | Rewrite as a stroke extractor (no bias handling, coarse frequency, no up/down split) |
| `anemometer.py` | defect | Rewrite (ρ·v·A named as newtons; no handling of an unsigned meter or NaN) |
| `acoustic.py` | defect | Peak finder reports tones in white noise; move to `fanopt/v1/` |
| `inertia.py`, `calibration.py`, `click_rig.py`, `compute_probe.py` | V1-bound | Move to `fanopt/v1/` |
| `fab_noise.py` | V1-bound | Reuse `coefficient_of_variation_pct` only |
| `utils/ledger.py` | defect | Fix under an ADR; new schema for repeated measurements |
| `utils/drive_io.py`, `utils/slicing.py`, `utils/logging.py`, `utils/colab.py` | retire | No caller, or empty |

### Scripts, notebooks, data

- **Scripts (45):** keep 8, V1-only 27, dead 10. Per-file table in `6_tests_scripts_crosscutting.md`.
- **Notebooks (22):** keep 2, V1-only 9, dead 11; three are broken against `main`; two push PASS markers
  to `main` with a Colab secret.
- **Spike PASS files** (`data/spike_0_6c`, `data/spike_0_6d`): to be withdrawn; the 0.6d result records a
  factor of 1.1e12 against the analytic value as an advisory failure with an overall pass.
- **`docs/effective_spec.yaml`** disagrees with the code on mass cap, blade count, length, rib width, Mach,
  Reynolds and more, and names an enforcing test that does not exist.
- **Environment:** CadQuery and Gmsh are imported by 15 modules but are in no `pyproject.toml` extra;
  `environment.yml` is not what runs; there is no lock file; the SU2 version is unrecorded.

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
| I | About 60 test files (about 920 tests) that exist only for dead or retired code | Listed deletion, with the modules |

## Order of work this implies

1. Withdraw the two spike PASS files and stop the test that writes into `data/`.
2. Fix the flaky heartbeat test and the `feasible` tolerance (each a small, recorded decision).
3. Stand up CI and record the environment (lock file, SU2 version).
4. Move dead and V1-only code to `fanopt/v1/` or delete it, in move-only changes with the tests listed.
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
