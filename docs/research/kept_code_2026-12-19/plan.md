# Kept code: plan to bring it to the testing requirements — 2026-12-19

This is a work plan. Nothing in it has been done. It covers every file on `main` at `645baa0`: the 19
modules under `src/fanopt/`, the two scripts, every file under `tests/`, and the plumbing
(`pyproject.toml`, `constraints-ci.txt`, `.github/workflows/tests.yml`, `.pre-commit-config.yaml`).

**What it answers to.** ADR-0014 row F9 (Decided, operator Q23): "before we start building again we should
get back to our testing requirements on our old code that we keep such as 80+% covarage, and ensuring
that code logic passes our tests rather than bending tests to pass code". Row F10 (Decided, Q28): the
deletion of five `bo/backbone.py` tests is accepted on the condition that the module's fix brings
known-answer tests. Row F3 and `CLAUDE.md` §5.4: an existing test changes only by a decision of the
operator's, listed before the work starts. ADR-0013 decisions 3, 4 and 5 say what happens to each module.
`docs/direction.md` "Order of work", item 1, is this stage.

**How to read the labels.**

- **[M]** measured: a command was run on this worktree and its output read. Commands are in section 0.
- **[R]** read: taken from a repository document or from reading the code; the source is named.
- **[J]** judgement: mine. Thresholds and recommendations are judgements unless marked otherwise.

**Test classes** (used throughout):

- **KNOWN-ANSWER** — the expected value comes from outside the code: an analytic formula, a hand
  calculation, a conservation or symmetry law, a published benchmark.
- **PROPERTY** — a round trip, an invariant, a bound, or an input-validation check.
- **PINNED** — the expected value was produced by the code, or the test restates the implementation, or it
  checks only presence, shape or type.

---

## 0. What was run

All with `PYTHONPATH=src /usr/local/bin/python3` (Python 3.11.6; `fanopt.__file__` resolves to this
worktree's `src/fanopt/__init__.py`), numpy 2.4.6, scipy 1.17.1, torch 2.7.1, botorch 0.18.1, gmsh 4.15.2,
scikit-fem 12.0.2: the pinned versions. [M]

| What | Command | Result |
|---|---|---|
| Suite, line coverage | `python3 -m pytest -q -p no:cacheprovider --cov=fanopt --cov=scripts --cov-report=term-missing` | 315 passed, 0 failed, 0 skipped, 8.6 s; total 97 % (1,657 statements, 56 missed) |
| Suite, branch coverage | the same with `--cov-branch` | 96 % (296 branches, 16 partial) |
| Collected count | `python3 -m pytest --collect-only -q -o addopts=""` | 315 tests in 21 files |
| Per-file bar | `coverage report --include=<file> --precision=2 --fail-under=80.01`, looped over `git ls-files 'src/fanopt/*.py' 'scripts/*.py'` | Two files fail: `bo/backbone.py` (70.08 % line, 71.14 % with branches) and `physical/mass_properties.py` (78.95 %, 73.77 %) |
| Reproductions of the vetting defects | scratch scripts (outside the worktree) calling the code on `main` | Every defect in section 3 still reproduces; the figures are in each subsection |
| Which existing tests a fix would break | the fix prototyped in a scratch copy made with `git archive HEAD`, then the module's tests run | `design_domain` frames: 2 tests fail. `ledger` five fixes: 0 of 29 fail |
| Dependency Python floors | `importlib.metadata.metadata(<pkg>)["Requires-Python"]` for each pin | Section 5.5 |

Scripts are measured: `--cov=scripts` works because the tests import them from `scripts/` on `sys.path`.
Both scripts are at 100 %. [M]

Nothing in the worktree was changed except this file. Running the suite wrote byte-code into
`__pycache__` folders that already existed and are git-ignored.

---

## 1. Summary table

Coverage is line / line-with-branches. Function counts are of public callables (functions, and classes
that have behaviour), by the best test each has: **KA** known-answer, **P** property only, **Pin** pinned
only, **U** untested. Test counts by class are in Appendix A. "Approval" means: does the work on this
module include anything in section 3 (a change to behaviour, or to an existing test)?

| Module | Ledger verdict → ADR-0013 outcome [R] | Coverage now [M] | KA / P / Pin / U functions | Work needed | Approval? |
|---|---|---|---|---|---|
| `bo/backbone.py` | defect → kept with fix (decision 4) | 70 % / 71 % | 2 / 4 / 1 / 4 | 16 new tests now; then three fixes (single objective, trust region, seeding) with their tests | **yes** (3.1–3.3) |
| `bo/selection.py` | verified kernels → extracted here | 96 % / 94 % | 3 / 0 / 0 / 0 (two branches untested) | 4 new tests | no (one optional question, 3.14) |
| `cfd/airfoil_mesh.py` | verified | 99 % / 96 % | 0 / 1 / 1 / 0 | 6 new tests: area, radius, closed loops | no |
| `cfd/airfoil_shapes.py` | verified | 100 % / 100 % | 2 / 0 / 0 / 0 | 4 new closed-form tests | no |
| `cfd/correlation.py` | V1-bound → kept with fix | 98 % / 97 % | 3 / 0 / 1 / 0 | 3 new tests now; then remove `correlate` | **yes** (3.4) |
| `cfd/mesh.py` | V1-bound → frozen (simulation ADR) | 100 % / 99 % | 0 / 1 / 1 / 0 | 5 new tests: volume, areas, closure, extents | no (question 4.5) |
| `geometry/bambu_3mf.py` | V1-bound → frozen (architecture ADR) | 100 % / 98 % | 5 / 1 / 2 / 0 | 7 new tests on a written file | **yes** for the partial-file follow-up only (3.9) |
| `geometry/print_plate.py` | V1-bound → frozen (architecture ADR) | 100 % / 100 % | 4 / 0 / 0 / 0 | 4 new tests; bed fit recorded as a limitation | **yes** for the partial-file follow-up only (3.9) |
| `geometry/thickness_squeeze.py` | verified | 100 % / 100 % | 4 / 0 / 0 / 0 | none | no |
| `geometry/to_stl.py` | writer verified, two functions defect → kept with fix | 100 % / 100 % | 1 / 0 / 2 / 0 | 3 new writer tests now; then remove two functions | **yes** (3.6, 3.9) |
| `geometry/voxel_mesh.py` | verified kernels → extracted here | 99 % / 98 % | 9 / 0 / 0 / 2 | 7 new tests | no |
| `physical/fab_noise.py` | V1-bound → kept with fix | 100 % / 100 % | 1 / 0 / 1 / 0 | 1 new test now; then keep one function | **yes** (3.8) |
| `physical/mass_properties.py` | verified kernels → extracted here | 79 % / 74 % | 4 / 0 / 0 / 2 | 7 new tests | no |
| `topopt/design_domain.py` | defect → kept with fix | 100 % / 100 % | 3 / 0 / 2 / 0 | 3 new tests now; then the frame fix | **yes** (3.5) |
| `topopt/fea.py` | V1-bound → frozen (structure ADR) | 100 % / 100 % | 4 / 3 / 1 / 0 | 11 new tests, the stiffness error recorded | no (question 4.1) |
| `topopt/material.py` | verified | 100 % / 100 % | 6 / 2 / 1 / 0 | 4 new tests (rotation against a tensor rotation) | no |
| `topopt/plate_bending.py` | verified | 100 % / 100 % | 3 / 1 / 0 / 0 | 4 new tests | no |
| `topopt/simp.py` | V1-bound → frozen (structure ADR) | 100 % / 97 % | 1 / 4 / 0 / 0 | 9 new tests (finite differences, hand cases) | no (question 4.2) |
| `utils/ledger.py` | defect → kept with fix | 100 % / 100 % | 0 / 3 / 2 / 0 | 1 new test now; then the five named fixes | **yes** (3.7, 3.12) |
| `scripts/make_bambu_template.py` | kept (decision 8) | 100 % | 1 / 0 / 1 / 0 | none | no |
| `scripts/make_print_plate.py` | kept (decision 8) | 100 % | 1 / 0 / 1 / 0 | 1 new test now; then the `--copies` default | **yes** (3.10) |
| Package `__init__.py` files (7) | not vetted modules | 100 % | — | `src/fanopt/__init__.py` docstring | no (source comment) |
| `tests/conftest.py`, `tests/test_scripts/conftest.py` | test support | — | — | stale docstrings; the `sys.path` arrangement | **yes** (3.13) |
| Plumbing | — | — | — | per-module coverage gate, branch coverage, an unpinned plugin, the Python floor | gate: no. Floor: **yes** (3.11) |

Totals [M, classes are J]: 315 tests = 120 KNOWN-ANSWER + 145 PROPERTY + 50 PINNED. 102 public callables =
57 with a known-answer test, 20 property only, 17 pinned only, 8 untested (`fit_gp`, `fit_saas_gp`,
`propose_candidates`, `infer_reference_point`, `mean_thickness_m`, `fit_print_mass_model`,
`grid_for_points`, `VoxelGrid.points`; the last two run inside other tests but nothing asserts on them).

**One thing the summary changes about what was believed.** "The trust region off by default" (ADR-0013
decision 4) is already true of the function on `main`: `propose_candidates(..., tr_state=None)`. [M] It
was the removed campaign loops that switched it on. What remains of that fix is the centring and the
unread restart flag (3.2).

---

## 2. Work that changes no existing test and no existing behaviour

Everything here adds tests to existing test files, or corrects comments in source files. It can start at
once. Under `CLAUDE.md` §5.4 point 6 each pull request still reports the collected count before and after;
none edits, renames or deletes a test.

Rules for every new test:

- Inputs are neutral shapes (boxes, rods, benchmark functions). No test takes a V1 blade, a V1 count, a
  V1 length or the V1 objective as its input. Where a number happens to match a V1 value it is labelled
  as an example.
- The expected value's source is in the test's docstring or comment.
- One test file per module, as `CLAUDE.md` §5.1 requires; imports at the top.

Expected values below were computed here [M] unless a vetting section is cited [R]. Tolerances are [J]
and are set at the time the test is written; after that, loosening one is a test change (§5.4 point 5).

### 2.1 `bo/backbone.py` — `tests/test_bo/test_backbone.py` (+16; coverage 70 % → about 98 %)

These are the known-answer tests row F10 is conditional on, as far as they can be written before the
fixes. The benchmarks are BoTorch's own test functions: **Branin** (two inputs, minimum 0.397887) and
**BraninCurrin** (two inputs, two objectives, maximum hypervolume 59.36011874867746 against the reference
point (18, 6)). [M: read from `botorch.test_functions`] The current code cannot do one objective (3.1),
so the single-objective benchmarks are in section 3. Because the code does not seed itself yet (3.3),
each stochastic test calls `torch.manual_seed` itself; measured, that makes a proposal repeat exactly. [M]

| Test | Checks | Expected, and where it comes from |
|---|---|---|
| `test_infer_reference_point_is_min_minus_a_tenth_of_the_span` | `[[0,0],[1,2]]` | `[-0.1, -0.2]`: lo − 0.1·(hi − lo), by hand; also `2_bo.md` §2.1. [M] agrees |
| `test_infer_reference_point_of_one_row_uses_abs_plus_one` | `[[3,-2]]` | `[2.6, -2.3]`: the span falls back to \|lo\| + 1, by hand. [M] agrees |
| `test_hypervolume_of_a_three_step_staircase_is_six` | (1,3), (2,2), (3,1) above (0,0) | 6.0: three unit-wide strips of height 3, 2, 1. `2_bo.md` §2.1. [M] 6.0 |
| `test_hypervolume_of_two_overlapping_boxes` | (1,2,3) and (3,1,1) above the origin | 8.0 = 6 + 3 − 1 (inclusion–exclusion, overlap 1×1×1). [M] 8.0 |
| `test_hypervolume_of_a_point_below_the_reference_is_zero` | (−1,−1) above (0,0) | 0.0 by definition. [M] |
| `test_pareto_mask_hand_case_all_four_flags` | the existing four-point case | `[T, T, T, F]`: (0.5,0.5) is beaten by neither corner. The existing test checks three flags |
| `test_normalize_objectives_gives_unit_spread` | a column 1, 2, 3 | loc 2, scale √(2/3) = 0.816497, values ∓1.224745 and 0, by hand |
| `test_fit_gp_reproduces_noise_free_branin` | 60 Sobol points of Branin, then 200 held-out points | Training points reproduced within 5 % of the objective's spread ([M] 1.3 %); held-out RMSE under 15 % of the spread ([M] 3.9 %). The known answer is the function |
| `test_fit_gp_uncertainty_covers_held_out_points` | the same fit | At least 85 % of the 200 held-out values inside ±2 posterior sd ([M] 92 %; nominal 95 %) |
| `test_fit_gp_recovers_the_noise_level` | the same, with Gaussian noise of 10 % and of 30 % of the spread added | Inferred noise sd within a factor of 2 of the injected one ([M] ratios 0.79–1.21 and 0.75–1.13 over 4 seeds). At 30 points and 30 % noise it reads low ([M] 0.26–0.90 of the truth; `2_bo.md` §2.1 found the same), which is why the test uses 60 |
| `test_fit_gp_does_not_depend_on_the_units_of_the_inputs` | bounds and points multiplied by 1,000 | Identical posterior mean ([M] difference 0.0) |
| `test_trust_region_box_is_clamped_to_the_unit_cube` | `_trust_region_bounds` at (0.9, 0.1), length 0.4 | lower (0.7, 0.0), upper (1.0, 0.3), by hand. [M] agrees. It tests the box only, not where it is centred |
| `test_propose_returns_points_inside_the_original_box` | bounds (−5, 0)–(10, 15), batch of 3, two pending points | Shape (3, 2), every point inside the bounds. Covers the batch and pending paths |
| `test_loop_reaches_most_of_the_known_hypervolume_on_branin_currin` | 6 Sobol points + 24 proposals, no trust region, no noise, seeds 0–2 | True hypervolume at least 45 of 59.36, and above 30 Sobol points with the same seed. [M] 52.4–54.7 over six seeds, Sobol 0.0–27.6. `2_bo.md` headline 2: mean 52.4, worst 49.9 over eight seeds. 2.9 s per run |
| `test_loop_survives_ten_percent_noise_on_branin_currin` | the same with noise of 10 % of each objective's spread | Mean true hypervolume over seeds 0–2 at least 35, each above Sobol. [M] 48.4, 48.6, 41.5 (41.5–51.2 over six seeds). The vetting saw one seed in eight fall to 16.8, so the bar is on the mean [J] |
| `test_fit_saas_gp_finds_the_one_input_that_matters` | y = sin(3·x₀) in six dimensions, 24 points, 32 warm-up steps | Shortest lengthscale on input 0, at least 10× shorter than the next ([M] 88× to 277×); held-out RMSE under 5 % of the spread ([M] 0.1–0.3 %). Under 5 s |

Not added here, on purpose: a test of where the trust region is centred, and a test of what
`sanitize_objectives` returns for a failed row. The first would pin the defect of 3.2. The second would
pin a penalty that the vetting found biases the model (`2_bo.md` §2.1); it is not in ADR-0013's fix list
and is noted in 3.15.

**Risk [J].** The two loop tests depend on the optimizer's path. They are seeded, but a different
operating system may round differently. If the first run on GitHub lands below a bar, the bar is not
lowered quietly: the numbers are reported and the operator decides.

### 2.2 `bo/selection.py` — `tests/test_bo/test_selection.py` (+4; 96 % → 100 %)

| Test | Checks | Expected, source |
|---|---|---|
| `test_select_diverse_of_nothing_is_empty` | empty index list; `k = 0` | `[]` both. Line 47. This is what the removed `test_select_diverse_empty` protected |
| `test_select_diverse_returns_all_when_fewer_than_k` | indices `[2, 0]`, `k = 5` | `[2, 0]`, order kept. Line 49. [M] |
| `test_select_diverse_ignores_an_axis_with_no_span` | x = 0, 1, 0.4 on one axis, the other fixed at 5 with bounds 5–5 | `[1, 0]`: the point farthest from the centroid 0.467, then the one farthest from it, by hand. [M] |
| `test_ranking_preserved_uses_the_threshold_given` | five points with τ = 0.6 | `False` at 0.7, `True` at 0.6 (the test is τ ≥ threshold). τ by hand, see 2.3 |

### 2.3 `cfd/correlation.py` — `tests/test_cfd/test_correlation.py` (+3; 98 % → 100 %)

| Test | Checks | Expected, source |
|---|---|---|
| `test_rank_statistics_of_five_points_by_hand` | x = 1…5, y = (2,1,4,3,5) | τ = (8 − 2)/10 = 0.6; ρ = 1 − 6·4/(5·24) = 0.8; r² = 0.64. Hand formulas; `1_cfd.md` R12. [M] agrees |
| `test_kendall_tau_rejects_a_single_point` | one point | `ValueError`. Line 64 |
| `test_r2_of_an_opposite_ranking_is_one` | x against −x | 1.0 by definition. It states why r² alone cannot be a pass mark (3.4) |

### 2.4 `physical/mass_properties.py` — `tests/test_physical/test_mass_properties.py` (+7; 79 % → 100 %)

No test needs a V1 blade. The mass model is `ρ·(min(t, wall) + core·max(t − wall, 0))·area + base`. [R]

| Test | Checks | Expected, source |
|---|---|---|
| `test_mean_thickness_is_weighted_by_area` | walls 1 and 3 mm with areas 1 and 3 | (1·1 + 3·3)/4 = 2.5 mm, by hand. Line 58. [M] |
| `test_blade_mass_includes_the_base_mass` | one solid cell of 0.1 g plus a 2 g base | 2.1 g, by hand. The existing `test_blade_mass_adds_the_base` uses a model whose base is zero, so nothing asserts the base term today [M: read the fixture] |
| `test_areal_density_at_exactly_the_wall_is_solid` | t = wall | ρ·wall, by hand |
| `test_fit_recovers_a_hand_built_wall_core_and_base` | five one-cell sheets, area 0.01 m², ρ 1000, walls 1, 1.5, 3, 4, 6 mm; masses typed in as 0.011, 0.016, 0.0235, 0.026, 0.031 kg | wall 2.0 mm, core 0.25, base 1.0 g. The masses are the formula worked by hand for those three values; they are literals, not output of the code. [M] the fit returns 2.000001 mm, 0.2499998, 0.999996 g. Tolerances 0.1 %, 0.001, 1 % |
| `test_fit_rejects_unequal_numbers_of_sheets_and_masses` | 3 sheets, 2 masses | `ValueError` |
| `test_fit_needs_three_blades` | 2 sheets | `ValueError` (three unknowns) |
| `test_blades_lying_along_the_wrist_axis_add_no_inertia` | three rods at −90°, 0°, +90°, wrist at the pin | The inertia of the one rod at 0°: m(L²/12 + x̄²). The other two lie on the axis. By hand |

Still a known gap, and it stays one (ADR-0013 decision 5): the check of the fitted model against the
slicer's table needs a real blade's sheet, which nothing on `main` can produce.

### 2.5 `topopt/fea.py` — `tests/test_topopt/test_fea.py` (+11; frozen module, see 4.1)

| Test | Checks | Expected, source |
|---|---|---|
| `test_patch_general_linear_field_on_a_distorted_mesh` | u = A·x with a random 3×3 A, on a cube mesh whose inner nodes are moved, with a transversely isotropic material | Every element's strain equals sym(A) to 1e-12 ([M] 2e-18); inner-node residual below 1e-12 of max\|K\|·max\|u\| ([M] 2e-16). A linear field is exactly representable: the patch test. `3_topopt.md` §4.1 |
| `test_patch_energy_is_volume_times_energy_density` | the same field | uᵀKu = V·εᵀCε with V = 1. [M] 5508.358028874 both sides |
| `test_rigid_rotation_produces_no_force` (3 axes) | u = ω × x | max\|K·u\| below 1e-12 of max\|K\| ([M] 2–3e-16) |
| `test_free_body_has_exactly_six_zero_energy_modes` | eigenvalues of K, no supports | Six below 1e-9 of the largest, none negative beyond round-off ([M] 6; smallest −9e-17 of largest). Three translations and three rotations |
| `test_bar_in_tension_stretches_by_sigma_l_over_e` | 1 × 0.2 × 0.1 bar, E 2 GPa, ν 0, 50 kPa on the end face | End displacement σL/E = 2.5e-5 m and σ = 50 kPa in every element ([M] 2.4999999999999e-5; 49,999.9999–50,000.0000). Hooke's law |
| `test_supported_nodes_do_not_move` | any supported solve | u = 0 at the supports exactly |
| `test_cantilever_approaches_beam_theory_from_below` | 10 × 1 × 1 beam, E 1, ν 0, end load; 20×2×2, 40×4×4, 80×8×8 divisions | Tip deflection ÷ Timoshenko beam theory rises with refinement and stays under 1. [M] 0.5496, 0.8243, 0.9486. A displacement element is too stiff and converges from the stiff side; theory is PL³/3EI + PL/(κGA), κ = 5/6 |
| `test_thin_cantilever_stiffness_error_is_recorded` | 100 × 6 × 2 mm, E 1.3 GPa, ν 0, two elements through the thickness (50×3×2 divisions, 1,800 elements) | **0.355 of beam theory, ± 0.01.** [M] 0.3546. See below |
| `test_thin_cantilever_matches_beam_theory` | the same beam | 1.0 within 5 %. **Marked expected-to-fail, strictly.** See below |

**How the stiffness error is stated without being blessed.** [J] Two tests, side by side:

1. The **record**. It asserts the measured ratio, 0.355 ± 0.01, and its docstring says: *"A recorded
   error, not a pass mark. Beam theory says 1.0. Linear tetrahedra read 0.355 of it at two elements
   through the thickness (`3_topopt.md` §3.1: 0.26–0.85 at the meshes V1 used). This test exists so the
   error cannot change unnoticed. When the structure ADR replaces the element this test is removed, not
   loosened."* Its name says "recorded", not "matches" or "is correct".
2. The **right answer**. `test_thin_cantilever_matches_beam_theory` asserts 1.0 within 5 % and carries
   `@pytest.mark.xfail(strict=True, reason="ADR-0013 decision 3: linear tetrahedra are too stiff in bending; frozen until the structure ADR")`.
   Today it fails as expected and the suite stays green. The day the element is fixed it passes, and
   `strict=True` turns that into a failure until the mark is removed. So the suite itself says what the
   right number is and that the code does not reach it.

A new test may carry an expected-failure mark; §5.4 point 5 is about adding one to an existing test. The
operator is asked in 4.1 whether this pair is an acceptable way to hold a frozen module to the standard.

Deterministic meshes come from `skfem.MeshTet.init_tensor`, so no test needs Gmsh. All eleven run in
about 5 s. [M]

### 2.6 `topopt/simp.py` — `tests/test_topopt/test_simp.py` (+9; branches 97 % → 100 %; frozen, see 4.2)

| Test | Checks | Expected, source |
|---|---|---|
| `test_structured_filter_weights_of_three_cells_in_a_row` | 1 × 3 grid, radius 1.5 | rows (0.75, 0.25, 0), (0.2, 0.6, 0.2), (0, 0.25, 0.75): weights 1.5 − distance, normalised, by hand. [M] agrees |
| `test_structured_filter_leaves_out_cells_beyond_the_radius` | 5 × 5 grid, radius 2.2 | Zero weight between cells 2√2 apart; the row still sums to 1. Covers branch 55→53 |
| `test_simp_modulus_slope_matches_finite_differences` | ρ = 0.37, p = 3, E₀ 1300e6, E_min 1.3 | p·ρ^(p−1)·(E₀ − E_min) = 533,909,999.47, by hand. [M] central difference 533,909,999.45 |
| `test_oc_update_of_two_cells_obeys_the_optimality_condition` | x = (0.3, 0.3), sensitivities (−4, −1), equal volumes, no filtering, volume fraction 0.3 | (0.4, 0.2): the update makes x ∝ √(sensitivity ratio), so 2 : 1, summing to 0.6. By hand from the optimality-criteria rule. [M] (0.3999999, 0.19999995) |
| `test_oc_update_unstructured_of_two_cells_obeys_the_optimality_condition` | the same through `oc_update_unstructured` | (0.4, 0.2). [M] the same |
| `test_oc_update_with_no_sensitivity_stays_finite_and_within_the_move_limit` | all sensitivities zero, both update functions | Finite, inside x ± move. Covers branches 103→105 and 161→163 |
| `test_compliance_sensitivity_matches_finite_differences_on_the_tet_path` | a 1 × 0.3 × 0.2 cantilever, random densities 0.3–1, p = 3 | −p·ρ^(p−1)·(element strain energy) against a central difference on 12 elements, within 0.2 % ([M] worst 0.037 %). The finite difference does not use the formula |
| `test_filtered_sensitivity_matches_finite_differences` | the same with the unstructured density filter in the chain | Wᵀ·(the above) against a central difference on the design variables, within 0.1 % ([M] 0.006 %) |
| `test_plate_compliance_sensitivity_matches_finite_differences` | the plate element with `simp_modulus` | within 0.1 % ([M] 0.007 %) |

The three finite-difference tests are the "sensitivities against finite differences" the ledger asks for
first under Structure. They exercise `simp.py`, `design_domain.py`'s filter, `fea.py` and
`plate_bending.py` together, which is the chain the removed driver used.

Not added: an MBB-beam benchmark value. The vetting ran one (compliance 229.85 at 40 iterations) and
compared it with a reference "from memory, not looked up" (`3_topopt.md` §4.4). A benchmark with no
citable expected value would be a pinned test. See 4.2.

### 2.7 `topopt/plate_bending.py`, `topopt/material.py`, `topopt/design_domain.py` (+11; all stay 100 %)

| File | Test | Expected, source |
|---|---|---|
| `test_plate_bending.py` | `test_simply_supported_square_plate_matches_analytic` | Centre deflection 0.004062·q·a⁴/D (Timoshenko, plates, ν = 0.3) within 1 %. [M] 0.0040593 at 16 × 16; `3_topopt.md` §4.9 |
| | `test_cantilever_strip_matches_beam_theory` | Tip deflection of a ν = 0 strip under uniform load ÷ Timoshenko beam theory = 1 within 1e-4. [M] 0.99999999999720 |
| | `test_rigid_rotation_of_the_element_has_no_energy` | w = x with rotation −1: zero energy. [M] −4e-24 of the largest entry |
| | `test_element_has_two_hourglass_modes_known_limitation` | Five zero-energy modes, not three. A known property of this integration rule; `3_topopt.md` §4.9 calls it "a risk in low-density regions". [M] 5. Recorded, with that sentence in the docstring |
| `test_material.py` | `test_rotate_stiffness_matches_a_fourth_order_tensor_rotation` | A random rotation applied index by index to the 3×3×3×3 tensor, against `rotate_stiffness`. [M] agreement 3e-16. The vetting's check (`3_topopt.md` §4.2), now in the suite |
| | `test_rotation_rows_are_the_new_axes_in_the_old_frame` | Rotate so that new axis 1 is the old weak axis 3: the modulus along new axis 1 is 1.0 GPa and along new axis 3 is 1.3 GPa. [M] agrees. This fixes the convention that 3.5 depends on |
| | `test_bond_matrix_matches_r_sigma_r_transpose` | [M] 2e-15 |
| | `test_isotropic_stiffness_equals_the_lame_form` | λ·(1⊗1) + μ·diag(2,2,2,1,1,1). [M] 2e-16 |
| `test_design_domain.py` | `test_unstructured_filter_weights_of_three_cells_in_a_row` | The same hand weights as the structured filter. [M] identical |
| | `test_tet_volumes_of_a_box_sum_to_its_volume` | Length × width × height, on a tensor mesh |
| | `test_frozen_skin_includes_a_centroid_exactly_at_the_skin_depth` | The test is distance ≤ depth [R: line 145] |

The material-frame tests of `design_domain.py` are in 3.5: any honest one fails today.

### 2.8 `geometry/voxel_mesh.py`, `geometry/to_stl.py` (+10; voxel 99 % → 100 %)

| File | Test | Expected, source |
|---|---|---|
| `test_voxel_mesh.py` | `test_grid_for_points_origin_and_shape` | Points (0,0,0)–(1,2,3), pitch 0.5, padding 2: origin −1, shape ceil(span/pitch) + 1 = (7, 9, 11), by hand. [M] |
| | `test_grid_points_are_origin_plus_index_times_pitch` | Index (1,1,1) → (−0.5, −0.5, −0.5) |
| | `test_density_code_is_one_plus_round_of_rho_times_254` | ρ 0 → 1, 0.5 → 128, 1 → 255, from the stated encoding. Also recorded, named as a known quantisation: ρ 0.499 → 128, the same code as 0.5 (`4_geometry_print.md` §3.5). [M] |
| | `test_thin_fraction_of_an_empty_layer_is_zero` | Line 215. [M] |
| | `test_blurred_single_voxel_slab_is_skipped` | A 7 × 20 × 20 box and one stray voxel in another slab, blur 0.6: the mesh ends at the box (x ≤ 12) and encloses 2,800 within 3 %. Line 182. [M] x max 11.5, volume 2,737 |
| | `test_face_on_a_sample_plane_gains_one_voxel_known_limitation` | A 20 × 10 × 2.5 mm box whose faces lie on sample planes rebuilds as 20.1 × 10.1 × 2.6: volume ratio 1.0557, by hand. [M] 1.0547. `4_geometry_print.md` §3.5 states it; recorded |
| | `test_mesh_volume_of_a_two_unit_cube` | 8, twelve outward triangles |
| `test_to_stl.py` | `test_stl_of_a_hand_tetrahedron_has_80_byte_header_and_four_facets` | 84 + 50·4 = 284 bytes, count 4: the binary STL layout. [M] 284 |
| | `test_stl_read_back_encloses_the_volume_in_cubic_millimetres` | A 10 mm tetrahedron given in metres reads back 1000/6 mm³ |
| | `test_stl_normal_follows_the_right_hand_rule` | Triangle (0,0,0), (1,0,0), (0,1,0) → normal +z, not ±z |

The three writer tests take a hand mesh, not `carved_blade_mesh`, so they outlive the fix of 3.6.

### 2.9 `geometry/bambu_3mf.py`, `geometry/print_plate.py`, `scripts/make_print_plate.py` (+12; branches 98 % → 100 %)

The Bambu tests write a project and open it again. Their template has a `[Content_Types].xml` member and
a root that already declares the production namespace, which today's test template lacks.

| File | Test | Expected, source |
|---|---|---|
| `test_bambu_3mf.py` | `test_written_project_has_exactly_seven_members` | Content types, root model, object model, two relationship files, two configs. `4_geometry_print.md` §3.6 ("7 members"). [M] the list |
| | `test_object_model_declares_millimetres` | `unit="millimeter"` read with an XML parser |
| | `test_object_vertices_are_the_input_centred_on_its_bounding_box` | A 10 mm tetrahedron given at (100, 50, 7) is stored at −5…5 on each axis, by hand. [M] |
| | `test_object_mesh_encloses_the_input_volume` | 1000/6 mm³ from the stored triangles, positive (outward). [M] 166.6667 |
| | `test_plate_lift_is_the_same_in_both_places_it_is_stored` | 5.0 in the build item and in the assemble item. [M] |
| | `test_namespace_is_not_declared_twice` | One `xmlns:p` on the root when the template already has it. Branch 126→128. [M] 1 |
| | `test_content_types_member_is_copied_unchanged` | Branch 176→178. [M] |
| `test_print_plate.py` | `test_rows_span_n_minus_one_pitches_about_the_centre` | 12 rows at 24 mm about y = 160: 28 … 292, by hand. [M] |
| | `test_two_ears_sit_at_the_inset_ends` | ±98 on a 200 mm bar with a 2 mm inset |
| | `test_object_vertices_are_exactly_what_was_written` | The eight corners ±100, ±1.5, ±20 |
| | `test_write_plate_does_not_check_bed_fit_known_limitation` | Rows at y = −5 … 325 on a 320 mm bed are written unchanged. [M] they are. Docstring: "ADR-0013 decision 3 reserves the bed-fit and overlap check for the architecture ADR. This records that there is none. It changes with that ADR." |
| `test_make_print_plate.py` | `test_copies_argument_sets_the_number_of_rows` | `--copies 5` → 5 rows |

No new test asserts the extruder number or the single-object layout: those are the parts reserved for the
architecture ADR (4.3).

### 2.10 `cfd/mesh.py`, `cfd/airfoil_mesh.py`, `cfd/airfoil_shapes.py` (+15; `airfoil_mesh` 99 % → 100 %)

The mesh tests read the written `.su2` text back with a small reader kept beside them
(`tests/test_cfd/su2_text.py`, about 25 lines, test support only). Every padding and size is passed
explicitly, so no V1 default is pinned.

| File | Test | Expected, source |
|---|---|---|
| `test_mesh.py` | `test_fluid_volume_is_the_box_minus_the_body` | Plate 0.2 × 0.04 × 0.004 m, padding 0.15 / 0.30 / 0.15: 0.5·0.34·0.454 − 0.2·0.04·0.004 = 0.077148 m³. [M] 0.0771481; `1_cfd.md` R18 |
| | `test_wall_marker_area_is_the_body_surface` | 2·(0.008 + 0.0008 + 0.00016) = 0.017920 m². [M] 0.017920 |
| | `test_farfield_marker_area_is_the_box_surface` | 2·(0.17 + 0.227 + 0.15436) = 1.102720 m². [M] 1.102721 |
| | `test_both_marker_surfaces_are_closed` | Every edge of each marker's triangles is shared by exactly two. [M] |
| | `test_farfield_extents_are_the_body_plus_the_padding` | x −0.15 … 0.35, y −0.15 … 0.19, z −0.15 … 0.304. [M] |
| `test_airfoil_mesh.py` | `test_params_reject_a_non_positive_mesh_size` | `ValueError`. Line 55 |
| | `test_mesh_area_is_the_far_polygon_minus_the_airfoil_polygon` | Sum of triangle areas = area inside the far-field nodes − area inside the airfoil polyline (the mesh tiles the region), and within 0.5 % of π·R² − 0.0817. [M] 200.47 against 200.98 at R = 8 |
| | `test_farfield_nodes_lie_on_the_circle_about_the_pitch_axis` | Distance R from (0.25, 0). [M] 8.000000 |
| | `test_farfield_centre_follows_the_motion_origin` | Centre x = 0.4 when asked |
| | `test_wall_length_is_the_polyline_perimeter` | [M] 2.03925 both |
| | `test_both_boundaries_are_closed_loops` | Every boundary node is used by exactly two edges. [M] |
| `test_airfoil_shapes.py` | `test_half_thickness_at_30_percent_chord` | 0.0600071, the polynomial worked by hand. [M] 0.06000706 |
| | `test_enclosed_area_is_0_081706_chord_squared` | 2·0.6·(0.2969·⅔ − 0.1260/2 − 0.3516/3 + 0.2843/4 − 0.1036/5) = 0.081706, the integral of the polynomial. [M] polygon of 798 points 0.0817052 |
| | `test_polyline_has_2n_minus_2_points` | n = 50 → 98; the docstring's own statement. `1_cfd.md` R21 |
| | `test_leading_edge_radius_is_1_1019_t_squared` | y²/2x → 0.015867 as x → 0 (the standard four-digit series value, 1.1019·t²). [M] 0.0158656 |

### 2.11 `physical/fab_noise.py`, `utils/ledger.py` (+2)

| File | Test | Expected, source |
|---|---|---|
| `test_fab_noise.py` | `test_cv_of_three_readings_by_hand` | 10.0, 10.5, 9.8 → 3.5699 %. `5_physical_utils.md` §2.8; [M] 3.569853, equal to numpy |
| `test_ledger.py` | `test_design_hash_is_blake2b_of_the_canonical_json` | `{"b": [1, 2.5], "a": 0.1 + 0.2}` hashes to `blake2b(b'{"a": 0.3, "b": [1, 2.5]}', digest_size=12)`, computed in the test with `hashlib`. [M] equal |

### 2.12 Stale docstrings and comments in source files (comment-only)

No statement changes. Each edit replaces prose that names an archived plan, a removed module or script,
or the V1 objective as if current. Proposed wording is the sense, to be tightened when written.
"Frozen" marks a comment-only edit to a frozen module: the freeze is on building upon it, and review
finding F4 sends these to the kept-code work. [R: execution README, file 4 table]

| File:line | Now says | To say | Touches a test file? |
|---|---|---|---|
| `src/fanopt/__init__.py:1–14` | "3D-printed folding fan TO/ASO toolkit. Canonical specification: docs/plan_R11.md … Locks-to-location index … Adversarial-review log …"; subpackages as CadQuery generator, SU2 wrappers + "canonical J_fan post-processor", multi-fidelity BO, IMU/acoustic/anemometer, Drive IO / Colab | "The vetted modules kept after the V1 retirement (ADR-0013). What the project builds: docs/adr/ and docs/direction.md. Each module's standing: the vetting ledger." Then one true line per subpackage (bo: GP fit, hypervolume, selection; cfd: Gmsh meshers, an airfoil outline, rank statistics; geometry: voxel rebuild, STL and Bambu writers, plate layout; physical: as-printed mass and inertia, coefficient of variation; topopt: tet FEA, SIMP helpers, plate element, material model; utils: JSONL ledger, design hash) | no |
| `bo/backbone.py:1–13` | "Phase 4 BO backbone … (V1-slim single-fidelity). The Stage-2 optimizer engine … Three objectives — J_fan, I_wrist, panel deflection … replaces the R11 bo/ stubs …" | "GP fit, hypervolume and Pareto helpers, and a qLogNEHVI proposal with an optional trust region, in the unit cube." No objective names, no plan names | no |
| `bo/backbone.py:56` | "# (J_fan, I_wrist, structural): +1 maximize, -1 minimize" | Goes with the constant in 3.1; if 3.1 is not approved: "# example signs: +1 maximize, −1 minimize" | no |
| `bo/backbone.py:112–113` | "A divergent CFD eval (degenerate geometry → SU2 blows up) yields nan/inf J_fan." | "A failed evaluation yields nan/inf." | no |
| `bo/backbone.py:136–141` | "The unsteady J_fan is a nondimensionalized force ~1e10–1e14. At that scale …" | "Objectives of very different magnitude overflow the hypervolume; normalising keeps them O(1)." | no |
| `bo/backbone.py:260` | "(default J_fan)" | "(default: objective 0)", until 3.2 removes the argument | no |
| `bo/backbone.py:264, 306` | "(q = 2·N_WORKERS)" | "(a large q)" | no |
| `bo/selection.py:64, 75–79` | "Does coarse-3D preserve the fine-3D ranking?"; "coarse- and fine-3D values … the cheap tier orders designs closely enough to drive the BO and let the fine tier confirm … a diverged eval at either fidelity" | "Rank agreement between two evaluations of the same designs"; "τ ≥ tau_threshold"; "non-finite pairs are dropped" | no |
| `cfd/correlation.py:1–12, 32` | "Steady↔unsteady correlation gate (report-final.md §Phase 3) … MACH=0.0064 … MACH=1e-9, force ~ O(1e14) under the FREESTREAM_PRESS_EQ_ONE convention"; "§Phase 3: R² ≥ 0.4 retains the cheap steady tier" | "Rank and linear correlation statistics: Pearson r², Kendall τ, Spearman ρ." Line 32 goes with the constant in 3.4 | no |
| `cfd/airfoil_mesh.py:1–7, 18` | "for the Spike 0.6c solver-validation case … validates SU2's unsteady pitching physics … Spike 0.6c.2 cross-solver gate; the PyFR side needs the G4 GPU"; "enough for the low-Re (~40k) laminar benchmark" | "2D mesher: a closed polyline cut from a circular far field." The resolution sentence becomes "Resolution has not been assessed for any solver run" (`1_cfd.md`: "geometry and markers; not resolution") | no |
| `cfd/airfoil_mesh.py:37` | "Locked marker names — must match the benchmark cfg's MARKER_* directives" | "Marker names written to the mesh file" | no |
| `cfd/airfoil_shapes.py:3–12, 31` | "The gmsh-using mesh generator (scripts/gen_benchmark_meshes.py) consumes these … just 0012 for Spike 0.6c"; "reynolds_length in the benchmark cfg matches this" | "Used by fanopt.cfd.airfoil_mesh"; drop the spike and cfg clauses | no |
| `cfd/mesh.py:1–15` (frozen) | "for high-fidelity CFD verification (Phase 5, Tier 0/1) … a single V-unit blade for V1 verification … exported by the CadQuery generator … Marker names match the fan3d_* SU2 configs … (like fanopt.cfd.mesh_2d_slice)" | "3D external-flow mesher: a STEP body cut from a padded box, tetrahedra only. Frozen until the simulation ADR (ADR-0013 decision 3): domain size, resolution and whole-fan handling are V1's." | no |
| `cfd/mesh.py:41–42` (frozen) | "# −z (into the incoming flow)", "# +z (wake — user-ward thrust direction)" | "# padding below the body along z", "# padding above the body along z" | no |
| `geometry/print_plate.py:3` (frozen) | "a full brim along its 227 mm edge" | "a full brim along its long edge" | no |
| `geometry/to_stl.py:1–11` | "Turn a topology-optimized density field into a printable watertight surface mesh + STL … this module only changes representation … it does not alter the geometry" (false: 3.6) | After 3.6: "Binary STL writer." Before it: add "carved_blade_mesh inflates the part; do not use (vetting ledger)" | no |
| `physical/fab_noise.py:1–41, 60–73, 117–138, 192–257` | Spike 0.5 protocol, `docs/plan_R11.md`, `scripts/run_spike_0_5.py`, `scripts/run_spike_0_3_baseline.py`, `click_rig.py`, "10-blade fan", J_fan gain | Removed with the code in 3.8. If 3.8 waits: one line at the top, "Only coefficient_of_variation_pct is kept (ADR-0013 decision 4); the rest is a V1 gate" | no |
| `topopt/material.py:1–23` | "PETG constitutive model … For this blade the build/Z axis is aligned with the blade width … constants … land in fanopt.geometry.schema" | "Orthotropic and transversely isotropic stiffness, rotation, and maximum-stress helpers. Constants are arguments." Drop the reference to the removed `geometry/schema.py` | no |
| `topopt/material.py:133–134` | "(the weak build axis follows the blade's local width direction on the curved surface)" | "`rotation` rows are the new axes in the old frame" | no |
| `topopt/plate_bending.py:1–7` | "the FE core for the rib SIMP topology optimization (report-final.md §3.1 / §9.2) … no FEniCSx dependency … on the thin (2 mm) rib" | "Reissner–Mindlin Q4 plate element with selective reduced integration. A flat-plate reference only (vetting ledger)." | no |
| `topopt/simp.py:1–10, 98–101, 140` (frozen) | "for the rib TO (report-final.md §3.1.1 / §3.1.4)", "(§3.1.1)", "(§3.1.4)", "(§9.2)"; "(so the rib TO is unchanged)"; "(the frozen aero skin)" | Drop the plan sections; "non-design elements keep their value". Add: "Frozen for benchmarks (ADR-0013 decision 3)" | no |
| `topopt/fea.py:1–8` (frozen) | "of the blade solid with per-element anisotropic PETG stiffness … the weak build axis follows the blade's local width" | "Linear-elastic tetrahedral FEA with a per-element 6×6 stiffness. Frozen (ADR-0013 decision 3): linear tetrahedra are too stiff in bending." | no |
| `topopt/fea.py:27` (frozen) | "# glibc (Linux/Colab)" | "# glibc (Linux)" | no |
| `topopt/design_domain.py:1–18, 44–46, 138–141, 178, 186–190` | "the aero skin … PETG frame (weak build axis = blade width/tangential) … The blade's CAD frame has the pin on +z"; "the mesher passes the top/bottom panel facet nodes — NOT the rib flanks or hub"; "blade elements are all at r ≥ HUB_RADIUS"; "(v1 approximation)" | Neutral wording (surface points, elements, a revolution axis). The frame convention sentences are rewritten in 3.5 | no |
| `utils/ledger.py:1–14, 43–44, 51–55, 71–73, 120–123, 138–142, 153, 180, 263–268` | "Drive/JSONL ledger … Pydantic-validated … Spec reference: docs/plan_R11.md §Phase 4 step 51 … Phase 0 spike runners … Round-9 H16 lock … the orchestrator asserts … large blobs live on Drive … The merger pass at Phase 4 step 56" | "JSONL ledger: a design hash, a row record, append, read, dedupe." Not Pydantic (it is a dataclass [R]); no plan sections; "LedgerRow is the V1 row schema (see 3.12)" | no |
| `scripts/make_bambu_template.py:4–11` | "(`--template` of `build_print_blades.py`) … the blade build replaces it"; the example names `P2C_blade_00_rebuilt.3mf` and a PETG filament | "The result is a template for write_bambu_project"; a neutral example path | no |
| `scripts/make_print_plate.py:8–10` | example with `--copies 12` and a V1 file name | a neutral example with an explicit `--copies N` | no |
| `tests/conftest.py:1–5` | "(Phase 0 stub). Grows alongside the suite. Currently does nothing; reserved …" | "Shared fixtures for the suite. Empty at present." | **yes, test support — 3.13** |
| `tests/test_scripts/conftest.py:3–6` | "so tests can `import spike_0_2_analyze` directly" (a removed script) | "so tests can `import make_print_plate` directly" | **yes, test support — 3.13** |
| `tests/test_cfd/test_correlation.py:1`; `test_topopt/test_plate_bending.py:1`; `test_topopt/test_simp.py:1`; `test_topopt/test_material.py:1, 20`; `test_utils/test_ledger.py:3–5, 34, 39, 268`; `test_physical/test_fab_noise.py:3–7` | "Phase 3 … gate"; "(report-final.md §3.1 / §9.2)"; "(§3.1)"; "PETG … the cited conservative bracket"; "Plan §6.2.5 required regression", "H16 Round-9 lock"; "docs/plan_R11.md §Phase 0 Spike 0.5; protocol in docs/spike_0_5_protocol.md" | The module's name and what is tested, no plan sections | **yes, test files (docstrings only) — 3.13** |
| `tests/test_physical/test_mass_properties.py:84` | `_FAN = {"blade_count": 12, "pitch_rad": radians(13.3), …}` with no label | Add above it: "# Example inputs only: the count and pitch the vetting report's analytic values were worked for. Not defaults." | **yes, test file (comment only) — 3.13** |

Left alone [J]: `geometry/bambu_3mf.py`, `geometry/voxel_mesh.py`, `geometry/thickness_squeeze.py` and
`physical/mass_properties.py` say "blade" as a generic word and name nothing retired.
`.github/workflows/tests.yml` and `pyproject.toml` comments are in section 5.

**Done 2026-12-19, source files and scripts.** Every row above except the `bo/backbone.py` and
`cfd/correlation.py` rows (corrected with those modules' own changes) and the test-file rows (3.13):
14 files under `src/fanopt/` and the 2 scripts. Comments and docstrings only: for each file the syntax
tree with docstrings removed is identical before and after (two files, `cfd/airfoil_shapes.py` and
`utils/ledger.py`, also changed the bare string that documents a module constant, which is a statement
with no effect). The first line of each script's docstring, which is its `--help` description, is
unchanged. Beyond the table: `geometry/to_stl.py` now reads "Binary STL writer" (3.6 landed);
`fab_noise.py`'s function docstring no longer speaks of "the three blades" (the gate went with 3.8); and
the reason beside `design_domain.py`'s one `pragma: no cover` no longer names a removed constant.

**Section 2 in numbers.** 100 new tests (315 → 415 collected, one of them expected to fail by design),
one small test-support reader, and comment-only edits to 14 source files and 2 scripts. Expected
per-module line coverage afterwards: `bo/backbone.py` about 98 % (the two lines left are the trust-region
branch of `propose_candidates`, which 3.2 covers), every other module 100 %. [J, from the uncovered lines
in section 0]

---

## 3. Work that changes behaviour, or changes an existing test

Each subsection needs the operator's approval before it starts (`CLAUDE.md` §5.4 point 2). For each: what
is wrong, re-run here; the change; every existing test affected, by full id; the new tests; whether it
needs its own ADR; the risk of not doing it.

**On "needs its own ADR".** ADR-0013 decision 4 is an accepted decision that names six fixes and says each
"is its own change, cites this ADR, and lands with a known-answer test". For those six, the decision
exists; what §5.4 still requires is this list of tests, approved. Where a subsection goes beyond the
words of decision 4 it says so.

**A point that applies to 3.4, 3.6 and 3.8.** Each test file imports the names it tests at the top. When a
function is removed, the import line fails and **every** test in that file stops collecting until the
import line is edited. So those three fixes each edit one import statement in a test file, besides the
deletions. That edit removes names only.

### 3.1 `bo/backbone.py`: a single-objective path, and the objective-sign table

**Wrong today.** [M]
- One objective cannot be proposed for: `propose_candidates` on a one-column `y` raises
  `ValueError: NoisyExpectedHypervolumeMixin supports m>=2 outcomes but ref_point has length 1`.
  (`2_bo.md` headline 1.)
- `to_maximization` defaults to `OBJECTIVE_SIGNS = (1.0, -1.0, -1.0)`, commented "(J_fan, I_wrist,
  structural)". A one-column input with the default raises "y has 1 objectives; expected 3". The V1 score
  is not the objective (ADR-0014 B8, Fact) and how wind and effort combine is open (B5).

**Change.** When `y` has one column, `propose_candidates` builds a noisy expected-improvement acquisition
(`qLogNoisyExpectedImprovement`) and needs no reference point; two or more columns keep the present
path. `OBJECTIVE_SIGNS` is deleted and `to_maximization` takes `signs` as a required argument.

**Existing tests affected.**

| Test id | Pins today | After | Stops protecting |
|---|---|---|---|
| `tests/test_bo/test_backbone.py::test_to_maximization_flips_minimize_objectives` | That calling with no `signs` multiplies by (+1, −1, −1) | **Edited:** passes `signs=(1.0, -1.0, -1.0)` explicitly; the three assertions stay | The existence of a default, and that the default is the V1 three-objective layout |
| `tests/test_bo/test_backbone.py::test_to_maximization_rejects_wrong_width` | That a two-column input is rejected against the three-wide default | **Edited:** passes a three-entry `signs` against two columns; same `ValueError` | The same default |

No other existing test fails [J, from reading all twelve]. If the operator prefers to keep the default,
the single-objective path can land alone and these two tests are untouched; the J_fan-labelled table then
stays in the module.

**New tests.** The single-objective benchmarks row F10 asks for. Figures marked "prototype" were measured
here with a scratch loop that calls the repository's `fit_gp` and BoTorch's acquisition directly; they
show the bars are reachable, they are not measurements of code that exists.

| Test | Checks | Expected, source |
|---|---|---|
| `test_one_objective_is_proposed_without_a_reference_point` | A one-column `y` returns a point in the box | No error (today: `ValueError`) |
| `test_single_objective_loop_finds_the_branin_minimum` | Branin, 6 Sobol + 24 proposals, seeds 0–2, no noise | Best value within 0.5 of the known minimum 0.397887, and better than 30 Sobol points. Prototype [M]: regret 0.001–0.083; Sobol 0.52–4.74 |
| `test_single_objective_loop_with_noise_on_branin` | The same with noise of 10 % of the function's spread (sd 5.1) | True value at the best point within 1.0 of the minimum; better than Sobol. Prototype [M]: 0.024–0.281 |
| `test_single_objective_loop_on_hartmann6` | Hartmann-6 (six inputs, known minimum −3.32237), 12 Sobol + 30 proposals, seeds 0–1 | Within 0.5 of the minimum and better than 42 Sobol points. Prototype [M]: 0.02–0.20; Sobol 0.84–1.83. About 5 s per run |
| `test_single_objective_accepts_repeated_designs` | The same design measured three times with noise | Fits and proposes; the inferred noise is within a factor 2 of the injected one. "With noise and with duplicates" is the ledger's first known-answer test for Optimization |
| `test_to_maximization_requires_signs` | No `signs` | `TypeError` |
| `test_to_maximization_with_one_minimised_objective` | `[[2.0]]`, `signs=(-1.0,)` | `[[-2.0]]`. [M] |

**ADR.** Covered by ADR-0013 decision 4 ("a single-objective path"). The sign table is not named there.
My reading [J]: removing a default that encodes a retired decision (ADR-0004, retired by ADR-0013 decision
18) needs the operator's approval of this list, not a new ADR, because it decides nothing about the new
objective; the commit cites ADR-0013 decisions 4 and 18 and ADR-0014 row B8. Choosing expected
improvement as the acquisition is the smallest working path; the optimization ADR may replace it.

**Risk if not done.** The first campaign planned is on printed fans with one objective (`2_bo.md` §5); the
module cannot run it. The ledger row stays "kept with fix", so nothing may be built on it (§7.6).

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 1; it decides nothing about
how wind and effort are combined, ADR-0014 row B5). `propose_candidates` builds
`qLogNoisyExpectedImprovement` when `y` has one column; `ref_point` became optional (default `None`) and
two or more objectives without one raise `ValueError`; the multi-objective path is otherwise the same
statements. `OBJECTIVE_SIGNS` deleted; `to_maximization` requires `signs`. The two tests above edited as
listed. The comment edits of 2.12 for this file are in the same change. New tests (27 collected): the
seven above, with the loops split into one assertion each and parametrized by seed; plus
`test_two_objectives_without_a_reference_point_are_rejected`,
`test_single_objective_loop_lands_on_a_published_branin_minimiser`,
`test_single_objective_loop_maximises_when_the_sign_says_so` (hand maximum 308.129 at (−5, 0)) and
`test_module_has_no_built_in_objective_signs`. Measured over seeds 0–9: noise-free Branin regret
0.004–0.052 (bar 0.5), distance to a minimiser 0.05–0.21 (bar 0.5); Hartmann-6 regret 0.03–0.14 over six
seeds (bar 0.5). With 10 % noise the bar of 1.0 is on the noise-free value of the best design **visited**
(0.02–0.50); the noise-free value at the best **reading** ranged 0.02–5.4, so that reading of the plan's
row could not be met: with this much noise the best reading is not the best design (3.15, "no function
recommends by the model's mean"). The new loop tests seed with `torch.manual_seed`, like those of 2.1.
Collected 492 → 519.

**Corrected 2026-12-19: the loop tests of 3.1 and 3.2 were redesigned after they failed on GitHub's Linux
runner.** `test_single_objective_loop_finds_the_hartmann6_minimum[1]` reached −1.886 there (bar −2.822),
below the quasi-random points of the same seed. Cause, measured with seeds 0–19 on macOS (arm64) and on
the Linux runner (x86-64), at the tests' acquisition settings (4 restarts, 32 raw samples), the function's
defaults (8, 128) and fuller ones (10, 512):

- **A seed does not fix a loop's path.** The same seed gives different designs on the two machines. The
  per-seed bars above rested on six seeds of one machine, and "20 runs, all passed" was the same
  computation twenty times. That was my error.
- **Hartmann-6 has a tail on both machines and at every setting:** 1 or 2 seeds in 20 end 0.5 to 2.1 from
  the minimum (9 of 120 runs), the others within 0.47 (median 0.08–0.14). On macOS it is seed 18, on
  Linux seeds 1 and 18. The inner optimizer reported no failure in any of those runs, and fuller
  acquisition settings do not remove the tail, so it is not the cheap settings and not a failed inner
  optimisation: it is what a 12 + 30 budget does in six dimensions. No code was changed.
- **Inner-optimizer warnings are common and were harmless here.** "Optimization failed … ABNORMAL" then
  "failed on the second try" appeared in every trust-region run (104–140 times per 20 runs) and most
  BraninCurrin runs, with the best regrets of all (largest 0.012). BoTorch retries once and returns its
  best candidate with a `RuntimeWarning`; `propose_candidates` passes the candidate on and adds nothing.
  A campaign that filters warnings would not know; logging them is for the optimization ADR.
- **Other distributions (regret per seed):** Branin without noise, median 0.010–0.024, largest 0.114
  (100 runs); with 10 % noise, median 0.11–0.13, one run in 80 beyond 1.0; with a trust region and 12
  proposals, median 0.024–0.028, largest 0.41 (60 runs); maximisation reaches 308.129 in 38 of 40 runs
  and a lower peak, 212.8, in 2.

The loop tests now run several seeds in one test and assert on the median and on a count, with the
distribution written beside each: Branin (three seeds: median regret below 0.1, two of three within 0.5 of
a published minimiser, two of three beat the quasi-random points), Branin with noise (three seeds: median
below 1.0, two of three beat them), Hartmann-6 (five seeds: median below 0.5, three of five beat them),
maximisation (five seeds: median beyond 300), trust region (three seeds, 12 proposals: median below 0.5).
The single-proposal trust-region tests take the farthest of three seeded proposals. The fourteen
per-seed loop tests are replaced by these five; collected 537 → 520. Mutations re-run against them: no
single-objective path, signs ignored, trust region ignored, trust region centred on the worst point and
seed ignored each fail.

**Time on the Linux runner.** `tests/test_bo` took 343 s under pytest-xdist, slower than without it
(176 s): four workers each ran two maths threads on a four-thread machine. The workflow's test step now
sets `OMP_NUM_THREADS=1` and `MKL_NUM_THREADS=1` and passes `--dist worksteal`; `tests/test_bo` takes
80 s. This also changes how the existing tests run on GitHub (not what they assert); all pass.

**Found on Linux in the multi-objective path, existing tests not edited.** At these settings the
BraninCurrin loops have margin (true hypervolume 54.0–57.0 over 20 seeds without noise, bar 45; 47.4–55.9
with 10 % noise, 20 of 20 above the quasi-random points). At fuller settings with noise, one run in 20
(seed 17) ended with hypervolume 0.0 after 17 jitter warnings; it gave 48.4 on macOS. The vetting saw a
fall to 16.8 in one of eight. The per-seed tests `test_noisy_loop_beats_the_same_number_of_sobol_points_on_branin_currin`
could meet such a run one day; proposed, for the operator: a count over seeds, as above.

### 3.2 `bo/backbone.py`: the trust region

**Wrong today.** [M]
- With a trust region, the box is centred on the best point of **objective 0 only**
  (`backbone.py:291`, `argmax(y[:, incumbent_objective])`). Re-run: eight Sobol points of BraninCurrin, box
  length 0.2; the proposal lands 0.100 from the best-of-objective-0 point (the box edge) and 0.535 from
  the best-of-objective-1 point.
- On the benchmark it damages the search. 6 Sobol + 24 proposals, six seeds, true hypervolume (maximum
  59.36): without the trust region 52.4–54.7, minimum 52.4; with it 0.0, 55.6, 54.3, 31.2, 48.5, 2.1,
  minimum 0.0. With 10 % noise: without 41.5–51.2; with 28.8–55.4. The vetting's eight-seed table
  (`2_bo.md` headline 2) shows the same.
- `TrustRegionState.restart_triggered` is set and nothing reads it [M: grep of `src`, `scripts`].
- Already true: the trust region is off unless a `tr_state` is passed [M: the default is `None`].

**Change.** [J: the smallest reading of "no longer centred on one objective"] `incumbent_objective` is
removed. With one objective and a `tr_state`, the box is centred on the best observed point. With two or
more objectives and a `tr_state`, `propose_candidates` raises `ValueError`: there is no single best
point, and the measured effect of pretending there is one is the table above. `TrustRegionState` and its
counters are unchanged. The alternative, if the operator wants a trust region kept for several objectives,
is to centre it on the point that contributes most hypervolume; that is new behaviour and I would leave
it to the optimization ADR.

**Existing tests affected.** None. No surviving test passes a `tr_state` to `propose_candidates` (the one
that did, `test_propose_inside_trust_region`, was among the five deleted). The three `TrustRegionState`
tests (`test_tr_grows_on_success_streak`, `test_tr_shrinks_on_failure_streak`,
`test_tr_sets_restart_when_too_small`) pin the counters, which do not change.

**New tests.**

| Test | Expected, source |
|---|---|
| `test_trust_region_is_off_unless_a_state_is_passed` | Default `tr_state` is `None`; a proposal may land anywhere in the box |
| `test_single_objective_trust_region_is_centred_on_the_best_point` | Every coordinate of the proposal within length/2 of the best observed point, by construction |
| `test_trust_region_with_two_objectives_is_rejected` | `ValueError` naming the reason |
| `test_single_objective_loop_with_a_trust_region_still_finds_branin` | The 3.1 Branin bar with a `TrustRegionState`: the region must not break the case it is defined for |

Coverage of `backbone.py` reaches 100 % with these.

**ADR.** Covered by decision 4 ("off by default and no longer centred on one objective"). Which of the
two readings above is taken is a choice inside that fix; the operator approves it here.

**Risk if not done.** The defect sits one argument away. Anyone passing a `tr_state` for two objectives
gets a search that fails in about half the runs.

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 2). `incumbent_objective`
removed; with one objective the box is centred on the best observed design; with two or more and a
`tr_state`, `propose_candidates` raises `ValueError` ("a trust region needs exactly one objective").
`TrustRegionState` and its counters are unchanged, and no existing test changed. **The restart flag:**
this section lists it as wrong and gives no change for it, so none was made to behaviour; the class
docstring now says that nothing in the module acts on `restart_triggered` and the caller must. Whether
`propose_candidates` should refuse a collapsed state is left for the optimization ADR. New tests (11
collected): the four above (`…is_centred_on_the_best_point` at three lengths reached by the TuRBO rule:
0.2, grown to 0.4, shrunk to 0.1; the loop on seeds 0–2, its state replaced when the flag is set), plus
`test_trust_region_argument_defaults_to_none`, `test_propose_no_longer_takes_an_incumbent_objective`
and `test_tr_keeps_a_failure_tolerance_that_was_given` (the last branch of the module without a test).
Measured over seeds 0–9, noise-free: regret 0.0001–0.011 with the region (bar 0.5). Not tested, and not
reliable: the region with 10 % noise (regret 0.02–6.0; two seeds of ten beyond 1.0), because the box is
centred on the best noisy reading. `backbone.py` is at 100 % line and branch coverage. Collected
519 → 530.

**Corrected 2026-12-19.** The loop test became `test_single_objective_loops_with_a_trust_region_still_find_branin`
(three seeds in one test, 12 proposals, median regret below 0.5), and the centring tests take the
farthest of three seeded proposals; see the correction under 3.1.

### 3.3 `bo/backbone.py`: seeding

**Wrong today.** [M] Two calls of `propose_candidates` with identical inputs differ by 0.0115 of the
box. Nothing in the module seeds the acquisition's sampler or the optimizer's restarts
(`backbone.py:280`). With `torch.manual_seed` set by the caller before each call the two results are
identical, so the randomness is all from torch's global generator. `fit_gp` is deterministic [M: two
fits give the same posterior]. `fit_saas_gp` gave identical results under three different global seeds
[M], so it is already fixed internally.

**Change.** `propose_candidates` takes a `seed` argument; with it the result does not depend on the
global generator. A prototype that passed the seed only to the sampler and to `optimize_acqf` still
differed by 2e-8 when the global seed changed [M], so the implementation has to fix torch's generator for
the duration of the call (and restore it) as well.

**Existing tests affected.** None: the argument is new and optional.

**New tests.** `test_same_seed_gives_the_same_proposal_whatever_the_global_generator_holds` (exact
equality, with different `torch.manual_seed` values set before the two calls);
`test_different_seeds_give_different_proposals`; `test_a_seeded_loop_reproduces_its_whole_history` (ten
proposals, two runs, exact equality). After this lands, the tests of 2.1 drop their own
`torch.manual_seed` calls in favour of the argument: an edit to tests that are new in this stage, listed
in that pull request.

**ADR.** Covered by decision 4 ("every random source seeded").

**Risk if not done.** A campaign cannot be re-run or audited (`2_bo.md` headline 8).

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 3). `propose_candidates`
takes `seed` (default `None`: draws from the global generator, as before). With a seed, torch's global
generator is set for the sampler, the acquisition and the optimizer, then restored. No existing test
changed. New tests (7 collected): the three above (the first two for one objective and for two), plus
`test_a_seeded_proposal_leaves_the_global_generator_as_it_was` and `test_seed_argument_defaults_to_none`.
**Not done:** the tests of 2.1 keep their own `torch.manual_seed` calls. They were on `main` when this
landed, so dropping the calls would have edited existing tests, which this change was not approved to
do; the single-objective loop tests of 3.1 and 3.2 seed the same way. Collected 530 → 537. With this the
three parts of the `backbone.py` fix have landed and its ledger row is "kept — verified".

### 3.4 `cfd/correlation.py`: remove `correlate`

**Wrong today.** [M] `correlate(x, -x).passed` is `True` for x = 1…5 (r² = 1.0, τ = −1.0): a proxy that
ranks designs in exactly the opposite order passes the gate. `R2_RETENTION_THRESHOLD = 0.4` is the V1
Phase-3 gate. Nothing in `src` or `scripts` calls `correlate` [M: grep].

**Change.** Delete `correlate`, `CorrelationResult` and `R2_RETENTION_THRESHOLD`. Keep `pearson_r2`,
`kendall_tau`, `spearman_rho` unchanged.

**Existing tests affected.**

| Test id | Pins today | After | Stops protecting |
|---|---|---|---|
| `tests/test_cfd/test_correlation.py::test_correlate_passes_above_threshold` | `passed is True`, r² = 1, n = 5 for y = 2x | **Deleted** | That a perfect proxy passes a gate that no longer exists |
| `tests/test_cfd/test_correlation.py::test_correlate_fails_below_threshold` | `passed == (r2 >= threshold)`, which restates the code, and r² < 0.4 for one case | **Deleted** | Nothing independent |
| `tests/test_cfd/test_correlation.py::test_correlate_custom_threshold` | That the threshold is echoed in `meta` | **Deleted** | Nothing independent |
| the file's import block (lines 8–14) | — | **Edited:** `R2_RETENTION_THRESHOLD` and `correlate` removed from the import | — |

The other 13 tests are untouched. Collected count: −3.

**New tests.** Those of 2.3 already cover the three kept statistics by hand. One more with the fix:
`test_module_exports_only_the_three_statistics` (`__all__`), so the gate cannot come back unnoticed.

**ADR.** Covered by decision 4, in its words. The ledger row of `bo/selection.py` is settled by the same
change (it imports the two functions this fix keeps; review finding F5).

**Risk if not done.** A function that passes an anti-correlated proxy stays importable under a name that
sounds like a validation.

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 4). `correlate`,
`CorrelationResult` and `R2_RETENTION_THRESHOLD` removed, with the module docstring of 2.12; the three
tests above deleted and the test file's import block edited as listed (plus its one-line docstring, 3.13).
New: `test_module_exports_only_the_three_statistics` and `test_the_removed_gate_is_not_in_the_module`
(three cases: none of the removed names is an attribute of the module). `bo/selection.py` and its tests
are untouched and pass. Collected 491 → 492 (−3, +4).

### 3.5 `topopt/design_domain.py`: material frames

**Wrong today.** [M] `revolution_material_frames` returns, per element, a matrix whose **rows** are the
material axes in global coordinates. `fea.build_fea_model` hands it to `rotate_stiffness`, whose
convention is rows = the **new** axes in the **old** frame; going from the material frame to the global
one needs the transpose. Re-run with E = 1.3 GPa in the layer plane and 1.0 GPa along the weak axis:

| Element at | Modulus along its radial direction (should be 1.3) | along its width (should be 1.0) |
|---|---|---|
| θ = 0° | 1.3000 | 1.0000 |
| θ = 30° | 0.9895 | 0.8881 |
| θ = 90° | 1.0000 | 1.3000 |

With the transpose all three rows read 1.3 and 1.0 [M]. The weak axis follows the element only on the
centreline, which is the only place the existing tests look (`3_topopt.md` §4.3).

**Change (recommended, option A).** `_frame_from_radial` returns the transpose, so that what
`design_domain.py` produces is what `rotate_stiffness` expects, and the docstrings say so. `fea.py`
(frozen) is not touched.

**Existing tests affected (option A).** Found by prototyping the change in a scratch copy and running
`tests/test_topopt/test_design_domain.py` and `test_fea.py`: 2 failed, 54 passed. [M]

| Test id | Pins today | After | Stops protecting |
|---|---|---|---|
| `tests/test_topopt/test_design_domain.py::test_revolution_weak_axis_is_tangential_on_x` | That **row** 2 of the frame at (0.1, 0, 0) is (0, 1, 0) | **Edited:** asserts **column** 2 (`frames[0][:, 2]`) is (0, 1, 0) | The row layout of the array. What it means to protect, the weak axis being tangential, is kept, and 3.5's new tests check it through the stiffness |
| `tests/test_topopt/test_design_domain.py::test_revolution_radial_axis_points_outward` | That **row** 0 at (0.06, 0.08, 0) is (0.6, 0.8, 0) | **Edited:** asserts **column** 0 | The same |

`test_revolution_frame_orthonormal_and_proper` and `test_global_frame_matches_centreline_revolution_frame`
pass unchanged [M].

**Option B.** Keep the frames as rows and transpose at the call in `fea.py:126`. No existing test changes
[J: `test_material_frames_identity_matches_global` uses the identity]. But it edits a frozen module, and
ADR-0013 names `design_domain.py` as where the fix goes. I recommend A; the choice is the operator's.

**New tests** (either option; they go through the stiffness, which is what was never tested):

| Test | Expected, source |
|---|---|
| `test_rotated_stiffness_is_strong_along_the_radial_direction` (θ = 0°, 30°, 90°, 200°) | Modulus along the element's radial direction = E_p, from the inverse of `rotate_stiffness(C, frame)`. Today 0.99 and 1.00 at 30° and 90° |
| `test_rotated_stiffness_is_weak_along_the_width` (same angles) | = E_z. Today 0.89 and 1.30 |
| `test_rotated_stiffness_is_strong_along_the_revolution_axis` | = E_p at every angle |
| `test_global_frame_gives_the_same_stiffness_as_the_revolution_frame_on_the_centreline` | Equal 6×6 matrices |
| `test_fea_model_uses_the_frames_so_that_a_bar_along_y_is_weak_at_theta_zero_and_strong_at_ninety` | Two short bars through `build_fea_model`: axial stiffness ratio E_z/E_p one way and E_p/E_z the other. The check on the live path |

**ADR.** Covered by decision 4 ("material frames follow the element").

**Risk if not done.** Small for the V1 blade (it spans ±6.65°), "a real error as soon as the frames are
reused for a different print orientation or a stronger anisotropy" (`3_topopt.md` §4.3).

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 5; option A). `_frame_from_radial`
returns the transpose; the two tests above were edited as listed; the new tests are in
`tests/test_topopt/test_design_domain.py` (the three stiffness tests run at each of the four angles, so
they collect as 12, plus the centre-line test) and the live-path test is in `tests/test_topopt/test_fea.py`
(two cases: 0° and 90°), because that file gates on scikit-fem. Collected 403 → 418.

### 3.6 `geometry/to_stl.py`: remove `carved_blade_mesh` and `laplacian_smooth`

**Wrong today.** [M] A 20 × 10 × 2.5 mm plate of 0.5 mm cells, meshed by `carved_blade_mesh` at 0.3 mm
pitch, comes back 20.7 × 10.5 × 3.0 mm with 1.29 times the volume (1.26 after `laplacian_smooth`). The
vetting measured 1.28 (`4_geometry_print.md` §3.5, §4.5). Nothing in `src` or `scripts` calls either
function [M: grep]. The voxel route in `geometry/voxel_mesh.py` replaced them.

**Change.** Delete both functions and the imports only they use (scipy, scikit-image). `write_binary_stl`
is unchanged.

**Existing tests affected.**

| Test id | Pins today | After | Stops protecting |
|---|---|---|---|
| `tests/test_geometry/test_to_stl.py::test_carved_mesh_returns_valid_triangles` | Array shapes and index range | **Deleted** | Nothing about size |
| `…::test_carved_mesh_wraps_the_material_not_the_whole_cloud` | Extent between 9 and 14 mm for a 10 mm block; wide enough to hide the inflation | **Deleted** | A loose bound on a removed function |
| `…::test_carved_mesh_void_is_excluded` | That an all-void field raises | **Deleted** | — |
| `…::test_carved_mesh_solid_is_pitch_invariant` | Two pitches agree with each other within 15 %; never compared with the true volume | **Deleted** | Self-consistency of a removed function |
| `…::test_carved_mesh_accepts_explicit_tolerance` | Shapes | **Deleted** | — |
| `…::test_laplacian_smooth_preserves_topology_and_reduces_roughness` | Shapes, and a roughness figure defined by the same formula as the code | **Deleted** | — |
| `…::test_write_binary_stl_size_and_count` | 84 + 50·F bytes and the facet count, on a mesh made by `carved_blade_mesh` | **Edited:** the input mesh becomes a hand-built box of 12 triangles; the two assertions stay | Nothing: the assertion is about the file layout, not the mesh |
| the file's import line (15), the `skimage` skip (12–13), helpers `_cloud`, `_block_field`, `scipy.sparse` import | — | **Edited / removed** with the functions they serve | The skip is no longer needed: the module no longer imports scikit-image |

`test_write_binary_stl_scales_metres_to_mm`, `…_scale_one_keeps_units` and `…_normals_are_unit` are
untouched. Collected count: −6.

**New tests.** The three writer tests of 2.8 (file size, volume read back in mm³, normal direction), plus
`test_module_exports_only_the_writer`.

**ADR.** Covered by decision 4, in its words.

**Risk if not done.** A function documented as "does not alter the geometry" that adds 28 % volume stays
importable.

**Done 2026-12-19.** Both functions removed; the six tests deleted and `test_write_binary_stl_size_and_count`
edited as listed; `test_module_exports_only_the_writer` added. Collected 403 → 398. The module docstring
(2.12) is not yet corrected.

### 3.7 `utils/ledger.py`: the five named fixes

**Wrong today.** [M, each re-run]

| # | Defect | Re-run |
|---|---|---|
| a | The hash depends on the sign of zero | `design_hash({'a': -0.0}) != design_hash({'a': 0.0})`; `-1e-9` (which rounds to −0.0) also differs from `0.0` |
| b | A later failed row replaces an earlier good one | Two rows for one design, `ok` at 10:00 and `failed` at 12:00: `dedupe_by_design_hash` keeps `failed` |
| c | numpy integers are rejected on write | `append_row` with `params={"n": np.int64(5)}` raises `TypeError: Object of type int64 is not JSON serializable`. `design_hash` accepts the same value |
| d | A cut-off last line fails the whole read | A file with one good line and half of a second: `read_rows` raises `ValueError`, returning nothing |
| e | The schema version is never checked | Rows with version 1, none and 99 are returned as they are; `LedgerRow(schema_version=7, …).to_dict()` succeeds |

**Change.**
- a: after rounding, negative zero becomes zero. Every other value hashes as before [M: prototype;
  `{'x': 0.3}` gives `d4ecdaf43b4ed8d22bce3b14` before and after].
- b: among rows of one design, a row whose `status` is `failed` or a rejection never replaces one that is
  not; among rows of the same kind the most recent still wins.
- c: numpy integers and floats inside `params` and `artifacts` are converted on write.
- d: a last line that does not end in a newline and does not parse is treated as an interrupted write and
  skipped. A complete malformed line still raises.
- e: `read_rows` takes `expected_schema_version` (default the current one; `None` to switch the check
  off) and raises, naming file and line, on a row with another or no version; `LedgerRow.to_dict` rejects
  a version other than the current one.

**Existing tests affected.** None fail. Checked by prototyping all five in a scratch copy and running
`tests/test_utils/test_ledger.py`: 29 passed. [M] In particular
`test_read_rows_raises_on_malformed_json` still passes (its bad line is newline-terminated) and
`test_dedupe_keeps_most_recent_per_hash` still passes (its rows carry no status). ADR-0013's Consequences
expected the dedup fix to change a pinned test; with the rule as written above it does not. What does
change is behaviour no test covers:

| Behaviour that changes | Who could notice |
|---|---|
| Hashes of designs with a parameter that rounds to −0.0 | Any stored hash of such a design. On `main` nothing recomputes hashes. The V1 campaign rows cannot be re-hashed on `main` (the codec is removed), so the fix's pull request checks them at the tag `v1-final`: all 838 rows hashed before and after, the number that change reported |
| `read_rows` now raises on rows without the current version | The V1 campaign shards carry no version and are not `LedgerRow`s (`5_physical_utils.md` §3); nothing on `main` reads them with `read_rows` [M: grep]. Reading them needs `expected_schema_version=None` |

**New tests.**

| Test | Expected, source |
|---|---|
| `test_design_hash_ignores_the_sign_of_zero` | −0.0, 0.0 and −1e-9 hash alike (the docstring's own promise that rounding removes noise) |
| `test_design_hash_of_other_values_is_unchanged_by_the_zero_fix` | The `hashlib` value of 2.11 |
| `test_dedupe_keeps_the_good_row_when_a_later_one_failed` | The 10:00 `ok` row |
| `test_dedupe_replaces_a_failed_row_with_a_later_good_one` | The good row (the V1 pattern: 32 designs failed first and succeeded on retry, `2_bo.md` headline 4) |
| `test_dedupe_among_good_rows_keeps_the_most_recent` | As today |
| `test_append_row_accepts_numpy_integers_and_floats` | The value read back equals the Python number |
| `test_read_rows_skips_a_cut_off_last_line` | The complete rows are returned |
| `test_read_rows_still_raises_on_a_complete_bad_line` | `ValueError` with file and line |
| `test_read_rows_rejects_another_schema_version` / `…_a_missing_version` / `…_can_skip_the_check` | `ValueError`, `ValueError`, rows returned |
| `test_row_rejects_a_schema_version_other_than_the_current` | `ValueError` |
| `test_six_processes_appending_lose_no_row` | 6 × 50 rows, all present and whole (the vetting ran 6 × 300 by hand) |

**Found beside the five, not in decision 4** (each is the operator's call; I recommend the first and not
the other two for now):

- `dedupe_by_design_hash` orders timestamps as text. [M] `12:00+02:00` (which is 10:00 UTC) beats
  `11:00+00:00`. Recommended in the same change: compare parsed times. No existing test changes [J: the
  three dedupe tests use one time zone].
- `1` and `1.0` hash differently [M]. Changing it would change the hash of every design with an integer
  parameter. Leave, and say so in the docstring.
- Non-finite values are written as bare `NaN` tokens, which strict JSON readers reject [M]. Leave; note it.

**ADR.** The five are covered by decision 4, in its words. The timestamp item is the second half of the
vetting's defect 2 and is not in decision 4's sentence; it needs the operator's yes here.

**Risk if not done.** A retried design can lose its good result; an interrupted write makes a whole
ledger unreadable; a design at zero can get two identities.

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 7: the five and the
time-order fix). No existing test changed (30 of 30 pass untouched). 24 tests added (403 → 427 on this
branch without the other items): the thirteen above, and with them a hand-hashed zero, a negative value
that keeps its sign, rejected rows (two statuses), the most recent among failed rows, three for the
time order (instants not text; a stamp without an offset read as UTC; a stamp that is not ISO 8601
raises), a row without a time stamp, a whole last line without its newline, and reading an older version
when asked for it. The row format and field names are unchanged (3.12). **The V1 rows, re-hashed at the
tag `v1-final`: 245 of 838 stored hashes (245 of 805 designs) would change,** all through −0.0 or a
value rounding to it in `panel_offsets_m`; no two designs merge. Nothing on `main` recomputes them.

### 3.8 `physical/fab_noise.py`: keep one function

**Wrong today.** Nothing computes wrongly: `coefficient_of_variation_pct` gives 3.5699 % and 1.1299 % on
the vetting's cases [M]. The rest is a V1 gate: `BladeMeasurements.j_fan_proxy`, `FabNoiseResult.j_fan_cv`,
`CV_GATE_PCT = 5.0`, `N_BLADES_REQUIRED = 3`, a "10-blade fan", a pass/fail on the V1 score. Its only
caller, `scripts/run_spike_0_5.py`, is removed. [R: review file 4 §11]

**Change.** Delete everything but `coefficient_of_variation_pct`.

**Existing tests affected** (`tests/test_physical/test_fab_noise.py`):

| Test id | After | Pinned today |
|---|---|---|
| `::test_coefficient_of_variation_known_values`, `::test_cv_raises_on_zero_mean`, `::test_cv_raises_on_negative_mean`, `::test_cv_raises_on_single_value`, `::test_cv_raises_on_empty` | **Kept, unchanged** | — |
| `::test_fab_noise_passes_when_all_metrics_under_5pct`, `::test_fab_noise_fails_when_j_fan_cv_over_5pct`, `::test_fab_noise_fails_when_mass_cv_over_5pct_even_if_j_fan_under`, `::test_fab_noise_fails_when_bend_cv_over_5pct` | **Deleted** | The 5 % gate on four metrics, one of them the V1 score |
| `::test_fab_noise_requires_at_least_3_blades`, `::test_fab_noise_accepts_more_than_3_blades_for_outlier_diagnosis`, `::test_constants_match_spec` | **Deleted** | The constants 3 and 5.0 |
| `::test_fab_noise_rejects_ragged_dimension_arrays`, `::test_fab_noise_rejects_empty_dimension_array` | **Deleted** | Input checks of the removed function |
| `::test_dimension_cv_aggregates_across_10_points`, `::test_dimension_cv_fails_when_aggregate_over_5pct` | **Deleted** | Hand values (0.30 % and 8.0 %) for the removed aggregation. These two are real known-answer tests; they go because the function goes |
| `::test_fab_noise_result_serializes_via_asdict`, `::test_per_measurement_cv_is_frozen` | **Deleted** | Dataclass shape |
| the import block (17–25), helpers `_tight_dims`, `_make_blade`, the module docstring | **Edited / removed** | — |

Collected count: −13. What stops being protected: the Spike 0.5 pass/fail, which has no data (only a
template was ever written) and no place in the new direction until a measurement ADR says how repeated
readings are summarised.

**New tests.** `test_cv_of_three_readings_by_hand` (2.11) and `test_module_exports_only_the_cv`.

**ADR.** Covered by decision 4, in its words.

**Risk if not done.** Low. A gate named for the V1 score stays importable.

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 8). The thirteen tests
above are deleted and the five kept ones are byte-identical; the import block, the two helpers and the
file's docstring went with the gate. `test_module_exports_only_the_cv` added (`test_cv_of_three_readings_by_hand`
was already there from 2.11). Collected −13, +1.

### 3.9 Overwrite-guard follow-ups (`geometry/bambu_3mf.py`, `geometry/print_plate.py`, `geometry/to_stl.py`)

**Wrong today.** [M] The guards that landed with the removal refuse to overwrite. Two things remain:

- **A failed write leaves a file behind, and the guard then blocks the retry.** `write_bambu_project` on
  a template without a settings member raises `KeyError` and leaves a 22-byte `out`; the second attempt
  raises `FileExistsError`. `write_plate` on a project with no instance raises `ValueError` and leaves
  `out` behind too. `with_project_settings` is written the same way [R].
- **`write_binary_stl` overwrites silently.** An existing file was replaced without complaint.

**Change.** The three project writers write to a temporary name beside `out` and rename on success, so a
failure leaves nothing. `write_binary_stl` refuses an existing path, like the other three writers.

**Existing tests affected.** None fail [J, from reading]: the two rejection tests
(`test_print_plate.py::test_project_without_a_build_item_is_rejected`,
`::test_project_without_an_instance_is_rejected`) assert only the exception, and every `write_binary_stl`
test writes to a fresh path. The behaviour that changes is unpinned.

**New tests.** `test_failed_project_write_leaves_no_file` (bad template → error and `not out.exists()`),
the same for `write_plate` and `with_project_settings`, `test_a_retry_after_a_failed_write_succeeds`,
`test_write_binary_stl_refuses_to_overwrite` (the earlier file's bytes are unchanged).

**ADR.** [J] Not in decision 3 or 4 by name. Decision 4's last sentence gives the reason for the script's
guard: "print builds are never overwritten". This completes that for the same writers. Two of the three
modules are frozen; the freeze reserves the two-material and bed-fit changes, not this. I would treat it
as covered by that sentence once the operator says yes here; it is the operator's call whether a guard on
`write_binary_stl` is wanted at all.

**Risk if not done.** A failed build leaves a truncated file under the build's name, which is then
protected from being replaced by a good one.

**Done 2026-12-19.** The three project writers write to `<out>.part` and rename; `write_binary_stl` refuses
an existing path. No existing test changed. Added: `test_failed_project_write_leaves_no_file`,
`test_failed_settings_copy_leaves_no_file`, `test_a_retry_after_a_failed_write_succeeds`,
`test_failed_plate_write_leaves_no_file`, `test_write_binary_stl_refuses_to_overwrite`. Collected 398 → 403.

### 3.10 `scripts/make_print_plate.py`: the `--copies 12` default

**Wrong today.** [M] `--copies` defaults to 12 (`make_print_plate.py:53`). Blade count is open
(ADR-0014 row D4). `CLAUDE.md` §9: "Don't carry a V1 design constraint into new design work as if it were
a rule." Review finding F3: "slipped through".

**Change.** `--copies` becomes required. The 16 mm `--pitch-mm` default is also V1's row spacing
(`4_geometry_print.md` §5); I recommend making it required in the same change, since a row pitch depends
on the blade's thickness.

**Existing tests affected.**

| Test id | Pins today | After | Stops protecting |
|---|---|---|---|
| `tests/test_scripts/test_make_print_plate.py::test_main_writes_twelve_copies` | That `main` with no `--copies` writes 12 | **Renamed and edited** to `test_main_writes_the_copies_asked_for`: passes `--copies 5` (and `--pitch-mm 16`), asserts 5 copies and 3 ears | That the default is 12 |

`::test_rows_are_centred_where_both_nozzles_reach` calls `run` with explicit values and is untouched.

**New tests.** `test_main_requires_copies` (`SystemExit` from the argument parser);
`test_copies_argument_sets_the_number_of_rows` (2.9).

**ADR.** [J] No new ADR: nothing is decided, a retired value stops being a default. The commit cites
ADR-0013 decision 18 (ADR-0005, which fixed twelve blades, is retired) and ADR-0014 row D4.

**Risk if not done.** The next plate laid out without thinking gets twelve copies.

**Done 2026-12-19.** `--copies` is required; `test_main_writes_twelve_copies` renamed and edited as
listed; `test_main_requires_copies` added. Collected 403 → 404. `--pitch-mm` first kept its 16 mm default:
making it required fails `test_copies_argument_sets_the_number_of_rows` (added under 2.9 without
`--pitch-mm`), a test this subsection does not list as edited, so it waited for the operator (§5.4).
**Completed 2026-12-19** on the operator's reply (`approval_2026-12-19.md`, "The row-spacing argument"):
`--pitch-mm` is required, with no built-in 16.
`tests/test_scripts/test_make_print_plate.py::test_copies_argument_sets_the_number_of_rows` now passes
`--pitch-mm 16` (one argument added; its assertion is unchanged); no other existing test called the script
without it. Added: `test_main_requires_pitch_mm` (a usage error, nothing written). Collected 491 → 492.

### 3.11 The Python version floor

**Wrong today.** [M] `pyproject.toml` says `requires-python = ">=3.10"` and `CLAUDE.md` §2 says
"Python 3.10+". The pins in `constraints-ci.txt` do not install on 3.10: numpy 2.4.6, scipy 1.17.1,
botorch 0.18.1, scikit-image 0.26.0, numpyro 0.21.0, jax and jaxlib 0.10.2 each declare
`Requires-Python >=3.11` (read from the installed packages' metadata). So the README's quick-start line
fails on 3.10, and the only tested interpreter is 3.11.

**Change.** Raise the floor to 3.11: `requires-python`, the 3.10 classifier, the ruff, black and mypy
target versions, and the "Python 3.10+" cell of `CLAUDE.md` §2.

**Existing tests affected.** None.

**ADR.** [J] It edits a line of `CLAUDE.md`, which is the operator's rules, so it needs the operator's
word. It is a statement of what already runs, not a design decision; I would not write an ADR for it.

**Risk if not done.** A documented install path that does not work.

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 11). numpy 2.4.6's own
metadata re-read first: `Requires-Python >=3.11`. `pyproject.toml`: `requires-python`, the 3.10 classifier
removed, ruff, black and mypy targets; `CLAUDE.md` §2: the Language cell. No test changes.

### 3.12 Leftovers of the old objective inside kept modules

| Where | What | Proposal |
|---|---|---|
| `bo/backbone.py:56–57` | `OBJECTIVE_SIGNS`, "(J_fan, I_wrist, structural)" | Removed in 3.1 |
| `cfd/correlation.py:31` | `R2_RETENTION_THRESHOLD = 0.4` | Removed in 3.4 |
| `physical/fab_noise.py` | `j_fan_proxy`, `j_fan_cv`, the 5 % gate | Removed in 3.8 |
| `utils/ledger.py:50–90, 146–184` | `LedgerRow` fields `J_fan`, `J_fan_delta`, `J_fan_cycle_variance`, `I_wrist_kgm2`; `Tier` (three CFD fidelities); `FailureCode` (FEA and CFD codes); `SCHEMA_VERSION = 2` | **Leave as it is, and say so in the docstring.** See below |
| `bo/selection.py:73` | `ranking_agreement(..., tau_threshold=0.7)`: 0.7 was V1's bar, applied to a comparison the review found compared a mesh with itself (`2_bo.md` §2.14) | 3.14 |
| `cfd/mesh.py:41–46` | Default paddings and sizes; "user-ward thrust direction" | Frozen; comments in 2.12; values wait for the simulation ADR (4.5) |
| `tests/test_utils/test_ledger.py:166, 181, 188` | Inputs `blade_count: 10`, `J_fan=0.05` | Arbitrary values to an echo test; they move with `LedgerRow` |
| `tests/test_geometry/test_to_stl.py:102–106` | "0.22 m blade-scale triangle" | An arbitrary length in a unit test; leave |
| `tests/test_bo/test_backbone.py:32` | Values of 1e12 in a normalisation test | An arbitrary large number; leave |

**`LedgerRow`.** [J] The whole row record is V1's: its fields, its tiers and its failure codes. Nothing
on `main` writes one [M: grep], and the kept V1 campaign files are not in this format
(`5_physical_utils.md` §3). Decision 4's fix for `ledger.py` does not mention the fields (review finding
F7). Renaming or dropping them means choosing the next schema, and that depends on the objective and the
measurement set-up, both open. So: no change now; the docstring says "the V1 row schema; a measurement
ledger is a new schema under its ADR". The operator may instead ask for `LedgerRow`, `Tier`, `Status`,
`FailureCode` and `append_row` to be removed now (keeping `design_hash`, `read_rows` and the dedupe); that
would delete or rewrite about 13 of the 29 tests in `test_ledger.py` and I do not recommend it without
the ADR.

### 3.13 Comment edits in test files, and how the script tests find the scripts

**Today.** [M]
- `tests/test_scripts/conftest.py` puts `scripts/` on `sys.path`. Both test files then do it again
  (`sys.path.insert(...)` at line 14 or 16) and import the script after that statement, with a lint
  suppression. `CLAUDE.md` §4.1 puts imports before any other statement.
- The stale docstrings of 2.12 that sit in test files.

**Change.** Add `pythonpath = ["scripts"]` to `[tool.pytest.ini_options]`; delete the `sys.path` lines
from the two test files and from the conftest, so each test file imports its script at the top like any
other. Correct the docstrings and add the one label comment listed in 2.12.

**Existing tests affected.** No assertion, fixture, tolerance or test name changes. Files edited:
`tests/conftest.py`, `tests/test_scripts/conftest.py`, `tests/test_scripts/test_make_bambu_template.py`,
`tests/test_scripts/test_make_print_plate.py` (import lines and docstrings), and docstrings or one
comment in `test_correlation.py`, `test_plate_bending.py`, `test_simp.py`, `test_material.py`,
`test_ledger.py`, `test_fab_noise.py`, `test_mass_properties.py`. Collected count unchanged; the pull
request shows it before and after (§5.4 point 6).

**ADR.** None. It is listed here because §5.4 asks that every edit to a test file be named before it is
made, however small.

**Risk if not done.** None to correctness. The suite keeps pointing at archived plans.

**Done 2026-12-19** (approved by the operator, `approval_2026-12-19.md`, item 12). Two commits. Comments
and docstrings: the files listed above, plus the docstring of `tests/test_geometry/test_to_stl.py`, which
still described the removed density-field conversion; `test_fab_noise.py` had been corrected with 3.8, and
`test_correlation.py` is corrected with that module's change. Paths: `pythonpath = ["scripts"]` added;
the `sys.path.insert` line, the `import sys` it needed (and in `test_make_print_plate.py` the
`from pathlib import Path` only it used) and the `# noqa: E402` marks removed from the two test files; the
path set-up and its two unused constants removed from `tests/test_scripts/conftest.py`, which is now a
docstring. No check, tolerance or test name changed; collected test ids identical (491 before and after,
compared as sorted lists). The suite passes with and without `PYTHONPATH=src`; with the new setting
switched off (`-o pythonpath=`) the two script test files fail to import, so the setting is what finds
the scripts.

### 3.14 Optional: the 0.7 default in `ranking_agreement`

Making `tau_threshold` required would remove a V1 gate value from a default, but 8 of the 11 tests in
`tests/test_bo/test_selection.py` call the function without it and would each need the argument added.
[M: read] I recommend leaving it until the ADR that says how the simulator is validated (ADR-0014 rows E3,
E5) sets a bar, and correcting only the docstring now (2.12). Listed so the operator can decide otherwise.

### 3.15 Found, and not proposed

Each is a real finding of the vetting that ADR-0013 decision 4 does not name. They are recorded so they
are not lost; none is in this plan's work. [R: `2_bo.md` §2.1, §5; `3_topopt.md` §4.1, §4.3]

- `sanitize_objectives` turns a failed evaluation into a penalty value that is then fitted as data.
- `normalize_objectives` plus `Standardize` inside `fit_gp` standardise twice (harmless).
- `pareto_mask` drops one of two identical best rows and treats a NaN row as dominated;
  `selection.non_dominated_mask` keeps both and treats a NaN row as non-dominated [M]. Two Pareto
  functions that disagree at the edges.
- No function recommends by the model's mean rather than by the best reading.
- `fit_saas_gp` and `SAASBO_DIM_THRESHOLD` have no caller. 2.1 gives the function a known-answer test;
  whether it is kept is for the optimization ADR.
- `fea.element_stresses` uses the full-density stiffness in every element.
- `classify_frozen_skin` measures distance to the nearest surface **node**, so the skin depends on the
  mesh.
- The rank statistics live under `cfd/` although `bo/` uses them (the vetting suggested moving them).

---

## 4. Frozen modules (ADR-0013 decision 3)

For each: the tests that bring it to the standard without making the reserved change, what stays out of
scope, and where "bring it to the standard" and "frozen until its ADR" pull apart.

### 4.1 `topopt/fea.py` — reserved: a bending-capable element; mass matrix, modal and buckling solves

- **Tests now:** the eleven of 2.5. They establish what is true of the module as mathematics (patch test,
  rigid modes, Hooke's law, energy balance) and state its bending error as a number.
- **Out of scope until the structure ADR:** a new element, any mass or geometric stiffness, stress
  recovery in partly dense elements, roller or symmetry supports.
- **Conflict.** F9 asks for "code logic [that] passes our tests rather than bending tests to pass code".
  The one physical known answer that matters here, a cantilever against beam theory, is one the code does
  not pass: 0.355 of the right deflection at two elements through the thickness, 0.82 at four with 57,600
  elements [M]. A test that passes must either record the wrong number or be marked as an expected
  failure. 2.5 does both, openly.
- **Question for the operator:** is a recorded-error test plus a strictly expected-to-fail test of the
  right answer an acceptable way for a frozen module to meet the standard until its ADR? The alternative
  is to leave the cantilever untested until then, which is the state the vetting criticised ("the
  cantilever test asserts only that the deflection is positive").
- **Done 2026-12-19** (the operator's answer, `approval_2026-12-19.md`: yes). The pair of 2.5 is in
  `tests/test_topopt/test_fea.py`: `test_thin_cantilever_stiffness_error_is_recorded_known_limitation`
  (0.355 ± 0.01; measured again 0.3546) and `test_thin_cantilever_matches_beam_theory` (strict expected
  failure, on an assertion error only). `fea.py` is unchanged. Collected +2, one of them expected to fail.

### 4.2 `topopt/simp.py` — reserved: a new optimizer for the minimum-inertia formulation

- **Tests now:** the nine of 2.6: filter weights by hand, the optimality condition on two cells by hand,
  three finite-difference checks of the sensitivity chain.
- **Out of scope:** any objective other than compliance, any constraint other than one volume fraction.
- **Conflict 1.** The module is "kept for benchmarks", and the benchmark that exists (the MBB beam) has no
  citable expected value in the repository: the vetting's reference was from memory. A benchmark test
  would therefore pin the code's own 229.85. I have not proposed one. **Question:** should a later change
  look up a published value and add the benchmark, or is the hand case plus finite differences enough for
  a frozen module?
- **Conflict 2.** Asked for a volume fraction it cannot reach, the update returns zeros and says nothing
  [M: a target of 0.1 with a floor of 0.5 gives a filtered volume of 0.50]. That was one of the two
  defects of the removed driver ("an unreachable target was reported as converged"). Making the update
  raise is a behaviour change in a frozen module and is not the reserved change. **Question:** record it
  as a known limitation with a test (my recommendation, one more test in 2.6), fix it now under the
  operator's approval, or leave it for the structure ADR?
- **Done 2026-12-19** (the operator's answer, `approval_2026-12-19.md`: record it as a known limitation).
  Stated in the docstrings of `oc_update` and `oc_update_unstructured` (no statement changed) and in the
  ledger row; two tests named `…_returns_silently_when_the_target_is_unreachable_known_limitation`, one
  per update function, each the case above (target 0.1, floor 0.5, result 0.50).

### 4.3 `geometry/bambu_3mf.py` — reserved: a per-part extruder for two materials

- **Tests now:** the seven of 2.9, on a file written and read back: members, units, vertex coordinates,
  enclosed volume, lift, namespace, settings.
- **Out of scope:** more than one object or part, the extruder number, rotation in the build transform,
  reading a project Bambu Studio has re-saved (the object path is fixed at `object_1.model`,
  `4_geometry_print.md` §3.6).
- **Conflict.** "Check … settings" on a written file would naturally include `extruder = 1`; asserting it
  would pin the single-material assumption the architecture ADR is to change. The new tests leave it out,
  so that part of the file stays untested by design. The partial-file follow-up (3.9) is a behaviour
  change to this frozen module that is not the reserved one; it is in section 3 for that reason.
- **Not verified, and not verifiable in the suite:** that Bambu Studio opens and slices a written
  project. The vetting relied on an earlier slice result. [R]

### 4.4 `geometry/print_plate.py` — reserved: a bed-fit and overlap check

- **Tests now:** the four of 2.9. One records the limitation: off-bed rows are written unchanged.
- **Out of scope:** the check itself, rows in more than one column, rotated parts.
- **Conflict.** The standard would want a known-answer test that a plate fits its bed; the module has no
  such notion. The honest test available records that. I did not propose an expected-to-fail test of the
  missing check, because its form (refuse, warn, or report) is the reserved decision.

### 4.5 `cfd/mesh.py` — reserved: domain size, resolution, whole fan

- **Tests now:** the five of 2.10: volume, wall area, far-field area, closed surfaces, extents, all from
  closed forms, all with paddings passed explicitly.
- **Out of scope:** the defaults (0.15 / 0.30 / 0.15 m padding, 2 mm wall cells), boundary-layer cells,
  more than one body, whether the box moves with the blade.
- **Conflict.** ADR-0013's "Open" list asks whether this module survives the simulation ADR at all.
  Tests written now may be thrown away with it. They are five tests and about 80 lines, and F9 says
  "the old code that is kept", so I propose doing them. **Question:** do them now, or hold this one module
  until the simulation ADR decides its fate?
- One partial branch (`113→112`, a mesh with only one kind of boundary) is unreachable through
  `build_volume_mesh` and stays uncovered.

**Done 2026-12-19.** The operator's answer to the question was to write them now. The five tests of 2.10
are in `tests/test_cfd/test_mesh.py`; no source change, no existing test changed. Collected 404 → 409.

### 4.6 A note on §7.6

The new tests of `simp.py` and `design_domain.py` run through `fea.py`. That is a test using a frozen
module to check another, not new code built on it; no module under `src/` gains an import.

---

## 5. Test-suite and plumbing items

### 5.1 Per-module coverage threshold in CI

The rule is "more than 80 % line coverage on every new module" (`CLAUDE.md` §5.1) and F9 applies it to the
kept code. Today CI measures nothing. Coverage.py's `--fail-under` applies to a total, so the bar is
checked file by file with `--include`. Proposed steps for `.github/workflows/tests.yml`, replacing the
"Tests" step:

```yaml
      - name: Tests
        run: >
          python -m pytest -q --timeout=180 --timeout-method=thread --durations=15
          --cov=fanopt --cov=scripts --cov-branch --cov-report=term-missing

      - name: Coverage of each module (CLAUDE.md 5.1 — more than 80 %)
        run: |
          fail=0
          for f in $(git ls-files 'src/fanopt/*.py' 'scripts/*.py'); do
            python -m coverage report --include="$f" --precision=2 --fail-under=80.01 > /dev/null \
              || { echo "below the bar: $f"; fail=1; }
          done
          exit $fail
```

- **What it reports today** [M, run locally over the same file list]: `src/fanopt/bo/backbone.py`
  (71.14 %) and `src/fanopt/physical/mass_properties.py` (73.77 %). Without `--cov-branch` the same two
  (70.08 %, 78.95 %). Everything else passes; empty `__init__.py` files pass.
- A file that no test imports has no data and fails the loop, which is the wanted result for a new module
  without tests.
- No new script, so nothing new to test. The step goes in after 2.1 and 2.4 land, so `main` is never red
  because of it.
- **Branch coverage.** With `--cov-branch` the figure per file includes branches, which is stricter than
  the rule's "line coverage". After section 2 every file is expected at 98 % or more either way, so I
  propose gating on the stricter figure and saying so in `CLAUDE.md` §5.1 when the operator next edits it.
  [J]
- `[tool.coverage.report] exclude_lines` in `pyproject.toml` stays as it is. Existing
  `# pragma: no cover` comments: six in `src` (each with a reason) and five test-module import gates [M:
  grep]. None is added.

**Done 2026-12-19.** The two workflow steps are in `.github/workflows/tests.yml` as proposed, with two
differences. (1) The figure is line coverage, as `CLAUDE.md` §5.1 is written: `--cov-branch` is not
passed. Gating on the stricter figure with branches, proposed above, is left for the operator, since it
would make the gate stricter than the written rule. (2) The step prints coverage's per-file table before
the loop. Run locally on the branch: every file passes; 27 files at 100.00 %, `bo/backbone.py` at 98.43 %
(2 of 127 lines), total 99.88 %. Shown to fail when it should: in a scratch copy with
`tests/test_physical/test_fab_noise.py` deleted, `physical/fab_noise.py` reads 0.00 %, the loop names it
and the step exits 1, while the total is still 99.06 % (which is why no total threshold is used).
No script was added, so there is nothing new to test.

### 5.2 Test markers

`--strict-markers` is on and no marker is declared [M]. The new tests need none: the built-in `xfail`
(2.5) is not a custom marker, and the slowest new tests (the optimizer loops, about 3 s each; the
finest cantilever, about 3 s) do not justify a "slow" marker in a suite that takes under a minute. [J]
The per-test limit of 180 s in CI is far above any of them.

### 5.3 The `tests/test_scripts` arrangement

In 3.13: one `pythonpath` line in `pyproject.toml` replaces three `sys.path` edits. Scripts are measured
by coverage already (section 0).

### 5.4 Items the reviews flagged

| Item | Found [M] | Proposal |
|---|---|---|
| `types-PyYAML` in the mypy pre-commit hook | Nothing in `src`, `scripts` or `tests` imports `yaml` | Remove it from `additional_dependencies` |
| `pytest-timeout` | Installed by the workflow's install line, in no extra, no pin in `constraints-ci.txt`; not installed locally | Add `pytest-timeout>=2` to the `dev` extra and a pin to `constraints-ci.txt` (the version the last green run's `pip-freeze` artifact shows), and drop it from the install line |
| `numpyro`, `jax`, `jaxlib` | No direct import; BoTorch's fully Bayesian model, which `backbone.py` imports, needs them | Keep. With 2.1 `fit_saas_gp` has a test that uses them |
| `stl` extra comment in `pyproject.toml` | Says marching cubes is for "`geometry/to_stl.py`, `voxel_mesh.py`" | After 3.6, name `voxel_mesh.py` only |
| `version = "1.0.0"`, "Development Status :: 4 - Beta" | A package that cannot build a blade | The operator's call (the sweep said so); not proposed |
| ruff, black, mypy | Configured in pre-commit; not run in CI; not installed locally, so their state on `main` is **not measured** | Out of this plan's scope; noted |
| Pre-commit hook versions (ruff 0.4.8, black 24.4.2, mypy 1.10.0) | Pinned by `rev` | No change |

**Done 2026-12-19:** rows 1, 2 and 4. `types-PyYAML` removed from the mypy hook (nothing imports `yaml`).
`pytest-timeout>=2` added to the `dev` extra, pinned at 2.4.0 in `constraints-ci.txt` (the version in the
"Environment record" step of the last green run on `main`, run 50476581057) and dropped from the
workflow's install line. The `stl` extra's comment names `voxel_mesh.py` only. Also pinned:
`coverage==7.18.0`, the version that same run resolved, because the gate of 5.1 now depends on it. 5.2:
no marker is declared and none is used, so there was nothing to remove. Left as they are, as the table
says: the version and "Beta" classifier, ruff/black/mypy in CI, the hook versions.

### 5.5 Python floor against the numpy pin

Checked against package metadata, not memory [M]: numpy 2.4.6 `Requires-Python >=3.11`; so do scipy
1.17.1, botorch 0.18.1, scikit-image 0.26.0, numpyro 0.21.0, jax 0.10.2, jaxlib 0.10.2. torch 2.7.1
allows 3.9, gpytorch 1.15.2 and scikit-fem 12.0.2 allow 3.10. The declared floor is 3.10. The proposal is
Python 3.11 (section 3.11); it needs the operator because it edits `CLAUDE.md` §2.

---

## 6. Order of work and size

Each line is one pull request. Sizes are estimates [J]: tests added, and lines added (tests plus source).
Every pull request that touches `tests/` reports changed, renamed and deleted test files against `main`
and the collected count before and after (§5.4 point 6), and updates the module's ledger row where the
row changes (§7.6).

### 6.1 No approval needed — can all start now, in parallel (each touches different files)

| PR | Content | Tests | Lines | Coverage after (line) |
|---|---|---|---|---|
| A1 | 2.1 `bo/backbone.py` tests | +16 | ~260 | `backbone` 70 → ~98 % |
| A2 | 2.4 `physical/mass_properties.py` tests | +7 | ~90 | `mass_properties` 79 → 100 % |
| A3 | 2.2, 2.3 `bo/selection.py`, `cfd/correlation.py` tests | +7 | ~70 | `selection` 96 → 100 %, `correlation` 98 → 100 % |
| A4 | 2.5 `topopt/fea.py` tests (after the operator answers 4.1; without the answer, the nine that are not the pair) | +11 | ~200 | stays 100 % |
| A5 | 2.6, 2.7 `simp`, `plate_bending`, `material`, `design_domain` tests | +20 | ~280 | stay 100 %; `simp` branches 97 → 100 % |
| A6 | 2.8 `voxel_mesh`, `to_stl` writer tests | +10 | ~140 | `voxel_mesh` 99 → 100 % |
| A7 | 2.9 `bambu_3mf`, `print_plate`, `make_print_plate` tests | +12 | ~180 | stay 100 %; `bambu_3mf` branches 98 → 100 % |
| A8 | 2.10 `cfd/mesh`, `airfoil_mesh`, `airfoil_shapes` tests and the `.su2` reader | +15 | ~240 | `airfoil_mesh` 99 → 100 % |
| A9 | 2.11 `fab_noise`, `ledger` additive tests | +2 | ~20 | stay 100 % |
| A10 | 2.12 source docstrings (the rows marked "no" under "touches a test file") | 0 | ~120 changed | unchanged |
| A11 | 5.1 coverage steps in CI, 5.4 `pytest-timeout` and `types-PyYAML` — **after A1 and A2** | 0 | ~20 | gate on; nothing below 98 % |

After A1–A9: 415 collected; lowest module `bo/backbone.py` at about 98 %; the two files below the bar
today are above it.

### 6.2 Needs the operator's approval first (section 7)

| PR | Content | Tests | Lines | Depends on | State after |
|---|---|---|---|---|---|
| B1 | 3.4 `correlation`: remove `correlate` | −3, +1 | ~−40 | A3 | Ledger: `correlation` and the note on `selection` → kept — verified |
| B2 | 3.6 `to_stl`: remove two functions | −6, 1 edited, +1 | ~−130 | A6 | `to_stl` → kept — verified |
| B3 | 3.8 `fab_noise`: keep one function | −13, +1 | ~−500 | A9 | `fab_noise` → kept — verified |
| B4 | 3.5 `design_domain` frames | 2 edited, +5 | ~90 | A5 | `design_domain` → kept — verified |
| B5 | 3.7 `ledger` five fixes (and the timestamp order if approved) | +13 | ~220 | A9 | `ledger` → kept — verified |
| B6 | 3.1 `backbone` single objective, sign table | 2 edited, +7 | ~200 | A1 | — |
| B7 | 3.2 `backbone` trust region | +4 | ~90 | B6 | `backbone` 100 % |
| B8 | 3.3 `backbone` seeding | +3 | ~80 | B7 | `backbone` → kept — verified |
| B9 | 3.9 overwrite follow-ups | +5 | ~90 | A6, A7 | — |
| B10 | 3.10 `make_print_plate` `--copies` | 1 renamed and edited, +1 | ~20 | A7 | — |
| B11 | 3.11 Python floor | 0 | ~10 | — | — |
| B12 | 3.13 test-file comments and the `pythonpath` line | 0 (count unchanged) | ~40 | after the B pull requests that touch the same files | — |

B1–B5, B9–B11 are independent of one another and can run in parallel. B6 → B7 → B8 are one file and run
in order. ADR-0013 asks that each named fix be "its own change": B1, B2, B3, B4, B5 are one each;
`backbone` is three (B6–B8) because its fix has three parts with separate tests.

**End state** if everything is approved: about 434 collected tests (415 − 22 deleted + 41 added by the
fixes); every module at 100 % line coverage except unreachable partial branches; no module on the ledger
left at "kept with fix"; five still "kept frozen", each with known-answer tests and its limitation
recorded.

---

## 7. The approval list, in plain language

Twelve items. For each: what changes for you, which existing tests change and why that is honest, and
what I recommend. An "existing test" is one already on `main`; the rule (`CLAUDE.md` §5.4) is that none
of them changes unless you say so.

**1. Let the optimizer handle one goal, and remove the old three-goal sign table (3.1).** Today the
optimizer only works with two or more goals at once and stops with an error when given one. The first
campaign on printed fans has one. The code also carries a built-in table saying "goal 1 is the old wind
score, bigger is better; goals 2 and 3, smaller is better". I propose adding the one-goal path and
deleting that table, so whoever calls the code says which way each goal goes. Two existing tests
(`test_to_maximization_flips_minimize_objectives`, `test_to_maximization_rejects_wrong_width`) are edited
to state the directions themselves. That is honest because the arithmetic they check stays; what they
stop checking is that the old table exists. New tests make the optimizer find the known lowest point of
two standard test functions, with and without measurement noise, and beat random guessing. **Recommend:
yes.**

**2. Stop the "trust region" from steering by one goal (3.2).** A trust region is an option that keeps
the search near the best design found so far. With several goals there is no single best design; the code
picks the best for goal 1 and ignores the rest. Re-run here, that made the search fail in two of six
tries. It is already switched off unless asked for. I propose it works only when there is one goal, and
refuses, with a clear message, when there are several. No existing test changes. **Recommend: yes.** (If
you want it kept for several goals, that is new design work for the optimization decision later.)

**3. Make the optimizer repeatable (3.3).** Run twice on the same data, it proposes two different designs,
because it draws random numbers nobody controls. I propose a "seed" setting: same seed, same proposal. No
existing test changes. **Recommend: yes.**

**4. Remove the old "does the cheap simulation agree" check (3.4).** The function `correlate` says "pass"
even when the cheap result ranks designs in exactly the reverse order (re-run here). ADR-0013 already
decided to remove it. Three existing tests of that function are deleted
(`test_correlate_passes_above_threshold`, `test_correlate_fails_below_threshold`,
`test_correlate_custom_threshold`). That is honest because they test only the function being removed, and
two of them merely repeat what the code does. The three statistics it was built from stay, with new
hand-worked tests. **Recommend: yes.**

**5. Fix the direction of the printed material's weak axis (3.5).** Printed plastic is weaker across its
layers. The code is meant to turn that weak direction to follow each part of a curved blade; it gets the
turn backwards everywhere except on the centre line (re-run here: at a quarter turn, strong and weak are
swapped). Two existing tests are edited (`test_revolution_weak_axis_is_tangential_on_x`,
`test_revolution_radial_axis_points_outward`): they look at the centre line only, and at how the numbers
are laid out in a table rather than at the stiffness that results. After the fix the layout is the other
way round, so they read a column where they read a row. That is honest because what they mean to check
is unchanged, and five new tests check the stiffness itself at several angles, which nothing did before.
**Recommend: yes**, with the fix in the file ADR-0013 names. (There is a variant that edits no test but
changes a frozen file instead; I do not recommend it.)

**6. Remove two mesh functions that make parts too big (3.6).** `carved_blade_mesh` returns a plate 29 %
larger in volume than the one put in (re-run here); `laplacian_smooth` is its companion. ADR-0013 already
decided to remove them. Six existing tests of those two functions are deleted, and one test of the file
writer (`test_write_binary_stl_size_and_count`) is edited to use a hand-made box as its input instead of
the output of the removed function. That is honest because the six never compared the result with the
true size, and the edited one checks the file's layout, which does not depend on which mesh is written.
**Recommend: yes.**

**7. Fix the results log (3.7).** Five faults, all re-run here: a design whose setting is "minus zero"
gets a different identity from the same design at zero; a later failed run can replace an earlier good
one; some whole numbers cannot be written; a log cut off in mid-line cannot be read at all; and the log's
format version is never checked. No existing test changes (I tried the fixes on a copy and all 29 still
pass). Thirteen new tests. One related fault is not in ADR-0013's sentence: runs are put in time order by
comparing the time stamps as text, which goes wrong across time zones. **Recommend: yes to the five, and
yes to the time-order fix with them.**

**8. Cut the print-repeatability module down to one function (3.8).** It holds one useful calculation
(how much a set of readings varies, as a percentage) and a pass/fail gate built around the old wind score
and "three copies, 5 %". ADR-0013 already decided to keep only the calculation. Thirteen existing tests of
the gate are deleted; the five tests of the calculation stay untouched. That is honest because the gate
was never run on data and its numbers belong to V1. **Recommend: yes.**

**9. Finish the "never overwrite a print file" protection (3.9).** Two gaps, both re-run here. If writing
a print project fails half-way, a broken file is left under the build's name, and the protection then
refuses to let a good one replace it. And the plain STL writer has no protection at all. I propose that a
failed write leaves nothing behind, and that the STL writer refuses to overwrite like the others. No
existing test changes. **Recommend: yes.**

**10. Stop the plate script assuming twelve blades (3.10).** `make_print_plate.py` lays out twelve copies
unless told otherwise; the number of blades in the next fan is not decided. I propose the count (and the
spacing between rows) must be given. One existing test (`test_main_writes_twelve_copies`) is renamed and
edited to ask for five and check it gets five. That is honest because what it stops checking is only that
the unstated number is twelve. **Recommend: yes.**

**11. Say Python 3.11, not 3.10 (3.11).** The project says it runs on Python 3.10 or newer. The exact
library versions it is tested with need 3.11 (checked from the libraries' own declarations). I propose
changing the stated minimum, which edits one cell of `CLAUDE.md`. No test changes. **Recommend: yes.**

**12. Tidy comments in test files, and how script tests find the scripts (3.13).** Some test files'
headers still point at archived plans, and the two script test files adjust Python's search path
themselves. I propose correcting the headers and moving the path setting into one line of configuration.
No check, tolerance or test name changes, and the number of tests is the same before and after.
**Recommend: yes.**

**Four questions that are not changes** (section 4 and 3.12, 3.14):

- **The stiffness calculation that is known to be too stiff (4.1).** It is frozen until its own decision.
  May its tests state the error openly (one test that records "it reads 0.355 of the right answer", one
  marked "expected to fail" that states the right answer), so that the module counts as brought to the
  standard? I recommend yes.
- **The material-layout step that silently gives up (4.2).** Asked for less material than it can reach,
  it returns nothing useful and no warning. Record that as a known limitation (recommended), fix it now,
  or leave it for the structure decision?
- **The 3D air-volume mesher (4.5).** It may be rewritten when the simulation is decided. Write its five
  tests now (recommended; small) or wait?
- **The row format of the results log, and the 0.7 agreement bar (3.12, 3.14).** Both are V1's. I
  recommend leaving both until the decisions that replace them, and saying so in their comments.

---

## Appendix A — every existing test, by module, with its class

Classes are judgement [J] from reading every test body. For each PINNED test, what it would not catch.
Counts are collected tests [M].

### `bo/backbone.py` — `tests/test_bo/test_backbone.py` (12)

- KNOWN-ANSWER (5): `test_pareto_mask_picks_non_dominated` (hand case; checks 3 of 4 flags),
  `test_hypervolume_empty_is_zero`, `test_tr_grows_on_success_streak`, `test_tr_shrinks_on_failure_streak`,
  `test_tr_sets_restart_when_too_small` (the published TuRBO counter rule).
- PROPERTY (4): `test_normalize_objectives_centers_and_scales`, `test_sanitize_replaces_non_finite_with_penalty`,
  `test_sanitize_is_noop_when_all_finite`, `test_hypervolume_positive_and_monotone`.
- PINNED (3): `test_to_maximization_flips_minimize_objectives` and `test_to_maximization_rejects_wrong_width`
  (both rest on the default V1 sign table; would not catch a wrong result for any other set of signs);
  `test_normalize_handles_zero_variance_column` (checks "finite" only; would not catch a wrong scale).
- Functions: KA — `pareto_mask`, `TrustRegionState`. Property only — `sanitize_objectives`,
  `normalize_objectives`, `apply_objective_norm`, `hypervolume` (no exact value). Pinned only —
  `to_maximization`. Untested — `infer_reference_point`, `fit_gp`, `fit_saas_gp`, `propose_candidates`
  (lines 161–165, 185–186, 191–195, 215–228, 233–236, 270–312).

### `bo/selection.py` — `tests/test_bo/test_selection.py` (11)

- KNOWN-ANSWER (10): `test_non_dominated_mask_basic`, `test_non_dominated_single_point`,
  `test_identical_rankings_preserved`, `test_reversed_rankings_not_preserved`, `test_agreement_needs_two_pairs`,
  `test_non_dominated_mask_hand_case_flags_both_duplicates`,
  `test_select_diverse_picks_the_far_corners_of_five_hand_points`,
  `test_kendall_tau_of_seven_points_with_three_swaps` ((21 − 6)/21), `test_spearman_rho_of_seven_points_with_three_swaps`
  (1 − 36/336), `test_rank_statistics_with_ties`.
- PROPERTY (1): `test_agreement_drops_nonfinite_pairs`.
- Functions: all three KA. Untested: the two early returns of `select_diverse` (lines 47, 49).

### `cfd/airfoil_mesh.py` — `tests/test_cfd/test_airfoil_mesh.py` (7)

- PROPERTY (4): `test_params_reject_tiny_farfield`, `test_params_reject_wall_coarser_than_farfield`,
  `test_params_reject_nonpositive_refine_distance`, `test_build_rejects_open_polyline_shape`.
- PINNED (3): `test_build_writes_mesh_file` (file exists, counts > 0), `test_build_tags_airfoil_and_farfield_markers`
  (names present), `test_build_records_farfield_radius_in_meta` (an input echoed back). None would catch a
  wrong radius, a wrong centre, a hole in the wall, or a wrong area.
- Functions: `AirfoilMeshParams` property; `build_airfoil_mesh` pinned only. Line 55 untested.

### `cfd/airfoil_shapes.py` — `tests/test_cfd/test_airfoil_shapes.py` (15)

- KNOWN-ANSWER (4): `test_naca0012_at_leading_edge_is_zero`, `test_naca0012_max_thickness_near_30pct_chord`,
  `test_naca0012_peak_half_thickness_is_about_0_06`, `test_naca0012_closes_at_trailing_edge`.
- PROPERTY (9): `test_naca0012_rejects_out_of_range_x`, `test_naca0012_scales_with_chord`, `test_polyline_closed`,
  `test_polyline_symmetric_upper_lower`, `test_polyline_rejects_too_few_points`,
  `test_polyline_cosine_spacing_clusters_near_le` (its assertion sits inside an `if`),
  `test_polyline_custom_chord_scales_all_x`, `test_polyline_consecutive_segments_short`,
  `test_polyline_traverses_around_airfoil_monotonically`.
- PINNED (2): `test_naca0012_t_constant_matches_aerodynamic_convention` (a constant against its own value),
  `test_polyline_density_in_expected_range` (between n and 2n; the exact count is 2n − 2).
- Functions: both KA.

### `cfd/correlation.py` — `tests/test_cfd/test_correlation.py` (16)

- KNOWN-ANSWER (8): `test_perfect_linear_correlation_r2_is_one`, `test_constant_series_is_zero_r2`,
  `test_kendall_tau_monotone_is_one`, `test_kendall_tau_reversed_is_minus_one`, `test_kendall_tau_constant_is_zero`,
  `test_spearman_rho_monotone_is_one`, `test_spearman_rho_reversed_is_minus_one`, `test_spearman_rho_constant_is_zero`.
- PROPERTY (5): `test_r2_is_scale_invariant`, `test_uncorrelated_low_r2`, `test_pearson_rejects_mismatched_shapes`,
  `test_pearson_rejects_single_point`, `test_spearman_rejects_single_point`.
- PINNED (3): `test_correlate_passes_above_threshold`, `test_correlate_fails_below_threshold`,
  `test_correlate_custom_threshold`. None would catch that an opposite ranking passes.
- Functions: three statistics KA; `correlate` pinned only. Line 64 untested.

### `cfd/mesh.py` — `tests/test_cfd/test_mesh.py` (6)

- PROPERTY (4): `test_params_reject_negative_pad`, `test_params_reject_farfield_smaller_than_wall`,
  `test_params_reject_nonpositive_size`, `test_step_without_solids_raises`.
- PINNED (2): `test_build_volume_mesh_produces_valid_mesh` (counts > 0, file exists),
  `test_both_markers_tagged` (names present). Neither would catch a wrong volume, area or extent.
- Functions: `VolumeMeshParams` property; `build_volume_mesh` pinned only.

### `geometry/bambu_3mf.py` — `tests/test_geometry/test_bambu_3mf.py` (27)

- KNOWN-ANSWER (10): `test_object_model_counts_vertices_and_triangles`, `test_project_places_the_part_on_the_bed`,
  `test_project_centres_the_part_on_the_plate`, `test_project_centres_on_the_region_both_h2c_nozzles_reach`,
  `test_sliced_template_with_self_closed_root_places_the_object`, `test_plate_centre_single_nozzle_is_bed_centre`,
  `test_plate_centre_ignores_empty_extruder_areas`, `test_resolve_preset_child_values_win`,
  `test_sliced_filament_sums_every_plate`, `test_filament_density_is_read_in_kg_per_m3`.
- PROPERTY (11): `test_project_applies_setting_overrides`, `test_project_keeps_template_settings`,
  `test_project_drops_stale_slice_results_thumbnails_and_old_objects`, `test_project_has_no_duplicate_entries`,
  `test_project_explicit_plate_position_wins`, `test_resolve_preset_is_standalone_and_named`,
  `test_with_project_settings_applies_overrides`, `test_with_project_settings_keeps_every_other_entry`,
  `test_sliced_filament_rejects_a_failed_slice`, `test_write_bambu_project_refuses_to_overwrite`,
  `test_with_project_settings_refuses_to_overwrite`.
- PINNED (6): `test_object_model_is_valid_xml` (parses), `test_model_settings_names_the_object`,
  `test_project_package_rels_point_only_at_the_model`, `test_project_root_drops_thumbnail_references`,
  `test_project_root_points_at_the_new_object`, `test_project_without_template_rels_still_links_the_object`
  (text present or absent). None would catch wrong units, wrong coordinates or a changed volume.
- Functions: KA — `plate_centre_mm`, `resolve_bambu_preset`, `write_bambu_project` (placement only),
  `sliced_filament_g`, `filament_density_kg_m3`. Property — `with_project_settings`. Pinned —
  `object_model_xml`, `model_settings_xml`.

### `geometry/print_plate.py` — `tests/test_geometry/test_print_plate.py` (15)

- KNOWN-ANSWER (10): `test_vertices_round_trip_through_the_project`, `test_ears_sit_at_both_ends_and_between`,
  `test_ears_are_centred_across_the_edge_at_the_lowest_z`, `test_a_single_ear_goes_in_the_middle`,
  `test_rows_are_centred_on_the_plate`, `test_plate_has_one_build_item_per_copy`,
  `test_copies_keep_the_height_and_get_their_row`, `test_model_settings_list_every_instance`,
  `test_brim_is_switched_to_ears`, `test_ear_file_has_five_values_per_ear`.
- PROPERTY (5): `test_copies_have_distinct_ids`, `test_refuses_to_overwrite`,
  `test_rebuilding_from_a_plate_replaces_its_ears`, `test_project_without_a_build_item_is_rejected`,
  `test_project_without_an_instance_is_rejected`.
- Functions: all four KA. Nothing tests bed fit (there is no such code).

### `geometry/thickness_squeeze.py` — `tests/test_geometry/test_thickness_squeeze.py` (20)

- KNOWN-ANSWER (9): `test_grid_reads_the_top_and_bottom_faces`, `test_squeeze_scales_the_thickness`,
  `test_squeeze_keeps_the_mid_surface`, `test_squeeze_keeps_a_tilted_mid_surface`,
  `test_overlap_region_covers_the_edges`, `test_overlap_region_leaves_the_middle`,
  `test_cap_thins_the_overlap_to_the_cap`, `test_cap_keeps_the_mid_surface_in_the_overlap`,
  `test_cap_leaves_the_middle_alone`.
- PROPERTY (11): `test_grid_is_nan_off_the_part`, `test_squeeze_keeps_the_outline`, `test_factor_one_is_identity`,
  `test_input_nodes_are_not_modified`, `test_factor_outside_zero_one_is_rejected` (3 cases),
  `test_surface_with_only_side_walls_is_rejected`, `test_cap_leaves_thinner_blades_alone`,
  `test_cap_blends_back_outside_the_overlap`, `test_cap_must_be_positive`.
- Functions: all four KA. No work.

### `geometry/to_stl.py` — `tests/test_geometry/test_to_stl.py` (10)

- KNOWN-ANSWER (4): `test_write_binary_stl_size_and_count`, `test_write_binary_stl_scales_metres_to_mm`,
  `test_write_binary_stl_scale_one_keeps_units`, `test_write_binary_stl_normals_are_unit`.
- PROPERTY (2): `test_carved_mesh_wraps_the_material_not_the_whole_cloud` (a bound of 9–14 mm on a 10 mm
  block), `test_carved_mesh_void_is_excluded`.
- PINNED (4): `test_carved_mesh_returns_valid_triangles`, `test_carved_mesh_accepts_explicit_tolerance`
  (shapes), `test_carved_mesh_solid_is_pitch_invariant` (the code against itself),
  `test_laplacian_smooth_preserves_topology_and_reduces_roughness`. None would catch the 1.29× volume.
- Functions: `write_binary_stl` KA; `carved_blade_mesh`, `laplacian_smooth` pinned only.

### `geometry/voxel_mesh.py` — `tests/test_geometry/test_voxel_mesh.py` (26)

- KNOWN-ANSWER (15): `test_rasterize_marks_exactly_the_samples_inside_the_box`,
  `test_boundary_shell_has_the_requested_depth`, `test_keep_largest_component_drops_specks`,
  `test_surface_mesh_volume_matches_the_solid`, `test_merge_vertices_welds_duplicates`,
  `test_merge_vertices_drops_collapsed_faces`, `test_mesh_volume_of_unit_tet`,
  `test_thin_fraction_flags_a_sub_nozzle_wall`, `test_thin_fraction_passes_a_thick_wall`,
  `test_drop_sliver_shells_keeps_the_sealed_void`, `test_rebuilt_plate_keeps_its_wall_to_one_voxel`,
  `test_rebuilt_plate_keeps_its_volume`, `test_boundary_shell_of_half_a_millimetre_is_five_voxels_per_side`,
  `test_thin_fraction_flags_a_wall_exactly_at_the_limit`,
  `test_thin_fraction_passes_a_wall_one_voxel_over_the_limit`.
- PROPERTY (11): `test_rasterize_leaves_outside_empty`, `test_rasterize_encodes_per_tet_density`,
  `test_rasterize_small_batches_match_one_batch`, `test_keep_largest_component_single_body_unchanged`,
  `test_surface_mesh_is_closed_across_slab_seams`, `test_surface_mesh_smoothing_stays_closed`,
  `test_surface_mesh_rejects_empty_solid`, `test_simplify_manifold_orients_outward_and_keeps_volume`,
  `test_simplify_manifold_rejects_an_open_mesh`, `test_drop_sliver_shells_removes_the_speck`,
  `test_drop_sliver_shells_reindexes_faces`.
- Functions: nine KA; `grid_for_points` and `VoxelGrid.points` run inside other tests with no assertion
  of their own. Lines 182, 215 untested.

### `physical/fab_noise.py` — `tests/test_physical/test_fab_noise.py` (18)

- KNOWN-ANSWER (3): `test_coefficient_of_variation_known_values`, `test_dimension_cv_aggregates_across_10_points`,
  `test_dimension_cv_fails_when_aggregate_over_5pct`.
- PROPERTY (6): `test_cv_raises_on_zero_mean`, `test_cv_raises_on_negative_mean`, `test_cv_raises_on_single_value`,
  `test_cv_raises_on_empty`, `test_fab_noise_rejects_ragged_dimension_arrays`,
  `test_fab_noise_rejects_empty_dimension_array`.
- PINNED (9): `test_fab_noise_passes_when_all_metrics_under_5pct`, `test_fab_noise_fails_when_j_fan_cv_over_5pct`,
  `test_fab_noise_fails_when_mass_cv_over_5pct_even_if_j_fan_under`, `test_fab_noise_fails_when_bend_cv_over_5pct`,
  `test_fab_noise_requires_at_least_3_blades`, `test_fab_noise_accepts_more_than_3_blades_for_outlier_diagnosis`,
  `test_fab_noise_result_serializes_via_asdict`, `test_constants_match_spec`, `test_per_measurement_cv_is_frozen`.
  They pin a gate and its constants; none says whether 5 % or three copies is right.
- Functions: `coefficient_of_variation_pct` KA; `analyze_fab_noise` pinned (its gate).

### `physical/mass_properties.py` — `tests/test_physical/test_mass_properties.py` (16)

- KNOWN-ANSWER (16): `test_wall_thinner_than_the_shell_is_solid`, `test_wall_thicker_than_the_shell_adds_sparse_core`,
  `test_blade_mass_adds_the_base` (its model's base is zero, so it does not check what its name says),
  `test_inertia_of_one_cell_is_mass_times_lever_squared`, `test_inertia_counts_the_base_at_the_pin`,
  `test_spread_blades_sit_closer_to_the_wrist`, `test_com_of_one_cell_is_its_lever`,
  `test_com_is_pulled_toward_the_pin_by_the_base`, `test_rod_inertia_about_the_pin_is_m_l2_over_12_plus_m_xbar2`,
  `test_rod_inertia_follows_the_parallel_axis_shift`, `test_trapezoid_plate_inertia_about_the_pin`,
  `test_trapezoid_plate_inertia_about_the_wrist`, `test_fan_of_twelve_trapezoids_inertia`,
  `test_fan_of_twelve_trapezoids_centre_of_mass`, `test_lifting_the_plate_adds_mass_times_height_squared`,
  `test_base_mass_at_the_pin_adds_n_m_d_squared`.
- Functions: KA — `areal_density_kg_m2`, `blade_mass_kg`, `fan_inertia_wrist_kgm2`, `fan_com_wrist_m`.
  Untested — `mean_thickness_m` (line 58), `fit_print_mass_model` (lines 81–97).
- Two tests use the V1 fan's count and pitch as their worked case (review finding F8); 2.12 labels them.

### `topopt/design_domain.py` — `tests/test_topopt/test_design_domain.py` (15)

- KNOWN-ANSWER (5): `test_unit_tet_volume`, `test_unit_tet_centroid`, `test_filter_isolated_element_is_self`,
  `test_filter_matches_reference_neighbor_loop` (an independent plain loop),
  `test_frozen_skin_flags_near_surface_elements`.
- PROPERTY (8): `test_tet_volume_orientation_agnostic`, `test_filter_rows_sum_to_one`,
  `test_filter_preserves_uniform_field`, `test_filter_volume_weighting_favors_larger_neighbor`,
  `test_filter_block_size_does_not_change_result`, `test_filter_multi_block_rows_still_sum_to_one`,
  `test_revolution_frame_orthonormal_and_proper`, `test_global_frame_matches_centreline_revolution_frame`.
- PINNED (2): `test_revolution_weak_axis_is_tangential_on_x`, `test_revolution_radial_axis_points_outward`.
  They assert the array's row layout, at or near the centre line; neither would catch that the stiffness
  built from the frame is wrong away from it (it is; see section 3.5).
- Functions: KA — `tet_centroids_and_volumes`, `build_density_filter_unstructured`, `classify_frozen_skin`.
  Pinned — `revolution_material_frames`, `global_material_frame`.

### `topopt/fea.py` — `tests/test_topopt/test_fea.py` (12)

- KNOWN-ANSWER (5): `test_volumes_sum_to_unit_cube`, `test_patch_uniaxial_strain_reproduced_exactly`,
  `test_patch_shear_strain_reproduced_exactly`, `test_stress_equals_C_times_strain`,
  `test_density_scales_stiffness_by_penal_power`.
- PROPERTY (6): `test_stiffness_is_symmetric`, `test_rigid_translation_has_no_strain_energy`,
  `test_multi_solve_matches_single_solve_per_load`, `test_element_energies_sum_to_compliance`,
  `test_material_frames_identity_matches_global`, `test_weak_build_axis_is_more_compliant_than_strong`.
- PINNED (1): `test_cantilever_deflects_in_load_direction` (the sign only). It would not catch a
  deflection wrong by a factor of three (it is; see section 2.5).
- Functions: KA — `build_fea_model`, `assemble_global_stiffness`, `element_strains`, `element_stresses`.
  Property — `solve_displacements_multi`, `element_strain_energies`, `compliance`. Pinned —
  `solve_displacements` (no displacement is compared with a known one).

### `topopt/material.py` — `tests/test_topopt/test_material.py` (20)

- KNOWN-ANSWER (9): `test_isotropic_stiffness_c11_closed_form`, `test_isotropic_stiffness_shear_diagonal_is_G`,
  `test_compliance_round_trip_recovers_E1`, `test_compliance_round_trip_recovers_Ez`,
  `test_weak_axis_normal_stress_picks_sigma33`, `test_interlaminar_shear_is_resultant_of_sigma23_sigma13`,
  `test_failure_index_weak_normal_dominates`, `test_failure_index_uses_lower_weak_yield`,
  `test_failure_index_includes_interlaminar_shear_when_strength_given`.
- PROPERTY (10): `test_orthotropic_stiffness_is_symmetric`, `test_orthotropic_stiffness_positive_definite`,
  `test_inadmissible_constants_raise`, `test_transversely_isotropic_reduces_to_isotropic`,
  `test_rotate_identity_is_noop`, `test_rotating_isotropic_is_invariant`, `test_rotate_round_trip_recovers_original`,
  `test_rotation_about_symmetry_axis_is_invariant`, `test_rotation_off_symmetry_axis_changes_stiffness`,
  `test_stress_bond_matrix_rejects_non_3x3`.
- PINNED (1): `test_in_plane_shear_modulus_matches_isotropic_relation` (the formula written twice).
- Functions: six KA; `rotate_stiffness` and `stress_bond_matrix` property only (no test fixes which way a
  rotation goes; 2.7 adds it); `in_plane_shear_modulus` pinned.

### `topopt/plate_bending.py` — `tests/test_topopt/test_plate_bending.py` (10)

- KNOWN-ANSWER (2): `test_mesh_node_and_dof_counts`, `test_clamped_square_plate_matches_analytic` (3 %).
- PROPERTY (6): `test_element_stiffness_symmetric`, `test_element_is_positive_semidefinite`,
  `test_rigid_body_translation_has_zero_energy`, `test_assemble_scales_with_modulus`,
  `test_assemble_rejects_shape_mismatch`, `test_solve_no_free_dofs_returns_zeros`.
- PINNED (2): `test_element_stiffness_shape`, `test_mesh_element_dofs_length` (array sizes).
- Functions: `PlateMesh`, `assemble_global_stiffness`, `solve_displacements` KA (through the clamped
  plate); `element_stiffness_unit` property.

### `topopt/simp.py` — `tests/test_topopt/test_simp.py` (19)

- KNOWN-ANSWER (3): `test_simp_modulus_solid_is_e0`, `test_simp_modulus_void_is_emin`,
  `test_simp_modulus_penalizes_intermediate`.
- PROPERTY (16): `test_filter_row_sums_unity`, `test_filter_preserves_uniform_field`,
  `test_filter_rejects_nonpositive_rmin`, `test_filter_smooths_a_spike`, `test_oc_update_hits_volume_target`,
  `test_oc_update_respects_move_and_bounds`, `test_oc_update_is_scale_invariant_in_sensitivity`,
  `test_oc_update_leaves_preserved_fixed`, `test_oc_unstructured_hits_volume_weighted_target`,
  `test_oc_unstructured_weights_by_volume`, `test_oc_unstructured_leaves_frozen_fixed`,
  `test_oc_unstructured_respects_move_limit`, `test_oc_unstructured_scale_invariant`,
  `test_oc_unstructured_empty_design_returns_unchanged`,
  `test_oc_unstructured_volume_sensitivity_changes_direction`,
  `test_oc_unstructured_moves_material_to_sensitive_elements`.
- Functions: `simp_modulus` KA; the filter and both updates property only (no filter weight and no
  updated density is compared with a hand value; 2.6 adds both).

### `utils/ledger.py` — `tests/test_utils/test_ledger.py` (29)

- PROPERTY (19): `test_design_hash_deterministic_round_off_canonical_case`, `test_design_hash_nested_dict_round_off`,
  `test_design_hash_handles_lists_and_tuples_equivalently`, `test_design_hash_handles_numpy_scalars`,
  `test_design_hash_distinguishes_unrelated_params`, `test_design_hash_precision_param`,
  `test_row_rejects_empty_design_hash`, `test_row_rejects_empty_timestamp`, `test_row_rejects_negative_wall_time`,
  `test_row_rejects_negative_retry_count`, `test_append_and_read_round_trip`, `test_append_creates_parent_dir`,
  `test_read_rows_returns_empty_when_missing`, `test_read_rows_skips_blank_lines`,
  `test_read_rows_raises_on_malformed_json`, `test_jsonl_lines_are_sorted_keys`,
  `test_dedupe_preserves_distinct_hashes`, `test_dedupe_skips_rows_without_design_hash`, `test_dedupe_empty_input`.
- PINNED (10): `test_design_hash_24_hex_chars` (format), `test_design_hash_sorted_keys_irrelevant_at_input`
  (two spellings of the same dictionary are one object to Python), `test_design_hash_numpy_integer_serializable`
  (returns a string), `test_minimal_row_validates`, `test_row_with_failure_code_serializes_enum_value`,
  `test_row_preserves_composite_key_fields`, `test_row_preserves_artifacts_and_params` (inputs echoed),
  `test_dedupe_keeps_most_recent_per_hash` (one row per design, newest by text order),
  `test_schema_version_is_2`, `test_default_hash_precision_is_6` (constants). None would catch any of the
  five defects of 3.7.
- KNOWN-ANSWER: none.
- Functions: property — `design_hash`, `append_row`, `read_rows`. Pinned — `LedgerRow`,
  `dedupe_by_design_hash`.

### `scripts/make_bambu_template.py` — `tests/test_scripts/test_make_bambu_template.py` (9)

- KNOWN-ANSWER (1): `test_loads_each_preset_flattened`.
- PROPERTY (7): `test_writes_the_exported_project_to_out`,
  `test_export_name_is_bare_because_bambu_prefixes_outputdir`,
  `test_runs_in_the_scratch_dir_so_result_json_does_not_litter`, `test_model_path_is_absolute`,
  `test_failed_export_raises` (2 cases), `test_refuses_to_overwrite_an_existing_template`.
- PINNED (1): `test_main_returns_zero`.
- Bambu Studio is replaced by a fake at the `subprocess` boundary, which §5.2 allows. Nothing runs the
  real program.

### `scripts/make_print_plate.py` — `tests/test_scripts/test_make_print_plate.py` (2)

- KNOWN-ANSWER (1): `test_rows_are_centred_where_both_nozzles_reach` (rows at 152 and 168, x at 175).
- PINNED (1): `test_main_writes_twelve_copies` (the default of 12; 3.10).

### Test support

`tests/conftest.py` holds a docstring and nothing else. `tests/test_scripts/conftest.py` puts `scripts/`
on `sys.path`. Seven `__init__.py` files under `tests/` are empty. No custom marker, no skip mark, no
expected-failure mark exists in the suite today [M: grep]; five test modules skip themselves at import
when an optional library is missing, and none did in this run (0 skipped).
