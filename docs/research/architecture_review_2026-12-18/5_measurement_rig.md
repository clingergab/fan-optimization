# 5. Measuring wind per unit effort at home

Architecture review 2026-12-18, topic 5. Labels: **[S]** sourced (URL given), **[R]** my reasoning or
calculation, **[T]** unverified training knowledge. Prices are [T] unless marked; I did not get a
reliable price search.

## 0. Findings that change the plan

1. **The current anemometer number is probably not measuring the simulated stroke.** At ±40°, 2 Hz the
   peak tip speed is 1.9 m/s about the pin (r = 0.22 m) and 2.6 m/s about a wrist 8 cm below it [R].
   The meter *averaged* 3.0–3.8 m/s over 10 s (`docs/phase_logs/v2_w0_ground_truth.md`). Air a few cm
   from the blade cannot average more than the blade's peak speed, so either the hand stroke is much
   larger or faster than nominal, or the vane over-reads, or both.
2. **That reading is not a jet.** A 3.4 m/s jet over the fan's 0.061 m² would carry ρAv² ≈ 0.85 N
   (86 gf) of momentum flux; the blade's peak drag at the nominal stroke is only 10–25 gf [R]. The vane
   is reading near-field back-and-forth sloshing as the blade passes.
3. **A vane meter is not signed.** It reports rotor speed; reversed flow most likely reads positive
   [T, test it: blow through the back of the head]. Vane rotors also over-read the mean in pulsating
   flow because of rotor inertia [S https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6111782/]. The
   project note that a vane on AVG is "directional" should be treated as unproven.
4. **Reading ∝ stroke.** Near-field speed scales with f × amplitude, so a 6 % change in either gives
   0.2 m/s on 3.4 m/s [R]. The uncontrolled stroke alone covers the whole 0.2–0.8 m/s range of effects
   being judged. No amount of repeats removes a fan-dependent change in stroke.
5. **For the 212 g fan, effort is almost all inertia.** Aerodynamic torque is about 3–8 % of the peak
   inertial torque [R, §2]. Any effort measurement that does not separate the two measures mass, not
   aerodynamics.
6. **The cheapest instrument that matches the simulation's units is a catch plate on a 0.01 g pocket
   scale under a motor-driven rig**, not a load cell under the rig and not the anemometer (§3).

## 1. Hand-swung protocol, no new hardware

### Protocol
- **Stroke control.** 2 Hz is 120 full cycles per minute: set the metronome to 240 bpm for a beat at
  each end stop, or 120 bpm for a beat at one end if 240 is too fast to follow [R]. Two physical end stops
  (soft foam blocks or string lines) at ±40° measured from the wrist axis; forearm resting on a table
  edge so only the wrist moves.
- **Geometry.** Vane on the tripod at a marked spot at least one blade length (25–30 cm) from the
  fan's mid-stroke plane, on the axis through the middle of the blade area, vane axis along the
  expected wind direction. Tape marks on the table for elbow and tripod. Expect far lower readings
  (roughly 0.5–1.5 m/s [R]) close to the meter's low end (0.3 m/s start; ±5 %, 0.1 m/s resolution
  [S https://lot.ahml.info/Anemometer_Manual.pdf]).
- **Averaging.** 30 s per run (60 cycles), not 10 s. Start the average after 5 s of swinging.
- **Design.** Randomized complete blocks: each block contains every fan once, order randomized
  (coin or phone RNG), 60 s rest between runs. Fatigue and room drafts then fall into the block term.
- **Blinding.** The swinger cannot be blind to the fan (weight). Blind the readout instead: display
  turned away or covered, read by a second person or filmed, and analysed under fan codes.
- **Stroke verification.** Phone at 240 fps looking along the swing axis with a printed protractor
  behind the fan: 2 Hz is 120 frames per cycle, so frequency is read to under 1 % and amplitude to
  about ±2° [R]. Film every run; reject or covariate-adjust any run off by more than 5 % in
  f × amplitude. The phone IMU strapped to the hand adds ~200 g to the swung mass and changes the
  stroke; use it only on the forearm to confirm the forearm is still [R].
- **Analysis.** Report v and also v / (2π f θ₀ r), the reading divided by measured peak tip speed.
  This removes the first-order stroke confound.

### Statistics [R]
Two readings of the same fan on two days were 3.0 and 3.2 m/s; the range of two gives σ ≈ 0.18 m/s,
a very rough estimate with one degree of freedom. Two-sided α = 0.05, power 0.8, two groups,
n ≈ 2(1.96 + 0.84)² σ²/Δ² plus one for the t correction:

| Difference to resolve | σ = 0.15 | σ = 0.20 | σ = 0.30 |
|---|---|---|---|
| 0.2 m/s | 10 runs per fan | 17 | 37 |
| 0.4 m/s | 4 | 5 | 10 |
| 0.8 m/s | 2–3 | 2–3 | 4 |

So the 0.8 m/s tape effect is probably real even at 2–4 runs each; every 0.2 m/s comparison made so
far on one run each is unresolved. About 20 runs per fan (15 minutes per fan with rests) resolves
0.2 m/s statistically. Do a first session of 10 runs of one fan to measure σ before planning.

### What it can and cannot show
- Can: large differences (≥ 0.4 m/s) between assembly states of the *same* fan (taped vs untaped),
  where mass and grip are equal.
- Cannot: compare fans of different mass or stiffness (stroke changes with the fan); give a force;
  give effort; validate CFD thrust. The point reading depends on where the jet goes, and a curved
  blade may move the jet rather than strengthen it.

## 2. Swing rig

### Loads [R]
Motion θ = 40° sin(2π·2 t): peak angular speed 8.77 rad/s (84 rpm equivalent), peak angular
acceleration 110 rad/s². Inertia of the 212 g fan about the wrist axis taken as 5.5 × 10⁻³ kg·m²,
which reproduces the project's 0.42 J per cycle (a uniform 144° sector with the axis 5 cm below the
pin gives 6.0 × 10⁻³). The 24 g fan scaled by mass: 6.2 × 10⁻⁴ kg·m².

| | 212 g fan | 24 g fan |
|---|---|---|
| Peak kinetic energy | 0.21 J | 0.024 J |
| Peak inertial torque | 0.61 N·m (6.2 kgf·cm) | 0.068 N·m |
| Peak reactive power | 2.7 W | 0.30 W |
| Mean of \|τω\| (push + brake) | 1.7 W | 0.19 W |
| Push only | 0.85 W | 0.095 W |

Aerodynamics, quasi-steady flat plate, sector 0.061 m², axis 5 cm below the pin, C_d 1.2–3 (unsteady
plates sit at the high end): peak normal force 0.10–0.24 N (10–25 gf); peak aero torque
0.02–0.05 N·m; cycle-mean aero power 0.07–0.17 W (0.03–0.27 W over axis offsets 0–8 cm). Same for
both fans if they have the same area. If the fan swings in a vertical plane, gravity adds up to
0.33 N·m for the 212 g fan.

Design torque at the fan shaft: 0.61 + 0.33 + 0.05 ≈ 1.0 N·m peak, at up to 84 rpm; continuous
mechanical power under 1 W. This is a torque problem, not a power problem.

### Mechanism options
| Option | For | Against |
|---|---|---|
| **A. Stepper + 5:1 belt, programmed sine (recommended)** | Exact frequency and amplitude regardless of fan mass; any waveform, so a recorded human stroke can be replayed; zero-backlash belt; ~1.5–2 N·m available at the shaft from a 0.45–0.59 N·m NEMA 17 | Missed steps if overloaded (detect with an encoder on the output); step ripple (far above 2 Hz, averages out); coil current says nothing about torque |
| B. Crank-rocker from a gearmotor at 120 rpm | Amplitude fixed by geometry; cheap; continuous rotation | Crank speed ripples as the fan exchanges 0.21 J twice a cycle; holding ripple to 2 % needs a 0.066 kg·m² flywheel or closed-loop speed control, otherwise the waveform depends on fan mass, which is the confound being removed; one amplitude per linkage |
| C. Direct hobby servo (25–35 kgf·cm) | Simplest; used in a published thrust jig [S https://arxiv.org/pdf/2310.10853] | Needs 0.12 s/60° under load, at the limit; amplitude sags with load; that paper reports its servo could not reach full motion at 2 Hz and large amplitude; gear wear |
| D. Scotch yoke | Pure sine in translation | Needs a rack to turn it back into rotation; no benefit here |

If B is built anyway, a centric linkage (no quick return) for ±40°: crank 25.7 mm, coupler 80 mm,
rocker 40 mm, ground 85.7 mm (a² + d² = b² + c², sin 40° = a/c); I checked the swing is 79.9°, the
dead points are 180° apart, and the transmission angle stays above 46° [R]. Crank torque peaks at
0.21 N·m.

### Layout for option A
- Output shaft: 8 mm rod in two 608 bearings in a printed frame; printed 80-tooth GT2 pulley driven
  by a 16-tooth pulley on the motor. Reflected rotor inertia ≈ 2 × 10⁻⁴ kg·m², negligible.
- Encoder: AS5600 magnet on the shaft end; logs θ(t) and proves no steps were lost.
- Grip: printed two-jaw clamp lined with 2 mm foam or TPU, closed by two thumb screws to a fixed
  gap. A V-notch locates the fan's pin and a scribed line locates the centre line. The clamp slides
  on a slotted arm so pin-to-axis distance is set and recorded (5–9 cm, to be measured on the
  operator's own grip). Store fans are clamped on the guard sticks below the rivet. A hand is softer
  than a clamp; record that as a known difference.
- Orientation: shaft horizontal, fan centre line horizontal at mid-stroke, so the fan-plane normal is
  vertical and the wind lands on a plate on a scale (§3). Mount the fan cupped side down, then
  cupped side up.
- Frame clamped to a heavy table; the plate and scale stand on a separate support.

### Parts (approximate, [T])
| Part | USD |
|---|---|
| NEMA 17, 0.45–0.59 N·m | 12–15 |
| TMC2209 driver | 5–8 |
| ESP32 board | 6–10 |
| 24 V 2–3 A supply | 12–15 |
| GT2 belt, 16T pulley, 608 bearings, 8 mm rod, screws | 12–15 |
| AS5600 encoder + magnet | 3–5 |
| 0.01 g × 500 g pocket scale | 10–15 |
| Foam board 60 × 60 cm | 5 |
| 1 kg load cell + HX711 (stage 3 torque arm) | 8–10 |
| **Total** | **about 75–100** |

Printed: frame, 80T pulley, clamp, motor cradle, encoder mount. Build time: about two weekends
including firmware.

### Prior art
- MIT thesis on exactly this problem: an oscillating semi-circular elastic plate as a model hand
  fan, in a custom apparatus measuring flow and input power; finds stiffness can be tuned to raise
  airflow while lowering input power, near matching drive and plate natural frequency
  [S https://dspace.mit.edu/handle/1721.1/112462,
  https://meetings-archive.aps.org/mar/2016/b40/13/]. I could read only the abstract; the apparatus
  chapter is worth reading before building.
- Servo flapping thrust jig: right-angle arm on ball bearings, 1 kg load cell, HX711, ESP32,
  pre-load weights so negative thrust registers, tare before each run, average thrust over a set
  time; reported averages of order 10 g [S https://arxiv.org/pdf/2310.10853].
- 3D-printed flapping apparatus with full motor and linkage dynamics and a force sensor under the
  chassis [S https://par.nsf.gov/servlets/purl/10557044].
- Characterisation framework: measure friction first, then inertia, then aero; inertial load from
  I·θ̈, or by running in vacuum [S https://mdpi.com/2504-446X/6/12/398].
- Removing inertial force by re-running without the wing, in vacuum, or with a point mass of equal
  inertia [S https://arxiv.org/pdf/2604.23359 and the search summary of a hummingbird-wing study].
- I found no ready-to-print open rig with design files. Treat the above as method references.

## 3. Wind as a force

### Expected signal [R]
Mean of the *unsigned* normal force is 5–12 gf. The simulation's objective is the *signed* cycle
mean, near zero for a flat blade. A curved blade's net thrust is therefore some fraction of that:
my guess is 0.5–3 gf (5–30 mN). This is a guess; replace it with the simulation's own thrust in
newtons for blade 00 and flat (V2 plan D9) before buying anything, and check that the simulated
motion and blade count match the rig.

### Methods
| Method | Signal | Contamination | Verdict |
|---|---|---|---|
| **Catch plate on a 0.01 g scale, 30 cm downstream** | 0.5–3 gf = 50–300 counts | None from the rig's inertia (plate is mechanically separate); room drafts ≈ 0.05 gf on 0.36 m² at 5 cm/s; the plate changes the flow | **Best first instrument.** A 60 × 60 cm plate at 300 mm is the physical twin of the 600 × 600 mm plane at 300 mm in the V1 plan |
| Rig reaction on a load cell | Same 0.5–3 gf | Tangential inertial reaction ±3.7 N (±380 gf) at 2 Hz for the 212 g fan, on the measurement axis | Possible, second choice |
| Rig standing on a kitchen scale | 0.5–3 gf on 1 g resolution | Same ±380 gf shaking the display | Not usable |
| Anemometer grid traverse | ρ∫v² dA | Vane is unsigned, over-reads pulsating flow, ±5 % and 0.1 m/s near its floor; v² doubles the error; 25 points × 30 s | Flow map only: shows where the jet goes. Rank at best, ±20–40 % |

### Why the mean is clean in principle [R]
The fan's centre of mass moves periodically, so its mean acceleration over whole cycles is exactly
zero. The cycle-mean force on the support is therefore aerodynamic force plus weight, with no
inertial term, for any mass. The practical limits are averaging over a non-whole number of cycles
(up to ≈ 0.5 gf error from a ±380 gf ripple over 60 s; remove by averaging encoder-locked whole
cycles), load-cell nonlinearity turning a large ripple into a small false mean (0.05 % of 1 kg is
0.5 g [T]), and thermal drift (tare motor-off before and after each run). A counter-mass that puts
the swung centre of mass on the axis (0.034 kg·m, e.g. 340 g at 10 cm for the 212 g fan) cuts the
ripple by an order of magnitude at the cost of 1.6× motor torque. HX711 at 80 samples/s gives 40
samples per cycle; noise is quoted as 16–20 useful bits, so a 1 kg cell resolves well under 0.1 g
after averaging [S https://github.com/RobTillaart/HX711,
https://forum.arduino.cc/t/hx711-noise-free-resolution-tests/351959].

### Catch-plate procedure
Scale on a rigid stand not touching the rig; plate centred under the fan at 300 mm. Cycle: 30 s
off, 60 s on, 30 s off; thrust = on − mean(off). Ten cycles. Then flip the fan and repeat: half the
difference between the two orientations is the shape's thrust, and rig asymmetry, gravity sag and
drafts cancel. Controls: the flat fan must read zero in both orientations; an equal-inertia bare
rod must read zero. Check the scale does not auto-zero small slow changes (add a 0.05 g paper
scrap) and film the display at 1 frame/s to log it. Close windows, heating and cooling off.

Ways it misleads: the plate is a wall one blade length away and will not equal free-air thrust (run
the simulation with the wall, or repeat at 30, 45, 60 cm); a force on the plate from a jet turned
90° equals the momentum flux, but a jet that misses the plate is lost; the signed force along the
fan normal says nothing about wind thrown radially off the tips, which may be what a user feels.

## 4. Effort

### What to measure
- **Electrical power in, minus baseline: do not use.** A stepper's current is set by the driver and
  is the same loaded or not [T]. A DC gearmotor or servo's copper loss follows torque², which is 95 %
  inertial for the 212 g fan, and it cannot return braking energy. The 0.1 W aero signal sits under
  watts of loss.
- **Reaction torque: use this.** Motor in a cradle free to rotate about the shaft axis, restrained
  by a 10 cm arm on a 1 kg load cell: ±0.6–1.0 N·m is ±6–10 N; aero torque is 20–50 gf at the arm.
  With θ(t) from the encoder this gives τ(t)·ω(t), from which every effort definition follows.
- **Separating inertia from aero.** Inertial torque is in phase with acceleration and averages to
  zero work per cycle; aero torque is in phase with speed. The signed cycle mean of τω is aero plus
  friction. A timing error δ between τ and ω leaks 2.7 W × sin δ of inertial power into it, so 0.2°
  of phase (0.3 ms) already costs 0.01 W, and the HX711's delay is tens of milliseconds [R]. Fix by
  subtraction: run a dummy of equal inertia and negligible area (two small steel masses on a thin
  rod), and subtract its apparent power. This also removes bearing and belt friction. It is the
  point-mass method of the flapping-wing literature (§2).

### Which definition matches a human
- Muscles pay for both halves of reactive work. Positive work costs about 4× its mechanical value
  (efficiency ≈ 0.25) and negative work about 1/1.2 [S https://link.springer.com/article/10.1007/BF00699624
  via search summary]. For the 212 g fan: 0.42 J positive and 0.42 J negative per cycle is
  0.42/0.25 + 0.42/1.2 ≈ 2.0 J per cycle, 4 W metabolic at 2 Hz, against 0.3–0.7 W for the
  aerodynamic work [R].
- Fast cyclic motion costs more than work alone. Leg swinging at fixed amplitude cost 0.41–2.10 W/kg
  from 0.5 to 1.1 Hz, rising about as frequency⁴, in proportion to a cost of producing force in
  short bursts [S https://www.sfu.ca/locomotionlab/assets/legswing2005.pdf, Doke, Donelan & Kuo,
  J. Exp. Biol. 208:439, 2005]. So torque amplitude × frequency is a candidate metric alongside
  work.
- The hand is part of the load. Its inertia about the wrist is roughly 1.5–2.5 × 10⁻³ kg·m²
  [T, order of magnitude], about a third of the 212 g fan's and three to four times the 24 g fan's.
  Below roughly 50 g, lightening the fan barely changes felt effort.
- Passive wrist stiffness could recycle part of the reactive energy; published values span orders of
  magnitude [S https://scholarsarchive.byu.edu/jur/vol2013/iss1/2017], and matching 2 Hz needs about
  1.2 N·m/rad [R]. Unknown; do not assume it.
- Recommendation: log τ(t) and θ(t), compute four numbers (signed mean power; push-only; the
  0.25/1.2-weighted sum with hand inertia added; mean |τ| × f), and pick the one that best ranks
  three or four fans by the operator's own rating of exertion or time to discomfort.

## 5. Accuracy needed

- **(a) Curved vs flat, large predicted difference.** The flat fan should read zero and the curved
  one 0.5–3 gf. Noise of ±0.2 gf per fan is enough. The catch plate does this in one evening. If the
  curved fan reads zero in both orientations, the simulated objective is not physically present at
  this stroke; that is the most valuable single result available.
- **(b) Ranking 10–20 % differences.** Needs about ±3 % (1σ) on each fan's thrust and effort,
  including re-clamping: 0.03–0.05 gf on a 2 gf signal, reachable with ten on/off cycles if drafts
  are controlled [R]. The harder limit is the fans, not the instrument: taping seams changed the
  hand reading by 25 % and the open angle was 2° off design. Shape rankings need fans in a
  controlled assembly state (seams taped, angle set on the template), with a remount between
  repeats. Thrust goes as (f·θ₀)², so 1 % stroke error is 2 %; the stepper removes it.
- **(c) Physical experiment in the loop.** At 8 h per fan, one to two designs a day, 30–60 designs
  in one to two months, filament a few dollars each. The V1 search needed about 380 simulated runs
  in 33 dimensions to find its best. A physical loop in the full space is not sensible. It is
  sensible in two forms: a 2–4 parameter study (thickness or stiffness, curvature amplitude, mass
  distribution) of 10–20 prints; and 8–15 prints chosen to test and correct the simulation's
  ranking, used as high-fidelity points in a multi-fidelity model. A three-blade sub-fan prints in
  2 h but gives a quarter of the signal (0.1–0.7 gf), marginal on a 0.01 g scale.

## 6. Staged plan

| Stage | Do | Cost, time | Unlocks | How it misleads |
|---|---|---|---|---|
| **0. This week** | Test whether the vane reads reversed flow as positive. Film one normal hand run at 240 fps and read the real frequency and amplitude. Ten repeat runs of fan 00 to get σ. Then randomized blocks at 25–30 cm with stops and metronome: taped vs untaped 00 (same mass), about 10–20 runs each | 0 USD, two evenings | Real σ; the actual human stroke (which the rig and simulation should then use); a trustworthy taped-vs-untaped answer | Cannot compare fans of different mass; point speed is not thrust; stroke still drifts |
| **1. Rig + catch plate** | Stepper rig, encoder, clamp, pocket scale and plate. Null tests first (flat fan, bare rod), then 00 in both orientations, then taped, then store fans | 65–90 USD, two weekends | Signed thrust in newtons at a known stroke, directly comparable with simulation; the flat-vs-curved test of §5a; assembly-state effects without the human | Wall effect of the plate; clamp stiffer than a hand; signed normal thrust may not be what the user feels; simulated blade is rigid and single, the printed one flexes and leaks |
| **2. Flow map** | Vane traverse on the rig at 30 cm, 5 × 5 grid, and a few points off the tips | 0 USD, one evening per fan | Where the wind goes; whether the plate is catching it | Vane errors in pulsating flow; unsigned |
| **3. Torque arm** | Motor cradle, load cell, equal-inertia dummies; four effort numbers; compare with the operator's exertion ratings | 10 USD, one weekend | Measured effort; wind per unit effort; a check on the 0.42 J figure and on the aero share | Phase leakage if the dummy's inertia is off; the chosen effort definition may not be the one the wrist feels; hand inertia and grip pain are outside the rig |
| **4. Small physical study** | 8–15 printed designs chosen to test the simulation's ranking, or a 2–4 parameter sweep | Filament, 2–4 weeks of printing | Whether the simulation ranks designs correctly; a correction for it | Print-to-print and assembly variation mistaken for design effects; too few points to see interactions |

Stage 0's video and Stage 1's null tests come first because each can invalidate the stages after it.
