# Direction — what this project is building, what is decided, and what is open

This is the single overview of the project's direction. It summarises
[ADR-0014](adr/0014-direction-baseline.md) row for row, with later ADRs cited on the rows they settle, and is updated in the same change as any ADR.

**ADR-0014 was accepted by the operator on 2026-12-19** ("otherwise i think im good with the ADR", after
one change: the pivot pin may be a non-printed part). It had been revised that day after a secondary review
found that the first text overstated what the operator had said. The rows marked Decided are the ones that
quote the operator, and those quotes (in ADR-0014's appendix) are the authority; rows in any other state
are not decisions. If this page and an ADR disagree,
the ADR wins and this page is wrong. If an ADR and a quote disagree, the quote wins.

**Reviews, agent briefs and plans compare against this page and the ADRs it cites, not against a summary
written for the occasion** (`CLAUDE.md` §7.7).

Last updated: 2026-12-24 (ADR-0016 proposed: section 4a). Before that, 2026-12-22 (ADR-0015, the
simulation decision, accepted: rows E3, E5 and E6).

**[ADR-0016](adr/0016-exploration-ribs-membrane-and-bending.md) is proposed, not accepted.** Its rows are
in section 4a and nowhere else on this page. Until the operator accepts it, none of them is a decision,
whatever state the row carries.

## How to read the states

Every line below carries its ADR-0014 row and one of four states:

- **Decided** — the operator said it in words; ADR-0014 quotes them.
- **Working assumption** — chosen by Claude under the operator's delegation of 2026-12-19 ("for the rest
  of the items i reffer to your judgment"). Not the operator's decision. Each names the test or event
  that confirms or changes it.
- **Pending** — a working direction that a named test confirms or kills.
- **Open** — nobody has decided.

Two rows are marked **Fact**: things that were checked, not decisions.

Nothing may be built on a Working-assumption, Pending or Open line as if it were decided.

The operator's framing (2026-12-19): "the main thing we want is more in line with a clean state we create
now, that still lets us build as we decide moving forward. i think we can treat it as starting from
scratch but with some preexisting items..."

## 1. The fan

A folding hand fan, ideally completely 3D printed, comfortable to hold and swing, designed by
optimization.

| Row | What | State |
|---|---|---|
| A1 | Ideally the fan is completely 3D printed, as long as that gives a truly optimized printed fan. If it is found that printing alone cannot give a design that folds and opens with no gaps, or cannot give an optimized fan (A7), adding a non-printed part such as the seal is fine. The operator named a second route in the same sentence: "or we do the research". The operator's expectation: "i think from your current findings that it should be possible" | Decided |
| A2 | A folding hand fan that has to be comfortable to hold and swing. Comfort and the fold are taken into account to set the limits on size | Decided |
| A3 | The grip is designed for the hand: the pivot sits above a tail that rests in the palm (the direction of ADR-0009 and ADR-0012) | Pending (a comfort test of a fan with the tail; the flat V1.1 fan is printed for it, H1) |
| A4 | A cap on total weight: 300 g to start with, counted as the sum of the blades. The operator's reasons: more "will hinder longer usage", and the large store fan "was around 250 or less from what i can recall" (it was weighed at 126.4 g) | Decided |
| A5 | Lights in the blades are kept for later: "adding lights is to be saved but is definately a down the line priority. we first find optimized designs and optimal fans, then when we feel ready we can figure out how to add lights and so on..." | Decided by the operator's statement of 2026-12-19, made after ADR-0014 was accepted. ADR-0014's own row A5 reads Open and is not edited (`CLAUDE.md` §7.2); the statement is recorded in `research/v2_plan_review_2026-12-19/README.md` |
| A6 | The printer is a Bambu Lab H2C. Two nozzles is the operator's "i think"; the build volume of about 330 × 320 × 325 mm is the review's figure and has not been checked against the printer | Fact |
| A7 | An optimized fan "should at least be as good as a store bought fan" | Decided |
| A8 | How "at least as good as a store-bought fan" is measured: which store fans, and which quantities | Open (measurement ADR) |
| A9 | The pivot pin, the part inserted to hold the blades, may be a non-printed part, such as a bought metal pin | Decided |

## 2. What is being optimized

**Maximize wind and minimize swing effort over continuous up-and-down swinging.**

| Row | What | State |
|---|---|---|
| B1 | Maximize wind and minimize swing effort over continuous up-and-down swinging for some time, not one stroke only. Effort is taken over the same time or cycles as the wind | Decided |
| B2 | **Wind forward.** Forward is the direction from the base of a blade to its tip. In the operator's example: with the fan open and aimed at the face, forward is the direction from the hand to the face, towards the face and away from the base. The wind that matters is wind that goes that way, not everything leaving the fan. The up stroke and the down stroke each produce their own amount. The fan is not always aimed at the holder: "i might swing it towards another person" | Decided |
| B3 | Effort is weighted by direction and includes gravity, and the stroke may be faster down than up. **In plain words:** pulling the fan down is easier for a person than pushing it up, so a newton-metre of effort (a unit of turning effort) on the up stroke should count for more than one on the down stroke. The operator's own words were a guess ("i guess effort can be weighted by direction...") | Working assumption (chosen by Claude under the operator's delegation, 2026-12-19). Confirmed or changed by evening tests T1 and T2: if they show no difference between down and up, the two strokes are weighted equally |
| B4 | The optimizer decides whether a cup or any other shape is worth it. Counter-intuitive designs are welcome if they are physically verified | Decided |
| B5 | How wind and effort are combined. The operator's words: "divided(or such)". The candidates listed so far (a ratio; a trade-off curve between the two, called a Pareto front; wind at a fixed effort) are Claude's list | Open (objective ADR) |
| B6 | How far from the fan forward wind is counted, and over how large a zone | Open. Waits on the stroke video (evening test T1) and the tuft test (evening test T9) |
| B7 | The direction weights, and the stroke itself (frequency, amplitude, pivot, plane, up and down speeds) | Open. Waits on evening tests T1 and T2 |
| B8 | The V1 score was the signed cycle-mean force on one isolated blade, measured across the blade's face, with the two strokes cancelling. Across the face is at right angles to base-to-tip, so by B1 and B2 it is not the objective | Fact (review Finding 2) |

## 3. How it is optimized

Aerodynamic optimization (AO) finds the shape. Topology optimization (TO) decides where material goes and
how much. "TO" is the operator's term; the operator asked whether it differs from "structure
optimization", and Claude's answer (the term is used in its broad sense: layout, wall count and
thickness, infill pattern and density) has not been replied to. It is a working usage, not a decision.

| Row | What | State |
|---|---|---|
| C1 | TO minimizes swing inertia (how hard it is to start and stop the swing) and the weight held, under the weight cap. Total mass is only a stand-in for effort. The operator's answer began "i think yes" | Decided |
| C2 | What TO chooses. The operator's hope: that TO would find "how/where/amount of infill is needed to maintain structural integrity". Whether wall count and infill pattern are also its variables was proposed by Claude and has not been answered | Open (TO formulation ADR) |
| C3 | Structural integrity includes staying stiff enough to keep the seams closed. The operator's reason: it "inlines with both preventing gaps and maximizing wind (since flex reduces wind as far as i understand)" | Decided |
| C4 | The formulation: the constraints (including the size of seam gap that counts as closed, and the load cases), the element type, and the material model for printed plastic | Open (TO formulation ADR) |
| E1 | The V1 simulation results are not trusted as wind data (ADR-0013, accepted by the operator in words; evidence: the review's Finding 1) | Decided |
| E2 | ML is used to find the optimal design, with AO and TO: "this is the whole point of using ML". The operator's ideal, in their word "ideally": AO and TO used in tandem, shape and structure together. How and when the two are coupled is Open (E6) | Decided |
| E3 | Optimization may start on the simulator as exploration, and its results are candidates to print and measure; the simulator ranks designs only once it has reproduced measured differences between printed fans ([ADR-0015](adr/0015-simulation.md) row S19, which settles this row; before that it read "optimization starts on printed fans and switches to the simulator once it reproduces measured differences", a working assumption chosen by Claude). How the printed fans are measured is Open (E4, A8) | Decided (ADR-0015 row S19; the operator, 2026-12-22: "i accept ADR 15") |
| E4 | The swing rig is **deferred**: "my feeling is the rig is not a high priority and can come later". Whether it is built at all, and when, is not decided. The operator's earlier doubt: "it doesnt actually mimmic or test my own effort over time, and not sure the effor to build this is worth its findings". Nothing earlier in the order of work waits on a rig | Open (deferred by the operator) |
| E5 | Until the simulation has reproduced measured differences between printed fans, it may be used to explore (including with an optimizer, as a spike), and nothing is built on it: no fan design, locked value or relied-on ranking comes from it, and the first use of its results is to print shapes it puts far apart and measure them (ADR-0015 row S19; `CLAUDE.md` §7.4 item 6). Before 2026-12-22 this row read "no optimization campaign runs on a simulator that has not reproduced measured differences" | Decided (ADR-0015 row S19) |
| E6 | **The simulation regime is decided by [ADR-0015](adr/0015-simulation.md)** (accepted 2026-12-22): SU2's incompressible solver, forces in newtons, every time step checked for convergence, one mesh recipe with its error measured, never a single blade, 3D only, pace not assumed, results per stroke, a published plate experiment kept as a test. Still open: what ADR-0015 leaves open (whole fan or a few blades, the real stroke and turning axis, bending), the design parameterization (which numbers describe a blade), the optimizer, the surrogate models (fast stand-ins trained on results), and how AO and TO are coupled | Decided for the simulation regime (ADR-0015, its Decided rows); Open for the rest (their ADRs) |

## 4. Architecture

Nothing here is decided as a design.

| Row | What | State |
|---|---|---|
| D1 | Rigid printed blades on a pivot pin remain the main line, redesigned so that the seal between blades, the open stop and the hold between neighbours are printed features. The working direction is the review's; the operator agreed to it being written as pending the coupons | Pending (print coupons C1–C6: small printed test pieces, [`../spikes/2026-12-print-coupons/`](../spikes/2026-12-print-coupons/README.md)) |
| D2 | The order in which to try seals if printed coupons fail. The review's order: a designed twist in a single material; a co-printed flexible lip; co-printed flexible hinges or webs; a glued film strip last. Only "non-printed last" is the operator's (A1) | Open (architecture ADR, after the coupons) |
| D3 | The glued film strip of ADR-0010 is on hold for the fan: by A1 a non-printed seal is used only if it is found that there is no printed way. Paper or film strips remain acceptable as a test tool (pasted text the operator approved with "i thik this is all good") | Decided |
| D4 | Blade length (the operator: "maybe ... up to about 300 mm on your bed"), blade count, overlap, tip outline, thickness | Open (architecture ADR) |
| D5 | A co-printed flexible part counts as printed for A1, ranked after a single-material print. The operator's words: "yes - maybe we should test this first?" | Working assumption (chosen by Claude under the operator's delegation, 2026-12-19). Confirmed or changed by print coupon C1, then C4 |

**Standing constraints on the blade** (the operator, 2026-12-19: "yes, with the exception that the hollow
is not filled in unless filling it improves our goal and main objectives..."):

| Row | What | State |
|---|---|---|
| G1 | No through-holes in the blade surface | Decided |
| G2 | Blades may touch with no gap | Decided |
| G3 | The blade's hollow is not filled in unless filling it improves the goal and main objectives | Decided |

**The V1.1 fan** (the V1 blade with a 22 mm tail below the pin; print files exist, nothing is printed):

| Row | What | State |
|---|---|---|
| H1 | A V1.1 fan is printed once as a test of the tail: the **flat** blade, twelve with the 22 mm tail, **no glued strip**. Its wind readings against fan 00 and the store fans are indications only. The operator left the choice to Claude | Working assumption (chosen by Claude under the operator's delegation, 2026-12-19) |
| H2 | The comfort test is defined in `spikes/2026-12-tail-test/README.md` | Working assumption (protocol written by Claude) |

**The glued strip is not part of any fan design:** not of the next fan (A1, D3), and it is not fitted to
the V1.1 tail-test print (H1). ADR-0009, ADR-0010 and ADR-0012 stay in force for the V1.1
fan only; where they differ from the rows above is set out in ADR-0014, "Relation to ADR-0009, ADR-0010
and ADR-0012".

## 4a. Exploration alongside the main line (ADR-0016, **proposed**)

Raised by the operator on 2026-12-23 and 2026-12-24. The states below are those the ADR proposes; they
take effect only if it is accepted. Nothing here changes a row above: D1 (rigid printed blades) and A1
(the materials rule) stand as they are. All of it is exploration under row E5.

| Row | What | State proposed |
|---|---|---|
| X1 | A fan of printed ribs with a membrane between them is explored alongside the rigid-blade line. The operator: "im open to testing anything"; "i think all of this can be added as on our current path, even if still exploratory" | Decided (as exploration, not as a design) |
| X2 | The first test: twelve flat printed ribs against twelve turned 45° after the pin, each with glued cloth ([`../spikes/2026-12-rib-fan-test/`](../spikes/2026-12-rib-fan-test/README.md)). The operator proposed it | Decided (the test) |
| X3 | Cloth and glue in these tests are a test tool. A1 is unchanged. The operator: "the material rule can change if we change from the current pannel/blade like design to a rib like design" | Open (architecture ADR, with X4) |
| X4 | Whether the next fan is rigid blades or ribs with a membrane | Open (architecture ADR, after the rib fan test and the coupons) |
| X5 | A printed membrane, which would keep a rib fan within Tier 2 | Open (no coupon designed) |
| X6 | Simulation tools stay free and open-source. The operator: "going commercial and/or expensive is not what id like, so if SU2 is the best route then we continue on this route" | Decided |
| X7 | Bending is explored in the simulation now, as a spike. The operator: "if adding 'bending' physics or otherwise (and you think its worth it) then im good with it". ADR-0015 rows S15 and S16 are unchanged | Decided (that the spike is run) |
| X8 | The first route is prescribed bending in SU2 (the bend taken from a measurement), starting with a go or no-go; a coupled calculation with other free tools is held back as a referee | Working assumption (Claude's choice, from [the survey](research/flexible_simulation_survey_2026-12-24/README.md)) |
| X9 | Cloth that bellies is not simulated; it is tested on printed fans | Working assumption (from the survey, which ran nothing) |
| X10 | Stiff stand-ins may be simulated for the rib fan and for handedness, prediction first; their results are leads | Working assumption |
| X11 | If the design moves to ribs and a membrane, the optimizer may be run on printed and measured fans | Open (optimization ADR) |
| X12 | Measurements from a printed rib for the bending work: tip drop under a weight, a pluck test, slow-motion video of a swung rib | Working assumption (protocol to be written) |

## 5. What changed from V1, and why

| V1 | Now | Why |
|---|---|---|
| The simulation's ranking was taken as a wind ranking | Not trusted as wind data [E1, Decided] | The runs used a wrong fluid reference state, the solver stopped at its minimum iteration count, and the score is a straight line in five knobs (review Finding 1) |
| Wind = net push across the blade's face; the two strokes cancel | Wind forward, base to tip, from both strokes [B2, Decided] | The operator, 2026-12-18 and 2026-12-19 (ADR-0014 Q20, Q24) |
| Effort was not in the objective | Minimizing swing effort is part of the goal [B1, Decided]. How it is weighted by direction is a working assumption [B3]; how it is combined with wind is open [B5] | The operator, 2026-12-18 (ADR-0014 Q2) |
| TO: stiffest shape at a fixed amount of material | Least swing inertia and held weight under the cap [C1, Decided]; integrity includes staying stiff enough to keep the seams closed [C3, Decided]. What TO varies is open [C2] | The operator (ADR-0014 Q7, Q26); the printed blades bent and the seams opened |
| Seams, stop and grip were assumed to work | Printed seal, stop and hold are the working direction, tested by coupons [D1, Pending] | The printed fan gapped at the seams, had no open stop and hurt the palm |
| A glued strip was adopted for V1.1 | A non-printed seal only if there is found to be no printed way [A1, D3, Decided]. The flat V1.1 fan is printed once without it, as a tail test [H1] | The operator (ADR-0014 Q1, Q19, Q27) |
| Decisions lived in plans and chat | Decisions are ADRs, accepted by the operator in words before code depends on them [F2, Decided] | The operator (ADR-0014 Q15, Q22) |
| About 2,000 tests, none running the solver | Tests are not bent to fit code; V1 code is vetted before reuse; the kept code is brought to the testing requirements before building again [F3, F4, F9, Decided] | The operator (ADR-0014 Q15, Q16, Q23); the tests passed while the simulation was wrong |
| V1 code and plans on `main` | Only vetted code stays; the rest is removed or archived [F1, Decided; ADR-0013] | The operator (ADR-0014 Q14) |

## 6. How the work is done

The binding rules are in `CLAUDE.md`.

| Row | What | State |
|---|---|---|
| F1 | All code and documentation from now on is correct and follows the current decisions. What disagrees with the current direction is archived or removed (the operator leaned to archiving "but deffer to your suggestion"; ADR-0013, accepted in words, chose removal for code and the archive for documents) | Decided |
| F2 | Decisions are ADRs, accepted before code depends on them; accepted ADRs are never edited but for the status line; a change of mind is a new ADR. An ADR is accepted only when the operator says so in words; a merge is not acceptance. (The statuses rejected and retired were added by Claude) | Decided |
| F3 | Existing tests are not bent to fit new code; code has to pass the tests | Decided |
| F4 | Code carried over from V1 is reviewed, checked and verified before it is reused, together with its tests | Decided |
| F5 | Experiments that produce evidence for a decision live in `spikes/` and need no ADR (a working rule in `CLAUDE.md` §7.5, written by Claude) | Open (a working rule; the operator has not ruled on it in words) |
| F6 | A change to a technical decision needs a new measurement or a new check of saved data; a statement of the operator's goals is itself the source. Predictions are written before tests (a working rule in `CLAUDE.md` §7.4, written by Claude) | Open (a working rule; the operator has not ruled on it in words) |
| F7 | Tests run automatically on GitHub | Decided |
| F8 | Reviews of old code and agent briefs are compared against something written, not against a session's memory. The form that exists (this page plus ADRs) was the operator's suggestion put as a question ("maybe both? a single general file plus ADRs?") | Decided |
| F9 | **Before building again, the old code that is kept is brought back to the testing requirements:** 80 % or more coverage, and code that passes the tests rather than tests bent to pass the code. This is the next stage of work | Decided |
| F10 | The deletion of five tests of the kept `bo/backbone.py` is accepted, on Claude's recommendation that the module's fix brings new known-answer tests | Decided |
| F11 | ADR-0013 is accepted in its amended text | Decided |

## 7. Decision log

| Date | What | Record |
|---|---|---|
| 2026-12-18 | The direction baseline written and merged as a proposal | ADR-0014 (proposed) |
| 2026-12-18 | V1 retired: what is kept, fixed, archived and removed. The operator accepted the first draft ("yep im ok with both ADRs") | ADR-0013 |
| 2026-12-18 | ADR-0013 carried out: verified kernels extracted; 74 modules, the simulation templates, 43 scripts and all notebooks removed from `main` (preserved at tag `v1-final`); V1 documents and withdrawn data moved to `docs/archive/`. Where the outcome differs from the ADR's text is in the execution record. Still to do under it: the six named fixes (its decision 4) and `docs/roadmap.md` (its decision 15) | ADR-0013; [`research/adr_0013_execution_2026-12-18/README.md`](research/adr_0013_execution_2026-12-18/README.md); the vetting ledger |
| 2026-12-18 | ADR-0001 to ADR-0005, ADR-0007 and ADR-0008 retired. ADR-0006 rejected in favour of the simulation ADR to come. ADR-0011 (V1 data stays valid) rejected | ADR-0013 decision 18; `docs/adr/retired/` |
| 2026-12-18 | ADR-0009, ADR-0010 and ADR-0012 stay accepted for the V1.1 fan only | ADR-0013 decisions 18 and 22 |
| 2026-12-19 | A secondary review found that ADR-0014 overstated the operator; the operator answered seven questions | [`research/adr_0013_execution_2026-12-18/`](research/adr_0013_execution_2026-12-18/README.md), files 4–7 |
| 2026-12-19 | ADR-0013 accepted in its amended text ("accept the revision") | ADR-0013 status line |
| 2026-12-19 | ADR-0014 revised against the operator's answers, then accepted by the operator with one change (the pivot pin may be a non-printed part) | ADR-0014 |
| 2026-12-19 | The kept code brought to the testing requirements (row F9): the six named fixes of ADR-0013, coverage of lines and branches on every file, checkers on every pull request | [`research/kept_code_2026-12-19/`](research/kept_code_2026-12-19/plan.md); the vetting ledger |
| 2026-12-19 | The old V2 plan and backlog reviewed against the direction; their ideas carried into `backlog.md`; the originals archived | [`research/v2_plan_review_2026-12-19/`](research/v2_plan_review_2026-12-19/README.md) |
| 2026-12-19 | The roadmap accepted by the operator ("i accept the roadmap.") | [`roadmap.md`](roadmap.md) |
| 2026-12-24 | The operator raised a fan of ribs with a membrane, asked for a quick flat-against-turned rib print, asked for a survey of free tools for bending, and asked that this be documented. Written as a proposal | ADR-0016 (proposed) |

Decisions still to come, each as its own ADR after its evidence: objective, simulation, architecture, TO
formulation, optimization, measurement. What each waits on is in [`adr/README.md`](adr/README.md).

## 8. Where things are

| For | Read |
|---|---|
| The working rules | [`../CLAUDE.md`](../CLAUDE.md) |
| Every decision and its status | [`adr/README.md`](adr/README.md) |
| The operator's statements, verbatim | [`adr/0014-direction-baseline.md`](adr/0014-direction-baseline.md), appendix; the answers of 2026-12-19 with the questions as asked are in [`research/adr_0013_execution_2026-12-18/7_operator_answers_2026-12-19.md`](research/adr_0013_execution_2026-12-18/7_operator_answers_2026-12-19.md) |
| Why the direction changed | [`research/architecture_review_2026-12-18/README.md`](research/architecture_review_2026-12-18/README.md) |
| How ADR-0013 was carried out, and the secondary review | [`research/adr_0013_execution_2026-12-18/README.md`](research/adr_0013_execution_2026-12-18/README.md) |
| Which V1 code was kept, and what may be built on | [`research/v1_code_vetting_2026-12-18/README.md`](research/v1_code_vetting_2026-12-18/README.md) |
| What is where under `docs/` | [`README.md`](README.md) |
| Retired and rejected decisions | [`adr/retired/`](adr/retired/), listed in [`adr/README.md`](adr/README.md) |
| V1 plans, reviews and spike documents (not current) | [`archive/README.md`](archive/README.md) |
| V1 result files kept as records (not wind data) | [`../data/README.md`](../data/README.md) |
| V1 code | The git tag `v1-final` |
| Experiments in progress | [`../spikes/README.md`](../spikes/README.md) |
| Measurements of the printed fans | [`phase_logs/v2_w0_ground_truth.md`](phase_logs/v2_w0_ground_truth.md) |
| The stages of work | [`roadmap.md`](roadmap.md) |
| Ideas kept for later decisions | [`backlog.md`](backlog.md) |

## 9. Order of work

The order of work is [`roadmap.md`](roadmap.md), accepted by the operator on 2026-12-19. This section
stood in for it until then; its three steps are the roadmap's stages 0 to 2.
