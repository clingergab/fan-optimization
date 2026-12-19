# Records of V1 — not wind data

Everything tracked under `data/` is a record of what the V1 project computed. **None of it is a
measurement of wind, and none of it may be used to rank designs, train a model or check a new simulation**
(`CLAUDE.md` §9; ADR-0013; ADR-0014 row E1).

Why: the review of 2026-12-18 found that the V1 simulation runs used a wrong fluid reference state, that
the solver stopped at its minimum iteration count, and that the score it produced (`J_fan`)
is a straight line in five of the design knobs
([review, Finding 1](../docs/research/architecture_review_2026-12-18/README.md)). The V1 score was also
not the objective the project now has: it was a signed average force across the face of one isolated
blade, not wind forward, and the two strokes cancelled in it ([`docs/direction.md`](../docs/direction.md)
section 2, row B8).

These folders are kept under [ADR-0013](../docs/adr/0013-v1-retirement.md) (decisions 12 and 21). The code
that wrote them is not on `main`; it is at the git tag `v1-final`.

| Folder | What it is | What can be relied on | What cannot |
|---|---|---|---|
| [`campaign_trapezoid/`](campaign_trapezoid/README.md) | The ledger of the V1 simulation campaign: 838 rows for 805 blade designs (some designs were run more than once; 751 rows have a finite score, 87 are failed runs) | The counts, and the record of which designs were tried | `j_fan` as wind; any ranking by it |
| `stage4_to/` | Summaries of the V1 structural step (the step that hollowed the blades) for 8 designs, and the full report for design 00, the blade that was printed | That these are the numbers the step reported | The step itself. Its loads came from the simulation above, and the vetting found the driver defective (the inertial load was held at the full-solid mass, and its pass/fail screen could not be passed). Design 00's own report records `converged: false`, `screen_passed: false` and a tip deflection of 9.8 mm under the inertial load |
| `v2_w1/print_mass_calibration.json` | The fit of the as-printed mass model to 23 sliced blades | The mass model. It was fitted to the slicer's filament weights, and the slicer's weight is within 1.2 % of the weighed fan (`docs/phase_logs/v2_w1_inertial_effort.md` §2) | — |
| `v2_w1/v1_inertial_effort.csv`, `v1_inertial_effort_summary.json` | Mass, inertia and centre of mass of the 750 valid V1 designs on one print recipe, and a re-ranking of them | The mass and centre-of-mass columns. The inertia and work columns are sound arithmetic, but for an **assumed** stroke (±40° at 2 Hz, wrist 50 mm behind the pin) that has not been measured | The column `j_fan_per_push_work` and any ranking by it: it divides `j_fan` by effort, and `j_fan` is not wind. That re-ranking is withdrawn |

Not tracked in git: the per-design simulation output, meshes and structural density fields. The campaign's
per-design simulation output was written to session-local disk and was not kept. The names of the Drive
folders the rest was written to (the fine re-run output, the structural density fields, the probe results) are
in the [campaign README](campaign_trapezoid/README.md), section "Run settings and Drive folder names";
whether each still exists on Drive was not checked.

Withdrawn result files (`spike_0_6c/`, `spike_0_6d/`, `phase3_sweep/`) were moved to
[`docs/archive/v1_data/`](../docs/archive/v1_data/README.md).
