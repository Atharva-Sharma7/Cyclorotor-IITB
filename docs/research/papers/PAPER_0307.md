# PAPER_0307 - Wang & Shi (2026): Unsteady vortical flows and wake dynamics of two-bladed cycloidal rotors using IDDES at low Reynolds number

**Relevance: DIRECTLY cyclorotor (3D, small scale, Re_c 1.6e4-4.3e4 - essentially our regime).**

## A. Bibliographic
- ID: PAPER_0307
- Title: Unsteady Vortical Flows and Wake Dynamics of Two-bladed Cycloidal Rotors using Improved Delayed Detached Eddy Simulation at Low Reynolds Number
- Authors: Y. Wang (Jiangsu Univ. of Science and Technology), L. Shi (Jiangsu University)
- Year: 2026 (received Feb 2026, online 8 June 2026). Venue: Journal of Applied Fluid Mechanics 19(8), 1944-1965
- DOI: 10.47176/jafm.19.8.4351 (Crossref verified; OpenAlex OA)
- URL: https://www.jafmonline.net/article_2943_6e82873a32b95af115de1c414a1849cb.pdf
- Type: journal article, open access
- Full-text status: **FULL TEXT** (PDF downloaded and text-extracted; methodology section read in full, results skimmed)
- Institution: Jiangsu University of Science and Technology; Jiangsu University (China)

## B. Objective
3D IDDES study of flow structures, force-generation regions and wake turbulence of a 2-bladed cycloidal propeller at advance coefficients 0.10-1.88.

## C. Design / parameters (Table 1)
| Parameter | Value |
|---|---|
| Blades | 2 |
| Profile | NACA0015 |
| Chord c | 0.0495 m |
| Radius R | 0.076 m (c/R = 0.65) |
| Span | 0.1 m (derived from s/c = 2.02; the table cell was garbled) |
| Pitching amplitude | 35 deg (table order; pitch law sinusoidal, phase lag 90 deg) |
| Pivot | 0.25 c from leading edge |
| Inflow U0 | 1, 3, 5, 7, 9 m/s |
| Rotation n | 600, 1200 r/min |
| Advance coefficient | 0.10-1.88 |
| Re (resultant velocity based) | 1.6e4 - 4.3e4 |

## D. Equations (as read; extraction lost Greek symbols)
- Eq 1-2: incompressible continuity and N-S. Eq 3-11: SST k-omega based IDDES (Shur et al. 2008), hybrid length scale min(...) - model constants not reproduced here; see paper p. 1946.
- Eq 12: advance coefficient lambda = U0 / (omega R) (reconstruction from the definition text).
- Eq 13: sinusoidal pitching theta = theta_amp * sin(psi + phase) (reconstruction; symbols garbled).
- Eq 14-16: Grid Convergence Index (Richardson/Roache form): r = h_coarse/h_fine, p = ln(|f3-f2|/|f2-f1|)/ln(r), GCI = 1.25 |e|/(r^p - 1) (reconstruction of standard form; page 1947).
- Validity: low-Re, small rotor, SI units as above.

## F. CFD method in detail
- Software: **STAR-CCM+** (commercial FVM), 3D incompressible, IDDES based on SST k-omega, sliding mesh with three interfaces.
- Spatial scheme: bounded central differencing; second-order implicit time.
- Domain: rectangular; **inlet 10R upstream, outlet 50R downstream, top and bottom walls 10R from the centre**.
- Mesh: trimmed cells with prism layers (stretching 1.15), two local wake refinement regions. Three meshes (Table 2): **6,518,282 / 13,857,409 / 18,335,882 cells**; prism layers 55/65/70; blade surface target 5e-4/4e-4/3e-4 m. y+ mostly < 0.7, most of surface < 0.25 (mesh 2).
- GCI on time-mean propulsive-force coefficient: C_PF 0.380, 0.385, 0.402 (assumed mesh 1,2,3 order, extraction of Table 3 ambiguous), refinement ratios 1.85 and 1.90, GCI 0.812% and 2.46%, convergence ratio about 0.963 (inside 0.95-1.05 asymptotic range). Resolved/total TKE ratio also checked.
- Time step: **1 deg of rotor rotation per step**, convective Courant < 1 on most of the blade surface; time-step, turbulence intensity, convergence and inner iterations verified in earlier work (Shi et al. 2022b, not read).
- **15 complete rotations** simulated; last five cycles used and shown repeatable (small cycle-to-cycle variation remains).
- Inlet: uniform velocity with synthetic turbulence from experimental TI and length scale; pressure outlet.
- Validation: 2D SST results and 2D SA-gamma-Re_theta results (Lind et al. 2014) compared against; "good agreement" with experimental and computational data is claimed; per-quantity percent errors were **not extracted by me**.

## G. Experiments
Compared against published data (Lind et al., Benedict et al. series cited); no new experiments.

## H. Findings and limitations
Force-generation regions symmetric for the rotor, asymmetric per blade; production area expands for lambda < 0.31; wake deflection strongest at lambda = 0.10; higher n gives more energetic wake and TKE. Limitations: 2 blades, advance flight only (U0 >= 1 m/s, not hover), very costly.

## Engineering verdict
HIGH as the current state-of-practice example in our Re regime; the cell counts (6.5-18 M) are far beyond a student license or a 16 GB laptop, so use it as a reference for what the 2D/coarse 3D models omit (3D vortex structure, wake), not as a recipe.

## Design implications
Span-to-chord s/c = 2.02 was chosen to limit end effects (citing Baldan & Guardone 2025 for AR >= 1); our s/c = 3.7 is comfortably above that. Note their c/R = 0.65, close to our 0.6.

## What we should test
Take 1 deg/step and 15 revolutions as the upper-cost 3D reference; use a 2D/2.5D run to reproduce the per-azimuth propulsive and power curves.
