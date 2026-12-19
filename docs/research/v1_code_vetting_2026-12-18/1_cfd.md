# V1 code vetting 1 — the simulation layer (`src/fanopt/cfd/`, `configs/su2/`, `tests/test_cfd/`)

Date 2026-12-18. Read-only on the repo; no SU2 run; nothing committed. Scratch scripts `c1.py`–`c5.py`
are in the session scratchpad under `cfdvet/` (not kept). Python: `/usr/local/bin/python3`.

Evidence labels: **[RUN]** I executed something and state the output. **[READ]** checked by reading the
code or a saved file. **[SUSPECT]** inferred, not checked.

## 0. Bottom line

- Nothing in this layer can be carried into the new direction as a simulation of wind. The pieces that
  are arithmetically right (cycle averaging, rank statistics, the three meshers' geometry, the NACA
  outline, the degree conversion) are small utilities.
- The pieces that decide the answer are wrong or V1-bound: the reference state, the inner-convergence
  criterion, the objective's sign and meaning, the "fine" tier, the pivot, the domain.
- 315 tests are collected for this area. None runs a solver, reads a real solver file, or checks a
  physical quantity. About 40 of them assert that the known-faulty settings are present.

## 1. What I ran, and what came out

| # | Check | Result |
|---|---|---|
| R1 | `extract_j_fan_3d` on `data/stage2_probe/flat_coarse/history.csv` against my own numpy mean of the last 400 `CFz` rows | both −3.9202054773e10. The reducer does what it says |
| R2 | Last inner-iteration index in every local 3D history that has a `verify.cfg` (50 histories, 22,938 time steps; `INNER_ITER` set to 30 in 43, 60 in 2, 100 in 5) | 22,938 of 22,938 end at inner index 10. `rms[Rho]` in `flat_coarse` ranges −10.51 to −8.98, always below the −8 target |
| R3 | Reference density from the cfg: ρ = Re·μ/(V·L), μ by Sutherland at 300 K = 1.8459e-5, V = 1e-9 × 347.22 | 7.868e6 kg/m³ for the saved probe cfg (Re 37000, L 0.25); **8.467e6 kg/m³ for today's renderer defaults** (Re 43000, L 0.27). p = ρRT = 6.78e11 Pa |
| R4 | `VerifyConfig()` vs `VerifyConfig.fine()` | identical `mesh_params`; they differ only in `n_cycles` 3→5 and `inner_iter` 30→60, and R2 shows `inner_iter` is never reached |
| R5 | Restart files `restart_00000/00598/00599.dat` read directly (binary, 19,095 points): tip node angle in the x–z plane | 0.000°, +2.5115°, +1.2564°. Equals 39.998°·sin(ω·k·dt) with ω = −12.566 at k = 0, 598, 599 to 8 digits. So **history row k is time k·dt, not (k+1)·dt**, and the tip's first move is toward **−z** |
| R6 | Same files: wall-node bounding box and far-field box | blade x −0.0060…0.185 m (pin axis at the origin, 6 mm boss behind it); far field x −0.156…0.335, y ±0.171, z −0.152…+0.3025. The box is attached to the blade and rotates with it |
| R7 | `reduce_cycles` on 3·sin + 0.25, 5 cycles × 200 | mean 0.25 (correct). `j_fan_peak` = 1.083; on a pure 3·sin it is 0.9549 = A/π, not 3 |
| R8 | `plane_flux_from_velocity`, uniform 2 m/s through 0.36 m² | +1.764 for flow toward +z **and +1.764 for flow toward −z** |
| R9 | `compute_j_fan_steady` with signed z-force for a symmetric plate (−1.5 with the flow toward −z, +1.5 toward +z) | −3.0, not 0 |
| R10 | `parse_su2_unsteady_force_series` on a 600-row history whose only time column is `Cur_Time` | returns **2 values** (`[398, 599]`): `int(float(t))` collapses every row under 1 s into step 0 |
| R11 | Same parser, a `nan` force cell | passed through silently |
| R12 | `kendall_tau`, `spearman_rho`, `pearson_r2` on x = 1..5, y = (2,1,4,3,5) | 0.6, 0.8, 0.64; hand values 0.6, 0.8, 0.64. `correlate(x, −x).passed` is **True** |
| R13 | `render_steady_cfg` direction → (AOA, sideslip) → SU2's (cos α cos β, sin β, sin α cos β), four directions including an oblique one | reproduces the unit vector to 4 digits |
| R14 | Rendered unsteady cfg: dt, steps, amplitude | 0.0025 s, 1000, 39.998° (0.6981 rad is not exactly 40°). No `INIT_OPTION`, `REF_AREA`, `REF_LENGTH`, `CONV_FIELD`, `MACH_MOTION` |
| R15 | Steady reference numbers: tip speed 8.773 rad/s × 0.27 m; Mach at 300 K; Re with ν(300 K, 1 atm) = 1.569e-5 | 2.369 m/s; Mach 0.00682 (code 0.0070, which uses a = 340 m/s while the cfg sets 300 K); Re 40,764 (code 43,000). About the pin the tip speed is 1.930 m/s |
| R16 | `spike_0_6d`: two synthetic moment traces ∝ ω²·sin at ω and 2ω, once positive, once negative | gate `passed=True` both times (I_a = +10 and I_a = −10). Closed form for c = 1, a = −0.5, ω = θ = 1: 0.0901981 = π·1.225·(1/16)·(3/8) by hand |
| R17 | `spike_0_6c.check_tier1_cfg_sanity` on today's V1 cfg, and on the same cfg with Mach 0.00556 and `DIMENSIONAL` | V1 cfg **passes**; corrected cfg **fails** |
| R18 | `build_volume_mesh` on a 0.2 × 0.04 × 0.004 m plate (coarse sizes): tet volume sum, marker areas | fluid volume 0.0771481 (analytic 0.0771480); wall area 0.017920 (analytic 0.017920); far-field area 1.102721 (1.102720); far-field box −0.15/+0.35, ±0.17, −0.152/+0.302 as specified. Only tetrahedra; no prism layer |
| R19 | `build_cascade_slice_mesh`, 3 baseline panels | area 0.224487 (analytic 0.224487); wall length 0.2928, far field 0.600, cascade walls 1.500, all exact. Panels fill 0.145 of the 0.30 cross extent |
| R20 | `build_airfoil_mesh`, NACA 0012, 60 points per side | far-field circle radius 20.000 centred at x = 0.25; area 1256.43 against 1256.56 (polygonal circle) |
| R21 | `airfoil_shapes` | y(0.3) = 0.060007, y(1) = −1.7e-17, max thickness 0.12001, polyline 2n−2 = 98 points, enclosed area 0.08165 (0.0822 expected for 0.685·t·c) |
| R22 | `naca_benchmark` | U = 17.361 m/s, ω = 19.097 rad/s, k recovered 0.55; loop area of a unit circle 3.1411; `pitch_angle_series[0]` = 0.314°, where R5 says the first row is 0° |
| R23 | `panel_layout_at_radius(0.5)` | pitch 0.0232129 = 0.1 m × 13.3° in radians; uses `L_BLADE_M` = 0.200 |
| R24 | `pytest tests/test_cfd --collect-only -q` | **315 tests collected** (82 s) |

Read from a saved result, not re-run: `data/spike_0_6d/results.json` records recovered I_a = 1.015e11 and
0.990e11 at the two frequencies, `closed_form_factor_f1` = 1.1e12, `closed_form_advisory_ok: false`,
`overall_passed: true`. In SU2's own normalisation (coefficient = moment ÷ ½ρV²·1·1, V = 3.472e-7) the
analytic value for chord 1, quarter-chord pivot is π·0.5⁴·0.375 ÷ (½·(3.472e-7)²) = 1.22e12. The run
gave **one twelfth** of that, and the gate passed. [SUSPECT: assumes the default `REF_AREA` =
`REF_LENGTH` = 1 and that the spike mesh had chord 1; the histories are not local.]

## 2. Defects (evidence and minimal reproduction)

**D1 — the unsteady reference state is not air** (`configs/su2/fan3d_unsteady.cfg.j2:52-58`,
`slice_unsteady.cfg.j2:21-26`, `thin_plate_2d_pitching.cfg.j2:45-46`; `configs.py:61,71,163-164`).
`MACH_NUMBER= 1e-9` with `REYNOLDS_NUMBER` and no `INIT_OPTION` makes SU2 derive density from Reynolds.
R3. Reproduce: `grep -n "Reynolds\|Mach" data/stage2_probe/flat_coarse/verify.cfg.log`, then
37000 × 1.8459e-5 ÷ (3.4722e-7 × 0.25). Coefficients come out near 1e12 with no stated conversion.

**D2 — the convergence test is met before iterating** (`fan3d_unsteady.cfg.j2:115-116`, and the same two
lines in `slice_unsteady`, `thin_plate_2d_pitching`, `oscillating_airfoil_benchmark`, `fan3d_steady`).
R2. `inner_iter` is a dead parameter in `render_unsteady_cfg`, `VerifyConfig`, `BenchmarkConfig`.
Reproduce: `c5.py` (counts the last `Inner_Iter` per step over `data/**/verify.cfg` siblings).

**D3 — the "fine" tier is not finer** (`phase5.py:61-67,78-81`; docstrings at `phase5.py:1-15`,
`blade_verify.py:1-11`). R4 + R2. `verify_ranking`'s τ ≥ 0.7 "rank preserved" compares a run with
itself plus two more cycles.

**D4 — the score's sign and meaning** (`j_fan.py:51`, `phase5.py:127-147`, `blade_aero_3d.py:35-36,66-69`,
`bo/blade_objective_3d.py`). `CFz` is the force on the blade. The mean force the blade puts on the air
is its negative. A design with positive mean `CFz` therefore throws net momentum toward −z, away from
the +z "user" that `THRUST_DIR` declares. [READ + Newton's third law; report 14 confirmed by surface
integration that `CFz` is force on the blade.] So even with a perfect solver the V1 objective rewarded
the opposite side from the one documented. This bears on which face of fan 00 is "toward the user" in
the flip test.

**D5 — the stroke starts the opposite way from what the sign lock says** (`configs.py:207-216`,
`fan3d_unsteady.cfg.j2:73-78`, `schema.py:289`). The lock claims a negative y rate gives the
"productive" stroke (blade moving +z) first by the right-hand rule. R5: under SU2's rotation convention
the tip moves toward −z first. Harmless for a symmetric sine; wrong as soon as the stroke is asymmetric.

**D6 — reference quantities describe a different motion from the one simulated** (`configs.py:64-76`,
`schema.py:122,280`). Reynolds length and steady Mach use the wrist lever (0.27 m, 2.37 m/s). The mesh
has the pin axis at the origin and `MOTION_ORIGIN= 0 0 0`, so the blade swings about the pin with a tip
radius of 0.22 m (0.185 m in the probe) and 1.93 m/s. R6, R15. The template comment "pitching about the
wrist axis at the wrist-grip point" is false. Also Mach 0.0070 assumes a = 340 m/s at a stated 300 K
(2.6 % off) and Re 43,000 assumes ν = 1.5e-5 (5 % off).

**D7 — `j_fan_peak` is not a peak** (`j_fan.py:189,193`). It is the mean of the positive part: A/π for a
sine. R7. `blade_aero_3d.py:36` and `blade_objective_3d.py` call it "rectified per-cycle peak".

**D8 — the plane-flux function cannot tell toward from away** (`j_fan.py:102-145`). With n̂ = t̂ it
integrates ρ·u_z², R8. It is also unused: `plane_flux_series_from_csvs`, `parse_su2_plane_flow_csv` and
`compute_j_fan` have no caller in `src/`, `scripts/` or `notebooks/`. The module docstring still says
J_fan is this momentum flux; the value actually used is a force coefficient.

**D9 — the steady two-run "delta" is a sum when fed signed force** (`j_fan.py:231-238`,
`parsers.py:39,97-106`). `steady_run_from_history` defaults to the signed `CFz` column. R9. The one live
caller (`scripts/run_phase2a_baseline_cfd.py:85-91`) overrides to `CD` magnitudes, so it escaped.

**D10 — time-column fallback corrupts the series** (`parsers.py:163,192`). R10. Reproduce:

```python
p.write_text('"Cur_Time","CFz"\n' + ''.join(f'{(k+1)*0.0025},{k}\n' for k in range(600)))
parse_su2_unsteady_force_series(p, force_candidates=("CFz",)).size   # 2
```

Latent today (real histories carry `Time_Iter`, which is tried first). Also: NaN passes through (R11);
the default force column is `CFx` first (`parsers.py:162`), which is why `phase5` and `blade_aero_3d`
both reach into the private `_THRUST_Z_CANDIDATES`.

**D11 — no run is ever checked for convergence** (`phase3.py:177-203`). `run_su2` checks the exit code
and returns the newest `history*.csv`. Nothing reads a residual, an iteration count, or the log's
reference state. `parse_su2_history_thrust` takes the last row and calls it "converged"
(`parsers.py:74-76`).

**D12 — the 0.6d gate is blind to sign and size** (`spike_0_6d.py:424-483`). R16. It passed a result one
twelfth of the analytic value and never looks at the sign of I_a. `_project_fundamental`'s phase
(row j at 2πj/N) is right by R5.

**D13 — the 0.6c gate requires the fault** (`spike_0_6c.py:175-181`). R17.

**D14 — `pitch_angle_series` is one time step late** (`naca_benchmark.py:135-144`). R5, R22. Error
A·ω·dt = 0.31° on the angle paired with each force sample; it shifts `alpha_at_cl_max_deg` and the
hysteresis area slightly. Checked on the 3D case; the 2D benchmark uses the same SU2 motion code, but I
did not check a 2D restart.

**D15 — the config-hash guard guards nothing** (`config_hash.py`, `configs.py:79-110`). The hash is of
the `CROSS_TIER` dict. No renderer reads `CROSS_TIER` or `TIER_SPECIFIC` [READ: the only references in
`configs.py` outside their definitions are in docstrings]; the templates hard-code the values. Editing
the template changes no hash. `bo/orchestration.py:158` stamps the constant on every ledger row.

**D16 — an anti-correlated proxy passes the Phase-3 gate** (`correlation.py:81-97`). R12.

## 3. Per module

| Module | What it does; live callers | Independent check | V1 assumptions inside | Verdict | Action |
|---|---|---|---|---|---|
| `configs.py` + 6 templates | Renders SU2 cfgs. Callers: `phase3`, `phase5`, `blade_verify`, `naca_benchmark`, `config_hash`, `bo/objective.py`, 2 scripts, 2 notebooks | R3, R13–R15 [RUN]; D1, D2, D5, D6, D15 | Mach 1e-9; Reynolds-derived density; `FREESTREAM_PRESS_EQ_ONE`; −8 / start-iter 10; pin pivot; one 2 Hz sine (`_unsteady_defaults`); force history only; guard that rejects a positive rate | **DEFECT** | Rewrite the unsteady template and renderer under an ADR from the spike's corrected case. Keep nothing but the degree conversion and the AOA mapping. Old templates to `fanopt/v1/` |
| `j_fan.py` | Cycle reduction; unused plane flux; steady delta. Callers: `phase5`, `blade_aero_3d`, `phase3`, `parsers`, `mesh_2d_slice`, 1 script | R1, R7–R9 [RUN]; D4, D7–D9 | Signed cycle mean; +z user; plane 0.3 m on +z; ρ = 1.225 while the cfg says 300 K (1.177); 200 steps per cycle | **DEFECT** | Rewrite. `reduce_cycles`' averaging (mean, per-cycle spread, cycle-to-cycle drift) is correct and can be lifted as a utility; the names, constants and the rest go |
| `parsers.py` | Reads SU2 CSVs. Callers: `phase3`, `phase5`, `blade_aero_3d`, `naca_benchmark`, 1 script, 2 notebooks | R10, R11 [RUN]; D10, D11. Plane-flow parser never exercised on real SU2 output [SUSPECT: SU2 surface CSVs carry no area column] | Scalars only; "last row is converged" | **DEFECT** | Rewrite small: explicit column names, fail on NaN, return inner-iteration counts and residuals alongside forces |
| `phase5.py` | Per-design build → mesh → SU2 → mean `CFz`; process pool; rank agreement. Callers: `blade_verify`, `blade_aero_3d`, `bo/blade_objective_3d.py`, 3 scripts, 4 notebooks | R1, R4 [RUN]; D3. Pool and ranking logic [READ] | Tiers that differ in nothing; signed mean; legacy codec path (`bo.codec`, `make_vunit_blade`); blanket `except Exception` turns any failure into NaN | **DEFECT** | Move to `fanopt/v1/`. A new runner should be written against the new case definition |
| `blade_aero_3d.py` | The campaign's per-design evaluation: prepare, run, reduce. Callers: `bo/blade_objective_3d.py`, 1 notebook | [READ]; reduction identical to R1 | Everything in D1–D7 by inheritance; isolated blade (×12 applied by the caller); no convergence check | **CORRECT-BUT-V1-BOUND** | Move to `fanopt/v1/`; rewrite |
| `blade_verify.py` | Case preparation for the trapezoid blade, plus ledger-shard reading and top-k selection. Callers: `blade_aero_3d`, 6 scripts, 4 notebooks | [READ] only. `_whole_fan_scale` is ×`blade_count` | Isolated blade × 12; "fine" tier; ranking by `j_fan` | **CORRECT-BUT-V1-BOUND** | Split. Shard reading belongs with the ledger code (other reviewers' area). Case preparation to `fanopt/v1/` |
| `mesh.py` | STEP → box domain → tets → `.su2`. Callers: `phase5`, `blade_verify`, 1 notebook (`topopt/blade_fea_mesh.py` only mentions it) | R18 [RUN]: volume, areas, markers exact | Box 0.15 m beyond the body, attached to and rotating with the blade; "upstream/downstream" along z; one isolated body; no boundary-layer cells; 2 mm wall size. Cannot hold a target zone | **CORRECT-BUT-V1-BOUND** | Fix under an ADR: the cut-and-tag mechanics are sound and reusable; domain, resolution and whole-fan geometry must be redone. Resolution adequacy was not assessed |
| `phase3.py` | `find_su2`, `run_su2` (used by every pipeline), and the retired 2D correlation sweep. Callers: `phase5`, `blade_aero_3d`, `naca_benchmark`, `bo/objective.py`, 4 scripts, 6 notebooks | `extract_unsteady_rms` and `_mean` [READ]; D11 | 2D slice proxy; step count inferred as size ÷ cycles (truncated runs are reshaped, the fault `phase5` guards against) | **CORRECT-BUT-V1-BOUND** | Extract `find_su2` / `run_su2` into a real runner with convergence checks; the sweep to `fanopt/v1/` |
| `correlation.py` | Pearson R², Kendall τ, Spearman ρ, and the Phase-3 gate. Callers: `phase3`, `phase5`, `bo/redo_validation.py`, `physical/calibration.py`, `physical/print_effort.py`, 1 script | R12 [RUN]: the three statistics are right; D16 | R² ≥ 0.4 gate | **CORRECT-BUT-V1-BOUND** | Reuse the three statistics as is, moved out of `cfd/` (today `physical/` imports from `cfd/`). Delete `correlate` and the threshold |
| `config_hash.py` | Hash of a constant dict. Caller: `bo/orchestration.py:158` | D15 [READ] | "Cross-tier" numerics | **DEFECT** | Delete with the orchestration field, or replace by a hash of the rendered cfg text |
| `naca_benchmark.py` | Pitching NACA 0012 in a real free stream: config, reduction. Callers: 1 script, 1 notebook | R22 [RUN]; D14. Has a non-zero Mach, so D1 does not apply; D2's two lines are in its template and whether the residual starts below −8 there is not checked | Never compared with reference data (0.6c.2 was deferred and not done) | **DEFECT** (minor) | Fix the index; usable as a validation case only after its convergence is checked on a real run |
| `airfoil_mesh.py` | 2D airfoil in a circular far field. Callers: `naca_benchmark`, 1 notebook | R20 [RUN] | None | **VERIFIED** (geometry and markers; not resolution) | Reuse as is for a 2D validation case |
| `airfoil_shapes.py` | NACA 0012 outline. Callers: `airfoil_mesh`, `naca_benchmark`, 1 script | R21 [RUN] | None | **VERIFIED** | Reuse as is |
| `mesh_2d_slice.py` | 2D cascade-slice mesher. Callers: `phase3`, `panel_slice`, `bo/objective.py`, 1 script, all legacy | R19 [RUN]: geometry exact | 2D slice proxy retired by ADR-0004; symmetry walls; 0.3 m plane on +z | **RETIRE** | Move to `fanopt/v1/` with its callers |
| `panel_slice.py` | Old panel thickness field → slice polygons. Callers: `bo/objective.py`, `bo/structural.py`, legacy | R23 [RUN] | Old 0.20 m panel blade, 13.3° pitch, 2D slice | **RETIRE** | Move to `fanopt/v1/` |
| `spike_0_6c.py` | Regex check that a cfg has Mach 1e-9. Callers: 2 spike scripts, 1 notebook, `spike_0_6d` (one constant) | R17 [RUN]; D13 | Mach 1e-9 as the pass condition | **RETIRE** | Delete with its scripts and the `data/spike_0_6c/PASS` marker's standing as evidence |
| `spike_0_6d.py` | Added-mass frequency-consistency gate. Callers: 4 spike scripts, 1 notebook | R16 [RUN]; D12. Closed-form I_a = πρb⁴(1/8 + a²) and the Fourier projection are correct | The gate's design | **DEFECT** | Delete the gate. The closed form and the projection are worth re-using in the go/no-go spike, with sign and magnitude asserted |
| `runner.py` | Empty (`__all__ = []`). No importer anywhere [RUN: grep] | Docstring claims a `NotImplementedError` guard that does not exist | — | **RETIRE** | Delete, or make it the home of the extracted `run_su2` |

Templates: `fan3d_unsteady` DEFECT (D1, D2, D5, D6; header still says "10-blade deployed fan",
"0.25 m", Re "~40000"). `slice_unsteady` and `thin_plate_2d_pitching` DEFECT (D1, D2), retire.
`fan3d_steady` RETIRE: `render_steady_cfg` has no caller outside tests. `slice_steady` RETIRE with the 2D
slice. `oscillating_airfoil_benchmark` UNVERIFIED: needs one real run with the residual history read.

## 4. What the new direction needs that this layer does not have

- Real air, physical units, a convergence criterion that is relative and has to be earned (the spike's
  table is the starting point).
- A stroke that is not a single sine. The renderer only emits `PITCHING_OMEGA` / `PITCHING_AMPL`.
  [SUSPECT: SU2's rigid-motion pitching is a single harmonic, so a faster-down stroke needs another
  mechanism; not checked against SU2 documentation.]
- Pivot at the wrist: `motion_origin_*` exists as a parameter but every caller leaves it at the pin.
- Whole fan: the mesher takes any STEP, but the module's own docstring says the multi-blade fan would
  not tet-mesh.
- Velocity where a person would be: the box ends 0.15 m past the tip and turns with the blade; no code
  reads a velocity field from a real SU2 file.
- Effort: `CMy` is in every history and no code reads it. Power = moment × angular rate needs the time
  index of R5.
- Both strokes contributing: the only reductions are the signed mean and the misnamed positive-part mean.

## 5. Tests

Basis: every assertion line of `test_configs.py`, the two lock files and the fixtures of `test_phase5.py`
and `test_blade_aero_3d.py` were read; the other files were classified from test names and the `grep` of
their assertions and mocks, not line by line.

| File | Tests | What kind |
|---|---|---|
| `test_configs.py` | 65 | Config-string checks. Almost all assert that a literal is present in the rendered text or a constant has a value |
| `test_unsteady_freestream_consistency.py` | 4 | Config-string checks of the fault. Two of the four return early without asserting (the directive they check is absent) |
| `test_j_fan.py` | 37 | Arithmetic on synthetic arrays (sound for `reduce_cycles`) plus constant pins |
| `test_parsers.py` | 20 | Hand-written CSVs; correct as far as they go; no real SU2 file |
| `test_phase5.py` | 20 | SU2 replaced by a fake that writes a constant-pattern `CFz`; one test patches the project's own `prepare_verification_case` |
| `test_blade_aero_3d.py` | 4 | All four patch the project's own `prepare_blade_verification_case` and `run_su2` (against `CLAUDE.md` §5.2) |
| `test_blade_verify.py` | 16 | Ledger sorting and dedup (independent expectations); fake SU2 for the rest |
| `test_phase3.py` | 14 | Synthetic CSVs, environment handling, fake subprocess |
| `test_spike_0_6c.py`, `test_spike_0_6d.py` | 7, 25 | Gate logic on synthetic traces; one true known-answer test (the closed form) |
| `test_correlation.py` | 16 | Independent expectations (±1, 0, scale invariance). Good |
| `test_airfoil_shapes.py` | 15 | Independent expectations (thickness, closure, symmetry). Good |
| `test_naca_benchmark.py` | 16 | Kinematics and unit-circle loop area independent; nothing on phase |
| `test_mesh.py`, `test_mesh_2d_slice.py`, `test_airfoil_mesh.py` | 6, 15, 7 | "A file was written, node count > 0, marker names present"; no volume, area or extent check |
| `test_panel_slice.py`, `test_config_hash.py`, `test_steady_proxy_sign.py` | 18, 7, 3 | Geometry arithmetic; a constant compared with itself; hand-fed positive numbers |

Tests outside the folder that exercise this layer: `tests/test_bo/test_blade_objective_3d.py`,
`test_cfd_objective.py`, `test_objective.py`; `tests/test_scripts/test_run_phase5_verify.py`,
`test_run_phase5_verify_blade.py`, `test_run_blade_campaign_distributed.py`, `test_run_naca_benchmark.py`,
`test_run_phase3_correlation.py`, `test_gen_benchmark_meshes.py`. Not reviewed here.

### Tests that pin behaviour now known to be wrong

| Test | Pins |
|---|---|
| `test_configs.py::test_mach_unsteady_is_1e_minus_9`, `::test_unsteady_renders_mach_1e_minus_9`, `::test_tier_specific_mach_values`, `::test_slice_unsteady_renders_mach_1e_minus_9` | Mach 1e-9 (D1) |
| `test_configs.py::test_unsteady_renders_ref_dimensionalization_fallback` | `FREESTREAM_PRESS_EQ_ONE` and the absence of any other free-stream option |
| `test_configs.py::test_thin_plate_2d_cfg_mirrors_production_tier1_numerics` | the same pair on the validation case |
| `test_unsteady_freestream_consistency.py` (all 4) | Mach ≤ 1e-6 and the fallback scaling as a CI gate |
| `test_configs.py::test_tier_1_pitching_omega_y_negative`, `::test_unsteady_renders_c11_negative_y_omega`, `::test_unsteady_rejects_positive_y_omega`, `::test_thin_plate_2d_cfg_omega_z_negative_per_c11_analog`, `::test_thin_plate_2d_cfg_rejects_positive_omega_per_c11_analog` | the sign lock whose stated effect is the reverse of what SU2 does (D5) |
| `test_configs.py::test_mach_steady_is_0_0070`, `::test_global_reynolds_number_locked`, `::test_unsteady_renders_reynolds_global`, `::test_slice_steady_reynolds_default_matches_global` | wrist-lever reference numbers for a pin-pivot run (D6) |
| `test_configs.py::test_unsteady_dt_is_T_over_200`, `::test_unsteady_5_cycle_max_time`, `::test_unsteady_1000_outer_steps` | one 2 Hz sine, 200 steps |
| `test_spike_0_6c.py::test_tier1_cfg_sanity_pass_with_mach_1e_minus_9`, `::test_tier1_cfg_sanity_fail_with_steady_mach`, `::test_tier1_cfg_sanity_accepts_either_freestream_option_or_ref_dimensionalization` | the fault as the pass condition (D13) |
| `test_spike_0_6d.py::test_added_mass_closed_form_comparison_is_advisory_only`, `::test_aggregator_gates_on_sub_2_only_sub_1_and_sub_3_advisory`, `::test_mach_unsteady_lock_matches_h12` | that a wrong magnitude must not fail the gate (D12) |
| `test_j_fan.py::test_thrust_dir_is_plus_z`, `::test_density_lock`, `::test_plane_geometry_locks`, `::test_cycle_locks` | +z user, 1.225, the 0.3 m plane, 5 cycles × 200 |
| `test_j_fan.py::test_plane_flux_reversed_flow_still_positive_when_n_equals_t` | the direction blindness of D8, asserted as intended |
| `test_j_fan.py::test_reduce_cycles_peak_clips_negative` | the positive-part mean under the name "peak" (D7) |
| `test_steady_proxy_sign.py` (all 3) | the delta with hand-fed magnitudes; says nothing about what the parser's default column delivers (D9) |
| `test_phase5.py::test_verifyconfig_fine_is_the_stage3c_tier` | 5 cycles / 60 inner as "fine" (D3) |
| `test_phase5.py::test_extract_j_fan_3d_uses_cfz_not_cfx`, `test_blade_aero_3d.py::test_reads_cfz_not_cfx` | signed `CFz` as "thrust" (D4) |
| `test_blade_verify.py::test_verify_blades_scales_j_fan_3d_to_whole_fan` | isolated blade × blade count |
| `test_config_hash.py::test_mach_not_in_cross_tier`, `test_configs.py::test_cross_tier_does_not_carry_mach` | the layout of a dict nothing reads (D15) |
| `test_parsers.py::test_history_thrust_reads_last_converged_row` | "last row = converged" |

### Would the tests have caught the three known faults?

- **Density 7.9e6:** no. No test computes or reads a reference density. At least ten tests require the settings
  that cause it.
- **Inner solver stopping at the minimum:** no. No test reads a residual, an inner-iteration count or a
  log. Every test that "runs SU2" replaces it with a function that writes a CSV.
- **Score linear in five knobs:** no. Nothing tests the score against any physical expectation (flat
  blade ≈ 0, force opposing motion, mirror antisymmetry, order of magnitude in newtons).

### Behaviours with no test

Reference state and units; conversion of a coefficient to newtons; residual drop per step; force sign
against motion; row-to-time alignment (D14); the `Cur_Time` path (D10); NaN in a history (R11); signed
input to the steady delta (D9); negative I_a through the 0.6d gate (D12); anti-correlation through
`correlate` (D16); mesh volume, wall area and domain extents; pivot location; anything on a real SU2
history, log or restart.

## 6. Not verified

- No solver was run. Every statement about SU2's behaviour rests on saved files in `data/` and the
  spike README.
- The 838 campaign runs: their cfgs and logs are not in the repo. Today's renderer defaults give
  8.47e6 kg/m³ (R3); that the campaign used them is an inference.
- `oscillating_airfoil_benchmark.cfg.j2`: whether its residual also starts below −8. Needs one run.
- The 2D time-index and the sign of the 0.6d moment: SU2's rotation convention about z was not checked;
  the 0.6d histories are on Drive, not local.
- `parse_su2_plane_flow_csv` against a real SU2 surface file.
- `blade_verify`'s shard-reading helpers and `phase5`'s process pool: read, not executed.
- Mesh resolution (2 mm wall cells, no prism layer) against what a converged real-air run needs. The
  spike decides that.
- Tests outside `tests/test_cfd/`, and the test bodies not listed in §5's basis line.
