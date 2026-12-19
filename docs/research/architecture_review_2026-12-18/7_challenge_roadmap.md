# Architecture review 2026-12-18 — 7. Challenge to the draft roadmap and staging

Adversarial review of the draft position (gated loops G0–G5, rig first, V1.1 as objective check,
ML-vs-lightness decided after G2). Inputs: reports 1–5 in this folder, `docs/V2_plan.md`,
`docs/phase_logs/v2_w0_ground_truth.md`, ADR-0011, ADR-0012, `docs/audit_2026-08_toolchain_and_approach.md`,
ADR-0004, `docs/research/seam_options_2026-11-29/3_challenge.md`, the git log, and three web searches.

Labels: **[calc]** my arithmetic, inputs stated. **[sourced]** a repo file or URL. **[T]** training
knowledge, not verified this session. **[judgement]** my opinion. I ran no experiment and no code from
the repo. Nothing here is a decision.

---

## 0. Verdict in brief

| Draft point | Verdict |
|---|---|
| 1. Gated loops, ML fan as the main deliverable | **Survives in kind, fails in form.** Validation before optimization is right. The linear G0→G5 chain is not: it puts simulator validation in front of all ML, its thresholds are not measurable or not meaningful as written, G2's result on the stated metric is largely known in advance, and the realistic calendar is two to three times the sum of the stated gate durations. |
| 2. Rig before everything | **Does not survive as stated.** A zero-cost stroke capture and four bench tests come before the rig, because they set what the rig must do. The rig is needed to rank designs inside one architecture, not to choose between architectures. As specified (fixed stroke, rigid clamp, signed thrust on a plate) it can produce a third wrong-objective error. |
| 3. Print V1.1 as objective check, not as V2 reference | **Half survives.** Dropping the "reference fan" framing is right. But V1.1 is not needed for the objective check: flipping the existing fan 00 on the rig answers it with twice the signal and a better control. Print the curved V1.1 for the tail and strip tests; hold the flat one. |
| 4. Purpose decided after G2 | **Does not survive.** G2 cannot inform that choice, because its outcome on wind per effort is mostly fixed by mass, and "richness of the ML problem" is not something G2 measures. The owner should write the decision rule before G2. One weekend of tests, not G2, supplies the only missing fact. |

The largest single finding: **the draft inherits an objective (signed cycle-mean thrust) that may not be
the quantity that cools a face, and the proposed rig is built to measure exactly that objective.** See §3.

---

## 1. Attack on the staging

### 1.1 Calendar time [calc + judgement]

Sum of the gate durations as written in report 4 §5.3: G0 1–2 weeks, G1 about 1–2, G2 2–4, G3 3–5,
G5 1–2. That reads as roughly 10 weeks to the start of the ML campaign. It leaves out work that the
same reports list elsewhere as prerequisites.

Person-days (pd), taken from the reports' own estimates (report 1 §5, report 4 §6.2, report 5 §2, §6):

| Item | Rigid or thin-shell route | Leaf route (physical optimization) |
|---|---|---|
| G0: hand protocol, rig, torque arm, analysis code with tests | 9–15 | 9–15 |
| G1: two prints, 22 glued strips, measurement | 2–3 | (not needed) |
| G1 "rough size" comparison needs thrust in newtons: CFD rebuild (plan W2) | 5–10 | — |
| G2: four baselines, strip model, calibration | 8–12 | 8–12 |
| New geometry front end and codec | 6–10 | 5–10 (sticks, leaf pattern, jig) |
| Whole-fan run, flex check (or two-way coupling for tuned flex) | 15–25 (35–50 for tuned flex) | — |
| G3: 5–8 printed designs, assembled and measured | 6–12 | — |
| Multi-source model, campaign, printed checkpoints | 15–25 | 4 + 20–40 builds × 0.6 = 16–28 |
| G5 | 3–5 | 3–5 |
| **Total** | **about 70–115** (90–140 for tuned flex) | **about 40–70** |

Cadence. The repo has commits on 32 distinct days in the 31 weeks from 2026-05-13 to 2026-12-18, with
two commit days in September and none in June or October [calc from `git log`]. Commit days undercount
working days, so I assume 1.5–3 effective days per week [judgement].

- Rigid route: 70–115 pd at 1.5–3 pd/week is 23–77 weeks. Central estimate **10–12 months to G5**,
  with the ML campaign starting **5–8 months** from now.
- Leaf route: 13–47 weeks. Central estimate **about 6 months**, with the first optimizer-chosen build
  possible in 2–3 months.

So "months before any ML" is true for the simulation-driven form. The draft should say so plainly.

### 1.2 Is it over-engineered? Is straight-to-ML faster?

Two different things are called "straight to ML".

**(a) A simulation campaign now, with printed checkpoints.** It skips G0–G2 (about 20–30 pd) but still
needs the CFD rebuild and whole-fan work (20–35 pd) before the first useful run, so it starts in 2–4
months, not now. Its risk: the objective is wrong. Evidence against the objective, all [sourced] from
the repo: a flat 24 g fan reads the same as the optimized fan; the August audit found the unsigned speed
"~equal across designs"; report 2 ranks rigid camber the weakest lever. I put the chance that signed
rigid thrust is not the quantity that matters at one half or more [judgement]. Expected loss is then
half of a campaign (15–25 pd and several weeks of compute), about what the skipped gates cost. It is
**not faster in expectation and it repeats the known failure**. Conceded to the draft.

**(b) Physical-experiment-in-the-loop optimization now, on a light architecture.** A Gaussian-process
optimizer over 3–6 parameters where each evaluation is a printed article measured in hand. The optimizer
core already exists (`bo/backbone.py`, report 1 §5). It needs a known noise level and nothing else: no
simulator, so no G1 and no G3. It can start in 3–5 weeks. **The draft does not answer this option.** Its
linear chain makes G1 and G3 gates for all ML, when they are gates only for simulation-driven ML. This
is the strongest honest form of "jump straight to ML", and it is no riskier than the draft, because every
evaluation is the real object.

Correction: run two tracks. Track P (physical optimization) starts as soon as noise is known. Track S
(simulator) proceeds beside it and is validated on Track P's builds, which costs no extra prints (§7).

Rig building as procrastination: a real risk, and the project's record supports the worry (report 1 §6:
every pivot before November was more modelling). The rig is small (75–100 USD, two to four weekends),
but the torque arm is not worth building yet (§1.4), and nothing about architecture choice should wait
for the rig (§2).

### 1.3 Thresholds against the instruments [calc]

**Signed thrust signal.** Report 5 guesses 0.5–3 gf. The project's own numbers give a wider and lower
range. Peak whole-fan normal force at the nominal stroke is 10–25 gf (report 5 §2). The signed mean was
14.5 % of the peak in the N1 run (rib dish +1.38e11 against a peak of 9.5e11, ADR-0004) and "a ~2–7 %
residual" of the oscillation in the August audit. So signed thrust is about 2–15 % of 10–25 gf =
**0.2–3.6 gf, central about 0.9 gf**. These ratios are for one isolated rigid blade pitching about the
pin; the whole flexing fan is unknown.

**"Repeatable to about 5 %" on thrust.** 5 % of 0.2–3 gf is 0.01–0.15 gf, or 1–15 counts on a 0.01 g
scale. The floor is not the scale. Force of a room draught on the 0.36 m² plate (½ρv²A, drag
coefficient 1):

| Draught | Force on the plate |
|---|---|
| 5 cm/s | 0.055 gf |
| 10 cm/s | 0.22 gf |
| 20 cm/s | 0.88 gf |

Still indoor air is typically 5–15 cm/s and a person standing nearby adds a thermal plume [T]. On/off
differencing over ten cycles helps only for the part that changes faster than a cycle. A realistic
floor is 0.03–0.1 gf per 20-minute measurement [judgement]. Then 5 % is reachable only if the signal is
above about 0.6–2 gf. **At the central 0.9 gf the gate is marginal; at the low end it cannot pass.**
The threshold should be an absolute noise floor including remounting (for example 1σ ≤ 0.05 gf), and
every later gate should be stated as effect ÷ σ, not as a percentage.

Other measurement problems in the catch-plate procedure:

- **Phase-locked sampling.** Filming the display at 1 frame/s while the load pulses at exactly 2 Hz
  samples the same phase every frame. Any ripple the scale's filter lets through becomes a constant
  bias, not noise. Log at a rate that is not a multiple or sub-multiple of 2 Hz, or average video at
  30 frames/s [calc].
- **The plate is in the near field.** With the axis 5 cm behind the pin the tip is at 0.27 m and moves
  0.27·sin 40° = 0.174 m toward the plate. Clearance at the bottom of the stroke is 300 − 174 =
  126 mm, about half a blade length, not "one blade length" [calc]. A body oscillating near a wall puts
  a mean second-order force on it even when the body is symmetric [T]. So report 5's control "the flat
  fan must read zero in both orientations" can fail for a legitimate reason, and only the flip
  difference means anything.
- **A flat fan need not read zero on a plate at all** (§3.2). The plate measures momentum arriving on
  one side, not the net force on the fan.
- A 60 × 60 cm foam board on a pocket scale is an off-centre, high-windage load on a 10 cm pan; corner
  loading error and auto-zero tracking need checking before any number is trusted [judgement].

A cheap way to lift the signal: thrust goes as (f·θ₀)², so running the rig at 3 Hz gives 2.25× the
thrust, and thrust ÷ (f·θ₀)² staying constant across two strokes is a built-in sanity check [calc].

**"Repeatable to about 5 %" on effort.** For the 212 g fan, mean |τω| is 1.7 W and is 90 % or more
inertial (report 5 §2). Repeating that to 5 % is trivially easy and proves only that the fan's mass did
not change. The aerodynamic part is the hard part:

- Phase leak: inertial power 2.7 W × sin δ. An HX711 at 80 samples/s lags at least 12.5 ms, which is
  9° at 2 Hz, so 0.42 W of false power, against 0.07–0.17 W of real aerodynamic power [calc].
- Dummy subtraction leaves 0.42 W × (inertia mismatch). A 5 % mismatch leaves 0.021 W, which is
  12–30 % of the aerodynamic power. Reaching 5 % of the aerodynamic term needs the dummy's inertia
  matched to 1–2 %, and the dummy's own drag and the fan's flex also enter [calc].
- So aerodynamic power is measurable to about ±20–30 %, not 5 % [judgement].

That is acceptable, because the pendulum test (report 3 §6, 30 minutes, no cost) gives inertia to a few
percent, the hand term is a constant, and aerodynamic work is 0.06–0.11 J of a 0.24–0.62 J total
(report 3 §1). A ±25 % error on the aerodynamic part is ±3–9 % on the total. **The torque arm buys
little before G4 and should be deferred.**

**Hand protocol.** Two readings of fan 00 gave σ ≈ 0.18 m/s on 3.2 m/s, a per-run spread of 5.6 %
(report 5 §1, one degree of freedom). By that figure "repeatable to about 5 %" is nearly met today
without any protocol. The threshold tests precision. The known problem is validity: the stroke changes
with the fan. A gate that can be passed while the real defect remains is not a gate.

### 1.4 Which gate fails or is fudged [judgement]

1. **G3 is the most likely to be fudged.** Three reasons.
   - Statistics [calc]. With n = 5 designs, a Spearman coefficient of 0.8 or more arises by chance with
     probability 0.067 (8 of 120 orderings). With n = 8 the chance is 0.011, but the 95 % interval
     around an observed 0.8 is about 0.19 to 0.96. The gate cannot tell a good ranker from a poor one.
   - Design spread. "Deliberately spread" designs (flat, cup, reversed cup) give a high rank
     correlation to any simulator that gets the sign right. The campaign works among designs that differ
     by 5–15 % (00 and 02 are 5 % apart; coarse-vs-fine is about 15 %, `V2_plan.md` §1). G3 as written
     tests the easy contrast and licenses the hard one.
   - Position. It comes after months of simulator work. At a measured 0.6 the pressure to proceed "with
     a discrepancy model" will be strong, and the draft gives G3 no failure branch.
2. **G1 is the most likely to pass without meaning anything.** "Rough size" cannot be checked while the
   simulated value has no physical units and models one blade about the pin (`V2_plan.md` gaps 2–4).
   Until the CFD rebuild, G1 is a one-bit sign test. And a correct sign does not show the objective is
   the right one (§3.2).
3. **G2's strip-model criterion is not a test.** Three fitted coefficients on four or five baselines,
   judged to 20–30 %, will pass by construction. It needs held-out points (§7).
4. **G5 may be unreachable for a rigid architecture, which invites redefinition at the end.** Total
   effort per cycle (report 3 §2): thin rigid shell 0.34–0.38 J, leaf fan 0.24 J. A rigid fan must
   deliver 1.4–1.6× the wind of the store fan just to tie on wind per effort [calc]. Report 2 puts the
   whole rigid-shape lever at ±10–30 %. "Beats the store fan" and "beats its own baseline" are
   different success tests; the draft's G5 requires both and should be split before work starts.

### 1.5 "Wind per unit effort" is not a well-posed gate metric

- A ratio is maximized by a small fan moved slowly: thrust per aerodynamic watt goes as 1/tip speed
  (report 2 §1.2). The usable forms are "most cooling at a fixed comfortable effort" or "least effort
  at a required cooling".
- With the hand's inertia included, effort saturates below 40–60 g (reports 2 and 3). Past that point
  the denominator is nearly constant and the problem reduces to cooling at a given stroke subject to
  an inertia cap. That is simpler than the draft's formulation and removes most of the need to measure
  effort finely.
- Comparing fans at one fixed stroke is not comparing them at equal effort. Each fan needs two or three
  stroke intensities so the comparison can be made at equal total effort, hand included.

---

## 2. Attack on "rig before everything"

### 2.1 The supporting claim is itself unmeasured

The draft says the hand readings "exceed the nominal tip speed and probably measure the swing, not the
fan". That is an inference in reports 2 and 5, not a measurement.

- Report 5 §0: "Air a few cm from the blade cannot average more than the blade's peak speed." Not
  generally true. Flow around a plate edge and in the shed vortices runs faster than the plate [T]. A
  reading above tip speed does not by itself prove a larger stroke.
- The other explanation is that the real stroke is not ±40° at 2 Hz. Then a rig programmed to ±40° at
  2 Hz reproduces the simulation's stroke, not the user's.
- A 240 frames/s phone video (report 5 §1) settles which, in ten minutes. A breath through the back of
  the vane settles whether it is signed, in one minute.

The rig's specification (stroke, axis position, sensor position) depends on those answers. So the first
action is the capture, not the build. Report 5's own staged plan says this (Stage 0); the draft's
"rig before everything" overstates it.

### 2.2 What needs the rig and what does not [judgement]

- **Choosing between architectures: no.** The differences are large: inertia differs 9×, hand readings
  by 0.4–0.8 m/s. Report 5's power table says 0.4 m/s resolves in 4–10 hand runs per fan. The stroke
  adapting to the fan is not a confound here; it is the use condition, provided it is recorded.
- **Ranking designs inside one architecture: yes.** Effects of 10–20 % need a fixed stroke and a force
  reading.

So the rig is built in parallel with the architecture baselines and is needed before any optimization
loop, not before any conclusion.

### 2.3 Does a motor and clamp represent a hand?

Not in four respects, each of which can reverse a ranking.

1. **Stroke adaptation.** People move a hand-held load near the resonance of the limb plus load, and
   amplitude falls as preferred frequency rises [sourced: report 2 §6.1]. A fixed stroke gives rigid
   fans of equal area equal wind and charges only inertia. A person given a lighter fan swings it
   faster and gets more wind. The fixed-stroke rig undercounts the benefit of low mass.
2. **Tuned flexibility is a frequency effect.** A blade tuned to the rig's 2.0 Hz is detuned at the
   2.6 Hz a person may choose (report 4 §2.2). A single-frequency rig will pick resonant designs that
   fail in hand.
3. **Grip compliance.** A clamp is a fixed boundary; a hand and wrist are a soft one (order 1–2 N·m/rad,
   uncertain, report 2 §6.2). The first bending frequency of a thin blade depends on the boundary. A
   flexible fan can be a different dynamic object on the rig and in the hand.
4. **Comfort and grip.** The two findings that most changed this project (palm pain, awkward hub) are
   invisible to any rig.

### 2.4 Could the rig optimize the wrong thing? Yes.

The rig as specified measures signed mean normal thrust at one stroke with a rigid grip. That is the
simulation's objective made physical. If that objective is wrong, the rig confirms the simulation and
both are wrong together. Agreement between two instruments that share an assumption is not validation.
§3 gives the physical reason to doubt the assumption.

---

## 3. Is cycle-mean thrust the right quantity for wind felt on the face?

### 3.1 What cools a face [sourced + T]

- Convective heat loss from skin rises with air **speed**, roughly as speed to the power 0.5–0.6 [T; a
  search found one fit of the form 8.6·V^0.5 and segment regressions by de Dear and Arens, but I did
  not confirm a specific formula]. It depends on magnitude, not sign.
- For individual body segments "wind direction had little effect" on the convective coefficient
  [sourced, search summary: https://escholarship.org/uc/item/9hn3s947].
- Higher turbulence intensity is associated with stronger convective cooling [sourced, search summary:
  https://mdpi.com/2075-5309/15/16/2871]. Fluctuating air with little mean flow still cools.

So the quantity closest to the benefit is the time average of |v|^0.6 over a face-sized patch at the
face position, plus the matching evaporative term. Signed mean force on the fan is a different quantity.

### 3.2 Why signed thrust can miss it [judgement, with T support]

- A flat symmetric fan has zero mean force by symmetry. It still throws puffs of air to both sides
  each cycle. The two sides cancel in the force on the fan. A person on one side receives one side.
  This is how a synthetic jet works: zero net mass flow, non-zero momentum outward [T].
- So `J_fan` measures the **difference** between the two sides. What reaches the user is closer to the
  one-sided part: (symmetric part) + ½ (asymmetric part).
- The repo already contains the hint. The August audit found unsigned speed "~equal across designs"
  and chose the signed mean because it discriminates. A metric that discriminates is not thereby the
  metric that matters. If the symmetric part is several times the asymmetric part, 838 runs tuned a
  minor term, and a flat store fan matching fan 00 is what one would expect.
- Mean flow from oscillating cantilever fans leaves **beyond the tip**, in line with the blade, as a
  "Y-shape pseudo-jet" formed by tip vortices [sourced, search summaries:
  https://www.nokia.com/bell-labs/publications-and-media/publications/visualization-of-three-dimensional-structures-shed-by-an-oscillating-beam ,
  https://escholarship.org/uc/item/0q81v4dm]. Shinde and Arakeri's pitching foil in still water also
  jets off the trailing edge (report 2 §2.1). If a hand fan behaves the same way, part of its mean wind
  leaves along the blade, not along the fan normal where `J_fan` and the catch plate look. Where the
  user's face is relative to that jet has not been recorded.

Consequences for the draft's G1:

- On a catch plate, the mean of the two orientations is the symmetric part and half the difference is
  the asymmetric part. **G1 must report both.** "Sign and rough size of the curved-vs-flat difference"
  can pass while the difference is a small fraction of what arrives.
- The objective is supported only if the asymmetric part is a large fraction of the one-sided total
  (I would require one third or more [judgement]) **and** a cooling-rate reading at the face position
  moves with it.

### 3.3 What the rig must include to avoid a third wrong-objective error

1. **A human anchor, first and repeated.** Five or six deliberately different fans (store fan, party
   fan, fan 00 taped, the store fan ballasted to fan 00's inertia, two sheet-stock sectors). The owner,
   and if possible one or two other people, rate each for cooling felt and exertion over 60 s at a
   self-chosen stroke, readout hidden. **Any rig metric must reproduce that ranking before it is used
   to rank anything else**, and the check is rerun whenever the metric changes.
2. **A cooling-rate sensor at the face position.** A small heated element at constant power with a
   thermistor (a few dollars) reads convective cooling directly, unsigned, as skin does. The August
   audit rejected a thermal sensor because it did not match the simulated objective. That reasoning
   runs the wrong way: the instrument should match the benefit, and the objective should match the
   instrument.
3. **A flow-direction survey before fixing any sensor position.** Tufts or smoke around the swinging
   fan, including beyond the tip (the Nagano study in report 2 used 400 flags).
4. **Recorded human strokes.** Frequency, amplitude, pivot location and fan-to-face geometry from
   video, per fan class. The rig replays them and also sweeps 1.5–3.5 Hz. A design counts as better
   only if it is better across the range a person uses.
5. **A compliant grip option.** A clamp on a torsion spring or foam of adjustable stiffness, set so the
   tip lag on the rig matches high-speed video of the same fan in hand.
6. **Equal-effort comparison with hand inertia included**, from two or three stroke intensities per
   fan; not a ratio at one stroke.
7. **Noise controls.** Flip protocol; a remount between every repeat; one design printed and assembled
   twice to measure build-to-build spread. For glued leaf fans, where hand craft is "the main quality
   variable" (report 3 §2 B), this spread may be the binding limit.
8. **Comfort measured off the rig**: time to discomfort at a paced stroke and where the base presses
   (already listed in the W0 log §5).

---

## 4. Attack on point 3 (print V1.1)

- **The 16 hours are not the cost.** The printer runs unattended. The real cost is about a day of
  hands (24 blades, 22 glued strips with each fan held at 144°) and about 420 g of filament for the pair [calc from
  `print_guide.md` §1b masses].
- **The real cost is the framing**, and there the draft is right. ADR-0011 is still "Proposed". Its
  consequence "every V2 simulation uses the V1.1 base geometry" would tie V2 to the architecture under
  review. It should stay unaccepted.
- **V1.1 is not needed for G1.** Put the existing fan 00, seams taped, on the rig cupped side toward
  the plate, then away. Half the difference is the shape's thrust. Compared with printing a flat twin:
  - the signal contrast is doubled (+T against −T, not +T against 0);
  - mass, flex, seams and assembly state are identical, because it is the same object. Report 5 §5
    itself warns that assembly state moved the hand reading by 25 %, which is larger than the shape
    effect being sought;
  - the null is any flat object flipped (a store fan, a foam-board sector).
  The tail is irrelevant on a rig, where a clamp holds the fan.
- **What V1.1 uniquely gives:** the tail comfort test and the strip as stop and seal (ADR-0009, 0010,
  0012). Both need only the curved fan. The flat V1.1 is needed only for the blinded hand comparison
  of curved against flat, which is the never-run V1 success test and the one human-aligned check of
  the shape.
- Note also that the tail moves the hand down the fan and raises inertial effort by about 19 %
  (report 3 §2 A). V1.1 is a comfort fix, not a better reference.

**Corrected:** start the curved V1.1 print now, in the background, for the tail and strip tests. Run G1
as a flip test on fan 00. Print the flat V1.1 only if the flip test shows a shape signal above the noise
floor, and then use the pair for the blinded hand test.

Counter-argument I accept in part: the flat print is cheap, and a hand test could show a difference
the plate misses. If the owner wants the V1 success criterion closed for its own sake, printing both
costs one more unattended run.

---

## 5. Attack on point 4 (decide the purpose after G2)

### 5.1 Why deferral is a dodge

- **G2's result on the stated metric is largely known.** Total effort: patched rigid 0.62 J, thin rigid
  or tuned-flex 0.33–0.38 J, leaf 0.24 J (report 3 §2). To tie the leaf on wind per effort the patched
  rigid fan needs 2.6× the wind and the thin variants 1.4–1.6× [calc]. The owner's own readings have
  the leaf fan level with the rigid fan on wind. Only tuned flex has any published basis for a gain
  that size (1.3–2× by report 2's low-confidence guess).
- **G2 does not measure the other side of the trade.** How rich an ML problem each architecture
  supports is a matter of simulation validity and cost, already laid out in report 4 §2.2 and §7.
- So after G2 the owner will face the same question with the same information, having spent 2–4 weeks.
  That is a deferral with a time-box on it.
- An unstated purpose is also what let earlier decisions drift. Report 1 §4: rigid blades were chosen
  for modelling convenience, and no document ever chose between "the best hand fan" and "a printed
  rigid-blade fan, optimized".

### 5.2 Strongest argument for deciding first

The purpose sets which baselines to build, what G5 means and whether Track S exists at all. If the
purpose is "learn and demonstrate simulation-driven ML optimization", the rational test bed is the
object the simulator can be trusted on and that prints fastest. That is a one-piece rigid thin-shell
paddle (2–4 h, unrestricted 3D shape, rigid CFD valid, report 3 §2 I′), not a folding fan of any kind.
If the purpose is "the best folding fan I can make", the leaf family leads and the ML is small. These
lead to different first months. Deciding costs nothing and no experiment in G2 changes the options.

### 5.3 Strongest argument for deciding later

The size of the trade is unknown and could be small. If tuned-flex blades come within about 1.2× of the
leaf on cooling per effort, the owner gets a rich design space (stiffness map, planform, meridian) at
little cost in the product, and the conflict mostly disappears. If plate stiffness has no measurable
effect, tuned flex is dead and the conflict is stark. Choosing before knowing which world this is
risks giving up something for nothing.

### 5.4 Corrected position

- The one fact that matters for 5.3 comes from report 3 §6 experiment 3 (four sheet-stock sectors of
  different stiffness, 1–2 hours, no printing) and experiment 2 (ballast test, 30 minutes). That is a
  weekend, not G2.
- **Before G2 the owner writes the decision rule, not the decision**: the exchange rate. For example:
  "I accept up to X % less cooling per effort than the best light baseline in return for a
  simulation-driven campaign", and "success is beating my own baseline by Y %" or "beating the store
  fan". Then G2 applies a rule instead of opening a discussion.
- A third answer should be on the table: **two deliverables**. A light folding fan tuned by a small
  physical optimization (the product), and a simulation-driven ML study on a rigid test article where
  the simulator is valid (the learning goal), with a later attempt to carry the result into the fan.
  Forcing one object to serve both goals is what produced a 212 g fan.

---

## 6. Momentum and scope

### 6.1 Is this review another pivot dressed up? [judgement]

Partly, yes.

- Report 1 §6 lists fourteen pivots. Its own finding: before November each was triggered by reasoning
  about a model. This review is five reports, about 150 kB, and **no new measurement**. Its central
  numbers are estimates: the hand's inertia is unsourced (report 3 §0), the drag coefficient spans
  2–6, the claim that the vane reads "sloshing" is untested, the nearest prior art (the MIT thesis) was
  read as an abstract, and report 2 rates its own confidence "medium-low".
- The three bench tests in report 3 §6 (pendulum, ballast, stiffness sweep) total two to three hours.
  They would have taken less time than commissioning and reading the reports.
- What is different this time: the trigger was a measurement, and the review recommends measurements.
  It becomes a real change only if the next artefact is data and not a sixth document or a new ADR.

### 6.2 What would stop a fifth

The pattern is: the model omitted something, and this was found late, by reasoning, after spending the
budget. Gates on documents do not stop that. Four rules do [judgement]:

1. **No roadmap, plan or ADR change without a new measurement since the last one.**
2. **Predictions written before every test**: the expected number, and what each outcome changes.
3. **A standing physical control set** (store fan, fan 00, one flat sheet) measured in every session,
   so drift in the method is visible.
4. **A cadence rule: the current best design exists as a printed, hand-tested object no more than two
   weeks or 50 simulation runs behind the optimizer.** This one matters most. Seams, grip, stop and
   mass were found by holding the object, not by passing a gate.

Also: keep a written list of physics left out of the current model, each with a size estimate, and a
physical test for any item estimated at 10 % or more.

### 6.3 Minimum gate set

| Gate | Protects against | Draft gates it replaces |
|---|---|---|
| **M1 Outcome validity**: the instrument's metric reproduces a human ranking of deliberately different fans | A third wrong objective | G0, the missing half of G1 |
| **M2 Contrast validity**: before any campaign, the evaluator (simulator or strip model) predicts held-out physical results for the specific differences being optimized, judged against the measured build-to-build spread | Optimizing simulator error | G1 (sign), G3 |
| **M3 Cadence**: rule 4 above, during every campaign | Late discovery of omitted physics | G4 checkpoints |
| Time-box on the architecture choice, with the decision rule written in advance | Drift, a second V1 | G2 |
| Ship test written now | Redefinition at the end | G5 |

G2's strip-model fit and G3's fixed Spearman threshold are dropped as pass/fail items. The simulator's
measured correlation with the builds sets how much weight it gets in a multi-source model (report 4
§3.3 already describes this form). A weight is harder to fudge than a threshold, and a poor simulator
is down-weighted instead of blocking the project.

---

## 7. Alternative roadmap

Durations assume 1.5–3 effective days per week. Costs are parts and filament only. Colab cost is not
estimated here; I found no figure in the repo.

| Stage | Do | Duration | Cost | Kill or branch criteria |
|---|---|---|---|---|
| **S0 Facts** | 240 frames/s video of the natural stroke with fan 00 and both store fans (frequency, amplitude, pivot, fan-to-face geometry). Vane reversal test. Pendulum inertia of the three fans. Ballast test. Four-sector stiffness sweep. Tuft or smoke survey. Ten repeats of fan 00, then taped against untaped in randomized blocks. Human ratings of all of these. The owner fetches the MIT thesis through a browser. Curved V1.1 printing in the background | 1–2 weeks | 0–15 USD | Stroke differs from ±40°, 2 Hz by more than 25 % in f·θ₀, or the pivot is the forearm: respecify the stroke before any rig or simulation. Ballast makes no difference to wind or rated exertion: the mass argument weakens and rigid stays alive. Stiffness sweep flat within 2σ: drop tuned flex. Hand spread above 15 % even with stops and metronome: the rig moves ahead of the baselines (the draft's order) |
| **S1 Purpose rule** | Owner writes the exchange rate, the success test, and whether there are one or two deliverables (§5.4) | 1 hour | 0 | None; the following stages do not start without it |
| **S2 Baselines and rig, in parallel** | Glued leaf on printed sticks, tapered flex blades, frame-and-film paddle, fan 00 taped; measured by the hand protocol with the cooling sensor, at equal effort. Rig built meanwhile (stepper, encoder, plate, cooling sensor, compliant clamp; no torque arm). When ready: flip test on fan 00, reporting symmetric and asymmetric parts; rig-against-human ranking (M1). Strip model fitted on three baselines and tested on the ballast and sheet-stock variants | 4–6 weeks, hard stop | 100–150 USD | Architecture chosen by the S1 rule. Rig cannot reach 1σ ≤ 0.05 gf, or its ranking disagrees with the human ranking: change the metric (cooling sensor as primary). Two further weekends without agreement: drop the rig, continue on the hand protocol, and limit ML to Track P. Flip test shows the asymmetric part below one third of the one-sided total: signed thrust is retired as an objective |
| **S3 Track P: physical optimization** | Gaussian-process optimization over 3–6 parameters of the chosen architecture, on the fastest article that carries the lever (a sector or paddle where valid, with one check that results transfer to the folding fan). 20–30 builds, three of them duplicates | 6–10 weeks | 50–80 USD | After 12 builds, no parameter effect above twice the build-to-build spread: the architecture has no optimizable lever at this resolution. Ship the baseline, or move to the rigid test article if S1 allows |
| **S3′ Track S: simulator (only if S1 asks for it)** | Rebuilt run in physical units, whole sealed body, an output matching the validated metric. Scored on Track P's builds as they arrive (M2) | 6 weeks, hard stop, beside S3 | compute | With 12 or more builds, rank correlation whose lower 95 % bound is under 0.5: the simulator stays out of the optimizer. It is not retried without a new physical finding |
| **S4 Simulation-driven campaign (conditional)** | Multi-source optimization in 8–20 dimensions, simulator weighted by its measured correlation, printed checkpoint every two weeks or 50 runs (M3). Field surrogates only if a minutes-per-run solver has passed M2 | 6–12 weeks | compute + 30–50 USD | Two consecutive checkpoints where the print contradicts the predicted gain: stop the campaign |
| **S5 Ship** | The S1 success test: hidden-readout human comparison and rig, against the baseline and the store fan; fold and comfort checks | 1–2 weeks | — | — |

Totals [judgement]: first optimizer-chosen build in about 2–3 months; a physically optimized fan in
4–6 months; the simulation-driven version 3–6 months after that if Track S earns its place. Parts and
filament about 150–250 USD.

Differences from the draft:

- A facts stage before the rig, with branch criteria that can change the rig's specification.
- The purpose rule before the bake-off.
- ML starts on physical experiments and does not wait for simulator validation.
- Simulator validation reuses builds that exist anyway and produces a weight, not a pass.
- The objective check is a flip test on an existing fan and reports the symmetric part.
- A human ranking is the top-level reference at every stage.

---

## 8. What I concede to the draft

- Validation before optimization is correct, and a simulation campaign started now would repeat V1
  (§1.2a).
- The existing wind data cannot rank designs. Stroke control is necessary for within-architecture work.
- The stepper rig with a separate catch plate is a sound and cheap design for fixed-stroke force
  measurement. My objection is to what it is asked to prove and to its place in the order.
- ADR-0011's "reference fan" framing is premature.
- The amount of ML does depend on the architecture.
- A time-box on the architecture stage is necessary.

## 9. Gaps in this critique

- The synthetic-jet argument (§3.2) and the cooling-versus-thrust argument (§3.1) are reasoning from
  general fluid mechanics and thermal-comfort results seen as search summaries. No hand-fan measurement
  supports or refutes them. They are reasons to measure the symmetric part, not findings.
- The convective exponent 0.5–0.6 is from memory; the search did not confirm a specific formula.
- Person-day totals reuse the other reports' estimates, which are themselves rough. The cadence figure
  rests on commit days, which undercount work done on Colab or at the printer.
- I did not read the MIT thesis either. If its apparatus chapter reports flow at a user-side position,
  several points in §3 may already be answered there.
- The draught floor in §1.3 uses typical indoor air speeds from memory; the first rig session should
  replace it with a measured motor-off spread.
- Probability statements in §1.2 and thresholds such as "one third" in §3.2 and "0.5" in §7 are
  judgement and should be set by the owner.
