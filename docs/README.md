# docs/ — what is where

Last updated 2026-12-19 (V1 was retired under ADR-0013 on 2026-12-18; ADR-0014 was revised and is
proposed). This page is a map. It decides nothing: the
decisions are in the ADRs, and [`direction.md`](direction.md) summarises them.

## 1. Current — read these

| Document | What it is |
|---|---|
| [`direction.md`](direction.md) | The direction in one place: what is decided, what is a working assumption, what is waiting on a test, what is open, and the order of work. Start here |
| [`adr/README.md`](adr/README.md) | The index of decision records (ADRs): which are in force, which decisions are still to come, and which are retired |
| [`adr/0014-direction-baseline.md`](adr/0014-direction-baseline.md) | The direction baseline, with the operator's statements verbatim. **Accepted** by the operator on 2026-12-19 (revised that day after the secondary review) |
| [`adr/0013-v1-retirement.md`](adr/0013-v1-retirement.md) | The retirement of V1: what was kept, fixed, archived and removed |
| [`../CLAUDE.md`](../CLAUDE.md) | The binding rules for decisions, code, tests and experiments |
| [`research/architecture_review_2026-12-18/README.md`](research/architecture_review_2026-12-18/README.md) | The review that reset the direction: its findings are the evidence. A note at its top lists what has been decided since |
| [`research/v1_code_vetting_2026-12-18/README.md`](research/v1_code_vetting_2026-12-18/README.md) | The vetting ledger: one row per V1 module, with what happened to it and whether it may be built on |
| [`research/adr_0013_execution_2026-12-18/`](research/adr_0013_execution_2026-12-18/README.md) | The execution record of ADR-0013: the sweeps made before the retirement, where the outcome differs from the ADR's text, the three reviews of 2026-12-18/19 and the operator's answers to them |
| [`phase_logs/v2_w0_ground_truth.md`](phase_logs/v2_w0_ground_truth.md) | Physical measurements of the printed fans. New test results are added here |
| [`phase_logs/v2_w1_inertial_effort.md`](phase_logs/v2_w1_inertial_effort.md) | The as-printed mass model, which stands. Its re-ranking of V1 designs is withdrawn (see the note at its top) |
| [`../spikes/`](../spikes/README.md) | Experiments in progress, each with its question, its prediction and its result |
| [`../data/README.md`](../data/README.md) | The V1 result files that are kept as records. Not wind data |
| [`backlog.md`](backlog.md) | Ideas and candidates carried forward from the old V2 plan and backlog, written against the current direction. A list, not a plan: nothing is built from it without an ADR |
| [`research/v2_plan_review_2026-12-19/`](research/v2_plan_review_2026-12-19/README.md) | The review of the old V2 plan and backlog against the current direction: what agrees, what conflicts, what is carried forward |

## 2. Being replaced

| Document | State |
|---|---|
| [`roadmap_proposed.md`](roadmap_proposed.md) | **A proposal, not in force.** The draft of the roadmap, for the operator to accept, change or reject. On acceptance it becomes `roadmap.md` |
| `roadmap.md` | **Not written yet.** It will hold the stages of work (ADR-0013, decision 15) and takes effect when the operator accepts it. Until then the "Order of work" section of `direction.md` stands in; the review's stage table is not in force |
| [`V2_plan.md`](V2_plan.md) | The old V2 plan (November 2026). Superseded by `direction.md`, ADR-0013 and ADR-0014. Do not plan from it. It moves to the archive when `roadmap.md` is accepted |
| [`V2_backlog.md`](V2_backlog.md) | The old list of deferred ideas. Superseded in the same way, and archived at the same time |

## 3. For the V1.1 comfort-test fan only

V1.1 is the V1 blade with a tail below the pin. Its print files exist; it has not been printed, and
whether it is printed at all is open (ADR-0014 row H1). These documents apply to that fan and to nothing
else. Under ADR-0013 they are archived or retired once its comfort test is logged. The code that builds
the fan is at the git tag `v1-final`.

| Document | What it is |
|---|---|
| [`adr/0009-v1-1-tail-below-the-pivot.md`](adr/0009-v1-1-tail-below-the-pivot.md), [`adr/0012-v1-1-settled-tail-and-detent.md`](adr/0012-v1-1-settled-tail-and-detent.md) | The tail |
| [`adr/0010-v1-1-open-stop-and-seam-seal.md`](adr/0010-v1-1-open-stop-and-seam-seal.md) | The open stop and seam seal by a glued strip. A non-printed seal is used only if there is found to be no printed way, and until the operator decides whether V1.1 is printed the glued strip is not part of any fan design (ADR-0014 rows A1, D3 and H1) |
| [`print_guide.md`](print_guide.md) | How the V1 and V1.1 print files are sliced, printed and assembled. Rebuild commands work at tag `v1-final` |
| [`research/seam_options_2026-11-29/`](research/seam_options_2026-11-29/README.md) | The seam options studied for V1.1 |
| `images/` | Pictures of the V1 fan and blades, used by the root `README.md` and the print guide |

## 4. Archive — nothing there describes current work

[`archive/`](archive/README.md) holds the V1 plans and their history, the reviews of those plans, the V1
process and specification documents (including the old index of locked constants), the V1 spike protocols
and logs, the retired audit gate, and withdrawn V1 result files. Its README lists the contents. Nothing in
it is edited, and nothing in it is a plan, a rule or a result.

## 5. Retired decision records

[`adr/retired/`](adr/retired/) holds ADR-0004 to ADR-0008 and ADR-0011: retired, rejected or superseded.
ADR-0001 to ADR-0003 never had ADR files; their documents are in the archive. The
[ADR index](adr/README.md) lists all nine with their status.

## If two documents disagree

An accepted ADR wins over everything else. `direction.md` is next; if it differs from an ADR, it is the
page that is wrong. Where either differs from a quote of the operator's (ADR-0014's appendix), the quote
wins. Documents in sections 2 to 5 above never win.
