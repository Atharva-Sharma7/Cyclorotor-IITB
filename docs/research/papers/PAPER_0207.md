# PAPER_0207: Hydrodynamic Performance of Cycloidal Propellers with Four-Bar and Mixed Four-bar/Five-bar Mechanisms: A Numerical Study

## A. Bibliographic
- **ID**: PAPER_0207
- **Title**: Hydrodynamic Performance of Cycloidal Propellers with Four-Bar and Mixed Four-bar/Five-bar Mechanisms: A Numerical Study
- **Authors**: H. Yan, Z. Zhou, M. Lei, Z. Li, D. Xia
- **Year**: 2024 (online 1 Jan 2024)
- **Venue**: Journal of Applied Fluid Mechanics 17(3), 628-645
- **DOI**: 10.47176/jafm.17.3.2114 (verified Crossref/OpenAlex)
- **URL**: https://www.jafmonline.net/article_2370_0d30876d89711a7ed27f9d051e56b4db.pdf
- **Type**: journal article (CFD, marine/underwater)
- **Full-text access status**: FULL TEXT (open access PDF, read)
- **Institution**: School of Mechanical Engineering, Southeast University, Nanjing, China
- **How verified**: Downloaded PDF, pdftotext, read sections 1-2, Table 1, Sec 3 intro, conclusions. Tables 2-6 and figures not numerically extracted.

## B. Objective
Study how the link lengths of four-bar and mixed four-bar/five-bar blade-driving mechanisms change blade rotation range and equilibrium position, and hence thrust, torque, efficiency and ride smoothness of a Voith-Schneider-type cycloidal propeller in a self-propelled underwater vehicle simulation.

## C. Design architecture
- Water propeller (Re ~1e5 in validation). 4 blades, section NACA0030 (Sec 2.1)
- Revolution radius R = 45 mm, La = R = 45 mm; Ld = 4/15 R = 12 mm (portion of chord) (Sec 3.1); body diameter 2/3 R, height 18/5 R
- Validation geometry (Table 1, Van Manen): D = 200 mm, 4 blades, span L = 0.6 D, chord C = 0.18 D, thickness W = 0.026 D, rectangular symmetric blades, 'cycloidal motion', eccentricity 0.5, 6 rps, Re = 1.4e5
- Study rotation 5 rps (Sec 3.2, 3.5)
- Pivot/ chord location of rotation axis: via link attachment point on chord; exact % not reported
- Endplates: none (blades beneath a cylindrical body)

## D. Equations
- Eq. (1): four-bar closure (Ld sin(beta) - Lb sin(theta))^2 + (La - Lb cos(theta) + Ld cos(beta))^2 = Lc^2, relating blade rotation angle beta to revolution angle theta (symbols reconstructed; Greek letters lost in text extraction). Valid for planar four-bar.
- Eq. (5)-(6): Voith coefficients KS = 2 FS/(rho Ln^2 D^3...), KD = 4 MS/(...) [garbled]; research coefficients J = VA/(omega R), KF = FS/(rho omega^2 R^4 ...), KM = MS/(rho omega^2 R^5 ...) [garbled]. Eq. (7)-(8): efficiency eta = FS VA/(MS omega) = J KF/KM.
- Eq. (9)-(13): incompressible Navier-Stokes + Newton's law m x'' = F, F = integral of stress over blade surface (self-propulsion with UDF).
- Eq. (14): Grashof-type inequality Lc+Lb >= La+Ld etc. for crank rotation.
- Eq. (15)-(16): wing-element lift and drag (FL, FD) from CL, CD, resultant velocity VR - used to interpret CFD.
- Table 2/4 fitted plane equations: thrust and efficiency vs Lb, Lc (values in tables, not extracted). Validated vs Van Manen 1966 thrust, torque, efficiency vs J (Fig. 5), 'close match' qualitatively.

## E. Pitch mechanism
Four-bar mechanism: control bar eccentric point at distance e from the rotation axis O; four connecting bars to points on each blade chord line; blade rotation angle is a function of revolution angle (Eq. 1). Mixed four-bar/five-bar variant adds a crossbar at the control point to reduce axial thickness. Findings: longer Lb (eccentricity-like link) increases rotation amplitude; longer Lc raises equilibrium (mean pitch) position; longer Ld reduces amplitude (Sec 4 conclusions). Wider rotation range and higher equilibrium raise thrust coefficient and efficiency; range effect is stronger. Pitch not a pure sinusoid (four-bar non-linearity).

## F. CFD / numerical method
Software: package name not read in the sections reviewed (user-defined functions drive dynamic + sliding mesh). Turbulence model: not reported in text I read (RANS stated, Sec 2.3). Mesh: 4 m x 4 m x 1 m water tank, four regions A-D, outer region unstructured with dynamic mesh, inner sliding regions structured hexahedral, local refinement near blades. Cell count, time step, number of revolutions: not reported. Second-order central differencing; coupled pressure-velocity. Validation vs Van Manen (1966) experiments, 4-blade propeller (Fig. 5).

## G. Experiments and results (with source location)
Parametric CFD (15+ link-length combinations, Fig. 6-7). Table 3: mixed four-bar/five-bar propeller at same rpm shows better thrust coefficient and efficiency but worse navigation smoothness than four-bar (Conclusion 3). Numeric values in Tables 2-6 not extracted.

## H. Findings and limitations
- Qualitative direction: larger blade rotation range and higher equilibrium position -> higher KF, KM and efficiency.
- Water, low-solidity marine geometry (chord 0.18 D) - not air hover, no FM.
- Turbulence model, mesh size, step size missing from the paper text read; hard to reproduce.

## Engineering verdict
Moderately relevant for the MECHANISM side (four-bar pitch kinematics, link-length effects, closed-form closure Eq. 1). Not a hover-in-air benchmark.

## Design implications
If we use a four-bar rod mechanism instead of an ideal eccentric, pitch is non-sinusoidal; mean (equilibrium) pitch offset and amplitude are tunable via link lengths. Check Grashof condition (Eq. 14). Mixed 4/5-bar saves axial thickness.

## What we should test
Kinematically compute our linkage pitch function with Eq. 1-type closure; compare measured pitch vs revolution angle against ideal sinusoid; check thrust sensitivity to +/-2 deg mean-pitch error.
