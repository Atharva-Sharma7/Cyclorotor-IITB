# PAPER_0206: Hovering efficiency optimization of the cycloidal propeller with end plates

## A. Bibliographic
- **ID**: PAPER_0206
- **Title**: Hovering efficiency optimization of the cycloidal propeller with end plates
- **Authors**: Han Zhen Li, Yu Hu, Lai Zhang, Hong Bo Sun, Xu Chao Zhang
- **Year**: 2025 (arXiv v1, 30 Dec 2025)
- **Venue**: arXiv:2512.24258 [physics.flu-dyn] (preprint, CC BY 4.0)
- **DOI**: 10.48550/arXiv.2512.24258 (arXiv DOI; not in Crossref)
- **URL**: https://arxiv.org/abs/2512.24258 ; HTML https://arxiv.org/html/2512.24258v1
- **Type**: preprint (experiment + URANS CFD)
- **Full-text access status**: FULL TEXT (read via arXiv HTML through a summarising fetch tool; local PDF download was corrupted; values transcribed from that extraction, not re-read from figures - medium confidence)
- **Institution**: Northwestern Polytechnical University, China (inferred from author Yu Hu's OpenAlex record; affiliation not read from the page)
- **How verified**: arXiv abstract page fetched (authors, date, licence); arXiv HTML fetched and extracted; preprint, not peer reviewed.

## B. Objective
Determine the optimal end-plate configuration (rotating vs stationary, thin vs thick) and blade aspect ratio, chord/radius and pitch amplitude for cycloidal-propeller hover efficiency (figure of merit, FM).

## C. Design architecture
- Rotor diameter 450 mm (R = 225 mm); 4 blades (Sec V.2)
- Airfoils NACA0020 and NACA0015 (Table 2)
- C/R swept; best C/R = 0.65 -> chord about 146 mm (derived, not stated)
- Aspect ratio swept 1.5-3.0 (2.5-3.0 for best cases)
- Pitch amplitude tested 10-50 deg (V.2), 10-40 deg (V.3); optimum 40 deg
- End plates: removable; rotating or stationary; thin 2 mm, thick 25 mm with rounded edge; blade-tip clearance 4 mm
- Drive: brushless motor max 3 kW, 3:1 planetary reducer, speed limited to 2000 rpm
- Re order 10^5 (exact value, rpm per case, solidity, pivot, mean pitch, pitch phase: not reported)

## D. Equations
No numbered equations (Sec I / nomenclature): CT = T/(rho A omega^2 R^2); CQ = Q/(rho A omega^2 R^3); T = sqrt(Fh^2 + Fv^2); Q = Qb + Qe (blade + end plate); FM = (T/P) sqrt(T/(2 rho A)) = PL sqrt(DL/(2 rho)); PL = T/P; DL = T/A (as transcribed by the fetch tool). Validity: hover, incompressible. Validated: CFD vs experiment for cases C9N, C9D (Fig. 6), no quantitative error metric.

## E. Pitch mechanism
Four-bar control mechanism with control rod and eccentric (Fig. 1); sinusoidal pitch. Pivot location and phase not reported.

## F. CFD / numerical method
ANSYS Fluent, incompressible URANS, PISO, 2nd-order upwind/central, 2nd-order implicit time; SST with low-Re correction, y+ <= 1 (no wall functions). Sliding mesh with three levels (fixed, revolving, pitching blocks), no remeshing; structured mesh, half-span with mid-plane symmetry; about 240 chordwise x 54 radial cells per pitching domain; 4-7 million cells total; far field >= 20 D radially, >= 20 spans axially; 1500 time steps per cycle (stated Courant about 3); number of revolutions not reported.

## G. Experiments and results (with source location)
Six-component balance (X,Y resolution 0.3 N / 0.88 N; torque 0.06 N m) in a hall >= 10 m from walls. Results: best without end plates FM = 0.54 (C15N, AR 2.5, NACA0020). Rotating double plates best FM = 0.64 (C16D, AR 3.0, Table 2/Fig 8). Stationary thin plates: SC10D (AR 1.5) FM about 0.64, equal to C16D (Table 3/Fig 11). Stationary thick plates: max FM = 0.72 at AR 3.0 (SC16DT, Table 4/Fig 15); for AR >= 1.5 FM nearly independent of plate thickness. Optimum C/R = 0.65 and pitch 40 deg with or without plates (Table 1/Fig 7). NACA0020 better without plates, NACA0015 better with plates. FM falls with lower AR everywhere, less so with stationary plates.

## H. Findings and limitations
- End plates give a large gain (0.54 -> 0.72, +33 percent FM); stationary > rotating (no wetted friction torque); thick rounded > thin.
- Optimum pitch 40 deg and C/R 0.65 agree with UMD (Benedict 2010/2013: 40 deg, c/R 0.5-0.8).
- Limitations: symmetric sinusoidal pitch only (no asymmetric pitching tested); no stated pivot; no CFD error metric; Courant about 3 is high; preprint.

## Engineering verdict
Highly relevant; strongest recent end-plate dataset. Supports end plates, 4 blades, 40 deg, C/R about 0.65.

## Design implications
Fit stationary thick rounded end plates; AR 1.5-3 workable (AR 1.5 allows shorter, lighter blades). A stationary end plate requires the pitch/drive linkage to pass through it.

## What we should test
Replicate: stationary thin vs thick plate at C/R 0.65, pitch 40 deg, same rpm; measure FM. Test AR 1.5 vs 3.
