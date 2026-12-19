# ADR-0011 — V1.1 is the reference fan for V2; how V1 data is used

**Status:** Rejected (operator, 2026-12-18). Its first decision, that the V1 CFD campaign is "still
valid for what it models", is refuted by the architecture review of the same date: the runs used a wrong
fluid reference state, the inner solver stopped at its minimum iteration count, and the score is a
straight line in five knobs (`docs/research/architecture_review_2026-12-18/README.md`, Finding 1). The
data policy for V2 will be set by the objective and simulation ADRs. Originally proposed as the data
policy behind ADR-0009 and ADR-0010.
**Related:** `docs/V2_plan.md` (assets table and gaps 1–6), ADR-0008 (flex-blind ranking).

## Context

V1.1 changes the physical fan: a tail below the pin (ADR-0009), a corrected detent, and a strip that
stops and seals the seams (ADR-0010). The question is which data V2 can trust once the fan changes.

## Decision

1. **The V1 CFD campaign is unchanged and still valid for what it models.**
   - 838 runs, 805 designs: rigid, isolated blades pitching about the pin, with nothing below it.
   - V1.1 alters none of that.
   - The campaign's limits are the ones already listed in `V2_plan.md` (gaps 2–6): one isolated blade,
     rotation about the pin rather than the wrist, no physical units, and the printed blades never
     simulated.
   - **V2's training data come from V2's own simulations** (wrist axis, whole fan) of the V1.1 geometry.
     V2 does not need the V1 data to start.
   - **Use without a check:** the failure classifier. Which designs fail to mesh or converge is a fact
     about the geometry and the pipeline, so it carries over.
   - **Use as a prior only after a transfer check.**
     - Re-run about 10–20 V1 designs, spread across the V1 ranking, in V2's setup.
     - **Rankings agree:** the V1 data join as a prior and as validation for the V1 corner, as
       `V2_plan.md` planned.
     - **Rankings don't agree:** V2 starts cold. Expect this: rotating about the wrist, the whole-fan
       simulation, flex and the wind-per-effort objective can each move the optimum. The V1 data are
       then kept only for the failure classifier.
2. **The V1 optimum is only optimal for its own objective.**
   - The campaign's best design is the best found for rigid, isolated `J_fan`. That says nothing about
     whether it is the best real fan, and no test can now prove it either way.
   - The reality check is whether the shape helps at all: V1.1 against a flat control with an
     identical base.
3. **V1.1 becomes the physical ground truth.**
   - Two fans are built with the same V1.1 base (tail, detent, strip), the same slicer settings and the
     same 13.09° opening:
     - blade 00's shape;
     - the flat control, rebuilt.
   - That way the W0 shape-against-flat comparison changes only the shape.
   - Wind, mass, tip stiffness, open angle and comfort are measured on V1.1.
4. **Fan 00's measurements stay, labelled as fan 00.**
   - They are real measurements of that geometry, and the W0 log keeps them.
   - They are never pooled with V1.1 data unless the geometry difference is accounted for.
5. **The W1 effort re-rank is re-run for V1.1** with the tail mass included and the wrist-to-pin
   distance measured on V1.1.

## Consequences

- The flat-control print stays on hold until the V1.1 base is built.
- Every V2 simulation uses the V1.1 base geometry and kinematics, so the simulations match the fan that
  is actually measured.
- A later change to the base (tail length, detent, strip) is a new ADR and a new reference build, never
  a silent edit.
