# ADR-0013 step 2 — independent review of the code side

Reviewer: second, adversarial, code side only (code, tests, scripts, notebooks, config, plumbing).
Branch `adr-0013/step2` at `10bc86c`. Base: local branch `pre-step2` = `2b7dfae` (what the brief calls
`origin/main`; the two resolved to the same commit when checked). Tag `v1-final` = `5823354`, an ancestor
of the base. Nothing was fixed. Nothing in the worktree was changed except this file (a `.coverage` file
my coverage run created was deleted again; it is git-ignored).

Each item says how it was checked: **[ran]** = a command was executed and its output read;
**[read]** = files were read and compared by eye.

Compared against: `docs/adr/0013-v1-retirement.md` (decisions 1–9, 19–21, Consequences, the "as carried
out" note), `docs/adr/0013-v1-retirement-lists.md`, `CLAUDE.md` §4, §5, §7.1, §7.6, `docs/direction.md`,
`docs/adr/0014-direction-baseline.md`, the vetting ledger, and the sweep report
`2_scripts_notebooks_config_sweep.md`.

## Summary

The removal matches the ADR by name and by count. Every kept module is byte-identical to `v1-final`
except the two overwrite guards. No surviving test line was changed. The stated arithmetic reproduces
exactly. The suite passes: 315 passed, 0 failed, 0 skipped.

What is not right:

1. The lists file states the end state as 23 test files and 319 tests with the audit tests "still in
   place". The tree has 21 test files and 315 tests; the audit tests are already in
   `docs/archive/audit_gate/`. The file says of itself that it states what was done.
2. Five tests of the kept `bo/backbone.py` were deleted. ADR decision 7 says tests of kept code stay as
   they are. The deletion is disclosed in the lists file, and could not have been avoided without
   rewriting the tests (which decision 7 also forbids), but the accepted ADR text does not provide for it.
3. A large amount of prose in kept code still points at archived plans, removed scripts and removed
   modules, and names the V1 objective as current.
4. A few V1 values remain as defaults or test inputs (12 copies, 12 blades at 13.3°, a three-objective
   sign tuple). None is a lock in code; one is pinned by a test's expected value.

## 1. Kept set against decisions 3–5 [ran]

`git ls-files src scripts tests`: 19 modules (plus 7 `__init__.py`), 2 scripts, 21 test files (plus
`__init__.py` and two `conftest.py`).

| Group (ADR) | Modules on the branch | Match |
|---|---|---|
| Verified (decision 3) | `cfd/airfoil_mesh.py`, `cfd/airfoil_shapes.py`, `topopt/material.py`, `topopt/plate_bending.py`, `geometry/thickness_squeeze.py` | 5 of 5 |
| Frozen (decision 3) | `topopt/fea.py`, `topopt/simp.py`, `geometry/bambu_3mf.py`, `geometry/print_plate.py`, `cfd/mesh.py` | 5 of 5 |
| Named fix (decision 4) | `bo/backbone.py`, `cfd/correlation.py`, `topopt/design_domain.py`, `geometry/to_stl.py`, `utils/ledger.py`, `physical/fab_noise.py` | 6 of 6 |
| Extracted (decision 5) | `physical/mass_properties.py`, `geometry/voxel_mesh.py`, `bo/selection.py` | 3 of 3 |
| Scripts (decision 8) | `make_bambu_template.py`, `make_print_plate.py` | 2 of 2 |

- Nothing present that the ADR removes. Nothing the ADR keeps is missing.
- Deleted under `src/`: 78 files. The set equals the 78 names in the lists file exactly (set difference
  empty both ways). Deleted under `scripts/`: 43, equal to the 43 names listed.
- `notebooks/` (22 notebooks + README), `configs/` (11 files) and `environment.yml` are gone.
- The vetting ledger's rows for all 19 modules agree with the ADR groups [read].
- Note: the four decision-4 fixes that remove code (`correlate`, `carved_blade_mesh`,
  `laplacian_smooth`, all of `fab_noise.py` but one function) have not landed, as the ADR's order of
  work says (step 3). So `main` still holds functions the vetting found defective. This is by design
  and the ledger says "Fix not yet made".

## 2. Kept modules untouched [ran]

`git diff --numstat v1-final HEAD` over every tracked file under `src`, `scripts`, `tests` that existed
at `v1-final`. Non-empty diffs:

| File | + | − | Content |
|---|---|---|---|
| `src/fanopt/geometry/bambu_3mf.py` | 9 | 1 | `if out.exists(): raise FileExistsError(...)` at the top of `write_bambu_project` and `with_project_settings`; two docstring sentences |
| `scripts/make_bambu_template.py` | 6 | 1 | The same guard at the top of `run`, before Bambu Studio is started; docstring |
| `tests/test_geometry/test_bambu_3mf.py` | 18 | 0 | Two new tests appended |
| `tests/test_scripts/test_make_bambu_template.py` | 13 | 0 | One new test appended |
| `tests/test_bo/test_backbone.py` | 0 | 111 | Deletions only (section 4) |

Every other kept file is identical to `v1-final`. Every line of the two source diffs is within what
decisions 3 and 4 allow. The seven package `__init__.py` files are unchanged.

**Do the guard tests test the guard?** Yes. In a scratch copy (`git archive HEAD`, outside the worktree)
I deleted the three guards and ran the three test files: the three new tests failed with
`DID NOT RAISE FileExistsError`, the other 35 passed. Each new test also asserts the existing file's
content is unchanged, and the script test asserts Bambu Studio was never called (`fake.calls == []`).

`geometry/print_plate.py::write_plate` already had the same guard at `v1-final` (line 119) with its own
test, so all three writers of print projects now refuse to overwrite. `to_stl.write_binary_stl` has no
guard; the ADR does not ask for one.

## 3. The three extracted modules [ran]

Compared definition by definition (AST source segments) with the `v1-final` sources. These modules were
created in step 1 and are unchanged in step 2 (`git diff pre-step2 HEAD` is empty for all three and
their tests).

| Module | Identical to source | Different |
|---|---|---|
| `physical/mass_properties.py` | `BladeSheet`, `PrintMassModel`, `mean_thickness_m`, `areal_density_kg_m2`, `_cell_mass_kg`, `blade_mass_kg`, `fit_print_mass_model`, `_blade_angles_rad`, `_fan_points`, `fan_inertia_wrist_kgm2`, `fan_com_wrist_m` (11 of 11) | `__all__` only |
| `geometry/voxel_mesh.py` | `_CODE_SCALE`, `VoxelGrid`, `grid_for_points`, `rasterize_tets`, `boundary_shell`, `keep_largest_component`, `merge_vertices`, `solid_surface_mesh`, `mesh_volume`, `layer_thin_fraction`, `simplify_manifold`, `drop_sliver_shells`, `_signed_volume` (13 of 13) | `__all__` only |
| `bo/selection.py` | `non_dominated_mask`, `FidelityAgreement`, `ranking_agreement` | `__all__`; `select_diverse`: `span_bounds` required instead of defaulting to the V1 codec's `bounds()`, two docstring lines, one line of body |

- The only body change is `select_diverse`, and the ADR's "as carried out" note discloses it.
- Not extracted, as the note says: `blade_sheet`, `SOLID_DENSITY_LEVEL` and the thresholding in
  `solid_with_print_features`.
- Imports: numpy, scipy, scikit-image, manifold3d, and `fanopt.cfd.correlation` (`kendall_tau`,
  `spearman_rho`) from `selection.py`. Nothing removed is imported.
- **Note.** `selection.py` is a new module that imports from `cfd/correlation.py`, which the ledger
  marks "kept with fix … not yet made". `CLAUDE.md` §7.6 says a kept-with-fix module is not built on
  until its fix lands. The two functions imported are the ones the fix keeps, and the import existed in
  `redo_validation.py` at `v1-final`, but neither the ADR nor the ledger row records the exception.

## 4. Tests (§5.4)

### 4.1 Surviving tests that existed at `v1-final` [ran]

18 test files existed at `v1-final` and survive. 15 have an empty diff. The other three:

- `test_bambu_3mf.py`, `test_make_bambu_template.py`: additions only, appended at the end of the file.
  0 lines deleted.
- `test_backbone.py`: 0 lines added, 111 deleted. Deleted: five whole tests, the helper `_synthetic`,
  `import torch`, `from fanopt.bo.codec import N_DIMS, bounds`, one section comment, blank lines.

Classification of every changed line in surviving test files: whole-test deletion or its now-unused
import/helper (111 lines); new tests (31 lines); import-path change: none; anything else: **none**.
No assertion, tolerance, skip mark, fixture or expected value in a surviving test changed. The
module-level `pytest.skip` gates (botorch, gmsh, skimage, skfem, manifold3d) are unchanged; no test
carries a `skip`/`xfail` mark.

### 4.2 `test_backbone.py`: the five deleted tests [read, from `v1-final`]

| Test | Needs from the removed `bo/codec.py` | Keepable by changing only an import? |
|---|---|---|
| `test_normalize_enables_extreme_magnitude_proposal` | `_synthetic` (`bounds`, `N_DIMS`), `bounds()`, `N_DIMS` in the assertion | No |
| `test_reference_point_is_dominated_by_all` | `_synthetic` | No |
| `test_fit_gp_and_propose_full_domain` | `_synthetic`, `bounds()`, `N_DIMS` | No |
| `test_fit_saas_gp_fallback_smoke` | `_synthetic`, `bounds()`, `N_DIMS` | No |
| `test_propose_inside_trust_region` | `_synthetic`, `bounds()`, `N_DIMS` | No |

No surviving module offers `bounds` or `N_DIMS`, so none could stay without rewriting its inputs. The
claim "17 → 12 by deletion only" is true. But these are tests of kept code, and decision 7 says "Tests
of kept code stay as they are; tests of removed code go", and Consequences says "Tests are removed with
the code they test". The lists file discloses the five by name with what each checked; the accepted
ADR text does not cover the case. See finding F2.

### 4.3 The three new test files [ran]

Each carried-over test compared with its original at `v1-final`:

| New file | Carried | Identical | Differ |
|---|---|---|---|
| `test_mass_properties.py` | 8 tests + `_MODEL`, `_one_cell`, `_SOLID` | all | none |
| `test_voxel_mesh.py` | 21 tests + 7 helpers/constants | all | none |
| `test_selection.py` | 6 tests | 4 | 2: `results.non_dominated_mask` → `selection.non_dominated_mask` (module name only) |

35 carried, 18 new (8 + 5 + 5): as the ADR note states.

New known-answer tests, each recomputed independently (SciPy `quad`, `kendalltau`, `spearmanr`, by hand):

| Test | Expected in test | Recomputed | In vetting report |
|---|---|---|---|
| rod about the pin | m(L²/12 + 0.12²) | analytic identity | `5_physical_utils.md` table, row 1 |
| rod, 50 mm shift | m(L²/12 + 0.17²) | analytic identity | row 2 |
| trapezoid about the pin | 3.321600e-4 | 3.321600e-4 | row 3 |
| trapezoid about the wrist | 5.729600e-4 | 5.729600e-4 | row 3 |
| 12 trapezoids at 13.3° | 4.428937e-3 | 4.4289369e-3 | row 4 |
| centre of mass of that fan | 0.1507266 | 0.15072659 | row 5 |
| plate lifted 10 mm | 1.44e-6 | 1.44e-6 | row 6 |
| 3 g base per blade | 9.0e-5 | 9.0e-5 | row 7 |
| Pareto hand case | mask TTTFFTT | by hand: same | `2_bo.md` §2.8 ("correct on hand cases"; the 7-row case itself is not printed there) |
| `select_diverse` five points | [2, 0, 4] | by hand: same | `2_bo.md` line 282 |
| Kendall, 7 points | 0.7143 | 0.714286 | `2_bo.md` §2.14 |
| Spearman, 7 points | 0.8929 | 0.892857 | §2.14 |
| ties | 0.25, 0.25 | 0.25, 0.25 | §2.14 |
| rebuilt 2.5 mm wall | 2.5 mm ± 0.1 mm | — (not rerun separately; passes) | `4_geometry_print.md` §3.5 table and "one voxel" |
| rebuilt plate volume | rel 0.012 | — | §3.5: ratio 0.988–1.000 |
| boundary shell 0.5 mm | 5 voxels per side | — | §3.5 |
| thin fraction at the limit | flags 0.4 mm | — | §3.5 |
| thin fraction one voxel over | passes 0.5 mm | — | §3.5 |

All expected values trace to the reports or to an independent calculation. The five voxel values were
checked against the report text and by the test passing, not recomputed by a separate method.

## 5. Removed tests: what protection went [ran + read]

Scan: every test function at the base whose body directly calls a name that still exists on the branch,
and which is no longer present anywhere. 31 found:

| Group | Count | Why it went | Disclosed |
|---|---|---|---|
| `bo/backbone.py` tests | 5 | Inputs from removed `bo/codec.py` | Lists file, by name |
| `select_diverse` tests | 4 | Three build inputs with the V1 codec and `geometry/envelope.py`; one relies on the removed default span | Lists file and ADR note |
| `fit_print_mass_model` tests | 3 | Inputs from `blade_sheet` and `bo/blade_codec.py` | Lists file and ADR note |
| Tests of `blade_sheet` / `scaled_to_mean_thickness` that read the result through `mean_thickness_m` | 2 | Test removed behaviour | Covered by "fourteen of `blade_sheet` …" |
| Print-blade tests that measure with `mesh_volume` | 7 | Test removed print features | Covered by "45 … none extracted" |
| Tests using `utils.ledger.design_hash` as a helper | 9 | Test removed campaign/verify code | Lists file ("only as a helper") |
| `test_carved_blade_with_boss_inner_cap_fills_the_void_hub` | 1 | Tests removed `blade_cad` | Lists file |

Nothing of value went undisclosed. The 12 tests in the first three rows are the real loss.

Surviving tests per module (collected):

| Module | Tests | | Module | Tests |
|---|---|---|---|---|
| `bo/backbone.py` | 12 | | `geometry/voxel_mesh.py` | 26 |
| `bo/selection.py` | 11 | | `physical/fab_noise.py` | 18 |
| `cfd/airfoil_mesh.py` | 7 | | `physical/mass_properties.py` | 16 |
| `cfd/airfoil_shapes.py` | 15 | | `topopt/design_domain.py` | 15 |
| `cfd/correlation.py` | 16 | | `topopt/fea.py` | 12 |
| `cfd/mesh.py` | 6 | | `topopt/material.py` | 20 |
| `geometry/bambu_3mf.py` | 27 | | `topopt/plate_bending.py` | 10 |
| `geometry/print_plate.py` | 15 | | `topopt/simp.py` | 19 |
| `geometry/thickness_squeeze.py` | 20 | | `utils/ledger.py` | 29 |
| `geometry/to_stl.py` | 10 | | `scripts/make_bambu_template.py` | 9 |
| | | | `scripts/make_print_plate.py` | 2 |

Kept public functions with no test at all (not named in any test and their bodies uncovered):

- `bo/backbone.py`: `infer_reference_point`, `fit_gp`, `fit_saas_gp`, `propose_candidates` (and the
  private `_normalize`, `_trust_region_bounds`). Disclosed in the lists file.
- `physical/mass_properties.py`: `fit_print_mass_model` (disclosed) and `mean_thickness_m` (line 58;
  not named in either document, though it is only used by the fit).
- `bo/selection.py::select_diverse`: the two early returns (lines 47, 49: empty or `k <= 0`; fewer
  candidates than `k`) are uncovered. They were what `test_select_diverse_empty` and
  `…returns_all_when_few` protected.

## 6. The arithmetic [ran]

| Quantity | Stated | Measured | How |
|---|---|---|---|
| Collected at the base | 2,064 in 137 files | 2,064 in 137 files | `git archive pre-step2` into scratch, `pytest --collect-only` |
| Test functions at the base, by AST | — | 2,046 (parametrize adds 18) | `git show` per file |
| Removed with modules | 69 files, 1,170 | 69 files, 1,170 | per-file collected counts |
| The eight "split" files | 236 | 236 | same |
| Removed with scripts | 37 files, 337 | 37 files, 337 | same |
| Deleted from `test_backbone.py` | 5 | 5 | 17 → 12 |
| Added with the guards | 3 | 3 | |
| Audit tests moved to the archive | 2 files, 4 | 2 files, 4 | `R100` renames to `docs/archive/audit_gate/test_audit/` |
| **Collected now** | lists file: 23 files, 319. PR text: 315 | **21 files, 315** | `pytest --collect-only` |

Every per-file count in the lists file equals the measured count (116 files checked; no mismatch).
2,064 − 1,170 − 236 − 337 − 5 = 316; + 3 = 319; − 4 = 315. Decision 7's "15 files, 237 tests" and
"9 files, 253 tests" both reproduce (212 + 25; 236 + 17).

**The lists file is out of date against the tree** (finding F1): its table ends at 23 files / 319, its
text says the audit tests "are still in place", it has a section "Still in place, for the document half",
its coverage line says "319 tests", and its item 5 says "`main` holds 319 tests after step 2".

Full suite: **315 passed, 0 failed, 0 skipped** (8.6 s, xdist). This was on the local interpreter
(Python 3.11.6, numpy 2.4.6, scipy 1.17.1, torch 2.7.1, botorch 0.18.1: the pinned versions),
without `pytest-timeout`, which is not installed here.

Coverage (`--cov=fanopt --cov-report=term-missing`): 96 % overall, 1,589 statements.

| Module | Cover | Uncovered |
|---|---|---|
| `bo/backbone.py` | 70 % | 161–165 `infer_reference_point`; 185–186 `_normalize`; 191–195 `fit_gp`; 215–228 `fit_saas_gp`; 233–236 `_trust_region_bounds`; 270–312 `propose_candidates` |
| `physical/mass_properties.py` | 79 % | 58 `mean_thickness_m`; 81–97 `fit_print_mass_model` |

All others are 96 % or higher (`bo/selection.py` 96 %, `cfd/correlation.py` 98 %, `cfd/airfoil_mesh.py`
99 %, `geometry/voxel_mesh.py` 99 %, the rest 100 %). `mass_properties.py` is a new module below the
§5.1 bar; the ADR's "as carried out" note records this and the operator accepted the ADR with it.

Other figures in the ADR: `src/fanopt` is now 3,597 lines (ADR: "about 4,200"); 19,160 lines were
deleted from `src/` (ADR: "about 18,000 of 22,200"; the base held 22,748). The ADR's "roughly 450–550
tests" is 315; the lists file says so (with the stale 319).

## 7. Imports and dead references [ran]

- Every module under `src/fanopt` imports. AST scan of `src`, `tests`, `scripts`: no import of a
  `fanopt` name that does not exist; no inline import anywhere (§4.1).
- Stale prose that remains (the change says some does). None of it affects behaviour:

| File:line | Says |
|---|---|
| `src/fanopt/__init__.py:3–13` | "Canonical specification: docs/plan_R11.md", `docs/locks_index.md`, `docs/reviews/`; describes subpackages as CadQuery generator, SU2 wrappers + "canonical J_fan post-processor", IMU/acoustic/anemometer, Drive IO / Colab helpers — none on `main` |
| `src/fanopt/bo/backbone.py:1–13, 56, 112–113, 136, 260` | "Phase 4 BO backbone … Stage-2 optimizer engine"; three objectives `J_fan`, `I_wrist`, panel deflection; SU2 |
| `src/fanopt/cfd/correlation.py:1, 10–11, 32` | "report-final.md §Phase 3"; "MACH=0.0064 … MACH=1e-9, force ~ O(1e14)"; "§Phase 3: R² ≥ 0.4" |
| `src/fanopt/cfd/airfoil_mesh.py:5–7` | the removed NACA benchmark, "Spike 0.6c.2", PyFR, G4 GPU |
| `src/fanopt/cfd/mesh.py:1, 6, 8` | "Phase 5, Tier 0/1", "the CadQuery generator", "SU2 configs" |
| `src/fanopt/physical/fab_noise.py:1–40, 118–137, 203` | `docs/spike_0_5_protocol.md`, `docs/plan_R11.md`, `scripts/run_spike_0_5.py`, `scripts/run_spike_0_3_baseline.py`, `data/spike_0_5/results.json`, "10-blade fan", J_fan gain |
| `src/fanopt/topopt/material.py:22` | `fanopt.geometry.schema` (removed) |
| `src/fanopt/topopt/plate_bending.py:2, 4`; `simp.py:2` | "report-final.md §3.1 / §9.2", FEniCSx |
| `src/fanopt/utils/ledger.py:1, 7–12, 44, 71, 120, 140–153, 265–266` | "Drive/JSONL", `docs/plan_R11.md §Phase 4 step 51`, "Round-9 H16 lock", Phase 0/4 |
| `scripts/make_bambu_template.py:5, 9` | `build_print_blades.py` (removed) |
| `tests/conftest.py:1` | "Phase 0 stub" |
| `tests/test_scripts/conftest.py:5` | `import spike_0_2_analyze` (removed script) |
| `tests/test_physical/test_fab_noise.py:3–7`; `test_plate_bending.py:1`; `test_cfd/test_correlation.py:1` | archived plan paths, "Phase 3" |

  The sweep listed the two `conftest.py` docstrings as optional (its edit 23). The rest could not be
  touched without editing kept modules, which the ADR forbids in this step; they belong to each
  module's decision-4 fix or to the ADR that unfreezes it. `CLAUDE.md` §4.3's own rule (no bare round
  labels) is met: `ledger.py` uses "Round-9 H16".
- No reference to `configs/`, `notebooks/` or `environment.yml` remains in `src`, `scripts`, `tests`.
  `CLAUDE.md` §4.2 and §8 keep the template and notebook rules for future use and say none exist now.

## 8. Plumbing [read; import scan ran]

Third-party packages imported by what remains, against `pyproject.toml` and `constraints-ci.txt`:

| Import | Used by | Declared | Pinned |
|---|---|---|---|
| numpy, scipy | most modules | core | yes |
| torch, botorch, gpytorch | `bo/backbone.py` | `bo` | yes |
| gmsh | `cfd/airfoil_mesh.py`, `cfd/mesh.py`, `test_mesh.py` | `cfd` (new in this change) | yes |
| skfem | `topopt/fea.py`, `test_fea.py` | `topopt` | yes |
| skimage, manifold3d | `geometry/to_stl.py`, `geometry/voxel_mesh.py` | `stl` | yes |
| pytest, pytest-cov, pytest-xdist | tests, `addopts = -n auto` | `dev` | yes |

- Nothing imported is undeclared. Declared with no direct importer: `numpyro` (`bo` extra) and the
  `jax`/`jaxlib` pins. In the installed botorch 0.18.1, `botorch/models/fully_bayesian.py` imports
  numpyro/jax, and `backbone.py` imports from that file, so they are needed transitively. The sweep
  (E.1, edit 7) said to leave them until the backbone fix. Not a finding.
- `pytest-timeout` is installed by the workflow line but is in no extra and has no pin; the workflow
  passes `--timeout`. Unchanged from the base.
- `.pre-commit-config.yaml`: `types-PyYAML` in the mypy hook is now unused (the sweep noted it). The new
  `exclude: ^docs/archive/` is the documents side.
- `pyproject.toml`: description, removed `[project.urls]`, five dependencies, `cfd` extra, comments and
  the four markers all follow the sweep's edits 1–8. `--strict-markers` stays and no test uses a marker.
  Left as they were: `version = "1.0.0"`, "Development Status :: 4 - Beta", and the Python 3.10
  classifier (sweep: operator's call).
- `constraints-ci.txt`: the 15 pins the sweep named are gone; nothing else changed.
- `.gitignore`: follows the sweep's edits 12–16. The SU2 output names and `.ipynb_checkpoints/` stay,
  as the sweep said.
- Workflow: install line and step name follow edits 9–10. No step is pointless: the system-library
  step is still needed for gmsh (its package list may be longer than gmsh needs; the sweep said to trim
  only after a green run), `fetch-depth: 0` serves the test-change report.
- **Would a fresh install pass?** By reasoning only (nothing was installed): the workflow line installs
  every package the import scan found, at the pins this machine has, and the suite passes here on those
  versions with Python 3.11. So yes for CI. The README quick start is the same line without the CPU
  torch step, which is fine outside CI. One caveat, from memory and not checked: `numpy==2.4.6` does
  not support Python 3.10, while `requires-python = ">=3.10"`; the README line would fail on 3.10.
  This predates the change.

## 9. Spikes and data [ran]

`git diff --stat pre-step2...HEAD -- spikes`: one added line in
`spikes/2026-12-solver-go-no-go/README.md` and the new `mesh/blade.su2.gz` (1,778,392 bytes). Nothing
else under `spikes/` changed. `gzip -t` passes; the unpacked stream is byte-identical to
`runs/blade.su2` (`cmp` silent; SHA-256 `43c5dadc…d963d` both), for the working file and for the
committed blob. `runs/` was not touched. The 1.78 MB file is under the 2 MB pre-commit limit.

Data: `data/phase3_sweep/`, `data/spike_0_6c/`, `data/spike_0_6d/` are gone from `data/` (decisions 11,
21); `data/campaign_trapezoid/`, `data/stage4_to/`, `data/v2_w1/` and a new `data/README.md` remain.
Their content is the other reviewer's.

## 10. Claims in the pull-request description

| Claim | Verdict | Measured |
|---|---|---|
| Removed 78 modules | TRUE | 78 deleted under `src/`, equal to the listed names |
| Removed 43 of 45 scripts | TRUE | 45 at the base, 43 deleted, 2 remain |
| Removed all 22 notebooks | TRUE | 22 `.ipynb` + `notebooks/README.md` |
| Removed all of `configs/` | TRUE | 11 files |
| Removed `environment.yml` | TRUE | |
| Removed 114 test files | IMPRECISE | 114 deleted; 2 more test files (audit) moved to the archive, so `tests/` lost 116 |
| Kept 19 modules and 2 scripts | TRUE | 19 + 2 |
| Before: 2,064 collected | TRUE | 2,064 |
| After: 315 passing, none skipped | TRUE | 315 passed, 0 failed, 0 skipped. The lists file says 319 |
| `test_backbone.py` 17 → 12 by deletion only | TRUE | 0 lines added, 111 deleted |
| "No assertion in any surviving test was changed" | TRUE | 15 files identical; 2 with additions only; 1 with deletions only |
| `bo/backbone.py` coverage 70 % | TRUE | 70 % (38 of 127 missed) |
| `mass_properties.py` coverage 79 % | TRUE | 79 % (12 of 57 missed) |

## 11. Does the result obey the direction? [ran grep, then read]

`docs/direction.md` and ADR-0014: blade count, length, pitch are open (D4); the V1 score is not the
objective (B8); the simulation regime is open (E6). No lock constant for 12 blades, 13.3°, Mach 1e-9,
or a 20 mm clamp exists in code. What remains:

| Where | What | Knowingly kept? |
|---|---|---|
| `src/fanopt/bo/backbone.py:56–57` | `OBJECTIVE_SIGNS = (1.0, -1.0, -1.0)` commented "(J_fan, I_wrist, structural)", the default of `to_maximization`; `propose_candidates` centres the trust region on `incumbent_objective` "(default `J_fan`)" | Yes: kept with fix; the fix (single-objective path, trust region off) addresses it. `test_to_maximization_flips_minimize_objectives` pins the three-objective default and will be named in that fix's proposal |
| `src/fanopt/cfd/correlation.py:31` | `R2_RETENTION_THRESHOLD = 0.4`, the V1 Phase-3 gate, used by `correlate`; pinned by `test_correlation.py:95–96` | Yes: the fix removes `correlate` |
| `src/fanopt/physical/fab_noise.py` | `BladeMeasurements.j_fan_proxy`, `FabNoiseResult.j_fan_cv`, `CV_GATE_PCT`, `N_BLADES_REQUIRED = 3`, a pass/fail gate on the V1 score; pinned throughout `test_fab_noise.py` | Yes: the fix keeps only `coefficient_of_variation_pct` |
| `src/fanopt/utils/ledger.py:168–175` | `LedgerRow` fields `J_fan`, `J_fan_delta`, `J_fan_cycle_variance`, `I_wrist_kgm2`; `test_ledger.py:181, 188` writes `J_fan` | Partly: kept with fix, but the listed fix (hashing, dedup, numpy ints, truncated line, schema check) does not mention the V1 objective fields. They are needed to read the V1 ledgers kept as records |
| `scripts/make_print_plate.py:53` | `--copies` defaults to 12; `test_main_writes_twelve_copies` asserts `rep["copies"] == 12` | **Slipped through.** Decision 8 keeps the script without mentioning the default. The vetting report (`4_geometry_print.md` line 450) lists it as a place where "12 blades" lives. Blade count is open (D4) |
| `tests/test_physical/test_mass_properties.py:79–84, 135–158` | New known-answer tests use `blade_count=12`, `pitch_rad=radians(13.3)`, span 20–220 mm | Test inputs to functions that take these as arguments; no default in code. Acceptable, but the test names ("fan_of_twelve_trapezoids") carry V1 values into new tests |
| `tests/test_geometry/test_to_stl.py:106`; `test_ledger.py:166` | "0.22 m → 220 mm"; `blade_count: 10` | Arbitrary inputs to a unit-scaling test and a hash test; not a dependence |
| `src/fanopt/cfd/mesh.py`, `cfd/airfoil_mesh.py` | Write `.su2` meshes; marker names `fan_surface`, `farfield` | Yes: `mesh.py` frozen until the simulation ADR; `airfoil_mesh.py` verified "geometry only" |
| Prose in section 7's table | States the V1 objective, plans and solver settings in the present tense | Not addressed by the ADR text for code (decision 22 covers documents only) |

Nothing computes a signed-force objective, sets a Mach number, or builds a blade.

## Findings

| # | Severity | What | Where | Evidence |
|---|---|---|---|---|
| F1 | SHOULD-FIX | The lists file states an end state that is not the tree: 23 test files and 319 tests, audit tests "still in place", coverage "319 tests", "`main` holds 319 tests". Actual: 21 files, 315 tests; the audit tests are in `docs/archive/audit_gate/`. The file's first paragraph says it states what was done, and §5.4 point 6 wants the before/after count reported | `docs/adr/0013-v1-retirement-lists.md` lines 238–243, 442–447, 456, 477 | `pytest --collect-only`: 315 in 21 files; `git diff -M --name-status` shows `R100 tests/test_audit/* → docs/archive/audit_gate/test_audit/*` |
| F2 | SHOULD-FIX (BLOCKER by the letter of decision 7; needs the operator's explicit word) | Five tests of the kept `bo/backbone.py` were deleted. Decision 7: "Tests of kept code stay as they are"; Consequences: "Tests are removed with the code they test". The tests could not run without the removed `bo/codec.py`, and rewriting them would break the same decision, so the ADR conflicts with itself here. Disclosed by name in the lists file, not in the ADR. Result: `fit_gp`, `fit_saas_gp`, `propose_candidates`, `infer_reference_point` untested, coverage 70 % | `tests/test_bo/test_backbone.py`; lists file "Lost (5)" | `git diff v1-final HEAD`: 0 added, 111 deleted; coverage run |
| F3 | SHOULD-FIX | `make_print_plate.py` defaults to 12 copies and a kept test pins 12. Blade count is open (ADR-0014 D4). Not mentioned by ADR-0013 or the ledger row; the script is not in the decision-4 fix list, so nothing schedules it | `scripts/make_print_plate.py:53`; `tests/test_scripts/test_make_print_plate.py:51–54` | grep; `4_geometry_print.md:450` |
| F4 | SHOULD-FIX | Stale prose in kept code: `fanopt/__init__.py` names archived plans as the canonical specification and describes removed subpackage contents; module docstrings cite `report-final.md`, `plan_R11.md`, removed scripts and modules, Mach 1e-9 and `J_fan` as current. Cannot be fixed in this step for frozen modules, but `__init__.py` and the two `conftest.py` are not vetted modules and no later change is scheduled to correct them | Table in section 7 | `git grep` |
| F5 | NOTE | `bo/selection.py` (new) imports from `cfd/correlation.py`, which is "kept with fix, not yet made"; §7.6 says such a module is not built on until the fix lands. Inherited from `redo_validation.py`; the functions imported are the ones the fix keeps. No record of the exception | `src/fanopt/bo/selection.py:12`; ledger rows 106, 123 | read |
| F6 | NOTE | `mass_properties.py` is a new module at 79 %, under the §5.1 bar. `mean_thickness_m` is also untested and is not named in the ADR note or the lists file. `select_diverse`'s two early-return branches are uncovered | `mass_properties.py:58, 81–97`; `selection.py:47, 49` | coverage run |
| F7 | NOTE | `LedgerRow` keeps `J_fan*` and `I_wrist_kgm2` fields; the decision-4 fix for `ledger.py` does not mention them | `src/fanopt/utils/ledger.py:168–175` | read |
| F8 | NOTE | New known-answer tests use the V1 fan (12 blades, 13.3°, 20–220 mm) as their worked case and say so in test names | `tests/test_physical/test_mass_properties.py:79–84, 135–158` | read |
| F9 | NOTE | Plumbing leftovers: `types-PyYAML` in the mypy hook is unused; `pytest-timeout` is installed by CI without a pin or an extra; `requires-python >= 3.10` with a numpy pin that (from memory, unchecked) needs 3.11; `version 1.0.0` / "Beta" for a package that can no longer build a blade | `.pre-commit-config.yaml`, `.github/workflows/tests.yml`, `pyproject.toml`, `constraints-ci.txt` | read |
| F10 | NOTE | ADR figures that did not come true: "about 4,200 lines" is 3,597; "450–550 tests" is 315; PR text "114 test files" omits the 2 audit files moved | ADR-0013 Consequences; PR text | `wc -l`; collection |
| F11 | NOTE | Four decision-4 removals have not landed, so `correlate`, `carved_blade_mesh`, `laplacian_smooth` and the `fab_noise` gate are still importable on `main`. This is the ADR's stated order (step 3), recorded as "Fix not yet made" in the ledger | ledger rows 106, 156, 178 | read |

No finding shows a surviving test bent, a kept module altered beyond the guards, a wrong count in the
removal, or a broken import.
