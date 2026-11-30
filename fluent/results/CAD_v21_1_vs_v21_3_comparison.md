# CycloDrone-M2: CAD v21.1 → v21.3 comparison and effect on the CFD results

_Prepared 27 Nov 2026 from branch cad-v21_3 (latest commit 7927bf2). Old = CAD v21.1 rev 6, the basis of the Fluent report of 27 Nov. New = CAD v21.3, built and checked in AutoCAD on 27 Nov. Nothing in the old report, runs or figures was changed; this is a new file._

_Updated 30 Nov 2026: the v21.3 column and the headline numbers now give the final values (CAD v21.3 with items 1-19, settled production-CFD anchor; `cad/v21_3/design_point_v21_3.json`). The geometry and CFD-validity sections are unchanged._

## 1. Bottom line

- The rotor's aerodynamic shape is identical: 4 × NACA 0015, chord 70 mm, radius 110 mm, span 250 mm, pivot at 25 % chord, crank 25 mm, rod 115.08 mm (pin centres), offset 14 mm, shaft Ø20 × 17.5. The pitch schedule is unchanged at +45.70° / −27.13°.
- So every Fluent run stays valid: the same mesh, the same UDF and the same pitch law apply to v21.3.
- What changed is the speed (2480 ± 25 → 2495 ± 10 rpm, thrust quoted at 2485 rpm), the mass (505.1 g → 530.8 g CAD, 540.9 g expected build) and parts outside the blade section (linkage, bearings, frame, drive details).
- Rescaled by rpm² / rpm³, the Fluent design point (F2ext, 2480 rpm) gives 14.57 N at 2485 rpm, 1.8 % below the final design value of 14.84 N (settled OpenFOAM production anchor), and 398 W shaft at 2495 rpm, 5.5 % below the final 421 W. A direct 2495 rpm Fluent hover run agrees with OpenFOAM within 0.4 % (2D thrust; `fluent/results/WIND0_HOVER_summary.json`).

## 2. Rotor geometry: unchanged

| Rotor parameter (CAD source) | v21.1 | v21.3 | Used in the CFD? |
|---|---|---|---|
| Blades, aerofoil, thickness (C211_N, C211_T) | 4 × NACA 0015 (t/c 0.15) | same | Yes: mesh |
| Pivot radius R (C211_R) | 110.0 mm | same | Yes: mesh |
| Chord (C211_C) | 70.0 mm | same | Yes: mesh |
| Span (C211_SPAN) | 250.0 mm | same | Yes: 2D → 3D scaling |
| Pivot position (C211_PIV) | 25 % chord | same | Yes: UDF |
| Crank / rod / offset (C211_CRANK, C211_ROD, C211_ECC) | 25.0 / 115.08 / 14.0 mm | same | Yes: UDF pitch law |
| Pitch range | +45.70° / −27.13° | same | Yes: UDF |
| Spar (C211_SPAR_RO / RI) | Ø8 × 6.4 mm | same | No (inside the blade) |
| Shaft (C211_SHAFT_RO / RI) | Ø20 × 17.5 mm CFRP | same | No |

## 3. Operating point and headline numbers

| Item | v21.1 (old report) | v21.3 | Source in cad-v21_3 |
|---|---|---|---|
| Rotor speed | 2480 ± 25 rpm (governor cap) | 2495 ± 10 rpm governed (2485–2505), watchdog 2515 | cad/v21_2/CHANGES.md §3 fix 1 |
| Speed for thrust and T/W | 2480 rpm | 2485 rpm (lowest governed speed); power at 2495 rpm | design_point_v21_3.json |
| Module mass | 505.1 g (CAD solids + catalogue parts) | 530.8 g CAD; 540.9 g expected build | cyclorotor_v21_3_mass_breakdown.csv; design_point_v21_3.json |
| Rotating mass | 216.4 g | 232.4 g | mass breakdown CSV |
| Thrust, central / low edge | 14.55 / 13.09 N at 2480 rpm | 14.84 / 13.83 N at 2485 rpm | design_point_v21_3.json |
| T/W, central / low edge | 2.937 / 2.642 | 2.797 / 2.607 | design_point_v21_3.json |
| Mass limit for low-edge T/W 2.5 | — | 564 g (23.2 g above the expected build) | 13.83 N ÷ (2.5 × 9.80665) |
| Eccentric static pre-set | 12.4 mm | 11.0–11.6 mm (nominal 11.3), trimmed on the rig | cad/v21_3/CHANGES.md items 8–9 |
| Working offset at speed | 14.0 mm at 2480 rpm | e_eff 14.0–14.4 mm at 2495 rpm (trim gate) | cad/v21_2/CHANGES.md §3 fix 2 |
| Envelope | 331.8 × 312.5 × 465.6 mm | 331.8 × 312.5 × 454.5 mm | cad/v21_3/CHANGES.md item 3 |
| CAD solids / static overlaps | 83 / not reported | 112 / 0 (0 collisions over 8 × 36 positions) | cad/v21_3/CHANGES.md |
| Drawings | v21.1, 9 sheets | v21.3, 9 sheets (8 drawings and a parts list) | cad/drawings/CycloDrone-M2_RevV21.3/ |
| BOM, component cost, prototype | Rs 59,177 | Rs 64,285 + 12 lines to quote | docs/research/BOM_v21_3.csv |

## 4. Major CAD changes v21.1 → v21.3

| # | Change | v21.1 | v21.3 | Why | Mass | In the CFD? |
|---|---|---|---|---|---|---|
| 1 | Bearing inner-ring spacer | none modelled | stepped Al 6061 spacer, 6.36 g | bearing pair spacing (v21.2) | +6.36 g | No |
| 2 | Panel adhesive | not booked | 100 g/m² epoxy film, 7.2 g | real panel build (v21.2) | +7.2 g | No |
| 3 | Rods | 1.5 mm CFRP, “±1 mm adjustable” | 2.0 mm QI CFRP, fixed, bonded | buckling SF 1.32 → 3.13 at 47.6 N | +1.92 g | No (pin-centre length unchanged) |
| 4 | Crank pins | threaded, 11/16/21/26 mm | plain, all 27.5 mm, bonded retainer collars | full bearing width; equal masses, no balance masses | +3.55 g (+0.26 g collars) | No |
| 5 | Pivot bushings | iglidur J (not an igus part) | igus XFM-0810-08, iglidur X, greased | p·v: J failed; X 1.31× greased on the peak | −1.11 g | No |
| 6 | Crank | no pin hole | Ø4 H7 hole | real fit (audit A07-006) | −0.63 g | No |
| 7 | Gearmotor mount | hung under the plate, unsupported | plate tab + window, bonded PA-CF cradle, pinion hub | it was bolted to nothing; shaft did not reach the pinion | +1.78 g cradle; −0.79 g shaft | No |
| 8 | Bearing cartridge | one piece, could not be fitted | separate bonded and bolted lower lug ring | assembly | +1.53 g ring; −0.20 g | No |
| 9 | Eccentric pin | plain dowel; M4 nut did not fit | turned pin, Ø7 collar, M3 tail, captive DIN 562 nut | clamp carries the moment | +0.36 g pin; +0.33 g nut | No (same pin axis) |
| 10 | Rotor axial location | retaining compound only | two Al rings trap the inner-ring stack; upper 61804 locating, lower floating | audit H20 | +0.67 g | No |
| 11 | Spar axial stops | spar could slide 5.5 mm | 8 bonded stop rings, end play 0.2 mm | rod tilt 1.7° → 0.06° | +0.72 g | No |
| 12 | Vehicle interface and frame joints | no mounting holes; 20 overlapping joints | 6 × M3 points; all plate holes; strut spigot joints; standoff plugs | buildable frame | −0.2 g net | No |
| 13 | Eccentric stop | M3 × 10 set screw (reach e 10.35) | M3 × 12 (reach e 10.0) | pre-set now 11.0–11.6 mm | +0.09 g | No |
| 14 | Mass recovery | — | cradle, tab, spigot bore, 88T pulley hub, collar tabs | offset the fixes | −4.70 g | No |

Later v21.3 items (28-29 Nov), also outside the blade section and not in the CFD: a Ø1.5 × 12 cross-pin through each crank and spar behind the bond, the spar run 3 mm below the crank face, a 12 mm wide crank ring, and an R0.5 radius in the turntable insert. With them the module reaches the final masses below.

## 5. Mass, part by part

| Mass | v21.1 (g) | v21.3 final (g) | Change (g) |
|---|---|---|---|
| CAD solids (geometric) | 476.6 | 495.1 | +18.5 |
| Purchased parts | 28.5 | 35.7 | +7.2 (panel film adhesive) |
| Module total (CAD) | 505.1 | 530.8 | +25.7 |
| Rotating | 216.4 | 232.4 | +16.0 |
| Expected build (estimated build items + balance masses) | — | 540.9 | basis of T/W |

The part ledger below is the state of 27 Nov, before the later items; the final masses per part are in `cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv`.

| Part (ledger row) | v21.1 (g) | v21.3 (g) | Change (g) | Status |
|---|---|---|---|---|
| BearingSpacer | 0.00 | 6.36 | +6.36 | new |
| CrankPin | 7.30 | 10.85 | +3.55 | changed |
| Rod | 8.63 | 10.55 | +1.92 | changed |
| GearmotorCradle | 0.00 | 1.78 | +1.78 | new |
| CartridgeLowerLug | 0.00 | 1.53 | +1.53 | new |
| ShaftPulley_2MGT_88T | 12.45 | 11.17 | -1.28 | changed |
| PivotBushing | 5.04 | 3.93 | -1.11 | changed |
| TurntableSpigot | 3.44 | 2.34 | -1.10 | changed |
| ServoOutputShaft | 0.98 | 0.19 | -0.79 | changed |
| Crank | 14.01 | 13.38 | -0.63 | changed |
| StrutCollar | 5.11 | 5.69 | +0.58 | changed |
| EccStop_SetScrew_M3x12 | 0.00 | 0.50 | +0.50 | new |
| EccStop_SetScrew_M3x10 | 0.41 | 0.00 | -0.41 | removed |
| AxialRing_Upper | 0.00 | 0.40 | +0.40 | new |
| SparStop_Lo | 0.00 | 0.36 | +0.36 | new |
| SparStop_Up | 0.00 | 0.36 | +0.36 | new |
| EccentricPin | 2.81 | 3.17 | +0.36 | changed |
| EccPinNut_DIN562_M3 | 0.00 | 0.33 | +0.33 | new |

## 6. Does this change the CFD results?

**No re-meshing and no UDF change is needed.** Shape and pitch law are identical; only the speed changes.

| Fluent result (old report) | Still valid? | Effect of v21.3 | Action |
|---|---|---|---|
| Design point FL-F2ext, 2480 rpm, 0.5° × 12 it | Yes: same geometry, mesh, UDF and pitch law | Speed only. Scaled: 15.33 N 2D → 14.57 N 3D at 2485 rpm (−1.8 % vs the final 14.84 N); 265.3 W 2D (221.3 aero + 44.0 pitching) → 398 W shaft at 2495 rpm (−5.5 % vs the final 421 W) | Checked by a direct 2495 rpm Fluent hover run: within 0.4 % of OpenFOAM (2D) |
| Design studies (offset, chord, blades, pivot) at 2480 rpm | Yes | They compare options at one speed; a 0.6 % speed change does not change the ranking | Keep as they are |
| Code-to-code check, 2284 rpm (Fluent vs OpenFOAM) | Yes | Independent of the design speed and of the mass | Keep |
| Time-step check (1° vs 0.5°) | Yes | Numerical check; geometry unchanged | Keep |
| Speed scaling (rpm² / rpm³ within 1.4 %) | Yes | This is what justifies the rescaling above | Keep |
| Wind run W3 (3 m/s, 2480 rpm) | Yes | Speed differs by 0.6 %; the wind was along the thrust axis (updraft case) | Re-label only |
| FM and the force-direction offset φ₀ (9–10°) | Yes | Both depend on shape, pitch law and speed only | Keep |

- The changed parts (rods, crank pins, bushings, retainers, spar stops, cartridge, frame, drive) sit outside the 2D blade section. They change mass, structure and assembly, not the blade aerodynamics. Their small blockage was never in the 2D CFD; it is covered by the 3D factor band (k_T 0.90–1.00, k_P 1.15–1.55), which is unchanged.
- The eccentric pre-set changed (12.4 → 11.0–11.6 mm static), but it is set so that the working offset is 14.0–14.4 mm at 2495 rpm. The CFD ran at exactly 14.0 mm, the bottom of that window, so for thrust it is the conservative end.
- Mass changes T/W, not thrust: with the final values, 14.84 N ÷ (0.5409 kg × 9.80665) = 2.797; 13.83 N ÷ the same = 2.607.

## 7. Status of the v21.3 open items (final, 30 Nov)

- Mass headroom: the low-edge T/W stays above 2.5 up to 564 g, 23.2 g above the 540.9 g expected build.
- Rotor vibration: the 10 % separation is not met in the 26 Nov model; a modal tap test (BT-5b) must come before any spin (tools/fea/rerun_2026_11_26/modes/README.md).
- Crank pin-exit edge and crank-to-spar joint: closed by FE (`docs/project/05_structures.md`): crank 1.85 / 1.80; cross-pin joint static 2.54, fatigue 3.29; crank pin 2.88 / 2.74 at Kf 1, with the fretting factor checked at inspection.
- Eccentric limit speed: met at nominal compliance; at +25 % compliance 2618–2718 rpm against 2756 rpm needed, handled by the compliance pull test and pre-set trim at commissioning. The rod stays 115.08 mm (the 113.5 mm option was not adopted), so the pitch law and the Fluent runs are unchanged.
- Motor at the high-power edge: about 600 W, 44.2 A, 107 % of the 41.4 A peak rating (read as 10 s); the motor bench test (BT-11) decides.
