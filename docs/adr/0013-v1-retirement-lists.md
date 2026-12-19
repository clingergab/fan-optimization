# ADR-0013 — file lists

**This file is the execution record of ADR-0013. It is not part of the frozen decision** (`CLAUDE.md`
§7.2, companion files): it states what was done, and it is corrected when it is found to be wrong. Where
the outcome differs from the ADR's frozen text, see also
[`../research/adr_0013_execution_2026-12-18/README.md`](../research/adr_0013_execution_2026-12-18/README.md).
Counts corrected on 2026-12-19 against the tree (measured: 315 tests collected, 21 test files).

Lists for `docs/adr/0013-v1-retirement.md`, regenerated after the removal (step 2) so that they state
what was done. Where an earlier version of this file differed from the ADR text, the ADR text was
followed; the differences are in the last section. Test counts are collected tests
(`pytest --collect-only -q`).

Everything listed as removed is unchanged at tag `v1-final`.

## Modules on `main` after the removal (19)

### Kept, verified — may be built on as they are (5)

- `src/fanopt/cfd/airfoil_mesh.py`
- `src/fanopt/cfd/airfoil_shapes.py`
- `src/fanopt/topopt/material.py`
- `src/fanopt/topopt/plate_bending.py`
- `src/fanopt/geometry/thickness_squeeze.py`

### Kept frozen — correct but V1-bound; nothing new is built on them until the change in decision 3 (5)

- `src/fanopt/topopt/fea.py`
- `src/fanopt/topopt/simp.py`
- `src/fanopt/geometry/bambu_3mf.py` (overwrite guard added in this step)
- `src/fanopt/geometry/print_plate.py`
- `src/fanopt/cfd/mesh.py`

### Kept with a named fix still to land, one change each (decision 4) (6)

- `src/fanopt/bo/backbone.py`
- `src/fanopt/cfd/correlation.py`
- `src/fanopt/topopt/design_domain.py`
- `src/fanopt/geometry/to_stl.py`
- `src/fanopt/utils/ledger.py`
- `src/fanopt/physical/fab_noise.py`

### Extracted into (step 1, commit 8158e1a) (3)

| New module | From (removed in step 2) |
|---|---|
| `src/fanopt/physical/mass_properties.py` | `src/fanopt/physical/print_effort.py` |
| `src/fanopt/geometry/voxel_mesh.py` | `src/fanopt/geometry/print_blade.py` |
| `src/fanopt/bo/selection.py` | `src/fanopt/bo/results.py`, `src/fanopt/bo/redo_validation.py` |

The seven package files (`src/fanopt/__init__.py` and one `__init__.py` in each of `bo`, `cfd`, `geometry`,
`physical`, `topopt`, `utils`) are unchanged: every package still holds a module, and none of them
imported or re-exported a removed name.

## Modules removed (78)

### The four extraction sources (decision 5)

- `src/fanopt/physical/print_effort.py`
- `src/fanopt/geometry/print_blade.py`
- `src/fanopt/bo/results.py`
- `src/fanopt/bo/redo_validation.py`

### Removed under decision 6 (74)

- `src/fanopt/bo/architecture.py`
- `src/fanopt/bo/architecture_bandit.py`
- `src/fanopt/bo/blade_campaign.py`
- `src/fanopt/bo/blade_codec.py`
- `src/fanopt/bo/blade_objective_3d.py`
- `src/fanopt/bo/blade_results.py`
- `src/fanopt/bo/campaign_analysis.py`
- `src/fanopt/bo/cfd_objective.py`
- `src/fanopt/bo/codec.py`
- `src/fanopt/bo/distributed_campaign.py`
- `src/fanopt/bo/inertia.py`
- `src/fanopt/bo/multi_fidelity.py`
- `src/fanopt/bo/objective.py`
- `src/fanopt/bo/orchestration.py`
- `src/fanopt/bo/pareto.py`
- `src/fanopt/bo/saasbo.py`
- `src/fanopt/bo/spike_0_7b.py`
- `src/fanopt/bo/spike_0_7c.py`
- `src/fanopt/bo/structural.py`
- `src/fanopt/bo/turbo.py`
- `src/fanopt/cfd/blade_aero_3d.py`
- `src/fanopt/cfd/blade_verify.py`
- `src/fanopt/cfd/config_hash.py`
- `src/fanopt/cfd/configs.py`
- `src/fanopt/cfd/j_fan.py`
- `src/fanopt/cfd/mesh_2d_slice.py`
- `src/fanopt/cfd/naca_benchmark.py`
- `src/fanopt/cfd/panel_slice.py`
- `src/fanopt/cfd/parsers.py`
- `src/fanopt/cfd/phase3.py`
- `src/fanopt/cfd/phase5.py`
- `src/fanopt/cfd/runner.py`
- `src/fanopt/cfd/spike_0_6c.py`
- `src/fanopt/cfd/spike_0_6d.py`
- `src/fanopt/geometry/assembly_cad.py`
- `src/fanopt/geometry/blade.py`
- `src/fanopt/geometry/blade_cad.py`
- `src/fanopt/geometry/blade_detent.py`
- `src/fanopt/geometry/blade_tail.py`
- `src/fanopt/geometry/blade_viz.py`
- `src/fanopt/geometry/envelope.py`
- `src/fanopt/geometry/envelope_cad.py`
- `src/fanopt/geometry/fan_assembly.py`
- `src/fanopt/geometry/fan_pose.py`
- `src/fanopt/geometry/fan_seal.py`
- `src/fanopt/geometry/fields.py`
- `src/fanopt/geometry/fields_cad.py`
- `src/fanopt/geometry/generator.py`
- `src/fanopt/geometry/generator_cad.py`
- `src/fanopt/geometry/manufacturability.py`
- `src/fanopt/geometry/manufacturability_cad.py`
- `src/fanopt/geometry/meridian_flatten.py`
- `src/fanopt/geometry/primitives.py`
- `src/fanopt/geometry/primitives_cad.py`
- `src/fanopt/geometry/rib_detent.py`
- `src/fanopt/geometry/schema.py`
- `src/fanopt/geometry/spike_0_7a.py`
- `src/fanopt/physical/acoustic.py`
- `src/fanopt/physical/anemometer.py`
- `src/fanopt/physical/calibration.py`
- `src/fanopt/physical/click_rig.py`
- `src/fanopt/physical/imu.py`
- `src/fanopt/physical/inertia.py`
- `src/fanopt/topopt/blade_fea_mesh.py`
- `src/fanopt/topopt/blade_topopt.py`
- `src/fanopt/topopt/loadcases.py`
- `src/fanopt/topopt/loads.py`
- `src/fanopt/topopt/pressure_map.py`
- `src/fanopt/topopt/solver.py`
- `src/fanopt/utils/colab.py`
- `src/fanopt/utils/compute_probe.py`
- `src/fanopt/utils/drive_io.py`
- `src/fanopt/utils/logging.py`
- `src/fanopt/utils/slicing.py`

## Scripts

### Kept (2)

- `scripts/make_bambu_template.py` (overwrite guard added in this step)
- `scripts/make_print_plate.py`

### Removed by name (43)

- `scripts/analyze_phase4.py`
- `scripts/build_print_blades.py`
- `scripts/calibrate_print_mass.py`
- `scripts/diagnose_su2_pitching_regime.py`
- `scripts/fan_addin.py`
- `scripts/gen_benchmark_meshes.py`
- `scripts/launch_phase4.py`
- `scripts/parse_su2_history_to_cycles.py`
- `scripts/print_strategy.py`
- `scripts/recommend_designs.py`
- `scripts/rerank_v1_effort.py`
- `scripts/rescreen_blade_to.py`
- `scripts/run_blade_campaign_distributed.py`
- `scripts/run_naca_benchmark.py`
- `scripts/run_phase1_smoketest.py`
- `scripts/run_phase2_blade_to.py`
- `scripts/run_phase2a_baseline_cfd.py`
- `scripts/run_phase3_correlation.py`
- `scripts/run_phase4_bo.py`
- `scripts/run_phase5_verify.py`
- `scripts/run_phase5_verify_blade.py`
- `scripts/run_phase6_physical.py`
- `scripts/run_spike_0_1.py`
- `scripts/run_spike_0_3_baseline.py`
- `scripts/run_spike_0_4.py`
- `scripts/run_spike_0_5.py`
- `scripts/run_spike_0_6.py`
- `scripts/run_spike_0_6a.py`
- `scripts/run_spike_0_6b.py`
- `scripts/run_spike_0_6c.py`
- `scripts/run_spike_0_6c_1.py`
- `scripts/run_spike_0_6d.py`
- `scripts/run_spike_0_6d_1.py`
- `scripts/run_spike_0_6d_2.py`
- `scripts/run_spike_0_6d_3.py`
- `scripts/run_spike_0_7.py`
- `scripts/run_spike_0_7a.py`
- `scripts/run_spike_0_7b.py`
- `scripts/run_spike_0_7c.py`
- `scripts/run_spike_0_7c_seed.py`
- `scripts/run_spike_0_7c_smoke.py`
- `scripts/smoke_test.py`
- `scripts/spike_0_2_analyze.py`

## Notebooks removed (22, and the folder's README)

- `notebooks/README.md`
- `notebooks/aero_objective_walkthrough.ipynb`
- `notebooks/colab_fan_review.ipynb`
- `notebooks/colab_naca_benchmark.ipynb`
- `notebooks/colab_phase2a_baseline_cfd.ipynb`
- `notebooks/colab_phase3_correlation.ipynb`
- `notebooks/colab_phase4_aero_campaign.ipynb`
- `notebooks/colab_phase4_runner.ipynb`
- `notebooks/colab_phase5_bakeoff.ipynb`
- `notebooks/colab_phase5_verify.ipynb`
- `notebooks/colab_spike_0_6c.ipynb`
- `notebooks/colab_spike_0_6d.ipynb`
- `notebooks/colab_stage2_probe.ipynb`
- `notebooks/colab_stage3_campaign.ipynb`
- `notebooks/colab_stage3c_verify.ipynb`
- `notebooks/colab_stage4_blade_to.ipynb`
- `notebooks/colab_stage4_rescreen.ipynb`
- `notebooks/geometry_inspection.ipynb`
- `notebooks/learn_self_intersection.ipynb`
- `notebooks/pareto_analysis.ipynb`
- `notebooks/physical_results.ipynb`
- `notebooks/render_failed_blades.ipynb`
- `notebooks/render_top_blades.ipynb`

## Config and environment files removed (12)

- `configs/architecture_enumeration.yaml`
- `configs/fusion/README.md`
- `configs/fusion/fan_script.manifest`
- `configs/fusion/fan_script.py`
- `configs/fusion/params.example.json`
- `configs/su2/fan3d_steady.cfg.j2`
- `configs/su2/fan3d_unsteady.cfg.j2`
- `configs/su2/oscillating_airfoil_benchmark.cfg.j2`
- `configs/su2/slice_steady.cfg.j2`
- `configs/su2/slice_unsteady.cfg.j2`
- `configs/su2/thin_plate_2d_pitching.cfg.j2`
- `environment.yml`

## Tests

| | Files | Tests |
|---|---|---|
| Collected before the removal | 137 | 2,064 |
| Removed with their modules | 69 | 1,170 |
| Removed: the eight files the earlier lists called "split" | 8 | 236 |
| Removed with their scripts | 37 | 337 |
| Deleted from the one split file | — | 5 |
| **Collected after the removal** | **23** | **316** |
| Added with the overwrite guards | — | 3 |
| Moved to `docs/archive/audit_gate/test_audit/` with the audit gate (decision 10) | 2 | 4 |
| **Collected at the end of step 2** | **21** | **315** |

2,064 − 1,170 − 236 − 337 − 5 = 316; + 3 = 319; − 4 = 315. Files: 137 − 69 − 8 − 37 = 23; − 2 = 21.
Measured on 2026-12-19: `pytest --collect-only -q` reports 315 tests, and `tests/` holds 21 test files
(29 tracked `.py` files counting the package `__init__.py` files and the two `conftest.py`).

### Kept, existing tests unchanged (18 files, 267 tests)

The 15 files of decision 7 (237 tests), less `test_bambu_3mf.py` (listed below), plus the three files
added by the extraction and one kept script test.

- `tests/test_cfd/test_airfoil_mesh.py` (7)
- `tests/test_cfd/test_airfoil_shapes.py` (15)
- `tests/test_cfd/test_correlation.py` (16)
- `tests/test_cfd/test_mesh.py` (6)
- `tests/test_geometry/test_print_plate.py` (15)
- `tests/test_geometry/test_thickness_squeeze.py` (20)
- `tests/test_geometry/test_to_stl.py` (10)
- `tests/test_physical/test_fab_noise.py` (18)
- `tests/test_topopt/test_design_domain.py` (15)
- `tests/test_topopt/test_fea.py` (12)
- `tests/test_topopt/test_material.py` (20)
- `tests/test_topopt/test_plate_bending.py` (10)
- `tests/test_topopt/test_simp.py` (19)
- `tests/test_utils/test_ledger.py` (29)
- `tests/test_scripts/test_make_print_plate.py` (2)
- `tests/test_bo/test_selection.py` (11)
- `tests/test_geometry/test_voxel_mesh.py` (26)
- `tests/test_physical/test_mass_properties.py` (16)

### Kept, existing tests unchanged, tests added (2 files)

| File | Before | After | Added |
|---|---|---|---|
| `tests/test_geometry/test_bambu_3mf.py` | 25 | 27 | `test_write_bambu_project_refuses_to_overwrite`, `test_with_project_settings_refuses_to_overwrite` |
| `tests/test_scripts/test_make_bambu_template.py` | 8 | 9 | `test_refuses_to_overwrite_an_existing_template` |

### Split (1 file)

`tests/test_bo/test_backbone.py`: 17 → 12 tests. Lines were deleted; no surviving line was changed.

**Kept (12):** `test_to_maximization_flips_minimize_objectives`, `test_to_maximization_rejects_wrong_width`,
`test_normalize_objectives_centers_and_scales`, `test_normalize_handles_zero_variance_column`,
`test_sanitize_replaces_non_finite_with_penalty`, `test_sanitize_is_noop_when_all_finite`,
`test_pareto_mask_picks_non_dominated`, `test_hypervolume_positive_and_monotone`,
`test_hypervolume_empty_is_zero`, `test_tr_grows_on_success_streak`, `test_tr_shrinks_on_failure_streak`,
`test_tr_sets_restart_when_too_small`.

**Lost (5) — tests of the kept `bo/backbone.py` that take their inputs from the removed `bo/codec.py`
(`N_DIMS`, `bounds`) and were deleted, not rewritten:**

| Test | What it checked |
|---|---|
| `test_normalize_enables_extreme_magnitude_proposal` | a proposal is finite when one objective is of order 1e12 |
| `test_reference_point_is_dominated_by_all` | `infer_reference_point` lies below every observation |
| `test_fit_gp_and_propose_full_domain` | `fit_gp` and `propose_candidates` return in-bounds, finite candidates |
| `test_fit_saas_gp_fallback_smoke` | `fit_saas_gp` fits and predicts (this was the only reference to `numpyro`) |
| `test_propose_inside_trust_region` | a candidate lies inside the trust region around the incumbent |

Deleted with them: the helper `_synthetic` and the imports of `fanopt.bo.codec` and `torch`, which only
those tests used. **Consequence:** `fit_gp`, `fit_saas_gp`, `propose_candidates` and `infer_reference_point`
have no test on `main`, and line coverage of `bo/backbone.py` is 70 %. The backbone fix (decision 4)
restores tests for whatever it keeps.

### Removed: the eight files the earlier lists called "split" (236 tests)

None of them holds a test that can stay.

**Old hosts of tests carried over in step 1.** The carried tests live on, unchanged, in the new file;
the rest go with the removed module.

| File | Tests | Carried in step 1 (same name in) | Not carried, removed here |
|---|---|---|---|
| `tests/test_bo/test_redo_validation.py` | 9 | 4 (`test_selection.py`) | 5, all of `headroom`, which was not extracted |
| `tests/test_bo/test_results.py` | 15 | 2 (`test_selection.py`) | 13: nine of `load_campaign`, `pareto_designs`, `analyze` and `recommend`, not extracted; and four of the extracted `select_diverse` — `test_select_diverse_spreads`, `test_select_diverse_returns_all_when_few`, `test_select_diverse_empty`, `test_select_diverse_accepts_custom_span_bounds` — **lost: need `bo/codec.py` and `geometry/envelope.py`** (three build their inputs with the V1 codec; `test_select_diverse_empty` relies on the default span, which came from that codec and is now a required argument) |
| `tests/test_geometry/test_print_blade.py` | 66 | 21 (`test_voxel_mesh.py`) | 45, of the print features, boss, junction, tail, CAD solids, side walls, edge levelling and `build_print_blade`, none extracted |
| `tests/test_physical/test_print_effort.py` | 25 | 8 (`test_mass_properties.py`) | 17: fourteen of `blade_sheet`, `scaled_to_mean_thickness`, `inertial_work_per_cycle_j`, `design_effort` and the re-ranking, not extracted; and three of the extracted `fit_print_mass_model` — `test_fit_recovers_a_known_model`, `test_fit_needs_three_blades`, `test_fit_needs_one_mass_per_blade` — **lost: need `blade_sheet` in `physical/print_effort.py` and `bo/blade_codec.py`** |

The seven lost tests of extracted functions are the gaps the ADR records under decision 5 ("as carried
out"): `select_diverse` kept two tests, and the mass-model fit has none.

**Files that import a kept module only as a helper** (`utils.ledger.design_hash`, or
`geometry.to_stl.carved_blade_mesh`); every test in them is a test of removed code.

| File | Tests | Tests of |
|---|---|---|
| `tests/test_bo/test_blade_results.py` | 15 | `bo/blade_results.py` |
| `tests/test_bo/test_distributed_campaign.py` | 48 | `bo/distributed_campaign.py`, `bo/blade_campaign.py` |
| `tests/test_cfd/test_blade_verify.py` | 16 | `cfd/blade_verify.py` |
| `tests/test_geometry/test_blade_cad.py` | 42 | `geometry/blade_cad.py` (its three `slow` tests were the only users of that marker) |

### Removed with their modules (69 files, 1170 tests)

- `tests/test_bo/test_architecture.py` (9)
- `tests/test_bo/test_blade_campaign.py` (7)
- `tests/test_bo/test_blade_codec.py` (27)
- `tests/test_bo/test_blade_objective_3d.py` (12)
- `tests/test_bo/test_campaign_analysis.py` (17)
- `tests/test_bo/test_cfd_objective.py` (3)
- `tests/test_bo/test_codec.py` (16)
- `tests/test_bo/test_inertia.py` (2)
- `tests/test_bo/test_objective.py` (7)
- `tests/test_bo/test_orchestration.py` (12)
- `tests/test_bo/test_spike_0_7b.py` (21)
- `tests/test_bo/test_spike_0_7c.py` (19)
- `tests/test_bo/test_structural.py` (6)
- `tests/test_cfd/test_blade_aero_3d.py` (4)
- `tests/test_cfd/test_config_hash.py` (7)
- `tests/test_cfd/test_configs.py` (65)
- `tests/test_cfd/test_j_fan.py` (37)
- `tests/test_cfd/test_mesh_2d_slice.py` (15)
- `tests/test_cfd/test_naca_benchmark.py` (16)
- `tests/test_cfd/test_panel_slice.py` (18)
- `tests/test_cfd/test_parsers.py` (20)
- `tests/test_cfd/test_phase3.py` (14)
- `tests/test_cfd/test_phase5.py` (20)
- `tests/test_cfd/test_spike_0_6c.py` (7)
- `tests/test_cfd/test_spike_0_6d.py` (25)
- `tests/test_cfd/test_steady_proxy_sign.py` (3)
- `tests/test_cfd/test_unsteady_freestream_consistency.py` (4)
- `tests/test_geometry/test_assembly_cad.py` (23)
- `tests/test_geometry/test_blade.py` (56)
- `tests/test_geometry/test_blade_detent.py` (21)
- `tests/test_geometry/test_blade_direction_lock.py` (2)
- `tests/test_geometry/test_blade_tail.py` (14)
- `tests/test_geometry/test_blade_viz.py` (4)
- `tests/test_geometry/test_click_feature_preservation.py` (4)
- `tests/test_geometry/test_envelope.py` (23)
- `tests/test_geometry/test_envelope_cad.py` (39)
- `tests/test_geometry/test_fan_assembly.py` (15)
- `tests/test_geometry/test_fan_pose.py` (13)
- `tests/test_geometry/test_fan_seal.py` (10)
- `tests/test_geometry/test_fields.py` (19)
- `tests/test_geometry/test_fields_cad.py` (21)
- `tests/test_geometry/test_generator.py` (22)
- `tests/test_geometry/test_generator_cad.py` (9)
- `tests/test_geometry/test_manufacturability.py` (30)
- `tests/test_geometry/test_manufacturability_cad.py` (19)
- `tests/test_geometry/test_meridian_flatten.py` (9)
- `tests/test_geometry/test_no_rib_pivot_hole.py` (5)
- `tests/test_geometry/test_panel_mask.py` (4)
- `tests/test_geometry/test_primitives.py` (18)
- `tests/test_geometry/test_primitives_cad.py` (16)
- `tests/test_geometry/test_rib_detent.py` (21)
- `tests/test_geometry/test_schema.py` (38)
- `tests/test_geometry/test_spike_0_7a.py` (21)
- `tests/test_geometry/test_thickness_grid_field.py` (20)
- `tests/test_physical/test_acoustic.py` (19)
- `tests/test_physical/test_anemometer.py` (13)
- `tests/test_physical/test_calibration.py` (10)
- `tests/test_physical/test_click_rig.py` (29)
- `tests/test_physical/test_imu_known_waveform.py` (20)
- `tests/test_physical/test_inertia.py` (18)
- `tests/test_topopt/test_blade_fea_mesh.py` (11)
- `tests/test_topopt/test_blade_topopt.py` (47)
- `tests/test_topopt/test_loadcases.py` (12)
- `tests/test_topopt/test_loads.py` (10)
- `tests/test_topopt/test_pressure_map.py` (7)
- `tests/test_topopt/test_solver.py` (8)
- `tests/test_utils/test_compute_probe.py` (16)
- `tests/test_utils/test_drive_io.py` (19)
- `tests/test_utils/test_slicing.py` (22)

### Removed with their scripts (37 files, 337 tests)

- `tests/test_scripts/test_analyze_phase4.py` (3)
- `tests/test_scripts/test_build_print_blades.py` (40)
- `tests/test_scripts/test_calibrate_print_mass.py` (12)
- `tests/test_scripts/test_diagnose_su2_pitching_regime.py` (22)
- `tests/test_scripts/test_fan_addin.py` (4)
- `tests/test_scripts/test_gen_benchmark_meshes.py` (10)
- `tests/test_scripts/test_launch_phase4.py` (14)
- `tests/test_scripts/test_parse_su2_history.py` (29)
- `tests/test_scripts/test_print_strategy.py` (7)
- `tests/test_scripts/test_recommend_designs.py` (5)
- `tests/test_scripts/test_rerank_v1_effort.py` (7)
- `tests/test_scripts/test_rescreen_blade_to.py` (5)
- `tests/test_scripts/test_run_blade_campaign_distributed.py` (6)
- `tests/test_scripts/test_run_naca_benchmark.py` (2)
- `tests/test_scripts/test_run_phase2_blade_to.py` (4)
- `tests/test_scripts/test_run_phase2a_baseline_cfd.py` (6)
- `tests/test_scripts/test_run_phase3_correlation.py` (4)
- `tests/test_scripts/test_run_phase4_bo.py` (4)
- `tests/test_scripts/test_run_phase5_verify.py` (3)
- `tests/test_scripts/test_run_phase5_verify_blade.py` (10)
- `tests/test_scripts/test_run_phase6_physical.py` (3)
- `tests/test_scripts/test_run_spike_0_3_baseline.py` (13)
- `tests/test_scripts/test_run_spike_0_4.py` (17)
- `tests/test_scripts/test_run_spike_0_5.py` (10)
- `tests/test_scripts/test_run_spike_0_6.py` (7)
- `tests/test_scripts/test_run_spike_0_6a.py` (6)
- `tests/test_scripts/test_run_spike_0_6b.py` (6)
- `tests/test_scripts/test_run_spike_0_6c.py` (12)
- `tests/test_scripts/test_run_spike_0_6d.py` (8)
- `tests/test_scripts/test_run_spike_0_6d_1.py` (5)
- `tests/test_scripts/test_run_spike_0_6d_2.py` (6)
- `tests/test_scripts/test_run_spike_0_6d_3.py` (3)
- `tests/test_scripts/test_run_spike_0_7a.py` (9)
- `tests/test_scripts/test_run_spike_0_7b.py` (3)
- `tests/test_scripts/test_run_spike_0_7c.py` (10)
- `tests/test_scripts/test_smoke_test.py` (8)
- `tests/test_scripts/test_spike_0_2_analyze.py` (14)

### Moved to the archive with the audit gate (decision 10)

No longer under `tests/` and no longer collected:

- `tests/test_audit/__init__.py` → `docs/archive/audit_gate/test_audit/__init__.py`
- `tests/test_audit/test_audit_scope.py` (3) → `docs/archive/audit_gate/test_audit/test_audit_scope.py`
- `tests/test_audit/test_no_stale_architecture_refs.py` (1) →
  `docs/archive/audit_gate/test_audit/test_no_stale_architecture_refs.py`; it imports `yaml`, which is no
  longer a declared dependency

### Test support files, unchanged

`tests/__init__.py`, `tests/conftest.py`, the seven package `__init__.py` files under `tests/test_*/`
and `tests/test_scripts/conftest.py`.

## Line coverage after the removal

`pytest --cov=fanopt`, 315 tests: 96 % overall. Below 80 %: `bo/backbone.py` 70 % (the five lost tests
above) and `physical/mass_properties.py` 79 % (the mass-model fit; decision 5, "as carried out"). All
other modules are at 96 % or above.

## Differences from the pre-sweep lists

The earlier version of this file was generated before the sweep amendments. What changed:

1. **`cfd/mesh.py`** was listed under "kept with a named fix". Decision 3 classes it as kept frozen.
   The fix group is six modules, not seven; the kept-as-they-are group is ten in two halves, not nine.
2. **Four scripts' tests were listed as following kept scripts.** Decision 8 keeps two scripts, not
   four: `run_spike_0_5.py` and `gen_benchmark_meshes.py` and their tests are removed.
3. **Nine test files were listed as "split".** One is split (`test_backbone.py`). Four were emptied of
   kept tests by the extraction in step 1, and four only ever imported a kept module as a helper; all
   eight are removed whole.
4. **Counts in decision 7** read "kept unchanged: 15 files, 237 tests; split: 9 files, 253 tests;
   removed: 69 files, about 1,170 tests; script tests: 39 files". As carried out: the 15 files are kept
   with their 237 tests intact (one of them gained two tests); the nine "split" files held 253 tests, of
   which 12 remain in place, 35 had already been carried into the three new files, and 206 are removed;
   69 files and exactly 1,170 tests are removed with their modules; 37 of the 39 script test files are
   removed.
5. **`main` holds 315 tests in 21 files after step 2,** not the 450–550 the ADR's consequences section
   estimated. `src/fanopt` is 3,597 lines, not the "about 4,200" estimated.
6. **Added to the removed set** (decision 20, not in the earlier lists): `notebooks/README.md`, the five
   non-template files under `configs/`, and `environment.yml`.
7. **The three extracted modules and their test files** did not exist when the earlier lists were made.
