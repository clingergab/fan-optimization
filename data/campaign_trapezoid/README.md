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

**Placeholder.** The settings these runs used, and the names of the Drive folders that hold the untracked
raw output, were written only in notebook cells. The notebooks are removed from `main` under ADR-0013
decision 9, and decision 21 requires those values to be copied out first. They are recorded in
`docs/research/adr_0013_execution_2026-12-18/3_notebook_settings_salvage.md`; this section is to be
filled from that file. A summary of what it covers is in
`docs/research/adr_0013_execution_2026-12-18/2_scripts_notebooks_config_sweep.md`, section B.1.
