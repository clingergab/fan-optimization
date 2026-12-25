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

### First run (2026-12-24): default mesh stretching, 200 steps per down-and-up

`runs/flat_deforming_try1` (settings: the rigid-block case with `GRID_MOVEMENT= RIGID_MOTION` replaced by
`SURFACE_MOVEMENT= DEFORMING`, `MARKER_MOVING` and `MARKER_DEFORM_MESH` on the fan,
`DEFORM_STIFFNESS_TYPE= WALL_DISTANCE`, the `SURFACE_PITCHING_*` and `SURFACE_MOTION_ORIGIN` keys).

| | Rigid block | Moving surface | Difference |
|---|---|---|---|
| Forward push, down / up / both, mN | 91.4 / 90.6 / 91.0 | 98.5 / 98.1 / 98.3 | **+8.0 %** |
| Power into the air, mW | 401.2 | 399.4 | −0.4 % |
| Peak force across the face, mN | 517.6 | 521.4 | +0.7 % |
| Steps at the iteration cap | 0.25 % | 0.25 % | |
| Inner iterations, median | 41 | 69 | |
| Run time | 28 min | 43 min | 1.5 times |

Against the predictions:

1. **Missed, in the good direction.** The mesh went through both 65° extremes twice with the default
   settings; the run ended normally.
2. **Half held.** Power is within 2 % (0.4 %) and the convergence rule passes. **Push is not: 8 % more
   than the rigid-block run.** Step by step over the second down-and-up the force histories differ by up
   to 5 to 7.5 % of their peak. Sliding one history in time against the other does not remove it (best
   at 0.8 of a step, still 3 to 5 %), so it is not only a difference in when the two routes place the fan.
3. **Held.** 1.5 times the run time.

So it is not yet a go. Push is a small part of the whole force (about a fifth of the peak), so it is
sensitive to small differences. What could cause it, to be tested in this order: the time step (the
moving-surface route gets the mesh's speed from the difference of successive positions, the rigid-block
route from a formula, and the rigid-block route was shown not to change at 400 steps); stretched cells
near the fan at the extremes; the tolerance of the mesh solver.

### Second run: the same with 400 steps per down-and-up

`runs/flat_deforming_steps400`: push 98.5 / 98.0 / 98.2 mN, power 399.0 mW, peak 520.9 mN. **The time
step is not the cause:** nothing moved. (18 % of this run's steps stopped at the iteration cap, so it
fails the convergence rule and its numbers are not used for anything else.)

### Check: is the fan at the same angle at the same step in both routes?

Yes. The force on a flat fan points square to its face, so its direction gives the fan's angle. In both
runs that direction follows 65° × sin(4π · k · dt) at history row k to within 0.6° (standard deviation,
second down-and-up, rows where the force is above half its peak), and worse by a factor of three with
the row shifted one either way. So the two routes put the fan in the same place at the same time, and
the 8 % is not a slip in the reading.

### Third and fourth runs: how the mesh is stretched

| Run | Push, mN | Power, mW | Peak force, mN | Against the rigid block |
|---|---|---|---|---|
| Rigid block (reference) | 91.0 | 401.2 | 517.6 | |
| Stretched, stiffness by distance from the fan (first run) | 98.3 | 399.4 | 521.4 | push +8.0 %, power −0.4 % |
| Stretched, stiffness by cell size (`INVERSE_VOLUME`) | 94.4 | 395.3 | 508.3 | push +3.7 %, power −1.5 % |
| Stretched, with a stiff layer of 100 mm round the fan | | | | **the run blew up** at step 36 (58°) |

**Stretched cells are the cause.** The answer moves by 4 % of push with the way the mesh is stretched,
and one way of stretching it does not survive. With the far boundary held still and the fan turned 65°,
the cells in between are sheared, and push (a small part of the whole force) is sensitive to it. Power
holds within 1.5 %. As it stands this route is **not good enough**: the shape effects looked for are a
few per cent.

### Fifth run: turn the far boundary with the fan

**The idea.** If the far boundary is given the same turn as the fan, and the mesh's stiffness is the same
everywhere (`DEFORM_STIFFNESS_TYPE= CONSTANT_STIFFNESS`), the stretching problem has an exact answer in
which every point simply turns with the fan: no cell is sheared. The mesh then moves as a rigid block,
but through the route that can also bend the fan's surface. A bend added later is a small change on top.

**Prediction (Claude, 2026-12-25, before the run):** push and power within 1 % of the rigid-block run;
the convergence rule passes. What could go wrong: SU2 may not accept a far boundary as a moving surface.

**Result (2026-12-25): it is a go.** `runs/flat_deforming_allturn`; settings in
`cases/flat_all_boundaries_turn.cfg`.

| | Rigid block | All boundaries turned, even stiffness | Difference |
|---|---|---|---|
| Forward push, down / up / both, mN | 91.365 / 90.643 / 91.004 | 91.340 / 90.697 / 91.018 | **+0.02 %** |
| Power into the air, mW | 401.2 | 401.9 | +0.16 % |
| Peak force across the face, mN | 517.6 | 518.6 | +0.2 % |
| Largest difference at any step, second down-and-up | | | 0.22 % of the peak force |
| Steps at the iteration cap | 0.25 % | 0 % | |
| Run time | 28 min | 29 min | |

The prediction held (within 1 %; in fact within 0.2 %), and the run costs no more than the rigid block.

## What this settles, and what it does not

- **Settled:** SU2 v8.0.1 can swing the fan through 65° each way by moving boundaries and solving for
  the mesh, and get the rigid-block answer, provided the far boundary turns with the fan and the mesh
  stiffness is even. Holding the far boundary still is not usable: push is off by 4 to 8 % and depends
  on the stretching settings.
- **Not settled:** bending itself. The built-in surface motions are turning, sliding and plunging of a
  whole surface. A bend needs each surface point moved by its own amount at each step, which SU2 takes
  only through its Python add-on (not built on this machine) or a change to its source. That is the next
  step, with its own prediction: the add-on driving this same rigid swing must again match, and then a
  bend is added.
- **Not known:** how large a bend the evenly stiff mesh takes before cells near the surface suffer.

Everything here is a comparison of one numerical route with another. Neither has been checked against
a printed fan (ADR-0015 row S19).

## Step two: the Python add-on, then a bend

SU2 was rebuilt with its Python add-on into `~/su2-local/v8.0.1-mpi/install-mpi-py/` (the working
install is untouched). `swing_driver.py` moves every point of the fan and of the far boundary at each
step: bent in the fan's own frame, then turned.

**The bend is an assumption, not a measurement.** No rib has been measured yet. The bend is a clamped
beam's first bending shape, 20 mm at the tip at most, in two kinds: *inertial* (in step with the angle:
the tip overshoots at the ends of the swing, as a part bending under its own inertia well below its
natural frequency would) and *trailing* (in step with the speed, against it: the tip lags behind the
motion, as it would under the air's load). A real fan would show some mix. 20 mm is the survey's rough
figure for a bare 1.5 mm rib. The whole one-piece fan is bent alike across its width.

**Predictions (Claude, 2026-12-25, before the runs):**

1. With no bend, the add-on run matches the rigid-block run within 0.5 % on push and power.
2. *Trailing*, 20 mm: push over a down-and-up **rises by 10 to 40 %** against the stiff fan (each stroke
   then has the tip tilted like the curled shapes' good stroke, which gave about a third more push), and
   power changes by less than 10 %.
3. *Inertial*, 20 mm: push and power each change by **less than 5 %** (the bend is largest when the fan
   is nearly still).
4. Both bent runs pass the convergence rule; a 20 mm bend does not break the evenly stiff mesh.

**Results (2026-12-25), first three runs.** All pass the convergence rule (no step at the cap).

| Run | Push down / up / both, mN | Power, mW | Peak force, mN | Against no bend |
|---|---|---|---|---|
| Rigid block (reference) | 91.4 / 90.6 / 91.0 | 401.2 | 517.6 | |
| Add-on, no bend | 91.3 / 90.7 / 91.0 | 401.9 | 518.6 | |
| Add-on, `--bend-kind trailing --bend-mm 20` | 92.4 / 91.6 / 92.0 | 390.8 | 519.0 | push +1.1 %, power −2.7 % |
| Add-on, `--bend-kind inertial --bend-mm 20` | 81.6 / 81.4 / 81.5 | 350.4 | 451.4 | push −10.5 %, power −12.8 % |

Prediction 1 held: the add-on with no bend matches the rigid block (0.02 % on push, 0.16 % on power; it
is the same as the fifth run to every digit shown). Prediction 4 held: a 20 mm bend does not break the
mesh.

**A sign slip of Claude's, found on reading the results.** A positive angle carries the tip towards −z,
and the driver adds a positive bend towards +z. So with `--bend-mm 20` the two runs above are the
opposite of their labels: the "trailing" run has the tip **leading** the motion, and the "inertial" run
has the tip **undershooting** at the ends of the swing (which is the same as a smaller swing at the tip,
and explains its 10 to 13 % drop in both push and power). They are kept as they are, as a leading and an
undershooting case. Predictions 2 and 3 were written for the other sign and are not judged by these two
runs. The intended cases are run with `--bend-mm -20`:

**Results, intended sign and all four cases together.** All pass the convergence rule.

| Case (20 mm at the tip) | Push down / up / both, mN | Power, mW | Push | Power | Push at equal power |
|---|---|---|---|---|---|
| No bend | 91.3 / 90.7 / 91.0 | 401.9 | | | |
| Tip **trails** the motion | 93.2 / 93.2 / 93.2 | 425.1 | +2.4 % | +5.8 % | −1.4 % |
| Tip **leads** the motion | 92.4 / 91.6 / 92.0 | 390.8 | +1.1 % | −2.7 % | +3.0 % |
| Tip **overshoots** at the ends of the swing | 101.5 / 100.2 / 100.8 | 459.3 | +10.8 % | +14.3 % | +1.4 % |
| Tip **undershoots** at the ends | 81.6 / 81.4 / 81.5 | 350.4 | −10.5 % | −12.8 % | −1.9 % |

"Push at equal power" is push divided by power to the two-thirds, against the same for no bend (the
measure used in the one-piece shapes spike: for one shape swung faster or slower, push goes with the
square of the speed and power with its cube).

Against the predictions:

2. **Missed.** A trailing tip raised push by 2.4 %, not 10 to 40 %, and it cost 5.8 % more power, so at
   equal power it is slightly *worse* than the stiff fan. The reasoning behind the prediction (each
   stroke gets the curled shapes' good stroke) was wrong: the curled shapes moved push between strokes
   in the room's fixed forward direction, and a tip that flips with the stroke does not add those up.
3. **Missed.** An overshooting tip changed push and power by 11 and 14 %, not under 5 %. It acts as a
   larger swing at the tip (20 mm at 220 mm is about 5° on top of 65°), and the undershooting one as a
   smaller swing. At equal power both are within 2 % of the stiff fan.

**What this says, as a lead only.** For a stiff-chord fan bending along its length by 20 mm, in any of
the four timings, push at equal power moves by between −2 % and +3 %. Bending of this kind and size is
not where a large gain is, in this simulation. It does not speak for cloth that bellies between ribs
(a change of shape across the fan, not along it), for a much larger bend, or for a bend that is not the
same across the width. And the amount and timing of a real rib's bend are not measured.

**A caution on "power" for a bent fan.** The reader takes power as the turning moment about the axis
times the swing's angular speed. A fan whose bend changes in time also does work through the bending
motion itself, which that figure leaves out. With a 20 mm bend the tip's own speed from bending is about
a twelfth of its speed from the swing, so the figure is close, not exact.

## How to run

`cases/*.cfg` are the two settings files as run (the mesh path in them is the one-piece spike's
`runs/meshes/flat_h4.0.su2`, built by that spike's `build_shapes.py`). Run with
`mpirun -n 5 SU2_CFD case.cfg`; read with the one-piece spike's `read_run.py`, which wants the
rigid-block run's `case.cfg` beside the history file to know the swing.
