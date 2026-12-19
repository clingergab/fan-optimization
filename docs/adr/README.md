# Architecture Decision Records (ADRs)

**This is the single entry point for "what is the current design decision?"** The docs in this
repo accumulated across several major pivots (R11 → V1-slim → aero-first redesign → the 3D-
objective redo). To avoid conflicting or confusing guidance, **read the CURRENT decision for
each topic below**, then follow the supersession chain only if you need the history.

**Convention (lightweight, adopted 2026-07-26):** each major design decision is an ADR with a
Status — *Proposed / Accepted / Superseded*. A new decision that overrides an old one names it
under **Supersedes**; the superseded ADR is marked here and forward-points in its own banner.
Long-form legacy docs are retrofitted as ADRs **by reference** in the ledger below rather than
rewritten. We are not back-filling full ADR files for historical decisions — the ledger + the
current-decision table are enough to avoid confusion.

---

## CURRENT decision, by topic — read these

| Topic | Current decision | Where |
|---|---|---|
| **Optimization approach** (objective, fidelity, BO) | **ADR-0004** — redo on a correct 3D objective (CFz thrust, whole-fan periodic cascade, cold-start coarse→fine BO) | [`0004-optimization-3d-objective-redo.md`](0004-optimization-3d-objective-redo.md) |
| **Blade geometry / architecture** | **ADR-0003** — aero-first solid blade (surface-of-revolution, thick rib + thin panel, N_RADIAL_SECTIONS=40) | [`../blade_architecture_redesign.md`](../blade_architecture_redesign.md) |
| **Phase-2 structural TO** | **ADR-0007** — per-design 3D SIMP on each solid blade (freeze aero skin, carve rib/interior); supersedes the 2D representative-rib TO | [`0007-phase2-per-design-3d-blade-to.md`](0007-phase2-per-design-3d-blade-to.md) |
| **V1.1 physical fan** (tail, open stop, seam seal, reference for V2) | **ADR-0009** tail below the pivot (supersedes ADR-0005's r = 0 root in part), settled by **ADR-0012** (22 mm tail; detent unchanged from V1); **ADR-0010** seam strip as the in-plane stop + seal (its detent shift superseded by ADR-0012); **ADR-0011** (proposed) V1.1 as the V2 reference fan and how V1 data is used | [`0009`](0009-v1-1-tail-below-the-pivot.md), [`0010`](0010-v1-1-open-stop-and-seam-seal.md), [`0011`](0011-v1-1-reference-fan-and-v1-data-in-v2.md), [`0012`](0012-v1-1-settled-tail-and-detent.md) |
| **Locked constants** (geometry / kinematics / CFD) | unchanged by the pivot | [`../locks_index.md`](../locks_index.md) |
| **Unsteady CFD regime** | **MACH=1e-9 compressible** (V1, `../locks_index.md §9.4.1`); switch to incompressible **proposed for V2** | [`0006-unsteady-cfd-regime-incompressible.md`](0006-unsteady-cfd-regime-incompressible.md) |
| **Product scope / V1↔V2 split** | unchanged | [`../phase_logs/phase_0_signoff.md`](../phase_logs/phase_0_signoff.md) |
| **V2 roadmap** | ordered plan: decisions D1–D9, workstreams W0–W9 | [`../V2_plan.md`](../V2_plan.md) |
| **V2 / deferred ideas** | backlog | [`../V2_backlog.md`](../V2_backlog.md) |

If two docs seem to conflict, the table above wins.

---

## ADR ledger (supersession chain, newest first)

- **ADR-0012 — V1.1 settled: a 22 mm tail, and the detent unchanged** (2026-12-18). Doc:
  [`0012-v1-1-settled-tail-and-detent.md`](0012-v1-1-settled-tail-and-detent.md).
  **Status: ✅ ACCEPTED.** Settles ADR-0009's tail: 22 mm, boss-wide, bed edge on the bed, chamfered bed
  corner, filleted top corner. Supersedes ADR-0010 decision 1: the detent stays as in V1, and the seam
  strip glued at 144° sets the open angle. The detent holds the fan closed, holds it open against
  closing, and preloads the strip.
- **ADR-0011 — V1.1 is the reference fan for V2; how V1 data is used** (2026-12-18). Doc:
  [`0011-v1-1-reference-fan-and-v1-data-in-v2.md`](0011-v1-1-reference-fan-and-v1-data-in-v2.md).
  **Status: 🕐 PROPOSED.** The V1 CFD campaign stays valid for what it models. It feeds the failure
  classifier, and serves as a prior only if a transfer check (V1 designs re-run in V2's setup) shows the
  rankings agree. V2 trains on its own simulations of the V1.1 geometry. V1.1 (blade 00 shape plus a flat
  control, both on the V1.1 base) is the physical ground truth. Fan 00's data stay labelled as fan 00.
- **ADR-0010 — V1.1: open stop at the design angle, and seam sealing** (2026-12-18). Doc:
  [`0010-v1-1-open-stop-and-seam-seal.md`](0010-v1-1-open-stop-and-seam-seal.md).
  **Status: ✅ ACCEPTED (direction; numbers provisional).** Detent corrected so the click lands at
  13.09°/seam (144°). The half-pitch seam strip is the in-plane stop and seal. Sealing is required if the
  sealed-only test on V1.1 supports it.
- **ADR-0009 — V1.1: a tail below the pivot** (2026-12-18). Doc:
  [`0009-v1-1-tail-below-the-pivot.md`](0009-v1-1-tail-below-the-pivot.md).
  **Status: ✅ ACCEPTED (tail dimensions open).** Supersedes in part ADR-0005's root at r = 0 with
  nothing below the pin. Adds a flat tail (proposed: 25 mm, 12 mm wide) and leaves the optimized blade
  at r ≥ 0 unchanged.
- **ADR-0008 — Aero BO ranked on rigid geometry (flex-blind ranking)** (2026-08-04). Doc:
  [`0008-flex-blind-aero-ranking.md`](0008-flex-blind-aero-ranking.md).
  **Status: ✅ ACCEPTED — known-limitation record.** Annotates ADR-0004 (does NOT supersede it): the V1
  aero BO ranked designs by `J_fan` on the **rigid** blade (the §2.3 "No FSI" lock), but the panel flexes
  5–15 mm under aero (§3.1) and flex is likely **differential** across designs — so the V1 selection
  *order* is unverified against flex. Fidelity gap, not a wrong-objective error. V1 proceeds (the feel
  test judges the real flexing blade); V1.5/V2 action = one-way FSI across a stiffness spread, re-rank
  finalists before any BO redo. Tracked in `../V2_backlog.md`.
- **ADR-0007 — Phase-2 per-design 3D blade TO** (2026-08-02). Doc:
  [`0007-phase2-per-design-3d-blade-to.md`](0007-phase2-per-design-3d-blade-to.md).
  **Status: ✅ ACCEPTED — CURRENT.** Supersedes the Phase-2 TO *approach* of ADR-0001 /
  `report-final.md` (single 2D representative-rib SIMP by symmetry) — the aero-first solid blade
  (ADR-0003) has no single representative rib, so TO runs **per-design 3D SIMP** on each of the
  top-10 winners (freeze the aero skin, carve rib cores + interior). Retires
  `scripts/run_phase2_to.py`. Geometry, locks, and the optimization redo (ADR-0004) are unaffected.
- **ADR-0006 — Unsteady CFD regime → incompressible** (2026-08). Doc:
  [`0006-unsteady-cfd-regime-incompressible.md`](0006-unsteady-cfd-regime-incompressible.md).
  **Status: 🕐 PROPOSED (V2).** Does not change V1. Would supersede the unsteady-tier MACH=1e-9 regime in
  `../locks_index.md §9.4.1` (Round-9 HIGH-12) if accepted — switching the pitching-fan tier from
  compressible-forced-to-MACH=1e-9 to a truly incompressible solver to remove the low-Mach stiffness that
  drives the ~3h eval cost + divergences. From the `docs/audit_2026-08_toolchain_and_approach.md` retrospective.
- **ADR-0004 — Optimization redo on a 3D objective** (2026-07-26). Doc:
  [`0004-optimization-3d-objective-redo.md`](0004-optimization-3d-objective-redo.md).
  **Status: ✅ ACCEPTED — CURRENT.** Supersedes the *optimization approach* of ADR-0001 and
  ADR-0002. Trigger: an audit found the 2D-slice objective was blind to the rib wave and the 3D
  verification measured the wrong force axis (CFx not CFz) — no design was ever optimized for
  wind. Geometry (ADR-0003), locks, and product goal are unaffected.
- **ADR-0003 — Aero-first blade redesign** (2026-07-19). Doc:
  [`../blade_architecture_redesign.md`](../blade_architecture_redesign.md).
  **Status: ✅ ACCEPTED.** The solid surface-of-revolution blade. Geometry is trustworthy and
  unaffected by ADR-0004; only the scoring layer around it was broken.
- **ADR-0002 — V1-slim** (2026-07-02). Doc: [`../plan_v1_slim_latest.md`](../plan_v1_slim_latest.md).
  **Status: ⚠️ SUPERSEDED IN PART** by ADR-0004. Its single-2D-slice optimization was found
  invalid; its V1↔V2 split and non-optimization scope still hold.
- **ADR-0001 — R11 comprehensive plan** (2026-05-12). Doc: [`../report-final.md`](../report-final.md).
  **Status: ⚠️ SUPERSEDED** by ADR-0002 (for V1 scope) — historical reference only. (Ironically
  its multi-fidelity BO *with 3D tiers* is closer to ADR-0004 than V1-slim's 2D-only cut was;
  the 2D-only shortcut is what caused the waste.)

---

## Adding a new decision
Create `adr/NNNN-slug.md` (next number), set **Status**, list what it **Supersedes**, mark the
superseded ADR here and add a forward-pointing banner to its doc, and update the
**current-decision-by-topic** table above. Keep decisions immutable once Accepted — a change is
a *new* ADR that supersedes, not an edit.
