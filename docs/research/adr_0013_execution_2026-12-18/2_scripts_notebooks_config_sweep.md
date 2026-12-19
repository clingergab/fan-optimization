# ADR-0013 execution sweep 2 — scripts, notebooks, configs, data, root plumbing, test support, spikes

**Date:** 2026-12-18. **Checked against:** `main` at `1eb40e0`. **Scope:** everything outside `src/fanopt/`
and the test modules. Read-only sweep; nothing in the repository was changed.

**How each statement was checked**

- **[ran]** — a command or script was run for this report (AST import scan of every script, kept module
  and kept test; JSON parse of every notebook; `git ls-files`, `git diff`, `git ls-remote`; three script
  test files run with outputs in pytest's temp directory only).
- **[read]** — the file was read; nothing was executed.
- **[vetting]** — taken from `docs/research/v1_code_vetting_2026-12-18/6_tests_scripts_crosscutting.md`
  and not re-checked here.

**Facts that apply to every section [ran]**

- `git diff --quiet v1-final HEAD -- scripts notebooks configs data src tests` exits 0: every file this
  report proposes to delete is byte-identical at the tag `v1-final` (`5823354`).
- `git ls-remote --tags origin` lists `v1-final` and `v1.0-print`: the tag is on the remote, not only local.
- Legend for module status under ADR-0013: **K** kept, **F** kept with a named fix, **X** kernel extracted
  then module removed, **R** removed.

---

## A. `scripts/` — 45 files

### A.1 The four scripts ADR-0013 keeps

| Script | Imports | Test and what it checks | Side effects | Verdict |
|---|---|---|---|---|
| `make_bambu_template.py` (87 lines) | `geometry.bambu_3mf` [K] | `test_make_bambu_template.py`, 8 collected, pass [ran]. Bambu Studio is replaced by a fake at the `subprocess.run` boundary; checks the three presets are flattened, the export name is bare, the working directory, the absolute model path, and that a failed export raises. No test covers an existing `--out`. | Runs Bambu Studio; `shutil.move` onto `--out` with **no existence check** (line 62); the docstring example writes into `print_ready/rebuild/`. | **KEEP-EDIT — AGREES.** Edits: (1) refuse to overwrite `--out`, with a test (ADR decision 4 already asks for this); (2) the docstring names `build_print_blades.py --template` and `print_ready/P2C_blade_00_rebuilt.3mf`, both gone from `main` after the retirement. |
| `make_print_plate.py` (70 lines) | `geometry.bambu_3mf` [K], `geometry.print_plate` [K] | `test_make_print_plate.py`, 2 tests, pass [ran]. Builds a real project with `write_bambu_project`, checks rows are centred where both H2C nozzles reach (known answer: y = 152, 168; x = 175) and that the default writes 12 copies. | Writes `--out`; overwrite is refused inside the library (`print_plate.py:119-120`, tested at `test_print_plate.py:126`). | **KEEP — AGREES.** No edit needed. It has near-term work: `print_ready/` holds single-blade V1.1 projects dated 2026-12-18 but no V1.1 plate of 12 (the only plate file is the V1 flat control of 2026-11-26) [ran `ls`]. |
| `gen_benchmark_meshes.py` (393 lines) | `cfd.airfoil_shapes` [K]; `gmsh` | `test_gen_benchmark_meshes.py`, 10 tests (not run here, because one writes into the repository). Checks argument parsing, that a file is written and that marker names appear. `test_thin_plate_2d_default_output_path_under_spike_0_6d` (lines 146-164) deletes then writes then deletes `<repo>/data/spike_0_6d/meshes/thin_plate_2d.su2`; `test_cli_default_output_path_resolves` pins the default `data/spike_0_6c/meshes`. | Default output is inside `data/spike_0_6c/` or `data/spike_0_6d/`, the two folders ADR decision 11 moves out. Overwrites. | **DELETE — DISAGREEMENT.** See A.2. |
| `run_spike_0_5.py` (266 lines) | `physical.fab_noise` [F]: `CV_GATE_PCT`, `N_BLADES_REQUIRED`, `BladeMeasurements`, `analyze_fab_noise` | `test_run_spike_0_5.py`, 10 tests, pass [ran]. All ten are exit codes and JSON keys; none is a known answer. Line 94 asserts `spec_reference` starts with `docs/plan_R11.md`. | Default writes `data/spike_0_5/results.json` (overwrites). No tracked input: `data/spike_0_5/measurements.template.csv` is on disk but ignored. | **DELETE — DISAGREEMENT.** See A.2. |

### A.2 Why two of the four should not be kept

**`run_spike_0_5.py` cannot survive the ADR's own fix to the module it wraps.**

- ADR decision 4 reduces `physical/fab_noise.py` to `coefficient_of_variation_pct` only. The script
  imports four other names from that module [ran AST]. After the fix it fails at import.
- It requires a `j_fan_proxy` column and gates on a 5 % limit from the V1 plan; the objective and the
  measurement are both open.
- Its docstring and its output cite `docs/plan_R11.md` and `docs/spike_0_5_protocol.md`, which decision 13
  archives. Keeping it correct would mean editing its test (line 94), which decision 7 rules out
  ("no surviving test is edited beyond import paths").
- What is worth keeping, the coefficient of variation, stays in the package. The duplicate-build spread
  check for the new rig is written when the measurement ADR says what is measured.

**`gen_benchmark_meshes.py` is import-clean and nothing else.**

- Nothing on `main` will consume its output: the three templates whose marker names it is written to match
  (`oscillating_airfoil_benchmark.cfg.j2`, `thin_plate_2d_pitching.cfg.j2`, `fan3d_unsteady.cfg.j2`) and
  the runner `cfd/naca_benchmark.py` are all removed.
- The kept, verified module `cfd/airfoil_mesh.py` already meshes a 2D outline in a circular far field. The
  script is a second, unverified implementation (the vetting classed it V1-only and its test checks only
  that a file exists and marker names appear).
- 256 lines of gmsh logic sit in the script, against `CLAUDE.md` §4.2.
- The ADR's own condition ("its test stops writing into `data/`") needs a surviving test changed or
  removed and the script's two default paths changed, which contradicts decision 7.
- The simulation regime is open (`CLAUDE.md` §1.2), and the solver spike lives in `spikes/` and may not
  import from `scripts/`. If a spike wants the thin-plate mesh it copies the function from `v1-final`.

### A.3 The 41 scripts ADR-0013 removes — one row each

All verdicts **DELETE — AGREES**. "Import-clean after" means the script would still import once the removed
modules are gone; eight would, so the removal has to be by name, not by a failed-import test.

| Script | Lines | Purpose | `fanopt` imports | Import-clean after | Test file | Side effects [read / vetting] |
|---|---|---|---|---|---|---|
| `analyze_phase4.py` | 78 | Pareto front and print picks from a 2D-campaign checkpoint | `bo.results` [X] | no | `test_analyze_phase4.py` | writes `data/phase4_bo/analysis.json`, `pareto.png`; overwrites |
| `build_print_blades.py` | 336 | Rebuild a TO blade as an on-edge STL, report and Bambu project | `bo.blade_codec` R, `cfd.blade_verify` R, `geometry.bambu_3mf` K, `geometry.blade` R, `geometry.blade_detent` R, `geometry.blade_tail` R, `geometry.meridian_flatten` R, `geometry.print_blade` X, `geometry.rib_detent` R, `geometry.schema` R, `geometry.thickness_squeeze` K, `geometry.to_stl` F, `topopt.blade_fea_mesh` R, `topopt.design_domain` F | no | `test_build_print_blades.py` | writes into `print_ready/`; refuses to overwrite (lines 107-109). **Near-term use: see A.4** |
| `calibrate_print_mass.py` | 207 | Build and slice sample blades, fit the as-printed mass model | `bo.blade_codec` R, `cfd.blade_verify` R, `geometry.bambu_3mf` K, `physical.print_effort` X | no | `test_calibrate_print_mass.py` | runs Bambu Studio and a child `build_print_blades.py`; rewrites `print_ready/mass_calibration/template_no_brim.3mf` and the tracked `data/v2_w1/print_mass_calibration.json`. **See A.4** |
| `diagnose_su2_pitching_regime.py` | 399 | Classify a pitching history by phase lag | none (imports the sibling script `parse_su2_history_to_cycles`) | **yes** | `test_diagnose_su2_pitching_regime.py` | writes JSON and PNG beside the input. Its phase labels are wrong and its tests pin the error [vetting] |
| `fan_addin.py` | 81 | Export STLs and a STEP from the pre-trapezoid generator | `geometry.fan_assembly` R, `geometry.generator` R | no | `test_fan_addin.py` | writes `blade_N.stl`, `deployed_fan.step`; overwrites |
| `launch_phase4.py` | 215 | Check two PASS markers, then create git tag `phase4-launch` | none | **yes** | `test_launch_phase4.py` | **creates a git tag**; reads the markers decision 11 withdraws |
| `parse_su2_history_to_cycles.py` | 303 | SU2 history to per-cycle coefficients | none | **yes** | `test_parse_su2_history.py` | writes a CSV. Takes the last inner iteration as converged with no residual check [vetting] |
| `print_strategy.py` | 95 | Does the open fan fit a 256 × 256 mm bed | `geometry.fan_assembly` R, `geometry.generator` R | no | `test_print_strategy.py` | none. Bed size is not the H2C |
| `recommend_designs.py` | 130 | Merge campaign picks with fine-tier results | `bo.blade_results` R, `bo.results` X | no | `test_recommend_designs.py` | writes `data/phase6_recommend/recommended.json`; ranks by V1 `J_fan` |
| `rerank_v1_effort.py` | 169 | Re-rank the V1 ledger by `j_fan` per push-only work | `bo.blade_codec` R, `cfd.blade_verify` R, `geometry.schema` R, `physical.print_effort` X | no | `test_rerank_v1_effort.py` | rewrites the tracked `data/v2_w1/v1_inertial_effort.csv` and summary |
| `rescreen_blade_to.py` | 136 | Re-screen saved TO densities | `cfd.blade_verify` R, `geometry.schema` R, `topopt.blade_fea_mesh` R, `topopt.blade_topopt` R | no | `test_rescreen_blade_to.py` | writes `data/stage4_blade_to/…` |
| `run_blade_campaign_distributed.py` | 181 | One session of the shared-ledger campaign | `bo.blade_campaign` R, `bo.blade_objective_3d` R, `bo.distributed_campaign` R, `cfd.phase3` R, `cfd.phase5` R | no | `test_run_blade_campaign_distributed.py` | appends to a ledger on Drive; runs SU2. Must not run (`CLAUDE.md` §7.4 point 6) |
| `run_naca_benchmark.py` | 83 | Run the pitching NACA 0012 case | `cfd.naca_benchmark` R | no | `test_run_naca_benchmark.py` | writes `data/spike_0_6c/naca/metrics.json`; runs SU2. Never compared with reference data |
| `run_phase1_smoketest.py` | 21 | Stub that prints "not yet implemented" | none | **yes** | none | none |
| `run_phase2_blade_to.py` | 154 | Per-design 3D SIMP batch | `cfd.blade_verify` R, `geometry.schema` R, `topopt.blade_fea_mesh` R, `topopt.blade_topopt` R | no | `test_run_phase2_blade_to.py` | writes `data/phase2_blade_to/…` |
| `run_phase2a_baseline_cfd.py` | 142 | 2D steady baseline load | `cfd.configs` R, `cfd.j_fan` R, `cfd.mesh_2d_slice` R, `cfd.parsers` R | no | `test_run_phase2a_baseline_cfd.py` | writes `data/phase2a_baseline_cfd/…` |
| `run_phase3_correlation.py` | 77 | Steady against unsteady 2D correlation gate | `cfd.correlation` F (uses `correlate`, which the fix removes), `cfd.phase3` R | no | `test_run_phase3_correlation.py` | rewrites the tracked `data/phase3_sweep/correlation.json`; runs SU2 |
| `run_phase4_bo.py` | 117 | 2D-objective campaign | `bo.cfd_objective` R, `bo.objective` R, `bo.orchestration` R, `cfd.phase3` R | no | `test_run_phase4_bo.py` | writes `data/phase4_bo/…`; runs SU2 |
| `run_phase5_verify.py` | 129 | 3D check of 2D-campaign picks | `bo.results` X, `cfd.phase5` R | no | `test_run_phase5_verify.py` | writes `verification.json`; runs SU2 |
| `run_phase5_verify_blade.py` | 208 | Fine-tier re-run of top campaign designs | `cfd.blade_verify` R, `cfd.phase5` R | no | `test_run_phase5_verify_blade.py` | reads Drive shards; writes `verification.json`; runs SU2 |
| `run_phase6_physical.py` | 87 | Reduce bench CSVs against V1 predictions | `physical.calibration` R | no | `test_run_phase6_physical.py` | writes `physical_results.json`. **See A.4** |
| `run_spike_0_1.py` | 257 | Launch Fusion 360 headless | none | **yes** | none | starts an external application; deletes stale markers |
| `run_spike_0_3_baseline.py` | 253 | IMU and anemometer grid to a proxy | `physical.anemometer` R, `physical.imu` R | no | `test_run_spike_0_3_baseline.py` | writes `data/spike_0_3/baseline.json`. The proxy is a mass flow named as a force [vetting] |
| `run_spike_0_4.py` | 518 | Click-feature bench analysis | `physical.click_rig` R | no | `test_run_spike_0_4.py` | writes `data/spike_0_4/results.json` |
| `run_spike_0_6.py` | 342 | Aggregate Colab compute-budget rows | `utils.compute_probe` R | no | `test_run_spike_0_6.py` | writes `data/spike_0_6/results.json` |
| `run_spike_0_6a.py` | 145 | Placeholder timing runner | none | **yes** | `test_run_spike_0_6a.py` | dry run writes a zero as a result |
| `run_spike_0_6b.py` | 174 | Placeholder cantilever check (solver raises `NotImplementedError`) | none | **yes** | `test_run_spike_0_6b.py` | dry run writes the analytic value as "measured" |
| `run_spike_0_6c.py` | 179 | Aggregate 0.6c into the launch marker | `cfd.spike_0_6c` R | no | `test_run_spike_0_6c.py` | default run overwrites the tracked `data/spike_0_6c/PASS` and `results.json` |
| `run_spike_0_6c_1.py` | 357 | Check the Mach 1e-9 config parses | `cfd.configs` R, `cfd.spike_0_6c` R | no | none of its own (inside `test_run_spike_0_6c.py`) | overwrites tracked `sub_1_result.json`, `sub_1.PASS`; may run SU2 |
| `run_spike_0_6d.py` | 247 | Aggregate 0.6d into the launch marker | `cfd.spike_0_6d` R | no | `test_run_spike_0_6d.py` | overwrites the tracked `data/spike_0_6d/PASS`, `results.json` |
| `run_spike_0_6d_1.py` | 181 | Force symmetry check | `cfd.spike_0_6d` R | no | `test_run_spike_0_6d_1.py` | writes `data/spike_0_6d/sub_1_result.json` |
| `run_spike_0_6d_2.py` | 211 | Two-frequency added-mass check | `cfd.spike_0_6d` R | no | `test_run_spike_0_6d_2.py` | overwrites tracked `sub_2_result.json`, `sub_2.PASS` |
| `run_spike_0_6d_3.py` | 136 | Compressible against incompressible | `cfd.spike_0_6d` R | no | `test_run_spike_0_6d_3.py` | writes `sub_3_result.json` |
| `run_spike_0_7.py` | 21 | Empty scaffold | none | **yes** | none | none |
| `run_spike_0_7a.py` | 491 | Random parameter sets through a bounding-box stand-in generator | `geometry.spike_0_7a` R | no | `test_run_spike_0_7a.py` | writes `data/spike_0_7a/…`. Two geometry tests import this script; both are on the ADR's removed list |
| `run_spike_0_7b.py` | 434 | Synthetic campaign-machinery timing | `bo.spike_0_7b` R | no | `test_run_spike_0_7b.py` | writes `data/spike_0_7b/results.json` |
| `run_spike_0_7c.py` | 264 | Compare two ledgers at fixed budgets | `bo.spike_0_7c` R | no | `test_run_spike_0_7c.py` | writes `data/spike_0_7c/results.json` |
| `run_spike_0_7c_seed.py` | 178 | 50 Sobol rows scored by a synthetic function | `bo.spike_0_7b` R, `bo.spike_0_7c` R | no | none | appends to `data/phase0/sobol_seed/results.jsonl` |
| `run_spike_0_7c_smoke.py` | 318 | Fabricated ledgers through 0.7c | `bo.spike_0_7b` R, `bo.spike_0_7c` R | no | none of its own | temp directory |
| `smoke_test.py` | 101 | Old design JSON to mass and inertia | `geometry.assembly_cad` R, `geometry.fan_assembly` R, `geometry.generator` R, `geometry.generator_cad` R, `geometry.schema` R | no | `test_smoke_test.py` | optional `--out` |
| `spike_0_2_analyze.py` | 214 | Torsional-pendulum inertia from period CSVs | `physical.inertia` R | no | `test_spike_0_2_analyze.py` | writes `data/spike_0_2/results.json` |

Count check [ran]: 45 scripts; 6 have no test file of their own (`run_phase1_smoketest`, `run_spike_0_1`,
`run_spike_0_6c_1`, `run_spike_0_7`, `run_spike_0_7c_seed`, `run_spike_0_7c_smoke`), which gives the ADR's
39 script test files.

### A.4 Removed scripts with a near-term use, and what deletion costs

| Need | Script | What deletion means | How `v1-final` covers it |
|---|---|---|---|
| Rebuilding a V1.1 blade (a changed tail, another material, a new printer template) | `build_print_blades.py` | Cannot be done from `main`. Not needed to print what exists: both V1.1 single-blade projects (optimized blade and flat control, dated 2026-12-18) are already in `print_ready/`. | `git worktree add ../fan-v1 v1-final`, then the command in `docs/print_guide.md` §7. Its inputs are **not** in git at any commit: `print_ready/drive_recovery/` (TO density and centroid arrays, campaign shards; 71 MB) and `print_ready/rebuild/H2C_pla_template.3mf`. Both are on this machine [ran `ls`]; the tag does not protect them. |
| A V1.1 plate of 12 | `make_print_plate.py` | Kept. No gap. | — |
| A printer or filament template | `make_bambu_template.py` | Kept. No gap. | — |
| Weighing or slicing parts | `calibrate_print_mass.py` | The slicing helpers it uses stay in the kept library (`bambu_3mf.sliced_filament_g`, `filament_density_kg_m3`, `with_project_settings`), and the fit moves with the mass kernel. Only the V1 sample-building loop goes. | Check out the tag to re-run the V1 calibration; the result is already tracked in `data/v2_w1/print_mass_calibration.json`. |
| Analysing the evening tests (`spikes/2026-12-evening-facts/README.md`, T1–T8) | none | No script is needed. The tests are read off video, a luggage scale, the meter and a stopwatch, and are logged by hand in `docs/phase_logs/v2_w0_ground_truth.md`. | — |
| T4 inertia by pendulum | `spike_0_2_analyze.py` does **not** fit | T4 is a hanging (gravity) pendulum, I = m·g·d·T²/(4π²). The script is a torsion-wire pendulum, I = κ·(T/2π)². Different formula and inputs; the vetting's "keep" for this script does not hold [read]. | — |
| Reducing bench measurements against predictions | `run_phase6_physical.py`, `run_spike_0_3_baseline.py` | Both compare with V1 `J_fan` or compute the mislabelled proxy. The vetting's "keep" for these does not hold under the current direction; the rig's reduction code is new work under the measurement ADR. | Tag, for reference only. |

Documents that stay in place and still tell the reader to run removed scripts: `docs/print_guide.md` lines
17, 167, 326 (`build_print_blades.py`); `docs/phase_logs/v2_w1_inertial_effort.md` lines 25, 59, 103, 107
(`calibrate_print_mass.py`, `rerank_v1_effort.py`); `README.md` line 26. Each needs "at tag `v1-final`".

---

## B. `notebooks/` — 22 notebooks and `README.md`

Every notebook was parsed as JSON [ran]. A scan for token shapes (GitHub, Google, AWS, Slack, private-key
headers) over sources **and stored outputs** found no literal secret in any notebook.

| Notebook | Size | Cells (code) | Stored output | Hard-coded paths | Credential references | Purpose | Verdict |
|---|---|---|---|---|---|---|---|
| `aero_objective_walkthrough` | 10 KB | 11 (4) | none | relative only | none | Explainer of the 2D-slice score; imports two modules that do not exist [vetting] | DELETE — AGREES. Its teaching text explains a retired and untrusted score; not worth salvaging |
| `colab_fan_review` | 14 KB | 13 (6) | none | Colab, Drive `MyDrive/fanopt` | Drive mount | Carved field to STL to 12-blade render | DELETE — AGREES |
| `colab_naca_benchmark` | 11 KB | 11 (5) | none | Colab, Drive, `~/su2-local` | Drive mount; sets an environment variable (path, not a secret) | Pitching NACA 0012 run | DELETE — AGREES. The vetting's "keep with conditions" fails: its runner and template are removed |
| `colab_phase2a_baseline_cfd` | 6 KB | 13 (6) | none | Colab | none | 2D steady baseline | DELETE — AGREES |
| `colab_phase3_correlation` | 43 KB | 9 (4) | 4 cells, 33 KB, 1 PNG; text output prints a home-directory path and a local SU2 path | Colab; home directory in outputs | none | 2D correlation gate | DELETE — AGREES |
| `colab_phase4_aero_campaign` | 18 KB | 20 (9) | none | Colab, Drive | Drive mount | First 2D campaign; clones a branch that no longer exists | DELETE — AGREES |
| `colab_phase4_runner` | 11 KB | 11 (5) | none | Colab, Drive | Drive mount | 2D multi-objective campaign | DELETE — AGREES |
| `colab_phase5_bakeoff` | 12 KB | 14 (7) | none | Colab, Drive | Drive mount | 3D tiebreak of 2D winners | DELETE — AGREES |
| `colab_phase5_verify` | 10 KB | 11 (5) | none | Colab, Drive | Drive mount | 3D check of old-codec picks | DELETE — AGREES |
| `colab_spike_0_6c` | 26 KB | 24 (11) | none | Colab, Drive `MyDrive/fan-optimization` | **cell 22** reads Colab secret `GITHUB_PAT`, puts it in a push URL passed to a `!git push` shell line; **cell 21** (markdown) describes it; **cell 2** has a GitHub user name and an e-mail address as literals | Spike 0.6c; pushes PASS markers to `main` | DELETE — AGREES |
| `colab_spike_0_6d` | 29 KB | 24 (11) | none | Colab, Drive `MyDrive/fan-optimization` | **cell 22** reads `GITHUB_PAT` and builds a push URL to `main`; **cell 21** describes it; **cell 2** has the user name and e-mail literals | Spike 0.6d; pushes PASS markers to `main`; deletes a Drive folder on re-run | DELETE — AGREES |
| `colab_stage2_probe` | 11 KB | 12 (6) | none | Colab, Drive | Drive mount | Coarse against fine probe | SALVAGE-THEN-DELETE (B.1) |
| `colab_stage3_campaign` | 33 KB | 29 (15) | none | Colab, Drive, `/content/cfd` | Drive mount | The V1 campaign | SALVAGE-THEN-DELETE (B.1) |
| `colab_stage3c_verify` | 13 KB | 17 (8) | none | Colab, Drive | Drive mount | Fine re-run of the top 20 | SALVAGE-THEN-DELETE (B.1) |
| `colab_stage4_blade_to` | 12 KB | 15 (7) | none | Colab, Drive | Drive mount | Per-design 3D SIMP | SALVAGE-THEN-DELETE (B.1) |
| `colab_stage4_rescreen` | 12 KB | 13 (6) | none | Colab, Drive | Drive mount | Re-screen saved TO fields | DELETE — AGREES |
| `geometry_inspection` | 0.6 KB | 1 (0) | none | none | none | Empty scaffold | DELETE — AGREES |
| `learn_self_intersection` | 251 KB | 13 (5) | 2 cells, 245 KB, 2 PNG | none | none | Teaching note: a blade curled until it passes through itself | DELETE — AGREES. Optional salvage in B.1 |
| `pareto_analysis` | 0.6 KB | 1 (0) | none | none | none | Empty scaffold | DELETE — AGREES |
| `physical_results` | 5 KB | 9 (4) | none | repo-relative `data/phase6_*` (absent) | none | Bench reduction against V1 predictions | DELETE — AGREES |
| `render_failed_blades` | 7 KB | 12 (5) | none | Colab, Drive | Drive mount | Render old-codec blades | DELETE — AGREES |
| `render_top_blades` | 10 KB | 15 (7) | none | Colab, Drive | Drive mount | Render 2D-campaign winners | DELETE — AGREES |
| `README.md` | 8 KB | — | — | — | lines 82-83 tell the reader to store a GitHub token as the Colab secret `GITHUB_PAT` | Index and run guide; lists the broken 2D explainer as current | **DELETE — ADDITION.** ADR decision 9 says "all 22"; the README is the 23rd file and would be left describing an empty folder |

### B.1 What to salvage before deleting

1. **How the kept campaign data was produced** (into `data/campaign_trapezoid/README.md`, which decision 12
   already edits). These values exist only in notebook cells [read]:
   - campaign: 3 Colab sessions on one shared ledger, target 300 designs, 24 Sobol starts plus 2 injected
     seeds, one quarter of later dispatches drawn as exploration, 3 cycles and 30 inner iterations
     (`colab_stage3_campaign` cell 5);
   - fine re-run: top 20 by coarse score at 5 cycles and 60 inner iterations, 10 promoted
     (`colab_stage3c_verify` cell 8; `colab_stage2_probe` cell 7 defines the same two levels);
   - structure: top 10, 40 iterations, mesh 0.6 mm, skin 0.5 mm, volume-fraction ladder
     0.25 / 0.35 / 0.45 / 0.60, tip-deflection limit 1.0 mm, safety factor 2.0 on PETG yield
     (`colab_stage4_blade_to` cell 6);
   - environment: SU2 v8.0.1 prebuilt Linux binary, `main` cloned at run time, pip packages unpinned, no
     commit hash saved with results [vetting].
2. **Where the untracked V1 raw data is** (one paragraph in the same README or in `docs/archive/README.md`):
   Drive `My Drive/fanopt/{campaign_trapezoid, stage3_verify_blade or phase5_verify_blade, stage4_blade_to,
   phase4_bo, phase5_verify}` and `My Drive/fan-optimization/` for the two spike runs. The notebooks are
   the only place these folder names are written down; Stage 3.C writes to one verification folder name
   and Stage 4 reads the other [vetting].
3. **Optional:** the direction-neutral part of `learn_self_intersection` (cells 0, 1 and 4: what a
   self-intersecting solid is and why a mesher or slicer rejects it) is about 1 kB of text. Its takeaway
   cell is about the 2D-slice campaign and should not be carried. Not required: the fold and seam checks
   are new work and will need their own explanation.

Nothing else in the notebooks is worth carrying: the SU2 installer and runner cells are tied to the removed
templates.

---

## C. `configs/` — 10 tracked files

| File | What it is | Reader | Verdict |
|---|---|---|---|
| `su2/fan3d_steady.cfg.j2` | 3D steady template | `cfd/configs.py` [R] | DELETE — AGREES |
| `su2/fan3d_unsteady.cfg.j2` | 3D unsteady template with the wrong reference state | `cfd/configs.py` [R] | DELETE — AGREES |
| `su2/oscillating_airfoil_benchmark.cfg.j2` | NACA 0012 benchmark template | `cfd/configs.py` [R] | DELETE — AGREES |
| `su2/slice_steady.cfg.j2` | 2D steady template | `cfd/configs.py` [R] | DELETE — AGREES |
| `su2/slice_unsteady.cfg.j2` | 2D unsteady template | `cfd/configs.py` [R] | DELETE — AGREES |
| `su2/thin_plate_2d_pitching.cfg.j2` | Thin-plate template for spike 0.6d | `cfd/configs.py` [R] | DELETE — AGREES |
| `architecture_enumeration.yaml` | Blade count 8/10/12 and print orientation axes | only `bo/architecture.py` [R] | **DELETE — ADDITION** (not named in the ADR) |
| `fusion/README.md` | Spike 0.1 Fusion 360 instructions | `scripts/run_spike_0_1.py` [R] | **DELETE — ADDITION** |
| `fusion/fan_script.py` (232 lines) | Fusion 360 script; hard-codes a home-directory path | same | **DELETE — ADDITION** |
| `fusion/fan_script.manifest`, `fusion/params.example.json` | Add-in manifest; pre-trapezoid parameters (200 mm blade, 20 mm hub) | `run_spike_0_1.py`, `fan_addin.py` [R] | **DELETE — ADDITION** |

- No slicer profile or Bambu template is in `configs/`. Bambu templates are made by
  `make_bambu_template.py` from the presets inside the Bambu Studio application and live in
  `print_ready/rebuild/`.
- No kept module reads anything under `configs/` [ran grep over the 16 kept modules]. With the four
  additions the tracked directory is empty and disappears.
- Left on disk afterwards, ignored and untracked: `configs/fusion/params.json` and
  `configs/fusion/.vscode/`. Remove by hand.

---

## D. `data/` — 19 tracked files

No kept test reads any file under `data/` [ran]. The only kept-list test that touches `data/` is
`test_gen_benchmark_meshes.py`, which writes there (A.1).

| File | What it is | Read by | Verdict |
|---|---|---|---|
| `campaign_trapezoid/README.md` | Description of the ledger | people; linked from the root `README.md` | KEEP-EDIT — AGREES, with more edits than the ADR lists: see below |
| `campaign_trapezoid/evaluations_colab-0.jsonl` (295 rows), `-1` (243), `-2` (300) | The V1 campaign ledger, 838 rows [ran] | removed scripts only | KEEP as a record — AGREES |
| `phase3_sweep/correlation.json` | The 2D steady-against-unsteady gate result: R² 0.96, 6 designs, "passed" | written by `run_phase3_correlation.py` [R] | **MOVE to `docs/archive/v1_data/phase3_sweep/` — ADDITION.** It is a pass record for the 2D-slice score that ADR-0004 found blind, produced by `correlate`, which decision 4 removes because an anti-correlated proxy passes it. Same class as the two spike folders |
| `spike_0_6c/PASS`, `sub_1.PASS`, `results.json`, `sub_1_result.json` | Launch-gate marker for the Mach 1e-9 setting | `launch_phase4.py` [R] | MOVE to `docs/archive/v1_data/` — AGREES |
| `spike_0_6d/PASS`, `sub_2.PASS`, `results.json`, `sub_2_result.json` | Launch-gate marker; records the factor 1.1e12 as advisory | `launch_phase4.py` [R] | MOVE to `docs/archive/v1_data/` — AGREES |
| `stage4_to/stage4_summary.json`, `stage4_rescreen_summary.json`, `00_ffe19f9e3e7fa81ba847bbe8.json` | Structural optimization summaries for 8 designs and the per-design report of the printed blade | nobody | **KEEP as a record — ADDITION (the ADR is silent).** It needs the same heading as the campaign data: loads came from the untrusted simulation; design 00's own report says `converged: false`, `screen_passed: false`, tip deflection 9.8 mm [ran] |
| `v2_w1/print_mass_calibration.json` | Mass-model fit to 23 sliced blades (slicer filament weight, not scale weight) | `rerank_v1_effort.py` [R]; cited by the staying phase log | **KEEP as a record — ADDITION.** It is the evidence behind the mass kernel being extracted |
| `v2_w1/v1_inertial_effort.csv`, `v1_inertial_effort_summary.json` | V1 designs ranked by `j_fan` per push-only work at ±40°, 2 Hz | cited by the staying phase log `v2_w1_inertial_effort.md` | **KEEP with a "not wind data" heading — ADDITION.** The mass and inertia columns stand; the `j_fan_per_push_work` column is not a wind-per-effort ranking under the current direction. There is no README in `data/v2_w1/` to carry the heading |

**Edits `campaign_trapezoid/README.md` needs beyond the ADR's two** [read]:

- It names `fanopt.bo.blade_codec.decode` and `fanopt.cfd.blade_verify.load_campaign_rows`; both are
  removed. Say "at tag `v1-final`". Without the codec the 33 numbers in `vector` cannot be turned into a
  shape.
- It points at `docs/V2_plan.md` §1 gap 4, which is archived under decision 13.
- It calls the files "the V2 training data".
- It describes `mass_kg` as "solid blade at the searched thickness"; decision 12 says it is the solid
  12-blade assembly.
- Add the run settings from B.1.

**Left on disk after the move, ignored and untracked:** `data/spike_0_6c/sub_1.FAIL`,
`data/spike_0_6c/measured.template.csv`, and the empty `data/spike_0_6d/meshes/`. `git mv` will not take
them. Local `data/` is 734 MB in 34 folders, all ignored except the 19 files above.

---

## E. Repository root and plumbing

### E.1 `pyproject.toml` [read; importers checked by AST]

| Item | Now | After the retirement |
|---|---|---|
| `description` | "…designed by Bayesian optimization over 3D CFD plus per-blade topology optimization" | Describes V1. Reword to the current direction |
| `[project.urls]` | `"Plan (R11)" = "docs/plan_R11.md"` | A relative path to a document being archived. Remove |
| `dependencies` | numpy, scipy, matplotlib, pyyaml, jinja2, jsonschema, tqdm | Kept modules, kept scripts and kept tests import only numpy and scipy from this list. `matplotlib` (two removed scripts), `pyyaml` (`bo/architecture.py`, audit test), `jinja2` (`cfd/configs.py`), `tqdm` (three removed modules) lose their last importer; `jsonschema` has none today |
| extra `bo` | torch, botorch, gpytorch, numpyro | `bo/backbone.py` stays and imports the first three, so they stay. `numpyro` is referenced only by a `skipif` in `test_backbone.py:170`; removing it would turn that test into a new skip, so it stays until the backbone fix decides whether `fit_saas_gp` survives |
| extra `cfd` | vtk, meshio | Neither is imported anywhere in `src/`. `gmsh` is imported by the kept `cfd/airfoil_mesh.py` and `cfd/mesh.py` and is in no extra. Replace both with `gmsh` |
| extra `topopt` | scikit-fem, with a comment about FEniCSx and `environment.yml` | Keep scikit-fem (`topopt/fea.py`); the comment is wrong |
| extra `stl` | scikit-image, manifold3d | Keep; the comments name `print_blade.py`, which becomes `voxel_mesh.py` |
| pytest markers | `slow`, `cfd`, `topopt`, `audit` | `cfd`, `topopt` and `audit` are used by no test today [ran grep]. `slow` is used by three tests in `test_blade_cad.py`, all on the removed `blade_cad`. All four can go; leaving them is harmless |
| coverage, ruff, black, mypy | paths `src`, `tests`, `scripts` | Still right |
| `version`, classifier | `1.0.0`, "4 - Beta" | Operator's call; after the retirement the package cannot build a blade |

The installed package metadata is stale (`src/fanopt.egg-info/PKG-INFO` says version `0.1.0a0`, "(R11
plan)") [ran]. Re-run `pip install -e .` after editing.

### E.2 `environment.yml` — not accurate

It is not what runs here (system Python with pip; `conda` is not installed [vetting]) and not what CI runs
(pip with `constraints-ci.txt`). It lists `fenics-dolfinx`, `mpi4py`, `petsc4py`, `vtk`, `meshio`
(imported nowhere in `src/`), `jupyterlab` and `ipykernel` (no notebooks remain), and omits `scikit-image`,
`manifold3d` and `numpyro`. **Recommend deleting it** and changing the root `README.md` quick start to the
CI install line. This is an addition to the ADR.

### E.3 `constraints-ci.txt`

Pins that no longer constrain anything once the install line changes: the CadQuery stack (`cadquery`,
`cadquery-ocp`, `casadi`, `ezdxf`, `multimethod`, `nlopt`, `path`, `trimesh`) and `Jinja2`, `jsonschema`,
`matplotlib`, `meshio`, `PyYAML`, `tqdm`, `vtk`. A pin for a package that is not installed is ignored, so
removing them is tidiness, not a fix. `jax`, `jaxlib` and `numpyro` stay with the `bo` extra.

### E.4 `.pre-commit-config.yaml`

Nothing in it refers to anything being removed. No edit needed. (`types-PyYAML` in the mypy hook becomes
unused.)

### E.5 `.gitignore`

| Entry | After the retirement |
|---|---|
| The `!data/spike_0_*/…` block (seven lines and its comment) | Dead once the two spike folders move to `docs/archive/v1_data/` |
| The `data/phase3_sweep/` block | Dead if `correlation.json` moves (D) |
| `configs/fusion/params.json` | Dead once `configs/fusion/` is deleted |
| `!data/.gitkeep` | No such file exists |
| Eleven `.claude/…` lines followed by `.claude/` | The last line makes the others redundant [vetting] |
| `scratchpad_p5/` | Dead once the empty directory is removed |
| `.ipynb_checkpoints/`, `notebooks/.ipynb_checkpoints/` | Second is dead with no `notebooks/`; first is harmless |
| SU2 output names, `print_ready/`, the rest | Keep |

`git status --short` shows no untracked file that is not ignored. Two ignored things have no copy outside
this machine and are worth the operator's decision:

- `data/stage2_probe/flat_coarse/` — the mesh, history and log that the solver spike and Finding 1 of the
  review rest on (G).
- `print_ready/` — 3.7 GB, the only copy of the printed fans' source files and of the inputs
  `build_print_blades.py` needs at `v1-final`.

### E.6 `.github/workflows/tests.yml`

- Install line: `-e ".[bo,cfd,topopt,stl,dev]" cadquery gmsh trimesh`. After the retirement no kept
  module, kept script or kept test imports `cadquery` or `trimesh` [ran AST]. Drop both; `gmsh` moves into
  the `cfd` extra (E.1).
- `torch==2.7.1` from the CPU index: **still needed**, because `bo/backbone.py` stays.
- System libraries step ("for CadQuery and Gmsh"): Gmsh's wheel still needs OpenGL and X libraries, so the
  step stays; which of the eight packages are only for CadQuery was not checked here (it can only be
  checked by running the workflow on Linux).
- The test-change report, `fetch-depth: 0`, the pip-freeze record and `pytest -q` are unaffected.
  `-n auto` in `addopts` needs `pytest-xdist`, which is in the `dev` extra.
- A 30-minute limit is generous for 500–600 tests; no change needed.

### E.7 Untracked top-level directories and files on disk [ran `du`, `ls`]

| Path | Size | What it is |
|---|---|---|
| `print_ready/` | 3.7 GB, 109 entries | Print files (STL, 3MF, sliced projects), dated builds from 2026-08-07 to 2026-12-18, previews and check images. Subfolders: `mass_calibration/` 1.3 GB, `rebuild/` 431 MB, `drive_recovery/` 71 MB, `archive/` 69 MB, `detent_review/` 26 MB, `coupons/` 368 kB (made by the print-coupon spike today), `previews/`, `boss_review/`. Ignored. Untouched by the ADR |
| `scratchpad_p5/` | 0 B | Empty directory. Ignored. Can be removed by hand |
| `src/fanopt.egg-info/` | small | Stale editable-install metadata |
| `.coverage`, `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `.DS_Store` | small | Tool output, ignored |
| `docs/history/report-final.md.pre-cleanup.bak` | 436 kB | Ignored by `*.bak`; will sit beside the folder decision 13 moves and will not move with it |

### E.8 Root `README.md`

- Lines 12-19 present the V1 pipeline in the present tense.
- Line 26 names `scripts/build_print_blades.py`.
- Line 49 gives the conda quick start.
- Line 54 links to `notebooks/README.md`.
- Line 40 links to `docs/V2_plan.md` (archived at step 4 of the ADR's order).

---

## F. `tests/` support files — 11 files, all `.py`

There are no fixture data files, no `.json`/`.csv`/`.su2` under `tests/` [ran `git ls-files`].

| File | Content | Needed by the 15 kept and 9 split files? | Verdict |
|---|---|---|---|
| `tests/__init__.py` | empty package marker | yes | KEEP |
| `tests/conftest.py` | docstring only ("Phase 0 stub"), no fixture | not functionally | KEEP; the docstring is stale |
| `tests/test_audit/__init__.py` | package marker | no | GOES with the audit gate (decision 10) — AGREES |
| `tests/test_bo/__init__.py` | package marker | yes (`test_backbone`, four split files) | KEEP |
| `tests/test_cfd/__init__.py` | package marker | yes | KEEP |
| `tests/test_geometry/__init__.py` | package marker | yes | KEEP |
| `tests/test_physical/__init__.py` | package marker | yes (`test_fab_noise`, `test_print_effort`) | KEEP |
| `tests/test_topopt/__init__.py` | package marker | yes | KEEP |
| `tests/test_utils/__init__.py` | package marker | yes (`test_ledger`) | KEEP |
| `tests/test_scripts/__init__.py` | package marker | yes while any script test stays | KEEP |
| `tests/test_scripts/conftest.py` | puts `scripts/` on `sys.path` | only by `test_gen_benchmark_meshes.py` and `test_run_spike_0_5.py`. The two `make_*` tests insert the path themselves (`test_make_bambu_template.py:16`, `test_make_print_plate.py:14`) | KEEP; if section A is followed it is used by nothing, and its docstring names `spike_0_2_analyze` |

None of the 24 kept or split test files reads a file under `data/`, `configs/`, `docs/` or `notebooks/`
[ran regex over their sources].

---

## G. `spikes/` — 8 tracked files

| Check | Result |
|---|---|
| Does anything import `fanopt` or from `scripts/`? | **No** [ran grep]. The only Python file, `2026-12-print-coupons/c1_tpu_lip/make_c1.py`, imports `sys`, `pathlib` and `cadquery` |
| `spikes/README.md` | States the rules only. Relies on nothing being removed |
| `2026-12-evening-facts/README.md` | Points at `docs/research/architecture_review_2026-12-18/README.md` and `docs/phase_logs/v2_w0_ground_truth.md`, both staying. No script or module is named |
| `2026-12-print-coupons/README.md` | Points at the review and at `print_ready/coupons/`. Relies on nothing being removed. It does need `cadquery` installed locally, which stops being a CI dependency (E.6); spikes are not run in CI |
| `2026-12-solver-go-no-go/README.md` | **One dependency on something outside git.** Its mesh is `data/stage2_probe/flat_coarse/blade.su2` (4.5 MB, ignored). The README says `runs/` holds a copy; there is no `runs/` directory on disk today [ran `ls`], so the ignored file under `data/` is the only copy. ADR-0013 does not delete it (it is untracked), but after the retirement the mesh cannot be regenerated from `main`: that needs the V1 blade geometry at `v1-final` |
| `2026-12-solver-go-no-go/cases/*.cfg` | Two static config files. Their header comments name the renderer `src/fanopt/cfd/configs.py` and `data/spike_0_6c`; these are provenance comments, not dependencies. Add "at tag `v1-final`" if they are to stay accurate |

---

## 1. Additions and disagreements with ADR-0013

**Disagreements**

| # | ADR-0013 says | This sweep finds | Reason |
|---|---|---|---|
| D1 | Keep `scripts/run_spike_0_5.py` | Delete it and `tests/test_scripts/test_run_spike_0_5.py` | It imports four names that decision 4 removes from `fab_noise.py`; it requires a `j_fan_proxy` column and a V1 gate; its test asserts a path to an archived plan, so keeping it correct breaks decision 7 |
| D2 | Keep `scripts/gen_benchmark_meshes.py`, with its test changed to stop writing into `data/` | Delete it and `tests/test_scripts/test_gen_benchmark_meshes.py` | Nothing on `main` consumes its meshes once the templates go; it duplicates the kept, verified `cfd/airfoil_mesh.py`; the required test change contradicts decision 7; its defaults point into folders decision 11 moves |
| D3 | Decision 7: "No surviving test is edited beyond import paths", and decision 8: the mesh script's "test stops writing into `data/`" | The two statements cannot both hold | Resolved by D2 |

If D1 and D2 are accepted, `scripts/` holds two files and `tests/test_scripts/` two test files; the counts
in decisions 7 and 8 and in the lists file change (scripts kept 2, removed 43; script tests kept 2).

**Additions (things the ADR does not name)**

| # | Item | Action | Reason |
|---|---|---|---|
| A1 | `notebooks/README.md` | Delete with the notebooks | The ADR counts 22 notebooks; this is the 23rd file, and it carries the token instructions |
| A2 | `configs/architecture_enumeration.yaml` | Delete | Its only reader, `bo/architecture.py`, is removed |
| A3 | `configs/fusion/` (4 tracked files) | Delete | Readers `run_spike_0_1.py` and `fan_addin.py` are removed; pre-trapezoid parameters; a hard-coded home path |
| A4 | `data/phase3_sweep/correlation.json` | Move to `docs/archive/v1_data/` | A withdrawn pass record of the same kind as the two spike folders |
| A5 | `data/stage4_to/`, `data/v2_w1/` | State in the ADR that they stay as records, and head them "not wind data" | The ADR names only `data/campaign_trapezoid/`; the staying phase log `v2_w1_inertial_effort.md` cites `data/v2_w1/` |
| A6 | `data/campaign_trapezoid/README.md` | Four more corrections than the ADR lists (section D) | It names two removed functions and an archived plan |
| A7 | `environment.yml` | Delete, and change the README quick start | It describes an environment nobody uses and packages nothing imports |
| A8 | `pyproject.toml`, `constraints-ci.txt`, `.gitignore`, `tests.yml`, root `README.md` | Edit as in list 2 | The ADR's decision 17 covers `CLAUDE.md` only |
| A9 | `docs/print_guide.md` §1 and §7, `docs/phase_logs/v2_w1_inertial_effort.md` | Add "run at tag `v1-final`" beside each removed script | Both stay in place and give commands that will not exist on `main` |
| A10 | Removal must be by name | — | Eight removed scripts import nothing from `fanopt` and would pass an import check |

**Agreements checked:** the other 41 scripts, all 22 notebooks, all six SU2 templates, both spike data
folders, `make_bambu_template.py` (with the guard) and `make_print_plate.py`.

## 2. Exact root and plumbing edits when the retirement is carried out

`pyproject.toml`

1. `description`: replace the V1 sentence.
2. Delete the `[project.urls]` table (or point it at `docs/roadmap.md` once that exists).
3. `dependencies`: remove `matplotlib`, `pyyaml`, `jinja2`, `jsonschema`, `tqdm`; keep `numpy`, `scipy`.
4. `[project.optional-dependencies].cfd`: replace `vtk`, `meshio` with `gmsh>=4.12`.
5. `topopt`: delete the FEniCSx comment line.
6. `stl`: change the two comments from `print_blade.py` to `voxel_mesh.py`.
7. `bo`: leave as is, `numpyro` included, until the backbone fix.
8. `markers`: remove `cfd`, `topopt`, `audit` (and `slow` once the `test_blade_cad.py` split confirms its
   three `slow` tests go).

`.github/workflows/tests.yml`

9. Install line: `python -m pip install -c constraints-ci.txt -e ".[bo,cfd,topopt,stl,dev]"` (drop
   `cadquery gmsh trimesh`).
10. Rename the step "System libraries for CadQuery and Gmsh" to "System libraries for Gmsh"; trim the
    package list only after a green run shows which are unused.

`constraints-ci.txt`

11. Remove `cadquery`, `cadquery-ocp`, `casadi`, `ezdxf`, `multimethod`, `nlopt`, `path`, `trimesh`,
    `Jinja2`, `jsonschema`, `matplotlib`, `meshio`, `PyYAML`, `tqdm`, `vtk`.

`.gitignore`

12. Remove the `data/spike_0_*` block (comment plus seven lines).
13. Remove the `data/phase3_sweep/` block (comment plus three lines), if A4 is accepted.
14. Remove `!data/.gitkeep`, `configs/fusion/params.json` and its comment, `notebooks/.ipynb_checkpoints/`,
    `scratchpad_p5/`.
15. Collapse the eleven `.claude/…` lines to the single `.claude/` line; keep `logs/gate-log.jsonl`.
16. Reword the comment above `!data/campaign_trapezoid/` ("the V2 training/validation data").

`environment.yml`

17. Delete (A7).

Root `README.md`

18. Quick start: replace the conda lines with the pip line from edit 9.
19. Line 26: `scripts/build_print_blades.py` → "at tag `v1-final`".
20. Line 54: remove the `notebooks/` sentence.
21. "Pipeline" section: past tense, or move under a "What V1 built" heading.

Other

22. `scripts/make_bambu_template.py`: overwrite guard with a test; docstring.
23. `tests/conftest.py`, `tests/test_scripts/conftest.py`: stale docstrings (optional).
24. `pip install -e .` again so the installed metadata matches.
25. By hand, because git will not do it: remove the ignored leftovers `configs/fusion/params.json`,
    `configs/fusion/.vscode/`, `data/spike_0_6c/sub_1.FAIL`, `data/spike_0_6c/measured.template.csv`,
    `data/spike_0_6d/meshes/`, `scratchpad_p5/`, `notebooks/.ipynb_checkpoints/` if present, and every
    `__pycache__` under deleted folders.

`.pre-commit-config.yaml`: no edit.

## 3. To salvage before deletion

1. **Campaign, fine re-run and structural run settings** from `colab_stage3_campaign` cell 5,
   `colab_stage3c_verify` cell 8, `colab_stage2_probe` cell 7 and `colab_stage4_blade_to` cell 6, into
   `data/campaign_trapezoid/README.md` (values in B.1).
2. **The Drive folder names** that hold the untracked V1 raw data, into the same README or
   `docs/archive/README.md`.
3. **Not a deletion, but at risk from the same clean-up:** copy or back up
   `data/stage2_probe/flat_coarse/` (mesh 4.5 MB, `history.csv`, `verify.cfg`, `verify.cfg.log`) before
   anyone tidies local `data/`. It is the solver spike's only mesh and the evidence for Finding 1, and it
   is in no commit. The pre-commit limit on added files is 2 MB, so tracking the mesh needs a decision.
4. **Back up `print_ready/drive_recovery/` and `print_ready/rebuild/H2C_*_template.3mf`.** They are the
   inputs for rebuilding any V1 or V1.1 print file at `v1-final` and are in no commit.
5. **Optional:** cells 0, 1 and 4 of `learn_self_intersection` as a short concept note.

Nothing needs salvaging from `scripts/` or `configs/`: all of it is identical at `v1-final`, and the tag is
on the remote.

## 4. Secrets and credential references (locations only)

No literal token, key or password was found in any notebook source or stored output, in `scripts/`,
`configs/`, tracked `data/`, or the root plumbing files.

| Location | What is there |
|---|---|
| `notebooks/colab_spike_0_6c.ipynb` cell 22 (code) | Reads the Colab secret named `GITHUB_PAT`; builds a push URL containing it; passes it to a `!git push` shell line, so it can appear in cell output; pushes to `main` |
| `notebooks/colab_spike_0_6c.ipynb` cell 21 (markdown) | Instructions to create that secret with `repo` scope |
| `notebooks/colab_spike_0_6c.ipynb` cell 2 (code) | GitHub user name and a personal e-mail address as literals |
| `notebooks/colab_spike_0_6d.ipynb` cell 22 (code) | Reads `GITHUB_PAT`; builds a push URL containing it; pushes to `main` |
| `notebooks/colab_spike_0_6d.ipynb` cell 21 (markdown) | Instructions to store that secret |
| `notebooks/colab_spike_0_6d.ipynb` cell 2 (code) | GitHub user name and a personal e-mail address as literals |
| `notebooks/README.md` lines 82-83 | Instructions to add a GitHub token as the Colab secret `GITHUB_PAT` |
| 15 notebooks (the 13 marked "Drive mount" in section B and the two spike notebooks) | `drive.mount(...)`, interactive Google sign-in; no stored credential. The vetting report says 17; a search for `.mount(` finds 15 [ran] |
| `notebooks/colab_phase3_correlation.ipynb` cells 2 and 4, stored output | A home-directory path and a local SU2 path (not credentials) |

Deleting the notebooks removes these from `main` but not from history or from `v1-final`. The token itself
was never committed; the ADR's advice that the operator revoke it stands, since the push URL may have been
echoed in a Colab session.
