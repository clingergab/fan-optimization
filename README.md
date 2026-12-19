# fan-optimization

A 3D-printed folding hand fan designed by optimization: Bayesian optimization over 3D unsteady CFD picks
the blade shape, then 3D topology optimization hollows each winning blade into a printable part.

<p align="center">
  <img src="docs/images/fan_deployed.png" alt="Deployed 12-blade fan" height="400">
  &nbsp;&nbsp;
  <img src="docs/images/fan_folded.png" alt="Folded 12-blade stack" height="200">
</p>

## Pipeline

1. **Geometry** — CadQuery blade from a 33-parameter codec (rib wave, panel shape, thickness); 12 blades must fold into a ≤ 90 mm stack.
2. **CFD** — SU2 unsteady 3D simulation of the ±40°, 2 Hz stroke; objective `J_fan` = cycle-mean thrust.
3. **Optimization** — BoTorch (qLogNEHVI + TuRBO) over wind ↑, mass ↓, deflection ↓, run across parallel Colab sessions.
4. **Verification** — top designs re-run at fine CFD resolution.
5. **Topology optimization** — per-blade 3D SIMP carves the interior while keeping the aero surface.
6. **Print** — TO density → voxels → marching cubes → on-edge watertight STL + Bambu Studio project.

## Status

**V1 is printed.** Fans of blade designs 00 and 02 are printed in PLA (15 % grid infill, 20 % thinner
than designed, with a hold detent) — see the [print guide](docs/print_guide.md). **V1.1** (blade 00 with a
22 mm tail below the pin, and a matching flat control) has print files for the comfort test. The print
files are generated into `print_ready/` by `scripts/build_print_blades.py`; the older
[release files](https://github.com/clingergab/fan-optimization/releases/tag/v1.0-print) are superseded.

**The first physical tests changed the picture (2026-12).** The printed fan weighs 212 g, its seams gap
by millimetres, it has no working open stop and the hub is uncomfortable to hold. An
[architecture and roadmap review](docs/research/architecture_review_2026-12-18/README.md) then found the
V1 simulation results cannot be trusted as a wind ranking (wrong fluid reference state, an inner solver
that stopped at its minimum iteration count, a score that is a straight line in five knobs). The pipeline
above describes what was built; its simulation step is being rebuilt.

**V2** keeps the goal — an entirely 3D-printed folding fan, optimized for wind per unit effort over
continuous swinging, shape and structure together, with ML surrogates and GPUs — and starts from
measurements: a redesigned blade whose seal, open stop and hold are printed, a rebuilt simulation checked
against printed fans, and only then the optimization campaign. Decisions are recorded as
[ADRs](docs/adr/README.md); the [V2 plan](docs/V2_plan.md) is being revised to follow the review. The V1
campaign data is in [`data/campaign_trapezoid/`](data/campaign_trapezoid/README.md) and is kept as a
record, not as wind data.

<p align="center"><img src="docs/images/v1_blades.png" alt="The three V1 blades" width="600"></p>

## Quick start

```bash
conda env create -f environment.yml && conda activate fanopt
pip install -e ".[dev]"
pytest
```

CFD and topology-optimization runs live in [`notebooks/`](notebooks/README.md) (Colab). Design decisions
are in [`docs/adr/`](docs/adr/README.md).

## License

MIT
