# PAPER_0202: Wind-Tunnel Tests of a Cyclogiro Rotor

## A. Bibliographic
- **ID**: PAPER_0202
- **Title**: Wind-Tunnel Tests of a Cyclogiro Rotor
- **Authors**: John B. Wheatley and Ray Windler
- **Year**: 1935 (May)
- **Venue**: NACA Technical Note No. 528
- **DOI**: none (NACA report; no DOI)
- **URL**: https://ntrs.nasa.gov/citations/19930081270 ; PDF https://ntrs.nasa.gov/api/citations/19930081270/downloads/19930081270.pdf
- **Type**: technical report (experiment)
- **Full-text access status**: FULL TEXT (OCR text; some numerals garbled, flagged below)
- **Institution**: NACA Langley Memorial Aeronautical Laboratory (USA)
- **How verified**: NTRS API record 19930081270 (NACA-TN-528); OCR text read for text sections; figures not inspected.

## B. Objective
Experimentally test an 8-ft diameter, 8-ft span cyclogiro rotor in the NACA 20-ft tunnel (1934): effect of blade motion on forces in static lift and forward flight, and force-power relations; compare with the TN-467 theory.

## C. Design architecture
- Blades: 4 (Apparatus)
- Span 8 ft (2.44 m), diameter 8 ft (R = 4 ft = 1.22 m); chord 0.312 ft (3.74 in, 0.095 m) -> c/R = 0.078
- Airfoil: NACA 0012 modified, mean camber line an arc of 9-ft radius (matched to blade path)
- Pivot: ball bearings at 0.25 chord (blades statically balanced about it, lead nose weight)
- Blades attached to shaft by 7 arms; spar/rib/silk-paper construction
- Pitch: eccentric link rods at trailing edge; max blade angle limited by geometry to 'about [OCR illegible] deg'; amplitude alpha_A of 20 deg is mentioned in Discussion
- Tip speeds 74.5, 96.5, 150 ft/s (22.7, 29.4, 45.7 m/s) static; 150 ft/s for forward flight; mu = 0.20-0.50
- Re, endplates: not reported / none (blades on arms). Solidity derived: 4c/(pi R) approx 0.10

## D. Equations
Coefficients (Eq. 1-4, clean OCR): Cx = X/(rho Omega^2 R^3 s), Cz = Z/(rho Omega^2 R^3 s), Cp = P/(rho Omega^3 R^4 s), mu = V/(Omega R). Lift per horsepower L/hp = 550 Cz/(Omega R Cp) (Discussion). Assumed machine constants for performance estimate: rotor loading W/(2Rs) = 5.0 lb/sq ft, Cz = 0.05, parasite torque added CPT = 0.0012(1+mu^2) full scale vs measured model tare 0.0040(1+mu^2). Validated qualitatively against TN-467 theory.

## E. Pitch mechanism
Double-eccentric mechanism: two circular eccentrics rotatable relative to the rotor axis and to each other, giving any eccentricity magnitude (amplitude) and direction (phase) below maximum; link rods to blade trailing edges (Apparatus). Phase angle epsilon measured from horizontally upstream to point of maximum blade angle.

## F. CFD / numerical method
Not applicable.

## G. Experiments and results (with source location)
- Static lift: max lift per horsepower about 23.8 lb/hp at 100 ft/s tip speed vs about 50 lb/hp for an airplane propeller at 10 deg pitch, 100 ft/s (Discussion, p. 9).
- Resultant force direction off the commanded direction by a small angle when alpha_A = 20 deg (OCR '10' may be 1 deg - uncertain); Magnus effect on shaft suspected.
- Boundary effect: 7 percent force increase when force direction rotated from along to across tunnel axis (p. 3-4).
- Forward flight: Cz primarily a function of phase epsilon; Cp changes slowly with epsilon and rapidly with alpha_A, so alpha_A sets Cx and Cp (Discussion).
- Blade profile drag coefficient CD0 not constant: rises to 0.04 at mu = 0.50 (Comparison); possibly due to blade oscillation (compare Katzmayr).
- Predicted machine performance 'not encouraging': vertical ascent needs 0.15 hp/lb (6.67 lb/hp); at 6.67 lb/hp max speed about 106 mph; at 10 lb/hp speed range 29-77 mph; min glide angle about 25 deg (autorotation).
- Accuracy: forces +/-0.1 lb, torque +/-0.6 lb ft; coefficient tolerances given for Cz, Cx, Cp (OCR ambiguous). No jet-boundary/blockage correction.

## H. Findings and limitations
- Confirms sinusoidal pitch parametrisation and that amplitude/phase decouple thrust magnitude and direction.
- Profile drag assumption was wrong; oscillating-airfoil effects identified as the key unknown, long before modern CFD.
- Limits: tare subtraction ignores blade-arm interference; low chord (c/R = 0.078, high AR about 25) so not comparable to modern c/R 0.5-0.8 designs; heavy parasitic structure.

## Engineering verdict
Highly relevant historical benchmark. Static lift/hp 23.8 lb/hp is a useful datum but not directly comparable (low solidity, c/R 0.078).

## Design implications
Thin blades at low c/R gave poor efficiency vs modern c/R about 0.5-0.65 (0206, 0209). Sinusoidal amplitude/phase control confirmed as a workable thrust-vector control scheme. Expect strong CD0 growth with unsteadiness.

## What we should test
Measure zero-net-thrust (tare) power of our rotor vs rpm to capture the oscillating-airfoil drag penalty (the quantity TN-528 found mis-predicted).
