# Saved SU2 histories used as known answers (ADR-0015 rows S17, S18)

Each file is the unedited `history.csv` of a run made by the solver spike (SU2 8.0.1, the
incompressible set-up of ADR-0015), copied on 2026-12-22 from
`spikes/2026-12-solver-go-no-go/runs/` in the spike's worktree (the run folders are not in the
repository). They are test data: replacing or editing one is a test change (`CLAUDE.md` §5.4).

All four blade runs: 200 steps per down-and-up, swing 39.998183678082775° each way
(`PITCHING_AMPL` as written in each run's `case.cfg`), cap of 60 inner iterations. **They fail row
S3** (39 % to 49 % of steps at the cap), which the spike's README says of its 60-iteration runs and
the tests assert. They are used to check the reader's arithmetic and the physics it should show,
with `numbers_without_convergence_check`; they are not results.

| File | Spike run | What it is |
|---|---|---|
| `flat_blade_pin_2_a_second_history.csv` | `g_blade/inc_h2.0` | One flat blade, axis at the pin, 2 down-and-ups a second, 3 down-and-ups (600 steps) |
| `flat_blade_pin_3_a_second_history.csv` | `g_blade/inc_h2.0_f3` | The same at 3 a second, 2 down-and-ups |
| `flat_blade_axis_100mm_below_pin_history.csv` | `g_blade/inc_h2.0_pivot100` | The same at 2 a second with the axis 100 mm below the pin, 2 down-and-ups |
| `bent_tip_blade_pin_history.csv` | `g_blade/inc_bend20_h2.0` | The last 70 mm of the blade tilted 20°, axis at the pin, 2 a second, 2 down-and-ups |
| `plate_kc10_fine_mesh_history.csv` | `k_plate/kc10_inc_fine_12cyc` | 2D SOLVER CHECK, not design data: the plate of row S17 at KC 10 on the fine mesh, 12 cycles, cap of 80 inner iterations (70 % of steps at the cap: it fails row S3 too) |

## Numbers they must reproduce (second down-and-up, the two strokes together)

| Run | Peak force across the face | Forward push | Power into the air |
|---|---|---|---|
| Flat, pin, 2 a second | 17.20 mN | 2.098 mN | 11.23 mW (spike: 11.38) |
| Flat, pin, 3 a second | 38.68 mN | 4.734 mN | 37.91 mW (spike: 38.39) |
| Flat, axis 100 mm below | 41.47 mN (spike: 41.45) | 4.245 mN | 41.80 mW (spike: 42.27) |
| Bent tip | — | 3.90 mN down stroke, −0.06 mN up stroke, 1.92 mN together; mean sideways Fz −0.43 mN | — |

**Why the powers are 1.1–1.3 % below the spike's.** The spike's reader took row k of the history
as the state at (k + 1) time steps. SU2 8.0.1 places the mesh at `TimeIter * dt` before it solves
the step (`CVolumetricMovement::Rigid_Pitching`), and a real run's surface files show the wall at
theta(k dt) moving at d(theta)/dt(k dt) (`test_runner_smoke.py` checks this whenever SU2 is
installed). `fanopt.cfd.results` uses k. Forces and the forward push over a whole down-and-up do
not depend on this; the power and the split by stroke do, slightly. With (k + 1) this reader gives
the spike's figures exactly (11.377, 38.387, 42.265 mW; bent tip 3.908 and −0.066 mN).

Other properties asserted from these files: the flat blade's force across its face averages to
zero and its two strokes are equal; down-and-ups two and three agree within 1 %; the first
down-and-up's forward push is 21 % above the second's (row S6); the run at 3 a second is the run
at 2 a second scaled by 2.25 (forces) and 3.375 (power) within 0.5 % (row S13a).

## The plate

Published (Keulegan and Carpenter 1958, as quoted in the spike's README): drag coefficient 4.61 at
KC 10.3; added-mass coefficient 2.08 and 2.25 at KC 10.3 and 10.5. From this history, Fourier
averages over cycles 2 to 12: drag 4.63, added mass 2.19. Over cycles 3 to 12: 4.59 and 1.98. The
spike reported 4.66 and 1.85 for cycles 3 to 12, with the same one-step-late clock; with that clock
this fit gives 4.660 and 1.852.
