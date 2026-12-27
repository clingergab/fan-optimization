# Architecture Decision Records (ADRs)

**This is the index of the project's decisions.** A decision is in force only if it is in the first table
below. For the direction as a whole (what is decided, what is a working assumption, what is waiting on a
test, what is open) read [`../direction.md`](../direction.md), which cites these records row by row.

## Rules (operator, 2026-12-18; binding text in `CLAUDE.md` §7.2)

- Decisions are ADRs in this folder, written from [`0000-template.md`](0000-template.md).
- An ADR is accepted before code depends on it. Only the operator accepts or rejects one.
- **Acceptance is the operator saying so in words.** The status line records the date and quotes the
  words. Merging a pull request is not acceptance.
- Code and documents may not depend on a row that an ADR marks Pending, Working assumption or Open.
- A companion file of an ADR (for example a lists file) is an execution record, not part of the frozen
  decision, and says so at its top.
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
| [ADR-0013](0013-v1-retirement.md) — Retire V1: what is kept, fixed, archived and removed | 16 modules stay on `main` (5 verified, 5 kept frozen until a listed change, 6 with a named fix); verified kernels were extracted from 4 more into 3 new modules; 74 modules, every SU2 template, 43 scripts and all notebooks were removed with their tests; V1 documents moved to [`../archive/`](../archive/README.md); ADR-0001 to 0005, 0007 and 0008 were retired and ADR-0006 rejected. File lists (an execution record, not part of the decision): [`0013-v1-retirement-lists.md`](0013-v1-retirement-lists.md). Where the outcome differs from the ADR's text: [the execution record](../research/adr_0013_execution_2026-12-18/README.md) | **Accepted** by the operator on 2026-12-19 in its amended text ("accept the revision"); the first draft on 2026-12-18 ("yep im ok with both ADRs"). Removed code is preserved at the tag `v1-final`. Still to do under it: the six named fixes (its decision 4), `docs/roadmap.md` (its decision 15) and the archiving of `V2_plan.md` and `V2_backlog.md` that follows the roadmap |
| [ADR-0014](0014-direction-baseline.md) — Direction baseline: the operator's statements of 2026-11-25 to 2026-12-19 | What the fan is, what is being optimized and how the work is done, as rows marked Decided, Working assumption, Pending or Open, each Decided row tied to the operator's words (quoted verbatim in its appendix). Summarised row for row in [`../direction.md`](../direction.md) | **Accepted** (operator, 2026-12-19: "otherwise i think im good with the ADR", after one change: the pivot pin may be a non-printed part). Only its rows marked Decided are decisions; the others are working assumptions, pending or open |
| [ADR-0009](0009-v1-1-tail-below-the-pivot.md) — V1.1: a tail below the pivot | The V1 blade is extended below the pin with a flat tail that rests in the palm | **Accepted**, for the **V1.1 comfort-test fan only**. See the note below |
| [ADR-0010](0010-v1-1-open-stop-and-seam-seal.md) — V1.1: open stop at the design angle, and seam sealing | A strip across each seam to stop the fan at its design angle and seal the gaps. Its first decision (moving the detent) was superseded by ADR-0012 | **Accepted**, for the **V1.1 comfort-test fan only**. See the note below |
| [ADR-0012](0012-v1-1-settled-tail-and-detent.md) — V1.1 settled: a 22 mm tail, and the detent unchanged | Settles ADR-0009's tail at 22 mm and keeps the V1 detent | **Accepted**, for the **V1.1 comfort-test fan only**. See the note below |
| [ADR-0015](0015-simulation.md) — Simulation: an incompressible flow solver, checked against known answers, run on blades in their fan | How a simulation is run and checked: SU2's incompressible solver; forces in newtons; every time step checked for convergence, failed runs discarded; one mesh recipe with its error measured; never a single blade; 3D only; pace not assumed; results per stroke; a published plate experiment kept as a test; what every run saves. Until the simulation has reproduced measured differences between printed fans it may be used to explore, and nothing is built on it (row S19, which settles ADR-0014 rows E3 and E5) | **Accepted** (operator, 2026-12-22: "i accept ADR 15"). Only its rows marked Decided are decisions. Open in it: whole fan or a few blades (S11), the real stroke and turning axis (S14), bending (S16), how wind forward is scored (S22) |
| [ADR-0016](0016-exploration-ribs-membrane-and-bending.md) — Exploration alongside the main line: ribs with a membrane, bending in the simulation, free tools only | A fan of printed ribs with a membrane is explored beside the rigid-blade line, starting with two printed rib sets with glued cloth (flat against turned 45°); simulation tools stay free and open-source; bending is explored as a spike, first by prescribed bending in SU2; cloth is tested on prints, not simulated. It changes no row of ADR-0014 or ADR-0015: the materials rule (A1) and the choice between blades and ribs stay open for the architecture ADR | **Accepted** (operator, 2026-12-26: "ok i accept the ADR"). Only its rows marked Decided are decisions (X1, X2, X6, X7). Open in it: blades or ribs and the materials rule (X3, X4), a printed membrane (X5), optimizing on printed fans (X11) |

**Note on ADR-0009, ADR-0010 and ADR-0012** (ADR-0013, decisions 18 and 22). This note describes; it
does not amend them. An accepted ADR is changed only by a later accepted ADR, through its status line.

- They apply to the **V1.1 fan only**. They are not decisions about the next fan's design.
- **The V1.1 fan has not been printed.** Its flat version is to be printed once, without the glued strip,
  as a test of the tail (ADR-0014 row H1): the operator left the choice to Claude, so this is a
  working assumption, not an operator decision. The test is defined in `spikes/2026-12-tail-test/README.md`.
- **The glued strip is not part of any fan design.** For the next fan, a
  non-printed seal is used only if it is found that there is no printed way (ADR-0014 rows A1 and D3,
  which quote the operator). For the V1.1 fan, ADR-0010 decisions 2–3 and ADR-0012 call for the strip;
  it is not fitted to the tail-test print (row H1).
- **Where they disagree with later decisions:** ADR-0009's section "Why the V1 optimization results still
  apply" is contradicted by ADR-0013 (the V1 results are not trusted as wind data; ADR-0014 row E1). All
  three name ADR-0011, which is rejected, and code that has been removed. ADR-0014 says how it relates
  to them ("Relation to ADR-0009, ADR-0010 and ADR-0012") and, if accepted, supersedes them in part; their
  status lines are pointed forward then, not before.
- **The code that builds this fan is at the tag `v1-final`,** not on `main`. The print files already exist
  in `print_ready/`.
- Under ADR-0013 (decision 18 and "Open") they are retired when the V1.1 comfort test is logged. That
  test is the tail test of ADR-0014 rows H1 and H2 (`spikes/2026-12-tail-test/README.md`).

This table is an index. The ADR files are the authority: if this page and an accepted ADR disagree, the
ADR is right and this page is to be corrected.

### Decisions still to come

Nothing below is decided, and no code may assume an answer (`CLAUDE.md` §7.2). Each gets its own ADR after
its evidence is in. The rows are those of ADR-0014; the state of every row is in
[`../direction.md`](../direction.md).

| Subject | Rows of ADR-0014 not yet decided | Waits on |
|---|---|---|
| **Objective** | How wind and effort are combined (B5, open); how far from the fan and over how large a zone forward wind is counted (B6, open); the direction weights and the real stroke (B7, open); effort weighted by direction (B3, working assumption) | Evening tests T1 (the stroke video), T2 (up against down) and T9 (the tuft test) |
| **Simulation** (what ADR-0015 left open) | Whole fan or a few blades; the real stroke and turning axis; whether bending is simulated; the turbulence model and mesh recipe for the real blade (ADR-0015 rows S5, S9, S11, S14, S16) | The side-on stroke video; the first blade of the new architecture; the comparison with printed pieces |
| **Architecture** | Whether the printed seal, open stop and hold work (D1, pending); the order of seals to try if they do not (D2, open); blade length, count, overlap, tip outline, thickness (D4, open); whether a co-printed flexible part counts as printed (D5, working assumption); whether the pin may be non-printed (A9, open) | The print coupons C1–C6 |
| **The grip** | A tail below the pivot that rests in the palm (A3, pending) | The tail test: the flat V1.1 fan against fan 00 (H1, H2; `spikes/2026-12-tail-test/README.md`) |
| **TO formulation** (structure) | What TO varies (C2, open); constraints including the seam-gap figure, element type, material model for printed plastic (C4, open) | — |
| **Optimization** | Design parameterization, optimizer, surrogate models, how AO and TO are coupled (E6, open) | — |
| **Measurement** | How "at least as good as a store-bought fan" is measured (A8, open); whether and when a swing rig is built (E4, open: deferred by the operator) | The evening tests (how repeatable hand measurements are) |
| **For the operator** | Lights in a later version (A5, to be confirmed); the working rules F5 and F6 | The operator |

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
2. When the operator accepts it in words: set its status line, with the date and the operator's words
   quoted, and move its entry to **Decisions in force**. Remove the subject from **Decisions still to
   come** if it settles one. A merged pull request is not acceptance.
3. For each ADR it supersedes: point that ADR's status line forward to the new one, `git mv` its file into
   [`retired/`](retired/), move its entry to **Retired, rejected and superseded**, and fix links to it
   (path only).
4. If the operator rejects it: set the status line, `git mv` the file into `retired/`, and move its entry.
5. Update [`../direction.md`](../direction.md) in the same change (`CLAUDE.md` §7.7).

An accepted ADR's body is never edited. A change is a new ADR that supersedes it.
