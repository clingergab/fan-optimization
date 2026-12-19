# Solver go/no-go (review spike S13)

**Question:** can SU2 give a physically believable force history for the flat blade pitching ±40° at
2 Hz in real air, with each time step actually converged and the result in physical units? The answer
decides how much of V2 can be simulation-driven.

**Why:** `docs/research/architecture_review_2026-12-18/README.md`, Finding 1. The V1 settings ran in a
fluid of density 7.9e6 kg/m³, stopped the inner solver at its minimum iteration count on almost every
step, and produced a force that follows the blade's acceleration.

**Status:** in progress. Nothing here changes `src/`, `configs/` or `tests/` (`CLAUDE.md` §7.5).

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

## Still to do

1. Three full cycles of the corrected case: do cycles 2 and 3 repeat, is the force drag-phased, what is
   the cycle-mean signed force for a flat blade (it should be near zero), and what is the mean of |force|.
2. Per-step convergence: more inner iterations or a different CFL, and whether the force history changes
   when the residual target is met.
3. The incompressible solver (`INC_NAVIER_STOKES`) on the same mesh and motion, compared with (1).
4. A known-answer check against published oscillating-plate drag at this Keulegan–Carpenter number.
5. Velocity output where the user would be (the current domain ends 0.15 m past the tip, so it cannot
   hold a target zone; note what a larger domain needs).
6. The same corrected case on blade 00 in both orientations, to compare with the physical flip test.

## Go / no-go

**Go** if cycles repeat, the flat blade's signed mean is near zero, the force is drag-phased with a
magnitude within about 2× of the strip estimate or of published data, and the result does not move when
the per-step convergence target is tightened. **No-go** if the solver cannot be converged per step at a
cost under a few hours per design, or the force history depends on solver settings more than on shape.
