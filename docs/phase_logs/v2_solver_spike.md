# Solver spike — result (December 2026)

The record of `spikes/2026-12-solver-go-no-go/` (`CLAUDE.md` §7.5). The numbers, the cases and the scripts
are in that folder's `README.md`; this page is the summary. Roadmap stage 1; feeds the simulation ADR
(`docs/direction.md` row E6) and the objective ADR (rows B5, B6).

**Question.** Can SU2 on a laptop give a trustworthy force and wind history for a swung fan blade, at a
cost that allows many designs?

**Prediction (written before the first corrected run).** Cycles repeat; a flat blade's force across its
face averages to zero; the force follows speed and is within about 2× of a hand estimate.

## What was found

| Finding | Evidence |
|---|---|
| The compressible set-up used by V1 and by the first half of the spike over-states forces several times over. It watched a quantity (density) that hides unsolved momentum | 3D peak 47.4 mN against 8.1 mN incompressible on the same mesh; converging harder halves it |
| An incompressible set-up reproduces a published oscillating-plate experiment (a solver check in 2D, not design data), and the same case through the solver's 3D code agrees with the 2D run | Drag within 1–13 % of Keulegan and Carpenter (1958) depending on mesh; on the fine mesh drag 4.66 against 4.61 and added mass 1.85 against 2.08–2.25 |
| On the real flat-blade outline the cycles repeat, the force is drag-like, and it is within the 2× criterion | Peak 17 mN, repeating to 0.1 %; effective drag coefficient 2.6 |
| The result does not depend on the time step; it depends on the mesh by about 5 % | Half step: 0.1 %. 543,000 against 187,000 cells: −4.7 %, with every step converged |
| A blade among neighbours pushes about 50 % more air per unit of area than a blade alone, so a single blade cannot stand in for a fan | Three blades: 3.76 times the forward push of one |
| The result per blade keeps rising with the number of blades, so a few blades do not stand for a fan either | Forward push per blade: 2.10 mN alone, 2.60 in three, 3.34 in six, 3.44 in twelve (levelling off by six). Power per blade falls from 12.6 mW in six to 9.3 in twelve, because the outer blades of a wide spread move little air |
| A 1.5 mm gap between the faces of stacked blades makes no difference the simulation can resolve. The mesh in the gap is too coarse for that to mean the gap is free | 7.94 against 7.81 mN |
| Pace scales out: forces go with its square and power with its cube, so pace need not be assumed | One blade at 3 a second against 2: 2.257 and 3.374 times, against 2.25 and 3.375 predicted |
| Where the fan turns about matters several times over | Turning point 100 mm below the pin: 2.0 times the push, 3.7 times the power |
| At the same spread, sealing slots gives more push than leaving them open | 10.16 against 9.03 mN with slots up to 10 mm |
| Forces and power cost about two cycles (about an hour for one blade). Air speed 80 mm ahead costs about ten cycles; further out is not settled by then | Twelve-cycle run with a fine mesh ahead of the tip |
| The simulation tells a different shape apart by far more than its mesh error | A blade with a bent tip: one stroke gives 3.91 mN of forward push and the return stroke −0.06 mN, against 2.10 on each for the flat blade (first written as 1.25 and 2.59, which were halves of the time and not strokes; corrected 2026-12-22) |
| First comparison with printed blades: agrees on one blade against three; disagrees on tape, which is worth a quarter on real blades and nothing on rigid simulated ones | `v2_w0_ground_truth.md`, section 6 |

**Caution (the operator, 2026-12-21).** Spreading three blades wider gave more push even with open slots,
in the simulation and in the measurement. That is an effect of area on a small idealised set-up. It is
treated as an outlier, it is not a finding that gaps are acceptable, and the direction is unchanged: the
fan opens with no gaps.

## Claude's reading of go or no-go

Drafted as a proposal in `docs/adr/0015-simulation.md` (not accepted). **Go for forces and effort; air speed at a distance is possible but costs several times more; seams
cannot be judged with rigid blades.** The decision is the simulation ADR's, which the operator accepts or
rejects. What that ADR has to settle, from this spike: the incompressible set-up and its convergence
monitor; one mesh recipe for every shape; several blades, not one; the fine-mesh plate case as a
known-answer test (`CLAUDE.md` §5.5); and whether bending has to be in the simulation.

## Not done

- One non-flat shape was run (a bent tip). No cup or curve was.
- Twelve stacked flat blades were run, turning about the pin; not about a point below it.
- Fan 00 in both orientations was dropped with fan 00 (`docs/roadmap.md`, 2026-12-20).
- Nothing was compared with a measurement of effort.

## Correction to the figures (2026-12-22)

The spike's analysis took each row of the solver's output one time step late. Forces and forward push are
unaffected; every power figure is about 1 % high (one flat blade: 11.24 mW, not 11.38), and the plate
check's coefficients become 4.63 and 2.19 against the published 4.61 and 2.08–2.25, which is closer than
first reported. No finding above changes. ADR-0015's Evidence section quotes the uncorrected figures; its
body is frozen, and this note is the record of the difference (`CLAUDE.md` §7.2). Details:
`spikes/2026-12-solver-go-no-go/README.md`, "Correction: a one-step slip".
