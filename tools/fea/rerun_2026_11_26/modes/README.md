# Rotor modal / Campbell re-run, CycloDrone-M2, CAD v21.3 (audit C07, H22)

26 Nov 2026. This replaces the withdrawn "10.2 % vibration margin". This file was first written as a preparation note
during the pause; that note is kept, updated, as Appendix A.

**Status.**
- The model is a new Python finite-element code. CalculiX is not installed on this laptop, and installing it needs the
  user's approval.
- A CalculiX cross-check deck is prepared in `ccx/` but has not been run.
- No hardware exists. Every value below is a model prediction with the stated assumptions.
- No existing file was changed. All new files are in this folder.

## 1. Result

**The target, every mode at least 10 % from every excitation 1P-4P in 2485-2505 rpm, is not met.** It fails in every
bearing + frame stiffness case (4.1, 7.5, 15, 30 N/µm and the audit's frame seats), for both tube shear moduli
(5 and 9 GPa) and in both models (A: pitch locked, as in the brief; B: rod-linked pitch, screening). This shows the
margin is not achieved in the model. It does not prove resonance on the rotor: the frequencies near the excitations
move by about as much as the uncertainty of the unmeasured stiffnesses.

### 1.1 Model A (blade pitch locked; the brief's model): frequency at 2495 rpm, Hz, CFRP tube shear modulus 5 / 9 GPa

Frequencies are as seen by the frame (stationary frame). The ND 2 mode is in the rotating frame. The margin is the
worst over 2485-2505 rpm against the nearest order. **Bold** = below 10 %.

| Mode | 4.1 N/µm | 7.5 N/µm | 15 N/µm | 30 N/µm | Audit frame seats | Nearest order: worst margin, G 5 / 9 GPa |
|---|---|---|---|---|---|---|
| T01 torsion against the locked pulley (drive) | 38.6 / 46.9 | 38.7 / 46.9 | 38.7 / 46.9 | 38.7 / 46.9 | 38.7 / 46.9 | 1P: **6.6** / 12.3 (all cases) |
| WB1 1st backward whirl | 64.3 / 66.6 | 67.4 / 69.9 | 69.4 / 72.1 | 70.4 / 73.1 | 66.1 / 68.5 | 2P: 11.6-22.3, ok in all cases |
| WF1 1st forward whirl (shaft bending) | 80.2* / 83.7 | 85.3 / 89.6 | 88.8 / 93.7 | 90.8 / 96.0 | 82.7 / 86.6 | 2P: **3.1 / 0.3**; **2.2 / 7.3**; **6.4** / 12.2; **8.7** / 15.0; **0.1 / 3.7** |
| A01 axial / umbrella (ND 0) | 107.4 | 107.4 | 107.4 | 107.4 | 107.4 | 3P: 13.6, ok |
| WB2 2nd backward whirl | 112.5 / 114.0 | 114.7 / 116.8 | 116.4 / 119.0 | 117.5 / 120.4 | 113.2 / 114.9 | 3P: **9.4 / 8.2**; **7.7 / 6.0**; **6.3 / 4.2**; **5.4 / 3.1**; **8.9 / 7.5** |
| T02 2nd torsion (ND 0, cage) | 118.2 / 130.4 | 118.2 / 130.4 | 118.2 / 130.4 | 118.2 / 130.4 | 118.2 / 130.4 | 3P: **4.9 / 4.1** (all cases) |
| D21 ND 2 (rotating frame) | 158.6 / 158.8 | same | same | same | same | 2P / 6P only: 90 / 36, ok |
| WB3 3rd backward whirl (cage) | 177.7 / 193.6 | 177.7 / 193.6 | 177.7 / 193.6 | 177.7 / 193.6 | 177.7 / 193.6 | 4P: **6.2** / 15.8 |
| WF2 2nd forward whirl (cage) | 179.7* / 180.1 | 180.0 / 180.4 | 180.2 / 180.7 | 180.4 / 180.8 | 179.8 / 180.1 | 4P: **7.8-8.4** (all cases) |

\* At 4.1 N/µm and G 5 GPa, the 1st forward whirl and the drive torsion share the same rotating-frame frequency. They
form a mixed pair: 38.6 / 38.7 Hz torsion, 80.2 / 80.3 Hz whirl. Both parts are counted.

Full tables, including every mode up to 200 Hz with its separation from each order: `results/summary.md`.

Excitations in the band:
- 1P 41.42-41.75 Hz, 2P 82.83-83.50, 3P 124.25-125.25, 4P 165.67-167.00 Hz.
- 10 % clearance means a mode must not lie in 37.3-45.9, 74.5-91.9, 111.8-137.8 or 149.1-183.7 Hz.
- These four bands cover about half (87 Hz) of the range up to 184 Hz.

### 1.2 Model B (screening: blade pitch held by the rods, eccentric on the axis)

This is the rotor of model A with the blade pitch free in the bushings and held only by the rods. Each rod is a
pin-ended QI CFRP strip running to a stationary eccentric pin. With the eccentric put on the axis the model stays
time-invariant. At 2495 rpm the rod carries 24.0 N compression, from the blades' centrifugal pitching moment.

Frequencies in Hz at 2495 rpm, G 5 / 9 GPa; worst margin, % vs order:

| Mode | 4.1 N/µm | 7.5 N/µm | 15 N/µm | 30 N/µm | Audit seats | Worst margin |
|---|---|---|---|---|---|---|
| WB1 backward whirl, coupled with the blade pitch | 34.2 / 39.1 | 37.3 / 42.9 | 39.4 / 45.5 | 40.5 / 46.9 | 35.9 / 41.1 | 1P: 17.1 / **5.3**; **9.7 / 2.4**; **4.7 / 8.7**; **2.0** / 12.1; 13.1 / **0.4** |
| T01 drive torsion (pulley locked) | 37.2 / 45.5 | same | same | same | same | 1P: 10.1 / **8.9** |
| WF1 forward whirl | 77.6 / 80.8 | 81.8 / 85.7 | 84.7 / 89.1 | 86.3 / 91.0 | 79.6 / 83.2 | 2P: **6.4 / 2.5**; **1.3 / 2.7**; **1.5 / 6.8**; **3.4 / 9.1**; **4.0 / 0.0** |
| WB2 | 96.3 / 99.3 | 96.4 / 99.7 | 96.5 / 100.0 | 96.5 / 100.1 | 96.3 / 99.4 | 15.2-19.5, ok |
| T02 / A01 | 103.3 / 110.8; 107.4 / 107.1 | same | same | same | same | 3P: 10.8-16.8, ok |
| WB3 / T03 cage (G 5) | 158.9 / 159.5 | 160.6 / 159.5 | 162.0 / 159.5 | 162.7 / 159.5 | 159.5 / 159.5 | 4P: **1.7-4.0** |
| WF2 cage | 178.2 / 179.2 | 178.3 / 179.4 | 178.4 / 179.5 | 178.5 / 179.6 | 178.2 / 179.2 | 4P: **6.9-7.7** |

- The rod coupling moves the first backward whirl from 64-73 Hz (model A) down to 34-47 Hz. That puts it on 1P, where
  backward excitation needs support anisotropy or the stationary linkage.
- The forward whirl stays on 2P.
- The audit's periodic (Floquet) linkage model also found a new low whirl, 49-55 Hz with v21.1 inputs (tier c). Model B
  is an e → 0 screening version of that effect, not a substitute.

### 1.3 Run-up crossings 0-2756 rpm (model A)

A run-up from rest must pass many crossings below the band. That is normal; the questions are the dwell speeds and
what lies just outside the band. Crossings at or above 1900 rpm (model A), in rpm:

| Case (G 5 GPa) | Crossings |
|---|---|
| 4.1 N/µm | WB1-2P 1999, A01-3P 2112, WB2-3P 2274, T01-1P 2343, T02-3P 2362, **WF1-2P 2404**, WB3-4P 2615 |
| 7.5 N/µm | WB1-2P 2086, A01-3P 2112, WB2-3P 2312, T01-1P 2343, T02-3P 2362, **WF1-2P 2562**, WB3-4P 2615 |
| 15 N/µm | A01-3P 2112, WB1-2P 2141, WB2-3P 2342, T01-1P 2343, T02-3P 2362, WB3-4P 2615, WF1-2P 2674 |
| 30 N/µm | A01-3P 2112, WB1-2P 2170, T01-1P 2343, WB2-3P 2361, T02-3P 2362, WB3-4P 2615, WF1-2P 2735 |
| Audit frame seats | WB1-2P 2048, A01-3P 2112, WB2-3P 2286, T01-1P 2343, T02-3P 2362, **WF1-2P 2481**, WB3-4P 2615 |

| Case (G 9 GPa) | Crossings |
|---|---|
| 4.1 N/µm | T01-4P 1948, WB1-2P 2064, A01-3P 2113, WB2-3P 2300, **WF1-2P 2513**, T02-3P 2610 |
| 7.5 N/µm | T01-4P 1948, A01-3P 2113, WB1-2P 2156, WB2-3P 2349, T02-3P 2610, WF1-2P 2696 |
| 15 N/µm | T01-4P 1948, A01-3P 2113, WB1-2P 2214, WB2-3P 2389, T02-3P 2610 |
| 30 N/µm | T01-4P 1948, A01-3P 2113, WB1-2P 2243, WB2-3P 2414, T02-3P 2610 |
| Audit frame seats | T01-4P 1948, A01-3P 2113, WB1-2P 2117, WB2-3P 2316, WF1-2P 2602, T02-3P 2610 |

- The first forward whirl crosses 2P within 0-80 rpm of the band in the soft-support cases: 2404, 2481 and 2513 rpm.
- In the other cases that crossing lies between the band and 2735 rpm.
- **The proposed 2750 rpm proof run (H22) adds crossings beyond the normal run-up to 2495 rpm:**
  - WF1-2P in 6 of the 10 cases (2513-2735 rpm);
  - WB3-4P at 2615 rpm (G 5 GPa);
  - T02-3P at 2610 rpm (G 9 GPa).

  Do not run it until a tap test has located these modes.
- Every crossing per case, including those below 1900 rpm: `results/summary.md`.

### 1.4 Frame mode, in context

The frame is not in the rotor model: the supports are massless springs, so coupled rotor-frame modes are not computed.
Its first mode from the audit is 183.7 Hz: the project's v21 frame model with the built 4.5 x 2.5 struts (A05-006).
- 183.7 Hz is exactly **10.0 %** above 4P at 2505 rpm (167.0 Hz). The audit's shell model gives 179-199 Hz (**7.2** to
  19.2 %).
- With single-bolt (pinned) mounts the audit finds 138.2 Hz: 16.6 % below 4P and 10.3 % above 3P.
- The rotor's own cage modes sit beside the frame mode and inside the 4P band: WF2 at 179.7-181.3 Hz and, at
  G 5 GPa, WB3 at 177.7 Hz.
  A coupled rotor-frame mode near 4P is therefore likely. Only a tap test of the assembled module (BT-5b) can settle
  it.
- `tools/fea/frame_model.py` is the v16 frame (two 3-arm plates, 199 g rotor lump) and does not describe v21.x. It was
  not run; it also writes into `tools/fea/runs/`.

### 1.5 Against the old 10.2 % and the audit's 3.0-11.2 %

| Source | Model | Whirls near 2P at about 2480 rpm, 7.5 / 15 / 30 N/µm | Worst 2P separation, 7.5 / 15 / 30 N/µm |
|---|---|---|---|
| Report (withdrawn) | CalculiX with the Coriolis sign error (E1), Ø2 pins, wrong masses | "F" 92.0 Hz (does not exist) | 10.2 % (invalid) |
| Audit tier b | exact Coriolis, Ø4 pins, CAD v21.1 masses, project sections (G 42.3 GPa, solid spider), blade 14.2 g | backward 86.1 / 90.5 / 93.0; forward 95.9 / 100.8 / 103.5 | 3.0 / 8.3 / 11.2 % |
| This re-run, project-like inputs (check K6) | as the audit's tier b, with the v21.3 masses | backward 87.8 / 92.7 / 95.4; forward 97.5 / 102.9 / 105.9 | 5.1 / 10.9 / 14.2 % |
| **This re-run, model A** | v21.3, 16.13 g blade, sandwich spider, G 5 / 9 GPa | backward 67.4-73.1; **forward 85.3-96.0** | **2.2 / 6.4 / 8.7 % (G 5); 7.3 / 12.2 / 15.0 % (G 9)**, set by the forward whirl |

Why the results differ:
1. **Solver.** The old roots violate the eigenvalue lower bound (E1). The audit's replica, and this code, use an exact
   Coriolis matrix that respects it (check K2).
2. **Same idealisation, same answer.** With the project's section assumptions this code reproduces the audit's tier b
   (check K6). The rest of the difference therefore comes from the inputs, not the solver.
3. **Tube shear modulus 42.3 → 5-9 GPa.** First whirl at rest 87.0 → 79.1 Hz (G 5), 82.8 Hz (G 9) at 7.5 N/µm. The
   20 x 1.25 mm CFRP shaft has significant transverse shear flexibility when its shear modulus is realistic.
4. **Spider modelled as a sandwich.** The skins carry the in-plane loads, the foam core the transverse shear. Against
   the solid-equivalent beam, the rest whirl drops 82.5 → 79.1 Hz (G 5), and spider modes (A01, WB2, T02, WB3, WF2)
   come down into 100-180 Hz.
5. **Heavier v21.3 rotor.** Blade 16.13 g, equal 27.5 mm pins, 2.0 mm rods: about -1 to -3 Hz.
6. **Larger gyroscopic split (17.9 Hz against about 9.8 Hz at 7.5 N/µm).** With the soft spiders the cage tilt carries
   more of the polar inertia. So in this model it is the **forward** whirl that sits on 2P, and the backward whirl is
   well below it, which is the reverse of the audit's tier b.

### 1.6 What change would fix it

There is no single change of support stiffness, tube shear modulus, blade mass or speed band that clears every mode.
The model has 8-9 modes between 37 and 200 Hz, and the four 10 % exclusion bands cover about half of that range.
Numbers from `fix_study.py` (model A, band 2485-2505 rpm) and `spider_sens.py`:

| Mode near an order | Needed | What gets there (model A) |
|---|---|---|
| WF1 forward whirl, 2P | ≥ 91.85 Hz (or ≤ 74.55) | **Tube shear modulus ≥ 15 GPa at 7.5 N/µm** (91.9 Hz, 10.1 %), or **G ≥ 9 GPa with seats ≥ 12 N/µm** (15 N/µm: 93.7 Hz, 12.2 %). At G 5 GPa even 60 / 120 N/µm only gives 91.8 / 92.3 Hz (10.0 / 10.6 %), so G 5 GPa would need practically rigid seats. The 14.5 g blade adds only +1 Hz |
| T02 cage torsion, 3P | ≥ 137.8 Hz (or ≤ 111.8) | G ≥ 15 GPa: 141.9 Hz (13.3 %). At the project's 42.3 GPa it moves onto 4P (167.2 Hz, 0.1 %) |
| WB2 2nd backward whirl, 3P | ≤ 111.8 or ≥ 137.8 Hz | **Not reached** with seats 4.1-120 N/µm or G 5-42 GPa (112.5-123.5 Hz). Spider core shear -30 % gives 110.2 Hz (11.3 %), but then WF2 lands on 4P (165.9 Hz) |
| WF2 cage whirl, 4P | ≥ 183.7 Hz (or ≤ 149.1) | **Not reached** by seats or G (179.7-181.3 Hz). Spider core shear +30 % gives 192.0 Hz (15.1 %), but WB2 moves onto 3P (127.3 Hz) and A01 near it (5.2 %); skin E +20 % gives 182.7 Hz (9.5 %) |
| T01 drive torsion, 1P | ≥ 45.9 Hz | G ≥ 9 GPa (46.9 Hz, 12.3 %). In any case this depends on the motor inertia and belt stiffness (section 6, item 5) |
| Speed band | - | Moving the band does not help: WF1 at 85.3 Hz clears 2P only at ≤ 2326 or ≥ 2815 rpm. The low-edge T/W needs ≥ 2467 rpm, and the watchdog is 2515 rpm |

What this means for the team:
- **Specify and measure the shaft tube's shear modulus.** In the model, about 15 GPa (with E kept at 110 GPa) clears
  WF1-2P and T02-3P, the strongest single lever found.
  - ±45° plies that raise G also lower E, so E and G must be specified together and the model re-run with the
    supplier's values.
  - A torsion and bending test of a tube sample would settle both.
- **The spider (cage) modes near 3P and 4P cannot be placed by analysis.** Within the ±30 % core-shear range alone,
  WB2 moves by about ±7 %, WF2 by -8 / +6 % and A01 by -12 / +10 %. WB3 depends on the tube shear modulus (177.7 Hz
  at 5 GPa, 191.6-193.6 Hz at 9 GPa).
  - They need a tap test of the built rotor (BT-5b), with a decision afterwards.
  - Or a deliberate spider redesign, re-analysed.
  - 3P excitation is weak when the blades are matched: with equal pins, its remaining source is the 5 mm stagger of
    the four rod planes.
- **Treat the 2485-2505 rpm band as unverified until BT-6** (run-up with order tracking, after the tap test). Expect
  responses at 2P (forward whirl), 3P and 4P (cage modes). Do not dwell between 2505 and 2750 rpm before then.

## 2. Method

**Solver.** CalculiX is not installed on this laptop (installing it needs the user's approval), so the model is a new
Python finite-element code (`rotor_fe.py`, `build_v21_3.py`). Nothing from the old `cage_netload.py` deck or from the
auditors' replica is reused.

- **Elements.** 3D Timoshenko frame elements:
  - shaft, spars, crank arms and crank pins;
  - spider arms and rim links as narrow sandwich strips: the skins carry membrane force and in-plane bending, the
    core carries transverse shear, and torsion comes from a closed-form shear-lag solution.
- **Rigid parts.** The spider hub (r ≤ 17), the pivot bosses (r ≤ 7), the hub-shaft-spider joints and the pin inside
  the crank are rigid.
- **Masses.** Every mass is a set of point masses on a rigid link to a structural node. A rigid part is a 6-point
  cloud with its exact mass, centre and inertia tensor. A beam segment is a cloud with its lumped mass and section
  inertia.
- **Rotating frame (CW rotor, as in the CAD, CFD and LOAD-1).** `M q'' + Om G q' + (K + Om^2 (Ksig + Klink + Ksoft)) q = 0`.
  - The Coriolis matrix G is assembled exactly from the point masses.
  - Ksoft is spin softening.
  - Klink is the second-order rigid-link term of the centrifugal potential.
  - Ksig is the beam geometric stiffness from a linear static centrifugal solve.
  - With isotropic bearing springs this system is time-invariant, also for the slightly asymmetric rotor (four rod
    planes).
  - The method is exact for point masses on rigid links: check K1 reproduces the classical overhung-disc solution to
    1e-13.
- **Eigen-solution.** 240-vector Ritz basis (real modes at 0 and 2756 rpm), then the full gyroscopic quadratic
  eigenproblem in that basis. It is checked against the unreduced model (check K3).
- **Classification.** Each mode is split into its nodal-diameter (ND) content over the four blades.
  - ND 1 components (whirl) get the frequency a stationary observer sees, f_s = |f_r ± f_rot|, with forward or
    backward from the rotation sense of the shaft or cage motion.
  - ND 0 components (torsion, axial, radial) keep f_r.
  - ND 2 components produce no hub force. Their rotating-frame frequency is reported, and only 2P and 6P blade loads
    can drive them.
  - Mixed modes near crossings keep both parts.
- **Margins.** |f - kP| / kP for k = 1-4, worst over 2485, 2490, 2495, 2500 and 2505 rpm (0 if the mode crosses
  inside the band). Every component with at least 10 % of a mode's motion counts.
- **Campbell sweep.** 117 speeds from 5 to 2756 rpm. Run-up crossings are interpolated between speeds.

**Two models.**
- **Model A, as in the brief.** The blade pitch is locked: the spar is rigid in the spider bushings (as in the project
  and audit models). The rods are represented by their crank-end mass share; the eccentric-end MR84ZZ is not rotor
  mass.
- **Model B, a screening case.** The blade pitch is free in the bushings and is held by each rod: a pin-ended axial
  member, QI CFRP 6 x 2.0 mm, E 50 GPa. The rods run to a stationary eccentric pin (dia 4 steel, fixed at its insert
  embedment, z -43).
  - The eccentric is placed on the rotor axis (e → 0, the mean four-bar configuration), so the system stays
    time-invariant.
  - The real 14 mm eccentricity makes the coupling periodic. The audit treated that with a Floquet analysis (tier c),
    which is not repeated here.

**Cases.**
- **Supports.** Bearing + frame in series, per bearing and direction: 4.1, 7.5, 15 and 30 N/µm.
- **Audit frame seats.** The audit's coupled frame-seat flexibility (r08 shell model: lower 4.1, upper 12.9 N/µm)
  with 60 N/µm bearings in series.
- **CFRP tube shear modulus.** 5 and 9 GPa, the audit A05-029 range. The project's 42.3 GPa (isotropic, ν 0.3) is run
  only as the old-model reference.
- **Primary blade.** 16.13 g, the expected build (V21_3_INPUTS.md).

## 3. Inputs and sources

Every value in the model is listed with its source in `build_v21_3.py` (`INPUTS`).

| Item | Value used | Source |
|---|---|---|
| Geometry: R, chord, span, pivot, crank, rod, e | 110, 70, 250 mm, 25 % c, 25, 115.08, 14 mm | `cad/v21_3/cyclorotor_v21_3.lsp` parameters |
| z-stack | spiders -7..0 / 258..265, blade 4..254, crank -19.5..-15, pins -42.5..-15, 684ZZ centres -25.5 - 5j, rod CG -24.7 - 5j, shaft 0..364, bearings 270.5 / 340.5, spacer 274..337, pulley 347..361 | LISP `c211:z`, `c211:zcart`, `c211:build-moving`; V21_3_INPUTS.md |
| Mean pitch (frozen) | 6.13 deg (range +45.71 / -27.13) | four-bar of `c211:blade-state`, e 14 mm, averaged over a revolution |
| Blade | **16.13 g**: skins 12.11 g on the NACA 0015 perimeter, core 3.34 g over the section, spar bond 0.36 g, end seals 0.32 g. Gives CG 15.64 mm aft of the pivot. Sensitivity: 14.50 g uniform CAD solid, CG 13.08 mm aft | audit A07-004 lay-up ledger; V21_3_INPUTS.md (primary 16.13 g); CSV Blade |
| Spar, plug, bushings, doubler | 8.065 / 0.6075 / 0.6475 / 0.305 g each | v21.3 CSV (bushings iglidur X 1440 kg/m3) |
| Crank | 3.344 g each: CSV 3.5025 g less the Ø4 pin hole that is not cut in the CAD solid | CSV; hole per sheet 05 / audit A07-006 |
| Crank pin | Ø4 × 27.5 steel, 2.7128 g, -42.5..-15.0, cantilever below the crank | V21_3_INPUTS.md |
| 684ZZ | 1.0 g each on its pin | CSV (LISP catalogue value) |
| Rod share at the crank pin | 1.383 g each (static share: 2.638 g × 60.324 / 115.08). Sensitivities: 1.03 g kinetic, 2.64 g full | V21_3_INPUTS.md rod mass, CG, Izz |
| Spiders | 9.53 g each, rasterised outline (hub R17, arms 6, bosses R7, rims 4, bores) | CSV, LISP `c211:spider` |
| Spider section | sandwich 0.5 / 6 / 0.5: skins E 50 GPa, core G 19 MPa, skin G = tube G bracket | BOM row 4; `cage_netload.py` (E); audit `r08_plate_shell.py` (Gc 19 MPa) |
| Hubs, spacer, pulley | 4.13 g × 2, 6.36 g, 12.45 g | CSV |
| Belt share on pulley | 1.6 g | ASSUMPTION of the project model (`final_checks_v21_1.py:354`) |
| 61804 rotating share | 7 g per bearing (0-9 g checked) | ASSUMPTION (inner ring from the bearing geometry, half the balls) |
| CFRP tubes | E 110 GPa, 1550 kg/m3; shear modulus **5 and 9 GPa** | `cage_netload.py` (E); audit A05-029 (G range); project's 42.3 GPa as reference only |
| Al / steel | 70 / 210 GPa | `cage_netload.py` |
| Rod (model B) | QI CFRP 6 × 2.0, E 50 GPa | V21_3_INPUTS.md; `fixes_2026_11_25.py` (QI 50 GPa) |
| Supports | 4.1, 7.5, 15, 30 N/µm per bearing and direction; audit frame seats + 60 N/µm bearings | brief; audit `r08_plate_shell.json`, r14 |
| Speeds | band 2485-2505 rpm (set-point 2495, watchdog 2515); Campbell to 2756 rpm | `cad/v21_2/CHANGES.md` fix 1; brief |

Rotating mass in the model: **242.6 g**. The v21.3 CSV rotating mass is 228.41 g. The difference, in g:
- +6.52 blade lay-up;
- -0.64 crank pin holes;
- -5.02 rod parts not at the crank pin;
- -2.20 MR84ZZ (eccentric end);
- +14.0 assumed bearing inner rings;
- +1.6 assumed belt share on the pulley.

## 4. Checks

| # | Check | Result |
|---|---|---|
| K1 | **Known rotor:** overhung disc on a cantilever (`test_known_rotor.py`). Solved in the rotating frame with this code, against the closed-form stationary-frame solution; 0-20 000 rpm, both spin senses, forward and backward | **pass**, max relative error 1.5e-13 |
| K2 | **Audit lower bound** (A05-001 / r02): every gyroscopic root lies in [sqrt(Om^2 + f_k^2) - Om, sqrt(Om^2 + f_k^2) + Om], f_k = k-th prestressed real mode; Coriolis matrix norm checked: G must not exceed 2 Om M | **pass** at all 117 speeds of all 20 Campbell runs (models A and B); max norm 0.9998 x 2 Om M (the old CalculiX matrix reached 2.05 x). Example, 7.5 N/µm, G 5 GPa, 2495 rpm: lowest real mode 39.38 Hz, bound 15.69 Hz, lowest root 38.66 Hz |
| K3 | **Reduced vs full model:** 240-vector Ritz basis against the unreduced gyroscopic problem (shift-invert on 8.5k states), 2495 rpm | **pass**: every root below 300 Hz agrees to 1.6e-5 (model A at 7.5 and 30 N/µm) and 3.2e-5 (model B). The full model also respects the bound (lowest root 38.661 Hz ≥ 15.687 Hz) |
| K4 | **Two discretisations:** element length 10 mm (2314 dof) vs 2.5 mm (8254 dof), with 5 mm (4264 dof) as baseline; 7.5 N/µm, G 5 GPa, 2495 rpm | **pass**: every mode below 200 Hz within 0.083 Hz (max relative difference 4.7e-4); the 5 mm results are within 0.03 Hz of 2.5 mm |
| K5 | **Independent hand estimate** (`hand_estimate.py`): 1D Timoshenko shaft on the two bearing springs, the rotor parts lumped along z with their mass and moments of inertia. Dunkerley (lower bound) and Rayleigh (static-deflection shape, upper bound) | First whirl at rest from the 3D model vs hand bounds, in Hz: **79.1 vs 76.8-79.7** (7.5 N/µm, G 5); 82.1 vs 79.8-82.9 (15, G 5); 83.7 vs 81.4-84.6 (30, G 5); 74.6 vs 72.5-75.2 (4.1, G 5); 82.8 vs 80.4-83.4 (7.5, G 9); 86.2 vs 83.8-87.0 (15, G 9); 88.1 vs 85.7-89.0 (30, G 9). All 8 cases inside the bounds. A rigid cage would give 97-137 Hz, so the sandwich spiders add almost no frame stiffness. Single-mode gyroscopic estimate at 2495 rpm: forward 84.7 Hz vs 85.3 (FE). The backward estimate (75.1 Hz) is 7.7 Hz above the FE value because of multi-mode coupling |
| K6 | **Replica of the audit:** the project's section assumptions (G 42.3 GPa, solid-equivalent spider, 14.5 g blade, no bearing rings) with the v21.3 masses, against the audit's tier b (exact Coriolis, Ø4 pins, CAD v21.1 masses) and tier c (Floquet linkage) | **agree within about 2 %**. Pitch locked at 2480 rpm, 7.5 / 15 / 30 N/µm: backward 87.8 / 92.7 / 95.4 (audit 86.1 / 90.5 / 93.0), forward 97.5 / 102.9 / 105.9 (audit 95.9 / 100.8 / 103.5), torsion 107.8 (108.2). 2P separation over 2455-2505 rpm 5.1 / 10.9 / 14.2 % (audit 3.0 / 8.3 / 11.2 %). With the linkage (model B, e → 0) at 7.5 / 15 N/µm: lower whirl 60.9 / 65.2 Hz, against the audit's Floquet 59.8 / 64.1 Hz |
| K7 | **Mass:** 242.6 g rotating, reconciled to the v21.3 CSV (section 3) | pass |
| K8 | **CalculiX cross-check** | **not run** (CalculiX not installed). Decks and Python reference values are in `ccx/` |

## 5. Sensitivities (one at a time, 7.5 and 15 N/µm, G 5 GPa)

Model A at 7.5 N/µm, G 5 GPa. Frequency at 2495 rpm in Hz; primary values in the first row. The same set at 15 N/µm
is in `log_sens.txt`.

| Variant | T01 | WB1 | WF1 | A01 | WB2 | T02 | WB3 | WF2 |
|---|---|---|---|---|---|---|---|---|
| **primary** (16.13 g blade, rigid bushings, pulley locked) | 38.7 | 67.4 | 85.3 | 107.4 | 114.7 | 118.2 | 177.7 | 180.0 |
| blade 14.50 g (CAD solid, CG 13.08 mm aft) | 39.7 | 68.9 | 86.3 | 109.5 | 117.1 | 121.6 | 197.2 | 182.9 |
| spar bushings pinned in bending (pitch still locked) | 36.6 | 49.0 | 85.0 | 98.2 | 91.1 | 101.2 | 146.7 | 138.6 |
| spider as the project's solid-equivalent beams | 49.5 | 77.3 | 86.7 | > 200 | > 200 | 176.3 | > 200 | > 200 |
| pulley free in torsion (no drive inertia) | - | 67.4 | 85.3 | 106.9 | 114.7 | 109.3 | 177.7 | 180.0 |
| 61804 rotating share 0 g / 9 g | 38.7 / 38.7 | 67.4 / 67.4 | 85.3 / 85.3 | 107.4 | 114.7 | 118.2 | 177.7 | 180.0 |
| rod share 1.03 g (kinetic) / 2.64 g (full rod) | 39.0 / 37.6 | 67.9 / 65.6 | 86.0 / 83.0 | 107.8 / 105.8 | 115.5 / 112.0 | 119.1 / 115.3 | 178.1 / 173.7 | 180.6 / 177.9 |
| pitch frozen at +45.7 / -27.1 deg (inertia variation over a revolution) | 38.8 / 38.6 | 67.4 / 67.4 | 85.3 / 85.3 | 107.0 / 107.7 | 113.7 / 115.6 | 120.6 / 117.8 | 174.1 / 177.6 | 179.0 / 181.1 |
| tube shear modulus 42.3 GPa (the project's isotropic value) | 63.3 | 72.6 | 94.5 | 107.5 | 119.4 | 167.2 | > 200 | 180.9 |
| element length 10 / 2.5 mm | 38.7 / 38.7 | 67.4 / 67.4 | 85.3 / 85.3 | 107.3 / 107.4 | 114.7 / 114.7 | 118.2 / 118.2 | 177.6 / 177.7 | 180.0 / 180.0 |

What this shows:
- The assumed 61804 ring mass (0-9 g) changes nothing at 0.1 Hz. The 1.6 g belt share sits at the same height and
  was not varied separately.
- The rod-share definition moves the modes by up to 2.7 % and the pitch angle by up to 2 %. These are inertia
  effects of the time-varying linkage that a frozen model cannot remove.
- The three stiffness assumptions dominate: tube shear modulus, spider sandwich and bushing fixity. Each moves some
  modes by 10 % to more than 40 %, more than the 10 % target itself.

## 6. Limitations (read before quoting any number)

1. **The tube shear modulus is not known.** The model brackets 5-9 GPa (audit A05-029); the project's 42.3 GPa
   (isotropic ν 0.3) is unrealistic for a 110 GPa CFRP tube.
   - The forward whirl moves by about 4 Hz across this bracket.
   - The second torsion moves by about 12 Hz across it.
   - Torsion and transverse shear of the 20 mm shaft both depend on it.
   - Ask the tube supplier for the lay-up, or measure it with a torsion test.
2. **The spar-in-bushing fixity is not known.** Rigid bushings are used, as in the project; pinned bushings lower the
   first whirl by about 5 Hz at rest. Polymer bushings with running clearance may behave nearer to pinned at small
   amplitudes. The spider sandwich (core shear 19 MPa, skins 50 GPa) is also an assumption, with no coupon data.
3. **Blade pitch is locked in model A.** The real blades pitch against the rods and the stationary eccentric.
   Model B shows this can lower the first backward whirl by about 30 Hz. Model B puts the eccentric on the axis and is
   therefore only a screening estimate; the audit's Floquet analysis (tier c) is the periodic version.
4. **Supports.**
   - The supports are massless isotropic springs, and coupled rotor-frame modes are not computed.
   - The frame mode (183.7 Hz, 179-199 Hz) lies close to the rotor's 178-181 Hz cage modes and to 4P.
   - The real seats are not isotropic (3 standoffs, motor pad), which would split the whirl pairs further.
5. **Drive torsion.** The pulley is locked, as in the project; this gives the T0 mode near 1P. The real drive mode
   depends on the motor rotor inertia and the belt stiffness, which are not in any project file (A05-029). With the
   pulley free that mode does not exist. Treat T0 near 1P as "not established", not as a finding.
6. **Not modelled.**
   - The blade skins' contribution to the spar stiffness (it would raise the blade-bending modes).
   - Bushing clearance and friction.
   - Joint flexibility of the hub and spider bonds (assumed rigid).
   - Damping and aerodynamic stiffness.
   - The pin retainer (not chosen).
   - The 2.02 g balance masses (not in the CAD).
   - The 113.5 mm rod option.
7. **Assumed masses.** Two masses are assumptions:
   - the 61804 inner-ring share, 7 g each: 0-9 g changes nothing at 0.1 Hz;
   - the belt share on the pulley, 1.6 g (the project's assumption, not varied), 13.5 mm above the upper bearing.
8. **No hardware exists.** The tap test (BT-5b) and the run-up with order tracking (BT-6) are the only way to close
   this item. Order 2P near 83 Hz and orders 3P/4P near 115-130 Hz and 165-185 Hz must be watched.

## 7. Files

| File | Content |
|---|---|
| `rotor_fe.py` | rotating-frame FE library (beams, point-mass clouds, ties, springs, bars, prestress, Ritz basis, gyroscopic and full solvers) |
| `build_v21_3.py` | the v21.3 rotor model with every input and its source (`INPUTS`) |
| `analyse.py` | ND classification, stationary frequencies, margins, crossings, lower-bound check |
| `run_modes.py` | all cases (`main`, `link`, `sens`, `verify`, `plot`) |
| `test_known_rotor.py`, `test_known_rotor.json` | check K1 (overhung disc, analytical) |
| `hand_estimate.py`, `hand_estimate.json` | Dunkerley / Rayleigh 1D estimate and the single-mode gyroscopic split |
| `fix_study.py`, `results/fix_study.json` | stiffness and shear-modulus grid for the fix question |
| `spider_sens.py`, `results/spider_sens.json` | spider core shear ±30 % and skin modulus +20 % (15 N/µm, G 9 GPa) |
| `summary.py`, `results/summary.md` | all mode tables generated from the result files |
| `results/A_*.json`, `results/B_*.json`, `results/S_*.json` | model A / model B / sensitivity results (margins, crossings, bound check, Campbell points, band modes) |
| `results/verify_full_vs_reduced.json` | check K3 |
| `campbell_A_G5.png`, `campbell_A_G9.png`, `campbell_B_G5.png`, `campbell_B_G9.png` | Campbell diagrams |
| `ccx_deck.py`, `ccx/` | CalculiX cross-check decks (prepared, not run) and the Python reference values |
| `log_*.txt` | run logs |
| `ref_audit05/` | unchanged copies of the audit's replica scripts (reference only) |

Re-run (about 40 min with 2 threads):

    export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
    python -B test_known_rotor.py; python -B hand_estimate.py
    python -B run_modes.py main; python -B run_modes.py link; python -B run_modes.py verify
    python -B run_modes.py sens; python -B run_modes.py plot; python -B fix_study.py; python -B summary.py
    python -B ccx_deck.py

## Appendix A. Preparation note (written 26 Nov during the pause, updated)

### A.1 Files read

| File | What was taken from it |
|---|---|
| `C:\CycloProp\audit_2026-11-22\CycloProp_Stage2_Audit.md` (sections 1-5) | C07 (10.2 % invalid), H22 (2750 rpm run, safe speed unknown), section 4 rows for `cage_netload.py:187` and `:235` |
| `audit_2026-11-22\evidence\auditors\05\notes.md`, `findings.json` (A05-001, -002, -003, -005, -006, -029) | error proofs, replica tiers a/b/c, frame-mode values, missing excitation orders |
| `audit_2026-11-22\evidence\auditors\07\mass_ledger_corrected.csv`, `notes.md`, `findings.json` (A07-001, A07-004) | mass corrections, blade lay-up split (skins 12.11 g, core 3.34 g, bond 0.36 g, seal 0.32 g), CAD blade CG 13.079 mm aft |
| Auditor 05 working scripts (temporary folder of the audit session) | method and reference values; copied unchanged into `ref_audit05/` (see its `NOTE.md`) |
| `tools/fea/cage_netload.py`, `campbell.py`, `final_checks_v21_1.py` (`campbell()`), `bearing_stiffness.py`, `frame_model.py`, `frame_opt.py` (header), `window_v21.py` (header), `ccx.sh` | the old model, its inputs and output paths |
| `tools/fea/runs/bearing_stiffness.json`, `runs/frame_kbrg_v21.json`, `runs/final_v21_1/campbell_v211_asbuilt.json` | support inputs and the old (withdrawn) result |
| `cad/v21_2/CHANGES.md`, CSV, LISP, `checks/fixes_2026_11_25.py`, `values_v21_2.py`, `build_v21_2.py` | geometry, z-stack, masses, speed band |
| `cad/v21_3/CHANGES.md`, `cyclorotor_v21_3_mass_breakdown.csv`, LISP (`c211:solve`, `c211:blade-state`, `c211:link`, `c211:pulley`), `checks/verify_v21_3.py`; `tools/fea/rerun_2026_11_26/V21_3_INPUTS.md`; `HANDOFF_CAD.md` | v21.3 rods, pins, bushings, masses |
| `docs/research/BOM_v21_1.csv` (rows 1-12, 39-48), `component_catalog.csv` (Rohacell rows), `mechanical_design_research.md` (line 138) | materials and lay-ups |

### A.2 Errors found in the old model (`runs/final_v21_1/campbell_v211_asbuilt.json`, via `final_checks_v21_1.py campbell` and `cage_netload.py`)

| # | Error | Where | Evidence | Treatment in this re-run |
|---|---|---|---|---|
| E1 | Gyroscopic (Coriolis) roots are wrong: CalculiX 2.23 `*COMPLEX FREQUENCY,CORIOLIS` on MPC-expanded B32R beams loses a sign in `mafillcorio.f`; stored roots break the lower bound | `cage_netload.py:235` | audit A05-001: all 116 stored cases violate it (v19, 2290 rpm: bound 36.00 Hz, stored 26.77 Hz) | new solver, exact Coriolis, bound checked at every speed (K2) |
| E2 | Whirl direction named from the slope of those roots | `post_netload.py:133` | A05-001 | direction from the mode shape |
| E3 | Crank pins solved as Ø2: `SECTION=CIRC` takes a diameter, the script passes the radius 2.0; the x1.9 density meant for the 684ZZ applied to that section | `cage_netload.py:187`, `final_checks_v21_1.py:350` | A05-002 | Ø4 × 27.5 pins; 684ZZ as its own mass |
| E4 | Hubs 39.1 g (four overlapping RECT 6 × 20 Al beams + pipe) against 8.26 g in CAD | `cage_netload.py:185-186` | A05-002 | 4.13 g rings, rigid joints |
| E5 | Cranks, rod share, bushings, doublers, root plugs missing; model 206.3 g, reported 216.4 g | `cage_netload.py:149` | A05-002 | all included: 242.6 g |
| E6 | Blade-shell mass smeared over the whole model spar (285 mm), 35 mm of it outside the blade (z 4-254) | `cage_netload.py:71, 149-151, 176` | read in the code | blade sections on z 4-254 only |
| E7 | z-stack from v18/v19 (lower bearing 269.5 instead of 270.5, cartridge 75 vs 77, pulley 11 mm face at 350.5 vs 14 mm at 354, shaft top 357 vs 364) | `cage_netload.py:53-61, 87-90` | LISP | LISP v21.3 z-stack |
| E8 | v21.2 spacer missing; pulley 11.7 g | `final_checks_v21_1.py:354` | CSV | spacer 6.36 g, pulley 12.45 g + 1.6 g belt |
| E9 | Supports 7.5-30 N/µm "calibrated" on the v20 frame with too-stiff plate membranes; audit estimate lower seat ~4.1, upper ~12.9 N/µm | `runs/frame_kbrg_v21.json`, `frame_opt.py:49` | A05-003 | 4.1 N/µm and the audit seat matrix added as cases |
| E10 | Frame mode 186 Hz is for 5 × 3 struts; 183.7 Hz with the built struts | `final_checks_v21_1.py:359` | A05-006 | 183.7 Hz used, in context (section 1.4) |
| E11 | Only 1P, 2P, 4P checked | `final_checks_v21_1.py:369` | A05-005 | 1P-4P checked for every mode component |
| E12 | Old band 2465-2515 rpm | `final_checks_v21_1.py:381` | `cad/v21_2/CHANGES.md` | 2485-2505 rpm |
| E13 | Blade pitch locked, linkage absent | model choice | audit notes 05 (tier c) | kept in model A (brief); model B adds the rods |
| E14 | Pulley rotation fixed: drive torsion never solved | `cage_netload.py:210` | A05-029 | kept (locked) and bracketed by a free-pulley case; motor and belt data still missing |
| E15 | Spider arms as solid-equivalent beams (5.02 mm, E 50 GPa): right out-of-plane bending, but about 5x the skins' in-plane stiffness, about 200x their torsion, and no core shear | `cage_netload.py:62, 183-184` | sandwich section mechanics (`build_v21_3.sandwich_strip`) | sandwich sections; old ones run as a sensitivity |
| E16 | CFRP tubes modelled isotropic with ν 0.3, i.e. shear modulus 42.3 GPa for a 110 GPa tube | `cage_netload.py:176` | audit A05-029 (5-9 GPa) | 5 and 9 GPa bracket |

Tooling notes:
- `frame_model.py` (v16 frame) writes to the relative path `tools/fea/runs/`, `frame_opt.py` to `tools/fea/runs/frameopt/`
  and `cage_netload.py` to `tools/fea/runs/netload/`. None of them was run.
- `ccx.sh` sets 8 threads. When CalculiX is available, run it directly with `OMP_NUM_THREADS=2`.
- **CalculiX is not installed.** `~/mamba/envs/fea/bin/ccx` does not exist in the WSL Ubuntu, and no CalculiX was
  found on C:. Installing it needs the user's approval.
