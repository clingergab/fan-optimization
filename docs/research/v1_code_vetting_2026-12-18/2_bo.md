# V1 code vetting — 2. Optimization layer (`src/fanopt/bo/`)

Date: 2026-12-18. Scope: all 23 modules in `src/fanopt/bo/` and `tests/test_bo/` (18 files).
Read-only review; nothing in the repo was changed. Scratch scripts and their outputs are in
`/private/tmp/claude-501/-Users-gclinger-Projects-fan-optimization/30658b6c-b719-4407-b793-a6805e2e67a3/scratchpad/bo_vet/`
(`e1.py` … `e10.py`), run with `/usr/local/bin/python3`.

Evidence labels used below: **[ran]** = I executed it and report the numbers; **[read]** = verified by
reading the code; **[suspect]** = not confirmed.

Existing tests: `/usr/local/bin/python3 -m pytest tests/test_bo --collect-only -q | tail -1` →
**262 tests collected**; all 262 pass (177 s). Passing says little: see section 4.

---

## 1. Headline findings

1. **The backbone cannot run a single-objective campaign.** `propose_candidates` always builds
   `qLogNoisyExpectedHypervolumeImprovement`, which raises
   `ValueError: NoisyExpectedHypervolumeMixin supports m>=2 outcomes` for one objective **[ran]**.
   The first new campaign (wind per unit effort on printed fans) is single-objective.
2. **The trust region, which is on by default and was on for the V1 campaign, breaks the
   multi-objective search on a standard benchmark.** BraninCurrin, 6 Sobol + 24 BO evaluations, 8 seeds,
   true hypervolume against the standard reference (analytic maximum 59.36) **[ran]**:

   | Setting | Mean HV | Median | Worst | Runs with HV < 10 | Beats Sobol (same budget) |
   |---|---|---|---|---|---|
   | No trust region, q=1, no noise | 52.4 | 52.6 | 49.9 | 0/8 | 8/8 |
   | Trust region (default), q=1, no noise | 19.1 | 10.8 | 0.0 | 4/8 | 5/8 |
   | No trust region, q=4 | 51.4 | 51.2 | 49.0 | 0/8 | 8/8 |
   | Trust region, q=4 | 17.5 | 7.8 | 0.0 | 4/8 | 4/8 |
   | No TR, noise 10 % of objective sd | 42.7 | 48.0 | 16.8 | 0/8 | 8/8 |
   | TR, noise 10 % | 35.0 | 48.3 | 0.0 | 2/8 | 6/8 |
   | No TR, noise 30 % | 34.3 | 39.3 | 2.4 | 1/8 | 7/8 |
   | TR, noise 30 % | 16.7 | 8.5 | 0.0 | 4/8 | 4/8 |
   | Sobol only, 30 points | 8.7 | 6.5 | 1.0 | — | — |

   Cause **[read]**: the region is centred on the best point of objective 0 only
   (`backbone.py:291`), so the search collapses onto the objective-0 optimum (Branin regret with TR is
   fine, median 0.09) and the trade-off front is not covered. The acquisition itself, without the trust
   region, works. Under 30 % noise the region shrank to 0.0016–0.1 (below `length_min`), the
   `restart_triggered` flag was set, and the loop proposed 7 exact duplicate points; nothing in `src/`
   or `scripts/` reads `restart_triggered` **[ran + grep]**.
3. **"Feasible by construction" fails at the bounds by one floating-point unit, and the V1 campaign
   paid for it.** `blade_codec.decode` with thickness knobs at their upper bound yields fold or
   containment margins of −1.4e-17 to −2.8e-17 m; `geometry.blade.feasible` tests `>= 0.0`, so
   `Blade3DObjective` returns NaN. With thickness/offset knobs pinned, 324/1000 ribbed and 131/1000
   uniform random designs are rejected **[ran]**. In `data/campaign_trapezoid/`, **all 29 NaN rows with
   source `bo`** are of this kind (fold margin between −2.8e-17 and −1.4e-17) **[ran]**: 29 of 610
   optimizer proposals (4.8 %), exactly where the optimizer was pushing, were scored as failures and
   fed to the model as a dominated penalty. The codec's own test hides this with a `-1e-12` tolerance
   that the production gate does not have (`tests/test_bo/test_blade_codec.py:115-116`).
4. **The optimizer's ledger reader keeps a failed row and discards a later successful one.**
   `distributed_campaign.read_ledger` dedups by design hash, first occurrence wins
   (`distributed_campaign.py:171-176`). In the V1 ledger 33 designs have two rows; for 32 the first is
   NaN and the second, 2.5–3 h later in the same session, is finite. `read_ledger` returns 805 designs
   with 718 finite; `blade_results.load_shard_rows` (which filters NaN before dedup) returns 750
   **[ran]**. So the model saw 32 of the 179 Sobol designs as failures although real values were on
   disk. How those designs came to be re-run I could not determine from the repo.
5. **Failure penalties escalate geometrically in the single-process campaigns.**
   `blade_campaign.run_campaign` (and `orchestration.run_campaign`) store the *sanitized* objectives and
   re-sanitize the whole array every iteration (`blade_campaign.py:371`, `orchestration.py:360`), so each
   earlier penalty counts as real data when the next is computed. Hand case: penalties 0, −2, −6, −14,
   −30, −62, −126 for real values in [1, 2]. Inside the real `run_campaign` with a flaky objective:
   real J in [−1.12, −0.17], stored penalties −2.07, −2.07, −2.07, −3.97, −7.77, and the penalty "mass"
   0.363 → 0.816 against real masses ≤ 0.3 **[ran]**. The distributed campaign re-sanitizes from raw NaN
   each read and does not escalate **[ran]**.
6. **Stale-claim stealing is not atomic.** `_claim_one` does `unlink` then exclusive create
   (`distributed_campaign.py:288-293`); a second stealer can unlink the first stealer's fresh marker.
   8 processes racing for one stale marker, 200 trials: never exactly one winner; winners per trial
   2–8 (histogram 2:8, 3:20, 4:35, 5:54, 6:49, 7:26, 8:8) **[ran]**. Fresh (non-stale) claims were
   exclusive in 200/200 trials on local disk. Consequence is duplicated work, not lost data.
7. **Duplicates are discarded by design.** `read_ledger`, `load_shard_rows`, `campaign_report` and
   `claim_designs` all treat a repeated design as an error to be removed. The new direction needs
   replicate builds as data.
8. **`run_campaign` is not reproducible.** Same seed twice: the Sobol points match, the BO proposals do
   not (max difference 0.66 of a knob's range) **[ran]**; there is no `torch.manual_seed` and the
   `SobolQMCNormalSampler` has no seed (`backbone.py:280`). The distributed loops do seed torch.
9. **Things that are correct.** Hypervolume and Pareto dominance on hand-built cases; the
   maximize/minimize sign handling and the GP/acquisition frame in all four loops; the TuRBO counter
   state machine; codec round-trips; GP noise inference; the concurrent-session and killed-session
   simulations; the plate-FE deflection against beam theory; the rank-correlation helpers. Details below.

---

## 2. Per-module results

Callers were found with `grep -rn` over `src scripts notebooks tests`.

### 2.1 `backbone.py` (312 lines) — GP fit, qLogNEHVI proposal, trust region, hypervolume

Callers: `bo/blade_campaign.py`, `bo/distributed_campaign.py`, `bo/orchestration.py`.

Checked **[ran]** (`e1.py`):
- `hypervolume`: 2-D staircase (1,3),(2,2),(3,1) → 6.0 (exact); 3-D single box → 6.0; two overlapping
  3-D boxes → 3.0 and 6.0 (exact, inclusion–exclusion by hand); a point below the reference → 0.0; 30
  random 3-D points → 0.69454 vs Monte Carlo 0.69443 (400,000 samples).
- `pareto_mask`: correct on a hand case. It removes exact duplicates (BoTorch `deduplicate=True`): of
  two identical non-dominated rows only one is flagged. `results.non_dominated_mask` flags both. With a
  NaN row the two implementations disagree (backbone: dominated; results: non-dominated).
- `to_maximization`: `[1,2,3] → [1,−2,−3]`. `infer_reference_point`: `[0,0],[1,2] → [−0.1,−0.2]`.
- `TrustRegionState`: doubles after 3 consecutive successes, capped at 1.6; halves after `failure_tol`
  consecutive failures; an interrupted success streak does not grow; `failure_tol = ceil(dim/batch)`
  (33-D, q=8 → 5; 4-D, q=8 → 1). This matches the TuRBO-1 counters. `restart_triggered` is set after
  28 straight failures from 0.8 in 4-D and is then ignored by every caller.
- `fit_gp` noise: `SingleTaskGP` with inferred homoskedastic noise. Estimated/true noise sd (in
  standardized units) over 8 seeds: 0.08/0.08 and 0.08/0.09 at 10 % noise; 0.18/0.26 and 0.23/0.26 at
  30 % (30 points) — reasonable, somewhat low at high noise.
- Optimization quality: table in section 1.
- Single objective: fails (section 1, item 1). I therefore could not run Branin or Hartmann-6 as
  single-objective problems through this backbone; the single-objective check requested in the brief is
  **not possible with the code as written**.

Checked **[read]**:
- Frame: all callers pass `normalize_objectives(to_maximization(...))` to both `fit_gp` and
  `propose_candidates`, and derive the reference point from the same array. The earlier wrong-frame bug
  is not present in `blade_campaign.py:343-359`, `distributed_campaign.py:606-624` and `:742-761`,
  `orchestration.py`.
- `sanitize_objectives` (`:109-130`): a failed evaluation becomes `min − range` in **every** objective
  column and is then fitted as an ordinary observation. That biases the surrogate (a cliff at the
  failure, and inflated mean/sd in `normalize_objectives`, which also sets the reference point). Mass
  and deflection of a failed design are analytic and known, yet are also replaced by a penalty.
- `fit_gp` applies `Standardize` on top of already normalized data: redundant, harmless.
- `_trust_region_bounds`: a plain box of side `length` around the incumbent, clamped; no lengthscale
  weighting (TuRBO uses it); the incumbent is the arg-max of one *observed* (noisy) objective.
- `OBJECTIVE_SIGNS` default is a 3-tuple labelled (J_fan, I_wrist, structural). `SAASBO_DIM_THRESHOLD`
  and `fit_saas_gp` have no caller outside one smoke test.
- Docstring of `normalize_objectives` records J_fan ~1e10–1e14: a symptom of the non-air free-stream
  density, worked around here instead of being questioned.

V1 assumptions: three objectives with fixed signs; ≥2 objectives; no replicate handling; no
recommendation function (no "best by posterior mean" — callers report the best *observed* value, which
under noise is biased upward); NaN = solver divergence.

**Verdict: DEFECT.** Evidence: section 1 items 1, 2 (and unused restart). Minimal reproductions:
`bo_vet/e5.py` (single objective → `ValueError` at the first proposal) and `bo_vet/e5b.py`
(`use_tr=True` vs `False`). Correct and reusable as is: `hypervolume`, `pareto_mask`,
`to_maximization`, `normalize_objectives`, `fit_gp`, and `propose_candidates` without a trust region.
**Action: fix under an ADR** — add a single-objective path (noisy expected improvement), remove or
redesign the trust region (not needed at 3–6 dimensions), replace penalty-sanitizing with dropping or a
feasibility model, add a seed argument, add a posterior-mean recommender.

### 2.2 `blade_codec.py` (333 lines) — 33-knob vector ↔ `BladeParams`

Callers: `bo/blade_campaign`, `bo/distributed_campaign`, `bo/blade_results`, `bo/campaign_analysis`,
`bo/blade_objective_3d`, `cfd/blade_verify.py`, `scripts/build_print_blades.py`,
`scripts/calibrate_print_mass.py`, `scripts/rerank_v1_effort.py`, three Colab notebooks.

Checked **[ran]** (`e4.py`, `e4b.py`, `e4c.py`):
- `N_DIMS = 33`. 2,000 random in-box vectors: 0 decode errors, `decode(encode(decode(v)))` has the same
  design hash in 2,000/2,000, 2,000 distinct designs, 2,000 pass `feasible`. For ribbed designs
  `encode(decode(v)) − v` is ≤ 8e-14 on continuous knobs.
- Out-of-range knobs are silently clamped, not rejected.
- In uniform mode the two rib-thickness knobs are dead (different vectors → same design). The GP sees
  two inert dimensions for half the categorical range.
- Panel-offset authority for ribbed designs: median max |offset| 0.31 mm, maximum 1.19 mm (agrees with
  the earlier "panel starved by containment" note).
- Boundary defect: section 1 item 3.

V1 assumptions **[read]**: trapezoid blade, 12 blades (`BLADE_COUNT`, `:214`), 4×3 panel grid, rib
meridian, rib/uniform categorical carried as a floored continuous coordinate (a step discontinuity the
GP kernel cannot represent), fold-stack cap as the only hard constraint.

**Verdict: DEFECT** (boundary rounding makes about 5 % of V1 optimizer proposals false failures; real
ledger evidence above). Reproduction: `decode(clip_to_bounds(high))` → `feasible(...) is False`, stack
height 0.09000000000000001 vs cap 0.09. It is also V1-bound in full: the parameterization is being
replaced. **Action: move to `fanopt/v1/`** (it is needed to decode the V1 ledger and to rebuild the
printed blades); do not fix unless V1 designs are re-evaluated; the next codec needs a boundary test at
every corner against the *same* predicate the objective uses.

### 2.3 `blade_objective_3d.py` (141 lines) — vector → (12 × per-blade CFz, solid mass, plate proxy)

Callers: `scripts/run_blade_campaign_distributed.py`, `notebooks/colab_stage2_probe.ipynb`.

- `whole_fan_j_fan` = per-blade × 12: an isolated-blade result multiplied by the count; no overlap or
  neighbour interaction **[read]**.
- `blade_panel_deflection_m`: coefficient 0.0138 = 0.00126 × 12 × (1 − 0.3²), the clamped *square*
  plate value at ν = 0.3 **[hand calculation]**; it is applied to a long trapezoid panel with a fixed
  10 Pa load. Scales as width⁴/t³ as stated. It is a ranking proxy, not a deflection.
- Any exception → `(nan, nan, nan)` (`:138-141`), so a programming error is indistinguishable from a
  diverged run in the ledger; only a `FAILED.txt` marker distinguishes them.
- The `feasible` gate here is where the codec boundary defect turns into NaN (`:113-118`).
- The CFD itself is outside my area (see report 1).

**Verdict: CORRECT-BUT-V1-BOUND.** Encodes signed cycle-mean J_fan as "wind", ×12, solid PETG mass and
the plate proxy as objectives, no effort term. **Action: move to `fanopt/v1/`; rewrite** the objective
for the new definition.

### 2.4 `blade_campaign.py` (384 lines) — single-process Sobol → BO loop for the 33-knob codec

Callers: `scripts/run_blade_campaign_distributed.py` (imports `stage3_seed_designs` only),
`notebooks/colab_phase4_aero_campaign.ipynb`, `colab_stage2_probe.ipynb`, `colab_stage3_campaign.ipynb`.
`run_campaign` itself is called only from the Phase-4 notebook.

- Penalty escalation: section 1 item 5 **[ran]**. The checkpoint stores sanitized values, so which rows
  failed is lost from the state (the JSONL ledger keeps NaN, written as the non-standard token `NaN`).
- Not reproducible: section 1 item 8 **[ran]**.
- Stall fallback injects nine hand-made V1 archetypes (`:123-158`).
- Trust region on by default; success = any hypervolume gain, which with noisy data is satisfied by
  noise alone.
- Hard-wired to `blade_codec.N_DIMS`, three objectives and the ledger keys `j_fan/mass_kg/deflection_m`.

**Verdict: DEFECT** (escalating penalty; reproduction `bo_vet/e8.py`, objective returning NaN when the
first knob > 60 % of range). **Action: move to `fanopt/v1/`; rewrite** the loop for the new campaign
rather than repair this one. `stage3_seed_designs` and `diverse_fallback_designs` are V1 design data.

### 2.5 `distributed_campaign.py` (982 lines) — shared-ledger multi-session BO (sync and async)

Callers: `scripts/run_blade_campaign_distributed.py`, `notebooks/colab_stage3_campaign.ipynb`,
`colab_stage3c_verify.ipynb`.

Checked **[ran]** (`e7.py`, `e7b.py`; three real processes sharing a directory, 33-D codec, objective
with ~20 % NaN and 0.25–0.5 s sleeps, budget 27, 9 Sobol, heartbeat 0.2 s / TTL 1.5 s):

| Case | Raw rows | Unique | Duplicates | DoE covered | Hung | Leftover claims |
|---|---|---|---|---|---|---|
| sync, 3 sessions | 33 | 33 | 0 | 9/9 | none | 0 |
| async, 3 sessions × 2 workers | 29 | 29 | 0 | 9/9 | none | 0 |
| sync, one session SIGKILLed at 6 s | 30 | 30 | 0 | 9/9 | none | 0 |
| async, one session SIGKILLed at 6 s | 28 | 28 | 0 | 9/9 | none | 0 |

No evaluation lost or duplicated; survivors finished the dead session's Sobol slice. Caveats: local
disk only (Drive semantics not testable here); I did not confirm that the killed session held a live
claim at the moment it was killed; the budget overshoots by up to one batch per session (33 for 27).

Defects:
- Steal race (section 1 item 6) **[ran]**.
- First-row-wins dedup keeps NaN over a later finite value (section 1 item 4) **[ran on V1 ledger]**.
- `preflight_async_check` reports `no_duplicates = len(x) == len(hashes)` (`:976`) on the output of
  `read_ledger`, which has already removed duplicates: always true **[read]**. `tests/test_bo/
  test_distributed_campaign.py:451-458` asserts on it.
- The async trust-region success signal is "the new point is non-dominated" (`:843`). On the V1 ledger
  replayed in time order, 29 % of BO rows met that (31 % of finite ones) while 1.4 % improved the best
  J_fan **[ran]**: with two deterministic side objectives, landing on the 3-objective front is easy and
  says little about wind.

Checked **[read]**: maximization frame correct in both loops; torch seeded per session and ledger size;
`X_pending` conditioning on other sessions' in-flight designs; heartbeat logic as documented;
`_is_nondominated` correct on hand cases **[ran]**.

V1 assumptions: Drive directory as the only shared state, Colab sessions, 6 h claim TTL and comments
about 2.8 h evaluations, `N_DIMS = 33`, 3 objectives, one evaluation per design hash, `"sobol"/"bo"/
"explore"` sources, no notion of fidelity or of a measurement replicate.

**Verdict: DEFECT** (steal race; first-NaN-wins; tautological preflight check).
**Action: move to `fanopt/v1/`.** A 20–30 build physical campaign needs none of this machinery (one
operator, one ledger file). If a later simulation campaign needs distribution, rewrite the claim as an
atomic rename and key rows by evaluation id, not design hash.

### 2.6 `blade_results.py` (228 lines) — Pareto + top-k picks from shards, joined to fine-3D verification

Caller: `scripts/recommend_designs.py`.

- Dedup filters NaN first, so it disagrees with `read_ledger` on the same directory (750 vs 718 finite)
  **[ran]**.
- Pareto via `results.non_dominated_mask` (correct on hand cases).
- Ranks by one unreplicated fine-3D J_fan value per design; `or` fallbacks treat 0.0 as missing
  (`:196-199`) **[read]**, harmless for mass/deflection in practice.

**Verdict: CORRECT-BUT-V1-BOUND** (J_fan/mass/deflection Pareto, hash-joined to V1 verification names,
single-value ranking). **Action: move to `fanopt/v1/`.**

### 2.7 `campaign_analysis.py` (539 lines) — reporting on shard ledgers (progress, shape classes)

Callers: `notebooks/colab_stage3_campaign.ipynb`, `colab_stage3c_verify.ipynb` only.

- `pareto_indices` correct on a hand case (keeps both of two identical rows) **[ran]**.
- `campaign_report` read **[read]**; shape classifiers (`classify_panel`, `shape_summary`,
  `panel_shape_summary`, `shape_evolution`, lines 260–539) only skimmed — **not independently checked**.
- Everything is specific to the 4×3 panel grid, the rib meridian and the three V1 objectives.

**Verdict: CORRECT-BUT-V1-BOUND** for the parts read; shape classifiers UNVERIFIED (check needed:
hand-built offset grids for each class). **Action: move to `fanopt/v1/`.** It is the reader for the V1
ledger and has no role in the new campaign.

### 2.8 `results.py` (226 lines) — Pareto/diverse picks for the older 35-variable campaign

Callers: `bo/blade_results.py` (`non_dominated_mask`, `select_diverse`), `scripts/recommend_designs.py`,
`scripts/run_phase5_verify.py`, `scripts/analyze_phase4.py`.

- `non_dominated_mask`: correct on hand cases; O(n²) Python loops; treats a NaN row as non-dominated
  **[ran]**. `select_diverse` (greedy max–min): picks (1,1), (0,0), (1,0) from five hand points — correct.
- The rest reads the 2D-slice campaign's checkpoint (J_fan, I_wrist, structural).

**Verdict: CORRECT-BUT-V1-BOUND.** **Action:** lift `non_dominated_mask` and `select_diverse` into a
neutral module (they are generic and verified); move the rest to `fanopt/v1/`.

### 2.9 `codec.py` (227 lines) — 35-variable `Layer1Params` codec (2D-slice era)

Callers: `bo/objective`, `bo/cfd_objective`, `bo/orchestration`, `bo/results`, `cfd/phase5.py`,
`notebooks/render_failed_blades.ipynb`.

2,000 random vectors: 0 decode errors, 2,000/2,000 hash-identical round-trips **[ran]**. Includes
`blade_count` as a categorical (`BLADE_COUNTS`), which ADR-0005 later fixed at 12; `twist` is documented
as inert. Parameterization superseded by `blade_codec` before the V1 print.

**Verdict: RETIRE** (superseded twice; live callers are only the superseded 2D-slice chain and
`cfd/phase5.py`). **Action: move to `fanopt/v1/` with its chain, or delete once `cfd/phase5.py` is
decided** (report 1).

### 2.10 `objective.py` (162), `cfd_objective.py` (64) — 2D-slice J_fan objective and its picklable wrapper

Callers: `scripts/run_phase4_bo.py`, `notebooks/colab_phase4_runner.ipynb`, each other,
`bo/inertia.py`/`bo/structural.py` by docstring only.

This is the 2D mid-radius slice objective that the project already declared wave-blind and replaced
(ADR-0004). `cfd_objective` catches every exception and returns NaN. I did not run the CFD.

**Verdict: RETIRE** (superseded by `blade_objective_3d`, itself V1-bound). **Action: delete or move to
`fanopt/v1/`** together with `scripts/run_phase4_bo.py`.

### 2.11 `orchestration.py` (374 lines) — the older single-process campaign loop (35-variable codec)

Callers: `scripts/run_phase4_bo.py`, `notebooks/colab_phase4_runner.ipynb`, `bo/results.py` (constants).

Same structure as `blade_campaign.run_campaign`, including the escalating penalty (`:360`) **[read]**
and no torch seed. Uses the strict `LedgerRow` schema with `Tier` and `CROSS_TIER_CONFIG_HASH`.

**Verdict: RETIRE** (superseded by `blade_campaign`; carries the same defect). **Action: delete or move
to `fanopt/v1/`.**

### 2.12 `structural.py` (122 lines) — plate-FE panel deflection for the 35-variable design

Caller: `bo/cfd_objective.py` only.

Uniform 3 mm panel, 200 mm × 12.8 mm, clamped at the hub, 10 Pa **[ran]** (`e10.py`): FE 6.750e-4 m
(20×6 elements), 6.772e-4 m (80×12); cantilever beam `qL⁴/8EI` = 6.838e-4 m (−1.0 %); plane-strain strip
5.850e-4 m. A narrow free-edged strip should sit just under the beam value, so the FE and load assembly
are right. The load is a fixed nominal pressure, not the aerodynamic load, on a rectangle of the
mid-radius width.

**Verdict: CORRECT-BUT-V1-BOUND** (objective = analytic deflection proxy on a superseded geometry).
**Action: retire with the 2D chain;** if a plate check is wanted later, reuse
`fanopt.topopt.plate_bending` directly.

### 2.13 `inertia.py` (46 lines) — wrist inertia of the old CadQuery fan

Callers: `bo/cfd_objective.py`, `cfd/phase5.py`, `notebooks/render_failed_blades.ipynb`.

A thin wrapper over `geometry.fan_assembly.compute_i_wrist_kgm2` for the pre-trapezoid generator. Not
run (needs the full CadQuery build of the superseded geometry); the inertia maths lives in
`geometry/`, outside this area.

**Verdict: UNVERIFIED.** Check needed: compare `compute_i_wrist_kgm2` for a uniform sector plate with
the closed form. It is on the superseded chain, so the practical action is **retire with the 2D chain**;
swing inertia for the new structure objective should be built and verified on the new geometry.

### 2.14 `redo_validation.py` (88 lines) — rank agreement between fidelities; "headroom" spread

Caller: `notebooks/colab_stage2_probe.ipynb`.

- `ranking_agreement` **[ran]**: Kendall 0.7143 and Spearman 0.8929 equal SciPy on a 7-point case; with
  ties 0.25/0.25 equal SciPy τ-b and ρ. Drops non-finite pairs. No confidence interval, and the 0.7
  threshold was applied in V1 to a comparison that the architecture review found compared a mesh with
  itself.
- `headroom` **[ran]**: `(max − min)/max|v|`. Twenty draws of pure N(0,1) noise → `has_headroom = True`.
  It measures spread, not signal; with noisy measurements it will always say "worth optimizing".

**Verdict: CORRECT-BUT-V1-BOUND.** `ranking_agreement` is correct and reusable for "does the simulator
reproduce measured differences" if given replicates and an interval; `headroom` assumes noise-free
values and must not be used on measurements. **Action: keep `ranking_agreement` (add uncertainty) under
a neutral name; move `headroom` to `fanopt/v1/`.**

### 2.15 `architecture.py` (99 lines) — loads `configs/architecture_enumeration.yaml`, growth gate

Callers: none in `src/`, `scripts/`, `notebooks/`; only `tests/test_bo/test_architecture.py`.

**Verdict: RETIRE** (no live caller; enumerates blade count × print orientation, both since fixed).
**Action: delete** with its YAML and test.

### 2.16 `spike_0_7b.py` (358), `spike_0_7c.py` (367) — Phase-0 spike analysers

Callers: `scripts/run_spike_0_7b.py`, `run_spike_0_7c.py`, `run_spike_0_7c_seed.py`,
`run_spike_0_7c_smoke.py` only. `data/spike_0_7b/` and `data/spike_0_7c/` are empty.

They gate a design that was never built (architecture bandit, multi-fidelity qMFKG, 37–46 dimensions,
30/100/300 CFD-hour budgets). `spike_0_7c` treats J_fan as **lower is better**
(`compute_iso_compute_point`, "best" = `min`), the opposite of the campaign's sign, and compares single
best values with no noise allowance. Not executed beyond the existing tests.

**Verdict: RETIRE.** **Action: delete** (with the four scripts) or archive. The idea of an
equal-budget optimizer-versus-Sobol check is worth keeping; this implementation is not.

### 2.17 `architecture_bandit.py`, `multi_fidelity.py`, `pareto.py`, `saasbo.py`, `turbo.py` (13 lines each)

Empty stubs (`__all__ = []`) pointing at the retired `plan_R11.md`. No importer anywhere **[grep]**.
Note: there is therefore **no multi-fidelity code in the repo**; the later simulation campaign with
physical tests as the top fidelity starts from nothing.

**Verdict: RETIRE.** **Action: delete.**

---

## 3. Hidden V1 assumptions (summary)

| Assumption | Where |
|---|---|
| Exactly three objectives, signs (+,−,−) | `backbone.OBJECTIVE_SIGNS`, `ObjectiveFn` 3-tuples, ledger keys in `blade_campaign`, `distributed_campaign`, `blade_results`, `campaign_analysis`, `results` |
| At least two objectives | `backbone.propose_candidates` (qLogNEHVI only) |
| Signed cycle-mean J_fan × 12 = wind | `blade_objective_3d.py:72-80`, `redo_validation.headroom` |
| Solid mass and plate-deflection proxy as objectives; no effort | `blade_objective_3d.py:49-69,133-137`, `structural.py` |
| 33-knob trapezoid, 12 blades, 4×3 panel grid | `blade_codec`, `N_DIMS` imported at module level by both campaign loops; `campaign_analysis` |
| Deterministic evaluations: one row per design, duplicates are errors | `read_ledger`, `claim_designs`, `load_shard_rows`, `campaign_report` |
| Failure = solver divergence, handled by a penalty value | `sanitize_objectives`, all loops |
| Best = best observed value | every reporter; trust-region centre |
| Hours per evaluation, many parallel workers | 6 h claim TTL, heartbeat leases, greedy q-batches, `q = 2·N_WORKERS` memory comments |
| Drive/Colab | `distributed_campaign` docstrings and design, `diag_dir` in `Blade3DObjective` |
| Tier names, `CROSS_TIER_CONFIG_HASH` | `orchestration._persist_eval`, `spike_0_7c` budgets |
| Objective magnitudes 1e10–1e14 | `normalize_objectives` docstring and its test |

---

## 4. Test assessment

262 tests, all passing. Per file (count; what it actually establishes):

| File | n | Assessment |
|---|---|---|
| `test_backbone.py` | 17 | Mostly shape/smoke. Hypervolume is tested only as "positive and monotone" (`:117-122`), never against a known value. Pareto test checks 3 of 4 flags. Trust-region tests check one grow, one shrink, one restart flag. `fit_gp`/`propose` tests assert shape, bounds and finiteness only. **No test that the optimizer improves on anything.** |
| `test_blade_codec.py` | 27 | Round-trip and feasibility on *interior* random vectors only, with a `-1e-12` tolerance the production gate lacks; no corner/bound cases. Several tests pin layout (33 dims, names, 12 blades). |
| `test_blade_campaign.py` | 7 | Smoke: row counts, files exist, resume count. No failure case, no reproducibility, no quality. |
| `test_blade_objective_3d.py` | 12 | 17 `monkeypatch` uses replacing the project's own `evaluate_blade_aero_3d`, `fold_collision_clear` and `feasible` (contrary to CLAUDE.md §5.2). They verify wiring (×12, NaN on exception); the feasibility mock hides the boundary defect. Deflection tests are monotonicity checks. |
| `test_distributed_campaign.py` | 48 | The most substantial file; claim/heartbeat unit cases are real. But "two sessions" are interleaved sequentially in one process — no concurrency; the steal race is untested; the preflight test asserts a tautology; the frame test spies on an internal. |
| `test_blade_results.py` | 15 | Reasonable hand-built cases for dedup/join/sort; pins V1 schema. |
| `test_campaign_analysis.py` | 17 | Hand-built grids for classification; pins V1 shapes. |
| `test_results.py` | 15 | Hand-built Pareto and diversity cases (sound); rest pins the 35-variable campaign. |
| `test_codec.py` | 16 | Round-trip and layout for the superseded 35-variable codec. |
| `test_orchestration.py` | 12 | Smoke on the superseded loop; `test_campaign_survives_nan_eval` asserts only that the stored values are finite — it passes *because of* the escalating penalty path. |
| `test_objective.py`, `test_cfd_objective.py` | 7 + 3 | SU2 subprocess faked at the boundary (acceptable), internal `evaluate_design` mocked in one; verify plumbing of the superseded 2D objective. |
| `test_structural.py` | 6 | Monotonicity and linearity only; no comparison with a closed form (I ran one: within 1 %). |
| `test_inertia.py` | 2 | Positive, and more blades → more inertia. |
| `test_redo_validation.py` | 9 | Sound small cases; none with noise. |
| `test_architecture.py` | 9 | Tests a module with no caller. |
| `test_spike_0_7b.py`, `test_spike_0_7c.py` | 21 + 19 | Test spike analysers that were never run on data. |

### Tests that pin behaviour the new direction changes

- `test_blade_codec.py`: `test_n_dims_is_33_after_blade_count_dropped`,
  `test_blade_count_is_not_a_search_dimension`, `test_decode_blade_count_is_fixed_at_12`,
  `test_n_dims_matches_layout`, `test_grid_var_count`, `test_leading_and_trailing_names`,
  `test_search_space_has_rib_mode_categorical` — the 33-knob trapezoid, 12 blades.
- `test_blade_objective_3d.py`: `test_whole_fan_scales_by_blade_count`,
  `test_whole_fan_scales_by_fixed_blade_count_12`, `test_default_metric_is_cycle_mean_per_n1`,
  `test_objective_mean_metric_uses_cycle_mean`, the three deflection tests — signed J_fan × 12 and the
  plate proxy as objectives.
- `test_backbone.py`: `test_to_maximization_flips_minimize_objectives`,
  `test_to_maximization_rejects_wrong_width` (three fixed objectives),
  `test_normalize_enables_extreme_magnitude_proposal` (J_fan at 1e10–1e14).
- `test_distributed_campaign.py`: `test_read_ledger_dedups_the_same_design_across_shards`,
  `test_claim_skips_designs_already_in_ledger`, `test_single_session_reaches_budget_no_duplicates`,
  `test_two_sessions_share_ledger_without_duplicating`, `test_async_reaches_budget_no_duplicates`,
  the three `test_*seeds_land*once*` tests (one evaluation per design);
  `test_read_ledger_drops_wrong_length_vector` (33 dims);
  `test_bo_fits_gp_in_maximization_frame_lighter_is_better` (mass as an objective);
  `test_pareto_from_ledger` (three V1 objectives).
- `test_blade_results.py`: `test_load_shard_rows_dedups_across_shards`, and all `recommend_blades`
  tests (ranking by single fine-3D J_fan).
- `test_blade_campaign.py`: `test_pareto_designs_nonempty` (keys `j_fan/mass_kg/deflection_m`),
  `test_fallback_designs_decode` (V1 archetypes).
- `test_redo_validation.py`: `test_headroom_stable_at_near_zero_mean`,
  `test_varied_field_has_headroom` (spread of noise-free signed J_fan as the go signal).
- `test_campaign_analysis.py`: all (4×3 panel classes, soft mass-cap label).
- `test_codec.py`, `test_orchestration.py`, `test_objective.py`, `test_cfd_objective.py`,
  `test_structural.py`, `test_inertia.py`, `test_results.py` (campaign parts), `test_architecture.py`:
  the whole 35-variable 2D-slice chain (blade-count categorical, I_wrist, plate deflection, tiers).
- `test_spike_0_7c.py`: J_fan lower-is-better, 30/100/300 CFD-hour budgets.

### Behaviours with no test

Optimizer beats random on any known problem; exact hypervolume; duplicate or replicated observations;
noisy objectives; single objective; trust-region centring and its effect; what happens after
`restart_triggered`; codec feasibility at bounds against the production predicate; penalty values after
more than one failure; first-NaN-then-finite rows; concurrent claims and concurrent steals with real
processes; reproducibility of a campaign; `stage3_seed_designs`; agreement between the four Pareto
implementations.

---

## 5. Fitness for a 20–30 build campaign on printed fans

What has to change, specifically:

1. **Single-objective acquisition.** Add a path using noisy expected improvement
   (`qLogNoisyExpectedImprovement`) for one objective (wind ÷ direction-weighted effort), keeping
   qLogNEHVI for a possible two-objective variant. Today the call raises.
2. **No trust region.** At 3–6 dimensions and ≤30 points TuRBO has no purpose, and this implementation
   measurably hurts. Default it off or remove it.
3. **Replicates as data.** Key each row by a build/measurement id, not the design hash; keep every
   measurement; allow the optimizer to propose a repeat of an existing design. Remove first-wins dedup
   and the "already known → skip" logic.
4. **Noise model.** Either keep the inferred homoskedastic noise (it recovered 10 % noise well and
   under-estimated 30 % noise at 30 points) and seed it from the rig's measured repeatability, or pass
   per-build variances from repeated swings (`SingleTaskGP(train_Yvar=...)`). Decide whether print-to-
   print variation and measurement variation are separated; duplicates are what makes that estimable.
5. **Recommendation by the model, not by the best reading.** Add a function returning the design with
   the best posterior mean (with an interval) among built designs. The best observed value is biased
   upward under noise.
6. **Failures.** A failed print or a fan that does not open is not "a very low wind value". Drop it
   from the regression and, if failures cluster, model feasibility separately. Remove
   `sanitize_objectives` from the loop.
7. **Reference and normalization.** Standardize inside the GP only; do not derive a reference point
   from the worst observation. For one objective none is needed.
8. **Batch logic.** Builds come in small plates; a batch of 3–6 with joint (not greedy) optimization is
   affordable at this size. The claim/heartbeat/shard machinery is unnecessary.
9. **Initial design.** Sobol in 3–6 dimensions with 8–12 points is fine; include the planned duplicate
   builds and the V1.1 reference fan in the initial set.
10. **Reproducibility.** Seed torch and the QMC sampler from the campaign seed and record it in the
    ledger with the library versions.
11. **A new, small codec** for the new parameters (outline, overlap, count, length, thickness), with
    integer/categorical variables handled explicitly (a count is an integer, not a floored float) and
    constraint checks that use one shared predicate.
12. **Acceptance test before any print:** on a synthetic function with the rig's expected noise level,
    the loop must beat Sobol at 20–30 evaluations in most seeds, and the posterior-mean recommendation
    must be within the noise of the true optimum. No such test exists today.

For the later simulation campaign (8–20 dimensions, printed checkpoints, multi-fidelity): nothing
reusable exists beyond `fit_gp`, the hypervolume/Pareto helpers and the no-trust-region proposal call.
The multi-fidelity modules are empty stubs.

---

## 6. Not verified

- `inertia.py` and the geometry it calls (not run).
- `campaign_analysis.py` shape classifiers and summaries (lines 260–539), skimmed only.
- `orchestration.py`, `objective.py`, `cfd_objective.py`, `spike_0_7b.py`, `spike_0_7c.py`: read in
  part, not exercised beyond the existing tests; judged on supersession.
- `fit_saas_gp` (no caller; not run).
- Claim atomicity on Google Drive (only local disk tested); whether the killed session in my simulation
  held a claim when killed.
- Why 32 Sobol designs were evaluated twice in the V1 campaign.
- Single-objective performance of the backbone (cannot run), and performance at 33 dimensions against a
  known optimum (not run; minutes-scale budget).
- The benchmark used reduced acquisition settings (4 restarts, 64 raw samples, 64 MC samples) and 8
  seeds; the trust-region result is large and consistent across q and noise, but exact numbers will move
  with settings.

---

## 7. Verdict table

| Module | Verdict | Action |
|---|---|---|
| `backbone.py` | DEFECT | Fix under an ADR (single objective, trust region, failures, seed, recommender); keep HV/Pareto/`fit_gp` |
| `blade_codec.py` | DEFECT | Move to `fanopt/v1/`; new codec for the new parameters |
| `blade_campaign.py` | DEFECT | Move to `fanopt/v1/`; rewrite loop |
| `distributed_campaign.py` | DEFECT | Move to `fanopt/v1/`; not needed for the physical campaign |
| `blade_objective_3d.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/`; rewrite objective |
| `blade_results.py` | CORRECT-BUT-V1-BOUND | Move to `fanopt/v1/` |
| `campaign_analysis.py` | CORRECT-BUT-V1-BOUND (classifiers unverified) | Move to `fanopt/v1/` |
| `results.py` | CORRECT-BUT-V1-BOUND | Lift `non_dominated_mask`/`select_diverse`; rest to `fanopt/v1/` |
| `structural.py` | CORRECT-BUT-V1-BOUND | Retire with the 2D chain |
| `redo_validation.py` | CORRECT-BUT-V1-BOUND | Keep `ranking_agreement` (add uncertainty); `headroom` to `fanopt/v1/` |
| `inertia.py` | UNVERIFIED | Retire with the 2D chain |
| `codec.py` | RETIRE | Move to `fanopt/v1/` or delete after `cfd/phase5.py` is decided |
| `objective.py`, `cfd_objective.py` | RETIRE | Delete or move to `fanopt/v1/` |
| `orchestration.py` | RETIRE | Delete or move to `fanopt/v1/` |
| `architecture.py` | RETIRE | Delete |
| `spike_0_7b.py`, `spike_0_7c.py` | RETIRE | Delete with their scripts |
| `architecture_bandit.py`, `multi_fidelity.py`, `pareto.py`, `saasbo.py`, `turbo.py` | RETIRE | Delete |

No module earns `VERIFIED` (correct and fits the new direction as is).
