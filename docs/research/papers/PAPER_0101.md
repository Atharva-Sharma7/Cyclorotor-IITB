# PAPER_0101 - Benedict (2010) PhD thesis: Fundamental understanding of the cycloidal-rotor concept for MAV applications

## A. Bibliographic
- ID: PAPER_0101
- Title: Fundamental Understanding of the Cycloidal-Rotor Concept for Micro Air Vehicle Applications
- Author: Moble Benedict (advisor: Inderjit Chopra)
- Year: 2010
- Venue: PhD dissertation, University of Maryland, College Park (Dept. of Aerospace Engineering)
- DOI: none (handle only). Handle: https://hdl.handle.net/1903/11257
- URL: https://drum.lib.umd.edu/handle/1903/11257 ; PDF file Moble_umd_0117E_11828.pdf (16.8 MB)
- Type: thesis
- Full-text access: FULL TEXT (open access on DRUM; downloaded and text-extracted 2026-11-07)
- Institution: University of Maryland (Alfred Gessow Rotorcraft Center)
- Metadata verification: DRUM landing page (title/author/year/advisor/abstract) + OpenAlex record (green OA, handle). No DOI exists, none invented.
- Page numbers below are the printed thesis page numbers visible in the extracted text; "approx" where only the nearest page marker was seen.

## B. Objective
Experimentally and analytically establish design principles for an efficient, flight-capable MAV-scale cyclorotor: parametric hover tests (rpm, airfoil, flexibility, pitch amplitude symmetric/asymmetric, pitch-axis location, blade number at constant chord and at constant solidity), PIV flow-field study, a nonlinear aeroelastic model, and two tethered-hover cyclocopters (twin and quad).

## C. Design architecture (test rotor, Ch. 2 Sec 2.2, pp. 77-79)
| Item | Value (original) | SI |
|---|---|---|
| Rotor diameter / span | 6 in / 6 in (set 1); span 6.25 in (set 2) | 0.1524 m / 0.1524 m; 0.159 m |
| Radius R | 3 in | 0.0762 m |
| Blade chord | 1 in (set 1); 1.3 in (set 2); also 0.86 in and 0.65 in (constant-solidity tests) | 25.4 mm; 33.0 mm; 21.8 mm; 16.5 mm |
| c/R | 0.43 for 1.3 in chord (text, Sec 2.3 virtual camber) | - |
| Blade count | 2, 3, 4, 5 | - |
| Airfoils | NACA 0015, 0010, 0006; reverse NACA 0010; 6% flat plates with 5 deg LE (and LE&TE) wedge; flat plates 1/2/3% thick; LE wedge 12, 8, 5, 3 deg | - |
| Pivot (pitch axis) | 25% chord baseline (Sec 2.3); tested 12.5, 25, 35, 45, 57.5% | - |
| Pitch mechanism | passive crank-rocker four-bar; pitch link from blade (aft of pitch axis) to an offset disk, offset L2 sets amplitude (Fig 2.6, p. 80-81) | - |
| Pitch amplitude | 25, 30, 35, 40, 45 deg symmetric; asymmetric top/bottom combos (30T40B ... 50T20B, 70 and 80 deg peak-to-peak) | - |
| Endplates | carbon-fiber (Ch. 5); transparent Plexiglass endplates used for PIV; blades pitched on bearings at root and tip endplates; hollow carbon shaft | - |
| RPM | 400-2000 rpm tested (Sec 2.2) | 41.9-209 rad/s |
| Reynolds number | chord Re < 27,000 stated (Sec 2.3); 25,000 used for 2-D CFD | - |
| Solidity | defined sigma = Nb*c/(2R) in the constant-solidity section; but the "0.21 for 4 blades" statement (Sec 2.3 blade-number) only matches Nb*c/(2*pi*R) for c = 1 in (my calculation: 4*1/(2*pi*3)=0.212). The thesis uses two different conventions - flag. | - |
| Rotor mass | 78 g (3-bladed twin-cyclocopter rotor); 95 g (4-bladed quad rotor) (Ch. 5, p. 225) | - |
| Instrumentation | thrust resolution 0.1 mN, torque 0.175 mN-m, 1000 samples/s, 5 s averages, 3 repeats, rpm resolution about 30 rpm | - |
Earlier UMD rotor (Ref [63] in thesis): 450 g, 1200 rpm max, 50 g max thrust, tare about 75% of power. New rotor: tare about 10% (p. 83ish, Fig 2.10; conclusions say 10-15%).

## D. Equations
1. Eq 2.1 (approx p. 83-84): T_res = sqrt(Tz^2 + Ty^2). Tz vertical, Ty lateral force (N). Measured resultant agreed with this when the assembly was rotated by the phase angle.
2. Eq 2.2: phi = atan(Ty/Tz), thrust phase angle from vertical (deg). Rises with rpm and with blade number.
3. CT and CP (Sec 2.3 text, no numbers captured; extraction dropped Greek symbols): CT = T/(rho*A*Omega^2*R^2), CP = P/(rho*A*Omega^3*R^3), with A = 2bR rectangular projected area (b span). RECONSTRUCTION of garbled extraction; A = 2bR confirmed in the related journal paper (PAPER_0103 nomenclature in OpenAlex abstract).
4. Eqs 2.3-2.9 (pp. 122-123): same-thrust argument for blade count. T ~ N*Omega^2 for identical blades, so Omega1/Omega2 = sqrt(N2/N1) (Eq 2.4); induced power taken equal for equal thrust and disk area; profile powers P01, P02 compared in Eqs 2.5-2.8 (symbols garbled in extraction, not transcribed here); the result (Eq 2.9, trend line in Fig 2.35) is that total power at constant thrust falls with increasing Nb. Assumes no blade interference and identical blades. Validity: matched 2-, 3-, 4-blade data at 80/90/100 g; the 4-to-5-blade gain was smaller than predicted (interference).
5. Virtual camber: local incidence angle at chord position x: alpha_x = atan(x/R) approx x/R; velocity varies along chord; equivalent camber-line slope dy/dx = x/R (Sec 2.3, Figs 2.36-2.39). Angle of attack evaluated at 3/4 chord. For c/R = 0.43 NACA 0015 pivoted at quarter chord: virtual camber about 5.3% chord and virtual incidence about 6.1 deg (read from Ref [72] in thesis, Fig 2.39; value as stated in text).
6. Solidity: sigma = Nb*c/(2R) (constant-solidity section).
Experimental validation: BEMT thrust predictions within 10-15% of measured (Fig 2.32a, 35 deg).

## E. Pitch mechanism
Entirely passive crank-rocker four-bar (Fig 2.6, Fig 5.8-5.9): pitch link attached to the blade aft of the pitch axis, other end riding an offset disk (offset L2 sets amplitude). The max pitch angle occurs with a small phase delay from 90/270 deg azimuth (Fig 2.7). Rotating the offset direction by the thrust phase angle vectors the thrust: on the twin cyclocopter the offset was rotated 30 deg so the resultant thrust was vertical (Sec 5.3). Only friction losses; rotor structure power about 10% of total.

## F. CFD / analysis methods
- 2-D CFD of NACA 0006/0010/0015 at Re = 25,000 (Figs 2.27-2.28) to explain airfoil thickness trend: thicker sections keep higher L/D over a wider angle-of-attack range; NACA 0006 collapses post-stall.
- BEMT with virtual camber (3/4-chord alpha) for the asymmetric-pitch analysis (Fig 2.45).
- Chapter 4: FEM beam aeroelastic model and multibody (MBDyn) model, indicial unsteady aerodynamics, single and double-multiple streamtube inflow. Details not extracted in this note beyond the abstract (see PAPER_0106).

## G. Experimental results (hover; all from Ch. 2 text unless noted)
- Force scaling: Tz, Ty both vary as rpm^2; CT constant with rpm; CP rises slightly with rpm. Lateral force is comparable to vertical force; thrust vector tilts with rpm (about 30 deg from vertical at the twin rotor operating point, 26-40 deg range of axis labels on the quad Fig 5.19 - treat as approximate).
- Pitch amplitude: CT rises with amplitude to 45 deg without stall (NACA 0010 3-blade showed a small drop 40 to 45). Power loading optimum is 40 deg for most cases; 45 deg always gives max thrust; 25 deg lowest power loading. For 4-blade NACA 0006/0010, 40 and 45 deg PL similar at disk loading > 40 N/m^2; for 4-blade NACA 0015, 40 deg > 45 deg.
- Absence of stall explained by PIV: induced velocity 60-70% of blade rotational velocity (Ch. 3), lowering effective alpha; also pitch-rate stall delay and leading-edge vortex seen in PIV (Fig 3.9).
- Airfoils (3-blade, c=1 in): NACA 0010 gives max thrust at all amplitudes; reverse NACA 0010 had about 25% higher PL at the highest disk loading at 25 deg; thrust insensitive to section at Re < 27,000. LE wedge: moderate sharpening (about 5 deg) best; 3 deg worst PL. Thickness (2- and 4-blade, c=1.3 in): PL ranking NACA 0015 > 0010 > 0006 across amplitudes.
- Flexibility: bending/torsional stiffness (Table 2.1): EI = 0.190 (NACA), 0.400 (6% plate), 0.026 (3% plate), 0.008 (1% plate) N-m^2; GJ = 0.252, 0.122, 0.010, 0.004 N-m^2. Centrifugal force about 20x aerodynamic force. 6% plate gave up to 40% more thrust than 1% plate; at the max thrust of the 1% blade, 6% blade PL about 80% better. Cause: nose-down torsion from centrifugal force with c.g. aft of pitch axis. Higher pitch amplitude reduces the loss.
- Blade number (c=1 in, so solidity scales): PL improves with blade number; 4- and 5-blade best; gain from 4 to 5 marginal (solidity about 0.21 by the thesis's convention). Thrust per blade highest for 2 blades. Thrust vector tilt grows with blade number.
- Constant solidity (chords 1.3, 0.86, 0.65 in on 2, 3, 4 blades, span 6.25 in): 2-blade rotor gave highest thrust and PL at 40 deg; fewer, larger-chord blades advantageous.
- Asymmetric pitching (4-blade NACA 0015, c=1.3 in, 70 deg pk-pk): PL improves as top angle is raised vs bottom up to 45T25B, then drops at 50T20B (probable stall); 30T50B gives highest thrust but lowest PL. 80 deg pk-pk case: same conclusion. 2-blade optimum was 40T30B. Thrust decreases as top angle increases.
- Pitch axis (4-blade NACA 0015, 40 deg symmetric): thrust falls monotonically as axis moves aft; power falls faster so PL rises; best PL at 35-45% chord for symmetric 40 deg; for 45T25B best at 25% (35% slightly lower, 45% much lower). Conclusion: optimum 25-35% chord, kinematics dependent; for max thrust pivot near the leading edge.
- Optimum: 4 blades, 1.3 in NACA 0015, 45T25B, pitch axis 25% chord. PL "comparable to" a 9 in dia, sigma 0.137 conventional micro-rotor at same disk loading (Sec 2.4, Fig 2.54); abstract says slightly higher.
- Vehicles (Ch. 5): twin cyclocopter 280 g, 15x6x6 in, two 3-blade rotors (6 in, 1 in chord, 40 deg), 5:1 bevel gears, 75 W outrunners, 300 g total thrust at 2000 rpm; per-rotor 1.5 N at PL 0.062 N/W (Fig 5.16). Quad cyclocopter 809 g, four rotors of 4 blades (text: NACA 0010, 1.3 in chord, 6.25 in span, 40 deg symmetric), 250 W outrunner, 1800 rpm, 1.91 N per rotor, PL about 0.076 N/W (12.7 lb/hp); structure power 10% of total. Note: Ch. 2 optimum is NACA 0015 but the quad text states NACA 0010 - discrepancy in source.

## H. Findings and limitations
- Single 6 in rotor, bench-scale; chord Re < 27,000; results about 4 decades below UAV-scale Re.
- Passive four-bar gives imperfect sinusoid (phase delay); actual vs ideal kinematics matters for lateral force.
- Different solidity conventions; one NACA 0010 vs 0015 inconsistency (above).
- Power loading numeric values are mostly in figures (Figs 2.15-2.53) that were not digitised in this note.

## Engineering verdict: HIGHLY RELEVANT
Best single open source for MAV-scale cyclorotor design rules.

## Design implications
Start at 40 deg pitch amplitude, asymmetric 45 deg top / 25 deg bottom, pivot 25-35% chord, 4 blades (or 2 blades at constant solidity), c/R about 0.4+, rigid blades (stiff in torsion), thick symmetric airfoil (NACA 0015-like), light carbon endplates, low-friction bearings; plan for thrust tilt (rotate pitch offset about 30 deg).

## What we should test
1. Pitch amplitude sweep 25-50 deg, symmetric vs 45T/25B on our blades.
2. Pivot location 25/35/45% chord.
3. 2 vs 3 vs 4 blades at fixed solidity.
4. Blade torsional stiffness (carbon vs printed) vs rpm.
5. Thrust phase angle vs rpm; tare power with blades removed.
