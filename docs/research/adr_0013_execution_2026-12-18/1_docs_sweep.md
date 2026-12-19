# ADR-0013 execution — 1. Documentation sweep (2026-12-18)

Scope: every tracked file under `docs/` (109), the root `README.md`, `CLAUDE.md`, the READMEs under
`data/` and `spikes/`, the tracked data folders, and the descriptive parts of `pyproject.toml` and
`environment.yml`. Read-only on the repo; `main` at `1eb40e0`.

**How each file was read.** Read in full: `CLAUDE.md`, both ADR-0013 files, `docs/README.md`,
`docs/adr/README.md`, the template, ADR-0006/0009/0010/0011/0012, the three research READMEs, both
`v2_w*` phase logs, `print_guide.md`, root `README.md`, all data and spike READMEs, `pyproject.toml`,
`environment.yml`. Read at the level of header, status and a pattern scan for references: everything
ADR-0013 already archives, ADR-0004/0005/0007/0008, and the 26 research sub-reports. Verdicts on that
second group rest on their headers, their status banners and the reference scan, not on a full read.

**One fact to settle first.** The brief calls ADR-0013 accepted. On disk it is still
`**Status:** Proposed (2026-12-18)` (`docs/adr/0013-v1-retirement.md:3`) and the index says
`Status: PROPOSED` (`docs/adr/README.md:52`). `CLAUDE.md` §7.2 requires acceptance before anything
depends on it, so the status line and the index entry are the first edit of the execution change.

## 1. Verdict counts

| Verdict | `docs/` (109 files) | Outside `docs/` |
|---|---|---|
| KEEP | 34 | 4 (`spikes/README.md`, three spike READMEs) |
| KEEP-EDIT | 9 | 5 (`README.md`, `CLAUDE.md`, `data/campaign_trapezoid/README.md`, `pyproject.toml`, `environment.yml`) |
| ARCHIVE | 54 | data: `spike_0_6c/`, `spike_0_6d/`, `phase3_sweep/` |
| RETIRE-ADR | 6 | — |
| DELETE | 6 | — |

Against ADR-0013: 103 of the 109 `docs/` verdicts agree. There are 6 file-level disagreements (all
DELETE instead of stay/archive), and 9 additions (things ADR-0013 does not mention). Both are listed in §3.

## 2. One row per file

Columns: **Dec.** = what ADR-0013 does (13 = archive, 14 = stays, 18 = retired ADR, 10 = audit gate,
— = not mentioned). **vs ADR** = AGREE / ADD (addition) / DISAGREE.

### 2.1 `docs/` top level

| File | What it is | Decisions, specs, plans in it | Consistent with the current direction? | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|---|
| `docs/README.md` | Map of current vs historical docs, written before ADR-0013 | "When two documents disagree, the one higher on this page wins"; "They move to `docs/archive/` in the same change that moves the V1-only code to `src/fanopt/v1/`" | No. Lists `locks_index.md` and ADR-0003 as binding reference; says `v1/` package; lists `v2_w1` as current without the `J_fan` caveat; "adr/0004 … 0012 … Decisions for V1 and V1.1" | order step 2 (updated) | KEEP-EDIT (full rewrite, §4.1) | AGREE |
| `docs/V2_plan.md` | V2 roadmap of 2026-11-24/25 | Decisions D1–D9, workstreams W0–W9, V1 ledger as training data, hypothesis H1 | No. Workstreams, V1 data as an asset, wrist-pivot fixes to the V1 CFD, mass as objective are all superseded or open | 13 (after `docs/roadmap.md` is accepted) | ARCHIVE | AGREE |
| `docs/V2_backlog.md` | Deferred V2 ideas | "the toolchain and the V1 *result* are sound (the campaign optimized a **validated** signed-rectification signal, not noise)" | No. That claim is refuted by review Finding 1; V1.5 TO items assume the compliance objective | 13 (with `V2_plan.md`) | ARCHIVE | AGREE |
| `docs/audit_2026-08_toolchain_and_approach.md` | August 2026 retrospective | "the campaign found a real, non-obvious optimum on a *validated* metric" | No. Refuted by Finding 1 | 13 | ARCHIVE | AGREE |
| `docs/blade_architecture_redesign.md` | ADR-0003 long form (aero-first solid blade) | "This is ADR-0003, ACCEPTED — the current blade geometry" | No. V2 blade architecture is open | 13 (and 18 retires ADR-0003) | ARCHIVE | AGREE |
| `docs/effective_spec.md` | Human mirror of the YAML spec | "all production code, CI tests, SU2 templates, and Phase-N launch scripts read from `effective_spec.yaml`" | No. Stale against the code; the enforcing test it names does not exist | 13 | ARCHIVE | AGREE |
| `docs/effective_spec.yaml` | "Single source of truth" spec, schema v3 | 200 mm / pie-slice values with an ADR-0005 override banner; mass cap, Mach, Reynolds | No (same) | 13 | ARCHIVE | AGREE |
| `docs/locks_index.md` | Lock-to-consumer index for V1 | Locked constants C12, H16, §9.4.1 MACH = 1e-9 | No. Locks describe removed code; simulation regime is open | 13 | ARCHIVE | AGREE |
| `docs/phase_checklist.md` | V1 phase to-do tracker | Phase 0–6 gates; "The plan is the spec" | No | 13 | ARCHIVE | AGREE |
| `docs/plan_R11.md` | R11 plan (ADR-0001); near-copy of `report-final.md` (107 differing lines) | "## 0. Locked Decisions … do not re-litigate" | No | 13 | ARCHIVE | AGREE |
| `docs/plan_v1_slim_latest.md` | V1-slim plan (ADR-0002) | 2D-slice optimization, zoned TO + ASO | No (already bannered invalid) | 13 | ARCHIVE | AGREE |
| `docs/print_guide.md` | How the V1 and V1.1 print files are built, sliced, assembled | Slicer settings; detent sizes; "Seam strips are fitted after printing … glued with the fan held at 144°"; rebuild commands | Partly. Print facts are measured and right. Stale: "best wind" label, W0/`V2_plan.md` references, glued strip as a step, V1.5 plan, rebuild commands for a deleted script | 14 (until V1.1 is printed) | KEEP-EDIT (§4.4) | AGREE |
| `docs/proposed_plan_edits_0_6d.md` | Draft plan edits for spike 0.6d | "`data/spike_0_6d/PASS` required alongside `data/spike_0_6c/PASS`" | No. Both passes are withdrawn | 13 | ARCHIVE | AGREE |
| `docs/report-final.md` | The V1 plan (ADR-0001), 513 kB | Locked decisions of V1 | No | 13 | ARCHIVE | AGREE |
| `docs/report-summary.md` | Executive summary of R11 | 4-layer hybrid panel, V-unit blades | No | 13 | ARCHIVE | AGREE |
| `docs/retired_phrases.yaml` | Regex catalogue for the audit gate | "Consumed by `tests/test_audit/test_no_stale_architecture_refs.py`" | No. Gate is retired | 10 | ARCHIVE | AGREE |
| `docs/review_process.md` | Rules of the R11 adversarial review rounds | "Stopping rule (Round-9 lock)" | No. Replaced by `CLAUDE.md` §7.2/§7.4 | 13 | ARCHIVE | AGREE |
| `docs/spike_0_2_protocol.md` | Torsion-pendulum inertia protocol | Pass criteria for a V1 spike (deferred to V2, never run) | No. Replaced by evening-facts T4 (flap-wise pendulum) | 13 | ARCHIVE | AGREE |
| `docs/spike_0_3_protocol.md` | Baseline anemometer + IMU protocol | "V1 STATUS: DEFERRED TO V2" | No. Replaced by evening-facts T1–T7 | 13 | ARCHIVE | AGREE |
| `docs/spike_0_4_protocol.md` | Click-feature tolerance protocol | H6 force-balance pass | No (click architecture retired) | 13 | ARCHIVE | AGREE |
| `docs/spike_0_5_protocol.md` | Fabrication-noise floor protocol | `--out data/spike_0_5/results.json` | V1 spike; see addition A8 (its script is kept) | 13 | ARCHIVE | AGREE |
| `docs/spike_0_6_protocol.md` | Colab compute-budget probe | Pass criteria per strand | No | 13 | ARCHIVE | AGREE |
| `docs/spike_0_6c_protocol.md` | Tier-1 unsteady config sanity | Gate for Phase 4 launch | No. Pass withdrawn | 13 | ARCHIVE | AGREE |
| `docs/spike_0_6d_protocol.md` | Added-mass consistency gate | "Phase 4 launch — `data/spike_0_6d/PASS` required" | No. Pass withdrawn (factor 1.1e12 recorded as advisory) | 13 | ARCHIVE | AGREE |
| `docs/spike_0_7a_protocol.md` | Generative-geometry sanity | Pass criterion | No (old plano-convex generator) | 13 | ARCHIVE | AGREE |
| `docs/spike_0_7b_protocol.md` | BO scaling sanity | Three gates | No | 13 | ARCHIVE | AGREE |
| `docs/spike_0_7c_protocol.md` | Sobol-vs-BO comparison | Pass criteria | No | 13 | ARCHIVE | AGREE |

### 2.2 `docs/adr/`

| File | What it is | Decisions in it | Consistent? | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|---|
| `0000-template.md` | ADR template | Lists the five statuses and `docs/adr/retired/` already | Yes | 18 (must list five statuses: done) | KEEP | AGREE |
| `0004-optimization-3d-objective-redo.md` | 3D objective redo | "Accepted — **CURRENT** (governs the optimization approach)"; signed `CFz` as wind | No. Objective open; its coarse-vs-fine check compared one mesh with itself | 18 | RETIRE-ADR | AGREE |
| `0005-trapezoid-blade-geometry-redesign.md` | Trapezoid blade | 12 blades, 220 mm, 13.3°, root = boss diameter | No. Blade count, length, outline open | 18 | RETIRE-ADR | AGREE |
| `0006-unsteady-cfd-regime-incompressible.md` | Proposed switch to incompressible | "confirmed the *metric* and *result* are sound"; "Re-validate ranking correlation … against the compressible campaign" | No. Rests on the V1 campaign as the reference | 18 preamble (Rejected) | RETIRE-ADR (status Rejected, to `retired/`) | AGREE |
| `0007-phase2-per-design-3d-blade-to.md` | Per-design 3D SIMP | Compliance objective, frozen 0.5 mm skin, volume fraction | No. Structure step is now inertia and held weight under a cap, infill and walls as variables | 18 | RETIRE-ADR | AGREE |
| `0008-flex-blind-aero-ranking.md` | Known-limitation record | "Fidelity gap, not a wrong-objective error" | No. Finding 1 says the ranking itself is not wind | 18 | RETIRE-ADR | AGREE |
| `0009-v1-1-tail-below-the-pivot.md` | V1.1 tail | "Extend each blade below the pin with a flat tail"; section "Why the V1 optimization results still apply" | Decision fits (comfort test). Body claims the V1 CFD selected real aerodynamics and relates to rejected ADR-0011; frozen, cannot be edited | 18 (not yet retired) | KEEP | AGREE, with A1 |
| `0010-v1-1-open-stop-and-seam-seal.md` | V1.1 open stop and seam seal | "An in-plane open stop: the half-pitch seam strip … Glued with the fan set to 144°" | Conflicts with the tiers: a glued strip is Tier 3 and `CLAUDE.md` §9 forbids adding a non-printed part while a printed alternative is untested. The review says "Do not adopt the film strip as the design until the printed coupons have been tried" | 18 (not yet retired) | KEEP | AGREE, with A1 |
| `0011-v1-1-reference-fan-and-v1-data-in-v2.md` | Rejected: V1.1 as V2 reference, V1 data policy | "The V1 CFD campaign is unchanged and still valid for what it models" | No (already Rejected) | 18 (rejected files move) | RETIRE-ADR (stays Rejected, to `retired/`) | AGREE |
| `0012-v1-1-settled-tail-and-detent.md` | V1.1 settled: 22 mm tail, detent unchanged | "The seam strip sets the open angle, not the detent" | Tail fits. The strip-as-stop part has the same Tier-3 conflict; its "Code:" lines name files ADR-0013 deletes | 18 (not yet retired) | KEEP | AGREE, with A1 |
| `0013-v1-retirement-lists.md` | File lists for ADR-0013 | Keep / fix / extract / remove lists | Yes | — (self) | KEEP | AGREE |
| `0013-v1-retirement.md` | The retirement decision | 18 decisions | Yes. Status still Proposed; decision 14 ("`docs/adr/` (all ADRs, as the record)" stays) reads against decision 18 (retired files move to `retired/`) | — (self) | KEEP-EDIT (status line only) | AGREE |
| `README.md` | ADR index | "CURRENT decision, by topic — read these … If two docs seem to conflict, the table above wins" | No. The table names ADR-0004, ADR-0003, ADR-0007, `locks_index.md` ("unchanged by the pivot"), MACH = 1e-9, `phase_0_signoff.md` and W0–W9 as current | 18 and order step 2 (index updated) | KEEP-EDIT (§4.2) | AGREE |

### 2.3 `docs/followups/`, `docs/history/`, `docs/reviews/`

| File | What it is | Consistent? | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|
| `followups/followup-1.md` | Operator brief for R3 (Fusion licence, ML mandatory) | History | 13 | ARCHIVE | AGREE |
| `followups/followup-2.md` | Operator brief for R5 (easiest path, folding fan) | History | 13 | ARCHIVE | AGREE |
| `history/report-draft.md` | R6 draft; **byte-identical to `report-v7.md`** (`cmp` clean, 91,650 bytes) | Duplicate | 13 | DELETE | DISAGREE (D3) |
| `history/report-v1.md` | First plan (hand fan, not folding) | History | 13 | ARCHIVE | AGREE |
| `history/report-v2.md` | R1 | History | 13 | ARCHIVE | AGREE |
| `history/report-v3.md` | R2 | History | 13 | ARCHIVE | AGREE |
| `history/report-v4.md` | R3 | History | 13 | ARCHIVE | AGREE |
| `history/report-v5.md` | R4 | History | 13 | ARCHIVE | AGREE |
| `history/report-v6.md` | R5 (folding fan as sole target) | History | 13 | ARCHIVE | AGREE |
| `history/report-v7.md` | R6 | History | 13 | ARCHIVE | AGREE |
| `reviews/review-round-1.md` | Challenger review of the first plan | History | 13 | ARCHIVE | AGREE |
| `reviews/review-round-2.md` | Round 2 | History | 13 | ARCHIVE | AGREE |
| `reviews/review-round-3.md` | Round 3 | History | 13 | ARCHIVE | AGREE |
| `reviews/review-followup1-round-1.md` | Review of R3 | History | 13 | ARCHIVE | AGREE |
| `reviews/review-followup1-round-2.md` | Review of R4 | History | 13 | ARCHIVE | AGREE |
| `reviews/review-followup2-round-1.md` | Review of R5 | History | 13 | ARCHIVE | AGREE |
| `reviews/review-followup2-round-2.md` | Review of R6 | History | 13 | ARCHIVE | AGREE |

### 2.4 `docs/images/`, `docs/models/`

| File | What it is | Consistent? | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|
| `images/fan_deployed.png` | Render of the open 12-blade V1 fan; used by root `README.md:7` | A V1 picture; fine once the README captions it as V1 | 14 | KEEP | AGREE |
| `images/fan_folded.png` | Render of the folded V1 stack; `README.md:9` | Same | 14 | KEEP | AGREE |
| `images/v1_blades.png` | Render of blades 00/02/03 from the old `_ribadd` files; `README.md:44`, `print_guide.md:6` | `print_guide.md:11` already says it predates the rebuild; archive it with the print guide | 14 | KEEP | AGREE |
| `images/print_checks/ribtip_check.png` | Debug plot of the August rib-add step ("TIP restored?") | Referenced by nothing in the repo; documents the step that produced the unprintable `_ribadd` files | 14 | DELETE | DISAGREE (D2) |
| `images/print_checks/tip_xsec.png` | Same family | Same | 14 | DELETE | DISAGREE (D2) |
| `models/blade_00_final_preview.stl` | 7.5 MB preview mesh | `print_guide.md:8-12`: the `_ribadd` files "are a ~0.25 mm skin, not the designed blade" and these previews "were made from the old files". Named "final". Only references: `print_guide.md:11`, `docs/README.md:54` | 14 (Open: archive once V1.1 is printed) | DELETE | DISAGREE (D1) |
| `models/blade_02_final_preview.stl` | Same | Same | 14 | DELETE | DISAGREE (D1) |
| `models/blade_03_final_preview.stl` | Same | Same | 14 | DELETE | DISAGREE (D1) |

### 2.5 `docs/phase_logs/`

| File | What it is | Decisions / results | Consistent? | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|---|
| `phase_0_signoff.md` | V1/V2 scope decision of 2026-05-13 | "**V1 is a sim-only + qualitative-feel project.** Hardware-instrumented measurement … is deferred to V2" | No. Opposite of measurement-before-change | 13 | ARCHIVE | AGREE |
| `phase_1_smoke.md` | CadQuery generator smoke run | Old generator timings | No (generator removed) | 13 | ARCHIVE | AGREE |
| `spike_0_1.md` | Fusion headless spike log | Pass criterion | No | 13 | ARCHIVE | AGREE |
| `spike_0_2.md` | Torsion pendulum log | Not run | No | 13 | ARCHIVE | AGREE |
| `spike_0_3.md` | Baseline measurement log | Not run | No | 13 | ARCHIVE | AGREE |
| `spike_0_4.md` | Click-feature log | H6 pass | No | 13 | ARCHIVE | AGREE |
| `spike_0_5.md` | Fabrication-noise log | Pass criterion | No | 13 | ARCHIVE | AGREE |
| `spike_0_6.md` | Compute probe log | — | No | 13 | ARCHIVE | AGREE |
| `spike_0_6c.md` | Tier-1 config benchmark log | "Phase 4 launch is gated on …" | No. Pass withdrawn | 13 | ARCHIVE | AGREE |
| `spike_0_6d.md` | 0.6d findings log | "**Status:** Not started" while `data/spike_0_6d/PASS` exists | No. Log never filled; pass withdrawn | 13 | ARCHIVE | AGREE |
| `spike_0_7a.md` | Generator sanity log | — | No | 13 | ARCHIVE | AGREE |
| `spike_0_7b.md` | BO scaling log | — | No | 13 | ARCHIVE | AGREE |
| `spike_0_7c.md` | Sobol-vs-BO log | — | No | 13 | ARCHIVE | AGREE |
| `v2_w0_ground_truth.md` | Physical measurements of fan 00 and the store fans | 212 g; 3.0–3.8 m/s; 146° open; 5 mm tip lift; "The fix goes into V1.1 (ADR-0010)" | Data is current and is where the three spikes record results. Header and three statements are stale | 14 | KEEP-EDIT (§4.5) | AGREE |
| `v2_w1_inertial_effort.md` | Slicer-fitted mass model, and a re-rank of the V1 campaign by `J_fan` ÷ inertial work | "Ranking by wind ÷ inertial effort is almost the same as ranking by wind … The first half of hypothesis H1 (V2 plan §3a) holds on V1 data" | Mass model: yes (checked against the 212 g weighing). Re-rank: no. It treats `J_fan` as wind, uses ±40° at 2 Hz and a 50 mm wrist offset (all open), and its two scripts are deleted | 14 | KEEP-EDIT (§4.6) | AGREE on staying; ADD a withdrawal note (A2) |

### 2.6 `docs/research/architecture_review_2026-12-18/`

Dated research; each sub-report says "nothing here is a decision". Sub-reports are evidence as of their
date and should not be rewritten. The README is the entry point and carries the corrections.

| File | What it is | Stale content | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|
| `README.md` | Synthesis, findings, roadmap R0–R5, operator's answers | See §4.7 (five statements, including one that contradicts ADR-0011's status) | 14 | KEEP-EDIT | AGREE |
| `1_decision_audit.md` | Round 1: original decisions and their evidence | Cites archived docs by old path; calls ADR-0011 proposed | 14 | KEEP | AGREE |
| `2_fan_physics.md` | Round 1: published science | None found | 14 | KEEP | AGREE |
| `3_architecture_candidates.md` | Round 1: twelve architectures | Ranking superseded (the README says so); film, glue and magnets treated as freely available | 14 | KEEP | AGREE |
| `4_simulation_ml_roadmap.md` | Round 1: simulation cost, ML, gates | Architecture A is "rigid shaped blades, film-sealed seams"; superseded by 16 | 14 | KEEP | AGREE |
| `5_measurement_rig.md` | Round 1: hand protocol, swing rig | None found | 14 | KEEP | AGREE |
| `6_challenge_architecture.md` | Round 1 adversarial | Leaned on weight (README says so) | 14 | KEEP | AGREE |
| `7_challenge_roadmap.md` | Round 1 adversarial: staging G0–G5 | "V1.1 as objective check" superseded by 16 | 14 | KEEP | AGREE |
| `8_verification.md` | Round 1: re-derived numbers | None found | 14 | KEEP | AGREE |
| `9_vision_from_v1_plans.md` | Round 2: goals as written in the V1 plans | Cites archived docs by old path | 14 | KEEP | AGREE |
| `10_vision_from_current_docs.md` | Round 2: the same from then-current docs | 22 references to `V2_plan.md`, W0–W9 throughout; a reconstruction of documents now archived | 14 | KEEP | AGREE |
| `11_printed_seal_stop_hold.md` | Round 2: printed seal, stop, hold | Corrected by 15 (README says to use 15) | 14 | KEEP | AGREE |
| `12_printed_architectures.md` | Round 2: printed architectures by tier | Corrected by 15 | 14 | KEEP | AGREE |
| `13_objective_definition.md` | Round 2: what the objective should mean | Corrected by 14 | 14 | KEEP | AGREE |
| `14_challenge_simulation_objective.md` | Round 2 adversarial: V1 simulation | Source of Finding 1 | 14 | KEEP | AGREE |
| `15_challenge_printed_design.md` | Round 2 adversarial: printed design; coupon pass/fail criteria | Cited by `spikes/2026-12-print-coupons/README.md` | 14 | KEEP | AGREE |
| `16_challenge_roadmap_round2.md` | Round 2 adversarial: roadmap, spike list | Source of R0–R5 | 14 | KEEP | AGREE |

### 2.7 `docs/research/seam_options_2026-11-29/`

| File | What it is | Stale content | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|
| `README.md` | Entry point; "None of this is a decision" | Frames a glued seam strip and magnets as the candidate design for V1.1; no mention that these are Tier 3 | 14 | KEEP-EDIT (§4.9) | AGREE, with A3 |
| `1_prior_art.md` | Prior art for stop, seal, tie | Non-printed options throughout | 14 | KEEP | AGREE |
| `2_brainstorm.md` | 18 concepts, beam-model numbers | Magnets, strips; ±40°, 2 Hz, 50 mm wrist assumed | 14 | KEEP | AGREE |
| `3_challenge.md` | Adversarial review against the printed STL | Measurements of the printed blade are still valid | 14 | KEEP | AGREE |
| `4_half_pitch_strip.md` | The glued half-pitch strip; referenced by accepted ADR-0010 and `print_guide.md:115` | "not built or tested yet" | 14 | KEEP | AGREE |

### 2.8 `docs/research/v1_code_vetting_2026-12-18/`

| File | What it is | Stale content | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|
| `README.md` | The vetting ledger (`CLAUDE.md` §7.6) | 13 rows and the work order say "move to `fanopt/v1/`"; several actions and counts disagree with ADR-0013 (§4.8) | 14, 17 (rows marked removed) | KEEP-EDIT | AGREE |
| `1_cfd.md` | Simulation-layer report | 7 lines propose `fanopt/v1/` | 14 | KEEP | AGREE |
| `2_bo.md` | Optimization-layer report | 22 lines propose `fanopt/v1/`; names a session scratchpad path that no longer exists | 14 | KEEP | AGREE |
| `3_topopt.md` | Structure-layer report | 4 lines propose `fanopt/v1/` | 14 | KEEP | AGREE |
| `4_geometry_print.md` | Geometry and print report | 8 lines propose `fanopt/v1/` | 14 | KEEP | AGREE |
| `5_physical_utils.md` | Physical and utilities report | 12 lines propose `fanopt/v1/`; scratch scripts under `/tmp/vet/` | 14 | KEEP | AGREE |
| `6_tests_scripts_crosscutting.md` | Tests, scripts, notebooks, cross-cutting | 30 references to `locks_index.md`, 25 to `report-final.md`/`plan_R11.md` at old paths | 14 | KEEP | AGREE |

### 2.9 Outside `docs/`

| File or folder | What it is | Decisions / claims | Consistent? | Dec. | Verdict | vs ADR |
|---|---|---|---|---|---|---|
| `README.md` (root) | Project front page | Pipeline section, six numbered steps in the present tense | No. See §4.3 | — | KEEP-EDIT | ADD (A4) |
| `CLAUDE.md` | Binding rules | — | Mostly; see §6 | 17 | KEEP-EDIT | AGREE |
| `data/campaign_trapezoid/README.md` | Description of the V1 campaign ledger | "copied here … so the V2 training data is version-controlled"; "`mass_kg` (solid blade at the searched thickness, PETG)" | No. See §4.10 | 12 | KEEP-EDIT | AGREE |
| `data/campaign_trapezoid/*.jsonl` | 838 campaign rows | — | Record, not wind data | 12 | KEEP | AGREE |
| `data/spike_0_6c/` (4 files) | PASS markers and results | "PASS" | Withdrawn | 11 | ARCHIVE to `docs/archive/v1_data/` | AGREE |
| `data/spike_0_6d/` (4 files) | PASS markers and results | `overall_passed: true` with `closed_form_factor_f1 = 1.11e12` | Withdrawn | 11 | ARCHIVE to `docs/archive/v1_data/` | AGREE |
| `data/phase3_sweep/correlation.json` | Result of the retired 2D steady-vs-unsteady correlation gate (6 designs) | `"passed": true`; `unsteady_rms` values of 4e13 (the same unphysical scale as the campaign) | No. A recorded pass from the same faulty simulation and a chain ADR-0004 already discarded; its only writers (`run_phase3_correlation.py`, the notebook) are deleted | — | ARCHIVE to `docs/archive/v1_data/` | ADD (A5) |
| `data/stage4_to/` (3 files) | Stage-4 TO summaries, 8 designs | `volfrac`, tip deflection, stress per design | V1 record. Produced by a driver the ledger marks `defect` (inertial load held at full-solid mass; a screen that could not be passed). The printed blades came from it | — | KEEP, labelled | ADD (A6) |
| `data/v2_w1/print_mass_calibration.json` | Slicer-fitted mass model parameters | 2.01 mm solid shell, 10 % core | Yes, checked against the scale | — | KEEP | ADD (A6: label) |
| `data/v2_w1/v1_inertial_effort.csv`, `…_summary.json` | Per-design `j_fan`, inertia, `j_fan_per_push_work` | Column `j_fan_per_push_work` reads as wind per effort | No as wind data; inertia columns are sound arithmetic under an assumed stroke | — | KEEP, labelled "not wind data" | ADD (A6) |
| `spikes/README.md` | Spike rules | Mirrors `CLAUDE.md` §7.5 | Yes | 14 | KEEP | AGREE |
| `spikes/2026-12-evening-facts/README.md` | Eight no-print physical tests T1–T8 with blank predictions | "Record results in `docs/phase_logs/v2_w0_ground_truth.md`" | Yes | 14 | KEEP | AGREE |
| `spikes/2026-12-print-coupons/README.md` | Coupons C1–C6 | "Kill Tier 2: TPU will not print cleanly after two attempts, or coupon A fails under 5 N" | Yes | 14 | KEEP | AGREE |
| `spikes/2026-12-solver-go-no-go/README.md` | Solver spike S13 | Go / no-go criteria | Yes. Depends on an untracked mesh (`data/stage2_probe/flat_coarse/blade.su2`), which it says | 14 | KEEP | AGREE |
| `pyproject.toml` | Packaging metadata | `description = "… designed by Bayesian optimization over 3D CFD plus per-blade topology optimization"`; `"Plan (R11)" = "docs/plan_R11.md"` | No. See §4.11 | — | KEEP-EDIT | ADD (A7) |
| `environment.yml` | Conda environment | Lists `fenics-dolfinx`, `mpi4py`, `petsc4py`, `jupyterlab` | Stale. The ledger says "`environment.yml` is not what runs" | — | KEEP-EDIT | ADD (A7) |

Seen while sweeping, outside the brief's file list, and not named anywhere in ADR-0013:
`configs/fusion/` (`README.md` for V1 Spike 0.1, `fan_script.py`, manifest, example params; it cites
`docs/plan_R11.md` and `scripts/run_spike_0_1.py`) and `notebooks/README.md` (headed "V1 pipeline
(current, in run order)"; presumably goes with the 22 notebooks under decision 9, but the lists file
does not name it).

## 3. Additions and disagreements with ADR-0013

### Disagreements

- **D1. `docs/models/` (3 STL files, 22.5 MB): DELETE, not stay.** They are previews of the `_ribadd`
  meshes that `print_guide.md:8-12` tells the reader never to print because they are "a ~0.25 mm skin,
  not the designed blade". They are named `*_final_preview`. Nothing links to them but that warning and
  `docs/README.md:54`. `v1-final` preserves them. Keeping wrong geometry labelled "final" beside current
  documents is what the operator's instruction rules out. ADR-0013 lists this under Open; this settles it
  now and needs `print_guide.md:11` edited.
- **D2. `docs/images/print_checks/` (2 PNG): DELETE, not stay.** Unreferenced debug plots of the same
  rib-add step. No caption, no document points at them.
- **D3. `docs/history/report-draft.md`: DELETE, not archive.** Byte-identical to `report-v7.md`. Two
  archived reviews name `report-draft.md` as the file they reviewed (at earlier revisions, R5 and R6);
  one line in `docs/archive/README.md` ("`report-draft.md` was the working name; its last state is
  `report-v7.md`") covers that. Low stakes; archive both if the operator prefers names kept.
- **D4. The vetting ledger and ADR-0013 disagree about which modules are verified** (two staying
  documents contradict each other). ADR-0013 decision 2 says only what the ledger marks verified stays,
  and decision 3 keeps nine modules "as they are". The ledger marks four of those nine `V1-bound`, not
  verified: `topopt/fea.py` (ledger line 100), `topopt/simp.py` (105), `geometry/bambu_3mf.py` (116),
  `geometry/print_plate.py` (117). It marks `geometry/blade_tail.py` `verified` / "Reuse" (114), and
  ADR-0013 removes it. `CLAUDE.md` §9 says "Don't build on a V1 module that the vetting ledger has not
  marked verified". Either the ledger rows are re-labelled in the execution change with the check that
  justifies it, or new code may not import those four. This is a content question for the operator, not
  a path fix.
- **D5. ADR-0013 removes things the ledger says to keep or lift, with no extraction listed:**
  `find_su2` / `run_su2` from `cfd/phase3.py` (ledger 74); the closed form and projection in
  `cfd/spike_0_6d.py` (70); the cycle-averaging arithmetic in `cfd/j_fan.py` (66); the batch, resume and
  durable-write plumbing of `topopt/blade_topopt.py` (104); the `compute_*` inertia functions of
  `geometry/fan_assembly.py` (124); the solid build in `geometry/blade_cad.py` (120). The ledger also
  says scripts "keep 8" (145) and notebooks "keep 2" (146); ADR-0013 keeps 4 and 0. ADR-0013 may be
  right (the tag preserves everything), but the ledger rows must then say "removed; at `v1-final`"
  rather than "keep", or the two documents give opposite instructions.

### Additions

- **A1. ADR-0009, 0010 and 0012 need a scope line in the index.** They stay Accepted, which is right
  while the V1.1 comfort test is pending. But the index would then list "glue a film strip as the open
  stop and seal" as a decision in force, against the tier order and `CLAUDE.md` §9, and ADR-0009 argues
  from the V1 CFD being a valid selector. Their bodies are frozen. The index entry for the three should
  say: in force for the V1.1 comfort-test fan only; not a V2 design decision; the strip is the Tier-3
  last rung and is not fitted before coupons C1–C6 are tried; the fan cannot be rebuilt from `main`
  (print files exist in `print_ready/`; code at `v1-final`); retired when the test is logged.
- **A2. `v2_w1_inertial_effort.md` needs a dated withdrawal note** for its re-ranking result (§4.6).
  `docs/README.md` currently lists it as current without qualification.
- **A3. `seam_options_2026-11-29/` should be named in ADR-0013's Open list** next to `print_guide.md`:
  archive it when ADR-0010 and ADR-0012 are retired. Until then ADR-0010 (accepted) and
  `print_guide.md:115` point at it by path, so it stays.
- **A4. Root `README.md` is not named in ADR-0013.** It needs the pipeline rewritten as history and
  three dead links fixed (§4.3). After the removal, `pytest` in its Quick start still works, but the
  claim that CFD and TO "runs live in `notebooks/`" does not.
- **A5. `data/phase3_sweep/correlation.json` should go to `docs/archive/v1_data/`** with the two spike
  folders: it is a recorded `"passed": true` from the same simulation, for a chain already discarded.
  `.gitignore:57-59` carries its exception lines and needs the same clean-up as lines 47-53.
- **A6. `data/` needs one `data/README.md`** saying what each remaining folder is: `campaign_trapezoid/`
  (V1 record, not wind data), `stage4_to/` (V1 structural record from a defective driver),
  `v2_w1/` (mass calibration: checked; effort re-rank: not wind data). Today only the campaign has a
  README, and it describes `stage4_to/` in passing.
- **A7. `pyproject.toml` and `environment.yml`** (§4.11).
- **A8. `scripts/run_spike_0_5.py` is kept (decision 8) while its protocol and log are archived
  (decision 13).** Its docstring and `--help` will point at archived documents. Either keep a short
  usage note in the script, or say in the archive README where its protocol went.
- **A9. `scripts/gen_benchmark_meshes.py` is kept and references `data/spike_0_6c` and
  `data/spike_0_6d`,** which decision 11 moves. Decision 8 covers its test ("stops writing into
  `data/`"); the script's own default paths need the same check.

## 4. Exact stale statements in each KEEP-EDIT file

### 4.1 `docs/README.md` (rewrite)

- L8-17 "Current" table: add `docs/roadmap.md` and `docs/archive/README.md`; qualify `v2_w1` (§4.6).
- L19-24 "Being revised": remove once `V2_plan.md` and `V2_backlog.md` are archived.
- L26-35 "Reference for the V1 / V1.1 fan … They bind code that builds or analyses that fan": remove.
  `locks_index.md` and `blade_architecture_redesign.md` are archived; no such code is on `main`.
  Replace with a short "V1.1 comfort-test fan" group: ADR-0009/0010/0012, `print_guide.md`,
  `seam_options_2026-11-29/`.
- L37-54 "V1 history": replace with one line pointing at `docs/archive/README.md`. L40-41 ("in the same
  change that moves the V1-only code to `src/fanopt/v1/`") is contradicted by decision 1.
- L54 `models/`, `images/`: update per D1/D2.

### 4.2 `docs/adr/README.md`

- L3-6 "read the CURRENT decision for each topic below": the table that follows is wrong in 7 of 9 rows.
- L13-14 "move to `retired/` when ADR-0013 is carried out" → "live in `retired/`".
- L33 Optimization approach = ADR-0004 → open (objective ADR to come); ADR-0004 retired.
- L34 Blade geometry = ADR-0003 → open (architecture ADR to come).
- L35 Phase-2 structural TO = ADR-0007 → open; direction: minimum swing inertia and held weight under a
  mass cap, infill and walls as variables.
- L36 "V1.1 physical fan (… reference for V2)": drop "reference for V2"; add the scope line of A1.
- L37 "Locked constants … unchanged by the pivot → `../locks_index.md`": remove. No locks in force for V2.
- L38 "Unsteady CFD regime: **MACH=1e-9 compressible**": remove; ADR-0006 rejected; regime open.
- L39 "Product scope / V1↔V2 split: unchanged → `phase_0_signoff.md`": remove; scope is `CLAUDE.md` §1.
- L40 "V2 roadmap: decisions D1–D9, workstreams W0–W9 → `V2_plan.md`" → `docs/roadmap.md` (R0–R5).
- L41 "V2 / deferred ideas → `V2_backlog.md`": remove.
- L43 "If two docs seem to conflict, the table above wins": keep only after the table is corrected.
- L52 ADR-0013 "Status: PROPOSED" → Accepted.
- L79-113 ledger entries for ADR-0008, 0007, 0006, 0004, 0003, 0002, 0001: statuses "ACCEPTED —
  CURRENT", "ACCEPTED", "PROPOSED (V2)", "SUPERSEDED IN PART" → "Retired by ADR-0013" (0006: Rejected);
  move them to a separate "Retired, rejected and superseded" group with `retired/` and `../archive/`
  links. ADR-0003's entry says "Geometry is trustworthy"; ADR-0001's has an editorial aside. Both go.
- The index is not an ADR, so it may be rewritten freely.

### 4.3 Root `README.md`

- L3-4 "Bayesian optimization over 3D unsteady CFD picks the blade shape, then 3D topology optimization
  hollows each winning blade": V1 method stated as the project's method. Replace with the vision
  (`CLAUDE.md` §1.1).
- L12-19 "## Pipeline", six steps in the present tense: retitle "What V1 built (history; code at tag
  `v1-final`)". L15 "objective `J_fan` = cycle-mean thrust" is the signed-`J_fan`-as-wind claim. L14
  "33-parameter codec … 12 blades … ≤ 90 mm stack" and L16 "wind ↑, mass ↓, deflection ↓" are V1 locks.
- L25-27 "The print files are generated into `print_ready/` by `scripts/build_print_blades.py`": the
  script is deleted. Say "were generated … (script at `v1-final`)".
- L33-34 "The pipeline above describes what was built; its simulation step is being rebuilt": every
  step is removed from `main`, not only the simulation.
- L40 "the [V2 plan](docs/V2_plan.md) is being revised" → `docs/roadmap.md`.
- L54 "CFD and topology-optimization runs live in [`notebooks/`](notebooks/README.md) (Colab)": no
  notebooks remain. Add that `main` cannot build a blade or run a simulation (ADR-0013 Consequences).

### 4.4 `docs/print_guide.md`

- Add a header: applies to the V1 and V1.1 fans; rebuild commands need `git checkout v1-final`.
- L11 link to `docs/models/`: remove if D1 is accepted.
- L17, L167, L326-331 `scripts/build_print_blades.py`: deleted from `main`.
- L25 role "**best wind**" for blade 00: the V1 ranking is not wind data. Say "highest V1 `J_fan`
  (not a wind ranking)".
- L72 "for the W0 test in `V2_plan.md`" → the flip test and flat-versus-shaped comparison (evening-facts
  T6; review spike S6).
- L74 "check whether the curve is what the simulation says makes the wind": keep the intent, drop the
  deference to the simulation.
- L98 "the effort side of the V2 objective uses them": the objective is open.
- L115-116 "Seam strips are fitted after printing … glued with the fan held at 144°": stated as a build
  step. Mark as the Tier-3 last rung under ADR-0010, not fitted before coupons C1–C6 are tried.
- L146 `schema.py`, L244 `src/fanopt/geometry/blade_detent.py`: deleted.
- L245 "13.3° × 6 mm boss": V1 pitch; fine as history once the header is there.
- L301-307 "V1.5 fix: re-run TO with a stiffness objective + buckling constraint (`V2_backlog.md`)" and
  "fixed in V1.5 (`V2_backlog.md`)": there is no V1.5 plan; the backlog is archived. L304 cites
  ADR-0008, which is retired.
- L316, L351 `make_bambu_template.py`, `make_print_plate.py`: kept by decision 8, still valid.

### 4.5 `docs/phase_logs/v2_w0_ground_truth.md`

Keep the file name: three spike READMEs, ADR-0009 (accepted) and nine research reports point at it.

- L1 "# V2 W0 — V1 ground truth": W0 is a retired workstream label. Retitle the heading only.
- L3 "`docs/V2_plan.md` W0: the printed fans measured, so the simulations can be checked against them".
- L16-18 "so the slicer-fitted mass model of W1 … holds for blade 00 … the thickness series will check
  it": W1 label; the thickness series is not in the current spike list.
- L97 "The fix goes into V1.1 (ADR-0010)": ADR-0012 superseded that fix (detent unchanged). Add a dated
  correction line below it; do not rewrite the dated entry.
- L99-108 "## 5. Still to measure": superseded by evening-facts T1–T8 (which also drop the fixed 2 Hz).
  Replace with a pointer.

### 4.6 `docs/phase_logs/v2_w1_inertial_effort.md`

Add a dated note at the top, leaving the log below it as written:

- **Stands:** §2 the mass model (RMSE 0.11 g; within 1.2 % of the weighed fan); the mass and
  centre-of-mass columns.
- **Withdrawn as evidence:** L7-11 "Ranking by wind ÷ inertial effort is almost the same as ranking by
  wind … the best design (00) unchanged … The first half of hypothesis H1 (V2 plan §3a) holds on V1
  data", and all of §4. `J_fan` is not wind (review Finding 1), so nothing about wind per effort follows.
- **Assumption, not a measurement:** L20-21 "wrist axis 50 mm behind the pin (`D_HANDLE_M`); stroke ±40°
  at 2 Hz (sinusoidal)" and §3's work per cycle. The stroke and pivot are what evening-facts T1 measures.
- L69 "under the 300 g cap and the 160 mm centre-of-mass limit": V1 locks; the cap stays a cap, the
  160 mm limit has no current home.
- L70 "(V2 plan D1)", L87 "(W2)", L3 "`docs/V2_plan.md` W1": retired labels.
- L25, L59, L103-110 `scripts/calibrate_print_mass.py`, `scripts/rerank_v1_effort.py`: deleted; reproduce
  from `v1-final`. L29 `fanopt.physical.print_effort.PrintMassModel`: the module is removed after
  extraction to `physical/mass_properties.py`; say where the model went, or that it did not survive.
- L98 "13.29°; the prints open at 13.09°": already flagged in the file; fine.

### 4.7 `docs/research/architecture_review_2026-12-18/README.md`

Add a short "Status after the review" block at the top; leave the body.

- L4-5 "It records a review, not a decision: nothing here changes `V2_plan.md` or any ADR until the
  operator decides": the operator has decided (answers at L214-233; `CLAUDE.md` §1; ADR-0013).
- L19 "**TO for minimum mass**" against L223-224 (answer 3: "minimize swing inertia and held weight
  under the weight cap") and `CLAUDE.md` §1.1. The file contradicts itself; the answer wins.
- L237 "Merge the tail code": done, and ADR-0013 then deletes it from `main`.
- L240 "**ADR-0011 stays proposed.** Its transfer check should start from Finding 1": ADR-0011 was
  rejected the same day.
- L238-239 "ADR-0010 and ADR-0012 stay as they are for now": still true; point at A1.
- L147-157 roadmap table: say it is superseded by `docs/roadmap.md` once that is accepted.
- L62 and elsewhere: `data/stage2_probe/…` is not tracked in git (the solver spike README says so).

### 4.8 `docs/research/v1_code_vetting_2026-12-18/README.md` (the ledger)

- "move to `fanopt/v1/`" or "to `fanopt/v1/`" at L65, 68, 72, 74, 77, 85, 86, 87, 88, 89, 119, 123, 137,
  138 and work-order step 4 at L200 → "removed (ADR-0013); at `v1-final`".
- Rows for the 74 removed modules: mark removed (decision 17). Rows for the 4 extracted modules: name
  the new module (`physical/mass_properties.py`, `geometry/voxel_mesh.py`, `bo/selection.py`).
- Verdict mismatches of D4: L100 `fea.py`, L105 `simp.py`, L116 `bambu_3mf.py`, L117 `print_plate.py`
  (`V1-bound` in the ledger, "kept as they are" in ADR-0013); L114 `blade_tail.py` (`verified` / "Reuse",
  removed by ADR-0013).
- Actions ADR-0013 overrides (D5): L66, 70, 71 ("Fix the one-step time offset" for `naca_benchmark.py`,
  now removed), 73 (`mesh.py` "Fix under an ADR" → "kept frozen"), 74, 104, 106, 107, 118 (`fan_pose.py`
  "Pitch and count become arguments", now removed), 120, 124, 135.
- L30 "No CI runs": CI was added in #95.
- L145 "Scripts (45): keep 8" → 4 kept. L146 "Notebooks (22): keep 2" → none kept.
- L193 group I "About 60 test files (about 920 tests)" → 69 files, about 1,170 tests (ADR-0013).
- L195-203 "Order of work this implies": steps 1, 3 and 4 are done or replaced by ADR-0013's order.
- The five area reports keep their "`fanopt/v1/`" wording (53 lines) as dated reports; one line in this
  README should say ADR-0013 decision 1 replaces it.

### 4.9 `docs/research/seam_options_2026-11-29/README.md`

- L3-4 "is the V1.1 seam strip the best way to stop, seal and tie the 11 seams of fan 00": add a note
  that every option here that adds film, glue or magnets is Tier 3 (`CLAUDE.md` §1.1), that the printed
  alternatives are coupons C1–C6, and that this folder is kept because ADR-0010 cites it and is archived
  with it.
- L37-45 "Suggested test order": items 1, 2 and 4 are now evening-facts T7, T8 and T7; item 5 (magnets)
  is Tier 3.

### 4.10 `data/campaign_trapezoid/README.md`

- Head it "V1 record — not wind data", with the three reasons (decision 12).
- L5 "so the V2 training data is version-controlled": it is not V2 training data.
- L9 "`fanopt.bo.blade_codec.decode`" and L13 "Read with `fanopt.cfd.blade_verify.load_campaign_rows`":
  both modules are removed; the rows are plain JSONL.
- L10-11 "`j_fan` (signed cycle-mean CFz, scaled coefficient — not newtons, see `docs/V2_plan.md` §1 gap
  4)": dead link; point at review Finding 1.
- L11 "`mass_kg` (solid blade at the searched thickness, PETG)" → the solid 12-blade assembly
  (decision 12; the first design's ledger mass, as copied into `data/v2_w1/v1_inertial_effort.csv`, is 0.358 kg).
- L15-17 the `stage4_to/` paragraph: move to the `data/README.md` of A6.

### 4.11 `pyproject.toml`, `environment.yml`

- `pyproject.toml` `description`: "designed by Bayesian optimization over 3D CFD plus per-blade topology
  optimization" → the V2 goal, or neutral wording.
- `[project.urls] "Plan (R11)" = "docs/plan_R11.md"`: archived, and not a URL. Remove or point at
  `docs/roadmap.md`.
- `version = "1.0.0"` with "Development Status :: 4 - Beta": after 74 of 94 modules are removed this
  over-states the package. Operator's call.
- Markers `audit: prose-vs-locks gates …` (gate retired) and `topopt: requires FEniCSx / CalculiX`
  (neither is used by the kept modules).
- Comments naming removed modules: "progress bars (phase 4 campaign + phase 5 verification)",
  "(geometry/to_stl.py, print_blade.py)", "SAASBO high-dimensional fallback" (`saasbo.py` is an empty
  stub being removed, yet `numpyro` is a dependency).
- `environment.yml`: `fenics-dolfinx`, `mpi4py`, `petsc4py` (no kept module uses them), `jupyterlab`,
  `ipykernel` (no notebooks remain). The ledger records that this file "is not what runs" and that
  CadQuery and Gmsh are in no `pyproject.toml` extra. Reconcile with whatever CI (#95) installs.

## 5. Links in staying files that will point at moved or deleted targets

Documents (move under decisions 10, 13, 18):

| File | Line | Target | Becomes |
|---|---|---|---|
| `README.md` | 40 | `docs/V2_plan.md` | `docs/roadmap.md` |
| `README.md` | 54 | `notebooks/README.md` | deleted |
| `CLAUDE.md` | 7, 55, 328 | `docs/V2_plan.md` | `docs/roadmap.md` |
| `CLAUDE.md` | 56, 325, 434 | `docs/report-final.md` | `docs/archive/report-final.md` |
| `CLAUDE.md` | 81 | `docs/locks_index.md` | `docs/archive/locks_index.md` |
| `CLAUDE.md` | 330, 410, 436 | `docs/retired_phrases.yaml` | `docs/archive/…` |
| `docs/README.md` | 23, 24, 32, 33, 40–54 | fifteen archived files | rewrite (§4.1) |
| `docs/adr/README.md` | 33, 99 | `0004-…md` | `retired/0004-…md` |
| `docs/adr/README.md` | 34, 105 | `../blade_architecture_redesign.md` | `../archive/…` |
| `docs/adr/README.md` | 35, 86 | `0007-…md` | `retired/0007-…md` |
| `docs/adr/README.md` | 37, 38, 95 | `../locks_index.md` | `../archive/…` |
| `docs/adr/README.md` | 38, 93 | `0006-…md` | `retired/0006-…md` |
| `docs/adr/README.md` | 39 | `../phase_logs/phase_0_signoff.md` | `../archive/phase_logs/…` |
| `docs/adr/README.md` | 40, 41, 84 | `../V2_plan.md`, `../V2_backlog.md` | `../roadmap.md`; `../archive/…` |
| `docs/adr/README.md` | 63, 78 | `0011-…md`, `0008-…md` | `retired/…` |
| `docs/adr/README.md` | 97 | `docs/audit_2026-08_toolchain_and_approach.md` | `docs/archive/…` |
| `docs/adr/README.md` | 108, 111 | `../plan_v1_slim_latest.md`, `../report-final.md` | `../archive/…` |
| `docs/print_guide.md` | 72 | `V2_plan.md` | archived |
| `docs/print_guide.md` | 303, 307 | `V2_backlog.md` | archived |
| `docs/print_guide.md` | 304 | ADR-0008 (by name) | `adr/retired/` |
| `docs/print_guide.md` | 11 | `models/` | deleted if D1 |
| `docs/phase_logs/v2_w0_ground_truth.md` | 3 | `docs/V2_plan.md` | archived |
| `docs/phase_logs/v2_w1_inertial_effort.md` | 3, 11, 70 | `docs/V2_plan.md` (§3a, D1) | archived |
| `docs/research/architecture_review_2026-12-18/README.md` | 5 | `V2_plan.md` | archived |
| `docs/research/v1_code_vetting_2026-12-18/README.md` | 48, 148 | `data/spike_0_6c`, `data/spike_0_6d` | `docs/archive/v1_data/` |
| `docs/research/v1_code_vetting_2026-12-18/README.md` | 150 | `docs/effective_spec.yaml` | `docs/archive/…` |
| `data/campaign_trapezoid/README.md` | 11 | `docs/V2_plan.md` §1 gap 4 | archived |
| 26 research sub-reports | many | old paths of archived docs | leave; add one line to each research README: "paths are as of 2026-12-18; moved documents are under `docs/archive/`" |

Code (deleted under decisions 6, 8, 9):

| File | Line | Target |
|---|---|---|
| `README.md` | 26 | `scripts/build_print_blades.py` |
| `docs/print_guide.md` | 17, 167, 326 | `scripts/build_print_blades.py` |
| `docs/print_guide.md` | 146, 244 | `schema.py`, `src/fanopt/geometry/blade_detent.py` |
| `docs/phase_logs/v2_w1_inertial_effort.md` | 25, 59, 103, 107 | `scripts/calibrate_print_mass.py`, `scripts/rerank_v1_effort.py` |
| `docs/phase_logs/v2_w1_inertial_effort.md` | 29 | `fanopt.physical.print_effort.PrintMassModel` |
| `data/campaign_trapezoid/README.md` | 9, 13 | `fanopt.bo.blade_codec.decode`, `fanopt.cfd.blade_verify.load_campaign_rows` |
| `docs/research/seam_options_2026-11-29/README.md` | 9 | `blade_detent.py` (also `1_prior_art.md:42`, `2_brainstorm.md:117`, `3_challenge.md:5,168`, `4_half_pitch_strip.md:50`) |
| `docs/adr/0009-…md` | 47 | `scripts/build_print_blades.py` |
| `docs/adr/0010-…md` | 59 | `blade_detent.py` |
| `docs/adr/0012-…md` | 23, 24 | `src/fanopt/geometry/blade_tail.py`, `print_blade.apply_cad_solids`, `scripts/build_print_blades.py --tail-mm 22` |

### Path-only fixes in accepted ADRs (decision 16)

**Accepted ADRs that stay in `docs/adr/` (0009, 0010, 0012): no link to a moved document.** Their only
document references are to each other, to `v2_w0_ground_truth.md`, `v2_w1_inertial_effort.md`,
`print_guide.md` and `research/seam_options_2026-11-29/`, all of which stay. They name ADR-0005 and
ADR-0011 by number, not by link. Their references to deleted code (table above) are not covered by
decision 16, which is about moved documents; they stay as written, and the index says the code is at
`v1-final`.

**Accepted ADRs that move to `docs/adr/retired/`:**

| File | Line | Link as written | Fix |
|---|---|---|---|
| `0004-…md` | 8 | `locks_index.md` | `docs/archive/locks_index.md` |
| `0004-…md` | 8 | `phase_logs/phase_0_signoff.md` | `docs/archive/phase_logs/phase_0_signoff.md` |
| `0004-…md` | 9 | `[docs/adr/README.md](README.md)` | `(../README.md)` |
| `0005-…md` | 4 | `(0009-v1-1-tail-below-the-pivot.md)` | `(../0009-v1-1-tail-below-the-pivot.md)` |
| `0005-…md` | 6, 153 | `docs/report-final.md`, `report-final.md` | `docs/archive/report-final.md` |
| `0005-…md` | 7, 153 | `docs/locks_index.md`, `docs/effective_spec.*` | `docs/archive/…` |
| `0007-…md` | 4, 9, 41, 71 | `report-final.md` | `docs/archive/report-final.md` |
| `0008-…md` | 5, 11 | `report-final.md` | `docs/archive/report-final.md` |
| `0008-…md` | 44, 50 | `V2_backlog.md` | `docs/archive/V2_backlog.md` (after order step 4) |

Not accepted, so not bound by the freeze, but the same fixes apply when they move: `0006-…md` lines 3,
5, 15, 35, 47, 49, 50 (`locks_index.md`, the 2026-08 audit, `V2_backlog.md`); `0011-…md` lines 9, 21, 31
(`V2_plan.md`). ADR-0004 (lines 159, 188, 189, 199) and ADR-0007 (13, 58, 67) also name deleted scripts
and notebooks; leave as written.

`V2_plan.md` and `V2_backlog.md` move later than the rest (order step 4), so their links break in a
second change. Listing them in the first change's link table avoids a second pass over the ADRs.

## 6. `CLAUDE.md` statements that will be false once ADR-0013 is carried out

Line numbers are for `CLAUDE.md` on `main` at `1eb40e0`.

| § | Line | Statement | Why false / what to change |
|---|---|---|---|
| intro | 6-7 | "planned in `docs/V2_plan.md`" | `docs/roadmap.md` |
| 1.2 | 40-43 | "V1.1 … has print files and is the comfort test" | True; add that the code that built them is at `v1-final` |
| 1.2 | 55-56 | "`docs/V2_plan.md` is the V2 roadmap and is being revised … `docs/report-final.md` is the V1 plan" | Roadmap is `docs/roadmap.md`; V1 plan is in `docs/archive/` |
| 2 | 62 | "SU2 cfg .j2 templates" | All six templates removed |
| 2 | 64-65 | Scripts; tests "mirroring … `scripts/`" | Four scripts remain |
| 2 | 67 | "CadQuery; Gmsh (CFD meshes)" | All CadQuery blade modules removed; only the meshing core and airfoil meshers use Gmsh |
| 2 | 69 | "BoTorch + GPyTorch (GP, qLogNEHVI, TuRBO)" | `turbo.py` removed; `backbone.py` trust region off by default after its fix |
| 2 | 71 | "`geometry/print_blade.py` … `physical/print_effort.py`" | Become `geometry/voxel_mesh.py`, `physical/mass_properties.py` |
| 2 | 74 | "Drive/JSONL ledger with composite-key markers" | `utils/drive_io.py` removed; `ledger.py` stays |
| 3 | 78-83 | Locks live in `docs/locks_index.md` and "the code constants in `src/fanopt/geometry/schema.py`, `geometry/blade.py`, and `cfd/configs.py`" | Document archived; all three modules removed. There is no executable home for a locked value |
| 3 | 87-88 | "The existing locks describe the **V1 / V1.1 fan** and bind all code that builds or analyses it" | No such code on `main` |
| 4.2 | 120-123 | "Modules that only serve the V1 blade move to `src/fanopt/v1/` …" | Decision 1: deleted, not moved |
| 4.2 | 130-132 | Templates paired with "a renderer in `src/fanopt/<tool>/configs.py`" | `cfd/configs.py` removed; the rule can stay, the instance is gone |
| 4.3 | 141-144 | "Locked constants live in `src/fanopt/geometry/schema.py` … and `src/fanopt/cfd/configs.py`" | Both removed |
| 4.3 | 145-148 | Round-internal labels; "The retired-phrase audit gate enforces this" | Gate retired (decision 10) |
| 4.5 | 169-171 | Example: "`geometry/schema.py` doesn't import from `bo/` or `cfd/`; `cfd/configs.py` may import from `geometry/schema.py`" | Both modules removed; pick examples from kept modules |
| 5.2 | 223 | Optional-dependency list names FEniCSx | Not used by kept modules |
| 5.3 | 231-236 | Whole section "Audit gate" | Retired |
| 7.1 | 297, 300 | "Run the audit gate — `pytest tests/test_audit/`"; "If any of 1–4 fails" | Step removed; renumber |
| 7.3 | 323-334 | Heading "Plan and audit-catalog boundaries"; all three bullets | `report-final.md` archived; `V2_plan.md` → `roadmap.md`; catalogue retired |
| 7.5 | 360-361 | "The result is also recorded in a phase log under `docs/phase_logs/`" | True; the folder will hold only the two `v2_w*` logs after the archive |
| 7.6 | 372-373 | Verdict set "verified / correct but V1-bound / defect / unverified / retire" | Add "removed"; rows for removed modules marked so (decision 17) |
| 7.6 | 378-381 | "`verified` may be reused as is" | Conflicts with ADR-0013 keeping four ledger-`V1-bound` modules "as they are" until D4 is settled |
| 7.6 | 385-386 | "fixes, re-vets or moves a module" | "or removes" |
| 8 | 406 | "`src/fanopt/geometry/primitives.py` or `fields.py`" | Both removed |
| 8 | 407 | "`configs/su2/*.cfg.j2` + renderer in `src/fanopt/cfd/configs.py`" | Removed |
| 8 | 408 | "`src/fanopt/geometry/schema.py` + a test in `tests/test_geometry/test_schema.py`" | Both removed |
| 8 | 409 | "`src/fanopt/cfd/configs.py` `TIER_SPECIFIC` or `CROSS_TIER`" | Removed |
| 8 | 410 | "New retired phrase to gate" | Gate retired |
| 8 | 411 | "`src/fanopt/bo/pareto.py`" | Empty stub, removed |
| 8 | — | (missing) | Add rows: the roadmap (`docs/roadmap.md`); archived material (`docs/archive/`); retired ADRs (`docs/adr/retired/`) |
| 9 | 434-436 | "Don't edit `docs/report-final.md` …"; "Don't edit `docs/retired_phrases.yaml` to make a test pass" | Archived; replace with "nothing under `docs/archive/` is edited" |
| 9 | 438-440 | "Don't bypass `tests/test_audit/test_no_stale_architecture_refs.py` …" | Retired |
| 9 | 444-447 | "In code for the V1 / V1.1 fan …: don't drill a pivot hole through the rib; … (locked to 4 mm / 6 mm per H12); don't reintroduce 14-blade or rib-crank architectures" | No V1 fan code on `main`; "H12" is defined only in the archived `locks_index.md`. Remove, or keep one line saying V1 constraints live at `v1-final` |

Statements that stay true and need no change: §1.1, §4.1, §4.4, §5.1, §5.4, §5.5, §6 (as a rule, though
no notebooks remain), §7.2, §7.4, §7.7.

## 7. Limits of this sweep

- The 54 archived files and the 26 research sub-reports were not read line by line. A stale statement
  inside a research sub-report that is not caught by the reference scan would not appear here.
- Line numbers were taken on `main` at `1eb40e0`; any earlier step of the execution change shifts them.
- Whether `PrintMassModel` is among the kernels extracted to `physical/mass_properties.py` was not
  checked against the code; §4.6 leaves that sentence conditional.
- D4 was established from the ledger README's rows and ADR-0013's text only; the six area reports may
  record a check that justifies the "verified" reading for the four modules.
