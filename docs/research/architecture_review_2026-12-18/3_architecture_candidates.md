# Architecture review 2026-12-18 — 3. Candidate architectures from the goals up

Scope: generate and compare fan architectures against the fixed goals (wind per
unit effort at ±40°, 2 Hz; folds compact; comfortable; hobby FDM + hand assembly;
optimizable by simulation/ML; LEDs later). Every number is tagged **[calc]**
(my arithmetic, inputs stated), **[sourced]** (URL in §7), **[given]** (from the
brief) or **[judgement]**.

---

## 0. Headline findings

1. **Effort is dominated by swing inertia, not by air.** Aerodynamic work for the
   144° × 220 mm sector is about 0.06–0.11 J per cycle [calc, drag coefficient
   2–4]; the current fan's inertial work is 0.42 J [given, reproduced in §1].
   Every architecture with a thin leaf or thin blades cuts the inertial term by
   3–10×. No aerodynamic shape refinement on the current blade can buy that.
2. **The inner half of the radius is aerodynamically almost irrelevant.** The
   region inside r = 110 mm contributes 6 % of the cube-weighted swept area
   ∫s³dA (the quantity aerodynamic work scales with); inside r = 60 mm, 0.8 %
   [calc]. Shape authority, sealing effort and mass should all be judged by what
   they do in the outer half.
3. **Returns diminish below about 0.05 J of fan inertial work**, because the hand
   itself costs roughly 0.1 J per cycle (hand inertia about the wrist assumed
   1.5 × 10⁻³ kg·m² — [judgement], anthropometric order of magnitude, not
   sourced). Going from 212 g to 45 g cuts total effort about 2.6×, not 10×.
4. **The owner's own wind data already ranks the architectures**: a 23.6 g
   leaf fan gives 3.4 m/s at about 9 % of the current fan's inertial work; the
   current fan needs every seam taped to reach 3.8 m/s [given]. The rigid
   12-blade fan is the worst of the tested fans per unit effort by a wide margin.
5. **The trade is optimizability.** The lightest architectures (leaf on sticks)
   have the weakest shape authority and need fluid–structure simulation to be
   honest; the current rigid architecture simulates cleanly but optimizes the
   smaller term. The shortlist in §6 is built around that tension.

---

## 1. Method and common numbers

**Kinematics [given]:** θ(t) = A sin ωt, A = 40° = 0.698 rad, ω = 2π·2 = 12.57 rad/s.
Peak angular velocity Aω = 8.77 rad/s; peak angular acceleration Aω² = 110 rad/s².
Tip (s = 0.27 m from the wrist) reaches 2.37 m/s and 30 m/s².

**Inertial work model [calc]:** two accelerations per cycle, no energy recovery:
W = 2 × ½ I (Aω)² = 76.97 × I (J, with I in kg·m²). Check against the brief:
the current fan as a uniform trapezoid shell (12 → 51 mm over 220 mm), 212 g,
blades spread uniformly over ±72°, wrist 50 mm behind the pin, rotation axis in
the fan plane through the wrist:

- ⟨r⟩ = 132.7 mm, ⟨r²⟩ = 0.02113 m²; ⟨cos φ⟩ = 0.757, ⟨cos² φ⟩ = 0.617
- I/m = d² + 2d⟨r⟩⟨cos φ⟩ + ⟨r²⟩⟨cos² φ⟩ = 0.0025 + 0.01004 + 0.01304 = 0.02558 m²
- I = 0.212 × 0.02558 = 5.42 × 10⁻³ kg·m² → W = 0.417 J. Matches the 0.42 J given.

The same formula is applied to every candidate, component by component (script
logic: each component has a mass, a radial range, a radial weighting and either
"spread over ±72°", "at the two guards" or "on the centre line").
Columns W₅₀ and W₆₅ use wrist-to-pin distances of 50 mm and 65 mm; a tail moves
the hand down the fan, so 65 mm is the fairer number for tailed designs.

**Aerodynamic work [calc, crude]:** quasi-steady normal-plate drag,
W_aero = ½ρ C_D · S₃ · (Aω)³ · 8/(3ω), with S₃ = ∫(d + r cos φ)³ dA = 3.31 × 10⁻⁴ m⁵
over the 0.0608 m² sector. C_D = 2 → 0.057 J; C_D = 4 → 0.114 J. Oscillating
plates carry extra added-mass and vortex loads, so treat this as 0.06–0.11 J.
All full-size sealed 220 mm candidates share roughly this term; they differ in
inertia, leakage and (for flexible ones) in how deformation changes the flow.

**Total effort proxy [calc + judgement]:** W_total ≈ W_fan + 0.12 J (hand) +
0.08 J (air). Current fan: 0.62 J. This is the denominator used for "effort".

**Materials [calc from standard densities unless marked]:** PLA 1.24 g/cm³
[given]; PET film 1.39 g/cm³ → 12 µm = 17 g/m², 25 µm = 35 g/m²; TPU 95A about
1.21 g/cm³ → 0.4 mm web = 484 g/m²; 20D ripstop nylon 34–41 g/m² [sourced];
nylon tulle 10–19 g/m² [sourced] (open mesh — leaks air); polyester organza
30–35 g/m² [sourced].

**Printable sizes:** one extrusion ≈ 0.4 mm is the floor for a 0.4 mm nozzle;
two walls ≈ 0.8 mm is the usual functional minimum; use whole multiples of line
width [sourced]. Flat-printed plates step in layer heights (0.2 mm typical), so
0.4 / 0.6 / 0.8 / 1.2 mm plates are natural [judgement].

**Bed limit [calc]:** an open 144° × 220 mm sector has a chord of
2 × 220 × sin 72° = 418 mm; a 72° half has 259 mm; a 48° third has 179 mm.
Anything printed "open and flat" on a 256 mm bed must be made in three 48°
sectors and joined, or printed as individual blades/sticks.

**Stiffness scale [calc]:** a flat PLA strip 30 mm wide, 220 mm cantilever
(E = 3.3 GPa, uniform, in vacuum) has first bending frequency
0.4 mm → 2.2 Hz, 0.6 → 3.3 Hz, 0.8 → 4.4 Hz, 1.2 → 6.5 Hz, 2.5 → 13.6 Hz.
A 0.8 mm strip deflects roughly 20 mm under the aero load (7 Pa × 0.0069 m²
≈ 0.05 N) and roughly 40 mm under its own inertial load at 110 rad/s² [calc,
cantilever point-load approximation]. So plates of 0.4–1.2 mm sit exactly in the
range where the drive frequency (2 Hz) is comparable with the natural frequency,
which is the regime the literature says matters (§7.4). The current 2.5 mm
hollow blade is far above it and behaves as rigid.

---

## 2. The candidates

Summary of the mass and inertia arithmetic (details per candidate below):

| # | Architecture | Mass (g) | I₅₀ (10⁻³ kg·m²) | W₅₀ (J) | % of 0.42 J | W₆₅ (J) | W_total₅₀ (J) |
|---|---|---|---|---|---|---|---|
| — | Current V1 | 212 | 5.42 | 0.417 | 99 | 0.495 | 0.62 |
| A | V1.1: tail + film seams | 224 | 5.49 | 0.422 | 101 | 0.501 | 0.62 |
| B | Printed sticks + glued pleated leaf | 44 | 0.47 | 0.037 | 9 | 0.047 | 0.24 |
| C | Hybrid: short inner blades + outer leaf | 68 | 0.73 | 0.056 | 13 | 0.073 | 0.26 |
| D | Thin ribbed rigid shell blades (0.6–0.8 mm skin) | 90–110 | 1.8–2.4 | 0.14–0.18 | 33–43 | 0.17–0.22 | 0.34–0.38 |
| E | Fewer, wider blades (6 at V1 wall / 8 at 0.8 mm) | 197 / 100 | 5.2 / 2.1 | 0.40 / 0.16 | 94 / 39 | 0.47 / 0.20 | 0.60 / 0.36 |
| F | Printed ribs/venation on airtight fabric | 44 | 0.53 | 0.041 | 10 | 0.052 | 0.24 |
| G | TPU web between rigid ribs (0.2 / 0.4 mm web) | 56 / 69 | 0.87 / 1.28 | 0.067 / 0.098 | 16 / 23 | 0.082 / 0.119 | 0.27 / 0.30 |
| H | Tuned-flex tapered brisé blades (1.2 → 0.4 mm) | 90 | 1.70 | 0.131 | 31 | 0.159 | 0.33 |
| I | One-piece paddle, frame + film (reference) | 28 | 0.38 | 0.029 | 7 | 0.035 | 0.23 |
| I′ | One-piece paddle, 0.8 mm shell | 75 | 1.72 | 0.133 | 32 | 0.156 | 0.33 |
| J | Few-spar tensioned membrane | 37 | 0.43 | 0.033 | 8 | 0.042 | 0.23 |
| K | Telescoping rigid blades | ~244 | 6.2 | 0.48 | 114 | 0.57 | 0.68 |
| L | Rigid-panel pleat printed on fabric | 61 | 1.11 | 0.085 | 20 | 0.103 | 0.29 |
| ref | Bamboo + fabric, 21 cm, 23.6 g [given] | 23.6 | ~0.47 | ~0.04 | ~9 | — | ~0.24 |
| ref | Stick + film, 34.5 cm, 126 g [given] | 126 | ~4.0 | ~0.31 | ~73 | — | ~0.5 |

All rows [calc]; the two reference rows assume a plausible mass split and are
only indicative. Print times below are [judgement] at roughly 15–20 g/h for
thin-walled parts on a Bambu-class machine.

### A. Current rigid blades patched with film seams and a tail (V1.1)

- **Sketch:** as built, plus a 22 mm tail below the pin and a film strip across
  each of the 11 seams (seal and open stop).
- **Mass:** 212 g + tails 12 × (22 × 12 × 2.5 mm = 0.66 cm³ ≈ 0.8 g) ≈ 10 g
  + film 11 × 0.22 × 0.015 m × 17 g/m² = 0.6 g + adhesive ≈ 1.5 g → **≈ 224 g**.
- **Inertia:** 5.49 × 10⁻³ kg·m², 0.42 J at d = 50 mm; **0.50 J** if the tail
  moves the wrist to 65 mm from the pin. The tail fixes palm pain but raises
  effort about 19 %.
- **Fold:** 242 × 51 × 30 mm (hub stack unchanged).
- **Seal / open stop:** film strips; 11 hand-glued joints that also must fold.
- **Comfort:** tail helps; the swing weight does not change.
- **Build:** known; about 12–14 h print, 12 blades + pin, 11 film strips.
- **Durability:** film peel at the fold line is the weak point.
- **LEDs:** best of all candidates — the 2.5 mm hollow blade has an interior.
- **Design variables:** the existing 33-knob codec (rib meridian, panel offsets,
  thickness). Shape is held rigidly, so rigid CFD is valid. But the optimizer
  works on the ~0.08 J aero term while 0.42 J of inertia is fixed by the
  construction; earlier project findings also showed panel authority is small.
- **Verdict [judgement]:** the control, not a contender. Best case from the
  owner's data is 3.8 m/s at 0.62 J total.

### B. Classic sticks and pleated leaf, printed sticks

- **Sketch:** 12 inner sticks + 2 guards on a rivet 25 mm above the stick ends.
  Each inner stick: a flat "gorge" 100 × 10 × 1.2 mm, continuing as a slim rib
  120 mm long tapering 4 → 2 mm wide, 0.8 mm thick, glued into a pleated leaf
  that spans r = 100–220 mm. Guards are 245 mm, about 14 mm wide, ribbed.
- **Mass:** gorge 1.2 cm³ = 1.49 g; rib 0.29 cm³ = 0.36 g; tail 0.30 cm³ = 0.37 g
  → 2.2 g per stick × 12 = 26.6 g. Guards 2 × 6 g = 12 g. Leaf area
  ½ × 2.513 × (0.22² − 0.10²) = 0.0483 m² × 40 g/m² ripstop = 1.9 g, plus glue
  ≈ 1.5 g. Rivet 1.5 g. **≈ 44 g.** (Commercial bamboo equivalents: 21–39 g
  [sourced listings]; owner's is 23.6 g [given].)
- **Inertia:** 0.47 × 10⁻³ kg·m² → **0.037 J (9 %)**.
- **Fold:** about 245 × 22 × 20 mm (14 × 1.2 mm sticks + guards; pleat width
  = tip arc 553 mm / 13 gaps / 2 ≈ 21 mm). The most compact candidate.
- **Seal:** continuous leaf; nothing to seal. **Open stop:** leaf goes taut.
- **Comfort:** rivet above the stick ends gives a natural head to hold; very
  low swing weight.
- **Build:** print about 3 h, 15 parts. Manual: cut leaf, score 26 pleats, glue
  12 ribs + 2 guards — 1–2 h of craft work and the main quality variable.
- **Durability:** 0.8 mm PLA ribs can snap if the closed fan is bent; PETG is
  safer. Leaf tears start at glue-line ends.
- **LEDs:** ribs are 2–4 mm wide — room for a thin flexible LED filament along
  a few sticks; the leaf is a good diffuser. Battery in a guard.
- **Design variables:** stick count; leaf inner radius; outer planform r(φ);
  open angle; stick bending stiffness along its length (taper); stick pre-curve
  out of plane (cups the fan into a shallow cone); residual pleat angle
  (corrugation depth). **Can it hold an optimized 3D shape?** Only a developable
  pleated surface on bendy ribs. Honest simulation needs the ribs' bending
  (their natural frequency is a few Hz, §1), so rigid CFD is not valid.
- **Risk [judgement]:** not that it fails — it is centuries-proven — but that
  the optimizer has little to do and the result is "a normal fan".

### C. Hybrid: short rigid shaped inner blades plus outer leaf

- **Sketch:** 12 overlapping rigid blades from the pin to r = 110 mm (12 → 27 mm
  wide, 1.2 mm), each carrying a slim rib into a leaf over r = 110–220 mm.
- **Mass:** blade 110 × 19.5 × 1.2 mm = 2.57 cm³ = 3.2 g; rib 0.33 g; tail 0.4 g
  → 3.9 g × 12 = 47 g; guards 16 g; leaf 0.0456 m² × 40 = 1.8 g + glue 1.5 g;
  rivet 1.5 g → **≈ 68 g**.
- **Inertia:** 0.73 × 10⁻³ → **0.056 J (13 %)**.
- **Fold:** 245 × 27 × 22 mm. **Seal:** leaf outside; inner seams remain but
  sit where they matter least. **Open stop:** leaf.
- **Build:** about 4–5 h print; same leaf work as B.
- **Design variables:** the split radius; inner blade shape; everything in B.
- **The problem [calc]:** the shaped rigid part covers the zone that produces
  6 % of ∫s³dA. It puts the optimizable geometry where it has almost no
  aerodynamic authority and the un-optimizable leaf where all the authority is.
  The inner blades are effectively a structural hub and a place for LEDs.
- **Verdict [judgement]:** dominated by B/F unless the inner blades are wanted
  for looks or lighting.

### D. Much thinner rigid shell blades with stiffening geometry

- **Sketch:** 12 blades of the current planform and optimized meridian, but as a
  single skin 0.6–0.8 mm thick, printed on edge as now, with a slim spine rib
  and edge beads on one face.
- **Mass:** skin 220 × 31.5 mm = 6930 mm² × 0.8 mm = 5.54 cm³ = 6.9 g (0.6 mm:
  5.2 g); boss, spine and beads ≈ 1.5 g; tail 0.6 g → 9.0 g (7.3 g) per blade;
  ×12 + film 2 g → **≈ 110 g (90 g)**.
- **Inertia:** 2.35 (1.82) × 10⁻³ → **0.18 J (0.14 J), 43 % (33 %)**.
- **Fold:** hub stack 12 × ~1.5–2 mm = 18–24 mm; 242 × 51 mm.
- **Seal / stop:** same seam problem as today, worse because thin blades gap
  more easily; film strips still required.
- **A geometric limit on "curvature for stiffness" [calc/geometry]:** blades
  that z-stack on one pin can only slide past each other if their shape is a
  surface of revolution about the pin axis. That allows curvature along the
  blade length but not across the chord — and only chordwise curvature
  (tape-measure style) stiffens a blade against lengthwise bending. So
  curvature cannot do the job; ribs within the stack pitch must. A shallow
  radial bead that nests when closed would have to ride out of its neighbour's
  groove on opening, which needs axial slack (it could double as a detent, but
  that is a separate invention).
- **Stiffness reality [calc]:** a plain 0.8 mm skin has a first bending
  frequency near 4 Hz and deflects tens of mm in the stroke. With a 2 mm spine
  it is stiffer, but this candidate is honestly "semi-flexible"; rigid CFD on
  it would repeat the known flex-blindness. It converges on H unless ribs are
  substantial.
- **Build:** about 6 h; on-edge walls 220 mm long and 0.8 mm thick need brims
  and are wobble-prone. **Durability:** thin PLA on edge has layer lines along
  the length (good in bending) but chips at the edges.
- **LEDs:** only along the spine rib.
- **Design variables:** existing codec + skin thickness + rib layout (this is
  where structural topology optimization with a stiffness/buckling target
  would finally have real work to do).

### E. Fewer, wider blades

- **Sketch:** 6 blades at 24° pitch (12 → 102 mm wide) or 8 at 18° (12 → 77 mm).
- **Mass:** at the current wall, total blade area drops from 12 × 6930 =
  0.083 m² to 6 × 12 540 = 0.075 m² → 212 × 0.075/0.083 ≈ 191 g + tails
  → **≈ 197 g**, 0.40 J (94 %). With 0.8 mm skins and 8 blades: 8 × (220 × 44.5
  × 0.8 mm = 7.8 cm³ = 9.7 g) + bosses 16 g + tails 6 g → **≈ 100 g**, 0.16 J.
- **Fold:** 242 × 102 × 15 mm (6 blades) or × 77 × 20 mm (8). Thinner stack,
  but a 100 mm-wide closed fan is not "compact" in the usual sense.
- **Seal:** 5 or 7 seams instead of 11; each is longer in overlap.
- **Design variables:** as A plus blade count. Wider blades can carry real
  chordwise shape, but the surface-of-revolution stacking limit in D still
  applies.
- **Constraint relaxed:** the 12-blade lock (ADR-0005).
- **Verdict [judgement]:** blade count alone does not touch the dominant term.
  Only worth it combined with D's thin skin.

### F. Printed ribs / venation directly on an airtight fabric leaf

- **Sketch:** B's layout, but the ribs are printed onto the leaf: print two
  layers, pause, lay fabric, continue so the rib encapsulates the fabric. Beyond
  the 14 radial ribs, a printed pattern of fine secondary stiffeners (like
  insect-wing veins) can be put on each pleat panel, never crossing a fold line.
  Because of the bed limit the leaf is made as three 48° sectors joined at
  doubled ribs. Fabric must be airtight (ripstop, taffeta or film-laminated
  mesh), **not** tulle — hobby tulle fans exist [sourced] but tulle is an open
  net and would leak.
- **Mass:** ribs 12 × (gorge 0.9 g + rib 160 mm tapering, 1.1 g + tail 0.37 g)
  = 28.4 g; guards 12 g; fabric ½ × 2.513 × (0.22² − 0.06²) = 0.0563 m² × 40
  = 2.3 g; rivet 1.5 g → **≈ 44 g**; secondary veins add 2–5 g.
- **Inertia:** 0.53 × 10⁻³ → **0.041 J (10 %)**.
- **Fold:** as B, a little springier: about 245 × 24 × 22 mm.
- **Seal / stop:** continuous leaf; leaf tautness.
- **Build:** about 3–4 h in three plates; pause-and-insert each time; fabric
  clamped with magnets or clips [sourced practice]. No gluing of ribs; two
  sector joints. Adhesion needs a tuning session (§7.2).
- **Durability:** peel 0.4–1.4 N/mm for PLA on polyester/nylon meshes
  [sourced]; fan loads are tiny (total aero force ≈ 7 Pa × 0.056 m² ≈ 0.4 N
  [calc]), so the threat is handling and fold fatigue at rib edges, not air.
  One reported result is that washing halves adhesion [sourced, snippet].
- **LEDs:** channels can be printed into ribs; fabric diffuses.
- **Design variables:** everything in B **plus the stiffener layout on the
  leaf** (a 2D topology/size optimization of where printed material goes on a
  membrane), rib taper, and planform. That is a large, physically meaningful
  space that a surrogate can learn. **Shape holding:** flat or shallow cone
  with designed stiffness; not arbitrary 3D shape.
- **Simulation:** shell/membrane structural model plus CFD. Membrane wrinkling
  is the hard part; short spans between ribs (≤ 43 mm at the tip) keep it
  tractable.

### G. Multi-material: TPU webs or living hinges between rigid ribs

- **Sketch:** as F, but the leaf is a printed TPU web (first one or two layers),
  with rigid ribs printed on top. Only one filament change per plate, so an
  automatic material changer is not strictly needed.
- **Mass:** web 0.0563 m² × 0.4 mm = 22.5 cm³ × 1.21 = 27 g (0.2 mm: 13.6 g);
  ribs and guards as F 42 g → **≈ 69 g (56 g)**.
- **Inertia:** 1.28 (0.87) × 10⁻³ → **0.098 J (0.067 J), 23 % (16 %)** — the web
  is 5–12× heavier per area than fabric and sits at the largest radius.
- **Fold:** 0.4 mm TPU pleats well; about 245 × 24 × 25 mm.
- **Seal / stop:** continuous web; web tautness (TPU stretches, so the stop is
  soft and the web billows more than fabric).
- **Build:** three sector plates, TPU first layers, about 5–6 h; sector joints
  in TPU are awkward. Guidance for printed living hinges is 0.4–0.8 mm in a
  flexible material [sourced]; TPU-on-PETG reportedly bonds well, PLA–TPU
  should be tested first [sourced forum].
- **Durability:** best fold life of any candidate; a single 0.2 mm TPU layer
  may have pinholes.
- **LEDs:** as F.
- **Design variables:** as F, plus web thickness map.
- **Constraint relaxed:** single material.
- **Verdict [judgement]:** F with a heavier, stretchier, harder-to-print leaf.
  Worth it only if fabric adhesion fails.

### H. Compliant blades with a designed stiffness distribution (tuned-flex brisé)

- **Sketch:** 12 separate flat blades on one pin, current planform (optionally
  3–5 mm more overlap), thickness tapering from 1.2 mm at the root to 0.4 mm at
  the tip, linked near the tip by a threaded ribbon or film strips that set the
  open angle. The blades are meant to bend: stiffness is the design.
- **Mass:** ρ∫w·t dr with w = 12 + 39x mm, t = 1.2 − 0.8x mm (x = r/L):
  ∫₀¹ (12 + 39x)(1.2 − 0.8x) dx = 14.4 + 18.6 − 10.4 = 22.6 mm² × 220 mm
  = 4.97 cm³ = 6.2 g; boss 0.8 g, tail 0.4 g → 7.4 g × 12 + ribbon 1.5 g
  → **≈ 90 g**.
- **Inertia:** 1.70 × 10⁻³ → **0.131 J (31 %)**; total about 0.33 J, roughly
  half of today.
- **Fold:** the thinnest stack: 14 mm at the hub, 5 mm at the tip; 242 × 51 mm.
- **Seal:** overlapping flexible strips press onto each other on one half-stroke
  and tend to open on the other (shingle effect); the ribbon or film limits
  that. Not as tight as a leaf. **Open stop:** ribbon/film.
- **Comfort:** tail as V1.1; less than half the swing weight.
- **Build:** the easiest new candidate — 12 flat plates, about 5 h, no supports,
  thread one ribbon. Printed flat, thickness steps in 0.2 mm; printed on edge,
  a curved meridian and continuous thickness variation are possible.
- **Durability [calc]:** 40 mm tip deflection on 220 mm gives root curvature
  ≈ 3δ/L² = 2.5 m⁻¹; at 1.2 mm thickness the surface strain is 0.15 %, far
  below PLA's yield (about 2 %); fatigue should be acceptable, PETG safer.
  PLA creep can leave a set if stored bent.
- **LEDs:** weak — thin flexing blades; a flexible LED filament near the root
  half only.
- **Design variables:** thickness map t(r) (and across the chord), planform
  w(r), overlap, ribbon radius, meridian pre-curve, material modulus. Few
  variables, each with strong physical effect. **Shape holding:** the static
  shape is simple; the *dynamic* shape is the product, and it is set by the
  stiffness map.
- **Evidence:** the MIT hand-fan study (Goon, Marthelot, Reis) reports that
  bending stiffness can be tuned to raise airflow while lowering input power,
  gives a guideline of matching drive and natural frequency, and found that
  fans made of overlapping strips deform into doubly curved shapes that further
  enhance flow [sourced]. Flexible-plate propulsion studies agree in kind:
  thrust peaks near resonance, efficiency at somewhat stiffer tuning, and
  stiffness concentrated toward the driven edge helps [sourced, snippets].
- **Simulation:** needs two-way fluid–structure coupling or a modal plate model
  driven by CFD loads; costlier per sample than rigid CFD but with a low-
  dimensional space and an analytic prior (frequency ratio).

### I. Non-folding one-piece paddle (upper-bound reference)

- **Sketch:** a handle, 12 slim radial ribs, a rim, and a film skin (frame +
  film), or a 0.8 mm one-piece shell. Printed in two or three pieces and joined
  because of the 418 mm chord.
- **Mass (frame + film):** ribs 12 × (220 × 3 × 1.2 mm = 0.79 cm³ ≈ 1 g) = 12 g;
  rim 553 mm × 2 × 1.5 mm = 1.7 cm³ = 2 g; film 0.0608 m² × 35 g/m² = 2.1 g;
  handle 12 g → **≈ 28 g**, 0.38 × 10⁻³ kg·m², **0.029 J (7 %)**.
  **Shell version:** 0.0608 m² × 0.8 mm × 1.24 = 60 g + handle 15 g = **75 g**,
  0.133 J (32 %).
- **Fold:** none (about 320 × 420 mm). **Seal:** perfect. **Open stop:** n/a.
- **Comfort:** a real handle; best ergonomics.
- **Build:** 2–4 h, 2–3 parts, one film or one glue joint.
- **LEDs:** easiest (battery in the handle, channels in the frame).
- **Design variables:** unrestricted 3D surface, planform, stiffness map.
  Rigid CFD is valid for the shell version.
- **Role [judgement]:** it tells you what folding costs. If the best folding
  candidate is within about 10 % of a paddle of equal mass, stop optimizing
  seams; if a shaped paddle is not measurably better than a flat one, 3D shape
  is not where the wind is.

### J. Few-spar tensioned membrane on a printed frame

- **Sketch:** two stiff guards and 3–5 spars on a pin; a film or ripstop sail
  with a hem cord along the outer arc; opening to a latch pulls the cord taut.
- **Mass:** spars 5 × 3 g = 15 g; guards 2 × 7 g = 14 g; sail 0.056 m² × 35
  = 2 g + cord 0.5 g; hub and latch 5 g → **≈ 37 g**; 0.43 × 10⁻³ →
  **0.033 J (8 %)**.
- **Structure check [calc]:** 2 N of hem tension puts 0.44 N·m on each guard;
  for a 2.5 × 14 mm section bent in its plane, σ = 440 / 81.7 = 5.4 MPa — fine
  short-term; PLA creeps if left open under tension.
- **Fold:** about 245 × 16 × 15 mm with the sail gathered (untidy unless
  pleated, at which point it is B).
- **Seal:** continuous. **Open stop:** latch + cord.
- **Design variables:** spar count and stiffness, sail cut (a deliberately
  slack cut gives camber under load), tension.
- **Problem [judgement]:** spans of ~100 mm at the tip billow like a sail; the
  shape under load is an aeroelastic unknown that is expensive to simulate and
  easy to get wrong. Best mass, worst predictability.

### K. Telescoping rigid blades

- **Sketch:** each blade in two nested segments so the closed length is about
  130 mm.
- **Mass:** ≈ 1.15 × current ≈ 244 g → 0.48 J (114 %). 24 sliding parts, twice
  the seams, sliding fits in FDM tolerance.
- **Verdict:** shorter in the pocket, worse on every goal that matters. Listed
  for completeness; rejected.

### L. Rigid-panel pleat ("armoured leaf") printed on fabric

- **Sketch:** a pleated fan whose 24 pleat panels are thin rigid plates
  (0.4–0.6 mm, each with a slim integrated spine) printed onto one continuous
  airtight fabric, with bare-fabric gaps of about 1 mm as the fold lines. Short
  sticks join the panels to the pin; two guards. When open, the pleats keep a
  designed residual zigzag angle, so the fan is a corrugated plate.
- **Mass:** panels ≈ 85 % of 0.0563 m² = 0.048 m² × 0.5 mm = 24 cm³ = 30 g;
  fabric 2.3 g; gorge sticks 12 × 1.3 g = 15.6 g; guards 12 g; rivet 1.5 g
  → **≈ 61 g**; 1.11 × 10⁻³ → **0.085 J (20 %)**.
- **Fold:** 24 × (0.5 + 0.1 mm) ≈ 14 mm of panels + guards → 245 × 24 × 20 mm.
- **Seal:** continuous fabric. **Open stop:** fabric tautness at the hinges.
- **Build:** three sector plates with fabric insertion, about 5 h; the fold
  gaps must stay free of plastic; highest process precision of the fabric
  family.
- **Durability:** all folding happens in 1 mm fabric hinges at panel edges —
  peel initiation sites; needs testing.
- **LEDs:** panel spines can carry channels.
- **Design variables:** pleat count; residual pleat angle (corrugation depth,
  hence stiffness); panel thickness map; planform; cone angle; crease
  curvature (curved creases would cup the fan). **Shape holding:** yes — it
  holds a corrugated, optionally cupped rigid shape, so rigid-body CFD is
  defensible, unlike B/F/J. The MIT study also flags corrugation with
  reversible buckling as raising flow while reducing load [sourced].
- **Risk [judgement]:** no prior art found for a printed rigid-panel pleated
  fan; "thick-panel origami" in rigid + flexible FDM exists only as a general
  technique [sourced].

### Variants considered and not carried

- **Roll-up slatted fan** (slats on fabric rolled round the handle): a non-fan-
  shaped rectangle with bending stiffness in one direction only; compact but
  small area at short radius. [judgement]
- **Full-circle cockade fan:** same area needs r ≈ 139 mm but sits a handle-
  length further out; no clear inertia gain and the pleated disc is paper craft,
  not an optimization target. [calc/judgement]
- **Bistable tape-spring blades:** PLA/PETG creep makes printed tape springs
  unreliable. [judgement]

---

## 3. Constraints each candidate needs relaxed

| Constraint held so far | Needs relaxing for |
|---|---|
| Single material | B, C, F, J, L (fabric or film leaf); G (TPU). Note V1.1's film seams already relax it. H needs only a ribbon. |
| 12 blades | E. B/C/F/L can keep 12 sticks + 2 guards if the count is read as "12 seams/sticks". |
| No through-holes in the aerodynamic surface | None. (Tulle would violate it in spirit; excluded.) |
| Mass under 300 g | None; all new candidates are under 115 g. |
| Compact folded stack | E (wide), I (does not fold). |
| Rigid-body CFD as the objective | B, F, G, H, J need fluid–structure treatment; D probably does. A, E, I′ and L can stay rigid. |

---

## 4. Scored comparison

Scores 1–5 (5 = best; for "risk", 5 = lowest risk). Weights reflect the stated
goals: wind per effort ×3, simulability/optimizability ×2.5 (a project goal in
itself), fold ×1.5, FDM buildability ×1.5, risk ×1.5, all others ×1. Maximum 75.
**All scores are judgement**, anchored as follows: wind-per-effort and mass on
the §2 table and the owner's wind readings; fold on the computed stack sizes;
sealing on whether the surface is continuous; buildability on part count, print
hours and manual steps; simulability on (a) whether the structure can hold what
the simulation assumes and (b) how much physically potent design space exists.

| # | Architecture | W/E ×3 | Mass | Fold ×1.5 | Seal | Comfort | Build ×1.5 | Durab. | Sim/opt ×2.5 | LED | Risk ×1.5 | Total /75 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| I | One-piece paddle (reference, does not fold) | 5 | 5 | 1 | 5 | 5 | 4 | 4 | 5 | 5 | 5 | 66.5 |
| B | Sticks + glued pleated leaf | 5 | 5 | 5 | 5 | 4 | 3 | 3 | 3 | 3 | 4 | 60.5 |
| F | Printed ribs/venation on fabric | 5 | 5 | 4 | 4 | 4 | 3 | 3 | 4 | 3 | 3 | 59.0 |
| H | Tuned-flex tapered brisé | 4 | 3 | 5 | 3 | 4 | 4 | 3 | 4 | 3 | 3 | 56.0 |
| L | Rigid-panel pleat on fabric | 4 | 4 | 4 | 5 | 4 | 2 | 3 | 4 | 3 | 2 | 53.0 |
| C | Hybrid inner blades + leaf | 4 | 4 | 4 | 4 | 4 | 3 | 3 | 3 | 3 | 3 | 52.5 |
| J | Few-spar tensioned membrane | 4 | 5 | 4 | 5 | 4 | 3 | 3 | 2 | 3 | 3 | 52.0 |
| G | TPU web multi-material | 4 | 4 | 4 | 5 | 4 | 2 | 4 | 3 | 3 | 2 | 51.5 |
| D | Thin ribbed rigid shell | 3 | 3 | 4 | 2 | 4 | 3 | 2 | 4 | 3 | 3 | 48.0 |
| A | V1.1 patched rigid | 2 | 1 | 3 | 3 | 3 | 3 | 3 | 4 | 4 | 5 | 46.5 |
| E | Fewer, wider blades | 2 | 2 | 2 | 3 | 3 | 3 | 3 | 4 | 4 | 3 | 43.0 |
| K | Telescoping rigid | 1 | 1 | 4 | 1 | 2 | 1 | 2 | 2 | 1 | 1 | 24.0 |

Sensitivity [calc]: the top four folding candidates (B, F, H, L) stay the top
four if the wind-per-effort weight is halved or the optimizability weight is
doubled; in the latter case F overtakes B (69 vs 68) and H stays third (66).
A never rises above eighth among the folding candidates.

---

## 5. Shortlist

**1. Leaf on printed sticks — build as B first, develop as F.**
Same architecture, two attachment methods: glue (B) is the zero-risk way to get
a working article this week; printing ribs and a stiffener pattern onto the
fabric (F) is what makes it an optimization problem.
*Why:* lowest effort of any folding candidate (0.04 J inertial, ~0.24 J total),
sealed by construction, open stop for free, most compact, and it matches the
construction of the two store fans that already beat or equal the current fan.
*Main way it fails:* the optimizer finds nothing — wind turns out insensitive
to rib stiffness, stiffener layout and planform within the buildable range, so
the "optimized" fan is indistinguishable from the 23.6 g store fan. Secondary:
fabric adhesion or fold fatigue in F; membrane simulation not trustworthy.

**2. Tuned-flex tapered brisé blades (H).**
*Why:* keeps what the project already has (12 identical printed blades on a
pin, single material, existing geometry and print flow), halves total effort,
gives the thinnest fold, and has the best-supported mechanism for getting more
wind for less work from structure rather than mass: stiffness tuned against the
drive frequency, with published evidence on hand fans specifically.
*Main way it fails:* the benefit of tuned flexibility in air at this scale is
small or negative for a ±40° hand stroke (the published optimum is near
resonance, where amplitude is hard to control and blades may slap), and the
overlapping seams leak on the half-stroke that opens them. Secondary: two-way
fluid–structure simulation is too slow or too inaccurate to rank designs.

**3. Rigid-panel pleat printed on fabric (L).**
*Why:* the only folding candidate that is at once sealed, light (0.085 J) and
rigid enough for the existing rigid-CFD pipeline, with real 3D shape variables
(corrugation depth, cone, crease curvature).
*Main way it fails:* buildability — fabric hinges 1 mm wide between printed
panels, across three joined sectors, may peel or foul; and corrugated panels
0.5 mm thick may still be too flexible to count as rigid.
*Fallback if it fails:* D (thin ribbed shell) keeps the rigid pipeline with
single material at about twice L's inertial work.

**Build regardless: the paddle (I)** in frame + film form, as the reference
that prices folding and tells you whether 3D shape matters at all. It costs
about 3 h of printing.

**Not shortlisted but kept as control: A (V1.1).**

---

## 6. Cheapest discriminating experiments

Ordered by cost. All use the same anemometer position and a metronome at 2 Hz
with physical ±40° stops, since the existing hand-swung wind data is weak.

1. **Inertia by pendulum, no printing (30 min).** Hang each existing fan (V1,
   bamboo, stick-and-film) open from a pin at the grip point and time 20 small
   swings; with the mass and balance point this gives I directly
   (I = m g ℓ T²/4π²). This validates the §2 table, which currently rests on
   assumed mass distributions.
2. **Ballast test on the store fan (30 min).** Tape coins to the 23.6 g fan's
   guards until its I matches V1 (about 5.4 × 10⁻³ kg·m²). Swing both versions
   for one minute each at a fixed comfortable effort and record wind and the
   achieved amplitude/frequency. This isolates the inertia penalty on a human
   and tests headline finding 1 and the 0.1 J hand assumption.
3. **Stiffness sweep with sheet stock, no printing (1–2 h).** Cut four identical
   144° × 220 mm sectors from materials spanning natural frequencies of roughly
   1.5 to 15 Hz (thin card, 0.5 mm plastic sheet, doubled card, foam board),
   on the same handle. Measure wind at 2 Hz. If wind is flat across stiffness,
   H loses its main argument and the leaf family wins on mass alone; if there
   is a clear optimum, H and F's stiffener layout both gain a real variable.
4. **Three printed articles, one print day (about 12 h machine, 3 h hands).**
   (a) B: 14 sticks + glued ripstop leaf; (b) H: 12 flat blades 1.2 → 0.4 mm on
   the existing pin with a ribbon; (c) I: frame + film paddle. Same radius and
   open angle. Measure wind, I (pendulum), and one-minute comfort against V1.1
   with seams taped. Decision rule: rank by v² ÷ W_total (momentum flux per
   unit effort). If B ≥ H within noise, the leaf family leads and experiment 5
   decides whether F is feasible; if H beats B by more than about 15 % in v²
   at equal effort, tuned flex is real and H leads.
5. **Fabric adhesion coupon (1 h).** Print five 10 × 60 mm PLA and PETG ribs
   onto ripstop nylon and polyester taffeta with the pause-and-insert method at
   two nozzle temperatures; fold each 200 times at the rib edge and peel by
   hand/spring scale. Gates F and L.

The single most discriminating low-cost step is **experiment 3**: it separates
"stiffness distribution matters" (favours H, and F's venation) from "only mass
and sealing matter" (favours plain B) before anything is printed.

---

## 7. Evidence

### 7.1 Existing printed fans

- Printed-on-mesh folding fan with 11 separate arms, centre pin and two jump
  rings; designer prints at 35–50 mm/s on mesh, recommends PETG over PLA for
  heat, warns that silk PLA handles break and against vigorous fanning/clacking:
  https://thangs.com/designer/kaizen3dprints/3d-model/Foldable%20Hand%20Fans-1324583 (fetched).
- Tulle pop-up fan: first two layers printed, tulle laid and held with magnets,
  print resumed: https://www.makerworld.com/en/models/1505429 (**not fetched —
  HTTP 403; details from the search summary only**).
- "Silk & Tulle" fan, tulle inserted at about layer 5:
  https://makerworld.com/models/1712876 (search summary only).
- Print-in-place collapsible fan, about 4 h print, tabs can break if opened
  quickly: https://www.printables.com/model/944878-collapsible-hand-fan-print-in-place
  (**not fetched — HTTP 403**; search summary only).
- All-rigid 13-part fan on one pin: https://makerworld.com/en/models/3143672;
  rigid classic fans in 14.5 and 19 cm: https://www.printables.com/model/944973-classic-hand-fan;
  ribs with a bonded face or paper leaf: https://www.makerworld.com/en/models/860637
  (search summaries only).
- General tulle-embedding technique: https://hackaday.com/2019/08/03/ (search
  summary only).
- **Gap:** none of these pages reports mass or wind. I found no printed fan with
  TPU webs, no printed rigid-panel pleated fan, and no measured comparison of
  printed fan constructions. Treat the hobby designs as proof of buildability
  only.

### 7.2 FDM on textiles

- Loh & Pei, *Fashion and Textiles* 8:2 (2021), T-peel of PLA–textile–PLA
  sandwiches on mesh fabrics: 1.3 N/mm (nylon net), 0.4 N/mm (polyester voile),
  1.4 N/mm (nylon voile); fibre type mattered more than mesh structure:
  https://bura.brunel.ac.uk/bitstream/2438/22257/3/FullText.pdf (PDF text
  extracted and read).
- Firicel et al. 2025 review: nozzle-to-fabric distance and nozzle temperature
  are the main levers (Döpke 2016; Spahiu 2017: 200 → 220 °C improves adhesion;
  slower is slightly better); larger nozzle helps; bed temperature and flow
  matter little; washing reduces adhesion (Mpofu 2020):
  https://sim.tuiasi.ro/wp-content/uploads/2025/07/29-422_FiricelSIM-2-din-2025.pdf
  (PDF text extracted and read; it gives trends, not N/mm values).
- RWTH Aachen, 1808 peel tests on pre-stressed textiles, 220 °C best for PLA:
  https://publications.rwth-aachen.de/record/1028052/files/1028052.pdf (search
  summary only).
- PLA on woven polyester, rougher/more porous fabric adheres better, adhesion
  halves after washing: https://emerald.com/insight/content/doi/10.1108/RPJ-05-2019-0138/full/html
  (search summary only).
- **Caveat:** the published numbers are for open meshes and knits. An airtight
  leaf fabric is by definition low-porosity, the unfavourable case; the
  encapsulating (print–fabric–print) layout only interlocks through pores.
  Expect the low end (≈ 0.4 N/mm) or worse until experiment 5 says otherwise.

### 7.3 Printable sizes and hinges

- One extrusion ≈ 0.4 mm possible, two walls ≈ 0.8 mm practical minimum, use
  multiples of line width: https://formlabs.com/blog/minimum-wall-thickness-3d-printing/,
  https://qidi3d.com/blogs/news/minimum-wall-thickness-3d-printing,
  https://ms-kb.msd.unimelb.edu.au/next-lab/3d-printing/design-guidelines
  (search summaries only).
- Living hinges: 0.4–0.8 mm, flexible material for the hinge with a rigid body;
  PLA alone is poor: https://hubs.com/knowledge-base/how-design-living-hinges-3d-printing;
  TPU-on-PETG bond reported good, layer bonding issues noted:
  https://forum.duet3d.com/post/317245; rigid panels with flexible material as
  thick-panel origami: https://hackaday.com/2024/12/13/origami-inspired-self-locking-structures-with-3d-printing
  (search summaries only).

### 7.4 Aerodynamics of flexible fans

- Goon, "Aeroelastic optimization of thin flapping structure", MIT S.M. thesis
  2017 (advisor Reis): hand fan as an oscillating semicircular elastic plate;
  bending stiffness can be tuned to maximize airflow while minimizing input
  power; guideline of matching drive and natural frequency; overlapping-strip
  fans deform to doubly curved shapes and enhance flow; corrugation with
  reversible buckling raises flow and lowers load:
  https://dspace.mit.edu/handle/1721.1/112462 (record page fetched; the page
  gives no numbers — the thesis PDF itself was not read). Conference abstracts:
  https://meetings-archive.aps.org/mar/2016/b40/13/ (**not fetched — HTTP 403**).
- Flexible pitching/heaving plates: thrust peaks near resonance, efficiency at
  a frequency ratio around 1.5, benefit of stiffness concentrated toward the
  driven edge: https://arxiv.org/pdf/2103.01838, https://ar5iv.arxiv.org/html/1909.05133,
  https://ar5iv.arxiv.org/html/1908.05704 (search summaries only; these are
  propulsion studies in water-like regimes, so transfer to a hand fan in air is
  an inference).

### 7.5 Masses of commercial fans and sheet materials

- 21 cm bamboo-and-fabric/paper fans: 21 g, 25 g, 31 g, 39 g in retail listings
  (e.g. https://www.vistaprint.ie/promotional-products/leisure/beach-items/bamboo-manual-hand-fan,
  https://www.sayweee.com/zh/product/TOuWA-Folding-Fan-Gray/2981340,
  https://bigamart.com/?p=8608455) — unverified listing data (search summary),
  consistent with the owner's 23.6 g.
- Large 33 cm bamboo "clack" fans: one listing at 6.74 oz ≈ 190 g, size not
  confirmed (https://www.desertcart.com.cy/products/416040293-sojourner-bags-rave-fan-large-folding-fan-clack-fan-hand);
  the owner's 126 g at 34.5 cm is the better number.
- 20D ripstop nylon 34–41 g/m²: https://ripstopbytheroll.com/products/1-1-oz-ripstop-nylon,
  https://shelbyoutdoor.com/en/p109843/hybrid-ripstop-20d-nylon-6-6-34-g-m²;
  nylon tulle 10–19 g/m²: https://www.fabricwholesaledirect.com/products/nylon-tulle-fabric,
  https://www.moodfabrics.com/woodrose-leonardo-soft-nylon-tulle-133364;
  polyester organza 30–35 g/m²: https://au.contrado.com/starlight-organza
  (search summaries only).
- PET film areal masses are computed from density, not sourced. No source was
  found for paddle-fan (uchiwa) masses; the 28 g paddle estimate is calculation.

---

## 8. What is calculation, what is sourced, what is judgement

- **Calculation (mine, reproducible from §1):** every mass, moment of inertia
  and joule figure in §2; the 6 % / 0.8 % inner-radius shares; aero work
  0.06–0.11 J; bed-fit chords; strip natural frequencies and deflections; guard
  stress; strain in a flexing blade. Weakest inputs: assumed stick/rib
  dimensions (each could move a mass by ±30 %), uniform mass distributions,
  the quasi-steady drag model, and frequencies computed for a uniform strip in
  vacuum (air loading and the wide tip both lower them).
- **Given by the brief:** current fan geometry and mass, 0.42 J, wind readings,
  store-fan masses, slicing mass model.
- **Sourced:** printed-fan prior art, textile peel strengths and parameter
  trends, wall and hinge guidelines, flexible-fan findings, fabric areal masses,
  commercial fan masses. Where only a search summary was available, §7 says so.
- **Judgement:** hand inertia (0.12 J), print times, every score in §4, the
  weights, the shortlist, the failure modes, and the claim that tulle leaks too
  much to use. The wind potential of each new candidate is not calculated
  anywhere in this report — only effort is; wind ranking rests on the owner's
  three fans and on the literature, which is why §6 puts measurements first.
