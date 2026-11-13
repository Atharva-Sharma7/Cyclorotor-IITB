# CFD VALIDATION PLAN

Version 0.2, 2026-11-07 (v0.2: solver changed to OpenFOAM v2606 per team decision to use open-source tools; criteria unchanged). Companion to `CFD_methodology.md` (stages, settings, budget). Tags: [FT] full text · [ABS] abstract only · [FIG~] value must be read from a figure · [CALC] our calculation · [CFD] a published simulation result · [EXP] a published measurement · [HYP] hypothesis / to be checked · [WEB] web page.

## 1. Principle
Validation here means: our OpenFOAM 2D URANS set-up (v0.2; was Fluent in v0.1) reproduces published cyclorotor hover results to a stated tolerance *at the same geometry*, and the remaining difference (mostly 3D) is turned into a correction band. Because 2D CFD cannot reproduce end-plate and tip effects [FT 0208: 2D efficiency +18 % vs 3D closed, +54 % vs 3D open], we do **not** require absolute agreement with 3D experiments; we require (a) agreement with a 2D simulation of the same case by an independent group (code-to-code), (b) correct trends against experiment, (c) a documented, bounded absolute offset to experiment.

## 2. Which benchmark data are actually available

| Source | Geometry available | Data available as numbers | Data only in figures | Usable for |
|---|---|---|---|---|
| **Irwin, Toal, Krishna 2026** (arXiv 2603.08277, 2608.20951) [FT] | R = 150 mm, c = 80 mm (c/R 0.53), span 200 mm, 4 blades (1 to 4 tested), NACA 0015, pitch approx sinusoidal +/-45 deg from a 4-bar linkage, 24 rpm in water, Re_c about 3e4, k = c/(2R) = 0.27 (arXiv HTML 2026-11-07). **Pitch-axis position not stated** in the text read. | 2D URANS (Fluent, SST, overset, 0.18 deg/step) baseline 4-blade: **FM 0.39, thrust 3.00 N, torque 0.49 N m**; optimised aerofoil FM 0.65, 3.52 N, 0.37 N m [CFD 0309 Table 3]. PIV mean throughflow ratio 4 blades baseline 0.44 (PIV) vs 0.41 (their low-order model); 1 blade 0.22 [EXP 0309 Table 2]. Experimental FM gain of the optimised aerofoil +14 % at 24 rpm, 4 blades; single-blade load changes +16 % (peak Q1), +33 % torque coefficient (Q3) [EXP 0308]. | Absolute measured thrust, torque and FM (their Fig 16); phase-averaged force traces; PIV fields. | **Primary** (V1): same geometry class as ours, same solver and model, Re within the range of the low end of ours, measured hover data from a force sensor and PIV. |
| **Benedict 2010 thesis** (PAPER_0101) [FT] | R = 76.2 mm, c = 33.0 mm (1.3 in; c/R 0.43), span 159 mm, 4 blades (also 2, 3, 5), NACA 0015/0010/0006, pivot 25 % c, symmetric 25 to 45 deg and asymmetric top/bottom (45T/25B, etc.), 400 to 2,000 rpm, Re_c < 27,000. Passive four-bar (link dimensions in Fig 2.6, not extracted). | Vehicle-level: quad cyclocopter 1.91 N per rotor at 1,800 rpm, PL 0.076 N/W, 4-blade, c = 1.3 in, span 6.25 in, 40 deg symmetric, structure power 10 % of total [EXP]. Twin: 1.5 N per rotor, 0.062 N/W, thrust vector about 30 deg off vertical. BEMT within 10 to 15 % of the measurements. Trends in text (below). | CT and CP versus rpm, amplitude, pivot, blade count (Figs 2.15 to 2.53). Need digitising [FIG~]. | **Secondary** (V2): trend and CT/PL level at Re 2.5e4, the thrust-phase angle. |
| **Li et al. 2025** (arXiv 2512.24258) [FT, medium confidence, values from an HTML extraction] | D = 450 mm (R = 225), 4 blades, NACA 0020/0015, c/R 0.65 (c about 146 mm), AR 1.5 to 3, 40 deg, up to 2,000 rpm, Re about 1e5; end plates thin/thick, rotating/stationary. Pivot, rpm per case, mean pitch, phase not reported. | FM: no plates 0.54 (C15N); rotating double plates 0.64 (C16D); stationary thick 0.72 (SC16DT, AR 3). | Thrust and power curves (Figs 6 to 15). | **Tertiary** (V3): the experimental FM level and the 2D-to-3D factor; not a CFD validation case (geometry incomplete). |
| Xisto et al. 2015 IAT21-L3 cyclogyro (PAPER_0306) [FT] | R = 0.5 m, 6 blades NACA 0016, c = 0.3 m, span 1 m, pivot 35 % c, +36 / -39 deg, four-bar L2/L3/L4 given | Only in earlier papers by the authors (not in our notes); Re 1.3e4 to 1.3e6 as printed | Thrust and power versus rpm on log-log plot | Not selected: data not in hand; use as a method precedent only (SA power within about 10 %). |
| Stasko et al. 2022 fan (PAPER_0310) [FT] | 4 blades NACA 0012, fan in duct | LDA velocity profiles, "satisfactory" validation, no numbers | profiles | Not selected: no thrust/power data. |
| Dekterev et al. 2018 (PAPER_0208) [FT] | D = 1.2 m, c = 0.3 m | CFD only (no experiment) | | Source of 2D/3D ratios only. |
| Wheatley and Windler NACA TN-528 (PAPER_0202) [FT] | historical rotor | not reviewed here | | Possible extra check if time. |
| Sheldahl and Klimas SAND80-2114 (PAPER_0315) [FT] | NACA 0015 sections | Cl, Cd 0 to 180 deg tables, Re >= 1e4 | | V0 sanity of the mesh only (static). |

Honest summary: only **Irwin** gives enough geometry plus quantitative reference data for a 2D URANS case today. Because Irwin used Fluent, our OpenFOAM reproduction is a cross-code check, which is stronger evidence than a same-code repeat. The experimental *absolute* values for Irwin and Benedict need figure digitising ([FIG~], expect +/-5 % reading error). The pitch-axis location of the Irwin rotor and the four-bar dimensions of Benedict's rotor are open items.

## 3. Validation cases

### V0. Verification (code and set-up, not physics)
- **V0a Kinematics closure.** Logged blade angle versus prescribed (target `tools/cyclo` function and a pure sinusoid): max error < 0.05 deg; angle after 10 revolutions equals start within 0.01 deg. (Drift failed in a published case [FT 0310].)
- **V0b Pure rotation.** Rotating ring with blades at zero pitch (no pitching) in quiescent air: torque from the pressure field equals shaft power from drag within 2 %, no spurious thrust (|F|/(mean drag force) < 1 %). Tests sliding-interface noise.
- **V0c Symmetry.** Rotate the pitch phase by 90 deg: results identical to < 0.5 % (4-fold symmetry). Phase 45 deg: |F| equal within 1 %, force direction rotated by 45 +/- 1 deg. This test is the numerical basis for the thrust-vector evidence.
- **V0d Static airfoil.** NACA 0015 in a steady freestream at Re 1e5, alpha 0 to 10 deg, same mesh recipe and SST/transition SST: Cl slope and Cd vs Sheldahl and Klimas [FT 0315] within 15 %; y+ < 1 (checks near-wall resolution and the transition model). [HYP] their Re coverage at 1e5 must be confirmed.

### V1. Irwin et al. hover cyclorotor (primary)
- **Geometry:** R = 150 mm, c = 80 mm, b = 200 mm, 4 blades, NACA 0015, pitch +/-45 deg sinusoidal (and the four-bar variant if the linkage can be reconstructed), pivot at 25 % c as baseline with 35 % c as sensitivity [HYP: unstated in the text read].
- **Fluid and speed:** **water** (rho 998 kg/m^3, mu 1.0e-3 Pa s), 24 rpm: Omega = 2.513 rad/s, U_tip = 0.377 m/s, Re_c = 3.0e4 [CALC]. Period 2.5 s. For the air runs of our rotors the same Re similarity makes the dimensionless results (CT, FM) directly comparable.
- **Check of the reference numbers [CALC]:** A = 2 R b = 0.06 m^2; CT = 3.00 / (998 x 0.06 x 0.377^2) = 0.35; P_ideal = 3.00^1.5 / sqrt(2 x 998 x 0.06) = 0.474 W; P = Q Omega = 0.49 x 2.513 = 1.23 W; FM = 0.385, matching the published 0.39. So the table values are for the 200 mm span (per-span CFD scaled) and the FM definition is the standard one.
- **Mesh and set-up:** Medium mesh recipe of the methodology (y+ < 1), the grid/time-step study repeated here (this is the validation case for the independence studies: 1 deg to 0.18 deg). The Irwin CFD used about 800 k cells (overset) and 0.18 deg/step [FT 0308]; ours uses about 250 k nested sliding cells.
- **Outputs compared:** cycle-mean thrust, torque, FM, CT, CQ; phase-averaged per-blade Fy(psi) and torque(psi) shape (location and height of the main peak, secondary peak); mean throughflow ratio (mean velocity through the rotor over U_tip, definition to be copied from [FT 0309]; target 0.44 PIV, 0.41 their model) [HYP: definition TBC].
- **Acceptance (code-to-code against their 2D URANS):** thrust, torque each within +/-10 %, FM within +/-0.04 absolute; peak azimuth within 5 deg; throughflow ratio within +/-15 % of 0.44 [HYP thresholds, set by the spread between two Fluent set-ups and the 7 % error of their own model].
- **Acceptance (against experiment, after digitising Fig 16 of 2603.08277):** same sign of error as the published CFD-to-experiment offset, which is "thrust and torque over-predicted, FM under-predicted" in the mesh study (qualitative, [FT 0308 per fetch], ambiguous whether this was CFD vs experiment or mesh vs mesh); absolute difference reported, goal < 30 % on thrust [HYP]. Relative: the optimised-vs-baseline FM change must have the right sign (+14 % measured).
- **Sensitivity:** SST vs transition SST vs SA; pivot 25 / 35 %; Tu 0.1 / 1 / 5 %.

### V2. Benedict 4-blade rotor (secondary)
- **Geometry:** R = 76.2 mm, c = 33.0 mm, b = 159 mm (6.25 in, set 2), 4 blades, NACA 0015, pivot 25 % c, 40 deg symmetric sinusoid; cases at 1,200, 1,500 and 1,800 rpm. Re_c = Omega R c / nu: 1,500 rpm gives 2.6e4 [CALC], consistent with "Re < 27,000" [FT 0101].
- **Cases:** (i) 40 deg symmetric; (ii) 30 and 45 deg symmetric; (iii) 45T/25B asymmetric (pitch angles at the top/bottom of the circle), 70 deg peak-to-peak; (iv) 30T/50B; (v) pivot 12.5 / 35 / 45 %.
- **Data to extract [FIG~]:** CT, CP (or power loading) versus rpm and amplitude, Figs 2.15 to 2.53 of [FT 0101]. One numeric point already in the text: UMD quad-cyclocopter rotor 1.91 N at 1,800 rpm, PL 0.076 N/W, A = 2 R b = 0.0242 m^2: CT about 0.32 [CALC], FM about 0.44 if the power is shaft power [CALC, assumption]. The rotor listed there is NACA 0010 per the text (discrepancy with NACA 0015 in Ch. 2 flagged in the note).
- **Trend tests from the text (all [EXP FT 0101], need only monotonic behaviour from CFD):**
  1. CT rises with amplitude up to 45 deg without stall; 45 deg gives the highest thrust; 40 deg gives the best power loading for 4-blade NACA 0015.
  2. 4-blade NACA 0015: PL ranking NACA 0015 > 0010 > 0006 (airfoil thickness), thrust insensitive to section.
  3. Asymmetric: PL improves as the top angle increases up to 45T/25B, then drops at 50T/20B; 30T/50B gives the highest thrust and the lowest PL.
  4. Pivot axis: thrust falls monotonically as the axis moves aft; PL peaks at 35 to 45 % for 40 deg symmetric, 25 % for 45T/25B.
  5. CT is constant with rpm; thrust and lateral force scale with rpm squared.
  6. Thrust phase angle phi = atan(Ty/Tz) rises with rpm and blade number; about 30 deg for the twin rotor.
- **Acceptance:** all six trends reproduced (rank-order, not magnitude); CT after the Section 4 correction (methodology) within +/-25 % [HYP]; phi within +/-10 deg [HYP]; the crossover (best amplitude 40 deg for PL) within one 5 deg step. Note the thesis' own BEMT was within 10 to 15 % [EXP vs model, FT 0101], so +/-25 % for 2D CFD is a deliberately modest target.

### V3. Li et al. FM level and the 2D-to-3D factor (tertiary)
- 2D case at c/R = 0.65, R = 225 mm, 4 blades, 40 deg, NACA 0015, 2,000 rpm (Re about 1e5), pivot 25 % c [HYP, unstated]. Compute FM_2D.
- Factor k_FM = FM_exp / FM_2D with FM_exp = 0.54 (no plates), 0.64 (rotating plates), 0.72 (stationary thick plates); compare with the FT 0208-derived 0.84 for closed ends and 0.4 to 0.5 for open ends (methodology Section 4) [CALC].
- Output: the empirical 2D-to-3D band to use in the report. No pass/fail; the criterion is that the band exists and is documented.
- Caveat: values come from an HTML extraction by a fetch tool (medium confidence) [FT 0206 note]; re-read the paper's tables before final use.

## 4. Independence studies (run on V1 and the baseline design)

| Study | Levels | Quantities | Criterion |
|---|---|---|---|
| Grid | about 100 k / 200 k / 400 k (r = 1.41) | mean T, Q, P, FM, phi_T, peak force | GCI_fine < 3 %; 0.5 <= p <= 2.5 |
| Time step | 1 / 0.5 / 0.25 deg (+ 0.18 deg final) | same | change < 1 % between the two finest |
| Domain | 10 R / 20 R / 40 R | same | change < 1 % between the two largest |
| Inner iterations | 5 vs 10 | same | < 0.5 % |
| Cycle statistics | revolutions 8 to 12, 13 to 17 | same | consecutive revolutions < 1 % for 3 revolutions |
| Turbulence | SST / transition SST / SA | same | report band; no pass/fail |
| Inlet turbulence | Tu 0.1 / 1 / 5 % | same | < 2 % or report |

## 5. Uncertainty quantification: GCI (Roache; Celik et al.)

Reference procedure: I. B. Celik, U. Ghia, P. J. Roache, C. J. Freitas, H. Coleman, P. E. Raad, "Procedure for Estimation and Reporting of Uncertainty Due to Discretization in CFD Applications", ASME J. Fluids Eng. 130(7), 078001 (2008). Original GCI: P. J. Roache, "Perspective: A Method for Uniform Reporting of Grid Refinement Studies", J. Fluids Eng. 116(3), 405-413 (1994); book: Roache, *Verification and Validation in Computational Science and Engineering*, Hermosa (1998). Formulas below are the published Celik et al. steps, written from memory of that paper and to be checked against the paper before the report is issued [HYP on transcription]; the same GCI approach is used in the cyclorotor IDDES study [FT 0307] (GCI 0.81 % and 2.46 % on C_PF) and recommended for VAWT work [ABS 0302].

Steps (three grids, h1 < h2 < h3; phi = the quantity, e.g. mean thrust):
1. Representative cell size for 2D: h = (A_domain / N_cells)^(1/2) (for non-uniform mesh use the area-weighted value; in 3D, (V/N)^(1/3)).
2. Refinement ratios: r21 = h2/h1, r32 = h3/h2. Use r >= 1.3.
3. Differences: eps21 = phi2 - phi1, eps32 = phi3 - phi2; s = sign(eps32/eps21).
4. Apparent order p from the fixed-point iteration:
   p = (1/ln r21) * | ln|eps32/eps21| + q(p) |,  q(p) = ln( (r21^p - s) / (r32^p - s) ).
   (q(p) = 0 if r21 = r32.) If eps32/eps21 < 0 the convergence is oscillatory: report the spread instead of a GCI, or use the "min over" method of Celik. If p > 2.5 or the ratio is near 1, cap p at 2 (or use the formal order).
5. Extrapolated value: phi_ext^21 = (r21^p phi1 - phi2) / (r21^p - 1).
6. Errors: approximate relative error e_a^21 = |(phi1 - phi2)/phi1|; extrapolated relative error e_ext^21 = |(phi_ext^12 - phi1)/phi_ext^12|.
7. Fine-grid convergence index: GCI_fine^21 = F_s e_a^21 / (r21^p - 1), with F_s = 1.25 for three or more grids (3.0 for two grids).
8. Asymptotic range check: GCI32 / (r21^p GCI21) should be about 1 (0.95 to 1.05 was used in [FT 0307]; Celik et al. only require "about 1").

Temporal GCI: use the same formulas with h replaced by dt (time-step ratio 2).

**Total numerical uncertainty (for the report):**
U_num = sqrt( U_grid^2 + U_dt^2 + U_domain^2 + U_stat^2 ), where U_grid = GCI_fine (as a fraction of phi), U_dt from the time-step study, U_domain = the 20 R to 40 R change, U_stat = standard deviation of the cycle means over the averaging window (use 3 to 5 revolutions; use the standard error). The model-form uncertainty (turbulence, transition, 2D) is **not** in U_num; it is stated separately as the spread SST/transition/SA and the 2D-to-3D band (methodology Section 4).

**Validation uncertainty** (ASME V&V 20 style, [HYP] cite as ASME V&V 20-2009, not read): E = S - D (simulation minus data); U_val = sqrt(U_num^2 + U_input^2 + U_D^2); comparison error E is judged against U_val. U_D for digitised data = 5 % (assumed reading error) plus the published sensor uncertainty where stated (Benedict: thrust resolution 0.1 mN, torque 0.175 mN m [FT 0101]; Li: balance resolution 0.3 / 0.88 N, torque 0.06 N m [FT 0206]). U_input comes from the pitch-schedule tolerance (+/-0.5 deg on amplitude changes thrust by about [HYP; run a +/-1 deg sensitivity]).

## 6. What to report (checklist for the Stage 2 document)
1. Case table: geometry, kinematic function (plot of theta(psi) from CFD log vs target), rpm, fluid, Re, reduced frequency, solidity (state the convention: sigma = N c / (2 R) vs N c / (2 pi R) differ [flag from FT 0101]).
2. Mesh: zone diagram, cell counts, y+ histogram, first-layer height, growth ratio, interface sizes, quality metrics.
3. Solver: version (Ansys 2026 R1, v261), models, schemes, step size, inner iterations, residual and force convergence criteria, number of revolutions and the averaging window.
4. Independence: tables for grid (h, phi, p, phi_ext, e_a, GCI), time step, domain, with plots of F(psi) overlaid.
5. Validation: V1 table (ours vs published CFD vs measured, with percent error and validation uncertainty), V2 trend table, V3 correction factor.
6. Results for each candidate: T (per span, and 3D with band), P, FM, T/P, force ripple, peak pitch moment, thrust direction phi_T, vector polar plot, F(psi) per blade and total, contours at 8 azimuths.
7. Thrust-vector evidence: |F| and phi_T versus phase (0 and 45 deg minimum) and versus amplitude (20, 30, 40 deg and 45T/25B), offset phi_T - phi_p versus rpm.
8. Limitations: 2D; no end plates or tip vortices; 512 k cap; URANS limits at deep dynamic stall (ranking reliable, absolute strength not [FT 0309]); unvalidated pivots; digitising uncertainty; web-sourced licence limits.
9. Data and reproducibility: journals, UDF source, mesh files, raw force histories, hash and date.
10. Plan to close the loop: bench-test calibration of k_T and k_P (build-and-test plan).

## 7. Decision rules after validation
- V1 passes and V2 trends pass: use the 2D CFD for ranking and report the band as in the methodology.
- V1 passes but V2 trends fail: rank only on terms consistent in V1; flag the pitch-schedule-sensitive conclusions (asymmetry, pivot) as unvalidated.
- V1 fails (> 15 % off the published 2D FM): check kinematic closure, interface, y+, pivot position, TE shape; repeat with SA; if still off, report offset, ask whether it is the missing pivot data (V1 uses 25 % c as an assumption).
- Neither passes by 16 Nov: switch to the low-order model for the thrust numbers, with 2D CFD kept for flow-physics illustration only, and say so.

## 8. Open items (blocking or relevant)
1. Pitch-axis position and pitch function details of the Irwin rotor (read their experimental section and Fig 3/4). Without it V1 carries a +/-5 % unexplained spread [HYP].
2. Digitise 2603.08277 Fig 16 (absolute thrust, torque, FM) and the Benedict CT/CP figures; cost 0.5 day.
3. Re-read the Celik et al. formulas from the paper itself before submission.
4. Check the sign and axis conventions between `tools/cyclo` and OpenFOAM (psi origin, rotation sense).
