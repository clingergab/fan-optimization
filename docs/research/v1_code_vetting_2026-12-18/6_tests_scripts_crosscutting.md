# V1 code vetting 6 — tests, scripts, notebooks, config plumbing, cross-cutting checks

Date: 2026-12-18. Repo: `main` at `48999f9`. Read-only review; nothing in `src/`, `scripts/`, `tests/`,
`configs/`, `notebooks/` or `docs/` was edited.

**Evidence labels used throughout:** **[ran]** = shown by a command executed in this review;
**[read]** = shown by reading the file at the cited lines; **[suspect]** = inferred, not confirmed.

**How it was done.** One full suite run with coverage; one AST pass over `src/`, `scripts/`, `tests/`
(imports, import graph, constants, markers, literals); seven parallel slice reviews whose per-file tables
are Appendices A–G. Per-test class counts are a reviewer's judgement per test function (a parametrized
function counts once), about ±2 per file; where a slice classified a file from its test names and assert
lines instead of the full body, its appendix says so. Headline claims taken from the slices were re-checked
against the files before being repeated here.

**Side effect of this review, disclosed:** running the suite created the empty, git-ignored directory
`data/spike_0_6d/meshes/` (a test writes into the repo; see §1.6). `git status` is clean.

---

## 0. Summary

1. **The suite never runs the solver and never compares a flow quantity with an outside answer.** Of 1,993
   test functions, 309 are known-answer tests, and every one of them is for arithmetic, statistics or
   geometry on hand-made inputs. Zero check the fluid's density, the inner-iteration count, or a force on a
   known body. `SU2_CFD` is not on `PATH` on the machine the suite runs on; every SU2 history file a test
   reads was written by that test.
2. **The faulty settings are pinned as correct.** About 28 tests assert Mach 1e-9,
   `FREESTREAM_PRESS_EQ_ONE`, the signed CFz mean and ×12; a tracked gate file records the solver being
   1.1 × 10¹² away from the analytic answer and still says PASS; the audit catalogue forbids the names of
   the convergence and benchmark checks that were removed.
3. **About 46 % of test functions (≈920) exercise code that is dead or V1-only**, and 98 % line coverage is
   reached mostly through pinned-behaviour tests. Coverage measures lines executed, which a fake solver
   satisfies.
4. **The suite is not reliably green.** `test_heartbeat_context_manager_beats_on_entry_and_refreshes`
   failed in the full run and in 5 of 13 isolated re-runs [ran].
5. **No CI exists** (no `.github/`), pre-commit is configured but no hook is installed in `.git/hooks`,
   and the dependency set that actually runs the code is not recorded anywhere.

---

## 1. The test suite (part A)

### 1.1 Run results [ran]

Command: `/usr/local/bin/python3 -m pytest -p no:cacheprovider --cov=fanopt --cov-report=term --cov-report=json -rsx --durations=25 -q`
(with `pyproject.toml` `addopts = "-ra --strict-markers --strict-config -n auto"`).

| Item | Result |
|---|---|
| Collected / outcome | 2,011 items: 2,008 passed, **1 failed**, 2 skipped, 71 warnings |
| Wall time | 8 min 31 s with seven other review processes on the machine (the usual figure is about 3.5 min) |
| Failure | `tests/test_bo/test_distributed_campaign.py:280` `test_heartbeat_context_manager_beats_on_entry_and_refreshes` |
| Flake rate of that test alone | 5 failures in 13 isolated runs (`-p no:xdist -o addopts=""`) |
| Skips | `tests/test_geometry/test_no_rib_pivot_hole.py:98` and `:113` |
| Slowest | `test_phase5.py::test_run_verification_parallel_preserves_order` 219 s; `test_blade_topopt.py::test_batch_parallel_runs_designs_concurrently` 214 s; `test_blade_topopt.py::test_rescreen_batch_parallel` 193 s; `test_blade_cad.py::test_trimesh_finer_tol_more_triangles` 174 s (all inflated by load) |

**The failing test.** `_heartbeat` (`src/fanopt/bo/distributed_campaign.py:425-446`) writes the heartbeat
file, then starts a daemon thread whose first action is to rewrite the same file with `Path.write_text`
(`:187-197`, `:414-421`). `write_text` truncates before writing, so a reader can see an empty file;
`_heartbeat_age_seconds` (`:200-210`) then returns `None` and `_session_alive` returns `False`. The test
reads in exactly that window. [read] for the mechanism, [ran] for the flake; I did not instrument the race
to prove it is the cause. In production a torn read falls back to the claim-age backstop (`:240-244`), so
the effect there is small, but under CLAUDE.md §7.1 ("zero failures") the suite as it stands cannot be used
as a gate without re-running until green.

### 1.2 Classification [read; counts are judgement, ±2 per file]

Classes: (i) known-answer; (ii) property; (iii) pinned behaviour; (iv) replaces the project's own
internals; (v) audit/document gate; (vi) code that is dead or V1-only — **(vi) is an overlay**: each such
test is also counted in (i)–(v).

| Area | Files | Test functions | (i) | (ii) | (iii) | (iv) | (v) | of which (vi) |
|---|---|---|---|---|---|---|---|---|
| `tests/test_cfd` | 19 | 315 | 55 | 96 | 139 | 21 | 4 | ~85 (123 counting the never-run NACA chain) |
| `tests/test_bo` | 18 | 256 | 9 | 114 | 117 | 16 | 0 | ~110 |
| `tests/test_geometry` | 33 | 667 | 145 | 326 | 186 | 5 | 5 | 303 |
| `tests/test_topopt` | 11 | 171 | 39 | 73 | 59 | 0 | 0 | 46 |
| `tests/test_physical` | 8 | 152 | 37 | 20 | 95 | 0 | 0 | 65 |
| `tests/test_utils` | 4 | 86 | 1 | 29 | 56 | 0 | 0 | 57 |
| `tests/test_audit` | 2 | 4 | 0 | 0 | 0 | 0 | 4 | 0 |
| `tests/test_scripts` (non-spike) | 24 | 215 | 19 | 33 | 147 | 16 | 0 | 155 |
| `tests/test_scripts` (spike) | 15 | 127 | 4 | 8 | 111 | 4 | 0 | ~100 |
| **Total** | **134** | **1,993** | **309 (16 %)** | **699 (35 %)** | **910 (46 %)** | **62 (3 %)** | **13 (1 %)** | **≈920 (46 %)** |

One row per test file: Appendix A (`test_cfd`, `test_bo`), B (`test_geometry`), C (`test_topopt`,
`test_physical`, `test_utils`, `test_audit`), D §test table (non-spike script tests), E §4 (spike script
tests).

What the 309 known-answer tests are answers to:

| Area | What is checked against an outside value | What is not |
|---|---|---|
| cfd (55) | Cycle averaging, standard error, correlation statistics, NACA thickness formula, mesh node counts on hand shapes | Any flow quantity. No density, no residual, no force on a body |
| bo (9) | Hypervolume and ranking arithmetic | GP fit quality on a function with a known optimum; objective values |
| geometry (145) | 48 on the legacy generator, 75 on the print path (boxes, slabs), 6 in `test_schema.py`, 16 on `blade`/`blade_cad` (interpolation and clearance identities) | Volume, mass or inertia of the live blade against a hand value |
| topopt (39) | von Mises identities, strain-recovery patch tests, Timoshenko plate (3 %) on `plate_bending.py` — a V1-only 2D module | A solved displacement of the live 3D FEA (`fea.py`); the only solved case asserts `tip_dz > 0` (`test_fea.py:97`). No finite-difference sensitivity check exists anywhere (`grep -rniE "finite.diff|perturb" tests/test_topopt` is empty [ran]) |
| physical (37) | SHM work `2Iω²`, pendulum period, FFT peak of a synthetic sine | Units of the anemometer proxy (see §5.4); the effort model against any measurement |
| scripts (23) | Small identities | Anything simulated |

### 1.3 Why 2,000 passing tests did not catch the simulation faults

Each of the three faults sits in a place no test looks:

| Fault | Where it lives | Why no test saw it |
|---|---|---|
| Fluid density 7.9e6 kg/m³ | SU2's own log (`data/stage2_probe/flat_coarse/verify.cfg.log:160-161,189`: "density computed from the Reynolds number", 7.868e+06) [ran `grep`] | The log is produced only by running SU2. No test runs SU2 (`which SU2_CFD` → not found; the binary is at `~/su2-local/extracted/bin/` and not on `PATH`) [ran]. The `cfd` marker declared in `pyproject.toml` is used by zero tests [ran]. The only density assertion in the suite is `tests/test_cfd/test_j_fan.py:31-32`, on the Python constant `RHO_AIR_KG_PER_M3 = 1.225`, which feeds the plane-flux functions — and those have no production caller (§5.3) |
| Inner solver stops at the minimum iteration | `CONV_STARTITER= 10`, `CONV_RESIDUAL_MINVAL= -8` as bare literals in `configs/su2/*.cfg.j2` (e.g. `slice_unsteady.cfg.j2:80-81`) | Neither key appears in any test (Appendix A §7). The parser keeps "the LAST inner-iter value at each outer step (the converged sub-iteration)" (`src/fanopt/cfd/parsers.py:166-195`) and discards the inner-iteration number and residual — convergence is asserted in a docstring and never read from the file. Both literals are outside `CROSS_TIER`/`TIER_SPECIFIC`, so they are also outside the config hash |
| Score is a straight line in five knobs | The campaign ledger | A property of solver output over many designs. The evaluator's only tests (`tests/test_cfd/test_blade_aero_3d.py`, `tests/test_bo/test_blade_objective_3d.py`) replace geometry, mesh and SU2 with fakes |

Behind those three, five structural causes:

1. **Tests were written from the plan, so they verify that the code matches the plan.** When the plan was
   wrong, the tests enforced the error. `tests/test_cfd/test_unsteady_freestream_consistency.py:62-99`
   requires `MACH_NUMBER ≤ 1e-6` and `FREESTREAM_PRESS_EQ_ONE` — the combination from which SU2 derived the
   density.
2. **Every boundary with physics is replaced by a fixture.** Fixtures treat `j_fan` values of 1e10–1e14 as
   ordinary data (`test_redo_validation.py`, `test_backbone.py:49`, `test_correlation.py:23`), and
   `test_spike_0_6d.py:178` documents a real CL ≈ 10⁶ in its docstring and encodes it as a fixture.
3. **The checks that would have caught it were made advisory or deleted, and tests pin that.**
   `data/spike_0_6d/results.json` (tracked) records `recovered_ia_nondim_f1 = 1.01e11` against
   `closed_form_ia_nondim = 0.0902`, `closed_form_factor_f1 = 1.11e12`, `closed_form_advisory_ok: false`,
   `overall_passed: true` [ran `cat`]. The gate is two-frequency self-consistency only
   (`src/fanopt/cfd/spike_0_6d.py:440-482`), in which any constant scale error cancels;
   `tests/test_cfd/test_spike_0_6d.py:344,432` and `tests/test_scripts/test_run_spike_0_6d.py:111` pin that
   the closed-form check never gates. The NACA 0012 sub-spike was removed as "can't be validated"
   (`spike_0_6c.py:12-20`), and `docs/retired_phrases.yaml:308,426` now forbids the identifiers
   `NACA0012_REFERENCE` and `check_convergence` in `src/`. The two PASS files were the campaign's launch
   gate (`scripts/launch_phase4.py:54-55`).
4. **Line coverage was the stated target** (CLAUDE.md §5.1, ">80 %"). 98 % is reached; no rule asked what
   the covering tests compare against.
5. **The audit gate checks vocabulary.** `tests/test_audit/` scans `src/fanopt/**/*.py` for 37 regexes.
   36 match nothing and the 37th is fully allow-listed (Appendix G §2) — it cannot fail today, and it says
   nothing about correctness, yet §7.1 lists it as a verification step.

**What else the suite could be failing to catch** (same mechanisms, other places):

- Live 3D FEA displacement magnitude (`topopt/fea.py`): sign-only test. [read]
- TO sensitivities: project memory says "FD-verified"; no such test is in the repo. [ran grep]
- TO aero load: a uniform 10 Pa placeholder (`AERO_PRESSURE_PA`, `bo/blade_objective_3d.py:44`;
  `topopt/pressure_map.py` has no caller). [read]
- Blade mass, volume and wrist inertia of the live blade: accepted within 40 %, two decades and three
  decades respectively (`test_blade_cad.py:142,148`; `test_fan_assembly.py:158-178`). [read]
- Fold clearance: 18 "folds clear" assertions against one negative control that works only by
  monkeypatching `_panel_window` (`test_blade_cad.py:301`). [read]
- Anemometer proxy units (§5.4). [read]
- The legacy generator's manufacturability filter marks every geometric check pending, so its score is
  always 1.0 (`test_manufacturability.py:148` passes because nothing is checked). [read]

### 1.4 Skips, expected failures, coverage exclusions

No `xfail` anywhere [ran grep]. No `importorskip`. Markers in use: `slow` on 3 tests; `cfd`, `topopt`,
`audit` on none.

| Skip | Stated reason | Holds? |
|---|---|---|
| `tests/test_geometry/test_no_rib_pivot_hole.py:98` (runtime, every run) | "generate_rib function block not found in spec" | **No.** The block is at `docs/report-final.md:2496`; the test's body regex fails on `)` inside signature comments (Appendix B) |
| `tests/test_geometry/test_no_rib_pivot_hole.py:113` (runtime, every run) | "generate_guard_stick function block not found in spec" | **No.** Block at `docs/report-final.md:2552`; same regex fault |
| Module-level `find_spec` skips in 40 test files (gmsh, cadquery, botorch, skfem, skimage, manifold3d) across `test_bo`, `test_cfd`, `test_geometry`, `test_topopt`, `test_scripts` — per-file lines in Appendices A–E | "env-dependent" | Hold as written; none fires on this machine. But gmsh and cadquery are in no `pyproject.toml` extra, so a `pip install -e .[dev,bo,cfd,topopt,stl]` environment silently skips roughly 350 tests (≈100 cfd/bo, 186 geometry, 70 topopt) and still reports green |
| One `numpyro` `skipif` in `test_bo/test_backbone.py` | SAASBO optional | Holds; does not fire here |
| `tests/test_audit/test_no_stale_architecture_refs.py` | skips if the catalogue is missing or empty | A missing catalogue should fail a gate, not skip it |
| Dead skip branches `test_click_feature_preservation.py:101`, `test_panel_mask.py:92` (`BBOX_SHIM`) | — | Unreachable |

**`pragma: no cover` (59 sites) [ran grep; full list in Appendix H].** 29 are the `find_spec` guard lines in
tests. The 30 in code:

| Site | Stated reason | Holds? |
|---|---|---|
| `src/fanopt/bo/backbone.py:127` | "a whole batch failing is a config/geometry bug" | **No.** Reachable in a real campaign (SU2 missing, all designs infeasible); the branch silently sets the penalty to 0.0, which is then a *good* score for a minimized column |
| `src/fanopt/physical/imu.py:86` | "load_imu_csv rejects size<8 already" | **No** — a test executes the line (Appendix C) |
| `src/fanopt/physical/imu.py:245, 255-257` | unreachable fallback | Holds; it is dead code kept "as paranoia" and should be deleted, not excluded |
| `src/fanopt/topopt/fea.py:28` | "non-glibc frees via the native allocator" | Marks the branch macOS always takes; harmless, wording misleading |
| `src/fanopt/topopt/fea.py:190` | glibc only | Holds on macOS; never tested anywhere, and it is the Colab path |
| `src/fanopt/topopt/blade_fea_mesh.py:161, 187`; `design_domain.py:178`; `geometry/blade_cad.py:489` | "always" true for the blade | Hold only for the V1 blade family; a new architecture can reach them |
| `src/fanopt/bo/cfd_objective.py:53`; `bo/results.py:155`; `topopt/blade_topopt.py:557`; `topopt/loads.py:116`; `geometry/generator.py:74, 329`; `geometry/fields.py:192`; `geometry/primitives_cad.py:159`; `geometry/fields_cad.py:109, 190, 269`; `cfd/mesh.py:149`; `cfd/airfoil_mesh.py:176`; `physical/anemometer.py:220` | defensive / schema rejects earlier | Plausible [read, not each proven]; all but `blade_topopt.py:557` and `anemometer.py:220` are in V1-only modules |
| `scripts/print_strategy.py:94`, `smoke_test.py:100`, `fan_addin.py:80` | `__main__` guard | Redundant with `[tool.coverage.report] exclude_lines` |
| `scripts/run_spike_0_7c_smoke.py:304` | toggle left False | Dead branch |

### 1.5 Coverage [ran]

| Package | Statements | Missed | Line coverage |
|---|---|---|---|
| `fanopt.bo` | 2,066 | 81 | 96.1 % |
| `fanopt.cfd` | 1,473 | 80 | 94.6 % |
| `fanopt.geometry` | 2,513 | 37 | 98.5 % |
| `fanopt.physical` | 829 | 3 | 99.6 % |
| `fanopt.topopt` | 1,050 | 0 | 100.0 % |
| `fanopt.utils` | 334 | 4 | 98.8 % |
| **Total** | 8,268 | 205 | **97.5 %** |

Line coverage only: `pyproject.toml` has no `[tool.coverage.run]` (no `branch = true`, no `source`), no
`fail_under`, and `scripts/` is not measured. Modules at 0 %: the eight empty scaffolds (§5.2).

**Important code covered only by class (iii)/(iv) tests, or by nothing that checks its numbers:**

| Code | Coverage | What covers it |
|---|---|---|
| `configs/su2/*.cfg.j2` + `cfd/configs.py` (the reference state) | 85 % | 50 of 65 tests in `test_configs.py` are string-presence checks on the rendered template; the freestream test pins the faulty values |
| `cfd/blade_aero_3d.py`, `bo/blade_objective_3d.py` (the campaign's evaluator) | 100 % / 98 % | Fakes for geometry, mesh and SU2 |
| `cfd/parsers.py::parse_su2_unsteady_force_series` | 98 % | Hand-written CSVs; nothing about inner iterations |
| `cfd/phase5.py`, `cfd/blade_verify.py`, `cfd/mesh.py` | 95–98 % | Mesh built for real (gmsh); SU2 faked; no mesh-quality or boundary-layer check |
| `cfd/naca_benchmark.py` | 84 % | `run_benchmark` replaced; the benchmark was never compared with a reference |
| `topopt/fea.py`, `topopt/blade_topopt.py` | 100 % | Sign-only solve; 47 plumbing/reproducibility tests; batch tests inject a fake `optimize` |
| `bo/distributed_campaign.py`, `bo/backbone.py` | 92 % / ~100 % | Synthetic objectives; ledger mechanics are well tested, optimizer quality is not |
| `physical/print_effort.py` | ~100 % | The fit test's "slicer" is the project's own mass model (`test_fit_recovers_the_model_the_slices_came_from`) |
| `geometry/blade_cad.py` mass/volume/fold | ~100 % | Wide bands; one monkeypatched negative control |
| `scripts/*.py` | not measured | — |

### 1.6 Tests that depend on things outside `tests/`

| Dependency | Tests | Consequence |
|---|---|---|
| **Writes into the repo and deletes a data file** | `tests/test_scripts/test_gen_benchmark_meshes.py:146-164` writes and unlinks `<repo>/data/spike_0_6d/meshes/thin_plate_2d.su2` | Deletes a real mesh if one is there [read]; created `data/spike_0_6d/meshes/` during this review's run [ran] |
| `docs/report-final.md` | `test_geometry/test_no_rib_pivot_hole.py` (regex-parses pseudo-code); `test_cfd/test_unsteady_freestream_consistency.py:27-35` (resolves the path, never uses it) | Moving the plan turns the first into silent skips |
| `docs/retired_phrases.yaml` | `tests/test_audit/test_no_stale_architecture_refs.py` | Moving it makes the gate skip |
| `docs/plan_R11.md` (as a string) | six spike-script tests assert `spec_reference` starts with it | Pin a superseded plan's path |
| `src/fanopt/geometry/schema.py` read as text | `test_no_rib_pivot_hole.py` | Breaks on a move |
| `configs/su2/*.j2`, `configs/architecture_enumeration.yaml` | `test_configs.py`, `test_unsteady_freestream_consistency.py`, `test_run_spike_0_6c.py:31`, `test_bo/test_architecture.py` | Correcting a template breaks them (intended, but see §7.3) |
| `scripts/` via `sys.path.insert` | `tests/test_scripts/conftest.py:13-17` and 16 files repeating it; `test_geometry/test_click_feature_preservation.py`, `test_panel_mask.py` import `scripts/run_spike_0_7a.py` | Package tests depend on a spike script |
| `docs/effective_spec.yaml` | **none** — its header names `tests/test_audit/test_effective_spec_consistency.py`, which does not exist [ran `ls`] | The "single source of truth" is unenforced |
| Network, Drive, `print_ready/`, absolute user paths | none found | — |

### 1.7 The ten tests that give the most false confidence

| # | Test | Why |
|---|---|---|
| 1 | `tests/test_cfd/test_unsteady_freestream_consistency.py` (4 tests) | Presented as the guarantee that the unsteady run is "moving body in still air". Two of the four return early on the path the template uses (`:111-113`, `:133-139`) and cannot fail; the other two *require* Mach ≤ 1e-6 and `FREESTREAM_PRESS_EQ_ONE`, the settings behind the 7.9e6 kg/m³ density. A correct fix must break it |
| 2 | `tests/test_cfd/test_spike_0_6d.py:344, 432` with `tests/test_scripts/test_run_spike_0_6d.py:111` and `test_run_spike_0_6d_2.py:34` | Pin that the closed-form added-mass comparison and the magnitude check are advisory. The tracked result they protect is off by 1.1e12 and marked PASS |
| 3 | `tests/test_cfd/test_j_fan.py::test_density_lock` and the plane-flux tests (`:31-97`) | The suite's only air-density check and its only momentum-flux known answers, on functions the campaign never called |
| 4 | `tests/test_cfd/test_blade_aero_3d.py` (all) and `tests/test_bo/test_blade_objective_3d.py:49-109` | The only tests of the campaign evaluator; geometry, mesh and SU2 are fakes. They pin the signed CFz cycle mean, the default metric "mean" and ×12 |
| 5 | `tests/test_cfd/test_configs.py` (50 of 65) | String-presence checks on the SU2 template. Reads as thorough config validation; verifies the template contains what the template contains |
| 6 | `tests/test_scripts/test_run_spike_0_6c.py:59-95` | Accepts a five-row hand-written CSV as proof the solver ran, and asserts `mach_unsteady_lock == 1e-9`. Backs `data/spike_0_6c/PASS`, half of the campaign launch gate |
| 7 | `tests/test_topopt/test_fea.py::test_cantilever_deflects_in_load_direction` (`:97`) | The live FEA's only solved case asserts `tip_dz > 0`. A stiffness wrong by any positive factor passes |
| 8 | `tests/test_scripts/test_diagnose_su2_pitching_regime.py:53-59` `test_diagnose_added_mass_history_classifies_correctly` | Certifies a classifier that calls a 90° lag "added mass" and 180° a "sign error"; a force proportional to α̈ is 180° from α. The fixture carries the same error [read; phase convention in a freestream not checked] |
| 9 | `tests/test_geometry/test_blade_cad.py:142, 148` and `tests/test_geometry/test_fan_assembly.py:158-178` | Mass, volume and inertia of the blade — the numbers behind "effort" — accepted within 40 %, two decades and three decades |
| 10 | `tests/test_audit/test_no_stale_architecture_refs.py` | Listed in CLAUDE.md §7.1 as a binding verification step. Cannot fire today, checks vocabulary only, and its catalogue bans the names of the removed physics checks |

Close runners-up: `test_scripts/test_run_naca_benchmark.py::test_run_writes_metrics_json` (asserts a
hard-coded 1.23 from a replaced `run_benchmark`); `test_physical/test_calibration.py:62`
(`== approx(...) or > 0` — the second clause makes the first irrelevant [ran `sed`]);
`test_physical/test_anemometer.py::test_uniform_flow_gives_rho_v_A` and
`test_scripts/test_run_spike_0_3_baseline.py:97-103` (restate a formula with the wrong unit);
`test_geometry/test_schema.py` (27 of 38 tests are `CONST == the same literal`, several for superseded
values: `BLADE_COUNT_DEFAULT == 10`, 200 mm, `(8, 10, 12)`).

### 1.8 Test configuration, pre-commit, CI

| Item | Finding |
|---|---|
| CI | None. No `.github/` directory [ran `ls`] |
| pre-commit | `.pre-commit-config.yaml` exists (ruff `--fix`, black, mypy, large-file 2,000 kB). No hook is installed: `.git/hooks` contains only samples [ran]. Three tracked 7.5 MB STLs in `docs/models/` exceed the configured limit |
| pytest `addopts` | `-n auto` makes every run parallel; timing-sensitive tests (heartbeat, parallel-batch) run under contention. `--strict-markers` is on; three of four declared markers are unused |
| coverage | No `fail_under`, no branch coverage, `scripts/` unmeasured |
| mypy | `strict = false`, `ignore_missing_imports = true` |
| `tests/conftest.py` | Empty stub |
| Rule violations in tests (CLAUDE.md §4.1/§5.2) | Imports inside test bodies: `test_bo/test_distributed_campaign.py:323`, `test_geometry/test_generator_cad.py:179,192`, `test_manufacturability_cad.py:192`, `test_primitives_cad.py:285`, `test_scripts/test_run_phase5_verify_blade.py:33,110,189`, `test_scripts/test_smoke_test.py:77` [ran AST] |

---

## 2. Scripts (part B)

One row per script, with `--help` result, test file, logic size, V1 tie, outputs and verdict: **Appendix D
§scripts** (25 non-spike) and **Appendix E §3** (20 spike). All 45 answer `--help` with exit 0 when run
from an empty directory outside the repo [ran]; no script body was executed.

| Verdict | Non-spike (25) | Spike (20) | Total |
|---|---|---|---|
| Keep | 5: `build_print_blades`, `calibrate_print_mass`, `make_bambu_template`, `make_print_plate`, `run_phase6_physical` | 3: `spike_0_2_analyze`, `run_spike_0_3_baseline` (after the unit fix), `run_spike_0_5` | 8 |
| V1-only | 14 | 13 | 27 |
| Dead | 6: `analyze_phase4`, `fan_addin`, `print_strategy`, `run_naca_benchmark`, `run_phase1_smoketest`, `smoke_test` | 4: `run_spike_0_6a`, `run_spike_0_6b`, `run_spike_0_7`, `run_spike_0_7c_seed` | 10 |

**Scripts with no test file:** `run_phase1_smoketest`, `run_spike_0_1`, `run_spike_0_7`,
`run_spike_0_7c_seed`; `run_spike_0_6c_1` and `run_spike_0_7c_smoke` are covered only through a sibling's
test file.

**Overwrite and shared-location risks [read]:**

| Script | Risk |
|---|---|
| `make_bambu_template.py:62` | Moves onto `--out` with no existence guard; no test covers it |
| `calibrate_print_mass.py:135-137, 177` | Rewrites its template and its report in place |
| `build_print_blades.py:107-109` | Guarded and tested — but only in the script. The library writers `write_bambu_project` (`geometry/bambu_3mf.py:160`) and `with_project_settings` (`:184`) have no guard, so any other caller can overwrite a print file |
| `make_print_plate` | Guarded in the library (`geometry/print_plate.py:119`) — the pattern the others should follow |
| `run_spike_0_6c`, `run_spike_0_6c_1`, `run_spike_0_6d`, `run_spike_0_6d_2` | A default run overwrites the **tracked** `data/spike_0_6*/PASS` and `results.json` |
| `launch_phase4.py` | Creates a git tag `phase4-launch` |
| `run_spike_0_1` | Launches Fusion 360 unless `--dry-run` |
| `run_blade_campaign_distributed`, `run_phase5_verify_blade`, `recommend_designs` | Drive paths in usage examples; they write wherever `--out` points |

**Logic that belongs in the package (CLAUDE.md §4.2):** `build_print_blades` (`run` is 162 lines),
`calibrate_print_mass`, `diagnose_su2_pitching_regime`, `gen_benchmark_meshes` (256 lines of gmsh),
`parse_su2_history_to_cycles`, `rerank_v1_effort`, `run_phase5_verify_blade`, `run_phase2a_baseline_cfd`,
`launch_phase4`, `run_spike_0_7a` (~250 lines of shim that two `tests/test_geometry` files import),
`run_spike_0_7b` (~190), `run_spike_0_4`, `run_spike_0_6c_1`.

**Other findings:** `diagnose_su2_pitching_regime.py` mislabels the phase regimes (see §1.7 #8).
`run_phase2a_baseline_cfd.py:106-116` computes with bare standard-air literals (`300.0`, `101325.0`,
`1.4`, `287.05`) while `slice_steady.cfg.j2` sets no density [read; agreement with what SU2 used is
unchecked]. `rerank_v1_effort.py:45` re-declares `BLADE_COUNT = 12` and `build_print_blades.py:209` uses a
bare `12`. Stale references to `run_spike_0_6c_2.py` and `run_phase2_to.py`, which do not exist.
Imports after executable code: `diagnose_su2_pitching_regime.py:58-65`, `run_spike_0_7c_seed.py:47-48`,
`run_spike_0_7c_smoke.py:48-50` [ran AST].

---

## 3. Notebooks (part C)

One row per notebook: **Appendix F §2**. Not executed; parsed as JSON.

| Verdict | Count | Which |
|---|---|---|
| Keep, with conditions | 2 | `colab_naca_benchmark`, `learn_self_intersection` |
| V1-only | 9 | see Appendix F |
| Dead | 11 | see Appendix F |

- **Broken against `main` [ran import resolution]:** `aero_objective_walkthrough` imports
  `fanopt.cfd.blade_slice` and `fanopt.cfd.blade_aero` (neither exists); `colab_phase4_aero_campaign`
  imports a missing `run_phase4_aero`; `colab_phase2a_baseline_cfd` points at a missing
  `scripts/run_phase2_to.py`. Three notebooks clone the branch `blade-redesign-aero-first`, which no longer
  exists locally or on origin.
- **Credentials:** no literal token in any notebook. `colab_spike_0_6c` and `colab_spike_0_6d` (cell 22)
  read a Colab secret, embed it in a push URL and **push PASS markers to `main`**. Both hard-code a GitHub
  user name and an e-mail address in cell 2 (presence only; values not reproduced).
- **Runs are not reproducible:** every Colab notebook clones `main` at run time and pip-installs without
  version pins. Only SU2 is pinned (v8.0.1). No commit hash or package list is saved with results.
- **Decisions held only in cells:** campaign fidelity (3 cycles, 30 inner iterations), the probe design
  set, TO mesh/skin/screening limits. `blade_cad.N_RADIAL_SECTIONS = 40` is patched as a module global from
  four notebooks.
- **Folder mismatch:** Stage 3.C writes `verification.json` to `phase5_verify_blade`; Stage 4, the rescreen
  and the fan review read it from `stage3_verify_blade`.
- **Section 6 violations:** no notebook has a single import cell; 15 import `google.colab` conditionally;
  9 import scripts as modules via `sys.path`; the two spike notebooks carry two differing copies of a
  ~90-line SU2 installer and a ~60-line SU2 runner that calls `shutil.rmtree` on a Drive path.
- **Every campaign notebook drives the faulty template** (`fan3d_unsteady.cfg.j2`), and none checks
  free-stream density or inner-iteration counts.
- No test covers any notebook. `notebooks/README.md` lists all 22 but files the broken 2D walkthrough under
  "current".

---

## 4. Config and data plumbing (part D)

### 4.1 Dependencies: a fresh install does not reproduce the working environment [ran]

| Finding | Evidence |
|---|---|
| Everything is a floating lower bound; there is no lock file | `pyproject.toml`, `environment.yml` |
| The working environment is system Python 3.11.6 with pip, not conda | `which conda` → not found; `pip freeze` has 388 packages |
| `environment.yml` is not what runs | It names `fenics-dolfinx`, `mpi4py`, `petsc4py`; none is installed and none is imported by `src/` |
| **cadquery and gmsh are imported by 11 and 4 `src/` modules and are in no `pyproject.toml` extra** | AST import scan vs `[project.optional-dependencies]` |
| Declared but imported nowhere in `src/` | `vtk`, `meshio`, `numpyro`, `jsonschema`, `matplotlib` (scripts only) |
| Installed versions far above the floors | numpy 2.4.6 (floor 1.26), scipy 1.17.1, torch 2.7.1, botorch 0.18.1, gpytorch 1.15.2, cadquery 2.7.0, gmsh 4.15.2, scikit-fem 12.0.2 (floor 9), scikit-image 0.26.0, manifold3d 3.5.2 |
| The editable install's metadata is stale | `pip show fanopt` → version `0.1.0a0`, summary "(R11 plan)", no `tqdm` in Requires; `pyproject.toml` says `1.0.0` |
| SU2 | Not on `PATH`; a local build sits in `~/su2-local/`. Version is recorded only in notebooks (v8.0.1) |
| `pyproject.toml` `[project.urls]` | Points at the superseded `docs/plan_R11.md` |

### 4.2 Documents versus code constants

Full 34-row mismatch table with file:line on both sides: **Appendix G §1**. The serious ones
(`docs/effective_spec.yaml` vs code, loaded programmatically [ran]):

| Quantity | `effective_spec.yaml` | Code |
|---|---|---|
| Mass cap | 0.060 kg | `schema.MAX_TOTAL_MASS_KG = 0.300` (`schema.py:250`) |
| Blade count | 10 (`:39`, marked "LEGACY default") | `blade.BLADE_COUNT = 12` (`blade.py:181`); `schema.BLADE_COUNT_DEFAULT = 10` |
| Blade length | 200 mm | `blade.RIB_TIP_RADIUS_M = 0.220` (`blade.py:159`); `schema.L_BLADE_M = 0.2` |
| Rib base width | 12 mm | 4 mm |
| Mach | 0.0064 | 0.0070 steady; 1e-9 unsteady |
| Reynolds | 18,000 / 37,000 at 0.20 / 0.25 m | 43,000 at 0.27 m for all tiers |
| CFL | 10 | 1.0 |
| Pitching ω sign | +12.566 | −12.566 |
| Pitch amplitude unit | radians | degrees emitted |
| Deployed spread | 120° | 159.6° |
| Folded stack | 22–42 mm | 90 mm |
| Clearance | 0.15–0.20 mm | 0.4 mm |

- **The code itself holds two geometries.** `schema.py` keeps the legacy set (200 mm, default 10 blades);
  the live set is in `blade.py`. None of the `blade.py` constants appears in `effective_spec.yaml` or
  `locks_index.md`. `MAX_R_COM_WRIST_M = 0.160` is still derived from the 200 mm blade. CLAUDE.md §3's "the
  code constant wins" is ambiguous while two code constants disagree.
- **Fluid state.** The documents say 1.225 kg/m³. In code that number is a post-processing constant
  declared at `cfd/j_fan.py:50`, `physical/anemometer.py:42` and as defaults at `cfd/spike_0_6d.py:329,430`
  and `scripts/run_spike_0_6d_2.py:82`. The unsteady template gives SU2 Mach 1e-9, 300 K, 101,325 Pa,
  Re 43,000, L 0.27 — no density, viscosity or velocity. `cfd/configs.py:196-200` states the fallback path
  is "numerically equivalent for compressible-zero-flow runs"; no test or measurement backs the sentence.
  Only the 2026-12-18 review and `spikes/2026-12-solver-go-no-go/README.md` record the 7.9e6 problem.
- **15 of the 18 "CI gate" test files named across `effective_spec.*`, `locks_index.md` and
  `retired_phrases.yaml` do not exist** [ran `find`].
- **ADR index:** ADR-0005, cited 77 times in code and docs, has no entry in `docs/adr/README.md`; ADR-0003
  is cited by code and has no file; the index's ADR-0011 summary says the V1 campaign "stays valid".

### 4.3 The retired-phrase catalogue and the audit gate

Detail: Appendix G §2 and Appendix C §audit. 37 entries; scans `src/fanopt/**/*.py` only; 36 patterns match
nothing and the one that does (bare round labels, 24 lines) is fully allow-listed [ran]; section
allow-lists are inert because no markdown is scanned; the gate skips if the catalogue is missing.

For the new direction: about 30 entries are V1 architecture or spike vocabulary (60 g cap, 14 blades,
crank, rib pivot hole) and are moot now that blade count and length are open. Three kinds are actively
wrong: one entry defends the Mach 1e-9 setup; entries 22–36 forbid `check_convergence`,
`NACA0012_REFERENCE` and related identifiers that CLAUDE.md §5.5 now calls for; `^AOA\s*=`
(`retired_phrases.yaml:113`) forbids syntax the steady templates use. Editing the catalogue is the
operator's call (§7.3).

### 4.4 `configs/` other than `configs/su2`

`configs/architecture_enumeration.yaml` and `bo/architecture.py` have no caller but their own test.
`configs/fusion/*` is the Spike 0.1 V-unit add-in with hard-coded home-directory paths. Both V1-only.

### 4.5 Repository hygiene [ran]

| Item | Finding |
|---|---|
| **The evidence for Finding 1 is not in the repo** | `data/stage2_probe/` is git-ignored (`data/*`). The log showing 7.868e6 kg/m³ and the 3D histories exist only on this machine |
| `print_ready/` | 3.7 GB, git-ignored ("published as GitHub Release assets"). The printed fans' source files have no version control; given the overwrite history this needs a stated backup |
| `scratchpad_p5/` | Empty directory, git-ignored. Delete |
| `data/` | 734 MB local, 19 files tracked. Tracked spike PASS markers certify the faulty setup (§1.3) |
| Large tracked files | `docs/models/blade_0{0,2,3}_final_preview.stl`, 7.5 MB each |
| `.gitignore` | Lists `.claude/` after eleven individual `.claude/...` lines that it makes redundant |
| Stray tracked files | None of `.DS_Store`, `*.pyc`, `.coverage` is tracked. A stale `.coverage` and tool caches sit in the working tree, ignored |
| Docs | `docs/plan_R11.md` (494 kB) and `docs/report-final.md` (513 kB) are both tracked; ten `spike_*_protocol.md` files sit at `docs/` top level |

---

## 5. Cross-cutting checks (part E)

### 5.1 Imports [ran AST over 291 files]

- **Imports inside functions in `src/` and `scripts/`: none.**
- Inside test bodies: nine sites (listed in §1.8).
- Top-level imports after executable code in scripts: three scripts (§2). In tests, 150+ such lines are the
  `find_spec` skip pattern that CLAUDE.md §5.2 prescribes.
- **Import cycles between modules: none** (Tarjan SCC over 101 modules).
- **Wrong-direction imports between packages (CLAUDE.md §4.5):**

| Edge | Sites | Problem |
|---|---|---|
| `cfd → bo` | `cfd/blade_verify.py → bo/blade_codec`; `cfd/phase5.py → bo/codec`, `bo/inertia` | `bo → cfd` also exists (9 edges), so the two packages depend on each other. No module cycle yet, but the solver layer cannot be imported without the optimizer layer |
| `physical → cfd` | `physical/calibration.py`, `physical/print_effort.py → cfd/correlation` | Measurement code depends on the simulation package for a statistics helper; `correlation` belongs in `utils` |
| `bo → topopt` | `bo/structural.py → topopt/plate_bending` | V1 2D path only |
| Live path depends on legacy | `cfd/phase5.py` imports the legacy generator (`geometry.generator`, `fields`, `primitives`, `assembly_cad`), `bo.codec` and `bo.inertia`; the live evaluator imports `VerifyConfig`, `CFG_NAME` from `phase5` | The Stage-3 evaluator cannot be kept without dragging the 10-blade V-unit generator along |

### 5.2 Dead code [ran: importer map over `src/`, `scripts/`, `tests/`, notebook code cells]

| Module | Importers | Note |
|---|---|---|
| `bo/architecture_bandit.py`, `bo/multi_fidelity.py`, `bo/pareto.py`, `bo/saasbo.py`, `bo/turbo.py`, `cfd/runner.py`, `utils/colab.py`, `utils/logging.py` | none; no tests; 0 % coverage | 13-line empty scaffolds whose docstrings promise an implementation "in Phase 0 / 1". CLAUDE.md §2 and §8 still describe TuRBO, SAASBO and `bo/pareto.py` as part of the stack |
| `bo/architecture.py` (+ `configs/architecture_enumeration.yaml`) | its own test only | Blade-count bandit, dropped by ADR-0005 |
| `topopt/pressure_map.py` | its own test only (7 tests) | The CFD-pressure-to-FEA mapping was never wired; TO ran on a uniform 10 Pa |
| `topopt/solver.py` | its own test only | V1 2D rib TO |
| `utils/drive_io.py` (19 tests), `utils/slicing.py` (22 tests) | their own tests only | CLAUDE.md §2 describes "pre-sliced round-robin assignment" as the persistence design; nothing uses it |
| `bo/campaign_analysis.py`, `bo/redo_validation.py`, `geometry/blade_viz.py`, `geometry/fan_pose.py`, `geometry/fan_seal.py` | notebooks + tests only | Reachable only from notebooks, most of which are dead or V1-only |
| `cfd/spike_0_6c.py`, `cfd/spike_0_6d.py`, `bo/spike_0_7b.py`, `bo/spike_0_7c.py`, `geometry/spike_0_7a.py` (2,160 lines) | spike scripts and their tests only | Under CLAUDE.md §7.5 spikes live in `spikes/` |
| Plane-flux path: `j_fan.plane_momentum_flux`, `plane_flux_from_velocity`, `parsers.parse_su2_plane_flow_csv`, `plane_flux_series_from_csvs`, `ANALYSIS_PLANE_SIZE_M` | tests only [ran grep] | The plan's written metric, implemented, tested and never called |
| `cfd/naca_benchmark.py`, `airfoil_mesh.py`, `airfoil_shapes.py` | `run_naca_benchmark.py` (dead script) and one notebook | A benchmark never compared with its reference; the only piece worth reviving as a known-answer test |
| Legacy generator: `geometry/envelope`, `fields`, `primitives`, `manufacturability`, `generator`, their `_cad` twins, `assembly_cad`, `fan_assembly` | `bo/codec`, `bo/objective`, `bo/orchestration`, `bo/structural`, `bo/inertia`, `bo/cfd_objective`, `cfd/panel_slice`, `cfd/phase3`, `cfd/mesh_2d_slice`, `cfd/phase5` | The retired 2D / V-unit chain. `generator.generate_blade` returns descriptions and builds nothing |

### 5.3 Duplicate implementations

| Thing | Copies | Live one |
|---|---|---|
| Design codec | `bo/codec.py` (35-var legacy) and `bo/blade_codec.py` (33-knob) — same `SEARCH_SPACE`, `N_DIMS`, `_IDX` names | `blade_codec` |
| Objective | `bo/objective.py` (2D slice), `bo/cfd_objective.py` (its picklable wrapper), `bo/blade_objective_3d.py`; the last one's docstring also names `bo/blade_objective.py`, which does not exist | `blade_objective_3d` |
| Inertia | `bo/inertia.py` (CadQuery, legacy V-unit fan), `physical/inertia.py` (pendulum measurement), `geometry/fan_assembly.compute_i_wrist_kgm2`, `physical/print_effort.py` (as-printed), `geometry/blade.estimate_mass_kg` | none agreed; no cross-check between them |
| Campaign loop | `bo/orchestration.py`, `bo/blade_campaign.py`, `bo/distributed_campaign.py` (`CHECKPOINT_NAME`, `LEDGER_NAME` declared three times with `bo/results.py`) | `distributed_campaign` |
| Results | `bo/results.py`, `bo/blade_results.py`; `OBJECTIVE_SIGNS` declared in `backbone.py:57` and `results.py:35` | — |
| CFD case preparation | `cfd/phase3.py` (2D), `cfd/phase5.py` (3D legacy), `cfd/blade_verify.py` (3D live); `MESH_NAME`, `CFG_NAME`, `STEP_NAME`, `_DEMO_CYCLES = 3`, `_DEMO_INNER = 30` repeated | `blade_verify` |
| Meshers | `cfd/mesh.py`, `cfd/mesh_2d_slice.py`, `cfd/airfoil_mesh.py` (marker names declared in each) | `mesh.py` |
| Cycle-mean extraction | `phase3.extract_unsteady_mean` (infers steps per cycle from the series length), `phase5.extract_j_fan_3d` and `blade_aero_3d.evaluate_blade_aero_3d` (both fixed 200 and raise on short series; near-identical code) | `blade_aero_3d` |
| Geometry generator | legacy layered generator vs `geometry/blade.py` + `blade_cad.py` | `blade` |
| TO | `topopt/solver.py` + `loads.py` + `plate_bending.py` (2D) vs `blade_topopt.py` + `fea.py` (3D); `DEFAULT_VOLFRAC = 0.4` in both | `blade_topopt` |
| 3MF writing | `_OBJECT_PATH`, `_SETTINGS_PATH` in both `bambu_3mf.py` and `print_plate.py` | both live |

### 5.4 Docstrings that describe something other than what the code computes [read]

| Site | Says | Does |
|---|---|---|
| `cfd/j_fan.py:1-16` (module) | Unsteady J_fan is the directed momentum flux through the plane Σ, averaged over cycles 2..5 | No production path computes a plane flux. `reduce_cycles` is fed the SU2 `CFz` force-coefficient column |
| `cfd/j_fan.py:158-173` `reduce_cycles` | `instantaneous_flux[k]` is the plane integral ∫∫ρ·u_n·u_t dA | Any 1-D series; callers pass a dimensionless coefficient, so the "J_fan" in the ledger has no physical unit |
| `cfd/j_fan.py:194` `j_fan_peak`; `cfd/blade_aero_3d.py:36`; `bo/blade_objective_3d.py:86-88` | "rectified per-cycle **peak**" | Mean of the series clipped at zero — a rectified mean, not a peak |
| `cfd/blade_aero_3d.py:35` | "cycle-mean CFz thrust (spec's directed momentum flux)" | Surface-force coefficient; not equal to the momentum flux through a finite plane |
| `cfd/j_fan.py:50` | "flow Mach ~0.008, compressibility <0.01%" beside `RHO_AIR = 1.225` | The unsteady runs use Mach 1e-9 and a solver density of 7.9e6 |
| `cfd/parsers.py:186-188` | Keeps "the converged sub-iteration" | Keeps the last row per time step; convergence is never checked |
| `cfd/phase3.py:128-143` `extract_unsteady_mean` | "Cycle-averaged plunging force" | Infers steps per cycle as `size // n_cycles`; a truncated run is silently re-cut into wrong cycles — the fault `phase5.py:137-140` says must be raised |
| `cfd/configs.py:196-200` | The two freestream paths are "numerically equivalent" | Untested; the fallback path is the one that produced 7.9e6 |
| `physical/anemometer.py:166-179` `j_fan_proxy_from_grid` → `J_fan_proxy_N` | A force in newtons, proxy of the plane integral | `ρ·v·A`, a mass flow in kg/s. Momentum flux would be `ρ·v²·A` |
| `topopt/blade_topopt.py:21` vs `:329` | Inertial load tracks density each iteration | Built once (Appendix C) |
| `topopt/material.py:20-23` | G_z and ν_zp "from cited literature in schema" | `schema.py` has neither; `blade_topopt.py:236` uses the isotropic relation (Appendix C) |
| `scripts/diagnose_su2_pitching_regime.py` | 90° lag = added mass, 180° = sign error | Reversed for a force proportional to α̈ (Appendix D) |
| `bo/blade_objective_3d.py:1-10` | "whole-fan wind = per-blade × blade_count" | One isolated blade's coefficient × 12; no interaction, no wind quantity |
| `geometry/generator.py` (`generate_blade`) | Generates a blade | Returns layer descriptions; builds no geometry (Appendix B) |
| Eight scaffold modules (§5.2) | "invoking any helper will raise NotImplementedError via the package-level guard" | Empty modules; there is no such guard |

### 5.5 Constants re-declared outside `schema.py` / `configs.py` [ran AST]

| Constant | Sites | Values agree? |
|---|---|---|
| `ALPHA_MAX_RAD_PER_S2` | `schema.py:277` (derived, 110.24), `physical/click_rig.py:86` (`110.0`) | No |
| `L_WRIST_TO_TIP_M` | `schema.py:122` (`D_HANDLE_M + 0.22`), `click_rig.py:92` (`0.27`) | Numerically yes; independent |
| `HUB_RADIUS_M`, `L_BLADE_M`, `RIB_TIP_TAPER_M` | `schema.py:134,110,137`; `geometry/spike_0_7a.py:81-83` | Yes; a fourth there is 0.0225 vs schema's 0.0232 (Appendix B) |
| `RHO_AIR_KG_PER_M3` | `cfd/j_fan.py:50`, `physical/anemometer.py:42` (+ literal defaults in `spike_0_6d.py`, `run_spike_0_6d_2.py`) | Yes; none in `schema.py` or `configs.py` |
| Blade count | `blade.py:181` (12), `schema.py:234` (default 10), `rerank_v1_effort.py:45` (12), `build_print_blades.py:209` (bare 12) | No |
| `DEFAULT_VOLFRAC` | `topopt/blade_topopt.py:109`, `topopt/loads.py:48` | Yes |
| `OBJECTIVE_SIGNS`, `CHECKPOINT_NAME`, `LEDGER_NAME`, mesh/cfg file names, marker names, `_DEMO_CYCLES`, `_DEMO_INNER`, `POLARITY_OPTIONS`, 3MF paths | §5.3 | Yes; duplicated |
| `SCHEMA_VERSION` | `utils/ledger.py:42` (`2`), `geometry/spike_0_7a.py:109` (a string) | Different things under one name |
| Stroke targets | `physical/imu.py:52-54` | Independent of `schema.py` (Appendix C) |

### 5.6 Markers and bare physical literals [ran]

- `TODO`/`FIXME`/`HACK`/`XXX`: none in `src/` or `scripts/`. Two in tests:
  `tests/test_geometry/test_envelope_cad.py:440, 449` — a test of "current behaviour" for an unimplemented
  feature, which pins a known gap.
- Bare literals that are physical constants:

| Site | Literal |
|---|---|
| `configs/su2/*.cfg.j2` | `FREESTREAM_TEMPERATURE= 300.0`, `FREESTREAM_PRESSURE= 101325.0`, `MACH_NUMBER= 1e-9`, `CONV_RESIDUAL_MINVAL= -8`, `CONV_STARTITER= 10`, `LINEAR_SOLVER_ERROR= 1E-6`, `LINEAR_SOLVER_ITER= 25` — none rendered from a named constant, none in the config hash |
| `cfd/configs.py:86, 358` | `101325.0` |
| `cfd/configs.py:69` | "2.37 / 340" (speed of sound in a docstring; the template's 300 K gives 347 m/s) |
| `cfd/naca_benchmark.py:45-46` | `GAMMA_AIR = 1.4`, `R_SPECIFIC_AIR_J_KGK = 287.05` (named, local) |
| `scripts/run_phase2a_baseline_cfd.py:106-109` | `300.0`, `101325.0`, `1.4`, `287.05` |
| `bo/blade_objective_3d.py:44-45` | `AERO_PRESSURE_PA = 10.0` ("§9.2 distributed-pressure reference"), `_CLAMPED_PLATE_ALPHA = 0.0138` (the clamped square-plate coefficient for ν = 0.3; applied to a trapezoid strip) |
| `tests/test_cfd/test_unsteady_freestream_consistency.py:38` | `V_TIP_MPS = 2.37` re-declared in a test |
| `geometry/schema.py:304, 319` | `RHO_PETG = 1270.0`, `RHO_PLA = 1240.0` — named, in the right place, unsourced; as-printed density at 15 % infill is what matters and lives in `print_effort.py` |

---

## 6. What was verified how

| Verified by running | Verified by reading | Suspected only |
|---|---|---|
| Suite outcome, the flaky test and its rate, skips, per-package coverage, durations | Test classification (per-file judgement; partial reads flagged in the appendices) | That the heartbeat flake is the truncate-then-write race |
| `--help` on all 45 scripts | Script logic size, overwrite guards, V1 ties | That `run_phase2a_baseline_cfd`'s air literals disagree with what SU2 used |
| AST: imports, cycles, package edges, importer map, duplicate constants, markers | Docstring-versus-code table | The 1.1e12 factor in `spike_0_6d/results.json` being density alone |
| `pip freeze`, `pip show`, tool locations, hook installation, absence of `.github/` | Notebook contents (parsed, not executed) | That a pip-only environment skips ~350 tests (counted from the guards, not run in such an environment) |
| `effective_spec.yaml` vs code constants; missing gate test files; audit patterns matching nothing | Audit catalogue's fit to the new direction | The phase convention in `diagnose_su2_pitching_regime` under a freestream |
| Density line in `verify.cfg.log`; spike `results.json` values; tracked/ignored files; sizes | Pragma reasons (each "plausible" one not individually proven) | |

---

## 7. Prioritized list

### 7.1 Must be fixed or removed before any code is reused

1. **Withdraw the two gate files.** `data/spike_0_6c/PASS` and `data/spike_0_6d/PASS` certify the faulty
   setup, and `launch_phase4.py` trusts them. Mark them superseded (an ADR, not a silent delete).
2. **No reuse of `configs/su2/*.cfg.j2`, `cfd/configs.py`, `cfd/parsers.py`, `cfd/blade_aero_3d.py`,
   `bo/blade_objective_3d.py` as they stand.** The parser must read inner-iteration count and residual and
   fail on a minimum-iteration exit; the reference state must be rendered from named constants that are in
   the config hash; the result must carry a unit.
3. **Stop the test that deletes repo data** (`test_gen_benchmark_meshes.py:146-164`) and fix or quarantine
   the flaky heartbeat test (and the non-atomic heartbeat write behind it). Until then §7.1 of CLAUDE.md
   cannot be satisfied honestly.
4. **Add overwrite guards in the library**, not only the script: `bambu_3mf.write_bambu_project`,
   `with_project_settings`; and in `make_bambu_template.py:62`, `calibrate_print_mass.py`.
5. **Fix the unit of `J_fan_proxy_N`** (`physical/anemometer.py:179`) before any rig data is reduced with
   it — the new direction starts on measurements.
6. **Decide the one geometry.** `schema.py` (200 mm, 10 blades) and `blade.py` (220 mm, 12 blades) cannot
   both be "the code constant that wins"; with length and count now open, both need re-homing.
7. **Record the environment.** Add cadquery and gmsh to `pyproject.toml`, drop or repair
   `environment.yml`, commit a lock (`pip freeze` of the working environment), reinstall the editable
   package, record the SU2 version and commit hash with every result.
8. **Put the Finding-1 evidence under version control** (the `verify.cfg.log` and a history sample), and
   state where `print_ready/` is backed up.
9. **Remove dead code in one listed change** (it carries ≈920 tests that inflate the count): the eight
   scaffolds; `bo/architecture.py`; `topopt/pressure_map.py`, `solver.py`; `utils/drive_io.py`,
   `slicing.py`; the five in-package spike modules (to `spikes/` or deleted); the legacy generator chain
   and 2D objective chain once `cfd/phase5.py`'s imports are cut; the 10 dead scripts; the 11 dead
   notebooks. Every deleted test file is listed to the operator (§5.4 point 4).
10. **Break the `cfd ↔ bo` and `physical → cfd` edges** (move `correlation` to `utils`; move the vector
    decode out of `cfd`).
11. **Remove the credential-pushing cells** from `colab_spike_0_6c` / `colab_spike_0_6d`, and the
    hard-coded identity.
12. **Stand up CI and install the hooks**, with the suite run serially for timing-sensitive tests, branch
    coverage on, and a job that runs in a minimal environment and fails on unexpected skips.
13. **Retire or rewrite `docs/effective_spec.yaml`** (unenforced and wrong in 12 headline values) and fix
    `docs/adr/README.md` (ADR-0005 missing; ADR-0011 summary).

### 7.2 Known-answer tests each area most needs

| Area | Tests |
|---|---|
| CFD (the S13 spike's acceptance set) | (a) Parse SU2's own log of a rendered case: free-stream density 1.1–1.3 kg/m³, viscosity ≈ 1.8e-5 Pa·s. (b) Every time step's inner-iteration count exceeds `CONV_STARTITER` and the residual drops by a stated number of decades. (c) Flat plate normal to a steady stream: C_D ≈ 1.2 (3D square plate) / ≈ 2.0 (2D). (d) Plate accelerated in still fluid: added mass ≈ πρ(c/2)² per unit span, as a **gate**, in newtons. (e) Pitching flat plate: force phase and magnitude against Theodorsen at the fan's reduced frequency. (f) Symmetric blade, symmetric stroke: cycle-mean force zero within a stated tolerance. (g) Mesh and time-step refinement on two *different* meshes change the score by less than the differences being ranked. (h) Momentum balance: surface-force impulse equals momentum flux through a closed control surface. These need a `cfd`-marked job that actually has SU2 |
| Objective | Dimensional check that the score is in physical units; a design pair with a measured difference between printed fans reproduced in sign and rough size (CLAUDE.md §7.4.6) |
| BO | Recovery of the known optimum of a standard test function (e.g. Branin, Hartmann-6) within a budget; GP leave-one-out calibration; a linear objective flagged as such (the R² = 0.98 signal as an automatic check on any ledger) |
| Topopt | Cantilever tip deflection `PL³/3EI` on the live tet FEA with a convergence rate; uniaxial patch test for displacement; finite-difference check of compliance and inertial-load sensitivities; MBB beam compliance against the published value; mass of the optimized field equals the volume fraction × ρ × V |
| Geometry | Volume, mass, centre of mass and inertia of a flat constant-thickness trapezoid blade against the closed-form values to 1 %; the same for the as-printed STL after voxel rebuild; a deliberately colliding pair that fails the fold check without monkeypatching |
| Physical | Anemometer reduction in correct units on a uniform field; pendulum inertia of a uniform rod (`mL²/3`) from a synthetic period; effort model against the measured 214.6 g / 12 blades and the pendulum-timed inertia (spike S4); direction-weighted and gravity terms against a hand calculation |
| Utils / ledger | Round-trip and schema-version migration (present); add: a ledger row refuses a score without units, solver version and config hash |
| Scripts / notebooks | A smoke job that imports every notebook's import cell and runs every script's `--help` |

### 7.3 Existing tests that would have to change, and what each pins

Under CLAUDE.md §5.4 each needs a recorded decision. Grouped by the decision that would trigger it;
file:line detail for the CFD group is in Appendix A §7.

**A. Correcting the CFD reference state and convergence (one ADR):**

| Test | Pins |
|---|---|
| `test_cfd/test_unsteady_freestream_consistency.py:62-99` (4) | Mach ≤ 1e-6; `FREESTREAM_PRESS_EQ_ONE`; no free-stream velocity |
| `test_cfd/test_configs.py:44-53, 83-86, 112-146, 204-208, 514-522, 570-571, 601-604` | Rendered template strings: Mach 1e-9 / 0.0070, Re 43,000, L 0.27, dual-time settings, key presence |
| `test_cfd/test_phase3.py:76` | 2D template settings |
| `test_cfd/test_spike_0_6c.py:70-95`; `test_scripts/test_run_spike_0_6c.py:59, 63, 85`; `test_scripts/test_run_spike_0_6d_1.py:61` | `mach_unsteady_lock == 1e-9`; "solver ran" = rows in a CSV |
| `test_cfd/test_spike_0_6d.py:344-368, 432-445, 466-468`; `test_scripts/test_run_spike_0_6d.py:111`; `test_run_spike_0_6d_2.py:34` | Closed-form and magnitude checks are advisory; gate = frequency self-consistency |
| `test_cfd/test_parsers.py` (unsteady series tests) | Last row per time step is the value; no convergence field |
| `test_cfd/test_config_hash.py` | Hash contents, if solver keys are added to it |

**B. Changing the objective (the objective ADR, R1):**

| Test | Pins |
|---|---|
| `test_cfd/test_blade_aero_3d.py:45-63`; `test_cfd/test_phase5.py:52-68, 134-164` | Score = signed cycle mean of CFz, cycle 1 discarded, 200 steps per cycle |
| `test_bo/test_blade_objective_3d.py:49-109` | Default metric "mean"; whole fan = ×12; deflection proxy formula; NaN on infeasible |
| `test_cfd/test_j_fan.py:27-44, 144-149` | Thrust direction +z; plane at 300 mm, 600 mm square; 5 cycles; "peak" = rectified mean |
| `test_bo/test_backbone.py`, `test_results.py`, `test_blade_results.py`, `test_campaign_analysis.py`, `test_redo_validation.py` | `OBJECTIVE_SIGNS = (1, -1, -1)` and the three-column (wind, mass, deflection) layout; fixtures with 1e10–1e14 scores |
| `test_scripts/test_recommend_designs.py`, `test_rerank_v1_effort.py` | Ranking on the V1 score |

**C. Opening blade count and length (the architecture ADR, R1):**

| Test | Pins |
|---|---|
| `test_bo/test_blade_codec.py:69-71, 137-139` | 33 dimensions; `blade_count == 12` |
| `test_geometry/test_schema.py` (27 literal tests, incl. `:174`) | `BLADE_COUNT_DEFAULT == 10`, `(8, 10, 12)`, 200 mm, 133°, mass cap 0.300 (comment says 120 g), ω, amplitude |
| `test_geometry/test_blade.py`, `test_blade_cad.py`, `test_blade_direction_lock.py` | 220 mm, 13.3° pitch, trapezoid root = boss diameter, fold direction, 18 fold-clear cases |
| `test_geometry/test_fan_assembly.py:128` | Mass cap, 10-blade assembly |
| `test_geometry/test_no_rib_pivot_hole.py` | Greps the V1 plan for a pivot hole; meaningless for a new architecture |
| `test_topopt/test_loadcases.py`, `test_design_domain.py`, `test_blade_fea_mesh.py` | Loads and frozen skin derived from the 12-blade, ±40°, 2 Hz stroke |
| `test_scripts/test_build_print_blades.py`, `test_make_print_plate.py` | 12 blades per plate; detent and tail dimensions (ADR-0012) |

**D. Changing the structure objective to inertia and held weight (operator answer 3):**
`test_topopt/test_blade_topopt.py` (compliance objective, volume-fraction ladder `(0.25, 0.35, 0.45, 0.60)`,
sidecar format), `test_simp.py` (OC update for compliance), `test_material.py` (PETG constants; 0.28e9 in
the test vs 0.362e9 from the code's isotropic relation).

**E. Stroke asymmetry, direction weights and gravity in effort (operator answer 1):**
`test_physical/test_print_effort.py`, `test_imu_known_waveform.py` (sine-stroke targets from `imu.py:52-54`),
`test_scripts/test_rerank_v1_effort.py`, `test_calibrate_print_mass.py`, `test_geometry/test_schema.py`
(kinematics constants), `test_cfd/test_configs.py` (pure-sine `PITCHING_*` keys).

**F. Fixing the anemometer unit:** `test_physical/test_anemometer.py::test_uniform_flow_gives_rho_v_A`,
`test_physical/test_calibration.py:62`, `test_scripts/test_run_spike_0_3_baseline.py:97-103`.

**G. Fixing found defects (each still a recorded change):**
`test_scripts/test_diagnose_su2_pitching_regime.py:53-59` (phase labels);
`test_scripts/test_gen_benchmark_meshes.py:146-164` (default output path in the repo);
`test_bo/test_distributed_campaign.py:276-287` (heartbeat timing);
`test_geometry/test_no_rib_pivot_hole.py:98, 113` (regex so the two skipped tests run);
`test_geometry/test_envelope_cad.py:440-449` (pins an unimplemented feature).

**H. Deleting dead and V1-only code — test files that go with it (deletions, listed per §5.4 point 4):**
`test_bo/test_architecture.py`, `test_codec.py`, `test_objective.py`, `test_cfd_objective.py`,
`test_inertia.py`, `test_orchestration.py`, `test_structural.py`, `test_spike_0_7b.py`,
`test_spike_0_7c.py`; `test_cfd/test_spike_0_6c.py`, `test_spike_0_6d.py`, `test_phase3.py`,
`test_mesh_2d_slice.py`, `test_panel_slice.py`, and (unless revived as a benchmark)
`test_naca_benchmark.py`, `test_airfoil_mesh.py`, `test_airfoil_shapes.py`; the 16 legacy-generator files
in `test_geometry` (Appendix B column (vi)); `test_topopt/test_pressure_map.py`, `test_solver.py`,
`test_loads.py`, `test_plate_bending.py`; `test_utils/test_drive_io.py`, `test_slicing.py`,
`test_compute_probe.py`; `test_physical/test_click_rig.py`; 18 non-spike and 12 spike files in
`test_scripts` (Appendices D and E). The collected count would fall from 2,011 to roughly 1,100; that drop
should be stated in the proposal, with the count before and after.

**I. Audit catalogue (operator-authored, §7.3):** `docs/retired_phrases.yaml` entries 22–36, the Mach 1e-9
entry and `^AOA\s*=` have to go before a convergence check or a NACA/flat-plate benchmark can be named
naturally in `src/`.

---

# Appendices — slice tables

Appendices A–G are the slice reviews, reproduced as written. Where a slice's own summary numbers differ
slightly from §1.2 (rounding of estimates), §1.2 uses the slice's totals row.


---

## Appendix A — tests/test_cfd and tests/test_bo

### Part A slice — tests/test_cfd and tests/test_bo

Scope: 19 test files in `tests/test_cfd/` (315 test functions) and 18 in `tests/test_bo/` (256). Both `__init__.py` files are empty; neither directory has a `conftest.py`.

Method: every file in `test_cfd` was read in full, as were `test_blade_objective_3d`, `test_objective`, `test_cfd_objective`, `test_inertia`, `test_structural`, `test_redo_validation`, `test_architecture`, `test_blade_campaign`. The other ten `test_bo` files were classified from test names, assert lines and monkeypatch sites (counts for those are approximate, ±2 per file). Counts are per test function; a parametrized function counts once. Nothing here was run except the two snippets noted in section 5.

Classes: (i) known-answer, expected value from outside the code; (ii) property; (iii) pinned behaviour; (iv) own internals mocked or SU2 faked so no physics runs; (v) audit/doc gate. Class (vi), dead or V1-only code, is an overlay and is given per file in its own column, not added to the totals.

#### 1. Totals

| Area | Files | Tests | (i) | (ii) | (iii) | (iv) | (v) | (vi) overlay |
|---|---|---|---|---|---|---|---|---|
| test_cfd | 19 | 315 | 55 | 96 | 139 | 21 | 4 | about 85 (123 with the never-run NACA benchmark chain) |
| test_bo | 18 | 256 | 9 | 114 | 117 | 16 | 0 | about 110 |

What the (i) tests are known answers for: arithmetic of the post-processing (cycle means, Pearson/Kendall/Spearman on perfect data, loop area of a circle, NACA 0012 thickness, a unit conversion, TuRBO length updates). **None is a known answer for a flow quantity.** No test in either directory runs SU2; `SU2_CFD` is not on PATH on this machine and no test is marked `cfd`.

#### 2. Per-file table — tests/test_cfd

| File | Module under test | Tests | (i) | (ii) | (iii) | (iv) | (v) | (vi) | Dominant | Would NOT catch |
|---|---|---|---|---|---|---|---|---|---|---|
| test_airfoil_mesh.py | cfd/airfoil_mesh | 7 | 0 | 4 | 3 | 0 | 0 | 7 (only caller is the never-run NACA benchmark) | ii | Mesh quality, wall resolution, farfield adequacy; only "nodes > 0" and marker names |
| test_airfoil_shapes.py | cfd/airfoil_shapes | 15 | 4 | 9 | 2 | 0 | 0 | 15 (same chain) | ii | Nothing important; a sound file, but for unused code |
| test_blade_aero_3d.py | cfd/blade_aero_3d (the campaign's per-design evaluator) | 4 | 0 | 0 | 0 | 4 | 0 | 0 | iv | Everything physical: `prepare_blade_verification_case` and `run_su2` are both replaced; the "SU2 history" is a list the test wrote |
| test_blade_verify.py | cfd/blade_verify | 16 | 0 | 11 | 2 | 3 | 0 | 0 | ii | Wrong cfg content (checks only that `PITCHING_OMEGA=` and the marker name appear); SU2 faked in the 3 run tests |
| test_config_hash.py | cfd/config_hash | 7 | 0 | 4 | 3 | 0 | 0 | 7 (only importer is bo/orchestration, V1 Phase 4) | ii | The hash is compared with itself (`cross_tier_config_hash() == CROSS_TIER_CONFIG_HASH`), so any CROSS_TIER change passes |
| test_configs.py | cfd/configs + configs/su2/*.j2 | 65 | 6 | 5 | 50 | 4 | 0 | about 25 (steady, slice, thin-plate renderers) | iii | Whether the reference state is air; whether the inner solver iterates; any directive it does not grep for. 50 tests are "this string is in the rendered text" |
| test_correlation.py | cfd/correlation | 16 | 10 | 3 | 3 | 0 | 0 | 0 | i | Sound for the statistics. Says nothing about what is being correlated |
| test_j_fan.py | cfd/j_fan | 37 | 11 | 15 | 11 | 0 | 0 | about 20 (plane-flux and steady-proxy functions are not on the 3D evaluation path) | ii | That the campaign score is not the plane flux the module documents; the real path is `reduce_cycles` on a CFz series |
| test_mesh.py | cfd/mesh | 6 | 0 | 4 | 2 | 0 | 0 | 0 | ii | Mesh resolution or domain size errors; a 20 mm box, "nodes > 0", marker names |
| test_mesh_2d_slice.py | cfd/mesh_2d_slice | 15 | 0 | 8 | 7 | 0 | 0 | 15 (2D slice retired) | ii | n/a (retired path) |
| test_naca_benchmark.py | cfd/naca_benchmark | 16 | 6 | 5 | 5 | 0 | 0 | 16 (benchmark deferred, never compared with a reference) | i/ii/iii even | That the benchmark was never run against published data; tests only the config arithmetic and a synthetic 4-sample reduction |
| test_panel_slice.py | cfd/panel_slice | 18 | 1 | 12 | 5 | 0 | 0 | 18 (2D slice retired; importers are bo/objective, bo/structural) | ii | n/a (retired path) |
| test_parsers.py | cfd/parsers | 20 | 3 | 9 | 8 | 0 | 0 | about 9 (plane-flow parsers unwired) | ii | Real SU2 header variants; that "last inner iteration" is a converged one |
| test_phase3.py | cfd/phase3 (2D sweep; also owns `find_su2`/`run_su2`, which are live) | 14 | 2 | 2 | 6 | 4 | 0 | about 10 | iii | SU2 never runs; line 76 pins `MACH_NUMBER= 1e-9` in the slice cfg |
| test_phase5.py | cfd/phase5 | 20 | 5 | 2 | 7 | 6 | 0 | about 4 (old-codec `prepare_verification_case`) | iii | Coarse-vs-fine agreement being meaningless when both tiers stop at the same inner iteration; SU2 faked |
| test_spike_0_6c.py | cfd/spike_0_6c | 7 | 0 | 0 | 7 | 0 | 0 | 7 | iii | It checks a hand-written cfg string and a hand-written "log"; PASS is defined as Mach = 1e-9 plus one outer step |
| test_spike_0_6d.py | cfd/spike_0_6d | 25 | 7 | 3 | 15 | 0 | 0 | 25 | iii | See section 7, items 3 and 4: it pins that the magnitude checks do not gate |
| test_steady_proxy_sign.py | cfd/j_fan `compute_j_fan_steady` | 3 | 0 | 0 | 3 | 0 | 0 | 3 | iii | Anything: asserts 2.0 − 0.4 > 0 on invented numbers; its docstring says it stands in for a CFD gate that was never written |
| test_unsteady_freestream_consistency.py | rendered `fan3d_unsteady.cfg.j2` | 4 | 0 | 0 | 0 | 0 | 4 | 0 | v | Two of the four pass vacuously (section 7, item 1); the other two enforce the faulty setting |

#### 3. Per-file table — tests/test_bo

| File | Module under test | Tests | (i) | (ii) | (iii) | (iv) | (vi) | Dominant | Would NOT catch |
|---|---|---|---|---|---|---|---|---|---|
| test_architecture.py | bo/architecture + `configs/architecture_enumeration.yaml` | 9 | 0 | 6 | 3 | 0 | 9 (no importer in src, scripts or notebooks; enumerates 8/10/12 blades, superseded by ADR-0005) | ii | n/a (dead) |
| test_backbone.py | bo/backbone | 17 | 3 | 8 | 6 | 0 | 0 | ii | Whether the GP models anything useful; fit/propose tests are smoke tests on a synthetic quadratic |
| test_blade_campaign.py | bo/blade_campaign | 7 | 0 | 2 | 5 | 0 | 0 | iii | Optimizer quality; synthetic objective, asserts row counts and file existence |
| test_blade_codec.py | bo/blade_codec (33 knobs) | 23 | 0 | 12 | 11 | 0 | 0 | ii | Codec is well covered for round-trip and feasibility; pins N_DIMS = 33 and BLADE_COUNT = 12 |
| test_blade_objective_3d.py | bo/blade_objective_3d (campaign objective) | 12 | 1 | 3 | 2 | 6 | 0 | iv | The aero evaluation is replaced by a constant; the deflection "known answer" re-derives the code's own formula with the code's own constants |
| test_blade_results.py | bo/blade_results | 15 | 0 | 9 | 6 | 0 | 0 | ii | Bookkeeping only |
| test_campaign_analysis.py | bo/campaign_analysis | 17 | 0 | 6 | 11 | 0 | 0 (called from notebooks only) | iii | Bookkeeping only |
| test_cfd_objective.py | bo/cfd_objective | 3 | 0 | 1 | 0 | 2 | 3 (Phase 4, 2D slice) | iv | n/a (retired path) |
| test_codec.py | bo/codec (35 knobs, Layer1Params) | 16 | 0 | 9 | 7 | 0 | 16 (old codec; still imported by cfd/phase5) | ii | n/a (retired path) |
| test_distributed_campaign.py | bo/distributed_campaign | 46 | 0 | 30 | 13 | 3 | 0 | ii | Strongest file in the slice for what it covers (claims, heartbeats, no duplicate evaluations, maximization frame). The 3 (iv) are pass-through spies. Objective is synthetic |
| test_inertia.py | bo/inertia | 2 | 0 | 2 | 0 | 0 | 2 (Layer1Params; duplicate of physical/inertia) | ii | A wrong inertia by any factor: asserts 0 < I < 1 kg·m² and "12 blades > 8 blades" |
| test_objective.py | bo/objective (2D slice objective) | 7 | 0 | 0 | 2 | 5 | 7 | iv | n/a (retired path); SU2 faked |
| test_orchestration.py | bo/orchestration (Phase 4 loop) | 12 | 0 | 2 | 10 | 0 | 12 | iii | n/a (retired path) |
| test_redo_validation.py | bo/redo_validation | 9 | 4 | 3 | 2 | 0 | 0 (notebook caller only) | i/ii | Fixtures use j_fan values of 1e10–1e12 as normal (section 6) |
| test_results.py | bo/results | 15 | 0 | 6 | 9 | 0 | about 12 (old-codec results; partly reused by blade_results) | iii | Bookkeeping only |
| test_spike_0_7b.py | bo/spike_0_7b | 21 | 0 | 6 | 15 | 0 | 21 | iii | Gate logic on synthetic inputs |
| test_spike_0_7c.py | bo/spike_0_7c | 19 | 1 | 4 | 14 | 0 | 19 | iii | Gate logic on synthetic inputs |
| test_structural.py | bo/structural | 6 | 0 | 5 | 1 | 0 | 6 (Layer1Params; only importer is bo/cfd_objective) | ii | A wrong deflection by any factor: monotonicity and linearity only |

#### 4. Skips, xfails, pragmas

No `xfail`, no `importorskip`, no unconditional `skip` in either directory. Every `# pragma: no cover` in the slice (14 lines) is on a module-level `find_spec` guard, tagged "env-dependent". All dependencies are installed on this machine (`gmsh`, `cadquery`, `botorch`, `numpyro` all found), so **no test in this slice skips here**.

| Location | Kind | Stated reason | Holds here? |
|---|---|---|---|
| tests/test_cfd/test_airfoil_mesh.py:10-11 | module skip | gmsh not installed | Reason valid; not triggered |
| tests/test_cfd/test_mesh.py:10-11 | module skip | gmsh not installed | same |
| tests/test_cfd/test_mesh_2d_slice.py:14-15 | module skip | gmsh not installed | same |
| tests/test_cfd/test_phase3.py:16-17 | module skip | gmsh not installed | same; over-broad, since 9 of its 14 tests need no gmsh |
| tests/test_cfd/test_blade_verify.py:15-18 | module skip ×2 | gmsh / cadquery not installed | same; 11 pure tests would be lost with them |
| tests/test_cfd/test_phase5.py:15-18 | module skip ×2 | gmsh / cadquery not installed | same; the 10 pure `verify_ranking` tests would be lost |
| tests/test_bo/test_backbone.py:10-11 | module skip | botorch not installed | not triggered |
| tests/test_bo/test_backbone.py:170-173 | skipif | SAASBO needs numpyro | not triggered |
| tests/test_bo/test_blade_campaign.py:15-16 | module skip | botorch not installed | not triggered (no pragma on these two lines) |
| tests/test_bo/test_distributed_campaign.py:14-15 | module skip | botorch required | not triggered (no pragma) |
| tests/test_bo/test_orchestration.py:11-12 | module skip | botorch not installed | not triggered |
| tests/test_bo/test_cfd_objective.py:16-19 | module skip ×2 | gmsh / cadquery | not triggered |
| tests/test_bo/test_objective.py:15-16 | module skip | gmsh | not triggered |
| tests/test_bo/test_inertia.py:9-10 | module skip | cadquery | not triggered |

The risk is the reverse case: in an environment built from `pyproject.toml` alone (no conda), gmsh and cadquery are absent and about 100 tests in this slice, including every test of the campaign evaluator's mesh/cfg step, skip silently.

The registered markers `slow`, `cfd`, `topopt`, `audit` are not used anywhere in these two directories.

#### 5. Dependence on files outside tests/

| Test | Reads | Effect of moving it |
|---|---|---|
| tests/test_cfd/test_configs.py (all render tests; existence checks at lines 269, 489, 493, 591, 595, 637) | `configs/su2/*.cfg.j2` through `CFD_TEMPLATES_DIR` | Fails. Expected, since the template is the thing under test |
| tests/test_cfd/test_unsteady_freestream_consistency.py:26-34 | Resolves `docs/report-final.md` into `SPEC_PATH`, which is then never used | None. Dead code in the test; the docstring cites §9.4.1 of that document |
| tests/test_cfd/test_blade_verify.py, test_phase3.py, test_phase5.py; tests/test_bo/test_objective.py, test_cfd_objective.py | `configs/su2` templates indirectly via the prepare functions | Fails |
| tests/test_bo/test_architecture.py:13-43 | `configs/architecture_enumeration.yaml` (default path in src/fanopt/bo/architecture.py:31) | Fails |
| tests/test_cfd/test_airfoil_mesh.py:49, tests/test_bo/test_cfd_objective.py:47 | Literal `/tmp/...` paths | Never written (error path; pickle only) |

No test in the slice touches the network, Drive, `data/`, or an absolute user path. Several docstrings cite `docs/plan_R11.md`, `docs/report-final.md` and `docs/spike_0_*_protocol.md` as their specification, but do not read them.

Verified by running: rendering `render_unsteady_cfg(mesh_filename="p.su2")` and grepping directives gives `MACH_NUMBER = 1e-9`, `REYNOLDS_NUMBER = 43000.0`, `REYNOLDS_LENGTH = 0.27`, `REF_DIMENSIONALIZATION = FREESTREAM_PRESS_EQ_ONE`, `INNER_ITER = 100`, `CONV_RESIDUAL_MINVAL = -8`, `CONV_STARTITER = 10`; and no `FREESTREAM_VELOCITY`, `FREESTREAM_DIRECTION`, `FREESTREAM_OPTION`, `FREESTREAM_DENSITY`, `REF_AREA`, `REF_LENGTH` or viscosity directive. My own rough estimate of the density SU2 would derive from that Reynolds number at Mach 1e-9 (Sutherland viscosity at 300 K) is 8.5e6 kg/m³, the same order as the 7.868e6 in the saved log.

#### 6. Tests asserting physical values, and where the number came from

| Test (file:line) | Asserts | Source of the expected number | Verdict |
|---|---|---|---|
| test_j_fan.py:31-32 `test_density_lock` | `RHO_AIR_KG_PER_M3 == 1.225` | The constant itself | The constant feeds only `plane_momentum_flux`, which the 3D evaluation never calls (importers of the plane-flux functions: cfd/parsers, cfd/mesh_2d_slice, physical/anemometer, scripts/run_spike_0_3_baseline). It says nothing about the density SU2 used |
| test_j_fan.py:49-54, 70-89; test_parsers.py:96-99, 135-141 | plane flux = 1.225 × Σ u_n·u_t·dA | Hand calculation | Correct arithmetic for an unwired function |
| test_configs.py:51-53, 112-116, 601-604; test_phase3.py:76; test_spike_0_6d.py:468; test_spike_0_6c.py:70-80 | Mach = 1e-9 | The V1 lock (HIGH-12/C12) | Pins the setting that produced the wrong density |
| test_configs.py:56-59 | `MACH_STEADY == 0.0070` | Docstring hand derivation 2.38/340 | Pinned constant; steady tiers unused in 3D |
| test_configs.py:83-86, 204-208, 460-463 | Reynolds 43000 | Docstring derivation 2.37 × 0.27 / 1.5e-5 | Pinned; the derivation is sound for air, but at Mach 1e-9 SU2 turns this Reynolds number into the 7.9e6 density |
| test_configs.py:172-181, 531-540 | PITCHING_AMPL emitted as 40.0 and 10.0 degrees | SU2 convention plus hand conversion | Genuine known-answer (unit conversion); this is the regression test for the 57× bug |
| test_configs.py:184-201, 223-230 | dt = 2.5 ms, max time 2.5 s, 1000 steps, 1600 for 8 cycles | T = 0.5 s, T/200 by hand | Genuine arithmetic |
| test_configs.py:326-339 | Benchmark cfg Mach 0.05, T 300, p 101325 | Renderer defaults | Pinned strings |
| test_configs.py:570-571 | `REYNOLDS_NUMBER= 40000`, `INNER_ITER= 100` | Renderer defaults | Pinned. The only iteration-count assertion in the slice, and it is the maximum, not what the solver actually did |
| test_unsteady_freestream_consistency.py:36, 83-99 | Mach ≤ 1e-6; V_tip 2.37 m/s | V1 lock | Enforces the fault |
| test_naca_benchmark.py:40-49 | V = M·√(γRT); ω = 2Vk/c | Re-stated formula with the module's own `GAMMA_AIR`, `R_SPECIFIC_AIR_J_KGK` | Mirrors the code |
| test_spike_0_6d.py:162-190 | m·ω²·r envelope 0.789 N; ratio > 5 decades fails | Hand calculation | Genuine arithmetic, but the check is advisory (item 4 below) |
| test_spike_0_6d.py:213-229 | Added-mass moment π ρ b⁴ (1/8 + a²) ω² θ | The test recomputes the same formula with ρ = 1.225 | Mirrors the code; a wrong formula would be wrong in both places. Compare against a tabulated value instead |
| test_spike_0_6d.py:272-293 | Recovered I_a = planted 0.037 | Planted in a synthetic sinusoid | Genuine known-answer for the Fourier projector, not for SU2 |
| test_blade_objective_3d.py:99-109 | Panel deflection = α p w⁴/(E t³) area-weighted | Recomputed with `obj3d._CLAMPED_PLATE_ALPHA` (0.0138), `obj3d.AERO_PRESSURE_PA` (10 Pa) | Mirrors the code. Neither 0.0138 nor 10 Pa is checked against anything |
| test_blade_verify.py:227-238; test_blade_objective_3d.py:40-82 | whole fan = per-blade × 12 | Hand arithmetic on a faked CFz | Pins "×12 of one isolated blade" (Finding 2 of the review) |
| test_inertia.py:28-31 | 0 < I_wrist < 1 kg·m² | Comment "O(1e-3)" | Bound is 1000× looser than the comment |
| test_redo_validation.py:35-64; test_backbone.py:49; test_correlation.py:23-27 | Work with j_fan of 1e10–1e14 | Taken from campaign output | The suite treats force coefficients of 1e12 as ordinary data. `test_r2_is_scale_invariant` says "steady ~ O(10), unsteady ~ O(1e14)" in its comment. Nobody asserted a physical magnitude, so the 7.9e6 density never surfaced as a failed bound |

#### 7. The three specific questions

**Is there any test that the SU2 reference state gives air density (about 1.2 kg/m³)?** No. `grep -rnE "FREESTREAM_DENSITY|density|RHO" tests/test_cfd tests/test_bo` returns only `test_density_lock` (a Python constant on an unwired path), the ρ argument of the plane-flux helper, and the ρ = 1.225 literal inside the added-mass formula mirror. No test parses an SU2 log, and no SU2 log is a fixture.

**Is there any test that the inner solver iterates beyond `CONV_STARTITER`?** No. `CONV_STARTITER` and `CONV_RESIDUAL_MINVAL` appear in no test (same grep). Every history file in the slice is written by the test itself with one row per time step, or with two rows where the test wants to show "last row wins". `parse_su2_unsteady_force_series` keeps the last inner row per step and discards the inner iteration number, so the information needed for such a check is thrown away at the parser.

**Is there any test that a flat plate or known body gives a textbook force?** No. The nearest are: `test_spike_0_6d.py:213` (formula mirrored, no solver), the NACA 0012 benchmark (config arithmetic and a synthetic reduction; the benchmark run was deferred and never compared with a reference), and `test_steady_proxy_sign.py`, whose docstring says the real version "generates a 45° productive louver, runs both steady CFD evals" and that this file is a stand-in using invented forces.

##### Tests that pin the wrong-physics settings (would have to change when the physics is fixed)

| Test (file:line) | What it pins |
|---|---|
| tests/test_cfd/test_configs.py:44-48 `test_tier_specific_mach_values` | `TIER_SPECIFIC[1]["mach_number"] == MACH_UNSTEADY` |
| tests/test_cfd/test_configs.py:51-53 `test_mach_unsteady_is_1e_minus_9` | `MACH_UNSTEADY == 1e-9` |
| tests/test_cfd/test_configs.py:112-116 `test_unsteady_renders_mach_1e_minus_9` | Rendered `MACH_NUMBER` equals 1e-9 exactly |
| tests/test_cfd/test_configs.py:119-134 `test_unsteady_renders_ref_dimensionalization_fallback` | `REF_DIMENSIONALIZATION= FREESTREAM_PRESS_EQ_ONE` present and no `FREESTREAM_OPTION` directive at all, which forbids setting the reference state explicitly |
| tests/test_cfd/test_configs.py:83-86, 204-208 | `REYNOLDS_NUMBER_GLOBAL == 43000.0` and that the unsteady cfg emits it (the number SU2 converts to density) |
| tests/test_cfd/test_configs.py:38-41; tests/test_cfd/test_config_hash.py:18-21 | Mach must not be in `CROSS_TIER` |
| tests/test_cfd/test_configs.py:137-146 | `LOW_MACH_PREC= YES`, dual time stepping, `RIGID_MOTION` in the unsteady cfg |
| tests/test_cfd/test_configs.py:97-100, 103-109 | `OUTPUT_FILES` default and the restart-only option; a rebuilt solver that must write a velocity field where the user is changes these |
| tests/test_cfd/test_configs.py:514-522 `test_thin_plate_2d_cfg_mirrors_production_tier1_numerics` | The 2D thin-plate cfg carries the same Mach 1e-9 / PRESS_EQ_ONE settings |
| tests/test_cfd/test_configs.py:570-571 | Thin-plate defaults `REYNOLDS_NUMBER= 40000`, `INNER_ITER= 100` |
| tests/test_cfd/test_configs.py:601-604 | Slice unsteady cfg Mach 1e-9 |
| tests/test_cfd/test_unsteady_freestream_consistency.py:62-80 | PRESS_EQ_ONE (or the unusable FREESTREAM_VELOCITY) must be present |
| tests/test_cfd/test_unsteady_freestream_consistency.py:83-99 | `MACH_NUMBER <= 1e-6` |
| tests/test_cfd/test_phase3.py:71-76 | `"MACH_NUMBER= 1e-9"` in the phase-3 unsteady cfg |
| tests/test_cfd/test_spike_0_6c.py:70-95 | Sanity check passes at Mach 1e-9 and fails at any steady-tier Mach |
| tests/test_cfd/test_spike_0_6d.py:466-468 | `MACH_UNSTEADY_LOCK == 1e-9` |
| tests/test_cfd/test_spike_0_6d.py:344-368, 432-445 | Closed-form and dimensional checks are advisory; only frequency consistency gates |
| tests/test_cfd/test_blade_aero_3d.py:45-63; tests/test_cfd/test_phase5.py:52-68 | Score = cycle mean of the signed CFz column, first cycle discarded |
| tests/test_cfd/test_phase5.py:140-164 | A negative fine J_fan is a valid result "in the MACH=1e-9 regime" |
| tests/test_cfd/test_phase5.py:134-137 | Fine tier = (`FINE_CYCLES`, `FINE_INNER`) = (5, 60), more cycles than coarse; pins the tier definition ADR-0004's comparison rested on |
| tests/test_cfd/test_j_fan.py:27-43 | `THRUST_DIR == (0,0,1)`, plane at 0.300 m, 0.600 m square, 5 cycles, discard 1, 200 steps |
| tests/test_cfd/test_j_fan.py:144-149 | `j_fan_peak` = mean of the positive-clipped samples |
| tests/test_bo/test_blade_objective_3d.py:49-52 `test_default_metric_is_cycle_mean_per_n1` | Default objective metric is the signed cycle mean |
| tests/test_bo/test_blade_objective_3d.py:55-82; tests/test_cfd/test_blade_verify.py:227-238 | Whole-fan score = one isolated blade × 12 |
| tests/test_bo/test_blade_objective_3d.py:99-109 | Deflection proxy formula with 10 Pa and α = 0.0138 |
| tests/test_bo/test_blade_codec.py:69-71, 137-139 | `N_DIMS == 33`, `BLADE_COUNT == 12` (the operator has said count and length are open) |
| tests/test_bo/test_distributed_campaign.py:344-362 | Objective tuple order (j_fan, mass, deflection) with mass minimized; changes if effort replaces mass |

Sign and kinematics pins that are not wrong in themselves but are V1 decisions (pure sine, C11 sign): test_configs.py:67-74, 149-169, 211-220, 543-554, 574-587.

#### 8. Tests in this slice that give the most false confidence

1. **`tests/test_cfd/test_unsteady_freestream_consistency.py` (all four).** Presented as the guard that the Tier-1 run is "moving body in still air". Assertions 3 and 4 return early because the rendered cfg has no `FREESTREAM_VELOCITY` or `FREESTREAM_DIRECTION` directive (verified by rendering), so they can never fail. Assertions 1 and 2 require Mach ≤ 1e-6 and PRESS_EQ_ONE, which are the settings that let SU2 derive a density of 7.9e6. The gate could only be satisfied by the faulty configuration.

2. **`tests/test_cfd/test_j_fan.py::test_density_lock` (line 31) with the plane-flux tests (49-99).** The file is titled "canonical J_fan post-processor" and asserts ρ = 1.225 and correct momentum-flux arithmetic. The campaign never called these functions; its score is `reduce_cycles` applied to a CFz coefficient (src/fanopt/cfd/blade_aero_3d.py:59-66). A reader sees an air-density test passing and a tested plane flux, neither of which touched a ranked number.

3. **`tests/test_cfd/test_spike_0_6d.py::test_added_mass_closed_form_comparison_is_advisory_only` (344) and `::test_aggregator_gates_on_sub_2_only_sub_1_and_sub_3_advisory` (432).** These pin, as required behaviour, that a force off from the closed form by any factor and a failed symmetry/magnitude check do not block. The architecture review reports the dominant force as about 100× the physical added mass and of the wrong sign; the one family of checks that compared magnitude with physics had been made non-gating, and tests lock that in.

4. **`tests/test_cfd/test_spike_0_6d.py::test_dimensional_envelope_fails_when_off_by_4_orders` (178).** Its docstring records that a real run gave CL ≈ 10⁶. The test shows the detector works on a synthetic trace, which reads as "magnitude is guarded"; the detector is advisory, and the 10⁶ observation was encoded as a fixture instead of being treated as a failure of the solver setup.

5. **`tests/test_cfd/test_blade_aero_3d.py` (all four) and `tests/test_bo/test_blade_objective_3d.py` (55-82, 112-138).** These are the only tests of the function that scored 838 designs. Geometry, meshing and SU2 are all replaced; the "history" is `[5]*200 + [7]*200 + [9]*200`. They prove the mean of 7 and 9 is 8 and that 3 × 12 = 36. Both modules report high line coverage from them.

6. **`tests/test_cfd/test_configs.py` as a body (50 of 65 tests are string-presence checks).** It is the largest file in the slice and reads as thorough validation of the solver setup. It checks that the text the template contains is the text the template contains. It never asserts a property of the resulting flow state, and it cannot, because no reference-state value is computed anywhere in Python.

Also worth naming: `tests/test_cfd/test_steady_proxy_sign.py` (a "sign-discriminator gate" that subtracts two invented numbers) and `tests/test_cfd/test_config_hash.py::test_hash_is_stable_24_hex` (compares a hash with the constant computed from the same call).

#### 9. Out-of-scope observations (one line each)

- `src/fanopt/cfd/phase5.py` imports `fanopt.bo.codec` and `fanopt.bo.inertia`; `cfd/blade_verify.py` imports `fanopt.bo.blade_codec`. That is cfd depending on bo, against the direction in CLAUDE.md 4.5.
- `src/fanopt/cfd/blade_aero_3d.py:35` documents `j_fan_mean` as "the spec's directed momentum flux"; it is a cycle-mean force coefficient.
- `bo/architecture.py`, `bo/campaign_analysis.py` and `bo/redo_validation.py` have no importer in `src/` or `scripts/` (the last two are called from notebooks only).
- Two inertia implementations (`bo/inertia.py`, `physical/inertia.py`) and two codecs (`bo/codec.py`, `bo/blade_codec.py`) each have their own tests.

---

## Appendix B — tests/test_geometry

### Part A slice — `tests/test_geometry/` (33 test files, 667 test functions, 674 collected items)

No `conftest.py` in the directory; `tests/conftest.py` is an empty stub (docstring only).

How each statement was checked:
- **Run**: `--collect-only` on `tests/test_geometry` (674 items); a run of `test_no_rib_pivot_hole.py`, `test_click_feature_preservation.py`, `test_panel_mask.py`, `test_schema.py`, `test_blade.py` (105 passed, 2 skipped); `importlib.util.find_spec` for the optional deps; one known-answer probe of `compute_i_wrist_kgm2` on a box.
- **Read in full**: `test_schema.py`, `test_blade.py`, `test_blade_cad.py`, `test_blade_direction_lock.py`, `test_no_rib_pivot_hole.py`, `test_click_feature_preservation.py`, `test_panel_mask.py`.
- **Read as a condensed view** (every `def test_`, assert, `pytest.raises`, comment line; bodies opened where needed): the other 26 files. Per-class counts for these are estimates, good to about ±2 per file.

#### 1. Two generations of geometry code, and which one the tests exercise

Verified by grepping importers in `src/`, `scripts/`, `notebooks/`.

| Generation | Modules | Who imports them | Test functions |
|---|---|---|---|
| **Legacy "layered" generator** (10-blade default, 200 mm, panel-pivot V-unit, click footprint, louvers/textures/primitives) | `envelope`, `fields`, `primitives`, `manufacturability`, `generator` (parameter dataclasses + a "scaffold" that builds no geometry) and their CadQuery twins `envelope_cad`, `fields_cad`, `primitives_cad`, `manufacturability_cad`, `generator_cad`; `assembly_cad`, `fan_assembly`; `spike_0_7a` | Parameter side: `bo/codec.py`, `bo/objective.py`, `bo/orchestration.py`, `bo/structural.py`, `bo/inertia.py`, `cfd/panel_slice.py`, `cfd/phase5.py` (the Phase-4 2D path). CAD side: only each other, `cfd/phase5.py` (`make_vunit_blade`), `bo/inertia.py` (`compute_i_wrist_kgm2`, `deploy_fan`), `scripts/smoke_test.py`, `scripts/fan_addin.py`, `scripts/print_strategy.py`, `scripts/run_spike_0_7a.py`, `notebooks/render_failed_blades.ipynb`. `fields_cad`, `primitives_cad`, `manufacturability_cad`, `envelope_cad` have no importer outside the legacy chain. | 16 files, **303** (45 %) |
| **Live trapezoid blade** (12 blades, 220 mm, surface of revolution) | `blade`, `blade_cad`, `blade_viz`, `fan_pose`, `fan_seal` | `bo/blade_codec`, `bo/blade_campaign`, `bo/blade_objective_3d`, `cfd/blade_verify`, `cfd/blade_aero_3d`, `geometry/rib_detent`, `geometry/meridian_flatten`; notebooks | 6 files, **126** (19 %) |
| **Live print path** (TO mesh → on-edge print blade → 3MF) | `print_blade`, `to_stl`, `bambu_3mf`, `print_plate`, `blade_detent`, `rib_detent`, `blade_tail`, `meridian_flatten`, `thickness_squeeze` | `scripts/build_print_blades.py`, `make_print_plate.py`, `make_bambu_template.py`, `calibrate_print_mass.py` | 9 files, **195** (29 %) |
| Shared constants / doc gate | `schema` (`test_schema.py`), `test_no_rib_pivot_hole.py` | everything | 2 files, **43** (6 %) |

The `*_cad` naming is not "pure vs CAD of the same thing" in a uniform way:
- `generator`/`fields`/`primitives`/`manufacturability`/`envelope` = validation dataclasses + description-only scaffold; their `_cad` twins build the solid. Both halves are legacy. `generator.generate_blade` returns layer *descriptions*, never a shape, and its manufacturability filter marks every geometric check `PENDING_CADQUERY` (score 1.0).
- `blade`/`blade_cad` = live pair (analytic params and proxies / CadQuery solid + fold gate).
- `schema.py:110-118` itself documents `L_BLADE_M = 0.200` as legacy and names the legacy subsystem; `BLADE_COUNT_DEFAULT = 10` and `BLADE_COUNTS = (8, 10, 12)` (`schema.py:234-236`) are still live validation inputs to `BladeParams` (`blade.py:221`) although `blade.BLADE_COUNT = 12` is the ADR-0005 lock.

#### 2. One row per test file

Columns: n = test functions; (i) known-answer; (ii) property; (iii) pinned behaviour; (iv) mocks own internals; (v) doc/audit gate. "Leg." = the whole file tests legacy/V1-only code (class vi; overlaps the other columns). Counts for files not read in full are estimates.

| File | Module under test | n | i | ii | iii | iv | v | Leg. | Dominant | Would NOT catch |
|---|---|---|---|---|---|---|---|---|---|---|
| `test_assembly_cad.py` | `assembly_cad` (V-unit: panel + 2 ribs + boss + chamfer + detent) | 23 | 2 | 17 | 4 | 0 | 0 | yes | ii | Anything about the live blade; "rib not pierced by pivot" (`:236`) checks only the sign of the rib's bbox y. |
| `test_bambu_3mf.py` | `bambu_3mf` | 25 | 2 | 6 | 17 | 0 | 0 | no | iii | Whether Bambu Studio opens or slices the file; all templates are synthetic zips built in the test. |
| `test_blade.py` | `blade` | 55 | 8 | 27 | 20 | 0 | 0 | no | ii | A wrong `estimate_mass_kg` (only `> 0`, monotone, and `margin == cap − estimate`); wrong density; ~20 assertions restate the formula being tested. |
| `test_blade_cad.py` | `blade_cad` | 42 | 3 | 27 | 11 | 1 | 0 | no | ii | A fold gate that always says "clear" (16 of 17 fold tests assert `True`); a volume wrong by 10× (`1e-6 < vol < 1e-4`, `:142`); gaps or sealing between deployed blades. |
| `test_blade_detent.py` | `blade_detent` | 21 | 12 | 5 | 4 | 0 | 0 | no | i | Detent behaviour on a real curved blade (fixture is a flat 3 mm plate); whether it clicks. |
| `test_blade_direction_lock.py` | `blade_cad.fold_collision_clear` | 2 | 0 | 2 | 0 | 0 | 0 | no | ii | Same as above: two more "folds clear is True". Docstring calls it the "swept-volume CAD gate"; the function is now the analytic gate. |
| `test_blade_tail.py` | `blade_tail` | 11 | 6 | 4 | 1 | 0 | 0 | no | i | Tail fused to a real blade (covered partly in `test_print_blade`). |
| `test_blade_viz.py` | `blade_viz` | 4 | 0 | 3 | 1 | 0 | 0 | no | ii | Whether the plotted surface equals the CAD surface. Only caller is a notebook. |
| `test_click_feature_preservation.py` | `spike_0_7a.evaluate_param_set` with **shim** checkers from `scripts/run_spike_0_7a.py` | 4 | 0 | 3 | 1 | 0 | 0 | yes | ii | Anything real: generator, manufacturability and click checks are bounding-box shims living in a script; `BBOX_SHIM = True` since Phase 0. |
| `test_envelope.py` | `envelope.Layer1Params`, `camber_height_at` | 23 | 5 | 17 | 1 | 0 | 0 | yes | ii | Geometry; it is input validation. |
| `test_envelope_cad.py` | `envelope_cad` | 39 | 20 | 12 | 7 | 0 | 0 | yes | i | `edge_profile` is accepted and ignored, and `:443` pins that; legacy 200 mm sector blade only. |
| `test_fan_assembly.py` | `fan_assembly` (deploy, mass, CoM, wrist inertia) | 15 | 1 | 6 | 8 | 0 | 0 | yes | iii | A wrong inertia: tests are `> 0`, scales with density, and `1e-5 < I < 1e-2`. Mass test is `V·ρ == V·ρ`. |
| `test_fan_pose.py` | `fan_pose` | 13 | 5 | 7 | 1 | 0 | 0 | no | ii | Agreement with the printed fan's open angle (ADR-0010 work measured it differs). |
| `test_fan_seal.py` | `fan_seal` | 10 | 0 | 8 | 2 | 0 | 0 | no | ii | Whether the computed deployed gap matches the printed gap; no number is compared with anything measured. |
| `test_fields.py` | `fields` (Layer 2 params) | 19 | 0 | 17 | 2 | 0 | 0 | yes | ii | Geometry; validation only. |
| `test_fields_cad.py` | `fields_cad` | 21 | 0 | 18 | 3 | 0 | 0 | yes | ii | Cut position or size: every check is "volume went down/up". `:108` says the clustered and uniform layouts must differ, then asserts only that volume and bbox are equal. |
| `test_generator.py` | `generator` (scaffold) | 22 | 0 | 5 | 15 | 2 | 0 | yes | iii | Any geometry at all; the scaffold produces descriptions. `:307`, `:327` monkeypatch `gen._apply_layer3_primitive` and `gen.run_manufacturability_filter`. |
| `test_generator_cad.py` | `generator_cad` | 9 | 0 | 5 | 3 | 1 | 0 | yes | ii | `:176` replaces `generator_cad.apply_primitive` by hand; inline imports at `:179`, `:191`. |
| `test_manufacturability.py` | `manufacturability` (Layer 4 params + scaffold filter + score arithmetic) | 30 | 8 | 13 | 9 | 0 | 0 | yes | ii | Any unprintable design: the scaffold filter fails nothing (`:148` "canonical passes, score 1.0" holds because every geometric check is pending). |
| `test_manufacturability_cad.py` | `manufacturability_cad` | 19 | 0 | 5 | 14 | 0 | 0 | yes | iii | `:127` and `:198` assert `status in (PASSED, FAILED)`: they cannot fail. Only one check (#3) has a negative control. |
| `test_meridian_flatten.py` | `meridian_flatten` | 9 | 3 | 6 | 0 | 0 | 0 | no | ii | Effect on a real TO mesh. |
| `test_no_rib_pivot_hole.py` | text of `docs/report-final.md` and `schema.py` | 5 | 0 | 0 | 0 | 0 | 5 | yes | v | Whether any code drills a hole; it greps the V1 plan. Two of five always skip (section 3). |
| `test_panel_mask.py` | `spike_0_7a.evaluate_param_set` with script shims | 4 | 0 | 3 | 1 | 0 | 0 | yes | ii | Same as `test_click_feature_preservation.py`. |
| `test_primitives.py` | `primitives` (Layer 3 params) | 18 | 0 | 16 | 2 | 0 | 0 | yes | ii | Geometry; validation only. |
| `test_primitives_cad.py` | `primitives_cad` | 16 | 5 | 10 | 0 | 1 | 0 | yes | ii | `:272` swaps `primitives_cad._SHAPE_BUILDERS["wedge"]` by hand; inline import at `:285`. |
| `test_print_blade.py` | `print_blade` | 66 | 30 | 28 | 8 | 0 | 0 | no | i | Behaviour on a real blade mesh (all fixtures are boxes and slabs); printed mass against the slicer or the scale. |
| `test_print_plate.py` | `print_plate` | 15 | 4 | 5 | 6 | 0 | 0 | no | iii | Slicer acceptance; real plate fit. Does test refuse-to-overwrite (`:124`). |
| `test_rib_detent.py` | `rib_detent` | 20 | 5 | 13 | 2 | 0 | 0 | no | ii | Whether the seats hold on the print. |
| `test_schema.py` | `schema` | 38 | 6 | 5 | 27 | 0 | 0 | mixed | iii | A wrong constant: 27 tests are `CONST == literal copied from the file`. No air property is in `schema.py` at all. |
| `test_spike_0_7a.py` | `spike_0_7a` | 21 | 0 | 9 | 12 | 0 | 0 | yes | iii | Anything outside the spike's own bookkeeping; checkers are injected fakes (dependency injection, not monkeypatching). |
| `test_thickness_grid_field.py` | `envelope.ThicknessGridField` | 20 | 7 | 10 | 3 | 0 | 0 | yes | ii | Used only by the legacy 2D path (`bo/orchestration`, `bo/structural`, `cfd/panel_slice`). |
| `test_thickness_squeeze.py` | `thickness_squeeze` | 18 | 9 | 9 | 0 | 0 | 0 | no | i/ii | Real-mesh behaviour; fixtures are slabs. |
| `test_to_stl.py` | `to_stl` | 10 | 4 | 5 | 1 | 0 | 0 | no | ii | Volume accuracy better than 15 % (`:73`); block extent accepted between 9 and 14 mm for a 10 mm block (`:40`). |
| **Total** | | **667** | **145** | **326** | **186** | **5** | **5** | 303 in 16 legacy files (+5 doc gate) | | |

Shares: known-answer 22 %, property 49 %, pinned 28 %, mocks-own-internals 0.7 %, doc gate 0.7 %. Of the 145 known-answer tests, 48 sit in legacy files (mostly `test_envelope_cad.py` spline/Fourier arithmetic), 6 in `test_schema.py`, 75 in the print path (on synthetic boxes and plates) and 16 in the live blade files. The live aero blade itself (`blade`, `blade_cad`) has 11, all interpolation or clearance identities; none checks a volume, mass or inertia against a hand value.

#### 3. Skips, xfails, `pragma: no cover`

No `xfail`, `skipif` or `importorskip` anywhere in the slice.

| Location | Kind | Stated reason | Holds here? |
|---|---|---|---|
| `test_blade_cad.py:13`, `test_envelope_cad.py:15`, `test_blade_direction_lock.py:24`, `test_generator_cad.py:9`, `test_assembly_cad.py:13`, `test_fan_assembly.py:10`, `test_fields_cad.py:13`, `test_primitives_cad.py:14`, `test_manufacturability_cad.py:12` | module-level skip | "cadquery not installed" | Not triggered: cadquery and OCP are installed. In an environment without CadQuery (it is conda-only and absent from `pyproject.toml`), 186 test functions across 9 files would skip without failing. |
| `test_print_blade.py:11-13` | module-level skip, loop over deps, `# pragma: no cover - env-dependent` | "`<dep>` not installed" (skimage, manifold3d) | Not triggered. The pragma is harmless (test files are outside `--cov=fanopt`). |
| `test_to_stl.py:12-13` | module-level skip, `# pragma: no cover - env-dependent` | "scikit-image not installed" | Not triggered. |
| `test_no_rib_pivot_hole.py:37` | runtime skip | spec file not found | Not triggered; `docs/report-final.md` exists. Moving the file turns three tests into skips, not failures. |
| `test_no_rib_pivot_hole.py:78` | runtime skip | "schema.py not yet written; gate vacuously passes (Phase 0 sets it up)" | Stale: `schema.py` has existed since Phase 0. Not triggered. |
| `test_no_rib_pivot_hole.py:98` | runtime skip | "generate_rib function block not found in spec" | **Triggered on every run (verified).** The reason is false: `def generate_rib(` is at `docs/report-final.md:2496`. The body regex needs `\([^)]*\)` and the signature's comments contain `)` (line 2497: `(C7 + Architectural A bands)`), so it never matches. |
| `test_no_rib_pivot_hole.py:113` | runtime skip | "generate_guard_stick function block not found in spec" | **Triggered on every run (verified).** Same regex fault; the function is at `docs/report-final.md:2552`. |
| `test_no_rib_pivot_hole.py:128`, `:145` | runtime skip | signature not found | Not triggered (the signature regex is non-greedy and matches). |
| `test_click_feature_preservation.py:101`, `test_panel_mask.py:92` | runtime skip behind `if not BBOX_SHIM` | "depends on Phase 2 SIMP TO output" | Dead branch: `BBOX_SHIM = True` is a module constant. The promised bit-for-bit comparator never landed; Phase 2 shipped a different TO. |

Run versus skip on this machine: 674 collected, 2 skipped at run time (both in `test_no_rib_pivot_hole.py`), assuming the remaining files pass as in the parent's full run. All optional dependencies are present here (`cadquery`, `OCP`, `gmsh`, `skimage`, `manifold3d`, `trimesh`, `scipy` found; `dolfinx` absent but unused in this slice).

`@pytest.mark.slow` on three tests in `test_blade_cad.py` (`:107`, `:115`, `:460`) does not deselect them: `addopts` has no `-m "not slow"`.

#### 4. Files read from outside `tests/`

| Test | Reads | Effect of moving it |
|---|---|---|
| `test_no_rib_pivot_hole.py:26-29` | `docs/report-final.md` (falls back to `<repo>/report-final.md`) | Three tests skip silently. |
| `test_no_rib_pivot_hole.py:76` | `src/fanopt/geometry/schema.py` as text | Test skips silently. |
| `test_click_feature_preservation.py:32-37`, `test_panel_mask.py:31-36` | `scripts/run_spike_0_7a.py`, imported after `sys.path.insert` | Collection error. Also a CLAUDE.md §4.1 break (imports below code, `# noqa: E402`) and tests depending on a script for the logic under test. |

Nothing in the slice reads `data/`, `configs/`, `print_ready/`, Drive, the network or an absolute path. All file output goes to `tmp_path`.

Inline imports inside test bodies (CLAUDE.md §4.1): `test_primitives_cad.py:285`, `test_generator_cad.py:179`, `test_generator_cad.py:191`.

#### 5. Tests that pin locked constants

`test_schema.py`, 38 tests. Whether the expected value is independent:

| Kind | Tests | Verdict |
|---|---|---|
| `CONST == literal`, literal identical to the one in `schema.py` | `:23` L_BLADE 0.200, `:27` D_HANDLE, `:42` HUB_RADIUS, `:46` RIB_TIP_TAPER, `:58/:62/:66` rib widths and thickness, `:73` pivot/boss (4 asserts), `:112` chamfer, `:120` detent, `:126` clearance, `:134` panel thickness, `:149` BLADE_COUNT_DEFAULT 10, `:153` BLADE_COUNTS, `:159` 13.3°, `:174` mass cap 0.300, `:187` F_WAVE 2.0 / T_CYCLE 0.5 / THETA_MAX 0.6981, `:214/:219` freestream vectors, `:226` PETG properties, `:236` PLA density, `:240` pin densities | Restatement. Protects against an accidental edit, says nothing about the value being right. |
| Derived value recomputed by hand | `:31` 0.270, `:36` wrist-to-tip tracks `blade.RIB_TIP_RADIUS_M`, `:50` 0.165, `:80` 0.007, `:165` 133°, `:179` 0.160, `:187` ω, α, tip speed | Independent arithmetic; real checks. `:36` is the one cross-module consistency test. |
| Inequality or sign | `:105`, `:140`, `:200`, `:208`, mask tests `:85`, `:272`, `:264` | Property. |

Specific problems, all verified by reading:
- `test_schema.py:174-176`: comment says "C9's 100 g relaxed to 120 g", assertion is `== 0.300`. `test_fan_assembly.py:128-129` repeats the same stale comment and the same assertion.
- `test_schema.py:149-168` lock `BLADE_COUNT_DEFAULT == 10`, `BLADE_COUNTS == (8, 10, 12)` and a 133° deployed extent. The decision in force is 12 blades (`blade.BLADE_COUNT = 12`, ADR-0005). The tests pin the superseded values, and `test_blade.py` builds most fixtures with `blade_count=8` (`:57`, `:71`).
- `test_schema.py:23` locks the legacy 200 mm; the live 220 mm is pinned separately at `test_blade.py:252` and re-used as a bare literal in `schema.py:122` (`D_HANDLE_M + 0.220`).
- `test_schema.py:190`: `THETA_MAX_RAD == 0.6981` (40° is 0.69813…; the truncated literal is pinned exactly).
- `test_schema.py:256`: tolerance 1 mm is used to make the helper's 0.0232 m "agree" with the plan's 0.0225 m; `spike_0_7a.py:85` re-declares `PANEL_TANGENTIAL_OUTER_M = 0.0225` and `:81-83` re-declare `HUB_RADIUS_M`, `L_BLADE_M`, `RIB_TIP_TAPER_M` (CLAUDE.md §4.3), and `test_panel_mask.py:71-73` asserts those copies.
- Other pins outside `test_schema.py`: `test_blade_cad.py:44` `N_RADIAL_SECTIONS == 40` (ADR-0003); `test_blade.py:252/:261` 220 mm and 51 mm; `test_blade_tail.py:24` tail 22 mm (ADR-0012); `test_rib_detent.py:121` default deploy direction −1; `test_manufacturability.py:195` threshold 0.5; `test_envelope_cad.py:96` Fourier phases; `test_assembly_cad.py:71` chamfer bevel midpoint.
- No test in the slice states an air density, viscosity or any fluid property; `schema.py` holds none.

#### 6. Mass, volume, inertia and unit tests: where the expected number comes from

| Test | Quantity | Source of expected value | Verdict |
|---|---|---|---|
| `test_blade.py:443` | `estimate_mass_kg` | `> 0` | Pinned; no number. |
| `test_blade.py:447`, `:457` | same | bowed > flat; 12 blades > 8 | Property. |
| `test_blade.py:461` | `mass_margin_kg` | `cap − estimate_mass_kg` (the implementation) | Restatement. |
| `test_blade.py:476-493` | flat 12-blade mass `> 0.300` | comment quotes "~358 g", not asserted | Inequality only. |
| `test_blade_cad.py:142` | `blade_volume_m3` | `1e-6 < vol < 1e-4` | Two-decade band. |
| `test_blade_cad.py:148` | `blade_mass_kg` vs `estimate_mass_kg` | the project's other estimator, `rel=0.4` | Two internal functions agreeing within 40 %. |
| `test_blade_cad.py:155` | `blade_mass_kg` | 12 > 8 blades | Property. |
| `test_fan_assembly.py:112`, `:132` | `compute_mass_kg` | `Volume() × ρ`, the same expression | Restatement. |
| `test_fan_assembly.py:158-178` | `compute_i_wrist_kgm2` | `> 0`; ×4 with ×4 density; `1e-5 < I < 1e-2` | No known answer. I ran one: a 200×30×4 mm box at ρ = 1000 gives 6.200320e-4 kg·m² against the hand value `m(a²+c²)/12 + m(a/2 + D)²` = 6.200320e-4. The function is right on that case; no test says so. |
| `test_assembly_cad.py:118`, `:136` | rib and boss volume | tapered-bar and cylinder formulas | Known-answer (legacy parts). |
| `test_primitives_cad.py:92-132` | slot, cylinder, ellipsoid, wedge volumes | closed-form | Known-answer (legacy). |
| `test_print_blade.py:266`, `:296`, `:395`, `:421`, `:435`, `:444`, `:520`, `:607` | marching-cubes and boolean volumes | 20³ cube, unit tet 1/6, slab minus trimmed boss, sphere volumes, 10³ − 4³, tail prism | Known-answer (live). |
| `test_to_stl.py:100`, `:109` | metres → millimetres in the STL | 0.22 m → 220.0 | Known-answer unit test (live). |
| `test_bambu_3mf.py:232` | filament density units | "1.32" g/cm³ → 1320 kg/m³ | Known-answer. |
| `test_bambu_3mf.py:223` | sliced filament grams | sum of a synthetic result = 3.5 | Known-answer on a fake slice result. |

All mass estimates in `blade.py` and `blade_cad.py` default to `RHO_PETG_KG_PER_M3` and a solid part. The fans were printed in PLA at 15 % infill (214.6 g for 12 blades per the project record); no test in the slice compares any mass with that or with a slicer figure.

#### 7. Tests giving the most false confidence in this slice

1. **`test_blade_cad.py` fold suite (`:159-261`, `:295`, `:410`, `:444-457`) plus `test_blade_direction_lock.py`** — 18 assertions that `fold_collision_clear(...) is True` across extreme shapes, against one negative control (`:301`) that works only by monkeypatching the module's own `_panel_window`. A gate that returned `True` unconditionally would pass 17 of them. The gate under test is the analytic height-field proxy; the CAD boolean it replaced is cross-checked on one design (`:460`). The printed fan then needed a seam strip, a tail and an open stop: "folds clear" was never the property that mattered.
2. **`test_blade_cad.py:148` `test_cad_mass_matches_analytic_proxy`** with `:142` — the only numeric guards on blade mass and volume are a 40 % agreement between two project functions and a two-decade band. Mass was a campaign objective and cap.
3. **`test_fan_assembly.py:158-178`** — the wrist-inertia function feeding `bo/inertia.py` (the effort side) is tested for positivity, density scaling and a three-decade band. A wrong axis or a dropped parallel-axis term would pass.
4. **`test_schema.py`** — 27 of 38 tests restate literals, the file header says a change "fires with a pointer to the plan lock", and several pinned values are superseded (10 blades default, 8/10/12 allowed, 200 mm) or carry a comment that contradicts the assertion (`:174`). It reads as a lock on the design while protecting only against typos, and it locks the old design.
5. **`test_no_rib_pivot_hole.py`** with **`test_manufacturability.py:148`/`test_generator.py:290`** — a "safety-critical" gate (CLAUDE.md §9) that inspects code blocks in the V1 plan document, with its two body checks skipping on every run because of a regex fault; and a manufacturability filter whose "canonical design passes, score 1.0" holds because every geometric check is pending. Both pass green while checking nothing about a built part.

Close behind: `test_click_feature_preservation.py` and `test_panel_mask.py` (bbox shims in a script standing in for a comparator that never landed), `test_manufacturability_cad.py:127`/`:198` (assert `status in (PASSED, FAILED)`), `test_envelope_cad.py:443` (pins that `edge_profile` is ignored), `test_fields_cad.py:108` (name and docstring claim a difference the assertions do not test).

#### 8. Notes for the parent

- Tests in this slice that would have to change under CLAUDE.md §5.4 if the legacy subsystem is removed or the constants reconciled: all 16 legacy files (303 functions) would be deleted or moved; `test_schema.py:23`, `:149`, `:153`, `:165` pin superseded values; `test_blade.py` fixtures at `:57`, `:71` use `blade_count=8`; `test_blade.py:93` expects 9 to be rejected and so implicitly that 8 and 10 are accepted.
- Outside my slice, noticed in passing: `bo/inertia.py` depends on the legacy `fan_assembly`/`generator` chain, so the effort-side inertia used by the BO package is computed on the retired V-unit geometry, and `physical/inertia.py` is a second inertia module.

---

## Appendix C — tests/test_topopt, test_physical, test_utils, test_audit

### Part A slice: tests/test_topopt, test_physical, test_utils, test_audit, conftest

Method: every test file in the slice read in full except `test_click_rig.py`, `test_ledger.py`,
`test_slicing.py`, `test_drive_io.py`, `test_compute_probe.py` (test names, imports, asserts and
fixtures read; bodies sampled). Class counts are per test function, my judgement, ±1-2 per file.
Run: `pytest tests/test_audit tests/test_physical tests/test_utils` -> 242 passed in 14 s (4 + 152 + 86).
`tests/test_topopt` not run here (parent runs the full suite); function count by grep = 171.
Importers found with `grep -rlE` over `src scripts notebooks spikes`.

Classes: (i) known-answer from outside the code, (ii) property, (iii) pinned behaviour,
(iv) mocks project internals, (v) audit gate, (vi) code that is dead or V1-only.
(vi) is counted on top of the inner class (shown in brackets) so rows still sum on i+ii+iii+v.

#### 1. Per-file table

##### tests/test_topopt (11 files, 171 tests)

| File | Module under test | n | i | ii | iii | iv | v | vi | Dominant | Would not catch |
|---|---|---|---|---|---|---|---|---|---|---|
| test_fea.py | topopt/fea.py (3D tet FEA, live) | 12 | 4 | 7 | 1 | 0 | 0 | 0 | ii | A wrong solved displacement. Patch tests check strain recovery from an imposed field only; the single solved boundary-value test (`test_cantilever_deflects_in_load_direction`, line 97) asserts `tip_dz > 0` and nothing else. No bar (FL/EA) or beam (PL^3/3EI) comparison. |
| test_simp.py | topopt/simp.py | 19 | 3 | 14 | 2 | 0 | 0 | (11) | ii | Wrong compliance sensitivity: every OC test feeds a hand-made `dc`. 11 tests cover the structured-grid `build_density_filter`/`oc_update`, used only by the retired 2D rib solver. |
| test_material.py | topopt/material.py | 20 | 8 | 10 | 2 | 0 | 0 | 0 | ii | Wrong material values. Closed forms and rotations are sound; the constants (E 1.3/1.0 GPa, nu 0.38, G_z) are test-local literals, not checked against any source. |
| test_design_domain.py | topopt/design_domain.py | 15 | 7 | 8 | 0 | 0 | 0 | 0 | ii | Skin misclassification on a real blade mesh (inputs are toy point sets). Otherwise the strongest file in the directory (unit tet 1/6, independent reference loop for the filter). |
| test_loadcases.py | topopt/loadcases.py | 12 | 6 | 3 | 3 | 0 | 0 | 0 | i | Whether the loads are the right loads. Resultants are checked (sum F = -pAn, rho V alpha x r) but the pressure is an input and alpha/rho/lever are imported from schema, so a wrong constant passes. |
| test_blade_topopt.py | topopt/blade_topopt.py (V1 structural stage, 878 lines) | 47 | 3 | 15 | 29 | 0 | 0 | 0 | iii | Wrong sensitivities, wrong deflection or stress magnitudes, wrong mass. Only von Mises (3 tests) has an outside answer. 10 batch tests inject a fake `optimize` returning a canned `BladeTOResult` (dependency injection, not monkeypatch) so they test file plumbing only. |
| test_blade_fea_mesh.py | topopt/blade_fea_mesh.py | 11 | 5 | 3 | 3 | 0 | 0 | 0 | i/iii | Mesh quality or volume of the real blade: the two real-geometry tests assert "non-empty" and "indices in range". Uses `blade_count: 8` in its fixture (count is locked at 12). |
| test_plate_bending.py | topopt/plate_bending.py (2D Mindlin plate) | 10 | 1 | 4 | 5 | 0 | 0 | (10) | iii | Only real structural benchmark in the slice (`test_clamped_square_plate_matches_analytic`, Timoshenko 0.00126 q a^4/D, rel 3 %), but the module serves only `bo/structural.py` -> `bo/cfd_objective.py` (2D-slice objective) and the retired rib TO. |
| test_loads.py | topopt/loads.py (2D rib TO problem) | 10 | 0 | 3 | 7 | 0 | 0 | (10) | vi | Anything in the live path. Pins a 165 x 6 mesh from the pre-redesign rib (L 165 mm, 4->6 mm taper). Module survives only because `blade_topopt.py:75` imports three constants from it. |
| test_solver.py | topopt/solver.py (2D rib SIMP loop) | 8 | 0 | 5 | 3 | 0 | 0 | (8) | vi | Retired 2D rib TO; no script or notebook calls `run_rib_topology_optimization` (grep: only blade_topopt docstring-level reference). |
| test_pressure_map.py | topopt/pressure_map.py | 7 | 2 | 1 | 4 | 0 | 0 | (7) | vi | `load_surface_pressure` / `map_pressure_to_facets` have no caller in src, scripts or notebooks (only a docstring mention at loadcases.py:5). The TO ran on a uniform 10 Pa. |
| **Total** | | **171** | **39** | **73** | **59** | **0** | **0** | **(46)** | | |

##### tests/test_physical (8 files, 152 tests)

| File | Module under test | n | i | ii | iii | iv | v | vi | Dominant | Would not catch |
|---|---|---|---|---|---|---|---|---|---|---|
| test_print_effort.py | physical/print_effort.py (V2 W1 effort model, live) | 25 | 10 | 11 | 4 | 0 | 0 | 0 | i/ii | Whether the effort model matches what a person feels or a measured mass. Point-mass inertia, COM and I theta^2 omega^2 are hand-checked; `test_fit_recovers_a_known_model` fits masses generated by the same model. |
| test_inertia.py | physical/inertia.py (Spike 0.2 pendulum analysis) | 18 | 3 | 4 | 11 | 0 | 0 | (18) | iii | Formula errors: `test_rod_transverse_inertia_analytic` restates m L^2/12; `test_period_for_known_rod` (line 54) never calls the code for the period, it checks `math` against a literal. Only importer is `scripts/spike_0_2_analyze.py`. |
| test_imu_known_waveform.py | physical/imu.py | 20 | 3 | 3 | 14 | 0 | 0 | 0 | iii | Direction-weighted or gravity effort (not modelled). W_cycle = 2 I omega_max^2 is a real analytic check (rel 2 %); note the docstring's intermediate step is wrong (the integral of abs(sin 2wt) over T is 4/w, not 2/w) though the final value is right. |
| test_acoustic.py | physical/acoustic.py | 19 | 7 | 2 | 10 | 0 | 0 | 0 | i/iii | Calibration of a real microphone (inputs are already in Pa). Tone amplitude, SPL and centroid are genuine known-answers. |
| test_anemometer.py | physical/anemometer.py | 13 | 4 | 0 | 9 | 0 | 0 | 0 | iii | That the quantity is wrong: the code computes rho * v * A (kg/s, a mass flow) and names it `J_fan_proxy_N` (newtons); tests restate rho v A with the module's own constants. Plane 600 x 600 mm at 300 mm is a V1 lock. |
| test_calibration.py | physical/calibration.py (Phase 6 reduce) | 10 | 2 | 0 | 8 | 0 | 0 | 0 | iii | Line 62: `assert d.j_fan_proxy_n == approx(1.225*0.5*0.0182, rel=0.2) or d.j_fan_proxy_n > 0` is true for any positive number; the left side (0.0182 m^2) does not even match the module's 0.36 m^2 plane. |
| test_fab_noise.py | physical/fab_noise.py (Spike 0.5) | 18 | 3 | 0 | 15 | 0 | 0 | (18) | iii | Only importer `scripts/run_spike_0_5.py`. CV arithmetic is hand-checked; the rest is gate bookkeeping. |
| test_click_rig.py | physical/click_rig.py (Spike 0.4 click detent) | 29 | 5 | 0 | 24 | 0 | 0 | (29) | vi | V1 click-lock architecture (superseded; ADR-0010/0012 and the review). 4 tests pin constants to literals. Only importer `scripts/run_spike_0_4.py`. |
| **Total** | | **152** | **37** | **20** | **95** | **0** | **0** | **(65)** | | |

##### tests/test_utils (4 files, 86 tests)

| File | Module under test | n | i | ii | iii | iv | v | vi | Dominant | Would not catch |
|---|---|---|---|---|---|---|---|---|---|---|
| test_ledger.py | utils/ledger.py (live: 8 importers in bo/, cfd/) | 29 | 0 | 14 | 15 | 0 | 0 | 0 | ii/iii | Physically meaningless rows: `LedgerRow` validation is non-empty hash/timestamp and non-negative wall time/retries; nothing about units or finite objectives. `test_schema_version_is_2` pins the version. |
| test_drive_io.py | utils/drive_io.py | 19 | 0 | 6 | 13 | 0 | 0 | (19) | vi | No importer anywhere in src, scripts, notebooks or spikes: dead code. Tests use `tmp_path` and `os.utime` only; no real Drive or network. |
| test_slicing.py | utils/slicing.py | 22 | 0 | 9 | 13 | 0 | 0 | (22) | vi | No importer anywhere: dead code (Phase 4 pre-sliced round-robin, replaced by distributed_campaign's shared ledger). |
| test_compute_probe.py | utils/compute_probe.py (Spike 0.6 gates) | 16 | 1 | 0 | 15 | 0 | 0 | (16) | vi | Only importer `scripts/run_spike_0_6.py`. The PL^3/3EI helper is tested against itself-as-formula, and is never compared with the project's FEA in any test. |
| **Total** | | **86** | **1** | **29** | **56** | **0** | **0** | **(57)** | | |

##### tests/test_audit, conftest

| File | Module under test | n | i | ii | iii | iv | v | vi | Dominant | Would not catch |
|---|---|---|---|---|---|---|---|---|---|---|
| test_audit/test_no_stale_architecture_refs.py | regex scan of `src/fanopt/**/*.py` against `docs/retired_phrases.yaml` | 1 | 0 | 0 | 0 | 0 | 1 | 0 | v | Anything about correctness. It is a vocabulary gate. |
| test_audit/test_audit_scope.py | `_scan_paths()` of the file above | 3 | 0 | 0 | 0 | 0 | 3 | 0 | v | Tests the gate's own scope (plan excluded, src included, .py only). |
| tests/conftest.py | none | 0 | | | | | | | | Docstring + `from __future__` only; no fixtures. "Phase 0 stub". |
| tests/__init__.py and the four `__init__.py` | none | 0 | | | | | | | | Empty. |

##### Totals for the slice (413 tests)

| Directory | n | i | ii | iii | iv | v | of which vi |
|---|---|---|---|---|---|---|---|
| test_topopt | 171 | 39 | 73 | 59 | 0 | 0 | 46 |
| test_physical | 152 | 37 | 20 | 95 | 0 | 0 | 65 |
| test_utils | 86 | 1 | 29 | 56 | 0 | 0 | 57 |
| test_audit | 4 | 0 | 0 | 0 | 0 | 4 | 0 |
| **Slice** | **413** | **77 (19 %)** | **122 (30 %)** | **210 (51 %)** | **0** | **4** | **168 (41 %)** |

No test in the slice monkeypatches or mocks `fanopt.*` (grep for `monkeypatch|mock|patch(` over the four
directories: no hits). The nearest thing is the injected fake `optimize` in `test_blade_topopt.py`.

About half of the class-(i) tests are small arithmetic identities (3-4-5 radius, unit-tet volume,
0.5^3 = 0.125) or restate the code's own formula with hand-picked numbers. Tests that compare a
solved or integrated result with an independent reference: Timoshenko plate (V1-only module), IMU
W_cycle, acoustic tone amplitude/SPL, print_effort sheet area vs trapezoid integral, design_domain
filter vs reference loop, the two FEA patch tests. That is about 8 of 413.

#### 2. Skips, xfails, pragmas

No `xfail`, `skipif` or `importorskip` in the slice.

| Location | Kind | Stated reason | Holds here? |
|---|---|---|---|
| tests/test_topopt/test_fea.py:10-11 | module-level `pytest.skip` | scikit-fem required | Not triggered: `skfem` installed. On a `pip install -e .[dev]` without the `topopt` extra the whole FEA file silently skips. |
| tests/test_topopt/test_blade_fea_mesh.py:10-11 | module-level skip | gmsh + cadquery required | Not triggered: both installed. Neither is in `pyproject.toml` at all (conda-only via `environment.yml`), so a pip-only install skips it. |
| tests/test_topopt/test_blade_topopt.py:18-20 | module-level skip (+ `pragma: no cover - env-dependent`) | skfem / gmsh / cadquery | Not triggered. Same exposure: the 47 tests of the V1 structural stage vanish without conda deps, and the suite stays green. |
| tests/test_audit/test_no_stale_architecture_refs.py:142-146 | runtime `pytest.skip` | catalogue file not found | Not triggered (file exists). Moving or renaming `docs/retired_phrases.yaml` turns the gate into a skip, not a failure. Reason does not hold as a design: a missing catalogue should fail. |
| tests/test_audit/test_no_stale_architecture_refs.py:159-160 | runtime `pytest.skip` | catalogue empty | Not triggered (37 entries). Same weakness: an emptied catalogue skips. |

`pragma: no cover` in the source modules of this slice:

| Location | Stated reason | Holds? |
|---|---|---|
| topopt/fea.py:28 | non-glibc has no `libc.so.6` | Wrong on this host: macOS always takes this `except` branch, so it is the covered branch here; the pragma hides nothing. Also a `try/except` around a platform probe at import time (module state `_LIBC`), a hidden global by CLAUDE.md 4.5. |
| topopt/fea.py:190 | glibc only | Holds on macOS; the `malloc_trim` path is untested everywhere except Colab. |
| topopt/blade_topopt.py:557 | some filesystems disallow directory fsync | Plausible; unverified. |
| topopt/blade_fea_mesh.py:161, :187 | a solid always meshes / `make_blade_solid` always yields a solid | Asserted, not shown. These are the failure branches for a bad geometry; with new blade shapes they become reachable. |
| topopt/design_domain.py:178 | blade elements all at r >= HUB_RADIUS | Holds only for the V1 blade; a blade with material at the axis hits a degenerate frame silently excluded from coverage. |
| topopt/loads.py:116 | degenerate mesh | V1-only module. |
| physical/anemometer.py:220 | loader enforces count first | Holds. |
| physical/imu.py:86 | "load_imu_csv rejects size<8 already" | False: `test_imu_trace_sample_rate_zero_when_single_sample` constructs the trace directly and executes this line. |
| physical/imu.py:245, :255-257 | unreachable after the n<8 guard | Holds by reading. Dead fallback code kept "as paranoia". |
| utils/*.py | none | |

#### 3. Files read from outside tests/

| Test | Reads | Effect of moving it |
|---|---|---|
| test_audit/test_no_stale_architecture_refs.py:38-42 | `docs/retired_phrases.yaml` via `REPO_ROOT = parents[2]` | Gate skips (see above); `test_audit_scope` still passes. |
| same, `_scan_paths()` :45-56 | `src/fanopt/**/*.py` (rglob) | If `src/fanopt` is renamed the scan list is empty; `test_no_stale_architecture_refs` then passes vacuously, and only `test_scan_paths_includes_production_code` fails. |
| test_audit/test_audit_scope.py:15-18 | Paths `docs/report-final.md`, `report-final.md` are named only to assert they are not scanned; the files are not opened. | None. |

Nothing in the slice reads `docs/report-final.md`, `docs/effective_spec.yaml`, `docs/locks_index.md`,
`data/`, `configs/`, Drive or the network. All file I/O in topopt/physical/utils tests is under
`tmp_path`. `test_drive_io.py` is local-filesystem only despite the name. The audit test docstring says
it scans "spec + production code"; it scans production code only.

#### 4. What the audit gate enforces

- Scan set: every `*.py` under `src/fanopt/` (101 files). Not `scripts/`, `tests/`, `notebooks/`,
  `configs/*.j2`, `spikes/` or any document. CLAUDE.md 4.3 says the same (`src/fanopt/**/*.py`).
- Entry shape: `pattern` (regex, case-insensitive), `retired_by` (text), `allow_list_sections`
  (inert: applies only to `.md`, and no `.md` is scanned), `allow_list_disclaimers` (substring on the
  same line exempts the match).
- 37 entries (`yaml.safe_load`, key `retired_phrases`). By subject:
  - 13 V1 geometry/mechanics phrasings: panel 2-5 mm, sigma_y_Z = 55, 5.97 MPa, 3.67 MPa, wrist axis +x,
    rib pivot hole, m_total < 60 g, spread angle 90-150, rib L = 200 mm, midplane-symmetric rib-flat,
    blade count {8,10,12,14}, `crank`, click on outer ribs, chamfer spanning the panel.
  - 5 optimizer/CFD config phrasings: `heteroscedastic`, cost tuple (1, 5, 50),
    `FREESTREAM_DIRECTION_(FORWARD|BACKWARD)`, `^AOA =`, positive `PITCHING_OMEGA`.
  - 2 label-hygiene rules: dashed `C-1..M-13`, bare `CRIT-N/HIGH-N/MED-N/LOW-N`.
  - 1 entry `KEEPS MACH_NUMBER = 0.0064`, retired by "unsteady MACH = 1e-9 + FREESTREAM_OPTION override".
  - 15 identifier bans from Spike 0.6c (`NACA0012_REFERENCE`, `BENCHMARK_TOLERANCE_PCT`,
    `compare_cycle_to_reference`, `check_convergence`, `check_symmetry`, ...).
- Relevance to the new direction: about 30 of 37 describe V1 architecture or V1 spike vocabulary
  (click, crank, panel thickness ranges, the 0.6c identifiers). The two label-hygiene rules and perhaps
  the sign-convention entries are the only ones that are direction-neutral.
- Correctness: none. It is a word filter. Two entries work against correctness under the 2026-12-18
  findings:
  - The Mach entry (catalogue lines 279-297) protects the Mach 1e-9 reference state, which is the
    setting from which SU2 derived the 7.9e6 kg/m^3 density (review Finding 1). The gate would fire on a
    comment describing a return to a physical Mach number in those words.
  - The 15 Spike 0.6c entries ban the identifiers of the literature-comparison gate
    (`NACA0012_REFERENCE`, `BENCHMARK_TOLERANCE_PCT`, `check_convergence`, `ConvergenceCheck`). That gate
    was the project's one external CFD benchmark and its convergence check; it was retired in favour of
    "internal-consistency" gates and then deferred. Rebuilding a known-answer CFD check with natural
    names (CLAUDE.md 5.5) will trip the gate unless the operator edits the catalogue.
- Any match is exempted by putting a disclaimer substring ("is retired", "no longer", "earlier draft")
  on the same line, so the gate is easy to satisfy without changing meaning.

#### 5. Topopt questions

- **FEA validated against an analytic solution?** The live 3D tet FEA (`fea.py`): no. It has two
  constant-strain patch tests (atol 1e-12), sigma = C eps, symmetry, rigid-body null space, energy =
  compliance (rel 1e-6), SIMP scaling 0.5^3. Its one loaded-and-solved case checks only the sign of the
  tip displacement. The 2D Mindlin plate (`plate_bending.py`, V1 2D path) is validated: clamped square
  plate centre deflection vs Timoshenko 0.00126 q a^4/D, 20 x 20 mesh, rel 3 %. `compute_probe` holds a
  PL^3/3EI helper that no test applies to the FEA.
- **SIMP sensitivities finite-difference checked?** No. `grep -rn "finite.diff|fd_|central diff"` over
  `tests/test_topopt` and `tests/test_scripts/test_run_phase2_blade_to.py` returns nothing. All OC tests
  supply a synthetic `dc`. The project memory says the inertial sensitivity was "FD-verified"; no such
  test is in the suite. Related docstring/code mismatch: `blade_topopt.py:21` says the inertial body
  force "tracks the evolving density each iteration"; `blade_topopt.py:329` builds the load cases once,
  density-independent.
- **Material constants sourced?** No. `schema.py:304-320`: rho_PETG 1270 (comment cites Bambu Studio's
  generic filament value), E_xy 1.30 GPa ("FDM PETG, NOT injection-molded datasheet value", no
  reference), E_z 1.00 GPa, nu 0.38, sigma_y 45 / 30 MPa ("per FDM anisotropy"), all uncited.
  `material.py:20-23` claims the inter-layer shear G_z and nu_zp "are sourced from cited literature and
  land in geometry.schema"; schema has neither. `blade_topopt.py:236-237` uses
  G_z = E_z / (2 (1 + nu)) = 0.362 GPa and nu_zp = nu, while `test_material.py:24` uses 0.28e9 "from the
  cited conservative bracket". No test ties any constant to a coupon measurement. The fans were printed
  in PLA at 15 % infill; the TO and its screen (1 mm tip limit, sigma_y_Z / 2) used solid PETG.
- **Loads:** aero load is a uniform `DEFAULT_AERO_PRESSURE_PA = 10.0` (`loads.py:50`, "distributed-pressure
  example"); the CFD-pressure mapper is unused. Click force 0.275 N belongs to the superseded click.

#### 6. Physical questions

| Module | Checked against a hand calculation with units? |
|---|---|
| print_effort | Partly. Point-mass inertia m (r^2 + z^2), parallel-axis base term, COM and push work I theta^2 omega^2 are hand numbers. Blade sheet area is checked against an independent integral of `half_width_at`. The mass model itself (wall, core fraction, base) is checked only by recovering its own synthetic data; no test holds the 214.6 g / 12-blade measurement. |
| inertia (pendulum) | Self-consistent. Round-trips and a restated m L^2/12. |
| imu | W_cycle vs 2 I omega_max^2 for SHM, rel 2 %: genuine. Sanity bands (2 Hz, 8.8 rad/s, 40 deg) are V1 stroke locks re-declared in `imu.py:52-54` rather than imported from schema. |
| acoustic | Genuine: tone amplitude, SPL = 20 log10(a / sqrt 2 / 20 uPa), centroid, 83 dB. |
| anemometer | Formula restated; unit error not caught (rho v A is kg/s, labelled N; a momentum flux would be rho v^2 A). `RHO_AIR_KG_PER_M3 = 1.225` is declared here (`anemometer.py:42`), outside schema/configs. This is the only place in the slice where air density appears, and nothing links it to the CFD reference state. |
| calibration | Rank logic (Kendall tau) is checked; the one numeric anemometer assertion is vacuous (`or > 0`). |
| click_rig | Hand arithmetic I alpha / L; constants re-declared (`click_rig.py:86` ALPHA_MAX = 110.0 vs schema's derived 0.6981 (4 pi)^2 = 110.24; `:92` L = 0.27 "mirrors" schema) and pinned by `test_module_constants_match_h8_h6_locks`. |
| fab_noise | CV arithmetic by hand; rest is gates. |

#### 7. Utils questions

- **Ledger:** `SCHEMA_VERSION = 2` pinned by a test. Hash tests are sound properties (0.1 + 0.2 == 0.3
  after rounding, list == tuple, numpy == float, 24 hex chars). Row validation is structural only.
  CLAUDE.md section 2 describes an "H16 7-tuple" composite key; `test_row_preserves_composite_key_fields`
  checks that fields are stored, not that the key is used for anything.
- **drive_io:** no test touches Drive or the network. The module has no importer (dead).
  `composite_marker_name` and the claim protocol are tested in isolation and unused.
- **slicing:** dead, as above. **colab.py, logging.py:** 13-line stubs with `__all__ = []`, a docstring
  claiming a "package-level guard" raises `NotImplementedError`; no importer, no test.
- **compute_probe:** Spike 0.6 gate bookkeeping; `test_gates_locked_at_spec_values` pins three constants.

#### 8. Tests giving the most false confidence (slice nominations)

1. `tests/test_topopt/test_fea.py::test_cantilever_deflects_in_load_direction` (line 97). The only
   solved structural problem in the live 3D FEA test file, named like a cantilever benchmark, asserts
   `tip_dz > 0` and `compliance > 0`. Every deflection and stress the TO screen reported (1 mm limit,
   15 MPa allowable) rests on a solver whose magnitude was never compared with beam theory. A factor-of-
   two or a units error in stiffness passes.
2. `tests/test_topopt/test_blade_topopt.py` as a file (47 tests; e.g.
   `test_rescreen_batch_reproduces_original_screen`, `test_to_reports_finite_structural_metrics`,
   `test_batch_sidecar_persists_per_load_breakdown`). The largest file in the slice covers the V1
   structural stage with reproducibility, finiteness, key sets and JSON plumbing. No test checks a
   sensitivity by finite differences or a deflection against a known answer, the aero load is a 10 Pa
   placeholder, and material values are unsourced. High line coverage of `blade_topopt.py` comes from here.
3. `tests/test_physical/test_calibration.py::test_reduce_counts_present_channels` (line 62). The
   measured-wind channel that is supposed to be compared with predictions is asserted with
   `== approx(...) or > 0`. The approx side uses an area (0.0182 m^2) that is not the module's (0.36 m^2),
   so it is false and the `or` carries the test.
4. `tests/test_physical/test_anemometer.py::test_uniform_flow_gives_rho_v_A` (and the three proxy tests).
   Presented as "analytic plane integrals"; they restate rho v A with the module's own constants, so
   they confirm a quantity in kg/s that the code and the ledger call a force in newtons.
5. `tests/test_audit/test_no_stale_architecture_refs.py::test_no_stale_architecture_refs`. Marketed in
   CLAUDE.md as a binding gate (7.1 step 3). It checks vocabulary in 101 files, skips when its catalogue
   is missing or empty, and two groups of its entries defend the Mach 1e-9 setup and the removal of the
   external CFD benchmark and convergence check.

Runner-up: `tests/test_physical/test_inertia.py::test_period_for_known_rod`, which never calls the code
for the quantity in its name.

#### 9. Findings outside the slice, noted in passing

- `physical/inertia.py`, `physical/print_effort.py` (`fan_inertia_wrist_kgm2`) and `bo/inertia.py` are
  three inertia implementations.
- `topopt/blade_topopt.py:75` imports `SIMP_PENALTY`, `EMIN_FACTOR`, `DEFAULT_AERO_PRESSURE_PA` from the
  retired `topopt/loads.py`; `DEFAULT_VOLFRAC` is declared in both `loads.py:48` and `blade_topopt.py:109`.
- Dead in this slice (no importer): `utils/drive_io.py`, `utils/slicing.py`, `utils/colab.py`,
  `utils/logging.py`, `topopt/pressure_map.py`; reachable only from retired code: `topopt/solver.py`,
  `topopt/loads.py` (bar three constants), structured half of `topopt/simp.py`.

---

## Appendix D — non-spike scripts and their tests

### Part B (non-spike scripts) and their tests — vetting slice

Scope: the 25 `scripts/*.py` not named `run_spike_*` / `spike_*`, and the 24 matching files in
`tests/test_scripts/` plus `conftest.py` and `__init__.py`. Repo read-only; nothing was written into it
by this slice (`git status --short` empty afterwards).

How things were checked:

- **Ran:** `--help` for all 25 scripts from an empty scratch directory with `PYTHONDONTWRITEBYTECODE=1`
  (all 25 exit 0; the scratch directory stayed empty); an AST scan for functions, sizes and inline
  imports; `grep` for callers in `notebooks/`, `scripts/`, `src/`, `docs/`; `git tag --list`.
- **Read:** every script and every test file in the slice, end to end.
- **Not run:** any script body, any test (the parent runs the suite).

#### 1. Findings that matter most

1. **A test writes into, and deletes from, the real repo data directory.**
   `tests/test_scripts/test_gen_benchmark_meshes.py:146-164` calls the script with no `--out`, so the
   mesh lands in `<repo>/data/spike_0_6d/meshes/thin_plate_2d.su2`; the test `unlink()`s any file
   already there first (line 151-152) and again at the end (164). Verified: that directory's mtime
   changed to today 21:37 while the parent's suite was running, and it is empty. An operator-generated
   mesh at that path is destroyed by running `pytest`.
2. **`diagnose_su2_pitching_regime.py` labels the regimes with the wrong phase, and its tests encode
   the same error.** Docstring line 6: "added-mass-dominated behavior (CL ∝ d²α/dt², leading α by
   ~90°)". For α = θ·sin ωt, d²α/dt² = −ω²α, which is 180° from α, not 90°. The code
   (`_classify`, lines 118-140) calls 60–120° "ADDED_MASS_DOMINANCE … moving body in still air" and
   calls >150° "ANTI_PHASE … usually indicates a sign error". So a true still-air added-mass force would
   be reported as a sign error, and a velocity-proportional force as added mass. The test fixture
   `_added_mass_cl` (`test_diagnose_su2_pitching_regime.py:53-59`) is defined as CL ∝ dα/dt and
   asserted to classify as added mass (212-224). Read only; in a freestream there is a legitimate
   U·α̇ non-circulatory term, but the script's own text says still air. This script was the V1 tool for
   judging whether the solver's force was physical.
3. **`make_bambu_template.py` overwrites `--out` with no guard**: line 62
   `shutil.move(str(exported), out)`; the docstring example writes into `print_ready/rebuild/`. No test
   covers an existing `--out`.
4. **`calibrate_print_mass.py` overwrites on every run**: line 135-137 rewrites
   `<work>/template_no_brim.3mf` via `with_project_settings` (`bambu_3mf.py:184`, `ZipFile(out, "w")`,
   no guard) and line 177 `out.write_text(...)` rewrites the calibration report
   (`data/v2_w1/print_mass_calibration.json` in the docstring, a tracked file). The docstring example
   puts `--work` under `print_ready/mass_calibration`.
5. **`build_print_blades.py` is guarded, but only in the script.** Lines 107-109 raise
   `FileExistsError` if the `.stl`, `.json` or `.3mf` exists, tested for all three
   (`test_build_print_blades.py:206-212`). The library functions it calls
   (`write_bambu_project`, `bambu_3mf.py:160`; `write_binary_stl`) have no guard, so any other caller
   can overwrite. `make_print_plate.py` is guarded inside the library (`print_plate.py:119-120`), tested
   in `tests/test_geometry/test_print_plate.py:124`.
6. **No test in this slice checks a simulated physical quantity against an outside answer.** The 19
   known-answer tests are signal arithmetic (phase of sin/cos, shoelace area), a 22 mm tail length, a
   bed-centre position and one dynamic-pressure range. Every CFD-driving script is tested with the
   solver replaced (see section 4).
7. **`run_phase2a_baseline_cfd.py:108-116` assumes standard air** (γ 1.4, R 287.05, 300 K, 101325 Pa as
   bare literals) to turn a SU2 coefficient into pascals, while the SU2 templates set the fluid from the
   Reynolds number with no density given (`configs/su2/slice_steady.cfg.j2:36-41`). Whether the steady
   slice ran in air was not checked here (suspected, by analogy with the unsteady template). The test
   `test_dynamic_pressure_is_a_few_pascals` only checks the script's own arithmetic.
8. **Stale references:** `parse_su2_history_to_cycles.py:3,193` name `scripts/run_spike_0_6c_2.py`,
   which does not exist; `run_phase2a_baseline_cfd.py:11` names `run_phase2_to.py`, which does not
   exist; `fan_addin.py:3` says it wraps `make_vunit_blade` but calls only `deploy_fan`;
   `test_fan_addin.py:15` says `scripts/` is on the path "via pyproject conftest" (it is
   `tests/test_scripts/conftest.py`). `run_phase1_smoketest.py` is a stub that prints "not yet
   implemented" and returns 0.
9. **Blade count is re-declared**: `rerank_v1_effort.py:45` `BLADE_COUNT = 12`, and
   `build_print_blades.py:209` multiplies by a bare `12`, while `schema.py:234` has
   `BLADE_COUNT_DEFAULT = 10` and `BLADE_COUNTS = (8, 10, 12)` (outside this slice; noted for the
   document/code mismatch list).
10. **`launch_phase4.py` creates a git tag in the repo** (`git tag phase4-launch`, lines 150-163).
    `git tag --list` shows only `v1-final` and `v1.0-print`, so it was never run to completion here.

#### 2. Scripts

"Logic lines" = lines in functions other than `main` / `parse_args` / `build_parser` (AST count).
No script has an import inside a function, class, `if` or `try`. One has imports after executable
code (see row). `--help` ran and exited 0 for every script.

| Script | Lines | What it does | Test file (tests) | Thin or hidden logic | Imports | V1 tie | Writes / overwrite | Verdict |
|---|---|---|---|---|---|---|---|---|
| `analyze_phase4.py` | 78 | Pareto front and print picks from a Phase-4 `checkpoint.npz`; writes `analysis.json`, `pareto.png` | `test_analyze_phase4.py` (3) | Thin (27; plot helper) | top | 2D-slice campaign, 35-knob codec, blade count as variable | `<out-dir>/analysis.json`, `pareto.png`, default `data/phase4_bo`; overwrites | **dead** (no notebook, script or current-doc caller) |
| `build_print_blades.py` | 336 | Rebuilds a TO blade as an on-edge STL + report + Bambu project | `test_build_print_blades.py` (38) | **Hidden logic**: `run` is 162 lines (density remap, boss sizing, fold-stack and press formulas, report). Over the 150-line rule. Belongs in `fanopt.geometry.print_blade` | top | TO density from V1 Stage-4; 12-blade literal (line 209); PETG default | `--out` (docstring: `print_ready/`); **guarded**, lines 107-109 | **keep** (refactor) |
| `calibrate_print_mass.py` | 207 | Builds and slices sample blades, fits the print-mass model | `test_calibrate_print_mass.py` (12) | **Hidden logic**: 125 lines (`spread_picks`, `build_and_slice`, fit + leave-one-out in `run`). Belongs in `fanopt.physical.print_effort` | top | Samples chosen from V1 ledger rows with finite `j_fan` | `--work` (docstring: `print_ready/mass_calibration`), `--out` (docstring: `data/v2_w1/…json`, tracked); **overwrites both**; runs Bambu Studio and a child `build_print_blades.py` | **keep** (refactor, add guard) |
| `diagnose_su2_pitching_regime.py` | 399 | Classifies a SU2 pitching history by phase lag and bias | `test_diagnose_su2_pitching_regime.py` (22) | **All logic in script** (233 lines); over the rule | `matplotlib.use` and a `sys.path` insert sit between imports (lines 47-55); imports sibling script `parse_su2_history_to_cycles` | Spike 0.6c diagnostic; phase labels wrong (finding 2) | `regime_diagnostic.json/.png` beside `--history`; overwrites | **V1-only** (bias check is worth salvaging as a package function) |
| `fan_addin.py` | 81 | Exports per-blade STLs and a STEP from a legacy `BladeDesignParams` JSON | `test_fan_addin.py` (4) | Thin (18) | top | Legacy layered generator ("V-unit"), not the trapezoid blade | `<out-dir>/blade_N.stl`, `deployed_fan.step`; overwrites | **dead** |
| `gen_benchmark_meshes.py` | 393 | gmsh meshes: NACA 0012, probe square, thin plate | `test_gen_benchmark_meshes.py` (10) | **All logic in script** (256 lines of gmsh); over the rule. Belongs in `fanopt.cfd.airfoil_mesh` (which exists) | top | Spikes 0.6c / 0.6d | Default `<repo>/data/spike_0_6c/meshes/` or `spike_0_6d/meshes/`; overwrites | **V1-only** |
| `launch_phase4.py` | 215 | Checks two PASS marker files, then creates git tag `phase4-launch` | `test_launch_phase4.py` (14) | Logic in script (69), no `fanopt` import | top | Phase-4 gate on spikes 0.6c/0.6d | **Creates a git tag in the repo**; `--force` bypasses the gate | **V1-only** (gate is obsolete; tag absent) |
| `make_bambu_template.py` | 87 | Has Bambu Studio export a template project from system presets | `test_make_bambu_template.py` (7) | Thin (34) | top | none | `--out` (docstring: `print_ready/rebuild/`); **overwrites, no guard** (line 62); runs Bambu Studio | **keep** (add guard) |
| `make_print_plate.py` | 70 | N copies of a blade project on one plate with brim ears | `test_make_print_plate.py` (2) | Thin (18) | top | 12 copies default | `--out` (docstring: `print_ready/`); **guarded** in `print_plate.py:119` | **keep** |
| `parse_su2_history_to_cycles.py` | 303 | SU2 `history.csv` → per-cycle CL/CD/hysteresis CSV | `test_parse_su2_history.py` (29) | **All logic in script** (178), no `fanopt` import; duplicates `fanopt.cfd.parsers` territory | top | Spike 0.6c.2; consumer script does not exist; takes the last inner iteration as "the converged value" (line 127) with no residual check | `--out` CSV; overwrites | **V1-only** |
| `print_strategy.py` | 95 | Does the deployed fan fit a 256 × 256 mm bed | `test_print_strategy.py` (7) | Small logic (26) | top | Legacy generator; bed default is not the H2C (330 × 320) | stdout only | **dead** |
| `recommend_designs.py` | 130 | Merges campaign Pareto picks with fine-tier results into `recommended.json` | `test_recommend_designs.py` (5) | Thin (55, mostly table printing) | top | Ranks by V1 `J_fan` (Finding 1 of the review) | `<out-dir>/recommended.json`, default `data/phase6_recommend`; overwrites | **V1-only** |
| `rerank_v1_effort.py` | 169 | Re-ranks the V1 ledger by `j_fan` per inertial work | `test_rerank_v1_effort.py` (7) | **Hidden logic**: `run` 83 lines | top | V1 `j_fan` as "wind"; push-only work; `BLADE_COUNT = 12`, `PRINTED_THICKNESS_SCALE = 0.8`, a design hash hard-coded | `--out-csv`, `--out-json` (docstring: tracked `data/v2_w1/`); overwrites | **V1-only** (effort functions are in the package) |
| `rescreen_blade_to.py` | 136 | Re-runs the structural screen on saved TO densities | `test_rescreen_blade_to.py` (5) | Thin (64, mostly logging) | top | Design selection by fine `J_fan`; PETG yield | `<out-dir>/rescreen_summary.json` + sidecars, default `data/stage4_blade_to`; overwrites | **V1-only** (wiring) |
| `run_blade_campaign_distributed.py` | 181 | One session of the shared-ledger BO campaign | `test_run_blade_campaign_distributed.py` (6) | Thin (objective injected) | top | Wrong-fluid 3D template, rigid `J_fan`, `--metric mean` per ADR-0004 | `--shared-dir` (docstring: **Drive**, `/content/drive/MyDrive/fanopt/…`); appends to ledger; `cfd/` scratch | **V1-only** (must not run: CLAUDE.md 7.4 point 6) |
| `run_naca_benchmark.py` | 83 | Runs the pitching NACA 0012 case, writes `metrics.json` | `test_run_naca_benchmark.py` (2) | Thin (22) | top | Spike 0.6c.2; "reference numbers needed" (line 67) — never compared with anything | `<workdir>/metrics.json`, default `data/spike_0_6c/naca`; overwrites; runs SU2 | **dead** (no caller anywhere) |
| `run_phase1_smoketest.py` | 21 | Stub: prints "not yet implemented", returns 0 | **none** | — | top | Phase-0 scaffold | none | **dead** |
| `run_phase2_blade_to.py` | 154 | Runs the per-design 3D SIMP batch on the top designs | `test_run_phase2_blade_to.py` (4) | Thin (63) | top | Selection by `J_fan`; compliance TO (stiffness/buckling-blind); PETG | `<out-dir>/summary.json`, `*_density.npy`, default `data/phase2_blade_to`; overwrites | **V1-only** (wiring) |
| `run_phase2a_baseline_cfd.py` | 142 | Meshes a 2D cascade slice, renders two steady cfgs, turns histories into a load | `test_run_phase2a_baseline_cfd.py` (6) | Logic in script (60), incl. `_dynamic_pressure_pa` with bare air constants | top | 2D slice, steady drag-asymmetry proxy, retired rib TO | `<out-dir>` default `data/phase2a_baseline_cfd`; overwrites | **V1-only** |
| `run_phase3_correlation.py` | 77 | Steady vs unsteady 2D correlation sweep | `test_run_phase3_correlation.py` (4) | Thin | top | 2D slice gate (R² ≥ 0.4) | `<out-dir>/correlation.json`, default tracked `data/phase3_sweep/`; overwrites; runs SU2 | **V1-only** |
| `run_phase4_bo.py` | 117 | 2D-objective BO campaign | `test_run_phase4_bo.py` (4) | Thin | top | 2D "wave-blind" objective, 35-knob codec | `<out-dir>/pareto.json`, ledger, default `data/phase4_bo`; runs SU2 | **V1-only** |
| `run_phase5_verify.py` | 129 | 3D check of Phase-4 picks | `test_run_phase5_verify.py` (3) | Thin (61) | top | Legacy campaign, V-unit blade, wrong-fluid template | `<out-dir>/verification.json`; overwrites; runs SU2 | **V1-only** |
| `run_phase5_verify_blade.py` | 208 | Fine-tier 3D re-run of the top campaign designs, resumable | `test_run_phase5_verify_blade.py` (10) | **Hidden logic** (109: atomic write, resume parsing) | top | Wrong-fluid template; "fine" tier of ADR-0004 | `<out-dir>/verification.json` (atomic replace); reads **Drive** shards; runs SU2 | **V1-only** |
| `run_phase6_physical.py` | 87 | Reduces bench CSVs per printed design against predictions | `test_run_phase6_physical.py` (3) | Thin (24) | top | Compares against V1 `j_fan_3d` rank; design names `b{count}_i{index}` | `<out-dir>/physical_results.json`; overwrites | **keep** (measurement reduction is needed; predictions column is V1) |
| `smoke_test.py` | 101 | Legacy design JSON → mass, COM, wrist inertia, manufacturability | `test_smoke_test.py` (8) | Small logic (23) | top | Legacy generator | optional `--out`; overwrites | **dead** |

Verdict counts: **keep 5** (three need changes first), **V1-only 14**, **dead 6**.

Scripts that write to shared locations: `build_print_blades`, `make_print_plate`,
`make_bambu_template`, `calibrate_print_mass` (all `print_ready/` in their own examples);
`run_blade_campaign_distributed`, `run_phase5_verify_blade`, `recommend_designs` (Drive paths in their
examples); `calibrate_print_mass`, `rerank_v1_effort`, `run_phase3_correlation` (tracked files under
`data/`); `launch_phase4` (git tag). Only `build_print_blades` and `make_print_plate` refuse to
overwrite.

CLAUDE.md 4.2 breaches (logic in scripts): `build_print_blades`, `calibrate_print_mass`,
`diagnose_su2_pitching_regime`, `gen_benchmark_meshes`, `parse_su2_history_to_cycles`,
`rerank_v1_effort`, `run_phase5_verify_blade`, `run_phase2a_baseline_cfd`, `launch_phase4`.
`_summary` is duplicated between `run_phase5_verify.py:44-56` and `run_phase5_verify_blade.py:37-49`.

#### 3. How the tests import scripts

`tests/test_scripts/conftest.py` inserts `scripts/` into `sys.path` at collection; 16 test files also
do their own `sys.path.insert(0, …/scripts)` (hence `# noqa: E402` on the imports below it). Scripts are
then imported as top-level modules (`import build_print_blades`). `tests/test_scripts/__init__.py` is
empty. Side effect: script module names share one flat namespace with everything else on the path.

`test_smoke_test.py:77` has `import math` inside a test body (CLAUDE.md 4.1 breach).

#### 4. Test files

Classes: (i) known-answer from outside the code; (ii) property / self-consistency; (iii) pinned
behaviour (exit code, file exists, key present, flag echoed); (iv) replaces project internals. Each
test function is counted once, in its dominant class. "V1" marks files whose subject is V1-only or dead
code (class vi overlay).

| Test file | Script | Tests | i | ii | iii | iv | Dominant | V1 | Would not catch |
|---|---|---|---|---|---|---|---|---|---|
| `test_analyze_phase4.py` | analyze_phase4 | 3 | 0 | 0 | 3 | 0 | iii | yes | Any wrong Pareto or pick; only counts and file existence |
| `test_build_print_blades.py` | build_print_blades | 38 (40 collected) | 1 | 19 | 18 | 0 | ii | no | A wrong volume or mass: mass is compared with volume × density from the same report (125-143); fold-stack and bump-height tests restate the script's formula (169-174, 195-203). No solid of known volume is built. Mesh 6 mm, voxel 1 mm vs production 0.6 / 0.1 |
| `test_calibrate_print_mass.py` | calibrate_print_mass | 12 | 1 | 3 | 8 | 0 | iii | no | A wrong mass model: the fake slicer produces masses with the project's own `blade_mass_kg` (65-69), so "fit recovers the model" is a round trip. Real slicer weights never enter |
| `test_diagnose_su2_pitching_regime.py` | diagnose_su2_pitching_regime | 22 | 7 | 0 | 15 | 0 | iii | yes | The mislabelled regimes (finding 2): the fixture shares the error |
| `test_fan_addin.py` | fan_addin | 4 | 0 | 0 | 4 | 0 | iii | yes | Wrong geometry: asserts files exist and exceed 1 kB |
| `test_gen_benchmark_meshes.py` | gen_benchmark_meshes | 10 | 0 | 0 | 10 | 0 | iii | yes | Mesh quality, wall spacing, far-field size: asserts marker names appear in the file. Writes into the repo (finding 1) |
| `test_launch_phase4.py` | launch_phase4 | 14 | 0 | 0 | 14 | 0 | iii | yes | Whether a marker means anything: an empty file passes the gate by design |
| `test_make_bambu_template.py` | make_bambu_template | 7 (8 collected) | 0 | 0 | 7 | 0 | iii | no | Overwrite of an existing `--out`; whether real Bambu Studio accepts the command (subprocess faked — a legitimate boundary) |
| `test_make_print_plate.py` | make_print_plate | 2 | 1 | 0 | 1 | 0 | i | no | Overlap between rows, ears off the bed |
| `test_parse_su2_history.py` | parse_su2_history_to_cycles | 29 | 6 | 4 | 19 | 0 | iii | yes | Unconverged steps: `test_per_outer_iter_last_inner_wins` (40-50) pins "last inner row is the answer" |
| `test_print_strategy.py` | print_strategy | 7 | 0 | 1 | 6 | 0 | iii | yes | A wrong bounding box: `test_decide_strategy_full_assembly_on_default_bed` asserts inside an `if` and can pass without checking the decision (54-60) |
| `test_recommend_designs.py` | recommend_designs | 5 | 0 | 0 | 5 | 0 | iii | yes | Wrong ranking or merge by the wrong design; counts only |
| `test_rerank_v1_effort.py` | rerank_v1_effort | 7 | 0 | 2 | 5 | 0 | iii | yes | A wrong inertia or work: `fan = 12 × blade` and `ratio = j / W` are read back from the CSV the script wrote (61-74) |
| `test_rescreen_blade_to.py` | rescreen_blade_to | 5 | 0 | 0 | 5 | 0 | iii | yes | Wrong stress or deflection: asserts keys and files; 6 mm mesh, 1 iteration |
| `test_run_blade_campaign_distributed.py` | run_blade_campaign_distributed | 6 | 0 | 2 | 3 | 1 | iii | yes | Anything about the real objective: a cosine stand-in is injected (27-28) |
| `test_run_naca_benchmark.py` | run_naca_benchmark | 2 | 0 | 0 | 0 | 2 | iv | yes | Everything: `run_benchmark` is replaced by a constant (16, 32) and the constant is read back |
| `test_run_phase2_blade_to.py` | run_phase2_blade_to | 4 | 0 | 1 | 3 | 0 | iii | yes | Wrong TO: 1 iteration; screened test passes by setting limits to 1 m and FOS 1e-6 (100) |
| `test_run_phase2a_baseline_cfd.py` | run_phase2a_baseline_cfd | 6 | 3 | 0 | 3 | 0 | i/iii | yes | That the SU2 run's fluid matches the standard-air formula (finding 7) |
| `test_run_phase3_correlation.py` | run_phase3_correlation | 4 | 0 | 0 | 3 | 1 | iii | yes | The correlation itself: sweep replaced (62) |
| `test_run_phase4_bo.py` | run_phase4_bo | 4 | 0 | 0 | 1 | 3 | iv | yes | The campaign: `run_campaign` and `find_su2` replaced (45-46, 57-58, 67) |
| `test_run_phase5_verify.py` | run_phase5_verify | 3 | 0 | 0 | 1 | 2 | iv | yes | The 3D run: `run_verification` replaced (60, 97); pins vector length 35 (76) |
| `test_run_phase5_verify_blade.py` | run_phase5_verify_blade | 10 | 0 | 0 | 4 | 6 | iv | yes | The 3D run: `verify_blades` replaced in 6 tests (63, 78, 90, 126, 193, 220). Resume and atomic-write logic is genuinely tested |
| `test_run_phase6_physical.py` | run_phase6_physical | 3 | 0 | 1 | 2 | 0 | iii | no | Wrong reduction of a measurement: uniform synthetic readings |
| `test_smoke_test.py` | smoke_test | 8 | 0 | 0 | 7 | 1 | iii | yes | Wrong mass or inertia: asserts finite and positive (76-81); pins `mass_cap_kg == 0.300` as a literal (72); replaces its own `compute_smoke_summary` (141) |
| `conftest.py`, `__init__.py` | — | 0 | | | | | — | | Path setup only |

Totals for the slice: **215 test functions** (218 collected by my count with parametrisation; not run): **(i) 19, (ii) 33,
(iii) 147, (iv) 16**. 18 of the 24 files (155 tests) cover V1-only or dead scripts. No class (v) tests
here. Tests that fake an external process at `subprocess.run` (allowed by CLAUDE.md 5.2):
`test_calibrate_print_mass.py` (10 tests), `test_make_bambu_template.py` (7). `run_phase1_smoketest.py`
has no test.

#### 5. Skips, xfails, external files

No `xfail`, no `skipif`, no per-test skip in the slice. Module-level skips, all of the form
`if importlib.util.find_spec(dep) is None: pytest.skip(..., allow_module_level=True)`:

| File:line | Dependency | Holds? |
|---|---|---|
| `test_build_print_blades.py:18-20` | gmsh, cadquery, skimage, manifold3d | Yes (script imports need them) |
| `test_fan_addin.py:12`, `test_print_strategy.py:12`, `test_smoke_test.py:12` | cadquery | Yes |
| `test_gen_benchmark_meshes.py:31` | gmsh | Yes |
| `test_rescreen_blade_to.py:16-18`, `test_run_phase2_blade_to.py:17-19` | skfem, gmsh, cadquery | Yes |
| `test_run_blade_campaign_distributed.py:12` | botorch | Yes |
| `test_run_phase2a_baseline_cfd.py:16` | gmsh | Yes |
| `test_run_phase3_correlation.py:15` | gmsh | Holds for the import chain, though every test in the file is mocked or pure |
| `test_run_phase4_bo.py:16-20` | gmsh, cadquery, botorch | Same |
| `test_run_phase5_verify.py:16-19`, `test_run_phase5_verify_blade.py:16-19` | gmsh, cadquery | Same |

Consequence: in an environment without gmsh/cadquery/botorch, 13 of these files vanish silently and the
suite still passes. Whether any skipped in the parent's run is for the parent's `-rs` output.

`# pragma: no cover` in the slice: the env-dependent skip lines above (reason holds), and the
`if __name__ == "__main__":` lines of `fan_addin.py:80`, `print_strategy.py:94`, `smoke_test.py:100`
(redundant; `pyproject.toml` already excludes that line).

Files outside `tests/`: none read from `data/`, `docs/`, `configs/`, `print_ready/`, network or Drive by
these tests directly. Indirect reads: `test_run_phase2a_baseline_cfd.py` renders
`configs/su2/slice_steady.cfg.j2` through the script. Writes outside `tmp_path`:
`test_gen_benchmark_meshes.py:146-164` (finding 1). `test_launch_phase4.py` runs real `git` in a
throwaway repo under `tmp_path` (needs `git` on PATH; does not touch this repo).

#### 6. Most misleading tests in this slice

1. `test_diagnose_su2_pitching_regime.py::test_diagnose_added_mass_history_classifies_correctly`
   (212-224) — certifies the diagnostic that was used to judge solver physics, with a fixture that
   defines added mass as velocity-proportional.
2. `test_run_naca_benchmark.py::test_run_writes_metrics_json` (15-28) — the only test of the
   solver-validation entry point returns a hard-coded `c_l_max = 1.23` from a replaced `run_benchmark`
   and asserts it is 1.23. The script itself says the reference comparison was never supplied.
3. `test_build_print_blades.py::test_default_material_is_petg` / `test_pla_mass_uses_pla_density`
   (125-135) — read as mass checks on the file that goes to the printer; they compare two fields of the
   same report.
4. `test_calibrate_print_mass.py::test_fit_recovers_the_model_the_slices_came_from` (98-103) — reads as
   validation of the mass model against the slicer; the "slicer" is the model.

Also worth a line: `test_gen_benchmark_meshes.py::test_thin_plate_2d_default_output_path_under_spike_0_6d`
is not misleading but destructive.

---

## Appendix E — spike scripts, their tests, tracked gate files

### B (spike slice): Phase-0 spike scripts, their tests, in-package spike modules, tracked PASS markers

Scope: 20 scripts (`scripts/run_spike_*.py`, `scripts/spike_0_2_analyze.py`), 15 test files in `tests/test_scripts/`, 5 package modules, 8 tracked files under `data/spike_0_6c|6d/`.

Evidence labels: **[ran]** = command executed; **[read]** = verified by reading; **[suspect]** = not verified.

#### 1. Headline findings

1. **[read] The tracked `data/spike_0_6d/PASS` marker records a 10^12 disagreement with the analytic answer and still says PASS.** `data/spike_0_6d/results.json`: `recovered_ia_nondim_f1 = 1.0148e11`, `closed_form_ia_nondim = 0.0902`, `closed_form_factor_f1 = 1.11e12`, `closed_form_advisory_ok: false`, `passed: true`. The gate is frequency consistency only: `src/fanopt/cfd/spike_0_6d.py:448` (`freq_ok = rel_diff <= freq_consistency_tol`, tol 0.25) and `:482` (`passed=bool(freq_ok)  # the gate IS the frequency-consistency check`); `:576` `overall_passed=bool(sub_2.passed)`. The closed form at `:351`/`:455` uses air density 1.225 kg/m3 and "never gates" (`:442`). The gate was redesigned on 2026-05-15 to this form (script docstring, `scripts/run_spike_0_6d.py:1-36`). A force scaling wrong by any constant factor (for example a wrong reference density) passes this gate by construction, because the constant cancels in the f1/f2 ratio. Whether the 1.1e12 factor is the density error alone or density plus coefficient non-dimensionalisation was not established here.
2. **[read] The tracked `data/spike_0_6c/PASS` marker certifies the setting now known to be wrong.** Pass criterion at `src/fanopt/cfd/spike_0_6c.py:175-181`: `mach_value == MACH_UNSTEADY_LOCK` (1e-9, `:55`), `REF_DIMENSIONALIZATION == FREESTREAM_PRESS_EQ_ONE` or `FREESTREAM_OPTION == FREESTREAM_VELOCITY`, and `outer_steps >= 1`. The module says so itself (`:23-29`): the check shows the cfg is "SYNTACTICALLY VALID and the solver-cfg combination LAUNCHES"; whether numbers are correct was deferred to Phase 5. The recorded evidence (`sub_1_result.json`: `outer_time_steps_completed: 1000`) came through the `--su2-history-csv` path, which counts rows of any earlier history file (`scripts/run_spike_0_6c_1.py:105-139`) and synthesises a fake SU2 log from it (`:130-139`). No check of density, residual history or inner-iteration count exists in either spike.
3. **[read] The one sub-spike that would have compared against a published benchmark (0.6c.2, NACA 0012) was removed**, with the reason that the Mach 1e-9 numerics "can't be validated against any published wind-tunnel ... benchmark" (`spike_0_6c.py:12-20`). Dangling references to the deleted `run_spike_0_6c_2.py` remain in `scripts/parse_su2_history_to_cycles.py:3,22,221` and `data/spike_0_6c/measured.template.csv`.
4. **[read] Both tracked PASS markers are what `scripts/launch_phase4.py:54-55,137-142` checked before the campaign.** So the launch gate for the V1 campaign rested on (1) and (2).
5. **[read] Two sub-spikes are stubs that never ran**: `run_spike_0_6a.py:93-141` (every stage is a `# placeholder`; non-dry-run returns 3) and `run_spike_0_6b.py:77-97` (`_solve_cantilever_1d_eb` raises `NotImplementedError`). `run_spike_0_7.py` is a 21-line scaffold. `run_spike_0_7c_seed.py:68-93` evaluates a synthetic function, not CFD. `run_spike_0_7b.py:65` fits a numpy RBF GP, not BoTorch. `run_spike_0_7a.py:94-340` runs a bounding-box "shim" generator, not the real blade generator.
6. **[read] Units defect carried by a "known-answer"-looking test** (physical reviewer's area, noted here because the spike test pins it): `src/fanopt/physical/anemometer.py:179` returns `rho * v_mean * A` (kg/s, a mass flow) under the name `J_fan_proxy_N`; `tests/test_scripts/test_run_spike_0_3_baseline.py:103` asserts the same expression. A momentum flux is `rho * v^2 * A`.
7. **[ran] All 20 scripts answer `--help` with exit 0** (run from a scratch cwd, `PYTHONDONTWRITEBYTECODE=1`; `git status --short` empty afterwards).
8. Out of slice, one sentence: `data/spike_0_6d/meshes/` was created empty at 21:37 today during the parent's pytest run; `tests/test_scripts/test_gen_benchmark_meshes.py:147-149` and `scripts/gen_benchmark_meshes.py:366` point at that repo path, so a test appears to create a directory inside the repo **[suspect]**.

#### 2. Tracked spike artefacts (`git ls-files data | grep spike`)

| File | Asserts | Holds up? |
|---|---|---|
| `data/spike_0_6c/PASS`, `sub_1.PASS` (empty) | Tier-1 cfg has Mach 1e-9 + PRESS_EQ_ONE and SU2 once wrote >= 1 history row | Certifies presence of the faulty setting; says nothing about physics |
| `data/spike_0_6c/results.json`, `sub_1_result.json` | Same; `cfg_path` is `/content/...` (Colab), 1000 outer steps from a history file | As above |
| `data/spike_0_6d/PASS`, `sub_2.PASS` (empty) | Added-mass coefficient agrees between 2 Hz and 4 Hz within 25 % (2.5 % measured) | True as stated, but the same file shows the value is 1.1e12 times the analytic one |
| `data/spike_0_6d/results.json`, `sub_2_result.json` | Same; `sub_06d_1: null`, `sub_06d_3: null` (symmetry/magnitude and incompressible cross-check were never recorded) | The two advisory checks that could have exposed the scale were not run or not kept |

Untracked on disk: `data/spike_0_6c/sub_1.FAIL` (13 May) beside `sub_1.PASS` (29 May). The script removes the opposite marker when it writes one (`run_spike_0_6c_1.py:194-202`), so the PASS was copied in from Colab, not produced in this directory. No PASS marker or results exist for spikes 0.1–0.6, 0.6a/b, 0.7a/b/c (`data/spike_0_7b`, `0_7c` empty; `0_7a` holds 13 untracked shim-design folders).

#### 3. Scripts

Common to all: `main(argv)` entry point, argparse, no imports inside functions. Default outputs sit under `<repo>/data/...`, are written with `write_text` (unconditional overwrite) and none goes to Drive or `print_ready/`.

| Script | Lines | Does | `--help` | Test file (tests) | Thin or logic | Import placement | V1 tie | Default output / overwrite | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| `run_spike_0_1.py` | 257 | Launches Fusion 360 headless, polls for a marker JSON | OK | **none** | Logic in script (discovery, launch, poll); no package code | top | Fusion as generator (superseded by CadQuery) | `data/meshes/spike_0_1/`; deletes stale markers (`:144-149`); starts an external app unless `--dry-run` | V1-only |
| `spike_0_2_analyze.py` | 214 | Torsional-pendulum inertia from period CSVs: I = kappa (T/2pi)^2 | OK | `test_spike_0_2_analyze.py` (14) | CSV readers in script; maths in `physical/inertia.py` | top | none (measurement) | `data/spike_0_2/results.json`, overwrites | keep (review spike S4 needs pendulum timing) |
| `run_spike_0_3_baseline.py` | 253 | IMU + 9-point anemometer grid to J_fan_proxy / W_cycle | OK | `test_run_spike_0_3_baseline.py` (13) | Mostly thin; `main` ~90 lines | top | 2 Hz / 0.7 rad / 8.8 rad/s kinematics lock; proxy is mass flow labelled N (finding 6); push-only W_cycle | `data/spike_0_3/baseline.json`, overwrites | keep after the unit fix and after the stroke is re-measured |
| `run_spike_0_4.py` | 518 | Click-feature clearance, cycle life, force balance from bench CSVs | OK | `test_run_spike_0_4.py` (17) | **Logic in script**: 6 CSV readers/parsers (`:97-217`), `main` 127 lines | top | click feature (boss detent ruled infeasible, PR #73) | `data/spike_0_4/results.json`, overwrites | V1-only |
| `run_spike_0_5.py` | 266 | Coefficient of variation of mass, dimensions, deflection, J proxy over 3 printed blades | OK | `test_run_spike_0_5.py` (10) | CSV reader in script (`:104-167`); stats in `physical/fab_noise.py` | top | 5 % CV gate | `data/spike_0_5/results.json`, overwrites | keep (duplicate-build spread is a roadmap kill criterion) |
| `run_spike_0_6.py` | 342 | Aggregates Colab compute-budget CSV + 0.6a/0.6b rows | OK | `test_run_spike_0_6.py` (7) | CSV readers in script (`:64-200`) | top | Colab tier budget, 500K-cell Tier-1 | `data/spike_0_6/results.json`, overwrites | V1-only |
| `run_spike_0_6a.py` | 145 | Meant to time CadQuery → Gmsh → SU2 2D → j_fan; all stages are placeholders | OK | `test_run_spike_0_6a.py` (6) | Stub | top | 2D steady objective | `data/spike_0_6/06a.csv` (dry-run writes J = 0.0) | dead |
| `run_spike_0_6b.py` | 174 | Meant to check a FEniCSx cantilever against PL^3/3EI; solver raises `NotImplementedError` | OK | `test_run_spike_0_6b.py` (6) | Stub; re-declares `E_PETG_PA`, b, h, L, P (`:39-43`) | top | PETG E = 1300 MPa | `data/spike_0_6/06b.csv` (dry-run writes the analytic value as "measured") | dead |
| `run_spike_0_6c.py` | 179 | Aggregates 0.6c.1 into the Phase-4 launch marker | OK | `test_run_spike_0_6c.py` (12, shared) | Thin | top | Mach 1e-9 lock | **`data/spike_0_6c/results.json` + PASS/FAIL — default run overwrites the tracked files and unlinks the opposite marker (`:93-100`)** | V1-only |
| `run_spike_0_6c_1.py` | 357 | Renders the Tier-1 cfg, checks Mach 1e-9 + dimensionalisation, counts outer steps (history CSV, log, or one SU2 step) | OK | **no own file**; covered inside `test_run_spike_0_6c.py` | **Logic in script**: history counting, fake-log synthesis, SU2 subprocess (`:83-180`) | top | Mach 1e-9 / `FREESTREAM_PRESS_EQ_ONE` template | **tracked `sub_1_result.json` + `sub_1.PASS`; overwrites**; may run `SU2_CFD` for one step if on PATH and a probe mesh is given | V1-only |
| `run_spike_0_6d.py` | 247 | Aggregates 0.6d.1/2/3; marker from 0.6d.2 only | OK | `test_run_spike_0_6d.py` (8) | Thin (JSON loaders) | top | same | **tracked `results.json` + PASS; overwrites, unlinks opposite marker (`:132-139`)** | V1-only |
| `run_spike_0_6d_1.py` | 181 | Force symmetry (< 5 % mean/peak) and magnitude within one decade of m w^2 r | OK | `test_run_spike_0_6d_1.py` (5) | Thin | top | same; advisory, result never recorded | `data/spike_0_6d/sub_1_result.json` + marker | V1-only |
| `run_spike_0_6d_2.py` | 211 | Fourier-projects the moment trace at two frequencies; compares recovered added-mass coefficient | OK | `test_run_spike_0_6d_2.py` (6) | Thin; bare `1.225` default (`:82`) | top | same; the gate of finding 1 | **tracked `sub_2_result.json` + `sub_2.PASS`; overwrites** | V1-only (the projection maths in `spike_0_6d.py` is reusable for a real added-mass known-answer test once the closed form gates) |
| `run_spike_0_6d_3.py` | 136 | Compressible Mach 1e-9 against `INC_NAVIER_STOKES`, +/-20 % | OK | `test_run_spike_0_6d_3.py` (3) | Thin | top | same; advisory, never recorded | `data/spike_0_6d/sub_3_result.json` | V1-only (the comparison itself is the right idea for the solver spike) |
| `run_spike_0_7.py` | 21 | Scaffold, prints nothing useful | OK | **none** | empty | top | — | none | dead |
| `run_spike_0_7a.py` | 491 | Random + adversarial parameter sets through a bounding-box shim "generator" and checks | OK | `test_run_spike_0_7a.py` (7 functions, 9 collected) | **~250 lines of logic in script** (`shim_generator_fn`, `shim_manuf_fn`, `shim_click_check_fn`, `shim_rib_check_fn`, `:94-340`); re-declares rib/click dimensions (`:80-88`). `tests/test_geometry/test_click_feature_preservation.py:37` and `test_panel_mask.py:36` import this script | top | louvers, TPMS, click footprint, panel-pivot rib box: none exist in the 33-knob codec | `data/spike_0_7a/<hash>/` + `results.json`, overwrites | V1-only (dead in effect) |
| `run_spike_0_7b.py` | 434 | Times a numpy RBF GP fit, runs a synthetic architecture bandit and a trust-region state machine | OK | `test_run_spike_0_7b.py` (3) | **~190 lines of logic in script** (`_fit_gp_numpy`, `_run_architecture_bandit`, `_run_turbo_tr_state_machine`, `:65-250`) | top | architecture bandit (d = 37–46), retired by fixed 12-blade architecture | `data/spike_0_7b/results.json`, overwrites | V1-only |
| `run_spike_0_7c.py` | 264 | Compares Sobol and BO ledgers at 30/100/300 h budgets | OK | `test_run_spike_0_7c.py` (10, shared) | Thin | top | multi-tier compute budgets; never run on real ledgers (no results on disk) | `data/spike_0_7c/results.json`, overwrites | V1-only |
| `run_spike_0_7c_seed.py` | 178 | Writes 50 Sobol records scored by a synthetic function | OK | **none** | `_evaluate` is a stub with invented wall-times (`:68-93`) | **imports after code, `# noqa: E402` (`:47-48`)** | "also serve as the Phase 4 GP initialisation set" (docstring) with synthetic values | `data/phase0/sobol_seed/results.jsonl`, **appends** | dead |
| `run_spike_0_7c_smoke.py` | 318 | Fabricates Sobol and BO ledgers built so that BO wins, then runs 0.7c | OK | **no own file**; one test in `test_run_spike_0_7c.py:29` | Synthetic generators in script (`:58-142`) | **`sys.path.insert` then imports, `# noqa: E402` (`:44-50`)**; imports another script | same | temp dir by default; unlinks its own ledgers | V1-only |

Verdict counts: keep 3, V1-only 13, dead 4. No test file: `run_spike_0_1`, `run_spike_0_7`, `run_spike_0_7c_seed` (and `0_6c_1`, `0_7c_smoke` only through a sibling's test file).

##### Package spike modules

| Module | Lines | Importers (src / scripts / tests) | Status |
|---|---|---|---|
| `fanopt/cfd/spike_0_6c.py` | 225 | `cfd/spike_0_6d.py:49` (for `MACH_UNSTEADY_LOCK`); `run_spike_0_6c.py`, `run_spike_0_6c_1.py`; `tests/test_cfd/test_spike_0_6c.py` | Phase-0 gate only. Re-declares the Mach lock outside `cfd/configs.py` (`:55`) |
| `fanopt/cfd/spike_0_6d.py` | 577 | `run_spike_0_6d*.py`; `tests/test_cfd/test_spike_0_6d.py` | Phase-0 gate only |
| `fanopt/bo/spike_0_7b.py` | 358 | `run_spike_0_7b.py`, `0_7c_seed`, `0_7c_smoke`; `tests/test_bo/test_spike_0_7b.py` | Phase-0 gate only |
| `fanopt/bo/spike_0_7c.py` | 367 | `run_spike_0_7c*.py`; `tests/test_bo/test_spike_0_7c.py` | Phase-0 gate only |
| `fanopt/geometry/spike_0_7a.py` | 633 | `run_spike_0_7a.py`; `tests/test_geometry/test_spike_0_7a.py`, `test_click_feature_preservation.py`, `test_panel_mask.py` | Phase-0 gate only; own `SCHEMA_BOUNDS` (`:111`) and re-declared `HUB_RADIUS_M`, `L_BLADE_M` (`:81-85`) separate from `geometry/schema.py` |

No non-spike module in `src/fanopt` imports any of them (grep of `import` lines). 2,160 lines of package code and about 5,500 lines of scripts serve only Phase-0 gates.

##### What CLAUDE.md 7.5 implies

Under 7.5 a spike lives in `spikes/<yyyy-mm>-<slug>/`, never edits `src/`, `scripts/`, `configs/` or `tests/`, and is exempt from the test rules. These Phase-0 spikes predate that rule and break it in every respect: code in `src/fanopt` and `scripts/`, about 130 tests in `tests/test_scripts/` plus five module test files, and markers tracked in `data/`. Consequences: (a) their tests count toward the "2,000 passing" figure and toward package coverage while protecting no reusable behaviour; (b) moving or deleting them is a test deletion under 5.4 point 4 and needs to be listed for the operator; (c) the tracked PASS markers should stop being read as evidence — `launch_phase4.py` still treats them as the launch gate.

#### 4. Test files

Classes: (i) known-answer from outside the code, (ii) property, (iii) pinned behaviour (exit codes, schema keys, marker files, thresholds the code defines), (iv) mocks project internals, (v) audit/doc gate, (vi) code that is dead or V1-only. (vi) overlaps the others and is given as a yes/no. Counts are test functions; bodies were read for 0.3, 0.6a, 0.6b, 0.6c, 0.6d_1, 0.6d_2, 0.7a, 0.7b, and classified from names plus sampled bodies for the rest.

| Test file | Script | Tests | (i) | (ii) | (iii) | (iv) | (vi) | Dominant | Would not catch |
|---|---|---|---|---|---|---|---|---|---|
| `test_spike_0_2_analyze.py` | `spike_0_2_analyze` | 14 | 2 | 0 | 12 | 0 | no | iii | Wrong kappa calibration; expected I recomputed with the same formula in a test helper |
| `test_run_spike_0_3_baseline.py` | `run_spike_0_3_baseline` | 13 | 1 (W = 2 I w^2 for SHM, 2 %) | 1 | 11 | 0 | partly | iii | The proxy's units: `:103` asserts rho·v·A, mirroring the code |
| `test_run_spike_0_4.py` | `run_spike_0_4` | 17 | 0 | 0 | 17 | 0 | yes | iii | Whether the click gate thresholds mean anything physically |
| `test_run_spike_0_5.py` | `run_spike_0_5` | 10 | 0 | 0 | 10 | 0 | no | iii | CV arithmetic is tested elsewhere (`physical/fab_noise`); here only exit codes |
| `test_run_spike_0_6.py` | `run_spike_0_6` | 7 | 0 | 0 | 7 | 0 | yes | iii | That 0.6a/0.6b inputs are hand-typed CSV rows from stubs |
| `test_run_spike_0_6a.py` | `run_spike_0_6a` | 6 | 0 | 0 | 4 | 2 (`patch.object(cli, "_su2_available")`) | yes | iii | Anything: the script is a placeholder; `:39-43` asserts the string "0.0" appears |
| `test_run_spike_0_6b.py` | `run_spike_0_6b` | 6 | 1 (I = b h^3/12, same expression) | 0 | 3 | 2 (`patch.object(cli, "_fenicsx_available")`) | yes | iii | Any FEA error: no solver exists; `:50` asserts it raises `NotImplementedError` |
| `test_run_spike_0_6c.py` | `run_spike_0_6c`, `0_6c_1` | 12 | 0 | 0 | 12 | 0 | yes | iii | Wrong fluid state; `:59` and others assert `mach_unsteady_lock == 1e-9` |
| `test_run_spike_0_6d.py` | `run_spike_0_6d` | 8 | 0 | 0 | 8 | 0 | yes | iii | `:111` pins that the advisory checks are ignored by the gate |
| `test_run_spike_0_6d_1.py` | `run_spike_0_6d_1` | 5 | 0 | 2 | 3 | 0 | yes | iii | Real solver output; input is a hand-made sine; pins `mach_unsteady_lock == 1e-9` (`:61`) |
| `test_run_spike_0_6d_2.py` | `run_spike_0_6d_2` | 6 | 0 | 3 (synthetic I_a = 0.037 recovered to 1 %) | 3 | 0 | yes | ii/iii | A coefficient wrong by a constant factor; no test asserts the closed-form comparison fails the run |
| `test_run_spike_0_6d_3.py` | `run_spike_0_6d_3` | 3 | 0 | 0 | 3 | 0 | yes | iii | — |
| `test_run_spike_0_7a.py` | `run_spike_0_7a` | 7 (9 collected) | 0 | 2 | 5 | 0 | yes | iii | Anything about real geometry: runs the bbox shim; `:36` accepts exit 0 or 1 |
| `test_run_spike_0_7b.py` | `run_spike_0_7b` | 3 | 0 | 0 | 3 | 0 | yes | iii | BoTorch behaviour: backend pinned to `numpy_rbf` (`:62`) |
| `test_run_spike_0_7c.py` | `run_spike_0_7c`, `0_7c_smoke` | 10 | 0 | 0 | 10 | 0 | yes | iii | Whether BO beats Sobol on a real objective: ledgers are fabricated to win |
| **Total** | | **127** | **4** | **8** | **111** | **4** | 12 of 15 files | | |

Skips / xfails: **none** in these 15 files (grep hits for "skip" are the words "skipped"/`--skip-adversarial`). Marks: none.

Files outside `tests/` that these tests depend on: the scripts themselves via `tests/test_scripts/conftest.py:13-17` (`sys.path` insert); `test_run_spike_0_6c.py:31` renders `configs/su2/fan3d_unsteady.cfg.j2` through the script default (moving or correcting the template's Mach value breaks it); string assertions `spec_reference.startswith("docs/plan_R11.md")` in `test_spike_0_2_analyze.py:87`, `test_run_spike_0_4.py:120`, `test_run_spike_0_5.py:94`, `test_run_spike_0_6.py:89`, `test_run_spike_0_6c.py:58`, `test_run_spike_0_7a.py:43` (a literal, the document is not opened). No network, Drive or home-directory access. `test_run_spike_0_6c.py:31` accepts `rc in (0, 1)` depending on whether `SU2_CFD` is on PATH and, if it is, the script could attempt a real one-step run only when a probe mesh is given (none is, so no solver starts) **[read]**.

#### 5. Most misleading tests in this slice

1. `tests/test_scripts/test_run_spike_0_6d_2.py::test_sub_2_passes_when_two_frequencies_consistent` (`:34`) and `test_run_spike_0_6d.py::test_aggregator_gate_ignores_advisory_sub_1_and_sub_3` (`:111`). Together they pin the redesigned gate: pass when two runs agree with each other, and explicitly ignore the comparison with the analytic value and with the incompressible solver. This is the test-level record of how a 10^12 error was allowed through.
2. `tests/test_scripts/test_run_spike_0_6c.py::test_sub_1_passes_with_history_csv_evidence` (`:85`). A five-row hand-written CSV is accepted as proof that "SU2 completed outer steps with the locked numerics"; the assertion set pins `mach_unsteady_lock == 1e-9` as the thing to preserve.
3. `tests/test_scripts/test_run_spike_0_6b.py::test_real_solver_raises_not_implemented` (`:50`) with `test_dry_run_writes_analytic_placeholder` (`:28`). The FEA "known-answer" spike has a passing test file whose content is that the solver does not exist and that dry-run writes the analytic value into the "measured" column.
4. `tests/test_scripts/test_run_spike_0_3_baseline.py::test_runner_end_to_end` (`:97`). Reads as a physics check with `pytest.approx(..., rel=1e-9)`, but the expected value is the code's own formula, and that formula gives kg/s under a name ending `_N`.

#### 6. What must happen before reuse (this slice)

- Stop treating `data/spike_0_6c/PASS` and `data/spike_0_6d/PASS` as evidence; record that 0.6d's own result file shows the 1.1e12 discrepancy.
- Do not carry `cfd/spike_0_6c.py`, `cfd/spike_0_6d.py` gate logic or `MACH_UNSTEADY_LOCK` forward. The Fourier projection and the closed-form plate added-mass in `spike_0_6d.py:323-420` are worth keeping only with the closed form made the gating assertion (known-answer test: recovered I_a within a stated factor of pi rho b^4 (1/8 + a^2) at rho = 1.2 kg/m3).
- The incompressible cross-check (0.6d.3) and symmetry/magnitude check (0.6d.1) were never recorded; the new solver spike should run both as gates.
- Tests that would change under 5.4 if this code is retired or corrected: all 15 files above (127 functions) plus the five module test files; those pinning Mach 1e-9 specifically are `test_run_spike_0_6c.py` (`:59` and the cfg-field assertions) and `test_run_spike_0_6d_1.py:61`.
- Fix or drop before reuse: the `J_fan_proxy_N` units (finding 6); the scripts whose defaults overwrite tracked files (0.6c, 0.6c.1, 0.6d, 0.6d.2).

---

## Appendix F — notebooks

### C. Notebooks (`notebooks/`, 22 `.ipynb` + `README.md`)

Method: every notebook parsed as JSON and its code cells walked with `ast` (no notebook executed).
Every `from fanopt.X import Y` was resolved against the installed package with `importlib`
(verified by running). Script calls were checked against `scripts/` and against the `run(...)`
signatures (verified by reading). Branch names checked with `git branch -a`. Parsing tools and
dumps: `/private/tmp/claude-501/-Users-gclinger-Projects-fan-optimization/30658b6c-b719-4407-b793-a6805e2e67a3/scratchpad/vet6/nbtool/`.

No test covers any notebook: `grep -rl "ipynb\|nbformat" tests/` returns nothing. Nothing checks that
a notebook's imports resolve, which is how three of them came to import modules that no longer exist.

#### 1. Findings that matter for reuse

Verified by running (import resolution) or by `ls`/`git branch -a`:

1. **Three notebooks are broken against `main`.**
   - `aero_objective_walkthrough.ipynb` cell 2 imports `fanopt.cfd.blade_slice` and
     `fanopt.cfd.blade_aero`; neither module exists. Cell 4 calls
     `BladeParams(blade_count=10, rib_bow_mid_m=..., panel_thickness_nom_m=...)`; those are not
     constructor fields (`src/fanopt/geometry/blade.py:209-216`) and 10 blades contradicts ADR-0005.
     `notebooks/README.md` lists it under "V1 pipeline (current)" as the explainer of the **3D**
     objective; it is the retired 2D-slice explainer and its axis label says "net momentum flux".
   - `colab_phase4_aero_campaign.ipynb` cell 8: `from run_phase4_aero import run`;
     `scripts/run_phase4_aero.py` does not exist.
   - `colab_phase2a_baseline_cfd.ipynb` cell 11 points the operator at `scripts/run_phase2_to.py`,
     which does not exist (comment only; the cells themselves resolve).
2. **Three notebooks clone a branch that no longer exists.** `colab_phase4_aero_campaign` (cell 2),
   `colab_phase5_bakeoff` (cell 2) and `render_top_blades` (cell 2) set
   `BRANCH = "blade-redesign-aero-first"`; `git branch -a` shows no such branch locally or on origin.
   On Colab the clone fails at the first cell.
3. **Every campaign notebook runs unpinned code on an unpinned environment.** All Colab notebooks
   `git clone -b main` (or pull) at run time, then `pip install` with no version pins (`gmsh`,
   `cadquery`, `botorch`, `scikit-fem`, `plotly`, `-e .[bo]` with `>=` floors). No notebook records
   the commit hash, the package versions or the SU2 build next to its results. Only SU2 is pinned
   (v8.0.1 prebuilt `linux64.zip` from the SU2 GitHub releases, cached on Drive by five notebooks;
   two spike notebooks fall back to a source build of the same tag). The V1 ledger therefore cannot be
   tied to a code version from the notebooks.
4. **The V1 campaign notebooks all drive the template with the known reference-state fault.**
   `colab_stage2_probe`, `colab_stage3_campaign`, `colab_stage3c_verify`, `colab_phase5_bakeoff`,
   `colab_phase5_verify` reach `render_unsteady_cfg` → `configs/su2/fan3d_unsteady.cfg.j2`
   (`MACH_NUMBER= 1e-9`, `REF_DIMENSIONALIZATION= FREESTREAM_PRESS_EQ_ONE`, `CONV_STARTITER= 10`,
   `CONV_RESIDUAL_MINVAL= -8`, lines 52-57 and 115-116) through `fanopt.cfd.phase5` /
   `fanopt.cfd.blade_verify`. `colab_phase4_runner`, `colab_phase3_correlation` and (if it ran)
   `colab_phase4_aero_campaign` use `slice_unsteady.cfg.j2`, which has the same four lines (21-25,
   80-81). `colab_spike_0_6d` uses `thin_plate_2d_pitching.cfg.j2`, same lines (45-50, 101-102); that
   spike is the "PASSED" gate the campaign was launched on. None of these notebooks prints or checks
   the free-stream density SU2 reports or the inner-iteration count reached.
5. **The fidelity knobs of the campaign live in notebook cells, not in code or config.**
   `colab_stage3_campaign` cell 5 sets `N_CYCLES = 3`, `INNER_ITER = 30`; `colab_stage2_probe` cell 7
   defines COARSE (3 cycles, 30 inner) and FINE (5, 60) and the eight probe shapes inline;
   `colab_stage4_blade_to` cell 6 sets mesh size, skin thickness, tip-deflection limit and stress
   safety factor. These are decisions that exist only as notebook literals.
6. **Notebooks patch a module global.** `blade_cad.N_RADIAL_SECTIONS = 40` is assigned in
   `colab_stage2_probe` (cell 5), `colab_stage3_campaign` (cells 14, 28), `colab_stage3c_verify`
   (cells 12, 16) and `colab_phase5_bakeoff` (cell 5). The package default is now 40
   (`src/fanopt/geometry/blade_cad.py:65`), so today the assignment is a no-op, but it is a hidden
   global (CLAUDE.md 4.5) and the two comments cite different ADRs for it (ADR-0004 and ADR-0003).
7. **Stage 3.C output folder and Stage 4 input folder disagree.** `colab_stage3c_verify` cell 8
   writes `verification.json` to `<Drive>/fanopt/phase5_verify_blade`; `colab_stage4_blade_to` cell 6,
   `colab_stage4_rescreen` cell 6 and `colab_fan_review` cell 6 read it from
   `<Drive>/fanopt/stage3_verify_blade`. Run as written, Stage 4 stops on its own assert. The folder
   was presumably renamed by hand on Drive (suspected, not verifiable from the repo).
8. **Destructive or shared-location writes.**
   - `colab_spike_0_6d` cell 16: `shutil.rmtree(run_dir)` on a Drive folder when `RERUN_*` is true.
   - `colab_spike_0_6c` cell 22 and `colab_spike_0_6d` cell 22 commit PASS markers and **push to
     `main`** from the notebook.
   - `colab_fan_review` cell 10 writes an STL into the Drive `stage4_blade_to` folder; the name
     carries rank, design and clearance but no version, so a re-run overwrites it.
   - `colab_stage3_campaign` cell 28 writes STEP files to `<Drive>/campaign_trapezoid/step_exports`
     (fixed names, overwritten on re-run); cell 9 creates and takes over `session_N.lock` files.
   - All result JSONs on Drive (`results.json`, `verification.json`) are rewritten in place.

Credentials (presence only, no values read out):

- No literal token, key or password in any notebook (regex scan for GitHub, Google and generic key
  shapes: no hit).
- `colab_spike_0_6c` cell 22 and `colab_spike_0_6d` cell 22 read a Colab secret named `GITHUB_PAT`
  via `google.colab.userdata.get` and build a push URL with the token embedded. In `0_6c` the URL is
  passed to a `!git push` shell line, so the token can appear in the cell output or the process list.
- The same two notebooks hard-code a GitHub user name and a personal e-mail address literal in cell 2
  (`colab_spike_0_6c` line 17, `colab_spike_0_6d` line 18), used for `git config`.
- `drive.mount(...)` (interactive Google auth) in 17 notebooks.

Rule violations (CLAUDE.md 4.1 and 6):

- **No notebook has a single consolidated import cell.** Imports are spread over 3 to 9 cells in
  every notebook with code. Imports below code inside a cell: `colab_naca_benchmark` cell 10
  (`import numpy` at line 9), `colab_phase5_bakeoff` cell 11 (`from collections import Counter`,
  line 16), `physical_results` cell 2 (lines 11 and 13, after a `sys.path` loop).
- **Conditional import** `from google.colab import drive` inside `if IN_COLAB:` in 15 notebooks.
  4.1 says to import the platform module unconditionally and let it fail off-platform; only the two
  spike notebooks do that.
- **Scripts imported as modules** by putting `scripts/` on `sys.path` (`import run_phase4_bo as
  script`, `import run_blade_campaign_distributed`, etc.) in 9 notebooks. 4.2 says scripts are not an
  importable package; the notebooks depend on script-internal `run(...)` functions.
- **Logic beyond orchestration** (functions over about 10 lines, or more than about 50 lines of
  non-plot logic):
  - `colab_spike_0_6c` cell 10: SU2 installer, six functions, about 90 lines
    (`_try_binary_release` 39, `_try_source_build` 18, `_restore_exec_bits` 13).
  - `colab_spike_0_6d` cell 10: a second, slightly different copy of the same installer
    (`_try_binary_release` 31, `_try_source_build` 24); cell 16: `_run_su2_at`, about 60 lines, which
    renders the config, deletes the run folder, launches SU2 and polls it.
  - `colab_spike_0_6c` cell 16: derives the benchmark's physical case inline (velocity from Reynolds
    number, frequency from reduced frequency, Mach from `sqrt(1.4 * 287.05 * 300.0)`,
    `KINEMATIC_VISC_M2_PER_S = 1.5e-5`), bare physical constants in a notebook.
  - `colab_stage2_probe` cells 7 and 9: the probe design set and a process-pool runner with resume.
  - `colab_stage3_campaign` cell 9: ledger dimension check, duplicate-folder check and session lock
    with stale-lock takeover (about 25 lines); cells 14 and 28: argv assembly, ledger de-duplication.
  - `colab_phase5_bakeoff` cells 9 and 13: checkpoint/resume and re-ranking logic.
  - `colab_stage3c_verify` cell 16, `render_top_blades` cell 6: hand-joins ledger rows to
    verification rows by splitting the design name on `_`.
  - The SU2 download block is copy-pasted in 10 notebooks in three variants.
- `colab_spike_0_6d` cell 14 passes hard-coded `mass 0.05 kg`, `r_cm 0.25 m`, `omega 12.5664` as the
  inputs to a "dimensional check"; cell 16 hard-codes `THETA_MAX = 0.6981`, `OMEGA_F1 = 12.5664`
  instead of importing the locked constants (4.3).

Other:

- `colab_phase2a_baseline_cfd` cell 3 is a stray `print(4124)`.
- Stored outputs: `colab_phase3_correlation` (4 executed cells, 34 KB, one PNG) and
  `learn_self_intersection` (5 executed cells, 251 KB, two PNGs). All others are stripped.
- `physical_results` needs `data/phase6_recommend/recommended.json` and `data/phase6_measurements/`;
  neither exists, so cell 4 asserts. Its last plot is titled "J_fan calibration" and compares the
  predicted 3D `J_fan` with an anemometer proxy by rank, which Finding 1 of the review makes moot.
- `colab_phase4_runner` cell 2's error text names a machine-specific interpreter path.

#### 2. One row per notebook

Columns: size on disk; code lines (non-blank, non-comment) / functions defined (longest);
L = logic beyond orchestration; I = import-rule violations (S = imports split over several cells,
C = conditional `google.colab` import, B = import below code, P = scripts imported via `sys.path`).
Hard-coded paths: D = `/content/drive/MyDrive/...`, R = `/content/fan-optimization`,
U = `/content/su2`, H = `~/su2-local/extracted/bin`. Verdict: keep / V1-only / dead.

| Notebook | Size | Purpose | Code lines / defs | L | I | Paths | Credential presence | Install pins | Calls (broken flagged) | Tied to V1 decision | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `aero_objective_walkthrough` | 11 KB | Explainer of the 2D-slice `J_fan` on three shapes | 56 / 1 (4) | no | S | relative `aero_objective_runs` | none | none (local) | **BROKEN:** `fanopt.cfd.blade_slice`, `fanopt.cfd.blade_aero` missing; `BladeParams` kwargs invalid; `cfd.phase3.find_su2`, `cfd.parsers.parse_su2_unsteady_force_series` | 2D slice objective, 10 blades | dead (README wrongly lists it as current) |
| `colab_fan_review` | 15 KB | Carved density field → STL → folded/deployed 12-blade render | 110 / 1 (9) | mild (mass and fold arithmetic in cell 8) | S, C | D, R | Drive mount | apt + pip unpinned; clones `main` | `cfd.blade_verify.top_verified_designs`; `geometry.to_stl`, `blade`, `blade_cad.fold_penetration_m`, `carved_blade_with_boss`, `fan_seal.deployed_gap_range_m`, `fan_pose.pose_fan`, `schema.RHO_PETG_KG_PER_M3` | V1 print path; PETG density; 12 blades; ranks by fine `J_fan` | V1-only (geometry calls reusable; writes STL to Drive, overwrites) |
| `colab_naca_benchmark` | 12 KB | Oscillating NACA 0012 benchmark run and plot | 148 / 0 | no | S, C, B | D, R, U, H | Drive mount | SU2 8.0.1 pinned; pip unpinned | `cfd.airfoil_mesh.AirfoilMeshParams`, `cfd.naca_benchmark.BenchmarkConfig/run_benchmark/pitch_angle_series`, `cfd.parsers` | Spike 0.6c.2 (deferred, never a gate) | keep as the only free-stream known-answer case, after review of its reference data |
| `colab_phase2a_baseline_cfd` | 6 KB | 2D steady baseline load for the retired 2D rib TO | 60 / 1 (8) | no | S, P | R, U | none | SU2 8.0.1; pip unpinned | `scripts/run_phase2a_baseline_cfd.py` (`prepare_baseline_case(n_blades=5)`, `extract_baseline_load`); **mentions missing `scripts/run_phase2_to.py`**; stray `print(4124)` | retired 2D rib TO, 5 blades | dead |
| `colab_phase3_correlation` | 44 KB | Steady vs unsteady 2D-slice correlation gate | 85 / 0 | no | S, P | R, U, H | none | SU2 8.0.1; pip unpinned | `scripts/run_phase3_correlation.py::run`, `cfd.phase3.sweep_designs` | 2D slice objective (superseded by ADR-0004); stored output | dead |
| `colab_phase4_aero_campaign` | 19 KB | First aero-first BO campaign on the 2D slice | 116 / 0 | config literals | S, C, P | D, R, U, `/content/phase4_scratch` | Drive mount | SU2 8.0.1; pip unpinned; **branch gone** | **BROKEN:** `run_phase4_aero` script missing; `bo.blade_campaign.CampaignConfig/pareto_designs`, `geometry.blade_viz.blade_surface_xyz`, `cfd.phase3.find_su2` | 2D slice objective, variable blade count | dead |
| `colab_phase4_runner` | 12 KB | V1-slim 2D-slice multi-objective BO (35-var codec) | 129 / 0 | config literals | S, C, P | D, R, U, H | Drive mount | SU2 8.0.1; pip unpinned | `scripts/run_phase4_bo.py::run`, `bo.objective.PRODUCTION_EVAL_CFG`, `bo.orchestration.CampaignConfig` | 2D slice, old codec, `I_wrist` objective | dead |
| `colab_phase5_bakeoff` | 13 KB | 3D verify and tiebreak of the 2D-campaign winners | 133 / 3 (4) | yes (checkpoint, re-rank) | S, C, B | D, R, U | Drive mount | SU2 8.0.1; pip unpinned; **branch gone** | `cfd.blade_verify.verify_blades`, `cfd.phase5.VerifyConfig`, `utils.ledger.design_hash`; patches `blade_cad.N_RADIAL_SECTIONS` | 2D winners; faulty 3D template | dead |
| `colab_phase5_verify` | 11 KB | 3D verification of the old-codec Pareto set | 131 / 0 | no | S, C, P | D, R, U, H | Drive mount | SU2 8.0.1; pip unpinned | `scripts/run_phase5_verify.py::run`, `cfd.mesh.VolumeMeshParams`, `cfd.phase5.VerifyConfig` | old codec; faulty 3D template | dead |
| `colab_spike_0_6c` | 27 KB | Spike 0.6c: config sanity + NACA benchmark; writes PASS marker | 277 / 6 (39) | **yes** (installer, physical case, SU2 poll loop) | S, uses `!` shell | D (`MyDrive/fan-optimization`), R, U | reads Colab secret `GITHUB_PAT`; token in `!git push` URL; user name and e-mail literal | SU2 8.0.1 (binary or source build); pip unpinned | `cfd.configs.render_benchmark_cfg/render_unsteady_cfg`, `cfd.spike_0_6c.MACH_UNSTEADY_LOCK`; scripts `gen_benchmark_meshes`, `run_spike_0_6c_1`, `run_spike_0_6c`, `parse_su2_history_to_cycles`, `launch_phase4 --check` | Mach 1e-9 lock; Phase-4 launch gate; pushes to `main` | V1-only (history of the gate; do not rerun) |
| `colab_spike_0_6d` | 30 KB | Spike 0.6d: thin-plate two-frequency check; the sole Phase-4 gate | 399 / 6 (31) + `_run_su2_at` (~60) | **yes** | S, uses `!` shell | D, R, U | reads `GITHUB_PAT`; token in push URL; user name and e-mail literal | SU2 8.0.1; pip unpinned | `cfd.spike_0_6d.MACH_UNSTEADY_LOCK`, `compute_added_mass_moment_closed_form_2d_plate`, `compute_dimensional_envelope`; `cfd.configs.render_thin_plate_2d_pitching_cfg`; scripts `run_spike_0_6c_1`, `run_spike_0_6c`, `run_spike_0_6d_1/_2/_3`, `run_spike_0_6d`, `gen_benchmark_meshes`, `launch_phase4` | Mach 1e-9 template; gate that passed on the faulty reference state; `rmtree` on Drive; pushes to `main` | V1-only (evidence for why the gate did not catch the fault) |
| `colab_stage2_probe` | 12 KB | Coarse vs fine fidelity and shape-headroom probe (ADR-0004) | 124 / 2 (9) | **yes** (design set, pool runner) | S, C | D, R, U | Drive mount | SU2 8.0.1; pip unpinned | `bo.blade_objective_3d.whole_fan_j_fan`, `bo.redo_validation.headroom/ranking_agreement`, `cfd.blade_aero_3d.evaluate_blade_aero_3d`, `cfd.phase5.VerifyConfig`, `bo.blade_campaign.stage3_seed_designs`, `bo.blade_codec.decode` | ADR-0004; faulty 3D template; the review says its coarse/fine pair was the same mesh at the same iterations | V1-only |
| `colab_stage3_campaign` | 34 KB | Distributed cold-start BO campaign plus analysis plots | 290 / 0 | **yes** (preflight checks, lock, ledger joins) | S, C, P | D, R, U, `/content/cfd` | Drive mount | SU2 8.0.1; pip unpinned | `scripts/run_blade_campaign_distributed.py::main`; `bo.distributed_campaign.preflight_async_check/read_ledger`; `bo.campaign_analysis.*` (7 functions); `bo.blade_codec`; `geometry.blade_cad.blade_trimesh/export_blade_step` | the V1 campaign: `J_fan`, 12 blades, 33-knob codec, faulty template | V1-only (campaign machinery may be reused; the notebook must not be rerun on this solver, CLAUDE.md 7.4 point 6) |
| `colab_stage3c_verify` | 14 KB | Fine-tier re-verification of the campaign top 20; promotes 10 | 134 / 0 | some (ledger join, cell 16) | S, C, P | D, R, U | Drive mount | SU2 8.0.1; pip unpinned | `scripts/run_phase5_verify_blade.py::run`, `scripts/recommend_designs.py::main`; `cfd.phase5.FINE_CYCLES/FINE_INNER`, `cfd.blade_verify.top_designs_from_shards`, `bo.distributed_campaign.read_ledger` | V1 ranking; faulty template; output folder name disagrees with Stage 4 | V1-only |
| `colab_stage4_blade_to` | 13 KB | Per-design 3D SIMP on the top 10 (ADR-0007) | 113 / 0 | config literals; pass/fail relabel in cell 12 | S, C, P | D, R | Drive mount | pip unpinned (`gmsh`, `cadquery`, `scikit-fem`) | `scripts/run_phase2_blade_to.py::run`; `topopt.blade_topopt.DEFAULT_VOLFRAC_LADDER`; `cfd.blade_verify.top_verified_designs`; `geometry.schema.SIGMA_Y_PETG_Z_PA` | compliance-only TO, PETG yield, picks designs by V1 `J_fan` | V1-only (rewrite when the TO objective changes to inertia and held weight) |
| `colab_stage4_rescreen` | 12 KB | Re-screen saved TO fields (deflection, solid-only stress) | 104 / 0 | no | S, C, P | D, R | Drive mount | pip unpinned | `scripts/rescreen_blade_to.py::run`; `geometry.schema.SIGMA_Y_PETG_Z_PA` | as above | V1-only |
| `geometry_inspection` | 0.6 KB | Empty scaffold (one markdown cell, kernel `fanopt`) | 0 / 0 | – | – | – | none | – | none | original plan layout | dead |
| `learn_self_intersection` | 258 KB | Teaching note on self-intersecting geometry (pure numpy/matplotlib) | 24 / 2 (12) | no | none | none | none | none | no `fanopt` calls | Phase-5 failure explainer | keep as a teaching note, or move to docs; strip the 251 KB of stored output |
| `pareto_analysis` | 0.6 KB | Empty scaffold | 0 / 0 | – | – | – | none | – | none | original plan layout | dead |
| `physical_results` | 6 KB | Reduce bench measurements (IMU, anemometer, microphone) against predictions | 57 / 1 (12) | no | S, B, P | repo-relative `data/phase6_*` (both missing) | none | none (local) | `scripts/run_phase6_physical.py::run`; mentions `scripts/recommend_designs.py` | compares against predicted 3D `J_fan` | V1-only in this form; the only notebook on the measurement side, so rewrite for the new rig rather than reuse |
| `render_failed_blades` | 7 KB | Render passed/failed old-codec blades | 54 / 2 (13) | mild | S, C | D, R | Drive mount | pip unpinned | `bo.codec.decode`, `geometry.generator.BladeDesignParams`, `geometry.fields.Layer2Params`, `geometry.primitives.Layer3Primitive`, `bo.inertia.NEUTRAL_LAYER4`, `geometry.assembly_cad.make_vunit_blade` (all resolve) | old 35-var codec and V-unit blade | dead (keeps the old codec stack looking used) |
| `render_top_blades` | 11 KB | Render top blades of the meridian 2D campaign | 90 / 3 (10) | some (join logic, cell 6) | S, C | D, R | Drive mount | pip unpinned; **branch gone** | `geometry.blade.BladeParams`, `geometry.blade_cad.blade_trimesh`, `utils.ledger.design_hash` | 2D campaign winners | dead |

Counts: 22 notebooks. Dead = 11 (`aero_objective_walkthrough`, `colab_phase2a_baseline_cfd`, `colab_phase3_correlation`,
`colab_phase4_aero_campaign`, `colab_phase4_runner`, `colab_phase5_bakeoff`, `colab_phase5_verify`,
`geometry_inspection`, `pareto_analysis`, `render_failed_blades`, `render_top_blades`); V1-only = 9
(`colab_fan_review`, `colab_spike_0_6c`, `colab_spike_0_6d`, `colab_stage2_probe`,
`colab_stage3_campaign`, `colab_stage3c_verify`, `colab_stage4_blade_to`, `colab_stage4_rescreen`,
`physical_results`); keep with conditions = 2 (`colab_naca_benchmark`, `learn_self_intersection`).

#### 3. `notebooks/README.md` against the directory

- All 22 notebooks are listed; none missing, none listed that does not exist.
- Stale: `aero_objective_walkthrough` is under "V1 pipeline (current)" described as the 3D objective
  explainer; it is the broken 2D one (finding 1).
- Stale: says the notebooks are "thin orchestration ... all logic lives in `src/fanopt/`"; section 1
  lists the exceptions.
- Stale: the run guide for `colab_spike_0_6c` still tells the reader to edit a placeholder repo URL
  (the notebook now hard-codes the real one), describes cell 6 as the 6 to 12 h benchmark that was
  later deferred, and section 6 defines "PASS" as the Mach 1e-9 config parsing and launching one time
  step, with the NACA comparison "within ±15 %" that was never run as a gate.
- Its own caveat (section 7) already states the NACA reference numbers are hand-typed
  "representative ranges" in `src/fanopt/cfd/spike_0_6c.py`; that caveat was never closed.
- The "Superseded" section says the 2D results "are not a basis for the V1 designs"; after the
  2026-12-18 review the same note is needed on the Stage 2 to 3.C notebooks.

#### 4. What to do before any notebook is reused

1. Delete or archive the 11 dead notebooks; they import retired modules and keep the old codec,
   `bo.objective`, `bo.orchestration`, `cfd.phase3` and the 2D templates looking alive to a
   dead-code search.
2. Do not rerun any Stage 2 to 3.C notebook until the solver template passes the go/no-go spike.
3. Any notebook kept needs: one import cell; the SU2 installer and the session-lock/preflight logic
   moved into `src/fanopt/utils` with tests; fidelity and screening values imported from code, not
   typed in cells; the commit hash, `pip freeze` and SU2 version written next to every result;
   a printed check of the free-stream density and inner-iteration counts after the first solve.
4. Remove the push-to-`main` cells and the user name and e-mail literals from the two spike notebooks.
5. Add a test that parses every kept notebook and resolves its `fanopt` imports and script names
   (the check used for this report takes about two minutes).
6. Fix the `phase5_verify_blade` / `stage3_verify_blade` folder disagreement or record which name is
   on Drive.

---

## Appendix G — documents versus code, audit catalogue, configs, ADR index

### D — documents versus code (effective_spec, locks_index, retired-phrase gate, non-SU2 configs, ADR index)

Repo: `/Users/gclinger/Projects/fan-optimization`, branch `main`. Read-only. Method: `docs/effective_spec.yaml` loaded with PyYAML and compared programmatically with `fanopt.geometry.schema`, `fanopt.geometry.blade`, `fanopt.cfd.configs` (imported with `PYTHONPATH=src`); the rest by reading and `grep`. "Ran" = verified by executing a snippet; "read" = verified by reading.

#### 1. effective_spec.yaml / effective_spec.md / locks_index.md versus code constants

##### 1.0 Structural findings (read)

- `docs/effective_spec.yaml:3-13` and `docs/effective_spec.md:5-7` claim to be the "SINGLE SOURCE OF TRUTH … all production code, CI tests, SU2 templates … read from `effective_spec.yaml`", enforced by `tests/test_audit/test_effective_spec_consistency.py`. **That test does not exist** (`ls tests/test_audit` → only `test_audit_scope.py`, `test_no_stale_architecture_refs.py`), and **nothing in `src/`, `scripts/`, `tests/` or the notebooks reads the YAML** (grep for `effective_spec` returns zero hits in code). The file is unenforced prose. CLAUDE.md §3 says the opposite of the YAML's header (code constant wins).
- Of 18 test files the three documents name as "CI gates", **15 do not exist** (ran `find tests -name`): `test_bed_surface_locked.py`, `test_click_chamfer_face.py`, `test_click_z_contained.py`, `test_click_z_lap.py`, `test_effective_spec_consistency.py`, `test_jsonl_tier1_nullable.py`, `test_lever_arm_uses_wrist_to_tip.py`, `test_no_heteroscedastic.py`, `test_pitching_physical_motion.py`, `test_r_com_xz_projection.py`, `test_rib_bc_diagonal.py`, `test_rib_bottom_coplanar_panel_bottom.py`, `test_rib_code_matches_locks.py`, `test_rib_radial_extent.py`, `test_units_meters.py`. Existing: `test_no_stale_architecture_refs.py`, `test_steady_proxy_sign.py`, `test_unsteady_freestream_consistency.py`. `schema.py:195` also cites the missing `test_click_z_lap.py`.
- The YAML carries an ADR-0005 banner (`effective_spec.yaml:19-31`) listing five "live overrides", but the body below it was not updated, and the banner contradicts the file's own rule "ONLY currently-locked rules. No history" (line 6).
- `locks_index.md` sections B, C, D are "Scaffolding placeholder" (lines 293, 302, 314); section A's "Consumed by" lists are line numbers into `report-final.md`, not code.
- `docs/adr/README.md` topic row "Locked constants … unchanged by the pivot → locks_index.md" is false (see table).

##### 1.1 Mismatch table (ran unless marked)

"Newer" = which side the newest ADR / code comment supports. All ADR-0005 items: code is newer (ADR-0005, 2026-07-29).

| # | Item | Doc file:line | Doc value | Code file:line | Code value | Newer |
|---|---|---|---|---|---|---|
| 1 | Blade count | `effective_spec.yaml:39` (`n_blades`), `:53` (`n_panels_stacked`) | 10 | `geometry/blade.py:181` `BLADE_COUNT` | 12 (fixed) | code (ADR-0005). Banner line 25 says 12; body says 10 |
| 2 | Blade count, inside the code | — | — | `schema.py:234` `BLADE_COUNT_DEFAULT`=10, `:236` `BLADE_COUNTS`=(8,10,12) vs `blade.py:181` 12 | two live values | code duplicates itself; `schema` defaults feed `panel_tangential_outer_at_tip_m` (`schema.py:366`) |
| 3 | Blade-count set | `locks_index.md:192-195` (MED-10) | {8,10,12} bandit | `blade.py:181`; `configs/architecture_enumeration.yaml:17` still [8,10,12] | fixed 12 | code; locks_index entry not updated |
| 4 | Blade length | `effective_spec.yaml:40`, `:110` | 200 mm / 0.20 m | `blade.py:159` `RIB_TIP_RADIUS_M` | 0.220 m | code (ADR-0005). `schema.py:110` `L_BLADE_M`=0.200 kept as "LEGACY" and still drives `L_RIB_M`, `CLICK_FOOTPRINT_X_RANGE_M`, `MAX_R_COM_WRIST_M` docstring |
| 5 | Rib radial length | `locks_index.md:133` (C13) | 0.165 m | `schema.py:141` `L_RIB_M` | 0.165 (from legacy 0.200) | equal, but legacy only; live blade has no such rib (blade.py:162 calls it "retired 185 mm") |
| 6 | Rib base width | `effective_spec.yaml:63` | **12 mm** | `schema.py:149` `RIB_BASE_WIDTH_M` | **4 mm** | code; `locks_index.md:171-174` (H12) and CLAUDE.md §9 say 4 mm. YAML is wrong against its sibling doc |
| 7 | Rib thickness | `effective_spec.yaml:65`; `locks_index.md:133` | 2.0 mm fixed | `schema.py:155` 2.0 mm; live `blade.py:124` `RIB_THICKNESS_RANGE_M` | (2, 12) mm search range | code (2026-07-22 widening); no doc records the range |
| 8 | Panel thickness | `effective_spec.yaml:70-72` | [2.2, 3.8] mm | `schema.py:202,205` 2.2/3.8; live `blade.py:129` `PANEL_THICKNESS_NOM_RANGE_M` | (3, 10) mm | code; two ranges coexist in code |
| 9 | Panel control points | `effective_spec.yaml:73` | 3 knots | `schema.py:208` 3 (marked superseded), `schema.py:217,220` grid 3×6; live `blade.py:135,138` grid 4×3 | three parameterizations | code; docs know only the first |
| 10 | Spread angle | `effective_spec.yaml:81` | 120° | 12 × `schema.py:239` 13.3° | 159.6° | code; `locks_index.md:85` heading says "133.3°" (10 blades). ADR-0012/README(ADR) say strip glued at 144° |
| 11 | Folded stack | `effective_spec.yaml:83` | [22, 42] mm | `blade.py:151` `MAX_FOLDED_STACK_HEIGHT_M` | 90 mm | code (2026-07-22) |
| 12 | Fold/design clearance | `effective_spec.yaml:91` | 0.15–0.20 mm | `blade.py:148` `FOLD_CLEARANCE_M` | 0.4 mm | code; memory note says operator wants zero gap — undocumented |
| 13 | Blade type | `effective_spec.yaml:38`; `locks_index.md:234-246` (pie-slice `r·0.232` width) | V-unit, pie slice | `blade.py:187,191` trapezoid 12 mm root, 51 mm tip | trapezoid | code (ADR-0005) |
| 14 | Mass cap | `effective_spec.yaml:211` `m_total_max_kg` | **0.060 kg** | `schema.py:250` `MAX_TOTAL_MASS_KG` | **0.300 kg** | code. `effective_spec.md:158` "m_total < 60 g". Banner says 300 g. `locks_index.md:100` heading reads "m_total < 300 g (SUPERSEDED to 300 g …)" and says mass is now a soft objective; review README says weight is a cap again |
| 15 | r_CoM cap | `effective_spec.yaml:212`; `locks_index.md:186` | 0.160 m | `schema.py:257` 0.160, docstring "0.05 + 0.55·L_blade 0.20" | 0.160 | equal, but derived from the legacy 200 mm blade; at 220 mm the same rule gives 0.171 m (ran). Suspect stale |
| 16 | α_tip | `effective_spec.yaml:108` | 27.5 m/s² | `ALPHA_MAX × L_WRIST_TO_TIP` (`schema.py:277,122`) | 29.8 m/s² | code (27.5 = 110 × 0.25, old lever) |
| 17 | Reduced frequency | `effective_spec.yaml:109` | 0.57 | no code constant | — | 0.57 matches V=2.20 m/s; at 2.37 it is 0.53 (ran) |
| 18 | v_local_max | `effective_spec.yaml:353` | 2.20 m/s | `schema.py:280` `V_TIP_M_PER_S` | 2.369 m/s | code; `effective_spec.md:136` already says 2.37 (YAML and its own mirror disagree) |
| 19 | Lever arm in H6 formula | `effective_spec.yaml:338`; `effective_spec.md:265` | "/ 0.25" | `schema.py:122` | 0.27 m | code; same YAML says 0.27 at lines 111-112 |
| 20 | Steady Mach | `effective_spec.yaml:120` `mach_number` | 0.0064 (single value) | `cfd/configs.py:64` `MACH_STEADY`; `:61` `MACH_UNSTEADY` | 0.0070; 1e-9 | code; `locks_index.md:268-272` correct. YAML has no tier-specific Mach at all |
| 21 | Reynolds length | `effective_spec.yaml:122-123` | 0.20 m (Tier −1), 0.25 m (Tier 0/1) | `configs.py:84` `CROSS_TIER["reynolds_length"]` | 0.27 m for all tiers | code. `locks_index.md:305` still says 0.20 m for Tier −1; `effective_spec.md:90` still lists 18000 for Tier −1 |
| 22 | Reynolds number | `effective_spec.yaml:124-125` | 18000 / 37000 | `configs.py:71,83` | 43000 for all tiers (cross-tier) | code. Code has **no tier-specific Re or length**; the 2D slice renderers default to 43000/0.27 (`configs.py:298-299`, slice-unsteady 158-159) |
| 23 | Pitching omega axis/sign | `effective_spec.yaml:128,130` | axis (0,1,0), magnitude +12.5664 | `schema.py:289` `PITCHING_OMEGA_VEC`; `configs.py:107` | (0, −12.566, 0) | code; `locks_index.md:117-120` (C11) says negative. YAML contradicts locks_index |
| 24 | Amplitude unit | `effective_spec.yaml:119` `ampl_unit: radians`; `effective_spec.md:95` | radians | `configs.py:234-236` converts to degrees | SU2 `PITCHING_AMPL` is degrees (40.0) | code (the documented 57× bug); docs still wrong |
| 25 | CFL | `effective_spec.yaml:141`; `effective_spec.md:102` | 10.0 | `configs.py:172` default; template `fan3d_unsteady.cfg.j2:104` | 1.0 (steady 5.0) | code |
| 26 | Ambient velocity | `effective_spec.yaml:135`; `locks_index.md:265-266` "Primary" | FREESTREAM_VELOCITY=(0,0,0.001) | `configs/su2/fan3d_unsteady.cfg.j2:52-55` | no velocity directive; `MACH_NUMBER=1e-9` + `REF_DIMENSIONALIZATION=FREESTREAM_PRESS_EQ_ONE` only | code ships only the "fallback"; SU2 8.0.1 rejects the "primary" (template comment :35) |
| 27 | Air density | `effective_spec.yaml:149` `rho_freestream_kgm3`; `effective_spec.md:107` | 1.225 | `cfd/j_fan.py:50`, `physical/anemometer.py:42`, `cfd/spike_0_6d.py:329,430` (three declarations) | 1.225 in post-processing only; **not passed to SU2** | see 1.3 |
| 28 | J_fan definition | `effective_spec.yaml:146-154` (plane 0.30 m, 0.60 m, flux integral) | plane momentum flux | `j_fan.py:51-53` constants exist; campaign objective is surface-force mean (review Finding 2) | — | doc describes a metric that was never wired |
| 29 | SU2 build | `effective_spec.yaml:118` | `<pin_at_phase_4_launch>` | none | unpinned placeholder | never filled in |
| 30 | BO dims / objectives | `effective_spec.yaml:273` `n_dims_total: [37,46]`; `:216-237` four objectives incl. `i_wrist`, `peak_pivot_stress`, `folded_form_factor` | 37–46 dims, 4 objectives | README.md:14-16 / CLAUDE.md §1: 33-knob codec, wind/mass/deflection | 33; 3 objectives | code; whole `bo:` block (K-promotion, cost tuple, MF-KG) retired per `locks_index.md:23-31` |
| 31 | Click feature / crank | `effective_spec.yaml:84-94` z-lap crank; `locks_index.md:208-232` chamfered butt | click on panel edge | `schema.py:182-195` legacy click constants; real detent is `geometry/blade_detent.py` / `rib_detent.py` (rib-top bumps, ADR-0012) | different mechanism | code; YAML and locks_index also disagree with each other ("z_lap" vs "NO Z-axis overlap") |
| 32 | Pivot hole / pin | `effective_spec.yaml:44-52` pin through panel at x=8 mm | `pivot_center_x_mm: 8` | `schema.py:163` 0.008; live `blade.py:166` root at r=0, boss at origin | legacy vs live | code (ADR-0005); V1.1 adds a tail (ADR-0009/0012) not in any lock doc |
| 33 | Material | `effective_spec.yaml:164-173` PETG only | PETG | `schema.py:319` `RHO_PLA_KG_PER_M3`=1240; V1 printed in PLA at 15 % infill | PLA printed; TO/FEA used PETG moduli | code/prints; docs silent on PLA |
| 34 | Compute/hardware | `locks_index.md:248-259` | PyFR p=3 on G4 GPU | no PyFR code path | never built | doc describes unbuilt work |

Values that agree (ran): pin 3 mm, boss OD 12 mm / radius 6 mm, keep-out 7 mm, d_handle 0.05 m, rib tip width 6 mm, 13.3° pitch, f 2 Hz, θ_max 0.6981 rad, ω_shm 12.566, ω_blade 8.77, V_tip 2.37, α_max 110, L_wrist_to_tip 0.27, dt 0.0025 s, max_time 2.5 s, time_iter 1000, 5 cycles / discard 1, PETG ρ/E/σ_y, pin densities, hub radius 0.020, rib tip taper 0.015, locks_index MACH 0.0070/1e-9 and Re 43000/0.27.

##### 1.2 Doc entries with no code counterpart / code locks absent from both docs

Doc-only (read; no constant found by grep): `k_reduced`, `su2.build_commit`, `cfl_excursion_*`, `unsteady_ambient_velocity_mps`, all `stress_concentrations` / `cyclic_allowables` / `static_allowables` tables (not checked against `bo/structural.py`, another reviewer's area), `bo.*` block, `c6_radial_correction`, `layer_2_*`, `h6_*`, `phase_1_9`, most of `campaign.*`, `phases`. `locks_index.md`: C14, C15, H9, H14, PyFR/G4.

Code-only (not in either doc): every live-blade constant in `geometry/blade.py:92-195` (`RIB_BOW_RANGE_M` ±20 mm, `RIB_BOW_KNOT_COUNT` 5, `RIB_MODES`, `RIB_THICKNESS_RANGE_M`, `PANEL_THICKNESS_NOM_RANGE_M`, panel grid 4×3, `PANEL_OFFSET_MAX_M`, `FOLD_CLEARANCE_M`, `MAX_FOLDED_STACK_HEIGHT_M` — docstring calls it "this module's design bound, not a locked schema constant" — `RIB_TIP_RADIUS_M`, `MERIDIAN_ROOT_FLAT_RADIUS_M`, `BLADE_COUNT`, `ROOT_HALF_WIDTH_M`, `TIP_HALF_WIDTH_M`); `schema.py` `THICKNESS_GRID_*`, `CORRUGATION_*`, `NU_PETG`, `RHO_PLA_KG_PER_M3`; `configs.py` `freestream_temperature` 300 K and `freestream_pressure` 101325 Pa (`:85-86`), `low_mach_prec`, `time_marching`, `inner_iter` default 100 (`configs.py:139,171`), 200 steps/cycle; template-only literals `CONV_RESIDUAL_MINVAL=-8`, `CONV_STARTITER=10`, `MIN_ROE_TURKEL_PREC`, `LINEAR_SOLVER_*` (`fan3d_unsteady.cfg.j2:108-116`) — these are bare in the template, not in `CROSS_TIER`/`TIER_SPECIFIC`, so `config_hash` does not cover them; V1.1 tail (22 mm) and detent dimensions.

`CROSS_TIER`/`TIER_SPECIFIC` hold 7 + 9 keys; the renderers take `reynolds_number`, `reynolds_length`, `cfl_number`, `inner_iter` as overridable arguments, so the "locks" are defaults, not enforced values (read, `configs.py:158-175`).

##### 1.3 Fluid density, Mach, reference velocity, Reynolds — what each side says

- **Docs:** density 1.225 kg/m³ (`effective_spec.yaml:149`, `effective_spec.md:107`), stated as the J_fan post-processing constant. Mach: YAML one value 0.0064 (`:120`); locks_index 0.0070 steady, 1e-9 unsteady (`:268-272`). Reference velocity: V_tip 2.37 m/s; ambient 0.001 m/s (`yaml:135`). Reynolds: YAML 18000/37000; locks_index 43000 with length 0.27 m, described as V_tip·L/ν.
- **Code:** `MACH_UNSTEADY=1e-9` (`configs.py:61`), `REYNOLDS_NUMBER_GLOBAL=43000` (`:71`), length 0.27 m, T=300 K, p=101325 Pa; no density, viscosity, `FREESTREAM_DENSITY`, `INIT_OPTION`, `FREESTREAM_OPTION` or velocity is given in the unsteady template (`fan3d_unsteady.cfg.j2:52-58`). With Mach 1e-9 the reference speed is ≈3.5e-7 m/s, so the Re=43000 that the docstring (`configs.py:72`) derives from 2.37 m/s is applied at a speed ~7e6 times smaller; SU2 then has to derive the reference state from (Re, Mach), which is where the review measured 7.868e6 kg/m³. Ideal-gas density at the stated T and p would be 1.177 kg/m³ (ran), so neither 1.225 nor 1.177 is what ran. The `1.225` constant exists three times in code and is used only after the solve. The Re docstring uses ν = 1.5e-5 and Mach uses c = 340 m/s as bare literals in comments, not constants.
- `configs.py:196-200` and the template comment (`:36-41`) assert the fallback is "numerically equivalent for compressible-zero-flow runs". That claim is what the review refutes; it is argument only, with no test.
- `tests/test_cfd/test_unsteady_freestream_consistency.py` checks only directive presence (Mach ≤ 1e-6, fallback keyword present); two of its four tests return early ("vacuously passes") because the template has no `FREESTREAM_VELOCITY`. It pins the faulty regime.
- **Does any doc record the 7.9e6 kg/m³ problem?** Only `docs/research/architecture_review_2026-12-18/README.md`, `13_…`, `14_…`, `16_…` and `spikes/2026-12-solver-go-no-go/README.md` (grep `7.868e6|7.9e6`). `effective_spec.*`, `locks_index.md`, ADR-0004, ADR-0006 and the code comments do not. CLAUDE.md §1.2 and README.md mention "wrong fluid reference state" without the number. `docs/adr/README.md` still lists "Unsteady CFD regime: MACH=1e-9 compressible (V1)" as current, with only a general "under review" paragraph.

#### 2. docs/retired_phrases.yaml and the audit gate

- **Size:** 37 entries (ran). Gate: `tests/test_audit/test_no_stale_architecture_refs.py` (1 test) + `test_audit_scope.py` (3 tests that pin the scan scope).
- **Scanned paths:** only `src/fanopt/**/*.py` (`test_no_stale_architecture_refs.py:47-58`). Not scanned: `scripts/`, `tests/`, `configs/` (SU2 templates), notebooks, any doc. The catalogue header (`retired_phrases.yaml:18-20`) and `locks_index.md:8-10` still say it scans `docs/report-final.md`; CLAUDE.md §4.3 states the true scope.
- **Dead mechanism:** `allow_list_sections` is applied only to `.md` files (`:113-114`), and no `.md` is scanned, so all 35 entries' section allow-lists are inert.
- **What fires (ran, regex over the scanned files):** 36 of 37 patterns have **zero raw matches** in `src/fanopt`. Only entry 19 (`\b(CRIT|HIGH|MED|LOW)-[0-9]+\b`, yaml:244) matches — 24 lines, all passed by the `Round-9 HIGH` disclaimer. The gate currently constrains one comment-labelling habit and nothing else.
- **Families:** (a) Round 1–2 numbers and names in plan prose — panel 2–5 mm, σ_y_Z=55, "heteroscedastic", `FREESTREAM_DIRECTION_FORWARD/BACKWARD`, cost tuple (1,5,50), 5.97/3.67 MPa, wrist axis +x, `^AOA=`, rib pivot hole (yaml:31-121); (b) Round 5–7 locks — 60 g mass cap, spread 90–150°, positive `PITCHING_OMEGA`, mm-unit rib code, midplane symmetry, {8,10,12,14} (yaml:122-199); (c) vocabulary — `crank`, dashed lock IDs `C-1…`, outer-rib click, bare round labels (yaml:200-260); (d) chamfer wording and `KEEPS MACH_NUMBER = 0.0064` (yaml:266-300); (e) 15 identifiers of the removed Spike 0.6c.2 benchmark code (yaml:308-484).
- **Moot or wrong under the new direction:**
  - Entry 8 `^AOA\s*=` "retired by FREESTREAM_DIRECTION explicit vector" (yaml:105): the shipped steady templates use `AOA=` (`configs/su2/fan3d_steady.cfg.j2:43`) and `configs.py:269` states SU2 has no `FREESTREAM_DIRECTION`. The entry forbids the working syntax; it does not fire only because templates are not scanned.
  - Entry 10 (60 g → "100 g" lock): cap is 300 g in code; the retiring lock is itself superseded.
  - Entry 15 ({8,10,12,14}) and CLAUDE.md §9 "don't reintroduce 14 blades": operator answer 5 (review README:227) reopens blade count and length.
  - Entries 9, 16, 18, 20 (rib pivot hole, crank, outer-rib click, chamfer z-lap): vocabulary of the pre-ADR-0005 panel-pivot V-unit; the live blade pins through a boss at the root and the detent sits on the rib top (ADR-0012). Entry 9's "no hole through the rib" is preserved in CLAUDE.md §9 but describes a geometry that no longer exists.
  - Entry 21 (`KEEPS MACH_NUMBER = 0.0064`) protects the MACH=1e-9 unsteady regime — the regime the review found non-physical. `configs.py:88-89` cites this guard as the reason MACH is not cross-tier.
  - Entries 22–36 forbid re-adding identifiers named `NACA0012_REFERENCE`, `BENCHMARK_TOLERANCE_PCT`, `compare_cycle_to_reference`, `check_convergence`, `ConvergenceCheck`, `analyze_benchmark`, `BenchmarkResult`, etc. in `src/fanopt`. They record the removal of the solver-versus-reference and convergence gates (2026-05-13/14, "no defensible literature reference", then "deferred to Phase 5"). Under CLAUDE.md §5.5 the new direction needs exactly such checks; a new `check_convergence` function in `src/fanopt` would trip the gate.
  - Entry 19 (round labels): meaningful only relative to the review rounds of the V1 plan.
- **Allow-lists too wide to fire:** entries 22–36 allow any line containing `retired` or `no longer`; entry 19 allows `Round-9 HIGH` etc. (the form CLAUDE.md §4.3 prescribes) plus `forbidden pattern`; entry 16 and 18 carry 5 and 11 disclaimers. Since matching is per line and case-insensitive substring, one word on the line disarms an entry.
- **Physical correctness:** none. The gate is a text search of Python source for retired wording. It checks no value, unit, density, convergence or result. `test_scan_paths_*` pin the scope so that widening it (for example to templates) is itself a test change under §5.4.
- **Skips inside the gate:** it `pytest.skip`s if the catalogue file is missing or empty (`:142-146`, `:159-160`) — moving or emptying the YAML turns the gate off silently instead of failing.

##### Tests and code that read documents (moving the file changes behaviour)

| File:line | Reads | Effect if moved |
|---|---|---|
| `tests/test_audit/test_no_stale_architecture_refs.py:44,142` | `docs/retired_phrases.yaml` | gate skips (does not fail) |
| `tests/test_audit/test_audit_scope.py:14-17` | path of `docs/report-final.md` (path only) | none (asserts it is not scanned) |
| `tests/test_geometry/test_no_rib_pivot_hole.py:24-38,95-145` | `docs/report-final.md` — regex-extracts `generate_rib` / `generate_guard_stick` code blocks (plan lines 2496, 2552) | four tests skip. These tests check pseudo-code in a history document, not the package |
| `tests/test_geometry/test_no_rib_pivot_hole.py:76-80` | text of `src/fanopt/geometry/schema.py` | skips if absent |
| `tests/test_cfd/test_unsteady_freestream_consistency.py:27-34` | resolves `docs/report-final.md` into `SPEC_PATH`, never uses it | none (dead variable) |
| `tests/test_bo/test_architecture.py` via `src/fanopt/bo/architecture.py:31` | `configs/architecture_enumeration.yaml` | fails |
| `scripts/run_spike_0_1.py:139`, `configs/fusion/fan_script.py:45` | `configs/fusion/params.json` / `params.example.json` (hard-coded `~/Projects/fan-optimization/...`) | script error |

String-only references (no file read, but pinned by assertions): `payload["spec_reference"].startswith("docs/plan_R11.md")` in `tests/test_scripts/test_run_spike_0_5.py:94`, `test_spike_0_2_analyze.py:87`, `test_run_spike_0_7a.py:43`, `test_run_spike_0_4.py:120`, `test_run_spike_0_6c.py:58`, `test_run_spike_0_6.py:89`; and `docs/report-final.md …` literals in `test_run_spike_0_6d.py:20,45,68`. Renaming the plan in the scripts' output breaks these. No test or code reads `docs/effective_spec.yaml`, `docs/locks_index.md` or `docs/plan_R11.md` as a file. About 60 module docstrings in `src/fanopt` cite `docs/plan_R11.md` (a 494 kB tracked copy of the R11 plan, superseded three times) as "canonical specification" (`src/fanopt/__init__.py:3`, `schema.py:4`, `configs.py:19`).

#### 3. configs/ other than configs/su2, pyproject URL, README

- `configs/architecture_enumeration.yaml` (tracked): axes `blade_count: [8,10,12]`, `print_orientation: [flat, edge]`, growth gate. Read by `src/fanopt/bo/architecture.py:31`, which is imported only by `tests/test_bo/test_architecture.py` (grep: no other importer in `src/`, `scripts/`, notebooks; `scripts/launch_phase4.py:29-31` only mentions it in a docstring about a pre-commit hook that does not exist in `.pre-commit-config.yaml`). **V1-slim only, dead.** Contradicts `blade.BLADE_COUNT=12` fixed; its own comment says "blade_count is searched by the codec" (false since ADR-0005). Agrees with `schema.BLADE_COUNTS`.
- `configs/fusion/` (`README.md`, `fan_script.py`, `fan_script.manifest`, `params.example.json` tracked; `params.json` ignored, byte-identical to the example; stray `.vscode/launch.json`): Spike 0.1 Fusion 360 add-in from 2026-05-13. Readers: `scripts/run_spike_0_1.py`, `scripts/fan_addin.py`, `tests/test_scripts/test_fan_addin.py`. Parameters are the pre-ADR-0005 V-unit (`L_blade 200 mm`, `hub_radius 20 mm`, `rib_tip_taper 15 mm`, `click_chamfer_dim`); values agree with the *legacy* `schema.py` constants (rib base 4 mm, tip 6 mm, pivot x 8 mm) and not with the live blade. `fan_script.py:45` hard-codes `~/Projects/fan-optimization/configs/fusion/params.json`; `params.example.json` hard-codes an output dir under the same home path. **V1-only, superseded by the CadQuery generator.**
- CLAUDE.md §4.2 says templates are `configs/<tool>/<template>.cfg.j2` with a renderer; `configs/fusion` holds a Python add-in instead (rule/layout mismatch, minor).
- `pyproject.toml` `[project.urls]` `"Plan (R11)" = "docs/plan_R11.md"`: points at the twice-superseded R11 plan and is a relative path, not a URL. `description` says "Bayesian optimization over 3D CFD plus per-blade topology optimization" (V1). Classifier "Development Status :: 4 - Beta".
- `README.md`: status section (lines 21-42) is current with the review. Stale against CLAUDE.md §1.2 and the open decisions: "Pipeline" lines 12-19 present the V1 pipeline in the present tense (objective `J_fan` = cycle-mean thrust; BoTorch over wind/mass/deflection) with no caveat in that section; quick start says `conda env create -f environment.yml` although CLAUDE.md's test command uses `/usr/local/bin/python3`. CLAUDE.md §2 "Stack" still lists PyFR p=3 verification, FEniCSx/CalculiX, multi-fidelity GP + qMFKG, SAASBO and the "H16 7-tuple" ledger — none of which is live code (stub modules `bo/saasbo.py`, `turbo.py`, `multi_fidelity.py`, `pareto.py`, `architecture_bandit.py`, `cfd/runner.py`, `utils/colab.py`, `utils/logging.py` are 13-line "Scaffolded per docs/plan_R11.md" placeholders). CLAUDE.md §9 keeps V-unit rules ("no pivot hole through the rib", "rib_base_width 4 mm / 6 mm per H12", "no 14 blades") that refer to geometry the live blade no longer has, and CLAUDE.md §8 routes new work to `bo/pareto.py` (a stub).

#### 4. ADR index consistency

Files: 0000-template, 0004–0012. Index: `docs/adr/README.md`.

| Finding | Evidence |
|---|---|
| **ADR-0005 has no ledger entry** and is absent from the "current decision by topic" table | `docs/adr/README.md` ledger lists 0012, 0011, 0010, 0009, 0008, 0007, 0006, 0004, 0003, 0002, 0001. ADR-0005 appears only inside the 0009 row. It is the most-cited ADR in code: 77 citations in `src/scripts/tests/docs` (ran `grep -ohE "ADR-?[0-9]{4}"`), versus 18 for 0004 |
| Topic "Blade geometry / architecture" names **ADR-0003** as current | ADR-0005's status line says it supersedes the 200 mm pie-slice geometry; code is the ADR-0005 trapezoid. The index contradicts "the table above wins" |
| Topic "Locked constants … unchanged by the pivot" → `locks_index.md` | False: blade length, count, Re, Mach, lever arm, mass cap all changed (section 1) |
| Topic "Optimization approach: ADR-0004 … whole-fan periodic cascade" | Review Finding 2: coded objective is one isolated blade × 12. Index text describes something the code does not do (cfd/bo reviewers to confirm) |
| Topic "Unsteady CFD regime: MACH=1e-9 compressible (V1)" cites `locks_index.md §9.4.1` | `locks_index.md` has no §9.4.1 numbering (the heading is "§9.4.1 unsteady cfg freestream", a `report-final.md` section reference). Regime is the one found non-physical; ADR-0006 (proposed since 2026-08) was never decided |
| ADR-0011 (proposed) ledger text: "The V1 CFD campaign stays valid for what it models" | Contradicts CLAUDE.md §1.2 and the review README:240 ("its transfer check should start from Finding 1") |
| ADR-0001–0003 have no ADR files | Declared "by reference"; ADR-0003's long form is `docs/blade_architecture_redesign.md` |
| Status-line format | 0009 and 0010 point forward to 0012 in the status line (correct per §7.2). ADR-0004 uses a table row; 0005 lacks the ✅ marker; README statuses carry extra qualifiers ("ACCEPTED — CURRENT", "known-limitation record", "direction; numbers provisional", "SUPERSEDED IN PART") outside the four allowed statuses |
| ADR-0007 ledger: "Retires `scripts/run_phase2_to.py`" | That script is gone (not in `scripts/`); `scripts/run_phase2_blade_to.py` exists. Consistent |
| ADRs cited by code that do not exist as files | **ADR-0003** (4 citations; by-reference only). All others cited (0004, 0005, 0007, 0009) exist. No code cites 0006, 0008, 0010, 0011, 0012 — the V1.1 tail/detent code (`blade_tail.py`, `blade_detent.py`) cites only ADR-0009 where it cites anything; ADR-0012's 22 mm value has no ADR reference in a constant (suspect; geometry reviewer to confirm) |

#### 5. Most serious, in order

1. `effective_spec.yaml` calls itself the single source of truth enforced by a CI test; the test does not exist, no code reads the file, and 30+ of its values disagree with the code (mass cap 60 g vs 300 g, 10 vs 12 blades, rib base 12 mm vs 4 mm, Re 18000/37000 vs 43000, Mach 0.0064, CFL 10 vs 1, +ω vs −ω, amplitude "radians" vs degrees). 15 of 18 "CI gate" tests named in the lock docs do not exist.
2. No lock document records that the unsteady run's reference state is derived from Re at Mach 1e-9; the docs say density 1.225 while the solver is never given a density. The only gate on this regime (`test_unsteady_freestream_consistency.py`) checks keywords and has two vacuous tests.
3. The retired-phrase gate scans only `src/fanopt/*.py`, 36 of its 37 patterns match nothing, it skips if its catalogue is missing, and 15 entries forbid the names of the removed benchmark and convergence checks that §5.5 now requires. One entry (`^AOA=`) forbids syntax the shipped templates use.
4. The code keeps two geometries' constants side by side (`schema.py` legacy 200 mm/10 blades/2.2–3.8 mm panel; `blade.py` live 220 mm/12 blades/3–10 mm panel); `schema.py` is named by CLAUDE.md as the home of locked constants, yet the live locks are in `blade.py` and in neither lock doc.
5. ADR index omits ADR-0005 (the geometry decision the code cites 77 times) and names ADR-0003 as current geometry; "locked constants unchanged by the pivot" is false.
6. `configs/architecture_enumeration.yaml` + `bo/architecture.py` and `configs/fusion/*` are V1-early leftovers with test coverage but no live caller.

---

## Appendix H — every `pragma: no cover` (grep output)

```
src/fanopt/physical/anemometer.py:220:    ):  # pragma: no cover  (load_anemometer_csv enforces count first)
src/fanopt/physical/imu.py:86:            return 0.0  # pragma: no cover  (load_imu_csv rejects size<8 already)
src/fanopt/physical/imu.py:245:    if mag.size < 2:  # pragma: no cover  (unreachable: n<8 guard above blocks it)
src/fanopt/physical/imu.py:255:    zc = int(np.sum(np.diff(np.signbit(s)) != 0))  # pragma: no cover
src/fanopt/physical/imu.py:256:    duration = float(t[-1] - t[0])  # pragma: no cover
src/fanopt/physical/imu.py:257:    return zc / (2.0 * duration) if duration > 0 else 0.0  # pragma: no cover
src/fanopt/bo/results.py:155:        except (KeyError, ValueError):  # pragma: no cover - malformed name
src/fanopt/bo/cfd_objective.py:53:            if res.i_wrist_kgm2 is None or res.structural is None:  # pragma: no cover - injected
src/fanopt/bo/backbone.py:127:        else:  # pragma: no cover - a whole batch failing is a config/geometry bug
src/fanopt/topopt/fea.py:28:except OSError:  # pragma: no cover - non-glibc (macOS/Windows) frees via the native allocator
src/fanopt/topopt/fea.py:190:    if _LIBC is not None:  # pragma: no cover - glibc only (not exercised on the macOS test host)
src/fanopt/topopt/design_domain.py:178:    if degenerate.any():  # pragma: no cover - blade elements are all at r ≥ HUB_RADIUS
src/fanopt/topopt/blade_fea_mesh.py:161:    if not blocks:  # pragma: no cover - a solid always tet-meshes to >0 tets
src/fanopt/topopt/blade_fea_mesh.py:187:            if not [t for d, t in entities if d == 3]:  # pragma: no cover - make_blade_solid always yields a solid
src/fanopt/topopt/loads.py:116:        active_cols0 = np.where(active.any(axis=1))[0]  # pragma: no cover - degenerate mesh
src/fanopt/geometry/fields.py:192:        if active_count > MAX_ACTIVE_FIELDS:  # pragma: no cover - unreachable: 3 fields, cap 3
src/fanopt/topopt/blade_topopt.py:557:    except OSError:  # pragma: no cover - some filesystems disallow directory fsync
src/fanopt/geometry/fields_cad.py:109:    raise ValueError(f"unknown louver spacing_profile: {profile!r}")  # pragma: no cover
src/fanopt/geometry/fields_cad.py:190:    raise ValueError(f"unknown texture feature_type: {feature_type!r}")  # pragma: no cover
src/fanopt/geometry/fields_cad.py:269:    else:  # pragma: no cover -- schema rejects
src/fanopt/geometry/blade_cad.py:489:            if tb_i is None:  # pragma: no cover - grid points are in-planform by construction
src/fanopt/geometry/primitives_cad.py:159:    if builder is None:  # pragma: no cover -- schema rejects unknown types
src/fanopt/geometry/generator.py:74:                ):  # pragma: no cover -- defense in depth; Layer1Params CAMBER_RANGE_M already rejects negative camber upstream
src/fanopt/geometry/generator.py:329:    except Exception as e:  # pragma: no cover -- scaffold helpers don't raise yet
src/fanopt/cfd/mesh.py:149:        if not fluid_vols:  # pragma: no cover - unreachable: padding always leaves fluid
src/fanopt/cfd/airfoil_mesh.py:176:    if AIRFOIL_MARKER not in markers:  # pragma: no cover - cut always yields the wall
scripts/smoke_test.py:100:if __name__ == "__main__":  # pragma: no cover
scripts/run_spike_0_7c_smoke.py:304:    if cleanup_tmp:  # pragma: no cover -- left as False; explicit toggle.
scripts/print_strategy.py:94:if __name__ == "__main__":  # pragma: no cover
scripts/fan_addin.py:80:if __name__ == "__main__":  # pragma: no cover
tests/test_geometry/test_to_stl.py:12:if importlib.util.find_spec("skimage") is None:  # pragma: no cover - env-dependent
tests/test_geometry/test_print_blade.py:12:    if importlib.util.find_spec(_dep) is None:  # pragma: no cover - env-dependent
tests/test_bo/test_objective.py:15:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_bo/test_backbone.py:10:if importlib.util.find_spec("botorch") is None:  # pragma: no cover - env-dependent
tests/test_bo/test_cfd_objective.py:16:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_bo/test_cfd_objective.py:18:if importlib.util.find_spec("cadquery") is None:  # pragma: no cover - env-dependent
tests/test_bo/test_inertia.py:9:if importlib.util.find_spec("cadquery") is None:  # pragma: no cover - env-dependent
tests/test_bo/test_orchestration.py:11:if importlib.util.find_spec("botorch") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_build_print_blades.py:19:    if importlib.util.find_spec(_dep) is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase2a_baseline_cfd.py:16:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase5_verify.py:16:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase5_verify.py:18:if importlib.util.find_spec("cadquery") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase2_blade_to.py:18:    if importlib.util.find_spec(_dep) is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase5_verify_blade.py:16:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase5_verify_blade.py:18:if importlib.util.find_spec("cadquery") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase3_correlation.py:15:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase4_bo.py:15:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase4_bo.py:17:if importlib.util.find_spec("cadquery") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_run_phase4_bo.py:19:if importlib.util.find_spec("botorch") is None:  # pragma: no cover - env-dependent
tests/test_scripts/test_rescreen_blade_to.py:17:    if importlib.util.find_spec(_dep) is None:  # pragma: no cover - env-dependent
tests/test_topopt/test_blade_topopt.py:19:    if importlib.util.find_spec(_dep) is None:  # pragma: no cover - env-dependent
tests/test_cfd/test_airfoil_mesh.py:10:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_cfd/test_mesh.py:10:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_cfd/test_phase3.py:16:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_cfd/test_phase5.py:15:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_cfd/test_phase5.py:17:if importlib.util.find_spec("cadquery") is None:  # pragma: no cover - env-dependent
tests/test_cfd/test_mesh_2d_slice.py:14:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_cfd/test_blade_verify.py:15:if importlib.util.find_spec("gmsh") is None:  # pragma: no cover - env-dependent
tests/test_cfd/test_blade_verify.py:17:if importlib.util.find_spec("cadquery") is None:  # pragma: no cover - env-dependent
```
