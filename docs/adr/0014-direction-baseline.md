# ADR-0014 — Direction baseline: the operator's decisions of 2026-12-18

**Status:** Accepted (operator, 2026-12-18)
**Supersedes:** none
**Related:** [`../direction.md`](../direction.md) (the living overview that summarises this and every later
ADR), ADR-0013 (retirement of V1), `docs/research/architecture_review_2026-12-18/README.md` (the review),
`CLAUDE.md` (the working rules).

## Context

Between 2026-11-25 and 2026-12-18 the operator set a new direction for the project in conversation: what
the fan is, what is being optimized, and how the work is to be done. Until now those statements lived in a
chat session and in paraphrases spread over `CLAUDE.md` §1, the review and ADR-0013. Reviews of old code
were briefed partly from those paraphrases. This ADR records the statements themselves, so that later
work and reviews compare against a written source.

The appendix quotes the operator verbatim. Where this ADR's wording and a quote differ, the quote wins.

## Decision

Each item is marked **Decided** (the operator has said so), **Pending** (a working direction that a named
test confirms or kills) or **Open** (not decided; no code may assume an answer).

### A. The product

| # | Item | State | Source |
|---|---|---|---|
| A1 | Ideally the fan is built entirely by 3D printing, **as long as that gives a truly optimized fan** (A7). Preference order: single-material print plus the pivot pin; then a multi-material print (rigid plus flexible), nothing glued; then non-printed parts, when printed tests have shown the first two cannot give a fan that folds and opens without gaps, or cannot reach A7. The findings so far suggest printing alone should be enough | Decided | Q1, Q19 |
| A2 | It is a folding hand fan, comfortable to hold and swing. Comfort and the fold set the limits on size | Decided | Q8, Q11 |
| A3 | The grip is designed for the hand: the pivot sits above a tail that rests in the palm. The tail's size is settled by the V1.1 comfort test | Pending (V1.1 comfort test) | Q11, ADR-0009, ADR-0012 |
| A4 | Total weight is a cap, not a goal. The cap is 300 g until an ADR changes it | Decided | Q3, Q10 |
| A5 | Lights in the blades come in a later version and must not compromise the optimized fan | Decided (carried from 2026-11-24) | `V2_plan.md` §0 |
| A6 | Printer: Bambu Lab H2C, two nozzle positions, about 330 × 320 × 325 mm | Fact | Q4 |
| A7 | The fan must be at least as good as a store-bought fan. How that is measured (which store fans, which quantities) is set with the objective | Decided; the measure is Open | Q19 |

### B. The objective

| # | Item | State | Source |
|---|---|---|---|
| B1 | Maximize wind and minimize swing effort over continuous up-and-down swinging for some time, not one stroke only | Decided | Q2 |
| B2 | The wind that matters is **wind forward**: air moving in the direction from the fan's base to its tip. The up stroke and the down stroke each contribute their own amount. It is not everything leaving the fan in any direction, and it is not defined as air at the holder's face; the fan may be swung at another person | Decided | Q7, Q20 |
| B3 | Effort is taken over the same cycles, is weighted by direction, and includes gravity. The stroke may be faster down than up | Decided | Q5, Q7 |
| B4 | The optimizer decides whether a cup or any other shape is worth it. Designs that are counter-intuitive are welcome if they are physically verified | Decided | Q6, Q7 |
| B5 | How wind and effort are combined ("divided, or such"): a ratio, a Pareto front, or wind at fixed effort | Open | Q7 |
| B6 | Where forward wind is counted: how far ahead of the tip, and over how large a zone | Open (stroke video, tuft survey) | — |
| B7 | The direction weights, and the stroke itself (frequency, amplitude, pivot, plane, up/down speeds) | Open (evening tests T1, T2) | Q5 |
| B8 | The V1 score is not the objective: it was the signed cycle-mean force on one isolated blade, measured across the blade's face (not forward), with the two strokes cancelling | Decided | B1, B2 |

### C. Structure — topology optimization (TO)

"TO" is the operator's term and is used here in its broad sense: deciding where material goes and how
much. That covers layout (where there is material and where there is none), sizing (wall count and
thickness) and infill (pattern and density). In the narrow textbook sense topology optimization is only
the first of these; the project's TO step does all three. [Q21]

| # | Item | State | Source |
|---|---|---|---|
| C1 | TO minimizes swing inertia and the weight held, under the weight cap. Total mass is only a stand-in for effort | Decided | Q7 (answer 3) |
| C2 | TO decides how much infill is needed, and where, to keep structural integrity; wall count, infill pattern and infill density are its variables | Decided | Q9 |
| C3 | Structural integrity includes stiffness, not only strength: a blade must stay stiff enough that its seams stay closed while swinging | Decided (proposed by Claude, agreed 2026-12-18) | Q12 |
| C4 | The formulation (constraints, element type, material model for printed plastic) | Open (structure ADR) | — |

### D. Architecture

| # | Item | State | Source |
|---|---|---|---|
| D1 | Rigid printed blades on a pivot pin remain the main line, redesigned so that the seal, the open stop and the hold between neighbours are printed features | Pending (print coupons C1–C6) | Q13 (answer 2), review Finding 3 |
| D2 | If printed coupons fail, the fallback order is: a designed twist (single material); a co-printed flexible lip; co-printed flexible hinges or webs; a glued film strip last | Pending (print coupons) | A1, review Finding 3 |
| D3 | The glued film strip of ADR-0010 is on hold for the fan itself. Paper or film strips remain acceptable as a test tool | Decided | A1 |
| D4 | Blade length (up to about 300 mm on this printer), blade count, overlap, tip outline, thickness | Open (architecture ADR) | Q7 (answer 5) |
| D5 | Whether a co-printed flexible part counts as printed for A1 | Decided: yes, as the second tier; test it first | Q7 (answer 2) |

### E. Simulation, optimization and ML

| # | Item | State | Source |
|---|---|---|---|
| E1 | The V1 simulation results are not trusted as wind data | Decided | review Finding 1, ADR-0013 |
| E2 | The ML-driven version is the real objective: aerodynamic optimization (AO) and topology optimization (TO) working in tandem, shape and structure together | Decided | Q2, Q8 |
| E3 | Both routes are used: optimization starts on printed fans measured on a rig, and switches to the simulator once it reproduces measured differences between printed fans. The simulator is the main line if it passes | Decided | Q7 (answer 4), Q8 |
| E4 | The swing rig is built before the first batch of printed fans, after the evening tests set its stroke. The solver go/no-go spike runs alongside the physical work | Decided | Q8 |
| E5 | No optimization campaign runs on a simulator that has not reproduced measured differences between printed fans | Decided | `CLAUDE.md` §7.4 |
| E6 | The simulation regime, the design parameterization, the optimizer and the surrogate models | Open (their ADRs) | — |

### F. How the work is done

| # | Item | State | Source |
|---|---|---|---|
| F1 | All code and documentation from now on is correct and follows the current decisions. Anything that disagrees with the current direction is archived or removed | Decided | Q14, ADR-0013 |
| F2 | Decisions are ADRs, accepted by the operator before code depends on them; accepted ADRs are frozen but for the status line; statuses are proposed, accepted, rejected, superseded, retired | Decided | Q15, Q17, `CLAUDE.md` §7.2 |
| F3 | Existing tests are not bent to fit new code | Decided | Q15, `CLAUDE.md` §5.4 |
| F4 | Code carried over from V1 is vetted against something independent of its own tests before it is reused | Decided | Q16, `CLAUDE.md` §7.6 |
| F5 | Experiments that produce evidence for a decision live in `spikes/` and need no ADR | Decided | `CLAUDE.md` §7.5 |
| F6 | No plan or decision changes without a new measurement; predictions are written before tests | Decided | `CLAUDE.md` §7.4 |
| F7 | Tests run automatically on GitHub | Decided | Q14 |
| F8 | One overall document (`docs/direction.md`) plus ADRs hold the direction. Reviews and agent briefs compare against these written sources, never against a paraphrase written for the occasion | Decided | Q18 |

## Evidence

- **Argument (the operator's decisions):** every Decided row rests on a dated statement in the appendix.
  These are choices about what to build and how to work, not claims about physics.
- **Measurement and checks of saved data:** E1 rests on the review's Finding 1 (re-checked in the repo).
  A3 and D1 rest on observations of the printed fan (`docs/phase_logs/v2_w0_ground_truth.md`).
- **Tests that would confirm the Pending rows:** the V1.1 comfort test for A3; print coupons C1–C6
  (`spikes/2026-12-print-coupons/README.md`) for D1 and D2.

## Alternatives considered

- **Leave the direction in `CLAUDE.md` §1 and the review.** Rejected: those are paraphrases, and no single
  place separated what is decided from what is open.
- **One frozen document only.** Rejected by the operator in favour of both: this ADR as the frozen record,
  and `docs/direction.md` as the readable overview kept current.

## Consequences

- `docs/direction.md` is created and kept current: it is updated in the same change as every ADR.
- `CLAUDE.md` §1 points to `docs/direction.md`; a new §7.7 requires reviews and briefs to cite written
  sources.
- Every later ADR (objective, simulation, architecture, structure, optimization, measurement) cites the
  rows here that it settles, and points this ADR's status line forward for any row it changes.
- No existing test changes.

## Open

Rows B5, B6, B7, C4, D4 and E6, and the Pending rows A3, D1 and D2.

## Appendix — the operator's statements, verbatim

Quoted as written in conversation, with dates. Spelling is the operator's.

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
  less wind)... right? ... and this is the whole point of using ML to find the optimal design... its to
  use AO and TO to find designs and structures that might be completely counter intuitive to humans,
  but/yet physicaly verified or whatever..."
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
- **Q8 (2026-12-18), on the simulator as the main line and on coupling:** agreeing that the rig is built
  early, that the solver test runs alongside, and that "the simulator is the main line if it passes
  validation", then: "i would take this even further and remember that ideally the ML would use AO+TO in
  tandum to optimize wind generated from shape and structure while at the same time use TO to find where
  material can be removed without reducing integrity and such under force..."
- **Q9 (2026-12-18), on infill:** "when i printed i selected a setting with 15% infill and we found it
  didnt affect the strength or crack when swinging with high force... this is again an example of what i
  was hoping TO in an ML model would actually do properly (like finding how/where/amount of infill is
  needed to maintain structural integrity...)"
- **Q10 (2026-11-26), on mass:** "does the mass number matter? you should be able to see that in the end i
  printed with 15% infill and it came to be about 215g - so either way we know and want the blades to be
  thinner and bellow 300g..."
- **Q11 (2026-11-29 and 2026-11-30), on holding the fan:** "holding and swinging the fan is still
  uncomfortable - cant realy swing for long cause it hurts the palm of my hand"; and "our base, or the
  location of the pin, is all the way at the bottom near the bottom edge of the blade ... whereas the
  store bought fans have the pin higher on the rib"; and, on the fix, "i think moving the pin and
  reprinting makes more sense".
- **Q12 (2026-12-18):** the stiffness requirement in C3 was put to the operator by Claude ("'structural
  integrity' should include staying stiff enough to keep the seam gap under about 0.3–0.5 mm"); the
  operator's reply to that message raised no objection, and the operator later wrote "im good with your
  proposes and suggestions".
- **Q13 (2026-12-18), on stating the architecture as decided or pending:** Claude proposed writing it as
  pending the coupons; the operator answered "agree with you".
- **Q14 (2026-12-18), on correctness and archiving:** "we need to either archive anything that doesnt
  agree with our current direction, or add ADRs and documentation that clearly defines what and which
  documentation is no longer relevant or consistent... i lean towards option one"; "in general i want all
  documentation and code from right now and moving forward to be correct, follow our new decisions,
  instructions, and plans..."; and "im ok with adding test runs on github, CI and so..."
- **Q15 (2026-12-18), on decisions and tests:** "**Decisions** are ADRs in `docs/adr/`, from
  `0000-template.md`. An ADR is accepted before code depends on it. Accepted ADRs are never edited, but
  for the status line, which is pointed forward when a later ADR changes them. A change of mind is a new
  ADR that supersedes the old one. Statuses: proposed, accepted, superseded." and "**Existing tests are
  not bent to fit new code**" (the four points now in `CLAUDE.md` §5.4).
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
  both? a single general file plus ADRs?"
- **Q19 (2026-12-18), on how strict "entirely printed" is:** "i said idealy the fan should be completely 3d
  printed as long as we can create a trully optimized 3d printed fan - but if we find that with 3d
  printing only we cannot build an optimized plan (it should at least be as good as a store bought fan) as
  i said \"if there is no way to 3d build a desing that can fold and open with no gaps, and adding something
  like the seal is the only way to go, then thats fine\" or we do the research... but i think from your
  current findings that it should be possible..."
- **Q20 (2026-12-18), on which wind counts:** "wind that matters is wing that goes in the direction of base
  to tip... not 'everything leaving the fan'... the main point is something more along the lines of 'wind
  forward'..."
- **Q21 (2026-12-18), on terms:** "'structure optimization' is synonimous with TO (topology optimization)?
  is there a difference?" Answered in section C: TO is the project's term, used in the broad sense.

