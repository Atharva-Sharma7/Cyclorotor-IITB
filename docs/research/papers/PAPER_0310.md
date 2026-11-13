# PAPER_0310 - Stasko, Majkut, Dykas, Smolka (2022): CFD modelling of a fan with a cycloidal rotor

**Relevance: DIRECTLY cycloidal rotor (fan in duct, 4 blades, small, NACA0012 - close to our scale). ANSYS CFX 2D.**

## A. Bibliographic
- ID: PAPER_0310
- Title: CFD modelling of a fan with a cycloidal rotor
- Authors: Tomasz Stasko, Mirosław Majkut, Sławomir Dykas, Krzysztof Smołka (Silesian University of Technology, Gliwice)
- Year: 2022 (online Nov 2022). Venue: Journal of Physics: Conference Series 2367, 012005 (XXV Fluid Mechanics Conference)
- DOI: 10.1088/1742-6596/2367/1/012005 (Crossref verified)
- URL: https://iopscience.iop.org/article/10.1088/1742-6596/2367/1/012005/pdf
- Type: conference paper, open access
- Full-text status: **FULL TEXT** (downloaded and extracted; read in full)
- Institution: Dept. of Power Engineering and Turbomachinery, Silesian Univ. of Technology

## B. Objective
Build and validate a CFD model of a cycloidal rotor fan with prescribed pitch kinematics; compare Clark Y and NACA0012 blades with LDA velocity profiles.

## C. Design
4 blades; chord 5 cm; "diameter of R = 7 cm" (as printed - ambiguous radius/diameter); span 25 cm; NACA0012 and Clark Y; mounted in a 4 m polycarbonate tunnel 25 x 25 cm; 750 rpm; pitch amplitude 40 deg (Tables 1-2 conditions). Re: not reported.

## D. Equations
Eq (1): cycloidal pitch function (not reconstructed); Eq (2): angle increment delta_theta = theta_{i+1} - theta_i fed to CFX as a sum-of-sines fit of the measured pitch function. Note: a sixth-degree polynomial was tried and failed because start/end mismatch accumulates over revolutions.

## F. CFD method in detail
- Software: **ANSYS CFX**, 2D flow modelled as a one-cell-thick slab, k-omega **SST**, y+ approx. 1.
- Domains: shortened tunnel, rotating inner domain, 4 blade domains (CEL script rotates blades).
- Boundary conditions: inlet environmental parameters, opening at outlet, symmetry on side walls.
- **Mesh study: 100k, 200k, 400k, 600k elements.** Time step study: 360, 720, 1440 steps per revolution (**1, 0.5, 0.25 deg**).
- Result: Mesh 1 rejected (different velocity profile); beyond Mesh 2 no change; **Mesh 2 (200k) with 720 steps/rev (0.5 deg) selected**; 1440 steps gave no change.
- Revolutions to periodicity: not reported.
- Validation: LDA velocity profiles at 2R inlet/outlet planes; "satisfactory validation"; differences attributed to deviation between real and implemented pitch function, machining, backlash, leaks. Numerical error percentages: not reported.

## G. Experiments
LDA on a 4-blade fan with Clark Y and NACA0012 blades at 750 rpm and 40 deg amplitude.

## H. Findings and limitations
2D model adequate for velocity profiles; NACA0012 gives higher AoA than Clark Y and greater losses. No thrust/power validation, conference-level documentation.

## Engineering verdict
MEDIUM-HIGH. Only paper in the set demonstrating 200k-element 2D grid and 0.5 deg step on a fan about our size; shows kinematics-implementation accuracy is as important as mesh. 

## Design implications
A 200-k element, 0.5 deg-step 2D model is within student-license limits; the pitch function must close exactly after 360 deg.

## What we should test
Verify our pitch UDF/journal returns to its initial angle every revolution (no drift) before any CFD result is trusted.
