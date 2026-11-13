# PAPER_0402 - Cogan & Gagnon 2022, four-bar pivot function in a parametric cyclorotor model

## A. Bibliographic
- ID: PAPER_0402. Title: Numerical analysis of cyclorotor aerodynamic properties in hovering state
- Authors: Shawn Cogan (MSc student), Louis Gagnon (Univ. Stuttgart, Institute of Aerodynamics and Gas Dynamics)
- Year 2022. Venue: IOP Conf. Ser.: Mater. Sci. Eng. 1226, 012039 (11th EASN)
- DOI: 10.1088/1757-899X/1226/1/012039 (in OpenAlex; matches PDF header)
- URL: https://iopscience.iop.org/article/10.1088/1757-899X/1226/1/012039/pdf
- Type: conference paper (CC BY 3.0). Institution: University of Stuttgart
- Full-text status: OPEN, full text read via pdftotext; Greek letters lost so Eqs (1)-(5) are reconstructions (R).
- Verified: OpenAlex + PDF.

## B. Objective
Fast parametric (streamtube / double-multiple-streamtube) thrust and power model for optimising the pivot function; compared with KARI experiments (Yun/Kim) and 2D CFD.

## C. Design architecture
Test case 6 blades NACA 0012; radius, chord, span: not reported in the text read. Pivot point ~25 % chord from the leading edge (Sec 2.2).

## D. Equations (Sec 2.2, p.2-3; symbols reconstructed)
Four-bar with e (eccentricity), R (orbit radius), l and d (rod and blade-arm lengths), a (diagonal).
- (1) a = sqrt(e^2 + R^2 - 2 e R cos(argument involving azimuth + phase + pi/2)) (R)
- (2) gamma2 = arccos((a^2 + d^2 - l^2)/(2 a d))
- (3) gamma1 = arcsin(e sin(.)/a) via law of sines (R)
- (4) theta = gamma2 - gamma1 - pi/2 (R)
- (5) theta(psi) = -arcsin( e cos(psi+phi)/a ) - arccos((a^2 + d^2 - l^2)/(2 a d)) (R). Valid for 0 < psi <= 2 pi per text after sign argument Eq (6).
- Streamtube: T = 2 rho A (w0 + w) w (9); hover w = sqrt(T/(2 rho R s)) (10); damping (11); DMST (12)-(19).
Statement: only bar lengths l and d (Fig 1) enter the pitch function; pivot position matters only for velocities/accelerations.

## E. Pitch-control mechanism
Four-bar described as one of the first and simplest pitch methods: needs only a servo for the offset, works at high rpm. Amplitude of the pivot function sets thrust magnitude, phase sets thrust direction (Sec 1). Disadvantage: fixed sinusoid-like schedule. Student manufacturability: high.

## G. Results
Model follows KARI thrust and power vs pitch amplitude and rpm; large errors at 15 and 20 deg amplitude because the post-stall Cl polar is poorly captured.

## H. Findings, verdict, implications, tests
- Limitations: no hardware dimensions; 2D polars; extraction lost glyphs.
- Verdict: MEDIUM-HIGH - open, citable form of the four-bar pitch law to implement in code.
- Implications: implement Eq (5) in our pitch-law script, cross-check with PAPER_0401 numbers; use to size amplitude (30-40 deg).
- Test: compare computed theta(psi) with measured sweep of the built linkage.
