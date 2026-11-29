# CycloDrone-M2: CAD v21.1 → v21.3 comparison and effect on the CFD results

_Prepared 27 Nov 2026 from branch cad-v21_3 (latest commit 7927bf2). Old = CAD v21.1 rev 6, the basis of the Fluent report of 27 Nov. New = CAD v21.3, built and checked in AutoCAD on 27 Nov. Nothing in the old report, runs or figures was changed; this is a new file._

## 1. Bottom line

- The rotor's aerodynamic shape is identical: 4 × NACA 0015, chord 70 mm, radius 110 mm, span 250 mm, pivot at 25 % chord, crank 25 mm, rod 115.08 mm (pin centres), offset 14 mm, shaft Ø20 × 17.5. The pitch schedule is unchanged at +45.70° / −27.13°.
- So every Fluent run stays valid: the same mesh, the same UDF and the same pitch law apply to v21.3.
- What changed is the speed (2480 ± 25 → 2495 ± 10 rpm, thrust quoted at 2485 rpm), the mass (505.1 g → 525.6 g CAD, 535.7 g expected build) and parts outside the blade section (linkage, bearings, frame, drive details).
- Rescaled by rpm² / rpm³, the Fluent design point gives 14.57 N at 2485 rpm, 0.1 % from the v21.3 design value of 14.58 N, and 398 W shaft at 2495 rpm, 3.2 % below the v21.3 basis of 411 W. The A2 re-runs at 2485 and 2495 rpm will replace these scaled numbers.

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
| Module mass | 505.1 g (CAD solids + catalogue parts) | 525.6 g CAD; 535.7 g expected build | cyclorotor_v21_3_mass_breakdown.csv; design_point_v21_3.json |
| Rotating mass | 216.4 g | 227.2 g | mass breakdown CSV |
| Thrust, central / low edge | 14.55 / 13.09 N at 2480 rpm | 14.58 / 13.14 N at 2485 rpm | design_point_v21_3.json |
| T/W, central / low edge | 2.937 / 2.642 | 2.775 / 2.501 | design_point_v21_3.json |
| Mass limit for low-edge T/W 2.5 | — | ≈ 536.0 g (0.3 g spare) | 13.14 N ÷ (2.5 × 9.80665) |
| Eccentric static pre-set | 12.4 mm | 11.0–11.6 mm (nominal 11.3), trimmed on the rig | cad/v21_3/CHANGES.md items 8–9 |
| Working offset at speed | 14.0 mm at 2480 rpm | e_eff 14.0–14.4 mm at 2495 rpm (trim gate) | cad/v21_2/CHANGES.md §3 fix 2 |
| Envelope | 331.8 × 312.5 × 465.6 mm | 331.8 × 312.5 × 454.5 mm | cad/v21_3/CHANGES.md item 3 |
| CAD solids / static overlaps | 83 / not reported | 108 / 0 (0 collisions over 8 × 36 positions) | cad/v21_3/CHANGES.md |
| Drawings | v21.1, 9 sheets | v21.3, 9 sheets | cad/drawings/CycloDrone-M2_RevV21.3/ |
| BOM, prototype | Rs 85,239 | Rs 90,347 + 11 lines to quote | docs/research/BOM_v21_3.csv |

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

## 5. Mass, part by part

| Mass | v21.1 (g) | v21.3 (g) | Change (g) |
|---|---|---|---|
| CAD solids (geometric) | 476.6 | 490.0 | +13.4 |
| Purchased parts | 28.5 | 35.7 | +7.2 (panel film adhesive) |
| Module total (CAD) | 505.1 | 525.6 | +20.5 |
| Rotating | 216.4 | 227.2 | +10.8 |
| Expected build (estimated build items + 0.3 g balance) | — | 535.7 | basis of T/W |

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
| Design point FL-F2ext, 2480 rpm, 0.5° × 12 it | Yes: same geometry, mesh, UDF and pitch law | Speed only. Scaled: 15.33 N 2D → 14.57 N 3D at 2485 rpm (−0.1 % vs 14.58 N); 265.3 W 2D (221.3 aero + 44.0 pitching) → 398 W shaft at 2495 rpm (−3.2 % vs 411 W) | A2: re-run at 2485 and 2495 rpm, same settings |
| Design studies (offset, chord, blades, pivot) at 2480 rpm | Yes | They compare options at one speed; a 0.6 % speed change does not change the ranking | Keep as they are |
| Code-to-code check, 2284 rpm (Fluent vs OpenFOAM) | Yes | Independent of the design speed and of the mass | Keep |
| Time-step check (1° vs 0.5°) | Yes | Numerical check; geometry unchanged | Keep |
| Speed scaling (rpm² / rpm³ within 1.4 %) | Yes | This is what justifies the rescaling above | Keep |
| Wind run W3 (3 m/s, 2480 rpm) | Yes | Speed differs by 0.6 %; the wind was along the thrust axis (updraft case) | Re-label only |
| FM and the force-direction offset φ₀ (9–10°) | Yes | Both depend on shape, pitch law and speed only | Keep |

- The changed parts (rods, crank pins, bushings, retainers, spar stops, cartridge, frame, drive) sit outside the 2D blade section. They change mass, structure and assembly, not the blade aerodynamics. Their small blockage was never in the 2D CFD; it is covered by the 3D factor band (k_T 0.90–1.00, k_P 1.15–1.55), which is unchanged.
- The eccentric pre-set changed (12.4 → 11.0–11.6 mm static), but it is set so that the working offset is 14.0–14.4 mm at 2495 rpm. The CFD ran at exactly 14.0 mm, the bottom of that window, so for thrust it is the conservative end.
- Mass changes T/W, not thrust: 14.58 N ÷ (0.5357 kg × 9.80665) = 2.775; 13.14 N ÷ the same = 2.501.

## 7. Still open in v21.3

- Low-edge T/W 2.501 is on the 2.5 line (≈ 0.3 g spare to 536.0 g). Every gram added at build must be weighed against it.
- Rotor vibration: the 10 % separation is not met in the 26 Nov model; a modal tap test (BT-5b) must come before any spin (tools/fea/rerun_2026_11_26/modes/README.md).
- Crank pin-exit edge and crank-to-spar bond: fail screening as drawn; FE re-run in progress (cad/v21_3/CHANGES.md items 8–9, 13–14).
- Eccentric limit speed with the 115.08 mm rod: 2621–2672 rpm against 2756 rpm needed; a 113.5 mm rod is being checked in OpenFOAM (cad/v21_3/CHANGES.md item 6). If adopted, the rod length — and so the pitch law — changes, and the Fluent design point would need a new run.
- Motor at the high-power edge: 42.8 A, 103 % of the 41.4 A peak rating (read as 10 s). BT-11 decides.
