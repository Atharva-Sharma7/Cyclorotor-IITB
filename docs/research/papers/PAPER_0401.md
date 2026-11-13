# PAPER_0401 - Parsons 2005, MS thesis, Univ. of Maryland (cycloidal rotor for MAV)

## A. Bibliographic
- ID: PAPER_0401
- Title: Investigation and Characterization of a Cycloidal Rotor for Application to a Micro-Air Vehicle
- Author: Eric Shawn Parsons (advisor Inderjit Chopra)
- Year: 2005. Venue: M.S. thesis, Dept. of Aerospace Engineering, University of Maryland, College Park
- DOI: none. Handle: http://hdl.handle.net/1903/3068
- URL: https://drum.lib.umd.edu/handle/1903/3068 (PDF umi-umd-2875.pdf, 4.23 MB)
- Type: master's thesis. Institution: University of Maryland
- Full-text status: OPEN, full text read (pdftotext of the DRUM PDF; page numbers are the thesis's own). Greek symbols were lost in text extraction, so equations are partly reconstructions (marked R).
- How verified: OpenAlex record + DRUM landing page + full PDF read.

## B. Objective
Determine viability of a ~150 mm cycloidal rotor for a MAV: analytical model (wind-turbine/streamtube + indicial aero) plus experiments on blade number, pitch amplitude, rpm; conceptual 240 g twin-rotor "cyclo-MAV".

## C. Design architecture
- Gen 1 rotor (Belloli & Sirohi design): 6 blades, diameter 6 in (152.4 mm), span 6 in (152.4 mm), chord 1 in (25.4 mm), NACA 0010, two "star" end plates + cage + shaft (p.58-59).
- Gen 2 rotor: same rotor size; 1 in (25.4 mm) stainless steel tube joins the end plates; two bearings per end plate on a continuous non-rotating centre shaft (fixed-fixed); pitch mechanism moved outside the rotor; amplitude infinitely variable 0-40 deg by changing crank length L2 (p.70-71). Tested at 10/20/30/40 deg, 0-1200 rpm; also 3 blades. Motor Hacker B20 36S via brass gears at 1/4 motor speed (p.65).
- Blades: pre-preg carbon wrapped on foam core, aluminium matched mould, cured 1 h at 177 C; aluminium stubs at each blade end clamp into fastening blocks (p.62-64). Pitch axis = quarter chord.
- Linkage geometry of the experimental (gen 1) rotor, Table 3.1 (p.41): L1 = 2.3307 in (59.20 mm), L2 = 0.180120 in (4.575 mm), L3 = 2.36935 in (60.18 mm), L4 = 0.4262 in (10.83 mm). My interpretation (footnote p.37, inversion of the mechanism): L1 = blade orbit radius, L2 = eccentricity (crank), L3 = connecting rod, L4 = blade pitch arm.
- Cyclo-MAV (Ch.6): 3 blades, carbon quarter-chord spar acting as pitch pivot, 3-arm carbon end frame + carbon ring, FIXED offset mechanism set to +/-30 deg, whole rotor rotated by servos to vector thrust. Weights Table 6.1 (p.105): electronics 27 g (10.9 %), LiPo 1500 mAh 50 g (20.3 %), motors 47.8 g (19.3 %), servos 12.5 g (5.1 %), rotors combined 91.3 g (37.0 %), structure 18.5 g (7.49 %), total 247.1 g. Needs >=1650 rpm for 125 g thrust per rotor, 1875 rpm for margin. Comparison conventional MAV (Table 6.2): rotor system+swashplate only 11 %.

## D. Equations
- Ideal pitch (Eq 3.13, p.35): theta = -theta_max sin(psi - phi) (R: Greek lost), psi = Omega t (3.14), phi = eccentricity phase angle.
- Four-bar (Eqs 3.18-3.25, p.37-39): law of cosines on diagonal BD, d^2 = L1^2 + L2^2 - 2 L1 L2 cos(theta2) (R); then angles of L3, L4 from triangle BCD (two assembly cases). Velocity/acceleration from loop closure r1 e^{i th1}+r2 e^{i th2}+r3 e^{i th3}+r4 e^{i th4}=0 (3.26), omega3, omega4 (3.31-3.32), alpha3, alpha4 (3.33-3.34).
- MY CHECK (labelled reconstruction, not from the paper): solving circle intersection with Table 3.1 lengths gives blade angle 90 - 26.5 to 90 + 24.4 deg, reproducing the thesis' stated -26.11 / +24.07 deg asymmetry to within ~0.4 deg. First-order rule: sin(pitch amplitude) ~ L2/L4 = 0.4226 -> ~25 deg. Amplitude is set by crank / pitch-arm ratio; rod length mostly sets asymmetry and phase.

## E. Pitch-control mechanism
Passive crank-rocker four-bar. Fixed offset bearing eccentric to rotor axis; its angular position sets thrust direction (p.60). A rotating disk on the offset bearing carries link rods to the blade trailing edges. Gen 1: offset fixed, new machined part per amplitude. Gen 2: external sliding offset.
- Advantages: passive (no actuator power), light, simple. Non-sinusoidal asymmetry (larger pitch at psi=0 where downwash from other blades reduces alpha) judged beneficial (p.42). Max pitch lags offset direction by ~10 deg (p.42, 84); optimum "eccentricity" +9 deg at 30 deg pitch, +15 at 40.
- Disadvantages: thesis states (p.25) a simple four-bar works in hover but cannot give forward-flight blade motion; individual blade control needed.
- Failure modes actually hit (p.66-69): vibration an order of magnitude above thrust, natural frequency ~800 rpm in cantilever stand; free end plate twisted relative to driven end (set screws); wrong rod lengths gave 0/+20 deg instead of +/-10; dowel pins slipped out of disk (large imbalance); friction from dowel-slot and blade clamp blocks rubbing the end plates; each amplitude change needed new machining.
- Student manufacturability: linkage high (machined/3D-printed parts); hand-laid carbon/foam moulded blades are labour-intensive.

## G. Experiments/results
Six blades give more thrust than three but lower efficiency (wake interference); 30-40 deg pitch needed for MAV thrust; max figure of merit ~0.55, falling with rpm; downwash ~15 deg from vertical.

## H. Findings and limitations; verdict; implications; tests
- Limitations: 1200 rpm, 6-in rotor, low Re; extraction lost Greek letters.
- Engineering verdict: HIGH value (open full text, complete four-bar equations, real link lengths, weight table, failure list).
- Design implications: pick L4 from the desired amplitude via sin(A) ~ e/L4 (e.g. 35 deg with L4 = 20 mm -> e ~ 11.5 mm); keep rod L3 >> e; use shoulder screws/bearings not dowels; balance parts to 0.01 g; fixed-fixed shaft with tube between end plates; budget ~35-40 % of mass in rotors.
- What we should test: dial-gauge/encoder pitch-vs-azimuth on our linkage vs model; vibration sweep for first critical speed; 3 vs 4 blades.
