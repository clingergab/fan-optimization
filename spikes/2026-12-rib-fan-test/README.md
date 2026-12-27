# Rib fan test: flat ribs against ribs turned 45°, each with glued fabric (December 2026)

A throwaway test (`CLAUDE.md` §7.5), asked for by the operator on 2026-12-24: "im also open to doing a
quick basic print with something like [a rib turned along its length] at say about ~45 degree angle
(after the pin) and with glued fabric vs a basic flat with glued fabric". It belongs to the backlog entry
"Ribs and a membrane, with the ribs' shape optimized". Fabric and glue are used here as a test only; the
printing order of `docs/direction.md` stands until the operator changes it by an ADR (the operator,
2026-12-24: "the material rule can change if we change from the current pannel/blade like design to a
rib like design").

## Question

Does turning every rib 45° about its own length, the same way on each, change the wind a ribbed fabric
fan makes, against the same fan with flat ribs?

## Prediction (Claude, written before anything was printed)

- **Wind:** no difference that the meter can tell in continuous swinging (within 0.2 m/s on the average).
  Reason, by argument: a fixed turn pushes air to one side on the down stroke and to the other on the up
  stroke, and over a down-and-up the two cancel. A spinning propeller does not reverse, which is why the
  same turn works there.
- **One direction only (state A or B of the evening test):** the two sets may differ between down and up
  by more than they do in continuous swinging.
- **Stiffness:** the turned ribs bend less in the swing (they stand partly on edge to the load), so the
  turned fan may hold its shape better, and feel different, for the same material.
- **Folded:** the turned set stacks as a slanted pile, about 8 mm deeper than the flat set.

## The two sets

Both: twelve ribs, pin hole 4.4 mm for an M4 bolt, 225 mm from the pin to the tip (the printed flat fan
measures about 22.5 cm), a base 14 mm wide and 2.5 mm thick, and a slat that narrows from 10 mm to 6 mm
and is 1.5 mm thick. The only difference is that in the second set the slat is turned 45° about its own
length, the turn made between 30 and 60 mm from the pin.

## How to run

`python3 make_ribs.py <output_dir>` writes one rib and a plate of twelve for each set, in mm, and refuses
to overwrite. `python3 render_ribs.py <stl_dir> ribs.png` draws the two ribs.

## The files (built 2026-12-24)

In `print_ready/coupons/` of the main checkout (not in git):

| File | Size | PLA |
|---|---|---|
| `R1_rib-fan-test_2026-12-24_A-flat_plate-of-12.stl` | 232 × 212 × 2.5 mm | about 58 g |
| `R1_rib-fan-test_2026-12-24_B-turned45_plate-of-12.stl` | 232 × 200 × 11.7 mm | about 58 g |
| `…_A-flat_rib.stl`, `…_B-turned45_rib.stl` | one rib each | about 5 g |

Checked: every file is a closed solid, twelve separate bodies on each plate. **Not checked: slicing.** No
slicer run was made, so print time and whether set B needs supports are not known.

**How set B lies on the bed.** Turned over by 45°, so that the long slat lies flat on the bed and the
short base stands at 45° on its lower edge. The base leans at the usual no-support limit; a brim on the
base end is worth adding. `ribs.png` shows both ribs.

**Folded.** The slats of set B stack with 0.27 mm between them (the 2.5 mm step of the bases, seen across
a slat turned 45°, less the slat's 1.5 mm). That is tight and may hold the pile slightly open. Set A has
1.0 mm.

**Choices made by Claude to get a testable part** (not project decisions): twelve ribs, the widths and
thicknesses above, the turn made over 30 mm, all ribs turned the same way. A flat slat 1.5 mm thick is
soft: by a rough hand sum it bends about 12 mm at the tip under its share of the air load, and the turned
one several times less. That difference is part of what is being tested.

### Version R2 (2026-12-26): a 22 mm tail below the pin

The operator, on seeing the first files in the slicer: "the pins are at the very end, you left no tail".
The first files (`R1_...`) had the pin hole at the very end of the rib, which was Claude's oversight: the
tail test had found the fan more comfortable with a tail resting in the palm. `R2_...` extends the base
22 mm below the pin (the tail test's length), at the base's full width and thickness, with a rounded
end. Nothing else is changed. **Print the R2 files; the R1 files are left in place and not to be used.**

| File | Size | PLA |
|---|---|---|
| `R2_rib-fan-test_2026-12-26_tail22_A-flat_plate-of-12.stl` | 247 × 212 × 2.5 mm | about 66 g |
| `R2_rib-fan-test_2026-12-26_tail22_B-turned45_plate-of-12.stl` | 248 × 200 × 11.8 mm | about 66 g |
| `…_A-flat_rib.stl`, `…_B-turned45_rib.stl` | one rib each | about 5.5 g |

Checked: closed solids, twelve bodies a plate, the tail ends 22 mm below the pin. Not sliced. The tail
here is a plain rounded bar; the tail test's tail was tapered and wider, so this tests having a tail, not
that tail's shape.

### Version R3 (2026-12-26): one width of 12.5 mm from tail to tip

The operator asked why the base and tail were so much wider than the slat (14 mm against 10 mm
narrowing to 6 mm; both were Claude's choices, neither measured), and chose: "lets make it all 12-13mm
the small store fan is about 10mm and the large one is about 15mm so we can split the diff". `R3_...` is
12.5 mm wide over its whole length: tail, base and slat, with no taper to the tip. The tail (22 mm), the
thicknesses (base 2.5 mm, slat 1.5 mm) and the turn are as in R2. **Print the R3 files; R1 and R2 are
left in place and not to be used.**

| File | Size | PLA |
|---|---|---|
| `R3_rib-fan-test_2026-12-26_tail22_w12.5_A-flat_plate-of-12.stl` | 247 × 200 × 2.5 mm | about 80 g |
| `R3_rib-fan-test_2026-12-26_tail22_w12.5_B-turned45_plate-of-12.stl` | 247 × 212 × 10.8 mm | about 80 g |
| `…_A-flat_rib.stl`, `…_B-turned45_rib.stl` | one rib each | about 6.7 g |

Checked: closed solids, twelve bodies a plate; the flat rib measures 12.5 mm wide at five places along
its length. Not sliced. The wider slat is stiffer and heavier than R2's, so the bend estimate above
(about 12 mm at the tip for the flat rib) no longer applies as a figure.

### Version R4 of set B (2026-12-26): printed standing on its edge, without support

The operator found that the slicer put support round the base of the R3 turned set (its base stood at
45° on one edge) and asked for a build without it. `R4_..._B-turned45_on-edge` is the same rib as R3's
set B, turned for printing so that it **stands on its long edge**: the base is upright (a wall 2.5 mm
thick and 12.5 mm tall) and the slat leans 45° from upright. Three small changes to the shape make that
print without support:

- the slat's lower edge is cut flat where it meets the bed (a 45° bevel that takes up to 1.5 mm off one
  corner of the slat along its length), which gives it a foot about 2 mm wide;
- the tail's end is cut at 45° at both corners in place of the round end;
- nothing else: the width, thicknesses, tail length and turn are R3's.

| File | Size | PLA |
|---|---|---|
| `R4_rib-fan-test_2026-12-26_tail22_w12.5_B-turned45_on-edge_plate-of-12.stl` | 247 × 186 × 12.5 mm | about 77 g |
| `R4_…_B-turned45_on-edge_rib.stl` | one rib | about 6.4 g |

Checked on the mesh: closed solids, twelve bodies; **no face looks down at less than 45° from the bed**
except the top of the 4.4 mm pin hole, which now lies on its side (8.5 mm², a span a printer bridges).
Not sliced: a slicer whose support threshold is set above 45° would still ask for support. A brim is
worth adding: each rib is a thin wall on a narrow foot. Two tries that did not work are not kept: the
base flat on the bed (the underside of the turn is nearly level there, and filling under it would stop
the fan folding) and a smaller foot.

**Set A stays R3's flat print** (`R3_..._A-flat_plate-of-12.stl`). The two sets then differ in print
direction as well as in the turn: layers run along both ribs either way, so bending strength along the
length should be alike, but it is one more difference between the two fans.

### Version R5 of set B (2026-12-26): the turn the right way round

The operator, on the R4 file: "i think the angle is in the wrong direction. if im right handed and
sliding the top rib to the right, the angle is leftwards right? the andgle should be to the right, else
it wont open to the right". **The operator was right about R4.** Turned slats stack like the slats of a
blind, with 0.27 mm between them, so a rib can slide over its neighbour in one direction only: the way
that moves it off the neighbour's raised edge. Which direction that is depends on which way the slats
lean. Checked on the meshes, with the ribs laid base-flat and stacked 2.5 mm apart, at 150 mm from the
pin: R3's turned rib lets the upper rib move towards −y and blocks +y after less than 1 mm; **R4 was its
mirror image** (a slip of Claude's in turning the rib onto its edge: the lean was built from the other
side) and lets it move only towards +y.

`R5_..._on-edge_opens-right` is R4 mirrored, so it leans as R3 did. Held with the tips up, **the rib
nearest you slides to the right**, and each slat's left edge is the one nearer you. This is true
whichever face of the fan is towards you. A fan that opens to the left would be the mirror image.

| File | Size | PLA |
|---|---|---|
| `R5_rib-fan-test_2026-12-26_tail22_w12.5_B-turned45_on-edge_opens-right_plate-of-12.stl` | 247 × 186 × 12.5 mm | about 77 g |
| `R5_…_opens-right_rib.stl` | one rib | about 6.4 g |

Checked: closed solids, twelve bodies; no face under 45° but the top of the pin hole; opening direction
as above. Not sliced. **Print R5 for set B and R3's `A-flat` for set A. R1, R2, R3's set B and R4 are
left in place and not to be used.** It also means the turned fan cannot be opened the wrong way at all,
and has a firm closed position; neither is true of the flat set.

### The weight test, and version R6 of set A (2026-12-26): a plain bar 2.5 mm thick

**What the operator found in hand** (three flat and three turned R-series ribs printed): the rib is a
little wider than the small store fan's and a little narrower than the large one's, thinner than both,
"but ours bends much more than both".

**Weight test (the operator, 2026-12-26, "its no lab").** One flat rib (slat 12.5 × 1.5 mm nominal) held
under a book at a table's edge, a 10 g weight 9 mm across standing on the tip, its centre about 4.5 mm
from the end. The tip dropped **17 to 18 mm**, read from two pen marks on a card. One weight, one
reading; no calipers, so the thickness is the nominal one, and the overhang was not measured.

Read with the beam formula for a load at the end (drop = load × length³ / (3 × E × I)), the nominal
section, and an overhang of 180 to 190 mm (Claude's reading of the photos): **E of about 3.0 to 3.75
GPa**. That is ordinary PLA, and close to the 3 GPa assumed in the hand estimates. So the rib is floppy
because it is 1.5 mm thick, not because the plastic is poor. The figure moves with the cube of both the
overhang and the thickness, so it is a check of the assumption, not a material property to build on.

**No extra room for the cloth.** Claude proposed a thicker base to leave room for folded cloth. The
operator: the store fans "dont have extra space for the fabric... the ribs are the same thickness...
they just let the fabric add thickness to the total thickness when folded... so we can probably keep
thickness the same too". So no spacer is added.

**R6, set A.** The flat rib as a plain bar: 12.5 mm wide and **2.5 mm thick from tail to tip** (the
slat as thick as the base). Stiffness goes with the cube of thickness, so it is about 4.6 times stiffer
than the 1.5 mm slat; the hand estimate of its tip bend when swung drops from 30 to 40 mm to roughly
15 mm. The turned set stays R5 (slat 1.5 mm, base 2.5 mm): on a slant it is already far stiffer in the
swing direction, and its slat has to be thinner than its base for the ribs to nest when folded.

| File | Size | PLA |
|---|---|---|
| `R6_rib-fan-test_2026-12-26_tail22_w12.5_A-flat_t2.5_plate-of-12.stl` | 247 × 189 × 2.5 mm | about 114 g |
| `R6_…_A-flat_t2.5_rib.stl` | one rib | about 9.5 g |

Checked: closed solids, twelve bodies; 12.5 × 2.5 mm at four places along the rib. Not sliced. **The
pair to print is now R6's flat set and R5's turned set.** The flat fan's ribs are heavier than the
turned fan's (9.5 g against 6.4 g each), which is one more difference between the two.

### The number of ribs is not a decision (the operator, 2026-12-26)

"the 12 count of ribs is rolling over from our decision to use 12 blades and is not a decision we
actually made or thought about. i checked and the large fan has 13 ribs while the small fan has over 20
ribs. the 12 blades design we had would probably actually be 13 ribs too". Twelve ribs give eleven cloth
panels of 14.3° over the 157° spread; twelve panels (one per blade of the old fan) would need thirteen
ribs. For this test the count is the same in both fans, so it does not affect what is compared. The
count stays open (`docs/direction.md` row D4). The tip clip and the paper template are built for twelve
ribs over 157° and would have to be rebuilt for another count.

## Putting the fans together

**A full-size paper template** is drawn by `make_assembly_template.py` (four US Letter pages, printed at
100 %; `assembly_template_2026-12-26.pdf` here, and a copy in `print_ready/coupons/`). It shows the pin,
the twelve ribs 14.3° apart, the line of the tips, and the cloth's outline. Each page carries a 100 mm
bar to check the print scale. The steps below came first and still hold; the template replaces
measuring the tips apart.

**A tip clip, for putting the cloth on one rib after another** (the operator asked for such a method).
`make_tip_gauge.py` builds, for each set, a small clip with two sleeves that slip over the ends of two
neighbouring ribs (8 mm deep, cut to the rib's own cross-section read from its print file, 0.2 mm
clearance). The sleeves are one rib's angle apart (14.3°) and one base thickness apart in height
(2.5 mm), which is how neighbouring ribs sit on the pin when the fan is open; the upper rib is the one
that slides to the right. Files in `print_ready/coupons/`:
`R_rib-fan-test_tip-clip_2026-12-26_A-flat_t2.5.stl` (3 g) and `..._B-turned45.stl` (5 g). Each prints
standing on its flat end wall, sleeves opening upward, without support. Checked: one closed body each,
and `tip_clip_sections.png` shows the two sleeves. **Not test-fitted:** if the sleeves are too tight or
too loose the clearance is one number in the script. A first attempt, a gauge lying on the table, was
dropped: only the bottom rib's tip is on the table, since each rib sits 2.5 mm above the last.

**The turned fan's cloth cannot lie as flat as the flat fan's.** From one slanted slat to the next the
cloth steps down about 9 mm. Near the tips that adds under 2 % to its path; near the inner edge, where
the slats are close together, it adds far more. A flat-cut piece therefore fits at the tips and is
short near the inner edge. Work from the tips inward and let the inner edge sit where it will.


1. Bolt the twelve ribs of a set through the pin holes (M4; the pile is 30 mm).
2. Open the fan on a table until neighbouring tips are 56 mm apart, centre to centre. That is a spread of
   157°, the same as the printed flat fan.
3. Fabric: one piece for each fan, the same cloth for both. A ring sector with inner radius 65 mm, outer
   radius 230 mm, 165° wide covers the slats with a margin.
4. Glue it to the same face of every slat. On set B that is the face that tilts upward; the cloth then
   steps from one slat to the next.
5. Measure both fans the same day as in section 6 of `docs/phase_logs/v2_w0_ground_truth.md`: ten
   seconds of continuous swinging, average and maximum, at least twice each; then single strokes down and
   up (states A and B of the evening test). Note which way the turned fan was held (which face up).

## Result

Not printed yet.
