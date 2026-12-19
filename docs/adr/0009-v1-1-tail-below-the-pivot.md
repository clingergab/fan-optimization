# ADR-0009 — V1.1: a tail below the pivot

**Status:** ✅ Accepted (operator, 2026-12-18): option (a), keep the optimized blade and add a tail.
The tail's dimensions below are proposed and still open. Tail dimensions settled by
[ADR-0012](0012-v1-1-settled-tail-and-detent.md): 22 mm long, boss-wide, chamfered bed corner, filleted
top corner. Superseded in part by [ADR-0014](0014-direction-baseline.md) (2026-12-19): the section "Why the
V1 optimization results still apply" no longer holds; this ADR applies to the V1.1 fan only.
**Supersedes in part:** ADR-0005's root definition, "root width = 12 mm (= boss diameter) starting at
the pivot centre r = 0", which leaves nothing below the pin. Everything ADR-0005 decides for r ≥ 0 stays.
**Related:** ADR-0010 (open stop and seam seal), ADR-0011 (V1.1 as the reference fan for V2).

## Context

- Fan 00 hurts the palm after a short time, even with every seam taped
  (`docs/phase_logs/v2_w0_ground_truth.md` §4).
- The base is not much wider than the party fan's, which is comfortable: ~30 mm folded against ~32 mm.
- The pin is the difference.
  - Fan 00's pin sits at the very bottom corner of each blade, so the hand holds a rigid wedge that is
    entirely on one side of the pivot.
  - Both store fans have their rivet 2 cm (small) and 2.5 cm (party) up the sticks. The stick ends below
    it fan out into a stepped tail that sits in the palm.

## Decision

Extend each blade **below** the pin with a flat tail, leaving the optimized blade above the pin unchanged.

- **The optimized blade (r ≥ 0) is identical** to the printed 00: same meridian, planform, hollow,
  thickness, detent seats and boss.
- **Proposed tail geometry:**
  - **Length:** ends 25 mm below the pin centre, matching the party fan.
  - **Width:** 12 mm, the boss diameter, continuing the blade's root strip straight down.
  - **End:** rounded, 6 mm radius.
  - **Thickness and shape:** flat, at boss thickness (2.5 mm), in the blade's own layer. It continues
    ADR-0005's boss-flat zone, so the tails stack in the folded fan exactly like the bosses.
  - **Printing:** same slicer settings as the rest of the blade.
- **Rejected: option (b), moving the pin up into the existing blade.** That would cut into the optimized
  blade and change the aerodynamics the V1 campaign selected.

## Why the V1 optimization results still apply

- The V1 CFD modelled one rigid blade pitching about the pin, with nothing at r < 0. The tail adds
  material only at r < 0.
- The tail sits on the pitching axis and inside the hand, so it moves almost no air.
- The blade the optimizer chose, and its simulated aerodynamics, are therefore unchanged.

## Consequences

- **New code:** `scripts/build_print_blades.py` gains a tail option. The geometry goes in `src/fanopt/`
  with tests (CLAUDE.md §4.2, §5). Prints get new versioned file names; nothing is overwritten.
- **Fold:** the tails are flat plates in their own layers, so they cannot collide when folded. The
  build's fold checks confirm this.
- **Mass and effort.**
  - The tail adds a few grams per fan (exact figure from the slicer), close to the wrist.
  - The operator expects the grip to stay where it is: the fingers still hold the spread blades, and the
    tail only adds palm support. So `D_HANDLE_M` (50 mm, wrist to pin) stays.
  - The W1 effort re-rank is re-run with the tail mass.
  - The centre of mass moves slightly toward the wrist, so the 160 mm `MAX_R_COM_WRIST_M` cap is not at
    risk (V1 designs sit at 141–148 mm, `v2_w1_inertial_effort.md`).
- **Comfort is confirmed only by use:** waving V1.1 against fan 00. No bench test replaces it.

## Open

- **Tail length:** 25 mm (party fan) or 20 mm (small fan).
- **Tail plan shape:** straight at 12 mm wide, or tapered.
- **Wrist to pin:** measure on V1.1 in the operator's normal grip and record it next to `D_HANDLE_M`.
