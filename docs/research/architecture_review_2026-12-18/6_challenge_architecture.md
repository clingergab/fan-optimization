# Architecture review 2026-12-18 — 6. Challenge to the draft position

Adversarial review of the draft position built on reports 1–5. Nothing here is a decision.

Labels: **[calc]** my arithmetic, inputs stated; **[repo]** a project document; **[sourced]** a web
source, URL in §9; **[judgement]** my opinion. Where a number comes from reports 1–5 it is cited as
R1–R5.

## 0. Verdict in brief

| Draft claim | Verdict |
|---|---|
| 1. Do not carry the current architecture into V2 by default | **Half survives.** The 212–224 g build should not be the V2 design point. But "inertia is 10–20× the aero part" is a peak-torque ratio; in work per cycle it is 4–7×, and on total effort a thin pinned-blade fan captures about 70 % of the saving a leaf fan gives. The claim also contradicts shortlist item H, which keeps the pin, the 12 blades, the planform and the print path. |
| 2. Shortlist B/F, H, I; drop the hybrid | **Does not survive as written.** The shortlist has no candidate on which the project's simulator is valid, which is the candidate report 4 says the ML goal needs. The incumbent is represented only by its heaviest build. The hybrid is dropped for a reason that argues against optimizing its inner blades, not against building them. |
| 3. Decide by cheap experiments on a controlled rig | **Survives in principle, wrong list.** The list omits the one test of what V1 optimized (curved against flat), omits a thin rigid baseline, and puts a fixed-stroke rig in charge of a question whose main term is how a person changes the stroke. |
| 4. Nothing proves the wind is better or worse | **Survives for wind, with two corrections.** The as-built fan is worse on wind per effort by calculation alone. And read the way the draft reads them, the same numbers say the operator swung the 212 g fan exactly as fast as the 24 g fan, which cuts against claim 1. |

The position I think the evidence supports is in §8.

## 1. The strongest case for keeping pinned rigid blades (sealed, lightened, better hub)

### 1.1 It is the only family where simulation-driven ML has something to work on

- R4 §7 says this in plain words: for rigid sealed blades "ML content: full. This is the outcome
  where simulation-driven ML has a trustworthy evaluator"; for sticks and leaf "modest … it is not
  the GPU-surrogate programme described in `docs/V2_plan.md`. If that programme is a goal in its
  own right, the hybrid (C) or thin-shell (D) routes are where it fits, and that should be weighed
  openly" [repo]. The draft does not weigh it. It shortlists B/F, H and I, and none of them has a
  usable simulator: B needs membrane FSI ("not practical in an optimization loop", fewer than 20
  affordable runs), H needs two-way FSI (30–100 h per run, 30–100 runs, "high risk of not
  converging to a usable tool") [repo, R4 §2.2, §6.2].
- Sealing helps the simulation: a sealed fan is "one stepped rigid sheet with no gaps to resolve"
  (R4 §2.2). V1's two worst unmodelled effects (leak and blade wobble) are removed by the same
  film strip, on the physical fan and in the model.
- The effort deficit is an optimization target, not only a liability. In a leaf fan the fan's own
  inertial work is 0.04 J of a 0.24 J total (R3 §2), so an optimizer can move effort by at most
  15 % [calc]. In a pinned-blade fan the inertial term is 0.13–0.42 J and depends on a thickness
  map, a rib layout and a taper under stiffness, buckling and print limits. That is the "AO and TO
  together" problem `V2_plan.md` §0 describes, and it has a large, measurable payoff. The leaf fan
  gets low inertia for free and leaves that half of the programme with nothing to do.
- Honest limit: V1's own record says the rigid shape space was mostly inert (24 of 33 knobs, best
  found at run 377 of 751) [repo]. "High-dimensional" is not established for either family. What
  the rigid family has is a validated-in-principle evaluator and a real structure–mass trade.

### 1.2 The one positive data point, read carefully

Sealed 00 read 3.8 m/s; the 21 cm store fan 3.4; the 34.5 cm film fan 3.8 [repo, W0 §4].

- 3.8 / 3.4 = 1.118. The length ratio 23.5 / 21 = 1.119 [calc]. Reading per unit length is
  0.162 (m/s)/cm for both. So the sealed rigid fan read exactly what its length predicts against
  the store fan. That is parity per unit length, not a shape advantage.
- Against the 34.5 cm fan it read the same with 0.68 of the length. Either the rigid sealed
  surface moves more air per unit tip speed, or the operator swung the long fan at two thirds of
  the angular rate. The second is plausible: aerodynamic torque goes as R⁵ (R2 §1.2), and
  1.47⁵ = 6.9 [calc], so the long fan's air load is several times higher.
- What the point does support: a sealed rigid fan is not aerodynamically worse than a leaf fan of
  the same length at whatever stroke the operator chose. It does not show it is better. One or an
  unrecorded number of runs, unblinded.

### 1.3 LEDs

- The V2.5 concepts on file use a translucent blade lit from the hub, a light source in the pin,
  or lights in the hollow toward the tip, and note that embedded lights need about 2.2–2.6 mm of
  blade [repo, `V2_backlog.md` "V2.5 — Lit blades"]. All three assume a rigid blade with a real
  cross-section and a hub. A 0.8 mm stick 2–4 mm wide that flexes tens of millimetres, with wires
  crossing 26 pleats, is a harder host. R3 scores LEDs: A 4, I 5, every leaf option 3 [repo].
- Inertia makes this cheap near the hub: mass inside r = 110 mm costs little (C's rigid inner
  blades add 0.02 J to B's total of 0.24 J, about 8 %) [calc from R3 §2].

### 1.4 Durability, single material, novelty

- Durability [judgement, with sourced inputs]: a 2.5 mm PLA blade survives a bag. B's ribs are
  0.8 mm PLA; the one printed stick-and-mesh fan R3 fetched warns that handles break and against
  vigorous fanning [repo, R3 §7.1]. Bamboo is about 10.6 GPa at 630 kg/m³ [sourced]; PLA is about
  3.3 GPa at 1,240 kg/m³. For a strip of equal width and equal bending stiffness the PLA one
  weighs (1.24/0.63)·(10.6/3.3)^(1/3) = 2.9× as much [calc]. A printed stick fan is a worse stick
  fan than a bamboo one before any optimization.
- Single material: already given up in part (ADR-0010 film strips). But 11 strips on a printed
  fan is still a printed fan; a glued pleated leaf with 26 scored folds is a craft object whose
  quality is set by hand work (R3: gluing is "the main quality variable").
- Novelty: R3 names B's main risk itself: "the optimizer has little to do and the result is 'a
  normal fan'". The rigid fan is the only candidate that is recognisably this project's.

### 1.5 The fold proof

The z-stack surface-of-revolution fold is the best-evidenced decision in the project (R1 §2
row 6: geometric proof, 571-design probe, 512-design gate). It transfers to D and H unchanged and
to nothing in the leaf family.

## 2. Claim 1 — "effort is dominated by swing inertia"

### 2.1 What holds

At ±40°, 2 Hz about the wrist, a 212 g fan's inertial work (0.42 J) exceeds its aerodynamic work
(0.06–0.11 J). Three reports agree. I do not dispute it [calc, R3 §1].

### 2.2 "10–20×" is the wrong number

| Ratio, 212 g fan | Value | Source |
|---|---|---|
| Peak inertial torque ÷ peak aero torque | 12–30× (0.61 ÷ 0.02–0.05); R4 says 20× | R5 §2, R4 §1 |
| Inertial work ÷ aero work per cycle | 3.7–7.4× (0.42 ÷ 0.057–0.114) | R3 §1 |
| Push-only power ÷ aero power | 5–12× (0.85 ÷ 0.07–0.17 W) | R5 §2 |
| (Fan + hand inertial work) ÷ total | 0.54 ÷ 0.62 = 87 % | R3 §1 |

The draft quotes the torque ratio as if it were effort. Which one a wrist feels is not known (R5
§4 lists four candidate definitions and recommends measuring).

### 2.3 On total effort the gap between thin blades and a leaf is 1.4×, not 3×

R3's own proxy, W_total = W_fan + 0.12 J (hand) + 0.08 J (air) [calc from R3 §2]:

| Fan | W_fan (J) | W_total (J) | vs leaf B |
|---|---|---|---|
| V1, 212 g | 0.42 | 0.62 | 2.6× |
| Thin rigid shell D, 90–110 g | 0.14–0.18 | 0.34–0.38 | 1.4–1.6× |
| Tapered blades H, 90 g | 0.13 | 0.33 | 1.4× |
| Leaf on sticks B, 44 g | 0.04 | 0.24 | 1 |

- Thinning the pinned blades takes 0.62 → about 0.35 J: 68–76 % of the saving available from
  switching to a leaf [calc]. "A third against a tenth" describes the fan-only term and hides this.
- With the hand at R5's upper value (2.5 × 10⁻³ kg·m², 0.19 J) the totals are 0.40 (H) and 0.31
  (B): 1.3× [calc].
- If the stroke comes from the elbow, the forearm and hand dominate. Taking arm inertia about the
  elbow as 0.065 kg·m² [judgement, order of magnitude] and the pin 0.33 m from the elbow, total
  inertia relative to the 44 g fan is 1.43× for 212 g and 1.12–1.14× for 90–100 g [calc]. Under
  that stroke the difference between a thin rigid fan and a leaf fan is about 13 %.
- If the fan is twisted about its own centre line (forearm rotation), I/m falls from 0.0256 to
  0.0081 m² [calc]: a third of the wrist-flap figure for every fan.

The stroke has never been recorded (R1 row 11, R4 §8, R5 §0). The ratio of aero to inertial work
scales with amplitude and not with frequency (W_aero ∝ A³ω², W_inertial ∝ A²ω²) [calc]. If the
readings above nominal tip speed come from a larger arc, the aero share is larger than every
report assumes.

### 2.4 The human evidence does not say effort is the problem

- Whole-body cost of fanning was not distinguishable from not fanning (433 vs 447 kJ per hour;
  R2 §6.1) [repo, sourced there]. Energy is not what a user notices.
- Peak wrist torque for the 212 g fan is 3–10 % of maximum (R2 §6.2). Ergonomics reviews put the
  trouble with loads of 5–15 % of capacity at about an hour, not a minute [sourced]. Over the
  stated one-minute horizon I see no evidence that 0.33 J against 0.24 J is perceptible as
  fatigue [judgement].
- The operator's recorded complaints are palm pain, a rigid 30 mm hub block and awkward opening
  [repo, W0 §3–4]. None is "tiring". These are grip-geometry faults. A tail and a thinner stack
  address them inside the architecture; a leaf fan addresses them too, but they are not evidence
  about inertia.
- The draft's own reading of the wind data (claim 4: the readings reflect how hard the fan was
  swung) gives reading ÷ length = 0.162 (m/s)/cm for both the 24 g fan and the sealed 212 g fan
  [calc]. On that reading, nine times the mass produced no measurable reduction in the stroke the
  operator chose over 10 s. That is one uncontrolled observation, and a minute is longer than
  10 s. But it is the only human datum there is, and it points away from claim 1.

### 2.5 The 90 g floor

Roughly right as a number, wrong as a "floor", and it conflates two different fans [calc,
PLA 1.24 g/cm³, blade 12 → 51 mm × 220 mm, 1.2 g per blade for boss and tail]:

| Blade | Fan mass | W_fan | Flat-strip first mode (R3 §1) |
|---|---|---|---|
| 1.2 mm uniform | 138 g | 0.27 J (65 %) | 6.5 Hz |
| 0.8 mm uniform | 97 g | 0.19 J (46 %) | 4.4 Hz |
| 0.6 mm uniform | 76 g | 0.15 J (36 %) | 3.3 Hz |
| 1.2 → 0.4 mm taper | 88 g | 0.15 J (35 %) | — |
| 0.8 → 0.4 mm taper | 72 g | 0.13 J (31 %) | — |

- A blade at 90 g is not rigid. It bends tens of millimetres in the stroke (R3 §2 D). A blade
  that is rigid in the sense the CFD assumes (first mode several times 2 Hz) needs ribs within
  the stack pitch, and lands nearer 110–140 g [judgement]. Only lengthwise ribs can do this:
  across-chord curvature is excluded by the fold (R3 §2 D).
- Below 90 g is available (72 g above) if flex is accepted. So "90 g" is a choice of stiffness.
- The measured mass knee says the as-printed recipe matters more than geometry: at two wall loops
  a 1.6 mm blade still weighs 15.6 g (187 g per fan) [repo, W1 §2]. Getting to 90 g needs
  single-skin printing that nobody has tried. The W0 thickness series is not printed. Thin
  on-edge walls 220 mm tall are "wobble-prone" (R3). The number is a calculation, not a
  demonstrated build.

Net: I concede that pinned blades cannot reach the leaf fan's fan-only inertia. I do not concede
that this decides wind per effort, because of §2.3.

## 3. Claim 1 — "shape is the weakest lever"

Not supported. It is an absence of literature set against the project's own simulation.

- R2 §4 found "no source … for oscillating cambered plates in still fluid" and labels its 10–30 %
  figure "[R] low confidence". R2's headline confidence is "medium-low". The ranking in R2 §7 is
  the author's estimate.
- The project's CFD says the opposite for the quantity it computes: flat nets about zero or
  slightly negative, cupped nets positive, across 751 runs [repo, `V2_backlog.md`, R4 §0]. Either
  the signed cycle-mean force is the wrong objective or shape is the main lever on directed wind.
  Nobody knows which, because the flat control exists as a file and has not been printed (R1 §1).
- A bound that can be reasoned [judgement]: a flat fan in a symmetric stroke throws air to both
  sides equally. Shape can at most send all of it to the user's side: 2× the momentum, 1.41× the
  speed, at no cost in inertia. Flex is credited by R2 with 1.3–2× "low confidence". The two
  levers have the same unmeasured range. Calling one "largest" and the other "weakest" is not
  earned.
- A point against my own side: the project's N1 data showed unsigned speed about equal across
  designs [repo, `V2_backlog.md` Spike 0.3 note]. If cooling depends on unsigned speed at the
  face, shape matters less. That is one more reason the flat-against-curved test must be run
  before either statement is made.
- Also against my side: R4 §2.2 notes the lever V1 found (the meridian) can be carried by curved
  sticks. If shape matters, a leaf fan can borrow some of it, provided thin printed sticks hold a
  curve under load. §4.1 below suggests they may not.

## 4. Claim 2 — the shortlist

### 4.1 Are the leaf-fan numbers credible for a printed version?

- **Mass: yes.** B's 44 g is mostly gorge sticks (18 g) and guards (12 g). The ribs are 0.36 g
  each [R3]. Doubling rib thickness adds about 5 g.
- **Stiffness of the ribs as specified: no.** B's rib is 0.8 mm × 2–4 mm PLA, 120 mm long. With
  EI = 3,300 MPa × 3 × 0.8³/12 = 422 N·mm², a 0.03 N share of the nominal air load (0.4 N over
  12 sticks) at 80 mm gives 21 mm at the rib tip, plus about 14 mm from the 1.2 mm gorge bending:
  about 35 mm at the nominal stroke [calc, static, cantilever]. At a stroke 1.5× faster the load
  is 2.25× higher. A bamboo rib of 1 × 4 mm has EI ≈ 3,500 N·mm², about 8× stiffer [calc,
  10.6 GPa sourced]. Matching it in PLA needs about 1.6 mm ribs: small in grams, but the extra
  mass sits at r ≈ 160 mm and raises B's inertia by roughly 45 % (0.037 → about 0.052 J) [calc].
  Still small on the total. So the effort number holds; the claim that B is simply "centuries-
  proven" does not, because the proven version uses a material 24× better on plate stiffness per
  mass (E/ρ³: 42 against 1.7) [calc].
- **"Sealed by construction": unproven.** R3 itself excludes tulle as leaky and warns that an
  airtight fabric is the unfavourable case for print adhesion (expect ≤ 0.4 N/mm). Uncoated woven
  fabric is permeable; coated ripstop resists glue [judgement]. The store fan's fabric was never
  tested for leakage. A leaf that is airtight, pleats cleanly, glues to PLA and can be printed on
  is four requirements on one material, and no report shows one that meets all four.
- **Fold fatigue at 2 Hz: mostly a non-issue.** Pleats cycle when the fan opens and closes, not
  per stroke. What cycles at 2 Hz is billow between sticks and peel at the rib edges. Loads are
  tiny (0.4 N total). The real risks are handling, heat (PLA softens near 55–60 °C in a car) and
  creep of thin PLA sticks under leaf tension [judgement].
- **F (ribs printed on fabric):** three sector plates, two joints at doubled ribs, pause-and-
  insert, adhesion in the worst case. This is the version that is supposed to make B "an
  optimization problem", and it is the least proven build on the list.
- **Build variance.** One to two hours of hand work per fan is the main quality variable. If two
  builds of the same design differ by more than designs differ, physical-in-the-loop optimization
  has no signal. No report budgets replicate builds.

### 4.2 Is H real physics in air?

Partly.

- For: the only hand-fan study (Goon, MIT) is in air and reports that tuned bending stiffness
  raises airflow and lowers input power, and that overlapping strips help [sourced, abstract
  only; I also could not retrieve numbers]. Inertial bending gives a real tip amplification:
  1/(1 − (f/f₀)²) = 1.26 at f₀ = 4.4 Hz [calc, undamped].
- Against, physics: the 2–3× figures are from water, where fluid loading bends the panel. In air
  a 0.8 mm PLA blade has a mass ratio ρ_s·t/(ρ_air·c) of about 3–16 [calc, chord 0.3 m or
  0.05 m], so it bends under its own inertia. For that regime the best-known in-air result is
  that the optimum lies well below resonance and the gain comes from the deformed shape, not from
  resonance [sourced, Ramananarivo et al. 2011]. Tip amplification also raises the air load as
  speed cubed; it is closer to a longer fan than to free wind.
- Against, the project's own data: taping 00's blades into one stiff sealed sheet raised the
  reading from 3.0 to 3.8 m/s, and the operator felt the blades wobble [repo, W0 §4]. H is twelve
  separate blades designed to bend more, with seams that open on one half-stroke (R3's "shingle
  effect"). The only measurement on this fan says independent blade motion costs wind.
- Against, the goal: a design tuned to 2.0 Hz is detuned at 2.5 Hz (R4 §2.2), and the stroke is
  unmeasured.
- Classification: H keeps the pin, 12 identical blades, the planform, the fold and the print
  flow (R3 §5: "keeps what the project already has"). It is the incumbent architecture, thinner.
  D and H are one family with stiffness as the variable. The draft cannot say "do not carry the
  architecture" and shortlist H.

### 4.3 Is dropping the hybrid justified?

- The 6 % figure is correct for a wrist pivot: I get 6.3 % of ∫s³dA inside r = 110 mm at 50 mm
  offset, 8.1 % at 80 mm, 3.1 % about the pin. For an elbow pivot it is 16 % [calc]. Still small.
- It is an argument against spending optimization on the inner blades. It is equally an argument
  that rigid inner blades are nearly free: +0.02 J on 0.24 J. For that 8 % the hybrid buys a rigid
  hub, a stiff root for the sticks (§4.1 shows the gorge contributes 40 % of the tip deflection),
  and a rigid cross-section near the hub, which is where the V2.5 light concepts put the light.
- It does not rescue the ML goal: rigid CFD on 6 % of the authority is pointless.
- Verdict: do not shortlist C as an optimization target; do not drop it. Record it as the leaf
  family's hub option, to be decided when V2.5 is scoped.

### 4.4 What is missing from the shortlist

- **D, the thin sealed rigid shell.** R3 lists it as the fallback that "keeps the rigid pipeline
  with single material". It is the fair representative of the incumbent. Without it, the print-
  day comparison is B at 44 g against V1.1 at 224 g, which decides nothing about the architecture.
- **L** (rigid panels on fabric) was on R3's shortlist as the one folding candidate that is
  sealed, light and rigid enough for the existing CFD. The draft dropped it without a reason.

## 5. Claim 3 — the experiments

Agreed: measure, do not argue further. Objections to the list:

1. **The first experiment should be flat against curved**, both sealed, same mass (17.69 against
   17.9 g per blade [repo]). The flat control file exists. R1, R4 and R5 each call this the most
   valuable single result. It tests the thing 838 runs optimized and the draft's "weakest lever"
   claim at once. It needs no V1.1 tail if the fans are clamped. The draft's list leaves it out.
2. **A fixed-stroke rig cannot measure the main term.** At fixed kinematics, effort is I times a
   constant, which the pendulum test already gives. The open question is what stroke a person
   adopts with each fan and what wind results (R2 §7 lever 2). That needs a person, a camera and a
   paced and an unpaced condition. The rig answers a different question: wind per unit tip speed.
   Both are needed; neither replaces the other.
3. **Record the real stroke first** (240 fps video, free; R5 stage 0). Every joule figure in every
   report, and the 6 % figure, depends on an axis and amplitude nobody has measured.
4. **The coin-ballast test is the right test of claim 1**, and the cheapest. Tighten it: ballast
   spread along the sticks, not only the guards; a second person reads the meter; record the
   chosen stroke by video for a full minute; include a sham ballast near the pin.
5. **The sheet-stock stiffness sweep is confounded.** Card, plastic sheet and foam board differ in
   areal mass by several times, in damping, and a continuous sector is not twelve overlapping
   blades or a leaf on sticks. With about 9 g of air added mass (R4 §1) on a 15 g card sector, the
   in-air frequencies are not the ones computed. A null result would not kill H and a peak would
   not prove it. Keep it as a look-see; do not hang a decision on it.
6. **The print day needs a thin rigid sealed baseline** next to B, H and I, and replicate builds
   of B to size craft variance.
7. **Define effort before measuring** (R5 §4), or the ratio will be chosen after the fact.

## 6. Hidden costs of switching

- **Lost:** the codec and fold gate, per-blade TO (878 lines), the print path (about ten modules),
  and most of `V2_plan.md` W4–W8 (extended codec, thickness map, coupled AO + structure, free-form
  search). R1 prices the switch at 15–25 person-days more than staying, with the leaf treated as
  rigid; real membrane mechanics is 20–40 more, "and this is what R9 walked away from".
- **Lost, less visibly:** the reason to have a simulator. R4: for B "physical tests are cheaper
  than simulation per data point" and the flow run "mostly measures area and outline, which the
  cheap model already gives".
- **What is left for an optimizer on a leaf fan:** 3–8 parameters (stick taper, stick curve,
  leaf inner radius, planform, pleat depth, open angle), searched by 20–40 physical builds (R4
  §7). Effort is already within 15 % of its floor (§1.1). Under the draft's own premises the
  remaining wind levers are shape ("weakest") and flex (unproven in air). So by the draft's own
  account the optimizer is left with almost nothing.
- **New failure modes:** craft variance; adhesion on airtight fabric; three-sector joints; brittle
  PLA sticks; leaf billow that no affordable model predicts; heat and creep; a leaf material that
  must meet four requirements at once.
- **Chance the leaf route ends as "we rebuilt a 5-dollar fan"** [judgement]: about 60 % (I would
  not argue with 45–75 %) that an optimized B or F is within rig resolution (5–10 %) of the
  23.6 g store fan on wind per effort, and heavier.
- **The same honesty for the route I am defending** [judgement]: about 70 % that a thin sealed
  pinned-blade fan ends 10–40 % worse than the store fan on wind per effort while being a
  distinct, simulable, lightable object. To match the leaf fan it needs 1.4–1.6× the user-side
  momentum at equal stroke under a wrist stroke (1.18–1.26× in speed), or about 1.13× (1.06× in
  speed) under an elbow stroke [calc from §2.3].

## 7. The experiment that would keep it, and the one that would kill it

One three-way test at an identical controlled stroke: curved 00 and the flat control, both
sealed, and the 21 cm store fan, measured as user-side wind (signed force on a catch plate in both
orientations, plus speed over a face-sized patch at 30 cm), scaled for length.

- **Keeps the pinned rigid family:** curved gives at least 1.4× the user-side momentum of both
  the flat control and the store fan (about 1.2× in speed), repeatable beyond rig noise. Then
  shape is worth as much as the leaf's whole effort advantage, and the task is to keep it while
  thinning. A follow-up decides whether curved sticks under a leaf can hold the same shape.
- **Kills it for wind per effort:** curved equals flat within noise in both orientations, and the
  sealed rigid fans show no advantage over the store fan per unit length. Then rigid blades have
  no numerator advantage and a denominator penalty of 1.1–1.6×. What remains is the case from the
  ML goal, lights and novelty, which is the owner's call and should be stated as such.
- **Second kill, independent:** the thin-wall print series shows a blade at or below about 1 mm
  skin cannot be printed on edge, sealed and kept flat enough to stack. Then the 90–110 g fan
  does not exist and the comparison is leaf against 190 g.
- **Second keep, independent:** the ballast test shows the operator's self-chosen stroke and
  one-minute rating barely change between the store fan at 24 g and ballasted to a 90–100 g
  fan's inertia (about 2 × 10⁻³ kg·m²). Then the residual effort gap is imperceptible.

## 8. What the position should say instead

1. **The 212–224 g build is not the V2 design point.** Calculation, solid: at equal stroke and
   area it costs about 2.6× the leaf fan's total effort proxy, and no shape effect can repay that
   (the bound is 2× momentum). V1.1 is the control only.
2. **The architecture question is two families plus a reference, and it is open.**
   Pinned blades, thin, with stiffness as the variable (D at the stiff end, H at the tuned end),
   film-sealed. Leaf on sticks (B, with F gated on an adhesion coupon and C kept as its hub
   option for lights). Paddle I as the reference. Neither family is the default.
3. **State the trade openly.** The leaf family is ahead on effort by 1.1–1.6× depending on how
   people swing, by calculation. The pinned family is the only one with a usable simulator, a
   structure problem for the optimizer, a host for lights and the project's identity; these are
   judgement and the owner's stated goals. If ML-driven design is itself the objective, a leaf
   fan satisfies the wind-per-effort goal and largely removes the ML one.
4. **Replace "shape is the weakest lever" with "shape is untested".** Run flat against curved
   first.
5. **Replace "inertia is 10–20× the aero part" with:** inertial work is 4–7× aero work for the
   212 g fan at the nominal stroke; the hand is a third of the total; whether a person feels the
   difference between 90 g and 45 g over a minute is unmeasured.
6. **Experiments, in order:** stroke video; pendulum inertia; ballast test on a person; flat
   against curved on a controlled stroke; thin-wall print series; then one print day with B (two
   copies), thin sealed D, H and I. Decide on user-side momentum ÷ a pre-declared effort measure,
   with the §7 thresholds written down before the first run.
7. **Keep claim 4, and add** that the readings are consistent with length alone and say nothing
   for or against shape.

Separation of evidence in this report: the tables in §2.2, §2.3, §2.5, the length-ratio result,
the rib deflection, the mass ratios and the authority shares are calculation. Bamboo properties,
the in-air flexible-wing result, the hand-fan thesis abstract and the low-load endurance remark
are sourced, each from a search summary and not a full reading. Probabilities, the 2× bound on
shape, arm inertia about the elbow, the four-requirement leaf argument and every "should" are
judgement.

## 9. Sources and gaps

- Ramananarivo, Godoy-Diana, Thiria, PNAS 108:5964 (2011): flapping wings in air gain from
  passive deformation rather than resonance; optimum below the natural frequency.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC3076814 (search summary; the exact frequency ratio
  was not retrieved).
- Goon, MIT S.M. thesis 2017, and Goon, Marthelot, Reis APS abstracts.
  https://dspace.mit.edu/handle/1721.1/112462 ,
  https://meetings-archive.aps.org/mar/2016/b40/13/ (abstract level only; no numbers).
- Bamboo: Moso 630 kg/m³, 10.56 GPa; axial modulus range 5–25 GPa.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC4233722 (search summary).
- Low-load endurance: loads of 5–15 % of capacity are a problem over about an hour; Rohmert's
  curve overstates endurance at low loads. https://stacks.cdc.gov/view/cdc/188634 (search
  summary; none of these studies is on wrist oscillation).
- Not checked: PLA modulus and density are the values used in R3. Arm inertia about the elbow is
  my estimate. I ran no project code and printed nothing. The length-ratio result in §1.2 uses
  single or unrecorded-count hand-swung readings and could be coincidence.
