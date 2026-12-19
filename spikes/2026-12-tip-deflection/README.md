# Tip-deflection test — how stiff is the printed plastic?

**Question:** when a printed piece is clamped at one end and loaded at the other, how far does it bend,
and does that match what a simple calculation predicts? How much do thickness and infill change it?

**Why:** the structure step (TO) will decide where material goes by calculating how much a blade bends.
That calculation needs one number for the printed plastic, its stiffness, and so far the project has only
a textbook value. This test measures it. It does not judge any blade design, which is why plain strips
and a flat blade are the right subjects.

**What rests on it:** the TO formulation decision (ADR-0014 rows C2 and C4, both open). Roadmap proposal,
stage 1. Source of the idea: `docs/backlog.md`, section 3.

Nothing here touches `src/`, `scripts/`, `configs/` or `tests/`.

## What to print

Files in `print_ready/coupons/`, made by `make_strips.py`:

| File | Strip |
|---|---|
| `TD_strip_2026-12-19_150x20_t1.6mm.stl` | 150 × 20 × 1.6 mm |
| `TD_strip_2026-12-19_150x20_t2.0mm.stl` | 150 × 20 × 2.0 mm |
| `TD_strip_2026-12-19_150x20_t2.5mm.stl` | 150 × 20 × 2.5 mm |
| `TD_strip_2026-12-19_150x20_t3.0mm.stl` | 150 × 20 × 3.0 mm |

Each has two small notches near one end to hold a string.

**Print steps (Bambu Studio)**
1. The same PLA and the same settings as the fan blades: 0.2 mm layers, 2 wall loops.
2. **Stand each strip on its long thin edge,** the way the blades are printed (150 mm along the bed,
   20 mm tall). That way the strip's two faces are made of wall loops, as a blade's are. Add a brim.
3. Print the four strips once at **15 % grid infill** and once at **100 %**. Eight strips, a few grams
   each. Write the infill on each strip with a marker as it comes off the bed.
4. Optional, one extra: the 2.0 mm strip lying flat on the bed, to see whether print direction matters.

## The test

You need: a table edge, a clamp or a heavy book, a ruler with millimetres, string, a kitchen scale, and
something to hang that weighs about 50 g and about 100 g (coins in a small bag, weighed on the scale).

1. Weigh each strip. Measure its real thickness with calipers if you have them.
2. Mark a line across the strip **30 mm from the end without notches.**
3. Clamp the strip flat on the table with that line exactly at the table's edge, so 120 mm sticks out
   and the notches are 110 mm from the edge. The strip's 20 mm face is horizontal.
4. Stand the ruler upright beside the notched end. Read the height of the strip's top face at the
   notches with nothing hanging. This is the zero reading.
5. Hang the 50 g weight from the notches. Wait ten seconds. Read the height again. The drop is the
   deflection.
6. Take the weight off and check the strip returns to the zero reading. If it does not, note by how much.
7. Repeat with 100 g. **Skip 100 g on the 1.6 mm strip:** it bends too far for the simple calculation
   to apply.
8. Do each strip twice, re-clamping in between. The two readings should agree within about half a
   millimetre; if they do not, the clamp is slipping.

**Then the flat blade** (a spare from the flat build): clamp it flat at the hub, with the table edge
30 mm out from the pin hole's centre. Hang 50 g, then 100 g, from the tip (tape a loop of string 10 mm
in from the tip). Read the drop at the tip the same way, and note the distance from the table edge to
the string.

A phone photo taken level with the table, ruler in frame, is a good record of each reading.

## Predictions (written 2026-12-19, before any strip was printed)

Calculated by Claude from the standard formula for a bar clamped at one end with a load at the other
(drop = load × length³ ÷ (3 × stiffness × a shape factor that grows with thickness cubed)), assuming:
free length 110 mm; a textbook stiffness for PLA of 3.0 GPa; and, from the slicer model in
`docs/phase_logs/v2_w1_inertial_effort.md`, that the outer 2.0 mm prints solid at any infill.

| Thickness | Drop at 50 g | Drop at 100 g | Weight at 15 % | Weight at 100 % |
|---|---|---|---|---|
| 1.6 mm | 10.6 mm | (skip) | 6.3 g | 6.3 g |
| 2.0 mm | 5.4 mm | 10.9 mm | 7.9 g | 7.9 g |
| 2.5 mm | 2.8 mm | 5.6 mm | 8.2 g | 9.9 g |
| 3.0 mm | 1.7 mm (1.6 at 100 %) | 3.3 mm (3.2 at 100 %) | 8.4 g | 11.9 g |

What the predictions say, in words:

- **Thickness matters a great deal:** halving the thickness makes a strip about eight times more
  flexible.
- **Infill should barely matter for stiffness** (a few per cent at most), because the sparse part sits in
  the middle of the thickness where it does little for bending. It should matter for weight only above
  2 mm.
- **The 1.6 mm and 2.0 mm strips should weigh and bend the same at both infills,** because they should
  print solid either way.

**Operator's own prediction (fill in before printing):** which strip will surprise most: ______.
The flat blade's tip drop at 50 g: ______ mm.

## What the result decides

- **Measured drops within about 20 % of the table:** the textbook stiffness is usable, and the
  structural model can be checked against these numbers.
- **All drops off by the same factor:** the plastic's real stiffness differs from the textbook value by
  that factor; the measured value is used instead.
- **Infill changes the drop much more than predicted, or the thin strips differ between infills:** the
  slicer model of what prints solid is wrong for this geometry, and the material model needs a sparse-core
  term before the TO decision.
- **A strip does not return to zero:** the plastic is creeping under load, which matters for a fan held
  open; noted for the TO decision.

## Results

*(not run yet)*

Record the readings, the predictions beside them, and the photo file names in
`docs/phase_logs/v2_w0_ground_truth.md`.
