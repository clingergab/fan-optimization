# ADR-0013 execution record — 2026-12-18 and 2026-12-19

This folder is the record of how [ADR-0013](../../adr/0013-v1-retirement.md) (the retirement of V1) was
carried out, and of the independent review that followed. It holds:

- the sweeps made before the removal, which decided what the ADR's amendments were;
- the settings copied out of the notebooks before they were deleted;
- three review reports of the result, written by reviewers who did not do the work;
- the operator's answers to the questions those reviews raised, verbatim.

ADR-0013's body is frozen. Where the outcome differs from its text, the difference is recorded **here**,
not by editing the ADR (`CLAUDE.md` §7.2). The files numbered 1 to 7 are dated reports and are not edited.
This README is the summary and is kept current.

## The files

| File | Date | What it is |
|---|---|---|
| [`1_docs_sweep.md`](1_docs_sweep.md) | 2026-12-18 | Sweep of every tracked document, with a verdict for each: stay, correct, archive or delete |
| [`2_scripts_notebooks_config_sweep.md`](2_scripts_notebooks_config_sweep.md) | 2026-12-18 | Sweep of scripts, notebooks, configs, data, root plumbing, test support and spikes |
| [`3_notebook_settings_salvage.md`](3_notebook_settings_salvage.md) | 2026-12-18 | Run settings and Drive folder names copied from notebook cells before the notebooks were deleted (ADR-0013 decision 21) |
| [`4_review_code_execution.md`](4_review_code_execution.md) | 2026-12-18/19 | Independent review of the code side of the removal: findings F1–F11 |
| [`5_review_docs_execution.md`](5_review_docs_execution.md) | 2026-12-18/19 | Independent review of the document side of the removal: findings F1–F18 |
| [`6_review_adrs_and_direction.md`](6_review_adrs_and_direction.md) | 2026-12-18 | Independent review of the governing documents (ADR-0013, ADR-0014, `direction.md`, `CLAUDE.md`) against the operator's words: findings 1–42 |
| [`7_operator_answers_2026-12-19.md`](7_operator_answers_2026-12-19.md) | 2026-12-19 | The seven questions put to the operator after the reviews, and the answers verbatim |

## ADR-0013 as carried out

Every place where the outcome differs from the ADR's frozen text. "Measured" means a command was run on
the tree; the source is given.

| ADR-0013 says | What happened | Source |
|---|---|---|
| Status line (until 2026-12-19): accepted "including the completeness-sweep amendments the operator asked for" | The operator's "yep im ok with both ADRs" (2026-12-18) was said about the first draft. The amended text was accepted on 2026-12-19: "accept the revision". The status line now records both | File 7, Question 6; file 6, section 4.2 |
| Consequences: "roughly 450–550 tests" | **315 tests in 21 test files** | Measured 2026-12-19: `pytest --collect-only -q` → "315 tests collected"; `git ls-files tests` |
| Decision 7: "Split: 9 test files, 253 tests. Tests of kept code stay as they are" | **1 test file was split** (`tests/test_bo/test_backbone.py`) and **8 were removed whole** (236 tests). Of the 253 tests in the nine files: 12 remain in place, 35 had been carried into the three new test files in step 1, and 206 were removed | File 4, section 6; the lists file, "Differences from the pre-sweep lists" |
| Decision 7: "Tests of kept code stay as they are" | **Five tests of the kept `bo/backbone.py` were deleted** because they took their inputs from the removed `bo/codec.py`: `test_normalize_enables_extreme_magnitude_proposal`, `test_reference_point_is_dominated_by_all`, `test_fit_gp_and_propose_full_domain`, `test_fit_saas_gp_fallback_smoke`, `test_propose_inside_trust_region`. `fit_gp`, `fit_saas_gp`, `propose_candidates` and `infer_reference_point` are now untested and the module's coverage is 70 %. **The operator accepted the deletion** ("go with your recommendation"), the recommendation being that the module's fix brings new known-answer tests | File 4, section 4.2 and finding F2; file 7, Question 5 |
| Consequences: "about 4,200 lines of package code" | **3,597 lines** under `src/fanopt` | Measured 2026-12-19: `wc -l` over `src/fanopt/**/*.py`; file 4, section 6 |
| Decision 6: "about 18,000 of 22,200 lines" removed | 19,160 lines removed; the tree held 22,748 before | File 4, section 6 |
| Decision 9: the stored secret "should be revoked by the operator" | The operator's answer (2026-12-18): "if we need a new token we can create one, the old one will expire...". **No action is asked.** The vetting ledger no longer carries it as an open action | File 7, "Earlier statements"; file 6, finding 28 |
| Decision 13, last bullet: `V2_plan.md` and `V2_backlog.md` move to the archive once the roadmap is accepted | **Not archived yet.** Both are still in `docs/`, each with a note at its top saying it is superseded | File 5, section 10 |
| Decision 15: `docs/roadmap.md` replaces `V2_plan.md` | **Not written.** There is no roadmap in force. Until the operator accepts one, the "Order of work" section of `docs/direction.md` stands in | File 6, section 5.1 |
| Decision 21: run settings and Drive folder names copied into `data/campaign_trapezoid/README.md` | Done late. At the time of the removal the values were copied into file 3 here and the campaign README carried a placeholder. They were copied into the campaign README on 2026-12-19 | File 5, finding F2 |
| Decision 4: six named fixes, one change each | **None made yet** (the ADR's own order puts them after the removal). They belong to the next stage of work, bringing the kept code up to the testing requirements | The vetting ledger ("Fix not yet made" on six rows) |
| Decision 5, "As carried out (step 1, commit 8158e1a)" | That commit is not an ancestor of `main`: the pull request was squash-merged as `2b7dfae`. `8158e1a` exists only on the branch `adr-0013/execute` and the reference breaks if that branch is deleted | Measured 2026-12-19: `git merge-base --is-ancestor 8158e1a origin/main` fails; file 6, finding 36 |
| Decision 18 and "Open": ADR-0009, ADR-0010 and ADR-0012 are retired once the V1.1 comfort test is logged | The V1.1 fan has not been printed. Whether it is printed at all is open: the operator asked the question back. The comfort test has no written protocol | File 7, Question 4; ADR-0014 rows H1, H2 |
| The lists file was the named authority for decisions 6–8 | It was rewritten after acceptance to state what was done, and until 2026-12-19 it gave 23 test files and 319 tests with the audit tests "still in place". It is now marked as an execution record, and its counts are corrected | Files 4 and 5, finding F1 in each |

Everything else matches the ADR by name and by count (file 4, summary; file 5, summary).

## What was done about each finding

"Fixed" means fixed in the change of 2026-12-19 that added this README. "Needs the operator" means only
the operator can settle it. "Kept-code work" means it is deferred to the next stage of work (ADR-0014 row
F9): it is a change to code or tests, which that stage makes under `CLAUDE.md` §5.4.

### File 4 — code side

| # | Finding | Outcome |
|---|---|---|
| F1 | Lists file states 23 files / 319 tests and audit tests "still in place" | Fixed: 21 files, 315 tests, audit tests shown as moved |
| F2 | Five tests of kept `bo/backbone.py` deleted | The operator accepted the deletion (file 7, Question 5; ADR-0014 row F10). The new known-answer tests: kept-code work |
| F3 | `make_print_plate.py` defaults to 12 copies and a test pins 12 | Kept-code work |
| F4 | Stale docstrings in kept modules, `src/fanopt/__init__.py` and the `conftest.py` files | Kept-code work |
| F5 | New `bo/selection.py` imports from `cfd/correlation.py`, which awaits its fix | Recorded in the ledger row for `selection.py`. Settled when the `correlation.py` fix lands: kept-code work |
| F6 | `mass_properties.py` at 79 %; `mean_thickness_m` untested; two uncovered branches in `select_diverse` | Kept-code work |
| F7 | `LedgerRow` keeps V1 objective fields | Kept-code work |
| F8 | New tests use the V1 fan as their worked case | Kept-code work (a note; the values are test inputs, not defaults) |
| F9 | Plumbing leftovers | Kept-code work |
| F10 | ADR figures that did not come true | Recorded above |
| F11 | Four removals of decision 4 not landed | By the ADR's order; kept-code work |

### File 5 — document side

| # | Finding | Outcome |
|---|---|---|
| F1 | Lists file counts and audit-test location | Fixed |
| F2 | Notebook settings not copied into the campaign README | Fixed |
| F3 | `data/README.md` points at a section that did not exist | Fixed |
| F4 | The vetting rule forbade building on the three extracted modules and on any new module | Fixed: `CLAUDE.md` §7.6 and §9 and the ledger now say the rule governs code carried over from V1; "kernels extracted here" may be built on; new modules are governed by §5 |
| F5 | `CLAUDE.md` stated the objective as a ratio | Fixed |
| F6 | `CLAUDE.md` tier rule dropped the store-bought-fan condition | Fixed |
| F7 | Index omitted pending row A3 | Fixed |
| F8 | Root README stated "entirely printed" without the operator's condition | Fixed |
| F9 | "838 rows, one per simulated blade design" | Fixed: 838 rows for 805 designs (checked against the files) |
| F10 | `CLAUDE.md` gained rules that were not on the sweep's list | Not changed. Needs the operator, if they are to be removed |
| F11 | The lists file of an accepted ADR was regenerated | Fixed by rule: a companion file is an execution record (`CLAUDE.md` §7.2), and the lists file says so at its top |
| F12 | Root README implied every kept module is sound | Fixed |
| F13 | "`direction.md` D3" cited for an ADR-0014 row | Fixed in `docs/README.md`, `docs/print_guide.md` and `docs/phase_logs/v2_w0_ground_truth.md` |
| F14 | Ledger rows lost diagnostic detail | Fixed for `blade_topopt.py`, `loadcases.py` and `blade_fea_mesh.py` |
| F15 | One mention of `docs/roadmap.md` not marked as unwritten | Fixed |
| F16 | Retired ADRs' status lines carry "Before that: Accepted" | Not changed (a note; not forbidden) |
| F17 | Untracked leftovers in a working tree | Nothing to do in git |
| F18 | Index wait condition narrower than ADR-0014 | Fixed |

### File 6 — the ADRs and the direction documents

| # | Finding | Outcome |
|---|---|---|
| 1 | Rig recorded as decided; the operator's doubt left out | Fixed: ADR-0014 row E4 is Open (deferred by the operator), with both quotes (Q25, Q31). A dated note corrects the same claim in the architecture review's README |
| 2 | A pasted sentence quoted as the operator's | Fixed: appendix Q8 says what was pasted and what was the operator's |
| 3 | "Wind forward" decided on an unconfirmed reading | The operator answered (file 7, Question 1). Row B2 is Decided in those words; row B6 leaves distance and zone size open |
| 4 | A spike fixed the meter position and cited the direction for it | Fixed: the spike cites the operator's definition, keeps a second position as a comparison, and says distances are test choices |
| 5 | ADR-0014 "Accepted" inferred from a merge | Fixed: ADR-0014 is Proposed. **Needs the operator:** acceptance in words |
| 6 | ADR-0009, 0010, 0012 contradict ADR-0014; resolved by an index note | ADR-0014 now states the relation in its header and a section; the index note describes and no longer amends. The three status lines are not changed, because ADR-0014 is not accepted. **Needs the operator:** acceptance of ADR-0014, and a decision on row H1 |
| 7 | `CLAUDE.md` states a ratio | Fixed |
| 8 | `CLAUDE.md` tier rule drops the store-bought-fan condition | Fixed |
| 9 | ADR-0013 amendments accepted by non-objection | The operator accepted them in words (file 7, Question 6); status line updated |
| 10 | Evidence section's false claim | Fixed: it lists which rows rest on documents |
| 11 | Weight cap hardened | The operator answered (file 7, Question 3): Decided, 300 g, the sum of the blades |
| 12 | Effort weighting hardened; "half the objective" | Row B3 is a working assumption under delegation, explained in plain words; "half" removed |
| 13 | Wall count and infill pattern added to C2 | Row C2 is Open and quotes the operator's hope |
| 14 | C3 labelled "agreed" | The operator answered (file 7, Question 3): Decided |
| 15 | Questions recorded as decisions (D5, E3, F8, Q21) | D5 and E3 are working assumptions under delegation; F8 separates what the operator said from the form; Q21 is marked as an exchange |
| 16 | "ideally" became "the real objective" | Fixed in row E2 and `CLAUDE.md` §1.1 |
| 17 | D3's real source not in the appendix | Added as Q34, taken from file 6 (it is not in file 7) |
| 18 | Wrong or superseded citations (A2, A5, B8) | Fixed: A2 cites Q7 answer 5; A5 is Open and names the superseded backlog as its only source; B8 is a Fact citing the review's Finding 2 |
| 19 | Q14 ellipsis hides "but deffer to your suggestion" | Restored |
| 20 | Q11 fragment cut from another sentence | Full sentence restored; row A3 no longer rests on it |
| 21 | Frozen ADR-0013 text disagrees with what was done | Recorded above; companion-file rule added |
| 22 | No roadmap in force; the stand-in is unaccepted | Stated plainly; "Order of work" in `docs/direction.md` stands in, with only what is decided or delegated. **Needs the operator:** a roadmap to accept |
| 23 | Circular wait between coupon C3 and the architecture ADR | Fixed: C3 uses a provisional outline chosen for the coupon |
| 24 | B6 waits on a tuft test that did not exist | Fixed: evening test T9 |
| 25 | V1.1 comfort test undefined; unclear whether V1.1 carries the strip | Rows H1 and H2 are Open. Until the operator decides, the strip is not part of any fan design. **Needs the operator** |
| 26 | Open list incomplete in `CLAUDE.md` §1.2 | Fixed |
| 27 | A7's measure had two homes | One home: row A8, the measurement ADR |
| 28 | The operator's answer on the token not reflected | Fixed in the ledger; recorded above. ADR-0013's body is not edited |
| 29 | §7.2 did not define acceptance, companion files, or reliance on Pending rows | Fixed |
| 30 | §7.4 item 1 against a direction ADR | Fixed: reworded to technical decisions; the operator's goals are their own source |
| 31 | Solver spike criteria predate "wind forward"; README stale | Three-cycle result added; force along the blade reported; a note on direction. The criteria are not rewritten until rows B5 and B6 are decided |
| 32 | "The four points now in §5.4" | Fixed |
| 33 | Standing rulings only in Claude's notes | The operator answered (file 7, Question 7): rows G1–G3 |
| 34 | Acceptance statements not quoted anywhere | ADR-0013's status line quotes both; ADR-0014 has none yet |
| 35 | Dates mix local and UTC | Fixed (Q10, Q11) |
| 36 | ADR-0013 cites an unreachable commit | Recorded above; the ADR's body is not edited |
| 37 | Label collisions and jargon | Partly: plain-word glosses added in ADR-0014 and `direction.md`. Structure rows C1–C4 and coupons C1–C6 still share labels |
| 38 | Vocabulary drift | Partly: four defined states. "Tier 1–3", "V2" and the status wording of ADR-0009, 0010 and 0012 are unchanged |
| 39 | `direction.md` §5 "Why" column uncited | Fixed |
| 40 | "Kept with fix" rows had no end state | Fixed: the row becomes "kept — verified" with the date of the fix |
| 41 | Whether the pin may be non-printed was never asked | Row A9, Open. **Needs the operator** |
| 42 | Lists file says the audit tests are still in place | Fixed |

Points in file 6 outside its findings table that were **not** addressed: `CLAUDE.md` §7.4 items 3–5 (a
standing control set, a printed best design, a coupon per architecture claim) rest on no ADR row and no
statement of the operator's; what the new work is called ("V2" appears in some places); the path-only
exception is not mentioned in `CLAUDE.md` §7.2; and the further statements of the operator's listed in
file 6, section 2, that file 7 does not repeat, are not in ADR-0014's appendix.

## Waiting on the operator

1. Acceptance of ADR-0014 in words, or corrections to it.
2. Whether the V1.1 fan is printed (ADR-0014 row H1).
3. Rows marked "to be confirmed" or "has not ruled": A5 (lights), A9 (the pin), F5 and F6 (two working
   rules).
4. A roadmap to accept, when one is written.
