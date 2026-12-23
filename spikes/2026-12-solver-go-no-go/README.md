# Solver go/no-go (review spike S13)

**Question:** can SU2 give a physically believable force history for the flat blade pitching ±40° at
2 Hz in real air, with each time step actually converged and the result in physical units? The answer
decides how much of V2 can be simulation-driven.

**Why:** `docs/research/architecture_review_2026-12-18/README.md`, Finding 1. The V1 settings ran in a
fluid of density 7.9e6 kg/m³, stopped the inner solver at its minimum iteration count on almost every
step, and produced a force that follows the blade's acceleration.

**Status:** in progress. The three-cycle run of the corrected case is done (see "Result: three cycles");
no go or no-go is declared yet. Nothing here changes `src/`, `configs/` or `tests/` (`CLAUDE.md` §7.5).

**Note on direction (2026-12-19).** This spike and its go/no-go criteria were written around the force
**across the blade's face**. The operator has since defined the wind that counts as wind forward, in the
direction from a blade's base to its tip (ADR-0014 row B2). The force along the blade's length is
therefore reported below as well. The criteria have not been rewritten.

**Words for the motion (added 2026-12-21, corrected 2026-12-22).** A *stroke* is one movement, down or
up. In these notes "cycle" means **one down stroke followed by one up stroke**, which is how the solver
counts. The operator's "swing cycle" is different: "multiple, continuous, up and down swinging over some
length of time". Every run here is continuous swinging (two to twelve down-and-ups in a row), and results
are read from the second one onwards.

## Prediction (written before the first corrected run)

For the flat blade in air, the force normal to the blade should be drag-like: largest when the blade
moves fastest, opposing the motion. A strip estimate with a drag coefficient of 2–4 gives a peak normal
force of **0.013–0.027 N per blade**:

- peak angular speed 0.698 rad × 12.57 rad/s = 8.77 rad/s;
- ∫ r² c(r) dr for the trapezoid (12 mm → 51 mm over 0.22 m) = 1.46e-4 m⁴;
- F = ½ ρ C_d ω² ∫ r² c dr = 6.6e-3 × C_d newtons.

The first quarter-stroke starts from rest impulsively, so it may read higher than later cycles.

## Set-up

- Mesh: the saved V1 flat-blade probe mesh, `data/stage2_probe/flat_coarse/blade.su2` (19,095 points,
  97,735 cells; not tracked in git, so `runs/` holds a copy and is ignored).
- Tracked copy of that mesh (ADR-0013 decision 21): `mesh/blade.su2.gz`; unpack with `gunzip -c mesh/blade.su2.gz > runs/blade.su2`.
- Solver: SU2 v8.0.1, local single-process build (`~/su2-local/extracted/bin/SU2_CFD`).
- `cases/flat_v1_settings_20steps.cfg` — the V1 probe settings, 20 steps, as the control.
- `cases/flat_air_compressible.cfg` — the same compressible solver with these changes only:

| Setting | V1 | Here | Why |
|---|---|---|---|
| `INIT_OPTION` | default (`REYNOLDS`) | `TD_CONDITIONS` | density from pressure and temperature, not from the Reynolds number at a near-zero speed |
| `REYNOLDS_NUMBER`, `REYNOLDS_LENGTH` | 37000, 0.25 | removed | not used to set the state any more |
| `REF_DIMENSIONALIZATION` | `FREESTREAM_PRESS_EQ_ONE` | `DIMENSIONAL` | physical units |
| `MACH_MOTION` | unset | 0.00556 | force coefficients referenced to the nominal peak tip speed, 1.93 m/s |
| `REF_AREA`, `REF_LENGTH` | default | 0.00693 m², 0.22 m | blade planform |
| `CONV_FIELD`, `CONV_RESIDUAL_MINVAL` | `RMS_DENSITY`, −8 (already met before iterating) | `REL_RMS_DENSITY`, −3 | a per-step drop that has to be earned |
| `CONV_STARTITER`, `INNER_ITER` | 10, 30 | 3, 60 | |
| `CFL_NUMBER` | 1 | 10 | faster inner convergence |

With these references, force in newtons = coefficient × ½ × 1.177 × 1.93² × 0.00693 = coefficient × 0.01519.

## Results so far

**Control (V1 settings, 20 steps).** Reproduces the saved history to every printed digit; every step
stops at inner iteration 10. About 4 s per time step on one core.

**Corrected set-up, first 40 steps (0.1 s, the first quarter-stroke).**

- The fluid is air: static pressure 101,325 Pa, density from 300 K.
- `CFz` runs 4.2 → 0.29 as the blade slows toward the end of the stroke. In newtons that is about
  0.064 N falling to 0.004 N.
- The force is positive while the tip moves toward −z, so it opposes the motion, and it falls as the
  blade slows: drag-like, as predicted, and unlike the V1 histories.
- The peak is 2–5× the strip estimate. This is the impulsive start of the first stroke; whether it settles
  toward the estimate over later cycles is what the full run shows.
- **Not converged per step:** all 60 inner iterations are used and the relative density residual drops
  only about 2.2 orders, short of the 3 asked for. Better than V1's 0.76, not yet good enough.
- About 17 s per time step on one core (the local build ignores `-t`), so three cycles take about 3 hours.

## Result: three cycles

The corrected case (`cases/flat_air_compressible.cfg`) run for three full cycles. Values are from
`runs/c_air_3cycles/history.csv` (git-ignored run output), computed by the coordinating session on
2026-12-19. Force in newtons = coefficient × 0.01519. 1 mN is a thousandth of a newton, about the weight
of a tenth of a gram.

| Question | Measured |
|---|---|
| Do the cycles repeat? | Cycles 2 and 3 differ by at most 0.2 % of the peak force |
| Is the average push across the face zero for a flat blade? | Mean signed force across the face −0.8 mN, against a mean absolute force of 26.9 mN: about 3 % |
| How large is the peak? | 47.7 mN, against the strip estimate of 13–27 mN |
| Does the force follow speed or acceleration? | Correlation with speed squared (drag-like) 0.98; with acceleration 0.17 |
| Is there a steady force along the blade's length? | −3.55 mN on the blade, which means air is pushed toward the tip. About 43 mN for twelve blades if they simply added |
| Did each time step converge? | No. Every step used 53–59 of the 60 inner iterations, and the mean drop of the relative residual was 2.34 orders against the 3 asked for |
| What did it cost? | About 23 s per time step; 3.8 hours for the run |

**What this shows.** In real air, with physical units, the solver gives a force history that repeats from
cycle to cycle, follows the blade's speed and not its acceleration, and nearly cancels over a cycle for a
flat blade. That is the behaviour predicted above, and unlike the V1 histories. It also gives a
small steady force along the blade, in the direction that pushes air toward the tip.

**What this does not show.**

- It is **one isolated flat blade**, not a fan of blades next to each other. "43 mN for twelve blades" is
  simple multiplication; neighbouring blades change the flow, so it is not a prediction for a fan.
- The **mesh is coarse** (the saved V1 probe mesh). No finer mesh has been run, so it is not known how
  much any of these numbers change with resolution.
- **No time step reached the convergence target** (2.34 orders against 3). Whether the numbers move when
  the target is met has not been tested. The along-blade force is small, so it is the number most at risk.
- The peak is 1.8× the top of the strip estimate and 3.7× the bottom of it; the go criterion below says
  "within about 2×". The estimate is itself rough.
- **Nothing measured exists to compare with.** No force, wind speed or stroke has been measured for this
  blade and motion, and the ±40°, 2 Hz stroke is an assumption the evening tests have yet to check.
- The domain ends 0.15 m past the tip, so the run says nothing about wind at a distance ahead of the fan.

No go or no-go is declared on this result.

## Result: the two solver set-ups disagree, and the incompressible one is right (2026-12-19, later)

Everything in "Result: three cycles" above came from the compressible set-up. This section shows that
set-up over-states the forces several times over, and why. **Read the numbers above as superseded in
size.** What they showed in kind (cycles repeat, force follows speed, a flat blade's push across its face
nearly cancels) holds in the incompressible runs too.

**1. A correction to the geometry.** The saved V1 probe mesh used so far is not the printed blade. Its
blade surface runs from x = −6 mm to 185 mm and is a wedge that widens from nearly nothing at the pin to
43 mm at the tip (measured from the mesh's `fan_surface` nodes). The printed blade is 220 mm long and
12 mm → 51 mm wide. The strip estimate above was made for the printed blade, so it was compared with the
wrong shape. For the wedge it is F = 3.07e-3 × C_d newtons (∫ r² c dr = 6.78e-5 m⁴): about **12 mN** at
the published drag coefficient for this motion (about 3.9; see point 4), before any loss at the tip.

**2. The compressible set-up was never converged, and its monitor hid that.** It watched the density
residual. In air at these speeds density hardly changes, so that residual falls while the momentum
equations are still far from solved. On the 2D plate (point 4), with the density residual down 3 orders
the momentum residuals were down only about 1. Converging on momentum instead (400 inner iterations,
still only about 2 orders) cut the force roughly in half, toward the incompressible value:

| Steps of the first stroke | Compressible, as before | Compressible, converged harder | Incompressible |
|---|---|---|---|
| 5–15 | 26.0 mN/m | 14.3 mN/m | 10.6 mN/m |
| 15–30 | 7.6 | 3.8 | 3.3 |
| 30–41 | 25.8 | 9.9 | 5.6 |

(Mean absolute force per metre of span; 2D plate, KC 5.) The 3D run with 200 inner iterations in place of
60 stalled at the same 2.2 orders of density residual.

**3. The incompressible set-up** (`cases/flat_air_incompressible.cfg`; settings taken from the SU2 v8.0.1
source, see the comments in the file). On the same mesh and motion as the three-cycle run:

| | Compressible | Incompressible |
|---|---|---|
| Peak force across the face | 47.4 mN | **8.1 mN** |
| Mean absolute force across the face | 28.5 mN | 5.0 mN |
| Mean force across the face over the cycle | 1.0 mN | 0.2 mN |
| Mean force on the blade in the forward direction, room frame (negative = air pushed forward; see the correction in the next section) | −3.4 mN | **−1.1 mN** |
| Inner iterations per step | 53–59 of 60, target not met | median 28, target met on every step |
| Time for one cycle | about 75 minutes | about 15 minutes |

(First cycle of each.) Tightening the incompressible run's per-step target from 3 orders to 6 changed no
force in the first six steps in the three digits printed. Its peak, 8.1 mN, is about two thirds of the
12 mN strip estimate, which is the direction and size expected for a real blade with a free tip. The
compressible peak is four times the estimate.

**4. A known-answer check on a published experiment.** A thin flat plate oscillating across its own
plane in still fluid is a classic measurement: Keulegan and Carpenter (1958, J. Res. NBS 60, table 4)
give the drag coefficient C_d and the added-mass coefficient for plates. **This is a check of the solver
on a 2D experiment, in 2D. It is not design data, and no blade or fan result comes from it** (the
operator, 2026-12-19: "we dont want to rely on data built in 2D"). The case is in `known_answer/`: plate
40 mm wide and 2 mm thick, period 0.5 s, KC = 5 (the stroke is 0.8 plate widths each way), Reynolds
number about 1000.

| | C_d | Added-mass coefficient |
|---|---|---|
| Published, KC 5.2 and 5.3 (experiment, water) | 7.06, 7.25 | 2.12, 2.17 |
| A published fit to the same data, 15.5 / √KC | 6.93 | — |
| Incompressible set-up, mean of cycles 2–6 | **6.92** (sd 1.03) | **2.12** (sd 1.04) |
| Compressible set-up, mean of cycles 2–6 | 9.17 (sd 0.13) | 6.36 (sd 0.04) |

The incompressible mean lands on the published values. Its cycle-to-cycle spread is large, which the
literature reports for this flow (the vortex pattern switches between cycles), so five cycles is a thin
sample; a 20-cycle run is in progress. The compressible set-up is wrong on both coefficients, and on
added mass by a factor of three.

**What this does not show yet.** The plate check is 2D; a 3D version of it (the same flow run through the
solver's 3D code as a thin slab) is running. No 3D run has been repeated on a finer mesh. No blade here
is the printed blade: a mesh of the real flat-blade outline in a larger domain is built
(`blade3d/make_flat_blade_mesh.py`) and running. Nothing has been compared with a measurement of a fan.

## Result: the real flat-blade outline, and the longer plate checks (2026-12-19, afternoon)

**1. The plate check over 20 cycles is less flattering than over five.** Same 2D solver check as point 4
above (not design data), run for 20 cycles at two stroke sizes; cycles 2–19 used, coefficients by the
same Fourier averaging as the published table:

| | C_d, run | C_d, published | Added mass, run | Added mass, published |
|---|---|---|---|---|
| KC 5 | **7.66** (least-squares fit 7.50, sd 1.11 between cycles, standard error 0.26) | 7.06, 7.25 | **1.74** (sd 0.80, s.e. 0.19) | 2.12, 2.17 |
| KC 10 | **5.02** (fit 4.89, sd 0.73, s.e. 0.17) | 4.61, 4.43 (KC 10.3, 10.5) | **1.31** (sd 0.60, s.e. 0.14) | 2.08, 2.25 |

Drag is 6–13 % above the experiment at both stroke sizes and follows its fall with stroke size. The
added-mass coefficient is low: by about 20 % at KC 5 and about 40 % at KC 10. **The five-cycle value of
2.12 reported above matched by luck of a short sample; it is withdrawn.** At KC 10 the added-mass part is
about a quarter of the drag part of the force, so it is poorly determined by a fit and matters little to
the peak force, but the gap is not explained. Candidates, none tested: a 2D laminar run against a water
experiment whose wake is three-dimensional; the coarse mesh; the experiment's different viscosity
parameter. The compressible set-up's errors were of a different order (drag +30 %, added mass ×3).

**2. The same plate through the solver's 3D code.** The 2D plate mesh extruded into a thin slab of prisms
with symmetry faces (`known_answer/make_plate_slab_mesh.py`), six cycles. Until the wake turns irregular
the 3D and 2D force histories agree to about 1 % (step 300: 22.17 against 22.45 mN per metre of span;
first-cycle peak 49.1 against 49.3). After that the two diverge cycle by cycle, as two runs of an
irregular flow do; over the same cycles 2–5 the mean C_d is 6.68 in 3D and 6.70 in 2D. The solver's 3D
path reproduces its 2D path.

**3. The real flat-blade outline** (220 mm, 12 → 51 mm wide, 2.5 mm thick, one blade alone, sphere of
1.2 m radius, 186,688 cells, 2 mm cells at the blade; `blade3d/make_flat_blade_mesh.py`,
`runs/g_blade/inc_h2.0`). Incompressible set-up, three cycles of the same ±40°, 0.5 s swing.

| | Cycle 1 | Cycle 2 | Cycle 3 |
|---|---|---|---|
| Peak force across the face | (start-up) | 17.06 mN | 17.04 mN |
| Peak torque about the pin | (start-up) | 2.73 mN·m | 2.72 mN·m |
| Mean force on the blade in the forward direction, room frame | −2.55 mN | −2.10 mN | −2.08 mN |
| Mean power the blade puts into the air | | 11.4 mW | 11.3 mW |

- **The cycles repeat** to 0.1 % in peak force and 1 % in the mean forward force.
- **Per-step convergence:** median 54 inner iterations of 60 allowed; no step hit the cap.
- **Against the hand estimate.** For this outline the strip estimate is F = 6.62e-3 × C_d newtons
  (∫ r² c dr = 1.464e-4 m⁴, peak angular speed 8.77 rad/s), so 17 mN means an effective C_d of 2.6.
  Published 2D plate values at the stroke-to-width ratios along this blade are about 3.5 to 5; a blade
  with a free tip and free edges should come out lower. Within the 2× of the go criterion.
- **The force is drag-like:** the part in step with speed has amplitude 18.5 mN, the part in step with
  acceleration 6.1 mN.
- **The force across the face averages to nearly nothing over a cycle** (−0.04 mN), as it must for a flat
  blade swung evenly both ways.

**4. A correction to "force along the blade".** SU2 reports forces in the room's fixed axes, not the
blade's. Turned into the blade's own axes, the force *along* the blade is tiny: peak 0.31 mN, mean
−0.09 mN. The −2.1 mN mean forward force is real, but it is not air dragged along the blade toward the
tip. It is the pressure on the faces: the blade pushes hardest on the air when it is tilted away from its
middle position, and that push has a forward part that does not cancel between the two strokes. Earlier
sections of this file that say "along the blade" mean this room-frame forward force. Per blade the air
is pushed forward with about 2.1 mN on average, at a cost of about 11 mW; neither number is yet checked
on a finer mesh or against a measurement.

## Result: mesh, time step, several blades, and air speed ahead of the tip (2026-12-19 evening, written 2026-12-20)

All on the real flat-blade outline, incompressible set-up, last full cycle of each run.

**1. Finer mesh and smaller time step.**

| Run | Peak force across the face | Peak torque | Mean forward force on the blade | Power into the air |
|---|---|---|---|---|
| 2 mm cells at the blade, 187,000 cells (cycle 2) | 17.20 mN | 2.729 mN·m | −2.098 mN | 11.38 mW |
| 1.25 mm cells, 543,000 cells (cycle 2) | 16.41 mN (−4.6 %) | 2.601 (−4.7 %) | −2.101 (+0.1 %) | 10.84 (−4.7 %) |
| 2 mm cells, half the time step (cycle 2) | 17.21 mN (+0.1 %) | 2.730 (0.0 %) | −2.097 (0.0 %) | 11.31 (−0.6 %) |

The time step is fine enough. Going to the finer mesh moves the peak force and the power by about 5 % and
leaves the mean forward force unchanged. **One caveat:** the finer-mesh run and the half-step run reached
the cap of 60 inner iterations on most steps (median 59), so their per-step target was not met. A third
cycle of the finer-mesh run with the cap raised to 150 is running to see whether the 5 % is the mesh or
the convergence.

**2. Three blades together** (`fan3_p12_h2.0.su2`: three flat blades fanned 12° apart about the pin, in
one plane, fused where they overlap; an idealised fan with closed seams, not a design). A first mesh at
13.3° left a sliver gap between the tips and the run diverged on its first steps; 12° has no sliver.

| | One blade | Three blades | Ratio |
|---|---|---|---|
| Peak force across the face | 17.2 mN | 60.9 mN | 3.54 |
| Mean forward force (air pushed forward) | 2.10 mN | 7.89 mN | 3.76 |
| Power into the air | 11.4 mW | 37.0 mW | 3.26 |

Three blades side by side push 25 % more air forward per blade than one blade alone, for 9 % more power
per blade. **So a single-blade run cannot stand in for a fan:** neighbours change the answer, and in the
fan's favour. The simulation has to hold the blade in its fan (as `docs/roadmap.md` stage 2 already asks
of the simulation ADR).

**3. Air speed ahead of the tip** (`blade3d/forward_wind.py`: a fourth cycle of the one-blade run with a
snapshot every 10 steps; velocity at fixed points in the room, averaged over the cycle).

| Distance past the tip, on the centre line | Mean forward air speed | Mesh spacing there |
|---|---|---|
| 10 mm | 0.48 m/s | 15 mm |
| 30 mm | 0.32 m/s | 17 mm |
| 80 mm | 0.14 m/s | 23 mm |
| 180 mm | 0.04 m/s | 39 mm |
| 280 mm | 0.01 m/s | 57 mm |

There is a steady forward stream; it is about 100 mm wide across the blade's width and spreads up and
down along the swing. **Its fall-off with distance is not a physical result yet,** for two reasons: the
run is only four swings from still air, so the stream has not had time to travel (0.1 m/s for 2 s is
0.2 m); and the mesh out there is far coarser than the stream is wide. A run with a 12 mm mesh in a box
ahead of the tip, for 12 cycles, is in progress (`runs/g_blade/inc_fwd12_12cyc`) to see how many cycles
the stream needs to settle and what that costs.

**4. Cost.** Three cycles on the 187,000-cell mesh took 3 h 48 min with four runs sharing the machine;
alone it is roughly a third of that. Forces repeat from the second cycle, so forces and effort cost
about an hour per shape for one blade. Wind at a distance will cost several times more, by an amount the
run in point 3 is to measure.

## Result: blades stacked as on a pin, with open and sealed seams; plate reruns (2026-12-20 and 21)

**1. Three flat blades stacked in layers** (each one blade-thickness higher than the last, touching face
to face where they overlap; `make_flat_blade_mesh.py` with a stack step of 2.5 mm). Two cycles each, last
cycle reported. "Area" is the outline of the three blades seen face-on.

| Case | Area | Peak force | Forward push | Power | Push per area | Push per power |
|---|---|---|---|---|---|---|
| One blade alone | 69 cm² | 17.2 mN | 2.08 mN | 11.3 mW | 0.030 mN/cm² | 0.184 mN/mW |
| Three merged in one plane, 12° (earlier run) | 171 | 60.9 | 7.89 | 37.0 | 0.046 | 0.213 |
| Three stacked, 12°, seams closed | 171 | 60.5 | 7.81 | 36.8 | 0.046 | 0.212 |
| Three stacked, 14°: slots from 179 mm out, 2.8 mm at the tip | 187 | 68.7 | 8.88 | 41.0 | 0.047 | 0.217 |
| Three stacked, 16°: slots from 118 mm out, 10 mm at the tip | 194 | 72.1 | 9.03 | 41.8 | 0.047 | 0.216 |
| Three stacked, 16°, slots sealed with a flat patch | — | 79.0 | 10.16 | 46.3 | — | 0.219 |

- **Stacking in layers changes nothing** against the merged flat piece (1 %).
- **Opening the fan wider gives more push even with slots,** because the blades cover more area; push per
  area and push per unit of power stay the same within 2 %.
- **Sealing the 10 mm slots adds 12.5 % push for 11 % more power.** So in this simulation an open slot
  loses push about in proportion to the area it leaves open, and no more: there is no extra penalty for a
  leak, and no gain in push per unit of power from sealing.
- **A blade among neighbours pushes about 50 % more air per unit of area than a blade alone,** sealed or
  not.
**Caution on "opening wider gives more push" (the operator, 2026-12-21).** This result is **not** a
finding that gaps are acceptable, and nothing is to be designed on it. The operator: "with a strong
caution about the openinig the blades wider. i feel like we should treat the 3 blade test as an outlier.
everything else has been consistently telling us that gaps are bad. and we already agreed that we need a
plan to decide how to keeps blades sealed and without gaps when open". The direction is unchanged: a fan
that opens with no gaps (`docs/direction.md` rows A1 and C3, Decided). Read with that in mind, the runs
say two separate things. Spreading the same blades wider covers more area, and more area pushes more
air. And at the same spread, **sealing the slots beats leaving them open** (10.16 against 9.03 mN), which
agrees with gaps being bad. A sealed fan can have the larger area too. The three-blade cases, simulated
and measured, are a small sample on an idealised set-up and are treated as an outlier until a whole fan
says otherwise.

- **This contradicts the prediction** written in `physical_check_three_blades.md` that the opened fan
  (case D) reads lower than the closed one (case C). The prediction is left as written; the measurement
  decides.

Limits: the 2.8 mm slot is about one cell wide (2 mm cells), so the 14° case does not resolve the flow
through it; the 10 mm slot is resolved by about five cells and is the case to rely on. The sealed 14° mesh
had bad cells where the patch meets the blades and the run diverged; it was stopped. The blades are rigid
here; printed blades bend apart under load. These are forces on the blades, not air speed at a distance.

**2. The finer-mesh run with every step converged** (third cycle, cap of 150 inner iterations, median 58
used): peak 16.47 mN, power 10.84 mW, against 16.41 and 10.84 with the cap of 60. The 5 % between the two
meshes is the mesh.

**3. The plate check at the larger stroke, rerun** (2D solver check, not design data; cycles 2 onward,
Fourier averages):

| Run (KC 10) | Cycles | C_d | Added-mass coefficient |
|---|---|---|---|
| Published (KC 10.3, 10.5) | | 4.61, 4.43 | 2.08, 2.25 |
| Coarse mesh, 200 steps per cycle | 18 | 5.02 (s.e. 0.17) | 1.31 (s.e. 0.14) |
| Coarse mesh, 400 steps per cycle | 10 | 5.05 (s.e. 0.26) | 1.64 (s.e. 0.20) |
| Fine mesh (2.4 times the cells), 200 steps per cycle | 10 | 4.66 (s.e. 0.41) | 1.85 (s.e. 0.27) |

Both refinements move the added-mass coefficient toward the experiment, and the finer mesh brings drag
onto it. The gap reported earlier is mostly resolution; on the fine mesh both coefficients are within
about one standard error of the published values. Ten cycles is a thin sample for this flow, so the
package's known-answer test (`CLAUDE.md` §5.5) should use the fine mesh and a tolerance that reflects the
cycle-to-cycle scatter.

**4. Air speed ahead of one blade, as the cycles go by** (`runs/g_blade/inc_fwd12_12cyc`, 12 mm cells in a
box ahead of the tip; mean forward speed on the centre line; the run is still going):

| Distance past the tip | Cycle 1 | Cycle 2 | Cycle 3 | Cycle 4 | Cycle 6 | Cycle 8 | Cycle 10 | Cycle 12 |
|---|---|---|---|---|---|---|---|---|
| 10 mm | 0.17 m/s | 0.46 | 0.49 | 0.50 | 0.50 | 0.50 | 0.50 | 0.53 |
| 30 mm | 0.04 | 0.23 | 0.30 | 0.31 | 0.32 | 0.33 | 0.33 | 0.34 |
| 80 mm | 0.00 | 0.04 | 0.09 | 0.12 | 0.15 | 0.16 | 0.17 | 0.18 |
| 130 mm | 0.00 | 0.01 | 0.03 | 0.06 | 0.09 | 0.11 | 0.12 | 0.12 |
| 180 mm | 0.00 | 0.00 | 0.00 | 0.02 | 0.04 | 0.06 | 0.07 | 0.08 |
| 280 mm | 0.00 | 0.00 | −0.01 | −0.01 | 0.01 | 0.02 | 0.03 | 0.03 |

- Within 30 mm of the tip the stream has settled by the fourth cycle; at 80 mm by about the tenth; at
  130 mm and beyond it is still creeping up at the twelfth, when the run ended.
- The forward push on the blade settles much sooner and then drifts down slowly as the stream builds:
  2.12 mN in cycle 2, 2.04 mN in cycle 12 (4 % lower).
- **Cost.** Ten cycles of one blade on this 275,000-cell mesh took about 20 hours with four runs sharing
  the machine, perhaps a third of that alone. So forces and power cost two cycles; air speed 80 mm ahead
  costs about ten; air speed at the distance of a face is not settled even then for a single blade, and
  a whole fan is a larger mesh. Whether the objective is counted as push on the blades or as air speed in
  a zone ahead (`docs/direction.md` rows B5 and B6, open) therefore changes the cost of every design by
  several times. That choice needs this number.

## Result: a blade with a bent tip (2026-12-21)

**Question.** Does the simulation tell a different shape apart by more than its own error (about 5 % from
the mesh)? Every run so far used flat blades.

**The shape.** The flat blade with its last 70 mm tilted 20° out of its plane, a sharp kink at 150 mm
(`blade3d/make_variant_mesh.py --bend-at 0.15 --bend-deg 20`). It is not a design. It was chosen because
it is no longer the same on both strokes: on one stroke the tip is cupped towards the air, on the other
away from it. Same mesh recipe, same motion, two cycles; run `g_blade/inc_bend20_h2.0`.

**Prediction.** None was written down before the run beyond the script's own note that the shape "is not
symmetric between strokes"; that is a lapse against `CLAUDE.md` §7.4 item 2. What was expected: the two
strokes stop being equal, by more than the 5 % mesh error.

| Second cycle | Flat | Bent tip |
|---|---|---|
| Peak force across the face, each stroke | 17.1 and 17.2 mN | 16.3 and 15.3 mN |
| Forward push, stroke towards the side the tip is bent away from, and the return stroke | 2.10 and 2.10 mN | **3.91 and −0.06 mN** |
| Power into the air, the same two strokes | 11.4 and 11.4 mW | 10.6 and 10.2 mW |
| Forward push over the cycle | 2.10 mN | 1.92 mN (−8 %) |
| Power into the air | 11.4 mW | 10.4 mW (−9 %) |
| Forward push per unit of power | 0.184 mN/mW | 0.185 mN/mW |
| Average sideways force over the cycle | 0.00 mN | −0.43 mN |

- **The simulation tells shapes apart.** With the bent tip, **all of the forward push comes from one
  stroke**: the one in which the tip trails, leaning back from the direction of motion. The return
  stroke, with the tip leaning into the motion, gives none. Both strokes cost about the same effort.
- **Correction (2026-12-22).** This section first gave "1.25 and 2.59 mN" as the two strokes. Those were
  the first and second halves of the *time*, and each half of the time holds half of one stroke and half
  of the other. Split by the direction the blade is moving, the same run gives 3.91 and −0.06 mN. The
  totals (1.92 mN, 10.4 mW) are unchanged. Found when the one-piece spike's results reader was checked
  against this run.
- **This particular bend buys nothing:** a little less push for a little less effort, in the same
  proportion. It also shortens the blade as seen from the front by 4 mm, which is part of the loss.
- It says nothing about cups or curves in general. One shape was run.
- Convergence: 49 % of steps stopped at the 60-iteration cap (40 % for the flat blade), as in the other
  runs of this spike; the converged rerun of the flat blade showed that costs under 1 %.

## Result: six blades stacked, against three and one (2026-12-21)

**Question.** Does the result per blade settle once a blade has a neighbour on each side, so that a few
blades can stand for a fan? And what does a larger fan cost to run?

Six flat blades stacked at 12°, seams closed, same mesh recipe and motion (`g_blade/inc_stack6_p12_h2.0`,
481,518 cells, two cycles). **No prediction was written before the run** (a lapse, as for the bent tip).

| Second cycle | One blade | Three stacked | Six stacked |
|---|---|---|---|
| Area seen from the front | 69.4 cm² | 171.1 cm² | 323.7 cm² |
| Peak force across the face | 17.2 mN | 60.5 mN | 144.9 mN |
| Forward push | 2.10 mN | 7.81 mN | 20.06 mN |
| Power into the air | 11.4 mW | 36.8 mW | 75.5 mW |
| Forward push per blade | 2.10 mN | 2.60 mN | 3.34 mN |
| Forward push per unit of area | 0.030 mN/cm² | 0.046 | 0.062 |
| Forward push per unit of power | 0.184 mN/mW | 0.212 | 0.266 |

- **It has not settled by six blades.** Each step up in blade count raises the push per blade, per area
  and per unit of effort. A wider closed surface lets less air slip round its edges.
- **So a few blades do not stand for a fan,** and neither does a ratio measured on a few blades. The
  design run has to be the whole fan, or a set-up that behaves like one; this is row S11 of the proposed
  ADR-0015, still open.
- **Cost:** 7.1 hours for two cycles, with two or three runs sharing the machine. 30 % of the second
  cycle's steps stopped at the 60-iteration cap.

## Result: three blades with a 1.5 mm gap between their faces (2026-12-21)

**Question.** What does a gap between the faces of overlapping neighbours cost? Three blades at 12° as
before, but each 1.5 mm clear of the next instead of touching (`g_blade/inc_gap3_p12_g1.5`; 829,959 cells,
0.5 mm cells inside the gaps, so three cells across each). No prediction was written before the run.

| Second cycle | Faces touching | 1.5 mm between faces |
|---|---|---|
| Peak force across the face | 60.5 mN | 61.4 mN |
| Forward push | 7.81 mN | 7.94 mN |
| Power into the air | 36.8 mW | 37.1 mW |

- **No difference that the simulation can resolve:** 1–2 %, inside the 5 % mesh error.
- **This is not a finding that a 1.5 mm gap is free.** Three cells across a gap is too few to carry the
  flow through it properly, and a coarse mesh tends to choke a thin passage, which would hide a leak. The
  review's hand calculation says a gap must be held under about 0.3 mm to leak under 1 %; this run neither
  confirms nor refutes that. The operator's caution of 2026-12-21 stands: gaps are treated as bad, and the
  fan is to open with none.
- What it does show is a limit of the tool: at an affordable mesh the simulation is blind to millimetre
  gaps between faces. Pricing one would need a much finer mesh in the gap (the run already cost 12 hours)
  or a measurement on printed blades, which is cheaper.

## Twelve blades stacked: the prediction (written 2026-12-21 before the run was started)

Twelve flat blades stacked at 12° (a 132° spread, close to the whole flat fan), same recipe and motion,
run `g_blade/inc_stack12_p12_h2.0`. **Prediction:** the push per blade keeps rising but by less than from
three to six: between 3.6 and 4.2 mN per blade (43 to 50 mN in all), and 0.29 to 0.33 mN of push per mW.
If it lands above that range the edge effect is stronger than thought and only a whole fan can be the
design run; if the rise has stopped (under 3.5 mN per blade), about six blades would do.

## Result: twelve blades stacked (2026-12-22)

Run `g_blade/inc_stack12_p12_h2.0`: 834,134 cells, two down-and-ups, 12.6 hours on one core with other
runs sharing the machine. 34 % of the second down-and-up's steps stopped at the 60-iteration cap.

| Second down-and-up | One | Three | Six | Twelve |
|---|---|---|---|---|
| Area seen from the front | 69.4 cm² | 171.1 | 323.7 | 628.8 |
| Forward push | 2.10 mN | 7.81 | 20.06 | 41.29 |
| Power into the air | 11.4 mW | 36.8 | 75.5 | 111.8 |
| Forward push per blade | 2.10 mN | 2.60 | 3.34 | 3.44 |
| Forward push per unit of area | 0.030 mN/cm² | 0.046 | 0.062 | 0.066 |
| Power per blade | 11.4 mW | 12.3 | 12.6 | 9.3 |
| Forward push per unit of power | 0.184 mN/mW | 0.212 | 0.266 | 0.369 |

**Against the prediction** (3.6 to 4.2 mN per blade; 0.29 to 0.33 mN per mW): the push per blade came in
**below** the range, at 3.44, and the push per unit of power **above** it, at 0.369. Both misses have the
same cause, which the prediction left out:

- **The push per blade and per unit of area has levelled off** between six and twelve blades (3.34 to
  3.44). The gain from neighbours is mostly had by six.
- **The effort per blade fell,** from 12.6 to 9.3 mW. At a 132° spread the outer blades point far off the
  centre line and so lie nearly along the axis the fan turns about; they sweep through little air and
  cost little. That is geometry of the spread, not a further gain from neighbours.
- So by the rule written beforehand ("under 3.5 mN per blade, about six blades would do"), six blades
  stand for the *push per blade* of a fan. They do not stand for its *effort*, which depends on how wide
  the whole fan is spread. A design's effort has to come from a run of the whole spread.
- With the turning point below the pin (which is how a hand swings) the outer blades travel more, so this
  effect is probably smaller there. Not run.

## Checks on trust, started 2026-12-21 evening: predictions (written before the runs)

The operator asked what should be double-checked, and pointed out that the pace of swinging cannot be a
fixed input: "swing rate per second is not really something we can establish or use as an assumption ...
since that changes depending on amount of blades, shape/design, weights, sizes".

1. **Three stacked blades with every step converged** (`inc_stack3_p12_i150`, the cap raised from 60 to
   150 inner iterations). *Prediction:* within 1 % of the earlier run (60.5 mN, 7.81 mN, 36.8 mW), as the
   one-blade check found.
2. **One blade at one and a half times the pace** (`inc_h2.0_f3`, three swings a second in place of two,
   same angle, the time step shortened to keep 200 steps per swing). If the flow keeps its pattern when the
   pace changes, forces go with the square of the pace and power with its cube, and then **one run of a
   design gives its result at every pace**, and pace need not be assumed at all. *Prediction:* forward push
   2.25 times the 2.10 mN (4.5 to 5.0 mN) and power 3.375 times the 11.4 mW (36.5 to 40.3 mW). Outside
   those ranges, pace cannot be scaled out and has to be an input.
3. **One blade swung about a point 100 mm below the pin** (`inc_h2.0_pivot100`), roughly where a wrist
   would be if the hand holds the fan at the pin; same angle and pace. The whole blade then also travels,
   not only turns. *Prediction from the strip formula:* the peak force across the face rises to 2.2–3.2
   times (the formula gives 2.7); forward push to somewhere between 2 and 3.5 times. This run does not say
   where the real pivot is; it says how much the answer depends on it.

## Result: pace scales out; the turning point does not (2026-12-22)

Checks 2 and 3 of the list above. One flat blade, second down-and-up, same mesh.

| | Baseline (2 a second, about the pin) | 3 a second, about the pin | 2 a second, about a point 100 mm below the pin |
|---|---|---|---|
| Peak force across the face | 17.20 mN | 38.68 mN (**2.249 times**) | 41.45 mN (2.41 times) |
| Forward push | 2.098 mN | 4.734 mN (**2.257 times**) | 4.245 mN (2.02 times) |
| Power into the air | 11.38 mW | 38.39 mW (**3.374 times**) | 42.27 mW (3.71 times) |
| Forward push per unit of power | 0.184 mN/mW | 0.123 | 0.100 |

- **Pace: the prediction held to a third of a percent.** At one and a half times the pace, forces are 2.25
  times and power 3.375 times, which is the square and the cube. So one run of a design gives its forces
  and power at any pace by arithmetic, and **pace need not be assumed**. (Checked on one flat blade, at one
  step up in pace. The push per unit of power falls as pace rises, in exact proportion: it is not a
  property of the shape alone, so designs can only be compared at a stated pace or a stated effort.)
- **The turning point: inside the predicted ranges, and it matters a great deal.** Moving it 100 mm below
  the pin doubles the push and nearly quadruples the power, so the push per unit of power almost halves.
  The strip formula's 2.7 for the peak force was 12 % high. The real turning point (the operator's videos
  show the hand travelling, so it is well below the pin) therefore has to be known before any comparison
  of designs means much. It may also change which shapes are best, which this run cannot say.
- Power for the moved turning point is taken about that point: the solver reports the turning moment about
  the pin, which travels with the blade (read from SU2's source), and the force across the face times
  100 mm is added.

## A build of the solver that uses several processor cores (2026-12-21)

Every run above used a downloaded SU2 program that runs on one core, and (found today) is built for Intel
processors, so this Mac runs it through a translation layer. SU2 v8.0.1 was built from its source for this
Mac in two forms, in `~/su2-local/v8.0.1-mpi/` (outside the repository; the old program is untouched):

- several processes sharing one run (MPI): `mpirun -n N ~/su2-local/v8.0.1-mpi/install-mpi/bin/SU2_CFD case.cfg`
- several threads (OpenMP): `~/su2-local/v8.0.1-mpi/install-omp/bin/SU2_CFD -t N case.cfg`

| Four time steps of the one-blade case | Time | Against the old program |
|---|---|---|
| Old program, one core | 117 s | 1 |
| New, one process | 101 s | 1.15 times faster |
| New, two processes | 62 s | 1.9 |
| New, four processes | 50 s | 2.4 |
| New, five processes | 41 s | 2.85 |

- **Same answers:** forces over the four steps agree with the old program's to one part in 100,000.
- **The timings are pessimistic:** four long runs were holding four of the five fast cores throughout.
  The speed-up on an idle machine was not measured.
- Checked over four time steps only, not a whole run. Restarting from saved files was not tested.
- Building it installed Open MPI and a few supporting packages with Homebrew, listed in
  `~/su2-local/v8.0.1-mpi/build-mpi.log`.

## Result: three stacked blades with every step converged (2026-12-22)

Check 1 of the trust checks. The three-blade stacked run repeated with the cap on inner iterations raised
from 60 to 150 (`g_blade/inc_stack3_p12_i150`). In the first run 22 % of the second down-and-up's steps had
stopped at the cap; in this one none did (163 of 400 steps used more than 60, the most 141).

**Prediction:** within 1 %. **Result: the two runs agree to better than one part in a million** on the
force and on the turning moment at every step of the second down-and-up (peak 60.52 mN, forward push
7.813 mN in both). The steps that had stopped at the cap were already as good as converged. So the
several-blade results above do not owe anything to unfinished steps, on this mesh. It does not test the
mesh itself: that check was made on one blade only.

## Correction: a one-step slip in the timing of every analysis above (found 2026-12-22)

Every power figure in this file, and the plate check's two coefficients, were worked out taking row k of
the solver's history to be at time (k + 1) time steps. SU2 places the mesh for step k at k time steps
(its source, `CVolumetricMovement::Rigid_Pitching`: `time_new = iter * deltaT`; confirmed on a real run by
the wall's position in a saved surface file). Found while the simulation module was being written under
ADR-0015, whose tests now hold the corrected convention.

| What | As written above | Corrected |
|---|---|---|
| Peak force, forward push over a down-and-up | | Unchanged (under 0.1 %) |
| Power, one flat blade | 11.38 mW | 11.24 mW (−1.3 %) |
| Power, at three a second | 38.39 mW | 37.91 mW; the ratio to two a second is still 3.374 |
| Power, turning point 100 mm below the pin | 42.27 mW | 41.80 mW; 3.72 times the baseline, not 3.71 |
| Bent tip, push by stroke | 3.91 and −0.06 mN | 3.90 and −0.06 mN |
| Plate at KC 10, fine mesh: drag and added mass | 4.66 and 1.85 | 4.63 and 2.19, taking the second cycle onwards (published: 4.61, and 2.08 to 2.25) |

- No conclusion changes. Every comparison in this file is between runs analysed the same way, so ratios
  move by a small fraction of a percent.
- The plate check comes out **closer** to the experiment: the added-mass coefficient, which had looked
  about 15 % low, is inside the published range.
- The other power figures above (three, six and twelve blades and the rest) carry the same slip of about
  1 % and have not been recomputed one by one.
- ADR-0015's Evidence section quotes some of the uncorrected figures. It is accepted and its body is not
  edited; this section and `docs/phase_logs/v2_solver_spike.md` are the record of the difference.

## Still to do

1. Three full cycles of the corrected case: done; see "Result: three cycles".
2. Per-step convergence: more inner iterations or a different CFL, and whether the force history (the
   force across the face and the force along the blade) changes when the residual target is met.
3. A finer mesh of the same case, to see how much the result depends on resolution.
4. The incompressible solver (`INC_NAVIER_STOKES`) on the same mesh and motion, compared with the result
   above.
5. A known-answer check against published oscillating-plate drag at this Keulegan–Carpenter number (the
   ratio of how far the blade travels to how wide it is).
6. Velocity output ahead of the tip, in the forward direction (ADR-0014 row B2). How far ahead and over
   how large a zone is open (row B6). The current domain ends 0.15 m past the tip, so it cannot hold a
   target zone; note what a larger domain needs.
7. ~~The same corrected case on blade 00 in both orientations, to compare with the physical flip test
   (evening test T6).~~ Dropped on 2026-12-20 by the operator, with fan 00 as a whole: "yes drop fan 00
   if you dont belive it adds enough value, and update the roadmap and spike".
8. More than one blade, since the along-blade force of an isolated blade cannot simply be multiplied.
9. Revisit the go/no-go criteria below against wind forward, once rows B5 and B6 are decided.
10. When the spike is concluded, record the result in a phase log under `docs/phase_logs/` (`CLAUDE.md`
    §7.5).

## Go / no-go

**Claude's reading, 2026-12-20: go for forces and effort; not yet shown for wind at a distance.** The
decision itself is the simulation ADR's, which the operator accepts or rejects.

Against the criteria written before the three-cycle run:

| Criterion | Result |
|---|---|
| Cycles repeat | Yes: 0.1 % in peak force from the second cycle |
| A flat blade's force across the face averages to about zero | Yes: −0.04 mN against a 17 mN peak |
| Force in step with speed, within 2× of the strip estimate or published data | Yes: effective C_d 2.6 against 3.5 to 5 for 2D plates; plate check drag 6–13 % above experiment |
| Does not move when the per-step target is tightened | Yes on the first mesh. Half the time step: no change. Finer mesh: 5 %, with the per-step target not met (being rerun) |
| Converges per step in under a few hours per design | Yes for forces: about an hour for one blade |
| Depends on shape more than on solver settings | Not tested: only flat shapes have been run |

**Weak points, and what each needs:**

1. **Wind forward is the objective, and air speed at a distance is costly.** Forces and power come out of
   two cycles. Air speed 80 mm ahead of one blade needs about ten, and further out is still rising then
   (see "Air speed ahead of one blade, as the cycles go by"). The objective ADR has to choose between push
   on the blades and air speed in a zone knowing this.
2. **The plate check's added-mass coefficient was 20–40 % low on the coarse mesh.** On a finer mesh both
   coefficients are within about one standard error of the experiment, so the gap was mostly resolution.
   The package's known-answer test should use the fine mesh.
3. **The compressible set-up that V1 and the first half of this spike used is wrong for this flow** by a
   factor of several. Settled: the incompressible set-up replaces it.
4. **One blade is not a fan** (point 2 above): the simulation has to hold several blades.
5. **The first comparison with printed blades (2026-12-21) agrees in part.** One blade against three, and
   opening wider, agree in direction. Tape made a quarter's difference on three real blades where the
   simulation's rigid blades show none: the simulation leaves out blades bending or shifting apart
   (`docs/phase_logs/v2_w0_ground_truth.md`, section 6). A rigid-blade simulation cannot be trusted on
   seams until bending is in it or shown not to matter (the bend check, `docs/backlog.md` section 2).
6. **The finer mesh moves the peak force and the power by 5 %.** A third cycle of the finer-mesh run with
   the per-step target met (median 58 inner iterations, cap of 150 not reached) gives 16.47 mN and
   10.84 mW against 16.41 and 10.84 before, so the 5 % is the mesh and not the convergence. Acceptable for
   comparing shapes if every shape is meshed the same way; to be stated in the simulation ADR.

(Blade 00 in both orientations was on this list; fan 00 was dropped from the plan on 2026-12-20.)

The criteria, as written before the three-cycle run:

**Go** if cycles repeat, the flat blade's signed mean is near zero, the force is drag-phased with a
magnitude within about 2× of the strip estimate or of published data, and the result does not move when
the per-step convergence target is tightened. **No-go** if the solver cannot be converged per step at a
cost under a few hours per design, or the force history depends on solver settings more than on shape.
