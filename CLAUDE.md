# CLAUDE.md — Project rules manual

This file is binding instruction for Claude Code working in this repo. Read it
before any session. It is the source of truth for **how** work is done here:
how decisions are recorded, and how code is written, tested and shipped.
**What** the project builds is decided in ADRs (`docs/adr/`), summarised in
`docs/direction.md`, and ordered in `docs/roadmap.md` (the roadmap of
ADR-0013, decision 15, accepted by the operator on 2026-12-19). The stage
table in
`docs/research/architecture_review_2026-12-18/README.md` is a review's
proposal and is not in force.

---

## 1. Project

### 1.1 Vision (a summary of ADR-0014)

**The full statement of the direction is [`docs/direction.md`](docs/direction.md):** each line is marked
Decided, Working assumption, Pending or Open, and cites its row of `docs/adr/0014-direction-baseline.md`.
The operator's own words are in that ADR's appendix. **ADR-0014 was accepted by the operator on
2026-12-19** (§7.2); only its rows marked Decided are decisions. This section is a summary written by Claude; if it differs from
`docs/direction.md`, that page wins, and if either differs from a quote of the operator's, the quote wins.

A folding hand fan, ideally **completely 3D printed**, comfortable to hold and
swing, designed by optimization:

- **Aerodynamic optimization (AO)** finds the shape for maximum wind.
- **Topology optimization (TO)** decides where material goes and how much. It
  minimizes swing inertia and the weight held, under a cap on total weight
  (300 g to start with, the sum of the blades), while preserving structural
  integrity, which includes staying stiff enough to keep the seams closed.
  Total mass is only a stand-in for effort.
- **The objective** is to maximize wind forward and minimize swing effort over
  continuous up-and-down swinging. **Forward** is the direction from the base
  of a blade to its tip: with the open fan aimed at the face, it is the
  direction from the hand to the face. Both strokes contribute their own wind.
  **How wind and effort are combined is open** (ADR-0014 B5): do not write it
  as a ratio or any other formula. That effort is weighted by direction
  (pulling down is easier for a person than pushing up, so effort on the up
  stroke counts for more), includes gravity, and that the stroke may be faster
  down than up, is a working assumption (B3), not a decision. The optimizer
  decides whether a cup or any other shape is worth it.
- **ML** is used to find the optimal design with AO and TO; the operator's
  ideal is the two working in tandem, shape and structure together.

**Printing**, in order of preference:

1. **Tier 1** — a single-material print.
2. **Tier 2** — a multi-material print (rigid plus flexible), nothing glued.
   That a co-printed flexible part counts as printed is a working assumption
   (ADR-0014 D5), tested by print coupon C1.
3. **Tier 3** — non-printed parts (film, fabric, glue, magnets). Only if it is
   found that printing alone cannot give a fan that folds and opens with no
   gaps, or cannot give an optimized fan; in the operator's words an optimized
   fan "should at least be as good as a store bought fan".

Whether the pivot pin may be a non-printed part has not been asked (ADR-0014 A9).

### 1.2 Where the project stands

- **V1 is built.** A 12-blade rigid PLA fan (blade design 00) was optimized by
  Bayesian optimization over 3D unsteady SU2 CFD, hollowed by per-design 3D
  SIMP, and printed. **V1.1** (the same blade with a tail below the pin) has
  print files and has not been printed. Its flat version is to be printed
  once, without the glued strip, as a test of the tail (ADR-0014 H1, a working
  assumption; `spikes/2026-12-tail-test/`). The glued strip is not part of any
  fan design.
- **V1 is retired (ADR-0013).** The code that designed and built the V1 and
  V1.1 fans is removed from `main` and preserved at the tag `v1-final`. `main`
  holds only code that was vetted (§7.6). Until new modules are written under
  their ADRs, nothing on `main` can build a blade, run a simulation, run a
  campaign or build a print file. V1 documents are in `docs/archive/`; retired
  ADRs are in `docs/adr/retired/`. Neither describes current work.
- **The V1 simulation results are not trusted as wind data.** A review on
  2026-12-18 found the runs used a wrong fluid reference state, an inner solver
  that stopped at its minimum iteration count, and a score that is a straight
  line in five knobs. Read
  `docs/research/architecture_review_2026-12-18/README.md` before relying on
  any V1 ranking, the `J_fan` objective, or `data/campaign_trapezoid/`.
- **The kept code meets the testing requirements** (ADR-0014 F9; done
  2026-12-19): more than 80 % of lines and branches on every file, the six
  named fixes of ADR-0013 made, and the checks run on every pull request.
- **Open until its ADR is accepted** — do not write code that assumes an answer
  (the full list is ADR-0014's "Open" section):
  - the objective definition (how wind and effort are combined; how far from
    the fan and over how large a zone forward wind is counted; the effort
    weights and the real stroke);
  - how "at least as good as a store-bought fan" is measured;
  - the blade architecture of the next fan (overlap and tip outline, printed
    seal, open stop and hold, blade count, blade length);
  - the TO formulation (what it varies, its constraints, element and material
    model);
  - what the simulation decision (ADR-0015, accepted 2026-12-22) left open:
    whole fan or a few blades, the real stroke and turning axis, bending;
    and its validation against printed fans;
  - the design parameterization, the optimizer and the surrogate models;
  - whether and when a swing rig is built (deferred by the operator).
- **The order of work is `docs/roadmap.md`** (accepted by the operator on
  2026-12-19). The project is in its stage 1, facts. Ideas for later
  decisions are listed in `docs/backlog.md`, which is not a plan. The old V2
  plan and backlog are in `docs/archive/`; the V1 plan is
  `docs/archive/report-final.md`. All three are history.

## 2. Stack

| Layer | Tools |
|---|---|
| Language | Python 3.11+ |
| Package layout | `src/fanopt/{bo,cfd,geometry,physical,topopt,utils}/`, importable as `fanopt.*` |
| Scripts | `scripts/*.py` — flat directory of CLI entry points; **not** a Python package. Three at present: `make_bambu_template.py`, `make_print_plate.py`, `check_test_changes.py` (the check of §5.4) |
| Tests | `tests/test_<area>/*.py` mirroring `src/fanopt/` + `scripts/` paths |
| Spikes | `spikes/<yyyy-mm>-<slug>/` — throwaway experiments (§7.5) |
| Geometry | No blade geometry on `main` (the V1 CadQuery blade is at `v1-final`; the new one waits for the architecture ADR). Gmsh for meshes (`cfd/mesh.py`, `cfd/airfoil_mesh.py`). CadQuery is used by spikes only |
| CFD | SU2's incompressible solver, set up and checked as ADR-0015 decides (accepted 2026-12-22). The module that carries it out is not written yet: until it is, there is no simulation set-up on `main` (the V1 SU2 templates and runners are removed) |
| Optimization | BoTorch + GPyTorch (`bo/backbone.py`: GP, qLogNEHVI, an optional trust region); selection and rank-agreement helpers (`bo/selection.py`). No campaign loop on `main` |
| Structural | In-house tet FEA + SIMP (`fanopt.topopt`), kept frozen until the structure ADR (§7.6). No structural driver on `main` |
| Print | Bambu Lab H2C (two nozzle positions, about 330 × 320 × 325 mm). Voxel rasterizing + marching cubes (`geometry/voxel_mesh.py`); Bambu Studio projects (`geometry/bambu_3mf.py`), plates (`geometry/print_plate.py`) and its CLI for slicing; as-printed mass, inertia and centre-of-mass model (`physical/mass_properties.py`) |
| Build / quality | pyproject.toml; pytest + pytest-cov; ruff + black; mypy; pre-commit |
| Compute | MacBook Pro M3 for local dev and geometry; Colab CPU for SU2; A100 / G4-class GPUs available |
| Persistence | JSONL ledger with composite-key markers (`utils/ledger.py`). The V1 campaign ledgers are kept in `data/campaign_trapezoid/` as a record, not as wind data (`data/README.md`) |

## 3. Architectural locks

**No V1 lock is in force on `main`.** The V1 locks (blade count, length, pitch, rib widths, the
simulation settings and the rest) went with the V1 code and documents: the index of them is
`docs/archive/locks_index.md`, and the constants are at the tag `v1-final`. They do not bind new work.

Locked values are not restated here. From now on they live in:

- **The decision and its "why"** → the accepted ADR that sets the value (`docs/adr/`, start at
  `docs/adr/README.md`).
- **The executable truth for any locked *value*** → a code constant in the module that owns it,
  added in the change that carries out that ADR.

**How to work with them:**

- A value is locked when its ADR is accepted, not before. The items listed as open in §1.2 are not
  locked. Don't reverse a lock in code without a superseding ADR (§7.2).
- **On drift, the code constant wins and the doc is stale — fix the doc, never silently change the
  code value.**

## 4. Code rules

### 4.1 Imports

- **NEVER use inline imports. No exceptions.** Imports go at the **top of the
  file**, before any business logic, ahead of all `try` blocks and any other
  control flow. Never inside functions, classes, methods, conditionals,
  context managers, `try`/`except` blocks, or test bodies. Never. If the
  import might fail because a dependency is optional, deal with that at the
  call site (gate the function with a runtime check after a top-of-file
  unconditional import; or skip the test module via
  `importlib.util.find_spec(...)` + `pytest.skip(..., allow_module_level=True)`
  before doing any import that would fail; or simply require the dependency
  and let the module fail to import in environments without it).
- **In notebooks:** all imports go in **one cell near the top of the
  notebook**, before any business logic. Within a cell, imports go at the
  top of the cell. Same rule — no `try` blocks around imports, no imports
  buried below code.
- If a notebook is platform-specific (e.g., Colab-only), import the
  platform-specific module unconditionally at the top. If someone tries to
  run it on the wrong platform, they get a clean `ImportError` immediately;
  that's the correct behavior.

### 4.2 File layout

- Code that's part of the project package: `src/fanopt/<area>/<module>.py`.
  Importable as `fanopt.<area>.<module>`. There is **one package**: new work
  goes in new modules inside it, not in a parallel package. There is no
  `v1/` package: code that is removed is deleted from `main` and stays
  available at the tag `v1-final` (ADR-0013, decision 1).
- CLI scripts: `scripts/<script>.py`. Flat layout. Not importable as a
  package. Each script has a `main(argv=None) -> int` entry point and is
  callable as `python3 scripts/<script>.py` from the repo root.
- Heavy logic does NOT live in `scripts/`. Scripts are thin wrappers around
  importable functions in `src/fanopt/`. If a script grows past ~150 lines of
  non-trivial logic, refactor into a module.
- Templates: `configs/<tool>/<template>.cfg.j2` paired with a renderer in
  `src/fanopt/<tool>/configs.py`. Templates are Jinja2; renderers validate
  inputs and emit text. Never inline a cfg in Python code. (No templates
  are on `main` at present; the rule applies when one is added.)
- Notebooks: `notebooks/<purpose>.ipynb`. **Logic in notebooks is forbidden**
  beyond ~50 lines of orchestration. Everything substantive lands in
  `src/fanopt/` or `scripts/` first, with tests, and the notebook calls into
  it. (No notebooks are on `main` at present.)

### 4.3 Naming

- Constants in `SCREAMING_SNAKE_CASE`. Floats with SI units carry the unit in
  the name (`PIVOT_BOSS_RADIUS_M`, not `PIVOT_BOSS_RADIUS`). A locked constant
  lives in one place: the module that owns it, set by the ADR that locks it
  (§3). Don't re-declare locked constants in other modules — import them.
- Round-internal labels (CRIT-N, HIGH-N, MED-N, LOW-N) MUST NOT appear bare
  in code. Use either an explicit round prefix (`Round-9 HIGH-12`) or the
  absorbed global label (`C12`, `H16`). These labels belong to the V1
  plans, now in `docs/archive/`; new code has no reason to cite them. (The
  audit gate that enforced this was retired by ADR-0013, decision 10; the
  rule stands and is checked in review.)

### 4.4 Comments + docstrings

- Default to writing no comments. Add one when the WHY is non-obvious: a
  hidden constraint, a subtle invariant, a workaround for a specific bug.
- Docstrings: one short line for simple functions; expanded docstrings only
  for non-obvious public APIs.
- Never write multi-paragraph comment blocks. If something needs that much
  explanation, it belongs in a doc, not a `#` block.

### 4.5 Dependency direction + loose coupling

Keep the dependency graph **acyclic and one-directional** so modules stay
testable in isolation and refactors stay local. These are hygiene rules,
not architecture ceremony — **you do NOT need interfaces / ABCs / Protocols
/ ports / adapters for a project this size**. Concrete callables passed by
reference are the right level.

- **Dependencies flow in one direction within `src/fanopt/`.** Lower-level
  modules (locked constants, pure-data dataclasses, math helpers) don't
  import higher-level ones. Concretely: `topopt/material.py` doesn't import
  from `bo/` or `cfd/`; `topopt/fea.py` may import from
  `topopt/material.py` but not the reverse; `utils/` is the lowest layer
  and depends on nothing in the package.
- **Scripts depend on `src/fanopt/`, never the reverse.** A module in
  `src/fanopt/` must never `import` from `scripts/`. Scripts are consumers,
  modules are providers. Tests follow the same direction — tests import the
  code under test; code never imports its tests. Nothing in `src/`,
  `scripts/` or `tests/` imports from `spikes/`.
- **No circular imports — ever.** If two modules need each other, one of
  them is doing the wrong job. Push the shared piece down into a third
  lower-level module that both can import. Don't paper over a cycle with
  string-typed forward references unless there is no other option.
- **Pass dependencies as function arguments where practical.** A function
  that takes its inputs as arguments is easy to test with synthetic inputs
  and easy to reuse. A function that reaches into module-level state, hits
  the network directly, or hard-codes filesystem paths is none of those.
  This is dependency injection — the cheap kind, without DI containers.
- **Prefer pure functions.** Same input → same output, no side effects.
  When side effects are necessary (file I/O, subprocess, RNG), keep them at
  the edges: a CLI/script does I/O at its boundary, then calls pure helpers
  for the actual work, then writes results at the boundary. Helpers should
  take a `Path` or a value, not reach into the global state.
- **No hidden globals.** A function that reads or mutates module-level
  state, env vars, or config files inside its body is hard to test. Either
  take the state as an argument, or extract it once at the top of the
  caller and pass it in.
- **YAGNI on abstractions.** Don't add an abstract base class until you
  have a second concrete implementation. Don't add a Protocol until two
  callers need different concrete types. Concrete code with clean
  dependency direction outperforms premature abstraction every time at
  this project's size.

## 5. Testing rules

### 5.1 Coverage

- **All new code has tests.** No exceptions outside `spikes/`. If you wrote a
  function, the same PR / change adds a test for it.
- Tests mirror the source tree: `tests/test_<area>/test_<module>.py` for
  `src/fanopt/<area>/<module>.py`; `tests/test_scripts/test_<script>.py` for
  `scripts/<script>.py`.
- Target **>80% coverage of lines and branches** on every module (the
  operator, 2026-12-19: "the goal is to test logic, not lines"; a branch is
  each way a decision in the code can go). The automated run checks every
  file separately. Hard rule: every
  **critical path** + every **main business-logic branch** must be covered.
  "Critical" = code that consumes a project lock, gates a decision, or
  produces a print or campaign artifact.
- Trivial getters / `__repr__` / pragmas don't need tests. Defensive branches
  that are unreachable under upstream validation get `# pragma: no cover`
  with a one-line comment explaining why.

### 5.2 Test patterns

- One assertion per test where practical; clear test names that describe the
  invariant being checked.
- Optional-dependency tests (for example gmsh, BoTorch) use
  `importlib.util.find_spec` at module top + `pytest.skip(...,
  allow_module_level=True)`. Do NOT lazy-import inside a fixture or test
  function to gate availability.
- No mocking the project's own internals to make a test pass. Mock external
  systems (subprocess, network, filesystem-with-cost) only at the boundary.
- Float comparisons via `pytest.approx`.

### 5.3 Audit gate (retired)

- The retired-phrase audit gate was retired on 2026-12-18 (ADR-0013,
  decision 10): 36 of its 37 patterns matched nothing, and it banned the
  names of checks that should exist. Its catalogue and tests are kept, not
  run, in `docs/archive/audit_gate/`. Nothing replaces it as an automated
  gate. What keeps documents and code in step now is §7.2 (decisions are
  ADRs), §7.6 (the vetting ledger) and §7.7 (`docs/direction.md` is updated
  with every ADR).

### 5.4 Existing tests are not bent to fit new code

1. An existing test changes only when a decision of the operator's changes the
   behaviour it pins. The commit names that decision (the ADR).
2. Before building, the proposal to the operator lists every existing test
   that will change and what each one stops protecting.
3. A test that fails after new code means the code is wrong, until shown
   otherwise. "Shown otherwise" is the operator's call, not Claude's.
4. Renamed or deleted tests are listed in the report to the operator, never
   folded into a larger change without a word.
5. **These all count as changing a test:** loosening a tolerance; adding a
   skip, an expected-failure mark or a `pragma: no cover`; removing or
   weakening an assertion; changing a fixture; regenerating reference or
   golden data.
6. **Every proposal and PR that touches `tests/` reports** the changed,
   renamed and deleted test files against `main`, and the collected test count
   before and after (`pytest --collect-only -q | tail -1`).
7. **Move-only carve-out.** Moving a module changes its tests' import paths.
   Test edits are allowed in a move-only commit when all three hold: the diff
   in test files is import paths (and the test file's own path) only; the
   collected test count is identical before and after; the commit message
   says "move only". Anything beyond that falls under points 1–6.
8. **A new decision must not break another decision that still stands.**
   Decisions overlap. When a change made for decision B makes a test fail
   that protects a different decision A, and A has not been changed by the
   operator, the work stops there. A's test is not edited, and A's code is
   not edited to get round it: either one would undo A without anyone having
   decided to. The report to the operator names the failing test, the
   decision it protects, and the choices: rework the change so that A still
   holds, or record the conflict in a **new ADR that links to both A and B**
   (the operator, 2026-12-20: "a new ADR be created linking to both ADR A
   and ADR B, rather than just updating ADR A"). The new ADR is where the
   conflict is weighed. The ADR that was being changed on purpose (B) has its
   status line pointed forward to it. **A's status line stays as it is**
   until the new ADR, once accepted, rules that A changes too (the operator,
   2026-12-20: "keep ADR 1 status like as is, at least until th new ADR makes
   a verdict that ADR 1 also needs to change"). Only then is A's status line
   pointed forward (§7.2) and are A's tests changed, listed under point 2.
   Only the operator chooses.
9. **A test says what it protects.** A test written to hold a decision names
   that decision (the ADR, and its row where it has rows) in its docstring or
   its module's docstring. When an ADR is superseded, the tests that name it
   are the candidates for change and are listed under point 2; a failing test
   that names another ADR is a case of point 8. Tests written before this
   rule (2026-12-20) carry no such name: for them the decision is found from
   the vetting ledger (§7.6) and the ADR index, and where it cannot be found
   the test is treated as protecting a decision in force.
10. **A bug fix starts with a failing test.** The test that reproduces the
    bug is added in the same change as the fix, and stays.
11. **The check is automated, and the approval is the operator's.** Every
    pull request runs `scripts/check_test_changes.py`
    (`.github/workflows/test-change-guard.yml`). It lists every existing
    test, fixture, helper and test data file that the branch removes or
    alters, and every `pragma: no cover` added under `src/` or `scripts/`,
    and it fails. It passes only when the operator puts the label
    `test-change-approved` on the pull request; a push made after that takes
    the label off again. **Claude never applies that label, by any means,**
    and never edits the check or its workflow in the same pull request as a
    test change. New tests, imports, comments, docstrings and layout are not
    findings. The check cannot see everything: a tolerance or reference value
    that lives in `src/`, a new test that is weak, and changes to the
    coverage settings are still caught only by points 1–10 and by review.

### 5.5 Physics checks are tests

Passing tests guard against regressions, not against being wrong: V1 passed
about 2,000 tests while its simulation ran in the wrong fluid. Any code that
produces a physical number carries known-answer tests for it, for example:
the fluid's reference density is air's; the solver takes more than its minimum
iterations; a flat plate gives the textbook force; results carry physical
units. A simulation is not used to rank designs until it reproduces measured
differences between printed fans; until then it explores, and its results
are candidates to print (§7.4 item 6, ADR-0015 row S19).

## 6. Notebook rules

- All imports at the top of the notebook (one consolidated cell). Within a
  cell, imports at top.
- **Notebooks contain orchestration, not logic.** If you find yourself
  defining a function in a notebook beyond a tiny helper (~10 lines), move
  it to `src/fanopt/` or `scripts/`, write tests for it, then import it back.
- Cells have a single responsibility. A long cell that does install + render
  + analyze is three cells.
- Cells should be **re-runnable independently** wherever practical. If
  cell N must always be preceded by cell N-1, document that in the markdown
  above N. Idempotent operations (mkdir, file-cached downloads) are strongly
  preferred over destructive ones.

## 7. Process rules

### 7.1 Verification (binding)

**No implementation is "done" until the verification pass completes.** The
verification pass is:

1. **Review all code generated/changed in the session** — read each modified
   file end-to-end. Spot inline imports, dead code, untested branches,
   incorrect lock references, plan-vs-code drift.
2. **Run the full test suite** — `pytest`. Zero failures, no new skips
   without a documented reason. New code paths exercised by new tests.
3. *(Retired.)* This step was "run the audit gate". The gate was retired by
   ADR-0013, decision 10 (§5.3). The number is kept so that references to
   step 4 still hold.
4. **Coverage check** — every module reports >80% coverage of lines and
   branches.
5. **Checkers** — `black --check .`, `ruff check .` and `mypy` pass. The GitHub run
   checks all three on every pull request, at the versions pinned in
   `.github/workflows/tests.yml` and `.pre-commit-config.yaml`.

If any of 1, 2, 4 or 5 fails, the work is not done. Fix and re-verify.

### 7.2 Decisions are ADRs

- **Decisions are ADRs in `docs/adr/`, written from `0000-template.md`.**
- **An ADR is accepted before code depends on it.** Only the operator accepts
  or rejects an ADR.
- **What acceptance is.** An ADR is Accepted only when the operator says so in
  words, about that ADR. The status line records the date and quotes the
  words. Merging a pull request is not acceptance, and neither is the
  operator not objecting. If the text changes after the operator's words, the
  changed text is not accepted until the operator says so again.
- **Rows inside an ADR.** An ADR may mark its rows Decided, Working
  assumption, Pending or Open (as ADR-0014 does). Code and documents may not
  depend on a Pending, Working-assumption or Open row as if it were decided,
  whatever the status of the ADR that holds it.
- **Companion files.** A companion file of an ADR (for example a lists file)
  is an execution record, not part of the frozen decision, and says so at its
  top. It may be corrected to state what was done. Where the outcome differs
  from the ADR's frozen text, the difference is recorded outside the ADR (the
  companion or an execution record), never by editing the ADR's body.
- **Statuses:** proposed, accepted, rejected, superseded, retired. *Superseded*
  names the later ADR that replaces it. *Retired* means the decision was
  carried out and what it governed has since been taken off `main` with no
  replacement decision yet. Rejected, superseded and retired ADR files live in
  `docs/adr/retired/`; `docs/adr/` itself holds decisions in force and proposals.
- **A proposed ADR is a draft** and may be edited until the operator accepts
  or rejects it.
- **Accepted ADRs are never edited, but for the status line,** which is
  pointed forward when a later ADR changes them. The forward pointer lives in
  the status line only, not in a banner in the body.
- **A change of mind is a new ADR** that supersedes the old one.
- Each ADR states its evidence as measurement, simulation or argument, and
  names the test that would confirm anything resting on argument alone.
- `docs/adr/README.md` is the index of current decisions; it is updated with
  every ADR.

### 7.3 Direction, roadmap and archive boundaries

- `docs/direction.md` is the overview of the direction. Every statement in
  it cites an ADR row with that row's state, or a dated statement of the
  operator's, and it says so at its top while the ADR it summarises is still
  proposed. Claude
  edits it only to record what the operator decided, in the same change as
  the ADR (§7.7); never to change a decision on its own.
- `docs/roadmap.md` is the roadmap (ADR-0013, decision 15), accepted by the
  operator on 2026-12-19. Claude edits it only to record what the operator
  decided or asked for, and to mark a stage's state with its evidence; never
  to change the order or a stage's conditions on its own.
- **Nothing under `docs/archive/` is edited.** It holds the V1 plans
  (`report-final.md` among them), the V1 process documents, the retired audit
  catalogue and withdrawn data, as they were when archived.
- Files under `docs/adr/retired/` follow §7.2: only the status line changes,
  plus path-only link fixes when a document they point at moves (ADR-0013,
  decision 16).

### 7.4 Measurement before change

The project's earlier pivots each came from finding that a model had left out
what mattered, after the work built on it was done. To stop that repeating:

1. No change to a technical decision (how something is designed, simulated,
   optimized or measured), in a plan or an ADR, without a new measurement or a
   new check of saved data behind it. A statement of the operator's goals
   (what the fan is for and what is wanted from it) is itself the source and
   needs no measurement; it is recorded with the operator's words (§7.2).
2. The prediction is written down before each test or spike is run.
3. A standing physical control set is kept and re-measured with every new
   batch of fans.
4. The current best design always exists as a printed, hand-tested fan.
5. Every architecture claim gets a printed coupon that can kill it.
6. Until a simulator has reproduced measured differences between printed
   fans, it may be used to explore, and nothing is built on it (ADR-0015 row
   S19). Shapes may be simulated in numbers and an optimizer may be run on
   it, as a spike. The result is a list of candidates to print and measure,
   never a fan design, a locked value or a ranking that later work relies
   on. The first thing done with it is to print a few shapes the simulation
   puts far apart and measure them.

### 7.5 Spikes

A spike is a throwaway experiment that produces the evidence a decision needs.

- Spikes live in `spikes/<yyyy-mm>-<slug>/` (or on a spike branch that is
  never merged). They need no ADR and are exempt from §4.2, §5.1 and §6.
- A spike never edits `src/`, `scripts/`, `configs/` or `tests/`. It copies
  what it needs into its own folder and changes the copy.
- Each spike has a `README.md` with the question, the prediction written
  before running, how to run it, and the result. The result is also recorded
  in a phase log under `docs/phase_logs/`.
- Promoting a spike's result into `src/` needs an accepted ADR, and the test
  changes follow §5.4.

### 7.6 V1 code is vetted before it is reused

Passing tests are not evidence that V1 code is correct (§5.5). No module
carried over from V1 is built on in new work until it has been vetted, and
the result recorded. **This section governs code carried over from V1 only.**
A module written new under an accepted ADR has no ledger row and needs none:
it is governed by §5 (its own tests, coverage and known-answer physics
checks).

- **The record** is the vetting ledger,
  `docs/research/v1_code_vetting_2026-12-18/README.md`: one row per module with
  the vetting verdict (verified / V1-bound / defect / unverified / retire) and
  the module's outcome under ADR-0013 (kept — verified / kept frozen until a
  named change / kept with a named fix / kernels extracted here / kernels
  extracted to a new module / removed). The independent check that was run is in the area reports beside
  it.
- **Vetted means checked against something independent of the code and its own
  tests:** an analytic result, a hand calculation, a conservation or symmetry
  property, a published benchmark, or a measurement. Reading the code and
  finding it plausible is not vetting.
- **Before importing a module carried over from V1 from new code,** check
  its row. `kept — verified` may be built on as it is. `kernels extracted
  here` (a new module holding verified V1 functions) may be built on, within
  the known gaps its row lists. `kept frozen` is not built on until the
  listed change is made under the ADR named. `kept with fix` is not built on
  until the row says the fix has landed; when it lands, the row becomes
  `kept — verified` with the date of the fix. `removed` code is not on
  `main`; anything brought back from `v1-final` is V1 code and is vetted
  first, under an ADR where a decision changes.
- **A module's tests are vetted with it.** A test that pins the code's own
  output, or a behaviour a new decision has changed, is listed in the ledger;
  it changes only by §5.4.
- **The ledger row is updated in the same change** that fixes, re-vets,
  moves or removes a module.

### 7.7 Reviews and briefs cite written sources

- A review, an agent brief or a plan compares against `docs/direction.md` and
  the accepted ADRs, read from the repository. ADR-0014's
  rows are compared against with their states: a Decided row by its quote, the
  others as not decided. It does not rely on a summary
  of the direction written for the occasion, or on what a session remembers.
- A brief to a reviewer names the files to read and the ADR rows to check
  against. If the brief needs to state something that is in no document, that
  thing is first written down (in `docs/direction.md`, with its source) or
  marked as the briefer's own assumption.
- `docs/direction.md` is updated in the same change as any ADR, so the two do
  not drift.

### 7.8 Tasks and trust

- Don't add features beyond what the operator asked for. A bug fix is a bug
  fix, not also a refactor.
- Three similar lines of code are better than one premature abstraction.
- When unsure about scope, ask before implementing.
- When something is blocked by missing operator input, say so clearly — don't
  invent values or paper over gaps with placeholders that look real.
- **No self-attribution, anywhere** (operator, 2026-12-18). Commit messages
  carry no `Co-Authored-By` line and no session link or other trailer naming
  Claude. Pull-request descriptions carry no "Generated with Claude Code"
  line and no session link.

### 7.9 Parallel sessions

(Operator, 2026-12-19.) More than one Claude session may work at the same
time, each in its own git worktree. Every session is bound by all of this
file. These rules cover what lies between sessions.

1. **One worktree and one branch per session.** The worktree is in a durable
   folder, never a temporary or scratchpad directory. The branch starts from
   the current `main`, never from another session's unmerged branch. Work
   that depends on an unmerged pull request starts after it merges.
2. **The brief names the paths the session owns.** A session edits only
   those paths. If the work turns out to need a change outside them, the
   session stops and reports; it does not make the change. No two sessions
   running at the same time own the same path.
3. **Shared files have one writer at a time:** `CLAUDE.md`,
   `docs/direction.md`, `docs/adr/README.md`, the vetting ledger
   (`docs/research/v1_code_vetting_2026-12-18/README.md`), `pyproject.toml`
   and `.github/workflows/`. The brief says which one session may edit each,
   or their updates are made in a separate change after the parallel pull
   requests have merged.
4. **ADR numbers are given in the brief.** A session does not pick the next
   free number itself.
5. **Up to date before merge.** A pull request merges only when its branch
   contains the current `main` and the full suite has passed on that state.
   Two branches that each pass alone can fail together; this is the check
   that catches it.
6. **The test-change report (§5.4, point 6) is made against the merge base**
   with `main`, not against wherever `main` has moved to since.
7. **Merge conflicts.**
   - The session that owns the branch resolves them, by merging
     `origin/main` into the branch. No rebase and no force-push: pull
     requests are squash-merged, so the branch's history is not kept.
   - A resolution keeps what both sides meant. A conflict is never resolved
     by taking one side of a whole file.
   - In a test file, both sides' tests stay. A resolution that removes,
     weakens or skips a test is a test change under §5.4.
   - If the conflict is in a file outside the session's paths, or the two
     changes cannot both stand, the session stops and reports to the
     operator.
   - After resolving, the full suite is run, and the report lists each
     conflicted file and how it was resolved.

## 8. Where things go

| Want to add | Goes in |
|---|---|
| A design decision | `docs/adr/NNNN-slug.md` from `0000-template.md` + the index in `docs/adr/README.md` |
| A throwaway experiment | `spikes/<yyyy-mm>-<slug>/` |
| A physical measurement or spike result | `docs/phase_logs/` |
| A research or review report | `docs/research/<topic>_<date>/` |
| An idea for later, or a candidate for a decision still to come | `docs/backlog.md` (a list, not a plan; nothing is built from it without an ADR) |
| The stages of work | `docs/roadmap.md` (the operator accepts its changes, §7.3) |
| A change to the direction | An ADR first, then `docs/direction.md` in the same change (§7.7) |
| A document that no longer describes current work | `docs/archive/`, by `git mv`, keeping its name |
| A rejected, superseded or retired ADR | `docs/adr/retired/`, by `git mv`, keeping its name |
| A module's vetting outcome | Its row in `docs/research/v1_code_vetting_2026-12-18/README.md` (§7.6) |
| New BO acquisition strategy | `src/fanopt/bo/` |
| New locked constant | The accepted ADR that sets it + a code constant in the module that owns it, with a test (§3) |
| New solver config template | `configs/<tool>/*.cfg.j2` + a renderer in `src/fanopt/<tool>/configs.py` (§4.2), under the simulation ADR |
| New JSONL ledger field | `src/fanopt/utils/ledger.py` `LedgerRow` dataclass + bump `SCHEMA_VERSION` |
| A print build | `print_ready/`, under a new versioned filename |

## 9. What NOT to do

- Don't write code or documents that depend on a decision whose ADR is not
  accepted, or on a row an ADR marks Pending, Working assumption or Open
  (§7.2).
- Don't mark an ADR Accepted without the operator's words, quoted in its
  status line. A merged pull request is not acceptance (§7.2).
- Don't edit an accepted ADR beyond its status line.
- Don't change, weaken, skip, rename or delete an existing test to make new
  code pass (§5.4). When a new decision's change fails a test that protects
  another decision still in force, stop and report; don't edit that test or
  the code it protects, and don't edit the older ADR: the conflict goes in a
  new ADR linking both (§5.4, point 8). Don't apply the
  `test-change-approved` label (§5.4, point 11).
- Don't rank designs with, or build on, the V1 simulation results as wind
  data (§1.2).
- Don't build on a module carried over from V1 that the vetting ledger does
  not mark "kept — verified" or "kernels extracted here" (§7.6). New modules
  are governed by §5.
- Don't add a non-printed part to the fan while a printed alternative is
  untested (§1.1 tiers).
- Don't use inline imports, anywhere, ever — including inside `try`/`except`,
  inside notebooks, inside test functions. Top of file / top of cell only.
- Don't add abstract base classes, Protocols, or interfaces speculatively —
  wait until a second concrete implementation forces the abstraction.
- Don't introduce circular imports. Push the shared piece down into a
  lower-level module.
- Don't put logic in notebooks. Refactor into `src/fanopt/` + tests first.
- Don't edit anything under `docs/archive/`. Don't edit a file under
  `docs/adr/retired/` beyond its status line and path-only link fixes (§7.3).
- Don't treat anything under `docs/archive/` or `docs/adr/retired/` as a
  plan, a rule or a result.
- Don't declare work "done" until the §7.1 verification pass completes.
- Don't invent values to fill in missing measurements, citations, or
  reference data. Mark the gap and surface it.
- Don't attribute work to yourself anywhere (operator, 2026-12-18): no
  `Co-Authored-By` line, session link or other trailer naming Claude in a
  commit message, and no "Generated with Claude Code" line or session link
  in a pull-request description.
- Don't edit a path outside the ones your brief names when sessions run in
  parallel, and don't resolve a merge conflict by dropping the other side's
  change or a test (§7.9).
- Don't carry a V1 design constraint into new design work as if it were a
  rule. The V1 constraints (no pivot hole through the rib, fixed rib widths,
  no 14-blade or rib-crank layouts) applied to the V1 / V1.1 fan, whose code
  is at `v1-final`. The next fan's constraints are set by the architecture
  ADR (§3).
