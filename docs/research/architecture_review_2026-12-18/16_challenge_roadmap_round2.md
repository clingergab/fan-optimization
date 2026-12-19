# Architecture review 2026-12-18 — 16. Challenge to the round-2 draft position

Adversarial review of the round-2 draft (pinned blades kept and redesigned; objective A/B/C; V1 data
retired; "basic V1.5 first, then ML"; V1.1 demoted; anti-pivot rules).

Read in full: `README.md`, reports 7–13 in this folder, `docs/V2_plan.md`, `docs/V2_backlog.md`,
ADR-0010/0011/0012, `CLAUDE.md`, `docs/phase_logs/v2_w0_ground_truth.md`. Read in part: report 4 (§0, §2,
§4, §6, §7). Not read: reports 1, 2, 3, 5, 6 beyond what 7–13 quote; any report numbered 14 or 15 (none
is in the folder).

Labels: **[calc]** my arithmetic, inputs stated. **[repo]** read in a repo file. **[checked]** I
re-verified it this session. **[memory]** training knowledge, not verified. **[judgement]** my opinion.
No experiment was run. No web source was added; every external citation is inherited from reports 7–13.
Nothing here is a decision.

---

## 0. Verdict in brief

| Draft point | Verdict |
|---|---|
| 1. Keep pinned blades, redesign the seam, thin skins, reopen blade count | **Direction survives; three parts do not.** (a) Thin skins are presented as a premise. Under the owner's wording thickness is an output of the optimizer, and the owner said not to re-litigate weight. (b) The fallback ladder skips the all-printed TPU leaf and pleat (Q1, Q2) and goes from a TPU lip straight to glued film, which breaks the owner's own rule. (c) "Keeps the simulator" is asserted; the thin blade's own numbers put it in the regime where the reports say rigid CFD is not valid. |
| 2. Owner chooses wind definition A/B/C | **Half survives.** The question is real. But it is put as a preference when most of it is an empirical question the Stage 0 tests answer. The owner should be asked what the fan is for; the tests then pick the metric. The draft also does not say what A does to "AO for maximum wind" and to "mass is a cap" (§2.2). |
| 3. V1 data retired, simulation rebuilt and bench-checked | **Survives, with the headline corrected.** The density of 7.9e6 kg/m³ is a scaling artefact and harmless by itself. The damaging facts are the effective Reynolds number (about 2e11) and a force 88–99 % in phase with acceleration. "Failure classification" does not carry over either. Under objective A the rebuild is a larger job than the draft implies. |
| 4. Basic V1.5 first, simulation in parallel, ML third, physical loop as fallback | **Does not survive as ordered.** It puts the owner's "real objective" last, behind a simulator validation that has roughly even odds of failing, and it treats one person's time as two parallel tracks. The V1.5 fan should be the centre point of the first optimization batch, not a separate version. Physical-in-the-loop optimization should be the primary first loop, as round 1 concluded; round 2 demoted it without a reason. |
| 5. V1.1 demoted; ADR-0010/0012 superseded | **Demotion survives; supersession does not.** Superseding two ADRs accepted today on the strength of a paper study violates the draft's own rule 1. |
| 6. Anti-pivot rules | **Survive.** Two additions: a freeze on further review rounds, and a rule that one person's two tracks are sequenced, not parallel. |

Largest findings:

1. **The draft answers the owner's roadmap question with the slowest route to the thing the owner called
   the real objective.** First optimizer-chosen fan: about November 2027 to January 2028 on the draft's
   route, about May to June 2027 on the corrected one (§3).
2. **Under objective A at equal effort, rigid 3D shape is probably a small lever and the optimum runs to
   the bounds** (longest, lightest, most open). That changes what "ML-driven AO" has to work on. The
   draft does not tell the owner this (§2.2).
3. **Round 2 tested the favoured concept's rivals on paper and the favoured concept not at all.** The
   coupons that would discriminate between architectures cost about one extra hour of printing and are
   listed as optional (§6).

---

## 1. What I checked myself

| Claim | Result |
|---|---|
| V1 runs used a fluid of density about 7.9e6 kg/m³ | **[checked]** `data/stage2_probe/flat_coarse/verify.cfg.log`: Static Pressure 6.77572e+11 Pa, Density 7.868e+06 kg/m³, Velocity 3.47e-07 m/s, Mach 1e-09, Reynolds 37000. That log is a pre-trapezoid probe blade (x to 0.185 m). The cause is in the shared template, so it applies to the campaign too: `configs/su2/fan3d_unsteady.cfg.j2` sets `MACH_NUMBER= 1e-9`, `REF_DIMENSIONALIZATION= FREESTREAM_PRESS_EQ_ONE`, and a `REYNOLDS_NUMBER`, with `KIND_TURB_MODEL= NONE` |
| Effective Reynolds number about 2e11 | **[calc]** 7.868e6 × 1.93 m/s × 0.25 m ÷ 1.846e-5 = 2.06e11. Confirmed |
| Cadence | **[checked]** `git log`: commit days per month May 5, Jun 0, Jul 14, Aug 6, Sep 1, Oct 0, Nov 5, Dec 1. 32 days in 31 weeks, in bursts |
| W0 never ran the seal-only test, the flat control, the tip-deflection test or replicated wind runs | **[checked]** `v2_w0_ground_truth.md` §4, §5 |
| In-flight work | **[checked]** branch `v1.1-settled`, one commit ahead of `main`, 12 files, +383 lines: tail code with tests, ADR-0012 |
| ML scaffolding | **[checked]** `src/fanopt/bo/multi_fidelity.py` is 13 lines; there is no `src/fanopt/ml/` |
| Print path | **[checked]** `geometry/print_blade.py` (609 lines) is a voxel rebuild of the TO tet mesh. It is not a path for a 0.45 mm single-wall skin with flanges |

---

## 2. Fidelity to the owner's vision

### 2.1 Where the draft departs from what the owner said

**(a) "TO for minimal mass" has little to act on in a thin skin.**

- A 0.45–0.84 mm skin is one or two extrusion widths. There is no interior to carve, so 3D SIMP
  (`blade_topopt.py`) has no design domain.
- Report 12 says the thin blade gives TO "a genuine problem for the first time": rib layout on a skin.
  Its own nesting rule limits rib height to (p − t) − h, which is 0.3–0.55 mm per face **[repo, report 12
  §2 P2]**. Ribs that low on a 0.45 mm skin add little stiffness, and FDM cannot vary them finely. The
  real structural variables are skin thickness along the radius, flange size, dish, wall loops and
  infill. That is sizing with perhaps 5–15 variables **[judgement]**.
- This matches `V2_plan.md` D5 ("first as a thickness-map optimization on a shell model"), so it is not
  new. But the owner should hear it plainly: on a thin blade, "TO" is shell sizing under stiffness,
  buckling and seam-hold constraints. It is not topology in the V1 sense.
- If the owner wants TO as a visible part of the project, the hollow 2–2.5 mm blade (report 12's P1, or
  a sandwich per D5) is the platform where it has room. That choice should be the owner's.

**(b) The draft re-litigates weight through the architecture.**

- The owner: 212 g is not far above the 126 g party fan; focus on the rules; perhaps a cap.
- The draft: "much thinner skins bring mass to roughly 85–130 g", stated as part of the architecture.
- Thickness should be a design variable with a printing floor, found by the optimizer under the effort
  objective. The seam concept must then work across the thickness range. Two of the shortlisted
  concepts do (lap + rail at about 2.5 mm with solid bands; lap + twist + tail ear at any thickness).
  The Z-seam does not: it needs p − t ≥ 1.5–2 mm, so it forces the thin skin **[repo, reports 11 §4.1,
  12 §0.4]**.
- Reports 11 and 12 rank different concepts first (11: lap and rail; 12: Z-seam). The draft merges them
  as "one of". Choosing the Z-seam also chooses the mass. That coupling should be stated.
- The 85–130 g figure is ±30 % by report 12's own statement, uses 1.24 g/cm³ where the repo's filament
  profile is 1.32 (so 91–136 g) **[calc]**, and assumes a 55 mm tall, 220 mm long single wall prints on
  edge, which nobody has tried.

**(c) Mass cannot be only a cap, by the project's own numbers.**

- Static holding torque of the 212 g fan is 0.30 N·m, the same order as the mean absolute inertial
  torque of 0.38 N·m **[repo, report 8 §2.5]**. It is proportional to mass, has no floor, and is in no
  effort model in the repo. Over "some time" it is a candidate for what the hand feels.
- Under objective A at equal effort, inertia is the largest lever (§2.2), so mass enters the objective
  whether or not it is capped.
- Consistent reading of the owner: mass is not minimized for its own sake, effort is; effort depends on
  the mass distribution (r² about the wrist) and on the weight held. The cap is then only a guard.
  **The TO objective should be minimum wrist inertia and holding torque, not minimum mass.** Ask.

**(d) Objective A does not abandon AO, but it changes what AO is.** See §2.2.

**(e) "ML is the real objective" is placed last.** See §3.

**(f) The fallback order breaks the owner's rule.**

- Owner: a non-printed seal is acceptable only if there is truly no way to print a design that folds
  and opens with no gaps.
- Draft ladder: printed seam → TPU lip → glued film.
- Report 12's Q1 (TPU web on rigid sticks, 72–86 g) and Q2 (rigid panels with TPU hinges, 91–102 g) are
  entirely printed, sealed and stopped by construction, with TPU hinges surviving more than 2 million
  folds in the cited test **[repo, report 12 §4]**. They sit between "TPU lip fails" and "glue". The
  draft omits them. Under the owner's rule they must be tried, or ruled out by a coupon, before film.

**(g) "No gaps" is being designed for before anyone knows what it is worth.**

- The 0.8 m/s tape gain is one unreplicated session in which tape also stiffened the fan. The seal-only
  test (loose strips, "test D") has been on the W0 list since 2026-11-29 and has not been run
  **[checked]**.
- The draft commits a blade redesign to sealing without that number. If the owner wants no gaps as a
  product property, fine, but it should be said, and "no gap" should be defined: report 11's threshold
  is a held gap of 0.5 mm or less over 4 mm of overlap (under 3 % leak), which is not light-tight.

### 2.2 What objective A does to the optimization [calc + judgement]

Take A with equal effort and a free stroke (report 13's recommendation), effort dominated by inertia.

- At equal push power and frequency, peak angular speed goes as 1/√(I_fan + I_hand). Speed at the face
  goes roughly with tip speed; cooling goes as speed^0.6.
- Inputs: I_hand 1.5e-3 kg·m² (sourced range 1.0–3.3e-3); fan inertia about a wrist 65 mm behind the
  pin from report 12's W₆₅ ÷ 76.97: as built 6.43e-3; thin 128 g 3.5e-3; thin 85 g 2.2e-3.

| Fan | I_fan + I_hand (10⁻³) | Tip speed vs as built | Cooling coefficient vs as built |
|---|---|---|---|
| As built, 212 g | 7.93 | 1.00 | 1.00 |
| Thin, 128 g | 5.0 | 1.26 | 1.15 |
| Thin, 85 g | 3.7 | 1.46 | 1.26 |

- Length: tip speed goes with the lever. A 300 mm blade (the bed allows it; the party fan is 345 mm)
  against 220 mm is 1.3× at equal angular speed, less at equal effort because inertia rises. Still tens
  of percent.
- Rigid shape at a fixed outline: the project's only data are ±6 % in both-strokes force across shapes,
  from runs now known to be unphysical, and shape moves inertia by ±4 % (W1), which is ±2 % in tip speed.

Consequences the draft does not state:

1. **Under A the big levers are length, mass distribution, opening angle, sealing and perhaps flex.**
   The optimum runs to the bounds: longest that fits the bed and the pocket, thinnest that prints and
   holds, widest open. A search adds little there. The content is in the constraints (seam hold,
   buckling, fold envelope, comfort), which are structural and mechanical.
2. **The shape levers left to AO are few:** tip planform and where the tip stream goes relative to the
   face, dish (which also stiffens, report 12 §2 P4), and stiffness distribution. That is a coupled
   10–20 variable problem, well suited to Gaussian-process optimization. It is not a free-form neural
   shape problem.
3. **Blade length is a first-order variable and the draft does not reopen it.** It reopens blade count
   only. `V2_plan.md` §4 locks 220 mm.
4. **If the flat-against-dished test shows shape is worth under 10 %**, the owner has three honest
   options: accept a small-lever ML problem on sizing and planform; choose a directed-wind purpose
   (fanning someone else, a one-sided push), for which B or C is a legitimate product definition and
   shape is the whole point; or split into two deliverables as report 7 §5.4 proposed. The draft dropped
   that purpose question between rounds.

### 2.3 Where the owner's wording is ambiguous or in tension with the record

| # | Wording | Problem | Question to ask |
|---|---|---|---|
| Q1 | "maximum wind" | Wind where, for whom? The 2026-07-19 operator note says "you only want airflow on the productive stroke"; the 2026-12-18 wording says not just one stroke | Is the purpose to cool the person holding the fan? Where is your face when you fan (the video will show)? If yes, the metric is air speed at the face and the tests decide whether a one-sided term adds anything |
| Q2 | "maximize wind and minimize effort" | Two objectives. A ratio is maximized by a small slow fan (report 7 §1.5) | Most wind at a fixed comfortable effort, least effort at a required wind, or a front to choose from? |
| Q3 | "TO for minimal mass" with "maybe a cap on total weight" | Minimized or capped? | May the structure step minimize swing inertia and held weight instead of mass? What cap: 300 g (no rationale), 212 g (never heavier than V1), or other? |
| Q4 | "3D printable", "entire fan" | Pin is metal; R11 says single material; the printer co-prints TPU | Does TPU co-printed in the same job count as printed? Is the metal pin still the one exception? PLA or PETG? |
| Q5 | "folds and opens with no gaps" | Light-tight contact, or aerodynamically sealed (0.3–0.5 mm held gap)? Requirement in itself, or a means to wind? | Which? If a means, the seal-only test decides how much design effort it gets |
| Q6 | "continuously for some time" | No time term exists. The only recorded complaints are palm pain and the hub block | Should comfort (time to discomfort, grip) be a pass/fail requirement? How long is "some time"? |
| Q7 | "ML version is the real objective" | Means or end? V1 was already Bayesian optimization with BoTorch | Is success the best fan, or a demonstrated surrogate/active-learning pipeline, or both? Would optimization over printed fans measured on a bench count as "the ML version", or must it be simulation-driven? |
| Q8 | 126 g party fan as the weight reference | That fan is 345 mm long; fan 00 is 220 mm (235 mm measured) | Is blade length free up to about 300 mm? What folded size is acceptable (length × width × thickness)? |
| Q9 | "up and down", stronger downward | See §5 | Which way is "down" relative to the fan face and to your face? |
| Q10 | 12 blades "EXACTLY, always" (2026-07-30) | Draft reopens it | Is 8 wider blades (75 mm wide closed, 16–20 mm hub) acceptable? |
| Q11 | Lights later, "must not compromise" V2 | A 0.45 mm skin has no channel; options shrink to hub-lit translucent skin or thick guards | Is a lit-from-the-hub translucent blade enough for V2.5, or must the blade keep a 2.2–2.6 mm section somewhere? |
| Q12 | Success test | No plan ever named one against a bought fan | Beat your own flat control, beat the party fan at equal effort, or both? Blind, by whom? |

---

## 3. Staging

### 3.1 What the draft's order costs [calc + judgement]

Person-days (pd), one person with an assistant, tests included per `CLAUDE.md`. Cadence 2 pd/week
central (1.5–3), from the commit record.

| Item | pd | Note |
|---|---|---|
| Stage 0 facts | 3 | One evening and one helper session, plus write-up |
| Stage 0 coupons | 8–12 | The draft says "about 10 hours of print". The print is unattended. The cost is parametric CAD for arc rails, flanges, twist and an arc tip, and report 11 itself expects "two or three coupon iterations" |
| Blade platform: generator, seam features, new print path, tests | 10–15 | The voxel print path does not serve a thin skin **[checked]** |
| V1.5 hand design, two build iterations | 6–10 | |
| Bench: probe or catch plate, protocol code; later swing rig | 4 + 6–10 | |
| Simulation rebuild (W2), whole fan, velocity at the face | 20–30 | §3.3 |
| Validation fans printed, measured, compared | 6–8 | |
| ML campaign set-up and first printed result | 12–18 | Plus weeks of compute |
| **Total to the first optimizer-chosen fan, draft order** | **about 80–105** | 40–52 weeks at 2 pd/week |

- **Draft route:** first optimizer-chosen fan about **November 2027 to January 2028**. Range August 2027
  (July-style bursts) to mid-2028.
- **"Straight to ML, coupons only":** saves the V1.5 iterations (6–10 pd) and nothing else, because the
  platform, the rebuild and the validation prints are needed anyway. About **September to November
  2027**. Coupons do not show eleven seams closing together, staircase build-up, or grip. I put 40 %
  on the first optimized fan failing mechanically, costing 6–10 weeks **[judgement]**. Skipping
  validation to go faster is V1 again.
- **Corrected route (§8):** first optimizer-chosen fan about **May to June 2027**; a simulation-chosen
  fan about **December 2027 to March 2028** if the simulator earns its place.

"In parallel" in the draft hides the main schedule fact: there is one person. The simulation rebuild and
the physical baseline draw on the same 2 days a week.

### 3.2 Is "basic V1.5 first" right?

Partly. A printed, working fan on the new blade must exist before any campaign; coupons cannot stand in
for it. But a separately hand-designed version is the wrong form:

- It delays the owner's stated objective by a stage and produces one data point.
- The same print nights can produce a designed batch: the centre point (which is the V1.5 fan) plus four
  contrasts on the highest-authority variables (thickness, length, tip overlap, dish). Twelve blades are
  8–15 h unattended **[repo, print_guide]** and about 2–5 USD of filament.
- That batch proves the mechanics, measures build-to-build spread (one duplicate), gives the simulator
  its validation set, and seeds a Gaussian-process model. Batch 1 is then optimizer-chosen.

So: **yes to a basic fan first, as iteration 0 of the ML loop, not as a version.** That is a direct
answer to the owner: the ML version is the main version from the first full print onward.

Round 1 reached this ("the first optimized version should be optimized on printed fans"). Round 2 moved
it to "fallback if the simulator fails". Nothing measured changed in between. A fan costs a night of
printing; a whole-fan simulation costs 5–20 h and has never matched a measurement. On present evidence
the printed fan is the cheaper and the only trustworthy evaluator.

Limit: 20–30 builds support 3–6 variables. Shape detail in 10–20 dimensions needs the simulator. So the
simulator matters, but for the second optimized fan, not the first.

### 3.3 Will the simulation rebuild stall the project?

On the critical path, probably yes **[judgement]**:

- SU2 incompressible with ±40° rigid motion in still air in 3D is undemonstrated; the evidence is a ±8°
  2D regression case run for two steps **[repo, report 8 §8.2]**.
- Objective A needs air speed on a patch 0.3–0.4 m from the fan. V1 needed only a surface force. Carrying
  shed vortices that far without smearing needs a fine mesh well away from the blade, and the probe is
  fixed in the room while the mesh rotates. Laminar at an effective Reynolds number of 4e4 with a
  separated wake is also doubtful. I would expect 3–10× the cost of a force-only run **[judgement]**.
- That shifts the tool choice. A Cartesian GPU solver carries a wake cheaply, and its known weakness
  (noisy force on a staircase boundary, fatal for a 2–7 % signed residual) matters much less for a
  velocity average at a distance. Objective A makes the fast solver more plausible than objective B
  did. Nobody has tested this.
- The thin blade is not clearly a rigid body. Report 12 gives its first bending mode as 5.6 Hz with
  printed modulus and air: 2.8× a 2 Hz stroke, and about 2× if the real stroke is 2.6–3 Hz. Reports 4
  and 8 put the need for two-way coupling below a ratio of about 3. Engaged seams may raise it; report
  12 says it did not calculate by how much. So "keeps the simulator" is unproven for the blade the
  draft proposes.
- Odds that a rebuilt simulator passes a discriminating check within a 6-week effort box: about even
  **[judgement]**.

### 3.4 Minimum viable validation

The draft: "reproduce measured differences between a few printed fans". Which differences? If shapes
differ by under 10 % and the bench spread is about 5 %, no small set can tell a good simulator from a
poor one (report 7 §1.4 on rank correlations still applies).

Minimum set **[judgement]**:

1. **Contrasts chosen to be large and physically distinct**, each expected above 3σ of the bench:
   size (two radii), flat against dished at equal mass and outline, flip of an asymmetric shape, and one
   stiffness pair.
2. **Validation articles need not fold.** Card or foam-board sectors and printed paddles (3 h each) are
   rigid and cheap. Validation can start before the blade platform exists.
3. **Pass:** for at least three of four contrasts the simulator gets the direction right and the ratio
   within half the measured effect; absolute speed at the patch within ±25 %; a flat plate's peak force
   within a factor of 1.5 of the oscillating-plate drag estimate.
4. **Then** the batch-0 folding fans as a hold-out. The result is a weight in a multi-source model, not
   a pass (report 7 §6.3).
5. **Box:** 6 weeks of effort. Fail: the simulator stays out; it is not retried without a new physical
   finding.

---

## 4. Spikes

### 4.1 What is wrong with the draft's Stage 0

- **Missing, and decisive:** the ballast test and the stiffness sweep (both in round 1's S0, dropped in
  round 2); the flat-against-curved comparison at equal mass (deferred since May); the seal-only test;
  the pendulum inertia; a duplicate build; the solver go/no-go; the up/down asymmetry (§5); and the
  coupons for the rival architectures (§6).
- **The flip test cannot answer the shape question under A.** A predicts no flip difference. Curvature
  could still raise or lower both-strokes wind. Only flat against curved at equal mass and outline
  tests that.
- **"About 10 hours of print coupons"** is 4–8 weeks of calendar time (§3.1).
- **Order:** the video comes first because it fixes the stroke, the pivot joint, the stroke plane and
  the face position that every other test and the rig use.
- **Which decides most:** the video (specifies everything), the ballast test (decides whether inertia
  matters to this owner, hence thin against hollow, hence how much TO there is), and flat against dished
  (decides whether shape AO has anything to chase).
- **Low value:** searching Drive for campaign force histories (the runs are unphysical; 15 minutes at
  most); a full tuft survey before the video says where the face is.

### 4.2 The list I would hand the owner

Write the prediction before each test. Columns: time is hands-on; cost in USD.

| # | Spike | Steps | Time, cost | Prediction to write down | Decision it drives |
|---|---|---|---|---|---|
| S1 | **Stroke and geometry video** | Phone slow-motion, side and front, 30 s each, fanning your own face with the small fan, the party fan and fan 00. Read frequency, amplitude, which joint moves, stroke plane against vertical, fan-to-face distance and direction, grip, wrist-to-pin distance | 30 min, 0 | Mine: 2.3–3 Hz, forearm involved, face within 40 cm and off the fan normal for at least one fan | Respecify the stroke if f·θ₀ differs from ±40°, 2 Hz by over 25 % or the elbow moves. Fixes the face patch, the rig and the simulation kinematics |
| S2 | **Up against down** (§5) | (a) From S1 and a phone gyro on the hand (phyphox): peak speed and duration of each half-stroke, 3 fans. (b) Isometric: forearm supported, pull a luggage scale down, then up, at the grip, 3 tries each; note the lever. (c) Fan with fan 00 for 60 s blade up, then blade down (pendulum grip), then stroke plane horizontal; rate exertion | 45 min, 0–10 | §5.3 | Whether effort gets direction weights; whether the kinematics are a measured asymmetric waveform; whether gravity and held weight enter the effort model |
| S3 | **Meter sign test** | Desk fan through the front, then the back of the vane; then move the vane itself ±10 cm at 2 Hz in still air | 10 min, 0 | Unsigned; reads about 0.8 m/s or more in to-and-fro motion | How every past and future vane number is read |
| S4 | **Pendulum inertia** | Hang each fan from the grip point, time 20 swings; weigh; find the balance point | 30 min, 0 | Fan 00: 5.2–6.5e-3 kg·m² about the grip | Replaces the modelled inertia in every effort number |
| S5 | **Ballast test** | Tape coins to the small store fan to match fan 00's inertia (S4). Helper hands over plain and ballasted in random order. 60 s each, self-chosen stroke, filmed. Rate exertion and cooling; read the frequency | 45 min, 0 | Report 13's model: the ballasted fan is swung slower or rated clearly harder. Owner's stated view implies little difference | Large effect: inertia belongs in the objective and thin blades are justified by a measurement. No effect: the hollow, TO-rich, light-friendly blade stays a full candidate and mass really is only a cap |
| S6 | **Flip test and blind ratings** | Report 13 T2 and T3: fan 00 taped, A B B A × 5 at the face position from S1; flat store fan as the null; helper-fanned ratings of six conditions; ten forced choices on orientation | 2 h with a helper, 0 | B predicts about 3.9 against 2.3 m/s and orientation obvious. A predicts no difference beyond 0.2 m/s | Retire or keep signed thrust (report 13 §6.3 rule). Records which printed face is the good one |
| S7 | **Seal-only test** | Fan 00: untaped; loose strips taped at their edges only (seals, does not tie); tips tied only; fully taped. A B C D D C B A × 3, metronome, marked distance | 1.5 h, 0 | Mine: seal alone under 0.3 m/s; most of the 0.8 is tie and stiffness | How much the seam design must seal against how much it must hold. Sets the gap tolerance |
| S8 | **Flat against dished paddle** | Print two paddles of one outline and mass, one flat, one with a 12° dish (report 12 P11, about 3 h each). Same tests as S6, plus a tip-load deflection | 1.5 h hands-on, 3 | Mine: under 10 % difference in reading and rating; dished 2–3× stiffer | Whether rigid 3D shape is an AO lever at all under A. First simulator validation pair |
| S9 | **Stiffness sweep** | Four card or plastic-sheet sectors of fan 00's outline in stepped thickness; S6 protocol; film the tip lag | 1.5 h, 5 | Flexible sectors within ±10 % of stiff unless one sits near the stroke frequency | Stiffness floor for the structure step; whether flex is a lever, a constraint or neither; whether rigid simulation is admissible |
| S10 | **Fan 00 gap check** | Feeler gauges on two blades off the fan, pinned: closed, then open (report 11 coupon 0) | 15 min, 0 | Gaps open but not closed (systematic bow) | Whether a designed twist can cancel the misfit |
| S11 | **Seam coupons, favoured concepts** | Report 11 coupons 2, 3, 4 on one plate, then coupon 1; report 12's three-blade Z-seam at 0.45 and 0.84 mm. Add to every coupon: 1000 open–close cycles, a 1 m drop, and a phone sound reading while shaken at 2 Hz | 8–12 pd over 4–8 weeks, 5 | Report 11: 70 % rail, 50 % lips, 60 % twist. Mine: single 0.45 mm wall fails backlight or straightness; 0.84 mm passes | Which seam; hence the thickness range, the blade count question and the print path |
| S12 | **Rival-architecture coupons** | Report 12's 25-minute leaf quarter and crease strips in PLA and PETG, folded to failure. If Q4 is yes: a TPU-hinged pair of panels and a TPU lip on a PLA strip (also the first TPU job on this printer) | 2 h, 0–35 (TPU spool) | Report 12: crease dies under 1000 folds. Mine: TPU hinge survives; printing TPU on this machine takes more than one try | Whether "pinned blades" is a finding or a preference (§6). Establishes the fallback ladder the owner's rule requires |
| S13 | **Solver go/no-go** | One flat plate in real air, incompressible, ±40° at the measured stroke about the wrist, velocity recorded at the face patch. Try SU2 incompressible and one Cartesian GPU solver. Compare peak force with 0.1–0.3 N and patch speed with the S6 probe reading. Resolve the force sign convention here | 5 pd, boxed; compute only | Mine: SU2 runs but the far wake is smeared; the GPU solver gives a usable patch speed in under an hour per run | Whether a simulation track exists, with which tool, and whether neural surrogates are ever affordable |
| S14 | **Comfort and tail** | Print the curved V1.1 once (no strip). Swing to a metronome until it hurts; chalk on the base; against fan 00 and the party fan | 12 h unattended + 1 h, 5 | Tail at least doubles the time to discomfort | Tail length and grip on the new blade. The one recorded user complaint |
| S15 | **Duplicate build** (in batch 0) | Print and assemble the centre fan twice; full protocol on both | one extra print night | Spread under 5 % | Noise floor. Above the expected parameter effects: build the swing rig before any optimization |
| S16 | **Tufts** (only if S1 shows the face off the normal) | Threads on a wire at the face position and beyond the tip, slow-motion | 20 min, 0 | Steady stream beyond the tip, to-and-fro along the normal | Whether tip aiming is a design variable |

Order: S1, S2, S3, S4 in one evening (S10 too). S5, S6, S7 in one helper session. S8, S9, S14 print or cut
in the background and are tested in a second helper session. S11 and S12 run from day one. S13 starts
after S1 and S6, because they define what it must reproduce.

---

## 5. The owner's added point: up-stroke and down-stroke effort

The owner describes the stroke as up and down, expects more pulling force downward than upward, and asks
whether this needs a spike. **Yes; it costs nothing beyond S1 and it bears on the objective.** It is S2.

### 5.1 Three separate asymmetries

1. **Muscle strength by direction.** For most joints the two directions are not equally strong; wrist
   flexion is commonly stronger than extension by something like 1.5–2× **[memory, unverified]**. Which
   pair applies depends on which joint moves and how the fan is gripped, which S1 records.
2. **Gravity.** For fan 00, weight × lever = 0.30 N·m **[repo]**. What it does depends on the stroke
   plane and grip **[calc]**:
   - Blade roughly horizontal, stroke in a vertical plane: a nearly constant 0.30 N·m offset. Lifting
     muscles carry it all the time; the up half-stroke needs up to 0.9 N·m, the down half-stroke 0.3.
   - Blade pointing up, swinging about vertical: gravity acts as a negative spring of 0.30 N·m/rad
     against an inertial 0.86 N·m/rad (I·ω² at 2 Hz), so peak torque rises by about 35 %.
   - Blade hanging down: the same 35 % the other way (a pendulum; gravity returns the fan).
   - The ratio g·r_com ÷ (k²·ω²) is 0.35 at 2 Hz and 0.16 at 3 Hz, and does not depend on total mass for
     a given mass distribution. Lighter fans cut the absolute torque, not the asymmetry.
3. **Kinematics.** People may swing faster one way. An asymmetric stroke makes even a flat fan send more
   air one way, and it changes which muscles do the accelerating.

### 5.2 How it interacts with the objective

- **A direction-weighted effort measure is simple to write:** effort = mean of (torque ÷ capacity in
  that direction)², with the two capacities from S2(b) and gravity included from S1's stroke plane. It
  replaces report 13's E3 at no modelling cost.
- **It cannot do much through inertia.** In each half-stroke the fan is first accelerated by one muscle
  group and then braked by the other. Inertial torque is therefore split evenly between directions
  whatever the blade's shape. Shape can move only the aerodynamic torque (which always opposes the
  motion, so on the down-stroke it loads the down muscles) and nothing else **[calc]**.
- **Size of the lever:** aerodynamic work is about 15–25 % of the total for a 85–212 g fan and about
  half for a 24 g fan (report 8 §2.5, report 12 totals). If the weak direction costs, say, 1.7× the
  strong one, putting all the air load on the strong stroke saves at most about 5–10 % of weighted
  effort on a pinned-blade fan **[calc, rough]**.
- **Against that,** under objective A an asymmetric fan gives up wind on its weak stroke. The trade
  favours a deliberately asymmetric fan (most wind on the cheap stroke) only if three things hold
  together: the strength ratio is large; the fan is light enough that air load is a large share of
  effort; and the wind metric does not penalize one-stroke delivery (objective C, or A where the tests
  show the face receives mainly one stroke).
- **Loads are small against capacity.** Peak torque 0.6 N·m is of the order of 5 % of wrist capacity
  **[memory, unverified]**. At that level the strength asymmetry may be imperceptible, which fits the
  record: the complaints are palm pain and the hub, not tiredness. Gravity and held weight are the more
  likely thing felt. S2(c) tests exactly that.
- **So the default is: treat both strokes equally for wind, weight effort by direction, and use the
  measured stroke waveform.** Promote an asymmetric blade to a design goal only if S2 and S6 both say so.
- It also bears on the pivot question: "down" muscles being stronger is most marked at the elbow and
  shoulder. If S1 shows the forearm moving, the hand-inertia floor and every effort ratio in reports
  8, 12 and 13 change (report 8 §2.5 item 2).

### 5.3 Predictions to write down for S2

- Peak speed down ÷ up: mine 1.1–1.3 if the stroke plane is near vertical, about 1.0 if horizontal.
- Isometric down ÷ up at the grip: mine 1.3–2.0.
- Peak swing torque ÷ weaker isometric capacity: mine under 10 %.
- Exertion: blade-up rated harder than blade-down for fan 00, no difference for the small fan.

Decision thresholds **[judgement]**: half-stroke durations or peak speeds differing by more than 15 %:
the simulation and rig use the measured waveform, not a sine. Isometric ratio above 1.5 and swing torque
above 15 % of the weaker capacity: direction weights go into the effort measure. Blade-up against
blade-down rated differently: gravity and held weight go into the effort model and the grip orientation
becomes part of the specified stroke.

### 5.4 Where it sits in the documents

- `V2_backlog.md` "Asymmetric-stroke physics in J_fan" proposes `w_p · J_productive + (1 − w_p) · J_return`
  with `w_p` from an IMU. It weights the **wind** by stroke. The owner's point is about **effort** by
  stroke. Both are needed, and they are different terms. The entry's description of the current metric
  ("rewards equal forward/backward drag") is also wrong: the coded signed mean scores equal drag as zero
  (report 10 §3.6).
- `V2_plan.md` §5 lists "whether the stroke itself becomes asymmetric in the objective" as still open,
  "needs the W0/W2 measurements first".
- **Place in the roadmap:** S2 in Stage R0, the same evening as the video. Its result is an input to the
  objective decision in R1, recorded in the same ADR that replaces D1: wind definition, effort measure
  with direction weights and gravity, stroke waveform, face position. That closes the §5 open item and
  retires or rewrites the backlog entry. It is not a workstream of its own.

---

## 6. Motivated-reasoning check

Round 1: reopen everything; a leaf may win. Round 2: keep pinned blades, redesign them.

**What legitimately changed:** the owner's rule that the fan be printed. Fabric at 35–40 g/m² was the
leaf's whole advantage; a printed sheet is 250–520 g/m². A changed constraint is a sound reason for a
changed answer.

**What looks comfortable:**

1. **Unequal scepticism.** The printed leaf was closed on a literature number for different specimens
   (two-shell, 100 % infill hinges; no data for a single 0.2 mm layer; the most relevant paper's body
   unread, report 12 §9), and its own 25-minute kill test was left "optional". The Z-seam has no prior
   art, under 1 mm of hook on a 220 mm flexing wall, and no test, and it was scored 4 of 5 on sealing
   and 3 of 5 on risk.
2. **The ranking rests on weights the reviewer chose.** Printed tier ×5 comes from the R11 single-material
   rule, which the owner's 2026-12-18 statement does not repeat. With that weight at zero, report 12's
   own table gives Q3 97.5, Q2 93.5, P2 and P4 93.0: an all-printed TPU-hinged pleat ties the pinned
   blade. What then separates them is the AO, TO and simulability columns, which is the ML preference,
   not evidence.
3. **"Keeps the simulator" has no cash value today.** No simulator here has passed a check, the one in
   the repo ran an unphysical fluid state, and the proposed thin blade may not be rigid (§3.3).
4. **Partial exoneration.** Round 2 does not preserve the most code. The per-blade 3D TO, the voxel
   print path and the detent all go under the thin-skin proposal. What it keeps is the pin, the fold
   gate, the codec and the CFD plumbing.

**Evidence that would separate sound from comfortable:**

| Test | If it comes out this way | Then |
|---|---|---|
| S11 seam coupons | A printed seam holds 0.5 mm over 1000 cycles | Pinned blades are supported by a measurement |
| S12 crease and TPU-hinge coupons | PETG crease under 1000 folds; TPU hinge fine | Printed one-material leaf is dead by measurement; the TPU pleat is the live rival and the correct fallback before film |
| S5 ballast | No felt difference | The effort case for thin skins weakens; the leaf's remaining advantage also weakens |
| S9 and S13 | Thin blades flex enough to matter, or no solver validates | The simulability argument for pinned blades is gone; choose on mechanics alone |
| S8 | Shape under 10 % | The "rich AO space" argument for pinned blades is gone too |

My reading **[judgement]**: the round-2 conclusion is probably right (about 65 %), for a reason neither
round states: under a printed-only rule every alternative is an untested mechanism as well, and the
pinned blade is the one whose failure modes are known. It is not yet a finding. One plate of coupons
makes it one.

---

## 7. What the draft is silent on

| Topic | Gap | What to do |
|---|---|---|
| Grip, comfort, tail | The only recorded complaint is palm pain. The draft keeps one comfort print and no requirement. A tail on a 30 mm block does not transfer cleanly to a 16–24 mm thin stack with flanges and a stop ear | S14; make time-to-discomfort a pass/fail in the ship test; the tail code on `v1.1-settled` is reusable on any pinned blade |
| LEDs (V2.5) | Thin skin removes the channel options (C, D) and leaves hub-lit translucent skin (A, B) | Q11 before the thickness range is fixed |
| Durability | Thin PLA edges chip; hooks under 1 mm; published printed fans report broken tabs; PLA creeps in heat; R11 asked for 3,000 open–close cycles and a 30-minute wave | Cycle, drop and heat-soak checks on the S11 coupons; PETG as the default material question (Q4) |
| Noise | Rails and lips at 0.2–0.25 mm clearance will chatter at 2 Hz; a print-in-place fan's author calls it louder than a normal fan | Phone sound reading in S11 and in every batch |
| 300 g cap, 90 mm stack | The cap is unenforced and has no rationale; the stack bound is obsolete for thin blades; 8 blades close to 75 mm wide | Q3, Q8: the owner states a folded envelope and a cap; both become enforced constraints |
| 838-run dataset | The draft keeps it for failure classification. That does not carry over: the failures are meshing and divergence of this codec on this compressible set-up, and both change | State it plainly: value is the lessons (best found by run 377; 24 of 33 dimensions inert; coarse tier resolves about 15 %) and practice data for tooling. ADR-0011 decision 1's "use without a check" should not be accepted |
| Fluid-state finding | It contradicts the August audit ("validated signed-rectification signal") and is in no ADR or plan | Record it as a dated finding once S13 reproduces or refutes the force phase on a flat plate. Lead with the Reynolds number and force phase, not the density |
| The other session | ADR-0010 and 0012 were accepted today; this review proposes to supersede them the same day | Do not supersede. ADR-0010 decision 3 and ADR-0012's contingency already gate the strip on a test. Merge the tail code. Hold ADR-0011 as proposed. Owner asks both sessions to open no new ADR until R0 data exist |
| V2 plan W0–W9 | Not mapped | Table below |
| How ML is used | "ML-driven optimization" is undefined; V1 was already BoTorch | §7.1 |

**Mapping of `V2_plan.md`** (the plan itself changes only when the owner decides, per `CLAUDE.md` §7.2):

| Item | Status under this review |
|---|---|
| D1 objective (signed `J_fan` ÷ `W_cycle`) | Reopened. Replaced in R1 by one ADR: wind, effort, stroke, face position |
| D2 design space | Reopened: adds length, overlap, tip shape, count, seam, thickness to the print floor |
| D3, D7, D8, D9 | Stand, folded into S13 and Track S; add velocity output and correct viscosity |
| D5 structure | Stands; objective becomes inertia and held weight under stiffness, buckling, seam hold |
| §4 "what still binds" | 12 blades, 220 mm, ±40°/2 Hz, single material, detent are each questioned by the draft or by R0. Owner decisions |
| W0 | Becomes R0. Its unrun items (flat control, tip deflection, thickness series, replicated wind) are in S6–S9 |
| W1 | Done on the old blade with a modelled inertia and no hand, gravity or direction terms. Redo is hours once S2, S4 exist |
| W2 | Becomes S13 then Track S. "Re-run 10–20 V1 designs" is dropped if the blade changes |
| W3 | Stands; the flex check moves earlier because of the thin blade |
| W4 | Becomes the platform build |
| W5 | Tooling practice only |
| W6 | Becomes multi-source data: printed batches first, simulation when it has a weight |
| W7 | Shell sizing; calibrated by S8, S9 deflections |
| W8 | Stands, later |
| W9 | No longer last: a printed checkpoint every batch |

### 7.1 How ML is actually used

| Data source | Cost per point | Points affordable | What can be learned from it |
|---|---|---|---|
| Analytic model: mass, inertia, gravity, seam geometry, beam stiffness | seconds | unlimited | Nothing needs learning; optimize directly. Screens designs |
| Shell structural model | seconds to minutes | thousands | A neural or Gaussian-process surrogate of stiffness, buckling and seam gap is affordable here. This is the honest home for "ML in TO" |
| Printed fans on the bench | one print night, 2–5 USD, 1 h hands-on | 20–40 | Gaussian-process model over 3–6 variables with measured noise; batch proposals of 4–5. Top fidelity |
| Body-fitted CFD, whole fan | 5–20 h, more with a face-patch output | 100–300 | Gaussian process in 8–20 dimensions, as a lower fidelity with a discrepancy term fitted to the printed fans |
| GPU Cartesian solver, if S13 passes | under 1 GPU-hour | thousands | The only route to field surrogates, active learning over a large space, or free-form shapes |

- The core method on every route is multi-source Bayesian optimization with printed fans as the top
  fidelity. `bo/multi_fidelity.py` is a stub, about a week of work (report 4).
- "Surrogates and active learning on GPUs" in the sense of `V2_plan.md` §0 depends on one result: S13.
  That is why the solver spike belongs in R0 and not after a V1.5 fan.
- What separates V2 from V1 as "the ML version" is then: a validated objective, physical data in the
  loop, a discrepancy model, and (if S13 passes) a learned surrogate. Not a bigger network.

---

## 8. Corrected roadmap

One person, 2 pd/week central. Costs are parts and filament. Thresholds are my judgement, for the owner
to set.

| Stage | Do | Duration | Cost | Decision points and kill criteria |
|---|---|---|---|---|
| **R0 Facts and coupons** | S1–S7, S10 in two sessions. S8, S9, S14 in the background. S11, S12 coupons, two rounds. S13 boxed at 5 pd. Owner answers Q1–Q12 as far as possible without data. Both sessions open no new ADR | 5–8 weeks (to about mid-February 2027) | 20–60 USD | S1: respecify the stroke. S6: retire signed thrust per report 13 §6.3. S5: inertia in or out of the objective. S11 and S12: architecture (below). S13: simulation track exists or not, and with which tool |
| **R1 Decisions** | One ADR for the objective (wind, effort with direction weights and gravity, stroke waveform, face position, comparison at equal effort or fixed stroke). One for the architecture and its fallback ladder. One line each for cap, folded envelope, length, count, material, ship test. `V2_plan.md` updated to record them | 1 day | 0 | **Architecture rule:** a Tier-1 seam passes S11 → pinned blades, thickness free. Only a TPU lip passes → pinned blades with TPU if Q4 allows. Neither → TPU pleat or web (Q2, Q1) if S12 passed. None → film strip on pinned blades, and ADR-0010 stands as written. **Shape rule:** S8 under 10 % and S6 shows no orientation effect → shape is not a primary variable; the owner picks among the three options in §2.2 |
| **R2 Platform and batch 0** | Parametric blade and seam generator, direct print path, tests. Bench protocol: probe at the face patch, gyro on the hand, metronome, A B B A. Print 5 fans: the centre point (the "V1.5" fan), a duplicate of it, and 3 contrasts on the variables R0 ranked highest. Mechanical, comfort, noise and durability checks on all | 8–12 weeks (to about early May 2027) | 30–60 USD | Centre fan fails seal, stop or hold after two iterations → next rung of the ladder. Duplicate spread above the contrasts → build the swing rig (75–100 USD, 6–10 pd) before any optimization. No contrast above 2σ → the family has no optimizable lever at this resolution: ship the centre fan and ask Q7 again |
| **R3 Optimization on printed fans** | Gaussian-process model on batch 0; batches of 4–5 optimizer-chosen fans, 3–6 variables, two to three batches. The best fan always exists in the hand | 6–10 weeks; **first optimizer-chosen fans about late May to June 2027** | 40–80 USD | After 12 builds no parameter effect above twice the build spread → stop; ship the best. Two batches without improvement → stop |
| **Track S Simulator** (only if S13 passed; sequenced after batch 0, not beside it) | Rebuild with the chosen tool and the R1 objective. Validate per §3.4 on paddles and sectors, then on the R2–R3 fans as a hold-out. Output: a weight in the multi-source model | 6 weeks of effort, boxed; about July to October 2027 | compute | Fails the §3.4 set → stays out; not retried without a new physical finding |
| **R4 Simulation-assisted campaign** (conditional) | Multi-source optimization in 8–20 variables, shape included; structure step as shell sizing in the loop; learned surrogates only on the fast solver. Printed checkpoint every two weeks or 50 runs | 8–12 weeks; simulation-chosen fan about **December 2027 to March 2028** | compute + 30–50 USD | Two consecutive checkpoints where the print contradicts the predicted gain → stop the campaign |
| **R5 Ship** | The Q12 test: blind, helper-fanned and self-fanned, against the flat control and the party fan, with comfort, fold, noise and durability | 1–2 weeks | — | — |

Totals **[judgement]**: 150–300 USD. An optimizer-chosen, printed, working fan in about 5–6 months; the
simulation-driven version 6–9 months after that, if it earns its place. If the owner answers Q7 with
"simulation-driven or it does not count", R3 shrinks to batch 0 plus one batch and Track S moves up,
and the first optimizer-chosen fan moves to about the end of 2027.

Dominant risks, in order **[judgement]**: (1) no printed seam holds across eleven seams at once (30 %);
(2) no lever inside the chosen family exceeds the bench noise, so there is nothing to optimize (35 %);
(3) the simulator does not validate (50 %); (4) cadence: an October- or June-style gap doubles any date
above.

Anti-pivot rules, kept from the draft, with three additions:

1. No plan or ADR change without a new measurement. (Applied to this review: ADR-0010/0012 are held,
   not superseded.)
2. Predictions written before each test.
3. A standing control set: small store fan, party fan, fan 00, one flat sheet sector.
4. The current best design exists as a printed, hand-tested fan.
5. **No further review round until R0 data exist.** This folder is sixteen documents and no measurement.
6. **One person, one critical-path track at a time.** Anything called "parallel" is print time or compute.
7. **Every architecture claim names the coupon that would kill it, and the coupon is printed.**

---

## 9. What I concede to the draft

- Under a printed-only rule the pinned blade is the reasonable main line, pending one plate of coupons.
- The present blade-to-blade interface cannot be retrofitted; a redesign is needed.
- The V1 campaign should not seed V2.
- A simulation campaign before a bench check would repeat V1.
- A working printed fan on the new blade must exist before any campaign.
- V1.1's film strip should not become the design.
- The anti-pivot rules.

## 10. Limits of this critique

- No measurement and no web source added. Muscle strength ratios, wrist capacity and the cost multiplier
  for a face-patch CFD output are from memory or judgement and are marked.
- Person-day figures are mine, built on the other reports' rough ones; the cadence rests on commit days.
- The equal-effort table in §2.2 inherits the no-recovery, wrist-only effort model that report 8 says is
  an upper bound. S1, S2, S4 and S5 exist to replace it.
- I did not read reports 1–3, 5 and 6 in full, nor the campaign code.
- Probabilities and thresholds are judgement, for the owner to set.
