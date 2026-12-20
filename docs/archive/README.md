# docs/archive/ — retired documents. Nothing here describes current work

Everything in this folder was moved here on 2026-12-18 under
[ADR-0013](../adr/0013-v1-retirement.md) (decisions 10, 11, 13 and 21). These documents describe the V1
fan, the plans that led to it, and results that have since been withdrawn. They are kept as a record of
how the project got here.

- **Do not follow anything in this folder as a plan, a rule or a result.** The project's direction is in
  [`../direction.md`](../direction.md); the decisions in force are in [`../adr/README.md`](../adr/README.md).
- **Nothing in this folder is edited.** The files are as they were when they were moved. Their links and
  paths are as written at the time, so many no longer resolve: a path such as `docs/report-final.md` now
  means `docs/archive/report-final.md`, and a path into `src/`, `scripts/`, `notebooks/` or `configs/`
  usually names code that has been removed from `main`.
- **The code these documents describe is at the git tag `v1-final`** (commit 5823354). To read or run it:
  `git worktree add ../fan-v1 v1-final`.

## What is here

| Path | What it was |
|---|---|
| `report-final.md`, `plan_R11.md` | The V1 plan (ADR-0001, the "R11" plan). The two files are near-copies |
| `plan_v1_slim_latest.md` | The slimmed V1 plan (ADR-0002) |
| `report-summary.md` | A summary of the R11 plan |
| `blade_architecture_redesign.md` | The V1 blade design (ADR-0003, the "aero-first" solid blade) |
| `history/` | Earlier revisions of the plan, `report-v1.md` to `report-v7.md` |
| `reviews/`, `followups/` | The review rounds on those revisions, and the operator's briefs between them |
| `review_process.md`, `phase_checklist.md`, `proposed_plan_edits_0_6d.md` | V1 process documents |
| `locks_index.md` | The index of V1's locked constants. No V1 lock is in force on `main` |
| `effective_spec.md`, `effective_spec.yaml` | A generated V1 specification. It disagreed with the V1 code on the mass cap, blade count, blade length and more |
| `audit_2026-08_toolchain_and_approach.md` | The August 2026 retrospective. Its conclusion that the V1 score was sound was refuted by the review of 2026-12-18 |
| `spike_0_*_protocol.md`, `phase_logs/spike_0_*.md` | Protocols and logs of the V1 spikes |
| `phase_logs/phase_0_signoff.md`, `phase_logs/phase_1_smoke.md` | The V1 scope sign-off and the first geometry smoke run |
| `audit_gate/` | The retired phrase-audit gate: its catalogue (`retired_phrases.yaml`) and its two test files (`test_audit/`). The tests are files kept for the record; they are not collected or run |
| `v1_data/` | Withdrawn V1 result files. See [`v1_data/README.md`](v1_data/README.md) |

`history/report-draft.md` was not carried over. It was the working name of the plan draft and was
byte-identical to `history/report-v7.md` (checked with `cmp` before deletion). Two of the archived reviews
name `report-draft.md` as the file they reviewed; its last state is `report-v7.md`.

Also deleted rather than archived (ADR-0013 decision 20): `docs/models/` (three preview meshes of blade
files that were too thin to print) and `docs/images/print_checks/` (two debug plots of the same step).
All of these are still in the tag `v1-final`.

## The old V2 plan and backlog

`V2_plan.md` and `V2_backlog.md` were moved here unchanged on 2026-12-19, when the operator accepted
`docs/roadmap.md` (ADR-0013 decisions 13 and 15). The dated note at the top of each was written while they
were still in `docs/`. Their ideas that still hold are in `docs/backlog.md`; the review that sorted them is
`docs/research/v2_plan_review_2026-12-19/README.md`.

## Retired decision records

Retired, rejected and superseded ADRs are not in this folder. They are in
[`../adr/retired/`](../adr/retired/), and are listed in [`../adr/README.md`](../adr/README.md).
