# Architecture Decision Records (ADRs)

**This is the index of the project's decisions.** A decision is in force only if it is in the first table
below. For the direction as a whole (what is decided, what is waiting on a test, what is open) read
[`../direction.md`](../direction.md), which cites these records row by row.

## Rules (operator, 2026-12-18; binding text in `CLAUDE.md` §7.2)

- Decisions are ADRs in this folder, written from [`0000-template.md`](0000-template.md).
- An ADR is accepted before code depends on it. Only the operator accepts or rejects one.
- There are five statuses:
  - **Proposed** — a draft. It may be edited until the operator accepts or rejects it.
  - **Accepted** — in force. Its body is never edited again; only the status line changes.
  - **Rejected** — the operator said no. Kept for the record.
  - **Superseded** — replaced by a named later ADR on the same subject.
  - **Retired** — it was accepted and carried out, and what it governed has since been taken off `main`
    with no replacement decision yet. When a replacement is accepted, the retired ADR's status line is
    pointed forward to it.
- **Where the files live.** This folder holds only decisions in force and proposals. Rejected, superseded
  and retired ADR files live in [`retired/`](retired/).
- An accepted ADR's status line is pointed forward when a later ADR changes it. The forward pointer lives
  in the status line, not in a banner in the body.
- A change of mind is a new ADR that supersedes the old one.
- One exception to "never edited" (ADR-0013, decision 16): when a document that an ADR points at is moved,
  the path in the ADR is updated to the new location. Nothing else in the ADR changes, and each such edit
  is listed in the change that makes it.

---

## Decisions in force

| ADR | Decision | Scope and status |
|---|---|---|
| [ADR-0014](0014-direction-baseline.md) — Direction baseline: the operator's decisions of 2026-12-18 | What the fan is, what is being optimized and how the work is done, as rows marked decided, pending or open, each tied to the operator's statements (quoted verbatim in its appendix). Summarised in [`../direction.md`](../direction.md) | **Accepted** (operator, 2026-12-18). The baseline every later ADR cites |
| [ADR-0013](0013-v1-retirement.md) — Retire V1: what is kept, fixed, archived and removed | 16 modules stay on `main` (5 verified, 5 kept frozen until a listed change, 6 with a named fix); verified kernels were extracted from 4 more into 3 new modules; 74 modules, every SU2 template, 43 scripts and all notebooks were removed with their tests; V1 documents moved to [`../archive/`](../archive/README.md); ADR-0001 to 0005, 0007 and 0008 were retired and ADR-0006 rejected. File lists: [`0013-v1-retirement-lists.md`](0013-v1-retirement-lists.md) | **Accepted** (operator, 2026-12-18). Removed code is preserved at the tag `v1-final`. Still to do under it: the six named fixes (its decision 4) and `docs/roadmap.md` (its decision 15) |
| [ADR-0009](0009-v1-1-tail-below-the-pivot.md) — V1.1: a tail below the pivot | The V1 blade is extended below the pin with a flat tail that rests in the palm | **Accepted**, for the **V1.1 comfort-test fan only**. See the note below |
| [ADR-0010](0010-v1-1-open-stop-and-seam-seal.md) — V1.1: open stop at the design angle, and seam sealing | A strip across each seam to stop the fan at its design angle and seal the gaps. Its first decision (moving the detent) was superseded by ADR-0012 | **Accepted**, for the **V1.1 comfort-test fan only**. See the note below |
| [ADR-0012](0012-v1-1-settled-tail-and-detent.md) — V1.1 settled: a 22 mm tail, and the detent unchanged | Settles ADR-0009's tail at 22 mm and keeps the V1 detent | **Accepted**, for the **V1.1 comfort-test fan only**. See the note below |

**Note on ADR-0009, ADR-0010 and ADR-0012** (ADR-0013, decisions 18 and 22):

- They apply to the **V1.1 comfort-test fan only**. They are not decisions about the next fan's design.
- **The glued strip is the last-resort tier.** A glued film strip is a non-printed part, the last of the
  three printing tiers, and is on hold for the fan itself (ADR-0014 rows A1 and D3). It is not fitted
  before the printed alternatives (print coupons C1–C6) have been tried.
- **The code that builds this fan is at the tag `v1-final`,** not on `main`. The print files already exist
  in `print_ready/`.
- Their bodies are frozen and are read as written on 2026-12-18. Where a body says the V1 simulation
  results still apply, or names code that has been removed, ADR-0013 and ADR-0014 (row E1) govern.
- They are retired when the V1.1 comfort test is logged.

This table is an index. The ADR files are the authority: if this page and an accepted ADR disagree, the
ADR is right and this page is to be corrected.

### Decisions still to come

Nothing below is decided, and no code may assume an answer (`CLAUDE.md` §7.2). Each gets its own ADR after
its evidence is in. What is already fixed about each, and what is open, is in
[`../direction.md`](../direction.md).

| Subject | Open questions (ADR-0014 rows) | Waits on |
|---|---|---|
| **Objective** | How wind and effort are combined; where forward wind is counted; the direction weights and the real stroke (B5, B6, B7) | The evening tests |
| **Simulation** | The simulation regime (E6) | The solver spike |
| **Architecture** | Whether the printed seal, open stop and hold work, and the fallback order if not (D1, D2, pending); blade length, count, overlap, tip outline, thickness (D4) | The print coupons |
| **TO formulation** (structure) | Constraints, element type, material model for printed plastic (C4) | — |
| **Optimization** | Design parameterization, optimizer, surrogate models (E6) | — |
| **Measurement** | How "at least as good as a store-bought fan" is measured (A7) | — |

---

## Proposals

None at present.

---

## Retired, rejected and superseded

None of these is in force. They are kept as the record of how the project got here.

| ADR | Title | Date | Status | Record |
|---|---|---|---|---|
| ADR-0011 | V1.1 is the reference fan for V2; how V1 data is used | 2026-12-18 | **Rejected** (operator, 2026-12-18): its claim that the V1 simulation campaign stays valid was refuted by the review, Finding 1 | [`retired/0011-v1-1-reference-fan-and-v1-data-in-v2.md`](retired/0011-v1-1-reference-fan-and-v1-data-in-v2.md) |
| ADR-0008 | The aero BO ranked designs on rigid geometry (flex-blind ranking) | 2026-08-04 | **Retired** by ADR-0013 (2026-12-18) | [`retired/0008-flex-blind-aero-ranking.md`](retired/0008-flex-blind-aero-ranking.md) |
| ADR-0007 | Phase-2 structural TO: per-design 3D SIMP on the solid blade | 2026-08-02 | **Retired** by ADR-0013 (2026-12-18) | [`retired/0007-phase2-per-design-3d-blade-to.md`](retired/0007-phase2-per-design-3d-blade-to.md) |
| ADR-0006 | Unsteady CFD regime: compressible at Mach 1e-9 → incompressible | 2026-08 | **Rejected** (operator, 2026-12-18, by ADR-0013) in favour of the simulation ADR to come. It was never accepted | [`retired/0006-unsteady-cfd-regime-incompressible.md`](retired/0006-unsteady-cfd-regime-incompressible.md) |
| ADR-0005 | Trapezoid blade geometry redesign | 2026-07-29 | **Retired** by ADR-0013 (2026-12-18). Before that, superseded in part by ADR-0009 | [`retired/0005-trapezoid-blade-geometry-redesign.md`](retired/0005-trapezoid-blade-geometry-redesign.md) |
| ADR-0004 | Optimization redo on a 3D objective | 2026-07-26 | **Retired** by ADR-0013 (2026-12-18) | [`retired/0004-optimization-3d-objective-redo.md`](retired/0004-optimization-3d-objective-redo.md) |
| ADR-0003 | Aero-first blade redesign | 2026-07-19 | **Retired** by ADR-0013 (2026-12-18). No ADR file; recorded by reference | [`../archive/blade_architecture_redesign.md`](../archive/blade_architecture_redesign.md) |
| ADR-0002 | V1-slim | 2026-07-02 | **Retired** by ADR-0013 (2026-12-18). Before that, superseded in part by ADR-0004. No ADR file; recorded by reference | [`../archive/plan_v1_slim_latest.md`](../archive/plan_v1_slim_latest.md) |
| ADR-0001 | R11 comprehensive plan | 2026-05-12 | **Retired** by ADR-0013 (2026-12-18). Before that, superseded by ADR-0002 for the V1 scope. No ADR file; recorded by reference | [`../archive/report-final.md`](../archive/report-final.md) |

ADR-0001 to ADR-0003 predate ADR files: each is one of the archived plans, which is the record linked
above. ADR-0004 to ADR-0012 predate the template.

---

## Adding a new decision

1. Copy [`0000-template.md`](0000-template.md) to `NNNN-slug.md` in this folder (next number) with
   **Status: Proposed**. Fill in the evidence and what it supersedes. Add it under **Proposals** above.
2. When the operator accepts it: set its status line, and move its entry to **Decisions in force**. Remove
   the subject from **Decisions still to come** if it settles one.
3. For each ADR it supersedes: point that ADR's status line forward to the new one, `git mv` its file into
   [`retired/`](retired/), move its entry to **Retired, rejected and superseded**, and fix links to it
   (path only).
4. If the operator rejects it: set the status line, `git mv` the file into `retired/`, and move its entry.
5. Update [`../direction.md`](../direction.md) in the same change (`CLAUDE.md` §7.7).

An accepted ADR's body is never edited. A change is a new ADR that supersedes it.
