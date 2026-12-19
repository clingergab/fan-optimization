# ADR-0012 — V1.1 settled: a 22 mm tail, and the detent unchanged

**Status:** ✅ Accepted (operator, 2026-12-18).
**Settles:** ADR-0009's open tail dimensions.
**Supersedes:** ADR-0010 decision 1 (shifting and tightening the detent recess). ADR-0010's in-plane stop
and seal (decisions 2–3) stand.
**Related:** ADR-0011 (V1.1 as the reference fan).

## Tail (settles ADR-0009)

- **Length:** 22 mm from the pin centre to the tail end. That is between the store fans' 20 mm and 25 mm,
  as the operator chose.
- **Width:** the boss width, the blade's width at the pin, about 12 mm. The tail is centred on the pin
  and the same width all the way out (store-fan sticks don't narrow below the rivet), so the grip has
  the most area.
- **Printable as is:** the blades print on edge, so the tail's bottom edge continues the blade's bed edge
  and lies on the bed.
  - The far end is square to the bed.
  - The bed corner has a 2.5 mm 45° chamfer, which supports itself.
  - The top corner has a 5 mm fillet, which needs no support.
- **Thickness:** flat, in the boss slab (2.5 mm), so the tails stack in the folded fan exactly like the
  bosses.
- **Code:** `src/fanopt/geometry/blade_tail.py` draws the outline and `print_blade.apply_cad_solids`
  unions it and re-cuts the pin bore. The build switch is `scripts/build_print_blades.py --tail-mm 22`.

## Detent: unchanged from V1 (supersedes ADR-0010 decision 1)

The seam strip sets the open angle, not the detent.

- The strip is glued with the fan held at 144° and pulls tight there. If the click lands a little past
  144° (fan 00 reads about 146°), the bump stops slightly short of its seat, partway up the recess ramp.
  It then pushes the fan open against the strip, which keeps the strip taut. That is the preload the
  research notes call for.
- So the over-opening helps rather than hurts, and the wiggle check is not needed.
- The detent is still needed for two jobs the strip can't do:
  - **holding the fan closed**, using the closed recess;
  - **holding it open against closing.** The strip only resists over-opening.
- The operator reports the bumps hold firmly against nudging. Under swing loads the blades can still lift
  off them, which is why the strip does the stopping.
- Keeping the detent as V1 means V1.1 changes only the tail and the strip, the smallest change from V1.

**Contingency.** If the sealed-only test on V1.1 rules the strip out (ADR-0010 decision 3), V1.1 needs a
different in-plane stop. The detent's placement is then revisited in a new ADR.

## Builds (2026-12-18, `print_ready/`, git-ignored)

- `P2C_blade_00_2026-12-18_V1.1-tail-22_thin-20pct_open-13.09_flat-overlap_PLA-15pct.{stl,3mf,json}`
- `P2C_blade_00-FLAT-CONTROL_2026-12-18_V1.1-tail-22_thin-20pct_open-13.09_flat-overlap_PLA-15pct.{stl,3mf,json}`
- Both use:
  - the same build options as the printed 00 (`print_guide.md` §7): thickness ×0.8, 13.09° opening,
    flattened overlap, rib 2.0 mm, PLA;
  - the 22 mm tail;
  - the printed 00's own slicer project (`H2C_blade_00_2026-11-23_…_PLA-15%infill.gcode.3mf`) with every
    setting kept (`--template-settings-only`), so both fans print with identical settings.
