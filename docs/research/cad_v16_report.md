# CAD v16: Flight-Module Layout, Carbon-Fibre Structure (AutoCAD Mechanical 2027)

Date: 2026-11-07. Supersedes the v15 layout (`cad_v15_report.md`, kept for history).
Status: **kinematics, vectoring and clearances verified in CAD. Module mass 436.7 g, giving T/W 2.80 at the 12 N design point.** Structural FEA is pending (§6).

## 1. Files
| File | Purpose |
|---|---|
| `cyclorotor_v16.lsp` | Standalone parametric AutoLISP/ActiveX model. Commands `CY16`, `CY16ANGLE`, `CY16VECTOR`, `CY16MASS`. Data functions `c16:build`, `c16:mass`, `c16:check`, `c16:pitch-range`, `c16:bbox` |
| `cad/cyclorotor_v16.dwg` | Saved model (rotor 0°, eccentric 0°), 51 solids on layer `C16_MODEL` |
| `cad/cyclorotor_v16.stp` | **STEP AP214**, 51 solids, for FEA/meshing (Gmsh, CalculiX, SALOME) and exchange |
| `cad/cyclorotor_v16.SAT` | ACIS solids |
| `cad/cyclorotor_v16_mass_breakdown.csv` | Per-part mass and material |
| `docs/research/figures/cad/v16_iso.png`, `v16_top.png`, `v16_front.png` | Views |
| `tools/cad/acad.py`, `tools/cad/grab.py` | Shell driver for the project AutoCAD MCP server functions; window capture |

## 2. Architecture and why it changed
**Problem found in v14/v15:** the stand-type layout needed a rotor support on the axis at the mechanism end. In the rod plane, though, the rods sweep through the axis region (a rod from the eccentric to a crank on the far side passes within about e of the centre). Between the spider and the crank plane, the rotating spars sweep the r = R cylinder. That support can therefore **never be tied to the frame**, which is why the v14 frame columns were unconnected.

**v16 solution:**
- The rotor is cantilevered from the **drive end**: two 6800 bearings sit in an Al cartridge on the upper side plate.
- A CFRP tube shaft runs down the rotor centre and stops at the lower spider hub, above the linkage.
- The mechanism end carries only stationary parts: the PA-CF gear turntable, which holds the eccentric pin, rotating on a 6800 bearing on a spigot of the lower side plate, and the servo underneath.
- Two 3-arm CFRP side plates are joined by three CFRP tube standoffs at r = 180 mm, outside the blade sweep (≈ 152 mm at 45° pitch [CALC]).
- The motor sits on the upper plate with a GT2 belt (60T/16T ≈ 3.75:1) to the shaft pulley.

## 3. Parameters (traceable to research)
| Item | v16 | Evidence |
|---|---|---|
| Rotor | 4 blades, R 110, c 70 (c/R 0.64), span 250, NACA 0015 | `design_recommendation.md` §2 [FT 0101, 0206] |
| Linkage | crank 25, e 14, rod 115.08 mm | validated solver; CAD pitch **+45.70° / −27.13°** |
| Blade | foam core (Rohacell-31 class) + 2-ply CFRP skin over an **8 × 6 CFRP tube spar** at 25 % c; 16.3 g shell + 9.4 g spar | stiffness needed [FT 0101, ABS 0107]; mechanical research |
| Pivots | polymer flange bushings (iglidur-class, UNVERIFIED) in both spiders | low mass for oscillating ±36° motion; ball bearings optional |
| Spiders | **1.5 mm CFRP**, hub r 14, arms 6 mm, rim ties 4 mm, bosses r 7 | sized to centrifugal load (§6) |
| Shaft | **CFRP tube 10 × 8** | torque 1.41 N·m → τ ≈ 12 MPa [CALC] |
| Side plates / standoffs | **2 mm CFRP** 3-arm plates; **CFRP tubes 6 × 4** | in-plane thrust loading |
| Cranks | 7075, 10 × 4 | fatigue minimum from mechanical research |
| Rods | CFRP strip 6 × 3 with eyes | rod load 17–46 N → σ < 3 MPa [CALC] |
| Turntable / pulleys | PA-CF printed (gear turntable, 60T webbed pulley); motor pulley Al | — |
| Purchased (mass carried as envelopes or adders) | MN4006-class motor 68 g, HS-5085MG-class servo 21.9 g, ESC 10, wiring 10, fasteners/adhesive 15, belt 2 | `component_catalog.csv` (partly UNVERIFIED) |

## 4. Verification (AutoCAD, model's own data functions)
| Check | Result |
|---|---|
| Build | 51 solids, no orphans (layer-based cleanup) |
| Pitch range | +45.70° / −27.13° (identical to v15 and the Python replica) |
| Clearance sweep, 5° steps: every moving part vs every fixed part, plus blade/spar/crank/pin/rod pairs between blades (incl. crank pins through other blades' rod layers) | **0 collisions** |
| Vectoring: eccentric 0/90/180/270°, 15° sweeps | pitch range invariant; **0 collisions** at every angle |
| Detector sanity | self-test T; designed clearances (blade–spar, shaft–plate) nil |
| Bounding box | 326 × 305 × 394 mm (incl. standoffs, motor, servo) |

## 5. Mass
| Material group | g |
|---|---|
| CFRP (plates, standoffs, spiders, spars, shaft, rods) | 159.5 |
| Motor (envelope at catalogue mass) | 68.0 |
| Blade shells (foam + skin) | 65.2 |
| Steel (bearings, pins) | 31.8 |
| Al (cartridge, hubs, spigot, motor pulley) | 22.5 |
| Servo (envelope at catalogue mass) | 21.9 |
| PA-CF (turntable, shaft pulley, pinion) | 15.2 |
| 7075 cranks | 12.4 |
| Polymer bushings | 3.1 |
| **Geometric total** | **399.7** |
| ESC 10 + wiring 10 + fasteners/adhesive 15 + belt 2 | 37.0 |
| **Module total** | **436.7 g** (rotating 187.6 g) |

- T/W at 12 N = 12 / (0.4367 × 9.80665) = **2.80** (requirement > 2.5). The minimum thrust for 2.5 is **10.7 N**.
- LOM-1 predicts 12 N at 1830–1880 rpm and 205–280 W shaft power (`aerodynamic_findings.md`).
- Mass history: v15 2193 → 707 g; v16 508 → **436.7 g** after load-based sizing of plates, spiders and pulley.
- Not included: 6800 bearing catalogue masses (modelled as solid steel rings, probably conservative); adhesive fillets; battery (rules unclear).

## 6. First-pass structural checks [CALC, hand calcs; FEA pending]
Operating point 1880 rpm (Ω = 196.9 rad/s), blade + spar 25.7 g, R = 0.110 m.
| Item | Load | Stress / deflection | Comment |
|---|---|---|---|
| Blade centrifugal | F = mΩ²R = **110 N per blade**, 55 N per spider boss | — | ≈ 20× aero load ([FT 0101] reports centrifugal ≈ 20× aerodynamic) |
| Spider arm 6 × 1.5 mm CFRP | 55 N tension | ≈ 6 MPa | large margin; stiffness and fatigue at bonded bosses govern |
| Spar 8 × 6 CFRP, span 250, simply supported, w = 438 N/m | M = 3.4 N·m | σ ≈ 100 MPa; δ_mid ≈ 1.3 mm (E = 130 GPa, spar only) | skin box will stiffen this a lot. Check blade-tip-to-spider clearance and pitch change under deflection |
| Shaft 10 × 8 CFRP, torque | T = 1.41 N·m | τ ≈ 12 MPa | OK |
| **Shaft as cantilever** (12 N thrust about 130 mm below the upper bearing) | M ≈ 1.6 N·m | σ ≈ 27 MPa; **δ_tip up to ≈ 3.5 mm (shaft alone, E ≈ 70 GPa)** | **Risk R6**: lower-spider lateral offset relative to the frame-fixed eccentric pin changes the effective eccentricity. The real rotor cage (4 spars + blades + 2 spiders) is far stiffer. Quantify with FEA. Fallbacks: 12 × 10 shaft (+5 g), or bearing spacing > 25 mm |
| 6800 bearing pair, 20 mm apart | ≈ 80 N radial each from the cantilever moment | — | C ≈ 1.7 kN class (UNVERIFIED) → long life |
| Rods / pins | 17–46 N | rod < 3 MPa, pin shear ≈ 6.5 MPa | CG on pivot axis ±1 mm keeps rods at the low end (mechanical research) |

## 7. Open items and next steps
1. **FEA** (open source): mesh `cyclorotor_v16.stp` with Gmsh and solve in CalculiX. Spider + spar + blade-skin cage under centrifugal + aero loads; shaft cantilever (R6); side plates.
2. Re-run the motor/belt/ESC selection against 1.1–1.4 N·m rotor torque (risk R2). The belt ratio fixes the motor rpm.
3. Verify the UNVERIFIED catalogue masses and replace the envelope masses.
4. Blade layup definition (ply count, foam, spar bond) and a coupon test plan for the build phase.
5. 3-blade variant (gate G1): expected about −30 g.
6. CFD (OpenFOAM) on the v16 geometry. **OpenFOAM is not yet installed in WSL** (checked 2026-11-07).

## 8. Lessons recorded
- Orthographic `-VIEW` with UCSORTHO=1 changes the UCS, so geometry built afterwards lands in the wrong plane. The model now forces `UCS World` and sets polyline normals explicitly.
- Reloading the LISP resets in-memory state. All solids live on layer `C16_MODEL`, which each build erases first.
- `STEPOUT` worked (selection, Enter, filename) but left a prompt open. It was cleared with Escape. Run interactive commands only through AutoLISP `(command ...)` and check `CMDACTIVE`.

## 9. Revision after FEA (2026-11-07, see `FEA_report_v16.md`)
- Main shaft 10 × 8 → **15 × 13 CFRP**; main bearings 6800 → **6802 (15 × 24 × 5)**; cartridge OD 29; hubs r 13.5; spider hub r 17. First cage mode 26 → 50.6 Hz (critical speed removed from the spin-up range); lower-hub deflection 1.38 → 0.39 mm.
- Side plates 2 mm solid → **6 mm CFRP sandwich (0.5/5/0.5)**, arms 20 mm, hub r 24. Frame first mode 57.9 Hz; eccentric misalignment 0.037 mm. **The module must be mounted at both side plates** (interface requirement).
- Re-verified in AutoCAD: 51 solids, 0 collisions (5° sweep at 0°, 15° sweeps at 90/180/270°). **Module 459.8 g → T/W 2.66 at 12 N** (minimum thrust for T/W 2.5: 11.3 N). DWG, STEP (51 solids) and SAT re-exported.
- Open: frame mode at 114 Hz near 4P (risk R7).

## 10. Revision after FEA part 2 (2026-11-07)
- Spiders 1.5 mm solid CFRP → **5 mm sandwich (0.5/4/0.5)**: removes the backward-whirl/1P coincidence found in the Campbell analysis (`FEA_report_v16.md` §10). Pivot bushings 4 → **8 mm** long (p·v 0.54 → 0.27 MPa·m/s).
- Re-verified in AutoCAD: 51 solids, pitch +45.70/−27.13°, **0 collisions** (5° sweep at 0°; 15° sweeps at 90/180/270°). **Module 457.3 g → T/W 2.68 at 12 N** (rotating 196.3 g). DWG, STEP (51 solids) and SAT re-exported.

## 11. Revision 2026-11-12 (4P resonance fix, `FEA_report_v16.md` Part 3)
- Spider sandwich core 4 → **6 mm (0.5/6/0.5, 7 mm total)** (`C16_SPD_T 7.0`). 4P margin ≥ 13 % over 1700–2400 rpm (30 % at the rated 2284 rpm).
- **Latent bug fixed:** an inline comment had been inserted mid-line in the parameter block, commenting out `C16_CART_RO` and `C16_CART_L`. Earlier builds only worked because the AutoCAD session still held those values. Found when building in a fresh session. The file now builds from a clean start.
- Re-verified in a fresh AutoCAD Mechanical 2027 session: 51 solids, pitch +45.70/−27.13°, **0 collisions** (5° sweep at eccentric 0°; 15° sweeps at 90/180/270°). **Module 459.3 g** (rotating 198.1 g) → T/W 2.66 at 12 N. DWG, STEP (51 solids) and SAT re-exported.
