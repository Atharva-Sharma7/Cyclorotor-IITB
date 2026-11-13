# PAPER_0308 - Irwin, Toal, Krishna (2026a): The role of dynamic stall in aerofoil shape optimisation for curvilinear blade kinematics

**Relevance: DIRECTLY cyclorotor (hover, 4 blades, Re 30,000, 2D URANS + water-tank force and PIV experiments).**

## A. Bibliographic
- ID: PAPER_0308
- Title: The Role of Dynamic Stall in Aerofoil Shape Optimisation for Curvilinear Blade Kinematics
- Authors: Benjamin Irwin, David J. J. Toal, Swathi Krishna (University of Southampton, UK)
- Year: 2026 (arXiv v1, 9 Mar 2026). Venue: arXiv physics.flu-dyn preprint (not peer reviewed as far as retrieved)
- DOI: 10.48550/arXiv.2603.08277 (arXiv ID verified from PDF header and OpenAlex)
- URL: https://arxiv.org/pdf/2603.08277
- Type: preprint
- Full-text status: **FULL TEXT** (downloaded, text-extracted; methodology and conclusions read, figures not)
- Institution: Dept. of Aeronautics and Astronautics, University of Southampton

## B. Objective
Optimise the aerofoil camberline of a hovering cyclorotor with URANS + Kriging, validate by force and PIV experiments, and determine when aerofoil optimisation works (dynamic stall severity, set by solidity).

## C. Design / parameters (Table 1, as printed in the sister paper PAPER_0309)
R = 150 mm; chord 80 mm (c/R = 0.53); span 200 mm; 4 blades; solidity 0.34 as printed (equals N c / (2 pi R) = 4 x 80 / 942 by my arithmetic); pitch +-45 deg via 4-bar linkage; 24 RPM; Re = 30,000; **working fluid water**; NACA0015 baseline, optimised camberline with ~7 deg leading- and trailing-edge droop.

## D. Equations
Figure of Merit and coefficient definitions (Eq 9) and linkage equations follow Cogan & Gagnon 2022 (PAPER_0402); extraction garbled them, not reproduced. No equation is used here without a source.

## F. CFD method in detail
- Software: **ANSYS Fluent**, 2D URANS, **k-omega SST** (cited as the most common choice for VAT and cyclorotor).
- Kinematics: **overset meshing** (outer, rotating, blade regions), UDF-driven pitching.
- Mesh: **about 800k cells** for the combined overset mesh (Fig 3), y+ < 1, no wall functions, domain refined to average convective Courant number of about 0.5 (symbol lost).
- Time step: **2000 time steps per revolution = 0.18 deg/step**.
- Revolutions: **120 blade-passes** run to reach periodic state; mean and phase-averaged data from the last 10 revolutions (sufficient for 10-cycle mean convergence for baseline NACA0015).
- Mesh independence: not reported in the text read; the blade mesh is deformed for each new aerofoil to keep topology constant.
- Validation: relative ranking of baseline vs optimised aerofoil (see PAPER_0309 Appendix A) - URANS captures presence/absence of separation but not absolute vortex strength.

## G. Experiments
Southampton recirculating water tunnel (1.2 m x 0.9 m x 8 m test section), no freestream. Rig with 1-4 detachable arms on ATI Delta SI-660-60 force sensor; inertial loads from an in-air run subtracted; 1000 Hz sampling; 120 blade-passes recorded; forwards-backwards low-pass filtering applied to remove noise identified from a stationary-rotor run (cut-off value garbled in extraction); PIV phase-averaged over 20 revolutions.

## H. Findings and limitations
- Optimised aerofoil: slight positive camber (about 7 deg droop at both edges) that reinforces virtual camber; **Figure of Merit +14% measured at 24 RPM for 4 blades**; negligible gain at < 4 blades because deep dynamic stall dominates.
- Single-blade configuration: throughflow about 85% lower than 4 blades; aerofoil optimisation viable only when throughflow moderates stall (high solidity).
- Limitations: 2D URANS excludes tip flow; URANS vortices too coherent vs PIV; optimisation run only for one Re.

## Engineering verdict
HIGH. Confirms Fluent overset 2D SST with 0.18 deg steps, 120 revolutions (conservative), and gives a PIV-validated hover reference at Re = 30,000 similar to ours.

## Design implications
For our R = 100 mm / c = 60 mm (c/R = 0.6) rotor: a positive-camber, ~7 deg drooped section is the literature-suggested improvement over NACA0015, but only at high solidity; 4 blades is the configuration where this paper found it useful.

## What we should test
2D baseline NACA0015 vs a symmetric-droop section at our solidity, 4 blades, ranking only (do not trust absolute thrust).
