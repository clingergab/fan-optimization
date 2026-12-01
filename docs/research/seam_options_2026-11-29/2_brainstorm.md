# V1.1 seam brainstorm: fan 00 (open stop, seal, tie)

Rough numbers only. Everything marked *model* comes from a simple beam model
(a throwaway session script, not kept in the repo). Its assumptions: each blade is a clamped cantilever at the pin;
t = 2.5 mm shell with 0.8 mm walls; E = 3 GPa; areal density 2.55 kg/m² (17.7 g over the trapezoid);
design stroke ±40° at 2 Hz about the wrist axis, 50 mm below the pin. Nothing in it has been checked against a measured tip deflection yet.

## 0. Physics first: is it a seal problem or a tie problem?

### 0.1 Loads and gaps (*model*)

| Quantity | Value |
|---|---|
| Tip compliance of one blade (point load) | ~61 mm/N, so the play test's 5 mm needs only ~0.08 N (an 8 g weight) |
| First bending mode | ~9 Hz. A jerky 2–3 Hz stroke has 3rd–4th harmonics near this, which fits the "wobble" the operator felt |
| Inertial load, centre blade, at the stroke ends | 0.36 N. Tip deflection 4.8 mm (outer blades) to 10.6 mm (centre blades) |
| Aero load, centre blade, mid-stroke (Cd ≈ 2) | 0.024 N. About 15× smaller than inertia, so **inertia drives the bending, not air pressure** |
| Relative seam gap from inertia at r = 220 | 0.4 (centre seams) to 1.7 mm (outer seams) at 2 Hz. It scales with A·f², so a vigorous 3 Hz hand stroke gives roughly 1–4 mm |
| Same gap at r = 150 / 100 | about 60 % / 33 % of the tip value |

**Why seams open:** the stroke turns about the wrist axis, so a blade's load goes with (d + r·cos φ). Central blades are loaded more than outer ones, and neighbours differ by sin φ × 13.3°. That is a **differential** load, so each pair bends apart.

**Which half-stroke opens which seam:** the stack is monotonic (each seam has the upper blade on the same rotational side).
- On one half of the fan the upper blade is the more-loaded one. On the other half it is the less-loaded one.
- So in any one half-stroke, **the seams on one side open while the other side's close, and the roles swap on the return stroke.**
- Every seam opens once per cycle, whichever way the fan moves. Nothing that relies on pressure or load sign can close every seam in both directions.

**Static geometry:** design overlap is 12 − 0.0543·r mm, which is 3.9 mm at r = 150, 2.2 at 180, 1.1 at 200 and 0.05 at 220. The tip is flush-tiled.
- Any over-opening Δθ per seam opens an **in-plane through-slot** of Δθ·r − overlap. At 0.5°/seam that is 1.9 mm at the tip, running in to r ≈ 190.
- The detent can be pushed past open, so this happens whenever the hand pushes the fan open.
- Inertia does not over-open the fan. Centrifugal load pulls the outer blades toward the handle, i.e. toward **closing** (about 0.016 N·m per outer blade at mid-stroke).

**Where the work is done:** work goes with w·(d + r)³. The outer 50 mm (r > 170) does **63 %** of it, and r > 150 does 77 %. Static slots and bending gaps are both concentrated exactly there.

### 0.2 How big a leak would 0.8 m/s need?

- 3.0 vs 3.8 m/s is a 21 % speed loss, about 38 % of the momentum flux.
- For a perforated plate the through-flow ratio is u/V ≈ √(Cd/K), with K = (1/(0.6β) − 1)².
- A 38 % loss needs u/V ≈ 0.2, which means **β ≈ 20 % open area in the outer band**.
- Over the r = 170–220 band (≈0.025 m²) with 11 seams, that is an **average seam gap of ~9 mm**.
- Sub-mm static gaps ("a little light") give β ≈ 0.5–1 %, a ~1–3 % speed effect.
- 1–3 mm dynamic gaps give β ≈ 3–8 % at the tips, a ~3–8 % speed effect.

### 0.3 What the three measurements say

| Step | Δ avg | Reading |
|---|---|---|
| untaped → tips tied (C) | +0.5 m/s | The tip band (r ≳ 170) carries most of the effect. C both ties and seals that band, so it **cannot discriminate** |
| C → fully taped | +0.3 m/s | About 1.5× the ~0.2 m/s run-to-run spread (single runs, distance unrecorded). This fits "inner seams matter little" under **both** hypotheses, because inner overlap is 4–9 mm and inner relative gaps are ≤0.6 mm |
| untaped → fully taped | +0.8 m/s | Seal + tie + a stiffer one-piece sheet (and possibly a different stroke by the operator) |

**Verdict (with honest uncertainty):**
- Static sub-mm gaps cannot plausibly cost 0.8 m/s, so a **pure seal problem is unlikely**.
- A **tie problem is the better candidate**, because:
  - the gaps are dynamic, so they can be far larger than the static light-leak;
  - a 5 mm gap needs only ~0.1 N;
  - the first mode sits near the stroke harmonics;
  - the tie test C recovered ~60 % of the gain.
- Even so, the modelled gaps fall short of the ~9 mm needed. Either the real gaps in a hand stroke are bigger (resonance), or part of the 0.8 is noise or stroke change.
- **The seal vs tie question is not settled by data.** Settle it with the slow-motion video (T1) and the tie-only / seal-only pair (T3/T4) below.
- Note: **the seam strip is essentially test D (seal + stop, no tie)**, so test D *is* the seam strip's mock-up.

**Useful sizing result (*model*):** one rigid relative tie per seam at r = 150 cuts the residual relative tip gap to **2 %** (12 % at r = 100, 7 % at r = 120). It only has to carry **~0.03 N** at the design stroke (~0.1 N at a vigorous stroke). So **a tie need not sit at the zero-overlap tip**: r ≈ 150, where the overlap is 3.9 mm, is enough.

## 1. Concepts

Legend: **S** = open stop, **L** = seal, **T** = first-order tie (✓ yes, ~ partial, ✗ no).

1. **Seam strip (baseline).** Film glued from A's back through the seam to B's front, r = 50→220. Free span ≥ 0.116·r (26 mm at the tip).
   - Provides: S ✓ (soft: glue peel), L ✓, T ✗.
   - Why no tie: the anchors sit on the faces that touch, so there is no z-jog and the restoring force is second-order. In flight the strip is also slack, because centrifugal load closes the fan slightly and nothing pre-tensions it.
   - Numbers: ~0.15 g/seam film (25 µm PET) + glue, ~1.5–2.5 g in all. It puts one layer in the overlap at open and +2 layers (~0.1–0.2 mm) per seam folded.
   - Failure: crease fatigue (blades press the U flat into a sharp fold), glue peel, film in the overlap propping it open.
   - Test: D (loose slack strips).

2. **Back-face wrap strip** (seam-strip variant).
   - Both glue lines go on *back* faces: A's back beyond B's edge, and B's back. The strip wraps around B's edge instead of threading the seam.
   - Provides: S ✓, L ✓, T ~.
   - Tie: lifting A by Δ lengthens the diagonal by (t/span)·Δ, about 0.1–0.2·Δ with a 13 mm anchor offset. That is first order, backed by the detent in-plane.
   - Nothing sits in the overlap at open. Mass and stack are the same as #1, and it is easier to glue because both faces are exposed from behind.
   - Strictly better than #1 on paper.

3. **Double film flapper seal.** A 25 µm film flap on the front edge of A drapes onto B's front, and one on the back edge of B drapes onto A's back.
   - Each flap is a check valve. The high-pressure side seats it: a 15 mm, 25 µm PET flap deflects ~6 mm at 5 Pa, so it conforms. Front flap seals forward strokes, back flap seals return strokes.
   - Provides: L ✓ both directions, S ✗, T ✗.
   - Cost: ~1.5 g. +0.05 mm per face folded. Flaps overhang the folded stack edge 8–15 mm.
   - Failure: buzz/flutter noise; flaps rucking up when closing (surface slides "against the grain"); snagging.
   - Retrofit with tape, and the free half detacked with talc. This is the purest seal-only test.

4. **Magnet tie in the overlap (r ≈ 120–150).** One magnet pair per seam, flush in A's back and B's front, aligned only at open.
   - Pull: 3×1 mm N52 pair ≈ ~1 N at contact (*catalogue order of magnitude, verify*), against ~0.03–0.1 N needed. That is a 10× margin.
   - Provides: T ✓ (residual tip gap 2–7 %), S ~ (soft magnetic click, stronger than the detent), L ~ (clamps the overlap locally).
   - Cost: 22 × 0.05 g ≈ 1.2 g, zero stack if flush. The magnets don't meet when folded: they sit 13.3° (~30–35 mm) apart.
   - **Retrofit:** use the existing outermost **open-detent recess** (r ≈ 120, ~1.05 mm deep). Glue a Ø3×0.5 mm magnet at the recess floor. Replace that seat's PLA bump on the lower blade with a Ø3×0.5 mm magnet (same height class), so it becomes a magnetic detent. The other 4 seats stay as they are.
   - Reprint: 1.1 mm blind pockets at r ≈ 150. A blind pocket on the vertical face prints fine on edge and goes into the shell, not through it.
   - Failure: polarity mistakes at assembly, magnets popping out (use epoxy), the flat magnet catching on the recess rim.
   - Does nothing for the r > 190 static tip slot.

5. **Pin-centred arc dovetail rail (r ≈ 120).**
   - Relative motion of neighbours is pure rotation about the pin, so a key on A's back can ride in an arc dovetail groove on B's front (arc length 0.232·r ≈ 28 mm) **at every fold angle**.
   - Provides: T ✓ at all angles, S ✓ (the groove end is a hard stop), L ✗.
   - Cost: 0 g, 0 stack.
   - Print: 45° dovetail on the vertical face. Overhang orientation varies along the arc, so it is printable but fiddly. Needs an entry pocket at the closed end for assembly.
   - Failure: tolerance or binding, debris, the thin wall over the groove. Reprint only.
   - Weakness: the overlap at open limits it to r ≲ 130, so the residual tip gap is ~5–7 %.

6. **Tip claw in a tip-end arc groove.**
   - The region r > 220 is empty in every fold state, and the tip end face is itself a pin-centred arc. A's tip corner carries a small claw that steps down one layer outside r = 220. Its tooth rides in a 0.9 mm groove cut along B's 2.5 mm tip end face.
   - Provides: T ✓ **at the tip**, S ✓ (groove end), L ~ (it holds the tip pressed together), with zero stack.
   - **Prints cleanly on edge:** the claw and groove profiles lie in the horizontal print plane and are extruded vertically. The separation load bends the claw in-plane, not across layer lines.
   - Needs ~3 mm tip overlap at open, so pair it with #8. The claw and groove must be split by z, groove mid-plane vs claw root on the lower 0.8 mm, so neighbours' claws don't collide.
   - Cost: ~0.1 g. Reprint only.
   - Failure: tooth breakage (0.8 mm PLA), z-misalignment if the pin stack loosens, small-feature print accuracy.

7. **Sawtooth detent recess (hard open stop).** Make the over-open side of each open recess a vertical wall.
   - Provides: S ✓ (shear-limited, ~>50 N on the bump), T ✗, L indirect (no over-open slot).
   - Cost: 0 g. Small edit to `blade_detent.py`, reprint only. It combines naturally with #4.

8. **Slightly smaller open angle + hard stop** (hub arc-slot stop, inner tether strips, or #7).
   - Each 0.5°/seam closed buys +1.9 mm tip overlap and −3.8 % swept area. 1°/seam buys +3.8 mm and −7.5 %.
   - Provides: S ✓, L ✓ for static/in-plane gaps.
   - A lap also throttles small normal gaps: at h = 1 mm, an 8 mm lap's viscous Δp ≈ 3.5 Pa, comparable to the 5–10 Pa driving pressure. At h ≥ 3 mm it does nothing.
   - T ✗.
   - Retrofit: short tether strips at r ≈ 60 (slide there only 14 mm), well away from the aero band.

9. **Widen the tip** (51 → 59 mm, tip overlap 8 mm).
   - Provides: L ✓ (static) and room for tip ties/magnets.
   - Cost: +12.7 % blade area (+2.2 g/blade, +27 g fan), placed at the tip, so tip-weighted inertia rises ~18 %. Reprint.
   - Same benefit as #8 without the area loss, but it costs effort. Prefer #8 for V1.1.

10. **Hooked edge lips engaging at open — geometrically impossible.**
    - Opening *shrinks* the overlap: B's edge approaches A's edge from *inside* the overlap. Any edge hook on layer k collides with B's own body or blocks closing.
    - Every working interlock must be a **face feature inside the overlap** (#4, #5, #7) or live **outside r = 220** (#6).

11. **Pressure-closed lap seams — fails.**
    - Pressure on the lap ≈ Δp/2 × 2 mm × 100 mm ≈ 0.6 mN, against a differential inertial load of 0.03–0.07 N. It is 50–100× too weak.
    - The sign also flips: per §0.1, half the seams open in each half-stroke regardless.
    - Only flexible film flaps (#3) get a pressure seal, and only as a seal.

12. **Felt / brush strip in the overlap.**
    - Provides: L ~ (fills ≤0.5 mm static gaps), S ✗, T ✗.
    - Cost: +0.5–1 mm per seam, so the folded stack grows by 6–11 mm (the operator already finds 30 mm awkward). Friction makes opening heavy, and it does nothing at the zero-overlap tip. Reject.

13. **Printed compliant wiper lip.**
    - A thin in-plane edge feather prints well on edge. But 0.4 mm PLA needs ~14 kPa per mm of deflection, about 1000× the air pressure, so it can't pressure-seat. It would need a preload, and PLA creeps.
    - A TPU version (~120 Pa/mm) needs multi-material and still needs preload.
    - L ~ for static gaps ≤1 mm. Low.

14. **Elastic membrane / pretensioned elastic tie.**
    - A taut member gives first-order lateral stiffness T/span.
    - But an in-plane elastic across the seam also gives a closing torque T·r. That is 0.2 N·m/seam at 1 N, which overwhelms the detent.
    - A woven elastic tip cord (through the overlap) is taut when *closed*, not open, so it springs the fan open and needs a clasp.
    - T ✓ / S ✗ / fiddly. Low.

15. **Dished / cambered blades that nest.**
    - Folding is rotation about the pin, so only a surface of revolution about the pin nests. The blade already is one.
    - Its transverse curvature is sin α / r, a sagitta of ~0.2 mm across 40 mm at α = 10°. That gives **no tape-measure stiffening**.
    - Transverse camber (which could ~3× EI at 2 mm sagitta for free mass) would not nest. Dead for V1.1. Worth revisiting in V2 only with a non-pin fold.

16. **Rigid inner sticks + pleated leaf (hybrid).** This is how the store fans win (23.6 g / 126 g).
    - Glue a pleated film leaf over the outer band (r 130–230+, optionally extending 20–30 mm past the tips).
    - Provides: L ✓, S ✓, T ~ (same as #2).
    - Cost: +2–5 g. Pleats add stack. Unsupported film past the tips flutters.
    - It is really the V2 architecture, not a V1.1 fix.

17. **Change the stroke.**
    - Inertial gap ∝ A·ω², while wind goes with tip speed ∝ A·ω. At the same speed, half the frequency at double the amplitude halves the bending gaps, and smooth reversals avoid the ~9 Hz mode.
    - Free and testable today. But it is operator technique, not a fix, and ±40°/2 Hz is the modelling lock.

18. **Guard sticks / outer-blade tether.**
    - Limits only the *total* angle. Per-seam distribution is still left to the detents. S ~ / L ✗ / T ✗.
    - Useful as the cheap retrofit stop in #8.

## 2. Top 4 vs the seam strip

| Rank | Concept | S | L | T | Retrofit? | Added mass / stack | Why |
|---|---|---|---|---|---|---|---|
| 1 | **#4 Magnet tie** (magnetic detent at r ≈ 120 now; flush pockets at r ≈ 150 on reprint) | ~ | ~ | ✓ | Yes (existing recess) | ~1 g / 0 | Kills the bending gap (residual 2–7 %), 10× force margin, folds freely |
| 2 | **#8 Hard stop at −0.5…−1°/seam** (+ #7 sawtooth on reprint) | ✓ | ✓ static | ✗ | Yes (tethers at r ≈ 60) | ~0 / ~0 | Removes the over-open tip slot, +2–4 mm tip overlap, cost ≤4–7 % area |
| 3 | **#6 Tip claw** (V1.1 reprint) | ✓ | ~ | ✓ at tip | No | ~0.1 g / 0 | Ties exactly where the overlap is zero; clean on-edge print; needs #8's overlap |
| 4 | **#2 Back-face wrap strip** / #3 film flaps (only if T4 says seal matters) | ✓ / ✗ | ✓ | ~ / ✗ | Yes | ~2 g / +0.1–0.2 mm per seam | Same seal as the seam strip, nothing in the overlap, some tie |
| — | Seam strip (#1) | ✓ | ✓ | ✗ | Yes | ~2 g / +0.1–0.2 mm per seam, glue in the overlap | Seal + stop only; slack in flight |

**Is the seam strip best? No, not on present evidence.**
- It is a seal + stop device. The more likely loss mechanism is relative bending, and the strip addresses that only to second order. It is slack in flight anyway, because inertia closes the fan slightly.
- If the tie-only test wins, the strip buys almost nothing.
- If the seal-only test wins, #2 (same seal, glue on exposed faces, partial tie) or #3 beats it.
- **Best V1.1 combination:** #4 magnets (tie) + #8 stop at slightly less open angle (tip overlap, no over-open slot). Add #6 on the next reprint if the tips still gap.

## 3. Cheap tests on the existing fan (do T1–T4 first; ≥4–5 alternating runs per configuration, fixed marked distance)

- **T1 Slow-motion video.** Phone at 240 fps, edge-on at the tips, with a mm scale drawn on one blade. Measures the dynamic seam gap directly: >3 mm points to a tie problem, <1 mm to a seal problem.
- **T2 Static gaps.** Fan clicked open on a light box. Paper/feeler strips (0.1/0.3/0.5/1 mm) at r = 150/200/215, then repeat pushed fully open to measure the over-open slot.
- **T3 Tie only.** 3×3 mm tabs of thin double-sided tape inside the overlap at r ≈ 150 (overlap 3.9 mm). Leave the tips untouched (or use mini binder clips at r ≈ 190). If this ≈ full taping, choose #4.
- **T4 Seal only** (= seam-strip mock-up = test D). Loose slack film strips, or #3 tape flaps with the free half talc-dusted, over the outer 100 mm of every seam. If this ≈ full taping, choose #2/#3/#8.
- **T5 Open angle.** Tape only the outer blades near the hub to hold ~0.5–1°/seam less open, then measure wind.
- **T6 Stroke.** Slow-and-wide vs fast-and-narrow on the untaped fan.
- **T7 Magnet retrofit** (once T3 says tie). One seam first, then all 11.
