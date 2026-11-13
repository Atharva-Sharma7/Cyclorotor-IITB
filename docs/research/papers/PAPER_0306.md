# PAPER_0306 - Xisto, Pascoa, Trancossi (2015): Numerical analysis of design parameters ... small-scale self-pitch VAWT (cyclogyro-validated URANS sliding mesh)

**Relevance: BRIDGE - the CFD model is validated on a CYCLOGYRO (cyclorotor in thrust mode, IAT21-L3 rotor) and then applied to a pitching (self-pitch) VAWT. DIRECTLY relevant method; the application is a wind turbine.**

## A. Bibliographic
- ID: PAPER_0306
- Title: Numerical Analysis of Design Parameters With Strong Influence on the Aerodynamic Efficiency of a Small-Scale Self-Pitch VAWT
- Authors: Carlos Xisto (Chalmers Univ. of Technology), Jose Pascoa (Univ. da Beira Interior, Portugal), Michele Trancossi (UNIMORE, Italy)
- Year: 2015. Venue: ASME IMECE 2015, Houston, paper IMECE2015-51581 (Crossref: Volume 1: Advances in Aerospace Technology, V001T01A003)
- DOI: 10.1115/imece2015-51581 (Crossref verified)
- URL: http://publications.lib.chalmers.se/records/fulltext/233150/local_233150.pdf
- Type: conference paper (11 pages)
- Full-text status: **FULL TEXT** (Chalmers open PDF downloaded, text extracted with pdftotext; read methodology, validation, conclusions; not every figure)
- Institution: Chalmers / UBI / UNIMORE (from paper header)
- How verified: Crossref DOI, PDF header

## B. Objective
Parametric CFD study of four design parameters of a variable-pitch VAWT at low tip-speed ratio (airfoil thickness, blade count, chord-to-radius ratio, pitching-axis location), after validating the CFD against cyclogyro thrust/power data.

## C. Design / parameters
- Validation rotor IAT21-L3 (cyclogyro): 6 blades NACA0016, chord 0.3 m, span 1 m, R = 0.5 m, pitching axis at 35% chord, pitch +36 deg (azimuth 90) to -39 deg (azimuth 270) (asymmetric), four-bar linkage L2 = 0.073 m, L3 = 0.61 m, L4 = 0.120 m. Rotation speed 100 < omega < 1000 (unit symbol lost in extraction), Re_c = 12,560 to 1,256,600 (as printed).
- VAWT study: NACA0006/0010/0015/0018, N = 2-6, c = 0.25 m chosen, pitch amplitude up to 30 deg, pitch axis 0.25-0.5 c; span 1 m (table).

## D. Equations
- Eq (1)-(3): four-bar-linkage pitch angle and pitch angular velocity as a function of azimuth, with auxiliary distance a (Eq 2) and chain rule (Eq 3). The extraction garbled the symbols; the structural form is theta = pivot-geometry term - arcsin(L2 cos(...)/a) - arccos((a^2 + L4^2 - L3^2)/(2 a L4)). **Treat as partial reconstruction; take the exact form from the original, p. 3.**
- Validity: fixed linkage geometry; validated only against the cyclogyro data it cites.

## F. CFD method in detail (Table 1 and text, p. 3-4)
- Solver: pressure-based COUPLED solver, 2D, double precision, sliding mesh, URANS; software name not stated in the text read (coupled pressure-based and "Courant number of order 100" wording is consistent with a commercial solver, not confirmed).
- Discretisation: second-order linear upwind and central differences; second-order implicit time.
- Turbulence: k-omega SST and Spalart-Allmaras, y+ < 1. Inlet I = 5%, length scale l = 0.02 c.
- Mesh: three circular zones (environment, rotor, blade) joined by sliding interfaces; blade zone is a structured O-grid in the boundary layer plus unstructured outer; **300,000 cells (grid-0) and 600,000 (grid-1)** for the IAT21 case.
- Domain: outer circle used as pressure outlet for the validation case; velocity inlet for VAWT cases. Outer radius not read.
- Time step: azimuthal displacement of "1/2 [unit lost]" per step, cited to ref [21]; almost certainly 0.5 deg but the unit symbol was lost in extraction - **verify in the PDF**.
- Revolutions: validation case 20 rotations computed, periodic after ~10, last 10 averaged; VAWT case 5 revolutions, periodic after 2, last 3 averaged.
- Validation: thrust and power vs rotation speed on log-log scale. Both SST and SA follow the trend; grid-0 vs grid-1 differ little; **SA predicted power consumption within about 10%, better than k-omega SST**; discrepancies attributed to neglect of 3D losses.

## G. Experiments
Cyclogyro thrust and power data from the authors' project (refs 12, 15-19 in the paper), not new in this paper.

## H. Findings and limitations
- For high pitch amplitudes, efficiency rises with thickness up to NACA0018; 6 blades give best torque at low lambda; optimum c/R decreases with lambda; optimum pitch axis 0.35 < x/c < 0.5.
- Cites flow curvature / virtual camber as the reason c/R matters (negative virtual camber at rotor top, positive at bottom).
- Authors state the 2D model cannot capture 3D losses and that dynamic stall detail needs DES/LES; future work includes full 3D and Reynolds-number effects.

## Engineering verdict
HIGH (method precedent). Directly gives a cheap 2D sliding-mesh recipe validated on a cyclogyro: 0.3 M cells, y+ < 1, ~0.5 deg step, 5-10 revs, SA or SST. Caveat: Re range and thrust-mode validation only; no uncertainty quoted beyond "~10%" for SA power.

## Design implications
2D at 300k cells fits under a 512k-cell student limit with a tuned O-grid. Expect a 2D over-prediction because tip and end-wall losses are missing.

## What we should test
Repeat the SA vs SST comparison on our rotor; use their grid-0/grid-1 ratio (2x) as a template for the mesh study.
