# ADR-0015 — Simulation: an incompressible flow solver, checked against known answers, run on blades in their fan

**Status:** Proposed (2026-12-21; revised 2026-12-22). Not accepted. The operator read the first text and
said "otherwise im ok with the ADR", after asking whether "one swing" should mean one stroke. The text was
then changed (the units of the Terms section, results per stroke in S21, and S19), so under `CLAUDE.md`
§7.2 it is not accepted until the operator says so of this text. Rows S13a and S14 were added or rewritten on 2026-12-22 from the spike's pace and
turning-point checks.
**Supersedes:** none. (ADR-0006, an earlier proposal on the same subject, was rejected on 2026-12-18 "in
favour of the simulation ADR to come"; this is that ADR.)
**Related:** `docs/direction.md` rows E1, E3, E5, E6, B2, B5, B6, B7, C3;
`docs/phase_logs/v2_solver_spike.md` (the spike's summary) and `spikes/2026-12-solver-go-no-go/README.md`
(its numbers and scripts); `docs/phase_logs/v2_w0_ground_truth.md` section 6 (the first comparison with
printed blades); `docs/research/architecture_review_2026-12-18/README.md` (Finding 1: what was wrong with
the V1 simulation); `docs/backlog.md` section 2; `CLAUDE.md` §5.5 and §7.4.

## Context

The fan is to be designed by optimization, and an optimizer needs a way to score a shape without printing
it. That is the simulation: a program that moves a virtual blade through virtual air and reports the
forces and the air's motion.

The V1 simulation is not trusted (row E1, Decided). The review of 2026-12-18 found it ran with a wrong
reference state for the air, that its solver stopped each step at its minimum number of iterations, and
that it was never compared with a known answer or a printed fan. About 2,000 passing tests did not catch
this (`CLAUDE.md` §5.5).

The solver spike (roadmap stage 1) asked whether the same solver, SU2, can be set up so that its numbers
can be trusted, at a cost that allows many designs. This ADR turns what the spike found into decisions.
It decides **how a simulation is run and checked**. It does not decide what is optimized, what the blade
looks like, or whether the simulator is good enough to rank designs: those belong to the objective ADR,
the architecture ADR and stage 4 of the roadmap.

**Terms used below.**

- *Incompressible:* the air is treated as something that cannot be squeezed, which is true to about one
  part in 100,000 at the speeds of a hand fan (about 2 m/s at the tip).
- *Time step:* the simulation advances in small jumps of time. *Inner iterations* are the repeated
  corrections the solver makes inside each jump until the equations balance. *Converged* means they do
  balance, to a stated tolerance. A step that stops before that carries an error into every later step.
- *Mesh:* the air around the blade is cut into small cells (here four-sided pyramids, tetrahedra); the
  equations are solved cell by cell. Smaller cells cost more and are more accurate.
- *Known-answer test:* running the simulation on a case whose result has been measured in a laboratory
  and published, and requiring agreement.
- *Stroke:* one movement of the fan in one direction, either down or up.
- *A down-and-up:* one down stroke followed by one up stroke, back to where it started.
- *Swing cycle* is the operator's term: "multiple, continuous, up and down swinging over some length of
  time" (2026-12-21). The fan is judged over a swing cycle (row B1).
- "Swing" is not used as a unit in this ADR, because it can be read as one stroke or as a down-and-up
  (the operator raised this on 2026-12-22). The spike's own notes say "cycle" for a down-and-up, following
  the solver's usage.

## Decision

Each row is marked as ADR-0014's rows are. **Decided** rows become decisions when the operator accepts
this ADR. **Working assumption** and **Open** rows are not decisions even then, and nothing may be built
on them as if they were (`CLAUDE.md` §7.2).

### The solver and its settings

| Row | Decision | State if accepted |
|---|---|---|
| S1 | The flow is computed with **SU2's incompressible solver**, with the density of air fixed at 1.177 kg/m³ and its viscosity at 1.846 × 10⁻⁵ Pa·s (air at about 27 °C). The compressible solver that V1 used is not used | Decided |
| S2 | **Forces come out in newtons and turning moments in newton-metres,** by running the solver with reference values of one. No result is stored as a bare coefficient | Decided |
| S3 | **Every time step is checked for convergence on pressure,** the quantity that showed the fault in V1: the pressure residual must fall by three orders of magnitude within the step. A run records, for every step, how many inner iterations it used. The cap on inner iterations is set high enough for steps to get there (150 in the spike's converged rerun; the spike's other runs used 60, which left a quarter to a half of their steps short, and the converged rerun showed that this had changed their results by under 1 %). A run in which more than 5 % of steps stop at the cap, or in which the typical step stops at the minimum, **is marked failed and its numbers are not used** | Decided |
| S4 | **The time step is 1/200 of a down-and-up** (1/100 of a stroke). (The spike found no change at 1/400.) | Decided |
| S5 | **No turbulence model is used** (the flow is computed directly, as "laminar"). The spike's plate check agreed with experiment without one, at a similar flow regime | Working assumption. Confirmed or changed by the comparison with printed fans (stage 4) |
| S6 | **Results are taken from the second down-and-up onwards.** The first starts from still air and differs (forward push 20 % higher in the spike). This fits row B1: the fan is judged over continuous swinging, not one stroke | Decided |

### The mesh

| Row | Decision | State if accepted |
|---|---|---|
| S7 | **One mesh recipe is used for every shape that is compared with another:** the same cell size at the blade surface, the same growth away from it, the same outer boundary. Shapes meshed by different recipes are not compared | Decided |
| S8 | **The recipe's error is measured and stated,** by re-running at least one shape on a mesh with cells about 40 % smaller. In the spike that changed the forces and power by about 5 %. **Two designs whose results differ by less than the measured mesh error are reported as not told apart** | Decided |
| S9 | The starting recipe is the spike's: 2 mm cells at the blade, an outer sphere of 1.2 m radius | Working assumption. Re-measured when the blade architecture is known, because thin gaps and curved faces need their own check |

### What is simulated

| Row | Decision | State if accepted |
|---|---|---|
| S10 | **A blade is never simulated alone to judge a design.** A blade among neighbours moves about 50 % more air per unit of area than a blade alone, so a single blade does not stand in for a fan | Decided |
| S11 | Whether the design run is the whole fan, or a few blades standing for it | Open. See "Open" |
| S12 | **Simulation is 3D.** A 2D run is used only as a solver check against a published experiment and is labelled as such. (The operator, 2026-12-19: "we dont want to rely on data built in 2D".) | Decided |
| S13 | The blade is swung as a rigid body about one axis, with the axis position, the swing angle and the pace given as inputs to every run and stored with its result | Decided |
| S13a | **Pace is not assumed.** Forces go with the square of the pace and power with its cube (the spike: 2.25 and 3.37 times at one and a half times the pace, as predicted), so a design is run at one pace and its forces and power are worked out for any other. Designs are therefore compared at a stated effort or a stated pace, never by a bare ratio of push to power, which changes with pace. Which of the two is the objective ADR's choice (row B5). (The operator, 2026-12-21: "swing rate per second is not really something we can establish or use as an assumption".) | Decided |
| S14 | Where the turning axis is on a real arm, the real swing angle, and whether the down stroke is faster than the up stroke. **These cannot be scaled out:** moving the axis 100 mm below the pin doubled the push and nearly quadrupled the power in the spike. The operator's first videos show the hand travelling, so the axis is well below the pin; they do not give its position or the angle | Open (rows B3 and B7; waits on a side-on video, evening test T1). Until it is known, runs are made at more than one axis position and reported as such |
| S15 | **The simulated blades are rigid and stay exactly where they are placed.** So the simulation is **not used to judge whether seams stay closed or whether blades hold their spread**: on 2026-12-21, tape on three printed blades was worth about a quarter of the wind reading, and the simulation showed no difference. Those are judged on printed parts. Nor is it used to price a gap of a millimetre or two between faces: a run with 1.5 mm gaps showed no difference from closed faces, on a mesh too coarse in the gap to be believed | Decided (as a limit on use) |
| S16 | Whether bending has to be added to the simulation | Open. See "Open" |

### Checks the simulation carries (`CLAUDE.md` §5.5)

| Row | Decision | State if accepted |
|---|---|---|
| S17 | **A published experiment is reproduced by a test that stays in the project:** a flat plate oscillating in still fluid (Keulegan and Carpenter, 1958), on the spike's fine mesh. The test fails if the drag coefficient is more than 15 % from the published value or the added-mass coefficient more than 25 % | Decided. The tolerances are the spike's fine-mesh result (1 % and about 15 % off) with room for the run-to-run scatter it measured |
| S18 | Further tests that stay: the fluid's density is air's; a flat blade swung evenly both ways gives a force across its face that averages to zero; successive down-and-ups repeat; every result carries units | Decided |
| S19 | **Until the simulation has reproduced measured differences between printed fans, it may be used to explore, and nothing is built on it.** In full: (a) shapes may be simulated in numbers, and an optimizer may be run on the simulation, as a spike; (b) the result of any such run is a list of **candidates to print and measure**, never a fan design, a locked value or a ranking that later work relies on; (c) the first thing done with it is to print a few shapes that the simulation puts far apart and measure them, which is the check itself. Once that check passes, the simulation may rank designs. This settles rows E3 and E5 of ADR-0014, which were working assumptions chosen by Claude and said to be "settled in the simulation and optimization ADRs": E5 had read "no optimization campaign runs on a simulator that has not reproduced measured differences". The operator, 2026-12-22: "im ok with a spike to test the rule, I will let you consider if the rule should ammended... which would move us forward the best way?" | Decided |

### What every run saves

| Row | Decision | State if accepted |
|---|---|---|
| S20 | Every run saves: the force and the turning moment at every time step; the pressure on the blade surface at intervals; the geometry and the mesh's size and quality; the full solver settings; the convergence record of S3; and the time it took. Single summary numbers alone are not enough (the V1 campaign kept only those) | Decided |
| S21 | From those, three numbers are computed for every run in the same way: the peak force across the blade's face, the average forward push on the blade, and the average power the hand puts into the air. **Each is reported for the down stroke and for the up stroke separately, and for the two together,** so that a shape that works harder on one stroke can be seen and so that effort can later be weighted by direction (row B3) | Decided |
| S22 | How "wind forward" is scored for the objective: by the forward push, or by the air's speed in a zone ahead of the fan | Open (objective ADR, rows B5 and B6). The cost of each is in "Evidence" |

### Where it runs and where the code goes

| Row | Decision | State if accepted |
|---|---|---|
| S23 | The flow solver runs on ordinary processors, one design per process, several designs side by side. A graphics-card solver is used only if it passes the same checks (S17, S18) | Decided |
| S24 | The code is new, in `src/fanopt/cfd/`, with its solver settings as a template under `configs/su2/` (`CLAUDE.md` §4.2) and tests for every row marked Decided above. Nothing is brought back from the V1 simulation code at `v1-final` | Decided |

## Evidence

All of it is recorded in `spikes/2026-12-solver-go-no-go/README.md`; the summary is
`docs/phase_logs/v2_solver_spike.md`.

| Claim | Kind | Where |
|---|---|---|
| The compressible set-up over-states forces several times over, and its convergence check (on density) hid unsolved steps (S1, S3) | Simulation, two solvers on one mesh: 47.4 mN against 8.1 mN | Spike README, "the two solver set-ups disagree" |
| The incompressible set-up reproduces a published plate experiment: drag 4.66 against 4.61, added mass 1.85 against 2.08–2.25 on the fine mesh (S1, S17) | Simulation against a published **measurement** | Spike README, plate reruns |
| Halving the time step changes the result by 0.1 % (S4) | Simulation | Spike README, "mesh, time step" |
| A mesh with three times the cells, every step converged, changes forces and power by about 5 % (S8) | Simulation | Same |
| Three blades give 3.76 times the forward push of one (S10) | Simulation; and a hand **measurement** in the same direction: three taped blades read 2.6 m/s against 0.4 m/s for one | Spike README; ground-truth log section 6 |
| The first down-and-up differs from the later ones (S6) | Simulation, twelve in a row | Spike README, air speed ahead of the tip, by cycle |
| Forces go with the square of the pace and power with its cube (S13a) | Simulation, one flat blade at two paces: 2.249, 2.257 and 3.374 times against 2.25, 2.25 and 3.375 predicted | Spike README, "pace scales out" |
| The turning axis changes the result several times over (S14) | Simulation, one flat blade, axis at the pin and 100 mm below it | Same |
| Tape matters on real blades and not in the simulation (S15) | **Measurement**, hand-swung, at least two readings per case | Ground-truth log section 6 |
| A shape that is not flat gives a clearly different result, larger than the mesh error: with the last 70 mm of the blade tilted 20°, one stroke gives 3.91 mN of forward push and the return stroke −0.06 mN, where the flat blade gives 2.10 on each; push and power over a down-and-up both fall 8–9 % (S8) | Simulation, one shape | Spike README, "A blade with a bent tip" |
| Cost of one design: about 1 hour for one blade (187,000 cells, two down-and-ups) with the machine to itself; six blades (480,000 cells) 7.1 hours with two or three runs sharing the machine | Simulation timing on a MacBook Pro M3. Rough: runs shared the machine | Spike README |
| No turbulence model is needed (S5) | **Argument,** supported by the plate check only | Confirmed or refuted by stage 4 |
| Rigid blades are adequate for wind and effort (S16) | **Argument.** Hand estimates put elastic bending under the air load at a fraction of a millimetre | Confirmed or refuted by the bend check and by the pencil-line test (ground-truth log section 6) |

## Alternatives considered

- **Keep V1's compressible set-up and tighten it.** Converging it properly halves its error and it is
  still several times off and slower. Not chosen.
- **A different flow solver (OpenFOAM, a lattice-Boltzmann or a graphics-card solver).** Not tested. SU2
  passed the checks and is already installed; another solver would have to pass S17 and S18 first. Left
  open under S23.
- **A formula in place of a flow solver** (drag on strips of the blade). It gives the peak force within a
  factor of about 2.6 for a single flat blade and knows nothing of neighbours, gaps or the air stream. Not
  usable to tell designs apart.
- **2D simulation for design.** Ruled out by the operator (S12).
- **No simulation: optimize on printed fans only.** Row E3 already starts on printed fans. A print costs
  hours and filament for one design; the simulation is what makes hundreds of designs possible, if it
  passes stage 4.

## Consequences

- **Code:** a new simulation module in `src/fanopt/cfd/` (settings renderer, runner, results reader, the
  three numbers of S21), a settings template in `configs/su2/`, and the tests of S3, S17 and S18. Written
  after this ADR is accepted, under `CLAUDE.md` §5.
- **Tests:** no existing test changes. All tests are new and name this ADR and their row (`CLAUDE.md`
  §5.4 point 9). The plate test takes about an hour to run, so it is marked slow and run on request and
  before any campaign, not on every pull request; a short version (fewer down-and-ups, looser tolerance) runs on
  every pull request only if SU2 can be installed in the automated run, which has not been tried.
- **Documents:** `docs/direction.md` row E6 is split so that the simulation part cites this ADR;
  `docs/adr/README.md` lists it.
- **Rules:** `CLAUDE.md` §7.4 item 6 and §9 are reworded to match S19 in the change that records
  acceptance, and `docs/direction.md` rows E3 and E5 cite S19.
- **Not affected:** the blade's design, the objective, the optimizer, print files.

## Open

| What | What settles it |
|---|---|
| **S11, whole fan or a few blades.** A few blades cost hours each on a laptop; a whole fan of twelve would cost about a day (an estimate from the six-blade run's pace, not a measurement). The spike compared one, three and six stacked blades of the same flat design: forward push per blade is 2.10, 2.60 and 3.34 mN, and push per unit of effort 0.184, 0.212 and 0.266 mN/mW. A twelve-blade run then gave 3.44 mN per blade: the push per blade levels off by about six. The effort per blade does not (12.6 mW in six, 9.3 mW in twelve), because the outer blades of a wide spread lie along the turning axis and move little air. So a few blades give neither the push nor the effort of a fan, and about six give the push but not the effort. This leans towards the whole spread as the design run | A whole-fan run of one design against the few-blade run of the same design, once the architecture ADR says what the fan is |
| **S14, the real stroke and pivot** | Evening test T1 (the operator's video), then the objective ADR |
| **S16, bending.** The hand estimates say elastic bending is small and alike between neighbours, and that the tape result is more likely blades moving about the pin | The pencil-line test; the tip-deflection strips (stiffness); then, if needed, the bend check of `docs/backlog.md` section 2 |
| **S22, push or air speed.** Forces and power settle in two down-and-ups. Air speed 80 mm ahead of one blade takes about ten, and further out is not settled by then, so an objective counted as air speed at a distance costs several times more per design | The objective ADR, with evening tests T1 and T9 |
| **S5, turbulence model** | Stage 4 |
| **S9, the mesh recipe for the real blade** | Re-measured on the first blade of the new architecture |
| **Whether SU2 can be installed in the automated run** for a short plate test | Trying it, when the module is written |
