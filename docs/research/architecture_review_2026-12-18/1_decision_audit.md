# Decision audit: how the fan's architecture was chosen, and what the prints say (2026-12-18)

Scope: reconstruction from the repo's own documents. Nothing here is a decision.
Items marked **[inferred]** are my reading, not a statement found in a document.
Person-day figures are my estimates for a solo developer with an AI coding assistant.

## 0. Findings in brief

- **The project began as a sticks-and-leaf fan and left that architecture without testing it.**
  Plan drafts R5–R7 (March 2026) specify a sensu: 15 printed ribs and a glued fabric leaf. R8 swapped
  the fabric for a printed TPU membrane, R9 rejected the *TPU membrane* and went to rigid blades. No
  document records a reason for dropping the glued fabric leaf itself.
- **No foundational decision rested on a physical measurement.** Each one rested on argument, on a
  review, on renders, or on simulation. The first measurement of any fan was on 2026-11-25, about
  eight months in and after 838 CFD runs.
- **No real fan was weighed or measured before the design was fixed.** The mass cap went 60 g → 100 g →
  300 g, each time to fit the geometry. The store fan weighs 23.6 g.
- **Physical results so far:** the fan is not better on wind than a 23.6 g store fan, at 9× the mass.
  The wind data are too thin to say more than that (single or unrecorded run counts, hand-swung, spread
  of at least 0.2 m/s). The shape benefit, which is the V1 success criterion, is still untested.
- **Most of the expensive machinery does not depend on the blade architecture.** The parts that do are
  the blade geometry, codec, per-blade TO and the print path, plus the campaign data, which ADR-0011
  already expects may not transfer to V2.

## 1. Goals, as stated and as they changed

| When | Stated goal | Source |
|---|---|---|
| 2026-03-22 (R1) | A hand fan that maximizes airflow, resists fatigue, minimizes weight and is printable. "Recommendation for a first project: start with a rigid paddle fan (uchiwa)"; folding fan "can be attempted as a Phase 2 project" | `docs/history/report-v1.md` §1.1–1.2 |
| 2026-03-22 (R5) | "Folding fan (sensu/ogi) as sole design target": printed ribs, fabric membrane, pivot. Expected aero gain "modest (5-15%), because the membrane-and-rib geometry is already a well-evolved design". Primary value: learning the TO/ASO/ML workflow | `docs/history/report-v6.md` header; `report-draft.md` §1.5 |
| 2026-05-12 (R11) | Fully printed single-material PETG fan of rigid V-unit blades. Target: 15–30 % IMU-normalized `J_fan` over a printed flat-panel baseline. Mass < 100 g, folded stack ≤ 50 mm. User priorities: cost, effort, then results | `docs/report-final.md` §0, §1.4 |
| 2026-05-13 | **V1 = simulation plus feel.** "A printable … fan design that subjectively feels better than the printed flat-panel baseline", judged by a blinded A/B test. All instrumented measurement, including the baseline fan (Spike 0.3), deferred to V2. The ≥ 15 % target suspended | `docs/phase_logs/phase_0_signoff.md` |
| 2026-07-02 | "A genuinely topology- and aero-optimized fan … with the least effort that still delivers real optimization." Porosity cut | `docs/plan_v1_slim_latest.md` §0 |
| 2026-07-19 | **Aero-first:** "aero drives; structure serves it"; TO-before-AO rejected | `docs/blade_architecture_redesign.md` §6 |
| 2026-11-24/25 | **V2 = wind per unit effort** over about a minute of waving, with ML surrogates and GPUs, AO and TO together. Revised a day later: check the simulation against the prints first | `docs/V2_plan.md` §0 |
| 2026-11-24 | **V2.5 = lights in the blades**, after V2, "must not compromise it" | `docs/V2_backlog.md` "V2.5 — Lit blades" |

Observations:

- The V1 success criterion (optimized vs flat, blinded) has not been tested. The flat control is built
  as a file but not printed (`v2_w0_ground_truth.md` §1; ADR-0011 holds it until the V1.1 base exists).
- No goal ever said "better than a fan you can buy". The store fan entered on 2026-11-25 as "a
  real-world benchmark (not a control)" (`V2_plan.md` W0).
- The stated objective changed from wind (V1) to wind ÷ effort (V2). W1 found that inside this
  architecture inertial effort varies only ±4 % between designs (`v2_w1_inertial_effort.md` §3–4), so
  the architecture, not the shape, sets most of the inertial effort. **[inferred]**

## 2. Foundational decisions and their evidence at the time

Evidence types: **M** measurement, **S** simulation, **L** literature, **G** geometric proof or
numeric check, **A** assertion or argument, **R** render inspection.

| # | Decision | When, where | Alternatives on record | Evidence at the time |
|---|---|---|---|---|
| 1 | Rigid blades, no leaf (brisé style) | R9, between 2026-03-23 and 2026-05-12 (R7–R10 texts are not in the repo; summary in `docs/history/report-final.md.pre-cleanup.bak` lines 9–11, 63, 208, 249) | Paddle (R1); sensu with fabric leaf (R5–R7); printed TPU membrane with FSI (R8); compliant-panel sub-study (R9, dropped R10) | **A.** "Eliminates the R8 membrane-folding paradox (3D corrugation cannot print flat) and the R8 TPU spring-back problem"; "removes FSI from the design loop"; "enables true per-blade airfoil optimization" |
| 2 | 12 blades, fixed | ADR-0005, operator, 2026-07-29/30. Before: {8, 10, 12} bandit, default 10; 14 cut as > 180° | 8, 10, 14 | **A/R.** ADR-0004 B3 had found blade count aero-inert in the CFD (one isolated blade), so the optimizer could not choose it. "Sets the deployed span" |
| 3 | 220 mm blade | ADR-0005, 2026-07-29. Before: 200 mm, from the sensu table "men's fans ~7 in" (`report-draft.md` §2.1) | 185/200 mm | **L** (traditional range 150–250 mm) then **R** (operator renders). No test of length against wind |
| 4 | Trapezoid, 12 mm root, edges tiling flush at 13.3° | ADR-0005, 2026-07-29 | Pie-slice sector (the R11 geometry) | **R/A.** Renders showed a ~1.4 mm root neck and a tangent-only boss joint. No FEA of either root |
| 5 | Pivot at the blade's bottom corner (root at r = 0) | ADR-0005. The sensu draft had the pivot "8 mm from base end" (traditional 5–10 mm) | Pivot up the blade | **A.** Chosen so blade and boss are one solid. No ergonomic input |
| 6 | z-stacked fold; surface of revolution | ADR-0003 §4.1 (2026-07-19), completed in ADR-0005 (07-29/30) | Side-by-side packing (rejected as wrong kinematics); pleated membrane (gone since R9) | **G.** Proof that a surface of revolution nests under rotation; 571-design adversarial probe 100 % clear; analytic gate over 512 designs. The strongest evidence of any decision here |
| 7 | Hollow thin-skin blade by per-design 3D TO | ADR-0007, 2026-08-02 | 2D representative-rib TO (R11); slicer infill | **S.** SIMP with FD-checked sensitivities. But all 8 designs failed the 1 mm tip screen and fell back to volume fraction 0.6, at 40 unconverged iterations (`V2_plan.md` §1); compliance-only objective (`V2_backlog.md` "TO objective is stiffness-/buckling-blind") |
| 8 | No holes in the blade surface | V1-slim S1, 2026-07-02 (R11 had porosity fields) | TPMS / noise / louver cutouts | **A.** "Perforation leaks net push." Never simulated or measured |
| 9 | 300 g mass cap | Operator, 2026-07-29 (ADR-0005 "Resolved"). Before: 60 g (R10), 100 g (R11 C9) | — | **A.** Each relaxation followed the geometry: the 100 g step because trapezoid panels made the solid fan ~200 g (`report-final.md` §0); 300 g as "a pre-TO fold/mass feasibility bound". No reference to any real fan's mass |
| 10 | 90 mm folded stack | `blade.py`, 2026-07-22: "Widened 35 → 90 mm … a deliberately chunkier folded fan". R11 target was ≤ 50 mm (22–42 mm) | 35 mm, 50 mm | **A.** Widened so thick ribs (up to 12 mm) were feasible and the panel had room |
| 11 | ±40°, 2 Hz stroke | First appears as a worked example, `report-v1.md` §2.2 (2026-03-22); locked through R11 | — | **A.** Never measured on a person. Pitch is about the pin, not the wrist (ADR-0004 N4) |
| 12 | Rigid single-blade CFD as the objective (cycle-mean CFz) | ADR-0004, 2026-07-26. Whole-fan cascade deferred "per the user" | 2D slice (invalidated); periodic cascade; FSI (locked out since R9) | **S.** N1 discriminator (3 designs); coarse-vs-fine τ = 1.0 on 4 designs; audit 2026-08 recomputed the metric from raw data. No physical check; values have no physical units (`V2_plan.md` gap 4) |
| 13 | Thickness ranges: panel 3–10 mm, rib 2–12 mm | `blade.py`, 2026-07-22 and 07-29 | 2.2–3.8 mm (R11) | **A.** "3 mm is the printable base-panel minimum." Not tested by printing |
| 14 | Single-material FDM, "no fabric, no TPU, no glue" | R9/R10; `report-final.md` §1.1 | Fabric leaf; TPU membrane; PETG+TPU (backlog, V3) | **A.** Drops multi-material and FSI complexity |
| 15 | 13.3° pitch; blades meet edge to edge and a click joint makes a "quasi-continuous" surface with "no gaps to model" | R11 C8 (`report-final.md` §2.1, §2.5) | 120° spread as a free variable | **A.** 13.3° = 120° ÷ 9 from the sensu spread. Click rig (Spike 0.4) used analytic inputs only |

## 3. What the physical findings say

Data quality first. The wind numbers are hand-swung, with a vane anemometer, one run or an unrecorded
number of runs per condition, stroke not controlled, operator not blinded
(`v2_w0_ground_truth.md` §2, §4). The project's own adversarial review says its models "offer no
mechanism for more than about 0.2–0.3 m/s" of the 0.8 m/s taping gain and that "most of the 0.8 m/s may
be stroke change … or noise" (`seam_options_2026-11-29/3_challenge.md` §C). Mass, lengths, the 5 mm tip
lift, the open angle and the palm pain are solid observations.

| # | Decision | Status | Basis |
|---|---|---|---|
| 1 | Rigid blades, no leaf | **Contradicted on mass; not supported on wind; seams contradict the "no gaps" premise** | 212 g and 3.0–3.2 m/s against 23.6 g and 3.4 m/s, and 126 g and 3.8 m/s (the party fan is 1.5× longer, so that pair is confounded). Seams gap by millimetres; taping raised the reading to 3.5–3.8 m/s (weak data). Prior-art report: "a tensioned leaf is an efficient stop, seal and tie" (`1_prior_art.md` §3) |
| 2 | 12 blades | **Untested** | No other count built. Hub stack (12 × 2.5 = 30 mm) and mass both scale with count |
| 3 | 220 mm | **Untested** | One length built. The longer party fan reads higher, but length, mass and construction all differ |
| 4 | Trapezoid and 12 mm root | **Root: weakly supported. Flush edges: contradicted** | "The printed 00 pair … felt sturdy" (`print_guide.md` §2a); no root failure reported. But tip overlap was zero past r = 214 mm; the open pitch was cut to 13.09° by hand (`print_guide.md` §4c) and the fan still opens to ~146° |
| 5 | Pivot at the bottom corner | **Contradicted (cause is the operator's hypothesis)** | Palm pain even when sealed; both store fans have the rivet 20–25 mm up. ADR-0009 supersedes it. "Comfort is confirmed only by use" — the tail is not yet tested |
| 6 | z-stack fold, surface of revolution | **Supported as geometry; its costs are now visible** | The fan folds. Costs: a rigid 30 mm hub block that "feels awkward"; and only surfaces of revolution nest, which rules out the across-blade camber that would stiffen a thin blade (`2_brainstorm.md` #15: "Worth revisiting in V2 only with a non-pin fold") |
| 7 | Hollow blade by TO | **Largely moot** | The hollow plus the overlap flattening saved ≥ 2.2 g per blade (≥ 11 %, `v2_w1` §2) on a fan 9× the store fan's mass. The printed blade departs from what the TO sized: thinned 20 % by hand, printed at 15 % infill, PLA. The blades flex (5 mm tip lift, hub tight) |
| 8 | No holes | **Untested** | Loosely consistent with the seam result (closing gaps raised the reading), but that result is confounded with stiffening |
| 9 | 300 g cap | **Contradicted as a product bound** | The cap was met (212 g) and the fan is 9× and 1.7× the two store fans. All 805 searched designs were 349–598 g as solids, over the cap (`V2_plan.md` §1) |
| 10 | 90 mm stack | **Contradicted by feel (soft)** | Printed stack 71.8 mm overall, ~30 mm at the hub; "the thickness and opening/closing feel awkward". The original target was ≤ 50 mm |
| 11 | ±40°, 2 Hz | **Untested** | No measurement of the real stroke; tests were not paced |
| 12 | Rigid single-blade CFD objective | **Untested for the shape benefit; contradicted as a model of the fan** | No curved-vs-flat comparison exists. Seams, blade flex, whole-fan effects and the wrist axis are outside the model; if the taping gain is real, the omitted effects are as large as the differences between fans. ADR-0011: the V1 optimum "says nothing about whether it is the best real fan" |
| 13 | Thickness ranges | **Contradicted** | Printed at ~2.5 mm mean wall, "below the searched 3 mm floor — the final thickness was a hand decision, not an optimum" (`V2_plan.md` §1). Blade files were built and sliced (not printed) down to 1.6 mm for the mass calibration (`v2_w1` §2), so the real floor is still unmeasured. "The design felt bulky" (`print_guide.md` §4c) |
| 14 | Single material, no glue | **Already given up in part** | ADR-0010 adds a glued strip on all 11 seams as stop and seal. The research notes call that strip "effectively a leaf cut into 11 separate pieces" (`1_prior_art.md` §3) |
| 15 | Click joint gives a continuous surface | **Contradicted** | "The dome detent cannot be a hard stop" (ADR-0010); no working open stop; light through the seams |

## 4. Was a sticks-and-leaf or other architecture seriously evaluated?

**It was the plan, then it was replaced without a recorded test or a recorded comparison.**

- **Paddle fan.** Recommended in R1 as the first project; dropped the same day when R5 made the folding
  fan the "sole design target" (`docs/history/report-v6.md` header). No reasoning is recorded in the
  header. **[inferred: an operator preference]**
- **Sticks and fabric leaf (R5–R7).** Specified in detail: "multiple thin ribs radiating from a shared
  pivot point, connected by a fabric or paper membrane", 15 ribs, 200 mm, 2 mm thick, membrane "glued to
  one face of each rib", folding "in accordion pleats" (`report-draft.md` §1.1, §2.1, §2.3). The draft
  said of it: "the membrane-and-rib geometry is already a well-evolved design" (§1.5). The reviews of
  that draft criticized missing membrane mechanics in the TO loads, not the architecture
  (`docs/reviews/review-followup2-round-1.md` §"No discussion of membrane modeling").
- **Printed TPU membrane with FSI (R8).** Its text is not in the repo. The R11 revision tree says only:
  "R8 (multi-material with TPU membrane, FSI) … Rejected in R9 due to membrane folding paradox + TPU
  spring-back", and for R7: "(fabric membrane, coupled-rib TO): Timeline: 15-16 weeks. Superseded."
- **The rejection that is on record is of the printed TPU membrane**: "Eliminates the R8
  membrane-folding paradox (3D corrugation cannot print flat) and the R8 TPU spring-back problem … If a
  future revision wants the 10-30% passive-compliance upside back, the R8/R9 archives have the FSI
  infrastructure" (`report-final.md.pre-cleanup.bak` line 249). A corrugated membrane that cannot be
  printed flat is a problem of printing the membrane. It does not apply to a flat film or fabric glued
  on afterwards. **[inferred]**
- **Why rigid, as R11 put it:** "Eliminates membrane folding; enables true per-blade airfoil
  optimization" and "removes FSI from the design loop entirely" (`report-final.md` §0, §2.3). These are
  reasons of modelling convenience and of what could be optimized. None is a claim that rigid blades
  make a better fan. **[inferred]**
- **Since the prints:** the hybrid reappears twice, both times set aside as out of scope for V1.1:
  "Rigid inner sticks + pleated leaf (hybrid). This is how the store fans win (23.6 g / 126 g) … It is
  really the V2 architecture, not a V1.1 fix" (`2_brainstorm.md` #16); "A V2 option is a
  printed-rib-plus-film-leaf hybrid … This changes the product, so it is the owner's call"
  (`1_prior_art.md` §3). `V2_plan.md` does not list it; §4 "What still binds" keeps 12 blades, the
  z-stack and single-material printing as "product-defining constraints".
- **Other architectures:** compliant PETG+TPU feathering panel (backlog, V3, needs FSI); vented or
  porous blades (backlog, V2 free-form). Neither was evaluated.

No document contains a side-by-side comparison of architectures against the goals, and none contains a
measurement of an existing fan made before the design was fixed.

## 5. Asset inventory

Line counts from `wc -l`. "Survives" means usable for a different hand-fan architecture with only its
inputs changed. The legacy column is from ADR-0003's reuse map; I did not check each module for live
callers. **[inferred where marked]**

### Independent of the blade architecture

| Asset | Where | Note |
|---|---|---|
| BO engine and distributed campaign | `bo/backbone.py` (312), `bo/distributed_campaign.py` (982), `bo/campaign_analysis.py` (539), `bo/blade_results.py` | Works on unit-cube vectors; needs only a new codec |
| CFD run, parse and metric | `cfd/configs.py` (526), `configs/su2/*.cfg.j2`, `cfd/parsers.py`, `cfd/j_fan.py`, `cfd/correlation.py`, `cfd/config_hash.py`, `cfd/mesh.py`, `cfd/naca_benchmark.py` | Rigid-body pitching only. A taut leaf can be run as a rigid pleated surface (the R6 draft's own "simplified solid surface" approach); a slack or billowing one cannot |
| FE and SIMP cores | `topopt/simp.py`, `fea.py`, `material.py`, `plate_bending.py`, `solver.py`, `loads.py` | The 2D plate/rib TO from R11 is still in the tree and fits flat sticks **[inferred]** |
| Ledger and I/O | `utils/ledger.py`, `drive_io.py`, `slicing.py` | |
| Measurement tooling | `physical/anemometer.py`, `imu.py`, `acoustic.py`, `calibration.py`, `inertia.py` | |
| Slicer and plate tooling | `geometry/bambu_3mf.py`, `print_plate.py`, `to_stl.py`; mass-model fitting method in `physical/print_effort.py` | The fitted numbers (2.01 mm shell, 10 % core) are printer facts and carry over |
| Knowledge | ADR-0004 and audit 2026-08 (metric, force axis, pitching units, low-Mach stiffness, Colab+Drive limits); `v2_w1` (mass knee at ~2 mm wall); W0 benchmarks of two store fans; the seam research | |
| V2 work not yet done | Wrist-axis pitch, whole-fan simulation, physical units, rich outputs (`V2_plan.md` W2–W3) | Needed whichever architecture is kept |

### Tied to the rigid z-stacked blade

| Asset | Where | Fate under a different architecture |
|---|---|---|
| Blade parameterization and fold gate | `geometry/blade.py` (655), `blade_cad.py` (513), `bo/blade_codec.py` (333) | Replaced |
| Objective and campaign wiring | `bo/blade_objective_3d.py`, `blade_campaign.py`, `cfd/blade_aero_3d.py`, `cfd/blade_verify.py` | Rewired; small |
| Per-blade 3D TO | `topopt/blade_topopt.py` (878), `blade_fea_mesh.py`, `scripts/run_phase2_blade_to.py` | Not needed for thin sticks; kept only if blades stay thick |
| Print path | `geometry/print_blade.py` (609), `thickness_squeeze.py`, `meridian_flatten.py`, `blade_detent.py`, `rib_detent.py`, `blade_tail.py`, `fan_seal.py`, `fan_pose.py`, `scripts/build_print_blades.py` | Replaced by something simpler (flat sticks) |
| Effort re-rank | `scripts/rerank_v1_effort.py`, `calibrate_print_mass.py`, `data/v2_w1/` | Method survives, results do not |
| Campaign data | `data/campaign_trapezoid/` — 838 runs, about 2,300 run-hours at ~2.8 h each **[inferred from ADR-0004's eval cost]** | Lost. But ADR-0011 already limits it to a failure classifier unless a transfer check passes, and says "Expect" it to fail |
| TO results | `data/stage4_to/` | Lost; `V2_plan.md` already calls them "not training data" |

Already orphaned by earlier pivots **[inferred from ADR-0003 §3, not verified by import search]**: the
R11 V-unit generators (`geometry/envelope*.py`, `fields*.py`, `primitives*.py`, `generator*.py`,
`assembly_cad.py`, `manufacturability*.py`), `bo/codec.py`, `bo/objective.py`, `cfd/panel_slice.py`,
`cfd/mesh_2d_slice.py`, `physical/click_rig.py` — roughly 4,000–5,000 lines. The tree has absorbed an
architecture change before.

### Rough rework sizes [all inferred]

| Work | Person-days |
|---|---|
| Physical mock-up of a sticks-and-leaf or hybrid fan (flat printed sticks, film leaf, no optimization), measured beside fan 00 and the store fans | 1–3 |
| New geometry front end, codec and fold rule for another architecture, with tests | 6–10 |
| Objective and campaign rewiring | 2–3 |
| Stick structure (reuse the 2D plate TO) | 3–5 |
| Print path for flat sticks, leaf templates and gluing jig | 3–5 |
| Leaf modelled as rigid pleated surface in CFD | 3–5 on top of W2–W3 |
| Leaf modelled with real membrane mechanics (FSI) | 20–40, and this is what R9 walked away from |
| V2 W2–W3 (wrist axis, whole fan, units), needed either way | 10–20 |
| Staying: V1.1 build and tests, then W4 extended codec for the present blade | 5–10 |

So a change of architecture costs on the order of 15–25 person-days more than staying, if the leaf is
treated as rigid when taut, and the first physical answer costs 1–3 days.

## 6. Previous pivots and what they suggest

| Date | Pivot | Trigger | Kind of trigger |
|---|---|---|---|
| 2026-03-22 | Paddle → folding sensu (R5) | Operator follow-up | Preference |
| Mar–May | Fabric leaf → TPU membrane (R8) → rigid V-unit blades (R9) | Review reasoning: folding paradox, spring-back, FSI cost | Argument |
| by 05-12 | Panel design method changed three times (R9 aero-weighted TO → R10 Boolean primitives → R11 four-layer fields) | Adversarial reviews | Argument |
| 05-13 | Hardware measurement, including the baseline fan, deferred to V2 | Cost and effort | Scope |
| 07-02 | V1-slim (ADR-0002): one 2D CFD slice, porosity cut | "Over-built for the V1 deliverable" | Argument |
| 07-19 | Aero-first blade redesign (ADR-0003); Phase 4–5 data discarded | Design review: panel thicker than ribs, fold never checked | Inspection |
| 07-22 | Stack cap 35 → 90 mm, rib range to 12 mm | Room for the panel to sculpt | Argument |
| 07-26 | Objective redo (ADR-0004); all data discarded | Pipeline audit: wave-blind slice, wrong force axis | Code audit |
| 07-29 | Trapezoid, 12 blades, 220 mm, 300 g (ADR-0005); campaign rerun cold | Renders of the winners | Inspection |
| 08-02 | Rib TO → per-design 3D TO (ADR-0007) | Old TO meaningless on the new blade | Consistency |
| 08-04, 08-06 | Flex-blind ranking (ADR-0008) and stiffness-blind TO recorded; "V1 proceeds as-is" | Stage-4 TO output | Simulation |
| 11-22 to 11-24 | Detent added, 20 % thinning, flat overlap, 13.09°, 15 % infill | Printed pairs: bulky, light through the seam | **First physical contact** |
| 11-25 | V2 plan reordered: ground truth first | Readiness review and first weighing | Measurement |
| 12-18 | Tail, seam strip, V1.1 as reference (ADR-0009 to 0012) | Wind, play, comfort and angle tests | Measurement |

What the pattern shows:

1. **Before November every pivot was triggered by reasoning about a model, and each found that the
   model had left out the thing that mattered** (the wave, the force axis, the fold, flex). The physical
   tests continued the series: seams, grip, open stop, mass. None of these four was ever in a model.
2. **The architecture itself was the one thing no pivot examined.** ADR-0003 opened with "it's a
   front-end swap, not a rebuild-from-zero"; ADR-0004 and ADR-0005 each list the geometry or the product
   goal as "unaffected". ADR-0008 says V1 is "past the point of no return". These are sunk-cost
   framings. They were reasonable while the only evidence was simulated; they are weaker now.
3. **The single decision that cost most was 2026-05-13**, deferring the printed baseline and all
   measurement. A flat 10-blade print weighed and waved next to a store fan in May would have shown the
   mass and seam problems before any CFD. **[inferred]**
4. **The 2D shortcut (07-02) is the precedent for "basic version first".** The ADR ledger's own verdict
   on it: "the 2D-only shortcut is what caused the waste." The basic version was basic in its
   *simulation*, not in its contact with reality. The audit also found the aero answer was
   low-dimensional ("~10× more machinery than the aero answer … needed").
5. **The V1.1 patches move the fan toward the architecture that was dropped**: a film across every
   seam, a pivot up from the stick ends. That is information about the architecture, not only about
   V1.1. **[inferred]**

What this suggests for the present decision **[inferred]**:

- Decide on measurements, not on a further round of argument. Three are cheap and discriminating: the
  replicated taped-vs-untaped runs the challenge review asked for; curved 00 against the flat control;
  and a crude leaf or hybrid mock-up beside both.
- Treat "should the architecture change" and "basic first or ML first" as one question about order.
  The project's record says the order that failed was model first, object later. A physical baseline
  per candidate architecture comes before either a basic or an ML optimization of any of them.
- Do not count the campaign data as a reason to stay. ADR-0011 already expects V2 to start cold.
- Check whether the goal is "the best hand fan" or "a printed rigid-blade fan, optimized". The
  documents never chose; R9 chose the second implicitly. The answer decides whether the store-fan
  comparison is a verdict or only a benchmark.

## 7. Gaps in this audit

- R7–R10 plan texts are not in the repo; the leaf-to-rigid reasoning is reconstructed from summaries in
  `report-final.md.pre-cleanup.bak` and `report-final.md` Appendix A.
- `docs/locks_index.md`, `docs/effective_spec.md` and `docs/plan_R11.md` were searched, not read in full.
- I did not verify module liveness by import analysis.
- I ran no code and re-derived no numbers.
