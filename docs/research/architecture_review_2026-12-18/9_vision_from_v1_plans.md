# Vision, goals and requirements as written in the V1 plans (2026-12-18)

Scope: reconstruction from the planning documents only. Nothing here is a decision.
Items marked **[inferred]** are my reading, not a statement found in a document.

Sources and how they were read:

| Document | How read |
|---|---|
| `docs/report-final.md` (R11, 4,065 lines) | Lines 1–668, 1418–1663, 2418–2461, 3028–3140, 3432–3512, 3806–4065 by me; the rest in full by a delegated reader. Load-bearing quotes from the delegated ranges were re-checked |
| `docs/plan_R11.md` | Diffed against `report-final.md`: identical except the supersession banners, the Spike 0.6c/0.6d text, §13.0 and §13.3 items 9–10. Not cited separately |
| `docs/history/report-v1…v7.md`, `report-draft.md` | Delegated reader; v1 and v6 in full, the others as full diffs. `report-draft.md` is byte-identical to v7 |
| `docs/history/report-final.md.pre-cleanup.bak` | Delegated reader, in full. Line numbers prefixed `bak` |
| `docs/report-summary.md`, `docs/plan_v1_slim_latest.md`, `docs/phase_logs/phase_0_signoff.md`, `README.md` | By me, in full |
| `docs/phase_checklist.md`, `docs/proposed_plan_edits_0_6d.md` | By me; goal-relevant lines in full, the CFD-validation bookkeeping skimmed |

File names run one ahead of revision labels: v1 = original (2026-03-22), v2–v5 = R1–R4, v6 = R5, v7 = R6
(2026-03-23). R7–R10 texts are not in the repo; they are known only through the `.bak` change notes.
As-built facts are taken from this folder's `README.md` and `1_decision_audit.md`, not re-derived.

## 0. Findings in brief

- **The owner's objective (wind per swing effort over a full cycle) is the oldest formula in the project
  and was never implemented.** From R1 onward the plans define
  `eta_fan = (net momentum flux toward user over one cycle) / (waving power input over one cycle)`.
  The optimizer never saw the denominator. Effort entered only as rotational inertia.
- **"Fully 3D printed" is written once, in the R11 scope line, with no rationale.** The stated reasons
  for rigid blades are the printed-membrane folding problem, TPU spring-back, and removing
  fluid–structure coupling. The owner's account is not contradicted, but it is not on paper.
- **A metal pivot pin was always outside the printing rule**, and magnets were an approved fallback.
- **The wind metric was deliberately signed.** R8 locked "full-cycle net (not RMS, not positive-only)",
  so the return stroke subtracts and a symmetric fan scores zero. That is not the owner's "both strokes
  count".
- **Mass as a cap, not a goal, is what R11 says.** Round 1's weight emphasis is not the plan's.
- **The comparison was always against the project's own flat printed fan.** No plan names a store fan.

## 1. Product vision by stage

| Stage | What the fan is | "Better" means | Compared against |
|---|---|---|---|
| Original–R4 (v1–v5) | Rigid paddle fan (uchiwa), one print. "Start with a rigid paddle fan… A folding fan can be attempted as a Phase 2 project" (v1 L43–46) | "Maximize airflow", "Resist bending and fatigue", "Minimize weight for comfortable prolonged use", "Be 3D-printable without excessive supports" (v1 L32–35). "15-30% increase in average airflow velocity… at the same waving effort" (v1 L941) | Own flat paddle |
| R5–R6 (v6–v7) | Folding sensu: printed ribs, glued fabric leaf, metal pin. "Despite this complexity, the folding fan IS the project" (v6 L49) | Aero gains "modest (5-15%), because the membrane-and-rib geometry is already a well-evolved design"; rib TO is "where the most tangible benefit lies" (v6 L65) | Own uniform-rib fan |
| R7 | Fabric membrane, coupled-rib TO; "Superseded" (bak L3430) | — | — |
| R8 | PETG ribs plus a **printed** TPU membrane on a multi-material printer, with FSI (bak L10, L795). J_fan locked here | — | — |
| R9–R10 | "discrete one-piece rigid blades" (bak L208); single-material PETG, click-mating, no FSI | — | — |
| R11 (2026-05-12) | "fully 3D-printed single-material PETG folding fan with discrete V-unit blades" (`report-final.md` L12) | "15-30% IMU-normalized J_fan over Spike 0.3 baseline" (§0) | "10-blade baseline fan in PETG with simple flat panels (no TO, no airfoil camber)" (L1827) |
| 2026-05-13 | Same fan | "subjectively feels better than the printed flat-panel baseline"; the ≥15 % target "suspended for V1" (`phase_0_signoff.md`) | Printed flat baseline, blinded |
| V1-slim (2026-07-02) | Same fan, porosity removed | "a *genuinely* topology- and aero-optimized fan… exposing the airflow-vs-weight trade-off — built with the least effort that still delivers real optimization" (`plan_v1_slim_latest.md` §0) | Same |

Who it is for: the owner, as a student project. "Minimize cost -- student budget"; "Minimize effort --
where "effort" means the user's manual tool-driving and physical-task time"; "Maximize results"
(`report-final.md` §1.4). Note that "effort" in the priorities list is project labour, not swing effort.

The switch from paddle to folding fan (R5) carries no technical argument, only the assertion quoted above
and "The engineering challenges are what make it interesting" (v6 L49). **[inferred: owner preference]**

## 2. "Fully 3D printed": what was written and how strict

| Revision | Non-printed parts | Text |
|---|---|---|
| Original–R4 | None (optional handle wrap) | Only requirement: "Be 3D-printable without excessive supports or post-processing" (v1 L35) |
| R5–R6 | Fabric, glue, pin, washers | "Multiple printed parts (ribs) plus fabric plus a pivot pin, not a monolithic print" (v6 L35); "Fabric is glued to the flat side of ribs after assembly" (v7 L135) |
| R8 | Pin (a printed PETG pin was allowed, bak L221) | Membrane printed in TPU |
| R9–R11 | Steel or brass pin | "No fabric, no TPU, no glue, no living hinges, no FSI" (`report-final.md` §1.1 L94) |

What the record shows:

- **The phrase appears once** (R11 scope line) and is never justified. The reason given for single
  material is "Drops multi-material, TPU, AMS toolchanger complexity" (§0 Material row).
- **The reasons given for rigid blades are not about printing everything.** "Eliminates the R8
  membrane-folding paradox (3D corrugation cannot print flat) and the R8 TPU spring-back problem"
  (bak L249); "removes FSI from the design loop entirely" (§2.3); "enables true per-blade airfoil
  optimization" (§0).
- **No document says why the glued fabric leaf (R7) was replaced by a printed membrane (R8).** That step
  is the one place the plans behave as the owner describes: a glued part was swapped for a printed one.
  **[inferred]** The folding paradox is then a problem of *printing* a membrane, which supports the
  owner's account that rigid blades were the fallback once a printed leaf failed. **[inferred]**
- **Print-in-place was considered once and rejected** (v7 L137–144): living hinges need material
  "flexible enough… which conflicts with the stiffness needed for effective fanning", and "TO of
  individual ribs is not possible". At that date the glued leaf was "preferred".
- **The pin exception hardened.** R11 amended the rule to "single-material PETG except the pivot pin
  (steel/brass, ~2.5 g…)" (§2.3) because a PETG pin fails in fatigue. A CI gate forbids the phrase
  "PETG pivot pin" (L3644). Retention is "peen or use a nut" (L2431).
- **Other hardware was acceptable as fallback:** "embedded neodymium magnets… ~20-40 g total" for the
  click (§2.3); "dry PTFE lubricant" on the stack (§2.3 M18). Printed spacers were forbidden.
- **Assembly was always manual.** The "full-assembly print" (§7.4.4, L1758) is all blades on one plate,
  still pinned afterwards.

Strictness as written: strict on the blades (one material, no membrane, no glue), relaxed on the pin from
the start, relaxed on magnets if the click failed. A printed *seal or overlap between blades* was never
discussed in any revision.

## 3. The objective, mathematically

### Wind

| Revision | Definition | Notes |
|---|---|---|
| Original | SU2 sample used `OBJECTIVE_FUNCTION= DRAG` (v1 L767) | Rejected in R1: "Minimizing drag is NOT the correct objective for a fan" (v2 L238) |
| R1 | `J_fan = integral over downstream face of C_p dA` (v2 L228) | Steady |
| R2–R6 | Momentum flux through a downstream plane: `J_fan = integral over plane of (rho * u_n * u_target_dir) dA` (v7 L1299–1303) | Plane at "1.5x fan radius downstream" |
| R8 → R11 (locked, "user-approved") | `J_fan = (1/T) ∫_{cycle 2 to 5} [ ∫∫_Σ ρ_0 · u_n(x, t) · (u(x, t) · t̂) dA ] dt` (`report-final.md` L3035) | See below |

The locked metric (L3035–3082):

- **Where:** "analysis plane, 600 mm × 600 mm, centered on the pivot, located 300 mm forward of the fan
  pivot along +z"; "Typical arm-to-face distance".
- **Direction:** `t̂ = +ẑ`, "positive J_fan = air moving toward user". Units N.
- **Time:** 5 cycles, first discarded, at 2 Hz (T = 0.5 s).
- **Both strokes, signed:** "Full-cycle net (not RMS, not positive-only) | Captures the asymmetric-drag
  mechanism that actually makes hand fans work; symmetric designs correctly score ~0".
- **Secondary:** `J_fan_peak = (1/T) ∫ max(J(t), 0) dt`, "feel-able peak airflow"; kept as a logged
  auxiliary, not an objective (L1635).
- **Cheap proxy:** `J_fan_steady_proxy = Drag_productive − Drag_return` (L3110), a force on the blades,
  not flow at the user.
- **Ceiling:** `J_max ≈ ρ_0 · V_tip · A_panel · duty_factor`, with "duty_factor = 0.5 (productive half of
  cycle)" (§13.1).

The plans name one stroke "productive" (toward the user) and the other "return". V1-slim observed the
consequence: the mean "is ~0 for the *symmetric* baseline panels — up-stroke and down-stroke forces
cancel", yet "`J_fan` remains the final ASO objective… the optimizer's job is to find asymmetric shapes
that rectify it nonzero" (`plan_v1_slim_latest.md` §4 note). The backlog lists "Asymmetric-stroke physics
in J_fan" as optional V2 work (§13.3 item 6).

### Effort

- **The ratio the owner describes:**
  `eta_fan = (integral over one cycle of net momentum flux toward user dt) / (integral over one cycle of waving power input dt)`
  (v2 L218 through `report-final.md` L555). It is stated as "the fan performance metric" and never
  computed in simulation.
- **What the optimizer got:** "minimize I_wrist about the handle-grip +y axis", `I_wrist = ∫ r_perp² dm`
  (§6.4). Rationale: `τ_peak ≈ I_wrist · α_max + τ_aero_peak`, i.e. peak felt heaviness.
- **The plan's own correction:** cycle work is `W_cycle = ∫ τ_aero · ω dt`, "dominated by aerodynamic
  resistance"; the inertial integral "integrates to zero over a complete cycle"; the earlier alignment
  claim "was mathematically wrong" (§6.4 L1573). Aerodynamic work was then declared "out of structural
  control" and left out.
- **Measured form was left inconsistent:** Phase 6 step 77 still specifies
  `W_cycle = ∫_0^T I_wrist · ω · dω/dt dt` (L2437); the code note uses the rectified
  `∫|I·ω·dω/dt| dt` (`phase_checklist.md` L100). Reported figure of merit: "`J_fan_measured / W_cycle`
  -- the apples-to-apples efficiency metric" (L2438).
- **Mass:** an objective through R10 ("Minimize total fan mass", v2 L476; bak L54), a hard cap from R11.

### How the fan is held and swung

- "paddle / bluff-body slapping gesture… broad panel face perpendicular to the swing direction…
  pushes air on the forward stroke and is dragged through air on the return stroke" (§3.2.0).
- `theta(t) = theta_max · sin(omega · t)`, 40°, 2 Hz; `V_tip` 2.20 m/s; `α_max` 110 rad/s² (§3.2.3).
  The 40°/2 Hz pair first appears as a worked example (v1 L217). Never measured.
- Rotation is "of the entire fan about the wrist axis", wrist-flexion hinge, grip at the origin, pin
  50 mm out (`d_handle`), tip at 0.25 m (§0, §3.2.0). Early drafts used 0.3 m "arm + fan".
- User's body is at +z, in front of the broad face; one-handed.
- Rigid body, no flex. Phase 6 was to check for wrist translation by IMU (step 80).

## 4. Roles of AO and TO as planned

| | Original–R4 | R5–R6 | R11 | V1-slim |
|---|---|---|---|---|
| Order | AO, then TO inside its envelope | TO on estimated loads, then AO | Rib TO first, then panel search (L1954) | Cheap aero pass → rib TO → BO → re-TO winner |
| TO acts on | Whole blade | Each rib | Ribs only; "No SIMP density on the panel" | Ribs only: "TO never deletes wind-generating surface" (S3) |
| TO formulation | Minimise compliance at a volume fraction | Same | Same, `V* ~ 0.4`, push and return load cases (§3.1.1) | Same |
| AO acts on | Planform, camber, thickness | Spread, rib count, curvature | 37–46-variable panel generator incl. through-holes | 25–40 variables, no holes |

- TO was never formulated as "minimum mass subject to integrity". It minimises compliance at a fixed
  material fraction; stress and deflection are checked afterwards. R11 expected "15-30% rib-mass
  reduction" from it (§0).
- R11 itself says the panel work is "*not* topology optimization in the SIMP / level-set sense" (L12).
- Structural limits: cyclic stress ≤ 30 % of yield in-plane, 10–20 % across layers; pivot allowables
  5.58 / 4.22 / 2.00 MPa; first bending mode > 10 Hz; 50,000–500,000 lifetime cycles (§3.1.5–3.1.7, §10).
- Tip deflection limit is inconsistent: 1 mm in rib TO (§3.1.1), 0.6 mm in the prefilter (L1376), 5 mm
  in the final FEA (L2362).
- Printability: 0.8 mm minimum feature, 45° overhang, no support on the aero face, ribs printed flat.

## 5. Constraints and caps, with history

| Item | History | Stated reason |
|---|---|---|
| Mass | No number (v1–v7, a minimisation goal) → Pareto objective (R10) → hard cap 60 g → 100 g (R11 C9) → 300 g (ADR-0005, other report) | 60→100: trapezoid panels made the fan ~200 g uncarved. Purpose of the cap: "Protects against absurd-mass solutions that happen to be I_wrist-balanced" |
| Centre of mass | `r_CoM_wrist ≤ 0.160 m` (R11) | "Prevents tip-heavy solutions" |
| Folded stack | None → ≤ 50 mm (R8) → 60–90 mm (early R11) → 22–42 mm, a 4th objective (R11) → soft check (V1-slim) → 90 mm (later) | Compactness trade-off shown to the user |
| Blade/rib count | 15 ribs (R5) → 10 blades, range {8,10,12,14} → {8,10,12} | 14 gives 186.2°, "not a practical hand-fan posture" |
| Length | 250 × 200 mm paddle → 200 mm ribs (range 150–250) → 200 mm pinned | CFD constants assume it |
| Spread | 120° free (90–150°) → derived: count × 13.3° | Blades must meet edge to edge |
| Panel thickness | 1 mm (R8) → 1–3 → 2–5 → 2.2–3.8 mm | Folded-stack collision |
| Stroke | ±40°, 2 Hz throughout | Worked example |
| Holes | Lightening holes in ribs (R6) → through-blade porosity encouraged (R11 louvers, TPMS, noise) → cut (V1-slim S1) | "Perforation leaks net push" |
| Grip, comfort | Handle Ø12–18 mm (paddle); nothing for the folding fan beyond `d_handle = 50 mm` | — |
| Noise | Measured only; a loud tone "may motivate a Pareto re-weighting" | — |
| Durability | 30-minute wave; ≥ 3,000 open/close cycles | — |
| Safety | "drop test (light)" only | — |
| Cost | "$0 + Colab Pro subscription" | Student budget |

## 6. Success criteria and tests

- **R11 Phase 6:** anemometer on a 3×3 grid at 300 mm; IMU on the handle; `J_fan_measured / W_cycle`
  against the flat baseline, "Target: >15% improvement"; kinematics check; static deflection; 30-minute
  fatigue plus a 5-minute hard segment; click life ≥ 3,000 cycles; smoke; microphone.
- **Click (Spike 0.4):** clearance 0.15–0.20 mm, force 0.5–2 N, 1,000 cycles, "alignment gap variation
  < 1 mm", and `F_friction_cumulative ≥ 2 × F_inertial_at_click`.
- **2026-05-13:** all instrumented measurement deferred; the flat baseline print retained. Ship test:
  "someone else hand them fans without naming them; stopwatch-paced 20 strokes; 1-5 score on airflow /
  weight / sound / aesthetics; repeat on a different day". One design printed twice as a noise check.
- Deferred: inertia pendulum, anemometer and IMU baseline, three-copy print noise, designed lock.

## 7. Alternatives considered and why rejected

| Alternative | Where | Reason on record |
|---|---|---|
| Paddle fan | v1–v5 chose it; R5 dropped it | None beyond "the folding fan IS the project" |
| Sticks and glued fabric leaf | R5–R7 design | **None.** "Superseded" |
| Printed TPU membrane | R8 | "membrane-folding paradox (3D corrugation cannot print flat)" and "TPU spring-back"; also FSI and multi-material complexity. Each is one line; no fuller account exists |
| Compliant panel | R9 sub-study | Dropped despite a "10-30% passive-compliance upside" (bak L249) |
| Print-in-place, living hinges | v7 | Stiffness conflict; no per-rib TO |
| TO on the panel (two variants) | R9–R10 | Steady CFD "cannot capture asymmetric drag"; aero and structure "entangled" |
| Rib-mounted click | R11 | "geometrically impossible" |
| Active lock, open stop | R11 | Deferred to V2; V1 relies on "reinforcement strip + click-feature friction" |
| Magnetic catch | R11 | Kept as fallback |
| Printed seal, overlap or interlock between blades | — | Never discussed |

## 8. Promised in the plans, not delivered by the as-built fan

| Promise | Plan text | As built (from round 1) |
|---|---|---|
| Closed surface | "quasi-continuous corrugated aerodynamic surface"; "No flexible membrane, no porous surface, no gaps to model"; "adjacent blades meet edge-to-edge (no inter-blade gap)" (§1.1, §2.5) | Seams gap by millimetres |
| Click joint holds the fan open | Chamfer plus detent at the tips, 0.5–2 N | Detent "cannot be a hard stop"; no open stop |
| Mass | < 100 g (earlier < 60 g) | 212 g |
| Folded stack | 22–42 mm, "≤50 mm target is recovered" | 71.8 mm overall, ~30 mm at the hub |
| Material | PETG; PLA "prototype only" | PLA, 15 % infill |
| No glue | "No fabric, no TPU, no glue" | Glued seam strip proposed (ADR-0010) |
| Gain over flat baseline | 15–30 %, later "feels better", blinded | Not yet tested |

The closed-surface promise was weak in the plan itself. The same document has a "0.5 mm gap" term in the
panel width (§2.1), a click only in the last 10 mm of the tip, "Microscale gaps at click seams may permit
small flow leakage" (§3.2.2), and blades on different z-levels. The 2D model flattened the stack because
otherwise it "produces non-corrugated open-Venetian-blind physics with through-gap leakage that the real
corrugation does not have" (L2167). That sentence assumed the leak away; the print showed it.

## 9. Contradictions

### Between these documents and the owner's statement

| Owner | Documents |
|---|---|
| Rigid blades were chosen to print the entire fan | Not stated. Written reasons are the membrane-printing problem, spring-back, and dropping FSI. The R7→R8 swap of glued fabric for printed TPU is consistent with the owner **[inferred]**. R5–R7 had a glued leaf by design |
| Entire fan printed | Metal pin mandatory from R11; magnets and lubricant allowed |
| No gaps | Promised in words, not secured by the geometry; R11 also encouraged through-holes until V1-slim |
| Maximise wind over both strokes | Signed net flux toward the user: the return stroke subtracts, and a symmetric fan scores zero by design |
| Minimise swing effort over time | Present as the `eta_fan` denominator since R1; never optimised. Inertia stood in for it, and the plan itself showed inertia does not set cycle work |
| TO for minimum mass with integrity | TO minimised compliance at a fixed 40 % fill, on ribs only |
| Weight as a cap | Agrees with R11. Disagrees with v1–R10, where mass was a goal |
| Compare with the 126 g store fan | No plan compares with any bought fan |

### Between these documents and round 1's README

- **Leaf candidates.** Round 1 keeps "Leaf on printed sticks" open as an equal family and prices its
  effort advantage. Under the owner's rule it is admissible only after a printed gap-free design is shown
  impossible. No plan revision ever attempted a printed seal, so that has not been shown.
- **"The glued-leaf option is recorded only as superseded."** Confirmed. Add: the leaf was replaced by a
  printed membrane first, and v7 weighed and rejected print-in-place.
- **"Signed thrust… may be a third objective error."** The sign was a deliberate, user-approved lock, not
  an oversight. It rests on one asserted mechanism ("asymmetric drag… makes hand fans work") that no plan
  tested. The owner's statement now sides with round 1's doubt.
- **Weight.** Round 1 leads with 212 g against 23.6 g. The plans treat mass as a bound whose purpose is to
  stop absurd designs, and the owner's reference is the 126 g fan.
- **Effort model.** Round 1 uses push-only inertial work. R11 §6.4 says inertial work nets to zero over a
  cycle and that cycle work is aerodynamic. Neither has been measured.
- **"No goal ever said better than a fan you can buy."** Confirmed for every document read here.

## 10. Gaps

- R7–R10 texts are absent; the fabric→TPU→rigid reasoning rests on five one-line notes.
- Most of `report-final.md` L669–3805 and all of `docs/history/` were read by delegated readers; I
  re-checked the quotes this report leans on, not every citation.
- ADRs, `locks_index.md`, `V2_plan.md` and the backlog are covered by the companion report.
