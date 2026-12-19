# Roadmap — the stages of work (PROPOSED)

**Status: proposed by Claude on 2026-12-19. Not in force.** ADR-0013 (decision 15) calls for a roadmap
that takes effect when the operator accepts it in words. Until then the "Order of work" section of
[`direction.md`](direction.md) stands. On acceptance this file becomes `docs/roadmap.md`, the documents
that say the roadmap does not exist are updated, and `V2_plan.md` and `V2_backlog.md` move to
`docs/archive/`.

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
| 1 | Facts | **In progress** |
| 2 | First decisions | Waits on stage 1 |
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
| Evening tests T1–T9 (`spikes/2026-12-evening-facts/`): the real stroke, up against down, what the meter measures, inertia by pendulum, what weight costs, whether fan 00's shape does anything, sealing against locking, the blades themselves, where the air goes | Operator | Objective and measurement ADRs (rows B3, B6, B7) |
| Tail test: the flat fan with the 22 mm tapered tail (`spikes/2026-12-tail-test/`) | Operator | Architecture ADR (row A3) |
| Print coupon C1: does a flexible lip print and stay attached (`spikes/2026-12-print-coupons/`). Then C2–C5 as C1 allows | Operator prints; Claude builds the files | Architecture ADR (rows D1, D5) |
| Solver spike to a go or no-go (`spikes/2026-12-solver-go-no-go/`): per-step convergence, an incompressible solver, a known-answer check, the air speed forward of the tip, fan 00 in both orientations | Claude | Simulation ADR (row E6) |
| Tip-deflection test (clamp the hub, hang a known weight) on printed blades at two infills, and a thickness series. From the backlog, section 3 | Operator; Claude writes the protocol | TO formulation ADR (row C4) |

**Ends when** each item has a recorded result, or a recorded reason it was dropped.

**Can run in parallel:** all of it. The operator's tests and prints do not wait on the spike, and the
spike does not wait on them.

## Stage 2 — First decisions

**Purpose:** the ADRs that say what the next fan is and how it is judged. Each is written after its
evidence and accepted by the operator before anything depends on it.

| ADR | Decides | Needs from stage 1 |
|---|---|---|
| Objective | How wind forward and effort are scored and combined (rows B3, B5, B6, B7) | T1, T2, T9 |
| Measurement | How printed fans are measured and compared, including against store fans (rows A8, E4); the standing control set | T3, T5, T6 |
| Architecture | Blade count, length, overlap and tip outline; the printed seal, open stop and hold; the grip (rows A3, D1, D2, D4) | Tail test; coupons C1 and those after it; T7, T8 |
| Simulation | Which solver and settings, the blade in its fan, the real pivot, what every run saves (row E6) | The solver spike. If the spike says no-go, this ADR records that and the plan of stage 5 changes |

The objective and measurement ADRs can be written as soon as the evening tests are in. The architecture
ADR waits on the coupons. The three do not wait on each other.

**Ends when** the objective, measurement and architecture ADRs are accepted.

## Stage 3 — The first fan of the new design

**Purpose:** one printed, hand-tested fan built under the architecture ADR, before any optimization. It is
the proof that the seal, stop, hold and grip work as a whole fan, and it becomes the baseline every later
design is compared with (`CLAUDE.md` §7.4, items 3 and 4).

- New geometry code under the architecture ADR, with tests (`CLAUDE.md` §5), and the print path extended
  for it (the two frozen print modules are unfrozen under that ADR).
- The fan printed, weighed and measured by the measurement ADR, against fan 00, the flat control and the
  store fans.
- The whole-fan print coupon (C6) is this fan.

**Ends when** the fan folds, opens to its stop with no gaps, holds, is comfortable, is under the weight
cap (row A4), and its measurements are recorded. If it cannot be made to seal by printing alone, row A1's
fallback is taken up as a decision of the operator's.

## Stage 4 — A simulator and a structural model that match printed fans

**Purpose:** earn the right to optimize in simulation (row E5). Runs alongside stage 3 where it can.

- The simulation set-up written into the package under the simulation ADR, with known-answer tests
  (`CLAUDE.md` §5.5).
- A small set of printed fans that differ on purpose (at least the stage 3 fan, the flat control, fan 00
  and one or two contrasts chosen for the purpose), measured by the measurement ADR and simulated. Under
  the working assumption E3 these fans are also the first step of optimization on printed fans.
- The bend check (backlog, section 2): does bending under the air load change the ranking?
- **TO formulation ADR:** what the structure step varies, its target (row C1), its limits (row C3, C4),
  the element and material model, calibrated with the stage 1 tip-deflection data. The frozen structural
  solver is replaced or re-scoped under it.

**Ends when** the simulation reproduces the measured differences between the printed fans, to a tolerance
the simulation ADR sets beforehand, and the structural model reproduces the measured deflections. If the
simulation cannot be made to match, optimization continues on printed fans only, and the roadmap is
revised with the operator.

## Stage 5 — Optimization

**Purpose:** the aim itself (rows B1, B4, C1, E2): shape for wind, structure for least swing inertia and
held weight, by ML, in tandem where that pays.

- **Optimization ADR:** the description of a blade (buildable by construction first), the optimizer, the
  learned stand-ins, how shape and structure are coupled (alternating first, joint later), and how data
  is generated (backlog, sections 4 and 5).
- The search itself, with physics re-checking every candidate and printed checkpoints along the way, so
  that the current best always exists as a printed, hand-tested fan.
- A second step of design freedom (free-form shapes), seeded from the first's best and required to beat
  it, only once the first has delivered.

**Ends when** a design beats the stage 3 baseline on the objective, in measurement and not only in
simulation.

## Stage 6 — Verify, print, compare

The best designs re-checked at full fidelity, printed, and measured against the baseline, the controls
and the store fans. **Ends when** the operator judges the fan against row A7: "at least as good as a
store bought fan".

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
