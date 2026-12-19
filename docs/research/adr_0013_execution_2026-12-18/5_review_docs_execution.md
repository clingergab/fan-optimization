# ADR-0013 execution 5 — independent review of the document side of step 2

**Date:** 2026-12-18/19. **Branch reviewed:** `adr-0013/step2` at `10bc86c`, against `pre-step2`
(`2b7dfae`, the state of `main` before the change). **Scope:** `docs/`, `data/`, `README.md`,
`CLAUDE.md`, against ADR-0013 decisions 10–18 and 20–22, "Staying in place" and "Open", ADR-0014,
`docs/direction.md`, `CLAUDE.md` §7.2/§7.3/§7.6/§7.7 and the sweep `1_docs_sweep.md`. Nothing was edited
except this file. Code, tests and plumbing are another reviewer's scope and are touched here only where a
document states a fact about them.

How each check was made is given with it. "Verified" means a command was run or a file was opened on this
branch; nothing is taken from commit messages.

## Summary

- The moves, deletions, ADR status lines, path-only fixes, ADR-0014 acceptance, the index and the archive
  READMEs match ADR-0013. No accepted ADR body was changed beyond status lines and listed path fixes.
- Three findings are rated BLOCKER:
  1. `docs/adr/0013-v1-retirement-lists.md` states test counts and an audit-test location that are false
     on this branch (it says 23 files / 319 tests with `tests/test_audit/` "still in place"; the tree
     has 21 files / 315 tests and the audit tests are in `docs/archive/audit_gate/`).
  2. Decision 21's copy of the notebook run settings and Drive folder names into
     `data/campaign_trapezoid/README.md` was not done; that README carries a placeholder. The values
     are preserved in `3_notebook_settings_salvage.md`, and the README says so honestly.
  3. `data/README.md` says "The campaign README says where they are" about the untracked raw output; the
     campaign README does not (that is the placeholder section).
- The rest are SHOULD-FIX or NOTE, the most consequential being that `CLAUDE.md` §7.6/§9 as rewritten
  literally forbids building on the three newly extracted modules and on any future module.

## 1. Moves and deletions against the ADR

Method: `git diff --name-status -M pre-step2...adr-0013/step2 -- docs data README.md CLAUDE.md tests/test_audit`,
and a comparison of the tracked file sets before and after.

| Decision | Named by the ADR | Done |
|---|---|---|
| 10 | `docs/retired_phrases.yaml`, `tests/test_audit/` to the archive | Yes: `docs/archive/audit_gate/retired_phrases.yaml`, `docs/archive/audit_gate/test_audit/{__init__,test_audit_scope,test_no_stale_architecture_refs}.py`, all R100 |
| 11 | `data/spike_0_6c/`, `data/spike_0_6d/` to `docs/archive/v1_data/` with a note | Yes: 8 files, all R100; `docs/archive/v1_data/README.md` added |
| 13 | `report-final.md`, `plan_R11.md`, `plan_v1_slim_latest.md`, `report-summary.md`, `history/`, `reviews/`, `followups/` | Yes, R100 (history: v1–v7; draft deleted under decision 20) |
| 13 | `effective_spec.md`, `.yaml`, `phase_checklist.md`, `proposed_plan_edits_0_6d.md`, `review_process.md`, `locks_index.md`, `audit_2026-08_…`, `blade_architecture_redesign.md` | Yes, all eight, R100 |
| 13 | every `spike_0_*_protocol.md`; `phase_logs/spike_0_*.md`, `phase_0_signoff.md`, `phase_1_smoke.md` | Yes: 10 protocols, 11 spike logs, 2 phase logs, R100 |
| 13 | `V2_plan.md`, `V2_backlog.md` once the roadmap is accepted | Not moved (correct: the roadmap does not exist). See item 10 |
| 20 | delete `docs/models/` (3 STL), `docs/images/print_checks/` (2 PNG), `docs/history/report-draft.md` | Yes. `report-draft.md` and `report-v7.md` have the same blob id (`6293274…`) at `pre-step2`, so "byte-identical" is true |
| 21 | `data/phase3_sweep/` to `docs/archive/v1_data/`; new `data/README.md` | Yes (R100; README added) |
| 18 | retired/rejected ADR files to `docs/adr/retired/` | Yes: 0004, 0005, 0006, 0007, 0008, 0011 |

- **Moved or deleted but not named by the ADR:** nothing.
- **Named but not moved or deleted:** only `V2_plan.md` / `V2_backlog.md`, as the ADR's own condition requires.
- **Staying in place (decision 14):** `docs/adr/`, `docs/research/`, `docs/print_guide.md`, the two
  `v2_w*` phase logs, `docs/images/` (three PNGs), `data/campaign_trapezoid/`, `data/stage4_to/`,
  `data/v2_w1/` are all at their old paths. Verified from the two file listings.
- **Moved files whose content changed:** only the five retired ADRs 0004–0008 (R098, R096, R082, R091,
  R090); every other move is R100, including ADR-0011. Their changes are classified in item 2.
- **Leftover in the working tree (not in git):** `data/spike_0_6d/meshes/` (an empty, ignored directory)
  and `tests/test_audit/__pycache__/`. Neither is tracked; a fresh clone has neither. NOTE.

## 2. ADR bodies are frozen

Method: `git diff -U0 pre-step2:docs/adr/<f> HEAD:docs/adr/retired/<f>` for each moved ADR;
`git diff --stat` for those that stayed.

- **Unchanged (empty diff):** ADR-0009, ADR-0010, ADR-0012 (all still "✅ Accepted (operator,
  2026-12-18)"), `0000-template.md`, **ADR-0013 itself** (status "Accepted (operator, 2026-12-18)…", not
  one character of its text altered by this change), ADR-0011 (R100; its status line already read
  "Rejected (operator, 2026-12-18)").
- **Every changed line in 0004–0008, classified:**

| ADR | Lines | Class | Check |
|---|---|---|---|
| 0004 | 5 | status line: "Retired by ADR-0013 (2026-12-18). Before that: Accepted (2026-07-26)" | date matches the file's own Date row |
| 0004 | 8 (two paths), 9 | path-only: `locks_index.md` → `docs/archive/locks_index.md`; `phase_logs/phase_0_signoff.md` → `docs/archive/phase_logs/…`; `(README.md)` → `(../README.md)` | all three targets exist |
| 0005 | 3–4 | status line ("Retired by ADR-0013 (2026-12-18). Before that: Accepted (operator, 2026-07-29); superseded in part by…") and link `(../0009-…)` | target exists |
| 0005 | 6, 7, 153 | path-only (`report-final.md`, `locks_index.md`, `effective_spec.*` → `docs/archive/…`) | exist |
| 0006 | 3 | status line: "Rejected (operator, 2026-12-18, by ADR-0013) in favour of the simulation ADR to come. Before that: Proposed (2026-08, …)" plus a path fix | matches the ADR-0013 header |
| 0006 | 5, 15, 35, 47, 50 | path-only | exist (0006 was never accepted, so not frozen anyway) |
| 0007 | 3 | status line: "Retired by ADR-0013 (2026-12-18). Before that: Accepted (2026-08-02)." | |
| 0007 | 4, 9, 41, 71 | path-only (`report-final.md`) | exists |
| 0008 | 3 | status line: "Retired by ADR-0013 (2026-12-18). Before that: Accepted (2026-08-04) — …" | |
| 0008 | 5 (twice), 11 | path-only (`report-final.md`) | exists |

- **"Anything else":** none. No BLOCKER here.
- **Decision 16's listing requirement** ("Each edited link is listed in the change that makes it"): commit
  `6f0aa2e` lists the same lines found above. Met.
- **Decision 18 against the status lines:** 0004, 0005, 0007, 0008 are "Retired by ADR-0013 (2026-12-18)";
  0006 is Rejected; 0001–0003 have no files and are recorded as Retired in the index. The lines add
  "Before that: Accepted (…)", which the ADR's wording ("Retired by ADR-0013 (date)") does not ask for but
  does not forbid. NOTE.
- **Not fixed, and said so:** references to `V2_plan.md` / `V2_backlog.md` in 0006, 0008 and 0011, which
  have not moved. Correct.
- A link check of the six retired files found no broken Markdown link. Their backticked paths to removed
  code are left as written, as the sweep prescribed.

## 3. ADR-0014

- Diff of the file: one line, `**Status:** Proposed (2026-12-18)` → `**Status:** Accepted (operator, 2026-12-18)`. Body untouched.
- Index: "**Accepted** (operator, 2026-12-18). The baseline every later ADR cites". Consistent.
- `docs/direction.md` decision log: "The direction baseline: sections 1–4 above. Accepted by the operator | ADR-0014";
  header "Last updated: 2026-12-18 (ADR-0014 accepted; ADR-0013 carried out)". Consistent.

## 4. The ADR index (`docs/adr/README.md`)

- **Every ADR file appears once, with its own status:** 0009, 0010, 0012, 0013, 0014 under "Decisions in
  force" (all Accepted in their files); 0004, 0005, 0007, 0008 (Retired), 0006, 0011 (Rejected) under
  "Retired, rejected and superseded"; 0001–0003 recorded by reference. `0013-v1-retirement-lists.md` is
  linked from the ADR-0013 row. Verified against `ls docs/adr docs/adr/retired` and each status line.
- **Links:** every Markdown link resolves (script, item 9).
- **"Decisions in force" contains nothing retired.** Yes.
- **Decision 22's scope wording:** present. "They apply to the **V1.1 comfort-test fan only**"; "**The
  glued strip is the last-resort tier.**"; "**The code that builds this fan is at the tag `v1-final`**".
- **Open decisions against ADR-0014's Open section** ("Rows B5, B6, B7, C4, D4 and E6, and the Pending rows
  A3, D1 and D2"): the table covers B5, B6, B7, E6 (twice), D1, D2, D4, C4 and adds A7's measure.
  **A3 (the grip tail, pending the V1.1 comfort test) is not in the table.** SHOULD-FIX (F7).
- The Objective row says it "Waits on: The evening tests"; ADR-0014 gives B6 as "Open (stroke video, tuft
  survey)". NOTE.
- The ADR-0013 row's counts (16 kept; 4 extracted into 3; 74 removed; 43 scripts) agree with the tree:
  19 modules under `src/fanopt/`, 2 scripts.

## 5. `CLAUDE.md`

Method: full diff against `pre-step2`; each hunk compared with sweep §6 and ADR-0013 decisions 10, 17, 18.
Section numbers: the heading list differs only in two titles ("5.3 Audit gate (retired)", "7.3 Direction,
roadmap and archive boundaries"); no number changed. Every path `CLAUDE.md` names exists, except
`docs/roadmap.md` (described as to be written) and generic placeholders.

| Passage | On the sweep's list? | Meaning changed beyond making it true? |
|---|---|---|
| Intro: roadmap is `docs/roadmap.md` "to be written"; review's roadmap section "stands in" | Yes | No. The stand-in wording was already in `docs/direction.md` §8 |
| §1.2: "V1 is retired" bullet; roadmap/V2 plan sentence | Yes | No |
| §2 stack table (Language, Scripts, Geometry, CFD, Optimization, Structural, Print, Persistence) | Yes | No. Each claim checked: 2 scripts; Gmsh used by `cfd/mesh.py`, `cfd/airfoil_mesh.py`; no `cadquery` import in `src/` or `scripts/`; `PrintMassModel` is in `physical/mass_properties.py` |
| §3: "No V1 lock is in force on `main`"; a value is locked when its ADR is accepted | Yes | No. Kept: "Don't reverse a lock in code without a superseding ADR" and the drift rule |
| §4.2: no `v1/` package; parentheticals on templates and notebooks | Yes | No (decision 1) |
| §4.3: locked constant lives in the owning module; gate retired, "the rule stands and is checked in review" | Yes | No |
| §4.5: examples now `topopt/material.py` / `topopt/fea.py` | Yes | No. True: `fea.py` imports `fanopt.topopt.material`; `material.py` imports only numpy |
| §5.2: "(for example gmsh, BoTorch)" | FEniCSx only | SU2 also dropped from the examples. Harmless. NOTE |
| §5.3: retired; explanatory sentence on what keeps documents in step | Yes | No rule added |
| §7.1: step 3 retired, number kept; "If any of 1, 2 or 4 fails" | Yes | No |
| §7.3: rewritten | Yes | Drops the operator-authorised additive-edit exception for `report-final.md` in favour of "Nothing under `docs/archive/` is edited" (sweep asked for exactly that). **Adds** a rule for `docs/direction.md` ("Claude edits it only to record what the operator decided…") not on the sweep's list; it follows from ADR-0014 F8 and §7.7. NOTE |
| §7.6: record, verdicts, import rule, update rule | Partly | **Yes, see F4.** The sweep asked for "removed" to be added, the D4 conflict settled, and "or removes". The rewrite also widens "a V1 module" to "a module" and leaves the outcome "kernels extracted" with no rule |
| §7.8: "No self-attribution, anywhere" | Sanctioned addition | — |
| §8: five rows added, six removed, two generalised | Three rows asked for | Extra rows "A change to the direction" and "A module's vetting outcome" restate §7.7 and §7.6. Rows "New CadQuery primitive" and "New Pareto objective" dropped without replacement (their targets are removed). NOTE |
| §9: archive bullets; audit bullet removed; attribution bullet widened; V1-constraints bullet rewritten | Yes | **Two new "don't"s** not on the sweep's list: "Don't treat anything under `docs/archive/` or `docs/adr/retired/` as a plan, a rule or a result" (follows decision 13) and "Don't carry a V1 design constraint into new design work as if it were a rule" (the sweep offered "Remove, or keep one line saying V1 constraints live at `v1-final`"; this goes further, in the direction ADR-0014 D4 points). NOTE. The §9 vetting bullet is part of F4 |

**No rule was weakened or dropped that the sources do not call for.** One rule became wider than intended (F4).

Pre-existing text in `CLAUDE.md` §1.1, not touched by this change, that differs from the direction (F5, F6):

- line 29–30: "wind forward (base to tip) over continuous up-and-down swinging, per unit of effort over
  the same time". ADR-0014 B5 leaves the combination open ("a ratio, a Pareto front, or wind at fixed effort").
- lines 42–44: Tier 3 "Only when printed tests have shown Tiers 1–2 cannot give a fan that folds and opens
  without gaps." ADR-0014 A1 has a second condition: "or cannot reach A7" (at least as good as a
  store-bought fan).

## 6. Documents that stay, against the direction and the tree

Read in full: root `README.md`, `docs/README.md`, `docs/direction.md`, `data/README.md`,
`data/campaign_trapezoid/README.md`, `docs/archive/README.md`, `docs/archive/v1_data/README.md`, the
vetting ledger, the ADR index. Read as diffs plus top notes: `docs/print_guide.md`, `V2_plan.md`,
`V2_backlog.md`, both phase logs, the review README, the seam-options README. `docs/print_guide.md` body
was additionally scanned for unmarked statements about wind, simulation, scripts and plans.

**Against the direction:**

- Wind is "wind forward" wherever it is defined (`README.md` 4, 27–28; `data/README.md` 12;
  `CLAUDE.md` 29). No document defines it as air at the holder's face or everything leaving the fan.
- No staying document presents V1 results as wind data, fixes blade count or length for the next fan,
  makes mass a goal, or treats the glued strip as part of the design. "structure optimization" does not
  appear in the current documents (grep).
- `README.md` line 3: "A folding hand fan, ideally built entirely by 3D printing, comfortable to hold and
  swing" — "ideally" is there, the owner's condition (A1: "as long as that gives a truly optimized fan")
  and the benchmark are not. It links to `docs/direction.md`. SHOULD-FIX (F8).
- `README.md` 31–32: "Only code that was checked against something independent of its own tests stays on
  `main`." True, but six of the kept modules were found defective or carry leftovers and their fixes have
  not landed (ledger: "Fix not yet made" × 6). The sentence reads as "what stays is sound". NOTE (F12).

**Facts checked against the tree (all true unless listed below):** tag `v1-final` = `5823354`; 19 modules;
2 scripts; `.github/workflows/tests.yml` exists and its install line matches the Quick start apart from
`pytest-timeout` and the CPU torch wheel; the five extras `bo,cfd,topopt,stl,dev` exist; the three images
exist; the campaign counts (295 + 243 + 300 = 838 rows; 805 designs; 751 finite; 87 NaN; 179 / 610 / 49;
33 knobs; `blade_count` 12 in every row; first `mass_kg` 0.358); `stage4_to` (8 designs; design 00
`converged: false`, `screen_passed: false`, 9.81 mm inertial tip deflection); `v2_w1` (23 samples; RMSE
0.113 g; 750 rows in the CSV); "sixteen sub-reports" in the review folder.

**False or inaccurate on this branch:**

- F1 (BLOCKER) `docs/adr/0013-v1-retirement-lists.md`, see item 7a.
- F3 (BLOCKER) `data/README.md` 25–26: "Not tracked in git: the per-design simulation output, meshes and
  structural density fields. The campaign README says where they are." It does not: that is its
  placeholder section (lines 41–48). Only `My Drive/fanopt` for the ledger itself is named (line 17).
- F9 (SHOULD-FIX) `data/README.md` 20: "838 rows, one per simulated blade design". There are 838 rows and
  805 designs (the campaign README beside it says so).
- F13 (NOTE) `docs/README.md` 40, `docs/print_guide.md` top note, `v2_w0_ground_truth.md` top note cite
  "`direction.md` D3". D3 is a row of ADR-0014; `direction.md` only cites it as "[D3]" in section 4.

**Notes at the top, bodies not rewritten:** verified by diff for `V2_plan.md`, `V2_backlog.md`, both phase
logs, the review README and the seam-options README: each diff is one inserted block after the title and
nothing else. `docs/print_guide.md` (not a record; decision 22 asks for its rebuild commands to be marked)
has a top note plus twelve in-place bracketed marks "[2026-12-18: …]" and one sentence about
`docs/models/` reworded; no measured value changed. The vetting ledger's rows **were** rewritten, which
decisions 17, 19 and 22 call for; see item 7.

## 7. The vetting ledger

Method: `find src/fanopt -name '*.py' ! -name __init__.py` (19 modules) against every row; rows against
decisions 3, 4, 5.

- **(a) Against the tree:** all 19 modules on `main` have a row whose outcome says they are on `main`
  (5 "Kept — verified", 5 "Kept frozen", 6 "Kept with fix", 3 "Kernels extracted here"). No row marked
  kept names a missing module; no row marked removed names a present one. No disagreement.
- **(b) Against decisions 3–5:** every module is in the group the ADR puts it in, with the ADR's fix or
  change text. The four extraction sources and the "as carried out" gaps (required `span_bounds`,
  `blade_sheet` not extractable, thresholding not extracted, 79 % coverage) are stated. No disagreement.
- **Totals** line (16 + 4 → 3 + 74 of 94) agrees with the ADR. Scripts 2 of 45, notebooks 0 of 22: agree.

Remarks:

- F4 (SHOULD-FIX): the three new modules' rows read "verified kernels | **Kernels extracted here**". The
  outcome key (ledger 91–98) and `CLAUDE.md` §7.6 (line 409 onward) say what may be built on for "kept —
  verified", "kept frozen", "kept with fix" and "removed", and nothing for this fifth outcome.
  `CLAUDE.md` §9 (473–474) then says "Don't build on a module that the vetting ledger does not mark
  \"kept — verified\"". Read literally, `bo/selection.py`, `geometry/voxel_mesh.py` and
  `physical/mass_properties.py` may not be built on, nor may any module written later under a new ADR
  (it has no row). ADR-0013 decision 5 extracted those kernels so they could be used. The ledger's own
  line 24 still gives the older form of the rule ("until its row here says `verified`").
- F14 (NOTE): the rewritten rows dropped some diagnostic text the old Action column held (for example
  `blade_topopt.py`: "inertial load held at full-solid mass; unreachable target reported as converged";
  `loadcases.py`: "pivot, gravity, centripetal term, measured stroke"; `blade_fea_mesh.py`: "20 mm clamp,
  skin tagging, element order"). It remains in the area reports.

### 7a. The lists file (`docs/adr/0013-v1-retirement-lists.md`)

This file was rewritten by the change (378 insertions, 154 deletions). It is the companion of an accepted
ADR; its header says it was "regenerated after the removal (step 2) so that they state what was done" and
its last section lists the differences from the accepted version. Whether a companion of a frozen ADR may
be regenerated is the owner's call (F11, NOTE); the differences are disclosed.

What is false in it on this branch (F1, BLOCKER):

- line 240: "| **Collected at the end of step 2** | **23** | **319** |"
- line 242–243: "The 23 files include the two under `tests/test_audit/` (4 tests), which are still in
  place and move with the audit gate (decision 10)."
- lines 442–446: "### Still in place, for the document half of step 2 (decision 10) — `tests/test_audit/__init__.py` …"
- line 456: "`pytest --cov=fanopt`, 319 tests: 96 % overall."
- line 477: "**`main` holds 319 tests after step 2**"

On this branch `tests/test_audit/` has no tracked file (it is in `docs/archive/audit_gate/test_audit/`),
there are 21 test files, and `python3 -m pytest --collect-only -q` reports "315 tests collected". The file
was written for the code half before the two halves were combined and was not updated.

## 8. Withdrawn data and the archive READMEs

Every number in `docs/archive/v1_data/README.md` was compared with the JSON beside it:

| Quoted | File value | OK |
|---|---|---|
| `closed_form_ia_nondim` 0.0902 | 0.09019807… | yes |
| `recovered_ia_nondim_f1` 1.01e11 | 101475301397.8 | yes |
| `closed_form_factor_f1` 1,111,220,505,635 | 1111220505635.2998 | yes |
| `closed_form_factor_tol` 2.0; `closed_form_advisory_ok` false; `freq_consistency_passed` true; `overall_passed` true | same | yes |
| "agreed … to 2.5 %" | `freq_consistency_rel_diff` 0.02485 | yes |
| 0.6c: `mach_value: 1e-09`, `FREESTREAM_PRESS_EQ_ONE`, 1,000 time steps, `overall_passed: true`, `v1_scope_note` | same | yes |
| phase 3: `passed` true, `r2` 0.9638, `kendall_tau` 0.7333, six designs, threshold 0.4 | same | yes |
| `unsteady_rms` "between 4.0e13 and 1.8e14" | 4.04e13 to 1.75e14 | yes |

`docs/archive/README.md` is headed "retired documents. Nothing here describes current work" and says "**Do
not follow anything in this folder as a plan, a rule or a result.**" Clear. Its contents table matches the
folder. "near-copies" for `report-final.md` / `plan_R11.md` is fair (7 insertions, 79 deletions apart).

## 9. Links

Method: a script extracted every relative Markdown link and every backticked path from the item-6
documents, `CLAUDE.md`, the index, ADR-0013, ADR-0014, the template, ADR-0009/0010/0012 and the six
retired ADRs, and tested each against the tree.

- **Relative Markdown links that do not resolve: none (0) in any of these files.**
- **Promised but absent:** `docs/roadmap.md` — named in `README.md` 40, `CLAUDE.md` 7, 69, 354, 454,
  `docs/README.md` 27–28, `docs/direction.md` 109, 134, `docs/adr/README.md` 35, `docs/archive/README.md`
  46, the review README note, both `V2_*` notes, ADR-0013. Every mention says it is to be written or not
  yet accepted, except `CLAUDE.md` 454 (§8 row: "The stages of work | `docs/roadmap.md` (operator accepts
  changes, §7.3)"), which does not. NOTE (F15).
- **Described as "at tag `v1-final`" or removed:** `scripts/build_print_blades.py`, `blade_detent.py`,
  `schema.py`, `calibrate_print_mass.py`, `rerank_v1_effort.py`, `print_effort.py`,
  `fanopt.bo.blade_codec.decode`, `fanopt.cfd.blade_verify.load_campaign_rows` — each is marked so where
  it appears in `README.md`, the print guide (note and in-place marks), the `v2_w1` note, the seam-options
  note and the campaign README.
- **Untracked by design:** everything under `print_ready/`; `data/stage2_probe/…` (the review note says
  "was never tracked in git").
- **Unresolved and unmarked, inside frozen or dated text (left as the sweep prescribed):** removed code
  paths in ADR-0009 line 47, ADR-0010 line 59, ADR-0012 line 23, the retired ADRs, the `v2_w1` body, the
  ledger's spot-check table, and old document paths inside `V2_plan.md` / `V2_backlog.md` bodies. Each
  file's top note or the index covers them.

## 10. Left undone

- **Decision 15 (`docs/roadmap.md`): not written.** Said plainly everywhere it is mentioned ("Not written
  yet", "to be written", "Still to do under it"). ADR-0013's own order puts it at step 4, after the
  fixes. Honest.
- **Decision 13, last bullet (`V2_plan.md`, `V2_backlog.md`): not archived,** correctly, since the roadmap
  is not accepted. Each has a dated top note; `docs/README.md` §2 and `docs/archive/README.md` "Not here
  yet" say so. Honest.
- **Decision 21, third bullet: not carried out as written (F2, BLOCKER).** The decision: "the run settings
  and Drive folder names that exist only in notebook cells are copied into
  `data/campaign_trapezoid/README.md`". What exists: the values were copied, before the notebooks were
  deleted, into `docs/research/adr_0013_execution_2026-12-18/3_notebook_settings_salvage.md` (campaign,
  probe, fine re-run and structural settings; thirteen Drive folder names; credential locations with no
  value). The campaign README has a section headed "Run settings and Drive folder names (from the
  notebooks)" that begins "**Placeholder.**" and ends "this section is to be filled from that file". So
  nothing was lost and the gap is declared, but the README does not hold the values. The same bullet's
  second half ("that README's references to removed functions and archived plans are corrected") is done.
  The fourth bullet (the solver spike's mesh) is done: `spikes/2026-12-solver-go-no-go/mesh/blade.su2.gz`.
- **Decision 4 (six fixes):** not in step 2 by the ADR's order; the ledger says "Fix not yet made" on each
  of the six rows and the index and `direction.md` list them as still to do. Honest.
- **Decision 9 (revoke the stored secret):** an operator action; repeated in the ledger. Not verifiable here.

## 11. Self-attribution

`git log pre-step2..adr-0013/step2 --format='%H %an %s%n%b'`: 13 commits, author `gclinger`. A
case-insensitive search for "co-authored", "generated with", "claude" and "session_" matches only the
file name `CLAUDE.md` and the path `.claude/`. No attribution line, session link or trailer. Clean.

## Findings

| # | Severity | What | Where | Evidence |
|---|---|---|---|---|
| F1 | BLOCKER | Lists file states test counts and an audit-test location that are false on this branch | `docs/adr/0013-v1-retirement-lists.md` 240, 242–243, 442–446, 456, 477 | "**Collected at the end of step 2** \| **23** \| **319**"; "the two under `tests/test_audit/` (4 tests), which are still in place". Tree: 21 test files, no tracked file under `tests/test_audit/`; `pytest --collect-only -q` → "315 tests collected" |
| F2 | BLOCKER | Decision 21: run settings and Drive folder names not copied into the campaign README | `data/campaign_trapezoid/README.md` 41–48 | "**Placeholder.** … this section is to be filled from that file." Values are in `3_notebook_settings_salvage.md`; declared honestly |
| F3 | BLOCKER | States a pointer that does not exist | `data/README.md` 25–26 | "Not tracked in git: the per-design simulation output, meshes and structural density fields. The campaign README says where they are." The campaign README has only the placeholder |
| F4 | SHOULD-FIX | Vetting rule as rewritten forbids building on the three extracted modules and on any new module; the fifth outcome has no rule | `CLAUDE.md` 409–415, 473–474; ledger 24, 91–98, 123, 154, 176 | "Don't build on a module that the vetting ledger does not mark \"kept — verified\"" against rows reading "verified kernels \| **Kernels extracted here**"; before: "Don't build on a V1 module that the vetting ledger has not marked verified" |
| F5 | SHOULD-FIX | Objective stated as a ratio while the combination is open (pre-existing, untouched) | `CLAUDE.md` 29–30 | "per unit of effort over the same time"; ADR-0014 B5: "a ratio, a Pareto front, or wind at fixed effort \| Open" |
| F6 | SHOULD-FIX | Tier 3 condition omits the store-bought benchmark (pre-existing, untouched) | `CLAUDE.md` 42–44 | "Only when printed tests have shown Tiers 1–2 cannot give a fan that folds and opens without gaps."; ADR-0014 A1: "…or cannot reach A7" |
| F7 | SHOULD-FIX | Index's open-decisions table omits pending row A3 | `docs/adr/README.md` 61–68 | ADR-0014 Open: "and the Pending rows A3, D1 and D2"; table cites D1, D2 only |
| F8 | SHOULD-FIX | Entirely-printed stated without the owner's condition | `README.md` 3 | "ideally built entirely by 3D printing, comfortable to hold and swing"; A1: "as long as that gives a truly optimized fan" |
| F9 | SHOULD-FIX | Wrong description of a count | `data/README.md` 20 | "838 rows, one per simulated blade design"; files: 838 rows, 805 designs |
| F10 | NOTE | `CLAUDE.md` gains rules not on the sweep's list (all consistent with ADR-0013/0014) | `CLAUDE.md` §7.3 first bullet, §8 lines 455–458, §9 lines 486–487, 495–499 | "Don't treat anything under `docs/archive/` … as a plan, a rule or a result"; "Don't carry a V1 design constraint into new design work as if it were a rule" |
| F11 | NOTE | Companion lists file of an accepted ADR was regenerated; differences disclosed in its last section | `docs/adr/0013-v1-retirement-lists.md` 1–8, 460–480 | "regenerated after the removal (step 2) so that they state what was done" |
| F12 | NOTE | README implies everything kept is sound; six kept modules await fixes | `README.md` 31–32 | "Only code that was checked against something independent of its own tests stays on `main`"; ledger: "Fix not yet made" × 6 |
| F13 | NOTE | Citation "`direction.md` D3" names an ADR-0014 row | `docs/README.md` 40; `docs/print_guide.md` 13; `v2_w0_ground_truth.md` 17 | "(`direction.md` D3)" |
| F14 | NOTE | Ledger rows lost diagnostic detail from the old Action column | ledger 145–147 | old: "inertial load held at full-solid mass; unreachable target reported as converged" |
| F15 | NOTE | One mention of `docs/roadmap.md` not marked as unwritten | `CLAUDE.md` 454 | "The stages of work \| `docs/roadmap.md` (operator accepts changes, §7.3)" |
| F16 | NOTE | Status lines carry "Before that: Accepted (…)" beyond decision 18's wording | `docs/adr/retired/0004`, `0005`, `0007`, `0008` status lines | "Retired by ADR-0013 (2026-12-18). Before that: Accepted (2026-07-26)" |
| F17 | NOTE | Untracked leftovers in the working tree only | `data/spike_0_6d/meshes/`, `tests/test_audit/__pycache__/` | empty/ignored; not in git |
| F18 | NOTE | Index row's wait condition narrower than ADR-0014 | `docs/adr/README.md` 63 | "The evening tests" for B6; ADR-0014: "Open (stroke video, tuft survey)" |

## Limits of this review

- `docs/print_guide.md`, `V2_plan.md` and `V2_backlog.md` bodies were scanned, not read line by line; the
  sixteen review sub-reports, the six vetting area reports and the archived files were not read.
- The path check treats a backticked bare file name as resolved if it exists under `docs/`, `src/fanopt/`,
  `scripts/` or `tests/`; a wrong directory in such a name would pass.
- Test collection was run once in the local environment; the 315 count was not cross-checked in CI.
- Whether the stored secret was revoked, and what is on Drive, cannot be checked from the repository.
