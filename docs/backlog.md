# Backlog — ideas and candidates carried forward

**What this is.** A list of ideas that may shape later decisions, carried forward from the old V2 plan and
V2 backlog (written August to November 2026) after a review against the current direction
([`research/v2_plan_review_2026-12-19/`](research/v2_plan_review_2026-12-19/README.md)), plus ideas added
since.

**What this is not.** It is not a plan and it holds no decisions. Nothing is built from an entry here.
An idea becomes work only through an accepted ADR (`CLAUDE.md` §7.2); the order of work is the roadmap's.
Where an entry and [`direction.md`](direction.md) disagree, `direction.md` wins.

**How to read an entry.** Each says what the idea is, why it may matter, and which decision picks it up.
"Source" points to the lines of the old files (**P** = `V2_plan.md`, **B** = `V2_backlog.md`, as archived)
where the fuller original text is. Row letters (B2, C1 …) are rows of ADR-0014.

**Keeping it current.** When an ADR takes up or rejects an idea, the entry is marked with that ADR and
moved to "Settled" at the bottom. New ideas are added with their date and who raised them.

---

## 1. For the objective decision (how wind and effort are scored)

- **Effort as work at the swing's pivot.** An inertial part (each bit of mass × its distance² from the
  pivot, so weight near the tip costs most) plus an aerodynamic part (the air pushing back, the same
  force that makes the wind), both in the same physical unit. Source: P 78, P 86, B 398–403.
- **Does braking count?** Stopping the fan at the end of each stroke may or may not cost the arm effort.
  With inertia alone, counting it exactly doubles every design's effort and so changes no ranking; it
  starts to matter once the air's push, gravity and direction weights (row B3) are included. Compute
  both and see whether they rank designs differently. Source: P 78, P 187.
- **Report wind and effort separately as well as any single score,** so the trade between them stays
  visible. One of the candidate forms under row B5. Source: P 78.
- **Weight the two strokes differently.** Now row B3 (working assumption) and B7 (open); waits on evening
  tests T1 and T2. Source: B 499–503.
- **Real waving has several rotation components,** not one. Waits on the stroke video (T1). Source: B 664.

## 2. For the simulation decision

- **Forces in newtons, turning effort in newton-metres.** Source: P 57–58, P 86.
- **Swing about the arm's real pivot,** not the pin. Source: P 55–56, P 84.
- **Simulate the blade in its fan.** One blade with its neighbours repeated around it, checked against a
  whole-fan run on a few designs. Needed twice over now that sealing between blades is part of the wind
  (row C3). Source: P 53–54, P 85.
- **An incompressible solver** as the candidate regime. A remaining step of the solver spike.
  Source: P 80.
- **Save rich output from every run:** surface pressure, force and moment over time, the geometry. The
  V1 campaign kept single numbers and could not be re-checked. Source: P 116–118.
- **A bend check.** Deform a blade under the real air load, re-run, and see whether the ranking of
  designs changes; run it across stiff and flexible designs. Its result also gives a physical limit on
  how much bending is acceptable. Source: P 123–127, B 279–305.
- **GPUs** for learned models and the structure solver; the flow solver stays on processors unless a GPU
  solver passes the same checks. Source: P 83.

## 3. For the structure (TO) decision

- **The formulation.** Least swing inertia and held weight (row C1) subject to limits on stiffness,
  buckling and stress, in place of "stiffest shape at a fixed amount of material". Source: P 82,
  B 359–365.
- **Why V1 came out as a hollow shell with no webs,** and what makes webs appear: a buckling limit, loads
  that shear and twist as well as bend, a mesh fine enough to form thin webs, and optionally a stress
  limit. Includes the operator's directive of 2026-08-06. Source: B 333–357.
- **Model what the printer makes:** solid walls and a sparse core of known lower stiffness; wall count
  and infill as design choices. Whether TO varies them is row C2 (open). Source: P 79, B 388–391.
- **Measured: the 2 mm knee.** With two wall loops the outer 2.0 mm prints solid; below about 2 mm each
  0.1 mm saves about 0.9 g per blade, above it thickness costs little. The knee moves with the wall-loop
  setting. Source: P 79; `phase_logs/v2_w1_inertial_effort.md`.
- **Thin toward the tip.** Effort grows with distance² from the pivot while bending load peaks at the
  hub. Source: P 79.
- **Sandwich faces.** Thin solid faces on a light core; needs a print test that the thin faces hold.
  Source: P 82.
- **A shell thickness map first,** full 3D only if it falls short. Fits the finding that the kept 3D
  solver is too stiff in bending. Source: P 82, P 145–147.
- **Calibrate with a tip-deflection test** at two infills, and a thickness series, before trusting the
  structural model. Not yet done. Source: P 93–104, B 394–396.
- **Clamp the model where the real part is clamped.** Source: B 307–321.
- **Swing load at the pivot as a fatigue case.** Source: B 170–180.

## 4. For the architecture and parameterization decisions

- **Length as length of material,** base to tip along the blade, with curvature changing the reach.
  Source: B 323–331.
- **Buildable by construction first, free-form second.** The second stage is seeded from the first's
  best and has to beat it; the size of the first is set after the simulation checks pass. Source: P 79,
  P 129–132, B 420–436.
- **A validity check in the loop:** every proposed shape is tested for being a valid, foldable, printable
  solid before it is simulated. Source: P 129–132, B 260–277.
- **A fast fold check** in place of slow solid-geometry tests. Source: B 80–90.
- **Two different faces,** each shaped for its stroke direction. Something the optimizer may find (row
  B4); the description of a blade must be able to express it. Source: B 505–533.
- **Compute simplification or product constraint?** Ask of every limit which it is; escape the first,
  keep the second. Source: B 438–444.
- **Acceptance tests for the hold:** a set number of open-and-close cycles, and 30 minutes of sustained
  waving with no unlocking. Source: B 157–168.

## 5. For the optimization decision

- **The ML path in order of payoff:** a fast learned stand-in for the flow simulation; one for the
  structure; generative design; end-to-end differentiable optimization. Source: B 455–470.
- **Data is the hard part.** The V1 runs are not training data (row E1); new data is generated with
  active learning, sampling where the model is unsure or promising. Source: B 446–453, P 140–143.
- **Physics has the last word:** every candidate is re-checked by simulation and structure analysis; no
  unverified ML output is printed as a result. Source: B 452–453, P 155–157.
- **A cheap model for screening only if it ranks like the expensive one;** the gap between them is the
  error bar a learned model is judged against. Source: P 81, B 27–28.
- **A cheap analytic filter** to discard hopeless designs before simulation, used as a filter and not to
  rank. Source: B 31–32.
- **A learned predictor of failed runs.** Source: B 27–28.
- **Shape and thickness may separate.** If bending is small, shape (wind and the air's part of effort)
  and thickness (inertia and stiffness) can be searched apart; the bend check decides. Source: P 159–173.
- **Alternating shape and structure** for a few passes as the first form of "in tandem"; fully joint
  later. Source: P 149–153, B 198–258.
- **Gradient-based refinement** of the best design from the solver's own sensitivities. Source: B 666.
- **Recorded from the kept-code work, 2026-12-19:** recommend a design by the model's estimate, not its
  best single reading; search narrowing is unreliable with noisy measurements; a failed inner search is
  passed on with only a warning. Source: `research/kept_code_2026-12-19/plan.md`.

## 6. For the measurement decision

- **The instrument must match the direction that counts.** Forward is base to tip (row B2), so a vane
  meter ahead of the tip is aligned and a scale and card facing the blade is not. Source: B 119, with the
  direction corrected.
- **Print one design twice** to learn how much two prints of the same thing differ. Source: B 123–131.
- **Blinded comparison by feel:** fans handed over unnamed, paced strokes, scored, repeated on another
  day. Source: B 147–149.

## 7. Later ideas

- **Lights in the blades,** after the optimized design. Ways past the pivot, light sources, constraints
  and first experiments are written out. The operator, 2026-12-19: "adding lights is to be saved but is
  definately a down the line priority. we first find optimized designs and optimal fans, then when we feel
  ready we can figure out how to add lights and so on...". Source: B 626–657.
- **A panel that is stiff on one stroke and gives on the other,** rigid plus flexible plastic with a
  mechanical interlock between them. Needs a simulation in which air and structure affect each other,
  and has to be squared with row C3. Source: B 535–569.
- **Different blades at different positions,** decided after one whole-fan run shows how much the end
  blades differ. Source: B 608–624.
- **Small pores or slots** that might cut effort faster than wind. Against row G1 as decided; would need
  a new decision. The operator, 2026-12-19: "i think we concluded that pores and slots reduce wind
  generation and are mostly for design beauty than functionality. but if you think else im ok with having
  a spike to test this." No spike is planned. Source: B 571–585.

## Settled

*(none yet)*
