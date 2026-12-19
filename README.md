# fan-optimization

A folding hand fan, comfortable to hold and swing, and designed by optimization: maximum wind forward and
minimum swing effort over continuous up-and-down swinging. Ideally it is completely 3D printed, as long
as that gives a truly optimized fan, one that in the operator's words "should at least be as good as a store
bought fan"; if printing alone cannot do that, or cannot give a fan that folds and opens with no gaps, a
non-printed part is acceptable. The full statement of what is decided, what is a working assumption, what
is waiting on a test and what is open is [`docs/direction.md`](docs/direction.md).

<p align="center">
  <img src="docs/images/fan_deployed.png" alt="The V1 fan, open: 12 blades" height="400">
  &nbsp;&nbsp;
  <img src="docs/images/fan_folded.png" alt="The V1 fan, folded" height="200">
</p>

<p align="center"><em>The V1 fan (2026). The next fan's design is open.</em></p>

## Where the project stands

**The direction was reset on 2026-12-18.** The first physical tests of the printed V1 fan showed that it
weighs 212 g, its seams gap by millimetres, it has no working open stop and the hub is uncomfortable to
hold. An [architecture and roadmap review](docs/research/architecture_review_2026-12-18/README.md) then
found that the V1 simulation results cannot be trusted as a wind ranking (a wrong fluid reference state,
a solver that stopped at its minimum iteration count, a score that is a straight line in five knobs).

What followed:

- **The direction is written down.** [`docs/direction.md`](docs/direction.md) and
  [ADR-0014](docs/adr/0014-direction-baseline.md) record what the fan is, what is optimized (wind forward,
  from the fan's base to its tip, and swing effort) and how the work is done, each line marked by whether
  the operator decided it. ADR-0014 is a proposal: it was revised on 2026-12-19 and awaits the operator's
  acceptance. Nothing about the next fan's architecture, the simulation or the exact objective (including
  how wind and effort are combined) is decided yet; each waits for its own decision record after its
  evidence is in.
- **V1 is retired** ([ADR-0013](docs/adr/0013-v1-retirement.md)). Every module that stays on `main` was
  checked against something independent of its own tests; the rest is removed and preserved at the git
  tag `v1-final`. That check did not find everything that stays to be sound: of the 19 modules, 5 are
  kept as verified, 3 hold verified functions extracted from removed modules, 5 are correct but frozen
  until a named change, and 6 have a named defect or leftover whose fix has not been made yet (see
  [the vetting ledger](docs/research/v1_code_vetting_2026-12-18/README.md)). **Nothing on `main` can build
  a blade, run a simulation, run a campaign or build a print file** until the new modules are written
  under their decision records.
- **Next: the kept code is brought up to the testing requirements** (80 % or more coverage, and code that
  passes its tests rather than tests bent to pass the code) before anything new is built.
- **The work now starts from measurements:** physical tests of the printed fans, printed test pieces for
  the seal, open stop and hold, and a go/no-go test of the solver. They are in [`spikes/`](spikes/README.md).
- **V1.1** (V1 blade 00 with a 22 mm tail below the pin, and a matching flat control) has print files
  and has not been printed. Whether it is printed at all is open. The
  [print guide](docs/print_guide.md) is kept for that fan only.

Decisions are recorded as [ADRs](docs/adr/README.md). The stages of work will be in `docs/roadmap.md`,
which does not exist yet; until the operator accepts one, the order of work is the last section of
[`docs/direction.md`](docs/direction.md).

## What V1 built (history; code at tag `v1-final`)

V1 ran from May to November 2026 and produced the printed fan in the pictures. Its pipeline was:

1. **Geometry** — a CadQuery blade described by 33 numbers (rib wave, panel shape, thickness); 12 blades
   that had to fold into a stack of at most 90 mm.
2. **Simulation** — SU2 unsteady 3D simulation of a ±40°, 2 Hz stroke. Its score, `J_fan`, was the signed
   average force across the face of one isolated blade over a cycle. That is not wind forward, the two
   strokes cancelled in it, and the runs behind it are not trusted.
3. **Optimization** — Bayesian optimization (BoTorch) over that score, mass and deflection, run across
   parallel Colab sessions.
4. **Verification** — the top designs re-run at a finer resolution of the same simulation.
5. **Structure** — a per-blade 3D topology optimization (SIMP) that hollowed the interior while keeping
   the outer surface.
6. **Print** — the hollowed blade rebuilt as a watertight STL and a Bambu Studio project.

Fans of blade designs 00 and 02 were printed in PLA (15 % grid infill, 20 % thinner than designed, with a
hold detent). The print files were generated into `print_ready/` (not tracked in git) by
`scripts/build_print_blades.py`, which is at tag `v1-final`; the older
[release files](https://github.com/clingergab/fan-optimization/releases/tag/v1.0-print) are superseded.

What is left of V1 on `main`:

- [`data/`](data/README.md) — the campaign ledger and other V1 result files, kept as a record, **not as
  wind data**;
- [`docs/archive/`](docs/archive/README.md) — the V1 plans, reviews and spike documents. Nothing there
  describes current work;
- [`docs/adr/retired/`](docs/adr/README.md) — the V1 decision records;
- [the vetting ledger](docs/research/v1_code_vetting_2026-12-18/README.md) — what happened to each V1
  module, and which ones may be built on.

<p align="center"><img src="docs/images/v1_blades.png" alt="The three V1 blade designs" width="600"></p>

<p align="center"><em>The three V1 blade designs (rendered from an early version of the print files).</em></p>

## Quick start

```bash
pip install -c constraints-ci.txt -e ".[bo,cfd,topopt,stl,dev]"
pytest
```

This installs the package and runs the tests of the code that stays. The exact install line the automatic
test run uses is in [`.github/workflows/`](.github/workflows/). To read or run V1 code:
`git worktree add ../fan-v1 v1-final`.

## Where to read next

| For | Read |
|---|---|
| The direction: decided, working assumption, pending, open | [`docs/direction.md`](docs/direction.md) |
| Every decision and its status | [`docs/adr/README.md`](docs/adr/README.md) |
| What is where under `docs/` | [`docs/README.md`](docs/README.md) |
| The working rules | [`CLAUDE.md`](CLAUDE.md) |

## License

MIT
