# Architecture review 2026-12-18 — report 4: simulation, ML and staging

Scope: what can be simulated and optimized for each fan architecture, at what cost, and how to stage
the roadmap. Research report only; nothing here is a decision.

Claim labels: **[S]** sourced (URL or repo file given), **[R]** my reasoning or estimate,
**[T]** training knowledge not re-verified in this session.

Architectures: **A** rigid shaped blades, film-sealed seams · **B** thin sticks + pleated leaf ·
**C** rigid inner blades + outer leaf · **D** much thinner rigid/semi-flexible shell blades ·
**E** compliant blades with designed stiffness.

---

## 0. Answer in brief

1. **Do not jump straight to the ML version.** Build a quick baseline of the chosen architecture
   first, but as the first loop of an interleaved simulate–print–measure sequence with gates, and keep
   it time-boxed (2–4 weeks) so it does not become a second V1. The ML version stays the main version;
   it starts when three things are proven: the measurement can resolve the effects, the objective
   matches what is measured, and the simulator ranks a handful of real fans correctly.
2. **The first gate is measurement, not simulation.** Today's data cannot separate a 5–10 % effect
   (one run per fan, at least 0.2 m/s spread on about 3.4 m/s, stroke uncontrolled). No optimizer, ML
   or not, can be validated against it.
3. **The central prediction is still untested and the existing data lean against it.** The CFD says a
   flat fan makes about zero or negative net wind and a cupped one positive. A flat store fan reads
   3.4 m/s against 3.0–3.2 m/s for the optimized fan 00. That is confounded (leaks, flex, size), but it
   is a warning that the cycle-mean force objective may not be the quantity a person or a vane
   anemometer registers. It could be a third objective error. Run the flat control before any new
   campaign.
4. **A seconds-per-evaluation model exists and is worth building**, but only as a screen for effort,
   mass distribution and stiffness placement. It cannot rank curved shapes (the project's own data show
   that), and its wind term needs calibrating against physical tests.
5. **ML is warranted in a narrow form:** Gaussian-process Bayesian optimization in 10–20 dimensions,
   multi-fidelity with physical tests as the top fidelity, a failure classifier, and
   physical-experiment-in-the-loop optimization for stick-and-leaf designs. Neural field surrogates and
   generative shape models need thousands of field-resolved runs that this project does not have and
   cannot afford with the current solver; they become reasonable only if a GPU solver brings a
   validated evaluation down to minutes.

---

## 1. Numbers that frame everything [R]

Nominal stroke ±40° at 2 Hz about the pin, R = 0.22 m, fan opened 144°, air 1.2 kg/m³.

| Quantity | Estimate | Consequence |
|---|---|---|
| Peak angular speed / acceleration | 8.8 rad/s / 110 rad/s² | — |
| Peak tip speed (about the pin) | 1.9 m/s (about 2.2–2.9 m/s about the wrist, depending on the lever) | The vane read 3.0–3.8 m/s **averaged over 10 s**, above the nominal *peak* tip speed. The real hand stroke is probably faster or larger than the modelled one. The stroke itself is unvalidated. |
| Peak aero torque, quasi-steady plate drag (C_D ≈ 2) | about 0.024 N·m | — |
| Peak inertial torque, fan 00 (212 g, I ≈ 5×10⁻³ kg·m²) | about 0.56 N·m | Inertia is about 20× the aero torque. Effort for a 212 g fan is almost entirely moving its own mass. |
| Same, 24 g store fan | about 0.06 N·m | Still 2–3× aero. Mass distribution is the first-order effort lever for every architecture. |
| Air added mass of the open fan (disc estimate, 8/3·ρ·a³) | about 9 g | 4 % of fan 00; **larger than the mass of a paper or fabric leaf**. A leaf is strongly coupled to the air. |
| First bending frequency, 2.5 mm solid PLA cantilever, 220 mm | about 14 Hz (7× the stroke frequency) | Fan 00 flexes quasi-statically. A blade tuned near the stroke frequency would be about 0.4–0.8 mm PLA. |
| Reynolds number (fan chord 0.3 m, 2 m/s) | about 4×10⁴ | Massively separated bluff-plate flow; laminar/implicit-LES solvers are adequate, panel methods are not. |

Two points follow before any tool is chosen.

- **Effort is settled by a mass model, not CFD.** The project's own W1 result agrees: under one print
  recipe the inertial effort varied ±4 % across 751 shapes and the ranking did not move (Spearman
  0.999) [S: `docs/V2_plan.md` W1]. Between architectures the same term varies about 9×. The largest
  available gain in wind per effort is architectural and needs no CFD to see.
- **The wind term is where simulation is needed and where it is least validated.**

---

## 2. Simulation feasibility and cost per architecture

### 2.1 Tool status (verified where marked)

| Tool | What it does for this problem | Verified status | Failure modes |
|---|---|---|---|
| **SU2 incompressible + rigid motion** | Drop-in replacement for the current compressible-at-Mach-1e-9 run (ADR-0006) | [S] The incompressible solver has moving-grid code paths (grid velocities in the convective flux, forces referenced to the motion Mach number) and SU2's regression suite contains an incompressible pitching case, `unsteady/pitching_naca0015_rans_inc`. A 2015 developer statement that it was not implemented is outdated. Sources: [CIncEulerSolver.cpp](https://github.com/su2code/SU2/blob/master/SU2_CFD/src/solvers/CIncEulerSolver.cpp), [parallel_regression.py](https://github.com/su2code/SU2/blob/master/TestCases/parallel_regression.py), [old forum thread](https://www.cfd-online.com/Forums/su2/149050-grid-movement-incompressible-regime.html) | [R] The one regression case is 2D RANS; 3D laminar at ±40° is not demonstrated. The unsteady incompressible sliding-interface test is commented out in the regression file, so anything needing a sliding interface is risky. The 2–5× speed-up in ADR-0006 is an expectation, not a measurement. |
| **SU2 native FSI / Python wrapper** | Two-way coupling of flow with a structural model | [S] Regression cases `fea_fsi/dyn_fsi`, `py_wrapper/dyn_fsi`, `py_wrapper/flatPlate_rigidMotion` exist (same file) | [T] SU2's structural solver uses solid elements, not shells; thin blades need many elements or an external structural code. |
| **OpenFOAM pimpleFoam, solid-body or overset** | Mature incompressible moving-body path | [S] Overset is the usual choice for large flapping motion; mesh morphing fails at large rotation; overset is measurably more expensive than a plain dynamic mesh. Sources: [OpenFOAM Journal](https://journal.openfoam.com/index.php/ofj/article/download/96/123/1948), [ARCHER2 report](https://www.archer2.ac.uk/ecse/reports/ARCHER2-eCSE07-07-technical-report.pdf) | [R] A fan that moves as one rigid body in still air needs neither: the whole mesh can rotate. Overset is only needed if blades move relative to each other, which is not the operating condition. New toolchain for this repo (templates, parsers, mesh export). |
| **preCICE + OpenFOAM/SU2 + CalculiX/FEniCS** | Partitioned two-way FSI | [S] The reference flap tutorial couples OpenFOAM, SU2 or Nutils with CalculiX, FEniCS, deal.II and others; it is 2D; with solid density 3000 kg/m³ explicit coupling converges, **at 1 kg/m³ it converges only with implicit (quasi-Newton) coupling**. Source: [preCICE perpendicular flap](https://precice.org/tutorials-perpendicular-flap.html) | [R] That density remark is exactly the leaf case (structure lighter than the air it moves): many sub-iterations per step, 3–10× the rigid cost, and divergence when the leaf goes slack. Rigid ±40° rotation plus deformation needs careful mesh motion. |
| **GPU lattice-Boltzmann, FluidX3D** | Fast rigid moving-body flow on one GPU | [S] 55 bytes per cell, 19 million cells per GB; moving and rotating solids by re-voxelizing each step; force and torque on bodies computed on the GPU; Smagorinsky sub-grid model; about 16–18 billion cell updates per second on an A100 in an empty box; "free for non-commercial use"; limited macOS support. Source: [FluidX3D](https://github.com/ProjectPhysX/FluidX3D) | [R] No structural coupling for shells. Uniform grid [T]: a 2.5 mm blade at 2 mm cells is one cell thick, and millimetre seams cannot be resolved. Forces on a moving staircase boundary are noisy, and the project's signal is a 2–7 % residual of a large oscillating force [S: audit 2026-08] — the worst case for this method. Needs its own validation before use. |
| **XLB (JAX / Warp LBM)** | Differentiable GPU LBM, Apache-2.0 | [S] Differentiable kernels and boundary conditions, single-GPU Warp backend. Moving boundaries not confirmed in the documentation. Sources: [XLB docs](https://xlb.readthedocs.io/en/latest/), [paper](https://arxiv.org/abs/2311.16080) | [R] Treat moving-body support as absent until shown. |
| **WaterLily.jl** | Immersed-boundary incompressible solver, GPU, differentiable | [S] Arbitrary prescribed moving bodies on a Cartesian grid, GPU backends, automatic differentiation; demonstrated on flapping geometries with **prescribed** motion, no two-way FSI. Source: [WaterLily paper](https://arxiv.org/abs/2407.16032) | [R] Julia toolchain beside a Python repo; thin bodies need several cells of thickness with this boundary method [T]. Gradients through long chaotic 3D flows are unreliable [T]. |
| **Immersed-boundary FSI research codes** | Thin flexible structures in 3D | [S] IB-Flows: multi-GPU incompressible FSI with deformable surfaces, loose or strong coupling ([paper](https://arxiv.org/abs/2609.19130)); Immersa.jl: strongly coupled FSI, 2D only ([paper](https://arxiv.org/pdf/2612.15431)); a mass-spring wing model coupled to a spectral solver for flexible revolving wings ([paper](https://arxiv.org/abs/2002.08642)) | [R] Research codes: weeks to set up, no pleat/contact model, no support. |
| **Unsteady vortex-lattice (Ptera Software)** | Seconds-to-minutes potential-flow flapping | [S] Open source, validated for attached-flow flapping; leading-edge separation and aeroelasticity are listed as future work. Source: [PteraSoftware](https://pypi.org/project/PteraSoftware/) | [R] A hand fan is a plate moving broadside: fully separated flow. Outside the method's physics. Not usable as a ranker. |
| **Quasi-steady strip / beam models** | Seconds per evaluation | See §3 | See §3 |

No tool surveyed models pleat contact, a leaf going slack and taut, or seam leakage through
millimetre gaps at a cost usable inside an optimization loop. [R]

### 2.2 Per architecture

Costs are per design evaluation. The V1 reference is 2.8 h (coarse) to 3.9 h (fine) wall per worker
[S: ADR-0004]. "Affordable samples" assumes a budget of the same order as V1's campaign (about 3,000
worker-hours) and is an order-of-magnitude figure. All estimates [R] unless marked.

| | Physics required | Practical tool path | Cost per evaluation | Affordable samples | Main risk |
|---|---|---|---|---|---|
| **A** rigid, sealed | Rigid moving body, incompressible, wrist pivot, whole fan. **Sealing removes the leak physics**: the fan becomes one stepped rigid sheet with no gaps to resolve. | SU2 incompressible (smallest change); OpenFOAM as fallback; FluidX3D as a candidate fast tier | Isolated blade: about 1–2 h if the incompressible speed-up materialises. Whole sealed fan: about 5–20 h (larger body, same resolution). LBM: about 0.3–1 GPU-hour if it validates | 150–600 whole-fan CPU runs; a few thousand LBM runs | Objective validity (§0 point 3). Flex still unmodelled: fan 00's tip lifts 5 mm. |
| **D** thin shell | As A, plus quasi-static flex (first mode still several times the stroke frequency above about 1 mm). One-way coupling is defensible: shell analysis under inertial + aero load, re-run flow on the deformed shape. Buckling matters for thin shells. | A's flow solver + a shell model (the repo has tet FEA and `plate_bending.py`; shells are new) | 2–3× A | 100–300 | Thin bodies are harder to mesh body-fitted; print quality of sub-millimetre shells; snap-through not captured by a static step. |
| **E** designed compliance | Two-way FSI when the first mode approaches the stroke frequency (ratio below about 3): deformation, added mass and vortex shedding interact. Literature: thrust peaks near resonance, efficiency somewhat above it ([3D pitching flexible plates](https://arxiv.org/abs/2103.01838) [S]); a hand-fan study found tuning bending stiffness raised airflow and cut input power ([Goon 2017, MIT](https://dspace.mit.edu/handle/1721.1/112462) [S]). | Modal structural model (3–6 modes) coupled through the SU2 Python wrapper, or preCICE + CalculiX shells | 30–100+ h, or about 5–20 h with a modal model on a coarse mesh | 30–100 | Strong coupling in air for light blades; results sensitive to damping and to the real stroke, which a hand does not hold fixed. The optimum sits on a resonance: a design tuned to 2.0 Hz is detuned at 2.5 Hz. |
| **B** sticks + leaf | Membrane/fabric with pleats (stiff along the pleat, soft across), beam sticks, slack-to-taut transition, leaf lighter than its added air mass, possible pleat contact. | **Full FSI: not practical** in an optimization loop. Practical reduction: when open and taut, treat the leaf as a rigid pleated sheet carried on flexible sticks → rigid-body flow run + beam model for the sticks | Reduced model: as A (rigid) plus milliseconds. Full FSI: 100+ h per run and unreliable | Reduced: as A. Full FSI: fewer than 20, and not trustworthy | The taut-leaf assumption is itself unvalidated; the flow run then mostly measures area and outline, which the cheap model already gives. Building one takes about an hour, so physical tests are cheaper than simulation per data point. |
| **C** hybrid | Union of A (inner) and B (outer), plus the joint. | Rigid whole-fan run with the leaf taut | As A | As A | Same as B for the leaf; the joint stiffness is a new unknown. |

**Shape still matters for B and C through the sticks.** V1 found that the rib meridian (the radial
curve z(r)) carried almost all the aerodynamic authority and the panel knobs about 3 % [S: audit
2026-08; ADR-0004]. A stick-and-leaf fan with curved sticks has the same lever with 5–8 parameters,
and a surface of revolution still folds. So a stick-and-leaf outcome does not make the existing shape
machinery worthless; it shrinks the problem. [R]

---

## 3. Low-fidelity model

### 3.1 What a seconds-level model can contain [R]

A radial strip model, one integral along r per time step, a few modes of a tapered beam:

- **Inertial torque and work** from the mass distribution m(r) about the wrist — essentially exact, and
  the dominant effort term (§1).
- **Aero force and torque** from quasi-steady plate drag plus added mass per strip:
  dF = ½·ρ·C_D·w(r)·v_n|v_n| dr + m_a(r)·dv_n/dt, with v_n including the strip's own bending velocity.
- **Bending**: Euler–Bernoulli beam with EI(r), giving static tip deflection, the first frequencies
  (with air added mass) and the phase lag of the tip.
- **Leak**: an open-area fraction multiplying the driving pressure.
- **Outputs**: effort per cycle (push-only and push + brake), a wind proxy (momentum imparted per
  cycle), tip deflection, frequency ratio.

Supporting literature: scaling laws for pitching plates attribute mean thrust in pitch to added-mass
forces and collapse data with a few fitted coefficients ([Floryan et al. 2017](https://arxiv.org/pdf/1704.07478) [S]);
oscillating cantilever fans in still air have predictive relations for flow rate and pressure in
terms of amplitude and frequency ([Kimber et al.](https://docs.lib.purdue.edu/nanopub/501) [S]); the
hand-fan thesis above gives stiffness-versus-frequency design guidance from experiments on a
semicircular elastic plate, including that overlapping strips and corrugation change the output [S].

### 3.2 Verdict

| Lever | Captured? |
|---|---|
| Area, length, outline | Yes (first order) |
| Mass distribution → effort | Yes, near-exact |
| Bending stiffness → deflection, resonance placement | Yes for trends; damping and large deflection approximate |
| Stroke amplitude and frequency | Yes |
| Leak | Only as a fitted factor |
| Camber / meridian shape → net directed wind | **No.** The project found rectification non-monotonic in cup depth (gentle dish beats deep dish; mid-radius bump blows the wrong way) and concluded a strip model is "a filter, not a ranker" [S: audit 2026-08]. The earlier 2D slice proxy correlated with 3D at Kendall τ ≈ 0.33 and was dropped [S: ADR-0004]. |
| Whole-fan 3D effects (tip and edge vortices, the jet the user feels) | No |

**Verdict:** good enough to screen architectures and to seed an optimizer on mass, stiffness,
length and stroke; not good enough to choose a shape. Its wind coefficients (C_D, the added-mass
factor, the leak factor) must be fitted to physical measurements of 5–10 deliberately different fans,
which is also the cheapest possible test of whether the model is any use. Build effort: 2–4 days.

### 3.3 What the multi-fidelity literature says

- Multi-fidelity Bayesian optimization reduces cost only when the cheap source is both cheap and
  informative; with a poor low-fidelity source it can cost **more** than single-fidelity optimization
  ([Mikkola et al. 2022](https://arxiv.org/abs/2210.13937), [Sabanza-Gil et al. 2024](https://arxiv.org/abs/2410.00544)) [S].
- In an aerodynamic surrogate comparison, plain co-kriging needed more samples than single-fidelity
  methods when the low-fidelity model was not highly correlated ([Li, Du & Martins 2022](https://arxiv.org/abs/2202.07141), review) [S].
- The project already holds this position: coarse CFD is admissible only if coarse-vs-fine R² > 0.75
  [S: `docs/V2_plan.md` D4].

Applied here [R]:

- For **mass, stiffness and stroke variables**, the strip model is likely well correlated with reality
  and can serve as a prior mean or lowest fidelity.
- For **shape variables**, it is uncorrelated or misleading. Do not feed it to a multi-fidelity model
  as a fidelity of the shape objective; use it as a constraint or filter (reject designs that are too
  heavy, too floppy, or resonant in the wrong place).
- **Physical tests are the top fidelity**, with a learned discrepancy term between simulator and
  measurement (the Kennedy–O'Hagan calibration form [T]). With 8 hours per printed fan, expect 10–30
  physical points in total; they should be spent to calibrate and to check, not to search.

---

## 4. What ML is warranted

### 4.1 Sample sizes in the published record

| Evidence | Number | Source |
|---|---|---|
| Rule of thumb for a first Gaussian-process design | about 10 runs per input dimension, for smooth responses with few active inputs | [Loeppky, Sacks & Welch 2009](https://www.stat.ubc.ca/technical-reports-archive/doc/238.pdf) [S] |
| Surrogate-based optimization of a wing with 192 shape variables | No improvement over the baseline after 1,000 CFD runs; with 40 learned shape modes, similar to adjoint results after 600–800 runs | [Li, Du & Martins 2022](https://arxiv.org/abs/2202.07141) [S] |
| A learned buffet model for airfoils and wings | More than 10⁵ CFD simulations | same review [S] |
| Airfoil shape databases used to learn shape modes | 1,600 to about 50,000 airfoils | same review [S] |
| 2D airfoil field-prediction benchmark | 1,000 simulations | [AirfRANS](https://arxiv.org/abs/2212.07564) [S] |
| 3D car field/drag surrogates | 4,000 then 8,000 designs; going from 560 to 2,800 training samples cut error by about 75 % | [DrivAerNet](https://arxiv.org/abs/2403.08055), [DrivAerNet++](https://arxiv.org/abs/2406.09624) [S] |
| This project, 33 dimensions | 838 runs; BO best 9.65e12 vs Sobol best 6.33e12; best found at run 377, nothing better after; audit judged 24 of 33 dimensions near-inert | [S: `docs/V2_plan.md`, audit 2026-08] |
| Physical optimization of flapping propulsors | Done with gradient search and genetic algorithms on **motorised rigs**, where a new trial is a new motion, not a new build | [Quinn, Lauder & Smits 2015](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/maximizing-the-efficiency-of-a-flexible-propulsor-using-experimental-optimization/717C3BFEB0B0B982CEFEC99EC7E90917), [Gehrke & Mulleners 2021](https://arxiv.org/abs/2007.15729) [S]; trial counts not retrieved |
| Physical optimization where each trial is a fabricated wing | Gaussian-process surrogate with noise, batch proposals because wings are made in batches, experiment count the binding limit | [Chaudhuri et al. 2015](https://link.springer.com/doi/10.1007/s00158-014-1184-x) [S] |

### 4.2 Method by method

| Method | Fits? | Why |
|---|---|---|
| **GP Bayesian optimization, 8–20 dimensions** | Yes, the core | 100–600 affordable runs is the regime it was built for. V1 shows it works here and that most of the 33 dimensions were wasted. |
| **Dimension reduction before search** | Yes | The 192 → 40 modes result is the clearest published lesson; the project's audit reached the same conclusion for the panel knobs. |
| **Multi-fidelity / multi-source GP (strip model, coarse CFD, fine CFD, physical)** | Yes, conditionally | Only for fidelities that pass a correlation check on 8–15 shared designs. `bo/multi_fidelity.py` is an empty stub [S: repo], about a week to implement on BoTorch. |
| **Failure classifier** | Yes, small | 87 labelled failures exist; saves wasted runs. |
| **Physical-experiment-in-the-loop BO** | Yes for B and C, limited for A/D/E | 3–6 parameters, 20–40 builds, batch proposals. Requires the rig of gate G0; without repeatable measurement it optimizes noise. |
| **Neural surrogates on flow fields, graph networks, neural operators** | Not at current cost | Needs about 10³–10⁴ field-resolved runs. V1 kept scalars only [S: `docs/V2_plan.md`], so the stock of field data is zero. At hours per run this is unaffordable; at minutes per run (validated GPU LBM) the data become affordable, but then direct BO on the solver is also affordable and the surrogate's main value is as a learning exercise or for free-form search. |
| **Physics-informed networks** | No | No evidence in the surveyed sources that they reduce data needs for 3D separated moving-body flow; treat as research [R]. |
| **Generative / neural-implicit shape models** | Later, conditional | Needs a fast, validated evaluator and a geometry-validity filter (already listed as a prerequisite in the backlog). Reasonable as a second stage on outcome (1) if LBM validates. |
| **Differentiable simulation** | Not yet | The differentiable solvers found either lack two-way FSI or lack confirmed moving-body support; gradients of a cycle-mean through chaotic 3D flow are not dependable [T]. |

### 4.3 Where ML adds real value and where it is decoration [R]

Real value:

- Choosing the next expensive run or print (BO), especially mixing sources of different cost.
- Fusing 10–30 physical measurements with hundreds of simulations through a discrepancy model, so the
  search is steered toward what the rig confirms.
- Free-form shape search, **if and only if** a minutes-per-run solver has passed validation.

Decoration:

- A neural surrogate of 751 scalars in 33 dimensions (the plan already says it will not beat the GP).
- Any surrogate or generative model trained on a simulator that has not passed the flat-vs-curved
  test: it learns the simulator's errors faster.
- Full-FSI data sets for B: too few, too unreliable.

If using ML is itself a goal, the sound way to serve that goal is to **make evaluations cheap and
validated first** (GPU solver go/no-go, measurement rig), because every heavier ML method is limited
by data, not by modelling skill.

---

## 5. Staging

### 5.1 Lessons from this project's record [S: repo documents]

| Event | When it was caught | Lesson |
|---|---|---|
| 2D slice objective blind to the dominant shape lever (ADR-0004 1a) | After a full campaign | The proxy was never checked against the thing it stood for. |
| 3D verification read the spanwise force instead of thrust (ADR-0004 1b) | After candidates were picked | A three-design sanity test (flat, cup, reversed cup) would have caught it in a day. |
| Flex never in the objective (ADR-0008) | After the campaign; magnitude seen only after printing (5 mm tip lift) | Known simplifications were not sized before spending the budget. |
| Seam leakage absent from the model | After printing (tape test: about 0.8 m/s of 3.8) | The largest measured effect so far was outside the simulated physics. |
| Validation instrument measured unsigned speed while the objective was signed mean force (audit 2026-08) | Before the test, by an adversarial review | Objective and instrument must be the same quantity. |
| A 24 g flat store fan gives about 90 % of the wind | After printing | The architecture choice outweighed 838 runs of shape optimization on wind per effort. |
| BO's best at run 377 of 751 | Post-hoc | The campaign was about twice as long as it needed to be. |

Every costly error was a validity error found late, and each would have been found by a cheap
physical or sanity test done earlier. None was an optimizer weakness.

### 5.2 The three options

| | For | Against |
|---|---|---|
| **(i) Simple baseline, then ML** | Finds architecture-level problems (leak, flex, grip, assembly) for days of work; gives the control that every later result is measured against; produces the calibration data the cheap model needs; engineering practice puts validation before optimization [T]. | Risk of the baseline absorbing months, as V1 did; a hand design can anchor the later search. |
| **(ii) Straight to ML** | Keeps momentum on the stated goal; BO infrastructure already exists. | Repeats V1's pattern with a larger space: the simulator is unvalidated for every architecture, the objective is in question, and the measurement cannot yet confirm a result. For B, C and E there is no trustworthy simulator to optimize. |
| **(iii) Interleaved loops with gates** | Each loop tests the previous loop's prediction; physical data enter the model as they arrive; bad assumptions cost one loop, not a campaign. | More prints and rig work; needs discipline to stop at a failed gate. |

**Recommendation [R]: (iii), with (i) as its first loop.** The baseline is the first loop's build, it
is time-boxed, and the ML tooling is developed in parallel as non-gating work so that the ML stage
starts as soon as the gates pass.

### 5.3 Stage gates

| Gate | Must prove | Pass criterion (proposed) | Rough cost |
|---|---|---|---|
| **G0 Measurement** | Wind and effort can be measured repeatably | Controlled stroke (motor or guided pendulum; phone IMU logging the actual amplitude and frequency — `physical/imu.py` exists); directional wind metric at a fixed distance; 5 repeats per fan with coefficient of variation ≤ 5 %; the rig reproduces the known taped-vs-untaped gap on fan 00; record the real hand stroke once to fix the nominal stroke | 1–2 weeks |
| **G1 Objective** | The simulated quantity is the measured quantity | V1.1 flat control vs curved 00, identical base and seal (ADR-0011): the sign and rough size of the measured gap agree with the simulation beyond 2 standard deviations. Add one design the simulation says blows the wrong way. **If it fails:** redefine the objective (for example momentum flux or speed through a user-side plane) and re-rank stored designs before anything else | 2–3 prints + 1 week |
| **G2 Architecture baseline** | Which architecture to optimize | One hand-designed baseline per surviving architecture, built quickly, measured on the G0 rig for wind, effort, mass, tip deflection, comfort. The strip model, with at most 3 fitted coefficients, reproduces the measured wind and effort ordering and magnitudes to about 20–30 %. Architecture chosen on measured wind per effort with a margin larger than the rig's resolution | 2–4 weeks, time-boxed |
| **G3 Simulator** | The simulator ranks real fans of the chosen architecture | 5–8 deliberately spread physical designs: Spearman ≥ 0.8 between simulated and measured objective; known large effects are either modelled or designed out (sealed seams; stiffness chosen so flex is small or explicitly coupled); coarse-vs-fine R² > 0.75 (existing D4); a three-design sanity set (flat, cup, reversed cup) run after every solver change | 3–5 weeks |
| **G4 ML campaign** | The search improves on the baseline in simulation and in hand | Design space sized to the affordable sample count (§2.2); stop rule on stagnation (V1 plateaued at half its budget); a printed checkpoint of the incumbent after the initial design and at each material improvement, each measurement added as a top-fidelity data point | campaign-dependent |
| **G5 Ship** | The optimized fan beats the baseline | Measured wind per effort better than the G2 baseline and the store fan by more than the rig resolution; fine-fidelity re-check of every printed candidate | 1–2 weeks |

A failed gate changes the plan; it is not retried until it passes.

---

## 6. Reuse and effort

Effort is for one developer with an AI coding assistant, including tests, and is a rough estimate [R].

### 6.1 What carries over

| Pipeline part | A | D | E | B | C |
|---|---|---|---|---|---|
| Codec and fold gate (`bo/blade_codec.py`, geometry) | Reuse, shrink to the active dimensions | Reuse; thinner blades free fold budget | Reuse + stiffness-map variables | Meridian part only (curved sticks) | Inner blades reuse |
| Distributed BO, ledger (`bo/distributed_campaign.py`, `utils/ledger.py`) | Reuse | Reuse | Reuse | Reuse the GP core; batch physical trials instead of Colab workers | Reuse |
| SU2 run (`cfd/blade_aero_3d.py`, `configs/su2/fan3d_unsteady.cfg.j2`) | Rework once: incompressible, wrist pivot, physical units, whole fan, saved fields | As A | As A + coupling | Only for a rigid taut-leaf check | As A |
| Topology optimization (`topopt/`) | Replace with a shell thickness map (already planned, D5) | Shell sizing + buckling; SIMP not applicable | Becomes the stiffness design step | Not needed (stick sizing is beam theory) | Inner blades only |
| Tet FEA, pressure mapping (`topopt/fea.py`, `pressure_map.py`) | Reuse for the one-way flex check | Partly; shells are new | Partly | No | Partly |
| Print path (`geometry/print_blade.py`, `bambu_3mf.py`, `print_plate.py`) | Reuse | Rework for thin shells | Rework | Simple stick parts; new flat leaf pattern generator | Both |
| Mass and effort model (`physical/print_effort.py`, `bo/inertia.py`) | Reuse | Refit | Refit | New (sticks + leaf), simple | New |
| Measurement code (`physical/`) | Reuse for all; the anemometer reduction must become directional (audit 2026-08) | | | | |

### 6.2 New work

| Item | Effort | Needed for |
|---|---|---|
| Measurement rig and analysis (G0) | 1–2 weeks, mostly hardware | All |
| Strip/beam low-fidelity model with calibration | 2–4 days | All |
| CFD rebuild: incompressible, wrist pivot, units, fields (plan W2) | 1–2 weeks | A, C, D, E |
| Sealed whole-fan rigid mesh and run | 1–2 weeks | A, C, D |
| GPU LBM tier, to a go/no-go against SU2 and the rig | 1–2 weeks | A, D (optional) |
| One-way flex check (shell or tet FEA → deformed geometry → re-run) | 2–3 weeks | A, D |
| Two-way FSI (modal model via SU2 wrapper, or preCICE) | 4–8 weeks, high risk of not converging to a usable tool | E; not recommended for B |
| Stick-and-leaf generator, leaf pattern, assembly jig | 1–2 weeks | B, C |
| Multi-fidelity / multi-source GP with physical discrepancy | about 1 week | All |
| Physical-in-the-loop BO harness (batch proposals, noise model) | 3–5 days on top of the GP | B, C |

---

## 7. Recommendation for the two likely outcomes

### Outcome 1 — keep rigid shaped blades (sealed, lighter, better hub)

Simulation:

1. Rebuild the run once (plan W2): incompressible SU2, wrist pivot, physical units, saved fields.
2. Simulate the **sealed whole fan as one rigid body**. Sealing removes the leak from the physics and
   makes the whole-fan run feasible without resolving gaps.
3. Record a user-side flow metric (momentum flux or mean speed through a plane where the face would
   be) alongside the cycle-mean force, so G1 can pick whichever matches the rig.
4. One-way flex check on a stiffness spread (ADR-0008) once; then either constrain stiffness so flex
   is negligible or carry the correction.
5. Try a GPU LBM tier as a time-boxed go/no-go. If it reproduces the SU2 ranking and the rig's
   flat-vs-curved result, the evaluation drops to under an hour and a much larger or free-form search
   becomes reasonable. If not, drop it.

Staging: V1.1 pair (curved and flat) is the baseline loop → G0, G1 → lighter sealed rigid baseline
(thinner walls, the mass model says where) → G3 → ML campaign in 10–20 dimensions with multi-fidelity
and printed checkpoints → free-form or field-surrogate stage only if the LBM tier passed.

ML content: full. This is the outcome where simulation-driven ML has a trustworthy evaluator.

Caveat: mass, not shape, is the dominant effort lever, and a rigid fan starts about 9× heavier than
the store fan. The gain available from shape must be measured at G1 before it is assumed.

### Outcome 2 — stick-and-leaf or hybrid

Simulation:

1. Strip/beam model for sticks and leaf (mass, stiffness, length, stick count, leaf span), calibrated
   on the first prototypes.
2. Rigid taut-leaf whole-fan run only for the shape lever: stick meridian curvature (5–8 parameters),
   and for the rigid inner blades of a hybrid.
3. No full membrane FSI.

Staging: the baseline is unavoidable here because no validated simulator exists; build several
hand-designed variants (about an hour each plus stick prints) → G0, G2 → physical-in-the-loop BO over
3–6 parameters with the strip model as prior, 20–40 builds → for a hybrid, a small simulation campaign
on the meridian and inner blades with G3 applied to that part.

ML content: modest and honest — Bayesian optimization over physical experiments with a calibrated
physics prior. It is a legitimate ML method, but it is not the GPU-surrogate programme described in
`docs/V2_plan.md`. If that programme is a goal in its own right, the hybrid (C) or thin-shell (D)
routes are where it fits, and that should be weighed openly against B's likely better wind per gram.

---

## 8. Open questions and gaps in this report

- The incompressible SU2 path is confirmed to exist, not to be fast or stable for this case.
- FluidX3D's behaviour on thin moving plates and its force noise were reasoned, not tested.
- Trial counts of the published experimental optimizations were not retrieved.
- The hand-fan thesis was read at abstract level only; its quantitative results would sharpen the
  stiffness targets for E.
- All cost figures in §2.2 and §6 are estimates; the first real evaluation of each path should replace
  them.
- The real hand stroke (amplitude, frequency, wrist-versus-forearm) is unmeasured; several conclusions
  about resonance and tip speed depend on it.
