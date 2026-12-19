# Direction — what this project is building, what is decided, and what is open

This is the single overview of the project's direction. It is kept current: every statement cites an
accepted ADR or a dated statement of the operator's, and it is updated in the same change as any ADR.
If this page and an accepted ADR disagree, the ADR wins and this page is wrong.

**Reviews, agent briefs and plans compare against this page and the ADRs it cites, not against a summary
written for the occasion** (`CLAUDE.md` §7.7).

Last updated: 2026-12-18 (ADR-0014 accepted; ADR-0013 carried out).

## 1. The fan

A folding hand fan, ideally built **entirely by 3D printing**, comfortable to hold and swing, designed by
optimization. [ADR-0014 A1, A2]

- **Entirely printed is the aim, as long as it gives a truly optimized fan.** The fan must be at least as
  good as a store-bought fan. If printing alone cannot reach that, or cannot give a fan that folds and
  opens without gaps, non-printed parts are acceptable. The findings so far suggest printing alone should
  be enough. [A1, A7]

- **Printing, in order of preference** [A1]:
  1. one material, plus the pivot pin;
  2. two materials in one print (rigid plus flexible), nothing glued;
  3. non-printed parts (film, fabric, glue, magnets), when printed tests have shown the first two cannot
     give a fan that folds and opens without gaps, or cannot match a store-bought fan.
- **Weight is a cap (300 g), not a goal.** [A4]
- **The grip is designed for the hand,** with the pivot above a tail that rests in the palm. [A3, pending
  the V1.1 comfort test]
- **Lights in the blades** come in a later version. [A5]
- **Printer:** Bambu Lab H2C, two nozzle positions, about 330 × 320 × 325 mm. [A6]

## 2. What is being optimized

**Maximize wind and minimize swing effort over continuous up-and-down swinging.** [ADR-0014 B1]

| | Decided | Still open |
|---|---|---|
| **Wind** | **Wind forward:** air moving in the direction from the fan's base to its tip. Each stroke contributes its own amount. Not everything leaving the fan, and not defined as air at the holder's face. [B2] | How far ahead of the tip it is counted, and over how large a zone. [B6] |
| **Effort** | Over the same cycles; weighted by direction; includes gravity; the stroke may be faster down than up. [B3] | The weights and the real stroke, from the evening tests. [B7] |
| **Combining them** | — | Ratio, Pareto front, or wind at fixed effort. [B5] |
| **Shape** | The optimizer decides whether a cup or any other shape is worth it. Counter-intuitive designs are welcome if physically verified. [B4] | — |

The V1 score is not the objective: it was a signed average force across the face of one isolated blade,
not forward, and the two strokes cancelled in it. [B8]

**The benchmark:** at least as good as a store-bought fan. [A7; how it is measured is open]

## 3. How it is optimized

- **Aerodynamic optimization (AO)** finds the shape; **topology optimization (TO)** decides where material
  goes and how much. "TO" is used in its broad sense: layout, wall count and thickness, and infill
  pattern and density. The end state is the two working in tandem, driven by ML over a large design space, with printed fans as
  physical checkpoints. [ADR-0014 E2]
- **TO** minimizes swing inertia and the weight held, under the weight cap. It decides
  wall count, infill pattern and infill density. Structural integrity means strong enough not to break
  **and** stiff enough that seams stay closed while swinging. [C1, C2, C3]
- **Two routes, in order:** optimization starts on printed fans measured on a rig, and switches to the
  simulator once it reproduces measured differences between printed fans. The simulator is the main line
  if it passes. [E3]
- **No campaign runs on an unvalidated simulator.** [E5]

Open: the TO formulation [C4]; the simulation regime, design parameterization, optimizer and
surrogate models [E6].

## 4. Architecture

Nothing here is decided as a design yet. [ADR-0014 D1–D5]

- **Working direction, pending print coupons:** rigid printed blades on a pivot pin, redesigned so that
  the seal between blades, the open stop and the hold between neighbours are printed features. [D1]
- **Fallback order if coupons fail:** a designed twist; a co-printed flexible lip; co-printed flexible
  hinges or webs; a glued film strip last. [D2]
- **The glued film strip is on hold for the fan.** Strips remain acceptable as a test tool. [D3]
- **Open:** blade length (up to about 300 mm on this printer), blade count, overlap, tip outline,
  thickness. [D4]

## 5. What changed from V1, and why

| V1 | Now | Why |
|---|---|---|
| The simulation's ranking was taken as a wind ranking | Not trusted as wind data [E1] | The runs used a wrong fluid reference state, the solver stopped at its minimum iteration count, and the score is a straight line in five knobs (review Finding 1) |
| Wind = net push across the blade's face; the two strokes cancel | Wind forward, base to tip, from both strokes [B2] | The operator's statement of the goal |
| Effort was not in the objective | Effort is half the objective, direction-weighted, with gravity [B3] | The operator's statement of the goal |
| TO: stiffest shape at a fixed amount of material | Least swing inertia and held weight, subject to strength and seam-closing stiffness; infill and walls are variables [C1–C3] | The V1 screen could not be passed; the printed blades bent and the seams opened |
| Seams, stop and grip were assumed to work | Printed seal, stop and hold are design requirements, tested by coupons [D1] | The printed fan gapped at the seams, had no open stop and hurt the palm |
| A glued strip was adopted for V1.1 | Printed first; glue last [A1, D3] | The fan is to be entirely printed |
| Decisions lived in plans and chat | Decisions are ADRs, accepted before code depends on them [F2] | Earlier pivots each found the model had left out what mattered |
| About 2,000 tests, none running the solver | Tests are not bent to fit code; physics checks are tests; V1 code is vetted before reuse [F3, F4] | The tests passed while the simulation was wrong |
| V1 code and plans on `main` | Only vetted code stays; the rest is removed or archived [F1, ADR-0013] | Everything on `main` is to be correct and current |

## 6. How the work is done

The binding rules are in `CLAUDE.md`. In brief [ADR-0014 F1–F8]:

- Decisions are ADRs; an ADR is accepted by the operator before code depends on it.
- No plan or decision changes without a new measurement; predictions are written before tests.
- Experiments live in `spikes/`.
- Existing tests are not bent to fit new code.
- V1 code is vetted against something independent before it is reused.
- Tests run automatically on GitHub.

## 7. Decision log

| Date | Decision | Record |
|---|---|---|
| 2026-12-18 | The direction baseline: sections 1–4 above. Accepted by the operator | ADR-0014 |
| 2026-12-18 | V1 retired: what is kept, fixed, archived and removed | ADR-0013 |
| 2026-12-18 | ADR-0013 carried out: verified kernels extracted; 74 modules, the simulation templates, 43 scripts and all notebooks removed from `main` (preserved at tag `v1-final`); V1 documents and withdrawn data moved to `docs/archive/`; the documents that stay corrected. Still to do under it: the six named fixes (its decision 4) and `docs/roadmap.md` (its decision 15) | ADR-0013; `docs/archive/README.md`; the vetting ledger |
| 2026-12-18 | ADR-0001 to ADR-0005, ADR-0007 and ADR-0008 retired. ADR-0006 (a switch of simulation regime, proposed since 2026-08) rejected in favour of the simulation ADR to come | ADR-0013 decision 18; `docs/adr/retired/` |
| 2026-12-18 | ADR-0009, ADR-0010 and ADR-0012 stay accepted for the V1.1 comfort-test fan only, until that test is logged | ADR-0013 decisions 18 and 22 |
| 2026-12-18 | ADR rules, test rule, spikes, vetting rule | `CLAUDE.md` §5.4, §7.2, §7.5, §7.6 |
| 2026-12-18 | ADR-0011 (V1 data stays valid) rejected | ADR-0011 (`docs/adr/retired/`) |

Decisions still to come, each after its evidence: objective (after the evening tests), simulation (after
the solver spike), architecture (after the print coupons), structure, optimization, measurement.

## 8. Where things are

| For | Read |
|---|---|
| The working rules | [`../CLAUDE.md`](../CLAUDE.md) |
| Every decision and its status | [`adr/README.md`](adr/README.md) |
| The operator's statements, verbatim | [`adr/0014-direction-baseline.md`](adr/0014-direction-baseline.md), appendix |
| Why the direction changed | [`research/architecture_review_2026-12-18/README.md`](research/architecture_review_2026-12-18/README.md) |
| Which V1 code was kept, and what may be built on | [`research/v1_code_vetting_2026-12-18/README.md`](research/v1_code_vetting_2026-12-18/README.md) |
| What is where under `docs/` | [`README.md`](README.md) |
| Retired and rejected decisions | [`adr/retired/`](adr/retired/), listed in [`adr/README.md`](adr/README.md) |
| V1 plans, reviews and spike documents (not current) | [`archive/README.md`](archive/README.md) |
| V1 result files kept as records (not wind data) | [`../data/README.md`](../data/README.md) |
| V1 code | The git tag `v1-final` |
| Experiments in progress | [`../spikes/README.md`](../spikes/README.md) |
| Measurements of the printed fans | [`phase_logs/v2_w0_ground_truth.md`](phase_logs/v2_w0_ground_truth.md) |
| The stages of work | `roadmap.md` (to be written under ADR-0013, decision 15); until then, the review's roadmap section |
