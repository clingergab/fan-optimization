# Backlog — ideas and candidates carried forward

**What this is.** A list of ideas that may shape later decisions, carried forward from the old V2 plan and
V2 backlog (written August to November 2026) after a review against the current direction
([`research/v2_plan_review_2026-12-19/`](research/v2_plan_review_2026-12-19/README.md)), plus ideas added
since. The list was checked line by line against its sources by an independent reviewer on 2026-12-19;
the corrections are in that folder.

**What this is not.** It is not a plan and it holds no decisions. Every entry is a candidate. Nothing is
built from an entry here. An idea becomes work only through an accepted ADR (`CLAUDE.md` §7.2); the order
of work is the roadmap's. Where an entry and [`direction.md`](direction.md) disagree, `direction.md` wins.

**How to read an entry.** Each says what the idea is, why it may matter, and which decision picks it up.
"Source" points to the lines of the old files in `docs/archive/` (**P** = `V2_plan.md`, **B** = `V2_backlog.md`, line numbers
as at commit `cc8ab00`) where the fuller original text is. Row letters (B2, C1 …) are rows of ADR-0014;
a row is a decision only where `direction.md` marks it Decided. Where a sentence is Claude's reasoning
and not in the source, it says so.

**Keeping it current.** When an ADR takes up or rejects an idea, the entry is marked with that ADR and
moved to "Settled" at the bottom. New ideas are added with their date and who raised them.

---

## 1. For the objective decision (how wind and effort are scored)

- **Effort as work at the swing's pivot.** Three parts, in one physical unit: an inertial part (each bit
  of mass × its distance² from the pivot, so weight near the tip costs most); an aerodynamic part (the air
  pushing back, the same force that makes the wind); and, partly offsetting them, the blade's bending
  storing and returning energy. The source says "wrist"; where the pivot really is, is open (row B7).
  Source: P 78, P 86, B 398–403.
- **Does braking count?** Stopping the fan at the end of each stroke may or may not cost the arm effort.
  The source: with inertia alone, counting it exactly doubles every design's effort and so changes no
  ranking; the two ways of counting differ only once the air's push is included. It records an operator
  decision of 2026-11-24 to compute both and decide only if they rank designs differently. Claude's
  addition: gravity and direction weights (row B3, a working assumption) would also make them differ.
  Source: P 78, P 187–188.
- **Report wind and effort separately as well as any single score,** so the trade between them stays
  visible. One of the candidate forms under row B5 (open). Source: P 78.
- **Weighting by stroke direction.** The old files proposed counting the *wind* of one stroke (the
  "productive" one) more than the other's. Row B2 (Decided) replaces that: each stroke produces its own
  wind. What remains live is weighting *effort* by direction (row B3, working assumption; row B7, open),
  which waits on evening tests T1 and T2. Source: B 499–503, P 199–200.
- **Real waving has several rotation components,** not one. Waits on the stroke video (T1). Source: B 664.

### Wind from the down stroke against the up stroke (the operator, 2026-12-21)

"i also think this is a smart point to do some testing and measurments on how much wind is generated from
only upwards swings vs only downward swings ... my assumptions/hypothesis is that we have more strengh in
our arms to swing downwards than upwards which would mean that even if we try to maximie upward swing
generation, these assumptions probably point towards a suggestion that a swing that creates more winds
with downward motion (meaning downward motion takes more effort) while reducing upward swing effort,
could result in overall more wind and less overall effort over a cycle of continuous up/down swinging".
A hypothesis of the operator's, in line with row B3 (working assumption). Tested by evening test T2 and
its added wind steps. From the simulation, as an indication only: a blade's shape can move work from one
stroke to the other (a bent tip gave 3.91 mN of forward push on one stroke and none on the other, for about the same effort on each; corrected 2026-12-22 from figures that had split the time in halves and not the strokes).

**The operator's definition of a swing cycle (2026-12-21):** "multiple, continuous, up and down swinging
over some length of time". Consistent with row B1. A stroke is one movement, down or up; a down stroke
followed by an up stroke is "a down-and-up". "Swing" is not used as a unit (the operator, 2026-12-22:
"not sure if one swing should instead mean 'one stroke, either downwards, or upwards'").

## 2. For the simulation decision

- **Forces in newtons, turning effort in newton-metres.** Source: P 57–58, P 86.
- **Swing about the arm's real pivot,** not the pin. Source: P 55–56, P 84.
- **Simulate the blade in its fan.** One blade with its neighbours repeated around it, checked against a
  whole-fan run on a few designs. Claude's addition: this matters more now that gaps between blades are
  known to cost wind (the operator's reason under row C3). Source: P 53–54, P 85.
- **An incompressible solver** (air treated as not squeezable, which is true at hand-fan speeds) as the
  candidate regime; the source expected it 2–5 times faster and free of one class of crashed runs. A
  remaining step of the solver spike. Source: P 80.
- **Save rich output from every run:** surface pressure, force and turning-moment over time, the
  geometry. The moment over time is what gives the air's part of effort, the only effort term that tells
  shapes apart under one print recipe. The V1 campaign is recorded as keeping single numbers only
  (P 42, which itself says "confirm on Drive"). Source: P 116–118.
- **Simulate what is printed.** The V1 search simulated solid blades over the weight cap; the printed
  blades (hollowed, thinned, sparse infill) were never simulated. Source: P 59–60.
- **A bend check, under both kinds of load.** Deform a blade under the real load, re-run the flow, and
  see whether the ranking of designs changes; run it across stiff and flexible designs. The source found
  the blade's own swinging (inertial) load bends the tip far more than the air does (about 9.8 mm against
  1.3 mm) and says to test both. Claude's addition: the old files called the inertial bending irrelevant
  to wind; with seams that have to stay closed (row C3) it may not be. Its result also gives a physical
  limit on acceptable bending. Source: P 99–102, P 123–127, B 279–305.
- **GPUs** for learned models and the structure solver; the flow solver stays on processors unless a GPU
  solver passes the same checks. Source: P 83.

### The stroke is not one fixed thing (the operator, 2026-12-22)

"as we advance, different builds might lightly affect the swing and stroke, especially considering the
idea to optimize the tail to fit my palm... what we are doing now is building a simulator we can trust so
we need something constant to build on... so i guess we evaluate and determine the general stroke right
now that we can build on, but maybe remember down the line that strokes could be different, dependeing on
the fan, the direction its used, and so on".

So: one general stroke is measured now and used as the constant for building and checking the simulator.
It is not to be read as the stroke of every later fan. When a design changes what is held (the grip, the
tail, the weight, the size) or how the fan is aimed, its stroke is a thing to re-measure, not to assume.
ADR-0015 rows S13 and S13a already make the turning line, the angle and the pace inputs of a run, and row
S14 (the real stroke) is open. First evidence that it varies: on 2026-12-22 the pace differed by a fifth
between two sets of clips of the same fans, and the large store fan swung less far below level than the
printed one (`docs/phase_logs/v2_w0_ground_truth.md`, section 8; by eye for the second).

## 3. For the structure (TO) decision

Only the target is decided (row C1: least swing inertia and held weight). The limits, the model and what
TO varies are open (rows C2, C4). Everything below is a candidate.

- **A candidate formulation.** Least swing inertia and held weight, subject to limits on stiffness,
  buckling and stress, in place of "stiffest shape at a fixed amount of material". (Buckling is a thin
  wall suddenly bowing sideways under load.) Source: P 82, B 359–365.
- **Why V1 came out as a hollow shell with no webs** (webs are inner walls joining the two faces). A
  stiffness-only target never rewards them. The source lists what makes them appear: a buckling limit,
  loads that shear and twist as well as bend, a mesh fine enough to form thin webs, and optionally a
  stress limit. The same entry records an operator directive of 2026-08-06, paraphrased there without a
  quote and written in terms of the old score. Source: B 333–357.
- **Run the structure step until it settles.** The V1 runs stopped at 40 iterations, not converged, and
  all eight fell back to a preset amount of material. Source: P 43, P 82.
- **Model what the printer makes:** solid walls and a sparse core of known lower stiffness; wall count
  and infill as design choices. Source: P 79, B 388–391.
- **What 15 % infill showed.** The V1 fans were printed at 15 % infill and were sturdy in the hand, yet
  the saving was only about 10 %, because a blade about 2.5 mm thick is mostly its walls. It was a hand
  test, not a load-case check. Source: B 377–386.
- **The 2 mm threshold (a slicer calculation, not a weighing).** For blade 00 in PLA Matte with two wall
  loops per face, a wall up to about 2.0 mm thick prints fully solid. Below about 2 mm each 0.1 mm of
  thickness saves about 0.9 g per blade; above it only about 0.15 g. The threshold moves with the
  wall-loop setting. Source: P 79; `phase_logs/v2_w1_inertial_effort.md`.
- **The thickness floor comes from printing.** The printed 2.5 mm sat below the 3 mm floor the V1 search
  used; the final thickness was a hand decision, not an optimum. Source: P 65–69, P 79.
- **Thin toward the tip.** Effort grows with distance² from the pivot while bending load peaks at the
  hub. Source: P 79.
- **Sandwich faces.** Thin solid faces on a light core; the source's figure (about 80 % of the stiffness
  for about 55 % of the mass) is a rough estimate, and it needs a print test that the thin faces hold.
  Source: P 82.
- **A thickness map first.** Treat the blade as a thin skin and let the optimizer choose its thickness
  at each point, before trying a full 3D model of the inside. Claude's addition: this fits the finding
  that the kept 3D solver is too stiff in bending. Source: P 82, P 145–147.
- **Calibrate with a tip-deflection test** (clamp one end, hang a known weight, measure the drop) at two
  infills, and a thickness series, before trusting the structural model. Not yet done. Source: P 93–104,
  B 394–396.
- **Clamp the model where the real part is clamped.** Source: B 307–321.
- **The outward pull on the pivot each swing, repeated many times, as a wear case.** In the source this
  is conditional on fatigue failures being seen at the pivot. Source: B 170–180.

## 4. For the architecture and parameterization decisions

- **Length as length of material,** base to tip along the blade, with curvature changing the reach.
  Source: B 323–331.
- **What folding costs a rigid blade on a pin.** A shape that is the same all the way round the pin
  stacks when folded; features that are not, collide; and every bulge draws on one shared budget of
  folded thickness. Holds for as long as row D1 (pending) keeps rigid blades on a pin. Source: B 46–54.
- **Two steps of design freedom.** First describe the blade with a set of numbers where every setting
  gives a blade that folds and prints; later let the shape be anything, starting from the first step's
  best and required to beat it. The size of the first step is set after the checks against printed fans
  and the simulation checks pass. Source: P 79, P 129–132; free-form shapes in B 420–436.
- **A validity check in the loop:** every proposed shape is tested for being a valid, foldable, printable
  solid before it is simulated. Source: P 129–132, B 260–277.
- **A fast fold check** in place of slow solid-geometry tests. Source: B 80–90.
- **Two different faces,** each shaped for its stroke direction. Something the optimizer may find (row
  B4); the description of a blade must be able to express it. Source: B 505–533.
- **Compute simplification or product constraint?** Ask of every limit which it is; escape the first,
  keep the second. Source: B 438–444.
- **A printed snap as a candidate for the hold.** Source: B 164.
- **Acceptance tests for the hold:** at least 10,000 open-and-close cycles, and 30 minutes of sustained
  waving (the source's stroke: 2 Hz at 40°) with no unlocking. Source: B 157–168.

### Folded size: narrow and compact, not wide (the operator, 2026-12-21)

On reading the solver spike's results on blades together: "current things are suggesting less parts and
blades / wider blades? this would me that when folded we would a large/wide item to carry instead of the
fat but narrow/comapact result... im ok with doing some research or a bit of A/B testing or trying out
things, but im not sure the less blades direction is ideal". The spike did not test blade width or count
at a fixed fan size (its runs added blades, which made the fan larger), so it says nothing for or
against fewer, wider blades; blade count is open (row D4). Recorded here so that the architecture ADR
weighs the folded shape: more, narrower blades fold thicker and narrower; fewer, wider blades fold
thinner and wider. Not a decision.

### The grip and tail as something to understand and then optimize (the operator, 2026-12-21)

After holding the flat fan with the 22 mm tail (`phase_logs/v2_w0_ground_truth.md`, section 6): "i'd
consider down the line revisiting this with an ADR with the goal of finding out exactly what/why/how the
tail helps and makes a fan more comfortable to use.... then , and the real goal would be to take our
findings and see if we can optimizeon them (lets say just a super basic example could be a relation
between the length of the tail and the size of hte hand/palm...)". And: "tail is a big win but it also
needs an ADR and looking into impovements". Also noted by the operator: the large store fan's tail "can
also cause a little pain in my palm", which "maybe ... points towards optimizing tails for hand/palm
sizes but then that could (or not) also affect the size/length/width of our fan... i dont know just
thinking out loud, but definatly an item to consider".

Candidates the operator named for what still differs from a store fan, none tested: stiffer blades,
a thinner tail, more weight pressing on the palm. Seen in the operator's photographs, also untested as
causes: a pin that stands proud on the thumb side, square blade ends in the palm, a narrow blade edge
where a store fan has a wide outer stick. Bears on direction row A3 (the grip, Pending).

### Ribs and a membrane, with the ribs' shape optimized (the operator, 2026-12-23, a thought experiment)

"would it be even better and more optimal to design a fan more like ordinary folding fans; with ribs and
just fabric, basically like a store bought fan, but then use AO (and maybe, if there is even use for it,
TO) to optimize the shape of the ribs to maximize the wind generation...? the ribs and their shape would
really be the thing that shapes the whole fan when opened". The operator's own doubts: "by default fabric
is less rigid, so would cupped or non straight ribs even matter or hold the fabric in that position???";
and the questions of ribs turned sideways along their length, which blades cannot have without gaps, and
of whether a turn to one side suits a right-handed swing.

A candidate for the architecture decision, not a decision. What bears on it so far:

- **Tier.** Fabric and glue are tier 3 (`docs/direction.md`), allowed only if printing alone cannot give a
  fan that opens with no gaps or an optimized fan. A membrane printed with the ribs (thin flexible
  filament, tier 2) is the printed form of the same idea and is untested: a coupon would be a few ribs
  with a printed web between them, folded and opened until it fails.
- **What a membrane gives by construction:** no gaps when open, a stop (the web limits the opening), low
  weight and a narrow fold. These are the open architecture problems of the blade fan.
- **What shape is worth,** from the one-piece runs (`docs/phase_logs/v2_one_piece_shapes.md`; simulation,
  rigid, not yet checked against a print): an open ribbed fan is close to a one-piece surface. Over a
  down-and-up no shape tried beat flat; shape moved push from one stroke to the other. Pleats did nothing
  measurable.
- **Not simulated:** a membrane that gives under the air (ADR-0015 row S15: blades are rigid in the
  simulation). Between ribs a web is straight when taut and bellies towards the low-pressure side, the
  other way on each stroke.
- **Not tested:** shapes that differ left to right, and handedness. The one-piece generator can make
  them; a first pair of runs with the operator's swing would cost about an hour.

### The number of ribs (the operator, 2026-12-26)

The rib fan test uses twelve ribs only because the old fan had twelve blades; the operator: it "is not a
decision we actually made or thought about". The large store fan has 13 ribs, the small one over 20. A
candidate variable for the architecture decision (row D4, open) and for the optimizer: more ribs mean
narrower cloth panels (less bellying between ribs), more weight and a thicker fold. Note that n cloth
panels need n + 1 ribs.

The operator, the same day, on keeping twelve for the test: "im ok with continueing with 12 as is for
now. but i guess if in the event that we decide to continue with the ribs instead of blades design, then
the number of ribs would factor as a value to optimize". Conditional on that choice of design, which is
open (ADR-0016 row X4).


## 5. For the optimization decision

- **The ML path in order of payoff:** a fast learned stand-in for the flow simulation; one for the
  structure; a model that proposes whole new shapes by itself (generative design); and, last, flow and
  structure models through which improvement directions can be computed directly, so shape and structure
  are optimized as one problem. Source: B 455–470.
- **Data is the hard part.** The V1 runs are not training data (row E1); new data is generated with
  active learning, sampling where the model is unsure or promising. Source: B 446–453, P 140–143.
- **Physics has the last word:** every candidate is re-checked by simulation and structure analysis; no
  unverified ML output is printed as a result. Source: B 452–453, P 155–157.
- **Print candidates that differ from each other,** so that an optimizer exploiting a flaw of the
  simulation is caught. Source: B 147.
- **A cheap model for screening only if it ranks like the expensive one;** the gap between them is the
  error bar a learned model is judged against. Source: P 81, B 27–28.
- **A cheap analytic filter** to discard hopeless designs before simulation, used as a filter and not to
  rank. Source: B 31–32.
- **A learned predictor of failed runs.** Source: B 27–28.
- **Shape and thickness may separate.** The old hypothesis: under one print recipe and one outline,
  shape barely changes weight (measured by the slicer: 17.9 g against 17.69 g per blade), so shape and
  thickness could be searched apart, linked only by bending. Two cautions: its "tested" half used the V1
  score and is withdrawn (row E1); and with outline, length and blade count open (row D4) the "one
  outline" premise no longer holds, so it would have to be shown again. Source: P 159–173.
- **Alternating shape and structure** for a few passes as a candidate first form of coupling; fully joint
  later. How the two are coupled is open (row E6). Source: P 149–153, B 198–258.
- **Following the solver's own improvement directions.** The solver can report how the score changes when
  each part of the surface is nudged; the best design is refined by following that. Source: B 666.
- **Recorded from the kept-code work, 2026-12-19:** recommend a design by the model's estimate, not its
  best single reading; the option that confines the search to a small box around the best result so far
  misleads when readings are noisy; and when the optimizer's own inner search fails it passes on its best
  guess with only a warning (found common and harmless in the cases measured). Source:
  `research/kept_code_2026-12-19/plan.md`.

### Optimizing on printed and measured fans (Claude, 2026-12-24; proposed ADR-0016 row X11)

If the fan becomes ribs with a membrane, cloth cannot be simulated with the free tools surveyed
(`docs/research/flexible_simulation_survey_2026-12-24/README.md`), and a rib set costs about 58 g of
plastic and an afternoon. The optimizer could then take the operator's anemometer readings in place of
simulation runs: it proposes a handful of rib shapes, they are printed and measured, and it proposes the
next. A candidate for the optimization decision, not a decision. What it would need: few shape settings
(a few fans a week, not a few an hour); a measure of how repeatable a hand reading is, so that the
optimizer knows the noise (the evening tests); a fixed control fan re-measured with each batch
(`CLAUDE.md` §7.4 item 3); the simulation of stiff shapes used only to narrow what is printed.

## 6. For the measurement decision

- **The instrument must match the direction that counts.** A meter that reads speed with no direction
  cannot tell designs apart. Forward is now base to tip (row B2), so the old recommendation of a scale
  and card facing the blade measures the wrong direction. Whether a vane meter held ahead of the tip
  reads forward wind correctly is not yet known: evening tests T3 and T9 are there to find out.
  Source: B 119, with the direction changed.
- **A store-bought fan is a benchmark, not a control:** it differs in size, weight, material and
  stiffness all at once. Bears on rows A7 and A8. Source: P 93–95.
- **The flat control** as the standing control that isolates the effect of shape. Source: P 45, P 50–52.
- **A falsification print:** one design the simulation predicts blows the wrong way. Source: P 103.
- **Print one design twice** to learn how much two prints of the same thing differ. Source: B 123–131.
- **Blinded comparison by feel:** fans handed over unnamed, paced strokes, scored, repeated on another
  day. Source: B 147–149.
- **A phone's motion sensor** as a free instrument for the stroke. Source: B 116, P 110.
- **Measuring swing inertia directly.** Evening test T4 (a pendulum) is a simple version.
  Source: B 98–106.

## 7. Later ideas

- **Lights in the blades,** after the optimized design. Ways past the pivot, light sources, constraints
  and first experiments are written out. The operator, 2026-12-19: "adding lights is to be saved but is
  definately a down the line priority. we first find optimized designs and optimal fans, then when we feel
  ready we can figure out how to add lights and so on...". Source: B 626–657.
- **A panel that is stiff on one stroke and gives on the other,** rigid plus flexible plastic with a
  mechanical interlock between them. Needs a simulation in which air and structure affect each other,
  and has to be squared with row C3. Source: B 535–569.
- **Different blades at different positions,** decided after one whole-fan run shows how much the end
  blades differ. Source: B 608–624.
- **Small pores or slots** that might cut effort faster than wind. Against row G1 as decided; would need
  a new decision. The operator, 2026-12-19: "i think we concluded that pores and slots reduce wind
  generation and are mostly for design beauty than functionality. but if you think else im ok with having
  a spike to test this." No spike is planned. Source: B 571–585.
- **Embedded blowers or actuators.** Far outside the current aim. Source: B 663.

## Settled

*(none yet)*
