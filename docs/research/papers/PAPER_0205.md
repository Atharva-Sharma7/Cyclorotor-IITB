# PAPER_0205: Aerodynamics Analysis of Cycloidal Rotor

## A. Bibliographic
- **ID**: PAPER_0205
- **Title**: Aerodynamics Analysis of Cycloidal Rotor
- **Authors**: Hu Yu, Tang Jiwei, Song Bifeng
- **Year**: 2012
- **Venue**: 28th International Congress of the Aeronautical Sciences (ICAS 2012), paper 015
- **DOI**: none
- **URL**: https://icas.org/ICAS_ARCHIVE/ICAS2012/PAPERS/015.PDF
- **Type**: conference paper (analytical model + validation)
- **Full-text access status**: FULL TEXT
- **Institution**: School of Aeronautics, Northwestern Polytechnical University, Xi'an, China
- **How verified**: Downloaded PDF from ICAS open archive; pdftotext; read in full (5 pages).

## B. Objective
Present a blade-element model derived from McNabb's model but with a Leishman-Beddoes (LB) state-space dynamic stall model, validate against hover experiments, and study chord and pitch-amplitude effects.

## C. Design architecture
All computations for a 4-bladed micro cyclorotor; chords 0.015, 0.020, 0.025 m; pitch amplitude 25, 30, 35, 40 deg; airfoil, radius, span, pivot, rpm, Re: not reported in text (validation data from refs [1],[2]: Hu 2006 and SNU Hwang et al. 2005).

## D. Equations
- Eq. (1) thrust A = sqrt(AZ^2 + AX^2); Eq. (2) power P = sum over azimuth of D*Vt*N (D blade drag, Vt tangential speed, N blade number) [symbols partly garbled in extraction].
- Eq. (3) induced velocity V_induced = Thrust / (2 rho Const A) (momentum theory with empirical Const).
- Eq. (4) CD = CD0 + CL^2/(pi AR Eff).
- Empirical constants: Const = 0.26-0.55, Oswald factor Eff = 0.6-1.5 'according to statistics of experimental data' (Sec 2.3). Validity: hover; constants tuned to data. Validated against refs [1,2] thrust/power vs rpm (Fig. 2, 'coincide well', no error metric).

## E. Pitch mechanism
Eccentric with offset distance and offset azimuth angle (Sec 2). Sinusoidal assumed.

## F. CFD / numerical method
Not CFD. LB dynamic stall + blade element + iterative induced velocity (dichotomy).

## G. Experiments and results (with source location)
Model results (Sec 3, Fig. 3): efficiency (power loading) best at 25 deg pitch amplitude, then 30, 35, 40 deg; thrust at a given rpm grows with amplitude; for a given thrust smaller amplitude needs higher rpm -> higher mechanical loss and bending moment, so an aero-structure-mechanism optimum is needed. Blades stay unstalled even at 40 deg because induced downwash is comparable to tangential speed (a single high-AR blade stalls before 20 deg). Longer chord -> more thrust, power loading drops slightly with chord; shorter chord needs much higher rpm.

## H. Findings and limitations
- Contradicts UMD (Benedict: power-loading optimum 40 deg, 25 deg lowest) and 0206 (CFD+experiment optimum 40 deg). Likely cause: comparison conditions (equal rpm vs equal thrust), reduced-order model, no 3D or mechanical-loss accounting; authors themselves say the true optimum needs structural/mechanical coupling.
- Constants Const and Eff are fitted; no error metric.

## Engineering verdict
Moderate. Useful reduced-order-model template (LB + BEM); the 25 deg result should be treated as model-specific.

## Design implications
Do not assume low amplitude is better in total-system terms; mechanical loss and centrifugal load rise as rpm rises.

## What we should test
Sweep amplitude 25-45 deg at CONSTANT THRUST (not constant rpm) and include motor/mechanical power to see if the optimum shifts.
