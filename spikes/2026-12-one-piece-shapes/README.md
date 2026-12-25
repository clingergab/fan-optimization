# One-piece fan shapes (spike)

**Question:** if the open fan is treated as a single shaped sheet, how much can its **shape alone**
change the wind it pushes forward and the effort it takes to swing? And can a shape be described by a
small set of numbers that is free enough to reach shapes nobody named in advance?

**Why:** the operator proposed simulating the fan as one piece "to see how shape alone can increase wind
generation while reducing effort", with the search free to find shapes whether or not they could fold:
"first find and sort best designs, then test and verify them". V1's optimizer could only vary five
numbers. The simulation cannot judge seams in any case (ADR-0015 row S15, a proposal), so to the
simulation a fan whose seams are sealed is one piece.

**Status (2026-12-22):** the tools are built and checked. **No simulation of any shape has been run**,
apart from five time steps of the flat fan to show that a case starts. The long runs are the operator's.
Nothing here changes `src/`, `scripts/`, `configs/` or `tests/` (`CLAUDE.md` §7.5).

## What is and is not being claimed

- **Nothing here is a fan design.** ADR-0015 is a proposal and not accepted; its row S19 says that until
  the simulation has reproduced measured differences between printed fans, it may be used to explore, and
  the result of any run is "a list of candidates to print and measure", never a design, a locked value or
  a ranking that later work relies on. This spike follows that.
- **A one-piece shape may not be foldable.** A curled or cupped sheet cannot, in general, be cut into
  blades that stack flat. That is on purpose: the question is what shape is worth, before asking what it
  costs to make it fold.
- **The simulated fan is rigid** and has no grip, no pin and no seams. It is a sheet 2.5 mm thick.
- **How wind and effort are combined is open** (`docs/direction.md` row B5), so no single score is
  computed. The reader reports the numbers of ADR-0015 row S21 and stops there.
- **The swing itself is not known** (rows B3, B7; ADR-0015 row S14): where the turning axis is, the
  angle, and whether down is faster than up. The case writer takes all of them as inputs. Its defaults
  (axis 100 mm below the pin, 40° each way, two down-and-ups a second) are the solver spike's test
  values, not measurements of a person.
- **Pace is not assumed** (row S13a). Forces go with the square of the pace and power with its cube, so
  shapes must be compared at a stated pace or a stated effort, never by a bare ratio of push to power.
  `read_run.py` has the helpers.

## Words used

- *Mid-surface:* the imaginary sheet of zero thickness that runs through the middle of the fan's
  material. The fan is that sheet thickened equally to both sides.
- *Height map:* a rule giving, for every point of the flat fan's outline, how far the mid-surface is
  lifted out of the flat plane there. Flat fan: zero everywhere.
- *Mode:* one simple pattern of lifting (for example "the tip curls up"). A shape is a sum of modes, each
  multiplied by its own *amplitude* in millimetres.
- *Mesh, cell, wall cell size:* the air around the fan is cut into small four-sided pyramids (cells); the
  flow is solved cell by cell. The wall cell size is the size of the cells touching the fan.
- *Cell quality:* a number from 0 (a squashed, useless cell) to 1 (a perfectly regular one). The solver
  struggles with very poor cells, so the worst one and the worst 1 % are reported.
- *Stroke, down-and-up:* a stroke is one movement, down or up. A down-and-up is one of each.
- *Frame:* the pin is at the origin. The flat fan lies in the x-y plane with its centre line along +x
  (grip to tip). It is swung about an axis parallel to y. z is the direction the fan moves in at
  mid-stroke. This is the solver spike's frame.

## How a shape is made from numbers

The outline seen from above is always the same ring sector: inner radius 20 mm, outer radius 220 mm,
spread 157° (twelve blades of 13.09°). All three can be changed. Two coordinates run over it:

- ρ (rho) runs along the length: 0 at the inner radius, 1 at the tip.
- ψ (psi) runs across the spread: −1 at one side edge, 0 on the centre line, +1 at the other side edge.

The height of the mid-surface is a sum of **20 modes plus a pleat term**. Each mode is a radial part
times an angular part:

| | `s0` = 1 (same across the spread) | `s1` = ψ (one side up, one down) | `s2` = ψ² (both sides up) | `s3` = ψ³ (as `s1`, kept to the edges) |
|---|---|---|---|---|
| `r1` = ρ (straight ramp) | `r1_s0` a cone | `r1_s1` a twist | `r1_s2` a trough, or cup | `r1_s3` |
| `r2` = ρ² (even curl) | `r2_s0` tip curl | `r2_s1` | `r2_s2` | `r2_s3` |
| `r3` = ρ³ (curl kept to the tip) | `r3_s0` tip hook | `r3_s1` | `r3_s2` | `r3_s3` |
| `w1` = sin(πρ) (one bulge, tip back in plane) | `w1_s0` a belly | `w1_s1` | `w1_s2` | `w1_s3` |
| `w2` = sin(2πρ) (a full wave along the length) | `w2_s0` an S-ripple | `w2_s1` | `w2_s2` | `w2_s3` |

A shape is a dictionary such as `{"r2_s0": 25, "r2_s2": -30}`: amplitudes in millimetres, anything not
named is zero. Each mode's largest value on the fan is 1, so **an amplitude is the largest lift, in
millimetres, that mode gives on its own.** A negative amplitude lifts towards −z.

The pleat term adds folds like a paper fan's: `pleat_mm` × ρ^`pleat_power` × cos(π × `pleat_count` × ψ +
`pleat_phase_deg`). `pleat_count` is the number of ridge-and-valley pairs across the spread, and the
pleats grow from nothing at the grip to `pleat_mm` at the tip. The pleats are smooth waves, not sharp
creases: a sharp crease cannot be given a thickness cleanly.

![The 20 modes and the pleat term](figures/modes.png)

**Why this basis.** It is a plain grid, every radial pattern with every angular pattern, so the shapes
asked for by name are single entries or pairs (curl `r2_s0`, `r3_s0`; cup `r1_s2`, `r2_s2`; twist
`r1_s1`; saddle `r2_s0` with `r2_s2` of the opposite sign; radial waves `w1_s0`, `w2_s0`), and
combinations nobody named are reached the same way, by setting several entries. **Every mode is zero at
the inner radius**, so every shape meets the grip at the same place (checked in `check_spike.py`).
The slope at the grip is not held at zero: the `r1` modes leave the grip at an angle.

Limits of the basis, so that they are not found out later:

- The outline seen from above never changes. A shape that is curled is therefore a little longer along
  its surface than the flat fan, and has a little more material (see the table).
- Nothing varies faster across the spread than ψ³, apart from the pleats; nothing varies faster along
  the length than one full wave.
- The modes are not independent in the statistical sense (ρ² and ρ³ look alike). An optimizer can still
  use them; it may want them rescaled.
- Thickness is the same everywhere. Ribs, a thicker root or a tail are not expressible.

### How the solid and the mesh are made (`one_piece.py`)

1. **The solid is built along the surface normal, not along z.** At 41 radii from the inner to the outer,
   points are placed on the mid-surface (at least 121 across the spread, 16 per pleat when there are
   pleats), and each is moved half a thickness along the direction square to the surface, once to each
   side. That direction comes from the height formula's own slopes, not from differences between points.
   Smooth curves (splines) are passed through the moved points, making a closed outline of the fan's
   cross-section at each radius. Gmsh's OpenCASCADE "through sections" operation then lays a smooth skin
   over the 41 outlines. That skin leaves the inner and outer ends open, because OpenCASCADE only closes
   flat ends and these are not flat; each end is closed with a strip stretched between its own four
   edges, and the six faces are joined into one solid.
2. **Why not simply thicken along z:** on a slope, a sheet that is 2.5 mm thick measured straight up is
   thinner measured square to its surface. The report flags any shape where that would be more than 10 %
   (a slope over about 26°). Two of the first ten are flagged. Because of step 1 they are built correctly
   all the same, and every mesh is checked: the distance from each mesh point on the two faces to the
   mid-surface must be half the thickness. The largest error over all twenty meshes is 3.6 µm.
3. The report also gives the tightest bend radius. Below the thickness it warns; below half the thickness
   the two faces would cross. None of the first ten comes near (tightest 5 mm, in the pleats).
4. **The mesh recipe is the solver spike's** (`make_flat_blade_mesh.py`): the solid is cut out of a
   sphere of air 1.2 m in radius, cells are the wall size out to 5 mm from the fan and four times that
   out to 60 mm, then grow to 150 mm at the sphere. Surfaces are named `fan_surface` and `farfield`, the
   air `fluid`. **One difference:** the spike told Gmsh to measure distance to the blade using 60 sample
   points each way on every face. One face here is a whole fan, where that would be a point every 10 mm,
   so 500 is used (about every 1.2 mm). The cell sizes asked for are the same.

## The first set of shapes (`shape_set.py`)

Ten shapes: the flat fan and nine others. None has been run. The amplitudes are large on purpose, so that
a difference shows above the mesh error (about 5 % in the solver spike, not yet measured for these).
+z is the face that leads on the up stroke (see "Which stroke is down").

| Name | Numbers (mm) | What it probes |
|---|---|---|
| `flat` | none | The baseline |
| `curl_up25` | `r2_s0` = 25 | The whole fan curls towards +z, 25 mm at the tip |
| `curl_down25` | `r2_s0` = −25 | The mirror image of `curl_up25` (see the note below) |
| `tip_hook30` | `r3_s0` = 30 | The curl kept to the outer part: 30 mm at the tip, under 4 mm at mid-length |
| `cup25` | `r1_s2` = 25 | A trough across the spread: both side edges rise 25 mm at the tip |
| `twist25` | `r1_s1` = 25 | A twist: one side edge 25 mm up at the tip, the other 25 mm down |
| `pleats4` | `pleat_mm` = 4, `pleat_count` = 12 | Twelve pleats, 4 mm up and 4 mm down at the tip |
| `belly15` | `w1_s0` = 15 | The middle of the length bulges 15 mm; grip and tip stay in plane |
| `scoop` | `r2_s0` = 15, `r2_s2` = 15 | Mixed: curl and cup the same way, like a shallow spoon |
| `saddle_pleated` | `r2_s0` = 20, `r2_s2` = −30, `w2_s0` = 5, `pleat_mm` = 3, `pleat_count` = 12 | Mixed: a saddle (centre line up, corners down), a ripple along the length, and pleats |

**A note on "each way".** The brief suggested a curl each way and a cup each way. With the stroke used
here, which is the same both ways, a shape and its mirror image must give the same numbers with the two
strokes swapped: the mirror image is the same fan turned over. So a mirror pair carries no new
information about shape. One pair is kept (`curl_up25`, `curl_down25`) **as a check on the solver**: if
the two do not swap, something is wrong. The other slots went to different kinds of shape. Mirror images
start to matter only when the two strokes are made different (a faster down stroke, or effort weighted
by direction, rows B3 and B7); any shape's mirror is one sign change away.

What the report says of each (the mid-surface formula; areas by integration):

| Shape | Surface area | Seen along the swing (z) | Seen from the front (x) | Largest slope | Thin along z by | Tightest bend radius | Box x × y × z | Volume | Mass in PLA |
|---|---|---|---|---|---|---|---|---|---|
| `flat` | 657.6 cm² | 657.6 cm² | 10.8 cm² | 0.0° | 0.0 % | flat | 216 × 431 × 2.5 mm | 164.4 cm³ | 204 g |
| `curl_up25` | 667.2 cm² | 659.5 cm² | 85.8 cm² | 14.0° | 3.0 % | 800 mm | 216 × 432 × 27 mm | 166.8 cm³ | 207 g |
| `curl_down25` | 667.2 cm² | 659.5 cm² | 85.8 cm² | 14.0° | 3.0 % | 800 mm | 216 × 432 × 27 mm | 166.8 cm³ | 207 g |
| `tip_hook30` | 677.8 cm² | 660.7 cm² | 110.4 cm² | 24.2° | 8.8 % | 293 mm | 217 × 432 × 32 mm | 169.4 cm³ | 210 g |
| `cup25` | 661.2 cm² | 658.7 cm² | 34.9 cm² | 11.7° | 2.1 % | 79 mm | 216 × 432 × 27 mm | 165.3 cm³ | 205 g |
| `twist25` | 661.3 cm² | 658.5 cm² | 18.4 cm² | 8.5° | 1.1 % | 117 mm | 216 × 432 × 52 mm | 165.3 cm³ | 205 g |
| `pleats4` | 691.5 cm² | 657.7 cm² | 38.3 cm² | 26.6° | 10.6 % **(flagged)** | 5 mm | 216 × 431 × 10 mm | 172.9 cm³ | 214 g |
| `belly15` | 666.7 cm² | 659.5 cm² | 64.7 cm² | 13.3° | 2.7 % | 87 mm | 216 × 432 × 17 mm | 166.7 cm³ | 207 g |
| `scoop` | 664.6 cm² | 659.3 cm² | 51.9 cm² | 17.5° | 4.6 % | 503 mm | 216 × 432 × 32 mm | 166.1 cm³ | 206 g |
| `saddle_pleated` | 685.4 cm² | 660.0 cm² | 83.2 cm² | 29.4° | 12.9 % **(flagged)** | 7 mm | 216 × 431 × 36 mm | 171.4 cm³ | 212 g |

- *Seen along the swing* is the area of the fan's shadow along z, the direction it moves in at
  mid-stroke. **It is nearly the same for every shape, and that is by construction:** the outline seen
  from above is fixed. It does not mean the shapes catch the same air.
- *Seen from the front* is the shadow along x, looking from the tip back at the grip. The flat fan shows
  only its 2.5 mm edge.
- Mass is the sheet's volume times 1240 kg/m³, the density of PLA. The cap on total weight is 300 g
  to start with (`CLAUDE.md` §1.1).

![flat](figures/shape_flat.png)
![curl_up25](figures/shape_curl_up25.png)
![curl_down25](figures/shape_curl_down25.png)
![tip_hook30](figures/shape_tip_hook30.png)
![cup25](figures/shape_cup25.png)
![twist25](figures/shape_twist25.png)
![pleats4](figures/shape_pleats4.png)
![belly15](figures/shape_belly15.png)
![scoop](figures/shape_scoop.png)
![saddle_pleated](figures/shape_saddle_pleated.png)

In each picture the left view is the mid-surface in true proportions, shaded as if lit from one side
(the shading is strengthened so that gentle slopes show). The right view is the height map seen from the
+z side with the tip at the top: red is lifted towards +z, blue towards −z, grey is in the flat plane.
Each map has its own colour scale, given beside it.

### The meshes (built 2026-12-22, not committed; `runs/meshes/`)

All twenty meshed at the first attempt once the generator was finished. Quality is Gmsh's "minSICN"
measure. `mesh_table.md` is the same table as written by `build_shapes.py`.

| Shape | Cells at 2 mm | Worst / 1st-percentile quality | Cells at 4 mm | Worst / 1st-percentile quality | Largest thickness error |
|---|---|---|---|---|---|
| `flat` | 829,638 | 0.322 / 0.410 | 177,702 | 0.210 / 0.403 | 0.0 µm |
| `curl_up25` | 841,205 | 0.336 / 0.410 | 178,492 | 0.295 / 0.408 | 0.2 µm |
| `curl_down25` | 842,205 | 0.279 / 0.410 | 178,718 | 0.329 / 0.406 | 0.2 µm |
| `tip_hook30` | 852,830 | 0.337 / 0.410 | 179,886 | 0.325 / 0.409 | 0.6 µm |
| `cup25` | 834,650 | 0.335 / 0.410 | 178,281 | 0.313 / 0.406 | 0.1 µm |
| `twist25` | 834,425 | 0.334 / 0.410 | 177,638 | 0.320 / 0.407 | 0.1 µm |
| `pleats4` | 863,001 | 0.335 / 0.409 | 181,233 | 0.242 / 0.408 | 3.2 µm |
| `belly15` | 840,385 | 0.330 / 0.409 | 178,530 | 0.282 / 0.407 | 0.1 µm |
| `scoop` | 839,306 | 0.325 / 0.410 | 177,799 | 0.304 / 0.409 | 0.0 µm |
| `saddle_pleated` | 857,819 | 0.338 / 0.410 | 181,599 | 0.318 / 0.407 | 3.6 µm |

For comparison, the solver spike's own meshes at 2 mm, measured with the same formula
(`one_piece.py --quality-of`):

| Solver spike mesh | Cells | Worst / 1st-percentile quality |
|---|---|---|
| Twelve stacked blades (`stack12_p12_h2.0.su2`) | 834,134 | 0.267 / 0.409 |
| Three stacked blades (`stack3_p12_h2.0.su2`) | 304,166 | 0.278 / 0.410 |
| One blade (`flat_h2.0.su2`) | 186,688 | 0.339 / 0.411 |

- **The flat one-piece fan at 2 mm has 829,638 cells against 834,134 for twelve stacked blades**, with
  cell quality in the same range. The recipe carries over.
- A 3 mm mesh was also made of one shape (`pleats4`: 335,551 cells, worst 0.338, 1st percentile 0.411).
- The volume enclosed by each mesh's skin agrees with area × thickness to 0.1 cm³ for every shape.
  (OpenCASCADE's own volume figure for the pleated solids reads about 0.4 % low; the mesh skin and the
  formula agree with each other, so that figure is recorded but not relied on.)
- **Not yet known:** how much the result for a one-piece fan changes between 4, 3 and 2 mm. ADR-0015
  row S8 asks for that to be measured before two shapes are called different; row S9 says curved faces
  need their own check. The flat fan at all three sizes is the natural first set of runs.

## Prediction

`CLAUDE.md` §7.4 item 2: the prediction is written before the run.

### The operator's prediction (to be filled in BEFORE any run)

> **OPERATOR: write here, before starting the first run.** For example: which of the ten shapes pushes
> the most air forward, which takes the least effort, whether any beats the flat fan on push at equal
> effort and by how much, and anything expected to fail.
>
> _(empty)_

### Claude's prediction (the main session, written 2026-12-22 before the first run)

- **Mesh:** the flat fan at 4 mm cells is within 10 % of the same fan at 2 mm on push and on power. If it
  is not, the 4 mm runs below are only a rough sort and the set is rerun finer.
- **The tool-builder's table below is broadly what I expect too.** Where I would put a stake: `tip_hook30`
  shows the most lopsided strokes (nearly all its push on one stroke, as the bent-tip blade did);
  `cup25` raises push and power together by 5 to 15 % (less air slipping round the side edges);
  `pleats4` and `twist25` are not told apart from flat.
- **No shape in this set gives more than 10 % more forward push than flat at equal power.** These are
  shapes picked by hand. The value of the set is in showing which kinds of shape move the numbers, and by
  how much, before a wider search is spent on them.

### The agent's predictions (written 2026-12-22, before any run; reasoning, not results)

These are the tool-builder's guesses, labelled as such. They lean on one simulated result from the
solver spike, the blade with a bent tip, re-read by stroke (see "Checks"). Axis 100 mm below the pin,
40° each way, two down-and-ups a second, second down-and-up.

| Shape | Prediction |
|---|---|
| `flat` | The two strokes equal within 2 %; sideways force averaging to nothing. Sizes, from a strip estimate with a drag coefficient of 1.5 to 3: peak force across the face 0.2 to 0.45 N, power 0.2 to 0.4 W, forward push 25 to 70 mN. These ranges are wide because a whole fan has not been run about this axis |
| `curl_up25` | Forward push comes mostly from the **down** stroke (the face that leads then is tilted to throw air forward); the up stroke gives less than half of the down stroke's push. Over the down-and-up, push and power both within 15 % of flat, and push at equal power within 10 % of flat. A sideways force that does not average out, towards −z |
| `curl_down25` | The same numbers as `curl_up25` with down and up swapped and the sideways force reversed, within 2 % (the two meshes are not identical) |
| `tip_hook30` | As `curl_up25` but more lopsided between the strokes (the tip is steeper, 24°); the up stroke's push near zero or negative |
| `cup25` | More force and power on the **up** stroke (the hollow side leads) than on the down stroke, by 5 to 20 %. Forward push over the down-and-up within 10 % of flat |
| `twist25` | Push and power not told apart from flat (within the mesh error). Its mark is a force along y that is equal and opposite on the two strokes |
| `pleats4` | Not told apart from flat on any number: within 5 %, strokes equal |
| `belly15` | The outer half slopes the opposite way to `curl_up25`, so the **up** stroke gives more push than the down stroke, but less lopsided than `curl_down25` |
| `scoop` | Like `curl_up25` for push (down stroke larger), with more power on the up stroke as in `cup25` |
| `saddle_pleated` | The centre line and the corners work against each other, so the strokes are less lopsided than `curl_up25`; totals within 10 % of flat |

**Overall:** in this set, shape mostly moves push from one stroke to the other. No shape here beats the
flat fan on push at equal power by more than about 15 %. If one does, or if `pleats4` or `twist25` moves
by more than the mesh error, the guess was wrong and that shape is the interesting one.

## How to run

All commands from this folder. Python needs `gmsh`, `numpy`, `shapely` and `matplotlib`.

```sh
# 1. Checks of the tools (a few seconds)
python3 check_spike.py

# 2. A shape's numbers, without meshing
python3 one_piece.py --name scoop --report-only
python3 one_piece.py --params '{"r2_s0": 25, "w1_s2": -10}' --report-only

# 3. One mesh, or the whole set at chosen wall sizes (2 mm: 10 to 20 s each)
python3 one_piece.py --name scoop --wall 0.003 --out runs/meshes/scoop_h3.0.su2
python3 build_shapes.py --walls 2 3 4

# 4. A run folder. Every input of the swing is an argument and is stored in run.json
python3 make_case.py runs/meshes/flat_h4.0.su2 --out runs/flat_h4.0_axis100 \
    --axis-below-pin-mm 100 --angle-deg 40 --pace 2 --cycles 2

# 5. The run itself (the operator's step), with the several-core build
cd runs/flat_h4.0_axis100
/opt/homebrew/bin/mpirun -n 5 /Users/gclinger/su2-local/v8.0.1-mpi/install-mpi/bin/SU2_CFD case.cfg > log.txt

# 6. The numbers, and the same run worked out for another pace
python3 read_run.py runs/flat_h4.0_axis100
python3 read_run.py runs/flat_h4.0_axis100 --to-pace 3

# 7. The pictures
python3 make_figures.py
```

`make_case.py` writes the solver spike's incompressible set-up (ADR-0015 rows S1 to S6) from
`case_template.cfg`: air at 1.177 kg/m³, forces in newtons, each time step required to bring the pressure
residual down by three orders of magnitude, **up to 150 inner iterations per step** (row S3), 200 steps
per down-and-up, two down-and-ups. It refuses to write into a folder that already holds a run.

**A suggested order** (the operator's choice): the flat fan at 4, 3 and 2 mm first, which gives the mesh
error for a one-piece fan (row S8) and the cost; then the mirror pair as the solver check; then the rest
at the size chosen. Row S14 asks for more than one axis position; `--axis-below-pin-mm` covers that.

**Cost, roughly.** The smoke test took 126 s for 5 time steps of the 4 mm flat mesh on 2 processes,
with two other simulations sharing the machine. A full run is 400 steps. At that pace a 4 mm run would
take about 3 hours on 2 processes; a 2 mm mesh has 4.7 times the cells. The first steps of a run use
more inner iterations than later ones, so this is likely an over-estimate. Not measured on 5 processes.

**What a run saves** is less than ADR-0015 row S20 asks: forces and moments at every step and the
inner-iteration count (in `history.csv`), the settings (`case.cfg`), the shape and mesh numbers
(`run.json`), and the flow at the last step. Pressure on the surface at intervals is not saved.

### Which stroke is down (`read_run.py`)

The reader's conventions are written at the top of the file. In short:

- The fan's angle is θ(t) = A sin(2π × pace × t). It starts flat, and **the tip first moves towards −z**.
- **Down stroke:** dθ/dt > 0, the tip moving towards −z, the −z face meeting the air.
  **Up stroke:** dθ/dt < 0, the tip moving towards +z, the +z face meeting the air.
- The simulation has no gravity, so "down" is only a label: −z is taken as the floor side. A shape lifted
  towards +z is lifted towards the ceiling.
- The second down-and-up, as the solver counts it, runs from flat to flat. It therefore holds the second
  half of a down stroke, one whole up stroke, and the first half of the next down stroke. The two down
  halves are counted together as "down".

For each of down, up and both, it gives: the peak force across the face; the forward push (minus the
average of the room-frame force along x); the average sideways force (room-frame, along z); the average
power into the air, taken about the turning axis; and the work done on the air. It also gives the
row-S3 record: the median number of inner iterations and the share of steps that stopped at the cap,
and it says "FAILS" if more than 5 % did.

## Checks

`python3 check_spike.py` runs 21 checks; all pass (2026-12-22).

**The reader against known numbers** from the solver spike's saved runs, second down-and-up:

| Run | Number | Known | Reader |
|---|---|---|---|
| `inc_h2.0` (one flat blade, about the pin) | Peak force across the face | 17.20 mN | 17.203 mN |
| | Forward push | 2.098 mN | 2.098 mN |
| | Power into the air | 11.38 mW | 11.377 mW |
| `inc_h2.0_pivot100` (axis 100 mm below the pin) | Peak force across the face | 41.45 mN | 41.454 mN |
| | Forward push | 4.245 mN | 4.245 mN |
| | Power into the air | 42.27 mW | 42.265 mW |

**Pace helpers:** the 2-a-second run scaled to 3 a second gives 38.71 mN, 4.720 mN and 38.40 mW; the run
actually made at 3 a second (`inc_h2.0_f3`) gives 38.68, 4.734 and 38.39. Within 0.3 %.

**Things found while checking, for whoever reads the solver spike next:**

1. **Corrected 2026-12-22.** Row k of `history.csv` is the state at time k time steps. This reader first
   used k + 1, because that reproduced the solver spike's power figures; those figures had been worked
   out with the same one-step slip. SU2's source places the mesh for step k at k time steps
   (`Rigid_Pitching`, `time_new = iter * deltaT`), and the wall position in a saved surface file confirms
   it. Forces and forward push over a down-and-up do not change. Power falls by about 1 % (11.24 mW in
   place of 11.38; 41.80 in place of 42.27), and the split between strokes shifts slightly. The table
   above shows the reader's numbers as first validated; `check_spike.py` now holds the corrected ones.
2. Those two saved runs fail row S3 as the reader applies it (30 % and 34 % of steps at their cap of 60),
   which the solver spike's README already says of its 60-iteration runs.
3. **The bent-tip result reads differently by stroke.** The solver spike reports the bent blade's push
   as "1.25 and 2.59 mN" for the "first half-cycle and second". Those are halves of the time, and each
   half holds half of a down stroke and half of an up stroke. Split by the direction of motion, the same
   saved run (`inc_bend20_h2.0`) gives **3.91 mN on the down stroke and −0.07 mN on the up stroke**; the
   total, 1.92 mN, is unchanged. This was computed here and has not been checked by anyone else.

**Geometry:** the flat fan's area is the ring sector's; a cone's area and slope match the textbook
formulas; the flat fan seen from the front is its width times its thickness; every mode is zero at the
inner radius; the slopes written in the code agree with slopes measured from the heights; mirror shapes
have equal area. **The cell-quality formula** used on the solver spike's meshes reproduces Gmsh's own
figures on a mesh made here (0.210 and 0.403 both ways).

**Smoke test** (the only solver run made): the flat fan at 4 mm, 5 time steps, 2 processes of the
several-core build. It started, read the mesh (177,702 cells, `fan_surface` and `farfield` found), ran
and ended with "Exit Success". The reader parsed its history and said, correctly, that five steps are
not enough to report. The five steps used 98 to 150 inner iterations, and one of them stopped at the cap
of 150. **Whether 150 is enough for a whole fan is not known from five start-up steps**; the reader will
say so at the end of a full run.

## Printing limit (stated, not designed)

An open fan of 220 mm radius and 157° spread is **431 mm wide** and 216 mm from front to back. The
printer's bed is about 330 × 320 mm. So a one-piece shape cannot be printed at full size in one piece.
Printed check pieces will need a smaller radius or a smaller spread: at the full 157° the width is
330 mm at a radius of 168 mm, and at the full 220 mm radius the width is 330 mm at a spread of 97°
(both with no margin). No check piece is designed here.

## Results

### The first set at 4 mm cells (2026-12-22)

Ten runs, one after another on five cores, 30 to 40 minutes each. Turning axis 100 mm below the pin, 40°
each way, two down-and-ups a second; numbers from the second down-and-up. Every run passed the
convergence check of ADR-0015 row S3 (no step stopped at the cap of 150). "Down" is the stroke in which
the tip moves towards −z. Read with the corrected timing (row k at k time steps).

| Shape | Forward push: down, up (mN) | Both (mN) | Power: down, up (mW) | Both (mW) | Push at the flat fan's power, against flat |
|---|---|---|---|---|---|
| `flat` | 91.9, 91.9 | 91.9 | 458, 452 | 454.9 | — |
| `curl_up25` | **124.5**, 56.3 | 90.4 | 460, 461 | 460.5 | −2.4 % |
| `curl_down25` | 54.4, **124.4** | 89.4 | 476, 445 | 460.4 | −3.5 % |
| `tip_hook30` | **131.7**, 42.3 | 87.0 | 444, 473 | 458.3 | −5.8 % |
| `cup25` | 80.5, 100.4 | 90.4 | 458, 448 | 453.0 | −1.4 % |
| `twist25` | 91.0, 91.7 | 91.3 | 461, 445 | 453.0 | −0.3 % |
| `pleats4` | 88.7, 93.7 | 91.2 | 459, 443 | 450.9 | −0.2 % |
| `belly15` | 66.8, 107.4 | 87.1 | 477, 422 | 449.3 | −4.5 % |
| `scoop` | 109.8, 73.1 | 91.5 | 457, 458 | 457.1 | −0.8 % |
| `saddle_pleated` | 114.8, 62.7 | 88.7 | 432, 465 | 448.5 | −2.6 % |

The last column scales each shape to the pace at which it takes the flat fan's power (forces go with the
square of the pace, power with its cube), so it compares push at equal effort from the air.

**What it shows**

1. **Over a whole down-and-up, none of these shapes beats the flat fan.** Push and power over both strokes
   stay within 6 % of flat for every shape, and at equal power every shape is level with flat or a little
   below it. The mesh adds little to that: see the mesh check below.
2. **What shape does is move the push from one stroke to the other.** The hooked tip puts 76 % of its
   forward push on one stroke (131.7 against 42.3 mN), the even curl 69 %, the pleated saddle 65 %. The
   stroke that pushes is the one in which the curled tip trails.
3. **Effort does not follow the push.** The hooked tip's strong stroke gives three times the push of its
   weak stroke for 6 % *less* power. So a shape can put the wind on one stroke without putting the effort
   there.
4. **Pleats and twist do nothing measurable** at these sizes (within 1 % of flat on everything).
5. **The mirror pair is a check, and it shows the size of a start-up error.** `curl_down25` should be
   `curl_up25` with the strokes swapped. The push is (124.5 and 56.3 against 124.4 and 54.4). The power is
   not quite (460 and 461 against 476 and 445): the second down-and-up still remembers which way the
   motion started. So differences of about 3 % between strokes, or between shapes, are not to be read as
   real from two down-and-ups.

**Against the predictions**

| Prediction | Result |
|---|---|
| Claude: `tip_hook30` is the most lopsided between strokes | **Yes** |
| Claude: no shape gives over 10 % more push than flat at equal power | **Yes**, and stronger: none gives more at all |
| Claude: `pleats4` and `twist25` not told apart from flat | **Yes** |
| Claude: `cup25` raises push and power together by 5 to 15 % | **No.** Both within 2 % of flat; the cup moves about 10 % of the push from one stroke to the other |
| Claude: 4 mm within 10 % of 2 mm | **Yes**, by a wide margin: under 0.5 % on push and power over the down-and-up |
| Tool-builder: flat fan's push 25 to 70 mN, power 0.2 to 0.4 W | **No**, both higher: 91.9 mN and 0.455 W |
| Tool-builder: curl puts the push mostly on the down stroke, up stroke under half of it | **Yes** (56 against 125) |
| Tool-builder: `tip_hook30`'s weak stroke near zero or negative | **No:** 42 mN. (A single bent blade about its pin gave nearly zero; the whole fan about a lower axis does not) |
| Tool-builder: `belly15` favours the up stroke, less lopsided than the curl | **Yes** (107 against 67) |

**The mesh check (flat fan, 2 mm cells against 4 mm; finished 2026-12-22)**

| Flat fan | 4 mm cells (177,702) | 2 mm cells (829,638) |
|---|---|---|
| Forward push, both strokes | 91.91 mN | 91.94 mN (+0.04 %) |
| Power, both strokes | 454.9 mW | 453.4 mW (−0.3 %) |
| Peak force across the face | 572.1 mN | 584.4 mN (+2.1 %) |
| Forward push, down and up | 91.9, 91.9 | 91.5, 92.3 |
| Power, down and up | 458, 452 | 464, 443 |
| Time on five cores | about 35 minutes | about 3.5 hours |

- **Over a down-and-up the 4 mm mesh is as good as the 2 mm one** for push and power (under 0.5 %), at a
  sixth of the time. This is on the flat fan only; a pleated or steeply curled shape may need more.
- **Stroke by stroke the two meshes differ by 1 to 3 %,** the same size as the start-up effect seen in the
  mirror pair. So the per-stroke numbers in the table above are good to about 3 %, and the differences
  between strokes that matter here (tens of percent) are far outside that.

**An estimate of an uneven stroke (argument, not a simulation)**

What would these shapes be worth if one stroke were swung faster than the other? Estimated from the table
above by scaling each stroke on its own: force with the square of that stroke's speed, power with its
cube, each stroke weighted by the time it takes, and the shape turned so that its strong stroke is the
fast one. Push is compared at equal power.

| Fast stroke is … times the slow one | 1 (even) | 1.5 | 2 | 3 |
|---|---|---|---|---|
| `tip_hook30` against flat, same stroke | −5.8 % | +4.8 % | +11.9 % | +20.7 % |
| `curl_up25` | −2.4 % | +5.1 % | +10.1 % | +16.3 % |
| `saddle_pleated` | −2.6 % | +4.3 % | +8.8 % | +14.3 % |
| `scoop` | −0.8 % | +3.3 % | +6.1 % | +9.5 % |
| `cup25` | −1.4 % | +1.2 % | +2.9 % | +5.0 % |
| `pleats4`, `twist25` | 0 % | +1 % | +1 to 2 % | +1 to 3 % |
| Flat fan, against itself with an even stroke | 0 % | −4 % | −11 % | −22 % |

- If the estimate holds, a lopsided shape starts to pay once one stroke is about 1.3 times faster than the
  other, and is worth about 10 % at twice as fast.
- The last row: for the flat fan an uneven stroke is itself a loss in push for the same power from the
  air. The hooked tip at 1.5 to 2 about makes that loss good. This counts only the power that goes into
  the air; it says nothing of what is easier for an arm, which is the operator's point.
- **What it rests on:** that each stroke's force depends only on that stroke's speed. That is not true in
  general: each stroke moves through the air the last one stirred. **The test** is a simulated uneven
  stroke. SU2's built-in swing is an even sine only, so this needs a way to give it another motion,
  which has not been looked into yet.

**Time-step check (prediction written 2026-12-22, before the run).** The 2D plate check turned out to
need a quarter of the time step to converge and to give its answer. The fan runs here all converged at
200 steps a down-and-up, but the time step itself was never varied on a whole fan. So: the flat fan at
4 mm cells again with 400 steps a down-and-up (`runs/flat_h4.0_axis100_steps400`). **Claude's prediction:**
push and power over the second down-and-up within 2 % of the 200-step run (91.9 mN, 454.9 mW); peak force
within 3 %.

**Time-step check, result (2026-12-22).** Flat fan, 4 mm cells, 400 steps a down-and-up against 200:
forward push 91.84 against 91.91 mN (−0.07 %), power 454.8 against 454.9 mW (−0.02 %), peak force 572.0
against 572.1 mN. **The prediction (within 2 %) held with room to spare.** For a whole fan at this stroke,
200 steps a down-and-up is enough; the 2D plate's need for a smaller step does not carry over.

### Second set: a stroke nearer the operator's (prediction written 2026-12-22, before the runs)

The stroke videos (`docs/phase_logs/v2_stroke_tracking.md`) give, as a reading and not a measurement, a
swing of about 65° each way with equal time down and up, about a line near the hand, centred about 20°
above level. In these runs the whole mesh turns with the fan, so where the swing is centred changes
nothing in the flow, only which room direction is called forward; push is reported both along the
mid-swing direction and along level, 20° below it. Runs: `flat` and `tip_hook30` at 4 mm cells, 65° each
way, two a second (scaled afterwards), the turning line at the pin and 50 mm below it, since its place
was not measurable (`runs/*_amp65_axis{0,50}`).

**Claude's predictions:**
1. Flat fan: the two strokes equal within 3 % on push and power, at both positions of the line.
2. `tip_hook30` stays lopsided: the strong stroke's push at least twice the weak stroke's (it was 3.1
   times at 40° and 100 mm). Its power on the two strokes within 10 % of each other.
3. Over the whole down-and-up, `tip_hook30`'s push at equal power is within 10 % of flat, and not above
   it.
4. Moving the line from the pin to 50 mm below raises push by 1.3 to 1.8 times and power by 1.5 to 2.5
   times, for both shapes.
5. Every run passes the convergence check at 200 steps; if one does not, it is rerun at 400.

**Second set, result (2026-12-22).** Four runs, 4 mm cells, 65° each way, two a second, second
down-and-up; every run passed the convergence check with no step at the cap.

| Run | Push along mid-swing: down, up, both (mN) | Power: down, up, both (mW) | Push along level: down, up, both (mN) |
|---|---|---|---|
| `flat`, line at the pin | 91.4, 90.6, 91.0 | 397, 405, 401 | 165.6, 3.6, 84.6 |
| `tip_hook30`, line at the pin | 124.2, 54.2, 89.2 | 393, 435, 414 | 191.9, −35.6, 78.1 |
| `flat`, line 50 mm below | 136.9, 137.2, 137.1 | 913, 925, 919 | 257.3, −1.4, 127.9 |
| `tip_hook30`, line 50 mm below | 190.9, 74.3, 132.6 | 900, 966, 933 | 299.7, −67.7, 116.0 |

"Along level" takes the swing to be centred 20° above level, as the videos read, and counts push in the
level direction; it is the same runs, projected differently.

| Prediction | Result |
|---|---|
| 1. Flat: strokes equal within 3 % | **Held** (push within 1 %, power within 2 %) |
| 2. Hooked tip: strong stroke at least twice the weak; power within 10 % | Push **held** (2.3 and 2.6 times). Power **held** with the line 50 mm below (7 %) and **missed by a hair** at the pin (10.6 %) |
| 3. Hooked tip not above flat at equal power, within 10 % | **Held** (−4 % at both positions) |
| 4. Line 50 mm lower: push 1.3 to 1.8 times, power 1.5 to 2.5 times | **Held** (1.51 and 2.29 for flat) |
| 5. All pass the convergence check | **Held** |

**What it adds**

1. The first set's findings carry over to a swing nearer the operator's: shape moves push between the
   strokes and does not raise the total.
2. **New: where the swing is centred decides which stroke sends air forward.** With the swing centred
   20° above level, a *flat* fan already puts nearly all of its level push on the down stroke (165.6
   against 3.6 mN), because the down stroke throws air forward and down and the up stroke forward and up.
   The operator measured the down stroke the stronger with the printed flat fan (2.4 against 2.0 m/s,
   `v2_w0_ground_truth.md` section 9); this is in the same direction, though far larger than the meter
   shows. The 20° is a reading with a wide bracket, and this result leans on it directly: at 0° the
   strokes are equal, so treat the size as unknown and the direction as likely.
3. With the line 50 mm lower, the flat fan gives about 13 % less push at equal power (push ÷ power^(2/3):
   1.45 against 1.67 in mN and mW), and holding the same pace takes 2.3 times the power. Where the hand
   turns the fan matters more than any shape tried.

### Third set: turned ribs as a stiff stand-in, and a lopsided shape (prediction written 2026-12-24, before the runs)

For the rib fan test (`spikes/2026-12-rib-fan-test/`) and the operator's question about handedness.
`slats_right` and `slats_left` are twelve leaning pleats, a rigid stand-in for ribs turned 45° with cloth
pulled tight between them; the generator gained a `pleat_skew` setting for this. `twist25` is the
lopsided shape of the first set. All at 4 mm cells, 65° each way, the turning line at the pin, to be
compared with `flat_h4.0_amp65_axis0` (push 91.0 mN, power 401 mW). The stand-in is stiff: it says nothing
of cloth that bellies or ribs that bend. At 4 mm cells a 6 mm pleat is coarsely drawn.

**Claude's predictions:** each of the three within 2 % of flat on push and on power over the
down-and-up; the split of push between the strokes within 5 % of even; `slats_right` and `slats_left`
not told apart, beyond swapping which stroke gets a little more.

**Result (2026-12-24; all three runs pass the convergence rule, no step at the cap):**

| Shape | Push down, mN | Push up, mN | Push over both, mN | Power, mW | Push against flat | Power against flat |
|---|---|---|---|---|---|---|
| flat | 91.4 | 90.6 | 91.0 | 401.2 | | |
| slats_right | 86.6 | 89.7 | 88.2 | 399.5 | −3.1 % | −0.4 % |
| slats_left | 86.5 | 89.2 | 87.8 | 399.6 | −3.5 % | −0.4 % |
| twist25 | 89.6 | 90.3 | 89.9 | 400.2 | −1.2 % | −0.2 % |

Against the predictions: power within 2 % held for all three. Push within 2 % held for `twist25` and
**missed for both leaning-pleat shapes** (3.1 % and 3.5 % less than flat). The split between strokes held
(3.6 % at most). The two mirror images were not told apart (0.4 %), as predicted; mirroring left to right
did not swap the strokes, which the prediction had allowed for. So as a stiff shape the turned-rib fan
gives slightly less push than flat for the same power, and handedness shows nothing. This is a lead
(ADR-0015 row S19): the 6 mm pleats are coarsely drawn at 4 mm cells, and nothing here bends.

**What this does and does not mean**

- It does **not** mean shape is worthless. With an even stroke and both strokes counted alike, moving push
  between strokes gains nothing, and that is all these runs can show. The operator's hypothesis
  (2026-12-21) is that a person swings harder down than up; row B3 says effort on the up stroke should
  count for more. If either holds, a shape that puts the wind on the strong stroke, at no extra effort,
  is exactly what would win. These runs show such shapes exist. They cannot show how much it is worth:
  that needs the real stroke (how much faster down than up) and the weights of the objective.
- It covers ten hand-picked shapes of one size at one stroke. A wider search may find shapes that raise
  the total; this set gives no sign of one.
- Nothing here is a design (ADR-0015 row S19). The shapes that differ most on the strokes
  (`tip_hook30`, `curl_up25`, `belly15`) against `flat` are the natural candidates to print and measure.

## Files

| File | What it is |
|---|---|
| `one_piece.py` | The height map, the shape report, the solid and the mesh; cell quality of any SU2 mesh |
| `shape_set.py` | The ten shapes |
| `build_shapes.py` | Meshes the set and writes `mesh_table.md` |
| `make_case.py`, `case_template.cfg` | Writes a run folder |
| `read_run.py` | Reads a run by stroke; pace helpers |
| `check_spike.py` | The checks above |
| `make_figures.py`, `figures/` | The pictures |
| `runs/` | Meshes and run folders. Not committed |
