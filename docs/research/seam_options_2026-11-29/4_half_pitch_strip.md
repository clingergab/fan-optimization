# Seam strip, half-pitch version (2026-11-29)

This refines the seam strip after reports 1–3, from a review exchange with a second model. It is
not built or tested yet. Fan 00 at its printed open pitch of 13.09° (0.2285 rad).

## The rule

Each glue line is fixed to its own blade and turns with it, so the distance between the two lines
depends on how far the fan is open:

- **Open:** the strip's length (it is pulled tight).
- **Part-way:** close to zero. The lines pass over each other, and the strip hangs in a slack loop.
- **Closed:** one full pitch minus the open distance.

So, **measured with the fan open**, the lines must be at least half a pitch apart.

- **Exactly half:** the strip is tight both open and closed, and lies as about one flat layer
  between the blades when closed.
- **Less than half:** the fan cannot close.
- **Glue lines next to the two overlapping edges:** they are nearly touching when open, so the
  strip is only a few millimetres long, yet they are a full pitch apart (about 50 mm at the tip)
  when closed. Lines there would stop the fan closing.

Chosen spacing: each line sits a quarter pitch plus 0.5 mm from the seam middle, i.e.
0.0571·r + 0.5 mm. That leaves 2 mm of slack when closed along the whole seam, so squeezing the
fan shut does not peel the glue.

| Distance from pin | Glue line from seam middle (each side) | Strip span, open | Slide when closing |
|---|---|---|---|
| 5 cm | 3.4 mm | 6.7 mm | 11.4 mm |
| 10 cm | 6.2 mm | 12.4 mm | 22.8 mm |
| 15 cm | 9.1 mm | 18.1 mm | 34.3 mm |
| 20 cm | 11.9 mm | 23.8 mm | 45.7 mm |
| Tip (22 cm) | 13.1 mm | 26.1 mm | 50.3 mm |

Within about 7 cm of the pin, both lines fall inside the blades' open overlap. There, the strip sits
entirely between the blades.

**Check after gluing:** the fan closes fully with the strip slightly loose. If it does not, the lines
are too close together.

### Correction made on the way

An earlier table in the session put the lines 0.055·r from the seam middle. That is *under* half a
pitch measured open, so the strip is about 2 mm too short at the tip to let the fan close. The rule
"a little less than half a pitch" holds only for the distance measured with the fan closed.

## Keeping it tight (preload)

The detent recess has 0.15 mm of radial clearance (`blade_detent.py`), which allows about ±0.25 mm
of free slide at the tip. Over a 25 mm strip, that much slack allows about 3.5 mm of tip play
(√(2·L·s)), about the 5 mm measured in the play test.

To try on the mock-up: glue the strip tight with the fan held just short of the click. The bump then
rests on its ramp and pushes the fan open against the strip, so the strip is the stop.

Cautions:
- the bumps have been weak, so the push may be small;
- tape adhesive slowly gives under a steady pull, so the stop angle may drift over days;
- this matters only if locking the blades together matters. A slightly slack strip still seals.

## Mock-up (on fan 00, 2–3 seams)

- **Material:** thin plain paper, or a strip cut from a plastic bag. Not baking paper: its non-stick
  coating stops tape holding. Avoid crinkly Mylar.
- **Tape:** press it on lightly and remove it afterwards, so no residue changes later readings on the
  reference fan.
- **Cycle it 200 times.** Check:
  - full closing;
  - the stop holds;
  - the glue does not peel;
  - the stack does not grow much;
  - the slack loop does not catch on the neighbouring blade's edge part-way through folding.
    Where that loop goes was disputed, and the mock-up settles it.

## Test order

1. **Is the gain real?** Untaped vs fully taped, in blocks of five runs. Retaping between single runs
   is impractical. Start each block with one party-fan run to catch drift in the operator's swing.
   Fixed distance, 2 Hz metronome, marked stroke.
2. **Open angle:** how far the fan actually opens. Printed design is 144°, and anything past it costs
   tip overlap.
3. **Tip stiffness:** hang a small known weight from one tip and measure the drop. The model predicts
   about 3 mm for 5 g. This tests the bending model behind the magnet numbers.
4. **Seal or lock?** Test 1 only shows whether the gain is real. A sealed-only reading, from test D
   or the first full set of strips, says whether sealing produced it.
5. **Magnets,** if at all, on spare blades. Never drill fan 00, the reference fan.
   - Still open from the review:
     - whether the magnets grab across the resting gap at r = 120;
     - the thin force margin (about 0.24 N at 1 mm against about 0.1 N needed, both calculated).
