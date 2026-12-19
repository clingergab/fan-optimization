# Architecture review 2026-12-18 — 15. Challenge to the printed seal, stop and hold designs

Adversarial review of `11_printed_seal_stop_hold.md` (R11) and `12_printed_architectures.md` (R12).
Nothing here is a decision. No repo file was edited and nothing was printed.

**Labels.** **[C]** my calculation (scratch scripts outside the repo: crack-flow model, a 200-element
Euler–Bernoulli beam on the real 12 → 51 mm outline, planform integrals, a probe of the printed STL).
**[R]** read in the repo. **[S-snippet]** a web search summary; the page itself was not read.
**[M]** from memory, unverified. **[J]** judgement. Verdict words: **fatal** (cannot work as
described), **fixable** (works only after a stated change), **survives**.

**Read in full:** R11, R12, `8_verification.md`, `6_challenge_architecture.md`,
`10_vision_from_current_docs.md`, and `seam_options_2026-11-29/` reports 2, 3, 4 and the README.
Report 1 of the seam folder was read in its summary only. Geometry constants were read from
`schema.py`, `blade.py`, `print_blade.py`, `blade_detent.py` and one build JSON; those four modules
were not read line by line.

---

## 0. Verdicts in brief

| # | Claim | Verdict | One-line reason |
|---|---|---|---|
| 1 | Leak threshold: 0.3 mm gap, 6 mm overlap, under 1 %; contact not needed | **Survives as arithmetic; overstated as a conclusion** | The crack-flow numbers are right and robust to a 9× higher pressure. "Sealing stops mattering" is not shown, because swept volume is the wrong yardstick for a signed wind objective and the model explains at most a third of the taped-seam reading |
| 2 | Z-seam (R12) / hook-lip blade (R11) on a 0.45–0.84 mm skin | **Stop: fixable. Seal and tie: fatal as dimensioned** | Kinematics clear only on a constant-overlap planform. Engagement is 0.95 mm; neighbouring tips move 1–8 mm relative to each other in the stroke on a blade 4–8× softer than today's, which 1 mm domes already fail to hold. One of the two flanges is always a 90° overhang on the top edge of the print |
| 3 | Lap and rail (R11's first choice) | **Inner rail: survives, needs a coupon. Outer rail and the seal claim: fixable, low odds** | The arc is a planar circle and the undercut prints without overhang. But the shoe does not fit the stated overlap, the outer rail sits on a 30° meridian slope in a hollow 0.6 mm skin region, and the rail's own clearance uses the whole 0.5 mm gap budget |
| 4 | Lap, twist and tail ear | **Twist: survives mathematically, fixable in practice. Tail ear: fatal as drawn, fixable as a stud** | Nesting and the force table are correct. End seams have a margin of 1.8× at the nominal stroke and under 1× at a vigorous one; the staircase is a quarter to a half of the optimized meridian amplitude; the ear as described collides with the next blade's ear in the closed stack |
| 5 | Contradictions between R11 and R12 | **Seven found**, three material | R12's top choice needs a blade 4–8× softer to hold a feature that R11 says today's blade is already too soft to hold. Their first choices differ 2–3× in mass. R12's 8-blade fan opens 126°, not 144° |
| 6 | "A printed leaf cannot compete" | **Survives for Tier 1. Does not survive for Tier 2** | Crease fatigue kills PLA and PETG. With TPU hinges the continuous-surface options are sealed, stopped and held by construction at 91–102 g, and R12's own sensitivity table puts them first once the Z-seam fails |
| 7 | "Pinned rigid blades remain the right main line" | **Survives only in a narrower form** | It holds as "today's hollow blade, wider lap, printed mid-span stop, TPU lip for the seal". It does not hold for the thin-skin Z-seam blade that R12's ranking rests on |

**What I could not break:** a Tier-2 design — today's closed hollow blade, a constant 8–10 mm lap with
an arc tip, one undercut arc rail (or stud in a blind arc pocket) near r = 100–110 mm as the open
stop and inboard tie, and a co-printed TPU lip as the seal (§8).

**Probabilities [J]:** Tier 1 passes seal + stop + hold after about three coupon rounds: **35 %**
(25–45 %). Tier 2: **60 %** (50–70 %). At least one of the two: about 70 %.

---

## 1. Two corrections to the brief's premises [C, R]

- **The on-edge wall is 51 mm tall and 220 mm long, not 220 mm tall.** The printed blade 00 STL
  occupies 227 × 44 × 51 mm: radius along the bed, the S-shaped meridian drawn in plan on the bed
  (44 mm of bed depth), the chord vertical. One long edge lies on the bed and the other rises from
  9 mm at the root to 48 mm near the tip. The S-curve in plan is what lets a thin wall stand. A
  constant-overlap planform raises the wall to 56–62 mm.
- **The folded fan is not 30 mm thick.** 30 mm is the hub. The folded stack over the meridian is
  71.8 mm (build JSON `folded_stack_mm`). R12's folded sizes (for example "242 × 55 × 24–30" and
  "242 × 75 × 16–20" for the dished blade) give the hub only. A 15° dish adds 59 mm of depth at the
  tip.

Probe of the printed meridian, centre line of blade 00: height falls about 20 mm from the root to
r ≈ 115 mm, then rises about 41 mm to the tip. Slope is near zero at r ≈ 110 mm and **0.55–0.62
(about 30°) at r ≈ 175–200 mm**. This matters for the outer rail (§4).

---

## 2. Claim 1 — the leakage threshold

### 2.1 The model, re-run [C]

Same equation as R11 (Δp = 12 μ L u / g² + K ρ u² / 2, K = 1.5, 11 seams × 180 mm, reference
0.10 m³/s).

| Δp (Pa) | 0.3 mm gap, 6 mm lap | 0.5 mm, 4 mm | 0.5 mm, 8 mm | 1 mm, 8 mm | 2 mm, 8 mm |
|---|---|---|---|---|---|
| 10, fixed reference | 0.39 % | 1.9 % | 1.2 % | 5.0 % | 12 % |
| 40, fixed reference | 1.4 % | 5.0 % | 3.8 % | 11 % | 25 % |
| 90, fixed reference | 2.9 % | 8.2 % | 6.8 % | 18 % | 39 % |
| 90, reference scaled with stroke speed | 0.95 % | 2.7 % | 2.3 % | 6.0 % | 13 % |

- R11's headline numbers are **confirmed** (0.39 % at 10 Pa; 1.9 % at 0.5 mm and 4 mm).
- **Pressure.** 7–25 Pa is right for the nominal stroke (dynamic pressure 2.2–3.8 Pa × C_d 5.5–7).
  The nominal stroke is not the real one: `8_verification.md` §1 puts the real tip speed at perhaps
  4.7 m/s, which gives 73–93 Pa by the same formula. A faster stroke also sweeps more air, so the
  fair comparison is the last row: the leak share rises about 2.4× in the viscous regime and not at
  all in the orifice regime. **0.3 mm stays under 1 %. 0.5 mm rises to 2–3 %.** The threshold
  should read "0.3 mm", with 0.5 mm as the edge of acceptable, not its middle.
- **Unsteadiness at 2 Hz does not change the crack flow.** Womersley number of a 0.3 mm gap is
  0.14; the inertia of the air in the gap is worth 0.06 Pa against 10 Pa. The gap flow is
  quasi-steady.
- **What unsteadiness does change is the pressure history.** At the stroke ends the velocity is
  zero but the acceleration is at its peak, and the added-mass pressure across the fan is of the
  order of 2–5 Pa (ρ × 30 m/s² × 0.05–0.15 m). That is the same instant the inertial seam gaps peak
  (1–4 mm in the 2026-11-29 beam model). `3_challenge.md` §C said the gaps are out of phase with the
  flow; they are in phase with the added-mass pressure. R11's quasi-steady drag pressure misses this
  term.

### 2.2 Is "percent of swept flow" the right yardstick? [C, J]

- For **unsigned** air movement it is a fair first-order measure. In an oscillating plate all the
  displaced air goes round the edges; a seam leak is a short cut for that share of it, and the
  pressure load falls by roughly the same share. Work on perforated plates in oscillating flow says
  the same thing: added mass falls as the perforation ratio rises [S-snippet], and in the usual
  quadratic-discharge model a plate with about 2 % open area is still effectively solid [M].
- For the project's **signed** objective it is the wrong measure. `J_fan` is a 2–7 % residual of
  the oscillating force [R, `10_vision_from_current_docs.md` §3.2]. A leak worth 1 % of swept flow
  would be 15–50 % of that residual if it differed between the two half-strokes. Whether it does is
  not known: the lap is a one-way step, but the inertial opening pattern swaps sides each
  half-stroke, which argues for symmetry. Neither report addresses it.
- So the supported statement is: **below 0.3 mm the seam leaks less than a tenth of what the fan
  leaks today.** "Sealing stops mattering" is a statement about wind, and no wind evidence supports
  it either way.

### 2.3 Reconciling with the taped-seam reading (3.0 → 3.8 m/s) [C, R, J]

- 3.8 / 3.0 is +27 % in speed and +60 % in momentum flux.
- R11's own table, applied to today's fan: gaps of 2–3 mm near the tips tapering to zero inboard
  average about 1–1.5 mm, a leak of 5–10 % of swept flow. That can account for roughly 5–10 % in
  speed, a third of the reading at most.
- The remainder has three candidates already on record: the tape made one stiff sheet (worth about
  5 %, `3_challenge.md` §C), the operator swung the stiffer fan harder, and noise (run count not
  recorded, spread at least 0.2 m/s).
- **Consequence for the designs under review:** the reading cannot validate a 0.5 mm threshold, and
  it cannot show that a printed seal is worth its complexity. The slack-strip seal-only test (test
  D), replicated, is still the missing measurement and should come before any seal coupon (§9).

### 2.4 "Contact is not needed" [J]

True, and less useful than it sounds. Holding 0.3 mm along 180 mm of seam between two FDM blades
that today gap by millimetres needs a tie at several radii with less than 0.3 mm of play, or a
preload. In practice that is contact with a small allowance. The owner's own wording ("opens
without gaps") is also a visual test: a lap of 4 mm or more with a working stop blocks the line of
sight at any gap under about 2 mm. The visual requirement is easier than the aerodynamic one, and
§9 gives both as separate pass criteria.

**Verdict: survives as arithmetic, with the threshold tightened to 0.3 mm; the conclusion drawn
from it is overstated.**

---

## 3. Claim 2 — Z-seam (R12 P2) and hook-lip blade (R11 S3)

### 3.1 Kinematics [C]

Take pitch p, skin t, up flange on blade k's covered edge, down flange on blade k+1's covered edge.

- **Closed:** k+1's down flange sits directly above k's own down-flange edge. It clears k's skin if
  h_down ≤ p − t. With p = 2.5, t = 0.45, h = 1.5: clearance 0.55 mm. Correct in R12.
- **Opening:** the down flange sweeps across k's top face 0.55 mm above it. Any rib on that face
  must be under 0.55 mm less a running clearance; R12's "ribs up to 0.55 mm" leaves none. The
  next-but-one blade is never reached, because no flange is taller than p − t.
- **Full open:** the flanges overlap 0.95 mm along the pin. Correct.
- **Curved blade:** the body is a surface of revolution and each flange follows it at a fixed
  height, so the lengthwise curve does not disturb any of this.
- **Wider tip: this is where R12 is wrong as written.** The two flanges meet along the whole seam
  only if the down-flange line, turned by the seam angle, lands on the up-flange line at every
  radius. For flanges on the edges that requires each edge to diverge from the centre line by
  exactly half the seam angle, that is width(r) = c + 2 r tan(θ/2) with a **constant overlap c**.
  R12's P2 planform (12 mm root, 55.3 mm tip, overlap tapering 12 → 5 mm) has edges 3° out of
  parallel at full open. Its flanges touch at the tip corner only: a point stop, no line seal.
  Fix: constant-overlap planform (c = 5 mm gives a 55.5 mm tip and 2.5 % less area than V1; the
  blade is a 13.09° wedge plus a 5 mm strip, merging into the boss inside r ≈ 30 mm). R11's version
  states "overlap exactly 2b" and so already assumes this.

### 3.2 Stiffness of the thin-skin blade [C]

Beam model on the real outline, E = 3.3 / 2.6 GPa, wrist 65 mm behind the pin, C_d = 3.

| Blade | Tip stiffness (N/mm) | First mode (Hz) | Inertial tip deflection (mm) | Aero tip deflection (mm) |
|---|---|---|---|---|
| Today's hollow 2.5 mm (model) | 0.022 / 0.017 | 9.4 / 8.3 | 10.5 / 13.4 | 1.2 / 1.6 |
| 0.45 mm skin + two 1.6 × 1.5 flanges | 0.0052 / 0.0041 | 8.7 / 7.7 | 13 / 16 | 5.0 / 6.4 |
| Same, Z-section free to move sideways | 0.0033 / 0.0026 | 6.9 / 6.1 | 20 / 25 | 8.0 / 10 |
| 0.84 mm skin, same flanges | 0.0061 / 0.0048 | 7.2 / 6.4 | 18 / 23 | 4.4 / 5.6 |
| Same, free sideways | 0.0041 / 0.0033 | 6.0 / 5.3 | 27 / 34 | 6.4 / 8.2 |
| R11's variant (1.5 mm body, I ≈ 20 mm⁴) | 0.0091 / 0.0071 | 7.3 / 6.5 | 17 / 22 | 3.0 / 3.8 |

- The model gives today's blade 0.017–0.022 N/mm against the brief's 0.026 N/mm estimate. Neither
  is measured.
- The "free sideways" rows apply a correction R12 left out. A Z-section is not symmetric, so a
  load along the pin also bends it sideways; the effective second moment is 3.4 mm⁴, not 5.7 mm⁴.
  The true value lies between the two rows.
- **Is it a fan at all? Yes, a flexible one.** First mode 5–9 Hz, tip moving 13–34 mm (6–15 % of
  the length) at the nominal stroke. That is the store-fan regime, not the rigid regime. With a
  frequency ratio of 2.6–4.3 and aero deflections of 5–10 mm in phase with the flow, R12's "rigid
  CFD valid" is not supported; `8_verification.md` §4.3 sets the same bar.
- **"Engaged seams join the flanges into 11 double ribs" adds nothing in bending.** The flanges
  slide on each other and carry no shear, so the fan's bending stiffness is the sum of the blades'.
  All blades bend the same way together, and the seam cannot stiffen that.
- The 0.84 mm skin is **not stiffer in use** than the 0.45 mm skin: the flanges carry nearly all
  the stiffness and the thicker skin only adds mass. R12 calls it "the safe variant"; it is safer to
  print and worse to swing.

### 3.3 Does 0.95 mm of engagement hold? [C, R]

- Relative tip movement between neighbours in the stroke. The 2026-11-29 model gives 0.4–1.7 mm at
  2 Hz for today's blade. Scaling by mass (7 g against 17.7 g) and stiffness (5.7 or 3.4 mm⁴
  against 41 mm⁴): **1.1–4.8 mm, up to 7.7 mm** with the sideways correction, and 2.25× more at a
  vigorous stroke. That is 1–8× the engagement, on the outer seams where the wind is made.
- Stop load. An opening moment of 0.2–0.4 N·m puts 1–4 N on the flange pair. A 5° error on the
  stop face turns that into 0.09–0.35 N of separating force. The tip separates at 0.003–0.005 N.
  **The measured fact is that 1 mm domes do not stop today's blade; this is a 0.95 mm feature on a
  blade 4–8× softer.** A vertical face is better than a dome, but an FDM edge has a 0.2 mm radius
  and the face in question is the one that prints worst (§3.4).
- R11's own finding applies in full to R12's design: a printed flange is 100–2000× stiffer than the
  blade, so it never deflects to follow its neighbour. It either clears (0.55 mm gap, no seal),
  props the neighbour up, or has slipped past.
- **The hook lip does not rescue it.** A 0.4 mm inward lip ties the blades along the pin only while
  the flanges are pressed together in the plane. Inertia in the stroke pulls the blades toward
  closing (`3_challenge.md` §B; about 0.016 N·m per outer blade at today's mass), and 0.1° of
  closing at the tip is 0.4 mm. Nothing in either design holds the fan against its stop. The hook
  therefore releases exactly when it is needed. This is the same slack argument that defeated the
  taut strip.
- Nominal leak with every blade in its designed position: two 0.55 mm clearances in series, about
  2 % of swept flow [C]. So even the undisturbed Z-seam sits at the threshold; its seal is the
  flange-to-flange side contact, which exists only while the fan is held hard against the stops.

### 3.4 Printing [C, J]

- **Single 0.45 mm wall, 51–62 mm tall, 220 mm long, S-curved in plan:** plausible. It is an open
  strip, not a closed vase loop, so there is a start and stop on every layer and the top of the
  wall will wander by tenths of a millimetre. My estimate is 60 % that it prints without holes
  [J]. R12's coupon is the right test for this point.
- **The flanges: one of the two is always on the top edge.** The bed-edge flange is a foot on the
  first layers and its stop face points up; it prints well. The top-edge flange is a ledge
  cantilevered 1.1–1.5 mm sideways from a 0.45 mm wall, and its stop face points down: a 90°
  overhang with nothing under it. R12 says "no supports if the flange lips are kept under 0.4 mm
  overhang" and misses that the flange itself is the overhang. R11 saw it ("the one doubtful
  feature") for a 1 mm ledge. Chamfering it to 45° makes the stop face a ramp. About 0.4 mm (one
  line width) is what prints unsupported. The realistic route is a dissimilar support interface
  from the second nozzle, which is extra print risk on the least accurate part of the print.
- The position of the top flange **along the pin** is set by how straight the wall stands, the
  least controlled dimension of the print. An error of 0.3–0.5 mm there is a third to a half of
  the engagement.

### 3.5 Verdict

- **Open stop: fixable.** On a constant-overlap planform, with the flange faces supported or
  undercut, a full-length stop is accurate (0.1 mm at up to 220 mm of lever). It still needs a
  hold-open so the stop stays loaded.
- **Seal and tie on a 0.45–0.84 mm skin: fatal as dimensioned.** Engagement is smaller than the
  relative motion and the blade cannot resist the camming force.
- **On a stiffer body** (R11's 1.5 mm variant, 0.007–0.009 N/mm) it is still 2–3× softer than
  today's blade, which already fails with 1 mm features. Fixable only with a second mechanism
  holding the blades together, at which point the lips are a stop and little else.
- R12's 85 g and 128 g masses are arithmetic on a design that does not hold. They should not be
  quoted as the mass of a sealed printed fan.

---

## 4. Claim 3 — lap and rail

### 4.1 What survives [C]

- **A pin-centred arc on the curved blade is a planar circle.** It is a parallel of a surface of
  revolution. A section swept round it nests closed and slides at every angle with no stack cost.
- **The undercut prints without overhang.** In the print the arc starts vertical at the bed edge
  and leans to 14–19° at the top edge (the blade's full angular width at that radius), not the
  ±6.5° implied; the T-section is drawn in the layer plane to within that lean. That is well inside
  what FDM does.
- **Assembly works.** With the lower blade on the pin, the upper blade goes on turned about 6° past
  closed, where its shoe hangs beside the lower blade's edge, then turns forward into the groove
  mouth. The stack is built one blade at a time from the bottom.
- **Strength, and wear from opening and closing, are not problems.** Printed PLA is a high-friction,
  high-wear polymer (friction about 0.54 against other counterfaces; no PLA-on-PLA study found)
  [S-snippet], but at 0.1–0.5 N and 80 mm of slide per open–close cycle an Archard estimate with a
  pessimistic wear coefficient gives microns per 10,000 cycles [C, M for the coefficient].
- **Smooth bow is tamed.** A bow of 1 mm over 220 mm leaves about 0.04–0.15 mm between supports
  85 mm apart. R11's "under 0.25 mm between rails" is plausible for bow. It does not cover twist
  scatter.
- **A blind groove is not a hole.** It leaves a floor and passes no air through the blade. It does
  short-circuit the lap along about 3 % of the seam length (two 2.7 mm channels running under the
  upper blade to within a wall's thickness of the far edge). Negligible.

### 4.2 What does not survive as written [C, R]

1. **The shoe does not fit the overlap.** The shoe (8–10 mm of arc) must sit inside the open
   overlap, with a closed groove end and a wall beyond it. On V1's planform the overlap at
   r = 110 mm is 6.3 mm. On the 8–10 mm lap R11 recommends, the shoe can be about 5 mm. An 8–10 mm
   shoe needs the 12 mm lap (62.5 mm tip, +18 % area).
2. **Groove depth.** 1.3 mm of rail plus clearance is a 1.5 mm groove in a 2.5 mm blade: a 1.0 mm
   floor, and each blade's shoe hangs from the floor of its own groove. Workable at r ≈ 110 mm,
   where the printed blade is a solid region with two wall loops per face. **It cannot be put on a
   thin-skin blade at all** without a local boss as thick as the pitch, so R11's first choice and
   R12's first choice exclude each other.
3. **The outer rail sits on a 30° slope.** At r ≈ 195 mm blade 00's meridian slope is 0.55–0.62.
   A T-slot cut along the pin, 2.7 mm wide, crosses 1.5 mm of surface height: one lip disappears or
   the slot breaks through. Fix: tilt the T-section to the local normal (still a section of
   revolution, still slides), or force a flat annulus into the meridian at the rail radius. The
   second fix constrains the aerodynamic shape exactly where V1's optimizer found its gain
   (tip-loaded cupping). Either way the rail geometry becomes a function of the AO shape.
4. **The outer rail is in the hollow, thin-skinned region** (0.6–0.7 mm skins, r ≥ 150 mm). It
   needs a local hoop rib about 6 mm wide. That rib adds 0.3–0.45 g per band beyond the skins
   already there [C], so R11's mass is right; it is a local rib, not a change to the hollow. It is
   also a stiff ring across a blade whose structure came from TO, and it sits where the on-edge
   print is tallest and least accurate.
5. **Clearance against seal.** 0.20–0.25 mm per side along the pin lets the face gap at the rail
   itself range from 0 to 0.4–0.5 mm. The rail spends the whole budget of §2 before any bow is
   added. R11 says "without much margin"; the margin is zero unless the fit can be tightened to
   0.10–0.15 mm, which the cited fit guidance calls a snug, not a sliding, fit.
6. **Rattle.** The differential load on each seam reverses twice per cycle. A shoe with 0.2–0.5 mm
   of free travel will knock at 4 Hz on 11 seams and two rails. R11 does not mention noise; one
   printed fan it cites is reported as "louder than a normal fan".
7. **Closed-side retention is not designed.** The groove mouth is an open notch on the exposed
   long edge of every blade. Without a closed stop each seam disengages when the fan is closed a
   few degrees too far.
8. **A fast flick-open** puts the angular momentum of the stack on a 1.5 mm end wall and a shoe of
   about 3 mm² shear area. R11's own prior art reports printed tabs snapping this way.

### 4.3 Cost of the constant lap [C]

| Constant overlap | Tip width | Blade area vs V1 | Blade inertia about a wrist 65 mm back | Mass per blade at today's recipe |
|---|---|---|---|---|
| 5 mm | 55.5 mm | 0.975 | 1.02 | −0.4 g |
| 8 mm | 58.5 mm | 1.06 | 1.10 | +1.1 g |
| 10 mm | 60.5 mm | 1.12 | 1.15 | +2.1 g |
| 12 mm | 62.5 mm | 1.18 | 1.20 | +3.2 g |

With tails (about 10 g) and rails (about 9 g), design A is **245–270 g** (212 + 10 + 9 + 13 to 39):
under the 300 g cap, 15–27 % above today, with 10–20 % more blade inertia. R11 does not give a fan
mass for its first choice.

### 4.4 Verdict

- **Inner rail as open stop and inboard tie (r ≈ 100–110 mm): survives, pending a coupon.** It is
  in solid material, on a flat part of the meridian, low on the print, lightly loaded and accurate
  (±0.05° per seam). A plain cylindrical stud in a blind arc pocket is the simpler control and
  should be printed beside it.
- **Outer rail and the "gap held under 0.5 mm" claim: fixable, low odds.** Each item in §4.2 has a
  fix. Eleven seams times two fine sliding fits, all of which must work on every blade, is where
  the 70 % in R11 comes down. My figure for design A complete is 30–35 % [J].

---

## 5. Claim 4 — lap, twist and tail ear

### 5.1 Nesting and travel [C]

- **Closed: exact.** Each blade is the one below moved along the pin. Any shape nests with zero
  gap provided its thickness along the pin does not exceed the pitch. A twisted blade qualifies.
- **Part-way: no jam.** With h = c(r)·φ the interference is c(r)·θ′, uniform across the whole
  overlapped area and growing linearly from zero. There is no hump. The blades scrape under a
  load that rises from zero to its full value at open. The contact slope (0.02–0.04) is far below
  the friction angle, so the preload does not close the fan.
- **Forces: R11's table is reproduced.** With u_k = (k − 5.5)·δ and 0.026 N/mm, seam forces are
  0.14 → 0.47 N at δ = 1 mm and 0.29 → 0.94 N at 2 mm; end blades sit ±5.5 and ±11 mm off.

### 5.2 Where it is weak [C, J]

1. **End seams.** The end seams carry the least preload (0.14 N at δ = 1 mm) and the largest
   differential inertial load (up to 0.08 N at the nominal stroke, 0.18 N at a 3 Hz stroke). The
   margin is 1.8× nominal and 0.8× vigorous, not R11's "2–6×". δ = 2 mm restores it and doubles
   the staircase. Stiff guard blades are the better fix.
2. **The staircase is not small.** ±5.5 to ±11 mm at the tips is a quarter to a half of the
   meridian's ±20 mm design range, applied as a helix across the fan. It breaks the fan's
   left-right symmetry and adds 1–2° of pitch to every blade. The open shape then depends on blade
   stiffness and on creep, so the aerodynamic shape is no longer what the codec drew. It can be
   simulated as a rigid shape only if it is measured first.
3. **It needs a closed section.** The preload works because the blade resists untwisting 16× more
   than it resists bending. That is true of today's hollow closed section. A single thin skin is an
   open section and will untwist instead. **Twist preload and thin-skin blades exclude each
   other**, which neither report says.
4. **Hub reaction.** An end blade bent 11 mm carries 0.29 N at 0.2 m, a 0.057 N·m moment at a boss
   of 6 mm face radius: about 10 N of prying force. If the pin clamp gives less, the blade tilts at
   the hub instead of bending and the preload is lost at a ratio of 37:1. The design needs a
   specified clamp force of 10–20 N, which neither report sizes.
5. **Scatter.** The designed twist (1.1–2.3°, a 1–2 mm lean over a 51 mm wall) is the same size as
   the lean error I expect at the top of an on-edge wall. Whether the as-printed misfit is
   systematic is the question R11's coupon 0 asks. It is the right first question.
6. **Creep.** Stress is low (2.6 MPa at 11 mm). PLA loses 11–14 % in 500 s (R11's source) and I
   would expect 20–40 % over days at room temperature and most of it near 50 °C [M, J].
   Stored closed: no stress, no loss. Stored or displayed open, or left open in a warm car: the
   end blades take a set, the preload falls, and the closed stack then no longer nests cleanly.
   PETG is the better material for this concept.

### 5.3 The tail ear [C]

As described ("an ear on one side of each tail, stepped one layer along the pin, meets the next
tail's edge at full open") it does not assemble. The ear must stand 4.6 mm clear of the next
tail's edge when closed, so it needs an arm in its own blade's layer. The blade above is identical
and has the same arm in the layer the ear occupies. They collide in the closed stack. Any stop
between adjacent layers has to be a stud over a pocket (or a tab at the end of a notch). The
working version is a **stud in a blind arc pocket** in the solid tail or boss region, which R11
lists as T4 and rates low at r = 9 mm. At r = 20 mm it is ±0.29° per 0.1 mm, ±1.1 mm at the tip per
seam, about ±1° over 11 seams if the errors are random. That is acceptable only with the 8–10 mm
constant lap. A mid-span stop (§4.4) is three to five times more accurate and should be preferred.

### 5.4 Verdict

**Twist: survives the mathematics; fixable in practice** (closed-section blade, guard blades,
specified hub clamp, PETG, δ sized above the measured scatter). **Tail ear: fatal as drawn, fixable
as a stud, and second-best to a mid-span stop.** As a complete design, C is a seal by force with
no capture and a loose stop: about 45 % on seal and hold [J], below R11's 60 %.

---

## 6. Claim 5 — contradictions between R11 and R12

| # | Subject | R11 | R12 | Which holds |
|---|---|---|---|---|
| 1 | Can a blade hold a 1 mm interlocking edge? | No: today's blade is too soft; "the only route" is 8 blades, 5× stiffer each | Yes, on a blade 4–8× softer than today's | **R11.** §3.3. R12 never compares engagement with deflection |
| 2 | Do edge flanges cost stack? | Yes unless the body is thinned to 1.5 mm; lips ride on the neighbour's face (zero nominal gap, sliding contact) | No: flanges hang in the 2 mm between thin skins and never touch the neighbour (0.55 mm clearance) | Both are self-consistent and they are different designs. R11's seals by contact and needs preload; R12's has a built-in 0.55 mm gap and seals only at the flange sides |
| 3 | Can today's hollow blade be sealed by print? | Yes, first choice (two rails) | No: "the blades still bend apart between the stud and the tip"; ranked third, "heavy, leaky" | R12 is right for one rail, R11 for two rails that both work. R12 did not consider a second rail; R11 did not price the first choice's mass (245–270 g) |
| 4 | Mass of the recommended fan | About 245–270 g (not stated) | 85–128 g | A factor of 2–3 between two "top choices". The lower figure belongs to the design that fails §3 |
| 5 | Blade count as the stiffness lever | 8 blades of 3.75 mm, same 30 mm stack, 5× stiffer by thickness; seam angle 20.6°, folded width 85–90 mm | 8 thin dished blades, 2–3.5× by dish; seam angle 18°, tip 75 mm | **R12's geometry is wrong for a 144° fan.** Eight blades have seven seams: 20.6° each and a 79 mm chord before any overlap. 18° gives a 126° fan (12.5 % less sweep). R12's masses and widths for P4 are for the smaller fan. The dish arithmetic itself is right [C], but a 10–15° dish adds 39–59 mm to the folded depth |
| 6 | Alternative stacking | No order helps | Three decks fail the fold | They agree. No contradiction |
| 7 | Hub or tail bearing against tip lift | Cannot help: W0 says the hub was tight, so the 5 mm is bending | (Round 1) a tail cuts the tilt lever from 37:1 to 7:1 | **Unresolved, and both lean on an unmeasured number.** 0.1 mm of axial clearance, which a hand cannot feel as looseness, is 3.7 mm at the tip. The force behind the 5 mm lift was never measured and 0.026 N/mm is an estimate (my model: 0.017–0.022). The tail helps only the tilt share. One clamped-boss deflection test separates the two (§9, step 0) |

Two further exclusions the reports do not state: the rail needs a 2.5 mm blade and so cannot go on
R12's skin (§4.2); the twist needs a closed section and so cannot go on R12's skin either (§5.2).
**R11's three shortlisted designs all require roughly today's blade. R12's two leading designs
require abandoning it.** The reports do not share a main line; they share a pin.

---

## 7. Claim 6 — "a printed leaf cannot compete", and the TPU options

### 7.1 Tier 1 [C, J]

- The areal masses are right (0.2 mm PLA is 248 g/m²). But the printed leaf fan still comes out at
  62–72 g in R12's own table, the lightest folding option on it. Mass is not what removes it.
- Crease fatigue is. A 180° fold at 1 mm radius strains a 0.2 mm PETG layer 10 %; the one published
  test gives hundreds of folds. The specimens were thicker two-shell hinges and nobody has tested a
  single layer, so R12's 25-minute crease strip is worth printing. I expect it to fail.
- **Verdict: survives for Tier 1.**

### 7.2 Tier 2: is a rigid-rib and TPU-web fan under-rated? [C, J]

Yes.

- **Mass.** Web 0.0563 m² at 0.2 / 0.4 mm TPU is 13.6 / 27 g; with sticks stiffened as
  `8_verification.md` requires, 72–86 g (R12's Q1). The rigid-panel pleat with TPU hinges (Q2) is
  91–102 g.
- **Stop.** R11 dismisses TPU as too soft to stop anything, using a 0.4 × 15 mm strap
  (2.2 N/mm). A full-length web is 0.4 × 160 mm in section: about 40 N/mm per seam at 26 MPa, or
  15 N/mm at the datasheet's 9.2 MPa. The 1.4–2.9 N stop load stretches it 0.03–0.2 mm, under 0.1°
  per seam. **A full web is an adequate stop.**
- **Seal and hold:** by construction, with no tolerance to hold and no feature to engage.
- **Fold life:** over 2 million folds in the cited test. Not a concern.
- **The scoring.** R12 gives Q2 108.5 and Q3 112.5 against P2's 118, and says itself that if the
  Z-seam fails P2 drops about 19 points. §3 says it fails. By R12's own table the leaders are then
  Q3 and Q2, both Tier 2.

What actually threatens it:

1. **TPU on this printer.** Search summaries say the H2C's right hotend supports TPU 95A, that
   left-nozzle support has changed with firmware, and that 95A does not feed through the AMS
   [S-snippet]. Rigid on one nozzle and TPU on the right is the supported arrangement. Unverified
   on this machine; it is the long pole for every Tier-2 option and should be tested first (§9).
2. **It prints flat or not at all.** A web fan is printed open, in two 72° halves joined at a
   doubled stick. Printed flat, the fan's surface is flat or a developable cone. The S-shaped
   meridian of the current codec is not available. A cone (cupping) is, and cupping is what V1's
   optimizer found. The fully flat version scores zero on the signed objective by symmetry.
3. **Simulation.** Sticks with a membrane are the most expensive case. The rigid-panel pleat is
   rigid between hinges and defensible if the residual pleat angle is held.
4. **Set.** TPU stored folded for months takes a partial set; the fan may not open flat [M].
5. **LEDs.** A weaker host than a hollow blade.
6. **Peel at the TPU-to-rigid joint.** Flat bond strength is 0.4–5 MPa. Captured or interleaved
   joints are required; this is a common multi-material technique [J].

### 7.3 The TPU edge lip on rigid blades [C, J]

- The stiffness match is real: 0.03–0.18 N/mm over the seam against a blade at 0.02 N/mm. It is
  the only seal in either report that tolerates the 1–2 mm of misfit the printed fan actually has.
- R11 checks that the lip rides on the neighbour's face but not the direction. Opening drags the
  lip with the grain. **Closing drags it toward its own root, against the grain**, with TPU-on-PLA
  friction near 1. The buckling load of a 10 × 0.8 mm lip over 150 mm is about 1.5 N against about
  0.3 N of friction drag [C], a margin of 5, so it should not fold back, but stick-slip and squeal
  are likely. The coupon must cycle open and closed, not only flex the lip.
- The lip widens the folded fan by 8–10 mm and does not stop or hold. It needs the stop of §4.4.
- **Verdict: under-rated as a "fallback".** It is the most probable seal in either report.

---

## 8. What I could not break

### 8.1 Tier 2 (the survivor)

1. **Blade:** today's closed hollow section, about 2.5 mm, unchanged in construction.
2. **Planform:** constant 8–10 mm overlap, pin-centred arc tip (+6 to +12 % area). Whole fan about
   255–270 g with tails, one rail and the lips (lips about 1.5 g each [C]); inside the cap.
3. **Open stop and inboard tie:** one undercut arc rail, or a plain stud in a blind arc pocket, at
   r ≈ 100–110 mm. Shoe about 5 mm. Closed-side retention designed in.
4. **Seal:** co-printed TPU 95A lip, 8–10 × 0.6–0.8 mm, keyed into the covered edge, printed from
   the right nozzle.
5. **Hold:** the lip's 0.25–0.35 N per seam plus hub friction from a specified clamp force.
   Optional 1 mm twist if the coupons show the lip alone leaves visible gaps.

Why it resists attack: no feature depends on a clearance under 0.3 mm for the seal; the stop is in
solid material low on the print; the wide lap absorbs ±1° of stop error; the lip tolerates the
misfit that is actually measured. What can still kill it: TPU printing or peel on this machine,
lip noise or drag on closing, the rail coupon binding.

### 8.2 Tier 1 (the best attempt, not unbroken)

The same blade and lap, the same inner rail, and a 1.5–2 mm deflection-shaped twist in place of
the lip, with stiffer guard blades and PETG. It passes the visual test ("no light through") with
fair odds and the 0.3–0.5 mm aerodynamic test with poor ones, because nothing holds the outer
half of the seam except a force that the end seams barely have.

### 8.3 Probabilities [J]

| Outcome, after about three coupon rounds | Probability |
|---|---|
| Tier 1: stop within ±0.2° per seam, and seam gap ≤ 0.5 mm over ≥ 90 % of every seam, still true after a filmed hand stroke | **35 %** (25–45) |
| Tier 1, visual criterion only (stop works; no light through any seam) | 60 % |
| Tier 2 (§8.1), same strict criterion | **60 %** (50–70). Roughly 0.8 (TPU co-prints and bonds) × 0.85 (lip seals and survives cycling) × 0.85 (stop works) |
| At least one of Tier 1 or Tier 2, strict | about 70 % |
| R11's design A complete (two rails) | 30–35 % (R11: 70 %) |
| R12's Z-seam on a 0.45–0.84 mm skin, as a seal and tie | under 10 % (R12 gives no figure; R11 gave its stiffer variant 50 %) |
| Rigid-panel pleat with TPU hinges (Q2), sealed, stopped and folding | 55–65 %; it shares the TPU risk and gives up the meridian and the hollow section |

---

## 9. Corrected coupon list

Order is by what each result unblocks. Pass and fail criteria are written before printing.

| Step | Coupon | Change from the reports | Pass | Fail / kill |
|---|---|---|---|---|
| 0a | **No print: feeler check, closed against open,** two blades of fan 00 on a pin | Keep | Gaps open and not closed → misfit is systematic | Gaps both ways, differing by blade → twist must exceed the scatter |
| 0b | **No print: flatness and twist of four existing blades** on a flat plate (feeler under the edge at r = 110, 165, 220 mm) | **New.** The scatter decides whether rails or twist can work at all | Bow scatter ≤ 0.5 mm, twist scatter ≤ 0.5 mm across the chord | Scatter over 1 mm → Tier 1 seal is not credible; go to the lip |
| 0c | **No print: tip stiffness with a known weight (5 g), boss clamped in a vice, then on the pin stack** | **New** (it is on the W0 list and still not done). Separates bending from hub tilt and replaces the estimated 0.026 N/mm | A measured number; vice and stack agree within 30 % → bending | Stack is much softer than vice → hub tilt matters; tail and clamp become first-order |
| 0d | **No print: replicated seal-only wind test** (slack strips against fully taped against untaped; five alternating runs each, metronome, fixed distance) | **New here; already asked for on 2026-11-29.** Decides whether the aerodynamic seal is worth anything | Seal-only recovers at least half of the taped gain | Seal-only ≈ untaped → the aerodynamic criterion is dropped; only the visual one remains, and Tier 1 becomes much easier |
| 1 | **TPU material test** (20 min): PLA and PETG tabs with a co-printed TPU 95A strip, flat and keyed | **New, and moved to the front.** It gates every Tier-2 option | Prints from the right nozzle without a jam; keyed joint peels above 5 N per 20 mm | Will not print reliably after two attempts → Tier 2 is out and the choice is Tier 1 or Tier 3 |
| 2 | **Rail stubs** (six stubs, three clearances) at R = 105 mm | Keep, with changes: shoe 5 mm; add a closed-mouth snap; add a plain-stud-in-pocket pair as control; add 100 flick-opens | Slides by hand; stop repeats within ±0.1 mm; pull-off over 5 N; 1,000 cycles; survives 100 flicks; no audible rattle when shaken at 0.20 mm | Binds or needs over 0.3 mm; a wall or shoe breaks on a flick |
| 3 | **Three full-length blades, hollow section, constant 8 mm lap, arc tip, inner rail; one set flat, one set with 1.5 mm twist** | Replaces R11's twist set and the tail ear. About 8 h | Feeler: 0.5 mm does not enter along ≥ 90 % of both seams when open; 5 g on a tip does not open a seam; opens and closes freely; staircase and opening torque recorded | Twist set still gaps over 0.5 mm → Tier 1 seal fails; proceed on the lip |
| 4 | **TPU-lipped pair** on the step-3 blades (butt against keyed lip) | Moved up from last. Add shimmed gaps and direction | Light-tight with the pair shimmed 0, 1 and 2 mm apart; 500 open–close cycles with no lip flip, peel or squeal; opening force acceptable by hand | Lip peels, flips on closing, or grabs |
| 5 | **Outer rail variant** (tilted T at R = 195 mm with hoop rib) on one step-3 pair | New position: only if step 3 fails outboard and step 4 fails | Slides with the inner rail engaged; gap at the tip ≤ 0.5 mm | Binds, or the rib prints badly at the top of the wall |
| 6 | **Thin-skin seam coupon** (three blades, 0.45 and 0.84 mm, constant-overlap planform, flanges with and without a support interface) | Demoted. Kill criterion replaced: R12's "tip lift force at least twice the disengaged value" is too weak | Skin prints without holes; measured tip stiffness; seams stay hooked under a 3 g differential tip load and through a hand stroke filmed at 240 fps | Unhooks under 3 g or in the stroke (my prediction) → thin skin is a mass option only, with a lip or strip for the seal |
| 7 | **Lip strips** (hook-lip printability) | Fold into step 6; no separate print | — | — |
| 8 | **Three TPU-hinged rigid panels,** printed flat (30 min) | **New.** Prices the one architecture that is sealed by construction | 1,000 folds with no peel; lies flat when opened after a week folded | Peels or takes a set |
| 9 | **Dished against flat wide blade** | Parked. It answers a blade-count question that is the owner's to open, and nothing about seal, stop or hold | — | — |
| 10 | **Tail-ear stubs** | Dropped as drawn (§5.3). If a hub-level stop is wanted, print a stud in a blind arc pocket at r = 20 mm | Stop repeat within ±0.3° | Scatter over ±0.5° |
| 11 | **Full 12-blade fan of the winner,** then the replicated wind comparison against taped fan 00 | **New.** A three-blade coupon cannot show the staircase, the end seams or eleven fits working at once | Both criteria of §8.3 on all 11 seams | — |

Steps 0a–0d cost nothing and can reorder everything after them. Steps 1 and 2 are under two hours
together. Total before a full fan: about 16–18 h of printing.

---

## 10. Missing from both reports

1. **A hold-open.** With the domes superseded, nothing holds the fan against its stop while
   inertia pulls it toward closing. The wide lap makes this harmless for the seal; it still
   rattles, and it defeats any hook (§3.3).
2. **A hub clamp specification** (force, spring cap). The twist needs 10–20 N; the tilt lever is
   37:1.
3. **Measured blade straightness and stiffness.** Every tolerance argument in both reports rests on
   numbers nobody has measured (steps 0b, 0c).
4. **Evidence that the seal is worth anything in wind** (step 0d).
5. **Noise.** Clearance fits loaded in alternating directions at 2 Hz.
6. **Heat.** PLA rails, lips and twist in a 50 °C car. PETG is the safer material for every
   preloaded or sliding feature, at two-thirds of the modulus.
7. **Guard blades.** Stiffer end blades fix the end-seam margin, protect thin edges and are the
   natural place for a battery later. Both reports mention them in passing.
8. **Coupling to the optimizer.** Constant overlap fixes the planform taper to the seam angle;
   rails need a flat or known slope at their radius; twist makes the open shape depend on
   stiffness. These are constraints on AO and TO that neither report lists.
9. **Closed-side retention and the closed stop.**
10. **LEDs.** The rail groove, the hoop rib and the lip all compete for the 2.2–2.6 mm of section
    the V2.5 notes reserve for lights. Not checked here.

---

## 11. Claim 7 — is "pinned rigid blades remain the main line" motivated reasoning?

### 11.1 The strongest case that it is [J]

- **R12's ranking is carried by its own untested proposal.** The Z-seam gets seal 4, durability 3
  and risk 3 before a single print; the printed leaf gets durability 1 and risk 1 on one published
  test. Remove the Z-seam and R12's own sensitivity analysis puts Tier-2 options first.
- **Thirty of the 150 points reward the incumbent's assets** (AO richness, TO richness,
  simulability), and R12's closing argument lists "the project's code" among the things kept. None
  of these is an owner requirement. The owner asked for all-printed, folding, no gaps, wind per
  effort, comfort and a mass cap.
- **The simulator the ranking protects has never passed a physical check**, and it is not valid
  for the blade R12 recommends (first mode 5–9 Hz, §3.2).
- **R11 was scoped to the pinned family** and so could only return a pinned answer. Its three
  designs all need today's blade, at 245–270 g per fan.
- **The one architecture that has demonstrably failed on seal, stop and hold is the pinned one.**
  Every continuous-surface fan solves all three by construction.
- **Tier 2 was treated as a fallback in both reports** although the owner's rule ranks it ahead of
  any non-printed part, and although it is where the unbroken solutions are.

### 11.2 What survives of the verdict [J]

- Under **Tier 1**, the verdict stands by elimination: PLA and PETG creases fail, knuckle hinges
  are thick, tile mail leaks. Pinned blades are the only single-material family left. Their odds
  of sealing are about one in three.
- Under **Tier 2**, the verdict is not established. A TPU-hinged rigid-panel pleat is sealed,
  stopped and held by construction at about 100 g. It gives up the S-meridian, the hollow section
  for lights and the existing codec, and it shares the TPU risk.

### 11.3 What I would bet on

Pinned blades, **in the Tier-2 form of §8.1**, as the main line: today's hollow blade, wide lap,
mid-span printed stop, TPU lip. It changes the least, keeps the meridian and the light host, and
needs one new material rather than a new mechanism. I would **not** bet on the thin-skin Z-seam
blade, and R12's 85–128 g should not be carried forward as the expected mass of a sealed printed
fan; the honest figure is 255–270 g, with mass reduction left to TO inside the closed section.

I would run the TPU-hinged panel coupon (step 8) alongside, because if the lip fails on drag or
noise while TPU itself prints well, the panel pleat is the next all-printed design and Tier 3 is
not yet justified. If TPU does not print on this machine at all, both Tier-2 routes close together,
Tier 1 has about a one-in-three chance on the strict criterion, and the owner's rule then admits
the glued strip.

---

## 12. Calculation, sourced fact and judgement

- **Calculation:** the leak table and its pressure scaling; Womersley number and added-mass
  pressure; the beam table (stiffness, frequency, deflections) and the Z-section sideways
  correction; relative seam motion scaled from the 2026-11-29 model; the constant-overlap
  condition for flanges and the planform table; shoe against overlap; hoop-rib mass; arc lean on
  the print; twist forces, end-seam margin and hub prying force; the tail-ear collision; the web's
  stop stiffness; lip buckling against friction; the 8-blade seam angle. All use beam and
  slot-flow models. The inputs 0.026 N/mm, the 0.4–1.7 mm relative gaps and the 0–0.08 N
  differential load are the repo's own unmeasured model values.
- **Read from the repo:** STL extents and meridian slopes (one probe of the 2026-11-23 blade 00
  file), build JSON values, W0 readings, the 2026-11-29 findings.
- **Sourced, search summaries only:** printed PLA friction and wear against other counterfaces
  (no PLA-on-PLA study found); TPU support on the H2C hotends; perforated plates in oscillating
  flow. None of these pages was read.
- **From memory:** the porous-plate threshold near 2 % open area; the Archard wear coefficient;
  long-term PLA relaxation; TPU set.
- **Judgement:** every probability, every "survives / fixable / fatal", the coupon order and
  thresholds, the expectation of rattle and squeal, and §11.
- **Not done:** no print, no measurement, no CAD of any feature. The rail, flange and ear findings
  are geometric arguments, not interference checks on a model. The meridian slope was probed on
  blade 00 only.

## Sources (search summaries; pages not read)

- Printed PLA tribology: https://pmc.ncbi.nlm.nih.gov/articles/PMC7361995/ ,
  https://pmc.ncbi.nlm.nih.gov/articles/PMC11397883
- H2C and TPU: https://wiki.bambulab.com/en/h2/manual/soft-and-hard-filament-multi-material-printing-guide ,
  https://forum.bambulab.com/t/h2c-vortek-and-tpu/222682 ,
  https://forum.bambulab.com/t/tpu-not-supported-in-left-hotend/172219 ,
  https://wiki.bambulab.com/en/knowledge-sharing/tpu-printing-guide
- Perforated plates at low Keulegan–Carpenter number:
  https://strathprints.strath.ac.uk/80308/1/Ezoji_etal_OE_2022_Hydrodynamic_damping_of_solid_and_perforated_heave_plates_oscillating_at_low_KC_number.pdf
