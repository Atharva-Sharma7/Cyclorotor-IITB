# PAPER_0318 - Le Fouest, Fernex, Mulleners (2023): Time scales of dynamic stall development on a VAWT blade

**Relevance: ADJACENT (VAWT, water-channel experiment at Re_c = 50,000, NACA0018) - a Re match to our regime; useful as an experimental validation dataset type for dynamic stall.**

## A. Bibliographic
- ID: PAPER_0318
- Title: Time scales of dynamic stall development on a vertical-axis wind turbine blade
- Authors: Sebastien Le Fouest, Daniel Fernex, Karen Mulleners (EPFL, Switzerland)
- Year: 2023. Venue: Flow (Cambridge Univ. Press) 3, E11
- DOI: 10.1017/flo.2023.5 (Crossref verified)
- URL: https://www.cambridge.org/core/services/aop-cambridge-core/content/view/7999A5BBEBABBA738ECE090809E52F6F/S2633425923000053a.pdf/div-class-title-time-scales-of-dynamic-stall-development-on-a-vertical-axis-wind-turbine-blade-div.pdf
- Type: journal article, CC-BY open access
- Full-text status: **FULL TEXT** (downloaded and extracted; abstract, set-up and tip-speed-ratio discussion read; results not studied in depth)
- Institution: EPFL

## B. Objective
Characterise the chain of events leading to dynamic stall in a VAWT blade and quantify the timing as a function of tip-speed ratio.

## C. Experiments / parameters
Recirculating water channel (test section 0.6 m x 0.6 m x ...), single blade NACA0018, Re_c = rho R omega c/mu = 50,000 (as printed), incoming velocity 0.14-0.70 m/s to vary lambda; time-resolved PIV at mid-span (1000 Hz) and loads; POD analysis. c/D = 0.2 (stated).

## F. CFD: none.

## H. Findings
Six stall stages (attached, shear-layer growth, vortex formation, upwind stall, downwind stall, reattachment); time scales best collapsed with convective time; deep dynamic stall at lambda <= about 2.5 for c/D = 0.2; most of the aerodynamic work occurs in shear-layer growth and vortex formation. Limits the validity of low-order models at low-to-intermediate lambda (introduction).

## Engineering verdict
MEDIUM. Not cyclorotor, but gives a convective-time criterion for dynamic-stall events that helps choose CFD time step and tell when a quasi-steady low-order model will fail.

## What we should test
Express our cyclorotor's blade-passing event in convective times (c/U_rel) to check the time-step resolves the shear-layer growth stage.
