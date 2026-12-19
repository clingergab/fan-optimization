# ADR-0013 — file lists

Generated from the import structure of `main` at the commit this ADR was drafted on. Lists for `docs/adr/0013-v1-retirement.md`.


## Modules kept as they are (9)

- `src/fanopt/cfd/airfoil_mesh.py`
- `src/fanopt/cfd/airfoil_shapes.py`
- `src/fanopt/topopt/fea.py`
- `src/fanopt/topopt/material.py`
- `src/fanopt/topopt/plate_bending.py`
- `src/fanopt/topopt/simp.py`
- `src/fanopt/geometry/thickness_squeeze.py`
- `src/fanopt/geometry/bambu_3mf.py`
- `src/fanopt/geometry/print_plate.py`

## Modules kept with a named fix (7)

- `src/fanopt/bo/backbone.py`
- `src/fanopt/cfd/correlation.py`
- `src/fanopt/cfd/mesh.py`
- `src/fanopt/topopt/design_domain.py`
- `src/fanopt/geometry/to_stl.py`
- `src/fanopt/utils/ledger.py`
- `src/fanopt/physical/fab_noise.py`

## Modules whose verified kernels are extracted, then removed (4)

- `src/fanopt/physical/print_effort.py`
- `src/fanopt/geometry/print_blade.py`
- `src/fanopt/bo/results.py`
- `src/fanopt/bo/redo_validation.py`

## Modules removed (74)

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

## Test files kept unchanged (import only kept modules) (15)

- `tests/test_cfd/test_airfoil_mesh.py`
- `tests/test_cfd/test_airfoil_shapes.py`
- `tests/test_cfd/test_correlation.py`
- `tests/test_cfd/test_mesh.py`
- `tests/test_geometry/test_bambu_3mf.py`
- `tests/test_geometry/test_print_plate.py`
- `tests/test_geometry/test_thickness_squeeze.py`
- `tests/test_geometry/test_to_stl.py`
- `tests/test_physical/test_fab_noise.py`
- `tests/test_topopt/test_design_domain.py`
- `tests/test_topopt/test_fea.py`
- `tests/test_topopt/test_material.py`
- `tests/test_topopt/test_plate_bending.py`
- `tests/test_topopt/test_simp.py`
- `tests/test_utils/test_ledger.py`

## Test files split (tests of kept code stay; tests of removed code go) (9)

- `tests/test_bo/test_backbone.py`
- `tests/test_bo/test_blade_results.py`
- `tests/test_bo/test_distributed_campaign.py`
- `tests/test_bo/test_redo_validation.py`
- `tests/test_bo/test_results.py`
- `tests/test_cfd/test_blade_verify.py`
- `tests/test_geometry/test_blade_cad.py`
- `tests/test_geometry/test_print_blade.py`
- `tests/test_physical/test_print_effort.py`

## Test files removed with their modules (69)

- `tests/test_bo/test_architecture.py`
- `tests/test_bo/test_blade_campaign.py`
- `tests/test_bo/test_blade_codec.py`
- `tests/test_bo/test_blade_objective_3d.py`
- `tests/test_bo/test_campaign_analysis.py`
- `tests/test_bo/test_cfd_objective.py`
- `tests/test_bo/test_codec.py`
- `tests/test_bo/test_inertia.py`
- `tests/test_bo/test_objective.py`
- `tests/test_bo/test_orchestration.py`
- `tests/test_bo/test_spike_0_7b.py`
- `tests/test_bo/test_spike_0_7c.py`
- `tests/test_bo/test_structural.py`
- `tests/test_cfd/test_blade_aero_3d.py`
- `tests/test_cfd/test_config_hash.py`
- `tests/test_cfd/test_configs.py`
- `tests/test_cfd/test_j_fan.py`
- `tests/test_cfd/test_mesh_2d_slice.py`
- `tests/test_cfd/test_naca_benchmark.py`
- `tests/test_cfd/test_panel_slice.py`
- `tests/test_cfd/test_parsers.py`
- `tests/test_cfd/test_phase3.py`
- `tests/test_cfd/test_phase5.py`
- `tests/test_cfd/test_spike_0_6c.py`
- `tests/test_cfd/test_spike_0_6d.py`
- `tests/test_cfd/test_steady_proxy_sign.py`
- `tests/test_cfd/test_unsteady_freestream_consistency.py`
- `tests/test_geometry/test_assembly_cad.py`
- `tests/test_geometry/test_blade.py`
- `tests/test_geometry/test_blade_detent.py`
- `tests/test_geometry/test_blade_direction_lock.py`
- `tests/test_geometry/test_blade_tail.py`
- `tests/test_geometry/test_blade_viz.py`
- `tests/test_geometry/test_click_feature_preservation.py`
- `tests/test_geometry/test_envelope.py`
- `tests/test_geometry/test_envelope_cad.py`
- `tests/test_geometry/test_fan_assembly.py`
- `tests/test_geometry/test_fan_pose.py`
- `tests/test_geometry/test_fan_seal.py`
- `tests/test_geometry/test_fields.py`
- `tests/test_geometry/test_fields_cad.py`
- `tests/test_geometry/test_generator.py`
- `tests/test_geometry/test_generator_cad.py`
- `tests/test_geometry/test_manufacturability.py`
- `tests/test_geometry/test_manufacturability_cad.py`
- `tests/test_geometry/test_meridian_flatten.py`
- `tests/test_geometry/test_no_rib_pivot_hole.py`
- `tests/test_geometry/test_panel_mask.py`
- `tests/test_geometry/test_primitives.py`
- `tests/test_geometry/test_primitives_cad.py`
- `tests/test_geometry/test_rib_detent.py`
- `tests/test_geometry/test_schema.py`
- `tests/test_geometry/test_spike_0_7a.py`
- `tests/test_geometry/test_thickness_grid_field.py`
- `tests/test_physical/test_acoustic.py`
- `tests/test_physical/test_anemometer.py`
- `tests/test_physical/test_calibration.py`
- `tests/test_physical/test_click_rig.py`
- `tests/test_physical/test_imu_known_waveform.py`
- `tests/test_physical/test_inertia.py`
- `tests/test_topopt/test_blade_fea_mesh.py`
- `tests/test_topopt/test_blade_topopt.py`
- `tests/test_topopt/test_loadcases.py`
- `tests/test_topopt/test_loads.py`
- `tests/test_topopt/test_pressure_map.py`
- `tests/test_topopt/test_solver.py`
- `tests/test_utils/test_compute_probe.py`
- `tests/test_utils/test_drive_io.py`
- `tests/test_utils/test_slicing.py`

## Script and audit test files (follow their script or the audit gate) (41)

- `tests/test_audit/test_audit_scope.py`
- `tests/test_audit/test_no_stale_architecture_refs.py`
- `tests/test_scripts/test_analyze_phase4.py`
- `tests/test_scripts/test_build_print_blades.py`
- `tests/test_scripts/test_calibrate_print_mass.py`
- `tests/test_scripts/test_diagnose_su2_pitching_regime.py`
- `tests/test_scripts/test_fan_addin.py`
- `tests/test_scripts/test_gen_benchmark_meshes.py`
- `tests/test_scripts/test_launch_phase4.py`
- `tests/test_scripts/test_make_bambu_template.py`
- `tests/test_scripts/test_make_print_plate.py`
- `tests/test_scripts/test_parse_su2_history.py`
- `tests/test_scripts/test_print_strategy.py`
- `tests/test_scripts/test_recommend_designs.py`
- `tests/test_scripts/test_rerank_v1_effort.py`
- `tests/test_scripts/test_rescreen_blade_to.py`
- `tests/test_scripts/test_run_blade_campaign_distributed.py`
- `tests/test_scripts/test_run_naca_benchmark.py`
- `tests/test_scripts/test_run_phase2_blade_to.py`
- `tests/test_scripts/test_run_phase2a_baseline_cfd.py`
- `tests/test_scripts/test_run_phase3_correlation.py`
- `tests/test_scripts/test_run_phase4_bo.py`
- `tests/test_scripts/test_run_phase5_verify.py`
- `tests/test_scripts/test_run_phase5_verify_blade.py`
- `tests/test_scripts/test_run_phase6_physical.py`
- `tests/test_scripts/test_run_spike_0_3_baseline.py`
- `tests/test_scripts/test_run_spike_0_4.py`
- `tests/test_scripts/test_run_spike_0_5.py`
- `tests/test_scripts/test_run_spike_0_6.py`
- `tests/test_scripts/test_run_spike_0_6a.py`
- `tests/test_scripts/test_run_spike_0_6b.py`
- `tests/test_scripts/test_run_spike_0_6c.py`
- `tests/test_scripts/test_run_spike_0_6d.py`
- `tests/test_scripts/test_run_spike_0_6d_1.py`
- `tests/test_scripts/test_run_spike_0_6d_2.py`
- `tests/test_scripts/test_run_spike_0_6d_3.py`
- `tests/test_scripts/test_run_spike_0_7a.py`
- `tests/test_scripts/test_run_spike_0_7b.py`
- `tests/test_scripts/test_run_spike_0_7c.py`
- `tests/test_scripts/test_smoke_test.py`
- `tests/test_scripts/test_spike_0_2_analyze.py`
