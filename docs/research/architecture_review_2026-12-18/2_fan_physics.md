# 2. Fan physics: what makes a hand fan move air well per unit of human effort

Architecture review input, 2026-12-18. Web research plus first-principles estimates.

**Claim labels.** [S] = sourced this session (URL given). [R] = my own reasoning or estimate.
[T] = training knowledge, not verified this session.

**Overall confidence: medium-low.** The peer-reviewed evidence is almost all for panels in water
with a free stream. Direct hand-fan evidence is one MIT master's thesis (abstract only, PDF
blocked), two Japanese grant summaries and student projects. The effort numbers are my own
order-of-magnitude estimates. Directions of effects are better supported than sizes.

---

## 0. Headline

1. [R] For the 212 g rigid fan, effort is dominated by **inertia, not air**. Accelerating and
   braking the fan costs roughly 1–4 W of reactive power and 0.3–0.9 N·m of peak wrist torque,
   against roughly 0.05–0.5 W and 0.01–0.15 N·m for the air load. That is about a 10x gap. For
   the 24 g store fan, fan inertia and air load are the same order, and the hand's own inertia
   is bigger than either.
2. [S][R] The literature says tuned **flexibility** is the largest aerodynamic lever (thrust
   x2–3, efficiency about x2 over a rigid panel in water experiments), and the one hand-fan
   thesis found agrees in direction. Rigid camber is the least supported lever.
3. [R] The first measurements (3.0–3.8 m/s for every fan) are **faster than the nominal tip
   speed** of a 22 cm fan at ±40°, 2 Hz (1.9 m/s peak). So either the real stroke is much more
   vigorous than nominal, or the vane anemometer a few cm away is reading the to-and-fro sloshing
   next to the fan, not the delivered jet. Either way those readings mostly measure how hard the
   person swung, and cannot rank designs.

---

## 1. Flapping-plate aerodynamics at this scale

### 1.1 Dimensionless numbers (computed) [R]

Inputs: R = 0.22 m, amplitude θ0 = 40° = 0.698 rad, f = 2 Hz, air ν = 1.5e-5 m²/s, ρ = 1.2 kg/m³.

| Quantity | Value | Note |
|---|---|---|
| Peak angular speed θ0·2πf | 8.77 rad/s (503 °/s) | |
| Tip speed, peak / stroke-mean | 1.93 / 1.23 m/s | pivot at the fan rivet; about 2.5 m/s peak if the true pivot is the wrist 7 cm below |
| Tip arc, peak to peak | 0.31 m | |
| Reynolds number (tip speed x R) | 2.8e4 peak, 1.8e4 mean | inside the 1e4–5e4 band; sharp-edged separated flow, weak Re dependence expected [T] |
| Reduced frequency k = πfR/U_tip | 1/(2θ0) = 0.72 | set by amplitude only, because there is no free stream |
| Strouhal fA/U_tip | 1/π = 0.32 | an identity for sinusoidal motion with no free stream; the true St (on free-stream speed) is infinite |
| Strouhal on a 3–3.5 m/s jet | 0.18–0.20 | if the measured speeds were a real mean jet |
| Keulegan–Carpenter number 2πa/D at 0.7R | about 3 | amplitude is about half the plate size: vortex-shedding regime, not small-oscillation |

The right family for this problem is "pitching plate in still fluid" (hovering limit, St → ∞),
not the cruising-swimmer literature. Scaling laws for quiescent flapping are described as an open
problem in a recent paper found via search [S: https://arxiv.org/pdf/2608.06561, seen as a search
excerpt only].

### 1.2 What sets the jet [R, with T support]

With no free stream the only velocity scale is the plate's own speed, so:

- Jet speed ∝ tip speed = 2πf·θ0·R_tip. Linear in frequency, amplitude and length.
- Momentum flux (thrust) ∝ ρ·S·(fθ0R)², S = swept/plate area.
- Aerodynamic power ∝ ρ·S·(fθ0R)³. For a plate rotating about its base the torque integral
  goes as R⁵, so power ∝ f³θ0³R⁵ at fixed opening angle.
- Therefore thrust per aero watt ∝ 1/(tip speed). The cheapest momentum is a big area moved
  slowly (same result as actuator-disc theory [T]). But cooling the face needs speed at the
  face, so the design target has to be stated as speed over a face-sized patch (about
  0.02–0.03 m²) at face distance, not total momentum [R].

Supporting sources:

- [S] Piezoelectric flapping fans: pressure and flow rate depend strongly on both amplitude and
  frequency; the group proposes frequency x amplitude as the figure of merit
  (https://docs.lib.purdue.edu/nanopub/477 ; https://research.ucc.ie/en/publications/development-of-piezoelectric-fans-for-flapping-wing-application/).
  Thrust correlates with an oscillating Reynolds number built on amplitude x frequency (Eastman,
  Kiefer and Kimber 2012, Exp. Fluids 53:1533; seen only through search excerpts, the exponents
  were not retrieved).
- [S] For pitching foils in a stream, thrust and power need both Strouhal number and reduced
  frequency, with added-mass and circulatory parts (Floryan et al. 2017,
  https://arxiv.org/pdf/1704.07478). Thrust rises with aspect ratio at fixed reduced frequency,
  and so does power (https://arxiv.org/pdf/1810.11170). Both seen as search excerpts.
- [S] Flat plates in oscillating flow have drag coefficients well above the steady value at low
  KC; one compilation uses C_D = 10·KC^(-1/3) with a floor near 1.95
  (https://arxiv.org/pdf/1510.01237, formula seen in a search excerpt; the abstract page did not
  confirm it). At KC ≈ 3 that gives C_D ≈ 7 for a 2D plate. A low-aspect-ratio fan will be
  lower [R]; I use C_D = 2–6 below.

### 1.3 Efficiency [S][T][R]

- Froude efficiency (thrust x stream speed / power) is zero by definition with no free stream,
  so swimmer efficiencies do not transfer directly.
- [S] Rigid pitching panels are the inefficient end of the family; flexible panels roughly
  double efficiency (Dewey et al. 2013, section 2).
- [T] Rigid pure-pitch foils peak around 10–20 % Froude efficiency; combined heave+pitch reach
  50–70 %. Not verified this session.
- [R] For a hand fan, I would expect only 10–30 % of the aerodynamic work to end up as directed
  jet kinetic energy; the rest is sideways sloshing and vortex loss. This is a guess.
- [S] Piezo flapping fans were reported as nearly an order of magnitude more efficient than
  small rotary fans (https://docs.lib.purdue.edu/nanopub/477), so flapping is not inherently a
  poor way to move air at low power.

---

## 2. Rigid versus flexible

### 2.1 Peer-reviewed panel results

- [S] **Dewey, Boschitsch, Moored, Stone and Smits 2013 (J. Fluid Mech.), read from the PDF.**
  Leading-edge-pitched panels in water. Flexible panels gave thrust gains of order 100–200 %
  and efficiency gains of order 100 % over rigid panels. Specific cases: stiffer flexible panels
  gave twice the rigid thrust coefficient; at the smallest aspect ratio one gave three times.
  The thrust and power peaks sit about 50 % above the first structural resonance. Efficiency is
  globally best when the motion is near resonance and St is 0.25–0.35. All flexible panels beat
  rigid over some frequency band, but at high enough frequency rigid thrust overtakes, because
  rigid thrust keeps rising. The authors decline to extend the 2D conclusion to 3D.
  (https://wordpress.lehigh.edu/kwm213/files/2017/01/FlexScaling_2013-1eh4sk3.pdf)
- [S] **Shinde and Arakeri (2010 preprint read in full; 2014 JFM abstract via search).** The
  closest physics to a hand fan: a foil pitching in **still** water. A rigid trailing edge
  gave a weak, divergent jet that wanders randomly in all 12 cases. Adding a flexible flap gave
  a narrow, coherent, steady jet. Only moderate flap stiffness works (dimensionless EI* about
  0.1–1); stiffer flaps meander like the rigid foil, floppier ones give a spread-out jet.
  (https://arxiv.org/pdf/1010.3577 ;
  https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/flexibility-in-flapping-foil-suppresses-meandering-of-induced-jet-in-absence-of-free-stream/1CB3CB91E74CFD179C7AFEBE9C4489E9)
- [S] Search excerpts of related work: optimally tuned flexible panels reported 122–133 %
  efficiency gain over rigid (Moored et al.); resonance boosts thrust but is "not the primary
  mechanism" for efficiency (https://meetings-archive.aps.org/dfd/2012/g15/2); the reported best
  ratio of drive to resonant frequency ranges from 0.4 to 1.3 across studies; a plate rigid
  except for a torsional spring at the leading edge gave the most thrust in one theoretical
  optimization; tuning for thrust and tuning for low power pull in opposite directions
  (https://pdf.arxiv.org/pdf/2211.13369).

### 2.2 Caveats before transferring this to a hand fan [R]

- Those experiments are in water, where the fluid's added mass bends the panel. In air at 2 Hz
  a fan leaf's bending is driven largely by its own inertia [T: Ramananarivo et al. 2011 argue
  this for flapping wings in air]. The stiffness optimum will sit at a different number.
- "x2–3 thrust" is against a rigid panel at the same drive frequency near the flexible panel's
  resonance. A human can simply swing the rigid fan differently. Expect a smaller real gain:
  my guess is 1.3–2x in jet momentum for the same effort, low confidence.
- Flexibility has a second, separate benefit: it lowers the peak load at stroke reversal, which
  is where the wrist pays most (section 6).

### 2.3 Evidence specific to hand fans

See section 3. In short: one thesis says tuned stiffness raises airflow and lowers power; a
grant report admits rigid CFD may be wrong because flex was left out; nothing found on punkahs.

---

## 3. Hand-fan studies

| Source | What it is | Finding | Quality |
|---|---|---|---|
| [S] Goon (advisor Reis), "Aeroelastic optimization of thin flapping structure", MIT S.M. thesis 2017. https://dspace.mit.edu/handle/1721.1/112462 | Experiments on a waved hand fan modelled as an oscillating semicircular elastic plate; geometry, material, drive amplitude varied | Tuning bending stiffness maximizes airflow while minimizing input power; guideline is to match drive frequency to the plate's natural frequency. A fan of overlapping strips deforms passively into a doubly curved shape and gives more flow. Corrugation gives reversible buckling that raises flow speed and lowers load | Most relevant source found. **Abstract only**: the PDF download was blocked (bot check), so no numbers |
| [S] Goon, Marthelot, Reis, "Fanning the Optimal Breeze with an Abanico", APS 2015/2016. https://meetings-archive.aps.org/mar/2016/b40/13/ | Conference abstracts of the same work | Measured elastic properties of commercial fans; analogue fans from a thin circular plate with radial slats; searched for max airflow at min input power | Search excerpt only; two archive pages returned 404 |
| [S] Nagano, Kanazawa Institute of Technology, KAKEN 13875103, FY2001. https://kaken.nii.ac.jp/en/report/KAKENHI-PROJECT-13875103/138751032001jisseki | Motor-driven uchiwa, six fin-inspired outlines, all 403 cm², bamboo and paper; 400-flag flow visualization | Outline changes where the wind goes: marlin shape sends a straight, far-reaching stream; goby and shark shapes concentrate wind near the fan; asymmetric outlines give lopsided flow | Grant summary, qualitative |
| [S] Same project, FY2002. https://kaken.nii.ac.jp/en/report/KAKENHI-PROJECT-13875103/138751032002jisseki | Rigid moving-plate CFD (k-epsilon, first-order upwind), three rectangles of equal area | A wide rectangle moved air best for equal area. Halving mesh density made the forward airflow vanish. The report states the fan's own flex was not modelled and that separation vortices may therefore differ from reality | Crude CFD, but the caveat applies directly to rigid single-blade CFD |
| [S] Hayakawa, "A Study on Optimal Structure of Uchiwa Fan" (science fair). https://abstracts.societyforscience.org/Home/PrintPdf/10736 | Water-analogue visualization and a blown-seed spread test | Flexure, bare ribs and the clamped base matter; describes the uchiwa as shedding vortices and releasing energy by elastic recoil; claims a remodelled fan gave 220 % wider, 160 % deeper wind | Student work, uncontrolled; direction only |
| [S] Japanese high-school studies (uchiwa with flex suppressed by a frame; folding-fan pleats) | Wind-speed measurements | Seen only as search excerpts | PDFs could not be fetched (redirect / 403) |
| Punkah | — | No airflow study found | Gap |

Net reading [R]: every hand-fan source that looked at flexibility says it matters, and none
supports a rigid shaped surface as best. But there is no quantitative, peer-reviewed hand-fan
result. The Goon thesis should be obtained by a person through a browser; it is the nearest
thing to prior art for this project.

---

## 4. Camber, cup and asymmetry

- [S] Steady-flow drag is strongly shape-asymmetric for deep cups: an open hemisphere has a drag
  coefficient near 1.42 concave-side-forward and 0.38 convex-side-forward
  (https://engineeringtoolbox.com/drag-coefficient-d_627.html). So in principle a cupped surface
  in a symmetric stroke pushes more air on the concave-leading half stroke: a net one-way bias.
- [R] The printed blades are gently curved, not hemispheres. For shallow camber I would expect a
  10–30 % difference in normal force between half strokes, giving a modest directional bias
  toward the concave side. Low confidence; no source found for oscillating cambered plates in
  still fluid.
- [R] That bias is not free: the stronger half stroke also costs more torque. It redistributes
  wind, it does not raise wind per effort much.
- [S] The one-way effects with evidence behind them are elastic, not rigid: reversible buckling
  of a corrugated fan raised flow speed and cut load (Goon thesis abstract), and a passive flap
  turns a wandering jet into a directed one (Shinde and Arakeri).
- [R] Lengthwise cup or corrugation is mainly valuable structurally: stiffness per gram (tape
  measure effect), and direction-dependent bending stiffness if a flexible design is chosen.
- [T] Leading-edge-vortex lift enhancement is real for revolving and translating wings at an
  angle of attack. A fan face moving normal to itself is at 90°, where the flow is fully
  separated; a stable leading-edge vortex is not the operating mechanism unless the surface
  pitches passively (which is what flexibility provides).
- [R] Rigid-blade CFD optimizing cycle-mean thrust was therefore tuning what the evidence
  suggests is the weakest lever, and with a method (rigid) that a prior fan study flagged as
  possibly wrong for vortex formation.

---

## 5. Porosity and leakage

- [S] Drag on perforated plates falls as open area rises; the bleed flow through the holes is
  the main cause; at open area above about 35 % the recirculation region behind the plate
  disappears (https://arxiv.org/pdf/2309.16295, search excerpt of its literature review).
- [S] In a wind-tunnel study of flexible plates, a single hole of 2.8 % open area measurably
  reduced drag at every position, most at the root; to first order the loss equals the momentum
  of the jet through the hole (J. Fluid Mech. 2023,
  https://www.cambridge.org/core/product/3A3E5D96BA57A8ADC11103F485D01A85/core-reader). No
  percentages were given in the fetched text.
- [S] At very small oscillation amplitude (KC below 1) 10–15 % perforation raises damping
  (https://strathprints.strath.ac.uk/80308/). This is a different regime from a fan at KC ≈ 3
  and should not be transferred [R].
- No data found for slotted plates flapping at large amplitude. Gap.
- [R] Estimate: air crosses a gap at about plate speed x sqrt(C_D), so the fraction of displaced
  air that leaks is about 1–2x the open-area fraction. Eleven 0.5 mm seams, 0.2 m long, are
  about 1.6 % open area: a predicted loss of a few percent.
- [R] The project's own reading (3.0–3.2 m/s leaky, 3.8 m/s taped, about +20–25 % speed) is far
  larger than that. Possible explanations: seams are wider than assumed; seams sit where they
  vent the pressure that feeds the edge vortices; the tape also stiffened or locked the blades;
  or it is stroke-to-stroke noise. Unresolved. Sealing is cheap, so it should be assumed
  worthwhile, but the effect size is not established.

---

## 6. Human effort

### 6.1 Sources

- [S] Self-fanning in the heat (Koch Esteves et al. 2026, Southampton): hand fan with
  accelerometer plus indirect calorimetry, 60 min at 35–37 °C. Energy expenditure did not differ
  with and without fanning (433 ± 28 vs 447 ± 64 kJ). Seven of ten participants fanned; once
  started, fanning was at a consistent work rate. (https://eprints.soton.ac.uk/id/eprint/509632/
  ; full text and the Physiological Society abstract returned 403, so fan mass and frequency
  were not retrieved.) Reading [R]: whole-body cost of ordinary fanning is below about 10 W
  metabolic, lost in measurement noise. Effort is local forearm and grip fatigue, not energy.
- [S] Preferred rhythm follows resonance: people oscillate a limb or hand-held load at the
  resonant frequency of the muscle-limb-load system, and amplitude varies inversely with
  preferred frequency (https://scilit.net/publications/953743ffbd305041cafba8815a3d28f6).
  [R] Consequence: more inertia in the hand lowers the preferred frequency, roughly as
  1/sqrt(total inertia) if stiffness is unchanged. People will swing a heavier fan slower, and
  a lighter fan faster, without deciding to. One search result reported inconsistent effects of
  added mass, so treat the size as uncertain.
- [S] Cost of swinging rises very steeply with frequency: metabolic rate for leg swinging rose
  about with the fourth power of frequency, tied to the cost of producing force in short bursts
  rather than to mechanical work (Doke, Donelan and Kuo 2005,
  https://www.sfu.ca/locomotionlab/assets/legswing2005.pdf, search excerpt). [R] By analogy,
  reactive torque is not "free" even though it does no net work.
- [S] Short-burst wrist power on a dynamometer: about 22 W flexion and 16 W extension in men at
  240 °/s (https://link.springer.com/article/10.1186/s12938-015-0110-9, search excerpt). The fan
  stroke peaks near 500 °/s, beyond the tested range.
- No source found for hand-fan grip force, wrist torque while fanning, or comfortable fan mass.

### 6.2 Order-of-magnitude estimate, ±40° at 2 Hz [R]

Assumptions: sinusoidal stroke; fan opened to 160°; rotation about an axis in the fan plane.
Low value of inertia = rotation about the fan rivet (I ≈ 0.25·m·R²); high value = rotation
about the wrist about 7 cm below (radius of gyration ≈ 0.19–0.20 m). Hand alone about the wrist
≈ 1e-3 kg·m² [T]. Air: C_D = 2–6; low = rivet axis, high = wrist axis (upper bound).

| | (a) 24 g, 21 cm | (b) 212 g, 22 cm | Hand alone |
|---|---|---|---|
| Moment of inertia, kg·m² | 2.6e-4 – 8.7e-4 | 2.6e-3 – 8.5e-3 | about 1e-3 |
| Peak inertial torque, N·m | 0.03 – 0.10 | 0.29 – 0.94 | 0.11 |
| Peak reactive power, W | 0.13 – 0.42 | 1.3 – 4.1 | 0.48 |
| Mean absolute reactive power, W | 0.08 – 0.27 | 0.8 – 2.6 | 0.31 |
| Positive muscle work if nothing is recovered elastically, W | 0.04 – 0.13 | 0.4 – 1.3 | 0.15 |
| Peak aerodynamic torque, N·m | 0.01 – 0.15 | 0.01 – 0.15 | — |
| Mean aerodynamic power, W | 0.05 – 0.5 (central about 0.15) | 0.05 – 0.5 (central about 0.15) | — |
| Static holding torque (weight x 0.12–0.17 m), N·m | 0.03 – 0.04 | 0.25 – 0.35 | — |

Readings [R]:

- **(b) 212 g:** inertial torque is about 10x the air torque; reactive power is about 5–20x the
  air power. Static holding torque is the same order as the inertial peak. Peak wrist torque
  near 0.3–0.9 N·m is perhaps 3–10 % of maximum wrist strength [T: maximum about 8–15 N·m],
  enough to fatigue over a minute. Grip must also carry it: 0.9 N·m across a 6 cm grip is about
  15 N of couple force on top of holding the weight.
- **(a) 24 g:** fan inertia and air load are comparable and both small; the hand's own inertia
  is the largest term. Below roughly 40–60 g, further mass savings buy little.
- Air power is the same for both fans by construction. All the difference in effort is inertia
  and weight.
- Elastic recovery could cut the reactive cost. With an assumed wrist stiffness of 2 N·m/rad
  [T, uncertain] the hand-plus-212 g-fan system resonates near 2.3 Hz, and the hand plus 24 g
  fan near 5 Hz. If right, the heavy fan is not as bad at exactly 2 Hz as the table suggests,
  but it also pins the user near 2 Hz, while the light fan lets them go faster. Low confidence.
- Tip speed goes as f·θ0, inertial torque as f²·θ0. For the same wind, a **larger-amplitude,
  slower stroke** costs less torque than a short fast one. A design that reads well at wide
  amplitude and low frequency suits an inertia-limited user.

### 6.3 Cross-check against the first measurements [R]

- Nominal peak tip speed is 1.9 m/s (2.5 m/s with a wrist offset), yet all fans read
  3.0–3.8 m/s. A mean jet of 3.4 m/s over even 0.01 m² carries 0.24 W of kinetic power, at or
  above my whole air-power estimate. So the real strokes were more vigorous than nominal, or
  the vane was reading local oscillating flow (a vane a few cm from a flapping surface responds
  to speed in both directions and to gusts), or both.
- The 34.5 cm fan read only 12 % more than the 21 cm fan despite 64 % more length. Consistent
  with the user slowing the stroke as inertia and air load rise (sections 6.1, 6.2).
- The 24 g fan beat the untaped 212 g fan with one ninth of the mass. On wind per effort it
  wins by a wide margin on any plausible effort model.
- A fair comparison needs a controlled stroke (motor rig or metronome plus an inertial sensor),
  speed measured at face distance (30–40 cm) over a face-sized area, and torque or handle
  acceleration logged.

---

## 7. Ranked levers for wind per unit effort

Effect sizes are my estimates [R] unless a source is cited above.

| Rank | Lever | Expected effect on wind per effort | Confidence |
|---|---|---|---|
| 1 | **Mass and moment of inertia about the wrist** | Going from 212 g to about 50 g cuts fan reactive torque about 4x and total effort (including the hand) about 2.5–3x; also lets the user swing faster, and wind speed rises linearly with frequency. Diminishing returns below about 40–60 g. Mass near the tip counts with radius squared | Direction high; size medium |
| 2 | **Stroke that the design invites** (amplitude x frequency = tip speed) | Wind speed is linear in tip speed. Wide and slow is cheaper than short and fast for the same wind. Set by the user, but driven by inertia, handle and how the fan "answers" | Medium |
| 3 | **Tuned flexibility / passive pitch** (leaf on sticks, or a compliant outer zone) | Literature: thrust x2–3 and efficiency about x2 versus rigid in water; a coherent jet instead of a wandering one in still fluid; hand-fan thesis agrees in direction. My expectation in air, by hand: 1.3–2x, plus softer reversal loads. Needs stiffness in a band, not just "floppy" | Direction medium; size low |
| 4 | **Sealing** (no gaps between blades) | Project data: about +20–25 % speed when taped (weak data). Theory for small seams: a few percent. Cheap either way | Medium that it helps; low on size |
| 5 | **Length** | Tip speed linear in length, but fan inertia grows about as m·R² and air power as R⁵. Helps only if the added length is very light. The 34.5 cm fan gained 12 % | Medium-low |
| 6 | **Area / width** | Adds momentum and jet width, not speed; air cost is proportional. Useful up to a face-sized jet, then wasted. Wider-for-equal-area was better in one crude CFD study | Low-medium |
| 7 | **Rigid camber / cup shape** | Maybe ±10–30 % directional bias, little net gain per effort. Real value is stiffness per gram | Low |

### Implications for the architecture question [R]

- The current concept (12 rigid shaped PLA blades, 212 g, rigid-CFD thrust objective) optimized
  lever 7 while paying heavily on lever 1 and forgoing lever 3.
- The evidence points toward light sticks carrying a sealed, compliant surface with stiffness
  tuned so the outer part pitches passively at the user's stroke, or a hybrid (stiff light
  spine, compliant outer or trailing zone). This is also what traditional fans converged on.
- An objective of "thrust" from rigid single-blade CFD cannot see levers 1, 3 or 4. An
  objective closer to the product goal would be speed at face distance per unit of wrist torque
  impulse (inertial plus aerodynamic plus weight), with at least one-way structural flex.
- Before any redesign: get the Goon thesis, and build a controlled-stroke test so the levers
  above can be ranked by measurement rather than by this review.

---

## 8. Not retrieved or not found

- MIT thesis PDF (bot check); two APS archive pages (404).
- Southampton self-fanning paper full text and Physiological Society abstract (403).
- Princeton page for Dewey et al. (403); the paper itself was read from the Lehigh-hosted PDF.
- PubMed forearm-inertia abstract (cookie wall); hand inertia is therefore [T].
- Gifu and Mito high-school fan PDFs (redirect / 403).
- Eastman et al. thrust correlation exponents; perforated-plate drag tables (Castro 1971,
  Steiros and Hultmark 2018 were named but not read).
- Nothing found on: punkah airflow, grip force or wrist torque while fanning, cambered plates
  oscillating in still fluid, slotted plates flapping at large amplitude.
