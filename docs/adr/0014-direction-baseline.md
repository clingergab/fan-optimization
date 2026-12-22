# ADR-0014 — Direction baseline: the operator's statements of 2026-11-25 to 2026-12-19

**Status:** Accepted (operator, 2026-12-19). The operator's words, after one change (the pivot pin may be a
non-printed part, row A9): "otherwise i think im good with the ADR" (Q36). First proposed 2026-12-18;
revised 2026-12-19 after the secondary review. Rows E3 and E5 (working assumptions) are settled, and row E6 is
settled as far as the simulation regime, by ADR-0015 (accepted 2026-12-22).
**Supersedes:** **in part**
ADR-0009 (its section "Why the V1 optimization results still apply") and ADR-0010 (decisions 2–3, for any
fan other than V1.1). ADR-0009, ADR-0010 and ADR-0012 stay in force for the V1.1 fan only; how this ADR
relates to them is the section "Relation to ADR-0009, ADR-0010 and ADR-0012" below.
**Related:** [`../direction.md`](../direction.md) (the overview that summarises this ADR row for row),
ADR-0013 (retirement of V1), `docs/research/architecture_review_2026-12-18/README.md` (the review),
`docs/research/adr_0013_execution_2026-12-18/6_review_adrs_and_direction.md` (the secondary review this
revision answers), `docs/research/adr_0013_execution_2026-12-18/7_operator_answers_2026-12-19.md` (the
operator's answers of 2026-12-19, with the questions as asked), `CLAUDE.md` (the working rules).

## Context

Between 2026-11-25 and 2026-12-19 the operator set a new direction for the project in conversation: what
the fan is, what is being optimized, and how the work is to be done. Until 2026-12-18 those statements
lived in a chat session and in paraphrases spread over `CLAUDE.md` §1, the review and ADR-0013. This ADR
records the statements themselves, so that later work and reviews compare against a written source.

**Why it was revised.** The first text (2026-12-18) was marked as accepted on the strength of a merged pull
request. A secondary review then found that it overstated the operator in places: hedged remarks and
questions were written as decisions, one sentence quoted as the operator's was not theirs, and the
operator's doubt about the swing rig was left out. The operator agreed that a merge is not acceptance
(Q22) and answered seven questions (Q24–Q30). This text is corrected against those answers and is Proposed
again.

**The operator's framing (2026-12-19, Q22):** "the main thing we want is more in line with a clean state
we create now, that still lets us build as we decide moving forward. i think we can treat it as starting
from scratch but with some preexisting items..."

The appendix quotes the operator verbatim. Where this ADR's wording and a quote differ, the quote wins.

## Decision

Each row has one of four states:

- **Decided** — the operator said it in words. The row cites the quote (Q numbers are in the appendix).
  Where the operator's words carry an "i think" or similar, the row quotes it. Where one sentence of a
  row is not the operator's, the row says whose it is.
- **Working assumption** — chosen by Claude under the operator's delegation of 2026-12-19 (Q26: "for the
  rest of the items i reffer to your judgment ... so go with whatever you suggest is inline with what we
  are aiming for..."). It is not the operator's decision. The row names the test or event that confirms
  or changes it.
- **Pending** — a working direction that a named test confirms or kills.
- **Open** — nobody has decided.

Two rows (A6, B8) are marked **Fact**: they are not decisions, but things that were checked, and they
give where.

**No code and no document may depend on a Working-assumption, Pending or Open row as if it were decided**
(`CLAUDE.md` §7.2). No row rests on the operator not having objected to something.

### A. The product

| # | Item | State | Source |
|---|---|---|---|
| A1 | Ideally the fan is completely 3D printed, as long as that gives a truly optimized printed fan. If it is found that printing alone cannot give a design that folds and opens with no gaps, or cannot give an optimized fan (A7), adding a non-printed part such as the seal is fine. The operator named a second route in the same sentence: "or we do the research". The operator's expectation, in their words: "i think from your current findings that it should be possible" | Decided | Q1, Q19 |
| A2 | It is a folding hand fan that has to be comfortable to hold and swing. Comfort and the fold are taken into account to set the limits on size | Decided | Q7 (answer 5), Q11 |
| A3 | The grip is designed for the hand: the pivot sits above a tail that rests in the palm. This is the direction of ADR-0009 and ADR-0012 (a 22 mm tail on the V1.1 fan). The operator's words behind it are the discomfort and the pin position in Q11; the tail itself is not in a quote | Pending (a comfort test of a fan with the tail. The flat V1.1 fan is printed for that test: H1) | Q11, ADR-0009, ADR-0012 |
| A4 | There is a cap on total weight: 300 g to start with, counted as the sum of the blades. The operator's reasons: "i think more will hinder longer usage... and the large fan from the store was around 250 or less from what i can recall..." (The large store fan was weighed at 126.4 g: `docs/phase_logs/v2_w0_ground_truth.md`.) | Decided | Q26 |
| A5 | Lights in the blades come in a later version, fitted to the optimized design without compromising it. This is carried from `docs/V2_backlog.md` ("V2.5 — Lit blades"), a superseded document that records it as an operator decision of 2026-11-24 without quoting the operator | Open (to be confirmed by the operator in words) | `V2_backlog.md` (superseded); no quote |
| A6 | The printer is a Bambu Lab H2C. Two nozzles is the operator's "i think". The build volume of about 330 × 320 × 325 mm is the figure used in the review; it is not from the operator and has not been checked against the printer | Fact (the model: the operator, Q4. The nozzle count and build volume are unchecked) | Q4; review README |
| A7 | An optimized fan "should at least be as good as a store bought fan" | Decided | Q19 |
| A8 | How "at least as good as a store-bought fan" is measured: which store fans, and which quantities | Open (measurement ADR) | — |
| A9 | The pivot pin, the part inserted to hold the blades, may be a non-printed part, such as a bought metal pin | Decided | Q36 |

### B. The objective

| # | Item | State | Source |
|---|---|---|---|
| B1 | Maximize wind and minimize swing effort over continuous up-and-down swinging for some time, not one stroke only. Effort is taken over the same time or cycles as the wind | Decided | Q2, Q7 (answer 1) |
| B2 | **Wind forward.** Forward is the direction from the base of a blade to its tip. In the operator's example: with the fan open and aimed at the face, forward is the direction from the hand to the face, towards the face and away from the base. The wind that matters is wind that goes that way, not everything leaving the fan. The up stroke and the down stroke each produce their own amount. The fan is not always aimed at the holder: "i might swing it towards another person" | Decided | Q20, Q24, Q7 (answer 1) |
| B3 | Effort is weighted by direction and includes gravity, and the stroke may be faster down than up. **In plain words:** pulling the fan down is easier for a person than pushing it up, so a newton-metre of effort (a unit of turning effort) on the up stroke should count for more than one on the down stroke. The operator's own words were a guess ("i guess effort can be weighted by direction and includes gravity...") and, on 2026-12-19, "not sure what 'Effort weighted by direction' means" | Working assumption (chosen by Claude under the operator's delegation, 2026-12-19). Confirmed or changed by evening tests T1 (time of the down half against the up half) and T2 (pull strength down against up): if they show no difference, the two strokes are weighted equally | Q7 (answer 1), Q5, Q26 |
| B4 | The optimizer decides whether a cup or any other shape is worth it. Designs that are counter-intuitive are welcome if they are physically verified | Decided | Q6, Q7 (answer 1) |
| B5 | How wind and effort are combined. The operator's words: "divided(or such)". The candidates listed so far (a ratio; a trade-off curve between the two, called a Pareto front; wind at a fixed effort) are Claude's list, not the operator's | Open (objective ADR) | Q7 (answer 1) |
| B6 | How far from the fan forward wind is counted, and over how large a zone | Open. Waits on the stroke video (evening test T1) and the tuft test (evening test T9) | — |
| B7 | The direction weights, and the stroke itself (frequency, amplitude, pivot, plane, up and down speeds) | Open. Waits on evening tests T1 and T2 | Q5 |
| B8 | The V1 score was the signed cycle-mean force on one isolated blade, measured across the blade's face, with the two strokes cancelling. Across the face is at right angles to base-to-tip, so by B1 and B2 it is not the objective | Fact (review Finding 2; `data/README.md`) | review Finding 2 |

### C. Structure — topology optimization (TO)

"TO" is the operator's term. The operator asked whether "structure optimization" is the same thing and
whether there is a difference (Q21). Claude's answer, to which the operator has not replied: the term is
used here in its broad sense, deciding where material goes and how much. That covers layout (where there
is material and where there is none), sizing (wall count and thickness) and infill (pattern and density);
in the narrow textbook sense topology optimization is only the first of these. This is a working usage,
not a decision.

| # | Item | State | Source |
|---|---|---|---|
| C1 | TO minimizes swing inertia (how hard it is to start and stop the swing) and the weight held, under the weight cap. Total mass is only a stand-in for effort. The operator's answer began "i think yes - i think the structure step should..." | Decided | Q7 (answer 3), Q2 |
| C2 | What TO chooses. The operator's hope: that TO would find "how/where/amount of infill is needed to maintain structural integrity". Whether wall count and infill pattern are also its variables was proposed by Claude and has not been answered | Open (TO formulation ADR) | Q9 |
| C3 | Structural integrity includes staying stiff enough to keep the seams closed. The operator's reason: "this also inlines with both preventing gaps and maximizing wind (since flex reduces wind as far as i understand)". The size of gap that counts as closed (Claude proposed about 0.3–0.5 mm) is not decided: C4 | Decided | Q26 |
| C4 | The formulation: the constraints (including the seam-gap figure and the load cases), the element type, and the material model for printed plastic | Open (TO formulation ADR) | — |

### D. Architecture

| # | Item | State | Source |
|---|---|---|---|
| D1 | Rigid printed blades on a pivot pin remain the main line, redesigned so that the seal between blades, the open stop and the hold between neighbours are printed features. The working direction is the review's (Finding 3); the operator agreed to it being written as pending the coupons | Pending (print coupons C1–C6, `spikes/2026-12-print-coupons/`) | Q13, review Finding 3 |
| D2 | The order in which to try seals if printed coupons fail. The review's order is: a designed twist in a single material; a co-printed flexible lip; co-printed flexible hinges or webs; a glued film strip last. Only "non-printed last" is the operator's (A1); the rest of the order has not been put to the operator | Open (architecture ADR, after the coupons) | review Finding 3; A1 |
| D3 | The glued film strip of ADR-0010 is on hold for the fan: by A1 a non-printed seal is used only if it is found that there is no printed way. Paper or film strips remain acceptable as a test tool: that sentence is from text of another Claude session which the operator pasted and approved with "i thik this is all good" | Decided | Q1, Q19, Q34 |
| D4 | Blade length (the operator: "maybe somewhere along the lines of blade length up to about 300 mm on your bed"), blade count, overlap, tip outline, thickness | Open (architecture ADR) | Q7 (answer 5) |
| D5 | A co-printed flexible part counts as printed for A1, ranked after a single-material print. The operator's words: "yes - maybe we should test this first?" | Working assumption (chosen by Claude under the operator's delegation, 2026-12-19). Confirmed or changed by print coupon C1 (does a flexible lip print and stay attached on this printer), then C4 | Q7 (answer 2), Q26 |

### E. Simulation, optimization and ML

| # | Item | State | Source |
|---|---|---|---|
| E1 | The V1 simulation results are not trusted as wind data. This is ADR-0013's decision (its context and decisions 11–12), which the operator accepted in words; the evidence is the review's Finding 1 | Decided | Q33, Q29; ADR-0013 |
| E2 | ML is used to find the optimal design, with aerodynamic optimization (AO) and TO: "this is the whole point of using ML". The operator's ideal, in their word "ideally": AO and TO used in tandem, shape and structure together. How and when the two are coupled is Open (E6) | Decided | Q6, Q2, Q8 |
| E3 | Optimization starts on printed fans and switches to the simulator once it reproduces measured differences between printed fans. The operator put this as a question ("maybe both? ... what do you think?") and then delegated it. How the printed fans are measured is Open (E4, A8) | Working assumption (chosen by Claude under the operator's delegation, 2026-12-19). Confirmed or changed by the result of the solver go/no-go spike and by the first comparison of simulated against measured differences between printed fans; settled in the simulation and optimization ADRs | Q7 (answer 4), Q26 |
| E4 | The swing rig is **deferred**: "my feeling is the rig is not a high priority and can come later". Whether it is built at all, and when, is not decided. The operator's earlier doubt stands unanswered in any decision: "it doesnt actually mimmic or test my own effort over time, and not sure the effor to build this is worth its findings". Nothing earlier in the order of work waits on a rig | Open (deferred by the operator) | Q25, Q31 |
| E5 | No optimization campaign runs on a simulator that has not reproduced measured differences between printed fans. This is the condition in E3 written as a rule; `CLAUDE.md` §7.4 item 6 carries it as a working rule written by Claude | Working assumption (chosen by Claude under the operator's delegation, 2026-12-19). Confirmed or changed with E3 | Q7 (answer 4), Q26 |
| E6 | The simulation regime (which equations and settings the solver uses), the design parameterization (which numbers describe a blade), the optimizer, the surrogate models (fast stand-ins trained on results), and how AO and TO are coupled | Open (their ADRs). The solver go/no-go spike is the first evidence for the regime | — |

### F. How the work is done

| # | Item | State | Source |
|---|---|---|---|
| F1 | All code and documentation from now on is correct and follows the current decisions. What disagrees with the current direction is archived or removed: on archiving the operator said "i lean towards option one but deffer to your suggestion"; ADR-0013, which the operator accepted in words, chose removal from `main` for code and the archive for documents | Decided | Q14; ADR-0013 (Q33, Q29) |
| F2 | Decisions are ADRs, accepted before code depends on them; accepted ADRs are never edited but for the status line; a change of mind is a new ADR. An ADR is accepted only when the operator says so in words; a merge is not acceptance ("agreed on the broad rule"). The statuses in the operator's text are proposed, accepted and superseded; rejected and retired were added by Claude (retired after the operator's question Q17) and are in `CLAUDE.md` §7.2. The operator offered the text with "something maybe like" and "feel free to ... push back" | Decided | Q15, Q22, Q17 |
| F3 | Existing tests are not bent to fit new code; code has to pass the tests. (`CLAUDE.md` §5.4 has seven points: four are from the operator's text, one of them with a sentence added by Claude; three were added by Claude) | Decided | Q15, Q23 |
| F4 | Code carried over from V1 is reviewed, checked and verified before it is reused, together with its tests | Decided | Q16 |
| F5 | Experiments that produce evidence for a decision live in `spikes/` and need no ADR. This is a working rule in `CLAUDE.md` §7.5, written by Claude; it is followed, but it is not a statement of the operator's | Open (a working rule; the operator has not ruled on it in words) | `CLAUDE.md` §7.5 |
| F6 | A change to a technical decision needs a new measurement or a new check of saved data; a statement of the operator's goals is itself the source. Predictions are written before tests. This is a working rule in `CLAUDE.md` §7.4, written by Claude from the review; it is followed, but it is not a statement of the operator's | Open (a working rule; the operator has not ruled on it in words) | `CLAUDE.md` §7.4 |
| F7 | Tests run automatically on GitHub | Decided | Q14 |
| F8 | Reviews of old code and agent briefs are compared against something written, not against a session's memory. The form that exists (one overview, `docs/direction.md`, plus ADRs) was the operator's suggestion put as a question: "maybe both? a single general file plus ADRs?"; it is confirmed if the operator accepts this ADR | Decided | Q18 |
| F9 | **Before building again, the old code that is kept is brought back to the testing requirements:** 80 % or more coverage, and code that passes the tests rather than tests bent to pass the code. This is the next stage of work | Decided | Q23 |
| F10 | The deletion of five tests of the kept `bo/backbone.py` (they took their inputs from the removed V1 codec) is accepted, on Claude's recommendation that the module's fix brings new known-answer tests | Decided | Q28 |
| F11 | ADR-0013 is accepted in its amended text (the sweep additions) | Decided | Q29 |

### G. Standing constraints on the blade

Asked on 2026-12-19 whether three standing rules of theirs should be recorded here, the operator answered
"yes, with the exception that the hollow is not filled in unless filling it improves our goal and main
objectives..." (Q30). The wording of G1 and G2 is the question's; the operator's word is "yes". G3 is
the operator's exception.

| # | Item | State | Source |
|---|---|---|---|
| G1 | No through-holes in the blade surface | Decided | Q30 |
| G2 | Blades may touch with no gap | Decided | Q30 |
| G3 | The blade's hollow is not filled in unless filling it improves the goal and main objectives | Decided | Q30 |

### H. The V1.1 fan

| # | Item | State | Source |
|---|---|---|---|
| H1 | Whether a V1.1 fan is printed and tested, and how. The operator asked ("is there any point in printing the v1.1 with the patching, given the failures we discovered? or just move forward with our new vision?") and then left the choice to Claude ("i'll let you decide ... what do you think is most useful?"). **Chosen by Claude under that delegation:** print the **flat** V1.1 blade once, twelve blades with the 22 mm tail and **no glued strip**, as a test of the tail (A3). It also gives two rough comparisons, flat against curved and against the store fans, whose wind readings are indications only. The curved V1.1 files are not printed unless the tail result needs them | Working assumption (chosen by Claude under the operator's delegation, 2026-12-19; confirmed or changed by the operator on reading this, and by the tail test itself) | Q27, Q35 |
| H2 | What the comfort test is: `spikes/2026-12-tail-test/README.md` defines it (swing time until it hurts, fan 00 against the tailed fan, both orders, with a stated pass criterion) | Working assumption (protocol written by Claude; the operator may change it) | Q35, ADR-0009 |

## Relation to ADR-0009, ADR-0010 and ADR-0012

Those three ADRs were accepted on 2026-12-18 and are in force **for the V1.1 fan only** (ADR-0013,
decisions 18 and 22). Their bodies are frozen and are not edited by this ADR. They disagree with rows
here in three places:

| Their text | The row here | Which governs |
|---|---|---|
| ADR-0009, section "Why the V1 optimization results still apply" | E1: the V1 simulation results are not trusted as wind data | E1, through ADR-0013 (accepted) |
| ADR-0010 decisions 2–3 and ADR-0012: a glued strip is the open stop and seal of the V1.1 fan | A1 and D3: a non-printed seal only if there is found to be no printed way | For any fan other than V1.1: A1 and D3. For the V1.1 fan itself: Open (H1) |
| All three name ADR-0011 (rejected) and code that is no longer on `main` | — | ADR-0013 |

- While this ADR is Proposed it supersedes nothing, and a note in the index does not amend an accepted
  ADR. If the operator accepts this ADR, the status lines of ADR-0009 and ADR-0010 are pointed forward to
  it in the same change (`CLAUDE.md` §7.2), for the parts named in the header.
- **The glued strip is not part of any fan design:** not of the next fan (A1, D3), and it is not fitted to
  the V1.1 tail-test print (H1).
- ADR-0012 keeps the V1 detent unchanged because "the seam strip sets the open angle". Without the strip
  the V1.1 fan has no open stop. The tail test (H1) is a test of the grip only, so it does not need one; the fan is held open by hand or with tape, as a test tool.

## Evidence

- **The operator's statements (argument).** Every Decided row cites a statement in the appendix. Three
  of them (E1, F1's second sentence, F11) rest on ADR-0013, and cite the operator's words accepting that
  ADR (Q33 for the first draft, Q29 for the amended text). D3's second sentence rests on pasted text the
  operator approved (Q34). These are choices about what to build and how to work, not claims about
  physics.
- **Rows that rest on documents, not on the operator's words:** A3 (ADR-0009, ADR-0012), A5 (a superseded
  backlog), A6 (the review, for the build volume), B8 (the review's Finding 2), D1 and D2 (the review's
  Finding 3), F5 and F6 (`CLAUDE.md`). None of them is marked Decided.
- **Working assumptions (B3, D5, E3, E5)** rest on the delegation in Q26 and on Claude's judgement. Each
  names its test.
- **Measurement and checks of saved data:** E1 rests on the review's Finding 1 (re-checked in the repo).
  A3 and D1 rest on observations of the printed fan (`docs/phase_logs/v2_w0_ground_truth.md`).
- **Tests that would confirm the Pending rows:** a comfort test of a tailed fan for A3 (not yet defined:
  H2); print coupons C1–C6 (`spikes/2026-12-print-coupons/README.md`) for D1.

## Alternatives considered

- **Leave the direction in `CLAUDE.md` §1 and the review.** Rejected: those are paraphrases, and no single
  place separated what is decided from what is open.
- **One frozen document only, or one living document only.** The operator suggested both ("maybe both? a
  single general file plus ADRs?", Q18): this ADR as the record, and `docs/direction.md` as the readable
  overview kept current.
- **Keep the 2026-12-18 text as an accepted ADR and correct it by a superseding ADR.** Not chosen: the
  acceptance was inferred from a merge, which the operator agreed is not acceptance (Q22), so the text is
  treated as the proposal it was.

## Consequences

- `docs/direction.md` agrees with this ADR row for row, with the same four states, and is updated in the
  same change as every ADR.
- `CLAUDE.md` §1.1 is a summary of this ADR; §7.2 defines acceptance; §7.7 requires reviews and briefs to
  cite written sources.
- **The next stage of work is F9:** the kept code is brought up to the testing requirements before
  anything new is built. After it come the physical tests that cost nothing and the first print coupon,
  and then the decisions that follow from them, each as its own ADR after its evidence. The order is in
  `docs/direction.md` ("Order of work"); `docs/roadmap.md` does not exist yet.
- Every later ADR (objective, simulation, architecture, TO formulation, optimization, measurement) cites
  the rows here that it settles.
- When a row's state changes after this ADR is accepted, the current state is in `docs/direction.md`; the
  table here is the record as of acceptance.
- No existing test changes.

## Open

- Open rows: A5, A8, A9, B5, B6, B7, C2, C4, D2, D4, E4, E6, F5, F6.
- Working assumptions chosen under delegation, for the operator to confirm or change: B3, D5, E3, E5, H1, H2.
- Pending rows: A3, D1.
- Working assumptions: B3, D5, E3, E5.
- This ADR itself: Proposed until the operator accepts it in words.

## Appendix — the operator's statements, verbatim

Quoted as written, with dates in the operator's local time. Spelling is the operator's. Q1–Q21 were
taken from the conversation of 2026-11-25 to 2026-12-18; the corrections to them made on 2026-12-19 are
from the secondary review (`6_review_adrs_and_direction.md`, section 2), which checked each quote against
the transcript. Q22–Q33 are from `7_operator_answers_2026-12-19.md`. Entries marked *(exchange)* record
something Claude proposed and what the operator replied; the proposal is not the operator's statement.

- **Q1 (2026-12-18), on why rigid blades, and on non-printed parts:** "i think the rigid blades vs sticks
  and leaf - if im understanding you correctly - was based on the idea that ideally i was hopping to build
  this entire thing with 3d printing... so for example our current patch adds the seal design is a non
  printable patch... which kinda goes againt the original plan to fully use 3d printing... now if we find
  that there is no way around it; if there is no way to 3d build a desing that can fold and open with no
  gaps, and adding something like the seal is the only way to go, then thats fine - its a fine worth using
  when we learn our to optimize the desing and so on..."
- **Q2 (2026-12-18), the vision:** "i think what we are trying to build is a 3d printable fan that is
  optimized using AO for maximum wind, and TO for minimal mass/weight while preserving instegural
  structrue... so the math is pretty much: maximize wind and minimize swing effort over time... (this
  means maximize swing wind and minimize effor that includes up and down swinging continuously for some
  time... not just maximizing the up swing or down swing...)"
- **Q3 (2026-12-18), on weight:** "FYI the current V1 design weight (~212) is not far more than the store
  bought large party fan - so again focus on optimization/maximization rules (with maybe a cap on total
  weight)"
- **Q4 (2026-12-18), the printer:** "my printer is bamboo labs H2C model which is think has 2 nozzles"
- **Q5 (2026-12-18), up against down:** "i think one more things that might matter to the up and down
  stroke is (probably for any person) people probably have move pull force downwards than upwards so this
  might affect 'effort' up vs down... and perhaps this needs a spike or something..."
- **Q6 (2026-12-18), on a cup and on why ML:** "given a person has the ability to swing down with more
  force + gravity (minimal help), it does kinda make sense that some kind of cup shape (facing down) would
  generate more wind when swung downwards, and would take less effort to swing up (but will also generate
  less wind)... right? but your asymmetric gain is noted... and this is the whole point of using ML to
  find the optimal design... its to use AO and TO to find designs and structures that might be completely
  counter intuitive to humans, but/yet physicaly verified or whatever..."
- **Q7 (2026-12-18), answers to five questions:**
  1. "overall wind generation with both up and down each producing their own amound of wind (depending on
     design) while taking into account effort over time/cycles... so something like: wind delivered (away
     from the fan, not necesseraly towards my face - i might swing it towards another person...) over the
     full cycle, divided(or such) by effort over the time/cycle... i guess effort can be weighted by
     direction and includes gravity, and the stroke is allowed to be faster down than up. The optimizer
     then decides whether a cup or whatever shape is worth it...."
  2. On whether a co-printed flexible lip counts as printed: "yes - maybe we should test this first?"
  3. "i think yes - i think the structure step should minimize swing inertia and the weight you hold,
     under the weight cap. Total mass is only a stand-in for effort."
  4. On whether optimization on printed fans counts: "maybe both? start on printed fans with the rig, then
     switch to the simulator once it reproduces measured differences. what do you think?"
  5. On blade length and count: "open, probably within limits... maybe somewhere along the lines of blade
     length up to about 300 mm on your bed, and blade count. Comfort and the fold should be taken into
     acount to set limits..."
- **Q8 (2026-12-18), on coupling AO and TO.** The same message as Q7 went on: "also consider and see if
  you agree with this pushback:", followed by three numbered points that were **text from another Claude
  session, pasted by the operator.** That pasted text is not the operator's statement. It included "Build
  the swing rig early, not as a fallback ..." and "the simulator is the main line if it passes
  validation". The operator's own comment on the first point (the rig) is Q31. The operator's own comment
  on the third point: "i would take this even further and remember that ideally the ML would use AO+TO in
  tandum to optimize wind generated from shape and structure while at the same time use TO to find where
  material can be removed without reducing integrity and such under force..."
- **Q9 (2026-12-18), on infill:** "when i printed i selected a setting with 15% infill and we found it
  didnt affect the strength or crack when swinging with high force... this is again an example of what i
  was hoping TO in an ML model would actually do properly (like finding how/where/amount of infill is
  needed to maintain structural integrity...)"
- **Q10 (2026-11-25), on mass:** "does the mass number matter? you should be able to see that in the end i
  printed with 15% infill and it came to be about 215g - so either way we know and want the blades to be
  thinner and bellow 300g..." (This was said about the V1 blades, three weeks before the new direction.
  The 300 g cap in A4 rests on Q26, not on this.)
- **Q11 (2026-11-29), on holding the fan:** "holding and swinging the fan is still uncomfortable - cant
  realy swing for long cause it hurts the palm of my hand"; and "our base, or the location of the pin, is
  all the way at the bottom near the bottom edge of the blade ... whereas the store bought fans have the
  pin higher on the rib"; and, rejecting a cardboard mock-up of a tail, "i dont agree with the cardboard
  tail - it will be frail and useless, i think moving the pin and reprinting makes more sense".
- **Q12 (2026-12-18)** *(exchange)*: Claude proposed that "'structural integrity' should include staying
  stiff enough to keep the seam gap under about 0.3–0.5 mm". The operator did not reply to that proposal
  at the time. Row C3 does not rest on this entry; it rests on Q26.
- **Q13 (2026-12-18)** *(exchange)*, on stating the architecture as decided or pending: Claude proposed
  writing it as pending the coupons; the operator answered "agree with you".
- **Q14 (2026-12-18), on correctness and archiving:** "we need to either archive anything that doesnt
  agree with our current direction, or add ADRs and documentation that clearly defines what and which
  documentation is no longer relevant or consistent... i lean towards option one but deffer to your
  suggestion..."; "in general i want all documentation and code from right now and moving forward to be
  correct, follow our new decisions, instructions, and plans..."; and "im ok with adding test runs on
  github, CI and so..."
- **Q15 (2026-12-18), on decisions and tests.** Introduced by the operator with "something maybe like:"
  and closed with "feel free to take this into consideration and suggest or push back if you see fit...":
  "**Decisions** are ADRs in `docs/adr/`, from `0000-template.md`. An ADR is accepted before code depends
  on it. Accepted ADRs are never edited, but for the status line, which is pointed forward when a later
  ADR changes them. A change of mind is a new ADR that supersedes the old one. Statuses: proposed,
  accepted, superseded." and "**Existing tests are not bent to fit new code**", followed by four points.
  (`CLAUDE.md` §5.4 now has seven points; see row F3.)
- **Q16 (2026-12-18), on old code:** "any and all code that will be carried over from V1 to our new
  direction should be reviewed, checked and verified to make sure we are not assuming the code is correct,
  and make sure that any previous code (and its tests) that is kept or might be reused, is properly vetted
  as correct and inline with our new directions and decisions..."
- **Q17 (2026-12-18), on retired ADRs:** "shouldnt retired ADRs be something like 'retired/archived' or
  so...?"
- **Q18 (2026-12-18), on a single capture:** "did we create any document (single overall capture) that
  actually outlines our changes, new decisions, architecture, and vision...? since we'd want to make sure
  all our new reviews and such against old code are actually compared against something and not just your
  memory from this chat...?"; and, asked whether it should be one living document or a frozen ADR: "maybe
  both? a single general file plus ADRs?" (The message closed with "let me know before you act".)
- **Q19 (2026-12-18), on how strict "entirely printed" is:** "i said idealy the fan should be completely 3d
  printed as long as we can create a trully optimized 3d printed fan - but if we find that with 3d
  printing only we cannot build an optimized plan (it should at least be as good as a store bought fan) as
  i said \"if there is no way to 3d build a desing that can fold and open with no gaps, and adding something
  like the seal is the only way to go, then thats fine\" or we do the research... but i think from your
  current findings that it should be possible..." (The message closed with "still worth adding a sentence
  to that section in the doc...".)
- **Q20 (2026-12-18), on which wind counts:** "wind that matters is wing that goes in the direction of base
  to tip... not 'everything leaving the fan'... the main point is something more along the lines of 'wind
  forward'..."
- **Q21 (2026-12-18)** *(exchange)*, on terms: "'structure optimization' is synonimous with TO (topology
  optimization)? is there a difference?" Claude's answer is at the head of section C. The operator has
  not replied to it.

Statements of 2026-12-19 (from `7_operator_answers_2026-12-19.md`, which also gives each question as
asked):

- **Q22 (2026-12-19), on the rule that "accepted" must mean the operator said so in words, and on the
  overall aim:** "agreed on the broad rule - the main thing we want is more in line with a clean state we
  create now, that still lets us build as we decide moving forward. i think we can treat it as starting
  from scratch but with some preexisting items..."
- **Q23 (2026-12-19), on what comes before building anything new:** "on the new test findings: i feel like
  before we start building again we should get back to our testing requirements on our old code that we
  keep such as 80+% covarage, and ensuring that code logic passes our tests rather than bending tests to
  pass code..."
- **Q24 (2026-12-19), on what "wind forward" means** (asked: air leaving past the tip along the fan's
  length; air going toward whatever the fan is aimed at; or leave it open until the stroke video):
  "forward should be pretty clear - forward is the direction from base or a blade to its tip. when open,
  if im aiming the fan towards my face then forward is the direction from my hand to my face... forwards
  is towards my face, away from the base...  not sure if this needs more clearing..."
- **Q25 (2026-12-19), on the swing rig** (asked: build it before the first batch of printed fans, or
  decide after the evening tests): "how much work is building the rig? my feeling is the rig is not a high
  priority and can come later." (The measurement report's estimate: about 75–100 USD of parts and two
  weekends.)
- **Q26 (2026-12-19), on which of five items are firm** (asked about: a weight cap of 300 g; effort
  weighted by direction, with gravity included; a co-printed flexible part counts as printed; optimization
  starts on printed fans, then moves to the simulator once it matches measurements; integrity includes
  staying stiff enough to keep the seams closed):

  > firm:
  > - lets start with a total cap (sum of blades) of 300g. i think more will hinder longer usage... and the
  >   large fan from the store was around 250 or less from what i can recall...
  > - Integrity includes staying stiff enough to keep the seams closed - this also inlines with both
  >   preventing gaps and maximizing wind (since flex reduces wind as far as i understand)
  >
  > for the rest of the items i reffer to your judgment (also not sure what 'Effort weighted by direction'
  > means) so go with whatever you suggest is inline with what we are aiming for...

- **Q27 (2026-12-19), on the V1.1 fan** (asked: is it printed and tested without the glued strip?): "not
  done. not even printed yet. is there any point in printing the v1.1 with the patching, given the
  failures we discovered? or just move forward with our new vision?" This is a question back, not a
  decision.
- **Q28 (2026-12-19), on the five deleted optimizer tests** (asked: accept the deletion, with new
  known-answer tests required when that module is fixed?): "go with your recommendation"
- **Q29 (2026-12-19), on ADR-0013's amendments** (asked: do you accept the version with the sweep
  additions: two scripts kept, the extra deletions, the frozen-module group, the retired status?): "accept
  the revision"
- **Q30 (2026-12-19), on three standing rules** (asked whether to record: no through-holes in the blade
  surface; blades may touch with no gap; the blade's hollow is never filled in): "yes, with the exception
  that the hollow is not filled in unless filling it improves our goal and main objectives..."

Statements of 2026-12-18 that the first text left out (as listed in `7_operator_answers_2026-12-19.md`,
which took them from the secondary review):

- **Q31 (2026-12-18), on the swing rig,** the operator's own comment on the pasted point in Q8: "altough
  im not sure about this: it doesnt actually mimmic or test my own effort over time, and not sure the
  effor to build this is worth its findings... you can weigh in..."
- **Q32 (2026-12-18), on the old token and the old print builds:** "not worried about the old print_ready
  builds. and if we need a new token we can create one, the old one will expire..."
- **Q33 (2026-12-18), on ADR-0013 as first drafted:** "yep im ok with both ADRs, then i would want a
  secondary review and comparisons of the ADRs and the execution..."
- **Q34 (2026-12-18)** *(exchange)*, on the glued strip. As recorded in the secondary review (section 1.4,
  row D3; not in the answers file): the operator pasted text of another Claude session that read "The new
  rule ... puts the ADR-0010 film strip on hold for the fan. Using paper strips as a test tool is still
  fine.", with the words "i thik this is all good".
- **Q35 (2026-12-19), on which V1.1 test, if any:** "I think i see your point about testing the move of the
  pins point/tail addition. but i'll let you decide if its worth testing on the curved V1 test, or on a flat
  blades builds (which also gives some minimal baseline comparison against store fans - although i'd mark it
  unreliable for wind and such since it still relies on our V1 rules and assumptions and will probably have
  gaps and such...), or just test it on the new blade. what do you think is most useful?"
- **Q36 (2026-12-19), on the pivot pin and on accepting this ADR:** "for the ADR 14: the Pin (thats inserted
  to hold the blades) can be non printed, like a metalic item i buy... otherwise i think im good with the
  ADR"
- **Q37 (2026-12-19), on the tail's shape,** recorded because it bears on row A3 and on the tail test (H1):
  "i dont love that the tail is just an extention parallel (top and bottom) to the plate ... unlike the
  angle of the rest of blade... i feel that the tail should maybe somewhat continue the angle of the blade,
  or be adjusted so its not just a continuation of the bottom while ignoring the top... or something...
  not sure... you can advise, i just dont think the current version works..."
