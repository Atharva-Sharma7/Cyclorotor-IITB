# PAPER_0201: Simplified Aerodynamic Analysis of the Cyclogiro Rotating-Wing System

## A. Bibliographic
- **ID**: PAPER_0201
- **Title**: Simplified Aerodynamic Analysis of the Cyclogiro Rotating-Wing System
- **Authors**: John B. Wheatley
- **Year**: 1933 (document cover: August 1933; NTRS date field shows 1930-08-01, which looks like a record error)
- **Venue**: NACA Technical Note No. 467
- **DOI**: none (NACA report; no DOI)
- **URL**: https://ntrs.nasa.gov/citations/19930081369 ; PDF https://ntrs.nasa.gov/api/citations/19930081369/downloads/19930081369.pdf
- **Type**: technical report (theory)
- **Full-text access status**: FULL TEXT (OCR text; equations partly garbled)
- **Institution**: NACA Langley Memorial Aeronautical Laboratory (USA)
- **How verified**: NTRS API record 19930081369 (report no. NACA-TN-467) + downloaded OCR text read for the theory section. Equation text is OCR-damaged; formulas below are labelled.

## B. Objective
Develop a simplified blade-element/momentum-style theory for the cyclogiro (cycloidal rotor) and show how rotor characteristics vary with design parameters; append a performance prediction for a machine using the rotor. The author states the theory is only qualitative (Intro).

## C. Design architecture
- Blades: number b (symbolic; example rotor values appear in tables/figures not recovered from OCR)
- Radius R, span s, chord, airfoil: assumed generic (example rotor 'of assumed proportions'); numeric values not recovered from OCR
- Pivot / pitch axis: not discussed in recovered text
- Pitch: double-cam arrangement giving sinusoidal blade-angle oscillation with adjustable amplitude and phase (Description, fig. 2)
- Endplates: none modelled; induced-flow area taken as circle of diameter s or rectangle 2R x s (Theory)
- RPM, Re, solidity: not reported in recovered text

## D. Equations
Reconstructed from damaged OCR - equation numbers are the report's, forms should be checked against the PDF image before use.
- Eq. (1)-(3): force/power coefficients based on tip speed and projected area: Cz = Z/(rho*Omega^2*R^3*s) (vertical force), Cx = X/(rho*Omega^2*R^3*s) (horizontal force), Cp = P/(rho*Omega^3*R^4*s) (power). The Cz/Cx/Cp definitions are repeated in NACA TN-528 Eq. (1)-(3) (cleaner OCR; see PAPER_0202). Units: Z,X lb; P ft-lb/s; Omega rad/s; R,s ft; rho slug/ft^3.
- Eq. (4)-(6): induced velocities vx, vz assumed uniform across the rotor and equal to half the velocity increment imparted to the air (propeller analogy).
- Eq. (7)-(11): momentum-type expressions for induced velocity using area of a circle of diameter s when V cos(theta) > ~0.1 OmegaR, else rectangle 2R x s (monoplane analogy).
- Eq. (17): blade angle to tangent alpha = alpha_0 + alpha_A cos(psi - epsilon) (alpha_A amplitude, epsilon phase) - sinusoidal pitch schedule. [OCR-reconstructed]
- Eq. (18)-(20): aerodynamic angle of attack alpha_T = alpha - phi (phi = inflow angle); lift-curve slope CL = a*alpha_T; blade lift L and drag D from dynamic pressure of the resultant velocity, with average profile drag coefficient C_D0. [OCR-reconstructed]
- C_D0 assumed 50 percent above minimum section drag and constant (Theory, near Eq. 20).
- Eq. (23)-(29): resolved X, Z forces and power; interference between blades neglected. Validity: small inflow angle, linear lift curve, no stall, no blade-wake interaction. Validated: partly, by NACA TN-528 (PAPER_0202), which found the profile-drag assumption wrong.

## E. Pitch mechanism
Double-cam eccentric linkage; amplitude and phase of the sinusoidal blade oscillation set by moving the cams; net force vector magnitude and direction change with cam position (Description, figs. 1-2). Sign convention: blade angle positive when trailing edge is closer to the rotor axis than the leading edge.

## F. CFD / numerical method
Not applicable (analytical theory, 1933).

## G. Experiments and results (with source location)
No experiments in this report. Performance prediction section appended (numbers not recovered). Summary states hovering, vertical climb and reasonable forward speed obtainable with normal power; autorotation available (Summary).

## H. Findings and limitations
- Establishes the classic sinusoidal-pitch cyclogiro formulation: Cz is mostly set by phase epsilon, Cx and Cp by amplitude alpha_A (confirmed experimentally in TN-528).
- Limitation: constant, low C_D0; no dynamic stall, no flow curvature, no blade-wake interaction. TN-528 shows these assumptions under-predict zero-force power.
- Date caution: NTRS metadata date differs from the report cover (August 1933).

## Engineering verdict
Historical foundation; the sinusoidal-pitch parametrisation (alpha_0 + alpha_A cos(psi - eps)) is the ancestor of all later work. Do not use for quantitative design.

## Design implications
Use as the minimal analytical baseline: amplitude controls thrust magnitude/power, phase controls thrust direction. Pitch schedule can be treated as a first harmonic.

## What we should test
Reproduce the first-harmonic model as a sanity check against our CFD; compare with measured data to quantify the profile-drag error identified in 0202.
