# Spike: can SU2 swing a fan by moving its surface and stretching the mesh? (the go or no-go for bending)

Started 2026-12-24. A throwaway experiment (`CLAUDE.md` §7.5). It serves the open question of bending
(ADR-0015 row S16) and rows X7 and X8 of ADR-0016 (proposed). Nothing here is a result to build on
(ADR-0015 row S19).

## The question

To simulate a fan that bends, the solver has to move the fan's surface point by point and stretch the
surrounding mesh to follow, instead of turning the whole mesh as one rigid block (which is how every run
so far was made, and which cannot bend anything). Before any bending is added: **does that route give
the same forces as the rigid-block route for the same stiff swing, and does the mesh survive a swing of
65° each way?**

## How

The flat one-piece fan of `spikes/2026-12-one-piece-shapes/` (4 mm cells, 65° each way, turning line at
the pin, 2 down-and-ups a second, 200 steps per down-and-up). The reference is the rigid-block run
`flat_h4.0_amp65_axis0`: push 91.4 mN down, 90.6 up, 91.0 over both; power 401.2 mW; peak force 517.6 mN;
no step at the iteration cap.

The same case is run with SU2's built-in moving surface (`SURFACE_MOVEMENT= DEFORMING`,
`SURFACE_PITCHING_*`, `DEFORM_MESH= YES`): the fan's surface is turned, the far boundary stays still,
and the mesh between is stretched by SU2's mesh solver at every step. No add-on is needed for this step.

## Prediction (Claude, written 2026-12-24 before any run)

1. More likely than not (about 60 %), the mesh **fails before 65°** with the default settings: cells
   near the fan's edge turn inside out and the run stops or the forces go wild. If so, the next tries
   are a stiffer layer of cells round the fan and, failing that, a mesh in two parts.
2. If it survives, push and power over the second down-and-up are **within 2 %** of the rigid-block run,
   and the convergence rule (no more than 5 % of steps at the cap) passes.
3. Each time step costs noticeably more: between 1.3 and 3 times the rigid-block run's 35 minutes.

## Result

Not run yet.
