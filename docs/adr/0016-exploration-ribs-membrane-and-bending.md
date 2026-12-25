# ADR-0016 — Exploration alongside the main line: ribs with a membrane, bending in the simulation, free tools only

**Status:** Proposed (2026-12-24). Not accepted: the operator asked for this to be written down
("i think all of this should be documented... maybe ADR or roadmap, direction and so on"), which is a
request for the record and not acceptance of this text.
**Supersedes:** none. It changes no row of ADR-0014 or ADR-0015. Where it touches one, that row is named
and stays as it is.
**Related:** `docs/direction.md` rows A1, D1, D3, D4, D5, E2, E3, E5, E6, C3;
[ADR-0014](0014-direction-baseline.md) rows A1, D1, D3; [ADR-0015](0015-simulation.md) rows S15, S16,
S19; `docs/research/flexible_simulation_survey_2026-12-24/README.md` (the survey of free tools);
`spikes/2026-12-rib-fan-test/README.md` (the rib fan test, with its prediction);
`spikes/2026-12-one-piece-shapes/README.md` (stiff shapes simulated); `docs/backlog.md` (the entries
"Ribs and a membrane, with the ribs' shape optimized" and "The stroke is not one fixed thing");
`docs/roadmap.md` (the entry of 2026-12-24); `CLAUDE.md` §7.4 and §7.5.

## Context

Between 2026-12-23 and 2026-12-24 the operator raised a different kind of fan and asked what the
simulation can and cannot test.

- **A fan of ribs and a membrane.** The operator's thought experiment: "would it be even better and more
  optimal to design a fan more like ordinary folding fans; with ribs and just fabric, basically like a
  store bought fan, but then use AO (and maybe, if there is even use for it, TO) to optimize the shape of
  the ribs to maximize the wind generation...?" With cloth between ribs, a rib may be turned about its
  length, or curved, without opening a gap. The main line of ADR-0014 (row D1, Pending) is rigid printed
  blades, where such a turn would open gaps.
- **The store fans do well.** The large store fan, which is ribs and cloth, read 4.8 m/s in continuous
  swinging against the printed fan's 3.8 m/s (`docs/phase_logs/v2_w0_ground_truth.md` section 9). The two
  differ in length too, so this does not show that cloth is the reason.
- **Materials.** A rib-and-cloth fan uses a non-printed part. ADR-0014 row A1 (Decided) allows one only
  if printing alone cannot give a fan that folds and opens with no gaps, or cannot give an optimized fan.
- **What the simulation cannot do.** It moves a shape that never changes (ADR-0015 row S15, Decided), so
  it says nothing of cloth that bellies or a rib that bends. Whether bending is added is open (row S16).
- **A survey of free tools** was made on 2026-12-24 (the research report named above). Nothing was run
  for it.

## Decision

The rows carry the states of ADR-0014: Decided (the operator's words, quoted), Working assumption
(Claude's choice under the operator's delegation), Pending, Open. If this ADR is accepted, only the rows
marked Decided become decisions.

**Everything in this ADR is exploration.** ADR-0015 row S19 and `CLAUDE.md` §7.4 item 6 apply to all of
it: no fan design, locked value or relied-on ranking comes from a simulation that has not reproduced
measured differences between printed fans.

| Row | What | State |
|---|---|---|
| X1 | **A fan of printed ribs with a membrane between them is explored alongside the main line.** The operator: "im open to testing anything"; and of this and the rows below, "i think all of this can be added as on our current path, even if still exploratory". Row D1 (rigid printed blades, Pending) is not changed and its coupons go on | Decided (as exploration, not as a design) |
| X2 | **The first test is two printed rib sets with glued cloth:** twelve flat ribs against twelve whose slat is turned 45° about its length after the pin (`spikes/2026-12-rib-fan-test/`, files `R1_rib-fan-test_2026-12-24_*`). The operator: "im also open to doing a quick basic print with something like [a turned rib] at say about ~45 degree angle (after the pin) and with glued fabric vs a basic [flat rib] flat with glued fabric". The prediction was written before the files were built | Decided (the test). The rib's dimensions are Claude's choices for a testable part and decide nothing |
| X3 | **Cloth and glue in these tests are a test tool.** Row A1 is not changed by this ADR. The operator's words on it are conditional: "the material rule can change if we change from the current pannel/blade like design to a rib like design"; and earlier, "this kind of design would overrule the rule about only printing material allowed" | Open. Settled with X4, in the architecture ADR |
| X4 | Whether the next fan is rigid blades (D1) or ribs with a membrane, and with it the materials rule | Open (architecture ADR, after the rib fan test and the coupons) |
| X5 | A printed membrane (a thin co-printed flexible film between ribs) would keep a rib fan inside row A1's Tier 2. Whether one can be printed, folds and lasts is not known | Open. A coupon would test it; none is designed |
| X6 | **Simulation tools stay free and open-source.** The operator: "going commercial and/or expensive is not what id like, so if SU2 is the best route then we continue on this route, and if there are ways to improve, im down for it" | Decided |
| X7 | **Bending is explored in the simulation now, as a spike.** The operator: "like if adding 'bending' physics or otherwise (and you think its worth it) then im good with it"; "then add whatever bending spikes or others you think". Rows S15 and S16 of ADR-0015 are not changed: the simulation module on `main` stays rigid, and adding bending to it needs a later ADR that says how it was checked | Decided (that the spike is run) |
| X8 | The first route tried is **prescribed bending in SU2**: the shape is made to bend by an amount taken from a measurement or a beam calculation, in step with the swing, and the flow is solved around it. Its first step is a go or no-go: the same rigid swing run the usual way and through the mesh-movement route must give the same forces. A coupled calculation with other free tools (OpenFOAM, CalculiX, preCICE) is held back as a one-off referee on a single strip | Working assumption (Claude's choice, from the survey; the operator: "i guess im ok with your recommendations"). Changed by the go or no-go |
| X9 | **Cloth that bellies is not simulated.** It is tested on printed fans. The survey found no free tool for it that could be trusted on a laptop without first proving itself on a simpler case | Working assumption (from the survey, which ran nothing). Changed if the bending spike or a coupled run reproduces a filmed strip |
| X10 | **Stiff stand-ins may be simulated for the rib fan and for handedness** (a shape lopsided from left to right against its mirror image), with the prediction written first. Their results are leads, by S19 | Working assumption |
| X11 | If the design moves to ribs and a membrane, the optimizer may be run on printed and measured fans in place of simulation runs, since a rib set costs about 58 g of plastic. Rows E2 and E3 already allow optimization on printed fans; how it would be done is not worked out | Open (optimization ADR; `docs/backlog.md`) |
| X12 | Measurements the bending work needs from a printed rib: the drop of the tip under a known weight; how fast a plucked rib wobbles and dies away, bare and with cloth; slow-motion video of one swung rib from the side | Working assumption (a protocol to be written by Claude; the operator measures, after the rib sets are printed) |

## Evidence

| Claim | Kind | Where |
|---|---|---|
| A rib-and-cloth store fan reads more wind than the printed rigid fan (context for X1) | **Measurement**, hand-swung, one reading per case; the fans differ in length as well | Ground-truth log section 9 |
| A fixed turn of the ribs gives no gain over a whole down-and-up (the prediction of X2) | **Argument**, with stiff simulated shapes behind it: no stiff shape beat the flat fan at equal power | Rib fan test README; one-piece shapes README. Tested by X2 itself |
| SU2 v8.0.1 has no shell or membrane element, and its rigid rotation does not combine with its mesh deformation (X8, X9) | **Argument** from reading its source; not run | The survey, section 1. Tested by the go or no-go of X8 |
| A stiff part in air bends mostly under its own inertia, so its bend can be measured or calculated without the flow (X8) | **Argument** from published work on insect wings, seen partly as abstracts | The survey. Tested by the pluck test and the swung-rib video of X12 |
| Passive flexibility can raise or lower thrust, depending on how much (why X7 is worth doing) | **Argument** from published experiments, mostly in water, none on a hand fan | The survey, section 7. Tested by X2 and, later, by ribs of two stiffnesses |
| No free tool is ready for cloth on a laptop (X9) | **Argument**; the survey ran nothing and could not confirm several tools' availability | The survey, "could not verify" |

Nothing in this ADR rests on a simulation result.

## Alternatives considered

- **Leave bending until the stiff simulation has been checked against printed fans** (the order ADR-0015
  implied). Not chosen: the rib-and-cloth idea puts bending at the centre, and the first step (X8's go
  or no-go) is small.
- **A commercial coupled solver.** Not chosen: the operator does not want one (X6), and it would not
  remove the need to check against printed fans.
- **A coupled free-software chain first.** Not chosen as the first step: it brings a second flow solver
  that would need the known-answer checks of ADR-0015 from the start, and the survey could not confirm
  that the chain runs on this machine.
- **Change the materials rule now.** Not done: the operator's words are conditional on a change of design
  that has not been made, and no rib fan has been measured.
- **Drop the rigid-blade line.** Not done: nothing measured says it is worse, and its coupons are built.

## Consequences

- **Code:** none on `main`. The bending work is a spike (`CLAUDE.md` §7.5) and edits nothing under
  `src/`, `scripts/`, `configs/` or `tests/`.
- **Tests:** none change.
- **Documents:** `docs/direction.md` gains section 4a with these rows; `docs/roadmap.md` gains an entry
  dated 2026-12-24 under the operator's changes, and stage 1's state names the exploration; the index is
  updated. `CLAUDE.md` is not changed while this ADR is proposed.
- **Print files:** the four `R1_rib-fan-test_2026-12-24_*` files in `print_ready/coupons/`.

## Open

| What | What settles it |
|---|---|
| X3, X4: blades or ribs, and the materials rule | The rib fan test, the coupons C1 and C2, then the architecture ADR |
| X5: a printed membrane | A coupon, if the operator wants one |
| Whether bending goes into the simulation module (ADR-0015 S16) | The bending spike, checked against a filmed rib; then a later ADR |
| X11: optimizing on printed fans | The optimization ADR |
| Handedness: whether a fan lopsided from left to right suits one hand | Stiff runs as a lead (X10); then a printed pair |
| The plate check of ADR-0015 row S17, which does not pass as its test is written | A separate decision of the operator's; not part of this ADR |
