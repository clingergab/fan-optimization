# Architecture and roadmap review — 2026-12-18

> **Status after the review (note added 2026-12-18).** The operator has since decided. The decisions are
> in [ADR-0014](../../adr/0014-direction-baseline.md) (the direction, with the operator's statements
> verbatim) and [ADR-0013](../../adr/0013-v1-retirement.md) (the retirement of V1), and are summarised in
> [`../../direction.md`](../../direction.md). Where this review and those differ, they win. The review
> below is left as written. Its findings stand as the evidence; these statements in it are superseded:
>
> - **"It records a review, not a decision: nothing here changes `V2_plan.md` or any ADR until the
>   operator decides"** (first paragraph). The operator decided the same day. `V2_plan.md` is superseded.
> - **"TO for minimum mass"** (the operator's vision, second bullet). The operator's answer 3 further down
>   replaces it: the structure step minimizes swing inertia and the weight held, under a weight cap; total
>   mass is only a stand-in for effort (ADR-0014 rows C1 and A4).
> - **Operator's answer 1, "Still to pin down: … a target zone at a set distance, or everything leaving
>   the fan".** The operator later ruled out "everything leaving the fan": the wind that counts is wind
>   forward, from the fan's base to its tip (ADR-0014 row B2). How far ahead and over how large a zone is
>   still open (row B6).
> - **The roadmap table (stages R0–R5).** It is the basis for the new roadmap, `docs/roadmap.md`, which
>   ADR-0013 decision 15 calls for and which replaces this table once the operator accepts it.
> - **"Merge the tail code"** (under "For the work in progress"). It was merged, and ADR-0013 then removed
>   it from `main` with the rest of the V1 blade code. It is at tag `v1-final`; the V1.1 print files are in
>   `print_ready/`.
> - **"ADR-0011 stays proposed."** ADR-0011 was rejected by the operator the same day
>   (`docs/adr/retired/`).
> - **"ADR-0010 and ADR-0012 stay as they are for now."** Still true. The ADR index now scopes them, with
>   ADR-0009, to the V1.1 comfort-test fan only.
> - **Paths are as of 2026-12-18,** here and in the sixteen sub-reports. Documents they name
>   (`report-final.md`, `plan_R11.md`, `locks_index.md` and others) are now under `docs/archive/`; retired
>   ADRs are under `docs/adr/retired/`; most code they name is removed from `main` (tag `v1-final`).
>   `data/stage2_probe/…` was never tracked in git.

> **Note added 2026-12-19, after the secondary review**
> (`docs/research/adr_0013_execution_2026-12-18/6_review_adrs_and_direction.md`) **and the operator's
> answers** (`7_operator_answers_2026-12-19.md` in the same folder). The review below is still left as
> written. Read it with these corrections:
>
> - **ADR-0014 is proposed, not accepted.** The note above says "The operator has since decided"; that
>   holds for ADR-0013. ADR-0014 was revised on 2026-12-19 and awaits the operator's acceptance in words.
>   Each of its rows says whether the operator decided it.
> - **"Also agreed in discussion: build the swing rig before the first batch of printed fans ... the
>   simulator is the main line if it passes"** (after the operator's answers). The operator did not agree
>   to the rig: their words were "altough im not sure about this: it doesnt actually mimmic or test my own
>   effort over time, and not sure the effor to build this is worth its findings...", and on 2026-12-19 "my
>   feeling is the rig is not a high priority and can come later". The rig is deferred (ADR-0014 row E4).
>   "The simulator is the main line if it passes" was text of another Claude session that the operator
>   pasted, not the operator's sentence.
> - **The roadmap table (stages R0–R5) is a proposal and is not in force.** `docs/roadmap.md` does not
>   exist yet. Until the operator accepts one, the order of work is the last section of
>   [`../../direction.md`](../../direction.md).
> - **The operator's answers as summarised here** ("Co-printed flexible lip: test it first", "ML: both.
>   Start on printed fans with a rig ...") **harden what the operator said.** The operator's words and the
>   state of each item are in ADR-0014 (rows D5, E3 and B3 are working assumptions chosen by Claude under
>   the operator's delegation, not operator decisions).

Requested by the operator after the V1 print exposed flaws that were being patched one at a time
(seam strip, tail, open stop). This file is the synthesis of two rounds. It records a review, not a
decision: nothing here changes `V2_plan.md` or any ADR until the operator decides.

## The questions

1. Knowing the flaws, should the original architecture and design decisions be revisited from the goals
   up, even if that means going back to zero?
2. Should the project again do a basic version first and then the ML version, or go straight to the ML
   version as the main one?

## The operator's vision (stated 2026-12-18, authoritative)

- A fan built **entirely by 3D printing**. That is why rigid blades were chosen over sticks and a leaf.
  A non-printed part such as a glued seam strip is acceptable only if there is genuinely no printed way
  to make a fan that folds and opens without gaps.
- Optimized by **AO for maximum wind** and **TO for minimum mass while preserving structural integrity**.
  The math: maximize wind and minimize swing effort over continuous up-and-down swinging for some time,
  not one stroke only.
- Weight is a **cap**, not the goal; 212 g is not far above the 126 g party fan.
- Up and down strokes probably cost different effort (people pull down harder than up).
- The ML-optimized version is the real objective.
- Printer: Bambu Lab H2C (two nozzle positions, about 330 × 320 × 325 mm; rigid + TPU in one job is
  available, TPU handling unverified).

Printing tiers used below: **Tier 1** single-material print plus the pivot pin; **Tier 2** multi-material
print (rigid + TPU); **Tier 3** non-printed parts, last resort.

## How it was done

Round 1 (five research agents, three adversarial) was briefed without the entirely-printed rule and
leaned on weight; its architecture ranking is superseded. Round 2 (five research, three adversarial) used
the vision above and read the project's documents in full.

| File | Round | What it is |
|---|---|---|
| `1_decision_audit.md` | 1 | Original decisions, the evidence each rested on, status after the print |
| `2_fan_physics.md` | 1 | Published science on flapping plates, flexibility, hand fans, effort |
| `3_architecture_candidates.md` | 1 | Twelve architectures; **ranking superseded by 12 and 15** |
| `4_simulation_ml_roadmap.md` | 1 | Simulation cost per architecture, where ML is warranted, gates |
| `5_measurement_rig.md` | 1 | Hand protocol statistics, swing rig, thrust and effort sensing |
| `6_challenge_architecture.md` | 1 | Adversarial: the case for rigid blades |
| `7_challenge_roadmap.md` | 1 | Adversarial: staging, with an alternative roadmap |
| `8_verification.md` | 1 | Re-derived numbers, source checks, contradictions |
| `9_vision_from_v1_plans.md` | 2 | Goals, printing rule and objective as written in the V1 plans and history |
| `10_vision_from_current_docs.md` | 2 | The same from CLAUDE.md, ADRs, V2 documents and the code |
| `11_printed_seal_stop_hold.md` | 2 | Printed sealing, open stop and hold for pinned blades |
| `12_printed_architectures.md` | 2 | Entirely printed architectures by tier |
| `13_objective_definition.md` | 2 | What "wind per effort over both strokes" should mean; what is coded |
| `14_challenge_simulation_objective.md` | 2 | Adversarial: the V1 simulation and the objective |
| `15_challenge_printed_design.md` | 2 | Adversarial: the printed seam concepts and the architecture verdict |
| `16_challenge_roadmap_round2.md` | 2 | Adversarial: the round-2 roadmap against the vision; spike list |

Use the corrected values in 8, 14, 15 and 16 where they differ from the reports they review.

## Finding 1 — the V1 simulation results are not a wind ranking

Checked directly in the repo by the coordinating session:

- **The runs were not in air.** `data/stage2_probe/flat_coarse/verify.cfg.log` shows a free-stream
  density of 7.868e6 kg/m³. SU2 derived it from the Reynolds number at the Mach 1e-9 reference speed.
  The campaign template has the same settings.
- **The inner solver stopped at its minimum iteration count.** In the saved 3D histories, 24,191 of
  24,990 time steps end at inner iteration 10, the value of `CONV_STARTITER`, because the residual is
  already below `CONV_RESIDUAL_MINVAL = -8` before iterating.
- **The campaign score is a straight line in five knobs.** Over the 751 valid ledger rows, a linear fit
  of `j_fan` on five rib-meridian knobs gives R² = 0.983; all 33 knobs give 0.985.

Reported by `14_challenge_simulation_objective.md` and not re-checked here:

- The dominant force points along the blade's acceleration (added mass would oppose it) and is about
  100× the physical added-mass force.
- The "coarse versus fine" check in ADR-0004 compared the same mesh at the same 11 iterations.
- The score behaves like that unphysical force multiplied by how far the outer blade tilts to one side;
  fan 00 scores like a flat blade swung about a mean angle offset by 22–25°.

Consequences:

- Fan 00's shape is "the tip tilted as far as allowed to one side", not a demonstrated aerodynamic
  optimum. Whether that tilt helps real wind is untested; only a physical flip test can say.
- The V1 ledger should not seed V2 as wind data. The CFD has to be rebuilt and checked against a physical
  measurement before any campaign, whatever the architecture.
- The campaign's own logs are not in the repo, so extending the first two points to all 838 runs is an
  inference from the shared template.

## Finding 2 — the objective as coded is not obviously the operator's

- Coded: the signed cycle-mean of the lab-frame z-force on one isolated rigid blade pitching about the
  pin, times 12. The two strokes subtract; a flat blade scores about zero. Effort was not in the V1
  objective.
- The V1 plan locked this on purpose ("full-cycle net, not RMS, not positive-only", user-approved), and
  a 2026-07-19 operator note says only the productive stroke should send air.
- The 2026-12-18 wording ("not just the up swing or the down swing") reads the other way, but
  grammatically it may refer to effort only.
- The plan's original written metric was momentum flux through a plane at the user; it was never wired.
- This is the operator's decision (question 1 below). The answer decides whether blade shape is the
  whole design or a minor variable.

## Finding 3 — entirely printed keeps pinned rigid blades, but the blade has to change

- **The leaf family drops to last resort.** A printed airtight sheet weighs 6–13× fabric, and printed
  PLA/PETG creases failed at about 160 and 860 folds in the cited study. A co-printed TPU hinge or web is
  the exception and stays on the fallback ladder.
- **Pinned rigid blades remain the main line**, as a judgement (about 65 %), not a finding: the rivals
  were closed on literature for other specimens, and the favoured printed seam is untested.
- **A seam does not need contact.** By a crack-flow calculation, a gap held to 0.3 mm with 6 mm of
  overlap leaks under 1 % of the swept flow. The hard parts are holding neighbours together and the stop.
- **It cannot be retrofitted to the V1 blade.** It needs a constant 8–10 mm overlap out to an arc-shaped
  tip (today: 12 mm at the pin, 0.7 mm at the tip) and a stop at mid-span, where the load is 2–4 N,
  instead of at the hub, where it is 22–67 N.
- **Thin flanged edges ("Z-seam") do not survive.** A 0.45–0.84 mm skin blade is 4–8× softer than
  today's, so a 1 mm edge feature unhooks; the adversarial reviewer puts it under 10 %.
- **What survived the attack:** today's closed hollow blade with a constant lap and arc tip; one undercut
  arc rail, or a stud in a blind arc pocket, at about 100–110 mm from the pin as stop and inboard tie;
  and for the seal either a designed 1.5–2 mm twist (Tier 1) or a co-printed TPU lip (Tier 2). That
  design weighs about 255–270 g, inside the 300 g cap.
- **Odds (reviewer's judgement):** Tier 1 on strict criteria 35 %; Tier 1 judged by eye 60 %; Tier 2
  60 %; either tier about 70 %.
- **Fallback ladder:** Tier 1 twist → Tier 2 TPU lip → Tier 2 TPU-hinged panels or web → Tier 3 film
  strip (ADR-0010).

## Finding 4 — effort, weight and the up/down asymmetry

- The effort model in the repo (push-only inertial work) is unvalidated against what a person feels.
- Wrist strength is direction-dependent: flexion ÷ extension 1.3–2.3, ulnar ÷ radial deviation 1.8–2.6
  (sourced in report 14). Gravity on the 212 g fan is about 0.30 N·m, a third to a half of the peak
  inertial torque, and its effect depends on the stroke plane, which has never been recorded.
- So effort needs direction weights and gravity. Blade shape can only shift the air-resistance part
  between strokes (about 10–25 % of torque), a rough 5–10 % effect.
- A fast-down, slow-up stroke produces net flow even from a flat fan; the simulation's pure sine excluded
  that.

## Answers

**Question 1 — revisit the architecture?** Yes, and it is not back to zero. The pinned rigid printed
blade stays, redesigned so that sealing, stop and hold are printed. What does go back to zero is trust in
the V1 simulation results and in the shape they selected.

**Question 2 — basic first, or straight to ML?** A basic working fan first, but as one of a small batch
of printed fans, not a simulation campaign. The first optimizer-driven version is run on printed fans.
The simulation-driven ML campaign follows only if a rebuilt solver passes a go/no-go spike and reproduces
measured differences between printed fans. Whether an optimization on printed fans counts toward the
"ML version" is the operator's call (question 4 below).

### Roadmap (from `16_challenge_roadmap_round2.md`; dates assume about two working days a week)

| Stage | What | When | Cost |
|---|---|---|---|
| R0 | Facts, print coupons, solver go/no-go spike | 5–8 weeks | 20–60 USD |
| R1 | Objective ADR; architecture ADR with the fallback ladder | 1 day | 0 |
| R2 | Batch 0: five printed fans (a centre "V1.5", a duplicate, three contrasts) | to about May 2027 | 30–60 USD |
| R3 | Gaussian-process optimization on printed fans | first optimizer-chosen fan about May–June 2027 | 40–80 USD |
| Track S | Simulator, only if the solver spike passes; six-week box | about July–October 2027 | compute |
| R4 | Simulation-assisted campaign with printed checkpoints | fan in hand about December 2027–March 2028 | compute + 30–50 USD |
| R5 | Ship test | 1–2 weeks | — |

Kill criteria: no printed seam after two coupon iterations → next rung of the ladder; duplicate-build
spread larger than the contrasts → build the swing rig first; no effect above 2σ after 12 builds → ship
the best fan; simulator fails the contrast set → it stays out.

## Spikes needed to settle the roadmap

No print, about one evening:

| # | Spike | Decides |
|---|---|---|
| S1 | Slow-motion side video of the natural stroke with each fan: frequency, amplitude, pivot (wrist or elbow), stroke plane, where the face is | The stroke and geometry everything else assumes |
| S2 | Up versus down: half-stroke speeds from the video or a phone gyro; isometric pull down and up at the grip with a luggage scale; 60 s static hold | Direction weights for effort |
| S3 | Meter sign test: blow through the back; move the meter itself ±10 cm at 2 Hz in still air | What the anemometer readings mean |
| S4 | Pendulum timing of each fan | Measured inertia |
| S5 | Coins taped to the store fan to match fan 00's inertia: wind, stroke and feel | How much weight costs |
| S6 | Flip test on taped fan 00 (cupped side toward, then away from, the meter; ABBA × 5; store fan as null) and blind ratings | Whether the V1 shape does anything; the objective choice |
| S7 | Seal-only test: loose strips with slack over every seam, against untaped and fully taped, in blocks | Whether sealing or locking gave the taped gain |
| S10 | Feeler check of two fan-00 blades closed versus open; flatness and twist of four blades; tip drop under 5 g with the boss in a vice and on the pin | Whether the seam misfit is systematic; blade stiffness; hub tilt versus blade bending |

Print coupons, in order (pass/fail criteria in `15_challenge_printed_design.md`):

| # | Coupon | Time |
|---|---|---|
| C1 | TPU material test on the H2C | 20 min |
| C2 | Rail stubs at 105 mm radius, 5 mm shoe, plain-stud control | about 4 h |
| C3 | Three full-length hollow blades, 8 mm constant lap, inner rail, flat and 1.5 mm twist | about 4 h |
| C4 | TPU-lipped pair | about 2 h |
| C5 | Three TPU-hinged rigid panels | 30 min |
| C6 | Full 12-blade fan of the winner | about 8 h |

The reviewer's estimate for the whole seam programme including iterations is 8–12 working days over 4–8
weeks, not the 10 print-hours the reports first quoted.

Code spike: **S13** solver go/no-go, about five working days: fix the reference state and the inner
convergence, write velocity where the user is, and check a flat plate against a known result.

Predictions should be written down before each spike.

## Questions for the operator

1. **The second swing.** The fan swings toward you and you feel a puff; now it swings away. What do you
   want from that second swing: (a) more wind on you, either direction; (b) nothing, as long as it is
   easy; or (c) it must not undo the first, so the fan pushes air at you overall? Under (a) shape matters
   little and size, lightness and sealing decide; under (b) a flat fan works and a cup is a moderate
   bonus; under (c) shape, tilt or stroke asymmetry is the whole design, which is what V1 assumed.
2. **Does a co-printed flexible lip count as printed?** That is the difference between about 35 % and
   about 60–70 % odds of a sealed fan with nothing glued on.
3. **May TO minimize swing inertia and held weight under the cap, instead of total mass?** It is what
   effort depends on.
4. **Is ML a means or an end?** Does a Gaussian-process optimization run on printed fans count toward
   the ML version, or must it be simulation-driven?
5. **Are blade length (up to about 300 mm on this printer) and blade count (8 wider instead of 12) open?**

The full list of twelve is in `16_challenge_roadmap_round2.md`.

### Operator's answers (2026-12-18)

1. **Wind:** the air the fan sends out over the full cycle, with the up and the down stroke each
   contributing its own amount; delivered away from the fan, not necessarily to the holder's face (the
   fan may be swung at another person). **Effort:** over the same cycles, weighted by direction and
   including gravity. The stroke may be faster down than up. The optimizer decides whether a cup or any
   other shape is worth it. Still to pin down: where the delivered air is counted (a target zone at a set
   distance, or everything leaving the fan); the stroke video and a tuft survey inform that.
2. **Co-printed flexible lip:** test it first (coupon C1, then C4).
3. **Structure step:** minimize swing inertia and held weight under the weight cap; total mass is only a
   stand-in for effort.
4. **ML:** both. Start on printed fans with a rig; switch to the simulator once it reproduces measured
   differences.
5. **Blade length and count:** open within limits (length up to about 300 mm on the bed); comfort and the
   fold set the limits.

Also agreed in discussion: build the swing rig before the first batch of printed fans, after the evening
spikes have set its stroke and target; run the solver go/no-go spike (S13) now, alongside the physical
work, with no campaign until the solver reproduces measured differences; the simulator is the main line
if it passes, with AO and TO coupled as the end state.

## For the work in progress

- Merge the tail code. Print the curved V1.1 once for the tail and comfort test and the flip test.
- Do not adopt the film strip as the design until the printed coupons have been tried. ADR-0010 and
  ADR-0012 stay as they are for now; superseding them on a paper study would break the rule below.
- ADR-0011 stays proposed. Its transfer check should start from Finding 1.
- Architecture-specific V2 groundwork waits for R1.

## Rules to stop another pivot

1. No plan or ADR change without a new measurement.
2. Predictions written before each test.
3. A standing physical control set.
4. The current best design always exists as a printed, hand-tested fan.
5. No further review round before new data.
6. Every architecture claim gets a printed kill coupon.

## Limits

- The review adds no physical measurement. Every wind number is still hand-swung.
- Probabilities, schedules and costs are reviewers' judgement.
- No printed seam concept has been built; the surviving one is a paper design.
- Several sources were read at abstract or search-summary level; the nearest prior art (Goon, MIT S.M.
  thesis 2017, a model hand fan) is worth obtaining.
