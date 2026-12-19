# Review of `V2_plan.md` and `V2_backlog.md` against the current direction — 2026-12-19

**Asked by the operator, 2026-12-19:** "are we sure we want to archive the V2_plan and V2_backlog notes?
take a look, i believe they contain a good amount of information that would inline or even be helpful for
our new direction... the V2 version was always the ML vision... do they have things that go against our new
plans/direction? do they contain ideas that could improve or that should be kept for later revisits....?
do we delete/update/condence/merge or decide how best to deal with those files...?"

**Compared against:** `docs/direction.md` and `docs/adr/0014-direction-baseline.md` (rows cited as A1, B2
and so on, with their states), ADR-0013, and `CLAUDE.md`. Line numbers are those of the two files as they
stand on `main` at commit `cc8ab00`: **P** is `docs/V2_plan.md`, **B** is `docs/V2_backlog.md`.

This is a review by Claude. Its verdicts are recommendations, not decisions.

## Verdict

The operator is right: the two files hold much that agrees with the current direction, and several ideas
that the current documents do not yet carry. The aim they state (P 26–29) is the current aim almost word
for word: ML and GPUs, shape and inner structure optimized together, wind against effort over sustained
waving.

What is out of date is not the vision but four things woven through it:

1. **The score.** Both files build on `J_fan`, the net push across the blade's face with the two strokes
   cancelling. By rows B2 and B8 that is not the objective: the wind that counts goes from base to tip,
   and both strokes contribute.
2. **The V1 simulation results as data.** Both files plan to train on, re-rank and compare against the
   V1 campaign. Row E1: those results are not trusted as wind data.
3. **The V1 blade as the frame.** Twelve blades, 220 mm, the 90 mm folded stack, the fixed stroke, the
   meridian-and-panel-grid description of a blade, single material. Row D4 leaves count, length, overlap
   and outline open; row B7 leaves the stroke open; row D5 lets a co-printed flexible part count as
   printed.
4. **V1 machinery by name.** Phase numbers, filter numbers, section numbers of the archived plan,
   modules that are removed.

Because the valid ideas and the outdated frame sit in the same sentences, editing the two files in place
would mean rewriting most of their 880 lines, and the result would still read as a plan when it is not
one. **Recommendation:**

- **Carry the ideas forward into one new, short, living file, [`docs/backlog.md`](../../backlog.md),**
  written against the current direction: each idea in plain words, why it may matter, how it stands
  against the direction, and which later decision picks it up. It is a list of candidates, not a plan,
  and nothing is built from it without an ADR.
- **Archive the two originals unchanged** when the roadmap is accepted, as ADR-0013 (decisions 13 and 15)
  already says. Nothing is lost: `backlog.md` points back to the lines each idea came from.
- **Delete nothing.**

No new ADR is needed for this: it carries out ADR-0013 and adds a file.

## A. What agrees with the current direction and should shape the next decisions

| Idea | Where | Stands against the direction | Picked up by |
|---|---|---|---|
| Check the simulation against printed fans before growing the design space | P 18–20 | Agrees: row E5, `CLAUDE.md` §7.4 | Roadmap |
| Every stage has an acceptance test, and later stages wait for earlier ones | P 90–91 | Agrees in method | Roadmap |
| Effort is work at the pivot of the swing: an inertial part (mass × distance² from the pivot) plus an aerodynamic part (the air pushing back). Both in the same physical unit | P 78, P 86, B 398–403 | Agrees with B1 and C1. Where the pivot is (wrist, elbow) is open, B7 | Objective ADR |
| Does braking count as effort? With inertia alone, push-plus-brake is exactly twice push-only, so it cannot change a ranking; it matters only once the air's push is included | P 78, P 187 | A live question for B3 and B5. Gravity and the direction weights of B3 make it matter more, not less | Objective ADR |
| Keep wind and effort as two separate results as well as any single score | P 78 | One of the candidate forms under B5 (open) | Objective ADR |
| The simulation must give forces in newtons and turning effort in newton-metres | P 57–58, P 86 | Agrees: `CLAUDE.md` §5.5; the solver spike already does this | Simulation ADR |
| Swing about the real pivot of the arm, not the pin | P 55–56, P 84 | Agrees. The pivot itself is open (B7, evening test T1) | Simulation ADR |
| Simulate the blade in its fan, not one blade alone multiplied by twelve | P 53–54, P 85 | Agrees: the review found the isolated blade a weakness. Now doubly needed, since sealing between blades is part of the wind (row C3) | Simulation ADR |
| An incompressible solver (air treated as not squeezable), expected faster and more stable | P 80, B 29–30 | A candidate. ADR-0006 was rejected in favour of the simulation ADR to come; it is one of the solver spike's remaining steps | Solver spike, simulation ADR |
| Save rich output from every run: surface pressure, force and moment over time, the geometry | P 116–118 | Agrees. The V1 campaign kept only single numbers, which is why nothing could be re-checked. Also what a learned model of the flow would train on | Simulation ADR |
| A cheap model may be used for screening only if it is shown to rank designs like the expensive one; the difference between the two is the error bar every learned model is judged against | P 81, B 27–28 | Agrees: the kept code has the rank-agreement statistics for this | Optimization ADR |
| A bend check: deform a blade under the real air load, re-run, and see whether the ranking of designs changes | P 123–127, B 279–305 | Agrees strongly: row C3 ("flex reduces wind") | Simulation ADR, TO formulation ADR |
| Bending is the link between shape and thickness: if it is small, shape and thickness can be searched separately | P 159–173 | A hypothesis worth keeping. Its "tested" half used the V1 score and is withdrawn; its mass half (shape barely changes weight under one print recipe: 17.9 g against 17.69 g) is a measurement and stands | Optimization ADR |
| The structure step should minimize material subject to limits on stiffness, buckling and stress, instead of "stiffest at a fixed amount of material" | P 82, B 333–365 | Agrees with C1–C4, with one change: row C1 makes the target swing inertia and held weight, with total mass only a stand-in | TO formulation ADR |
| Why the V1 structure step left a hollow shell with no inner webs: a stiffness-only target never rewards webs. Webs appear only with a buckling limit, loads that shear and twist, and a fine enough mesh | B 340–357 | Agrees, and explains what the operator saw. Includes the operator's directive of 2026-08-06 | TO formulation ADR |
| Model what the printer really makes: solid walls and a sparse core of known lower stiffness. Wall count and infill are design choices alongside geometry | P 79 (a), B 388–391 | Agrees with the operator's hope in row C2. Whether they are TO's variables is open | TO formulation ADR |
| Measured on this printer: with two wall loops the outer 2.0 mm prints solid, so below about 2 mm each 0.1 mm saves about 0.9 g per blade, and above it extra thickness costs little. The knee is a print setting, not physics | P 79 (a) | A measurement; stands for this printer, plastic and recipe | TO formulation ADR |
| Thin the blade toward the tip: effort grows with distance² while bending load peaks at the hub | P 79 (b) | Agrees with C1 | TO formulation ADR, parameterization |
| Thin solid faces on a light core (a sandwich) keep most bending stiffness for much less weight; needs a print test | P 82 | Agrees with C1 and G3. The figure (80 % stiffness at 55 % mass) is a rough estimate | TO formulation ADR; a coupon |
| Start with a thickness map on a shell model; full 3D only if that falls short | P 82, P 145–147 | Agrees, and fits the finding that the kept 3D solver is too stiff in bending | TO formulation ADR |
| Calibrate the structural model with a tip-deflection test (clamp the hub, hang a weight) at two infills, and a thickness series | P 93–104, B 394–396 | Agrees: `CLAUDE.md` §5.5. Listed as not done in the measurement log | A physical test before the TO formulation ADR |
| Blade length should mean the length of material from base to tip, not the straight-line reach | P 79, B 323–331 | A question for row D4 (open) | Architecture ADR, parameterization |
| Two stages of design freedom: first a description that is buildable by construction, then free-form shapes seeded from its best and required to beat it. The size of the first is set after the checks pass | P 79, P 129–132, B 420–436 | Agrees with E2 and B4. The V1 knob list itself is tied to the V1 blade and is not carried | Parameterization, optimization ADR |
| Every proposed shape is checked for being a valid, foldable, printable solid before it is simulated; essential once a generative model proposes shapes | P 129–132, B 260–277 | Agrees | Parameterization |
| The ML path in order of payoff: a fast learned stand-in for the flow simulation; one for the structure; generative design; end-to-end differentiable optimization | B 455–470 | Agrees with E2. Its "seed data" (the V1 runs) is withdrawn by E1, so the data has to be generated anew | Optimization ADR |
| Data is the hard part; sample where the model is unsure or promising; physics re-checks every candidate; never ship an unverified ML output | B 446–453, P 155–157 | Agrees with B4 ("physically verified") | Optimization ADR |
| Tell apart a simplification made for compute (escape it) from a constraint that defines the product (keep it) | B 438–444 | Agrees in principle. The list of what binds has changed (section B below) | Parameterization |
| Alternate shape and structure, passing loads one way and mass and stiffness the other, for a few passes; fully joint optimization once both stand-ins are trusted | P 149–153, B 198–258 | A candidate for the operator's "in tandem" (E2). How they are coupled is open (E6) | Optimization ADR |
| GPUs for learned models and the structure solver; the flow solver on processors unless a GPU solver passes the same checks | P 83 | Agrees with the operator's remark of 2026-12-19 on Colab GPUs | Simulation and optimization ADRs |
| A blade whose two faces differ, so that each stroke direction is shaped for its job | P 192–193, B 505–533 | Agrees with B4 as something the optimizer may find. Its premise (wind wanted on one stroke only) is replaced by B2 | Parameterization, objective ADR |
| Weighting the two strokes differently in the score | B 499–503, P 199–200 | Now central: B3 (working assumption), B7 (open) | Objective ADR |
| The measuring instrument must match the direction that counts | B 119 | Agrees in principle, **but the direction has changed**: a scale and card facing the blade measures push across the face, which by B2 is not forward. Whether a vane meter ahead of the tip reads forward wind correctly is what evening tests T3 and T9 are to find out | Measurement ADR |
| Print one design twice to see how much two prints of the same thing differ; a blinded comparison by feel | B 123–131, B 147–149 | Agrees: `CLAUDE.md` §7.4 (a standing control set) | Measurement ADR |
| Acceptance tests for a hold or lock: a set number of open-and-close cycles; 30 minutes of sustained waving with no unlocking | B 157–168 | Agrees with D1. The magnetic catch in the same entry is a non-printed part (Tier 3) | Architecture ADR |
| Load at the pivot from the swing itself as a fatigue case | B 170–180 | A candidate load case for C4 | TO formulation ADR |
| Real waving is not one pure rotation: it has several components | B 664 | Now a live question: B7, evening test T1 | Objective and simulation ADRs |
| Gradient-based shape refinement of the best design using the solver's own sensitivities | B 666 | A candidate | Optimization ADR |

## B. What goes against the current direction

| Statement | Where | Conflicts with |
|---|---|---|
| The objective is `J_fan / W_cycle`, with `J_fan` the signed cycle-mean thrust across the face | P 78; B throughout | B2, B8 (wind forward); B5 (the form is open; do not write it as a ratio) |
| The V1 campaign is the first training set, the prior and the validation set; W5 trains on its 751 runs | P 42, P 134–138, B 456–460 | E1 |
| W1's re-ranking of the V1 designs, and "the ranking barely moves", as evidence | P 112–114, P 171–172 | E1 (withdrawn; the mass model itself stands) |
| "Done when the V1 ranking holds" as the test of a rebuilt simulation | P 119–120 | E1, E5: the test is agreement with printed fans |
| The toolchain and the V1 result are sound; the campaign optimized a validated signal | B 19–23 | Review Finding 1; ADR-0013 |
| What still binds: 12 blades, 220 mm, the 90 mm folded stack, the ±40°, 2 Hz stroke, a pin through the boss, the centre-of-mass limit, the hold detent | P 177–181, B 438–441 | D4 and B7 (open); `CLAUDE.md` §9 (V1 constraints do not bind new work). The 300 g cap (A4) and no through-holes (G1) do still bind |
| Single-material printing; multi-material and compliant panels are out until V3 | P 34–36, B 665 | D5 (working assumption): a co-printed flexible part counts as printed, ranked second |
| Wind is wanted on the "productive" stroke only | B 508–513 | B2: each stroke produces its own wind |
| The kitchen scale and card as the correctly aligned cheap instrument | B 115, B 119 | B2: it measures the wrong direction |
| Small pores or slots through the blade as something to test | P 180–181, B 571–585 | G1 (Decided): no through-holes. See question 2 below |
| A magnetic catch as the lock | B 165 | A1: non-printed parts last |
| No seam sealing, open stop or grip anywhere in either file | — | Not a conflict but a gap: these are now part of the goal (C3, D1, A3) |

## C. Tied to the V1 blade or V1 machinery: nothing to carry

These stay in the archived originals and are not copied forward.

- The V1 knob changes: more meridian knots, a finer panel grid, rib-thickness profiles, rib width, panel
  bulge past the rib, collapsing panel offsets (B 38–78, B 25–26). They describe one blade architecture,
  which is open (D4).
- The analytic fold gate of the V1 blade (B 80–90). The idea of a fast fold check, and the lesson about what folding costs a rigid blade on a pin, are carried in `backlog.md` section 4.
- The hub clamp at the retired 20 mm band (B 307–321). The lesson (clamp the model where the real part is
  clamped) is carried.
- Multi-fidelity variants for the removed TPMS architectures; the `directional_asymmetry_score`; the
  mid-campaign rib re-tune; the Sobol-against-BO budget spike; the textured-bed calibration (B 133–141,
  B 182–194, B 485–497, B 587–606).
- The V1 print-defect fix (B 367–372) and the V1 starting-point table (P 38–46).
- Phase, filter and section numbers of the archived plan.

## D. Ideas to keep for a later revisit

| Idea | Where | Note |
|---|---|---|
| Lights in the blades, after the optimized design and without compromising it; four ways to get power past the pivot; first experiments | B 626–657 | Row A5 was Open when this was written; the operator's statement of 2026-12-19 is below |
| A panel that stays stiff on one stroke and gives on the other, made of rigid plus flexible plastic | B 535–569 | No longer ruled out by "single material" now that the printer has two nozzle positions (D5). It needs a simulation in which air and structure affect each other, and it has to be squared with C3 (stiff enough to keep the seams closed) |
| Different blade shapes at different positions in the fan; decide after one whole-fan run shows how much the end blades differ | B 608–624 | Unchanged. The whole-fan run is wanted anyway |
| Small pores or slots that cut effort faster than wind | B 571–585 | Against G1 as it stands. See question 2 |
| Measuring swing inertia directly | B 98–106 | Evening test T4 (a pendulum) already does a simple version |
| Embedded blowers or actuators | B 663 | Far outside the current aim |

## Questions for the operator

1. **Lights (row A5).** The old files put lights in a later version, fitted to the optimized design and
   not compromising it. No statement of yours is on record, so the row is Open. Is that still what you
   want?
2. **Pores or slots (row G1).** You decided "no through-holes in the blade surface". The old files kept
   one exception to test later: small pores that might cut effort faster than they cut wind. Should that
   stay parked as a later idea that would need a new decision, or be dropped?
3. **The flexible feathering panel.** Parked as a later idea in `backlog.md`. Say if you would rather it
   be considered sooner, alongside the flexible-lip coupons.

## The operator's answers (2026-12-19), verbatim

> 1. adding lights is to be saved but is definately a down the line priority. we first find optimized
> designs and optimal fans, then when we feel ready we can figure out how to add lights and so on...
> 2. i think we concluded that pores and slots reduce wind generation and are mostly for design beauty
> than functionality. but if you think else im ok with having a spike to test this.
> 3. whatever you think is best...

What follows from them:

1. **Lights:** kept, for after optimized fans exist. This is the operator's statement on what row A5 of
   ADR-0014 left open; `docs/direction.md` records it against that row. The ADR's text is not edited.
2. **Pores and slots:** Claude does not think otherwise, so no spike is planned. Row G1 (no
   through-holes) stands. The idea stays in `backlog.md` under "Later ideas" with the operator's view
   beside it and the offer of a spike noted, should a reason to test it appear.
3. **The flexible feathering panel:** left to Claude, who keeps it under "Later ideas". It needs a
   simulation in which air and structure affect each other, which nothing earlier in the order of work
   provides, and coupon C1 has first to show that a flexible part prints and stays attached at all.

## Independent review of `backlog.md` (2026-12-19)

The operator asked for "another proper review" of the backlog before it was accepted. A fresh reviewer,
given only the files, checked every entry against the cited lines of the two old files and against
`direction.md`. Verdict: fit to accept after fixes, no rework. What it found, all corrected in
`backlog.md`:

- **Meaning changed in carrying over (4).** The old "weight the two strokes" idea weighted wind, not
  effort, and was presented as today's row B3. "A vane meter ahead of the tip is aligned" was stated as
  fact, when evening tests T3 and T9 exist to find that out. The 2 mm threshold was called a measurement
  when it is a slicer calculation, and its wording was garbled. The "shape and thickness may separate"
  hypothesis was carried without its second premise (one outline for every design), which no longer
  holds.
- **Candidates worded as settled (3).** "The formulation" for the structure step; "the operator's
  directive of 2026-08-06", which the old file paraphrases without a quote; alternating shape and
  structure as "the first form of in tandem".
- **Dropped details (6).** Bending storing and returning energy as a part of effort; the inertial load
  in the bend check (the larger of the two); the figures in the hold's acceptance test; the reason for
  saving moment histories; the conditions on the pivot wear case; the note that failed inner searches
  were found harmless.
- **Ideas missing (11),** now added: the store fan as a benchmark and not a control; the flat control;
  a falsification print; print candidates that differ; simulate what is printed; run the structure step
  until it settles; what 15 % infill showed; the thickness floor comes from printing; what folding costs
  a rigid blade; a printed snap as a hold; a phone's motion sensor; and two later ideas listed in section
  D above but left out of the backlog.
- **Plain wording (8)** for terms left unexplained.

The same slip about the vane meter was in section A of this review and in Claude's summary to the
operator; it is corrected above.
