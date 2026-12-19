# Architecture review 2026-12-18 — 10. Vision, requirements and state, from the current documents and code

Scope: a reconstruction, not a decision. Sources are the current-era documents (ADRs 0004–0012, V2 plan
and backlog, print guide, W0/W1 logs, seam research, locks and spec) and the code that defines the
objective and the locked constants. The R11 plan, its summaries and `docs/history/` are covered by a
separate report and are cited here only where a current document quotes them.

Items marked **[inferred]** are my reading. Everything else was read in the file cited.
Nothing was run; no number was re-derived.

The owner's statement this report is checked against (2026-12-18, paraphrased closely in the brief):

- The whole fan is to be 3D printed. Rigid blades were chosen over sticks-and-leaf for that reason. A
  glued film seal is a non-printed patch. It is acceptable only if no printable design can fold and open
  with no gaps.
- "A 3D printable fan that is optimized using AO for maximum wind, and TO for minimal mass/weight while
  preserving structural integrity … maximize swing wind and minimize effort including up and down
  swinging continuously for some time, not just maximizing the up swing or the down swing."
- 212 g is not far above the 126 g party fan. Focus on the optimization rules, with perhaps a cap on
  total weight.

## 0. Findings in brief

1. **The coded wind objective is a signed cycle-mean of one force component.** It averages over full
   cycles, so both strokes are in the window. But the two strokes enter with opposite signs. A fan that
   blows equally hard on the up swing and the down swing scores about zero. A flat blade scores about
   zero. The metric rewards only the *difference* between the strokes. This matches the owner's "over
   continuous up and down swinging" for the averaging window, and conflicts with it if "wind" means air
   moved on both strokes. The owner has to say which is meant (§3.6).
2. **Effort was never in the V1 objective.** The optimizer saw wind, a solid-mass estimate and a plate-flex
   proxy. Effort exists only as an after-the-fact inertial calculation (W1). The V2 plan's objective
   (D1: wind ÷ work per cycle, both push-only and push + brake, plus the two as separate Pareto
   objectives) is consistent with the owner's statement, and is not yet implemented.
3. **The TO as coded does not minimize mass.** It minimizes compliance at a fixed volume fraction and
   tries a ladder of fractions against a screen. All 8 designs failed the screen and fell back to the
   largest fraction (0.6). The V2 plan's D5 (`min mass s.t. stiffness, buckling, stress`) is what the
   owner describes; it is planned, not built.
4. **"Fully printed, single material" is a recorded rule since R11**, with one recorded exception (a
   steel or brass pin). The V1.1 seam strip (ADR-0010, accepted) is film and glue. Neither ADR-0010 nor
   ADR-0012 mentions the rule or records a search for a printed alternative that failed. The owner's
   condition for accepting a seal ("only if no printable design works") has not been tested or argued
   in any document.
5. **Printed stops and printed ties were proposed in the seam research and none was built.** One (a
   steeper recess wall) was provisionally accepted in ADR-0010 and dropped the same day by ADR-0012 in
   favour of the strip.
6. **The 300 g cap is not enforced anywhere.** It is a reported reference. Its own docstring calls it
   "NOT a practical hand-fan mass".
7. **Round 1's ranking depended on non-printed parts.** Its three top-scored candidates (paddle with
   film, sticks with glued leaf, ribs on fabric) and its "leaf leads on effort" conclusion all need film,
   fabric or glue. Its framing of 212 g as disqualifying depended on treating low mass as the goal.
   Its question about the signed objective stands and is reinforced by the owner's wording.

## 1. Goals as currently stated

### 1.1 Wording, by document

| Date | Statement | Source |
|---|---|---|
| 2026-05-13 | "V1 is a sim-only + qualitative-feel project." V1 ships "a printable, manufacturability-validated fan design that subjectively feels better than the printed flat-panel baseline." A measured `J_fan / W_cycle` ratio is explicitly a V2 deliverable | `phase_logs/phase_0_signoff.md` lines 7, 13, 21 |
| 2026-07-19 | "Binding direction: aero drives; structure serves it … TO-before-AO is rejected" | `blade_architecture_redesign.md` §6 |
| 2026-07-26 | Product goal restated as "an aero-first 3D-printed folding fan judged by a blinded A/B feel test vs. a flat-panel baseline" | ADR-0004 header |
| 2026-08-06 | Operator directive: "minimize material while preserving structural integrity + wind (`J_fan`) + stiffness" | `V2_backlog.md` "TO objective is stiffness-/buckling-blind" |
| 2026-11-24 | "Objective framing (operator): maximize wind and minimize effort over a sustained wave (about a minute) — the plan's `J_fan / W_cycle`" | `V2_backlog.md` "V1 fans printed at 15 %" |
| 2026-11-24/25 | "V2 finds the blade design — thickness, shapes, curves, surfaces and inner structure — that maximizes wind per unit effort over sustained waving (about a minute)", with ML surrogates and GPUs, AO and TO together | `V2_plan.md` §0 |
| 2026-11-24 | V2.5: "V2 first finds the design … Lights come after, fitted to that design, and must not compromise it." | `V2_backlog.md` "V2.5 — Lit blades" |
| current | "V2: wind per unit effort with ML surrogates and GPUs, shape and structure together" | `CLAUDE.md` §1 |

Two things are consistent across all of these: the fan is 3D printed and folding, and wind comes first.
The owner's 2026-12-18 statement adds nothing that contradicts the V2 plan's §0. It sharpens three points
the plan leaves loose: what "wind" is over two strokes, that TO means minimum mass under an integrity
constraint, and that a weight cap may be wanted.

### 1.2 Operator decisions on record (dated)

| Date | Decision | Source |
|---|---|---|
| 2026-05-13 | All instrumented measurement deferred to V2; ≥ 15 % target suspended | `phase_0_signoff.md` |
| 2026-07-19 | Aero-first; lean codec with a free panel grid | `blade_architecture_redesign.md` §6, §7 |
| 2026-07-26 | Whole-fan objective; periodic-cascade interaction "deferred per the user" | ADR-0004 B3, §3 step 1 |
| 2026-07-29 | Trapezoid blade; 12 blades fixed; 220 mm; mass cap 300 g; mass "is a soft Pareto objective … never a feasibility veto" | ADR-0005; `blade.py` `feasible()` |
| 2026-07-30 | Wrist-to-tip lever 0.27 m; blade count "EXACTLY 12, always"; meridian range ±20 mm, 90 mm stack kept | ADR-0005 "Resolved"; `blade.py` |
| 2026-08-05 | Blade length should be the developed (arc) length | `V2_backlog.md` |
| 2026-08-06 | Stiffness as an explicit TO objective | `V2_backlog.md` |
| 2026-11-23 | Print-only changes: 20 % thinner ("the design felt bulky"), flat overlap strips, 13.09° opening | `print_guide.md` §4c |
| 2026-11-24 | Keep 15 % grid infill | `print_guide.md` §2b |
| 2026-11-24 | D1: compute push-only and push + brake, "decide only if they rank designs differently". D2: extended codec first, then free-form; two-face asymmetry in V2. D6: A100/G4-class GPUs. V2.5 lights after V2 | `V2_plan.md` §2, §5 |
| 2026-11-25 | Review order adopted: ground truth → inertial effort → CFD rebuild → whole-fan/flex → size the space. Flat control = same reach and true wall | `V2_plan.md` §5 |
| 2026-12-18 | ADR-0009 (tail), ADR-0010 (stop and seal direction), ADR-0012 (22 mm tail, detent unchanged) accepted. ADR-0011 proposed | `docs/adr/` |

Still open in the plan: "whether the stroke itself becomes asymmetric in the objective" (`V2_plan.md` §5).

## 2. "Fully 3D printed"

### 2.1 What the documents say

| Statement | Source |
|---|---|
| "a **fully 3D-printed single-material PETG folding fan** with discrete V-unit blades" | `report-final.md` line 12 |
| "Single-material PETG except for the pivot pin (steel or brass, ~2.5 g) — Drops multi-material, TPU, AMS toolchanger complexity." | `report-final.md` line 32 |
| "N single-material PETG blades + 1 steel or brass pivot pin … No fabric, no TPU, no glue, no living hinges, no FSI." | `report-final.md` line 94 |
| "Material: single-material PETG except steel or brass pivot pin (~2.5 g; PETG pin not permitted)"; "Pin: 3 mm steel or brass rod, ≥ 45 mm long" | `effective_spec.md` "Architecture" |
| "Multi-material printing … V1 explicitly rejects this (single-material PETG except the steel/brass pin); V2 stays single-material. V3 could revisit" | `V2_backlog.md` "Out-of-scope" |
| What still binds: "single-material FDM printability (PLA or PETG), the hold detent, 12 blades" | `V2_backlog.md` "ML-driven TO + AO" |
| "Product-defining constraints, not simplifications to remove: … a pin pivot through the boss … single-material FDM printability; the open/closed hold detent." | `V2_plan.md` §4 |
| "Thread 12 blades on a Ø3 mm steel/brass pin … Cap both ends (cap / washer / push-nut)" | `print_guide.md` §4 |
| As built: "The screw and the stack at the base were tight" (the pin is a screw) | `v2_w0_ground_truth.md` §4 |

So the rule as recorded is: every part printed in one material, except the pivot pin and its end caps,
which are bought metal hardware. No document states the *reason* the owner now gives (rigid blades were
chosen so the whole fan could be printed). The recorded reasons for rigid blades are modelling ones
(`1_decision_audit.md` §4). **[inferred]** The owner's statement is therefore new information about
intent, not a restatement of a documented requirement.

Departures from the rule already on record:

- **Material:** printed in PLA, not the PETG the TO and its stress checks used (`print_guide.md` §2a).
- **Assembly hardware:** screw or pin plus caps. Allowed by the rule.
- **V1.1 seam strip:** film or paper plus adhesive on all 11 seams (ADR-0010, ADR-0012). Not allowed by
  the rule as written ("no glue").
- **Older backlog entry:** "Magnetic-catch alternative (embedded N52 neodymium discs …)" as a V2 lock
  option (`V2_backlog.md` "V2 designed lock mechanism"). Non-printed, never built.
- **V2.5 lights:** LEDs, wire, fibre, cells. Non-printed by nature; the backlog says they "must not
  compromise" the V2 design.

### 2.2 How ADR-0010 justified the strip against the rule

It did not address the rule. The ADR's reasons are functional:

- "The dome detent cannot be a hard stop … The blades lift easily, so a dome only sets where the fan
  rests."
- The strip "stops the fan by tension in the plane of the blades, which a dome cannot do. It also covers
  the seam. It is fitted after printing, so it does not change the printed geometry."
- "Sealing is a V1.1 requirement if the sealed-only test supports it." If the test says the gain came
  from tying, "the strip is replaced by a tie".
- Open: "Strip material and adhesive for the real build."

ADR-0012 then made the strip the only open stop ("The seam strip sets the open angle, not the detent")
and kept a contingency: "If the sealed-only test on V1.1 rules the strip out … V1.1 needs a different
in-plane stop."

Neither ADR cites `report-final.md` §1.1, `V2_plan.md` §4 or the single-material rule. Neither records
that printed alternatives were tried and failed. The seam research's own adversarial review concluded
"The seam strip should not go first" (`3_challenge.md` §J).

### 2.3 Printed measures against gaps that were actually tried

All three are in the printed fan 00 and all predate the seam research:

| Measure | Date | Result recorded |
|---|---|---|
| Boss made flush with the blade so neighbours touch at the hub (was a 0.65–0.9 mm gap) | 2026-11-22/23 | "no gap next to the hub" by rigid check (`print_guide.md` §1, §4b) |
| Overlap strips flattened to boss thickness (`--flatten-overlap`) | 2026-11-23 | Rigid check: 89 % of the open overlap touching flat on 00 (§4b) |
| Opening reduced 13.29° → 13.09° so the overlap reaches the tip | 2026-11-23 | Design overlap 0.6 mm at r = 218 mm (§4c) |
| Outcome on the assembled fan | 2026-11-25/29 | "neighbouring tips barely overlap, and a little light comes through the open seams. The seam gap is the blades not lying against each other along the overlap"; 5 mm tip lift by blade bending; fan opens to ~146° (W0 §3, §4) |

`src/fanopt/geometry/fan_seal.py` is a fourth printed approach in code: it computes the z-gap between
deployed neighbours (`gap = layer_spacing − local_thickness`) and thins the ribs to close it. It is an
analysis helper, not the strip. No document records its use on the printed files. **[inferred from the
absence of a reference in `print_guide.md`]**

### 2.4 Every option in the seam research, with its recorded verdict

S = open stop, L = seal, T = out-of-plane tie. "Verdict" is the latest one on record; where
`3_challenge.md` disagrees with reports 1 or 2 the README says the challenge wins.

| # | Option | Printed? | S / L / T | Recorded verdict |
|---|---|---|---|---|
| 1 | Seam strip in the interface (film glued A-back to B-front) | **No** (film + glue) | ✓ / ✓ / ✗ | Brainstorm: "Is the seam strip best? No, not on present evidence." Challenge: "should not go first"; a stop and seal only unless preloaded. Adopted regardless as the half-pitch strip (ADR-0010, ADR-0012) |
| 1b | Half-pitch strip with detent preload (`4_half_pitch_strip.md`) | **No** | ✓ / ✓ / ~ | "not built or tested yet"; cautions: weak bumps, adhesive creep. Current V1.1 direction |
| 2 | Back-face wrap strip | **No** | ✓ / ✓ / ~ | "Strictly better than #1 on paper"; challenge's choice if leakage is shown |
| 3 | Double film flapper seal | **No** | ✗ / ✓ / ✗ | Seal-only test device; flutter and snag risks |
| 4 | Magnets in the overlap (r ≈ 120–150) | **No** (hardware, glued) | ~ / ~ / ✓ | Challenge ranks it first as the tie: "the one tie here that the seam play does not defeat"; retrofit as written props the seam open, fix given; "Never drill fan 00" |
| 5 | Pin-centred arc dovetail rail | **Yes** | ✓ / ✗ / ✓ | "printable but fiddly", reprint only, r ≲ 130 mm, residual tip gap 5–7 %. Challenge accepts the kinematics. Not ranked for V1.1; no rejection recorded |
| 6 | Tip claw in a tip-end arc groove | **Yes** | ✓ / ~ / ✓ at tip | Challenge: "Not valid on the printed blade" (tip is a chord, 0.6 mm cap, 0.7 mm overlap); "a V2 or late-V1.1-reprint item" |
| 7 | Sawtooth (vertical-wall) open recess | **Yes** | ✓ / indirect / ✗ | Recommended by the challenge for the reprint. ADR-0010 decision 1 included "make the recess wall steeper on the over-open side" (provisional). **Superseded by ADR-0012**: detent unchanged, strip sets the angle. Never printed |
| 8 | Smaller open angle plus a hard stop | Geometry yes; retrofit tether no | ✓ / ✓ static / ✗ | Challenge: "no clear seal benefit"; worth it only as a prerequisite for tip features |
| 9 | Wider tip (51 → 59 mm, 8 mm tip overlap) | **Yes** | ✗ / ✓ static / ✗ | "+27 g fan", tip inertia +18 %; "Prefer #8 for V1.1". Prior-art report lists "≥ 3–5 mm overlap at the tip" as a V2 planform item to trade in the optimizer |
| 10 | Hooked edge lips | **Yes** | ✓ / ✗ / ✓ | Brainstorm: "geometrically impossible". Challenge: "Partly right, wrong as a blanket rule" — facing L-hooks inside the interface engage |
| 10b | Hooked detent (mushroom bump under an undercut ledge) | **Yes** | ✓ / ✗ / ✓ | "a modest edit to `blade_detent.py` … printable"; listed for reprint "V1.1b". Not built. PLA hook breakage warning from a published print-in-place fan |
| 11 | Pressure-closed lap seams | **Yes** | ✗ / ✗ / ✗ | "fails": 50–100× too weak, and the sign flips each half-stroke |
| 12 | Felt or brush strip | **No** | ✗ / ~ / ✗ | "Reject" (stack grows 6–11 mm) |
| 13 | Printed compliant wiper lip | **Yes** (PLA); TPU variant is multi-material | ✗ / ~ / ✗ | Cannot pressure-seat (about 1000× too stiff), PLA creeps. "Low" |
| 14 | Elastic membrane or tie | **No** | ✗ / ✗ / ✓ | "fiddly. Low." |
| 15 | Across-blade camber that nests | **Yes** | — | "Dead for V1.1" (only a surface of revolution nests). "Worth revisiting in V2 only with a non-pin fold" |
| 16 | Rigid inner sticks plus pleated leaf | **No** | ✓ / ✓ / ~ | "It is really the V2 architecture, not a V1.1 fix"; prior art: "This changes the product, so it is the owner's call" |
| 17 | Change the stroke | n/a | — | Diagnostic, "not a fix" |
| 18 | Guard sticks or outer-blade tether | Tether no | ~ / ✗ / ✗ | Cheap retrofit stop only |
| — | Tighter recess clearance (0.15 → ~0.05 mm) | **Yes** | removes play | In ADR-0010 decision 1 (provisional); superseded by ADR-0012 |
| — | Printed stud in an arc track; stopper pins; alternating tall/short ribs (published printed fans) | **Yes** | ✓ / ✗ / ✓ or ✗ | Prior art only; a printed print-in-place fan's author warns the tabs break |
| — | Directional barb field in the overlap (feather analogue) | **Yes** | ✓ / by contact / ✓ | Speculative; needs ≥ 3 mm overlap, so inboard of r ≈ 165 mm on this planform |
| — | Continuous outer "leaf ribbon" | **No** | ✓ / ✓ / ~ | Folding-compatible after the challenge's correction; same slack problem |

Reading of the table:

- **Printed open stops exist on paper** (7, 10b, 5, 6 with a redrawn tip). None has been printed. The
  only stated reason for not using the simplest (7) is ADR-0012's argument that the strip already sets
  the angle and that over-opening usefully preloads it.
- **A printed seal is the weak spot.** The printed options that seal are static laps (8, 9, and the
  already-applied flat overlap). The research's physics note says every seam is pulled open once per
  cycle whichever way the fan moves, so a lap alone does not hold blades in contact; that needs a tie
  (5, 6, 10b are the printed ones).
- **No document asks the owner's question directly:** is there a fully printed blade set that folds and
  opens with no gaps? The research was scoped to retrofits on fan 00 and a V1.1 reprint, and it mixes
  printed and non-printed options without separating them. **[inferred]**
- The research itself says the 0.8 m/s taping gain is not established: "The models offer no mechanism
  for more than about 0.2–0.3 m/s … most of the 0.8 m/s may be stroke change … or noise"
  (`3_challenge.md` §C).

## 3. The objective as coded

### 3.1 The set-up the CFD assumes

| Item | Value | Where |
|---|---|---|
| Body | One isolated rigid blade, solid, radial extent along +x, root at the pin (x = 0) | `blade.py` `BLADE_ROOT_RADIUS_M = 0.0`; `blade_verify.py` docstring: "The blade's radial extent runs along +x, so the fan stroke is a pitch about +y through the origin" |
| Motion | Rigid pitching about the +y axis through `MOTION_ORIGIN = (0, 0, 0)` | `fan3d_unsteady.cfg.j2` lines 79–82; `render_unsteady_cfg` defaults `motion_origin_* = 0.0` |
| Amplitude, frequency | ±40° (`THETA_MAX_RAD = 0.6981`), 2 Hz (`F_WAVE_HZ = 2.0`), sinusoidal; `PITCHING_OMEGA = (0, −12.566, 0)` | `schema.py` lines 265–292 |
| Air | Still air (`MACH_NUMBER= 1e-9`), laminar (`KIND_TURB_MODEL= NONE`), compressible solver with low-Mach preconditioning | cfg lines 46–63 |
| Where the user is | At +z. `THRUST_DIR = (0.0, 0.0, 1.0)  # t̂ = +ẑ (user-ward)`; "Air flows -z relative to a stationary fan swept +z toward user." | `j_fan.py` line 51; `schema.py` line 295 |
| Time step, cycles | `dt = T/200`. Campaign (coarse) tier: 3 cycles, 30 inner iterations. Fine tier: 5 cycles, 60 | `j_fan.py` `STEPS_PER_CYCLE`; `phase5.py` `VerifyConfig` |

In words: the blade lies along x, its broad faces point along ±z, and it flaps toward and away from a
user who is facing the broad face. This is a wrist-flexion stroke. Forearm rotation, sideways fanning
and any elbow motion are outside the model (`V2_backlog.md` "Multi-DOF wrist motion" is V3).

Two known departures from the intended set-up:

- **Pivot.** The spec intends "Wrist origin: world (0, 0, 0); pivot at (+0.05, 0, 0)"
  (`effective_spec.md`), and the cfg comment says "pitching about the wrist axis (+y) at the wrist-grip
  point". The live blade's root is at the origin, so the simulated rotation is about the **pin**. ADR-0004
  N4: "pitch is about `MOTION_ORIGIN=(0,0,0)` (the pin), not the wrist; V_tip/Re use a 0.25 m lever the
  motion never has (~20% operating-point offset …)". I did not open `blade_cad.make_blade_solid` to
  confirm there is no x-offset; ADR-0004 and the constants above say there is none.
- **Whole fan.** One blade at the centre position, then multiplied by 12. The other eleven sit at up to
  ±73° from the stroke's centre line and overlap their neighbours; none of that is simulated.

### 3.2 What `J_fan` is, line by line

1. `blade_aero_3d.evaluate_blade_aero_3d` reads one column of SU2's `history.csv`:
   `series = parse_su2_unsteady_force_series(hist, force_candidates=_THRUST_Z_CANDIDATES)` with
   `_THRUST_Z_CANDIDATES = ("CFz", "CZ", "Fz", "Aero_CFz", "CForce_z")`.
   This is the **z-component of the force coefficient on the blade's surface**, in the fixed (world)
   frame, at each time step. It is not the plane momentum flux that the docstring of `j_fan.py`
   describes (ADR-0004 calls that "the never-wired plane-flux path").
2. `red = reduce_cycles(series[-expected:], steps_per_cycle=STEPS_PER_CYCLE, n_discard=1)`.
   Inside: `per_cycle = retained.mean(axis=1)` and `j_fan = float(per_cycle.mean())`.
   This is a plain **signed mean over whole cycles**, first cycle discarded. At the campaign tier that
   is cycles 2–3 (400 samples); at the fine tier cycles 2–5.
3. `Blade3DObjective.__call__` returns
   `(whole_fan_j_fan(per_blade, params.blade_count), estimate_mass_kg(params), blade_panel_deflection_m(params))`
   with `whole_fan_j_fan = per_blade_thrust * blade_count` and `metric: str = "mean"`.
4. The alternative reduction, called "peak", is `np.clip(retained, 0.0, None).mean(axis=1)`: the mean
   of the positive half only. It was computed and rejected: "peak is ~equal across designs (dominated by
   instantaneous stroke force, not net wind)" (`blade_objective_3d.py` docstring).

Properties that follow:

- **Signed.** Force toward +z counts positive, toward −z negative.
- **The two strokes cancel.** On one half-stroke the blade pushes air one way, on the other half-stroke
  the other way. Only the imbalance survives the mean. The audit puts the surviving part at "a ~2-7%
  residual of a huge ±2e12 added-mass oscillation" (`audit_2026-08…md`).
- **A flat blade scores about zero.** Measured in the N1 runs: flat −3.9e10 against a peak of 7.8e11;
  a dished rib +1.38e11 (ADR-0004 "N1"). The audit reads it as: "a flat blade nets −3.9e10 (air pushed
  *away*), a cupped blade nets +1.4e11 (air pushed *toward* you) — real aerodynamic rectification".
- **Shapes can score strongly negative.** Stage-2 probe: "mid_bump / hub_heavy −2.0e12 → tip_heavy
  +1.79e12 … a mid-radius bump or hub-loaded wave makes net wind in the WRONG direction" (ADR-0004).
- **No physical units.** "`J_fan` has no physical units. The unsteady runs use Mach 1e-9 with a
  'freestream pressure = 1' reference; values near 1e12 are scaled coefficients, not newtons"
  (`V2_plan.md` gap 4).
- **Nothing about the user's face.** The number is a force on the blade. No velocity is sampled at any
  point in front of the fan.

Two things I could not settle from the documents: **[both inferred]**

- Whether a positive `CFz` as SU2 writes it (force on the body) means air pushed toward +z or toward −z.
  The documents assert "positive = toward the user"; I found no test or derivation that ties the sign
  of the history column to the direction of the air.
- Which face of the printed fan is the +z face. A fan turned over has the opposite sign of `J_fan`.
  `print_guide.md` records the opening direction but not which face should point at the user. With a
  signed objective this matters for every physical test, and Round 1's "flip test" is the direct check.

### 3.3 What else the optimizer saw

`Blade3DObjective` returns three numbers and the campaign treated them as Pareto objectives:

| Returned | What it is | Limits |
|---|---|---|
| `whole_fan_j_fan` | §3.2 | Rigid, isolated, pin axis, unitless |
| `estimate_mass_kg` | Solid PETG volume × 12, analytic | Solid; every searched design was 349–598 g, "over the 300 g cap as a solid; none is the blade as printed" (`V2_plan.md` §1) |
| `blade_panel_deflection_m` | Clamped-plate formula at `AERO_PRESSURE_PA = 10.0`, area-weighted over the thickness grid | "A soft Pareto proxy; real structure is Phase-2 TO's job" |

Hard gates before the CFD: `feasible(params)` (fold stack height and containment) and
`fold_collision_clear(params)` (the analytic fold gate). Failures return NaN.

**Effort is not among the returned values.** The older spec listed "minimize I_wrist about +y" as an
objective with the rationale "peak felt torque, NOT cycle work" (`effective_spec.md` "Constraints and
Pareto"); the live objective replaced it with solid mass.

### 3.4 The effort model (`physical/print_effort.py`, used only after the campaign)

- **Geometry:** "The fan is the blade repeated `blade_count` times about the pin (z axis), spread evenly
  about +x; the wrist axis is +y through `(−wrist_offset_m, 0, 0)`." `wrist_offset_m = D_HANDLE_M =
  0.050` in `scripts/rerank_v1_effort.py`. So effort *is* taken about the wrist, 50 mm behind the pin,
  while the CFD rotates about the pin.
- **Mass:** each design's thickness field scaled to a common mean wall (2.47 mm), priced with a fitted
  slicer model `ρ · (min(t, wall) + core · max(t − wall, 0))`; fitted wall 2.01 mm, core 10 %, PLA
  1.32 g/cm³ (`v2_w1_inertial_effort.md` §2).
- **Work:** `push = inertia_kgm2 * theta_max_rad**2 * omega_rad_s**2` and `return push, 2.0 * push`.
  Docstring: "the inertial torque does `I θ_max² ω²` of positive work per cycle (speeding the fan up
  twice) and takes the same back braking it: push-only = `I θ_max² ω²`, push + brake = twice that."
- **Both conventions are computed** and are proportional, so they rank identically.
- **Left out:** aerodynamic torque ("No aero torque yet (W2)"), the hand and forearm ("not included
  (same for every design)"), any elastic energy return, gravity, grip force, and any fatigue or time
  effect. "A minute of waving" is therefore just 120 × one cycle: "~52 J per minute".
- **Result:** inertial work 0.41–0.50 J per cycle across 750 designs, ±4 %; ranking by `J_fan` ÷
  inertial work has Spearman 0.999 against `J_fan` alone. "Inertia cannot tell shapes apart; what can is
  the **aero** part of effort … which needs the CFD moment history (W2)."

### 3.5 What V2 plans for the objective (not built)

D1: "Objective: wind ÷ effort per cycle (`J_fan / W_cycle`). `J_fan` = signed cycle-mean thrust
(ADR-0004), in newtons (D9). `W_cycle` … = work per cycle at the wrist (D7): inertial torque … + aero
torque (from the CFD moment about the wrist axis, W2) … compute both push-only `∫ max(τω, 0) dt` and
push + brake `∫ |τω| dt`; decide only if they rank designs differently … Keep wind and effort as two
Pareto objectives as well as the ratio." (`V2_plan.md` §2)

Note that D1 **keeps the signed cycle-mean** as the wind term.

### 3.6 Does "maximize wind over both the up and the down swing" match the code?

**Partially. It matches on the window and conflicts on the sign if both strokes are meant to count.**

| Aspect of the owner's statement | Coded V1 | Planned V2 (D1) | Verdict |
|---|---|---|---|
| Evaluated over continuous swinging, not one stroke | Mean over whole cycles after a start-up cycle | Same | **Matches** |
| Wind from the up swing and the down swing both count | They count with opposite signs and cancel; only the imbalance scores. A symmetric fan scores zero however much air it moves | Same (signed mean kept) | **Conflicts**, if "wind" means air moved on each stroke |
| "Not just maximizing the up swing or the down swing" | The rejected "peak" metric was exactly a one-direction measure; the adopted mean is not | — | **Matches** in the narrow sense that no single stroke is optimized alone |
| Effort minimized, counting both strokes | Not in the objective. W1 computes inertia-only work afterwards; push + brake available | Work per cycle at the wrist, inertial + aero, both conventions | V1 **absent**; V2 **matches** once built |
| "For some time" | No time dependence; per cycle | "about a minute" in words, per cycle in the formula | Matches only as a per-cycle average. No fatigue or comfort term |
| Maximize wind *and* minimize effort | Three-objective Pareto without effort | Ratio plus the two as separate objectives | V2 **matches** |

The documents themselves disagree about what the signed metric means for the two strokes:

- The audit and ADR-0004 treat the signed mean as correct because it is "physically the net directed
  wind", and they state that an unsigned reading "is ~equal across all designs" (`V2_backlog.md` Spike
  0.3 correction).
- An operator note of 2026-07-19 takes the one-direction view outright: "A biconvex `)(` blade generates
  ≈ the same airflow on the up-stroke and the down-stroke — but you only *want* airflow on the productive
  (down) stroke." (`V2_backlog.md` "Effort-minimizing asymmetric two-face blade")
- A backlog entry describes the current metric the opposite way from the audit: "the symmetric metric
  rewards equal forward/backward drag" (`V2_backlog.md` "Asymmetric-stroke physics in J_fan"). Under the
  code as it stands, equal forward and backward force gives zero.
- Round 1's README: "A flat fan has zero signed cycle-mean thrust by symmetry, yet every commercial fan
  is flat and cools people … This may be a third objective error."
- The one physical instrument used so far, a vane anemometer in average mode held a few centimetres
  from the fan, is not a signed-thrust instrument in any verified sense; Round 1 notes it "over-reads
  to-and-fro flow, or both".

**What the owner would need to decide** (each changes what the optimizer chases):

1. **What "wind" is.** (a) Net air pushed toward the user over a cycle, signed — the current metric; a
   flat fan is worth nothing. (b) Air speed or momentum arriving at the user's face regardless of which
   stroke made it — needs a quantity sampled in front of the fan (the spec's 600 × 600 mm plane at
   300 mm exists in `j_fan.py` and was never wired to the 3D runs). (c) Total air set in motion on both
   strokes, unsigned — the audit's data say this barely distinguishes shapes.
2. **Where the user is and how the fan is swung.** The code fixes the user at +z facing the broad face
   and the stroke as ±40° wrist flexion at 2 Hz about an axis 50 mm behind the pin (for effort) or at
   the pin (for the CFD). The real stroke has not been measured.
3. **Push-only or push + brake** for effort. Recorded decision: compute both and choose only if they
   disagree; they cannot disagree until aero torque exists.
4. **How wind and effort combine.** Ratio, two-objective front, or most wind under an effort cap. The
   plan keeps the first two.
5. **Whether there is a weight cap and its value** (§5).
6. **Whether "for some time" needs anything beyond a per-cycle average** (comfort, grip, fatigue). The
   only recorded complaints are comfort ones (§7).

## 4. AO and TO roles

### 4.1 As implemented in V1

**AO (shape).** A 33-knob codec (`CLAUDE.md` §1): five rib-meridian knots (±20 mm) with a
linear/smooth switch, rib thickness at hub and tip, a 4 × 3 panel offset grid, a 4 × 3 panel thickness
grid, and a ribbed/uniform switch. Bayesian optimization (BoTorch, TuRBO, async over three Colab
sessions) on the three objectives of §3.3. 838 runs, 805 designs, 751 finite; "BO's best 9.65e12 vs
Sobol's 6.33e12 … best found at run 377, nothing better after" (`V2_plan.md` §1). The audit's judgement:
"24 of 33 dims are the panel grid; the 12 panel-*offset* dims are near-inert", and the aero answer was
"tip-loaded gentle cupping".

**TO (structure), ADR-0007.** Per design, on the top designs by fine `J_fan`:

- Objective: multi-load **compliance minimization** at a fixed volume fraction (SIMP, OC update).
  `blade_topopt.py` line 17: "SIMP OC loop, multi-load compliance min".
- Loads: "the four locked cases (productive / return / inertial / click)", inertial load held at
  full-solid mass.
- Frozen: a solid skin on every air-facing face ("holes forbidden").
- "Structural integrity" check: a **screen, not a binding gate** — worst tip deflection under
  `DEFAULT_U_TIP_LIMIT_M = 1.0e-3` and worst von Mises under `SIGMA_Y_PETG_Z_PA / DEFAULT_STRESS_FOS`
  = 30 MPa / 2.0 = 15 MPa, over a ladder `DEFAULT_VOLFRAC_LADDER = (0.25, 0.35, 0.45, 0.60)`.
- "the binding structural certification remains the §59.5 combined-blade FEA gate … not yet built."
- Outcome: "8 designs, one setup, 40 iterations (not converged); all 8 failed the 1 mm tip screen and
  fell back to volume fraction 0.6" (`V2_plan.md` §1). ADR-0008 calls the 1 mm limit "arbitrary".
- What it produced: the outer part hollow with thin skins and no internal webs, "the direct, measurable
  cause of the observed high flex" (`V2_backlog.md`, 2026-08-06).

**Between TO and print**, by hand: edge ribs restored, tip cap, hub made solid, 20 % thinning, flat
overlap, 13.09°, 15 % infill, PLA. "Not checked by simulation: the stress of the thinner blade (hand
estimate: … blade 00's FOS ≈ 1.9 → ≈ 1.5)" (`print_guide.md` §4c). So the printed blade's integrity
rests on "The printed 00 pair … felt sturdy" (§2a), not on a passed check.

Against the owner's wording ("TO for minimal mass/weight while preserving structural integrity"): the
V1 TO did neither part as stated. Mass was a setting, and integrity was a screen that every design
failed.

### 4.2 As planned for V2 (`V2_plan.md`)

- **AO:** objective D1; pitch about the wrist (D7); whole fan (D8); newtons (D9); incompressible solver
  proposed (D3, ADR-0006); flex step across a stiffness spread (W3); extended codec then free-form (D2),
  with "Thickness floor from printing, not 3 mm" and wall loops and infill as design variables.
- **TO (D5):** "`min mass s.t. stiffness, buckling λ ≥ λ_min, stress ≤ σ_allow` (not compliance at a
  fixed 0.6); infill-aware material …; clamp + skin-freeze at the boss (~9 mm) …; run to convergence",
  first "as a thickness-map optimization on a shell model", GPU 3D SIMP "only if the shell result falls
  short". W7 is "Done when it beats V1 on mass at equal measured stiffness."
- **Together (W8):** staggered AO → loads → structure → mass and stiffness → AO, then joint. "Done when
  the loop converges and the result Pareto-dominates V1 on (wind, effort) with the structural gate
  passed."
- **What integrity will be checked against:** stiffness calibrated by the W0 tip-deflection test,
  buckling, stress. The deflection limit is meant to come "from physics, not a guess … derived from the
  Δ`J_fan`-vs-flex curve" (ADR-0008). None of the required measurements exists yet.

D5 is a close match to the owner's sentence. It is a plan entry, with no ADR and no code.

## 5. Binding constraints and caps

"Enforced" means code rejects or cannot produce a violating design. "Reported" means a number is
computed and nothing acts on it.

| Constraint | Current value | Where defined | Enforced? |
|---|---|---|---|
| Blade count | 12, fixed | `blade.py` `BLADE_COUNT = 12` | Yes, by construction (codec has no count dimension) |
| Blade length (pin to tip, radial) | 220 mm | `blade.py` `RIB_TIP_RADIUS_M = 0.220` | Yes, by construction |
| Planform | Trapezoid, root 12 mm at r = 0, tip 51 mm | `ROOT_HALF_WIDTH_M`, `TIP_HALF_WIDTH_M = 0.0255` | Yes, by construction. V1.1 adds a 22 mm tail at r < 0 (`blade_tail.TailSpec.length_m = 0.022`) |
| Opening pitch | 13.3° design (`INTER_BLADE_ANGLE_DEG`); prints built at 13.09° (144°) | `schema.py`; `--open-pitch-deg` | Design value by construction; the open angle of the real fan is not held (reads ~146°) |
| Fold: surface of revolution | Height is a function of true radius | `blade_cad` | Yes, by construction |
| Fold: stack height | ≤ 90 mm (`MAX_FOLDED_STACK_HEIGHT_M = 0.090`) | `blade.py` | Yes: `feasible()` → NaN in `Blade3DObjective` |
| Fold: no interpenetration | ≤ 0.05 mm | `blade_cad.fold_collision_clear` | Yes: gate before CFD |
| Fold clearance | 0.4 mm per interface in the search (`FOLD_CLEARANCE_M`); printed blades touch and press | `blade.py`; `print_guide.md` §4b | Search only |
| Containment (panel inside rib envelope) | margin ≥ 0 | `blade.py` `containment_margin_m` | Yes: `feasible()` |
| Rib thickness | 2–12 mm | `RIB_THICKNESS_RANGE_M` | Codec bounds. Printed blade ~2.5 mm |
| Panel thickness | 3–10 mm | `PANEL_THICKNESS_NOM_RANGE_M` | Codec bounds. Printed below the floor |
| Meridian amplitude | ±20 mm, 5 knots | `RIB_BOW_RANGE_M`, `RIB_BOW_KNOT_COUNT` | Codec bounds |
| Rib width | 4 mm root / 6 mm tip (H12) | `schema.py` | Fixed constants |
| **Total mass cap** | **300 g** (`MAX_TOTAL_MASS_KG = 0.300`) | `schema.py` | **No.** `mass_margin_kg`: "Reported margin only — NOT a feasibility gate." Used as a reference line in `campaign_analysis.py`, a flag in `scripts/smoke_test.py`, a count in `scripts/rerank_v1_effort.py` |
| Centre of mass from wrist | ≤ 160 mm (`MAX_R_COM_WRIST_M`) | `schema.py` | **No.** Counted in `rerank_v1_effort.py` only. V1 designs 141–148 mm |
| Stroke | ±40°, 2 Hz | `schema.py` | Fixed input to CFD and effort |
| Wrist to pin | 50 mm (`D_HANDLE_M`) | `schema.py` | Effort model only; CFD ignores it |
| No through-holes in the blade surface | — | Solid-surface codec; TO frozen skin | Yes, by construction |
| No hole through the rib; pin through the boss | Ø3 mm bore, Ø12 mm boss | `schema.py`; `CLAUDE.md` §9 | By construction |
| Single-material FDM | PLA or PETG | `V2_plan.md` §4; `V2_backlog.md` | **Document only** |
| Hold detent | 5 seats, 1.0 mm bump, 1.05 mm recess, 0.15 mm radial clearance, ≥ 0.8 mm wall | `blade_detent.DetentSpec` | Yes in the print build (raises if a blade is too thin for it). Not in the search |
| TO screen | tip < 1 mm; von Mises < 15 MPa | `blade_topopt.py` | No (screen; all failed) |
| Printability | On edge, no supports, 0.4 mm nozzle, 2 wall loops, 15 % grid as printed | `print_guide.md` §2, §2b | Slicer settings |

Stale values that still appear and should not be read as current: "m_total < 60 g" in
`effective_spec.md` "Constraints and Pareto" and `m_total_max_kg: 0.060` in `effective_spec.yaml`;
"< 100 g" in older text (ADR-0005 marks it superseded); the `MAX_R_COM_WRIST_M` docstring still derives
160 mm from a 0.20 m blade; `BLADE_COUNT_DEFAULT = 10` and `BLADE_COUNTS = (8, 10, 12)` in `schema.py`
are legacy; ADR-0007's text gives a 0.5 mm skin default while the code constant is
`DEFAULT_SKIN_THICKNESS_M = 0.0012`.

On the cap specifically: the code says of 300 g "This is a deliberately heavy *exploration* budget (V2
data), NOT a practical hand-fan mass", and ADR-0005 calls it "a pre-TO fold/mass feasibility bound; TO
trims mass later". `V2_plan.md` §4 nevertheless lists it as a product-defining constraint. As printed,
fan 00 is 212 g and the common-recipe W1 fans are 224–267 g, all under it. The owner's "maybe a cap on
total weight" therefore has an existing number, with no rationale tied to a real fan and no enforcement.

## 6. Known gaps and open items already on record

### 6.1 Simulation and optimization

| Gap | Record |
|---|---|
| One isolated blade × 12; no overlap, no neighbours, no end effects | ADR-0004 B3 ("periodic-cascade interaction deferred per the user"); `V2_plan.md` gap 2, D8 |
| Rotation about the pin, not the wrist; operating point ~20 % off | ADR-0004 N4; `V2_plan.md` gap 3, D7 |
| No physical units | `V2_plan.md` gap 4, D9 |
| Printed blades never simulated (thinned, hollow, 15 % infill, PLA, 13.09°) | `V2_plan.md` gap 5; `print_guide.md` §4c |
| Ranking is flex-blind; flex "likely differential across designs" | ADR-0008; `V2_backlog.md` |
| TO is stiffness- and buckling-blind; hub clamp uses a retired 20 mm band | `V2_backlog.md` (2026-08-06, 2026-08-05) |
| TO never converged and never passed its screen; §59.5 FEA gate not built | `V2_plan.md` §1; ADR-0007 |
| Fidelity: coarse-vs-fine τ = 1.0 on four designs only; coarse cannot separate designs within ~15 %; top 10 span 10 % | ADR-0004 2a; `V2_plan.md` gap 6; W1 §4 |
| Signal is a 2–7 % residual of the oscillating force; campaign tier ran 3 cycles | `audit_2026-08…md` |
| Low-Mach stiffness: ~3 h per run and divergences | ADR-0006 (proposed) |
| Blade length is radial, not developed; 00 is 232.5 mm along its surface | `V2_backlog.md` (2026-08-05); `print_guide.md` §1a |
| Panel-offset knobs nearly inert under containment | `audit_2026-08…md`; `V2_plan.md` D2 ("untested, not dead") |
| Stroke symmetric and assumed; real stroke unmeasured; multi-axis motion out of scope | `V2_plan.md` §5; `V2_backlog.md` |
| Effort model is inertia-only, no hand, no aero torque | W1 §5 |
| Validation instrument must be directional | `audit_2026-08…md`; `V2_backlog.md` Spike 0.3 |
| The V1 success test (flat control vs 00, blinded) has not been run; the flat control is not printed | W0 §1, §5; ADR-0011 |

### 6.2 What was recorded about seams, stops, grip and comfort before the print

- **Seams.** R11 assumed blades meet edge to edge with a click joint and "no gaps to model"
  (`1_decision_audit.md` decision 15, from `report-final.md`). ADR-0005 set the tip width "so adjacent
  deployed tips sit gapless" at exactly the design pitch, i.e. zero overlap at the tip. The trapezoid
  click feature was "a separately-deferred item (it is off the live aero path)" (ADR-0005 open items).
  The z-gap between deployed blades was known and analysed in `fan_seal.py`. No simulation ever included
  a seam.
- **Open stop.** A "V2 designed lock mechanism" was a backlog item triggered only "if Phase 6 testing
  shows the fan unlocks under sustained 2 Hz waving", with a printed rib-tab fallback
  (`v1_lock_fallback_enabled`) for the old blade. No open-stop requirement existed for the trapezoid
  blade. The hold detent was added on 2026-11-22, after the TO, and the print guide says of it: "The
  1.0 mm bump height is the first printed size, not a tested hold strength."
- **Grip and comfort.** The only pre-print ergonomic inputs are the 90 mm folded-stack bound ("Ergonomic
  bound on the folded-bundle thickness … a deliberately chunkier folded fan"), the dropped 14-blade
  option ("ergonomic infeasibility"), the centre-of-mass cap and `D_HANDLE_M = 0.05`. The pin was placed
  at the blade's bottom corner so blade and boss are one solid (ADR-0005). No document before
  2026-11-25 discusses how the base sits in the hand. The blinded feel test scores "airflow / weight /
  sound / aesthetics"; comfort is not on the list.

## 7. Physical data to date

One table. Every wind number is hand-swung in front of a vane anemometer (HoldPeak HP-866B) on a small
tripod, "a few cm in front of it", stroke not paced, operator not blinded.

| Date | Item | Value | Conditions and caveats | Source |
|---|---|---|---|---|
| 11-23 | Printed pair, full thickness | "the design felt bulky" | Led to 20 % thinning | `print_guide.md` §4c |
| 11-23 | Printed pair, light through open seam | Yes; pinching closed most of it | Led to flat overlap and 13.09° | §4c |
| 11-23 | Printed 00 pair, thinned, PLA | "felt sturdy" | Hand judgement | §2a |
| 11-25 | Fan 00 mass, 12 blades, no pin | **212 g** (17.7 g/blade) | PLA Matte, 15 % grid, 2 walls, 20 % thinned, hollow, detent. Slicer 214.6 g (−1.2 %) | W0 §1 |
| 11-25 | Small store fan mass | ~24 g; **23.6 g** re-weighed | Bamboo sticks, fabric; listing 38 × 21 cm open | W0 §1 |
| 11-29 | Party fan mass | **126.4 g** | Dark sticks, holographic film; listing 25 × 13 in; 13 sticks | W0 §1, §4 |
| — | Fan 02 mass | not weighed | — | W0 §1 |
| — | Flat control mass | not printed. Slicer: 212.3 g (12 × 17.69 g) in W0; 17.1 g/blade and 205.5 g per 12-up plate in the print guide | The two documents disagree by ~7 g per fan | W0 §1; `print_guide.md` §1a |
| 12-18 | V1.1 blade files (not printed) | 17.89 g/blade solid PLA (V1 file 17.28 g); flat 16.99 g; tail ≈ +0.6 g/blade, ≈ +7 g/fan | Report-file masses, not sliced at 15 % | `print_guide.md` §1b |
| 11-25 | Wind, small store fan | 3.4 m/s (10 s average) | One run | W0 §2 |
| 11-25 | Wind, 00 as assembled | 3.2 m/s | One run | W0 §2 |
| 11-25 | Wind, 00 with tape across the back near the tips at the clicked-open position | 3.4 m/s | One run. Tape "only held the fan open"; not a tip tie | W0 §2, §3, §4 |
| 11-29 | Wind, small store fan | 3.4 avg / 3.8 max | Runs, distance and taping "not recorded" | W0 §4 |
| 11-29 | Wind, party fan | 3.8 avg / 4.4 max | Same. 1.5× the length of 00 | W0 §4 |
| 11-29 | Wind, 00 untaped | 3.0 avg / 3.4 max | Same. Against 3.2 on 11-25: spread ≥ 0.2 m/s | W0 §4 |
| 11-29 | Wind, 00 all seams duct-taped open | **3.8 avg / 4.0 max** | Tape weight and runs not recorded. Seals and stiffens at once | W0 §4 |
| 11-29 | Wind, 00 tips tied (test C) | 3.5 avg / 3.7 max | Runs not recorded. Also seals the tip band | W0 §4 |
| 11-29 | Length pivot to tip, measured | small 21 cm; party 34.5 cm; 00 **23.5 cm** | Design radius is 220 mm; 00's surface length is 232.5 mm, so 23.5 cm may be along the curve **[inferred]** | W0 §4; `print_guide.md` §1a |
| 11-29 | Play: tip lift with hub held down | **~5 mm** | Force not measured. Screw and stack tight, so "the blade bending, not play at the pin" | W0 §4 |
| 11-25 | Click test | Tips barely overlap; light through open seams; blades do not lie against each other; pressing closes it | — | W0 §3 |
| 11-25 | Detent | "does not stop the fan opening past the design angle" | 12-18: "bumps hold firmly against nudging" | W0 §3; ADR-0012 |
| 11-30 | Open angle | **~146°** against 144° built | Template reading; at the click or pushed open "not recorded". Cause unconfirmed (operator: pins, ~75 %) | W0 §4 |
| 11-25 | Folded thickness at the hub | ~30 mm (12 × 2.5 mm); overall folded stack 71.8 mm | "thickness and opening/closing feel awkward" | W0 §3; `print_guide.md` §1 |
| 11-29 | Base width | party ~32 mm; 00 ~30 mm folded | "width alone does not explain" the discomfort | W0 §4 |
| 11-29 | Pin height above stick ends | small 2 cm; party 2.5 cm; 00: 0 | Measured | W0 §4 |
| 11-29 | Comfort | 00 "still uncomfortable when sealed; swinging for long hurts the palm" | Time to discomfort not measured | W0 §4 |
| 11-29 | Feel while swinging | Blades wobble; base is "one solid ~30 mm block … the hand has to wrap around" | Operator note | W0 §4 |

Slicer-only data (no print): blade 00 at 1.6 / 2.0 / 2.5 / 3.0 mm mean wall = 15.6 / 19.1 / 20.0 / 20.7 g;
below ~2 mm each 0.1 mm saves ~0.9 g per blade (W1 §2). Common-recipe fans 224–267 g, inertia about the
wrist 0.0054–0.0065 kg·m², push-only inertial work 0.41–0.50 J per cycle (W1 §3).

Not yet measured (W0 §5 and the seam research): replicated wind runs at a fixed distance; the blinded
flat-versus-00 feel test; tip deflection under a known weight (the unvalidated beam model predicts
~3 mm for 5 g); a thickness series; a sealed-only test; the real stroke (video); comfort time; store-fan
stick dimensions; the wrist-to-pin distance in the operator's grip.

What the data support: the masses, lengths, pin heights, the 5 mm lift, the ~146°, the palm discomfort.
What they do not support: any ranking of fans by wind, any size for the sealing effect, anything about
whether the optimized curve helps.

## 8. Work in progress by the development session

- **Branch:** `v1.1-settled`, one commit ahead of `main` (`bfb9707`, not merged). `main` is at `5651f0a`
  (PR #88: ADRs 0009–0011 and the open-angle reading).
- **In the unmerged commit:** ADR-0012; edits to ADRs 0009–0011 and the ADR README;
  `src/fanopt/geometry/blade_tail.py` with tests; the tail union and bore re-cut in `print_blade.py`;
  `--tail-mm` in `scripts/build_print_blades.py`; `print_guide.md` §1b.
- **ADR status:**

  | ADR | Subject | Status |
  |---|---|---|
  | 0006 | Incompressible unsteady solver | Proposed (V2); "Do not implement while Status = Proposed" |
  | 0009 | Tail below the pivot | Accepted; dimensions settled by 0012 |
  | 0010 | Open stop and seam seal | Accepted as direction, "numbers provisional"; decision 1 (detent shift) superseded by 0012; decisions 2–3 (strip as stop and seal; sealing required if the sealed-only test supports it) stand |
  | 0011 | V1.1 as the V2 reference; V1 data policy | **Proposed** |
  | 0012 | 22 mm tail; detent unchanged | Accepted |

- **V1.1 files built (2026-12-18, `print_ready/`, git-ignored):** blade 00 and the flat control, each
  with the 22 mm tail, as `.stl`, `.3mf` and `.json`. No document says either has been printed.
  **[inferred: not printed]**
- **The strip itself:** no code, no material or adhesive chosen, mock-up on 2–3 seams of fan 00 not
  reported as done. `fan_seal.py` is unrelated to the strip.
- **Queued V1.1 tests:** sealed-only wind test on V1.1; 200-cycle fold test of the strip; comfort of the
  tail by use; wrist-to-pin distance; W1 re-run with the tail mass; flat control printed once the V1.1
  base exists.
- **V2 groundwork:** W1 done (2026-11-25). W0 partly done (weights, first wind runs, play, open angle).
  W2–W9 not started. `src/fanopt/ml/` (W5, non-gating) does not exist. Decisions D1–D9 are in the plan
  table; the plan says "Each decision is an ADR" and only D3 has one (ADR-0006, proposed). ADR-0011
  would make "every V2 simulation" use the V1.1 base; Round 1's README calls that "premature while this
  review is open".

## 9. Contradictions

### 9.1 Between the documents and code and the owner's statement

| # | Owner | Documents and code | Kind |
|---|---|---|---|
| 1 | Wind over continuous up and down swinging | Signed cycle-mean of `CFz`; strokes cancel; flat = 0. V2 D1 keeps it | **Needs a decision** (§3.6). Not a coding error: the audit defends the signed mean on purpose |
| 2 | Not just the up swing or the down swing | Backlog (operator, 2026-07-19): "you only *want* airflow on the productive (down) stroke" | The owner's earlier recorded view and the present wording point different ways, unless the present wording is only about the averaging window |
| 3 | Minimize effort, both strokes | No effort term in the V1 objective. Effort computed about the wrist, wind computed about the pin | V1 gap; V2 D1 and D7 address it |
| 4 | TO for minimal mass with integrity preserved | Compliance minimization at fixed volume fraction; screen failed by all 8; printed blade thinned by hand with no stress check | V1 gap; V2 D5 matches the owner |
| 5 | Entire fan 3D printed; a seal only if no printed design works | ADR-0010 and ADR-0012 accept a glued film strip as the stop and the seal, with no reference to the single-material rule and no failed printed alternative on record. Printed stops and ties are listed in the research and unbuilt | **Direct conflict with the owner's condition as stated** |
| 6 | (same) | ADR-0012 removes the one printed stop improvement (steeper recess wall, tighter clearance) because the strip makes it unnecessary | Follows from 5 |
| 7 | (same) | ADR-0011 (proposed) makes the strip part of the reference base for all V2 simulations and ground truth | Would carry 5 into V2 |
| 8 | Entire fan printed | Steel or brass pin (a screw as built) and end caps | Recorded exception since R11; the owner has not said whether hardware fasteners count. **[inferred: allowed]** |
| 9 | 212 g is not far from 126 g; maybe a weight cap | `MAX_TOTAL_MASS_KG = 0.300` exists, unenforced, described in code as not a practical mass | Consistent in spirit; the cap needs a value and a place in the optimizer |
| 10 | Focus on the optimization rules | V2 plan orders ground truth and CFD repair before any new search; D1–D9 mostly without ADRs | Consistent; the rules are not yet written down as decisions |
| 11 | V2.5 lights | Non-printed parts by nature, "must not compromise" V2 | Outside the owner's statement; flagged only because it will meet the printed-only rule later |

### 9.2 With Round 1's README

Conclusions that **depended on allowing non-printed parts**:

- "Two families stay open": the second, "Leaf on printed sticks (B, with ribs printed on fabric, F …)",
  is film or fabric plus glue or fabric lamination. Under the owner's rule it is not a candidate unless
  the printed-only search fails.
- "A non-folding frame-and-film paddle as the reference": non-printed film. Usable as a measuring
  reference, not as a product candidate.
- The hybrid (rigid inner blades, outer leaf), "parked, not dropped": non-printed leaf.
- The scored table in `3_architecture_candidates.md` §4: the top three (I paddle with film 66.5, B glued
  leaf 60.5, F ribs on fabric 59.0) and L, C and J all use film or fabric; G is multi-material TPU. The
  all-printed single-material candidates are H (56.0), D (48.0), A without its film seams, E (43.0) and
  K (24.0).
- "Sealed and stopped by construction" as the leaf's advantage, and the reviewer's "about 60 % that the
  leaf route ends as a rebuilt store fan".
- Candidate A itself, "V1.1: tail + film seams", and the S0/S2 control set "taped fan 00".
- The S2 baseline list "Leaf, tapered-flex, paddle, taped fan 00": three of four are non-printed.

Conclusions that **depended on treating low mass or low inertial effort as the goal**:

- "The as-built fan is heavy for what it does. 212 g against 23.6 g and 126 g store fans."
- "The 212–224 g build should not be the V2 design point."
- The effort comparison "0.42 J … against about 0.04 J for a 44 g leaf fan" and "the leaf leads thin
  pinned blades by about 1.4×" — inertia-only work, which the README itself says is unproven as felt
  effort.
- "The bake-off's result on effort is mostly fixed by mass, so the operator should write the rule before
  it" (S1). The owner has now written part of that rule: maximize wind, minimize effort, mass capped
  rather than minimized.
- `1_decision_audit.md` status entries "Contradicted on mass" (rigid blades) and "Contradicted as a
  product bound" (300 g cap) rest on the 9× comparison with the 23.6 g fan. Against the 126 g fan the
  ratio is 1.7×, which the owner does not regard as disqualifying.

Conclusions that **stand, or are strengthened**:

- "Whether the objective is right … Signed thrust … measures only the asymmetry between the two sides.
  This may be a third objective error and should be settled before any architecture or campaign." The
  owner's wording makes this the first decision (§3.6).
- "Anything about wind" is not established; the stroke is unmeasured; the flat control is untested; the
  sealing gain is one unreplicated session.
- "No foundational decision rested on a measurement." One amendment: the owner now supplies the reason
  for rigid blades (print everything), which the audit could only record as modelling convenience.
- "Thin pinned blades, with bending stiffness as a design variable (candidates D to H)" — the
  all-printed members of this family (D, E, H) are consistent with the owner's rule and with the V2
  plan's own direction (thickness floor from printing, taper to the tip).
- The mechanical flaws are real (seams, no open stop, palm, ~2° over-opening).
- "No simulator here has passed a physical check."
- The four rules to stop another pivot do not depend on either assumption.

Not affected either way: the measuring-rig work and the stage costs, except that S2's baselines and the
S1 "exchange rate" need restating under the printed-only rule.

## 10. What this report did not do

- No code was run and no number re-derived. Sign conventions in §3.2 were read, not tested.
- `blade_cad.py`, `print_blade.py`, `blade_codec.py` and the campaign code were not read in full; they
  are cited through the modules and documents that describe them.
- `effective_spec.yaml` was searched, not read line by line; it mirrors `effective_spec.md`, and both
  are largely superseded by ADR-0005.
- `docs/reviews/` (March 2026 reviews of the first report drafts) were searched for goal and
  architecture content. They concern the sticks-and-membrane drafts and an undefined aerodynamic
  objective ("The aerodynamic objective function is poorly defined for an oscillating fan",
  `review-round-1.md` §2.7); they add nothing to the current requirements. `docs/followups/` records the
  owner's early priorities (cost, effort, results; ML mandatory) and "FOLDING FAN — NO EXCEPTIONS".
- Round-1 reports 2–8 were not re-read beyond the README, report 1 and the candidate table of report 3.
