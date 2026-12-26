# Roadmap — the stages of work

**Status: accepted by the operator on 2026-12-19** ("i accept the roadmap."), after the comments recorded
at the end of this file were taken up. It is the roadmap that ADR-0013 (decision 15) calls for. With its
acceptance `V2_plan.md` and `V2_backlog.md` moved to `docs/archive/`.

**What a roadmap is here.** It gives the order of the work and what has to be true before each stage
starts and ends. It makes no technical decision: those are ADRs (`CLAUDE.md` §7.2), and each stage names
the ADRs it needs. It gives no dates. The only time estimates in the project so far are a review's
(`research/architecture_review_2026-12-18/README.md`, stages R0–R5), and they are not adopted here.

**Sources.** [`direction.md`](direction.md) and ADR-0014 (rows cited as B2, E3 and so on, with their
states); `CLAUDE.md` §7.4 (measurement before change); [`backlog.md`](backlog.md) (ideas each decision
should weigh).

**The rule that shapes the order.** The project's earlier changes of course each came from finding, after
the work was done, that a model had left out what mattered. So every stage ends in something measured or
printed, and no stage builds on a decision whose evidence is not in.

---

## Where we are

| Stage | What | State |
|---|---|---|
| 0 | Clean state | **Done** 2026-12-19 |
| 1 | Facts | **In progress.** Done: the solver spike (`docs/phase_logs/v2_solver_spike.md`), the tail test as far as feel (`docs/phase_logs/v2_w0_ground_truth.md` section 6), a first reading of the stroke (section 7). Dropped: T6 and fan 00. Still to do: the rest of the evening tests, coupons C1 and C2 (files built), the tip-deflection strips. Added by the operator on 2026-12-24 as exploration: the rib fan test and a bending spike (see the entry of that date below) |
| 2 | First decisions | **In progress.** The simulation ADR is accepted (ADR-0015, 2026-12-22). The objective, measurement and architecture ADRs wait on stage 1 |
| 3 | The first fan of the new design | Waits on stage 2 |
| 4 | A simulator and a structural model that match printed fans | Starts in stage 1 (the spike); ends after stage 3 |
| 5 | Optimization | Waits on stages 3 and 4 |
| 6 | Verify, print, compare | Waits on stage 5 |
| Later | Lights, and the other later ideas | After stage 6 |

## Stage 0 — Clean state (done)

V1 retired (ADR-0013); the direction recorded (ADR-0014); the kept code brought to the testing
requirements (row F9): 512 tests, every file above 80 % of lines and branches, checked on every pull
request together with the formatter, lint and type checkers.

## Stage 1 — Facts

**Purpose:** the measurements the first decisions wait on. Each has its prediction written before it is
run, and its result recorded in `docs/phase_logs/`.

| Work | Who | Feeds |
|---|---|---|
| Evening tests T1–T9 (`spikes/2026-12-evening-facts/`): the real stroke, up against down, what the meter measures, inertia by pendulum, what weight costs, sealing against locking, the blades themselves, where the air goes | Operator | Objective and measurement ADRs (rows B3, B6, B7) |
| Tail test: the flat fan with the 22 mm tapered tail (`spikes/2026-12-tail-test/`) | Operator | Architecture ADR (row A3) |
| Print coupon C1: does a flexible lip print and stay attached (`spikes/2026-12-print-coupons/`). Then C2–C5 as C1 allows | Operator prints; Claude builds the files | Architecture ADR (rows D1, D5) |
| Solver spike to a go or no-go (`spikes/2026-12-solver-go-no-go/`): per-step convergence, an incompressible solver, a known-answer check, the air speed forward of the tip | Claude | Simulation ADR (row E6) |
| Tip-deflection test: clamp one end, hang a known weight on the other, measure the drop. Run on a **spare flat blade from the flat build now printing** and on a few plain printed strips at two infills and two or three thicknesses. It measures how stiff the printed plastic is, so that the structural model can be checked against it; it does not judge a design, which is why a simple flat piece is the right subject and the curved V1 blade is not. From the backlog, section 3 | Operator; Claude writes the protocol and the strip files | TO formulation ADR (row C4) |

**Ends when** each item has a recorded result, or a recorded reason it was dropped.

**Can run in parallel:** all of it. The operator's tests and prints do not wait on the spike, and the
spike does not wait on them.

## Stage 2 — First decisions

**Purpose:** the ADRs that say what the next fan is and how it is judged. Each is written after its
evidence and accepted by the operator before anything depends on it.

| ADR | Decides | Needs from stage 1 |
|---|---|---|
| Objective | How wind forward and effort are scored and combined (rows B3, B5, B6, B7) | T1, T2, T9 |
| Measurement | How printed fans are measured and compared, including against store fans (rows A8, E4); the standing control set | T3, T5 |
| Architecture | Blade count, length, overlap and tip outline; the printed seal, open stop and hold; the grip (rows A3, D1, D2, D4) | Tail test; coupons C1 and those after it; T7, T8 |
| Simulation | Which solver and settings, the blade in its fan, the real pivot, what every run saves (row E6) | The solver spike. If the spike says no-go, this ADR records that and the plan of stage 5 changes |

The objective and measurement ADRs can be written as soon as the evening tests are in. The architecture
ADR waits on the coupons. The three do not wait on each other.

**Ends when** the objective, measurement and architecture ADRs are accepted.

## Stage 3 — The first fan of the new design

**Purpose:** one printed, hand-tested fan built under the architecture ADR, before any optimization. It is
the proof that the seal, stop, hold and grip work as a whole fan, and it becomes a baseline every later
design is compared with (`CLAUDE.md` §7.4, items 3 and 4).

**This is not the flat fan now printing.** That fan is the V1 blade made flat, with the tail added: it has
the V1 overlap, so its seams gap and it has no open stop. It is the tail test and the **flat baseline**.
The stage 3 fan is the first one with the new blade layout (new overlap and outline, printed seal, stop
and hold), with a plain shape that no optimizer has touched. It does not exist yet.

- New geometry code under the architecture ADR, with tests (`CLAUDE.md` §5), and the print path extended
  for it (the two frozen print modules are unfrozen under that ADR).
- The fan printed, weighed and measured by the measurement ADR, against the flat control and the store
  fans.
- The whole-fan print coupon (C6) is this fan.

**Ends when** the fan folds, opens to its stop with no gaps, holds, is comfortable, is under the weight
cap (row A4), and its measurements are recorded. If it cannot be made to seal by printing alone, row A1's
fallback is taken up as a decision of the operator's.

## Stage 4 — A simulator and a structural model that match printed fans

**Purpose:** earn the right to optimize in simulation (row E5). Runs alongside stage 3 where it can.

This stage prepares the two tools that stage 5 uses together, and optimizes nothing itself. The flow
simulation is the tool of aerodynamic optimization (AO): it says how much wind a shape makes and what
the air costs in effort. The structural model is the tool of topology optimization (TO): it says whether
a given placement of material is stiff and strong enough. Each has to match printed fans before either
is trusted to rank designs.

- The simulation set-up written into the package under the simulation ADR, with known-answer tests
  (`CLAUDE.md` §5.5).
- A small set of printed fans that differ on purpose (at least the stage 3 fan, the flat control,
  and one or two contrasts of the new design chosen for the purpose), measured by the measurement ADR and simulated. Under
  the working assumption E3 these fans are also the first step of optimization on printed fans.
- The bend check (backlog, section 2): does bending under the air load change the ranking?
- **TO formulation ADR** (the structure side's counterpart of the objective and simulation ADRs, which
  serve AO): what the structure step varies, its target (row C1), its limits (row C3, C4),
  the element and material model, calibrated with the stage 1 tip-deflection data. The frozen structural
  solver is replaced or re-scoped under it.

**Ends when** the simulation reproduces the measured differences between the printed fans, to a tolerance
the simulation ADR sets beforehand, and the structural model reproduces the measured deflections. 
**If the simulation does not match:** first an analysis of why (which measured differences it misses, and
whether the cause is the set-up, the mesh, the motion, bending, or the measurement itself), and an attempt
at a fix. Only if that fails does optimization continue on printed fans only, with the roadmap revised
together with the operator. (The operator, 2026-12-19: "if the simulator fails, we do an analysis first,
see if we can find a solution, only then on failure we continue and revise...")

## Stage 5 — Optimization

**Purpose:** the aim itself (rows B1, B4, C1, E2). **ML does AO and TO together:** AO finds the shape for
wind forward and low effort from the air; TO places the material for least swing inertia and held weight
while keeping the blade stiff enough; and each feeds the other, since the shape sets the loads the
structure carries and the structure sets the weight and the bending the shape lives with. The operator's
ideal is the two in tandem (row E2, Decided); how tightly they are coupled at each step is row E6 (open)
and is settled in the optimization ADR.

- **Optimization ADR:** the description of a blade (buildable by construction first), the optimizer, the
  learned stand-ins, how shape and structure are coupled (alternating first, joint later), and how data
  is generated (backlog, sections 4 and 5).
- The search itself, with physics re-checking every candidate and printed checkpoints along the way, so
  that the current best always exists as a printed, hand-tested fan.
- A second step of design freedom (free-form shapes), seeded from the first's best and required to beat
  it, only once the first has delivered.

**Ends when** a design is better, in measurement and not only in simulation, than all three: the store-
bought fans, the flat baseline fan, and the stage 3 fan. (The operator, 2026-12-19: "optimized design
should be better than both store bought fan and the printed baseline flat fan...")

## Stage 6 — Verify, print, compare

The best designs re-checked at full fidelity, printed, and measured against the baselines, the controls
and the store fans. **Ends when** the operator judges the fan against row A7 ("at least as good as a
store bought fan") and the stage 5 bar above.

## Later

Kept in [`backlog.md`](backlog.md), "Later ideas": lights (the operator, 2026-12-19: "a down the line
priority. we first find optimized designs and optimal fans"); a panel that is stiff on one stroke and
gives on the other; different blades at different positions; pores or slots. The swing rig is deferred
by the operator (row E4) and no stage waits on it.

## Working in parallel

`CLAUDE.md` §7.9 governs sessions working at the same time. The natural splits: in stage 1, the solver
spike against the coupon files and test protocols; in stages 3 and 4, geometry and print path against the
simulation set-up; in stage 5, the flow side against the structure side.

## How this file changes

Only to record what the operator decided or asked for (`CLAUDE.md` §7.3). When a stage ends, its state in
the table is updated with the date and where the evidence is.

## Changes the operator has made since acceptance

**2026-12-20: fan 00 (the printed V1 fan) is dropped from the plan.** It is no longer a fan that new fans
are measured against (stage 3), a fan the simulator is checked against (stage 4), the subject of evening
test T6 (the flip test), or a case in the solver spike (stage 1). The operator: "yes drop fan 00 if you
dont belive it adds enough value, and update the roadmap and spike". Claude's reasons, as put to the
operator: fan 00 has no tail and the flat fan has, so a fair comparison would need the curved fan printed
again with a tail and re-measured; its curve came out of the simulation that is no longer trusted, so it
is an arbitrary shape; it gaps and bends, so a difference from the flat fan could not be put down to its
curve; and stage 4 needs only printed fans that differ on purpose, which the flat fan with taped and
untaped seams, the stage 3 fan and a contrast of the new design supply. Readings already taken on fan 00
stay in the phase logs as a record. Evening tests that use fan 00 only as the fan in hand (the stroke,
the meter, the pendulum) are unchanged.

**2026-12-24: exploration added alongside stage 1.** The operator: "i think all of this should be
documented... maybe ADR or roadmap, direction and so on... i think all of this can be added as on our
current path, even if still exploratory". What is added, set out in ADR-0016 (accepted by the operator on 2026-12-26: "ok i accept the ADR"):

- **The rib fan test** (`spikes/2026-12-rib-fan-test/`): twelve flat printed ribs against twelve turned
  45°, each with glued cloth, measured like the other fans. Operator prints and measures; Claude built the
  files. Feeds the architecture ADR.
- **A bending spike:** prescribed bending in SU2, starting with a go or no-go. Claude. Feeds the open
  question of bending (ADR-0015 row S16).
- **Three measurements of a printed rib** for that spike (tip drop under a weight, a pluck test,
  slow-motion video of a swung rib). Operator, after the rib sets are printed; Claude writes the protocol.

This changes neither the order of the stages nor what ends stage 1: the exploration does not have to
finish for stage 1 to end. The coupons and the rigid-blade line go on as before.

## The operator's comments on the first draft (2026-12-19), verbatim

> for stage 3: you mean the plain fan is the flat 3d printed fan thats currently being printed?
> stage 4: sounds reasonable, but if the simulator fails, we do an analysis first, see if we can find a
> solution, only then on failure we continue and revise...
> stage 1 weight test: do we run this on the currrently printing flat baseline build? i dont think it
> would be usefull to do it on the failing V1 design right? do you mean something else?
> TO is mentioned in stage 4 but AO is not mentioned in any stage? the ML should be doing AO and TO in
> tandum right??
> stage 5: optimized design should be better than both store bought fan and the printed baseline flat
> fan...
> FYI i've been using an anemometer to measure wind m/s or so...

Each is taken up in the stage it concerns. The anemometer is the instrument the measurement ADR starts
from; evening test T3 establishes what it reads and where it has to be held.
