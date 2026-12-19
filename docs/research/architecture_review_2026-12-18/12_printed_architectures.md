# Architecture review 2026-12-18 — 12. Architectures for an entirely 3D-printed folding fan

Round 1 (`3_architecture_candidates.md`) treated film, fabric, glue and magnets as freely available.
The owner's requirement is the opposite: the fan is **entirely printed**. This report redoes the
architecture question under that rule. Nothing here is a decision.

**Labels.** **[calc]** my arithmetic, inputs stated. **[R1]** a number from round 1 as corrected in
`8_verification.md`. **[sourced]** a web source, listed in §9 with whether the page was read.
**[given]** from the brief or the coordinator. **[judgement]** my opinion.

**Requirements used** [given]: Tier 1 = one printed material (PLA/PETG) plus a pin; Tier 2 = rigid +
TPU co-printed, nothing glued; Tier 3 = non-printed parts, only if Tiers 1–2 cannot make a fan that
folds and opens without gaps. Mass cap 300 g, effort in the objective, both half-strokes count. LEDs
later. ML over a rich, simulable design space is a goal in itself.

**Printer** [given, coordinator correction; not verified by me]: Bambu Lab H2C, about 330 × 320 × 325 mm
with one nozzle, about 300 × 320 mm when both are used; two nozzle positions, so rigid + TPU in one job
is available. TPU handling on this machine is unverified.

---

## 0. Headline findings

1. **Under "entirely printed", the leaf family loses its advantage.** Round 1's leaf fans were light
   because fabric is 35–40 g/m². The thinnest printable airtight sheet is 250 g/m² (one 0.2 mm PLA
   layer) to 520 g/m² (one 0.42 mm wall), 6–13× heavier [calc]. A fully printed pleated leaf fan comes
   out at 62–72 g, not 44 g, and its creases fail early: published fold-endurance for printed hinges is
   163 cycles (PLA) and 857 (PETG), against more than a million for PP and TPU [sourced].
2. **The old "membrane-folding paradox" is half right.** A radial-pleat leaf is a developable surface
   and does print flat; it can also be printed standing up, already pleated. What cannot print flat is
   a doubly curved membrane. The real obstacle to a one-material pleated fan is crease fatigue and
   creep in PLA/PETG, not printability (§3).
3. **The best Tier-1 answer I found is a pinned blade with a thin skin and an interlocking edge
   ("Z-seam").** Each blade is one printed wall (0.45–0.84 mm) with an up-turned flange on one long
   edge and a down-turned flange on the other. Closed, the blades nest. At full open each blade's down
   flange meets its neighbour's up flange along the whole seam: a printed stop, a labyrinth seal and
   (with a small hook profile) a tie against blades lifting apart. Estimated 85–128 g, inertial work
   0.14–0.22 J per cycle against 0.42 J today [calc].
4. **The current 2.5 mm blade at 2.5 mm stack pitch has no room for any printed interlocking seam.**
   The seam needs space between neighbouring skins. A thin skin at the same pitch creates about 2 mm of
   it. So the thin skin matters for sealing and stopping, not only for mass.
5. **Round 1 was wrong that a surface of revolution cannot have stiffening curvature across the
   chord.** A dished (conical) surface of revolution curves across the chord by sin α / r. With 12
   narrow blades the effect is small (1.1–1.8×); with 8 wider blades and a 10–15° dish a thin skin
   gains 2–3.5× in lengthwise bending stiffness [calc]. Blade count, dish and skin thickness are
   coupled, which is a real joint problem for AO and TO.
6. **Ranking change from round 1:** B, F, L, C, J (fabric or film) leave the list as Tier 3. H
   (tuned-flex blades) drops because its seal and stop relied on a ribbon or film. D and E (thin
   shell, fewer wider blades), ranked 9th and 11th in round 1, become the top two folding options once
   they are given a printed seam. G (TPU web) stays mid-table.
7. **Verdict:** under these requirements the evidence supports pinned rigid blades as the main line.
   It does not support the present blade-to-blade interface. Details in §8.

---

## 1. Method and common numbers

- **Kinematics, effort model** [R1]: ±40°, 2 Hz, wrist axis in the fan plane a distance d behind the pin.
  Push-only inertial work W = 76.97 × I (J, I in kg·m²). Total proxy W_tot = W + 0.12 J (hand) + 0.08 J
  (air). The model has no elastic recovery and an unmeasured stroke; `8_verification.md` §2.5 applies.
- **Inertia** [calc, R1 method]: component model, I = Σ m (d² + 2d⟨r⟩c₁ + ⟨r²⟩c₂), with c₁ = 0.757,
  c₂ = 0.617 for mass spread over ±72°, c₁ = 0.309, c₂ = 0.095 for the two guards. Checked against R1:
  212 g shell gives 5.42 × 10⁻³ kg·m², 0.417 J at d = 50 mm and 6.43 × 10⁻³, 0.495 J at 65 mm.
  Columns are given at d = 50 and 65 mm; with the 22 mm tail, 65 mm is the fairer figure.
- **Densities:** PLA 1.24, PETG 1.27, TPU 1.21 g/cm³ (TPU from memory). The repo's slicer profile uses
  1.32 for PLA Matte, so printed PLA parts are about 6.5 % heavier than my figures [R1].
- **Slicer mass of today's blade** [given]: 15.6 / 19.1 / 20.0 / 20.7 g at 1.6 / 2.0 / 2.5 / 3.0 mm
  mean wall; the printed 00 weighs 17.7 g. Below about 2 mm, 0.1 mm of wall is about 0.9 g per blade.
- **Seam geometry of today's blade** [calc]: overlap at open = 12 + 0.1773 r − 0.2285 r mm. That is
  8.9 mm at r = 60, 4.3 mm at 150, 3.6 mm at 165 and 0.74 mm at the tip, matching the recorded 0.7 mm.
  Widening the tip from 51 to 55.3 mm gives 5.0 mm at the tip and 6.8 mm at 165 (+7 % blade area).
  Keeping 51 mm and opening to 132° gives 4.9 mm at the tip (−8 % swept area).
- **Bed limits on the H2C** [calc from given]: full 144° sector, chord 418 mm, does not fit. A 72° half
  is 259 × 220 mm and fits, even with both nozzles (300 × 320). So a flat-printed leaf or paddle needs
  **two** pieces and one joint, not round 1's three and two. Straight blades up to about 300 mm fit
  along the long axis; the present 242 mm blade with tail fits either way. Standing prints up to 325 mm.
  Blade length therefore becomes a free design variable up to about 300 mm (the 126 g store fan is
  345 mm); aerodynamic torque rises as R⁵ and inertia roughly as R³ per unit skin [R1], so longer is not
  automatically better.
- **Leak rule of thumb** [calc]: through-flow speed at an opening ≈ C_d √(2Δp/ρ), and Δp ≈ ½ρC_D U²,
  so the leaked share of swept volume ≈ open-area fraction × 0.6 × √C_D ≈ 0.85–1.2 × open fraction for
  C_D 2–4. Today's seams are 1.6–1.8 % open area [R1].
- **Simulation costs** [R1, `4_simulation_ml_roadmap.md` §2.2, all estimates]: rigid sealed whole fan
  5–20 h per evaluation, 150–600 affordable runs; thin shell with a one-way structural check 2–3× that,
  100–300 runs; designed compliance (two-way coupling) 30–100+ h, 30–100 runs; pleated membrane 100+ h,
  under 20 runs and not trustworthy. A GPU lattice-Boltzmann tier at 0.3–1 GPU-hour is unvalidated.

### Results table [calc]

| # | Architecture | Tier | Mass (g) | I₅₀ (10⁻³ kg·m²) | W₅₀ (J) | W₆₅ (J) | W_tot₆₅ (J) | Folded size (mm) |
|---|---|---|---|---|---|---|---|---|
| — | V1 as built | 1 | 212 | 5.42 | 0.42 | 0.50 | 0.69 | 242 × 51 × 30 |
| P1 | Today's hollow blades, printed stop, wider overlap, tail | 1 | 226–240 | 5.5–5.9 | 0.42–0.45 | 0.50–0.54 | 0.70–0.74 | 242 × 55 × 30 |
| P2 | Z-seam rib-and-web blades, 12 (0.45 / 0.84 mm skin) | 1 | 85 / 128 | 1.81 / 2.91 | 0.14 / 0.22 | 0.17 / 0.27 | 0.37 / 0.47 | 242 × 55 × 24–30 |
| P3 | Print-in-place captured-rail fan (0.84 mm skin) | 1 | 136 | 3.00 | 0.23 | 0.28 | 0.48 | 242 × 55 × 30 |
| P4 | 8 wide dished Z-seam blades (0.45 / 0.84 mm) | 1 | 69 / 106 | 1.54 / 2.52 | 0.12 / 0.19 | 0.14 / 0.23 | 0.34 / 0.43 | 242 × 75 × 16–20 |
| P5 | Tuned-flex tapered blades + printed ribbon (R1's H) | 1 | 90 | 1.69 | 0.13 | 0.16 | 0.36 | 242 × 51 × 14 |
| P6 | Printed pleated leaf + printed sticks (0.2 flat / 0.42 wall) | 1 | 62 / 72 | 0.86 / 1.19 | 0.07 / 0.09 | 0.08 / 0.11 | 0.28 / 0.31 | 245 × 24 × 25 |
| P7 | Rigid-panel pleat, print-in-place knuckle hinges | 1 | 124 | 2.70 | 0.21 | 0.25 | 0.45 | 245 × 24 × ~48 |
| P8 | Tile-mail / chainmail leaf on sticks | 1 | 160 | 4.28 | 0.33 | 0.39 | 0.59 | 245 × 25 × 40 |
| P9 | Three-deck fan (blades share a level) | 1 | 85 | 1.81 | 0.14 | 0.17 | 0.37 | 242 × 179 × 6 |
| P10 | Telescoping / rolled | 1 | ~244 | 6.2 | 0.48 | 0.57 | 0.77 | ~130 long |
| P11 | Printed paddle, no fold (0.2 / 0.4 mm skin), reference | 1 | 41 / 56 | 0.78 / 1.21 | 0.06 / 0.09 | 0.07 / 0.11 | 0.27 / 0.31 | does not fold |
| Q1 | TPU web (0.2 / 0.4 mm) on rigid sticks | 2 | 72 / 86 | 1.04 / 1.44 | 0.08 / 0.11 | 0.10 / 0.14 | 0.30 / 0.34 | 245 × 24 × 25 |
| Q2 | Rigid-panel pleat, TPU hinges (hinge-only / full underlayer) | 2 | 91 / 102 | 1.52 / 1.88 | 0.12 / 0.15 | 0.14 / 0.18 | 0.34 / 0.38 | 245 × 24 × 25 |
| Q3 | Z-seam blades + co-printed TPU lips and stop straps | 2 | 93 | 1.97 | 0.15 | 0.18 | 0.38 | as P2 |

Every dimension behind these masses is my assumption (given per candidate below); treat each mass as
±30 %. P10 is round 1's K unchanged.

---

## 2. Tier 1 — pinned-blade family

### P1. Today's hollow blades with a printed stop, wider overlap, tail

- **Sketch:** the present 12 hollow blades, unchanged in section. Changes: tip overlap raised to about
  5 mm (wider tip or a 132° open angle); the 22 mm tail; a printed open stop; hub clamp with a printed
  spring cap so the faces press.
- **Printed stop:** a 3 mm stud on each blade riding in a blind arc groove (concentric with the pin) in
  its neighbour, at r ≈ 80–100 mm where overlap is 7–9 mm. No through-hole. With a T-shaped groove the
  stud also ties the blades in z at that radius. Tolerance [calc]: 0.15 mm at r = 90 mm is 0.095° per
  seam, about 1° over 11 seams, which costs 0.35 mm of a 5 mm tip overlap. Stud load from hand opening
  is a few newtons, under 1 MPa in shear [calc]; a fast flick is the risk — the print-in-place fan
  designers report broken tabs [sourced].
- **Why it cannot seal well by print** [calc/geometry]: neighbouring faces touch (pitch = thickness),
  so any radial lip on one blade collides with the next blade's face during travel. Only arcs
  concentric with the pin can stay engaged. Sealing rests on face pressure over the overlap, and the
  blades are known to lift 5 mm at the tip. A lip-and-groove that rides up 0.5 mm on the last degree is
  possible but is the detent again.
- **Mass / effort:** 212 + 10 (tails) + 4 (studs) + 0–14 (overlap) = 226–240 g; 0.50–0.54 J at 65 mm.
  Inside the 300 g cap.
- **Grip:** tail fixes palm pain; hub stays 30 mm.
- **Build:** as today, about 12–14 h, 12 parts + pin [R1]. **Durability:** best of all. **LEDs:** best
  (hollow 2.5 mm section, as the V2.5 notes assume).
- **AO:** existing 33-knob codec plus overlap and open angle; shape held rigidly. **TO:** the present
  per-blade problem with the stiffness/buckling target the project already wants. Real but known.
- **Simulation:** rigid CFD, the existing pipeline; leak through pressed seams remains unmodelled.
- **Role [judgement]:** the low-risk fallback and the control. It fixes stop and grip, improves but does
  not fix the seal, and does nothing for effort.

### P2. Z-seam rib-and-web blades (12 blades)

- **Sketch:** each blade is a single printed skin following the same surface of revolution, with an
  up flange along the trailing edge and a down flange along the leading edge (a shallow Z in section),
  and low ribs on both faces. Printed on edge as now. Blades stack on the pin at a pitch p larger than
  the skin t.
- **How it nests, stops and seals** [calc/geometry]: room between skins is p − t. Closed, blade k+1 sits
  directly above k; its down flange hangs beside k's leading edge, k's up flange stands under k+1's
  trailing edge. Opening moves k+1's leading edge toward k's trailing edge; the down flange sweeps over
  k's skin and at full open meets k's up flange along the entire 220 mm seam. Engagement
  e = h_up + h_down − (p − t). Internal ribs must pass under the flange: height a ≤ (p − t) − h.
  - p = 2.5 mm (today's hub height, 30 mm), t = 0.45: flanges 1.5 mm, engagement 0.95 mm, internal
    ribs up to 0.55 mm each side (rib section 1.55 mm deep).
  - p = 2.0 mm (hub 24 mm), t = 0.45: flanges 1.25 mm, engagement 0.95 mm, ribs 0.3 mm each side.
  - p = 2.5 mm, t = 0.84 (two walls): flanges 1.1 mm, engagement 0.56 mm.
  Giving each flange a small inward lip makes the pair a hooked standing seam, which also resists the
  blades lifting apart. The earlier seam review reached the same conclusion for "facing L-hooks in the
  interface": opening is exactly the motion that engages them
  (`docs/research/seam_options_2026-11-29/3_challenge.md` §D).
- **Stiffness** [calc]: Z section 33.6 mm wide, t = 0.45, flanges 1.6 × 1.5 mm: I = 5.7 mm⁴, equal to
  a flat plate 1.27 mm thick at the mass of a 0.59 mm plate. First bending mode on the real outline
  about 6.5 Hz in vacuum, 5.6 Hz with printed modulus and air (scaled from the corrected 4.22 Hz for
  1.2 mm in `8_verification.md` §5). Today's blade is 8.8 Hz. So a single blade is semi-rigid
  (frequency ratio about 2.8); engaged seams join the flanges into 11 double ribs, which should raise
  it, by an amount I have not calculated.
- **Mass** [calc]: skin 7,400 mm² × 0.45 mm = 4.13 g; flanges 2 × 221 mm × 2.3 mm² = 1.27 g; ribs 0.6 g;
  boss 0.3 g; tail 0.65 g → 6.95 g per blade; ×12 + pin = **85 g**. With a two-wall 0.84 mm skin,
  **128 g**. Inertial work 0.17 / 0.27 J at 65 mm, a third to a half of today.
- **Fold:** 242 × 55 × 24–30 mm. Hub height is a design variable traded against engagement and rib depth.
- **Open shape:** stop is the seam itself, distributed over 11 lines, so no single small tab carries it.
- **Grip:** tail as V1.1; less than half the swing weight.
- **Build:** 12 identical blades on edge, about 7–10 h [judgement]; no supports if the flange lips are
  kept under 0.4 mm overhang. A 55 mm tall, 0.45 mm single wall 220 mm long is the print risk; the
  curved meridian and the bottom flange help it stand. The 0.84 mm skin is the safe variant.
- **Durability:** thin PLA edges chip; flange lips are small features. PETG is the safer material.
- **LEDs:** no room in a 0.45 mm skin. Options: a translucent skin lit from the hub or pin (V2.5
  concepts A and B), or thicker guard blades carrying the light and battery. Weaker than P1.
- **AO:** meridian, dish, planform, overlap, length (now up to about 300 mm), open angle. Shape is held
  as long as seams stay engaged. **TO:** a genuine problem for the first time — rib layout on a skin
  under stiffness, buckling and the nesting-height constraint a + b ≤ p − t, with skin thickness and
  pitch as sizing variables and a mass range of 85–240 g across the family.
- **Simulation:** rigid CFD of a sealed stepped sheet (the case report 4 calls the cleanest), plus a
  one-way shell check under inertial and aero load; 2–3× the rigid cost.
- **Unknowns [judgement]:** whether 0.6–1.0 mm of hook engagement survives blade flex and print
  tolerance over 220 mm; whether all 11 seams close together; friction and wear on the flanges.

### P3. Print-in-place captured-rail fan

- **Sketch:** P2-like blades printed together in the closed stack, on edge, with 0.3 mm gaps, a
  print-in-place pin through the bosses and a captured stud-in-arc rail between each pair. One job, no
  assembly.
- **Mass:** 0.84 mm skins (a single wall is too fragile to break free from its neighbours) + rails →
  **136 g**, 0.28 J at 65 mm.
- **Seal / stop:** rails give stop and z-tie at one radius; the rest of the seam is face clearance of
  0.3 mm by construction — it prints with a gap.
- **Build:** one plate, about 10–12 h [judgement]. Risk: 220 × 55 mm faces 0.3 mm apart fusing or
  stringing together; one fused pair scraps the fan.
- **Durability:** existing print-in-place fans report tabs breaking when opened fast and blades
  separating; one designer doubled the rail overlap and says it "compromises in other areas" [sourced,
  search summary].
- **AO / TO / simulation:** as P2 but with a built-in 0.3 mm seam gap to model.
- **Verdict [judgement]:** attractive as a product ("print, snip, use"), worse than P2 on sealing and
  on risk. A later packaging of P2, not a separate line.

### P4. Eight wide dished Z-seam blades

- **Sketch:** P2's construction with 8 blades at 18° (tip 75 mm including 5 mm overlap) and a
  deliberately dished meridian.
- **Why wider** [calc]: a surface of revolution with meridian slope α has curvature sin α / r across
  the chord. Arch rise over a chord c is c² sin α / (8r); a shallow arch raises lengthwise bending
  stiffness by about 1 + 1.07 (rise / t)². At r = 165 mm:

  | Blades | Chord (mm) | Dish 5° | 10° | 15° |
  |---|---|---|---|---|
  | 12, t = 0.45 | 44 | 1.1× | 1.4× | 1.8× |
  | 8, t = 0.45 | 59 | 1.3× | 2.1× | 3.5× |
  | 8, t = 0.84 | 59 | 1.1× | 1.3× | 1.7× |
  | 6, t = 0.45 | 77 | 1.8× | 4.2× | 8.1× |

  This corrects round 1 §2 D ("curvature cannot do the job"). The gain is real only for thin skins,
  wide blades and a real dish — and the dish is the same meridian lever V1's CFD favoured.
- **Mass:** 8 × 8.4 g + pin = **69 g** (0.45 mm), **106 g** (0.84 mm); 0.14 / 0.23 J at 65 mm.
- **Fold:** 242 × 75 × 16–20 mm: thinner hub, wider closed fan. 7 seams instead of 11.
- **Build:** 8 blades, 75 mm tall on edge; about 6–8 h [judgement]. Taller thin walls are harder.
- **LEDs / durability:** as P2.
- **AO:** as P2 plus blade count and dish as first-order variables. **TO:** as P2 plus shell action.
- **Needs:** the 12-blade lock (ADR-0005) relaxed — the owner's call.
- **Simulation:** as P2; a dished shell under load can snap through, which a static check misses [R1].

### P5. Tuned-flex tapered blades with a printed ribbon (round 1's H, made Tier 1)

- **Sketch:** 12 flat blades tapering 1.2 → 0.4 mm, linked near the tips by a single-layer printed PETG
  ribbon threaded through slots and held by printed clips.
- **Mass / effort** [R1]: 90 g, 0.16 J at 65 mm. Fold 14 mm at the hub, the thinnest.
- **Seal / stop:** overlapping strips that close on one half-stroke and open on the other; ribbon sets
  the angle. The ribbon folds at each blade: at 0.2 mm thick and a 1 mm fold radius the strain is 10 %
  [calc], plastic in PETG, so it is a consumable (a 10-minute reprint). Slots are small holes in the
  surface, which the project forbids in principle.
- **AO / TO:** thickness map and planform; little 3D shape. **Simulation:** two-way coupling, 30–100+ h
  per run. As dimensioned it sits at a frequency ratio of 2.0–2.6 and does not test the tuning
  guideline it relies on [R1].
- **Verdict [judgement]:** without film it has the worst seal of the pinned family and the worst
  simulator. Parked.

### P9. Blades sharing levels ("two or three interleaved decks")

- **Geometry** [calc]: blades on the same level cannot overlap, so they can only close until they
  touch. With D levels and full coverage when open, the closed fan spans 144° / D. Two decks close to
  72°; three to 48° (179 mm wide at the tip); twelve is the present fan. Hub height is D × pitch.
- **Consequence:** a three-deck fan is 6 mm thick at the hub and 179 mm wide closed. It trades the
  thick hub for a wedge that does not fit a pocket. Mass and effort as P2.
- **Verdict:** fails the fold requirement. Useful only as the statement of the trade: every level
  removed widens the closed fan.

### P10. Telescoping or rolled

- Telescoping [R1]: about 244 g, 24 sliding parts, twice the seams. A rolled thin sheet takes a set:
  PLA creeps measurably well below its glass transition [sourced, search summary]. Rejected.

### P11. Printed paddle (reference, does not fold)

- **Sketch:** handle, radial ribs, rim and a one- or two-layer printed skin, printed flat in two 72°
  halves joined by a printed dovetail on the centre rib (one joint on the H2C).
- **Mass:** skin 0.0608 m² × 0.2 mm = 15 g (0.4 mm: 30 g), ribs 12 g, rim 2 g, handle 12 g →
  **41 / 56 g**; 0.07 / 0.11 J at 65 mm. About 3 h.
- **Role:** prices folding for a printed fan, and is the cheapest way to test whether 3D shape matters
  (print it flat and dished). Unrestricted shape, rigid CFD valid if ribbed.

---

## 3. Tier 1 — printed leaf, pleat and fabric family

### The "membrane-folding paradox", addressed directly

The project record (R9/R10, kept in `docs/history/report-final.md.pre-cleanup.bak`) rejected a
continuous membrane because "3D corrugation cannot print flat", plus TPU spring-back.

- **What is true:** a doubly curved membrane (non-zero Gaussian curvature) cannot be flattened, so it
  cannot be printed as a flat sheet and folded into shape.
- **What is not:** a fan pleated along radial lines is developable. It prints flat exactly, in two 72°
  halves on this printer. Curved creases are also developable and give a cupped fan when folded.
- **Three print routes, each with a specific weakness** [calc/judgement]:

  | Route | How | Crease | Sticks | Main weakness |
  |---|---|---|---|---|
  | Flat, then fold | 0.2 mm first layer as the sheet, thicker panels and sticks on top; two halves | Strong direction (first-layer lines laid across the crease) | Strong (lines along the stick) | One joint; creases must be folded in by hand and take a set; 250 g/m² |
  | Standing, vase-style, half-closed | Radial direction vertical; each layer is a 24-segment zigzag; 160 mm tall; about 1.3 h | Strong (strand continuous round the corner), but one 0.42 mm wall, twice the strain | Weak (layers across the stick) | Sticks snap in handling; 520 g/m²; wall cannot be thinned at the crease |
  | On edge, closed | Pleat stack lying on its side | Weak (the crease is a layer bond) | Strong | Creases peel |

  Printing half-closed halves the crease travel (±90° instead of 180°). Printing the pleats in 3D also
  means a non-developable rest shape can be printed directly, which answers the paradox as stated.
- **The real obstacle is the crease material.**
  - Strain [calc]: bending a sheet of thickness t to radius R strains it t / 2R. A 180° fold confined
    to a zone 3 mm wide has R ≈ 1 mm: 10 % at t = 0.2 mm, 21 % at 0.42 mm. Staying under 2 % (PLA's
    elastic range) at 0.2 mm needs R = 5 mm, a flex zone 16 mm wide; the pleat panels are 6–23 mm wide.
    So a PLA or PETG crease works plastically every time the fan is opened.
  - Published endurance [sourced, PDF read]: printed living-hinge specimens folded 180° at 2.2 Hz —
    PLA 163 cycles, nylon 199, PETG 857 (s = 93), PP over 1 million, TPU stopped unbroken at 2 million.
    Specimens were two-shell, 100 % infill, pre-bent warm; a single 0.2 mm layer will differ, and I
    found no numbers for it. A hobbyist report says single-layer PLA crazes when folded [sourced].
  - At three openings a day a PETG crease at that endurance lasts under a year, PLA about two months
    [calc]. PP would do it, but PP warps, sticks poorly to the bed and is called unsuitable for
    beginners by a printer maker [sourced, search summary]; it is also outside "PLA/PETG".
  - Creep: pleats stored closed take a set, so the fan resists opening flat; thin PLA in a hot car
    relaxes entirely [judgement, with the creep source above].

### P6. Printed pleated leaf on printed sticks

- **Sketch:** 12 sticks + 2 guards on a pin, leaf from r = 80 to 220 mm, 24 pleats, all one material.
- **Mass** [calc]: leaf 0.0528 m² × 0.42 mm PETG = 28 g (flat route, 0.2 mm + panel ribs: 17 g); sticks
  12 × 2.4 g = 29 g; guards 14 g; pin 1.5 g → **72 g** (62 g). 0.11 (0.08) J at 65 mm — the lowest
  effort of any folding Tier-1 option, but 1.4–1.6× round 1's fabric leaf.
- **Stiffness is the surprise** [calc]: a pleated wall kept at a residual zigzag depth h has bending
  stiffness t h² / 12 per unit width. At h = 4 mm and t = 0.42 mm that equals a flat plate 1.9 mm
  thick. The pleated printed leaf is stiff along the radius provided the open stop holds the zigzag.
  Across the pleats it is an accordion, so each pleat still needs a stick to the pin.
- **Seal / stop:** continuous sheet; the leaf going taut is the stop. Best of Tier 1 on both.
- **Fold:** about 245 × 24 × 25 mm. **Grip:** classic rivet-above-the-end stick fan.
- **Build:** 2–4 h; one joint (flat route) or weak sticks (standing route).
- **Durability:** the crease, as above. This is the deciding weakness.
- **LEDs:** along a few sticks only.
- **AO:** stick meridian, planform, residual pleat depth, curved creases. **TO:** stick taper and panel
  rib layout; small. **Simulation:** rigid CFD is defensible only if the pleat depth is held and the
  sticks are stiffened; otherwise membrane-and-beam coupling, the most expensive case.

### P7. Rigid-panel pleat with print-in-place knuckle hinges

- **Sketch:** 24 rigid panels (0.6 mm) joined along radial lines by piano-hinge knuckles, sticks inboard.
- **Mass** [calc]: panels 39 g; knuckles 23 lines × 140 mm × about 10 mm² = 40 g; sticks, guards, pin
  45 g → **124 g**, 0.25 J at 65 mm.
- **Fold:** a printable knuckle is about 4 mm across, so 24 panels stack to about 48 mm. Worse than
  today's hub.
- **Seal:** knuckle clearances of 0.3 mm along 3.2 m of hinge line. **Durability:** good (true hinge).
- **Verdict:** trades crease fatigue for mass and a thick stack. Dominated by P2.

### P8. Chainmail or tile-mail leaf — is it airtight enough?

- **Porosity** [calc]: square tiles on a linked backing need a gap to articulate. 8 mm tiles with
  0.5 mm gaps: 1 − (8/8.5)² = 11 % open; 10 mm tiles with 0.4 mm gaps: 7.5 %. Ring mail is far more
  open, 20–40 % by inspection of typical designs [judgement]. By the leak rule in §1 the leaked share
  is about equal to the open fraction: 8–11 % for tile mail, against 1.6–1.8 % for the seams the owner
  already found unacceptable. I found no published permeability measurement for printed chainmail;
  the one research fabric found reports stiffness only [sourced, search summary].
- **Mass:** tiles plus links come to about 2 kg/m² → 106 g of leaf at large radius, **160 g** total,
  0.39 J. It has no bending stiffness and rattles.
- **Verdict:** no. Leakier, heavier and floppier than any alternative.
- **One idea worth recording:** overlapping scales seal when pressed one way and open the other, a
  printed one-way valve. It would send wind to one side by wasting the other half-stroke, which the
  owner's two-stroke objective argues against.

---

## 4. Tier 2 — rigid + TPU co-printed

### Evidence on the rigid–TPU joint and on TPU as a hinge or web

- **Adhesion, PLA–TPU** [sourced, PDF read]: butt-joint tensile strength 0.39–5.06 MPa depending on
  layer height and nozzle temperature (best at 0.1 mm layers, 240 °C; 2.68 MPa at 0.2 mm; 4.24 MPa
  with thin layers only near the joint). Every specimen failed at the interface. The strength comes
  from a micro-zigzag interlock where the two materials alternate, not from chemistry.
- **Adhesion, PLA–TPU, flat face-to-face** [sourced, page read]: shear strength 0.37–0.39 MPa between
  stacked cylinders; surface roughness had no direct effect.
- **PETG–TPU:** no controlled number found. User and reviewer reports say TPU bonds better to PETG
  than to PLA, that adhesion to PETG is "moderate" and designs should interlock, and that a PLA–TPU
  contact under 5 mm pulled apart with a tug. The printer maker says its TPU prints with PLA and PETG
  "through beam interlocking" on dual-nozzle machines [all sourced, search summaries only].
- **What this means** [calc]: even 0.4 MPa over a stick's 3 × 160 mm contact is 190 N, against a total
  air load of about 0.4 N. Strength in shear is not the issue; peel at an edge during folding is.
  Design every joint as an interlock (TPU captured between rigid layers, or interleaved in-plane),
  never as a butt or lap bond.
- **TPU fold fatigue** [sourced, PDF read]: the same hinge study stopped its TPU specimens unbroken at
  2 million 180° folds. Fatigue is not a concern for a fan hinge.
- **Printability of 0.2–0.4 mm TPU webs** [sourced, search summaries; judgement]: thin TPU walls leak
  through gaps between lines unless flow and temperature are raised; a 0.5 mm single-wall TPU bottle
  was reported watertight after a flow increase; airtight 0.2–1.2 mm membranes are reported from soft
  pellets, not filament. Expect a single 0.2 mm layer to have pinholes; two layers (0.4 mm) with
  crossed lines is the practical minimum for an airtight web. Fan pressures are about 7 Pa, so small
  pinholes matter far less than in pneumatics.
- **Spring-back** (the old objection): TPU does not hold a crease. A TPU web or hinge returns to its
  printed shape, so the printed state should be the open state and the closed fan needs a printed
  clasp. That is a design rule, not a blocker.

### Q1. TPU web on rigid sticks (round 1's G)

- **Sketch:** 12 sticks + 2 guards; a 0.2–0.4 mm TPU web from r = 60 to 220 mm printed as the first
  layers, sticks printed over it with the web captured. Two 72° halves, joined at a doubled stick by a
  printed snap. With two nozzles there is no pause or purge.
- **Mass** [calc]: web 13.6 / 27 g; sticks stiffened to the bamboo-like sizes `8_verification.md`
  asks for, 43 g; guards 14 g; pin 1.5 g → **72 / 86 g**; 0.10 / 0.14 J at 65 mm.
- **Web billow** [calc]: a flat 0.4 mm TPU strip (E ≈ 26 MPa, from memory) spanning 43 mm under 7 Pa
  deflects about 0.5 mm. Small, if the web is taut when open.
- **Seal / stop:** continuous; web tension is the stop, soft. **Fold:** about 245 × 24 × 25 mm.
- **AO / TO:** stick meridian, taper, planform, web thickness; modest. **Simulation:** flexible sticks
  with a membrane — the most expensive case, unless sticks are made stiff enough to treat as rigid.
- **Verdict [judgement]:** a sealed, durable leaf fan that is fully printed. It is not light for a leaf
  fan and gives the optimizer and the simulator the least.

### Q2. Rigid-panel pleat with TPU hinges

- **Sketch:** round 1's L with the fabric replaced by TPU. 24 PETG panels (0.6 mm, slim spine each)
  joined by 2–3 mm TPU hinge strips interleaved with the panel edges in the same layers; sticks inboard.
- **Mass** [calc]: panels 34 g; TPU 1.5 g (hinges only) or 13 g (full underlayer, safer bond); sticks
  and gorge 40 g; guards 14 g → **91 / 102 g**; 0.14 / 0.18 J at 65 mm.
- **Seal / stop:** continuous; guards latch at 144° and hold the pleats at a residual angle.
- **Shape:** a corrugated, optionally cupped plate that is rigid between hinges; rigid CFD is
  defensible if the residual angle is held. **Fold:** 24 × 0.7 mm panels + guards, about 25 mm.
- **AO:** pleat depth, cone, crease curvature, planform. **TO:** panel thickness and rib layout.
- **Risk [judgement]:** 23 hinge lines of interleaved bi-material detail; residual-angle control;
  no prior printed example found.

### Q3. Z-seam blades with co-printed TPU lips and stop straps

- **Sketch:** P2 (or P4), with the rigid hook replaced or backed by a TPU lip along each seam flange,
  and optionally a short TPU strap between neighbours near the tip, captured in printed pockets.
  Blades print on edge, so an edge lip is simply the first or last few millimetres of the print in the
  second material.
- **Mass:** P2 + about 8 g = **93 g**; 0.18 J at 65 mm.
- **What the TPU buys:** a compliant seal that tolerates the print and flex errors a rigid 0.6–1 mm
  hook may not; a soft, quiet stop; friction that holds the open position. Bond is a line of
  2.5 × 220 mm, over 200 N even at 0.4 MPa [calc], and can be interleaved.
- **Cost:** it is Tier 2, and TPU-on-skin friction may make opening sticky.
- **AO / TO / simulation:** identical to P2.
- **Also applies to P1:** a TPU wiper lip is the one printed seal that works on today's hollow blades,
  because it can ride on the neighbour's face through the whole travel.

### Where the confirmed second material and the larger bed change things

- Tier 2 is now buildable in one job, so Q1–Q3 are real options rather than pause-and-swap
  experiments. Their buildability scores assume this; with a single-nozzle machine each would drop one
  point and Q2 would fall below P1.
- The larger bed removes one joint from every flat-printed sector (P6, P11, Q1, Q2) and lets blade
  length grow to about 300 mm. It does not change the order of the top options.
- Neither changes the Tier-1 result: P2 and P4 lead because of geometry, not because of the printer.

---

## 5. Simulability

| Architecture | Rigid CFD valid? | Extra physics needed | Cost per evaluation [R1] |
|---|---|---|---|
| P1 hollow blades | Yes | Seam leak under pressed faces is unmodelled | 5–20 h whole fan |
| P2, P4, Q3 Z-seam | Yes, if seams stay engaged | One-way shell check (stiffness, buckling; snap-through for P4) | 2–3× rigid |
| P3 print-in-place | Yes | 0.3 mm built-in seam gaps to resolve | rigid, finer mesh |
| P9 three-deck | Yes | — | rigid |
| P11 paddle | Yes | — | rigid |
| P7, Q2 rigid-panel pleat | Conditionally | Residual pleat angle must be held; beam model for sticks | rigid + seconds |
| P6 printed leaf | Only with stiff sticks and held pleats | Otherwise membrane and beam coupling | 100+ h, unreliable |
| P5 tuned flex | No | Two-way coupling | 30–100+ h |
| Q1 TPU web | No, unless sticks are stiff | Membrane and beam coupling | 100+ h, unreliable |
| P8 tile mail | No | Porous, articulated | not practical |

The architectures that score highest on the owner's other criteria are also the ones the existing
simulator can handle. That was not true of round 1's shortlist.

---

## 6. Scoring

Scores 1–5, 5 best (risk: 5 = lowest). **All scores are judgement**, anchored on the §1 table (effort),
the seam and leak arithmetic (seal/stop), folded size, part count and print hours (build), the cited
endurance data (durability), and §5 (simulability). Wind potential is not calculated anywhere; it is
judged from swept area, sealing and whether the shape is held.

Weights: printed tier ×5 (Tier 1 = 5, Tier 2 = 3); wind ×3; effort ×3; seal/stop by print ×2.5; fold,
build, durability, AO richness, TO richness, simulability, risk ×2; comfort ×1.5; LED ×1. Maximum 150.

| # | Architecture | Tier | Wind | Effort | Seal | Fold | Comf | Build | Dur | AO | TO | Sim | LED | Risk | Total | % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P11 | Paddle (no fold, reference) | 5 | 5 | 5 | 5 | 1 | 5 | 4 | 4 | 5 | 4 | 5 | 4 | 5 | 135.0 | 90 |
| P2 | Z-seam rib-and-web, 12 blades | 5 | 4 | 4 | 4 | 3 | 4 | 3 | 3 | 4 | 5 | 4 | 3 | 3 | 118.0 | 79 |
| P4 | 8 wide dished Z-seam blades | 5 | 4 | 4 | 4 | 2 | 4 | 3 | 3 | 5 | 5 | 4 | 3 | 3 | 118.0 | 79 |
| Q3 | Z-seam blades + TPU lips | 3 | 4 | 4 | 5 | 3 | 4 | 3 | 4 | 4 | 5 | 4 | 3 | 3 | 112.5 | 75 |
| P9 | Three-deck (fails fold) | 5 | 4 | 4 | 4 | 1 | 3 | 3 | 3 | 4 | 4 | 4 | 3 | 3 | 110.5 | 74 |
| Q2 | Rigid-panel pleat, TPU hinges | 3 | 4 | 4 | 5 | 4 | 4 | 3 | 4 | 4 | 4 | 3 | 3 | 2 | 108.5 | 72 |
| P1 | Hollow blades + printed stop | 5 | 3 | 1 | 2 | 3 | 3 | 4 | 5 | 4 | 3 | 4 | 5 | 4 | 105.5 | 70 |
| P3 | Print-in-place captured rail | 5 | 3 | 3 | 3 | 3 | 4 | 3 | 2 | 4 | 4 | 4 | 3 | 2 | 103.5 | 69 |
| P6 | Printed pleated leaf | 5 | 3 | 5 | 5 | 4 | 4 | 2 | 1 | 3 | 3 | 2 | 2 | 1 | 101.5 | 68 |
| P5 | Tuned-flex + printed ribbon | 5 | 3 | 4 | 2 | 4 | 4 | 4 | 3 | 3 | 3 | 1 | 2 | 2 | 99.0 | 66 |
| Q1 | TPU web on sticks | 3 | 3 | 4 | 5 | 4 | 4 | 3 | 4 | 3 | 3 | 1 | 3 | 2 | 97.5 | 65 |
| P7 | Knuckle-hinged panel pleat | 5 | 3 | 3 | 3 | 1 | 3 | 2 | 4 | 3 | 3 | 3 | 3 | 2 | 94.0 | 63 |
| P8 | Tile-mail leaf | 5 | 1 | 2 | 1 | 3 | 3 | 2 | 4 | 1 | 1 | 1 | 2 | 2 | 71.0 | 47 |
| P10 | Telescoping | 5 | 2 | 1 | 1 | 4 | 2 | 1 | 2 | 2 | 2 | 2 | 1 | 1 | 68.5 | 46 |

P9 scores well only because folding carries a weight of 2; a fold score of 1 means it fails a stated
requirement, and it is excluded on that ground. The same applies to P11, which is a reference.

### Sensitivity [calc]

| Change | Order of the folding options at the top |
|---|---|
| Base | P2 = P4 (118), Q3 (112.5), Q2 (108.5), P1 (105.5), P3, P6 |
| Tier weight halved | P2 = P4 (105.5), Q3 (105.0), Q2, P1 |
| Tier weight doubled | P2 = P4, P1, P3, Q3, P6 — Tier 2 drops below all sound Tier-1 options |
| Tier weight zero | **Q3 (97.5)**, Q2 (93.5), P2 = P4 (93.0) |
| Effort weight doubled | P2 = P4, Q3, Q2, P6; P1 falls to ninth |
| AO, TO and simulability doubled | P4 (146), P2 (144), Q3, Q2, P1 = P3 |
| Fold weight doubled | P2 (124), P4 (122), Q3, Q2 |
| Seal weight doubled | P2 = P4, Q3, Q2, P6 |
| Risk ignored, build doubled | P2 = P4, Q3, Q2, P1 = P3 |

- P2 and P4 are first among folding options in every case except when the printed-tier preference is
  removed entirely, where the TPU-lipped version of the same blade (Q3) leads by about 4 points.
  So the architecture is stable; the only thing the tier weight decides is whether the seam is rigid
  or has a TPU lip.
- P2 and P4 are separated only by fold (P2) against AO richness (P4). That is a choice about the
  12-blade lock, for the owner.
- P1 is third among Tier-1 options at base and falls when effort is weighted up.
- Limits: the top three share one untested feature, the Z-seam. If it fails, P2 and P4 lose about one
  point each on seal, wind, durability and risk (about 19 points) and land at P1's level; Q3 would
  then lead, which is the scoring's way of saying the fallback is a TPU lip.

---

## 7. Shortlist, failure modes, cheapest tests

Print times are judgement at roughly 10–15 g/h for thin on-edge parts.

### Tier 1

**1. P2 — Z-seam rib-and-web blades, 12 blades.**
- *Why:* fully printed stop, seal and tie from blade geometry; a third to a half of today's inertial
  work; keeps the pin, the fold proof, the on-edge print path and the rigid simulator; gives TO a real
  problem.
- *Main way it fails:* the hook does not hold. Under 1 mm of engagement, thin blades that flex and
  FDM tolerance over 220 mm let the seams skip or never close together, and the fan is P1 with thinner,
  floppier blades. Second: a 0.45 mm on-edge wall does not print cleanly, forcing 0.84 mm and 128 g.
- *Cheapest test — three-blade seam coupon, about 2–2.5 h, 21–32 g:* three adjacent full-length blades
  on a pin, printed at 0.45 mm and again at 0.84 mm skin. Measure: does the skin print without holes
  (backlight); do the seams close along the whole length at once (feeler gauge, light); force to lift
  a tip 5 mm with seams engaged against disengaged (spring scale); angle repeatability over 50
  open–close cycles. Kill: light visible along more than a fifth of a seam, or a tip lift force under
  twice the disengaged value, at both skin thicknesses.

**2. P4 — eight wide dished Z-seam blades.**
- *Why:* the same seam with 7 joints instead of 11, a 16–20 mm hub, the lowest mass of the pinned
  family, and shell stiffening that makes dish, count and thickness one coupled problem — the richest
  AO/TO space on the list.
- *Main way it fails:* the tape-spring gain does not appear in printed parts (free edges, layer
  anisotropy, snap-through), or a 75 mm closed width is not acceptable to the owner. It also needs the
  12-blade lock lifted.
- *Cheapest test — flat against dished pair, about 2 h, 17–20 g:* two wide blades of identical outline
  and 0.45 mm skin, one flat and one with a 12° dish; clamp at the boss, hang 20 g at the tip, compare
  deflection. Prediction written first: dished deflects about 2.5–3× less. Kill: under 1.5×.

**3. P1 — today's hollow blades with a printed arc-stud stop, wider overlap and tail.**
- *Why:* lowest risk, best durability, best LED host, everything reused. It is the control the others
  are measured against and the fallback if the thin skin fails.
- *Main way it fails:* it does not seal — the blades still bend apart between the stud and the tip —
  and effort stays at 0.50–0.54 J. It then remains a correct but heavy, leaky fan.
- *Cheapest test — two-blade stop coupon, about 2 h, 36 g* (two present blades with stud and blind arc
  groove at r = 90 mm, tip overlap 5 mm): open-angle repeatability on the template over 50 cycles, a
  flick-open test for stud breakage, seam light test with the hub clamped. Kill for the stop: more
  than ±0.15° per seam or a broken stud. The seal result here is the baseline P2 must beat.

### Tier 2

**Q3 — Z-seam (or present) blades with co-printed TPU edge lips and straps.**
- *Why:* the smallest step into Tier 2; it makes the seam tolerant of exactly the errors most likely
  to kill P2, and it is the only printed seal that also works on the hollow blade.
- *Main way it fails:* the lip peels at its ends, or TPU friction makes the fan sticky to open; TPU
  on this printer turns out to be troublesome (unverified).
- *Cheapest test — lipped blade pair, about 1.5–2 h:* two blades with a 3 mm TPU lip on the top edge,
  one with a plain butt transition and one interleaved. Pull the lip with a spring scale; fold it 500
  times; seam light test; opening torque by feel. Kill: lip peels under 5 N or after 500 folds, in
  PETG as well as PLA.

**Optional 25-minute test that settles the printed leaf (P6):** one quarter leaf (six pleats, 160 mm
tall) printed standing in PETG, plus three flat 0.2 mm crease strips in PLA and PETG. Fold each fully
until it cracks, counting. Kill: under 1,000 folds in PETG. I expect it to be killed; it is cheap
enough to make that a measurement.

**Reference worth printing anyway:** the paddle P11, flat and dished, about 3 h each.

Total for the three Tier-1 coupons and the Tier-2 coupon: about 8–9 h of printing, under 120 g.

---

## 8. Does the evidence support staying with pinned rigid blades?

**Yes, as the main line under these requirements — with the interface between blades redesigned.**

- *Calculation:* every fully printed alternative to pinned blades is either heavier per area than the
  fabric it replaces (printed leaf, 6–13×), leaky (tile mail, 8–11 % open), thick when folded (knuckle
  pleat, 48 mm) or not a folding fan (three-deck, paddle). The pinned Z-seam blade reaches 0.14–0.27 J
  of inertial work with a printed seal and stop.
- *Sourced:* a one-material pleated fan in PLA or PETG has a crease life of hundreds of folds; the
  materials that survive (PP, TPU) are either outside Tier 1 or hard to print.
- *Judgement:* round 1's case for the leaf family rested on effort and on sealing by construction.
  Without fabric, its effort lead shrinks to roughly 1.2–1.4× on the total proxy (0.28–0.31 J against
  0.37–0.47 J at 65 mm) and its durability collapses. The pinned family keeps the simulator, the TO
  problem, the LED options and the project's code.

What the evidence does **not** support is the present seam: flat faces at a pitch equal to the blade
thickness, which leaves no room for a printed seal or stop. That is the thing to change, and it is why
the skin thickness is a mechanical decision as well as a mass one. Mass itself can stay a free
variable under the 300 g cap; the family spans 85–240 g.

Three cautions:
1. The Z-seam is my proposal and is untested. The whole ranking above P1 depends on a 2-hour coupon.
2. Nothing here adds wind evidence. Round 1's open questions (the stroke, the objective, flat against
   curved) are unchanged and still come first.
3. If the coupons kill both the rigid hook and the TPU lip, Tiers 1–2 have not delivered a gap-free
   seam, and the owner's own rule then admits Tier 3 (the film strip of ADR-0010) on the same blades.

---

## 9. Sources, and what was and was not read

- Balderrama-Armendariz, MacDonald, Valadez, Espalin, "Folding Endurance Appraisal for Thermoplastic
  Materials Printed in Fusion Deposition Technology", SFF Symposium 2016:
  https://utw10945.utweb.utexas.edu/sites/default/files/2016/188-Balderrama-Armendariz.pdf —
  **PDF text extracted and read.** Cycle counts, 180° at 2.22 Hz, two shells, 100 % infill, 0.25 mm
  layers, specimens pre-bent 10 times at 80 °C. Hinge thickness not found in the extracted text.
  Journal version https://link.springer.com/article/10.1007/s00170-019-04196-x — **not fetched**
  (redirect to a login); its "PP one million, TPU over two million, others under 1,000" is from a
  search summary and agrees.
- Xue, Boudaoud, Robin, Cruz Sanchez, Daya, "Influence of layer thickness and nozzle temperature on
  the interlocking adhesion strength of additive manufactured multi-material interface", SFF 2022:
  https://utw10945.utweb.utexas.edu/sites/default/files/2022/Influence%20of%20Layer%20Thickness%20and%20Nozzle%20Temperatur.pdf
  — **PDF text extracted and read** (Table 2: 0.39–5.06 MPa; all failed at the interface).
- Brancewicz-Steinmetz, Sawicki, Byczkowska, Materials 14(21):6464 (2021):
  https://pmc.ncbi.nlm.nih.gov/articles/PMC8585249 — **fetched and read by the fetch tool** (shear
  0.37–0.39 MPa).
- PETG–TPU and printer-specific reports: https://forum.bambulab.com/t/tpu-85a-90a-with-pla-or-petg/189114 ,
  https://forum.bambulab.com/t/some-thoughts-on-tpu-multi-material-printing/160014 ,
  https://forum.bambulab.com/t/tpu-multi-material-and-left-nozzle-question/261509 —
  **search summaries only.** No controlled PETG–TPU strength found.
- TPU airtightness: https://ebooks.iospress.nl/pdf/doi/10.3233/ATDE200179 ,
  https://makerworld.com/models/750023 , https://arxiv.org/abs/2503.20957 ,
  https://forum.prusa3d.com/forum/original-prusa-i3-mk2-s-others-archive/tpu-printed-tube-is-air-permeable-while-i-need-non-permeable
  — **search summaries only.**
- Single-wall prints holding water:
  https://blog.prusa3d.com/watertight-3d-printing-pt1-vases-cups-and-other-open-models_48949/ —
  **search summary only.**
- Single-layer PLA crazing when folded: reader comments at
  https://hackaday.com/2022/05/01/bend-your-prints-to-eliminate-supports/ — **fetched**; anecdote.
- Schleede and Howell, "Effect of Thickness on Fatigue Life on Creased Thin PLA", BYU 2017:
  https://scholarsarchive.byu.edu/jur/vol2017/iss1/24 — **abstract page fetched; it gives no numbers.**
  This is the most relevant source for P6 and its body was not read.
- PP printing difficulty: https://help.prusa3d.com/article/polypropylene-pp_167126 — **search summary.**
- PLA creep below the glass transition: https://arxiv.org/abs/2302.11240 — **search summary.**
- Printed fans: https://www.printables.com/model/944878-collapsible-hand-fan-print-in-place (tabs break
  if opened fast), https://makerworld.com/models/3000340 and related MakerWorld listings (rail overlap
  doubled after breakage reports) — **search summaries only**; none reports mass or wind. I found no
  printed fan with an interlocking edge seam of the kind proposed in P2, no single-wall pleated printed
  fan, and no TPU-web fan. Absence of a find is not proof of absence.
- Chainmail fabric: https://physicsworld.com/a/chain-mail-fabric-stiffens-under-pressure/ — **search
  summary**; no permeability data exist that I could find, so §3 P8 is my geometry.
- Printer capabilities: from the coordinator's message; not checked against a maker page.
- From memory, unverified: TPU 95A modulus (about 26 MPa) and density; PETG density; PLA elastic strain
  limit of about 2 %.

## 10. What is calculation, sourced, and judgement

- **Calculation:** every mass, inertia and joule figure in §1; seam overlap against radius; Z-seam
  engagement, rib-height limits and section stiffness; dish stiffening factors; pleat stiffness; crease
  strains; printed areal masses; tile-mail open fraction and the leak rule; bed fits; deck-count fold
  ratio; score totals and sensitivities. Weakest inputs: assumed feature sizes (±30 % on mass), the
  shallow-arch formula applied to a tapering blade with free edges, beam-level stiffness for plates,
  and the unmeasured stroke behind every effort number.
- **Sourced:** fold endurance by material; PLA–TPU interface strengths; qualitative PETG–TPU, TPU
  airtightness, PP printability, PLA creep and print-in-place fan reports (the last five from search
  summaries).
- **Judgement:** all scores and weights; print times; wind potential; the ring-mail porosity range;
  the claim that engaged seams stiffen the fan; the shortlist, failure modes and kill thresholds; and
  the verdict in §8.
