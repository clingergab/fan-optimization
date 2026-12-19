# 13 — What "maximum wind, minimum swing effort" should mean, and whether `J_fan` is it

Review date 2026-12-18. Read-only analysis: no code, plan or ADR was changed and no CFD was run.
Claim labels: **[S]** sourced (repo file or URL given), **[R]** my reasoning or calculation,
**[T]** training knowledge not re-verified here.

## 0. Findings in brief

1. **What is coded** is the cycle-mean of the *signed* lab-frame z-force coefficient (SU2 `CFz`) on one
   isolated rigid blade pitching ±40° at 2 Hz about the pin, times 12. The two half-strokes subtract.
   A flat blade scores about zero (−2.5 % of its own mean |CFz|). The user is assumed to sit on the
   blade normal at mid-stroke (+z).
2. **Against the owner's wording** it partly matches (it averages over whole continuous cycles) and
   conflicts on the point the owner singled out: wind made on the second half-stroke counts
   *negative*, so the score rewards making one stroke strong and the other weak. Effort was not in the
   V1 objective at all.
3. **The best and the worst campaign designs are near mirror images** (+9.65e12 and −8.21e12). The
   score measures which way an asymmetric blade faces, and nothing in the project ties "+z" to a
   physical face of the printed fan.
4. **On the 28 complete force histories in the repo**, the both-strokes force (mean |CFz|) varies by
   only ±6 % across designs and is uncorrelated or negatively correlated with the signed mean
   (Spearman +0.10 on 5 redo designs, −0.47 on 23 pre-redo designs). The campaign's 838 runs kept
   scalars only, so the V1 winners cannot be re-ranked locally.
5. **The saved force signal is not a wind signal.** It is 88–99 % in phase with blade
   *acceleration* (an added-mass-type reaction), and the SU2 log shows the run used a fluid of density
   7.9e6 kg/m³ with kinematic viscosity 2.3e-12 m²/s, so the effective Reynolds number at blade speed
   is about 2e11, not 3.7e4. No force-based redefinition should be computed from these histories.
6. **What cools a face** is air *speed* at the skin, roughly as speed^0.6, with direction a minor
   factor. A purely to-and-fro flow of peak speed V cools like a steady flow of 0.59 V. The signed
   mean of such a flow is zero.
7. **Recommendation:** define wind as the cooling-equivalent air speed over a face-sized patch at the
   position where the owner actually holds the fan, and compare designs at equal effort with the
   stroke free, effort including the hand's inertia. Keep signed thrust only as a diagnostic. Decide
   after a one-evening spike: stroke video, vane to-and-fro test, flip test of fan 00, tufts, and
   helper-fanned blind ratings.

---

## 1. What is coded

### 1.1 The quantity

| Aspect | What the code does | Evidence |
|---|---|---|
| Force component | SU2 history column `CFz` (first match of `("CFz", "CZ", "Fz", "Aero_CFz", "CForce_z")`) | `src/fanopt/cfd/parsers.py:39`; `src/fanopt/cfd/blade_aero_3d.py:59` |
| Frame | Lab-fixed z. The mesh moves rigidly (`GRID_MOVEMENT= RIGID_MOTION`), SU2 reports forces in global axes [T], so `CFz` is not the blade-normal force: at ±40° it is the normal force × cos θ, and the rest appears in `CFx` | `configs/su2/fan3d_unsteady.cfg.j2:79`; confirmed from the data in §1.4 |
| Assumed user direction | +z, the blade normal at mid-stroke | `src/fanopt/cfd/j_fan.py:51` |
| Signed or absolute | Signed. `per_cycle = retained.mean(axis=1)` | `src/fanopt/cfd/j_fan.py:188` |
| Window | Last `n_cycles × 200` steps, first cycle dropped. The campaign tier is 3 cycles, so the score is the mean over cycles 2–3 (400 samples). The fine tier is 5 cycles | `blade_aero_3d.py:59-66`; `src/fanopt/cfd/phase5.py` (`_DEMO_CYCLES = 3`, `FINE_CYCLES = 5`) |
| Half-strokes | Subtract. A stroke that pushes air toward −z cancels one that pushes toward +z | follows from the signed mean |
| Body | One isolated blade, multiplied by `blade_count` (12) | `src/fanopt/bo/blade_objective_3d.py:72-80` |
| Pivot | The pin (`MOTION_ORIGIN= 0.0 0.0 0.0`), not the wrist | `data/stage2_probe/flat_coarse/verify.cfg:80`; ADR-0004 N4 |
| Motion | θ = 40° sin(ωt) from rest, so the run starts with a velocity jump | cfg lines 81–82; first-step `CFz` is −9.6e13, 39× the later amplitude (§1.4) |

Quoted lines:

- `j_fan.py:51` — `THRUST_DIR: tuple[float, float, float] = (0.0, 0.0, 1.0)  # t̂ = +ẑ (user-ward)`
- `phase5.py:132-133` — "The 3D user-ward thrust is +z (CFz): the blade spans +x, pitches about +y,
  and pushes air in ±z."
- `blade_objective_3d.py:87-92` — "``metric`` selects the per-blade thrust reduction: ``"mean"``
  (cycle-mean CFz — the spec's directed momentum flux) or ``"peak"`` (rectified per-cycle peak). **The
  N1 discriminator (2026-07-26) selected ``"mean"``:** a dished scoop gives a clearly positive
  cycle-mean CFz (net wind) while a flat/symmetric blade gives ≈0 — physically correct and a clean
  discriminator, whereas ``peak`` is ~equal across designs".
- `blade_objective_3d.py:130` — `per_blade = res.j_fan_mean if self.metric == "mean" else res.j_fan_peak`.
  The rectified value is computed for every run and then discarded; the ledger stores only `j_fan`.
- ADR-0004 §2 — "Metric = cycle-mean CFz (not peak). It cleanly discriminates — positive for the
  scoop, ≈0 for symmetric/flat, which is *physically* the net directed wind. Peak is a poor
  discriminator (all ~8–9e11, dominated by instantaneous stroke force, not net wind)." and
  "Consequence: the plane-momentum-flux fallback is not needed; cycle-mean CFz is the objective."

### 1.2 How the fan is assumed to be held

The plan puts the user in front of the fan face, with the fan swept toward and away from the body
[S `docs/report-final.md`]:

- line 517 — "The user holds the fan with the **broad panel face perpendicular to the swing
  direction** and sweeps the wrist back-and-forth at f = 2 Hz so that the broad face pushes air on
  the forward stroke and is dragged through air on the return stroke."
- line 608 — "the user's hand on the handle holds the deployed fan with the +z face oriented toward
  the user's body, sweeping +z → −z and back".
- §9.4 spec — "NOT 'from pivot toward user' — that anatomical phrasing is ambiguous because the
  user's hand is at -x (the wrist axis) but the user's torso is at +z".

So the model is: face on the blade normal, one "productive" stroke toward the user and one "return"
stroke. Nobody has recorded how the owner actually holds the fan (README of this review, "The stroke
has never been measured").

### 1.3 The plan's own definition was a different quantity

The locked spec in `report-final.md` §9.4 and the docstring of `j_fan.py` define
`J_fan = <(1/T) ∫∫_Σ ρ0 · u_n · (u·t̂) dA>` on a 600 × 600 mm plane 300 mm in front of the pivot, with
"n̂ = plane normal = +t̂". With n̂ = t̂ the integrand is ρ·u_z², which is **non-negative for flow in
either direction** [R]. `plane_momentum_flux` returns `float(rho * np.sum(u_n * u_t * area))`
(`j_fan.py:145`). So the written spec was an unsigned measure of air motion at the user's plane, on
which a flat fan scores above zero. The plane path was never wired (ADR-0004 trust map: "the
never-wired plane-flux path"). The signed surface force replaced it because it "cleanly
discriminates". The two are not equivalent, and the replacement was recorded as a simplification, not
as a change of objective.

### 1.4 What the scores are

From the saved histories and the ledger (my recomputation; per-blade values unless stated) [R on S data]:

| Design | Signed mean CFz | Mean of positive part | Mean of negative part | Mean \|CFz\| | Signed ÷ mean \|CFz\| |
|---|---|---|---|---|---|
| flat (N1, coarse) | −3.92e10 | 7.80e11 | −8.19e11 | 1.60e12 | −2.5 % |
| flat (fine, run cut at 434 steps) | −6.6e10 | 7.37e11 | −8.03e11 | 1.54e12 | −4.3 % |
| panel_camber | −2.72e10 | 8.45e11 | −8.73e11 | 1.72e12 | −1.6 % |
| rib_dish | +1.38e11 | 9.47e11 | −8.10e11 | 1.76e12 | +7.8 % |
| gentle_dish | +9.20e10 | 7.95e11 | −7.03e11 | 1.50e12 | +6.1 % |
| deep_dish | +4.81e10 | 8.05e11 | −7.57e11 | 1.56e12 | +3.1 % |

Campaign ledger (`data/campaign_trapezoid/`, 751 finite rows, all 12 blades, whole-fan values):

- best `ffe19f9e…` (printed fan 00): **+9.65e12**, i.e. +8.0e11 per blade, about 50 % of a flat
  blade's mean |CFz|;
- worst `eeee7ae9…`: **−8.21e12**;
- the all-zero vector (straight rib): −7.39e11; N1 flat × 12: −4.7e11;
- Sobol points only (121 finite): median −5.8e11, 43 % positive, 5th–95th percentile −6.0e12 to
  +5.2e12, i.e. centred on the flat value and close to symmetric.

Rib meridian of the best and worst (mm, at six stations from pin to tip):

- best: 0, −13.7, −20.0, −20.0, −3.7, +20.0
- worst: 0, +13.6, +8.4, +18.0, +13.3, −18.1

They are close to mirror images in z [R]. Mirroring a blade in z reverses the sign of the signed
mean, so the "worst" fan is roughly the best fan held the other way round. The score therefore ranks
*orientation of an asymmetry*. That is acceptable only if (a) one-directional net push is what the
user wants and (b) the project knows which printed face is "+z". Neither is established:

- The audit reads the sign as "a flat blade nets −3.9e10 (air pushed *away*), a cupped blade nets
  +1.4e11 (air pushed *toward* you)" [S `docs/audit_2026-08_toolchain_and_approach.md`]. SU2 force
  coefficients are forces on the body [T]. By Newton's third law a net force on the blade toward +z
  means net momentum given to the air toward −z [R]. Unless the reported sign is the force on the air,
  the audit's reading is inverted.
- The data do not settle it. In every redo history `CFx ≈ +1.06e12·(1 − cos 2ωt)` while
  `CFz ≈ +2.46e12·sin ωt` (flat blade). At a quarter period the force vector is 40.5° from z toward
  +x, which is the blade normal at the stroke end with the tip on the **−z** side [R]. So when the
  reported force is +z the blade is at its −z extreme and accelerating toward +z: the reported force
  is parallel to the blade's acceleration, which is the direction of the push *on the air*, not the
  reaction on the blade. That supports the audit's reading, but it contradicts the SU2 convention I
  remember, and the small velocity-phase part of the signal has an inconsistent sign across designs
  (§5.2). I could not resolve this from the repo.
- It is physically harmless (the fan can be turned round) but it means the flip test in §6 has no
  trustworthy prediction for *which* side is the good one.

### 1.5 Match with the owner's wording

Owner: "maximize swing wind and minimize effort that includes up and down swinging continuously for
some time, not just maximizing the up swing or the down swing".

| Element of the wording | Coded objective | Verdict |
|---|---|---|
| "continuously for some time" | Mean over whole cycles after a start-up cycle | Matches in form. Only 2 cycles are averaged at the campaign tier |
| "includes up and down swinging … not just the up swing or the down swing" | Both strokes are included, with opposite signs. The score is (push on stroke A) − (push on stroke B). It is maximized by a strong stroke and a weak one, which the plan calls "productive" and "return" | **Conflicts** if the owner means both strokes should deliver wind. Matches only if the owner means "net of what the return stroke takes back" |
| "wind" | Net force on the blade along the mid-stroke normal | Unverified proxy. Not air speed, not at the user, blind to where the air goes |
| "minimize effort" | Absent from V1 (objectives were `J_fan`, solid mass, a plate-flex proxy). V2 D1 proposes `J_fan / W_cycle` at a fixed stroke | Missing in V1; in V2 the denominator is almost the same for every design (±4 %, `docs/phase_logs/v2_w1_inertial_effort.md` via `V2_plan.md` W1) |

The ambiguity that must be resolved is one sentence: **does wind produced on the second half-stroke
add to the score or subtract from it?** Behind it sit two more: *where* is the wind wanted (at the
owner's face, on one side, or anywhere), and is effort compared *at a fixed stroke* or *at a fixed
effort with the stroke free*.

---

## 2. How a hand fan delivers air to a person

### 2.1 What the literature shows

- **A plate pitching about its base in still fluid sends its mean jet off the free edge, along the
  plate, not along its normal.** A rigid pitching foil in still water produces "a weak, divergent
  and meandering jet" from the trailing edge; a flexible flap turns it into "an orderly, narrow,
  coherent jet" [S https://arxiv.org/abs/1010.3577 ; Shinde and Arakeri, JFM 2014,
  https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/flexibility-in-flapping-foil-suppresses-meandering-of-induced-jet-in-absence-of-free-stream/1CB3CB91E74CFD179C7AFEBE9C4489E9].
  Fluid is "drawn in … from the front and mainly from the sides" and expelled in the jet [S same
  group, search summary]. A PIV and numerical study of a pitching plate in quiescent fluid finds the
  mean jet downstream of the trailing edge with a contraction then an abrupt expansion
  [S https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/threedimensional-characteristics-of-the-jet-flows-induced-by-a-pitching-plate-in-a-quiescent-fluid/C8129E83FF0BA7D4BC5190AA3EFE2F34].
- **Oscillating cantilever (piezoelectric) fans** show the same thing: a "Y-shape pseudo-jet" of
  vortices beyond the tip, and a horseshoe vortex that becomes a hairpin vortex
  [S search summaries of https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/flow-field-around-a-vibrating-cantilever-coherent-structure-eduction-by-continuous-wavelet-transform-and-proper-orthogonal-decomposition/747D86A899BABABF0259070C013CDA54
  and https://www.nokia.com/bell-labs/publications-and-media/publications/visualization-of-three-dimensional-structures-shed-by-an-oscillating-beam].
  These fans are used for cooling with the tip pointed at the hot surface [T].
- **A plate rotated through a finite angle in still fluid** sheds a starting and a stopping vortex,
  "an oppositely signed pair of unequal strengths that moves away from the plate", carrying a bulk of
  fluid with it [S search summary of David, Mathur, Govardhan and Arakeri, JFM 839 (2018),
  https://www.cambridge.org/core/product/C60FE3727FEF7BD5AC7AC20F4E27364E]. Each half-stroke of a fan
  is such an event, so each half-stroke throws a puff.
- **Zero net flow does not mean zero delivered momentum.** A synthetic jet has zero net mass flux
  and still forms a jet once the stroke is long enough for the vortex to escape the return flow; the
  criterion is 1/Sr = Re/S² > K with K ≈ 1 (plane) and 0.16 (round)
  [S https://engineering.jhu.edu/fsag/wp-content/uploads/2014/06/AIAA-2003-0636.pdf, search summary].
  A fan blade's stroke at the tip is about 0.3 m against a tip width of 0.05 m, a stroke-to-width
  ratio of about 6 (Keulegan–Carpenter number about 19 at the tip, 3 at 0.7 R for the whole fan
  sheet), so vortices are shed and travel away rather than being reabsorbed [R].
- **Hand-fan studies** are few. Goon's MIT thesis models a waved fan as an oscillating semicircular
  elastic plate and reports that bending stiffness can be tuned to maximize airflow while minimizing
  input power, by matching drive frequency to the plate's natural frequency
  [S abstract, https://dspace.mit.edu/handle/1721.1/112462]. Nagano's motor-driven uchiwa study found
  the outline changes *where* the wind goes [S `2_fan_physics.md`, KAKEN 13875103]. Neither reports a
  signed-thrust objective; both measure airflow.

### 2.2 What this implies for a person fanning their own face [R]

- Along the fan normal the flow is mostly **to-and-fro**: air is pushed toward the face on one
  half-stroke and drawn back on the other, with shed edge vortices on top. For a flat symmetric fan
  the time-mean of the signed normal velocity is small. The air speed is not.
- The **net mean flow leaves beyond the tip**, in the plane of the fan. Whether this reaches the
  face depends on how the fan is held. Fanning oneself with the fan below the chin, tip up and tilted
  toward the face, puts the face in the tip jet; holding the fan broadside at arm's length puts the
  face in the to-and-fro region [T, common observation; not measured for the owner].
- The project's own simulation agrees in one respect that does not depend on any sign convention:
  the largest cycle-mean force on every redo blade is **spanwise**. Mean `CFx` is +1.00e12 to
  +1.17e12 for all five designs, flat included (about 66 % of mean |CFz|, spread ±8 %), against a
  signed mean `CFz` of at most 1.4e11 for the probes and 8.0e11 for the campaign winner. `CFx` was
  discarded in ADR-0004 as "~0 by symmetry"; it is not zero, and it is nearly the same for every
  shape.
- So the coded objective looks along the one axis where a symmetric fan has no mean signal, and
  ignores both the to-and-fro flow there and the mean jet off the tip.

---

## 3. What cools a person

- **Convection goes with speed to a power near 0.6.** For a thermal manikin in 0–5 m/s wind,
  "hc=10.3v^0.6 for the whole-body"; the segment exponents range "between 0.54 and 0.66, with the
  only exception being the head (including hair), with n=0.73" and B = 4.9 for that head
  [S de Dear, Arens, Hui and Oguro 1997, https://escholarship.org/uc/item/9hn3s947, full text read].
  Other fits quoted there: hc = 14.8 v^0.69 (Seppänen) and 15.4 v^0.63 (Ichihara).
- **Direction is a minor factor.** "Wind direction had little effect on convective heat transfer"
  for most segments; for the head, "significantly larger hc values (>50%) were obtained when the wind
  blew directly onto the face", attributed to the manikin's hair shielding the sides and back
  [S same paper]. That is a statement about which side of the head is exposed, not about the sign of
  the flow along one line.
- **Fluctuation helps rather than hurts.** Reported effects of turbulence intensity on body hc at
  equal mean speed range from about 15 % to "up to 50 %" under-prediction of wind effect when
  turbulence is ignored [S search summaries, https://research.polyu.edu.hk/en/publications/measurement-of-the-convective-heat-transfer-coefficient-of-the-hu/
  and related PolyU records]. Air movement fluctuating at 0.2–0.6 Hz is felt most strongly
  [S search summary citing Zhou et al.; the Fanger–Pedersen result usually quoted as 0.3–0.5 Hz is
  [T]]. A 2 Hz fan is above that band, and skin temperature responds over seconds [T], so the skin
  integrates the cycle: the relevant statistic is a time mean, not a peak.
- **Evaporation** from damp skin follows the same coefficient through the Lewis relation [T], so it
  ranks flows the same way.
- **Self-fanning is cheap for the body.** In ten men under heat stress, with an accelerometer on the
  fan and indirect calorimetry, "self-fanning did not meaningfully increase EE [energy expenditure],
  nor did it evoke greater increases in body temperatures than no fanning"
  [S Koch Esteves et al. 2026, https://eprints.soton.ac.uk/509632/, abstract level; the full text
  returned 403]. So the effort that matters is local (wrist and forearm fatigue, comfort), not
  whole-body heat.

**The right "wind" statistic** [R]: the time- and patch-average of |u|^n with n ≈ 0.6 (0.5–0.75),
where |u| is the air speed magnitude at the skin, reported as a cooling-equivalent steady speed

    v_eq = ( mean over time and face patch of |u|^0.6 )^(1/0.6)

- For a pure to-and-fro flow u = V sin ωt: mean |sin|^0.6 = Γ(0.8)/(√π Γ(1.3)) = 0.732, so
  **v_eq = 0.59 V**. The mean signed velocity is 0. With hc = 10.3 v^0.6, V = 1 m/s gives
  hc ≈ 7.5 W/m²K against about 3.4 in still air [S for the still-air value, de Dear Table].
- Mean |u| (0.64 V) and RMS speed (0.71 V) are within 20 % of v_eq and rank flows almost identically.
  Momentum flux (∝ u²) and kinetic-energy flux (∝ |u|³) over-weight peaks. Mean signed velocity and
  signed thrust are the only candidates that give a flat fan zero.

---

## 4. Candidate definitions

### 4.1 Wind

| # | Definition | Rewards | Flat fan | From existing V1 data? | Needs flow field? | Cheap bench measurement |
|---|---|---|---|---|---|---|
| W1 | Signed cycle-mean force along the mid-stroke normal (current) | Asymmetry between the faces only. Not area, not tip speed, except as multipliers of the asymmetry. Sign flips when the fan is turned | ≈ 0 by symmetry (sim: −2.5 %) | Yes, all 751 rows | No | Catch plate on a scale, both orientations, half the difference. Expected 0.1–1 gf (`8_verification.md`) |
| W2 | Cycle-mean \|F_normal\| on the blade (both strokes add) | Area, tip speed². In the present sim mostly added mass (∝ width²), see §5.2. Blind to direction and asymmetry | Same as every other shape (CV 6 %) | Only the 28 runs with a `history.csv`; not the campaign | No | Load cell at the grip; contaminated by the fan's own inertia |
| W3 | One-sided push: cycle-mean of the push toward the user only, = ½(W2 + W1) | Area and speed, plus half the asymmetry | ½ of W2, non-zero | Same 28 runs (it is the code's unused `j_fan_peak`) | No | Catch plate on one side, mean reading in each orientation, not halved |
| W4 | Momentum flux ρu_z² through a plane at the user (the plan's §9.4 spec) | Air motion reaching the plane, either direction; aiming | Non-zero | No. Flow fields were not written (`OUTPUT_FILES= ( RESTART )`, `OUTPUT_WRT_FREQ= 10000000`) | Yes | Vane grid traverse (v² doubles its error) |
| W5 | Cooling-equivalent speed v_eq = (mean \|u\|^0.6)^(1/0.6) over a face patch (about 0.15 × 0.20 m) at the measured fan-to-face position | Speed at the face regardless of sign; aiming the tip jet; pulsation counts. Rewards sealing, area, tip speed and useful flex. Rewards asymmetry only if it raises speed at the face | Non-zero; expected close to a curved fan of the same size | No | Yes (probe points or a plane, every few steps) | Heated-sensor probe at the face position (§6 T6); hot-wire meter |
| W6 | Kinetic-energy flux ½ρ\|u\|³ through the user plane, or rectified volume flux ∫max(u_z, 0) | Jet power; pairs with input power as an efficiency. Over-weights peaks | Non-zero | No | Yes | Not directly |

Notes:

- W1 is the only candidate on which every commercial fan scores zero.
- W2 and W3 are force-on-the-fan quantities. They do not know where the air goes, and a force in
  phase with acceleration (added mass) delivers no air to anyone. They are usable only from a
  simulation whose force is dominated by the shed wake, which the V1 runs are not (§5.2).
- W5 is the only candidate tied to the benefit in §3. It costs a flow-field output and a decision on
  where the face is.

### 4.2 Effort over sustained swinging

| # | Definition | Rewards | Varies across V1 designs? | From existing data? | Bench |
|---|---|---|---|---|---|
| E1 | Push-only work per cycle, ∫max(τω, 0) dt, inertia of the fan about the wrist (current W1 model) | Low inertia. Assumes braking is free | ±4 % (0.41–0.50 J; `data/v2_w1/v1_inertial_effort_summary.json`) | Yes | Pendulum inertia; phone gyro |
| E2 | Push + brake work, W⁺ + κ·W⁻. κ = 1 is ∫\|τω\| dt. Physiology puts κ well below 1: oxygen cost of eccentric cycling is about 1/6–1/7 of concentric at the same load [S secondary, https://pubmed.ncbi.nlm.nih.gov/28663378/ and related] | Low inertia. For pure inertia it is (1 + κ) × E1, so it cannot change a ranking; it differs only through aero torque | Same ±4 % | Yes for inertia. Aero torque is not usable from V1 (§5.2) | Same |
| E3 | Mean squared (or RMS) torque at the wrist, hand inertia included: τ_rms ≈ (I_fan + I_hand)·θ0·ω²/√2 | Low inertia squared; penalizes frequency as f⁴. Matches leg-swing data: net metabolic rate rose "approximately with the fourth power of frequency" at fixed amplitude while positive work stayed constant [S Doke, Donelan and Kuo 2005, https://www.sfu.ca/locomotionlab/assets/legswing2005.pdf, search summary] | ±4 % × 2 in the fan term, diluted by the hand | Yes | Gyro + known inertia |
| E4 | Not a formula but a protocol: **equal effort, stroke free.** Score = best wind over (f, θ0) subject to effort (E3 or E2) ≤ a fixed budget | Low inertia most of all; then area and length; tuned flex (resonance returns the braking energy) | Yes, through inertia | Needs wind as a function of stroke | Paced trials at 2–3 intensities per fan |

- Aero work is small beside inertial work for this fan: a quasi-steady drag estimate gives about
  0.004 J per blade per cycle, 0.05 J for twelve, against 0.42 J of inertial push work [R, strip
  integral with C_D = 2; consistent with the 4–7× in the review README].
- With or without the hand: the review README puts total push work at about 0.62 J as built,
  0.33–0.38 J for thin pinned blades and 0.24 J for a leaf fan, hand included. Without the hand the
  ratios are larger and misleading.

### 4.3 Fixed stroke, fixed effort, or self-selected [R]

- **Fixed stroke** (V1, and V2 D1 as written): every design is swung at ±40°, 2 Hz. Wind then depends
  on shape and area, effort on inertia, and the ratio is dominated by whichever varies more. In V1
  the effort term varied ±4 %, so wind/effort ranked the same as wind (Spearman 0.999, `V2_plan.md`
  W1). The stroke itself was never measured and the meter readings suggest it is wrong (§5.3).
- **Fixed effort** (E4): for inertia-dominated effort, push power is f·I·Ω² with Ω the peak angular
  speed. At equal power and frequency Ω ∝ 1/√I, tip speed ∝ R/√I, and cooling ∝ v^0.6 ∝ I^−0.3.
  Using the README's totals, a leaf fan would be swung 1.6× faster than fan 00 for the same push
  work, and cool about 1.33× better by hc; thin pinned blades 1.3× and 1.18×. A person does this
  trade without thinking.
- **Self-selected** stroke is what happens in use and is the right basis for a human test, but it
  needs a model of the stroke to use in simulation. Fixed effort with the stroke free is the
  computable version of it.

---

## 5. How much it matters

### 5.1 Re-ranking on the data that exist

Force histories exist for 28 complete runs, none of them campaign designs [S, file listing]:

- redo geometry, coarse tier: `data/n1_discriminator/{flat,panel_camber,rib_dish}`,
  `data/stage2_probe/{flat,gentle_dish,deep_dish}_coarse` (flat is the same run twice); three more
  probes are truncated at 167–242 steps;
- fine tier: `data/stage2_fine/{flat,gentle_dish}` (434 and 472 steps);
- pre-redo geometry (invalidated in ADR-0004 for reading `CFx`, but the `CFz` column is in the file):
  23 complete runs under `data/phase5_verify_meridian`, `phase5_verify_blade`,
  `phase5_smooth_fishing`.

Each history has `CFx, CFy, CFz, CMx, CMy, CMz` per time step (`HISTORY_OUTPUT= ( ITER, RMS_RES,
AERO_COEFF, FLOW_COEFF )`). Results, last 400 steps [R]:

| Set | n | Mean \|CFz\|: spread | Signed vs mean \|CFz\| (Spearman / Kendall) | Signed vs one-sided W3 | Rank of the signed-best design under mean \|CFz\| |
|---|---|---|---|---|---|
| Redo probes | 5 | CV 5.9 %, min/max 0.85 | +0.10 / 0.00 | +0.60 / +0.40 | 1 of 5 |
| Pre-redo 3D runs | 23 | CV 6.4 %, min/max 0.76 | −0.47 / −0.27 | +0.86 / +0.71 | 19 of 23 |

- Under a both-strokes force definition the designs are nearly indistinguishable (±6 %), and what
  order there is does not follow the signed order. In the larger set the signed-best designs are
  among the *lowest* in mean |CFz|.
- gentle_dish, which ADR-0004 ranks above deep_dish and far above flat on the signed mean, has the
  **lowest** mean |CFz| of the five (1.50e12 against flat's 1.60e12, −6 %), and its one-sided push
  is only 2 % above flat's.
- The one-sided push W3 is, by construction, half W2 plus half W1, so it correlates with W1. Its
  spread is 7–11 %.
- This repeats the August audit's observation that the unsigned value is "~equal across designs".
  The audit took that as a reason to prefer the signed mean. Read the other way, it says that within
  a fixed planform and a fixed stroke the shape does not change how hard the blade pushes on the air,
  only how the push is split between the two strokes.
- Sample caveat: n = 5 is too few for a correlation, and the 23 older runs mix geometries from a
  superseded blade. The result is an indication, not a re-ranking of V1.

### 5.2 Why the V1 histories should not be used for any redefinition

Four observations from the files [R on S data]:

1. **The force is almost purely reactive.** For the flat blade the first harmonic of `CFz` is
   2.46e12 in phase with sin ωt (displacement and acceleration) and 3.0e10 in phase with cos ωt
   (velocity): 1.2 %. For the five redo designs the velocity-phase share is 1–12 %. The start-up
   spike is 39× the later amplitude, against 1/(ω·dt) = 32 expected for a force proportional to
   acceleration. Drag at this Keulegan–Carpenter number should be in phase with velocity and should
   dominate [T]. The mean of `CMy`·θ̇ (aerodynamic power) is within ±14 % of zero relative to mean
   |`CMy`·θ̇| and changes sign between designs, which no real dissipative flow does. The August audit
   noted the "huge ±2e12 added-mass oscillation" but kept the metric.
2. **The simulated fluid is not air.** `data/stage2_probe/flat_coarse/verify.cfg.log`, lines
   159–201: "Viscous flow: Computing pressure using the ideal gas law based on the free-stream
   temperature and a density computed from the Reynolds number"; Static Pressure 6.77572e+11 Pa;
   Density 7.868e+06 kg/m³; Velocity Magnitude 3.47224e-07 m/s; Viscosity 1.84592e-05. The Reynolds
   number of 37 000 is referenced to the Mach 1e-9 free stream, so SU2 raised the density to satisfy
   it. Kinematic viscosity is 2.3e-12 m²/s, and the Reynolds number at the blade's own tip speed
   (1.93 m/s × 0.25 m) is about **2e11**. The run is in effect inviscid, with no turbulence model, on
   a 19 095-node mesh. This is consistent with item 1. I found no mention of it in `docs/`.
3. **The magnitude does not convert to a plausible force.** `CFz` × `RefForce` (7e-19) × the
   reference pressure, rescaled to air density, gives a peak of about 0.18 N per blade. A strip
   estimate for this blade gives 0.014 N peak drag (C_D = 2) and 0.004 N peak added-mass force. The
   review's own whole-fan estimate is 10–25 gf peak, about 0.01–0.02 N per blade. The conversion is
   mine and unverified (it is V2 decision D9), but a factor of 10–50 needs explaining before any of
   these numbers is called thrust.
4. **The sign bookkeeping is not self-consistent** (§1.4): the reactive part points along the
   blade's acceleration, and the dissipative part has no consistent sign.

Consequences:

- Mean |CFz| from these files measures the reactive force, which depends on planform width, not on
  delivered air. It is not a both-strokes wind metric.
- The aerodynamic part of effort cannot be taken from the saved `CMy`.
- The signed mean may still be a real rectification effect, but it was computed in a flow with no
  physical viscosity and has never been compared with a measurement.

### 5.3 What the physical readings say

- 3.0–3.8 m/s vane averages for fans of 24 g, 126 g and 212 g, one run each, distance unrecorded
  [S `docs/phase_logs/v2_w0_ground_truth.md`]. The flat 24 g store fan read 3.4 m/s; fan 00 read
  3.0–3.2 m/s. If the signed objective described what the meter or the user receives, a flat fan
  would read far below the optimized one. It does not.
- This is weak evidence: the vane is probably unsigned and over-reads to-and-fro flow
  [S `5_measurement_rig.md`, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6111782/], the stroke was
  uncontrolled, and the fans differ in everything.

### 5.4 What a proper re-ranking would need

- **First check Drive.** `blade_objective_3d.py:131-132` copies each run directory to the diagnostics
  directory (`shutil.copytree(workdir, diagdir, dirs_exist_ok=True)`), so `designs/<hash>/history.csv`
  may exist on Drive for campaign designs. `V2_plan.md` §1 says "scalars only … (confirm on Drive)".
  If the histories are there, W2 and W3 for all 751 designs cost nothing, subject to §5.2.
- **If not:** re-running at the old settings costs about 2.8 h per design (ADR-0004 §3), so 20
  designs is about 56 worker-hours. I do not recommend it, because of §5.2.
- **What is worth running** is the W2 rebuild already planned in `V2_plan.md` (incompressible or
  correctly referenced viscosity, wrist pivot, physical units) with two additions: probe-point or
  plane velocity output at the face position every few steps, and `CFx` and `CMy` kept. Ten to
  twenty designs including flat, fan 00 and its mirror image. Cost is that of W2 itself; the output
  adds little.

---

## 6. The deciding spike

Write the predictions down before each test (rule 2 in the review README).

### 6.1 Zero hardware (one evening)

**T0 — Stroke and geometry video.** Phone slow-motion, side and front, the owner fanning their own
face for 30 s with the store fan, the party fan and fan 00.
- Read off: frequency, amplitude, pivot (wrist or elbow), distance and direction from fan to face,
  and whether the face is on the fan normal or off the tip.
- Purpose: fixes the face patch for W5 and the direction t̂. Without it no objective can be written.
- No candidate is tested; every later test depends on it.

**T1 — Is the vane signed, and what does it read in to-and-fro flow?**
- (a) Steady flow from a desk fan through the front, then the back of the vane head. Same reading
  with no sign means unsigned.
- (b) Still room. Move the vane itself to and fro along its axis, ±10 cm at 2 Hz to a metronome,
  10 s average, five repeats. True mean velocity is 0, mean speed is 4·f·A = 0.8 m/s, peak 1.26 m/s.
- Reading near 0: signed, usable for W1-type questions. Near 0.8: rectifying, reads mean |u|, close
  to W5. Above 0.8: over-reads pulsating flow; note the factor.

**T2 — Flip test of fan 00.** Seams taped. Meter at the face position from T0, distance marked,
2 Hz metronome, 20 s averages. Order A B B A, five times (A = one face toward the meter, B = the
other). Then the same with the flat store fan as the null.
- W1 predicts a large orientation effect. If the winner's mean |CFz| is like the probes' (no
  history was kept), its two half-strokes push about 1.2e12 and 0.4e12, a 3 : 1 split of impulse,
  about 1.7 : 1 in speed if momentum goes as v². On a 3.4 m/s reading that is roughly 3.9 against
  2.3 m/s.
- W2 and W5 with shape as a minor lever predict no orientation effect beyond noise.
- W3 predicts an effect of half the size of W1's.
- Noise: single runs differed by at least 0.2 m/s. Five A–B pairs give a standard error of about
  0.13 m/s on the difference, so a difference of 0.3–0.4 m/s (about 10 %) is detectable. The store
  fan's A–B difference is the floor.
- Repeat at the tip-jet position (meter beyond the tip, in the fan plane) if T0 or T4 shows the face
  is there.

**T3 — Helper-fanned blind ratings.** A helper swings the fan at the metronome pace from the marked
position; the owner sits with eyes closed and rates cooling 0–10 after 20 s. Removes the owner's
effort and knowledge of which fan it is.
- Fans: store fan, party fan, fan 00 face A, fan 00 face B, fan 00 untaped, a flat card sector cut to
  fan 00's outline.
- Three randomized rounds (18 trials), plus ten forced-choice trials "A or B" on fan 00 alone.
- W1 predicts: one face of fan 00 clearly best, the other worst, and every flat fan near the bottom.
- W5 predicts: order follows size and tip speed (party fan first), flat card ≈ fan 00, orientation
  not identifiable.
- Then the owner fans themself with each for 60 s at a self-chosen stroke and rates exertion and
  comfort; record frequency from the video. This is the effort side (E4).

**T4 — Tuft or smoke survey.** Light threads on a wire, or an incense stick, at: 10, 20 and 30 cm
along the normal on both sides; 10 and 20 cm beyond the tip; beside the side edges. Fan on a table
edge swung by hand at 2 Hz, slow-motion video.
- W1 as coded assumes the delivered wind is along the normal.
- The literature in §2 predicts a steady stream beyond the tip and to-and-fro motion along the
  normal. A hooked tip like fan 00's may deflect the tip stream to one side; if so that, not
  "thrust", is what the campaign found.

### 6.2 Small hardware (10–40 USD)

**T5 — Catch plate on a kitchen scale** (already in `5_measurement_rig.md`). Report, per fan, the
mean of the two orientations (the symmetric, one-sided push) and half the difference (the
asymmetric part). W1 is supported only if the asymmetric part is a large fraction of the one-sided
total.

**T6 — Cooling-rate probe at the face position.** A small heated element at constant power with a
thermistor on it (a power resistor on a thin metal tab works), a second thermistor for air
temperature, read by any microcontroller or a multimeter.
- h = P / (A·ΔT). Calibrate against the vane in steady desk-fan flow at three speeds; expect
  h ∝ v^0.5 (King's law for small heated bodies [S https://www.efunda.com/designstandards/sensors/hot_wires/hot_wires_theory.cfm]).
- It is unsigned and averages over the cycle, as skin does. Let ΔT settle 60 s per fan; A B B A as
  in T2; five repeats.
- A cheap hot-wire anemometer is the bought equivalent. The August audit ruled it out because it
  "would fail to distinguish a good fan from the flat baseline" on the signed objective; that is the
  reason to use it.

### 6.3 Decision rule

- Adopt the metric whose ranking of the six T3 conditions agrees best with the blind ratings
  (15 pairs; require Kendall τ ≥ 0.6), and re-check whenever the metric changes.
- **Retire signed thrust as the objective if any of these holds:**
  1. the flat fans (store fan, card sector) are rated at 70 % or more of fan 00's best orientation;
  2. the owner cannot tell fan 00's orientation in the forced-choice trials (fewer than 9 of 10);
  3. the flip difference in T2 and T6 is under 10 % of the mean reading;
  4. T5 shows the asymmetric part is under one third of the one-sided push.
- **Keep it (as a component)** only if the flip changes both the reading and the rating by 20 % or
  more, in the same direction.
- Whatever the outcome, record which printed face is the better one. That fixes the sign convention
  in §1.4 by measurement.

---

## 7. Recommendation

### 7.1 Definition to adopt (subject to the spike)

- **Wind:** W5, the cooling-equivalent air speed v_eq = (mean |u|^0.6)^(1/0.6) over a face-sized
  patch at the fan-to-face geometry measured in T0, averaged over at least four cycles after
  start-up. Sign-free; both strokes add.
- **Effort:** E3, mean squared wrist torque with the hand's inertia included, with E2 (κ ≈ 0.2)
  reported beside it.
- **Comparison:** E4, at equal effort with frequency and amplitude free within the range seen in T0,
  not at a fixed ±40°, 2 Hz. Report wind and effort as two axes as well as the constrained optimum.
- **Diagnostics, not objectives:** signed normal force (W1), one-sided push (W3), mean spanwise
  force, aerodynamic work per cycle.
- **Bench equivalent:** the T6 probe at the same patch, with the stroke paced at two or three
  intensities.

Why not a force-based definition: forces on the fan do not say where the air goes, and in the one
simulator the project has they are dominated by a reactive term.

### 7.2 The decision for the owner

> When you swing the fan up and down for a minute, what should count as "wind"?
>
> **A. The air speed I feel on my face, from both strokes, however the fan makes it.**
> A flat fan scores well. Size, tip speed, sealing, low inertia and flex become the main levers. The
> V1 campaign's ranking does not carry over, and the simulation needs flow output at the face.
>
> **B. The net push of air in one direction, after subtracting what the other stroke sends back.**
> This is what V1 optimized. A flat fan scores zero by definition, and the best design turned round
> is the worst. It is the right choice only if the flip test shows you can feel the difference.
>
> **C. The air pushed on my side only, counting just the stroke that pushes toward me.**
> A halfway definition: flat fans score, and asymmetry adds a bonus. Measurable with a catch plate,
> but it still does not know whether the air reaches the face.

And a second, independent question:

> **Should designs be compared at the same stroke, or at the same effort with the stroke free?**
> Same stroke: weight barely enters the wind score and shape decides. Same effort: a lighter fan is
> swung faster, so inertia becomes the largest lever (about 1.3–1.6× in tip speed between the
> as-built fan and the thin or leaf alternatives, on the review's numbers).

My answer is A with equal effort, and I would hold that loosely until T2 and T3 are done.

### 7.3 Is a curved rigid shape worth optimizing?

- Under A, on present evidence, no, not as the primary variable. Within a fixed outline and stroke
  the both-strokes push varied ±6 % across shapes in the project's own runs, while inertia changes
  the achievable tip speed by tens of percent at equal effort. The literature ranks tuned
  flexibility above rigid camber (`2_fan_physics.md`; Goon's abstract).
- Two things could reverse that, and the spike tests both:
  1. the flip test shows a one-sided difference of 20 % or more that people can feel;
  2. the tuft survey shows the curved tip steers the tip stream toward where the face is. Then the
     useful variable is tip deflection angle and fan-to-face geometry, a 2–3 parameter question, not
     a 33-knob meridian search.
- Under B the curved shape is the whole point, but B needs the flip test to justify it first.
- In either case the V1 force data cannot settle it: the runs were effectively inviscid, wrote no
  flow field, and their sign convention is unverified.

---

## 8. Open items and limits

- I could not resolve the sign and phase inconsistency in §1.4 and §5.2 from the repo. A one-cycle
  run of a flat plate with surface output, or a reading of the SU2 source for rigid pitching and
  force sign, would settle it. It should be closed before any V1 number is quoted as thrust.
- The effective-Reynolds finding (§5.2 item 2) is read directly from one SU2 log; the campaign used
  the same template, so it should apply to all 838 runs, but I checked only the probe logs present
  locally.
- The air-equivalent force conversion in §5.2 item 3 is my own and unverified.
- Several sources were read at abstract or search-summary level only (marked above). The de Dear
  paper was read in full. The Koch Esteves paper and the Fanger–Pedersen frequency result were not.
- How people hold a hand fan relative to the face (§2.2) is common observation, not a cited
  measurement. T0 replaces it with the owner's own geometry.
- Rank correlations in §5.1 rest on 5 and 23 runs, none from the campaign.
