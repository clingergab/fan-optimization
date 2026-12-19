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
7. The same corrected case on blade 00 in both orientations, to compare with the physical flip test
   (evening test T6).
8. More than one blade, since the along-blade force of an isolated blade cannot simply be multiplied.
9. Revisit the go/no-go criteria below against wind forward, once rows B5 and B6 are decided.
10. When the spike is concluded, record the result in a phase log under `docs/phase_logs/` (`CLAUDE.md`
    §7.5).

## Go / no-go

Not declared. The criteria, as written before the three-cycle run:

**Go** if cycles repeat, the flat blade's signed mean is near zero, the force is drag-phased with a
magnitude within about 2× of the strip estimate or of published data, and the result does not move when
the per-step convergence target is tightened. **No-go** if the solver cannot be converged per step at a
cost under a few hours per design, or the force history depends on solver settings more than on shape.
