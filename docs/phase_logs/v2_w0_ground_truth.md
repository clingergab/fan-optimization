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
>   for the fan itself (ADR-0014 row D3).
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

## 6. The flat fan with the tail: comfort and wind (2026-12-21)

The flat V1.1 fan (twelve flat blades, 22 mm tapered tail, PLA at 15 %;
`spikes/2026-12-tail-test/README.md`). Measured and reported by the operator. Protocols:
`spikes/2026-12-tail-test/README.md` (comfort) and
`spikes/2026-12-solver-go-no-go/physical_check_three_blades.md` (wind).

**Test conditions.** The printed pin was replaced by an M4 bolt and nut found at home; the pin holes were
widened by hand to fit it. One reading is 10 seconds of continuous swinging towards the meter at about
80–90 % effort; the meter's average and maximum are both recorded, the average read by hand just after
stopping.

Added by the operator the same day:

- **Distance:** "i tried to be consistent with the tips about 2.5 inches away from the meter" (about
  65 mm; the protocol said 150 mm).
- **Repeats:** every case was read several times. A first full set was taken with the meter facing the
  wrong way and all of it was redone, so "each number ran twice" at the least. The numbers above are from
  the redone set.
- **Pace:** not fixed. "pace was related to the fan - like when i held a single blade or 3 blades i made
  more up/down swings during the 10 second then when i used more blades or a heavier fan... but i tried
  to apply the same general effor for each run".
- **Nut:** tight. "tight enouph to really hold them together while not making it hard to open/close the
  fan"; opened, the blades could not move on their own, only under the load of swinging.
- **The bolt and comfort:** "the bolt had no effect".

No readings at 300 mm were taken.

### Comfort (the tail test)

The operator's words:

> without even swinging, the tail adds a better feel and support and comfort...

> the tail is absolutely needed and improves the hold. and yet there is still something, some differerence
> and its hard for me to place it...

> i dont know what it is, if its at all related to the fingers functionality (in both types now i think my
> fingers more or less share similar placement...), maybe its that the ribs of the regular fan are a
> little less rigid, or maybe its that the store fans tails are a little thicker... maybe its that our fan
> is heavier creating more presure against the palm...

> after a bunch of cycles and runs i will say that using the large fan the tail can also cause a little
> pain in my palm. less than our flat print but still...

The timed comparison of the protocol (seconds until it hurts, both orders) was not reported. Result as
far as it goes: **the tail is a clear improvement in feel and hold; the flat fan still presses on the
palm more than the store fans; the large store fan also hurts a little after many runs.**

Six photographs were sent (PXL_20261221_0946*.jpg and 0947*.jpg: each fan's tail in the open palm, thumb
side and little-finger side). What Claude sees in them, as observations and not causes:

- The bolt's nut and thread end stand proud of the flat fan's outer blade, at the base of the thumb. The
  store fan's pin is a flush rivet. The operator says this had no effect on comfort.
- The flat fan's tail ends as a narrow stack of thin, square-edged blade ends resting in the middle of
  the palm. The store fan's tail is a thicker, rounded block.
- The store fan's outer stick is wide and lies along the base of the thumb; the flat fan presents the
  edge of a 2.5 mm blade there.
- The fingers sit in much the same places on both fans, as the operator says.

### Wind

| Case | What | Average | Maximum |
|---|---|---|---|
| A | One blade | 0.4 m/s | 1.6 m/s |
| B | Three blades, seams taped | 2.6 | 3.2 |
| C | Three blades, no tape | 2.0 | 2.7 |
| D | Three blades, opened further ("extra space") | 2.4 | 3.0 |
| E | Whole fan, taped | 3.3–3.4 | 3.6–3.7 |
| F | Whole fan, no tape, **held with two hands** | 3.1 | 3.7 |
| G | Whole fan opened to slots | not run | not run |
| H | Large store fan | 3.7 | 4.5 |
| H | Small store fan | 3.7 | 3.7 |

On F and G, the operator: "with no tape it was really hard keeping the blades in place (indents did
nothing) so i did this test using two hands..."; G: "i didnt really run this given the need to use two
hands so lets say measurements were similar ballpark".

### Against the predictions (written 2026-12-20 in the protocol; the operator's own were not filled in)

| Prediction | Result |
|---|---|
| B reads clearly higher than A | **Yes:** 2.6 against 0.4 average, 3.2 against 1.6 maximum |
| C reads lower than B, by less than B is above A | **Yes:** 2.0 against 2.6 average (tape is worth about 30 % of the average, 19 % of the maximum) |
| D reads lower than C | **No:** D is higher, 2.4 against 2.0. The simulation run after the prediction was written had said the same: opening wider gains more from the added area than the slots lose |
| Whole fan: F lower than E, by more in proportion than C is below B | **Not shown:** 3.1 against 3.3–3.4 average, the same maximum; and F was swung with two hands, so it is not the same swing |
| No prediction for the store fans | The taped flat fan reads about 10 % below both store fans on average; the large store fan has the highest maximum |

### What this does and does not show

- **Neighbours matter a great deal,** as the simulation said: three blades read several times one blade.
- **Tape matters on three real blades, and the simulation said it would not.** In the simulation three
  rigid blades stacked face to face behave as one sealed piece. Real untaped blades read about a quarter
  lower. The difference between the two is what the simulation leaves out: blades that bend apart or
  shift under load. This is the first place the simulation and a printed part disagree, and it points at
  bending and at how the blades are held, not at the flow solver.
- **Opening three blades wider read higher even with slots,** in both the simulation and the
  measurement. **This is treated as an outlier and is not a finding that gaps are acceptable** (the
  operator, 2026-12-21: "everything else has been consistently telling us that gaps are bad"). Wider
  spread means more area; at the same spread the simulation gives more push sealed than slotted. The
  direction is unchanged: the fan opens with no gaps.
- **Without tape the fan could not be swung with one hand:** the blades did not stay in place and the
  printed bumps did nothing. So on this fan the first thing missing is a hold and a stop; the seal is
  worth something on top of that.
- **A plain flat printed fan with taped seams is within about 10 % of the store fans in wind speed** at
  the meter. Effort was not measured, and the flat fan is heavier.
- **Same effort, not same pace.** The operator held effort about constant, so lighter set-ups were swung
  faster. The readings therefore compare what a person gets for the same effort, which is close to what
  the fan is for, but they are not the simulation's comparison, which moves every case identically. One
  blade read far lower although it was swung faster. B, C and D are the same three blades, so their pace
  was probably similar; that was not measured.
- **Limits.** Hand-swung; the meter reads to 0.1 m/s; each number is from at least two readings whose
  spread was not reported, so differences of 0.2–0.3 m/s (E against F, the two store fans' averages) are
  not to be relied on. The meter was about 65 mm from the tips, where the simulation shows the stream is
  strongest and narrowest, so the reading depends on where in the swing the meter sits. The nut was tight,
  so play at the pin is unlikely to explain the gain from tape. Wind speed at
  one spot is not the push on the air, so ratios of readings are not ratios of thrust.

### Why would tape matter on three blades? Hand estimates (Claude, 2026-12-21; argument, not measurement)

The simulation's blades are rigid and fixed at their spread. Three things it leaves out could each explain
the quarter that tape was worth. Rough sizes, at the simulated stroke (2 swings a second, 40° each way;
the hand's real stroke is not measured yet, and loads grow with the square of the speed):

| What could happen | Rough size | Would it open a seam? |
|---|---|---|
| **Blades bend under the air load** | About 20 mN per blade at the peak. A solid PLA strip of this section (stiffness taken from a handbook value, 3.3 GPa; the printed blade is not measured) bends 0.15–0.4 mm at the tip | Hardly: neighbours carry the same load and bend the same way together. Only the difference between them opens a seam |
| **Blades bend under their own swinging weight** | About ten times the air load (a 14 g blade, estimated, reversing direction): around 2 mm at the tip | The same: equal blades bend together |
| **Blades twist,** because air pushes on the exposed strip of each blade, which is off its centre line | The edge lifts by about 0.02–0.1 mm | No: far below the 0.3 mm that the review calculated a seam can stand |
| **Blades turn about the pin,** so the set closes up or opens unevenly | Not calculable: it depends on friction at the pin and on the hand. The operator saw exactly this on the whole fan without tape ("really hard keeping the blades in place") | Yes. Closing up loses area; opening unevenly makes slots |
| **Blades tilt on the pin,** because each sits on a boss only 12 mm wide | Half a degree of tilt moves a tip by 2 mm | Possibly, where one blade tilts more than its neighbour |

**Reading.** Elastic bending and twisting look too small, and too alike between neighbours, to cost a
quarter of the wind. The leading suspect is that untaped blades **do not stay where they were put**: they
turn or tilt about the pin. If so, the disagreement with the simulation is not about air leaking through
closed seams; it is that the real blades left the positions the simulation holds them in. That would make
a printed stop and hold worth most of what tape was worth. This rests on argument and on a stiffness that
has not been measured (the tip-deflection test will measure it).

**The test that would settle it** (a suggestion, free): before an untaped run of three blades, draw one
pencil line straight across all three near the tips, and another near the middle. After ten seconds of
swinging, look at the lines. Broken lines mean the blades turned about the pin. A phone video from the
side at the same time shows tilting. If the lines are unbroken and the reading is still a quarter down,
the loss is at the seams themselves and bending has to go into the simulation.

## 7. The operator's stroke on video: a first reading (2026-12-21, evening test T1 in part)

Three clips filmed by the operator, kept in `spikes/2026-12-evening-facts/videos/` on the operator's
machine (not in git: 46 MB). 1920 × 1080 at 30 frames a second, 4 to 6 seconds each, filmed from above and
behind the swinging hand, looking down the arm towards the wind meter. Read by Claude from still frames.
What each clip shows is as the operator stated on 2026-12-22, correcting Claude's first reading, which had
taken the first clip for the small store fan and the third for that fan folded shut.

| Clip | What is swung | Down-and-ups per second | How it was read |
|---|---|---|---|
| `PXL_20261222_064805515.mp4` | **The printed flat fan,** open | about 2.6–2.8 | One down-and-up takes 11–12 frames; the picture's main repeat is at 2.77 a second |
| `PXL_20261222_064834514.mp4` | Large store fan, open | about 2.7–2.9 | One down-and-up takes 10–11 frames |
| `PXL_20261222_065001976.mp4` | **Two blades of the printed flat fan** | about 5 | One down-and-up takes 6 frames. At 30 frames a second this is coarse |

What the frames show, without numbers:

- **The fan is swung up and down with its tips pointing at the meter,** as in the wind readings of
  section 6.
- **The hand travels.** Between the top and the bottom of a swing the hand itself moves across a large
  part of the picture; the forearm moves too. So the fan does not turn about its own pin: the turning
  point is well below the pin, at the wrist, the elbow or both.
- **The swing is large:** from the fan lying about level to standing steeply up. The angle cannot be
  measured from this viewpoint.
- **Pace depends on what is swung,** as the operator said: two blades of the printed fan are swung about
  twice as fast as the whole fan. The whole printed fan and the large store fan are swung at about the
  same pace.

Against what every simulation so far assumed (2 down-and-ups a second, 40° each way, turning about the pin):
the real pace is about a third to a half higher, and the turning point is not at the pin. Both make the
real blade move faster than the simulated one. This is in line with test T1's own note that the meter
read more than the assumed stroke could give.

**Not yet known:** the swing angle in degrees, where the turning point is, the time of the down half
against the up half (needs slow motion), and the small store fan (not filmed). A clip from the **side**
(phone propped level with the hand, at right angles to the swing, elbow to fan tip in view, a ruler
beside the arm), in slow motion if the phone has it, would give all four.

## 8. The stroke filmed from the side and from a second angle; marks and tape measurements (2026-12-22)

The operator marked the arm and each fan with red tape, photographed the marks against a tape measure, and
filmed the stroke used for the wind readings of section 6 (fanning from the side, the fan pointing at the
anemometer), from the side and then from a second angle. All clips are slow motion at a quarter speed (the
operator, 2026-12-22: "all were 1/4x"), so one video frame is 1/120 s. The photographs are in
`spikes/measurements/` and the clips in `spikes/stroke_videos/`, in the main checkout only: both folders
are left out of git for their size.

**Distances between the marks, read by Claude from the photographs** (centre of each tape band; about
±1 cm on the fan and ±1.5 cm on the arm, where the bands are 3 to 5 cm wide). The operator has not
checked these readings.

| | Tip mark to pin mark | Pin mark to wrist band | Wrist band to elbow band |
|---|---|---|---|
| Printed flat fan (taped) | about 22.5 cm | about 7 cm | about 23 cm |
| Large store fan | about 32 cm | about 9.5 cm | about 23 cm |
| Small store fan | about 19 cm | about 8.5 cm | about 23.5 cm |

The pin-to-wrist figures are a little long: the tape measure bends round the hand. The arm distance agrees
across the three sets.

**The clips**

| Fan | Side view | Second view |
|---|---|---|
| Printed flat fan | `print_fan/PXL_20261222_223418813.mp4` | `…230946515.mp4`, `…232752977.mp4` (from in front) |
| Large store fan | `large_fan/PXL_20261222_223135063.mp4` | `…233148099.mp4` |
| Small store fan | `small_fan/PXL_20261222_223301301.mp4` | `…233041654.mp4` |

**What the clips show**

| Reading | Value | How it was got |
|---|---|---|
| The arm | The elbow and wrist bands hardly move | By eye, sample frames of every clip |
| The kind of motion | A turn of the forearm about its own length. The fan stands up from the hand at the top, comes over through level and hangs below the hand at the bottom. The turning line runs along the forearm, through the hand, so close to the pin | By eye, the two views together. Not measured |
| Pace, second-view clips | 3.2 to 3.5 down-and-ups a second, all three fans | Measured: the repeat time of the fan's outline is 34 to 37 video frames |
| Pace, first large-fan clip | about 2.7 a second | Measured: 44 video frames from one top of the swing to the next |
| Top of the swing | Close to upright | By eye |
| Bottom of the swing | Roughly 40° to 60° below level; the large fan less than the printed one | By eye |
| Swing angle against time; down against up | **Not measured.** A first automatic reading of the fan's outline gave reaches larger than the fan, so its angles are thrown away | — |

**What it means for the simulations (ADR-0015 row S14, open).** The simulated motion is of the right
kind, a flap about a line across the base of the fan, but three of its settings differ from this stroke:
the line was put 100 mm below the pin and is near the pin; the swing was 40° each way and looks like
130° or more in all; and it was centred on level and is centred well above it. The solver spike found
that moving the line by 100 mm doubles the push and nearly quadruples the effort, so the one-piece shape
results (`v2_one_piece_shapes.md`) are provisional until they are rerun with a measured stroke. The pace
differs between the two sets of clips by a fifth, which bears out row S13a: pace is not a fixed input.

**Still to do:** track the tip mark frame by frame for the swing angle against time and for how the time
divides between down and up; then give the solver that motion.

## 9. Wind from the down stroke against the up stroke (2026-12-22, evening test T2 step 4)

Protocol and the prediction written beforehand: `spikes/2026-12-evening-facts/README.md`, test T2 step 4.
The meter in maximum mode, readings in m/s as the operator gave them. **State A:** single strokes, the
meter's wheel still before each. **State B:** strokes in one direction with a quiet reset, the wheel still
turning. Down is from a higher position to a lower one. Not recorded: how many strokes lie behind each
maximum, and the distance to the meter (taken to be as in section 6).

| | Down, A | Up, A | Down, B | Up, B | Continuous down-and-up, 10 s |
|---|---|---|---|---|---|
| Printed flat fan (taped) | 2.4 | 2.0 | 3.0 | 2.6 | 3.8 |
| Large store fan | 2.7 | 2.6 | 3.8 | 3.6 | 4.8 |
| Down ÷ up, printed | 1.20 | | 1.15 | | |
| Down ÷ up, large store | 1.04 | | 1.06 | | |

**Against the prediction** (down 10 to 30 % above up in state A; B above A in both directions with the
same order):

- Printed fan: **held** (down 20 % above up in A, 15 % in B).
- Large store fan: **not held.** Down is 4 to 6 % above up, which is one step of the meter (0.1 m/s) and
  so not told apart from equal.
- B above A, same order: **held** for both fans.

**What it shows, and how far**

- The operator's hypothesis of 2026-12-21, that the down stroke is the stronger, holds for the printed
  fan and is not shown for the large store fan. Each figure is one maximum, so this is a first reading.
- The two fans differ. Why is not known. One candidate, by argument only: the printed fan is the heavier
  to lift. The test would be the same readings with weight added to the store fan.
- Continuous swinging reads well above either direction alone (3.8 against 3.0; 4.8 against 3.8): both
  strokes add to the wind at the meter.
- The meter reads low on a single stroke: state A is 20 to 30 % below state B for the same stroke.
- For shape: if the reading goes roughly with the speed of the stroke, the printed fan's down stroke is
  about 1.15 to 1.2 times as fast as its up stroke. The estimate in `v2_one_piece_shapes.md` (by argument)
  has a lopsided shape starting to pay at about 1.3. So on this reading alone the gain from putting the
  wind on the down stroke would be small. That leaves out what row B3 is about, that effort on the up
  stroke may count for more, which this test does not measure.

## 5. Still to measure

- Comfort, comparable across fans: swing time at 2 Hz until it hurts, and where the base presses on
  the palm (marker or chalk on the base, then look at the palm).
- Feel test, blinded: flat control vs 00 (and 02); store-bought fan as a benchmark.
- Wind, repeated: 3–5 runs per fan, alternating fans, at a fixed marked distance (flat control, 00, store fan).
- Store fans (small and party): stick count, opening angle, stick thickness at the pivot and folded
  thickness at the pivot (measured, not from the listing).
- Tip-deflection test: clamp at the hub, known weight at the tip; 15 % and 100 % infill.
- Thickness series (e.g. 80 / 70 / 60 %): weight and tip deflection.
