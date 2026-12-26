# Free ways to simulate a bending fan: a survey (2026-12-24)

**This is a research report. It decides nothing.** Whether bending is added to the simulation is row S16
of [ADR-0015](../../adr/0015-simulation.md), which is **Open**. Rows S12 (3D only; 2D only as a labelled
solver check), S13 (rigid swing about one axis), S15 (the rigid simulation is not used to judge seams),
S19 (explore only, until printed fans confirm the simulation) and S23 (ordinary processors; a
graphics-card solver only if it passes the same checks) are **Decided** and are treated as fixed here.
Any route below that needs a new solver or a new way of moving the mesh would need its own ADR and its
own known-answer tests (`CLAUDE.md` §5.5, §7.2). Cloth and film are non-printed materials (Tier 3,
`CLAUDE.md` §1.1); this report says how they could be simulated, not whether the fan should have them.

**How to read the evidence labels.**

- *Source* = a document says it. The source is numbered in the list at the end.
- *Read in the SU2 code* = read in the SU2 v8.0.1 source tree on this machine
  (`~/su2-local/v8.0.1-mpi/src/`). **Read, not run.** No simulation was run for this report.
- *Inference* = the author's own reasoning or arithmetic. Not checked on a part or in a run.
- *Not verified* = looked for and not confirmed. All of these are collected in section 9.

**Words used.**

- *FSI* (fluid-structure interaction): the air bends the part, and the bent part changes the air flow.
  Both are solved together.
- *Partitioned coupling*: a flow solver and a structure solver run in turn and swap data (force one way,
  displacement the other). *Explicit* (or loose) = one swap per time step. *Implicit* (or strong) = they
  repeat the swap inside each time step until they agree.
- *Added mass*: to accelerate a body in a fluid you must also accelerate some fluid. That fluid acts like
  extra mass on the body. When this extra mass is as large as the body's own mass, explicit coupling
  goes unstable. This is the *added-mass instability*.
- *IQN-ILS*: a method that speeds up and steadies implicit coupling ("interface quasi-Newton"). It is the
  standard cure for the added-mass problem in partitioned FSI.
- *Mesh deformation*: the flow solver's mesh is stretched to follow a boundary that moves or bends.
- *Immersed boundary*: the flow mesh is a fixed grid of boxes. The body is a separate set of points that
  moves through the grid. No mesh has to follow the body.
- *Lattice Boltzmann (LBM)*: another way to compute flow on a fixed grid. It runs fast on graphics cards.
- *Vortex-lattice / panel method*: a cheap flow method that assumes the air follows the surface smoothly
  and leaves only at the trailing edge.
- *Shell / membrane / beam element*: structure elements made for thin parts. A shell resists bending. A
  membrane (cloth) only resists stretching. A beam is a thin bar.
- *EI*: bending stiffness of a beam (material stiffness E times a shape factor I).
- *Reynolds number (Re)*: speed times size divided by the air's viscosity. Ours is of order 10⁴ to 10⁵.

---

## Summary

1. **No free tool was found that is known to do our whole problem on a laptop**: a thin shell or cloth,
   in 3D, swung through ±65°, at Re 10⁴–10⁵, with strong two-way coupling. Each tool does part of it.
   *(Inference from sections 1–4.)*
2. **SU2's own FSI is not a fit.** In v8.0.1 it has no shell, membrane or beam elements. Forced motion
   and FSI together stop with an error. Rigid mesh rotation and mesh deformation do not add up in the
   code. *(Read in the SU2 code; section 1.)*
3. **The preCICE route (OpenFOAM + CalculiX or MBDyn) is the mature free FSI route.** It has the right
   coupling methods for added mass. It runs on Linux, so on Colab or in a container on the Mac. Its weak
   point for us is mesh motion through a large rotation. A published free-software study of a flexible
   flapping wing reports exactly that weakness. *(Sources [10]–[19]; section 2.)*
4. **Prescribed bending needs no FSI solver and stays in SU2.** The shape is given to the flow solver as a
   function of time. SU2 v8.0.1 has the calls for it in its Python wrapper. The wrapper is not built on
   this machine. *(Read in the SU2 code; section 5.)*
5. **For stiff ribs in air, the literature says bending is set mostly by the part's own inertia, not by
   the air.** That is the case where prescribed bending is a fair model. A rough beam estimate for our
   rib agrees. **For light cloth this does not hold**: the air load sets the shape.
   *(Sources [33], [34], [14]; inference in section 5.4.)*
6. **Whether flexibility helps depends on the conditions.** Reported gains run from a few percent to
   100–200 %. Too much flexibility is reported to hurt. Most experiments are in water with a stream
   flowing past. **No published aerodynamic study of a hand fan was found.** *(Section 7.)*
7. **Recommendation (section 8):** first, prescribed bending in SU2, with the amount of bend taken from a
   measured strip. Second, preCICE with OpenFOAM, as a true FSI check on a single strip. Third, an
   immersed-boundary code, only if the first two fail, and not on the laptop.

---

## 1. SU2's own FSI (question 1)

### 1.1 What SU2 v8 has

| Piece | What it is | Evidence |
|---|---|---|
| Native structure solver | `SOLVER= ELASTICITY`, finite elements, small or large deformation (`GEOMETRIC_CONDITIONS= LARGE_DEFORMATIONS`, `MATERIAL_MODEL= NEO_HOOKEAN`) | Source [1], [2]; bundled case `TestCases/fea_fsi/dyn_fsi/` |
| Element kinds | Triangle, quadrilateral, tetrahedron, pyramid, prism, hexahedron. **No shell, membrane or beam element** | Read in the SU2 code: `CFEASolver.hpp`, `GetElemKindAndNumNodes` |
| Native coupling | Two zones (flow + structure) under `SOLVER= MULTIPHYSICS`. Repeated swaps inside a time step ("block Gauss-Seidel"), with a fixed or Aitken relaxation factor. No quasi-Newton method | Source [1]; read in the SU2 code: `config_template.cfg` (`BGS_RELAXATION`), bundled cases |
| Mesh following the structure | `DEFORM_MESH= YES` with `MARKER_DEFORM_MESH`. The mesh is treated as a soft elastic solid and solved each step | Source [1], [3] |
| Python-wrapper FSI | SU2 driven from Python, with an outside structure solver. The official tutorial uses a **linear, modal** structure model (from a Nastran file), Aitken relaxation, compressible flow | Source [3] |
| pyBeam | A separate nonlinear **beam** solver meant to couple with SU2. Its page calls it "Beta, version 0.1". Beams only | Source [4] |
| Rigid-body "aeroelastic" mode | `SURFACE_MOVEMENT= AEROELASTIC`: a 2D aerofoil section on pitch and plunge springs ("typical section"). Not a bending structure | Read in the SU2 code: `config_template.cfg` |
| preCICE adapter | Exists, but for **SU2 7.5.1** and the **compressible** solver. See section 2 | Source [12] |

### 1.2 The closest official tutorials and bundled cases

| Case | What it is | How close to ours |
|---|---|---|
| Tutorial "Static FSI" (written for v7.0.2) [1] | A slender cantilever in a channel. **Incompressible** flow. Nonlinear structure. Steady, 2D | Same flow solver family as ours. Steady and 2D, so no added-mass test |
| Tutorial "Dynamic FSI with the Python wrapper" (v7.1.0) [3] | An aerofoil on pitch and plunge springs, flutter. Compressible. Linear modal structure | Wrong structure model for a bending strip |
| Tutorials "Non-linear Elasticity", "Linear Dynamics" [2] | The structure solver alone | Useful to learn the solver |
| Bundled `TestCases/fea_fsi/dyn_fsi/` | 2D unsteady, compressible flow, Neo-Hookean solid of density 50 against fluid density 1, relaxation 0.5, 10 swaps per step | The only bundled unsteady native FSI. Heavy solid, so little added-mass stress |
| Bundled `TestCases/py_wrapper/deforming_bump_in_channel/` | A wall whose shape is **prescribed** from Python each time step | The model for section 5 |
| Bundled `TestCases/py_wrapper/flatPlate_rigidMotion/` | A plate moved as a rigid body by prescribing its surface displacement, with mesh deformation | The model for section 5 |

No bundled case and no official tutorial was found that couples the **unsteady incompressible** solver to
a structure. *(Read in the SU2 code: no `INC_NAVIER_STOKES` in any config under `fea_fsi/`, `py_wrapper/`
or `disc_adj_fsi/`.)*

### 1.3 Limits that matter for a fan

1. **Thin parts.** With solid elements only, a 1.5 mm rib or a 0.05 mm film must be meshed through its
   thickness. Low-order solid elements are known to be too stiff in bending unless there are many of them.
   *(Inference. The project has met this already: `docs/backlog.md` §3 notes the project's own kept 3D solver is
   too stiff in bending.)* A 2017 SU2 developer talk listed higher-order elements and "robust mesh deformation" as
   still to do [5]. *(Source [5], as reported by a search summary; the slides were not read.)*
2. **Forced motion plus FSI is refused.** The mesh solver stops with the message "Forced motions are not
   compatible with FSI simulations." when a surface has a prescribed motion and receives FSI
   displacements. *(Read in the SU2 code: `CMeshSolver.cpp`, `SetBoundaryDisplacements`.)*
3. **Added mass.** The native coupling offers fixed and Aitken relaxation only. The preCICE documentation
   recommends quasi-Newton methods over Aitken for strong interaction [9]. A light film in air is a
   strong-interaction case (section 2.3). *(Sources as cited; the conclusion is inference.)*
4. **Large displacement can blow up the structure solve.** The official nonlinear tutorial says so for a
   cantilever under a large load [2]. *(Source [2], via a search summary.)*

### 1.4 Can the fluid mesh both rotate rigidly through 65° and deform?

**Not by switching both options on. Possibly by doing all the motion through the deformation solver.**

- `GRID_MOVEMENT= RIGID_MOTION` moves every mesh node by the rotation each time step.
- `DEFORM_MESH= YES` then sets every node to *its stored starting position plus the computed
  displacement*. The starting positions are saved once, at set-up. So the deformation step overwrites
  the rotation instead of adding to it. *(Read in the SU2 code: `CMeshSolver::UpdateGridCoord` uses
  `GetMesh_Coord` + displacement; `CSinglezoneDriver` calls `SetGrid_Movement` and then
  `SetMesh_Deformation`. **Read, not run.** A one-step test would settle it.)*
- The mesh velocity under `DEFORM_MESH` is taken from the change in displacement between time steps, not
  from the rotation formula. *(Read in the SU2 code: `CMeshSolver::ComputeGridVelocity`.)*
- The way round it is in section 5.2: give the rotation **and** the bend as surface displacements, on the
  blade and on the outer boundary, and let the deformation solver move the whole mesh.
- One user thread on combined rotation and FSI for rotor blades says such work is usually done with
  overlapping ("overset") meshes, which SU2 does not have. *(Source [6], via a search summary; the thread
  itself returned an access error.)*

---

## 2. preCICE-coupled routes (question 2)

preCICE is a free library that couples separate solvers. Each solver needs an "adapter".

### 2.1 What exists

| Item | State | Evidence |
|---|---|---|
| Fluid solvers in the standard flap tutorial | OpenFOAM (`pimpleFoam`), SU2, Nutils | Source [7] (page updated 2026-07-14) |
| Solid solvers in the same tutorial | CalculiX, deal.II, FEniCS, Nutils, solids4foam, DUNE (experimental), OpenFOAM's own (quick tests only) | Source [7] |
| **Perpendicular flap** tutorial | 2D channel, elastic flap fixed to the floor. Fluid density 1, solid density 3000. The page says that with solid density lowered to 1 it converges only with implicit coupling and an acceleration such as IQN-ILS | Source [7] |
| **Turek-Hron FSI3** tutorial | An elastic bar behind a cylinder, 2D, laminar. "The most challenging case in terms of added mass." OpenFOAM or Nutils with deal.II (nonlinear) or Nutils. "Might take a few hours." 21k to 46k cells, 25 processes by default | Source [8] |
| Coupling schemes | Explicit or implicit, serial or parallel. "You should always use an acceleration for implicit coupling" | Source [9a] |
| Acceleration | Constant relaxation; Aitken ("generally not recommended" with parallel coupling); **IQN-ILS** and IQN-IMVJ ("good choices for strong interactions") | Source [9] |
| SU2 adapter | "Currently works for SU2 version 7.5.1". Built on the Python wrapper. "Designed for the compressible solver", unsteady, single zone. Page updated 2026-07-10 | Source [12] |
| CalculiX adapter | Latest supported CalculiX is 2.20; works with preCICE v3. Nonlinear geometry (`NLGEOM`) supported. Tested elements are solid ones (C3D4, C3D8, C3D8I, C3D10, C3D20). Shells are mentioned only for quasi-2D cases | Sources [10], [11] |
| MBDyn adapter | MBDyn is a free multibody code with beam and shell elements. Coupled to preCICE by Politecnico di Milano | Source [13] |

### 2.2 The closest published use

- **A flexible flapping wing with free software only** (Caccia, Guerrero and Masarati, *Meccanica*,
  2024/2025): OpenFOAM + preCICE + MBDyn. It reproduces a water-tunnel experiment on a wing that bends
  along its span while heaving (Heathcote et al., source [22]). The abstract reports "appreciable
  agreement" on wing motion and "challenges in dealing with large displacements". The group's slides say
  mesh deformation is "limited and critical for highly flexible wings". *(Source [13], abstract and
  search summary; the full text could not be opened.)*
- **A 2019 TU Delft master's thesis** built an OpenFOAM + preCICE set-up for flexible flapping wings. Its
  abstract is reported to say that for high mass ratios the inertial force dominates and the wing
  deflection is "rather independent of the flow". *(Source [14], via a search summary; the page timed
  out.)*

### 2.3 Added mass, and what addresses it

- Partitioned schemes "may be unstable, or require multiple sub-iterations per time-step, when the
  density of the structure is similar to or lighter than that of the fluid". A standard (Dirichlet-Neumann)
  explicit scheme is shown to be unstable however small the time step once the added mass is too large.
  *(Source [15], which cites the standard references: Causin, Gerbeau and Nobile 2005; Förster, Wall and
  Ramm 2007. Those two were not read.)*
- What addresses it: implicit coupling with IQN-ILS or IQN-IMVJ [9]; in research codes, special
  "added-mass partitioned" schemes [15]; or avoiding partitioning (monolithic or immersed-boundary
  codes, section 3).
- **Where our parts sit** *(inference, rough)*: the air that moves with a plate of width *c* is about
  ρ·π·c/4 per unit area. For c = 0.2 m that is about 0.19 kg/m². A 1.5 mm PLA rib is about 1.9 kg/m², ten
  times more: mild. A thin film or light cloth is about 0.05–0.1 kg/m², less than the air it moves:
  **strong added mass**. So the rib and flexible-tip case (b) is the easy one for partitioned FSI and the
  cloth case (a) is the hard one.

### 2.4 Availability

| Where | State | Evidence |
|---|---|---|
| preCICE on macOS arm64 | Homebrew formula with Apple-silicon builds | Source [16] |
| OpenFOAM on macOS arm64 | No official native build. OpenFOAM.org (v14, July 2026) says to use a Linux virtual machine (Multipass). A third-party native app and a third-party arm64 Docker image exist | Source [17] |
| CalculiX + adapter on macOS arm64 | **Not verified.** The preCICE installation page says to use a container when a solver does not run natively on macOS | Source [16] |
| Colab (Ubuntu) | preCICE publishes Ubuntu packages [16]. **Not verified** that the full chain installs in a Colab session. Colab sessions are temporary, so the install repeats each session | Inference |
| GPU | None of these solvers uses the A100. Colab's GPU does not help this route | Inference |

### 2.5 The catch for a 65° swing

The preCICE OpenFOAM adapter passes displacements of the wet surface to OpenFOAM, which deforms its mesh.
A swing of ±65° is then a huge "displacement". Body-fitted mesh deformation tends to fail (cells turn
inside out) long before that. *(Inference, supported by the remark in [13].)* Ways round it, none
verified for this combination: rotate the whole fluid mesh as a solid body and deform on top; use an
overset mesh (the solids4foam project has a flexible overset tutorial [18]); or express the motion in
the rotating frame. **This is the first thing a spike must test.**

---

## 3. Immersed-boundary and lattice-Boltzmann codes (question 3)

These avoid the mesh-motion problem: the grid is fixed and the body moves through it. They also avoid
the added-mass instability in many formulations. The price: the grid must be fine everywhere the thin
body goes, and thin boundary layers at Re 10⁴–10⁵ are not followed by a fitted mesh. *(Inference.)*

| Code | What it offers | Thin flexible bodies | GPU | Cost and set-up | Evidence |
|---|---|---|---|---|---|
| **IBAMR** | 3D immersed boundary with adaptive refinement, MPI. Finite-element structures through libMesh | Yes in principle (the classic use of the method: fibres, membranes, valves, swimmers). No flapping-plate example was confirmed from its pages | Not mentioned | Free. Many dependencies (SAMRAI, PETSc, libMesh, hypre); an install script `autoibamr` covers Linux and macOS. Expect days to build and learn. Run cost at our Re: **not verified**, likely far above the laptop | Source [19] |
| **IB2d** | Teaching code, MATLAB and Python, 75+ examples, GPL-3 | Yes, springs and beams, **2D only** | No | Easy. But 2D: usable only as a labelled solver check (ADR-0015 S12) | Source [20] |
| **LIFE** | Lattice Boltzmann + immersed boundary + co-rotational beam elements, "slender structures", OpenMP, GPL-3 | Yes, flexible flaps and filaments. Dimension not stated on its page (**not verified**; the beam formulation suggests 2D) | No | Small C++ code, 19 commits | Source [21] |
| **FluidX3D** | Very fast lattice Boltzmann on any GPU. Moving and rotating **rigid** geometry is re-drawn on the grid. Forces on solid boundaries can be computed. v3.9 (2026-11-15) | **No flexible-body FSI is described.** Only particles with an immersed boundary | Yes (its purpose) | "Free for non-commercial use". "Limited support" for macOS. A deforming shape would need custom code: **not verified** | Source [23a] |
| **SPHinXsys** | Particle method (SPH), multi-physics, Apache-2.0. FSI benchmarks include a flexible beam behind a cylinder. A 2026 preprint adds thin-shell interaction | Yes (shells), recent | A GPU back-end (SYCL) is described in 2026 papers, "recent and maturing" | Free. Air at low speed is a hard case for SPH (**inference**) | Source [24] |
| **WaterLily.jl** | Immersed-boundary flow solver in Julia, CPU and GPU, moving bodies | A 2026 preprint couples it to rod-like soft bodies. No membrane or shell coupling was found | Yes | Free, small. Re 10⁴–10⁵ in 3D needs a large grid | Source [25] |
| **OpenFOAM overset + solids4foam** | Overlapping meshes carry large rotation; solids4foam adds a structure solver | A flexible overset tutorial exists (a deformable ring) | No | Free. solids4foam v2.0 supports OpenFOAM up to v2012 / 9 | Source [18] |
| **Palabos, waLBerla** | General lattice-Boltzmann frameworks | **Not verified**: no thin flapping-membrane example was found for either | waLBerla has GPU support (**not verified here**) | — | Section 9 |
| Leads not followed | "IB-Flows", an open multi-GPU immersed-boundary FSI code (arXiv 2609.19130); "Immersed-boundary FSI of membranes and shells" (arXiv 2308.06494); "Immersa.jl" (arXiv 2612.15431) | Titles suggest a fit | — | **Only the titles were seen** | Section 9 |

**Reading of this table** *(inference)*: for a 3D thin membrane at our Reynolds number, the only mature
free code built for the job is IBAMR, and it is a cluster-class tool. The fast GPU code (FluidX3D) does
not do flexible bodies. The codes that are easy to set up are 2D.

---

## 4. Cheap reduced-order options (question 4)

| Code | What it is | Structure coupling | Evidence |
|---|---|---|---|
| **SHARPy** (Imperial College) | Unsteady vortex-lattice flow + a large-deflection beam, coupled in time | Yes, beams. Its own documentation says the beam model limits it to "slender structures, such as high aspect ratio wings" | Source [26] |
| **FLOWUnsteady** (BYU) | Vortex-particle flow for rotors and wings | None built in. A separate research paper couples it to a FEniCS structure | Source [27] |
| **Ptera Software** | Unsteady vortex-lattice for flapping wings, Python | None. Its authors list aeroelastic effects as future work | Source [28] |
| DUST (Politecnico di Milano) | Mid-fidelity panel/particle code | **Not verified** | Section 9 |

**Validity for a hand fan: poor.** These methods assume the flow is attached and leaves the surface only
at the trailing edge. One source states that such a tool does not capture "viscous effects, flow
separation at the leading-edge, and extreme situations with strong wing-wake interactions" [29].
Extensions that shed vorticity from the leading edge exist, and are reported to suffer numerical
instability from wing-wake interaction in hover [29]. A hand fan is the extreme case: the blade moves
almost square-on to itself, the flow separates from every edge, there is no stream to carry the wake
away, and the span is short. This project's own solver check used a plate oscillating square-on in still
fluid (ADR-0015 S17) because that is the right family of flow. *(The verdict is inference from the
stated limits; no source was found that tests a vortex-lattice code on a square-on oscillating plate.)*

**Verdict:** not recommended as a source of wind or effort numbers. Their beam models could still be
borrowed for the structure side of a prescribed-bending calculation. *(Inference.)*

---

## 5. The middle path: prescribed bending (question 5)

The flow solver is told the shape at every time step. The amount of bend comes from a beam calculation
or from a measurement. Nothing is solved two ways.

### 5.1 What SU2 v8.0.1 offers

| Mechanism | What it does | Use for us | Evidence |
|---|---|---|---|
| `GRID_MOVEMENT= RIGID_MOTION` | Whole mesh rotates or pitches by formula | Today's rigid runs | ADR-0015 S13; read in the SU2 code |
| `SURFACE_MOVEMENT= DEFORMING` + `MARKER_MOVING` | A surface translates, plunges, pitches or rotates **as a rigid shape**; the mesh deforms round it | Rigid motion only. No bending | Read in the SU2 code: `CMeshSolver::Surface_Pitching` and its siblings |
| Python wrapper: `SetMarkerCustomDisplacement(marker, vertex, (dx,dy,dz))` | Any displacement, per surface node, per time step. Needs `DEFORM_MESH= YES` and the marker in `MARKER_DEFORM_MESH` | **This is the tool for prescribed bending** | Read in the SU2 code: `CDriverBase.hpp`; bundled cases `deforming_bump_in_channel`, `flatPlate_rigidMotion` |
| Python wrapper: `SetMarkerCustomMeshVelocity`, `SetRotationRate`, `SetTranslationRate` | Set wall or frame velocities | Not needed for the first spike | Read in the SU2 code: `CDriverBase.hpp`, `CDriver.hpp` |
| Remeshing per phase | Build a new mesh for each instant | SU2 has no step that carries an unsteady solution from one mesh to a different one (**not verified**). Not recommended | Inference |

**The Python wrapper is not built on this machine.** The build option `enable-pywrapper` is off by
default and no `pysu2` library is in either install folder. *(Read on this machine: `meson_options.txt`,
`install-mpi/`, `install-omp/`.)* The build needs SWIG and mpi4py and the flag
`-Denable-pywrapper=true` [12].

### 5.2 How rotation and bending could be combined

From section 1.4, rigid rotation and `DEFORM_MESH` do not add. A way that follows from the code
*(inference; **not run**)*:

1. Leave `GRID_MOVEMENT` off.
2. Each time step, from Python, set the displacement of every node on the **blade** to
   (rotation by the swing angle) + (bend), and of every node on the **outer sphere** to the rotation
   alone.
3. The deformation solver then moves the interior. A pure rotation of all boundaries is an exact
   solution of the mesh's linear-elastic equations when the mesh stiffness is uniform
   (`DEFORM_STIFFNESS_TYPE= CONSTANT_STIFFNESS`), because a rotation is a linear function of position.
   So the mesh should turn as a rigid block, and only the small bending part should strain it.
4. **The built-in check:** run a rigid blade this way and compare with the same blade under
   `RIGID_MOTION`. The forces must agree. If they do not, the route is dead or needs fixing. The plate
   test of ADR-0015 S17 can be repeated the same way.

Risks *(inference)*: the mesh velocity is a finite difference of displacements, not the exact formula;
the unsteady incompressible solver with a deforming mesh has no bundled test (section 1.2); a mesh
solve is added to every time step; restart files must carry the mesh displacement.

### 5.3 A cheaper first look: frozen bent shapes

Mesh a blade that is already bent by a fixed amount and swing it as a rigid body, exactly as today. It
is wrong in one respect: the real bend reverses each stroke. It still bounds the size of the effect at
no set-up cost, one half-stroke at a time. *(Inference.)*

### 5.4 Where the amount of bend comes from

- **Stiff parts in air bend mostly under their own inertia.** Daniel and Combes (2002) compared bending
  from a wing's own mass and stiffness with bending from fluid pressure, and found fluid pressure plays
  "a relatively minor role" for many cases, nearly all of them wings in air [33]. Combes and Daniel then
  flapped real hawkmoth wings in air and in helium (one seventh the density) and saw only slight changes
  in bending [34]. *(Sources [33], [34], via search summaries of the abstracts.)* A blog critique says
  the 2002 paper may overstate the ratio because it assumed a uniform pressure. *(Source [33].)*
- **A rough estimate for our rib** *(inference; E is assumed, not measured)*: PLA strip 1.5 × 10 × 200 mm,
  E taken as 3.5 GPa, density 1240 kg/m³. EI ≈ 0.0098 N·m². First bending frequency as a cantilever
  ≈ 10 Hz. Swing ±65° at 3 Hz gives a peak angular acceleration of about 400 rad/s². The strip's own
  inertia then bends the tip by about **22 mm** (30 mm if E is 2.5 GPa). The peak air load on a 30 mm
  wide strip of cloth carried by one rib is of the same order as the rib's inertial load near the tip,
  but peaks at mid-stroke, while inertia peaks at the ends. So: centimetres of bend, inertia and air
  load comparable once cloth is attached. This matches the brief and the note in `docs/backlog.md` §2
  (inertial bending well above air bending for the V1 blade). It does **not** contradict ADR-0015's
  argument row for S16, which is about the much thicker V1 blades.
- **The driving frequency is about 0.3 of the bare rib's own frequency.** Studies of flapping wings in
  air report best efficiency at 0.33–0.5 of the natural frequency (section 7). Cloth mass and air load
  lower the natural frequency, so the real ratio is higher than 0.3. *(Inference; needs the pluck test
  of section 8.)*
- **Cloth is different.** A light, slack cloth has almost no inertia and almost no bending stiffness.
  Under any real air load it takes up its slack. Its bellied shape is then set by how much spare cloth
  there is between ribs, not by stiffness. What is unknown is **when** in the stroke it flips. That
  timing needs a video. *(Inference.)*
- **One-way loop.** The pressure history from a rigid run can load a beam or shell model (with inertia)
  to give the bend history; that bend is then prescribed in a second run. This is the "bend check"
  already listed in `docs/backlog.md` §2. If the second run's pressures differ little from the first,
  one pass is enough. *(Inference.)*

### 5.5 What the flapping-wing literature does

- **Measured shape, prescribed in the flow solver.** Du and Sun (2010) solved the flow round hoverfly
  wings whose motion and deformation (camber and twist) were taken from high-speed measurements, on a
  deforming mesh, and compared with a rigid flat wing: somewhat more lift and about 5 % less power. They
  note the effect is modest because the wing works at a high angle (about 50°) in separated flow [31].
- Young et al. (2009, *Science*) did the same for a locust and removed camber and twist in turn; the
  full measured shape needed the least power [32]. *(Via search summaries.)*
- Reviews note that most flow studies of insect wings use simplified or assumed shapes because the real
  deformation is hard to measure [31].
- Fully coupled studies exist too (for example Dai, Luo and Doyle 2012, an elastic low-aspect-ratio
  plate in hovering motion, with an in-house immersed-boundary code [30]).

---

## 6. Experiments that could serve as known-answer checks (question 6)

**No published experiment was found of a flexible plate swung through a large angle about an axis in
still air.** The closest cases:

| Case | Fluid, Re | Motion | Quantities reported | Where the data is | Fit to a fan |
|---|---|---|---|---|---|
| **Turek and Hron FSI1–3** (2006) [8] | 2D laminar channel, Re 20–200 | Elastic bar behind a cylinder, self-excited | Tip displacement, lift, drag, frequency | The paper's tables; preCICE tutorial plots the tip | A computed benchmark, **not an experiment**. 2D. A coupling check only (S12: labelled solver check) |
| **Heathcote, Wang and Gursul 2008** [22] | Water, Re 10,000–30,000 | Rectangular wing heaving at the root; three spanwise stiffnesses | Thrust, lift, power, efficiency; tip amplitude and phase; flow fields | Figures in the paper (*J. Fluids Struct.* 24). No data download verified. Reproduced by Gordnier et al. and by the free-software study [13] | **Best match for a rib/tip model:** spanwise bending, driven at the root, our Re. But in water, heave not rotation, with a stream |
| **Heathcote and Gursul 2007** [22a] | Water, Re 9,000–27,000 | Chordwise-flexible aerofoil heaving | Thrust coefficient, efficiency against Strouhal number | Figures (*AIAA J.* 45) | Chordwise flex; 2D-like |
| **Quinn, Lauder and Smits 2014** [35] | Water | Panels 195 × 150 mm, EI from 6.9×10⁻⁵ to 0.32 N·m², heaved at the leading edge | Shape (video), flow fields, time-averaged and phase-averaged forces, efficiency | Paper (*J. Fluid Mech.* 738), with a table of panels | Simple geometry, wide stiffness range. Water, with a stream |
| **Dewey et al. 2013** [36] | Water | Flexible panels pitched at the leading edge | Thrust, power, efficiency, scaling laws | Paper (*J. Fluid Mech.* 732) | Pitching about an edge is close to a swing. Water, with a stream |
| **Paraz, Schouveiler and Eloy 2016** [37] | Water | Flexible plate, heaved leading edge | Plate response and thrust against amplitude and frequency; a model | Paper (*Phys. Fluids* 28), open copy on HAL | Resonance check |
| **Shinde and Arakeri 2014** [38] | **Still water** (no stream) | Pitching aerofoil with a flexible flap | Jet velocity fields; thrust from the mean flow; stiffness range for an orderly jet | Paper (*J. Fluid Mech.* 757) | **Closest flow to a fan: no stream, a jet is made.** Mostly 2D-like, water |
| **Zhao, Huang, Deng and Sane 2010** [39] | Mineral oil, Re ≈ 2,000 | Flapping (revolving) wing 100 mm long; EI from 4.4×10⁻⁶ to 8.2×10⁻⁴ N·m² | Lift and drag against angle of attack, −9° to 90° | Paper (*J. R. Soc. Interface* 7), open access | **Closest motion:** rotation about a root axis, includes 90° (square-on). Low Re |
| **FSI-PfS-1a** (De Nayer, Kalmbach, Breuer et al. 2014) [40] | Water, Re 30,400, turbulent | Rubber plate behind a cylinder | Phase-averaged deflections and flow fields | On request from the Hamburg group; ERCOFTAC database entry UFR 2-13 (open download **not verified**) | Our Re, real data. Self-excited, not driven |
| **Gomes and Lienhart 2013** [41] | Laminar and turbulent | Thin steel sheet behind a cylinder, self-excited | Motion and flow fields | Paper (*J. Fluid Mech.* 715). Download **not verified** | As above |
| **Combes and Daniel 2003** [34] | Air and helium | Real hawkmoth wings flapped at the root | Bending patterns | Paper (*J. Exp. Biol.*) | Checks the claim "inertia sets the bend in air" |
| Piezoelectric fans (Kimber and Garimella, and others) [42] | Still air | Thin cantilever vibrating at resonance, 60–113 Hz | Pressure-flow curves, flow fields, thrust | Papers; Purdue open repository | A flexible fan in still air, but small and fast (Re in the hundreds for the flow-field studies) |

**The cheapest known answer is the project's own**: one printed strip, clamped and swung, filmed side-on
at high frame rate. It gives tip lag against stroke angle directly, at our real conditions.
*(Inference. `CLAUDE.md` §7.4 asks for the prediction to be written first.)*

---

## 7. Does flexibility help? (question 7)

| Study | Conditions | Finding | Size of effect |
|---|---|---|---|
| Heathcote and Gursul 2007 [22a] | Water, Re 9,000–27,000, heaving, chordwise flexible | "A degree of flexibility was found to increase both thrust coefficient and propulsive efficiency" | Numbers **not verified** (abstract only) |
| Heathcote, Wang and Gursul 2008 [22] | Water, Re 10,000–30,000, heaving, spanwise flexible | Above Strouhal 0.2, some flexibility gives "a small increase in thrust coefficient, and a small decrease in power-input requirement". "A far greater degree of spanwise flexibility … was found to be detrimental" | "Small"; exact percentages **not verified** |
| Dewey et al. 2013 [36] | Water, pitching panels | Flexible panels amplify thrust and efficiency | Thrust of order 100–200 % more, efficiency of order 100 % more, than rigid |
| Quinn, Lauder and Smits 2014 [35] | Water, heaving panels | Thrust rises with frequency, with "localized boosts near resonant frequencies"; these are local peaks in efficiency | Not a single number |
| Paraz et al. 2016 [37] | Water, heaving plate | For a given thrust and speed, the best case is driven at a resonance | — |
| Kang, Aono, Cesnik and Shyy 2011 [43] | Computed; chordwise, spanwise and isotropic flexibility | Largest force when flapping near resonance; best efficiency at about half the natural frequency | — |
| Studies in air cited by [35] | Air, heavy wing relative to the fluid | Best efficiency at 33–50 % of the natural frequency, put down to the wing's inertia | — |
| Zhao et al. 2010 [39] | Oil, Re ≈ 2,000, flapping wing | At low to medium angles, more flexible means **less** force, with lift-to-drag about constant. Above about 50°, flexible wings make more lift than rigid. At 90° a very flexible wing still makes lift (coefficient near 0.7) with less drag than a rigid plate | Force falls steadily with flexibility at low angles |
| Du and Sun 2010 [31] | Computed, hoverfly, measured deformation | Deforming wing: somewhat more lift, about 5 % less power than rigid flat | Modest, because the flow is already separated |
| Young et al. 2009 [32] | Computed, locust, measured deformation | Removing camber and twist costs power | Size **not verified** |
| Shinde and Arakeri 2014 [38] | **Still water**, pitching foil with flexible flap | A flap of moderate stiffness gives a steady, orderly jet. A rigid foil (or too stiff a flap) gives a jet that wanders. Too soft a flap gives a spread-out jet | Qualitative: a coherent jet or not |

**What this adds up to** *(inference)*:

- Flexibility can help a lot when a rigid plate is a poor thrust-maker to begin with (a pitching panel in
  a stream), and a little when the rigid case is already good. Past an optimum it hurts.
- The optimum is tied to resonance: near it for most force, at a third to a half of it for efficiency in
  air.
- The result closest to a fan is Shinde and Arakeri's: with no stream, the right flexibility turns a
  wandering jet into a steady forward one. That is "wind forward" in this project's sense. It is one
  study, in water, on a different shape.
- A fan swings almost square-on. Zhao et al. is the only study found that goes to 90°, and there the
  flexible wing trades drag for some lift. For a fan that is: less effort, and some force turned from
  across the blade towards along it. The size for a fan is unknown.
- **None of this is a fan.** These are leads for what to measure, not numbers to design to.

**Hand fans specifically.** Three searches (hand fan, folding fan, uchiwa, punkah, hand-held fan;
aerodynamics, flow, measurement) found **no published study of the aerodynamics of a hand-waved fan**,
flexible or rigid. The only hand-fan paper found measures the airflow of small battery fans for
breathless patients [44], which is a different thing.

---

## 8. Recommendation

At most three routes, in order. Each statement is marked **[source n]**, **[code]** (read in the SU2
code, not run) or **[inference]**. All effort and run-time figures are **[inference]**: nothing was
installed or run.

**Plain statement first:** for the cloth case (a), no free tool was found that can be trusted on a
laptop without first proving itself on a simpler case. **[inference]** For the flexible-tip case (b),
prescribed bending in SU2 looks practical. **[inference]**

### Route 1 — Prescribed bending in SU2 (no FSI solver)

| | |
|---|---|
| Why first | It keeps the solver that ADR-0015 already checks. **[inference]** Stiff parts in air bend mostly by their own inertia, so the bend can be computed or filmed without the flow. **[sources 33, 34, 14]** The flapping-wing literature does this with measured shapes. **[sources 31, 32]** SU2 v8.0.1 has the calls. **[code]** |
| First spike | One strip, 1.5 × 10 × 200 mm, swung ±65° at 3 Hz, alone in the 1.2 m sphere. (a) Rebuild SU2 with the Python wrapper. (b) Run the **rigid** strip two ways, `RIGID_MOTION` and all-boundary displacement (section 5.2), and compare forces: this is the go/no-go. (c) Add a first-bending-mode shape whose tip lags by the measured amount. (d) Compare push and power with the rigid strip. A zero-set-up first look is a frozen bent strip (section 5.3). A single strip is a method test only: ADR-0015 S10 says a blade alone does not judge a design. |
| Set-up effort | 3–5 days: wrapper build 0.5–1, driver script 1–2, rigid-equivalence and plate re-check 1–2. **[inference]** |
| Run time | About 1–1.5 hours per case on the laptop for a mesh like today's (today's 35 minutes plus a mesh solve every time step). **[inference]** |
| What could kill it | The mesh does not turn cleanly through 65° under the deformation solver. **[inference]** The rigid-equivalence check fails (mesh velocity by finite difference; unsteady incompressible solver on a deforming mesh has no bundled test). **[code]** The wrapper does not build on arm64 with the local MPI. **[inference]** For cloth: the flip timing cannot be measured well enough, and the result is sensitive to it. **[inference]** |
| Measured inputs | Rib bending stiffness EI (weight on the tip, measure the sag; the "tip-deflection strips" already named in ADR-0015). Rib mass per length. First natural frequency and damping (pluck it, film it), with and without cloth. Tip lag against stroke angle from a side-on high-frame-rate video of a swung strip. For cloth: mass per area, spare length between ribs, and video of when the belly flips. The real stroke (ADR-0015 S14, still open). |
| Limits | It cannot predict the bend, only use it. It says nothing about flutter or any motion nobody filmed. **[inference]** |

### Route 2 — True FSI with preCICE: OpenFOAM + CalculiX (or MBDyn for shells)

| | |
|---|---|
| Why second | It is the mature free FSI chain, with tutorials for exactly the flap benchmarks **[sources 7, 8]** and with the coupling methods that handle added mass. **[source 9]** A free-software flapping-wing study has been published with it. **[source 13]** It is the only practical way found to **predict** a bend rather than assume it. **[inference]** It cannot use this project's SU2: the adapter is for SU2 7.5.1 and the compressible solver. **[source 12]** So it brings a second flow solver, which needs its own ADR and its own known-answer checks. **[inference from `CLAUDE.md` §5.5, §7.2]** |
| First spike | (a) Run the perpendicular-flap tutorial as shipped, then with solid density 1, to see explicit coupling fail and IQN-ILS work, as its page says. **[source 7]** (b) The single strip in still air, swung ±65°, with shell or solid elements and geometric nonlinearity. Compare its tip lag with the filmed strip. |
| Set-up effort | 1–2 days for (a) on Colab or in a Linux container. **[inference]** 2–3 weeks for (b), most of it on mesh motion. **[inference]** |
| Run time | Implicit coupling repeats the flow solve several times per time step, typically 5–15. **[inference]** So expect roughly 5–15 times a rigid OpenFOAM run of the same mesh: for a mesh like today's, many hours to a day or more on 5 cores. **[inference]** The Turek-Hron tutorial, at 21k–46k cells in 2D, "might take a few hours". **[source 8]** Colab's GPU does not help. **[inference]** |
| What could kill it | Mesh motion through ±65°: the published flapping study found mesh deformation "limited and critical". **[source 13]** Convergence for a film lighter than the air it moves. **[inference; sources 9, 15]** Shell elements through the CalculiX adapter are not confirmed. **[source 11]** No native macOS arm64 path for the whole chain. **[sources 16, 17]** The cost per case rules it out for any optimisation loop. **[inference]** |
| Measured inputs | As route 1, plus elastic modulus and density of the rib material as printed, and for cloth its stretch stiffness. The filmed strip is the check, not an input. |
| Best use | A one-off referee: does prescribed bending (route 1) give the same forces as true FSI on one strip? **[inference]** |

### Route 3 — An immersed-boundary code (IBAMR), only if routes 1 and 2 fail

| | |
|---|---|
| Why third | A fixed grid removes the mesh-motion problem that threatens routes 1 and 2, and the method was built for thin flexible bodies. **[source 19; inference]** |
| First spike | Build with `autoibamr`. Run a shipped flexible-structure example. Then a single strip swung in still fluid at a **reduced** Reynolds number, to learn the cost. |
| Set-up effort | 1–2 weeks to build and learn; more to add the strip. **[inference]** |
| Run time | Unknown. A thin body at Re 10⁴–10⁵ on a grid with no fitted boundary layer needs very fine cells. Expect it to exceed the laptop. **[inference]** No GPU version was found. **[source 19]** |
| What could kill it | Cost. Accuracy of forces at our Reynolds number without a fitted mesh. Yet another solver to validate. **[inference]** |
| Measured inputs | As route 2. |

### Not recommended

- **SU2's native FSI**: no thin elements; forced motion and FSI refused; relaxation-only coupling.
  **[code; sources 1, 3]**
- **Vortex-lattice and panel codes** as a source of wind or effort numbers: the flow is separated.
  **[source 29; inference]**
- **FluidX3D** for flexible bodies: not offered. **[source 23a]** It remains a candidate for *rigid* or
  *prescribed-shape* runs on a GPU, under ADR-0015 S23's condition that it passes the same checks.
  **[inference]**
- **2D codes (IB2d, LIFE)** for design data: ADR-0015 S12. They could serve as labelled coupling checks.

### What to measure whatever route is taken

A swung strip filmed side-on, a weight-on-tip stiffness test and a pluck test cost an evening and feed
every route. They also answer S16's own question, how much the part bends, before any solver is touched.
**[inference]**

---

## 9. Not verified

| Item | Why |
|---|---|
| That `RIGID_MOTION` and `DEFORM_MESH` fail to add in practice | Read in the code, not run |
| That the all-boundary-displacement trick of section 5.2 works, and that the wrapper builds on arm64 | Not tried |
| SU2 user thread on rotation plus FSI [6] | Page returned an access error; search summary only |
| Sanchez 2017 developer slides [5] and the "blow up" remark in the nonlinear tutorial [2] | Search summaries only |
| Full text of the free-software flapping-wing paper [13]; its run times and mesh sizes | Publisher page unavailable; abstract and search summary only |
| TU Delft thesis [14] | Page timed out; search summary only |
| Causin et al. 2005 and Förster et al. 2007 on added mass | Cited through [15]; not read |
| Exact thrust and efficiency percentages in Heathcote et al. [22], [22a]; force numbers in Shinde and Arakeri [38]; efficiency numbers in Young et al. [32] | Abstracts only |
| Abstracts of Daniel and Combes [33], Combes and Daniel [34], Dai et al. [30], Paraz et al. [37] | Search summaries of the abstracts |
| CalculiX and its adapter on macOS arm64; the whole preCICE chain on Colab; shell elements through the CalculiX adapter | Not found in the documentation read |
| Open download of the FSI-PfS-1a and Gomes-Lienhart data | Not confirmed |
| IBAMR: licence, any GPU support, a flapping-plate example, run cost | Not on the pages read |
| LIFE: whether 2D or 3D | Not stated on its page |
| Palabos, waLBerla, DUST | No relevant page found |
| IB-Flows, Immersa.jl, arXiv 2308.06494 | Titles seen only |
| Whether SU2 can carry an unsteady solution between different meshes | Not checked |
| Any published aerodynamic study of a hand-waved fan | Searched three ways; none found. Absence of evidence only |
| All set-up times and run times in section 8 | The author's estimates |
| The rib estimate in section 5.4 | Uses an assumed elastic modulus; not measured |
| Colab's processor count and session limits | Not looked up |

---

## Sources

Dates are the page's own date or version where it shows one. "Read 2026-12-24" applies to all.

**SU2**

- [1] SU2 tutorial "Static Fluid-Structure Interaction (FSI)", written for v7.0.2.
  <https://su2code.github.io/tutorials/Static_FSI/>. Incompressible flow, nonlinear cantilever, block
  Gauss-Seidel coupling with fixed relaxation 0.8, `MARKER_DEFORM_MESH`.
- [2] SU2 tutorials index and "Non-linear Elasticity". <https://su2code.github.io/tutorials/home>,
  <https://su2code.github.io/tutorials/Nonlinear_Elasticity>. Lists the structural and FSI tutorials.
- [3] SU2 tutorial "Dynamic FSI with the Python wrapper", written for v7.1.0.
  <https://su2code.github.io/tutorials/Dynamic_FSI_Python>. Pitch-plunge aerofoil, linear modal
  structure, Aitken relaxation, "linear structures of arbitrary complexity".
- [4] pyBeam repository. <https://github.com/pyBeam/pyBeam>. "A nonlinear beam finite element solver";
  beta, version 0.1.
- [5] R. Sanchez, SU2 developers' meeting slides (2017).
  <https://su2code.github.io/documents/su2_dev_sanchez.pdf>. Via search summary. Also: Sanchez et al.,
  "Towards a fluid-structure interaction solver for problems with large deformations within the
  open-source SU2 suite" (2016), <https://spiral.imperial.ac.uk/handle/10044/1/28633>.
- [6] CFD Online, SU2 forum, "Rotorcraft FSI simulation in SU2".
  <https://www.cfd-online.com/Forums/su2/246990-rotorcraft-fsi-simulation-su2-print.html>. Via search
  summary.
- SU2 v8.0.1 source on this machine, `~/su2-local/v8.0.1-mpi/src/`: `config_template.cfg`;
  `Common/include/option_structure.hpp` (movement kinds); `SU2_CFD/src/solvers/CMeshSolver.cpp`
  (`DeformMesh`, `UpdateGridCoord`, `ComputeGridVelocity`, `SetBoundaryDisplacements`);
  `SU2_CFD/src/iteration/CIteration.cpp` (`SetGrid_Movement`, `SetMesh_Deformation`);
  `SU2_CFD/src/drivers/CSinglezoneDriver.cpp`; `SU2_CFD/include/drivers/CDriverBase.hpp`
  (`SetMarkerCustomDisplacement`); `SU2_CFD/include/solvers/CFEASolver.hpp` (element kinds);
  `meson_options.txt`; `TestCases/fea_fsi/`, `TestCases/py_wrapper/`. The same template online:
  <https://raw.githubusercontent.com/su2code/SU2/v8.0.1/config_template.cfg>.

**preCICE and its solvers**

- [7] preCICE tutorial "Perpendicular flap", updated 2026-07-14.
  <https://precice.org/tutorials/perpendicular-flap/>.
- [8] preCICE tutorial "Turek-Hron FSI3". <https://precice.org/tutorials/turek-hron-fsi3/>. The benchmark
  itself: S. Turek and J. Hron, "Proposal for numerical benchmarking of fluid-structure interaction
  between an elastic object and laminar incompressible flow" (2006).
- [9] preCICE documentation, "Acceleration configuration".
  <https://precice.org/docs/configuration/basics/acceleration/>.
- [9a] preCICE documentation, "Coupling scheme configuration".
  <https://precice.org/docs/configuration/basics/coupling/>.
- [10] preCICE CalculiX adapter. <https://precice.org/docs/adapters/calculix/>. CalculiX 2.20; preCICE v3
  since adapter v2.20.1.
- [11] preCICE CalculiX adapter, configuration page. <https://precice.org/adapter-calculix-config>.
  Tested element types; `NLGEOM`.
- [12] preCICE SU2 adapter, updated 2026-07-10. <https://precice.org/docs/adapters/su2/>. Also
  <https://precice.org/adapter-su2-get> (build flags).
- [13] C. Caccia, J. Guerrero, P. Masarati, "Coupled fluid-structure simulation of a flapping wing using
  free multibody dynamics software", *Meccanica* (2024). <https://link.springer.com/article/10.1007/s11012-024-01798-y>;
  repository copy <https://re.public.polimi.it/handle/11311/1265293>. MBDyn-preCICE adapter paper:
  <https://re.public.polimi.it/bitstream/11311/1177597/1/CACCC01-21.pdf>.
- [14] "Fluid Structure Interaction Modelling of Flapping Wings", master's thesis, TU Delft (2019).
  <https://repository.tudelft.nl/record/uuid:70beddde-e870-4c62-9a2f-8758b4e49123>.
- [15] J. W. Banks, W. D. Henshaw, D. W. Schwendeman, "A stable partitioned FSI algorithm for
  incompressible flow and structural shells" (2013). <https://arxiv.org/pdf/1308.5913>.
- [16] preCICE installation overview and Homebrew formula. <https://precice.org/installation-overview.html>,
  <https://formulae.brew.sh/formula/precice>.
- [17] OpenFOAM on macOS. OpenFOAM.org download page (v14, 2026-07-14) <https://openfoam.org/download/macos>;
  third-party native app <https://github.com/gerlero/openfoam-app>; third-party arm64 Docker
  <https://www.github.com/gerlero/openfoam-docker-arm>.
- [18] solids4foam, "flexibleOversetCylinder" tutorial.
  <https://solids4foam.github.io/tutorials/more-tutorials/fluid-solid-interaction/flexibleOversetCylinder.html>.

**Immersed-boundary, lattice-Boltzmann and particle codes**

- [19] IBAMR. <https://github.com/IBAMR/IBAMR>, <https://ibamr.github.io/about>,
  <https://ibamr.github.io/building>, <https://github.com/IBAMR/autoibamr>.
- [20] IB2d. <https://github.com/nickabattista/IB2d>. 2D, MATLAB and Python, GPL-3.0; latest news item
  February 2025.
- [21] LIFE. <https://www.github.com/joconnor22/LIFE>. Lattice Boltzmann, immersed boundary, co-rotational
  finite elements for slender structures; OpenMP; GPL-3.0.
- [23a] FluidX3D. <https://github.com/ProjectPhysX/FluidX3D>. v3.9, 2026-11-15. "Free for non-commercial
  use."
- [24] SPHinXsys. Library paper <https://arxiv.org/pdf/2010.12375>; shell interactions preprint (2026)
  <https://arxiv.org/pdf/2602.19429>; GPU back-end <https://arxiv.org/abs/2603.11868v2>.
- [25] WaterLily.jl. <https://arxiv.org/pdf/2407.16032>; soft-body coupling preprint
  <https://arxiv.org/pdf/2612.14937>.

**Reduced-order codes**

- [26] SHARPy. <https://imperialcollegelondon.github.io/sharpy>; software paper
  <https://joss.theoj.org/papers/10.21105/joss.01885.pdf>.
- [27] FLOWUnsteady. <https://flow.byu.edu/FLOWUnsteady>, <https://www.github.com/byuflowlab/FLOWUnsteady>;
  external aeroelastic coupling <https://arxiv.org/pdf/2609.05243>.
- [28] Ptera Software. <https://pypi.org/project/PteraSoftware>.
- [29] On the limits of vortex-lattice methods for flapping wings: "Modified unsteady vortex-lattice
  method to study flapping wings in hover flight" and related, as summarised from
  <https://mdpi.com/2226-4310/4/2/22> and <https://arxiv.org/pdf/2104.09991.pdf>.

**Experiments and physics**

- [22] S. Heathcote, Z. Wang, I. Gursul, "Effect of spanwise flexibility on flapping wing propulsion",
  *J. Fluids Struct.* 24 (2008) 183–199.
  <https://researchportal.bath.ac.uk/en/publications/effect-of-spanwise-flexibility-on-flapping-wing-propulsion/>.
- [22a] S. Heathcote, I. Gursul, "Flexible flapping airfoil propulsion at low Reynolds numbers",
  *AIAA J.* 45 (2007) 1066–1079.
  <https://researchportal.bath.ac.uk/en/publications/flexible-flapping-airfoil-propulsion-at-low-reynolds-numbers/>.
- [30] H. Dai, H. Luo, J. F. Doyle, "Dynamic pitching of an elastic rectangular wing in hovering motion",
  *J. Fluid Mech.* (2012), doi 10.1017/jfm.2011.543 (volume not confirmed).
  <https://resolve.cambridge.org/core/journals/journal-of-fluid-mechanics/article/dynamic-pitching-of-an-elastic-rectangular-wing-in-hovering-motion/CD7A85E85B96163E1C7E5BE98EF0690B>.
- [31] G. Du, M. Sun, "Effects of wing deformation on aerodynamic forces in hovering hoverflies",
  *J. Exp. Biol.* 213 (2010) 2273.
  <https://cob.silverchair.com/jeb/article/213/13/2273/34074/Effects-of-wing-deformation-on-aerodynamic-forces>.
  Review remark on simplified wings: <https://pmc.ncbi.nlm.nih.gov/articles/PMC11253209>.
- [32] J. Young et al., "Details of insect wing design and deformation enhance aerodynamic function and
  flight efficiency", *Science* 325 (2009) 1549. <https://www.biology.ox.ac.uk/node/1030556>.
- [33] T. L. Daniel, S. A. Combes, "Flexible wings and fins: bending by inertial or fluid-dynamic
  forces?", *Integr. Comp. Biol.* 42 (2002) 1044. <https://faculty.washington.edu/danielt/flexwingsfins.pdf>.
  Critique: <https://naturesflyers.blogspot.com/2013/12/read-daniel-combes-2002-icb.html>.
- [34] S. A. Combes, T. L. Daniel, "Into thin air: contributions of aerodynamic and inertial-elastic
  forces to wing bending in the hawkmoth *Manduca sexta*", *J. Exp. Biol.* (2003).
  <https://faculty.washington.edu/danielt/thinair.pdf>.
- [35] D. B. Quinn, G. V. Lauder, A. J. Smits, "Scaling the propulsive performance of heaving flexible
  panels", *J. Fluid Mech.* 738 (2014) 250–267.
  <https://sites.harvard.edu/glauder/files/2022/03/Quinn_Lauder_Smits_2014.pdf>. Abstract, introduction
  and methods read.
- [36] P. A. Dewey et al., "Scaling laws for the thrust production of flexible pitching panels",
  *J. Fluid Mech.* 732 (2013) 29–46.
  <https://collaborate.princeton.edu/en/publications/scaling-laws-for-the-thrust-production-of-flexible-pitching-panel/>.
- [37] F. Paraz, L. Schouveiler, C. Eloy, "Thrust generation by a heaving flexible foil: resonance,
  nonlinearities, and optimality", *Phys. Fluids* 28 (2016) 011903.
  <https://hal.archives-ouvertes.fr/hal-01283543>.
- [38] S. Y. Shinde, J. H. Arakeri, "Flexibility in flapping foil suppresses meandering of induced jet in
  absence of free stream", *J. Fluid Mech.* 757 (2014) 231–250. <https://eprints.iisc.ac.in/50369/>;
  short version <https://arxiv.org/pdf/1010.3577>.
- [39] L. Zhao, Q. Huang, X. Deng, S. P. Sane, "Aerodynamic effects of flexibility in flapping wings",
  *J. R. Soc. Interface* 7 (2010) 485–497. <https://pmc.ncbi.nlm.nih.gov/articles/PMC2842791>. Read.
- [40] FSI-PfS-1a benchmark. <https://www.hsu-hh.de/pfs/fsi-pfs-1a>; paper
  <https://hal.archives-ouvertes.fr/hal-01018342/file/denayer_FSI-PfS-1a_postprint_CF_2014.pdf>.
- [41] J. P. Gomes, H. Lienhart, "Fluid-structure interaction-induced oscillation of flexible structures
  in laminar and turbulent flows", *J. Fluid Mech.* 715 (2013).
  <https://resolve.cambridge.org/core/journals/journal-of-fluid-mechanics/article/fluidstructure-interactioninduced-oscillation-of-flexible-structures-in-laminar-and-turbulent-flows/357047A888CFCE941CA8B1BC9036BB59>.
- [42] Piezoelectric fans: M. Kimber et al., "Pressure and flow rate performance of piezoelectric fans",
  <https://docs.lib.purdue.edu/nanopub/477>; flow fields in still air,
  <https://doi.org/10.3390/app11209510>.
- [43] C.-K. Kang, H. Aono, C. E. S. Cesnik, W. Shyy, "Effects of flexibility on the aerodynamic
  performance of flapping wings", *J. Fluid Mech.* 689 (2011).
  <https://www.cambridge.org/core/product/7B10C57238DA072E2B3CB939361B460C>. Abstract read.
- [44] "Hand-held fans: physical properties and perceptions of patients with COPD", *J. Pain Symptom
  Manage.* (2021). <https://www.jpsmjournal.com/article/S0885-3924(21)00424-3/fulltext>.

**Project documents compared against** (`CLAUDE.md` §7.7): `docs/adr/0015-simulation.md` rows S10, S12,
S13, S14, S15, S16, S17, S19, S23; `docs/backlog.md` §2 (the bend check); `CLAUDE.md` §1.1, §5.5, §7.2,
§7.4, §7.5.
