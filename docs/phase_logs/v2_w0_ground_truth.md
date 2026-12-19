# V2 W0 — V1 ground truth (physical measurements)

> **Note added 2026-12-18 (ADR-0013 decision 22; ADR-0014).** This log is current: it holds the physical
> measurements of the printed fans, and new results from the spikes are added to it. The measurements
> stand. These statements in it are superseded and are left as written:
>
> - **The title and first line ("V2 W0", "`docs/V2_plan.md` W0").** W0 was a workstream of the old V2
>   plan, which is superseded by [`../direction.md`](../direction.md). The file keeps its name because
>   other documents point at it.
> - **"so the simulations can be checked against them" (first line).** The V1 simulation is removed from
>   `main` and its results are not trusted as wind data (ADR-0014 row E1). These measurements are what a
>   new simulation will have to reproduce.
> - **§1, "the slicer-fitted mass model of W1 … The flat control and the thickness series will check
>   it."** "W1" is a retired label; the thickness series is not in the current list of tests.
> - **§4, "The fix goes into V1.1 (ADR-0010)."** ADR-0012 superseded that fix the same day: the detent
>   stays as in V1. The glued seam strip that ADR-0010 and ADR-0012 use to set the open angle is on hold
>   for the fan itself (`direction.md` D3).
> - **§5, "Still to measure."** Replaced by tests T1–T8 in
>   [`../../spikes/2026-12-evening-facts/README.md`](../../spikes/2026-12-evening-facts/README.md), which
>   no longer assume a 2 Hz stroke: the real stroke is what T1 measures.

`docs/V2_plan.md` W0: the printed fans measured, so the simulations can be checked against them. Results
are added here as they come in; nothing below is estimated unless it says so.

## 1. Fan weights

| Fan | Blades | Weighed | Slicer estimate | Difference | Date |
|---|---|---|---|---|---|
| 00 (PLA Matte, 15 % grid, 20 % thinned, flat overlap, detent) | 12, no pin | **212 g** (17.7 g / blade) | 214.6 g (17.9 g / blade; auto brim adds none) | −1.2 % | 2026-11-25 |
| 02 | | not yet | | | |
| Flat control | | not yet (not printed) | 212.3 g (12 × 17.69 g) | | |
| Store-bought fan (bamboo sticks + fabric; listing: 38 cm wide × 21 cm tall open) | — | **~24 g**; 23.6 g re-weighed | — | | 2026-11-25 |
| Party fan (store-bought, larger; dark sticks + holographic film; listing: 25 in × 13 in open) | — | **126.4 g** | — | | 2026-11-29 |

The slicer's weight is within ~1 % of the scale for this printer and filament, so the slicer-fitted mass
model of W1 (`v2_w1_inertial_effort.md`) holds for blade 00. The flat control and the thickness series
will check it across shapes and walls.

## 2. First wind runs (2026-11-25)

Vane anemometer (HoldPeak HP-866B) on a small tripod; each fan waved by hand a few cm in front of it;
10 s average. **One run per fan** (as reported), so differences of ~0.2 m/s are within run-to-run noise
until repeated.

| Fan | Mass | 10 s average |
|---|---|---|
| Store-bought | ~24 g | 3.4 m/s |
| 00, as assembled | 212 g | 3.2 m/s |
| 00, blades taped at the clicked-open position (§3) | 212 g + tape | 3.4 m/s |

At about equal wind, fan 00 weighs ~9× the store fan.

## 3. Assembly checks on fan 00 (2026-11-25)

- **Click test** (each pair opened only until its detent clicks): neighbouring tips barely overlap, and a
  little light comes through the open seams. The seam gap is the blades not lying against each other
  along the overlap (pressing them by hand closes it), not the detent bumps propping them.
- **Ribbon test** (tape across the back near the tips, fan at the clicked-open position): slightly
  better, not a big difference; still a little awkward to hold. Wind 3.4 m/s (§2).
- **Operator's notes:** the folded fan is ~30 mm thick at the hub (12 × 2.5 mm) and the thickness and
  opening/closing feel awkward; the detent does not stop the fan opening past the design angle. Unpinned
  vs pinned, the folded stack leans slightly differently (blades nest by sliding when free; the pin holds
  the hubs in line).

## 4. Second wind runs with a larger store fan (2026-11-29)

Same anemometer and hand-waving set-up as §2. Average and maximum as read off the meter; the number of
runs per fan, the distance and whether fan 00 was taped were not recorded.

| Fan | Mass | Length (pivot to tip, measured) | Average | Max |
|---|---|---|---|---|
| Small store fan | 23.6 g | 21 cm | 3.4 m/s | 3.8 m/s |
| Party fan | 126.4 g | 34.5 cm | 3.8 m/s | 4.4 m/s |
| 00 | 212 g | 23.5 cm | 3.0 m/s | 3.4 m/s |

- Fan 00 read 3.0 m/s here and 3.2 m/s in §2, so run-to-run spread is at least ~0.2 m/s.
- The party fan is ~1.5× as long as 00 (about 2× the swept area at a similar opening) and 40 % lighter.
  Both store fans are a few thin sticks carrying a film or fabric; 00 is twelve solid printed panels.
- **Operator's note on holding:** part of what makes 00 awkward is how rigid it is at the base. The
  party fan's sticks are thin flat slats near the pivot that the fingers sit between and that give a
  little; 00's base is one solid ~30 mm block of blades the hand has to wrap around.

### Play and seal tests on fan 00 (2026-11-29)

- **Play:** fan open flat on the table, hub held down; lifting one blade opens a gap of about **5 mm** at
  the tip. The operator also felt the blades wobble while swinging. The screw and the stack at the base
  were tight (no looseness at the pin), so the 5 mm is the blade bending, not play at the pin.
- **Seal:** all blades duct-taped together at the open position: **3.8 m/s average, 4.0 m/s max**,
  against 3.0 / 3.4 m/s untaped the same day. Runs per fan and the tape's weight were not recorded. The
  tape both seals the seams and locks the blades into one stiff sheet, so this does not separate leakage
  from blade wobble; together they cost about 0.8 m/s.
- **Tying vs sealing:** still open. The §3 tape only held the fan open; it did not stick every pair of
  tips together, so it was not a tips-only tie. Next tests: (C) short tight tape stuck flat across every
  seam near the tips only (ties the tips); (D) loose strips with slack over every seam, taped only at
  their edges (seals without tying).
- **Test C (tips tied):** 3.5 m/s average, 3.7 m/s max (runs not recorded). Between untaped (3.0) and
  fully taped (3.8). The tape also seals the seams in that band near the tips, so C is not a pure tie.
- **Comfort:** still uncomfortable when sealed; swinging for long hurts the palm. The party fan's base is
  about 32 mm wide (00: ~30 mm folded), so width alone does not explain it; the operator points to how
  the base sits in the palm when the fan is held open.
- **Pin position:** 00's pin is at the very bottom corner of each blade, with nothing below it. The party
  fan's rivet sits a few cm up the sticks, so the stick ends below it fan out into a rounded, stepped
  tail when open. The operator suspects this changes how the base sits in the palm (main cause or
  contributing factor, not yet tested).
- **Pin height from the stick ends (measured):** small store fan 2 cm, party fan 2.5 cm (13 sticks);
  00: 0 (pin at the blade's bottom corner).

### Open angle (2026-11-30)

- Read on the open-angle template (`print_ready/open_angle_template_fan00_2026-11-30_letter.pdf`, built
  from the printed blade's edge line): **about 146°**, against the 144° the prints are built for
  (13.09° per seam). Whether that was at the click or pushed fully open was not recorded.
- 2° over 11 seams is about 0.18° per seam. That removes the ~0.7 mm tip overlap, which fits the light
  seen through the tip seams (§3).
- **Cause:** not confirmed. The operator suspects the pins (about 75 % sure). The open recess also has
  about ±0.1° of free play per seam. The fix goes into V1.1 (ADR-0010).

## 5. Still to measure

- Comfort, comparable across fans: swing time at 2 Hz until it hurts, and where the base presses on
  the palm (marker or chalk on the base, then look at the palm).
- Feel test, blinded: flat control vs 00 (and 02); store-bought fan as a benchmark.
- Wind, repeated: 3–5 runs per fan, alternating fans, at a fixed marked distance (flat control, 00, store fan).
- Store fans (small and party): stick count, opening angle, stick thickness at the pivot and folded
  thickness at the pivot (measured, not from the listing).
- Tip-deflection test: clamp at the hub, known weight at the tip; 15 % and 100 % infill.
- Thickness series (e.g. 80 / 70 / 60 %): weight and tip deflection.
