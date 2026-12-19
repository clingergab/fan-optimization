# 8. Verification of reports 1–5 (2026-12-18)

Independent re-derivation of the load-bearing numbers, a re-check of the load-bearing sources, and the
contradictions between the five reports. Nothing here is a decision.

**How this was done.** I read all five reports in full, then `docs/phase_logs/v2_w0_ground_truth.md`,
`docs/phase_logs/v2_w1_inertial_effort.md`, `src/fanopt/physical/print_effort.py`,
`src/fanopt/geometry/schema.py` and `blade.py` constants, `data/v2_w1/*`, and parts of `docs/V2_plan.md`
and the 2026-08 audit. Numbers were recomputed with two scratch scripts (numpy/scipy, outside the repo):
closed-form kinematics, numerical integrals over the 144° sector, a component-by-component inertia model,
an Euler–Bernoulli beam finite-element model (200 elements) for frequencies and deflections, and exact
non-central-t power. Sources were re-fetched by two delegated source-checkers who were told to quote
verbatim and to say "not retrieved" otherwise; I did not re-read those pages myself, so section 8 is one
step removed from me.

**Labels.** CONFIRMED = I get the same number (within about 5 %). CORRECTED = I get a different number,
given. UNVERIFIABLE = rests on an input nobody has measured or a source nobody could read.

**Common inputs.** θ = A sin ωt, A = 40° = 0.6981 rad, f = 2 Hz, ω = 12.566 rad/s, Aω = 8.773 rad/s,
Aω² = 110.2 rad/s². R = 0.220 m (`RIB_TIP_RADIUS_M`), blade 12 → 51 mm wide, fan opened ±72°,
sector area 0.0608 m². Air 1.2 kg/m³, ν = 1.5e-5 m²/s. Wrist axis in the fan plane, a distance d behind
the pin (`D_HANDLE_M` = 0.050 m in the code). Lever of a point at (r, φ): s = d + r cos φ.

---

## 0. What matters most

1. **The arithmetic in the reports is mostly right.** The few wrong numbers (section 10) do not change
   a conclusion on their own.
2. **"Inertia dominates effort" is true for peak torque (10–20×) and weaker for work (4–7×), and it
   rests on three unmeasured assumptions**: no elastic energy recovery at the wrist, a wrist-only stroke,
   and a quasi-steady drag coefficient of 2–4. With a wrist spring tuned to 2 Hz the inertial cost of the
   212 g fan falls by about 5× in the same model. The cited biomechanics does not settle which measure a
   person feels (section 2.5).
3. **The stroke itself is the largest unknown.** Every report assumes ±40°, 2 Hz about the wrist. The
   only number that bears on it — vane averages of 3.0–3.8 m/s, 2.4–3.1× the nominal stroke-mean tip
   speed — says the real stroke was probably not that. A forearm swing about the elbow at the nominal
   angle and frequency would give a 3.0 m/s mean tip speed; that is my guess, not a finding. If the elbow
   is involved, the "hand inertia floor" and every effort ratio change.
4. **Two physics points the reports miss or understate.**
   - A flat fan in a symmetric stroke has zero signed cycle-mean force **by symmetry**, with or without
     CFD. Every fan sold is flat. So the store fan's reading does not test the CFD; it is evidence that
     signed net thrust is not the quantity a user feels (section 9, item 4).
   - For the same reason report 5's null test, "the flat fan must read zero" on a one-sided catch plate,
     is not a valid null. It must read *the same in both orientations*; it need not read zero (section 7).
5. **The flat-strip natural frequencies (reports 3 and 4) are about 1.55× too high for the real blade
   outline.** The wide tip lowers them: 0.4–1.2 mm gives 1.4–4.2 Hz, not 2.2–6.5 Hz; 2.5 mm gives 8.8 Hz,
   not 14 Hz. Candidate H as dimensioned sits at 4–5 Hz, a frequency ratio of 2–2.5, so it does not test
   the "match drive to natural frequency" guideline it is justified by (section 5).
6. **Report 3's stick-and-leaf candidate at 44 g is strong enough but about four times floppier (in
   frequency) than a bamboo stick.** Matching bamboo stiffness in PLA takes roughly 60–65 g (section 4.3).
7. **Three sources are overstated**: Doke et al. (does not say force rather than work), the Southampton
   fanning study (people fanned about 6 of 60 minutes, so its null says nothing about the cost of
   fanning), and the resonance-tuning paper (forearm about the elbow, not the wrist) (section 8).

---

## 1. Kinematics

| Quantity | Reports | Mine | Verdict |
|---|---|---|---|
| Peak angular speed / acceleration | 8.77 rad/s / 110 rad/s² | 8.773 / 110.2 | CONFIRMED |
| Tip speed about the pin, peak / stroke-mean | 1.93 / 1.23 m/s (R2) | 1.93 / 1.23 (mean = 2/π × peak) | CONFIRMED |
| Tip speed, wrist 50 mm | 2.37 m/s (R3) | 2.37 / 1.51 | CONFIRMED |
| Tip speed, wrist 65 / 70 / 80 mm | "about 2.5" at 70 (R2); 2.6 at 80 (R5) | 2.50 / 2.54 / 2.63 peak; 1.59 / 1.62 / 1.68 mean | CONFIRMED |
| Tip speed "2.2–2.9 m/s about the wrist" (R4) | — | 2.2 needs d = 31 mm, 2.9 needs d = 110 mm | Range wider than any offset another report uses |
| Reynolds number, tip speed × R | 2.8e4 peak, 1.8e4 mean (R2); 4e4 on a 0.3 m chord at 2 m/s (R4) | 2.83e4 / 1.80e4 about the pin; 3.5e4–3.9e4 about the wrist | CONFIRMED |
| Momentum flux of 3.4 m/s over the fan area | 0.85 N, 86 gf (R5) | ρAv² = 1.2 × 0.0608 × 3.4² = 0.844 N = 86.0 gf | CONFIRMED |
| Kinetic power of 3.4 m/s through 0.01 m² | 0.24 W (R2) | ½ρAv³ = 0.236 W | CONFIRMED |

**Measured averages against nominal tip speed.** 3.0 / 3.4 / 3.8 m/s is 1.55 / 1.76 / 1.97× the peak tip
speed about the pin, 1.27 / 1.44 / 1.60× the peak about a wrist 50 mm back, and 2.4 / 2.8 / 3.1× the
stroke-mean about the pin. CONFIRMED: a 10 s average exceeds even the nominal peak.

Qualifications the reports do not make:

- W0 records fan 00's pivot-to-tip length as **23.5 cm**, not 22 cm. If that is the swung radius, every
  tip speed above rises 7 %. All five reports use 220 mm. Unresolved; measure it.
- Report 5's "air a few cm from the blade cannot average more than the blade's peak speed" is not a law.
  Flow round the edge of a plate moving broadside is locally faster than the plate. It is a fair
  expectation for an average, not a bound.
- The two explanations offered (more vigorous stroke; vane reads near-field sloshing) are not equally
  good. Sloshing is at most of the order of the blade speed, so it cannot by itself explain a mean of
  2.4–3.1× the nominal mean. A larger or faster stroke can. To *average* 3.4 m/s at the tip about a wrist
  50 mm back needs amplitude × frequency 2.25× nominal. A forearm swing about the elbow (lever about
  0.54 m to the tip) at the nominal ±40°, 2 Hz gives 4.7 m/s peak, 3.0 m/s mean. **[my guess]**
- The Southampton study reports a work rate of 308 ± 51 strokes per minute (section 8): 2.6 Hz if a
  stroke is a half cycle, 5.1 Hz if a full cycle. Either is above 2 Hz. The definition was not verified.

Report 5's finding 2 ("that reading is not a jet") is CONFIRMED only for a jet as wide as the fan. A
3.4 m/s stream through the vane's own disc (say 65 mm diameter) carries about 5 gf, which is inside the
available force. The reading is uninterpretable, not proven to be sloshing.

---

## 2. Inertia and effort

### 2.1 Moment of inertia of the 212 g fan about the wrist

Model: uniform shell of the blade outline, I/m = d² + 2d⟨r⟩⟨cos φ⟩ + ⟨r²⟩⟨cos² φ⟩, with ⟨r⟩ = 132.7 mm,
⟨r²⟩ = 0.02113 m², ⟨cos φ⟩ = 0.757, ⟨cos² φ⟩ = 0.617 over ±72°.

| Wrist offset d | I (10⁻³ kg·m²) | Peak torque I·Aω² (N·m) | Push-only work I·(Aω)² (J) |
|---|---|---|---|
| 0 (pin axis) | 2.76 | 0.30 | 0.21 |
| 50 mm | 5.42 | 0.60 | 0.417 |
| 65 mm | 6.43 | 0.71 | 0.495 |
| 70 mm | 6.78 | 0.75 | 0.52 |
| 80 mm | 7.53 | 0.83 | 0.58 |

A uniform *sector* (mass ∝ r) instead of the trapezoid gives 6.05 at 50 mm (report 5's 6.0: CONFIRMED)
and 8.3 at 80 mm.

**Against the repo's own model.** `data/v2_w1/v1_inertial_effort.csv` gives design 00 on the W1 recipe
I = 5.915e-3 kg·m² at 241.2 g. Scaled to the weighed 212 g: **5.20e-3 kg·m², 0.400 J**. The campaign
minimum on the recipe is 5.35e-3 (0.412 J) at 224 g. So:

- Report 3's 5.42e-3 and 0.417 J: CONFIRMED (4 % above the repo-scaled value).
- Report 5's 5.5e-3, report 4's "about 5e-3": CONFIRMED to ±5 %.
- Report 2's range 2.6–8.5e-3: the low end is the pin axis (CONFIRMED, 2.76). The **high end is
  overstated**: 8.5e-3 needs a uniform sector and d ≈ 83 mm. With the real outline and report 2's own
  7 cm it is 6.8e-3. CORRECTED: 2.8–6.8e-3 for d = 0–70 mm.

**What 0.42 J is.** `print_effort.inertial_work_per_cycle_j`: push-only = I·θ_max²·ω² = 2 × ½I(Aω)², the
kinetic energy put in twice per cycle with nothing recovered; push + brake is exactly twice that. It is a
model figure for an assumed mass distribution at d = 50 mm. Nobody has measured the printed fan's inertia
(the TO hollow and 15 % infill move mass relative to the W1 recipe). It is not net work: the net inertial
work per cycle is exactly zero.

### 2.2 Peak inertial torque: reconciling 0.56, 0.61, 0.29–0.94

All are I·Aω² with different I. 0.56 (R4) is I = 5.1e-3; 0.61 (R5) is I = 5.5e-3; 0.29–0.94 (R2) is the
pin axis to the overstated 8.5e-3. **Best value at the code's d = 50 mm: 0.57–0.60 N·m** (repo-scaled to
uniform-shell). At 65–80 mm: 0.71–0.83 N·m. CORRECTED upper bound for report 2: 0.75 N·m at 70 mm.

### 2.3 The 24 g, 21 cm store fan

Reports: 2.6–8.7e-4 (R2), about 4.7e-4 (R3), 5.4e-4 implied (R4), 6.2e-4 by mass-scaling fan 00 (R5).
My estimate, 16 g of sticks uniform from −20 to 210 mm, 4 g in two guards at ±72°, 3.6 g of leaf over
90–210 mm, d = 50 mm: **4.3e-4 kg·m²**, peak torque 0.047 N·m, push-only work 0.033 J. Report 5's
mass-scaling is high by about 45 % because the store fan is shorter and its mass sits lower.
UNVERIFIABLE to better than ±40 % until someone does report 3's pendulum test.

### 2.4 Aerodynamic torque, work and power

Quasi-steady normal-plate drag on every surface element: dF = ½ρC_D(ωs)² dA, torque lever s.
S₂ = ∫s² dA, S₃ = ∫s³ dA over the sector. Peak force = ½ρC_D(Aω)²S₂; peak torque = ½ρC_D(Aω)²S₃; work per
cycle = ½ρC_D S₃ (Aω)³ · 8/(3ω).

| d | S₂ (m⁴) | S₃ (m⁵) |
|---|---|---|
| 0 | 9.08e-4 | 1.37e-4 |
| 50 mm | 1.735e-3 | 3.31e-4 |
| 65 mm | 2.04e-3 | 4.16e-4 |
| 80 mm | 2.38e-3 | 5.16e-4 |

| At d = 50 mm | C_D = 1.2 | 2 | 4 | 7 |
|---|---|---|---|---|
| Peak normal force | 0.096 N (9.8 gf) | 0.160 N | 0.321 N | 0.561 N |
| Peak torque (N·m) | 0.018 | 0.031 | 0.061 | 0.107 |
| Work per cycle (J) | 0.034 | 0.057 | 0.114 | 0.199 |
| Mean power (W) | 0.068 | 0.114 | 0.228 | 0.399 |

- Report 3: S₃ = 3.31e-4, 0.057 J and 0.114 J: CONFIRMED.
- Report 5: 0.10–0.24 N, 0.02–0.05 N·m, 0.07–0.17 W for C_D 1.2–3, and 0.03–0.27 W over d = 0–80 mm:
  CONFIRMED (0.096–0.240 N; 0.018–0.046 N·m; 0.068–0.171 W; 0.028–0.266 W).
- Report 2: 0.01–0.15 N·m and 0.05–0.5 W over C_D 2–6 and both axes: CONFIRMED as a range.
- Report 4: "about 0.024 N·m at C_D ≈ 2". **CORRECTED.** I can reproduce 0.024 only by integrating r³
  over the sector about the pin without the cos φ lever (R⁵/5 × 2.513 = 2.59e-4). The right values are
  0.013 N·m about the pin and 0.031 N·m about a wrist 50 mm back. The error is small against the
  uncertainty in C_D and happens to sit between the two.

The C_D range is the weak input. Report 2's own source gives about 7 for a two-dimensional plate at
KC ≈ 3 (formula seen in a search excerpt only). Nobody has a measured value for a low-aspect-ratio fan.

### 2.5 Ratio of inertial to aerodynamic effort, and how robust it is

At d = 50 mm, I = 5.42e-3:

| Measure | C_D = 2 | 4 | 7 |
|---|---|---|---|
| Peak torque, inertial ÷ aero | 19.5× | 9.8× | 5.6× |
| Work per cycle, push-only inertial ÷ aero | 7.3× | 3.7× | 2.1× |
| Net work over a whole cycle | inertial is zero; aero is all of it | | |

The two ratios differ by a fixed factor of 8/3 (torque ratio ÷ work ratio), so "20×" (R4), "10×" (R2) and
"3–8 %" (R5) describe torque, and report 3's "0.42 J against 0.06–0.11 J" describes work. They agree with
each other; they are not the same statement. Both ratios are nearly independent of d (inertia and S₃ grow
together).

Sensitivities, largest first:

1. **Elastic recovery.** Adding a wrist spring to the same model (212 g fan + 1.5e-3 hand, C_D = 3):
   push-only work per cycle is 0.58 J with no spring, 0.29 J at 0.6 N·m/rad, **0.11 J at 1.2 N·m/rad**
   (resonant at 2.1 Hz; peak torque falls from 0.76 to 0.08 N·m), and 0.49 J at 2.0 N·m/rad. The same
   1.2 N·m/rad spring with the 24 g fan makes it *worse* (0.48 J, resonance at 3.9 Hz). So the ranking of
   a heavy and a light fan by effort at a forced 2 Hz depends on a wrist stiffness that nobody knows and
   that people adjust. Reactive work with no recovery is an **upper bound** on the inertial cost.
2. **Which joint moves.** If the forearm swings about the elbow, forearm + hand inertia is of the order
   of 0.05–0.07 kg·m² **[from memory, order of magnitude]**, ten times the 212 g fan's wrist inertia. The
   fan's share of the total, and so the gain from lightening it, is then much smaller than any report
   says.
3. **C_D** (table above): a factor of 3.5 across 2–7.
4. **Static holding torque.** 0.212 kg × g × 0.145 m = 0.30 N·m, constant, the same order as the mean
   absolute inertial torque (0.38 N·m). It scales with mass, has no floor, and is not in report 3's
   effort proxy.

**For the 24 g fan**, at d = 50 mm: inertial peak torque 0.047 N·m against aero 0.031–0.061 (C_D 2–4), a
ratio of 0.8–1.5; inertial work 0.033 J against aero 0.057–0.114 J. Report 2 ("same order") is CONFIRMED.
Report 4's "still 2–3× aero" is **CORRECTED**: it divided a wrist-axis inertial torque by the
too-low 0.024. For a light fan the air and the hand dominate, so report 4's "mass distribution is the
first-order effort lever for every architecture" holds only for the heavy ones.

**Adding the terms.** Report 3 sums push-only fan work + 0.12 J hand + 0.08 J air. That over-counts the
air a little: during braking the air helps, so the push-only total of the combined torque is 0.58 J for
the current fan (report 3: 0.62) and 0.20 J for a 24 g fan (report 3: 0.24), at C_D = 3. The ratio is
2.8× rather than 2.6×. Not material.

**Is reactive inertial work a fair measure of human effort?** Not established either way.

- Margaria (positive work at 0.25, negative at −1.2): CONFIRMED at abstract level; the values come from
  steep uphill and downhill walking. Report 5's 4 W metabolic for the 212 g fan is correct arithmetic
  (0.42/0.25 + 0.42/1.2 = 2.03 J per cycle) on the no-recovery assumption.
- Doke, Donelan and Kuo 2005: the numbers are CONFIRMED (net metabolic rate 0.41–2.10 W/kg over
  0.5–1.1 Hz, about frequency⁴, R² = 0.92). The attribution is **overstated in reports 2 and 5**. The
  paper says "Mechanical work is probably responsible for much of the metabolic cost" and that its
  results "cannot distinguish between their relative contributions". The force-production cost is called
  "hypothesized". It supports "fast reactive swinging is costly"; it does not support "force rather than
  work".
- Southampton self-fanning study: the null result **does not bound the cost of fanning** (section 8).
  Report 2's reading "below about 10 W" is not supported.
- Resonance tuning (Hatsopoulos and Warren 1996): people chose the resonant frequency and adjusted joint
  stiffness; the study is of the **forearm about the elbow**, not the wrist. It argues *against* treating
  no-recovery reactive work as the cost, since people move toward the condition where it is recovered.

Fair summary: peak torque and no-recovery reactive work are reasonable *candidate* measures, and report
5's plan to log τ(t) and θ(t) and pick the measure that tracks the operator's own exertion ratings is the
right response. "Inertia dominates" is a model result, high confidence for peak torque on the 212 g fan
under a forced wrist stroke, low confidence as a statement about felt effort.

---

## 3. Hand inertia floor

**Input.** Sourced range for the hand about the wrist flexion–extension axis: 1.0–3.3e-3 kg·m² (Charles
and Hogan 2011, from de Leva's tables, read only as quoted in Kambara et al. 2013). The reports use
1e-3 (R2), 1.5e-3 (R3) and 1.5–2.5e-3 (R5). CONFIRMED in order of magnitude; the sourced upper bound is
3.3e-3, higher than any report's.

**Derivation.** Take I_fan = κ·m with κ = 0.0107 m² (report 3's leaf fan: 0.47e-3 / 44 g) to 0.020 m²
(mass further out), total = (I_fan + I_hand)(Aω)² + 0.08 J air.

| I_hand | κ | 212 g (V1) | 100 g | 60 g | 50 g | 40 g | 25 g | 0 g |
|---|---|---|---|---|---|---|---|---|
| 1.0e-3 | 0.0107 | 0.57 J | 0.24 | 0.21 | 0.20 | 0.19 | 0.18 | 0.16 |
| 1.5e-3 | 0.0107 | 0.61 | 0.28 | 0.25 | 0.24 | 0.23 | 0.22 | 0.20 |
| 1.5e-3 | 0.020 | 0.61 | 0.35 | 0.29 | 0.27 | 0.26 | 0.23 | 0.20 |
| 2.5e-3 | 0.0107 | 0.69 | 0.36 | 0.32 | 0.31 | 0.31 | 0.29 | 0.27 |
| 3.3e-3 | 0.0107 | 0.76 | 0.42 | 0.39 | 0.38 | 0.37 | 0.36 | 0.34 |

Reading: halving the fan from 50 g to 25 g saves 5–14 % of the total; going from 60 g to a massless fan
saves 13–32 %. 212 g → 45–50 g saves 2.0–2.9×. So:

- "Little gain below 40–60 g" (R2, R3, R5): CONFIRMED as a direction. The threshold is soft, not a knee.
- "212 g → 45 g cuts total effort about 2.6×" (R3) and "2.5–3×" (R2): CONFIRMED for I_hand ≤ 1.5e-3;
  2.0–2.2× at the upper sourced hand values.
- Report 3's "hand costs roughly 0.1 J per cycle": 1.5e-3 × 76.97 = 0.115 J. CONFIRMED.

Conditions on all of this: wrist-only stroke, no elastic recovery, and the assumption that a person
counts moving their own hand as effort. The hand's inertia is always there; whether it is *felt* is not
something these sources address. Weight in the hand (holding torque) has no floor at all.

---

## 4. Architecture masses and structure (report 3)

### 4.1 Masses

Recomputed from the stated dimensions at 1.24 g/cm³.

| Candidate | Report 3 | Mine | Verdict |
|---|---|---|---|
| B sticks + leaf | 44 g | stick 1.49 + 0.36 + 0.37 = 2.22 g × 12 = 26.6; guards 12; leaf 0.0483 m² × 40 = 1.9; glue 1.5; rivet 1.5 → 43.6 g | CONFIRMED |
| H tapered blades | 90 g | ∫(12 + 39x)(1.2 − 0.8x)dx = 22.6 mm² × 220 = 4.97 cm³ = 6.17 g; + 1.2 g → 7.4 × 12 + 1.5 = 89.9 g | CONFIRMED |
| D thin shell 0.8 / 0.6 mm | 110 / 90 g | 6930 mm² × 0.8 = 5.54 cm³ = 6.87 g (5.16 g); 9.0 (7.3) × 12 + 2 → 109.6 / 89.1 g | CONFIRMED |
| I paddle, frame + film | 28 g | 12 + 2.06 + 2.13 + 12 = 28.2 g | CONFIRMED |
| C hybrid | 68 g | 68.0 g | CONFIRMED |
| A V1.1 | 224 g | 212 + 9.8 + 0.6 + 1.5 = 223.9 g | CONFIRMED |

Two cautions. The repo's slicer profile weighs PLA Matte at **1.32 g/cm³**, not 1.24, so printed parts
are 6.5 % heavier than these figures. And every stick, rib and guard dimension is report 3's assumption;
it says ±30 % itself.

### 4.2 Inertias (my component model, same axis and spread as report 3)

| Candidate | Report 3, d = 50 mm (10⁻³) | Mine, 50 mm | Mine, 65 mm | Verdict |
|---|---|---|---|---|
| B | 0.47 | 0.48 | 0.61 | CONFIRMED |
| C | 0.73 | 0.75 | 0.96 | CONFIRMED |
| H | 1.70 | 1.69 | 2.05 | CONFIRMED |
| D 0.8 / 0.6 mm | 2.35 / 1.82 | 2.50 / 1.98 | 2.98 / 2.36 | 6–9 % low in the report; depends where the 1.5 g of spine and beads sits |
| I paddle | 0.38 | 0.42 | 0.50 | 10 % low in the report; depends on the handle |
| Store fan 23.6 g | about 0.47 | 0.43 | 0.52 | Same order; UNVERIFIABLE |

The ordering and the 3–10× gap to the current fan are CONFIRMED.

### 4.3 Are the sticks strong and stiff enough in PLA?

Centre stick of candidate B (the worst lever), clamped at the pin: gorge 10 × 1.2 mm over 0–100 mm, rib
4 → 2 mm × 0.8 mm over 100–220 mm, carrying one pitch of leaf and glue (144°/13 of the annulus).
Inertial load = mass per length × 110.2 × (d + r); aero load = ½ρC_D(Aω(d + r))² × pitch width, C_D = 3.
The two peak a quarter cycle apart.

| | E = 3.3 GPa | E = 2.6 GPa | PETG, 2.0 GPa |
|---|---|---|---|
| Bending moment at the pin: inertial / aero | 3.3 / 4.6 N·mm | same | same |
| Stress at the pin (section modulus 2.4 mm³): inertial / aero | 1.4 / 1.9 MPa | same | same |
| Stress at the rib root, r = 100 mm (0.43 mm³): inertial / aero | 2.2 / 4.5 MPa | same | same |
| Strain at the rib root, aero | 0.14 % | 0.17 % | 0.23 % |
| Tip deflection, quasi-static: inertial / aero | 14 / 27 mm | 18 / 35 mm | 24 / 45 mm |
| First bending frequency: bare / + leaf / + leaf + air | 12.0 / 8.5 / 6.1 Hz | 10.6 / 7.6 / 5.4 | 9.3 / 6.7 / 4.7 |

- **Strength: yes, by about 10×.** Peak stress under 5 MPa against a PLA strength of the order of
  50 MPa **[from memory]**. Handling, and bending the closed fan, are the real threats, as report 3 says.
- **Stiffness: no, if "rigid when taut" is the modelling assumption.** The tip moves 25–45 mm (11–20 %
  of the length), mostly under the *air* load, and the first frequency is about 3× the drive. That is
  inside the band where report 4 says two-way coupling is needed (ratio below about 3). Report 3's own
  statement that rigid CFD is not valid for B is CONFIRMED; report 4's "practical reduction" for B
  (leaf as a rigid pleated sheet) is not valid at these stick sizes.
- **It is not the store fan's construction in stiffness terms.** A bare 5 × 1.5 mm bamboo stick
  (E ≈ 15 GPa, 700 kg/m³ **[from memory]**) comes out at 25 Hz in the same model, against 12 Hz for the
  bare PLA stick. To reach about 13 Hz with leaf and air the PLA stick needs a gorge of about 2.0 mm and
  a rib of about 1.6 mm, which puts B at **roughly 60–65 g**, not 44 g. Still a large gain on 212 g.
- Caveats on my model: pleats stiffen a taut leaf and share load between sticks, the guards are far
  stiffer, and the aero load is quasi-steady. The deflections are upper-end estimates.

Candidate H under the same loads: root stress 5.3 MPa inertial and 1.4–2.7 MPa aero; quasi-static tip
deflection 36 mm inertial (about 42 mm with dynamic amplification) and 10–20 mm aero. Report 3's "40 mm
tip deflection", root curvature 2.5 m⁻¹ and strain 0.15 %: CONFIRMED. Guard stress for J (5.4 MPa):
CONFIRMED.

### 4.4 "Inside r = 110 mm contributes 6 % of ∫s³dA"

| Weighting | d = 0 | d = 50 mm | d = 65 mm |
|---|---|---|---|
| s³ (torque, work) inside 110 mm | 3.1 % | **6.3 %** | 7.3 % |
| s² (normal force) inside 110 mm | 6.2 % | **10.3 %** | 11.3 % |
| s (volume swept) inside 110 mm | 12.5 % | 16.4 % | 17.1 % |
| Area inside 110 mm | 25 % | | |
| s³ inside 60 mm | 0.15 % | 0.77 % | 1.0 % |

CONFIRMED: 6.3 % and 0.8 % at d = 50 mm. **Is s³ the right weighting?** For aerodynamic *work and
torque*, yes, in quasi-steady strip theory. For the *force* the fan puts on the air it is s² (10 %), and
for displaced volume it is s (16 %). Report 3 uses the s³ share to say the inner half has "almost no
aerodynamic authority"; for wind the fairer figure is 10–16 %, still small. Strip theory also ignores
that the root region sets how air escapes round the inner edge. The conclusion (judge shape, sealing and
mass by the outer half) stands; the number that goes with it for wind is about 10 %, not 6 %.

The share is sensitive to the split radius: a hybrid split at 140 / 160 / 180 mm puts 16 / 27 / 44 % of
∫s³dA (22 / 34 / 51 % of ∫s²dA) on the rigid part. Report 3 dismissed the hybrid at one split, 110 mm.

Smaller checks: bed chords 418 / 259 / 179 mm, pleat width 21 mm, leaf areas, TPU web mass, all score
totals in §4 and the stated sensitivity (F 69, B 68, H 66): CONFIRMED.

---

## 5. Plate natural frequencies

Uniform strip, f₁ = (3.516/2π)(t/L²)√(E/12ρ), E = 3.3 GPa, ρ = 1240 kg/m³, L = 220 mm.

| Thickness | Report 3 (uniform 30 mm strip) | Mine, uniform strip | Real outline, 12 → 51 mm | + air, single blade | + air, sealed fan | Sealed fan, E = 2.6 GPa |
|---|---|---|---|---|---|---|
| 0.4 mm | 2.2 Hz | 2.18 | **1.41** | 1.35 | 1.24 | 1.10 |
| 0.6 mm | 3.3 | 3.27 | **2.11** | 2.05 | 1.94 | 1.72 |
| 0.8 mm | 4.4 | 4.36 | **2.81** | 2.76 | 2.63 | 2.34 |
| 1.2 mm | 6.5 | 6.53 | **4.22** | 4.16 | 4.03 | 3.58 |
| 2.5 mm | 13.6 | 13.61 | **8.80** | 8.74 | 8.60 | 7.64 |

- The uniform-strip numbers are CONFIRMED exactly. Width cancels for a uniform strip.
- **CORRECTED for the real blade:** the tip is 4.25× wider than the root, which puts mass where it
  lowers the frequency. The factor is 0.645. The range for 0.4–1.2 mm is **1.4–4.2 Hz**, and report 4's
  "about 14 Hz, 7× the stroke frequency" for a 2.5 mm blade is **8.8 Hz, 4.4×**.
- Air: for one free blade the added mass (ρπw²/4 per length) lowers f₁ by 1–4 %. For a sealed fan moving
  as one sheet I spread the 8.6 g disc added mass (report 4's 9 g: CONFIRMED) over the area,
  0.14 kg/m²: 2–12 % lower, most for the thinnest.
- Modulus: 3.3 GPa is a datasheet-level value. Printed PLA is commonly lower, perhaps 2.3–2.8 GPa
  **[from memory, not verified]**; f scales as √E, so another 8–17 % lower. The repo holds no PLA
  modulus constant that I found.
- Consequence: a flat 0.4 mm blade of this outline is **below** 2 Hz and a 0.6 mm one is at it. The
  "tuned" band is about 0.6–0.8 mm at uniform thickness, not 0.4–0.8 mm (R4) or 0.4–1.2 mm (R3).
- **Candidate H** (1.2 → 0.4 mm taper on the real outline): f₁ = 5.1 Hz in vacuum, 4.7 Hz with air,
  about 4.1 Hz at E = 2.6 GPa. Frequency ratio 2.0–2.6. It is semi-flexible, not resonant.
- Report 3's 0.8 mm strip deflections: inertial 48 mm (report: about 40, CONFIRMED in order); aero 9 mm
  at C_D = 2 on the strip's own width (report: about 20, which applied the tip pressure to the whole
  strip). CORRECTED, not material.

---

## 6. Statistics (report 5)

n per group for a two-sided α = 0.05, power 0.8, two-sample comparison.

| Δ | σ = 0.15: report / exact t | σ = 0.20 | σ = 0.30 |
|---|---|---|---|
| 0.2 m/s | 10 / 10 | 17 / 17 | 37 / 37 |
| 0.4 m/s | 4 / 4 | 5 / **6** | 10 / 10 |
| 0.8 m/s | 2–3 / **3** | 2–3 / **3** | 4 / 4 |

The table is CONFIRMED apart from two small-n cells where the "+1" correction is one run short. The
arithmetic is not the weak part. The weak parts are:

- **σ is essentially unknown.** It comes from two readings (3.0, 3.2) on different days and set-ups:
  σ ≈ 0.18 with one degree of freedom. The 95 % interval on that is about 0.06–4.5 m/s.
- **The sentence "the 0.8 m/s tape effect is probably real even at 2–4 runs each" should be dropped.**
  W0 says the number of runs was not recorded, and report 5's own finding 4 says the stroke is a
  systematic confound that repeats do not remove. The tape also changed stiffness. The table sizes a
  future test; it does not validate a past one.
- A blocked or paired design, as report 5 proposes, needs fewer runs than this unpaired formula.
- "6 % stroke change gives 0.2 m/s on 3.4": CONFIRMED (0.204).

---

## 7. Rig sizing (report 5)

| Item | Report 5 | Mine | Verdict |
|---|---|---|---|
| Peak kinetic energy, inertial torque, reactive power, mean \|τω\|, push-only (212 g, I = 5.5e-3) | 0.21 J, 0.61 N·m, 2.7 W, 1.7 W, 0.85 W | 0.212, 0.606, 2.66, 1.69, 0.85 | CONFIRMED |
| Same for 24 g | 0.024 J, 0.068 N·m, 0.30 W | CONFIRMED for I = 6.2e-4, which is probably 45 % high (section 2.3) | Conservative |
| Gravity torque | 0.33 N·m | 0.212 × 9.81 × 0.145–0.150 = 0.30–0.31 (0.33 uses the 0.160 m cap, not the modelled centre of mass) | Slightly high |
| Design torque | 1.0 N·m at 84 rpm | 0.60 + 0.31 + 0.05 = 0.96; at d = 80 mm: 0.83 + 0.37 + 0.07 = **1.27 N·m** | CONFIRMED at 50 mm; size for 1.3 if the clamp range 5–9 cm is used |
| Stepper, 5:1 | 1.5–2 N·m available | Motor runs to 420 rpm and must give 0.20–0.25 N·m there. A 0.45–0.59 N·m holding-torque motor at 24 V plausibly does **[from memory; no torque curve checked]** | UNVERIFIABLE; margin is 1.2–2×, not generous |
| Reflected rotor inertia | 2e-4 kg·m² | 6.8e-6 × 25 = 1.7e-4, 3 % of the fan | CONFIRMED |
| Crank-rocker geometry, flywheel 0.066 kg·m² | — | a² + d² = 8005 vs b² + c² = 8000; a/c = 0.6425 vs sin 40° = 0.6428; 0.21/(ω² × 0.02) = 0.0665 | CONFIRMED |
| Tangential reaction, counter-mass | ±3.7 N, 0.034 kg·m | 3.4–3.7 N, 0.031–0.034 (centre of mass 0.145–0.160 m) | CONFIRMED |
| Error from a non-whole number of cycles | up to 0.5 gf | worst case 2 × 380/(ω × 60 s) = **1.0 gf** | CORRECTED |
| Phase leak | 0.01 W at 0.2°, 0.3 ms | 2.66 × sin 0.2° = 0.0093 W; 0.28 ms | CONFIRMED |
| Unsigned mean normal force | 5–12 gf | 4.9–12.3 gf (C_D 1.2–3) | CONFIRMED |

**Signed thrust of 0.5–3 gf.** UNVERIFIABLE; report 5 calls it a guess. The project's own audit puts the
signal at "~2–7 % residual" of the oscillating force. Applied to the unsigned mean that is 0.1–0.8 gf;
applied to the peak, 0.2–1.75 gf. So the report's range is on the optimistic side of the project's own
statement. `J_fan` has no physical units yet (V2 plan D9), so the simulation cannot supply the number
today.

**Can a 0.01 g scale under a 60 × 60 cm plate at 300 mm resolve it?**

- Resolution: 0.5–3 gf is 50–300 counts; 0.1–0.8 gf is 10–80 counts. Enough on paper.
- Drafts normal to the plate: ½ρv²·A·C_D on 0.36 m² gives 0.07 gf at 5 cm/s (report: 0.05, CONFIRMED),
  **0.26 gf at 10 cm/s and 1.1 gf at 20 cm/s**. Indoor air commonly moves at 5–15 cm/s, mostly
  horizontally; the vertical part and thermal plumes (a person, the motor) are what load the plate. The
  on/off differencing and the flip remove steady drafts, not fluctuating ones.
- Plate weight: 5 mm foam board is roughly 0.5–0.7 kg/m² **[from memory]**, so 0.36 m² is 180–250 g,
  inside a 500 g capacity. The practical problems are a 60 cm plate on a pocket-scale pan about 10 cm
  wide (off-centre loading error, tipping), drift over a two-minute cycle, and zero-tracking, which the
  report does flag.
- Verdict: adequate for a signal of 1 gf or more; **marginal below about 0.3 gf**, which is inside the
  range the project's own 2–7 % figure implies.

**The null test is mis-specified.** Report 5: "the flat fan must read zero in both orientations". The
plate is on one side only. A flat fan in a symmetric stroke has zero *net* force, but it can still drive
a mean flow away from itself on both sides (equal and opposite momentum, zero sum). The plate sees one
side, plus the mean pressure of a body oscillating near a wall, which need not be zero for a symmetric
body. The valid controls are: the flat fan reads **the same** in both orientations, and the bare
equal-inertia rod reads near zero. A non-zero flat reading is not a rig fault; it is the wind a flat fan
sends one way, which is arguably the quantity of interest. The flip-and-halve step still isolates the
shape's asymmetry, but it then needs remount repeatability better than the difference being sought, on
top of a one-sided reading that may be several times larger.

---

## 8. Sources

Fetched by delegated source-checkers; quotes are theirs, from the URLs given in the reports unless noted.

### 8.1 Fluid mechanics and biomechanics

| Source | Claim in the reports | Result |
|---|---|---|
| Dewey et al. 2013, JFM | Water, free stream; thrust +100–200 %, efficiency +100 % over rigid | **CONFIRMED** (full text). "closed-loop, free-surface water channel", U∞ = 0.06 m/s, chord Re 7200. "amplification of thrust production of O(100–200 %) and propulsive efficiency of O(100 %)". Efficiency about 16 % rigid against about 38 % flexible |
| | "Twice … three times the rigid thrust" | Confirmed but it is one example at one reduced frequency (k ≈ 10), not a general result |
| | Best near resonance with St 0.25–0.35 | Partly: needs both, shown for the two-dimensional data; "operating at resonance is not a sufficient condition"; the authors "hesitate to extend these conclusions to the three-dimensional case" (report 2 says this) |
| | Rigid thrust overtakes at high frequency | Hedged in the source: "typically, but not always". Efficiency goes the other way |
| Shinde and Arakeri (arXiv 1010.3577; JFM 2014 abstract) | Still fluid; rigid foil gives a weak meandering jet; a flexible flap gives a coherent jet; EI* 0.1–1 | **CONFIRMED.** "weak, divergent and meandering jet"; "only moderate EI* (0.1 ≲ EI* ≲ 1) generates a sustained, coherent, orderly jet". Water is stated in the preprint body. **Caveat not in the reports:** EI* is stiffness normalised by fluid loading and was varied by changing amplitude and frequency on one polythene flap, in a two-dimensional set-up between end plates. It is not a material-stiffness band that transfers to a fan in air |
| Goon, MIT S.M. thesis 2017 | Semicircular elastic plate; stiffness tuned for more flow at less power; frequency-matching guideline; overlapping strips; corrugation and reversible buckling | **CONFIRMED, abstract only.** All five claims are in the abstract, including "A design guideline is established … based on matching the driving and the natural frequencies of the plate." Wording differences: "finite Gaussian curvature" (not "doubly curved"); the plate is machine-driven, not hand-held; **no numbers, no frequency ratio**. The thesis body was not read by anyone |
| Open-hemisphere drag 1.42 / 0.38 | Engineering Toolbox | **Partly confirmed.** The page gives 0.38 and a range **1.33–1.42**; 1.42 is the top of it. The page's orientation wording is ambiguous. No textbook table was retrieved |
| Doke, Donelan and Kuo 2005 | 0.41–2.10 W/kg, about f⁴, force rather than work | Numbers **CONFIRMED**; attribution **overstated** (section 2.5) |
| Margaria 1968 | 0.25 positive, −1.2 negative | **CONFIRMED at abstract level** via a library record; from steep-incline walking |
| Koch Esteves et al., Southampton | Fanning for 60 min did not raise energy expenditure; seven of ten fanned | **Numbers confirmed from search excerpts only; the inference is wrong.** Participants "freely used" the fan; the seven who fanned did so for a mean of 5 min 54 s (range 1–18 min) of the 60. The whole-hour null cannot bound the cost of fanning. "Of ten" and "35–37 °C" were not confirmed (excerpts say 37 °C). Full text returned 403 |
| Hand inertia | 1–2.5e-3 kg·m² | **Partly confirmed, secondary source**: 0.0010–0.0033 kg·m² in flexion–extension (section 3) |
| "Preferred rhythm follows resonance" (scilit link) | Limb or hand-held load at resonance; amplitude inverse to frequency | Identified as Hatsopoulos and Warren 1996, read only as a paraphrase. It is a **forearm-about-elbow** study with added masses and springs; joint stiffness adapted to springs but not to added mass. Not a wrist or hand-held-fan result |
| Vane over-reads pulsating flow (PMC6111782) | Rotor inertia over-reads the mean | **CONFIRMED** in kind: Ligęza 2018, a model and simulation study; size "several percent". Far too small to explain a 2–3× excess |

### 8.2 Software, ML and materials

| Source | Claim in the reports | Result |
|---|---|---|
| SU2 incompressible solver, moving grids | Has moving-grid code paths; regression suite has an incompressible pitching case | **CONFIRMED**, with limits. `CIncEulerSolver.cpp` sets grid velocities in the centred and upwind residuals when `dynamic_grid` is on, and has a geometric-conservation term. The regression case exists and is enabled; `unsteady/pitching_naca0015_rans_inc` is its directory, the test is `unst_inc_turb_naca0015_sa`. Its config: `SOLVER= INC_RANS`, `GRID_MOVEMENT= RIGID_MOTION`, `PITCHING_AMPL= (0 0 8.0)`, i.e. **±8° of a 2D aerofoil in a 41 m/s stream, run for one or two time steps**. It shows the code path runs. It is not evidence for ±40° in still air in 3D, as report 4 itself says. The force arithmetic with the motion Mach number was not traced |
| | Unsteady incompressible sliding-interface test commented out; FSI and Python-wrapper cases exist | **CONFIRMED** |
| FluidX3D | 55 bytes per cell, 19 million cells per GB; force and torque on the GPU; Smagorinsky–Lilly; limited macOS support | **CONFIRMED** |
| | Moving solids "by re-voxelizing each step" | **CORRECTED**: "periodically revoxelized, about every 1-10 LBM time steps" |
| | 16–18 billion cell updates per second on an A100 | **Only with FP16S memory compression** (16,013–18,448 MLUPs/s). At full FP32 it is 8.5–10 billion |
| | "Free for non-commercial use" | **CONFIRMED and narrower than that phrase.** Custom licence, not open source: use allowed for "public research, education or personal use"; no commercial use (including paid consulting); no military use; "You may not train AI models on the source code"; if results from an altered version are published, the altered source must be published too. Apple Silicon appears only as benchmark rows (M2 Ultra about 8,800 MLUPs/s) |
| preCICE perpendicular flap | 2D; explicit coupling converges at solid density 3000 kg/m³, only implicit at 1 kg/m³ | **CONFIRMED.** Fluid density is 1.0 kg/m³, so the two cases are density ratios of 3000:1 and 1:1. The remark is on the develop branch and the live site, and the tutorial says "this is not a rigorous study". The SU2 participant there is the compressible solver. For scale: a 40 g/m² leaf carrying 140 g/m² of added air mass is at a ratio below 1:1, harder than the tutorial's hard case |
| Li, Du and Martins 2022 | 192 variables: no improvement after 1,000 runs; 40 modes: adjoint-like after 600–800 | **CONFIRMED**, with two omissions: the adjoint baseline cost "about 500 CFD evaluations", so the modes were still not cheaper than the adjoint; and the 40 modes were extracted from already-optimised samples, not from a generic database |
| | Buffet model, more than 10⁵ simulations | **CONFIRMED** |
| | Shape databases of "1,600 to about 50,000 airfoils" used to learn modes | **Partly.** 1,600 (UIUC) is confirmed. The roughly 50,000 figure (50,621) is a training set for a generative model, not for mode extraction |
| | Plain co-kriging needs more samples when the low-fidelity model is poorly correlated | **Overstated.** One analytical test function (Currin), and the paper infers poor correlation *from* the sample count. Mikkola et al. 2022 does support the general point: "MFBO algorithms can lead to higher optimization costs than their vanilla BO counterparts, especially when the low-fidelity sources are poor approximations" (abstract) |
| Loh, Sotayo and Pei 2021 (report 3 cites "Loh & Pei") | PLA–textile–PLA peel 1.3, 0.4, 1.4 N/mm; fibre type matters more than structure | **CONFIRMED**, units N/mm (force over a 25 mm width; 33.5, 9.5, 33.8 N; six specimens each). Three fabrics, all open net or voile, fibre and structure not fully crossed. Report 3's caveat that an airtight fabric is the unfavourable case stands |
| Loeppky, Sacks and Welch 2009 | About 10 runs per dimension | **CONFIRMED**, for an *initial* design on "tractable" functions; "fairly poor prediction accuracy for d > 5" if sensitivity is spread evenly across inputs |
| arXiv 2103.01838 (cited by R3 and R4) | Thrust peaks near resonance, "efficiency somewhat above it" / "at a frequency ratio around 1.5" | **CONFIRMED, direction easy to misread.** f* is natural ÷ driving frequency: thrust peaks at f* ≈ 1, efficiency at f* ≈ 1.54, i.e. the plate's natural frequency should be about 1.5× the drive. Candidate H sits at 2.0–2.6× |
| arXiv 2310.10853 (servo thrust jig) | 1 kg load cell; servo could not reach full motion at 2 Hz and large amplitude; averages of order 10 g | First two **CONFIRMED** (a 9 g servo, in one section of a blimp paper). "Order 10 g" not verified |
| arXiv 2609.19130, 2612.15431, 2407.16032, 2311.16080 | IB-Flows, Immersa.jl, WaterLily.jl, XLB | **CONFIRMED** to match their descriptions |
| arXiv 2608.06561 (R2 §1.1) | Scaling laws for quiescent flapping "an open problem" | **Mismatch at abstract level**: the paper is on chordwise flexibility of heaving foils in still water; the abstract does not make that statement |
| arXiv 2604.23359 (R5 §2) | Removing inertial force by re-running without the wing or in vacuum | **Wrong identifier**: that paper is "Flapping Wings Amplify Pitch Stability: Insights from a Robotic Bird". The method itself is standard; the citation does not support it |

---

## 9. Contradictions between the reports

| # | Subject | Positions | Better supported |
|---|---|---|---|
| 1 | **Wrist offset** | 50 mm (R3; R5 loads; code `D_HANDLE_M`); 65 mm for tailed designs (R3); 70 mm (R2); 80 mm (R5 tip speed); "5–9 cm, to be measured" (R5 clamp); 31–110 mm implied (R4) | None is measured. 50 mm is the code constant and W1's basis. V1.1's 22 mm tail moves the pin away from the hand, so about 65–72 mm is the consistent figure for V1.1. Over 50 → 80 mm, I rises 39 % and aero work 56 %; ratios between fans barely move. Measure it once on the operator's grip |
| 2 | **Do the W0 wind readings rank anything?** | R3 headline 4: "the owner's own wind data already ranks the architectures", and its decision rule ranks by v² ÷ W_total from a hand-swung vane. R2: readings "cannot rank designs". R5: hand-swung vane cannot compare fans of different mass or stiffness. R1: "too thin to say more than" not better than the store fan | **R1, R2, R5.** What survives of R3's point: at wind readings nobody can rank, the store fan has one ninth of the mass. R3's own experiment 4 threshold (15 % in v², i.e. 7 % in v, 0.24 m/s) needs 17–37 runs per fan by R5's table and is invalid across fans of different mass. R3's experiments belong on the rig |
| 3 | **Sealing: a few percent or 20–25 %?** | R2: theory a few percent (1.6–1.8 % open area), measurement +20–25 %, unresolved. R1 (quoting the challenge review): no mechanism for more than 0.2–0.3 of the 0.8 m/s. R5: "probably real even at 2–4 runs". R4 lessons table and R3 headline treat 0.8 m/s as an established effect | **Unresolved; R1 and R2 state it correctly.** One or an unrecorded number of runs, tape that also locks the blades into one stiff sheet, seam width never measured. "Direction probably positive, size between about 3 % and 25 %" is all that can be said. R4's "largest measured effect so far" and R5's "probably real" should be downgraded |
| 4 | **What the store fan implies about "flat gives zero net wind"** | R4: the data "lean against" the CFD's central prediction; possibly "a third objective error". R5: the reading is unsigned near-field flow and cannot validate CFD thrust. R2: the readings measure the stroke | **Both halves are right, and neither states the key point.** Zero signed cycle-mean force for a flat fan in a symmetric stroke is a symmetry result; an unsigned vane reading cannot contradict it (R5 is right about the instrument). But every commercial fan is flat and works, which shows directly that signed net thrust is not what a user receives (R4 is right about the objective). So the flat-vs-curved test (R4's G1) tests whether curvature adds one-sided wind; it should not be framed as validating or refuting the CFD's flat prediction. Real strokes and flexible fans are also not symmetric |
| 5 | **Hybrid (C): good home for ML, or dominated?** | R3: dominated by B/F; the rigid part covers 6 % of ∫s³dA. R4: the hybrid or the thin shell is "where [the GPU-surrogate programme] fits". R1 quotes the earlier brainstorm calling the hybrid "really the V2 architecture" | **R3, for the split it analysed.** 6.3 % (work) or 10 % (force) at a 110 mm split is confirmed. R4's statement is conditional and never weighs authority. The disagreement narrows if the split moves out: 27–34 % at 160 mm. R4's other point is sound and independent: the stick *meridian* is a shape lever available to B and C in 5–8 parameters |
| 6 | **Is rigid CFD of a taut leaf valid for B?** | R3: "rigid CFD is not valid" (ribs at a few Hz). R4: practical reduction is a rigid pleated sheet on flexible sticks, "as A" | **R3**, at the stick sizes R3 specifies (first frequency about 3× drive, 25–45 mm tip deflection; section 4.3). R4's reduction needs sticks of about twice the thickness, and about 60–65 g |
| 7 | **Inertia vs air for the light fan** | R4: "still 2–3× aero". R2: "the same order". | **R2** (section 2.5). In work terms the air exceeds the store fan's own inertia |
| 8 | **Thickness of a "tuned" blade; rigidity of 2.5 mm** | R3: 0.4–1.2 mm spans 2.2–6.5 Hz. R4: 0.4–0.8 mm; 2.5 mm is 14 Hz | They agree with each other and are **both high by 1.55×** for the real outline (section 5) |
| 9 | **Time to make a stick-and-leaf fan** | R4: "about an hour". R3: about 3 h of printing plus 1–2 h of craft. R1: 1–3 person-days for a measured mock-up | **R3** has the itemised figure. R4's physical-in-the-loop count (20–40 builds) should be costed at 4–5 h each |
| 10 | **"About 90 % of the wind"** (R4) vs "not better than the store fan" (R1) vs "beat or equal" (R3) | 3.4 / 3.8 = 89 % only against the fully taped fan 00. Against fan 00 as assembled (3.0–3.2) the store fan read 6–13 % *higher* | R1's wording. None of it is resolved data |
| 11 | **Opening angle** | R2 uses 160°; R3, R4, R5 use 144°; W0 measured about 146° | 144–146°. Affects R2's leak fraction (1.6 % → 1.8 %) and inertia only slightly |
| 12 | **Hand inertia** | 1e-3 (R2); 1.5e-3 (R3); 1.5–2.5e-3 (R5) | Sourced range 1.0–3.3e-3; all inside it |
| 13 | **Which lever is shape?** | R2: rigid camber is the weakest lever (rank 7), "little net gain per effort". R4: outcome 1 keeps "full" ML on rigid shape, with the caveat that the gain "must be measured at G1" | Not a contradiction once R4's caveat is read. Neither has evidence; the flat-vs-curved test decides |
| 14 | **Campaign length** | R4: "best at run 377 of 751". V2 plan: 838 runs, 805 designs, 751 finite | 377 of 838 runs. Minor |

---

## 10. Claims to downgrade, and numbers that are wrong

### 10.1 Downgrade from fact to guess

| Claim | Where | Why |
|---|---|---|
| The stroke is ±40°, 2 Hz, about the wrist | All | Never measured; the only data disagree with it by 2–3× in tip speed. Every effort and wind number is conditional on it |
| "Effort is dominated by inertia" as a statement about *felt* effort | R2 §0, R3 §0, R4 §1, R5 §0 | A model result under no elastic recovery and a wrist-only stroke. Robust for peak torque on the 212 g fan; reverses under a tuned wrist spring. The cited biomechanics does not decide it |
| "Whole-body cost of ordinary fanning is below about 10 W" | R2 §6.1 | The study's participants fanned about 6 of 60 minutes |
| "Force in short bursts rather than mechanical work" | R2 §6.1, R5 §4 | The paper says it cannot separate the two |
| "People will swing a heavier fan slower" | R2 §6.1 | From a forearm study in which stiffness did not adapt to added mass in the way claimed; plausible, unverified for the wrist |
| "The vane is reading near-field back-and-forth sloshing" | R5 §0.2 | One of two explanations, and the weaker one for a 2–3× excess |
| "Air … cannot average more than the blade's peak speed" | R5 §0.1 | Not a bound near plate edges |
| "The 0.8 m/s tape effect is probably real" | R5 §1; R4 §5.1; R3 §0.4 | Section 6 |
| "The owner's own wind data already ranks the architectures" | R3 §0.4 | Contradiction 2 |
| "The flat fan must read zero" on the catch plate | R5 §3, §5a | Section 7 |
| Signed thrust 0.5–3 gf | R5 §3 | A guess, above what the project's own 2–7 % residual implies (0.1–1.75 gf) |
| Flexibility gives "1.3–2×" by hand in air | R2 §2.2, §7 | Labelled a guess there; the sources are water, free stream, two-dimensional, and normalised stiffness. Goon's abstract has no numbers |
| "Published evidence on hand fans specifically" for H | R3 §5 | One unread thesis abstract with no numbers; and H as dimensioned is not near resonance |
| SU2 incompressible as a "drop-in replacement" for the pitching run | R4 §2.1 | The only evidence is a ±8°, 2D, two-time-step regression case in a free stream. R4 flags this; the 2–5× speed-up is also an expectation |
| A GPU lattice-Boltzmann tier at "0.3–1 GPU-hour" per evaluation | R4 §2.2 | Built on the compressed-precision throughput figure and no test on thin moving plates; the licence also bars commercial use and AI training on the source |
| B "matches the construction of the two store fans" | R3 §5 | Not in stiffness at 44 g (section 4.3) |
| "A taut leaf can be run as a rigid pleated surface" | R1 §5, R4 §2.2 | Not at these stick sizes |
| Shallow camber gives a "10–30 %" directional bias | R2 §4 | No source; the 1.42 figure is the top of a range for a full hemisphere |
| Wrist stiffness 2 N·m/rad and the 2.3 Hz / 5 Hz resonances | R2 §6.2 | Labelled uncertain there. With the corrected I (6.4e-3 with the hand) the heavy-fan figure is 2.8 Hz, not 2.3 |
| Stepper "1.5–2 N·m available at the shaft" | R5 §2 | No torque–speed curve checked; the motor runs to 420 rpm |
| All person-day and print-time estimates | R1 §5, R3, R4 §6 | Stated as estimates; they disagree with each other by up to 4× (contradiction 9) |
| Every mass and inertia of a new candidate | R3 §2 | Arithmetic confirmed, but the stick, rib and guard sizes are assumed, the density is 6.5 % low for the repo's filament profile, and B needs about 50 % more mass for bamboo-like stiffness |

### 10.2 Numbers that are wrong

| Number | Where | Correct value |
|---|---|---|
| Peak aero torque "about 0.024 N·m" at C_D ≈ 2 | R4 §1 | 0.013 N·m about the pin; 0.031 N·m about a wrist 50 mm back |
| 24 g fan inertial torque "still 2–3× aero" | R4 §1 | 0.8–1.5× at C_D 2–4; same order |
| Upper inertia 8.5e-3 kg·m² and torque 0.94 N·m for the 212 g fan at 7 cm | R2 §6.2 | 6.8e-3 and 0.75 (2.6–6.8e-3 and 0.29–0.75 over the stated axis range) |
| Hand + 212 g fan resonates "near 2.3 Hz" at 2 N·m/rad | R2 §6.2 | 2.8 Hz with I = 6.4e-3; 2.3 Hz only with the overstated inertia |
| First bending frequencies 2.2–6.5 Hz for 0.4–1.2 mm; 13.6 Hz for 2.5 mm | R3 §1 | Right for a uniform strip; 1.4–4.2 Hz and 8.8 Hz for the blade outline (lower again with air and a printed modulus) |
| "About 14 Hz (7× the stroke frequency)"; tuned blade "0.4–0.8 mm" | R4 §1 | 8.8 Hz (4.4×); about 0.6–0.8 mm |
| 0.8 mm strip "deflects roughly 20 mm under the aero load" | R3 §1 | About 9 mm at C_D = 2 (18 mm at C_D = 4) |
| Blade widths for 6 and 8 blades: 12 → 102 mm, 12 → 77 mm | R3 §2 E | 2 × 220 × tan(12°) = 93.5 mm; tan(9°) → 69.7 mm. Areas and the 197 g / 100 g masses are about 8 % high. E is not shortlisted |
| n = 5 (Δ 0.4, σ 0.20); n = 2–3 (Δ 0.8) | R5 §1 | 6; 3 |
| Whole-cycle averaging error "up to ≈ 0.5 gf" | R5 §3 | Up to 1.0 gf |
| Gravity torque 0.33 N·m | R5 §2 | 0.30–0.31 N·m at the modelled centre of mass |
| 24 g fan inertia 6.2e-4 by mass-scaling | R5 §2 | About 4.3e-4 (estimate); conservative for sizing |
| Inertias of D (2.35 / 1.82) and the paddle (0.38) | R3 §2 | 2.50 / 1.98 and 0.42 in my model; within the report's own ±30 % |
| "Best at run 377 of 751" | R4 §5.1 | 377 of 838 runs |
| Hemisphere "near 1.42" | R2 §4 | The source gives 1.33–1.42 |
| "Seven of ten", "35–37 °C" | R2 §6.1 | Not confirmed; excerpts give seven who fanned, 37 °C |
| FluidX3D "about 16–18 billion cell updates per second on an A100", re-voxelizing "each step" | R4 §2.1 | 8.5–10 billion at full precision; 16–18 only with compressed storage. Re-voxelized every 1–10 steps |
| arXiv 2604.23359 as the source for inertial-force removal; arXiv 2608.06561 as the source for "scaling is an open problem" | R5 §2; R2 §1.1 | Wrong identifier; abstract does not say it |
| "Loh & Pei" | R3 §7.2 | Loh, Sotayo and Pei |
| Blade length 220 mm as the swung radius | All | W0 measured 23.5 cm pivot to tip on fan 00. Not necessarily an error (220 mm is the design radius); it needs reconciling |

### 10.3 Checked and found right (not repeated above)

Report 1: 9× and 1.7× mass ratios, party fan 1.5× longer, 838 × 2.8 h ≈ 2,300 h, hub 30 mm, ≥ 2.2 g and
≥ 11 % per blade, and the quoted figures from the V2 plan, W0 and W1 that I spot-checked. Report 2:
dimensionless numbers, 12 % and 64 %, 0.24 W, the reactive-power table apart from its upper column.
Report 3: all masses, the inertial work model and its match to the repo, S₃, the 6 % and 0.8 % shares,
bed chords, strain and stress checks, score totals. Report 4: added air mass 9 g, Reynolds number, the
9× spread between architectures (I get 11× for B). Report 5: the loads table, linkage, flywheel, phase
leak, metabolic arithmetic, 1.2 N·m/rad.

---

## 11. Not verified

- OpenFOAM overset, XLB moving-boundary support, Ptera Software, the DrivAerNet and AirfRANS sample
  counts, and the experimental-optimization papers in report 4 were not re-checked.
- Report 1's reconstruction of the decision history; I spot-checked numbers, not the narrative or the
  line counts.
- Any source the reports mark as "search excerpt only" and that is not listed in section 8.
- Report 3's fabric areal masses, commercial fan masses and print times.
- Report 4's cost-per-evaluation estimates.
- PLA modulus and strength, bamboo properties, foam-board mass, forearm inertia and stepper torque at
  speed are from memory and marked so.
- My beam model is one-dimensional and quasi-static apart from the first frequency; plate effects,
  pleat stiffening and the real hollow blade are outside it.
