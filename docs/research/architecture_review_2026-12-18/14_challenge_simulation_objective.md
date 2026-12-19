# 14 — Challenge: the V1 simulation claims and the proposed objective

Review date 2026-12-18. Adversarial check of `13_objective_definition.md`. Read-only: no existing file
edited, nothing committed, no CFD launched. All numbers marked **[M]** were recomputed by me from files
in the repo (scripts in the session scratchpad, listed in §9). **[S]** = sourced (file or URL).
**[J]** = my judgement or estimate.

## 0. Verdicts in brief

| # | Claim in report 13 | Verdict | One-line reason |
|---|---|---|---|
| 1 | "The V1 simulations did not run in air" (density 7.9e6, effective Re 2e11) | **Confirmed as fact, wrong as diagnosis** | The density is real and applies to every run, but by itself it barely matters. Two worse faults were missed: the inner solver stopped after 11 iterations on every step, and the dominant force has the wrong sign for any real fluid |
| 2 | Force 88–99 % in phase with acceleration, "added-mass type" | **Corrected** | In phase with acceleration: yes. Added mass: no. It points *along* the acceleration (added mass opposes it) and is about 100× too large. It is a numerical artefact |
| 3 | Sign convention unresolved; mean CFx is a spanwise (tip-jet) signal | **Sign resolved; CFx reading refuted** | CFz is the force on the blade (reproduced to 10 digits). Mean CFx is the same artefact force projected onto lab x, not a jet |
| 4 | ±6 %, Spearman +0.10 / −0.47, best and worst are mirror images | **Numbers confirmed; conclusion sharpened** | The whole 751-run ledger is a straight-line function of five rib knobs (R² 0.983) and flips sign under mirroring. The score is "how far the outer blade is tilted toward +z" |
| 5 | Adopt face cooling speed at equal effort; demote signed thrust | **Direction right, specification not ready** | The ±6 % evidence it leans on is artefact data. The face position decides everything and is unknown. The present mesh cannot contain a face patch |
| 6 | Owner's wording supports A | **Not established** | The sentence can be read as being about effort, and the owner's July note points to B/C. Needs one plain question |

**Can the V1 ranking be trusted for anything?** As a wind ranking, no **[J, on M evidence]**. As a
geometric statement ("these designs have the most tip tilt toward +z") yes, exactly.

---

## 1. "The V1 simulations did not run in air"

### 1.1 What is confirmed

- **(a) Mechanism.** SU2's compressible solver defaults to `INIT_OPTION= REYNOLDS`: density is found
  from the Reynolds number, pressure from density and temperature
  [S https://su2code.github.io/docs_v7/Physical-Definition ]. The template sets `MACH_NUMBER= 1e-9`,
  `REYNOLDS_NUMBER`, `REYNOLDS_LENGTH`, and no `INIT_OPTION`
  [S `configs/su2/fan3d_unsteady.cfg.j2`]. Arithmetic check **[M]**:
  ρ = Re·μ/(V·L) = 37000 × 1.846e-5 / (3.472e-7 × 0.25) = 7.868e6 kg/m³; p = ρRT = 6.776e11 Pa.
  Both match the log to four digits.
- **(b) Scope.** The settings are hard-coded in the template and the renderer has one unsteady path
  (`render_unsteady_cfg`). All 50 local 3D run directories (`stage2_probe`, `stage2_fine`,
  `n1_discriminator`, `phase5_verify_*`, `phase5_smooth_fishing`, `phase5_tiebreak`) have
  `MACH_NUMBER= 1e-9` in the cfg and density 7.868e6 in the log **[M]**. No
  campaign cfg or log is in the repo (`print_ready/drive_recovery/` holds ledgers and TO arrays only).
  That the 838 campaign runs share the fault is an inference from the template, which carried these
  lines since 2026-05-13 [S `git log -S`]. **[J]** near-certain.
- **(d) Known?** Partly. `V2_plan.md` §1 gap 4 says `J_fan` "has no physical units"; ADR-0006 calls
  Mach 1e-9 a "low-Mach stiffness trap" and still states "the metric and result are sound". Nothing in
  `docs/` mentions the 7.9e6 density, the effective Reynolds number, or inner-iteration counts. The
  August audit called the big oscillation "added mass" and did not check its sign.

### 1.2 Why the density, by itself, is nearly harmless **[J]**

- The solver works in non-dimensional form. Only Reynolds and Mach numbers enter. A heavy fluid with
  air's viscosity is simply "Reynolds number 5e6 times too high".
- Mach number against the blade is still low: speed of sound is unchanged at 347 m/s (it depends on
  temperature only); max Mach in the saved field is 0.0098 **[M, `restart_00599.dat`]**.
- A thin sharp-edged plate separates at its edges at any Reynolds number above a few thousand.
- The mesh could not resolve the true viscosity anyway: surface triangles are about 1.5 mm, there are
  no boundary-layer cells, and the oscillatory boundary layer at the true Reynolds number is about
  1.6 mm thick. Numerical diffusion sets the effective viscosity in both cases.
- Coefficients divide the density out.

So "effectively inviscid" is true but is not what broke the result. A coarse inviscid-like run of a
sharp plate can still rank shapes.

### 1.3 What the report missed: the inner solver never converged, and the tiers are identical **[M]**

- Every time step of every local 3D history stopped at inner iteration 10: 50 histories, 22 938
  rows, none different, the two "fine" runs included.
- Cause: `CONV_RESIDUAL_MINVAL= -8` with `CONV_STARTITER= 10`. In this non-dimensionalisation the
  density residual *starts* each step near −9.1 to −9.9, already below −8. The test passes at the first
  check. Of 600 steps in `flat_coarse`, zero started above −8.
- The residual falls 0.76 decades per step on average (0.40 to 0.98). Two to three is the usual
  minimum for time accuracy **[J]**.
- `INNER_ITER= 30` (coarse) and `60` (fine) were therefore never reached. The "fine" tier ran on the
  same 19 095-node mesh with the same 11 iterations. **The coarse-versus-fine check of ADR-0004
  compared a run with itself plus two more cycles.** It validated nothing about fidelity.
- Spike 0.6d's note "inner-iter convergence was already saturated at INNER_ITER=100 (bit-identical at
  200)" [S `docs/phase_checklist.md`] has the same likely explanation: both stopped at iteration 10.
  **[J]** — that run's history is not local, so this is inference.
- The far boundary is a box only 0.15 m beyond the tip, ±0.17 m sideways, −0.15 / +0.30 m along z,
  and it rotates with the blade **[M, restart coordinates]**.

### 1.4 What the report missed: the dominant force has the wrong sign **[M]**

Three direct measurements from `data/stage2_probe/flat_coarse/`:

1. **CFz is the pressure force on the blade.** Integrating −(p − p∞)·n over the 10 234 wall triangles
   of `blade.su2` with the pressure in the restart files reproduces the history's CFx, CFy, CFz and
   CMy to 10 significant figures at steps 0, 598 and 599. Outward normals verified by the enclosed
   volume (+1.39e-5 m³). This closes the report's "sign convention unresolved".
2. **Kinematics.** Restart coordinates and grid velocities show the tip starts toward **−z**
   (−1.62 m/s at step 0; tip at +1.26° and moving −z at step 599). So tip z = −R·sin(40°·sin ωt) and
   tip acceleration is along +z when sin ωt > 0.
3. **The force is parallel to the acceleration.** CFz = +2.46e12·sin ωt. At the impulsive start the
   blade jumps toward −z and the force on it is also −z (CFz = −9.6e13). The field shows why: the
   *trailing* (+z) face is at +1200 Pa and the *leading* (−z) face at −1200 Pa (air-equivalent,
   outer blade), with the fluid on the leading side rarefied by 0.43 % = u/c.

A real fluid resists acceleration: added mass gives a force *opposite* to it. Here:

| | Sim (air-equivalent) | Physical estimate **[J]** |
|---|---|---|
| Acceleration-phase force, peak | 0.174 N, **along** acceleration | 0.0016 N, **against** it (strip added mass) |
| Velocity-phase force, peak (flat) | 0.0077 N, against velocity | 0.006–0.012 N (C_D 2–4) |
| Centre of the reactive load | 0.172 m of 0.185 m (93 % span) | 80 % span for added mass |

- Conversion: F = CF × ½·ρ_air·V_ref²·A_ref = CF × 7.09e-14 N (V_ref 3.47e-7 m/s, A_ref 1 m²). I
  agree with the report's 0.18 N.
- An isolated 43 mm blade swinging 0.13 m at the tip has a Keulegan–Carpenter number of about 19 at
  every radius (width and amplitude both scale with r). At that value drag should exceed inertia by
  roughly 4–6× (Morison, C_D ≈ 2–3, C_M ≈ 1; plate drag fits such as C_D = 10·KC^(−1/3)
  [S https://arxiv.org/pdf/1510.01237 ]). The report's "KC about 3" is for the whole fan sheet, which
  was not what was simulated.
- The small velocity-phase part is the only piece with a believable size and sign, and only for some
  designs: its sign flips for `panel_camber` and `rib_dish`, and cycle-mean aerodynamic power is
  positive (fluid driving the blade) in 2 of 5 redo runs (range −19 % to +7 % of mean |power|). In the
  23 older runs it is negative in 22.

**Cause: not proven.** The step-0 field has acoustic magnitude (ρ·c·u ≈ 650 Pa) with the sign
reversed, which a converged time step of 2.5 ms could not show (the acoustic transit across the blade
takes 0.06 ms). My leading hypothesis is the unconverged inner loop of §1.3 **[J]**. A one-cycle rerun
with the residual target at −12 or lower would test it. Not run, per instructions.

### 1.5 Effect on ranking and absolute forces

- **Absolute forces:** unusable. The dominant term is an artefact with the wrong sign.
- **Ranking:** see §4. The signed score is this artefact force multiplied by a geometric factor.

---

## 2. "88–99 % in phase with acceleration; mean power about zero"

Recomputed, last 400 steps **[M]**:

| Run | Mean CFz | sin part | cos part | Velocity share | Mean CFx | Power / \|power\| |
|---|---|---|---|---|---|---|
| flat | −3.92e10 | 2.459e12 | +1.08e11 | 4.4 % | 1.056e12 | −0.045 |
| panel_camber | −2.72e10 | 2.637e12 | −9.7e10 | 3.7 % | 1.132e12 | +0.067 |
| rib_dish | +1.38e11 | 2.691e12 | −1.24e11 | 4.6 % | 1.174e12 | +0.070 |
| gentle_dish | +9.20e10 | 2.287e12 | +3.52e11 | 15.2 % | 0.996e12 | −0.188 |
| deep_dish | +4.81e10 | 2.397e12 | +2.04e11 | 8.5 % | 1.042e12 | −0.085 |

- Signed means match the report exactly. Velocity share by amplitude is 4–15 % (the report's 1–12 %
  uses a slightly different measure). First harmonic carries 98.9–99.5 % of the variance.
- "Mean power about zero and changing sign": confirmed.
- **Is this expected physically? No.** See §1.4: wrong sign, wrong size, wrong regime.
- **Is it the density error? Probably not** (§1.2). **Is the force including something it should
  not? No** — it is exactly the wall pressure integral. The pressure field itself is wrong.

---

## 3. Sign convention and the "spanwise force"

- **Axes [M]:** blade along +x (x from −0.006 to 0.185 m), pitching about y through the origin, user
  assumed at +z. CFz is lab-frame force on the blade.
- **Mean CFx is not a tip jet.** For a thin flat blade the pressure force is along the blade normal:
  F = N·(sin φ, 0, cos φ), φ the swing angle. Rebuilding CFx from CFz as CFz·tan φ matches the saved
  CFx to 6 % rms for the flat blade (21–30 % for curved meridians, which have x-facing area). The
  opposite sign convention misses by 195 %.
- Since N ∝ sin ωt and φ ∝ sin ωt, the product never changes sign. Predicted mean CFx =
  N0·J1(0.698) = 2.98e12 × 0.328 = 0.98e12; saved 1.056e12.
- So mean CFx is the artefact force of §1.4 seen in lab axes. It is the same for every shape (±8 %)
  because the artefact is. Report §2.2's use of it as simulation support for a tip jet is **refuted**.
  A jet off the tip would also push the blade toward −x, not +x.
- The literature case for a tip jet (report §2.1) stands on its own and I do not dispute it.
- The August audit's reading "+CFz = air pushed toward you" has no basis. +CFz is force on the blade
  toward +z, from a pressure field that is not physical.

---

## 4. Re-ranking and the mirror image

### 4.1 Report numbers **[M]**

| Set | n | CV of mean \|CFz\| | min/max | Spearman signed vs \|CFz\| | Signed vs one-sided | Rank of signed-best |
|---|---|---|---|---|---|---|
| Redo probes | 5 | 5.9 % | 0.853 | +0.10 (Kendall 0.00) | +0.60 | 1 of 5 |
| Pre-redo | 23 | 6.4 % | 0.762 | −0.47 (Kendall −0.27) | +0.86 | 19 of 23 |

All confirmed. But mean |CFz| is 96–99 % the artefact amplitude, so "shape moved the both-strokes
push only ±6 %" is a statement about the artefact, not about air. **It must not be used as evidence
that shape does not matter under definition A**, which report §7.3 does.

### 4.2 The ledger is a straight line in five knobs **[M]**

751 finite rows of `data/campaign_trapezoid/`:

- Least-squares fit of `j_fan` on the five rib-bow knots alone: **R² = 0.983**. All 33 knobs: 0.985.
  The 28 panel and thickness knobs add 0.2 %.
- Coefficients (per metre of knot offset, whole fan): k0 −0.45e14, k1 −0.90e14, k2 −1.26e14,
  k3 −0.16e14, **k4 (tip) +2.48e14**; intercept −8.0e11 (the flat value).
- Rewritten as weights on the *slope* of each segment, pin to tip: about 0, 0, 0.3, 1.2, 2.5 (e14).
  All non-negative, tip-heavy.
- Mirror test: pairing each design with the design nearest its mirror image (closest quartile, 187
  pairs), scores correlate at Spearman **−0.96**, slope −0.96. Sobol only: −0.90.
- Best `ffe19f9e` knots (mm): −14, −20, −20, −4, +20. Worst `eeee7ae9`: +14, +8, +18, +13, −18.
  Cosine between them −0.91. Four of the best design's five knots sit on a bound.

### 4.3 What that straight line is **[J, built on M]**

If a force N0·sin ωt acts along the normal of a blade whose outer part is tilted by a small angle δ
from the swing radius, its lab-z average is N0·J1(40°)·sin δ. That is geometry, with no fluid
mechanics in it.

- Prediction for a uniform tilt: 0.98e12 per radian per blade at the 0.185 m probe blade; scaled to
  the 0.22 m campaign blade (force ∝ R³ to R⁴) about 1.7–2.0e12.
- Ledger slope for a uniform tilt, from the fitted coefficients: **2.1e12** per radian per blade.
- Sign also matches: tip tilted toward +z scores positive.

So the campaign score is, to within about 20 %, **the artefact force times the load-weighted tilt of
the outer blade.** Fan 00's +8.0e11 per blade equals a flat blade swung about a mean angle offset by
roughly 22–25°.

### 4.4 "Could mirror image just mean the optimizer found the right way round of a useful cup?"

- Antisymmetry alone proves nothing. Any real directional effect also flips when the blade is
  mirrored. The report over-reads this point.
- What does count against a real effect: linearity over ±20 mm of bow (a genuine vortex-shedding
  rectification would saturate or curve), the match to a pure projection constant, the optimizer
  running to the box corners, and the fact that the force being projected is unphysical.
- What survives: a tip hooked toward one face might really steer the flow. The simulation neither
  supports nor rules that out. Only the flip test can.

---

## 5. The recommended objective

### 5.1 The strongest case against it

1. **Its key evidence is void.** "Shape changes the both-strokes push by ±6 %" comes from the artefact
   (§4.1). There is no evidence either way on how much shape changes air speed at a face.
2. **"Both strokes" is a misleading label.** A patch on one side of the fan receives what is thrown
   to that side. A plate rotated through a stroke sheds a vortex pair that travels away in the stroke
   direction (report's own source, David et al. 2018). The toward-stroke sends a puff at the user; the
   away-stroke sends one away and draws air past the user toward the fan. A face-patch metric is
   therefore much closer to option C than to "both strokes add equally".
3. **Distance erases the A/B difference.** The to-and-fro near field of a plate falls off steeply with
   distance (dipole-like); what reaches 20–30 cm is shed vortices and any mean stream, which is
   momentum carried in one direction. If the face is a blade length away, speed at the face is set by
   the directed momentum flux toward it, and A and B converge **[J]**. They differ sharply only if the
   face is within a few centimetres.
4. **The axis matters more than the sign.** A symmetric fan has zero net push along its normal by
   symmetry, but a strong mean stream off the tip (literature) and a mean inflow along the normal. The
   signed-force metric fails mainly because it looks along z; a person in the tip stream is served by
   a one-directional quantity along x. Net one-directional flux *toward where the face actually is*
   may be the right objective, which is option B with the direction corrected.
5. **The v^0.6 law is a heat-transfer law, not a perception law.** Skin cold receptors respond to
   change, and draught research finds fluctuating flow feels stronger at equal mean (report §3 cites
   this itself). If "wind" means what the owner feels, peaks may count for more than v^0.6 allows. The
   report's own figures show mean |u|, rms and v_eq rank alike, so the exponent is not worth
   defending; report all three.
6. **It cannot be computed in the present setup.** The domain ends 0.15 m past the tip and 0.30 m
   along +z, and rotates with the blade. A face patch at 0.2–0.3 m sits on or outside the boundary.
   Carrying vortices that far needs a mesh many times larger, an order of magnitude more cost per
   design than a surface force **[J]**. A plane integral (the plan's original §9.4) tolerates numerical
   diffusion better than point speeds.
7. **Equal effort with a free stroke multiplies the runs** (a wind map over frequency and amplitude
   per design). A similarity rule (face speed ∝ tip speed at fixed geometry) would avoid this but is
   unverified.
8. **It may leave shape optimization with nothing to do.** At equal effort, inertia sets tip speed;
   outline and seal set the rest. If the flip test shows no orientation effect, curved rigid shape
   drops out and the 33-knob search has no purpose. That is a legitimate finding, but the owner should
   know that choosing A plus equal effort is in practice choosing "mass, size and seal", not
   "aerodynamic shape".

### 5.2 Case for the alternatives

- **B, net one-directional push toward the user.** As coded and as approved. It is the only quantity
  that describes air *delivered* rather than air stirred, it is what persists at a distance, and it
  matches the owner's July note. Its faults are fixable: wrong axis, and a broken simulation behind it.
  A flat fan scoring zero is correct for B along the normal and is the reason B needs a non-zero-KC,
  stroke-asymmetric or tilted case to be interesting.
- **C, one-sided push.** Matches the puff picture in item 2 and the July note ("only want airflow on
  the productive stroke"). Flat fans score, a cup adds a bonus, and it is measurable with a catch
  plate. Its fault is being a force on the fan, blind to where the air goes.
- **How people fan [J, common observation, unmeasured for the owner]:** usually the fan face is
  toward the face or chest and flaps toward and away, 10–25 cm off. That puts the user on the normal,
  in the near field, receiving the toward-stroke puff. This favours C-like behaviour. Holding the fan
  low with the tip toward the chin puts the user in the tip stream instead.
- **Stroke asymmetry is a free route to net flow.** A fast stroke one way and a slow return gives a
  net push from a perfectly flat fan, because force goes as speed squared. The simulation's pure sine
  rules this out. If the owner's down-stroke is faster (see §6), a flat fan already has a "productive"
  stroke without any cup.

### 5.3 What I would recommend instead **[J]**

- Do not choose between A, B and C on paper. They are three proxies for one field quantity: air
  arriving at the place the face is.
- Fix the face position and the stroke waveform by video first. Then define wind as flux through a
  face-sized patch there, reporting unsigned speed (mean |u|, v_eq) and signed flux together.
- Keep the report's spike (flip test, catch plate both ways, blind ratings). It is the right test.
- Before any CFD is trusted again, the rebuilt run must pass three checks that V1 never had: inner
  residual drop of three decades or more per step; force on a flat plate opposing its acceleration
  with the right added-mass size; mean power negative.

---

## 6. Owner's addition: up-stroke versus down-stroke effort

A parallel note (`16_challenge_roadmap_round2.md` §5) covers this; my independent reading follows.

### 6.1 Strength by direction

| Motion pair | Stronger ÷ weaker | Source |
|---|---|---|
| Wrist flexion ÷ extension, isometric, 345 adults | 1.2–1.45, "40 % on average" (men 12–14.5 vs 8–11.5 N·m; women 6.6–8.4 vs 4.8–6.5) | [S https://pmc.ncbi.nlm.nih.gov/articles/PMC4322806/ ] |
| Flexion ÷ extension, isokinetic 90°/s, 40 adults | 2.05 men, 2.34 women (17.0 vs 8.8; 12.1 vs 5.3 N·m) | [S https://pmc.ncbi.nlm.nih.gov/articles/PMC12551099/ ] |
| Ulnar ÷ radial deviation, same study | 1.84 men, 2.58 women (26.5 vs 14.9; 20.0 vs 8.5 N·m) | same |
| Braking (eccentric) ÷ driving (concentric) | 1.04–1.32 | same |

- Strength order in that study: ulnar deviation > flexion > radial deviation > extension.
- With a handshake grip, "down" is ulnar deviation and "up" is radial: down is about twice as strong.
  With the palm down, "down" is flexion: 1.3–2× stronger than up. **The owner's intuition is
  supported for either grip.**
- Pronation/supination and elbow ratios: not found in my searches; gap.
- Scale: peak inertial torque for fan 00 is about 0.6 N·m (0.9 with the hand) **[J, from the review's
  0.42 / 0.62 J push work at ±40°, 2 Hz]**. That is 5–18 % of these maxima. Low, but endurance time
  depends steeply on that fraction, so the weaker direction tires first.

### 6.2 Gravity

- Fan 00: 212 g at about 0.145 m gives 0.30 N·m [S note 16], a third to a half of the peak inertial
  torque. Comparable, as the owner suspects.
- Its effect depends wholly on the stroke plane, which is unrecorded:
  - blade horizontal, swinging up and down: a constant 0.30 N·m load on the lifting muscles. It makes
    "up" dearer and "down" cheaper, adding to the strength asymmetry;
  - blade upright, swinging side to side or fore and aft: no up/down asymmetry; gravity acts as a weak
    spring;
  - a lighter fan removes most of it. For the 24 g store fan the term is about 0.03 N·m.

### 6.3 What it does to the objective

- **Effort needs direction weights and a gravity term**: mean of (torque in each direction ÷ capacity
  in that direction)², gravity included. Agreed with note 16.
- **It does not by itself revive the cupped blade.** The torque is 85–90 % inertial (report §4.2:
  aero work about 0.05 J against 0.42 J). Inertial torque is the same size in both directions whatever
  the blade's shape: "down" torque is needed in the top half of the stroke, "up" torque in the bottom
  half. A cup can only shift the aero share, a few percent of the total **[J]**.
- **What direction-dependent effort does change:** the mean stroke angle (people will bias toward the
  position where gravity helps), the stroke waveform (faster down, slower up), mass and balance (the
  V1.1 grip tail moves mass behind the pin and cuts the gravity moment).
- **Where asymmetry comes back in:** through wind, not effort. A faster down-stroke already makes the
  down-stroke the windy one (§5.2). If that stroke points at the user, a cup facing the same way adds
  to it; facing the other way it fights it. So the cup question becomes "does it help on the stroke
  the hand naturally makes fastest?", which is B/C territory and is settled by the flip test done at
  the owner's natural stroke rather than a metronome sine.

### 6.4 Cheapest spike (under an hour, no purchases)

1. **Slow-motion video, side view, 30 s per fan** (store fan, fan 00), fanning naturally. Read: stroke
   plane, grip, which joint moves, frequency, and frames per down-stroke against frames per up-stroke.
2. **Phone gyroscope** (e.g. phyphox) strapped to the back of the hand, same trials: peak angular
   speed down against up, and the dwell at each end.
3. **Isometric pull at the grip**, forearm resting on a table edge, fan-holding grip, luggage scale
   hooked to a loop at the grip: three pulls down, three up, best of each. Ratio only; the lever arm
   cancels.
4. **Static hold**: fan 00 held at mid-stroke for 60 s in the natural position, then the store fan.
   Note where it is felt. Separates gravity from swinging.

Write predictions first. Mine: down ÷ up peak speed 1.1–1.3 in a vertical stroke plane; pull ratio
1.5–2.5; fan 00's hold felt in the forearm top within a minute, the store fan's not at all.

---

## 7. The owner's wording

> "maximize swing wind and minimize effort that includes up and down swinging continuously for some
> time, not just maximizing the up swing or the down swing"

- Grammatically, "that includes up and down swinging continuously for some time" attaches to
  **effort**. On that reading the sentence says: count the effort of the whole sustained motion, not
  one stroke. It says nothing about how wind is signed.
- If it attaches to wind as well, "not just maximizing the up swing or the down swing" rules out
  scoring one stroke alone. A (both add) satisfies that. So does B (the cycle average charges the
  return stroke for what it takes back). Only C sits awkwardly with it.
- The owner's recorded July view was "you only *want* airflow on the productive (down) stroke"
  [S `docs/V2_backlog.md:499`], and today's addition treats the two strokes as different. Both lean
  toward B or C.
- **Verdict:** the wording does not single out A. Report 13's table marks B as "conflicts"; it should
  read "ambiguous".

### The question to ask

First, by video, not by asking: **is your face in front of the flat side of the fan, or beyond its
tip, and how far away?**

Then:

> You swing the fan toward you and feel a puff. Now it swings away. What do you want from that
> second swing?
>
> 1. **More wind on me.** Any air moving on my face counts, whichever way it is going.
> 2. **Nothing, as long as it is easy.** Only the swing toward me needs to deliver; the swing back
>    should cost as little as possible.
> 3. **It must not undo the first.** I want the fan to move air *at* me overall, not pull it back.

| Answer | Means | Does blade shape matter? |
|---|---|---|
| 1 | A: speed at the face | Probably little. Size, lightness, sealed seams and the stroke decide. A flat fan is near-optimal |
| 2 | C: one-sided delivery, low-cost return | Moderately. Flat works; a cup or a blade that flexes on the return could add. Worth a flip test |
| 3 | B: net delivery | Entirely. A flat symmetric fan with a symmetric stroke scores zero along its normal. Shape, tilt or stroke asymmetry is the whole design |

---

## 8. Limits

- The cause of the wrong-sign force is a hypothesis; no rerun was allowed.
- Campaign cfgs and logs are not in the repo. Applying §1.3–1.4 to the 838 runs rests on the shared
  template and on the ledger's fit to the projection prediction (§4.3).
- The tilt prediction uses an assumed R³–R⁴ scaling from the 0.185 m probe blade to the 0.22 m
  campaign blade.
- Added-mass and drag estimates are strip theory.
- Hand-fan flow-field measurements: one search found none. Pronation/supination and elbow strength
  ratios not found.
- How people hold a fan is common observation.

## 9. Scripts

In `/private/tmp/claude-501/-Users-gclinger-Projects-fan-optimization/30658b6c-b719-4407-b793-a6805e2e67a3/scratchpad/`
(session scratch, not kept): `rst.py` (restart reader), `a1.py`–`a3.py` (fields, surface force
integration, face pressures), `h1.py`–`h2.py` (history harmonics, power, correlations, inner
iterations), `l1.py` (ledger fit and mirror test).
