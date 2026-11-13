# PAPER_0106 - Benedict, Mattaboni, Chopra, Masarati (2011): Aeroelastic analysis of MAV-scale cycloidal rotor in hover

## A. Bibliographic
- ID: PAPER_0106
- Title: Aeroelastic Analysis of a Micro-Air-Vehicle-Scale Cycloidal Rotor in Hover
- Authors: Moble Benedict, Mattia Mattaboni, Inderjit Chopra, Pierangelo Masarati
- Year: 2011; Venue: AIAA Journal
- DOI: 10.2514/1.J050756 ; URL: https://doi.org/10.2514/1.J050756
- Type: journal article
- Full-text access: ABSTRACT ONLY
- Institution: University of Maryland, College Park; Politecnico di Milano
- Verification: Crossref + OpenAlex (2026-11-07).

## B. Objective
Aeroelastic model to predict blade loads and average thrust of an MAV-scale cyclorotor.

## C. Design architecture
Not in abstract (rotor is the 6 in UMD rotor per PAPER_0101 Ch. 4, not confirmed from this paper).

## D. Equations
Not available. Abstract: second-order nonlinear beam FEM (moderately flexible blades) and multibody geometrically exact beam model (extremely flexible blades); unsteady aerodynamics with single streamtube and double-multiple streamtube inflow.

## E. Pitch mechanism
Actual blade pitch kinematics must be used (abstract).

## F. Analysis method
As above. Not CFD.

## G. Results (abstract)
- Average thrust predicted with "sufficient accuracy" over wide rpm, amplitude and blade-number ranges for moderately flexible blades.
- Thrust underpredicted for extremely flexible blades at high rpm (overpredicted deformation).
- Thrust loss with flexibility caused by large nose-down elastic twist in the upper half not compensated by nose-up in the lower half.
- Actual pitch kinematics, unsteady aerodynamics and flow-curvature effects are crucial for lateral force prediction.

## H. Limitations
Numbers not accessible.

## Engineering verdict: RELEVANT (structural design of blades; modeling)

## Design implications
Keep blade torsional stiffness high; pitch axis near c.g.; use real linkage kinematics in any model.

## What we should test
Tip twist vs rpm for printed vs carbon blades; model sensitivity to the four-bar phase lag.
