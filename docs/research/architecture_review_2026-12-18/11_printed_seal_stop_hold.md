# 11. Can printed features alone seal, stop and hold a pinned-blade folding fan?

Date: 2026-12-18. Scope: design study and prior art, with the blade geometry treated as open
(outline, overlap, thickness, hub, stacking, print orientation). No measurement was added and nothing
here is a decision.

**Evidence tags** used throughout:

- **[C]** calculation done for this report (throwaway script, not kept in the repo; formulas given).
- **[S]** sourced from a page fetched in this session (listed under Sources).
- **[S-snippet]** sourced from a search-result snippet only; the page was not read.
- **[R]** taken from the repo (W0 log, ADRs, the 2026-11-29 seam reports).
- **[J]** judgement.

Requirement tiers (owner): Tier 1 = one material (PLA or PETG) plus the pin; Tier 2 = rigid plastic
plus TPU in one print; Tier 3 = non-printed parts. The printer is a Bambu Lab H2C with two nozzles and
a build volume of about 330 × 320 × 325 mm (about 300 × 320 mm with both nozzles), so Tier 2 is
available; TPU handling on this machine is not verified (§5.4).

---

## 0. Answer in brief

1. **The seam does not need contact.** With at least 4–6 mm of overlap, a face-to-face gap of
   **0.3 mm leaks under 1 %** of the air the fan sweeps, and **0.5 mm leaks 1–3 %**, at 5–20 Pa [C].
   Above about 1 mm the overlap stops helping and the seam leaks like an open slot, about 5 % per
   millimetre of gap. So "sealed" means *a held gap of 0.5 mm or less over 4 mm or more of overlap*.
   The real problem is the hold and the stop, not the seal.
2. **Three kinematic facts decide which printed features can work** (§1): any blade shape nests
   closed, and only the non-axisymmetric part of the shape decides what happens open; features on
   arcs about the pin slide freely and can capture, but cannot seal; and the blade is 100–2000×
   softer than any printed PLA lip, so the blade is the spring and a lip is a spacer.
3. **Ranked Tier-1 shortlist** (§7):
   - **A. Lap and rail.** Constant 8–10 mm overlap to the tip, two undercut arc rails (T-section, at
     about r = 110 and 195 mm) that capture each pair at every fold angle, and the closed end of the
     inner groove as the open stop. The rail section lies in the layer plane of the on-edge print, so
     the undercut costs no overhang.
   - **B. Hook-lip blade.** A raised lip along each long edge (up on one, down on the other). The lips
     seal as two line contacts and stop the fan when they meet, to about ±0.05° per seam. Needs either
     1 mm more stack per blade or a thinner body, and a preload to stay engaged.
   - **C. Lap, twist and tail ear.** Wider overlap, a 1–2° designed twist that makes neighbours press
     on each other when open (0.15–0.9 N per seam) and nest stress-free when closed, and a stop ear on
     the tail. No fine features, but the hold is a force, not a capture.
4. **Verdict:** a fully printed, single-material, sealed, stopped, folding pinned-blade fan is
   **plausible only with a redesign** of the planform (overlap and tip shape), of where the stop sits
   (mid-span, not the hub, not domes), and with local solid bands for the rails. It is **not plausible
   as a retrofit** to the V1 blade, which agrees with the 2026-11-29 reports. Three coupon prints of
   2–4 hours each would prove or kill it (§7.3). TPU (Tier 2) is a fallback for the seal only.

---

## 1. Four facts that sort the concepts

### 1.1 Any shape nests closed; only the non-axisymmetric part matters open [C]

Blades are identical and each is the one below turned about the pin by the seam angle θ and lifted by
the hub pitch p. Write a blade's mid-surface height as z = f(r) + h(r, φ), where φ is the angle across
the blade measured from its own centreline, f is the axisymmetric part (the present meridian curve)
and h is everything else.

- **Closed (θ = 0):** the upper blade is the lower one shifted along the pin. Two identical height
  fields always nest, whatever f and h are, as long as the blade's thickness along the pin is no more
  than p everywhere. *A surface of revolution is not needed to nest closed.*
- **Open by θ′:** inside the overlap, the face-to-face gap is

  gap(r, φ) = (p − t_z) + h(r, φ − θ′) − h(r, φ)

  where t_z is the thickness along the pin. The f term cancels. A negative value is interference:
  the blades must bend apart by that much, and they press on each other.

Consequences:

- The present blade (h = 0, t_z = p at the boss) is designed for zero gap at every angle. The
  measured millimetre gaps are therefore print error or thinning: either t_z < p outboard (the
  "thin-20pct" build is 20 % thinner than the boss pitch in places), or an as-printed bow or twist,
  which is an unintended h. A systematic bow nests closed and gaps open, which is what W0 reports
  [R, J]. This is checkable on fan 00: closed-stack gaps versus open gaps.
- h is a free design variable. Three useful choices:

  | Pre-shape | h(r, φ) | Open interference | During travel | Verdict |
  |---|---|---|---|---|
  | **Twist (washout about the blade axis)** | c(r)·φ | c(r)·θ, uniform across the overlap | grows linearly from 0 (closed) to full (open) | Works; §3.2 |
  | **Transverse camber** | a(r)·φ² | a·θ·ε at one overlap edge, gap at the other (ε = angular overlap) | peaks mid-travel at the full sagitta, then falls | A hump to push through; too violent at useful sizes; §3.6 |
  | **Edge joggle (raised edge strip)** | step s near one edge | s | constant s until the last few degrees of closing | Same as a lip; §3.3 |

- A **constant-pitch helicoid** (c independent of r) does the opposite of what is wanted: it is
  stress-free open only if the hub pitch is p = t + cθ, and then the closed stack is loose.
  The twist must grow from zero at the hub.

### 1.2 Arc features slide and capture but do not seal; radial features seal and stop but sweep [C]

- A feature whose cross-section is constant along a circle about the pin is part of f. It nests at
  every angle and adds no stack height. If its section is undercut (T or dovetail), it also holds the
  blades together along the pin at every angle.
- Seam leakage runs *across* the overlap, that is, along those circles. An arc ridge is parallel to
  the leak and does nothing to it. **Arc tongue-and-groove is a hold and a guide, not a seal.**
- A ridge that blocks the leak must run along the seam, roughly radially. That is part of h, so it
  sweeps the neighbour's face while the fan closes. It costs its own height s in stack pitch, unless
  the blade body is thinned by s, or it is recessed into a groove (which is then a click, held only by
  blade stiffness).
- "Hooks that wrap the edge" stay impossible (2026-11-29 challenge, §D). Facing lips inside the
  overlap do engage, and that is the one workable radial feature (§3.3).

### 1.3 The blade is the spring [C]

Stiffness of a thin printed lip, cantilevered across its width b, per millimetre of seam:
k = E·t³/(4·b³). Over a 150 mm seam:

| Lip (thickness 0.45 mm) | PLA, E = 3 GPa | PETG, 2 GPa | TPU 95A, 9.2 MPa (Bambu datasheet [S]) | Strain at 2 mm deflection |
|---|---|---|---|---|
| b = 6 mm | 47 N/mm | 32 N/mm | 0.15 N/mm | 3.8 % |
| b = 10 mm | 10 N/mm | 6.8 N/mm | 0.03 N/mm | 1.4 % |
| b = 15 mm | 3.0 N/mm | 2.0 N/mm | 0.009 N/mm | 0.6 % |

The blade's own tip stiffness is 0.026 N/mm [R]. A PLA or PETG lip is 100–2000× stiffer than the
blade it is supposed to seal against, so it does not deflect: it lifts the neighbouring blade. A
6 mm PLA lip asked to deflect 2 mm would also exceed PLA's working strain, and printed PLA hinges
fail after about 160 folds (§5.4). Air pressure of a few
pascals on a 10 mm lip is about 0.01 N over the whole seam and cannot seat anything rigid.

So in one material, **every lip, fin, comb or brush is a rigid spacer, and the only spring available is
the blade's bending.** Only TPU gives a lip whose stiffness is in the blade's range (§5).

### 1.4 A stop near the pin is both heavily loaded and inaccurate [C]

For the stated stop moment of 0.2–0.4 N·m [R, from the brief], and a print tolerance of ±0.1 mm on
the stop face:

| Stop radius (mm) | Load (N) | Angular error per seam | Error at the tip | Relative slide at that radius |
|---|---|---|---|---|
| 6 (boss face) | 33–67 | ±0.95° | ±3.7 mm | 1.4 mm |
| 9 | 22–44 | ±0.64° | ±2.4 mm | 2.1 mm |
| 15 | 13–27 | ±0.38° | ±1.5 mm | 3.4 mm |
| 20 (tail) | 10–20 | ±0.29° | ±1.1 mm | 4.6 mm |
| 60 | 3.3–6.7 | ±0.10° | ±0.37 mm | 13.7 mm |
| 100 | 2–4 | ±0.06° | ±0.22 mm | 22.8 mm |
| 150 | 1.3–2.7 | ±0.04° | ±0.15 mm | 34.3 mm |

The V1 over-opening that erased the tip overlap was about 0.19° per seam [R]. A hub stop cannot hold
that; a stop at r ≥ 60 mm can. Both the load and the accuracy argue for a mid-span stop. A hub or tail
stop is acceptable only if the tip overlap is large enough to absorb about ±1–2 mm.

---

## 2. Leakage reality check

### 2.1 Model [C]

- Leak path: in through the face-to-face gap g at one blade's edge, across the overlap length L,
  out at the other blade's edge. Seam length W.
- Pressure drop = viscous term + entry and exit loss:
  Δp = 12·μ·L·u/g² + K·ρ·u²/2, with K = 1.5, μ = 1.81×10⁻⁵ Pa·s, ρ = 1.2 kg/m³. This is the
  parallel-plate crack-flow equation of Baker, Sharples and Ward (1987) [S]. Solve for the mean velocity u; leak Q = u·g·W.
- Pressure across the fan: dynamic pressure at 2.5 m/s is 3.75 Pa. Published drag coefficients for
  an oscillating flat plate are Cd = max(10·KC^(−1/3), 1.95) [S]; at this stroke KC is about 3–6, so
  Cd is about 5.5–7 for a two-dimensional plate, an upper bound for a finite pivoting fan. Δp is
  then 7–25 Pa at the tip and a quarter of that at mid-span. The table uses 2–20 Pa applied over the
  whole seam, which overstates the leak.
- The loss coefficient K = 1.5 is the measured value for a straight-through crack; each 90° bend adds
  about 1 [S]. The seam path turns twice, so K = 1.5 also overstates the leak at larger gaps. The
  reference's tests covered gaps of 0.38 mm and up; below that the viscous term dominates and is
  exact for laminar flow.
- Reference flow: the volume the open fan sweeps at mid-stroke. Area 0.060 m² (144°, r = 20–220 mm),
  tip speed 2.5 m/s, rotation about the pin: 0.10 m³/s.
- 11 seams, W = 180 mm each.

### 2.2 Result: leak as a percentage of swept flow [C]

At Δp = 10 Pa:

| Overlap L | g = 0.1 mm | 0.2 | 0.3 | 0.5 | 0.75 | 1.0 | 1.5 | 2 | 3 | 5 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 mm | 0.04 | 0.34 | 0.94 | 2.5 | 4.3 | 6.1 | 9.5 | 13 | 19 | 32 |
| 4 mm | 0.02 | 0.18 | 0.56 | 1.9 | 3.8 | 5.6 | 9.2 | 13 | 19 | 32 |
| 6 mm | 0.01 | 0.12 | 0.39 | 1.5 | 3.4 | 5.3 | 8.9 | 12 | 19 | 32 |
| 8 mm | 0.01 | 0.09 | 0.30 | 1.2 | 3.0 | 4.9 | 8.6 | 12 | 19 | 32 |
| 12 mm | 0.01 | 0.06 | 0.20 | 0.9 | 2.4 | 4.3 | 8.1 | 12 | 19 | 32 |

The same at other pressures, for L = 6 mm:

| Δp | g = 0.2 mm | 0.3 | 0.5 | 1.0 | 2 | 5 |
|---|---|---|---|---|---|---|
| 2 Pa | 0.02 | 0.08 | 0.35 | 1.8 | 5.2 | 14 |
| 5 Pa | 0.06 | 0.20 | 0.82 | 3.4 | 8.5 | 23 |
| 10 Pa | 0.12 | 0.39 | 1.5 | 5.3 | 12 | 32 |
| 20 Pa | 0.24 | 0.75 | 2.6 | 7.9 | 18 | 46 |

The specific question, **0.3 mm gap with 6 mm overlap**: u = 0.34 m/s at 5 Pa (0.66 m/s at 10 Pa),
Reynolds number 14–26, 96–98 % of the pressure drop is viscous, 0.018–0.036 L/s per seam,
**0.2–0.4 % of the swept flow for all 11 seams. Effectively sealed.**

### 2.3 Reading [C, J]

- **Viscous regime, g ≤ 0.3 mm:** leak goes as g³/L. Overlap length matters and the leak is under
  1 % with L ≥ 2 mm at 10 Pa. Contact adds nothing measurable.
- **Transition, g = 0.5 mm:** 1–3 %. Still below anything the hand-swung wind test can resolve
  (run-to-run spread about 0.2 m/s in 3–3.8 m/s, roughly 6 % [R]).
- **Orifice regime, g ≥ 1 mm:** leak goes as g and the overlap is irrelevant (12 mm of overlap takes
  5.3 % to 4.3 %). Each millimetre of gap is about 3.3 % geometric open area and 5 % leak.
  Labyrinth grooves help only here, by adding loss per groove; they do not help below 0.5 mm.
- **Threshold: sealing stops mattering at g ≈ 0.5 mm with L ≥ 4 mm** (≤ 3 %); 0.3 mm gives margin
  for the stronger pressure at the tip. This is a volume ratio. The effect on wind is at most of the
  same size, because a flat plate of this size already spills air round its whole perimeter [J].
- **What this says about V1:** gaps of 3–5 mm near the tips would leak 20–30 % if they ran the full
  seam, so the present fan is far above the threshold. But the cure is to hold the gap under 0.5 mm,
  which is a *hold* requirement at FDM tolerance (0.1–0.2 mm), not a contact seal.
- **Zero-overlap slot (over-opened tip):** an in-plane slot is an orifice at any width. Keep at least
  4 mm of overlap at the tip after stop tolerance.

---

## 3. Tier-1 concepts: sealing the seam

Checklist for each: fold compatibility, added stack, printability on edge, strength, wear, mass, aero
surface.

### 3.1 S1: designed overlap with a controlled gap ("lap seal")

**Geometry [C].** Overlap at radius r is width(r) − 2r·sin(θ/2). The V1 trapezoid loses overlap
toward the tip. Options, all with the 12 mm boss width:

| Tip width | Seam angle | Overlap at r = 100 / 150 / 200 / 220 mm | Blade area vs V1 | Open angle |
|---|---|---|---|---|
| 51 mm (V1) | 13.09° | 6.9 / 4.4 / 1.9 / 0.8 | 1.00 | 144° |
| 51 mm | 12.0° | 8.8 / 7.2 / 5.6 / 5.0 | 1.00 | 132° |
| 56 mm | 13.09° | 9.2 / 7.8 / 6.4 / 5.8 | 1.08 | 144° |
| 60 mm | 13.09° | 11.0 / 10.5 / 10.0 / 9.8 | 1.14 | 144° |
| 62 mm | 13.09° | 11.9 all along (constant) | 1.18 | 144° |

A thirteenth blade at 12° (12 seams, 144°) gives the 12° row at +8 % mass and +2.5 mm stack. The
tip should also become a pin-centred arc, so that tip features are possible (2026-11-29 challenge,
§F).

- **Fold:** unaffected. **Stack:** none. **Print:** nothing new. **Wear:** none (no contact needed).
- **Mass:** +8 to +18 % of blade area unless the open angle drops. Added area is at the tip, where
  both the wind and the inertia are made, so this is a real trade [J].
- **Aero:** a back-facing step of one blade thickness per seam, as now.
- **Limit:** it seals only while something holds g ≤ 0.5 mm. On its own it changes nothing, because
  the V1 gaps are millimetres. **S1 is necessary and not sufficient.**

### 3.2 S2: twist preload (nests closed, presses open)

**Geometry [C].** Add h = c(r)·φ. Interference at full open is δ(r) = c(r)·θ, uniform across the
overlap. For δ at the tip:

| Tip interference δ | c at tip | Rise across the 51 mm tip chord | Tip twist |
|---|---|---|---|
| 1 mm | 4.4 mm/rad | 1.0 mm | 1.1° |
| 2 mm | 8.8 mm/rad | 2.0 mm | 2.3° |
| 3 mm | 13.1 mm/rad | 3.0 mm | 3.4° |

For even contact pressure along the seam, δ(r) should follow the deflection shape of a cantilever
under a uniform line load, δ(r) ∝ r²(6L² − 4Lr + r²), not a straight line; a linear twist puts the
contact force inboard, where the blade is 8–60× stiffer.

**How the stack takes it up [C].** Each interior blade is pushed up near one edge by the blade below
and down near the other edge by the blade above. The blade's torsional stiffness (thin closed
section, about 0.4 N/mm at the edges) is about 16× its bending stiffness (0.026 N/mm), so the blades
do not untwist. The interference accumulates instead: blade k sits k·δ higher at the tip than the
hub pitch alone would put it, and the open fan becomes a shallow spiral staircase. With the measured
0.026 N/mm:

| δ | Contact force, end seams → centre seams | Extra tip offset of the end blades |
|---|---|---|
| 1 mm | 0.14 → 0.47 N | ±5.5 mm |
| 2 mm | 0.29 → 0.94 N | ±11 mm |
| 3 mm | 0.43 → 1.40 N | ±16.5 mm |

Against this, the modelled dynamic load that separates a pair is 0–0.08 N inertial and about 0.02 N
aerodynamic [R]. A 1 mm twist already holds every seam closed with a margin of 2–6×; stiffer end
blades (guards) raise the end-seam forces further.

- **Fold:** continuous, no jam. The contact slope is c/r ≈ 0.02–0.04, far below the friction angle,
  so the preload does not push the fan closed. Opening torque from friction at μ = 0.35 is about
  0.06 N·m at δ = 2 mm (0.3 N at mid-blade), felt as a firmer opening over the last half of travel.
- **Stack:** none. The blades are stress-free when closed, so **creep only acts while the fan is
  open**; store it closed. Bending stress at 11 mm tip deflection is about 2.5 MPa, small for PLA.
- **Print:** a 1–3° twist on an on-edge blade is a 1–3 mm lean over 51 mm. No overhang issue.
- **Wear:** face-on-face sliding under 0.1–1 N. Low [J].
- **Aero:** the open fan gains 5–11 mm of helical rise edge to edge, and each blade 1–2° of pitch.
  Small, but it is an asymmetry between the two stroke directions and should be noted in any
  flip test [J].
- **Risks:** the hand of the twist must match the stacking order (the wrong hand opens every seam).
  If the as-printed gaps are random rather than systematic, δ must exceed the scatter. The staircase
  offset is visible at δ ≥ 2 mm.
- **Role:** this is the Tier-1 answer to "blades do not lie against each other". It is a hold by
  force, and it seals with S1.

### 3.3 S3: hook lips along the edges (the Z-section blade)

**Geometry [C].** Looking at a seam with B below and A above: B carries an up-standing lip of height
s and width b along its covered edge; A carries a down-hanging lip of the same size along its own
covered edge. Every blade has both: up-lip on one long edge, down-lip on the other. This is the
"inturned margins slidably interlocked" of US 2,425,789, in rigid plastic.

- Hub pitch p = t_body + s. In the closed stack each blade rests on the lips.
- While opening, each lip rides on the neighbour's smooth face (a surface of revolution, so the lip
  stays in contact at every angle). At full open the two lips meet, inner face to inner face, at an
  overlap of exactly 2b. That is the **open stop**, and the two lip lines with a pocket between them
  are a **two-stage seal** at zero nominal gap.
- Suggested: s = 1.0 mm, b = 3 mm, open overlap 6–8 mm, inner faces vertical or undercut by 5–15°
  so the stop load pulls the pair together rather than apart.

**Stack cost and the two ways to pay it.**

- Keep the 2.5 mm body: pitch 3.5 mm, stack 30 → 42 mm. This is the 2026-11-29 objection, and it
  stands for a retrofit.
- Or thin the body where it is covered: t_body = 1.5 mm, pitch stays 2.5 mm, stack stays 30 mm. The
  lips then act as edge flanges. Rough second moment for a 40 mm chord: thin body 11 mm⁴ plus lips
  9 mm⁴, against 35–50 mm⁴ now, so about half the bending stiffness, at lower mass [C]. This fits the
  review's "thin pinned blades" family, but it is a blade redesign, and the thinner body must stay a
  shell (it is not a proposal to fill anything).
- Or s = 0.5 mm: pitch 3.0 mm, stack 36 mm, engagement only 0.5 mm.

Checklist:

- **Print (on edge):** the lip on the bed edge is a 1 mm foot along the first layers; it prints
  cleanly and replaces the brim. Its inner face points up, so an undercut there is free. The lip on
  the top edge is a 1 mm ledge at the top of a 51 mm wall: chamfer the outer side at 45°; the inner
  (stop) face points down and is a 1 mm flat overhang. That is the one doubtful feature. Options: accept
  0.2–0.3 mm of sag (which leans the right way for a hook); or use the second nozzle for a
  dissimilar-material support interface under that lip (§5.5).
- **Stop strength:** 1–4 N spread along 150 mm of lip. Negligible stress. Accuracy ±0.03–0.06° per
  seam (§1.4).
- **Does it stay engaged?** A vertical or undercut face does not cam the blades apart, unlike a dome.
  But with 1 mm of engagement and a blade that lifts 5 mm under 0.13 N, a knock can still unhook a
  seam. It needs S2 preload or a capture (§4.1) to be dependable [J].
- **Wear:** two line contacts sliding the full travel on every cycle, under whatever preload there is.
  PLA on PLA; the lips will polish and lose a few hundredths. Acceptable for a 0.3 mm leak budget [J].
- **Aero:** the up-lip adds a 1 mm ridge at one edge of each blade on the front; the down-lip is
  hidden in the overlap at open.

### 3.4 S4: arc tongue-and-groove

Covered by §1.2: free to slide, no stack cost, **no sealing value**, because the leak runs along it.
Its value is as a hold when undercut (§4.1), and as a radial guide that stops blades racking on a
loose pin.

### 3.5 S5–S6: thin compliant lips, fins, brush or comb seals in PLA or PETG

Rejected for Tier 1 on the numbers in §1.3.

- A single-wall lip stiff enough to print is 100–2000× stiffer than the blade. It behaves exactly like
  the rigid lip of §3.3 and brings its stack cost.
- To be soft enough it would need b ≥ 15 mm at 0.45 mm, which is the blade's own edge made into a
  flap; it still cannot be seated by pressure, and it flutters [J].
- Bristles or comb teeth have the same stiffness per millimetre of seam as a solid lip of the same
  thickness and length (halve it for 50 % fill). To fold flat they must bend through 90° at a radius
  near their own thickness, which is 20–50 % strain. They break (PLA hinges: about 160 folds, §5.4).

### 3.6 S7: other pre-shapes and labyrinth grooves

- **Transverse camber** (a·φ²). It nests closed and would stiffen each blade like a tape measure,
  which is attractive. But the interference mid-travel equals the full sagitta, on every seam at
  once: for 2 mm of open preload with 6 mm overlap the sagitta is about 5 mm and the stack must spread
  by tens of millimetres half-way through opening [C]. A small camber (sagitta ≤ 1 mm) gives a mild
  over-centre "pop" toward open and could replace the click, but not the hold. Parked.
- **Radial grooves recessed in the overlap faces** (a labyrinth that does not sweep, because it is
  below the face). Each groove adds roughly one velocity head of loss. That only matters above
  g ≈ 0.75 mm, where the design has already failed. Not worth the print detail.

---

## 4. Tier-1 concepts: out-of-plane hold and open stop

### 4.1 H1 + T2: undercut arc rail with a groove-end stop (the main candidate)

**Geometry [C, J].**

- On every blade, at the same radius R: a T-section (or dovetail) **groove** in the front face,
  running the full chord along the circle of radius R about the pin; and a short T-section **shoe**
  (8–10 mm of arc) on the back face, placed inside the open overlap near the covered edge.
- A's shoe rides in B's groove at every fold angle. Closed, the shoe sits in the groove under itself;
  there is **no added stack**.
- The groove is **closed at the end nearest B's covered edge**. The shoe reaches that end at full
  open: this is the **open stop**, at radius R.
- The groove is **open at the other edge** for assembly: with the blades on the pin, turn A a few
  degrees past closed, and the shoe enters. A closed-side stop (a snap bump at the groove mouth, a tail
  ear as in §4.3, or the guards) then keeps it in.
- Two radii: **R₁ ≈ 110 mm** (stop and inboard hold) and **R₂ ≈ 190–200 mm** (tip hold; the outer
  groove needs no closed end). The outer rail needs ≥ 8 mm of tip overlap, so this concept requires S1.
- Section, sized for a 0.4 mm nozzle: neck 1.2 mm, head 2.2 mm wide × 0.7 mm, total 1.3 mm proud;
  groove lips 0.6–0.8 mm thick; clearance 0.20–0.25 mm per side, both across the rail and along the
  pin (start values from the sliding-fit guidance in §6.4).
- Local structure: groove 1.3 mm deep in a 2.5 mm blade leaves a 1.2 mm floor. Where the blade is a
  hollow shell (r ≳ 150 mm), the rail needs a **solid band about 6 mm wide along the arc**, a hoop
  rib of roughly 0.3–0.4 g per band. Nothing else changes in the hollow. It is a blind groove, not a
  through-hole.

**Why it suits this print.** Printed on edge, the radial direction lies along the bed and the arc
runs nearly vertically, so the rail's T cross-section lies **in the layer plane**. The undercut is
drawn by the nozzle path, with no overhang at all, and the separating load is carried in-plane, not
across layers. Flat printing would turn the same undercut into an unsupported overhang.

**Numbers [C].**

- Hold strength: head shear area about 11 mm² and groove-lip bending both give tens of newtons before
  damage (lip stress about 5 MPa at 10 N). The need is 0.1 N in use and a few newtons in handling.
- Residual gap: the axial clearance, 0.20–0.25 mm at the rails. Between and beyond them the blade is a
  short cantilever: a rail at 195 mm leaves 25 mm of tip, more than 1000× stiffer than the whole
  blade; between hub, R₁ and R₂ the spans are 85–110 mm, 8–30× stiffer. So the gap stays inside the
  0.3–0.5 mm budget along the seam if the as-printed bow over a 100 mm span is under about 0.25 mm
  [J, to be measured on the coupon].
- Stop: 2–4 N on the shoe end at R₁ = 110 mm; ±0.05° per seam.
- Binding: both members are centred on the same pin and are the same print, so shrink errors in R
  largely cancel between a shoe and a groove. The blades are soft, so a slightly bowed blade follows
  the rail rather than jamming it [J].

Checklist:

- **Fold:** free at every angle. **Stack:** none. **Mass:** +0.5–1 g per blade.
- **Wear:** PLA on PLA at light load, 34–45 mm of slide per cycle. Expect the clearance to open by
  hundredths over thousands of cycles and fine dust at first [J; see §6.4 for what was found].
- **Aero:** when open, the grooves show on the front as two 2.4 mm arc slots per blade and the shoes
  are hidden in the overlap. The slots run across the span, not through the blade.
- **Risks:** fine-feature accuracy on a tall thin wall (the top of an on-edge blade is the least
  accurate part of the print); grit; assembly needs the turn-past-closed step; the closed-side
  retention has to be designed.

### 4.2 H2: lips that hook near full open

This is S3 with undercut inner faces. It holds only at full open and only by up to 1 mm of
engagement. Any closing slip larger than the undercut releases it. It is a useful addition to S3
and not a hold on its own.

### 4.3 T3: stop ear on the tail

- The 22 mm tail moves 4.6 mm relative to its neighbour's tail at r = 20 mm. An ear on one side of
  each tail, stepped one layer along the pin, meets the next tail's edge at full open.
- Load 10–20 N on roughly 20 mm² of PLA in bearing: about 1 MPa. Strong.
- Accuracy ±0.3° per seam per 0.1 mm, that is ±1.1 mm at the tip. Acceptable only with a tip
  overlap of 8 mm or more. The systematic part can be tuned from one coupon.
- Print: put the ear on the bed-side edge, where it is an L-shaped foot on the first layers.
- It is in the hand, away from the aerodynamic surface, and widens the grip by about 7 mm on one
  side. A second ear on the other side gives a closed stop.

### 4.4 T4–T6: hub-level stops

- **Dog teeth or a stud in a blind arc pocket on the boss faces.** At R = 9 mm: 22–44 N, travel
  2.1 mm, ±0.64° per seam. Strength is achievable (a 3 × 2.5 mm tooth carries 44 N at 6 MPa), but the
  accuracy is not, and on an on-edge print the teeth are overhangs on a vertical face. It also needs a
  hub of 25–30 mm diameter, and the hub already hurts the palm [R].
- **Keyed pin with per-blade limits.** With identical blades, a plain key gives every blade the same
  range, which is wrong: blade k must turn k·θ. It works only as a stepped drum (a printed hub whose
  slot is a different arc at each layer), or with 12 different blades. Position error is absolute
  (not cumulative) but ±0.6–0.8° per seam at a 10 mm drum. Low.
- **Guard-blade end stops.** They limit the total angle only and leave the split between seams to the
  detents. Not needed once each seam has its own stop.

### 4.5 T7: print-in-place links and a printed ribbon

- A print-in-place linkage needs the assembly printed flat in its working layers. A stack of 12
  curved blades printed on edge cannot be printed assembled.
- **Printed ribbon (Tier 1 fallback).** The glued film strip of ADR-0010 can be printed: a
  one- or two-layer strap (0.2–0.3 mm PETG, printed flat) with a T-bar at each end that slides into a
  blind keyhole pocket near each blade edge, placed by the half-pitch rule. It stops, covers the seam
  and needs no glue. Costs: 0.2–0.3 mm per seam in the folded stack, a crease that the closed blades
  press flat (bend strain t/2R: a 0.2 mm strap folded to a 1 mm radius sees 10 %; printed PETG hinges
  lasted about 860 full folds and PLA about 160 in the one published test found, §5.4), and 22 small
  parts. In TPU the same strap is comfortable (§5.2). Keep as the
  fallback if both rails and lips fail [J].

### 4.6 H4: a stiffer or longer hub bearing

Tip play from hub tilt is about L·(axial clearance)/(boss face radius) [C]:

| Boss face radius | Play at 0.1 mm clearance | at 0.2 mm |
|---|---|---|
| 6 mm (V1) | 3.7 mm | 7.3 mm |
| 10 mm | 2.2 mm | 4.4 mm |
| 15 mm | 1.5 mm | 2.9 mm |
| 25 mm | 0.9 mm | 1.8 mm |

- The 22 mm tail extends the bearing face on one side to about the 25 mm row, if the tails are
  clamped flat.
- But W0 found the hub tight and the 5 mm lift to be blade bending [R]. The hub cannot fix that:
  clamping out to a radius of 30 mm shortens the free length from 214 to 190 mm and raises tip
  stiffness by only 1.4× [C].
- **A good hub is necessary (boss face radius ≥ 12–15 mm, clamped tails) and nowhere near
  sufficient.**

### 4.7 H5: stiffer blades

- Bending stiffness goes with thickness cubed, and the folded stack fixes thickness × count at
  about 30 mm. Within 12 blades there is no stiffness to be had; ribs inside a 2.5 mm envelope add
  little.
- **Blade count is the lever.** Eight blades of 3.75 mm in the same 30 mm stack, each 1.5× wider,
  are about 5× stiffer each (0.13 N/mm), with 7 seams in place of 11 and a 20.6° seam angle. The
  folded fan is then about 85–90 mm wide. That reverses ADR-0005 and is an architecture decision,
  but it is the only route to a blade stiff enough to hold a 1 mm feature engaged on its own [C, J].
- A thicker root with a thin tip does not help the stack (the root sets the pitch).

### 4.8 Stacking and orientation alternatives

- **Alternating layers or two decks.** Closed, all blades cover the same footprint, so each needs its
  own layer whatever the order. And each seam needs its two blades in adjacent layers, which forces
  the monotonic staircase. No alternative order reduces the stack or changes the seam [C].
  A fan that opens both ways from a centre blade (two mirrored half-stacks) changes nothing at the
  seam either.
- **Print orientation.** On edge is the right orientation for arc rails (§4.1) and for the bed-side
  lip, and the wrong one only for the top-edge lip. Flat printing would suit lips, but the S-shaped
  meridian (±22 mm) cannot lie on the bed, and rails would become overhangs.
- **The larger bed** (330 × 320 mm) allows a longer blade, a blade laid diagonally, or all 12 wider
  blades on one plate; it does not unlock a new mechanism.

---

## 5. Tier-2 concepts (rigid plastic with co-printed TPU)

Tier 2 does not replace the hold or the stop: TPU is 100–300× less stiff than PLA, so it cannot
capture or stop anything accurately. What it adds is the one thing Tier 1 lacks, a seal that
tolerates a gap of millimetres.

### 5.1 TPU edge lip (the useful one)

**Geometry [C, J].** A TPU strip 8–10 mm wide and 0.6–0.8 mm thick, co-printed along the covered
edge of each blade as a continuation of that edge, leaning toward the neighbour that covers it. It
lives in the empty space beside the lower blade's edge and under the upper blade, and its free edge
wipes the upper blade's underside.

- **Fold:** the upper blade's face covers the lip through the whole travel, and the face is a surface
  of revolution, so the lip rides on it without snagging. Closed, every blade's lip sits one pitch
  above the next (identical shapes nest). **No added stack**; the folded fan is 8–10 mm wider.
- **Stiffness:** with the Bambu TPU 95A datasheet modulus of 9.2 MPa [S], a 10 × 0.45 mm lip over a
  150 mm seam is 0.03 N/mm, and a 10 × 0.8 mm lip is 0.18 N/mm. Set to interfere by 1.5–2 mm, the
  0.8 mm lip presses with 0.25–0.35 N. The air load on it at 10–20 Pa is 0.015–0.03 N, so it stays
  seated in both stroke directions. It follows a seam gap anywhere from 0 to about 2 mm.
- **Print (on edge):** on the top edge it is a thin TPU wall standing on the PLA edge and leaning
  about 7°; on the bed edge it is printed first. TPU datasheet limits (overhang about 70°, bridge
  20 mm [S]) are not approached.
- **Bond:** see §5.4. The joint is a stacked interface, the weak kind (0.37–0.39 MPa in shear [S]).
  Over a 2 mm × 180 mm edge that is still about 130 N against a lip load under 1 N. Peel at the ends
  is the risk, so give the TPU keys that reach 1–2 mm down into slots in the edge (side-by-side
  interfaces interlock; published tests rank interlocking and encapsulation above flat joints [S,
  S-snippet]).
- **Fatigue:** the lip flexes a few degrees. Printed TPU living hinges ran past 2 million 180° folds
  without damage [S]. Not a concern.
- **Wear and feel:** TPU on PLA is grippy; at 0.3 N of contact the added opening torque is small
  [J]. NinjaTek quotes 0.06–0.08 g abrasion loss per 10,000 Taber cycles [S-snippet].
- **Aero:** closes the seam step with a soft fillet. No holes.
- **What it does not do:** stop or hold.

### 5.2 TPU ribbon (the printed leaf strip)

The half-pitch seam strip of ADR-0010, printed in TPU with thick T-ends that slide into blind
keyhole pockets (no glue), or with rigid ends co-printed on the strap.

- A 0.4 × 15 mm strap of 25 mm span has a stiffness of about 2.2 N/mm at 9.2 MPa [C]. Under the
  1–2 N stop load at the tip radius it stretches 0.5–0.9 mm, about 0.15–0.25° per seam. That is a soft
  stop, usable only as a backstop or with a wide overlap.
- It folds flat without a fatigue problem (same hinge data), covers the seam, and adds 0.4 mm per
  seam to the stack.
- It ties only to second order, like the glued strip.
- Co-printed webs joining the blades in one print are not possible: the web must run from one blade's
  covered edge to the other's, which are a full chord apart in the closed stack, and the open fan
  cannot be printed on edge.

### 5.3 Smaller uses

- TPU pads on the boss faces for a friction hold-open, in place of dome detents.
- TPU bumpers on stop faces to quiet the stop. This softens the angle and is not recommended at the
  mid-span stop.
- A TPU snap finger at the rail-groove mouth as the closed-side retention of §4.1.

### 5.4 Published data

**Bond strength, rigid to TPU.**

| Pair and joint | Value | Conditions | Source |
|---|---|---|---|
| PLA–TPU butt joint, tension | 0.39–5.06 MPa; best at 0.1 mm layers and 240 °C TPU (5.06 ± 0.08); 2.7–2.9 MPa at 0.2 mm layers and 240–250 °C; all failed at the interface | Raise3D E2, PLA 210 °C, bed 60 °C | Xue et al., SFF 2022 [S] |
| Same, thin layers only near the interface | 4.24 against 2.68 MPa (+58 %) | as above | Xue et al. [S] |
| PLA–TPU stacked interface, shear | 0.39 MPa (TPU on PLA), 0.37 MPa (PLA on TPU) | 0.2 mm layers, PLA 200 °C, TPU 210 °C | Brancewicz-Steinmetz et al., Materials 2021 [S] |
| PLA–TPU with macro interlocking or encapsulation | Ranked best interface designs; no MPa retrieved | | Two papers [S-snippet] |
| PETG–TPU | **No peer-reviewed value found.** One compatibility chart ranks TPU–PETG among the stronger pairs and PLA–TPU "average" | | [S-snippet; page returned 404] |

Reading: a flat PLA–TPU joint carries 0.4–5 MPa depending on settings, an order of magnitude below
either material. Design every TPU feature with mechanical interlock and assume the low end.

**TPU properties.**

| Material | Modulus | Strength | Elongation | Source |
|---|---|---|---|---|
| Bambu TPU 95A (printed, XY / Z) | 9.2 / 7.8 MPa | 29.6 / 23.2 MPa | > 700 % / > 500 % | Datasheet [S] |
| NinjaTek Cheetah 95A | 26 MPa | 39 MPa | 580 % | [S-snippet] |
| NinjaTek NinjaFlex 85A | 12 MPa | 26 MPa | 660 % | [S-snippet] |

**Fold endurance of printed living hinges** (180° folds at 2.2 Hz, FDM, five specimens each;
Balderrama-Armendariz et al., SFF 2016 [S]; hinge thickness not extracted):

| Material | Mean cycles to failure |
|---|---|
| PLA | 163 |
| PETG | 857 |
| PP | 1.07 million |
| TPU (NinjaFlex) | > 2 million, no visible damage |

This is the published reason for §3.5 and §4.5: a PLA or PETG feature that must fold fails within
hundreds of cycles, and a TPU one does not. No compression-set or creep data for printed TPU was
found.

**TPU on the H2C** [S-snippet, forum and wiki search results, not verified]: users report printing
TPU together with a rigid material on the H2C; TPU is said to be unsupported on the left nozzle;
Bambu's H2D guide requires manual loading for TPU 85A and 90A (not through the AMS) and recommends
a dedicated hotend; the softest grades are listed for 0.6 mm or larger nozzles, and the slicer does
not mix nozzle sizes in one print. A 0.6 mm nozzle would coarsen the rail features of §4.1, so the
grade to try first is a 95A that runs on 0.4 mm. Check the current H2C filament guide before
buying.

### 5.5 What the second nozzle offers a single-material fan

- **A dissimilar support interface** under the top-edge lip of §3.3 (the one overhang in concept B).
  Bambu's guidance is to use its "Support for PLA" material rather than PETG as the interface;
  community reports of a zero-gap PETG interface under PLA are mostly positive, with some reports
  of the two bonding at zero gap [S-snippet]. The finished part is still one material, so this is
  arguably Tier 1.
- **A second rigid material for wear faces** (for example PETG shoes on a PLA blade) is not
  attractive: PLA and PETG bond poorly, which is exactly why they work as each other's support.

### 5.6 Where Tier 2 changes the shortlist

- **C plus a TPU lip** becomes a robust seal with no fine features: the lip covers gaps up to 2 mm,
  the twist keeps the blades together, the tail ear stops. This is the lowest-risk complete design if
  TPU prints well on this machine.
- **A plus a TPU lip** is belt and braces and is not needed if coupon 2 passes.

---

## 6. Prior art

Status of each item: **fetched** (page text read), **snippet** (search result only), **failed**.
Printables, MakerWorld and MyMiniFactory returned HTTP 403 to every fetch, so everything from those
sites is snippet-level.

**Headline:** no printed fan was found that documents a blade-to-blade capture away from the hub, and
none that claims to seal the seam. Stops in printed fans are pins in tracks or interlocking tabs.
The only precedents for an out-of-plane hold between blades are 1920s–1940s paper-fan patents. An
undercut arc rail between blades appears to be untried in public; that is a risk as much as an
opening.

### 6.1 Printed rigid-blade fans

| Design | Status | Mechanism | Remarks reported |
|---|---|---|---|
| Thangs "Snap Fan" (m/1564709) | fetched | Two blade variants alternated. A circular boss on each blade enters a circular opening at the end of a slot in the next blade and rides in that track. Blades are threaded on a central post and locked by a cap. Eight blades, no supports, 0.2 mm layers | Page gives no clearances, does not say how the open angle is limited (presumably the slot end) or whether the slot is through |
| MakerWorld 1406861 | snippet | A stopper pin on each blade's top face travels in a cutout in the blade above and stops at open. The pivot pin clips in once and is tight enough to hold the fan by hub friction | Blind or through not stated |
| Printables 944878, print-in-place collapsible fan | snippet | Blades interlock so they "can't over extend or pass through their collapsed state" (two-way stop) | Author: tabs can snap if opened quickly or handled roughly; louder than a normal fan |
| MakerWorld 501853, snap-on fan | snippet | Blades snap together, no cord | Stiff at first, smooth "after a period of use" (wear-in) |
| MakerWorld 2989397, feather fan | snippet | Split snap-fit at the joint | Snap-fit was redesigned for durability; a repair hook was added for broken connections |
| Edge-tab fan (Printables mirror; model number unclear) | snippet | A tab on the blade edge interlocks with the adjacent blade to hold the fan evenly open | Designer: "far from perfect", hard to spread. **The only printed blade-edge interlock found** |
| Thangs "Foldable Hand Fans" (1324583) | fetched | Arms on a pin; a printed textile mesh limits opening | Handles thickened in v2; silk PLA discouraged as brittle |
| Others (MakerWorld 3143672, 3022951, 3185592, 866725) | snippet | Hub pin and caps; bayonet-style assembly; one uses fishing line | No stop described |

Lessons [J]: per-blade pin-in-track stops are the norm and work; printed tabs break on fast opening;
hub friction is the usual hold-open; nobody reports solving tip separation.

### 6.2 Patents (Google Patents, all fetched)

| Patent | Mechanism | Relevance |
|---|---|---|
| US 2,425,789 | Paper sections with side margins folded inward; the middle section's folded margins embrace the side sections' margins, so they slide and the interlock limits opening. The flanges also stiffen the sheet | Direct precedent for S3 (hook lips): stop, hold and lapped seam in one feature |
| US 2,435,446 | A limiting rivet through arcuate slots concentric with the pivot; arcuate tongues pressed behind the central section's edge lock it open and hold the faces together; release is manual | Precedent for an arc slot as the stop, and for tongues behind an edge as the hold |
| US 1,655,229 | Pivot rivet plus a second post through overlapping arcuate slots; slot length sets the opening | Arc-slot-and-stud stop |
| US 2,828,068 | Two blades between front and rear plates; an ear on each blade hits a rivet at closed and at open; the plates capture the blades | Hub-plate stop and sandwich hold |
| US 699,706 | Flexible web wrapping alternate ribs | Not rigid blades |

### 6.3 Irises and telescoping prints

- **Printed iris, maker build log** (fetched): 0.25 mm clearance on slots and blade faces. The slots
  were too loose (rotational slop) and blade edges left a visible gap; friction rose when the stack
  was squeezed; pins were retained by glued caps; brim inside slots was hard to remove; a second
  printer needed larger allowances. Other iris models (snippets) quote 0.2 mm between moving parts
  and 0.15 mm radial, keep blades flat only by sandwiching them between plates, and warn that
  elephant's foot and stringing cause binding.
- **Collapsing katana** (fetched): nested two-perimeter shells, 0.43 mm line width, a test print
  required. Reported failures: fusing at seams, elephant's foot, stuck tip, partial extension.
  Other collapsing blades (snippets): sections "fell through each other" or caught early, because
  the taper stop depends on flow calibration; some designs add a cap to retain the sections.
- Lessons [J]: irises hold blades flat with plates, which a fan does not have, so they give no hold
  precedent. Both families show that a sliding fit at 0.2–0.25 mm is printable but
  printer-specific, and that friction stops (tapers) are unreliable where a hard stop face is not.

### 6.4 Sliding-fit and printability guidance

| Topic | Value | Source |
|---|---|---|
| Sliding fit, separately printed parts | 0.2–0.3 mm per side; PLA 0.15–0.25, PETG 0.2–0.3 | Printer-vendor blog [S] |
| Tabs and rails | 0.20–0.25 mm; snug 0.15–0.20; loose 0.30–0.40 | University makerspace guide [S] |
| Dovetails | slip 0.2–0.3 mm, moving 0.3–0.4 mm; 1–2 mm lead-in chamfer; do not print a long thin tail vertically; cycle-test | Joint-adaptation blog [S] |
| Print-in-place | 0.3–0.5 mm | Same three [S] |
| Formal FDM tolerance | ±0.5 %, not better than ±0.5 mm (prototyping); ±0.3 % / ±0.3 mm (industrial) | Protolabs Network standards [S] |
| Walls, overhangs, bridges | 0.8 mm minimum wall recommended; 45° overhang unsupported; bridges under 5 mm clean; pins under 5 mm diameter fragile | Protolabs Network guides [S] |
| Snap-fit strain | Amorphous plastics about 70 % of yield strain once; 60 % of that for repeated use | Bayer snap-fit guide [S]; PLA and PETG not tabulated |
| PLA stress relaxation | Modulus falls 11–14 % in 500 s at 0.5–1.2 % strain, room temperature | Bertocco et al. 2022 [S]; **no hours-to-days data found** |
| Friction | Printed PLA on steel about 0.3; same-plastic pairs about 1.2× higher (other plastics) | [S-snippet]; Bayer [S]. **No PLA-on-PLA wear data found** |
| Layer strength | PLA Z about 0.9 of XY; PETG Z about 0.6–0.7 of XY | Vendor sheets [S-snippet] |

What this does to the concepts:

- The rail of §4.1 should start at **0.20–0.25 mm per side**, not 0.15 mm, and coupon 2's three
  clearances bracket that. The formal tolerance band (±0.3–0.5 mm) is wider than the leak budget, so
  the design depends on the hobby-grade repeatability of one tuned printer and on the cancelling of
  errors between identical parts. That is what the coupon tests.
- With 0.25 mm at the rail and bow between rails, the expected seam gap is 0.25–0.5 mm, inside the
  §2 threshold but without much margin [J].
- Chamfer the bed-side ends of grooves against elephant's foot.
- The twist preload of §3.2 will lose some force while the fan is held open. The short-term figure is
  about 10–15 % in ten minutes; the long-term figure is unknown. Size δ with a factor of 2 [J].
- No rule was found for a flat unsupported 1 mm ledge (the top-edge lip of §3.3). It is a coupon
  question.
- No source was found on arc-shaped dovetail tracks.

---

## 7. Shortlist, tests and verdict

### 7.1 Ranked complete Tier-1 solutions

| Rank | Solution | Seal | Open stop | Hold | Redesign it needs | Main risk |
|---|---|---|---|---|---|---|
| 1 | **A. Lap and rail** | S1: 8–10 mm overlap to an arc tip, gap held ≤ 0.5 mm by the rails | T2: closed end of the inner groove, r ≈ 110 mm, ±0.05° | H1: two undercut arc rails, capture at every angle | Wider tip or smaller seam angle; arc tip; 6 mm solid hoop bands; closed-side retention | Fine sliding features on a tall thin print; wear |
| 2 | **B. Hook-lip blade** | S3: two lip lines at zero nominal gap | T1: lip on lip, full seam length, ±0.05° | S2 twist preload (0.15–0.9 N), plus lip undercut | Thinner body (or +12 mm stack); overlap = 2 × lip width; twist | Top-edge lip overhang; unhooks if knocked; lower blade stiffness |
| 3 | **C. Lap, twist and tail ear** | S1 + S2: faces pressed together | T3: tail ear, ±0.3° | S2 twist preload only | Wider tip; 1–2° twist; ear on the tail | Hold is a force, not a capture; stop accuracy needs the wide overlap; staircase offset |
| Fallback | Printed ribbon (§4.5) or TPU lip (§5.1) | | | | | |

A and C share S1, and A can take C's twist as well, which would press the faces together between the
rails. B and A can also be combined (lips for seal and stop, one outer rail for hold), but that is
two sets of fine features.

Why A is first: the measured failure is that blades lift under almost no force, and A is the only
Tier-1 concept that answers it with a positive capture at every angle. It also puts the stop where
it is accurate and lightly loaded, costs no stack, and its critical undercut is free in the existing
print orientation.

### 7.2 What each must prove

- **A:** that a 0.20–0.25 mm sliding fit prints repeatably along a 40 mm arc on a standing blade; that
  it survives thousands of cycles; that the as-printed bow between rails is under about 0.25 mm.
- **B:** that the top-edge lip prints with a usable stop face; that the hook stays engaged in a swing.
- **C:** that the as-printed misfit is systematic enough for a 1–2 mm twist to close every seam; that
  the tail-ear scatter is within the overlap.

### 7.3 Cheapest tests

Print times are scaled from the measured 1 h 17 m for a full V1 blade on edge [R]; they are
estimates.

| # | Coupon | What is printed | Time | Pass | Kill |
|---|---|---|---|---|---|
| 0 | **Closed-versus-open gap on fan 00** (no print) | Nothing. Feeler gauges on two neighbouring blades off the fan, pinned, closed and then open | 15 min | Gaps open but not closed → misfit is systematic → twist can cancel it | Gaps differ blade to blade both ways → twist needs δ above the scatter |
| 1 | **Twist pair** (tests S2; serves A, B and C) | 3 full-length blades with the tip widened to about 58 mm and a 1.5 mm tip twist (deflection-shaped) | about 4 h | Light test and 0.3 mm feeler: no entry along the seam when open; closes freely; 5 g on a tip does not open the seam | Seam still gaps > 0.5 mm, or opening is too stiff |
| 2 | **Rail stub** (tests H1 + T2) | 2 blades cut off at r = 125 mm, full thickness, rail at R = 110 mm, in three clearances (0.20, 0.25, 0.30 mm) on one plate: 6 stubs | about 4 h (about 40 min each) | Slides by hand through the full travel; stop repeatable within ±0.1 mm at the rail; pull-off > 5 N; 1000 cycles with no visible play growth | Binds or needs > 0.3 mm clearance (gap budget gone), or lips crack |
| 3 | **Lip strip** (tests S3 + T1 printability) | 2 straight on-edge strips, 60 mm long × 51 mm tall, with both lips, two lip heights (0.5, 1.0 mm) | about 1 h | Top-edge stop face within 0.3 mm of flat; lips hook and hold 5 N in-plane without riding up | Top lip unusable without support → try the support-interface route once, then drop B |
| 4 | **Tail ear** (tests T3) | 3 hub-and-tail stubs, 40 mm long | about 30 min | Stop angle repeatable within ±0.3° across the three | Scatter > ±0.5° |

Order: 0, then 2 and 3 on one plate (the unknowns are printability), then 1. Total about 10 hours of
printing and under 60 g of filament before any full fan is built.

### 7.4 Verdict

- **Plausible only with redesign** of: (1) the planform, to 8–10 mm of overlap out to a pin-centred
  arc tip; (2) the stop, moved from domes and hub to a mid-span hard face; (3) the blade wall, with
  solid hoop bands (A) or a thinner flanged body (B); and probably (4) a designed twist. None of it
  needs a second material or a foreign part.
- **Not plausible as a retrofit** of the V1 blade: 0.7 mm of tip overlap, a chord tip and a
  0.6 mm-skin shell leave nowhere to put any of this. The 2026-11-29 conclusion was right for the
  geometry it assumed.
- **"Sealed" is the easy third.** At these pressures a held 0.3 mm gap is a seal. The hard two are
  the hold and the stop, and both are solved by geometry at r ≥ 100 mm rather than at the hub.
- **Confidence [J]:** about 70 % that A, after two or three coupon iterations, gives a fan that
  stops within ±0.2° and keeps seam gaps under 0.5 mm; about 50 % for B; about 60 % for C on the
  seal and hold but with a visibly looser stop. The largest unknown is not in this report's power to
  calculate: whether a standing 220 mm blade prints straight enough between rails.
- **What would change the verdict:** if coupon 2 needs more than 0.3 mm of clearance to slide, A
  loses its seal margin and the design moves to B or to Tier 2 (a TPU lip tolerates a 1–3 mm gap).

---

## 8. What is calculation, what is sourced, what is judgement

- **Calculation [C]:** the nesting and gap rule (§1.1); arc versus radial features (§1.2); lip
  stiffness (§1.3); stop load and accuracy (§1.4); all leakage numbers (§2); overlap options (§3.1);
  twist geometry, contact forces and staircase offset (§3.2); lip stack and section stiffness (§3.3);
  rail strength (§4.1); hub tilt play (§4.6); blade-count stiffness (§4.7). All use simple beam and
  slot-flow models. The blade stiffness (0.026 N/mm), the stop moment and the dynamic seam loads are
  inputs from the repo and the brief, themselves estimates.
- **Sourced [S]:** the crack-flow equation and plate drag coefficient (§2.1), material and
  printability data (§5.4, §6.4), prior art (§6), each marked fetched or snippet.
- **Judgement [J]:** wear life; that leakage percentage bounds wind loss; that soft blades will not
  bind on rails; aerodynamic effect of grooves, lips and twist; all probabilities; print-time
  estimates.
- **Not established here:** that sealing is worth anything in wind (the architecture review's open
  question stands); the real as-printed straightness; TPU on this printer.

## Sources

Fetched unless marked. Web research was done by two sub-agents and two direct searches; pages marked
"snippet" were not read.

Leakage and loads:
- [Baker, Sharples & Ward 1987, "Air flow through cracks", Building and Environment 22(4)](https://www.aivc.org/sites/default/files/airbase_2851.pdf): Q/L = d³·ΔP/(12·μ·z); ΔP = A·Q + B·Q²; loss coefficient 1.5 straight-through, plus 1 per 90° bend; tested for gaps 0.38–9.4 mm, 0.5–100 Pa.
- [Keulegan & Carpenter 1958, J. Res. NBS 60(5)](https://nvlpubs.nist.gov/nistpubs/jres/60/jresv60n5p423_A1b.pdf): oscillating flat plate, Cd about 10 at small KC, 6.31 at KC = 6.6.
- [Luhar & Nepf (arXiv 1510.01237)](https://arxiv.org/pdf/1510.01237): Cd = max(10·KC^(−1/3), 1.95) for flat plates, following Graham. The "8·KC^(−1/3)" form could not be verified.

TPU bond and properties:
- [Xue et al., SFF 2022, PLA–TPU interface strength](https://utw10945.utweb.utexas.edu/sites/default/files/2022/Influence%20of%20Layer%20Thickness%20and%20Nozzle%20Temperatur.pdf)
- [Brancewicz-Steinmetz et al., Materials 2021, 14:6464](https://pmc.ncbi.nlm.nih.gov/articles/PMC8585249)
- [Interlocking interfaces, Virtual and Physical Prototyping 2019](https://doaj.org/article/5c16afb8fda74c2e97dd756a6ee5c0e7) (snippet)
- [Tough PLA/TPU interface designs, Rapid Prototyping Journal 2023](https://emerald.com/insight/content/doi/10.1108/RPJ-07-2022-0221/full/html) (snippet)
- [Bambu TPU 95A technical data sheet](https://cdn.shopify.com/s/files/1/0645/5876/0155/files/Bambu_TPU_95A_Technical_Data_Sheet.pdf)
- [NinjaTek technical specs](https://ninjatek.com/support/technical-specs/) (snippet)
- [Balderrama-Armendariz et al., SFF 2016, folding endurance of printed living hinges](https://utw10945.utweb.utexas.edu/sites/default/files/2016/188-Balderrama-Armendariz.pdf)

PLA, PETG and printability:
- [Bayer, Snap-Fit Joints for Plastics](https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf)
- [Bertocco et al., Materials 2022, PLA stress relaxation](https://pmc.ncbi.nlm.nih.gov/articles/PMC9147248/)
- [Printed PLA friction against steel](https://pmc.ncbi.nlm.nih.gov/articles/PMC11397883) (snippet)
- [Protolabs Network manufacturing standards](https://www.hubs.com/manufacturing-standards/), [FDM design guide](https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/), [geometry restrictions](https://www.hubs.com/knowledge-base/3d-printing-geometry-restrictions/), [snap-fit guide](https://www.hubs.com/knowledge-base/how-design-snap-fit-joints-3d-printing/)
- [FDM tolerances and clearances, printer-vendor blog](https://www.sovol3d.com/blogs/news/fdm-3d-printing-tolerances-clearances-how-to-design-parts-that-fit)
- [University makerspace tolerance guide](https://makerspace.uflib.ufl.edu/services/3dprocess/recommended-software-for-3d-printing/designing-for-3d-printing-tolerances-on-the-mk4-and-xl/)
- [Adapting dovetail joints for 3D printing](https://www.positioniseverything.net/how-to-adapt-dovetail-and-mortise-and-tenon-joints-for-3d-printing/)

Printer (all snippet):
- [Bambu forum: TPU, multi-material and the left nozzle](https://forum.bambulab.com/t/tpu-multi-material-and-left-nozzle-question/261509)
- [Bambu wiki: H2D TPU printing guide](https://wiki.bambulab.com/en/h2/h2d-tpu-printing-guide)
- [Bambu wiki: soft and hard filament multi-material guide](https://wiki.bambulab.com/en/h2/manual/soft-and-hard-filament-multi-material-printing-guide) (fetch returned HTTP 402)
- [Tom's Hardware H2C review](https://www.tomshardware.com/3d-printing/bambu-lab-h2c-review)
- [Bambu wiki: PLA Basic and PETG HF as support pair](https://wiki.bambulab.com/en/filament-acc/filament/pla-basic-and-petg-hf)
- [Bambu forum: PLA with a PETG support interface](https://forum.bambulab.com/t/anyone-recently-tried-to-print-pla-with-petg-as-support-interface/171490/1)

Prior art:
- [Thangs Snap Fan](https://thangs.com/m/1564709); [Thangs Foldable Hand Fans](https://thangs.com/designer/kaizen3dprints/3d-model/Foldable%20Hand%20Fans-1324583); [Thangs collapsing katana](https://thangs.com/m/192043)
- [MakerWorld 1406861](https://makerworld.com/models/1406861), [501853](https://makerworld.com/models/501853), [2989397](https://www.makerworld.com/en/models/2989397) (all snippet; HTTP 403)
- [Printables 944878](https://www.printables.com/model/944878) (snippet; HTTP 403). MyMiniFactory 117506: failed.
- [Mechanical iris build log](https://talk.vanhack.ca/t/mechanical-iris/5949)
- [US 2,425,789](https://patents.google.com/patent/US2425789A/en), [US 2,435,446](https://patents.google.com/patent/US2435446A/en), [US 1,655,229](https://patents.google.com/patent/US1655229A/en), [US 2,828,068](https://patents.google.com/patent/US2828068A/en), [US 699,706](https://patents.google.com/patent/US699706A/en)

Repo: `docs/research/seam_options_2026-11-29/` (all four reports), `docs/adr/0010-*.md`,
`docs/adr/0012-*.md`, `docs/phase_logs/v2_w0_ground_truth.md`, `docs/print_guide.md` (print times).
