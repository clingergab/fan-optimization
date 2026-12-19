# ADR-0013 — Retire V1: what is kept, fixed, archived and removed

**Status:** Proposed (2026-12-18)
**Supersedes:** nothing; no ADR here is replaced by a new decision on the same subject. Instead this ADR
**retires** ADR-0001 to ADR-0005, ADR-0007 and ADR-0008 (decision 18), and ADR-0006 (proposed since
2026-08) is marked Rejected in favour of the simulation ADR to come.
**Related:** `docs/research/architecture_review_2026-12-18/README.md` (the review),
`docs/research/v1_code_vetting_2026-12-18/README.md` (the vetting ledger),
[`0013-v1-retirement-lists.md`](0013-v1-retirement-lists.md) (every file, by name).

## Context

- The operator's direction (2026-12-18): from now on all code and documentation is correct and follows
  the new decisions. Anything that does not agree with the current direction is archived, and code that
  cannot survive is removed so it can be written again properly.
- The review found the V1 simulation results are not a wind ranking. The vetting then checked every
  module against something independent of its own tests. Of 94 modules, 9 were verified as they stand,
  7 are correct apart from a named defect or leftover, 4 contain verified kernels inside V1-specific
  code, and 74 are defective, tied to decisions that have changed, superseded or dead.
- Of 2,011 tests, about 1,170 exist only for modules in that last group, and several dozen assert
  settings now known to be wrong.
- Old documents are referenced by path from the old code (`plan_R11.md` from 65 code files,
  `report-final.md` from 36), so documents and code have to move in one change.
- Every line of V1 and V1.1 code is preserved by the tag `v1-final` (commit 5823354), which is the code
  that built the V1 fans and the V1.1 print files.

## Decision

1. **Removed code is deleted from `main`, not moved to a `v1/` package.** A `v1/` package would keep
   defective code importable and keep its tests running. Anyone who needs V1 code checks out `v1-final`.
   This replaces the "move to `src/fanopt/v1/`" wording in `CLAUDE.md` §4.2 and in the vetting ledger.
2. **What stays on `main` is only what the vetting ledger marks verified,** plus the modules below that
   are correct apart from a named, small fix.
3. **Kept as they are (9 modules):** `cfd/airfoil_mesh.py`, `cfd/airfoil_shapes.py`, `topopt/fea.py`,
   `topopt/material.py`, `topopt/plate_bending.py`, `topopt/simp.py`, `geometry/thickness_squeeze.py`,
   `geometry/bambu_3mf.py`, `geometry/print_plate.py`.
4. **Kept with a named fix (7 modules).** Each fix is its own change, cites this ADR, and lands with a
   known-answer test:

   | Module | Fix |
   |---|---|
   | `bo/backbone.py` | A single-objective path; the trust region off by default and no longer centred on one objective; every random source seeded |
   | `cfd/correlation.py` | Remove `correlate` (an anti-correlated proxy passes); keep the three rank statistics |
   | `cfd/mesh.py` | Kept frozen as a meshing core; its domain, resolution and whole-fan changes belong to the simulation ADR |
   | `topopt/design_domain.py` | Material frames follow the element (they are transposed today) |
   | `geometry/to_stl.py` | Remove `carved_blade_mesh` and `laplacian_smooth` (they inflate volume by 1.28×); keep `write_binary_stl` |
   | `utils/ledger.py` | Stable hashing of ±0.0 and near-zero values; a later failed row never replaces an earlier good one; numpy integers accepted; a truncated last line does not fail the read; the schema version is checked |
   | `physical/fab_noise.py` | Keep `coefficient_of_variation_pct` only |

   `geometry/bambu_3mf.py` and the two scripts that write print files also get an overwrite guard, since
   print builds are never overwritten.
5. **Verified kernels are extracted, then their source modules are removed (4 modules).** The extraction
   is a move-only change (`CLAUDE.md` §5.4): the functions and their tests move unchanged.

   | Source | Extracted | To |
   |---|---|---|
   | `physical/print_effort.py` | The as-printed mass, inertia and centre-of-mass kernels | `physical/mass_properties.py`, with no import of the V1 blade |
   | `geometry/print_blade.py` | The voxel rebuild and marching-cubes mesh core | `geometry/voxel_mesh.py`, with no import of the V1 detent or tail |
   | `bo/results.py`, `bo/redo_validation.py` | `non_dominated_mask`, `select_diverse`, `ranking_agreement` | `bo/selection.py` |

6. **Removed (74 modules, about 18,000 of 22,200 lines),** by name in the lists file. This includes all of
   the simulation set-up, parsing and objective code, all six SU2 templates in `configs/su2/`, the V1
   blade geometry and its codecs, the fold gate, the detent, tail and seal modules, the manufacturability
   checks, the campaign loops, the structural driver and load cases, the anemometer, IMU, acoustic,
   calibration and click-rig code, and every empty stub and in-package spike module.
7. **Tests follow their modules.**
   - **Kept unchanged:** 15 test files, 237 tests.
   - **Split:** 9 test files, 253 tests. Tests of kept code stay as they are; tests of removed code go.
     Each split is listed test by test in the proposal for that change.
   - **Removed:** 69 test files, about 1,170 tests, which exist only for removed modules.
   - **Script tests** (39 files) follow their script; the audit tests go with the audit gate (decision 10).
   - No surviving test is edited beyond import paths in the move-only extraction.
8. **Scripts.** Kept: `make_bambu_template.py`, `make_print_plate.py`, `gen_benchmark_meshes.py` (its test
   stops writing into `data/`), `run_spike_0_5.py`. The other 41 are removed.
9. **Notebooks.** All 22 are removed from `main`. Two push PASS markers to `main` with a stored secret;
   that secret should be revoked by the operator.
10. **The audit gate is retired.** `docs/retired_phrases.yaml` and `tests/test_audit/` move to the
    archive: 36 of its 37 patterns match nothing, and it bans the names of checks that should exist.
    `CLAUDE.md` §4.3, §5.3, §7.1 and §7.3 are updated to match.
11. **Spike results are withdrawn.** `data/spike_0_6c/` and `data/spike_0_6d/` move to
    `docs/archive/v1_data/` with a note: the 0.6d result records a factor of 1.1e12 against the analytic
    value as an advisory failure with an overall pass.
12. **Campaign data stays as a record.** `data/campaign_trapezoid/` is kept, with its README corrected
    (`mass_kg` is the solid 12-blade assembly) and headed "not wind data".
13. **Documents move to `docs/archive/`,** keeping their file names:
    - the V1 plans and their history: `report-final.md`, `plan_R11.md`, `plan_v1_slim_latest.md`,
      `report-summary.md`, `history/`, `reviews/`, `followups/`;
    - V1 process and specification: `effective_spec.md`, `effective_spec.yaml`, `phase_checklist.md`,
      `proposed_plan_edits_0_6d.md`, `review_process.md`, `locks_index.md`,
      `audit_2026-08_toolchain_and_approach.md`, `blade_architecture_redesign.md`;
    - V1 spikes: every `spike_0_*_protocol.md`, and `phase_logs/spike_0_*.md`,
      `phase_logs/phase_0_signoff.md`, `phase_logs/phase_1_smoke.md`;
    - `V2_plan.md` and `V2_backlog.md`, once the replacement roadmap (decision 15) is accepted.

    `docs/archive/README.md` states that nothing in the archive describes current work.
14. **Staying in place:** `docs/adr/` (all ADRs, as the record), `docs/research/`, `docs/print_guide.md`
    (until V1.1 is printed), `docs/phase_logs/v2_w0_ground_truth.md` and `v2_w1_inertial_effort.md`,
    `docs/images/`, `docs/models/`, `spikes/`, and `print_ready/` (untracked, untouched).
15. **A new roadmap replaces `V2_plan.md`:** `docs/roadmap.md`, following the review's stages R0–R5 and
    the operator's answers of 2026-12-18. It is written as part of carrying out this ADR and accepted by
    the operator before `V2_plan.md` is archived.
16. **Path-only exception for accepted ADRs.** Links in accepted ADRs that point at a moved document are
    updated to its new path. No other character of an accepted ADR changes. Each edited link is listed in
    the change that makes it.
17. **`CLAUDE.md` is updated in the same change** so that it describes the repository as it then is: the
    stack table, §3 (locks), §4.2 (no `v1/` package), §5.3, §7.3, §7.6 (the ledger's rows for removed
    modules are marked removed), §8 and §9.

18. **A fifth ADR status, Retired, and where retired ADRs live.**
    - **Retired** means: the decision was accepted and carried out, and what it governed has been taken
      off `main` without a replacement decision yet. It differs from Superseded, which names the ADR that
      replaces it. When a replacement is later accepted, the retired ADR's status line is pointed forward
      to it.
    - **Retired by this ADR:** ADR-0001 (R11 plan), ADR-0002 (V1-slim), ADR-0003 (aero-first blade),
      ADR-0004 (3D objective), ADR-0005 (trapezoid geometry), ADR-0007 (per-design 3D TO), ADR-0008
      (flex-blind ranking). Each gets the status line "Retired by ADR-0013 (date)".
    - **Not yet retired:** ADR-0009, ADR-0010 and ADR-0012 describe the V1.1 fan, whose print files exist
      and whose comfort test is still to be run. They are retired when that test is logged.
    - **Retired, rejected and superseded ADR files move to `docs/adr/retired/`,** keeping their names, so
      `docs/adr/` holds only decisions in force and proposals. The index lists both groups separately.
      Links to them are updated under the path-only exception (decision 16).
    - `CLAUDE.md` §7.2 and `0000-template.md` list the five statuses.

## Evidence

- **Check of saved data and code (measurement of the repository):** the vetting ledger and its six area
  reports, each of which ran the code against analytic results, hand calculations, conservation
  properties or benchmarks, and the coordinating session's spot-checks listed in the ledger.
- **Calculation:** the keep, fix, extract and remove lists come from the import graph of `main`
  (`0013-v1-retirement-lists.md`). No kept module imports a removed one.
- **Argument only:** that deleting is better than a `v1/` package. The test that would refute it is the
  first time V1 code is needed and checking out `v1-final` proves impractical.

## Alternatives considered

- **Move V1-only code to `src/fanopt/v1/`** (the earlier plan). Rejected: it keeps defective code
  importable and about 1,170 tests running that pin superseded or wrong behaviour.
- **Leave documents in place with a map** (`docs/README.md`, added 2026-12-18). Rejected by the operator:
  documents that disagree with the current direction should not sit beside current ones.
- **Fix modules in place one at a time.** Rejected for the removed group: most encode decisions that are
  open again (objective, architecture, simulation regime), so there is nothing settled to fix them to.
- **Start a new repository.** Rejected: the history, the ADRs, the review and the verified kernels are
  worth keeping in one place.

## Consequences

- `main` shrinks to about 4,200 lines of package code and roughly 500–600 tests. Coverage numbers drop in
  meaning but rise in value: what remains is checked against known answers.
- **Nothing on `main` can build a blade, run a simulation, run a campaign or build a print file** until
  the new modules are written under their ADRs. Rebuilding a V1 or V1.1 print file means checking out
  `v1-final`.
- The solver spike and print coupons are unaffected: they live in `spikes/` and import nothing from `src/`.
- **Existing tests whose pinned behaviour changes** (`CLAUDE.md` §5.4): none are edited. Tests are removed
  with the code they test, and listed by file in the lists file and test by test in each change's
  proposal. What they stop protecting is the V1 behaviour itself, which is preserved at `v1-final`.
- The fixes in decision 4 each change behaviour that an existing test pins (for example the trust-region
  default and one-row-per-design dedup in the ledger). Each fix's proposal lists those tests.
- CI (a separate change) runs the surviving suite on every push.

## Order of carrying it out

1. Extraction of verified kernels (move-only).
2. Removal of modules, templates, scripts, notebooks and their tests; archive of documents and withdrawn
   data; `CLAUDE.md`, the ADR index, `docs/README.md` and the vetting ledger updated; in one change.
3. The fixes in decision 4, one change each, each with its known-answer test.
4. `docs/roadmap.md`, then the archive of `V2_plan.md` and `V2_backlog.md`.

## Open

- Whether `docs/print_guide.md` and `docs/models/` are archived once V1.1 is printed.
- Whether `cfd/mesh.py` survives the simulation ADR or is rewritten for the new blade and domain.
- The new modules (objective, simulation, blade geometry, fold and seam checks, structure, measurement,
  campaign loop) are decided by their own ADRs, each after its spike results.
