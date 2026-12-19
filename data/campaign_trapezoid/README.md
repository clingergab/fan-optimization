# V1 record — not wind data: the V1 simulation campaign ledger

**This is a record of the V1 campaign, kept under ADR-0013 (decision 12). It is not wind data.** Do not
rank designs by it, train a model on it or check a new simulation against it. Three reasons, from the
review of 2026-12-18 (`docs/research/architecture_review_2026-12-18/README.md`, Finding 1):

1. the simulation runs used a wrong fluid reference state;
2. the solver stopped at its minimum iteration count;
3. the score (`j_fan`) is a straight line in five of the design knobs.

See also [`../README.md`](../README.md) for the other folders under `data/`.

## What the files are

A backup of the three ledgers written by the three Colab sessions of the V1 3D simulation campaign
(August 2026; the "Stage 3" campaign on the trapezoid blade with 33 design knobs). They were recovered
from Drive (`My Drive/fanopt`) into `print_ready/drive_recovery/campaign_trapezoid/` on 2026-11-14 and
copied here on 2026-11-25 so the record is version-controlled.

- `evaluations_colab-0.jsonl` (295 rows), `evaluations_colab-1.jsonl` (243), `evaluations_colab-2.jsonl`
  (300): 838 rows, 805 designs; 751 with a finite `j_fan` (87 NaN = failed runs). Sources: 179 `sobol`,
  610 `bo`, 49 `explore`.
- The files are plain JSON Lines: one JSON object per line. They can be read with any JSON reader.

## Row fields

| Field | Meaning |
|---|---|
| `design_hash` | Identifier of the design |
| `vector` | The 33 design-knob values. Turning them into a blade shape needs the V1 decoder, `fanopt.bo.blade_codec.decode`, which is removed from `main` and is at tag `v1-final`. Without it the 33 numbers cannot be turned into a shape |
| `session_id`, `source`, `timestamp_iso` | Which session wrote the row, how the design was chosen, and when |
| `j_fan` | The V1 score: the signed cycle-mean of the force coefficient `CFz` on one blade, in the solver's scaled units, **not newtons and not wind** (review Finding 1; ADR-0014 row B8) |
| `mass_kg` | The mass of the **solid 12-blade assembly** at the searched thickness, in PETG. It is not one blade and not the printed mass (the first design's value is 0.358 kg; the printed fan weighs 212 g) |
| `deflection_m` | An analytic plate estimate of tip deflection, not a finite-element result |
| `blade_count` | 12 in every row |
| `dispatch_s`, `finish_s`, `inflight_at_dispatch` | Timing and scheduling of the run |

The V1 reader for these files was `fanopt.cfd.blade_verify.load_campaign_rows`, also removed from `main`
and at tag `v1-final`.

## Run settings and Drive folder names (from the notebooks)

These values were written only in notebook cells. The notebooks are removed from `main` (ADR-0013
decision 9; they are at tag `v1-final`), and decision 21 requires the values to be copied here first.
They were read from the named notebook cells on 2026-12-18 (cell numbers count from 0, all cell types);
the raw copy, with what was not carried over, is
`docs/research/adr_0013_execution_2026-12-18/3_notebook_settings_salvage.md`. Nothing here is a
measurement or a claim that a run was correct: these are the settings of V1 runs whose results are **not
wind data**. No token, key, e-mail address or user name is recorded here.

### The V1 campaign — `colab_stage3_campaign.ipynb`

| Setting | Value | Cell |
|---|---|---|
| Sessions | 3 Colab sessions, ids `colab-0`, `colab-1`, `colab-2`, on one shared ledger folder | 5 |
| Target | `N_TARGET = 300` pooled designs in total; the budget passed to the runner is this fixed total, so a resumed session continues toward it | 5, 14 |
| Cold start | `N_INIT = 24` Sobol designs, after 2 injected seed designs (`INJECT_SEEDS = True`, runner flag `--inject-seeds`) | 5, 12, 14 |
| The two seeds | A: ribbed, 12 blades, 4 mm ribs, 3 mm panel. B: uniform sheet with no ribs, 12 blades, 3.5 mm | 12 (comments), `colab_stage2_probe` 7 |
| Exploration | `EXPLORE_FRACTION = 0.25`: one quarter of dispatches after the cold start are Sobol draws, not acquisition picks | 5 |
| Simulation level ("coarse") | `N_CYCLES = 3`, `INNER_ITER = 30` | 5 |
| Geometry resolution | `blade_cad.N_RADIAL_SECTIONS = 40`, set at run time | 14 |
| Workers | one per CPU core of the session (`os.sched_getaffinity`); `BATCH_SIZE` equal to it; one thread per worker (`OMP_NUM_THREADS` and three similar variables set to 1) | 2, 5 |
| Claim time-out | `CLAIM_TTL = 6 * 3600` s; the cell's comment gives the measured wall time per evaluation as about 3.6–3.85 h | 14 |
| Poll interval | `--poll-seconds 10` | 14 |
| Simulation scratch | `--cfd-out /content/cfd` (session-local disk, not kept); only the ledger was written to Drive | 14 |
| Runner | `scripts/run_blade_campaign_distributed.py` `main(argv)` (at tag `v1-final`) | 14 |

The notebook's opening cell states that the 3-cycle, 30-iteration level was **not** validated on the
220 mm blade before the campaign: its rank agreement with the finer level had been measured on the earlier
200 mm blade only.

### The coarse-against-fine probe — `colab_stage2_probe.ipynb`

| Setting | Value | Cell |
|---|---|---|
| Coarse level | `VerifyConfig(n_cycles=3, inner_iter=30)` | 7 |
| Fine level | `VerifyConfig(n_cycles=5, inner_iter=60)` | 7 |
| Designs | 18: two families (ribbed; uniform) × 8 rib-height profiles, plus the two campaign seeds; every design run at both levels | 7 |
| Ribbed family | 12 blades, ribs 4 mm at hub and tip, panel 3 mm, panel offsets zero | 7 |
| Uniform family | 12 blades, 3.5 mm throughout, panel offsets zero | 7 |
| Rib-height profiles (five knots, metres, hub to tip; linear between knots unless noted) | `flat` 0.0005 ×5 · `gentle_dish` 0.004, 0.008, 0.012, 0.015, 0.018 · `deep_dish` 0.008, 0.014, 0.018, 0.020, 0.020 · `zigzag` 0.018, 0.004, 0.020, 0.005, 0.018 · `smooth_wave` the zigzag knots with smooth interpolation · `tip_heavy` 0.002, 0.006, 0.011, 0.016, 0.020 · `hub_heavy` 0.020, 0.016, 0.011, 0.006, 0.002 · `bipolar_cup` −0.006, −0.014, −0.018, −0.010, 0.0 | 7 |
| Geometry resolution | `N_RADIAL_SECTIONS = 40` | 5 |
| Output folder | Drive `fanopt/stage2_probe/` (`results.json`) | 9, 11 |

The solver spike's mesh (`spikes/2026-12-solver-go-no-go/mesh/blade.su2.gz`) is described by that spike's
README as the saved flat-blade probe mesh from the local folder `data/stage2_probe/flat_coarse/`. Which
of this notebook's `flat` designs (ribbed or uniform family) it is, or whether it came from an earlier
local run of the probe, is not recorded in the notebook.

### The fine re-run of the campaign's top designs — `colab_stage3c_verify.ipynb`

| Setting | Value | Cell |
|---|---|---|
| Input | the campaign ledger folder, Drive `fanopt/campaign_trapezoid/` | 8 |
| Selection | `TOP_K = 20` by coarse score | 8 |
| Simulation level ("fine") | `FINE_CYCLES = 5`, `FINE_INNER = 60` (constants in `cfd/phase5.py`) | 8 |
| Promoted to the structural step | `TO_PROMOTE = 10`, the best by fine score | 8 |
| Geometry resolution | `N_RADIAL_SECTIONS = 40` | 12 |
| Stated run time | about 10–12 h per design | 0 |
| Output folder | `OUT_DIR = fanopt/phase5_verify_blade/` (`verification.json`, rewritten after each design) | 8 |
| Runner | `scripts/run_phase5_verify_blade.py` `run(...)` (at tag `v1-final`) | 12 |

### The structural optimization — `colab_stage4_blade_to.ipynb`

| Setting | Value | Cell |
|---|---|---|
| Input | the campaign ledger folder, and `fanopt/stage3_verify_blade/verification.json` | 6 |
| Selection | `TOP_K = 10` by fine score | 6 |
| Iterations | `MAX_ITERS = 40` | 6 |
| Mesh size | `MESH_SIZE_M = 0.6e-3` (the cell's comment: about 690,000 tetrahedra, about 30 GB per design) | 6 |
| Frozen skin | `SKIN_THICKNESS_M = 0.5e-3` | 6 |
| Mode | `SCREEN = True`: per design, the lowest volume fraction on the ladder that passes the screen | 6 |
| Volume-fraction ladder | 0.25, 0.35, 0.45, 0.60 (`DEFAULT_VOLFRAC_LADDER` in `topopt/blade_topopt.py`) | 6 |
| Tip-deflection limit | `U_TIP_LIMIT_MM = 1.0` | 6 |
| Stress safety factor | `STRESS_FOS = 2.0`, on PETG weak-axis yield | 6 |
| Workers | `N_WORKERS = 5` | 6 |
| Output folder | `OUT_DIR = fanopt/stage4_blade_to/` (`<name>_density.npy`, `summary.json`) | 6, 9 |
| Runner | `scripts/run_phase2_blade_to.py` `run(...)` (at tag `v1-final`) | 10 |

### Environment of all four

- SU2 v8.0.1, the prebuilt Linux binary `SU2-v8.0.1-linux64.zip` from the SU2 GitHub release, cached on
  Drive at `fanopt/su2/` and unpacked to `/content/su2` (`colab_stage3_campaign` cell 3,
  `colab_stage3c_verify` cell 6).
- The repository was cloned from the `main` branch at run time (`BRANCH = "main"`), installed with
  `pip install -e .[bo]` plus `gmsh` and `cadquery` (and `scikit-fem` for the structural step), with no
  version pins. System packages: `libglu1-mesa libxrender1 libxcursor1 libxft2 libxinerama1 unzip`.
- **No commit hash was written with any result,** so the exact code version of each run is not recorded.

### Drive folder names

All under the operator's Google Drive, mounted in Colab at `/content/drive/MyDrive/`. These names are
written down nowhere else in the repository.

| Drive folder | Holds | Named in |
|---|---|---|
| `fanopt/campaign_trapezoid/` | The V1 campaign ledger shards `evaluations_colab-{0,1,2}.jsonl` (the tracked copies are in `data/campaign_trapezoid/`) | `colab_stage3_campaign` 5; read by `colab_stage3c_verify` 8, `colab_stage4_blade_to` 6, `colab_stage4_rescreen` 6, `colab_fan_review` 6 |
| `fanopt/phase5_verify_blade/` | Fine re-run output, as **written** by `colab_stage3c_verify` | `colab_stage3c_verify` 8 |
| `fanopt/stage3_verify_blade/` | Fine re-run `verification.json`, as **read** by the structural, re-screen and review notebooks | `colab_stage4_blade_to` 6, `colab_stage4_rescreen` 6, `colab_fan_review` 6 |
| `fanopt/stage4_blade_to/` | Structural optimization density fields and summary | `colab_stage4_blade_to` 6 |
| `fanopt/stage2_probe/` | Coarse-against-fine probe results | `colab_stage2_probe` 9, 11 |
| `fanopt/su2/` | The cached SU2 binary archive | several |
| `fanopt/phase4_bo/` | The earlier 2D-objective campaign | `colab_phase4_runner` 6, `colab_phase5_verify` 6, `render_failed_blades` 4 |
| `fanopt/phase5_verify/` | 3D check of the 2D-campaign picks | `colab_phase5_verify` 6, `render_failed_blades` 4 |
| `fanopt/phase4_aero_meridian/`, `fanopt/phase4_aero_thickrib/` | `pareto.json` of two earlier 2D campaigns | `colab_phase5_bakeoff` 7 |
| `fanopt/phase5_bake6_40/`, `fanopt/phase5_tiebreak6_40/` | The 3D comparison of 2D winners and its tie-break | `colab_phase5_bakeoff` 9, 11, 13 |
| `fanopt/spike_0_6c_naca/` | The pitching NACA 0012 run | `colab_naca_benchmark` 6 |
| `fan-optimization/` (a different top-level folder) | The spike 0.6c and 0.6d runs | `colab_spike_0_6c` 2, `colab_spike_0_6d` 2 |

**The verification folder has two names.** The fine re-run notebook writes to `phase5_verify_blade`; the
notebooks that consume it read `stage3_verify_blade`. The notebooks do not say how one became the other
(a rename or a copy on Drive, by hand); which of the two exists on Drive today was not checked.

The per-design simulation output of the campaign was written to session-local disk (`/content/cfd`) and
was not kept: only the ledger was written to Drive. The fine re-run output, the structural density fields
and the probe results were written to the Drive folders above; whether each still exists on Drive was not
checked.
