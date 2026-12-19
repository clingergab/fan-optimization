# docs/ — what is current and what is history

The project changed direction on 2026-12-18. This page says which documents describe the project as it is
now and which describe how it got here. When two documents disagree, the one higher on this page wins.

## Current — read these

| Document | What it is |
|---|---|
| [`../CLAUDE.md`](../CLAUDE.md) | The vision, where the project stands, and the binding rules for decisions, code, tests and spikes |
| [`adr/README.md`](adr/README.md) | Index of design decisions (ADRs) and their status |
| [`research/architecture_review_2026-12-18/README.md`](research/architecture_review_2026-12-18/README.md) | The review that reset the direction: findings, roadmap, spikes |
| [`research/v1_code_vetting_2026-12-18/README.md`](research/v1_code_vetting_2026-12-18/README.md) | The vetting ledger: which V1 code may be reused, and what must be fixed first |
| [`phase_logs/v2_w0_ground_truth.md`](phase_logs/v2_w0_ground_truth.md) | Physical measurements of the printed fans |
| [`phase_logs/v2_w1_inertial_effort.md`](phase_logs/v2_w1_inertial_effort.md) | The as-printed mass model and inertial effort for the V1 designs |
| [`../spikes/`](../spikes/README.md) | Experiments in progress, each with its question, prediction and result |
| [`print_guide.md`](print_guide.md) | How the V1 and V1.1 print files are built and printed |

## Being revised

| Document | State |
|---|---|
| [`V2_plan.md`](V2_plan.md) | The V2 roadmap. Written before the review; its workstreams and decisions are being revised to follow it. Where it conflicts with the review, the review wins |
| [`V2_backlog.md`](V2_backlog.md) | Deferred ideas. Still useful as a list; several entries assume the V1 simulation and objective |

## Reference for the V1 / V1.1 fan

These describe the fan that was built. They bind code that builds or analyses that fan, and are open for V2.

| Document | What it is |
|---|---|
| [`locks_index.md`](locks_index.md) | Locked constants for the V1 fan and why |
| [`blade_architecture_redesign.md`](blade_architecture_redesign.md) | ADR-0003, the aero-first blade |
| [`research/seam_options_2026-11-29/`](research/seam_options_2026-11-29/README.md) | Seam sealing options studied for V1.1 |
| `adr/0004` … `adr/0012` | Decisions for V1 and V1.1; see the index for which are superseded or rejected |

## V1 history — not a guide to current work

Kept in place, not moved, because V1 code, tests and accepted ADRs refer to these files by path
(`plan_R11.md` from 65 code files, `report-final.md` from 36). They move to `docs/archive/` in the same
change that moves the V1-only code to `src/fanopt/v1/`, so the references move together.

| Document | What it was |
|---|---|
| [`report-final.md`](report-final.md), [`plan_R11.md`](plan_R11.md) | The V1 plan (ADR-0001). `report-final.md` is not edited (`CLAUDE.md` §7.3) |
| [`plan_v1_slim_latest.md`](plan_v1_slim_latest.md) | The slimmed V1 plan (ADR-0002) |
| [`report-summary.md`](report-summary.md) | Summary of the V1 plan |
| [`audit_2026-08_toolchain_and_approach.md`](audit_2026-08_toolchain_and_approach.md) | August 2026 retrospective. Its conclusion that the objective was sound is superseded by the review |
| [`effective_spec.md`](effective_spec.md), [`effective_spec.yaml`](effective_spec.yaml) | A generated spec. Stale: disagrees with the code on mass cap, blade count, length and more (vetting ledger) |
| [`phase_checklist.md`](phase_checklist.md), [`proposed_plan_edits_0_6d.md`](proposed_plan_edits_0_6d.md), [`review_process.md`](review_process.md) | V1 process documents |
| `spike_0_*_protocol.md`, `phase_logs/spike_0_*.md`, `phase_logs/phase_0_signoff.md`, `phase_logs/phase_1_smoke.md` | V1 spike protocols and results. The 0.6c and 0.6d passes are withdrawn by the vetting ledger |
| `history/`, `reviews/`, `followups/` | Earlier plan revisions and their reviews |
| [`retired_phrases.yaml`](retired_phrases.yaml) | Catalogue for the audit gate; edited only by the operator (`CLAUDE.md` §7.3) |
| `models/`, `images/` | Preview meshes and pictures of the V1 blades |
