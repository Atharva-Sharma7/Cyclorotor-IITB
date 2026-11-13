# FEA Report: v16 Cyclorotor Module (open-source: Gmsh + CalculiX)

Date: 2026-11-07. Solver: **CalculiX 2.23** (conda-forge, WSL Ubuntu 24.04 user env `~/mamba/envs/fea`). Mesher: **Gmsh 4.15** (pip).
Scripts in `tools/fea/`. Decks and results in `tools/fea/runs/`. Re-run: `python tools/fea/<model>.py`, then `wsl -e bash tools/fea/ccx.sh <runs dir> <job>` (set `MSYS_NO_PATHCONV=1` in Git Bash), then `python tools/fea/parse_dat.py <job>.dat <job>.inp`.

**Outcome:** FEA found two design problems the hand calculations missed. Both are now fixed in the CAD:
1. A **rotor critical speed inside the spin-up range**: first lateral cage mode at 26 Hz vs 1P = 31.3 Hz. The shaft went from 10 × 8 to **15 × 13 CFRP** (6802 bearings), raising the mode to **50.6 Hz**.
2. A **flexible frame**: 2 mm plates and a cantilevered lower plate gave 35 mm sway and a 12–15 Hz first mode. The fix is **CFRP sandwich side plates** (0.5/5/0.5 mm, Rohacell-type core) plus mounting the module at **both side plates**. Misalignment drops to **0.037 mm** and the first mode rises to **57.9 Hz**.
- Module mass after the fixes: **459.8 g**, giving T/W = **2.66 at 12 N** (`cad_v16_report.md`).

## 1. Verification of the method
| Test | Result |
|---|---|
| Single CFRP spar (8 × 6, L = 254 mm, pinned-pinned, centrifugal at 1880 rpm) | CalculiX 1.424 mm vs hand formula 5wL⁴/384EI = 1.420 mm (0.3 %) |
| Beam reaction forces | CalculiX RF on expanded beam nodes sums to ≈ 0 for a 100 N load, so it is **not reliable**. Bearing loads are taken from equilibrium instead |
| Output parsing | CalculiX repeats `*NODE/EL PRINT` in later steps (mode shapes). The parser takes static data only before the eigen output; this fixed an early false "169 mm" reading |

## 2. Material data used [HYP: typical handbook values, to be replaced by supplier data]
| Material | E (GPa) | ν | ρ (kg/m³) | Screening allowable (MPa) |
|---|---|---|---|---|
| CFRP tube (roll-wrapped, axial) | 110 | 0.30 | 1550 | 300 (fatigue-reduced from about 600–1000 flexural) |
| CFRP quasi-isotropic plate | 50 | 0.30 | 1550 | 150 at holes (open-hole + fatigue knockdown) |
| Sandwich plate (0.5/5/0.5) | modelled as 4.5 mm equivalent solid, E 50 | 0.30 | 400 equiv. (1.8 kg/m²) | skin stress = 1.23 × reported equivalent stress |
| Al 6061-T6 | 70 | 0.33 | 2700 | σy 276 |

Isotropic treatment of CFRP is a screening simplification. A ply-level (Tsai–Wu / max-stress) check is in the next actions.

## 3. Model A: rotor cage (beam, `cage_model.py`)
Shaft, two spiders (arms and rim ties), four spars carrying the blade-shell mass (skin stiffness ignored, which is conservative), hub stubs. Supports: two bearings at the drive end; torque reacted at the pulley.
Loads at 1880 rpm:
- centrifugal (CENTRIF);
- thrust 12 N lateral;
- aero torque 1.41 N·m as tangential spar loads;
- rod pull 46 N at each spar foot.
Joints are bracketed: **rigid** (shared nodes) vs **pinned** (translations coupled).

| Quantity | Shaft 10 × 8 (original) | **Shaft 15 × 13 (adopted)** |
|---|---|---|
| Lower-hub lateral deflection | 1.38 mm | **0.39 mm** |
| Spar max von Mises | 92–94 MPa | 92–94 MPa (SF ≈ 3.2 vs 300) |
| Spider arm / rim max | 18–36 / 16–23 MPa | 18–30 / 16–22 MPa |
| Shaft max | 32.6 MPa | 13.5 MPa |
| 1st cage modes, spinning (rigid joints) | **26.2, 26.5 Hz** (below 1P 31.3 Hz, so a critical speed is crossed at ≈ 1570 rpm) | **50.6, 55.3 Hz** (≥ 1.52 × 1P at 2000 rpm) |
| 1st cage modes, stationary | — | 45.8, 50.3 Hz |

Shaft sweep (rigid, spinning, first lateral pair): OD 10 → 26 Hz, OD 14 → 52 Hz, OD 16 → 57 Hz, OD 20 → 59 Hz. Widening the bearing span alone did not help (24.6 Hz at 40 mm span), because the shaft extension grows.
Note: the pinned-joint variant shows extra modes from 36 Hz. These are spars rotating in pitch, because CalculiX ignored the rotational `*EQUATION`. In the real rotor, pitch is held by the crank and rod, so the rigid-joint modes are the representative ones.

## 4. Model B: stationary frame (beam + lumped masses, `frame_model.py`)
Side plates (3 arms + motor arm), 3 standoffs, cartridge and motor posts. Masses: rotor 199 g at the cartridge, motor 68 g, lower parts 35 g.
Loads:
- thrust 12 N plus the cantilever moment;
- belt pull 100 N;
- eccentric resultant 60 N;
- 3 g lateral manoeuvre.

| Variant | Eccentric misalignment (lower hub vs cartridge) | Plate / standoff max σ | 1st frame mode |
|---|---|---|---|
| 2 mm plates, mounted at upper plate only (original) | **35.2 mm** | 484 / 301 MPa | 12–15 Hz |
| 2 mm plates, mounted at both plates | 0.91 mm | 484 MPa | 12 Hz |
| Stiffer solid (3 × 15 plates, 10 × 8 standoffs), upper-only mount | 6.4 mm | 143 / 97 MPa | 27 Hz |
| **Sandwich upper + lower plates (t_eq 4.5, 20 mm arms), mounted at both plates (adopted)** | **0.037 mm** | upper skin ≈ 59 MPa; lower < 1 MPa; standoffs < 1 MPa | **57.9 Hz** (next 114, 172 Hz) |

**Interface requirement (new):** the module must be bolted to the vehicle at **both** side plates (3 bolts each). Upper-only mounting gives 4.5 mm sway even with sandwich plates.

## 5. Model C: lower spider, 3D solid from the CAD STEP (`spider_solid.py`)
Gmsh import of `cad/cyclorotor_v16.stp`, spider volume auto-selected, 71 021 nodes / 32 916 C3D10. Hub bore fixed; 55 N radial per bushing hole plus self-centrifugal at 1880 rpm.
| Statistic (von Mises over 131 664 integration points) | MPa |
|---|---|
| median | 2.1 |
| 99th percentile | 23.9 |
| 99.9th percentile | 65.6 |
| **max** (hole and hub edges) | **85.3** |
SF ≈ 1.8 at the peak against the 150 MPa open-hole/fatigue screening allowable; ≈ 6 in the field. The load is steady (mean) in the rotating frame, so the fatigue amplitude is small.

## 6. Resonance map at the operating range (1700–2000 rpm)
| Excitation | Frequency | Nearest mode | Margin |
|---|---|---|---|
| 1P (imbalance) | 28.3–33.3 Hz | cage 50.6 Hz; frame 57.9 Hz | ≥ 1.5× ✓ |
| 2P | 56.7–66.7 Hz | cage 55.3 Hz, frame 57.9 Hz | **inside band**. 2P forcing is weak for a balanced 4-blade rotor; verify in test |
| 4P (blade passage) | 113–133 Hz | frame 114 Hz | **crossed near 1710 rpm. Risk R7** |
Mitigations for R7: widen the motor arm and stiffen the cartridge boss (raises the 114 Hz mode), or keep the operating band above about 1800 rpm. Confirm with a tap test (`experimental_testing_plan.md`).

## 7. Not yet analysed / next actions
1. Crank (7075) and rod-eye solid models. The hand-calc minimum section (10 × 4) is used for now.
2. Ply-level composite failure (Tsai–Wu) for the spar, spider and sandwich skins once supplier ply data are fixed. Sandwich core shear and skin wrinkling checks.
3. Blade skin + spar torsion box (pitch-twist under centrifugal nose-down moment; flexibility hurts thrust [FT PAPER_0101]).
4. Gyroscopic (Campbell) analysis of the cage, and blade-on-spar coupled modes.
5. Bolted/bonded joint checks (spar-bushing, hub-spider bond, sandwich inserts).

---
# Part 2: Remaining FEA items (2026-11-07, later the same day)

Summary: all open items from §7 are addressed. Two more design changes resulted, and both are in the CAD:
- **Sandwich spiders** (0.5/4/0.5 mm, 5 mm thick) replace the 1.5 mm solid spiders. This removes a backward-whirl coincidence with 1P found by the Campbell analysis.
- **Pivot bushing length 8 mm** (was 4 mm), to meet the bushing pressure × velocity limit.
- Module mass is now **457.3 g → T/W 2.68 at 12 N**.

## 8. Ply-level composite, sandwich and joint checks (`tools/fea/composite_checks.py`)
CLT + Tsai–Wu with typical T300-class ply data (UD: E1 135 GPa, Xt 1500, Yt 50, S 70 MPa; woven: E 60 GPa, Xt 600, S 90 MPa) and a **0.5 knock-down on all ply strengths** [HYP: replace with supplier data]. Loads are taken from the FEA results above. Output: `figures/comparison_charts/composite_checks.csv`.
| Item | Result | Criterion | Status |
|---|---|---|---|
| Spar 8 × 6, [±45/0₂]s, FEA strain 855 µε | Tsai–Wu strength ratio **3.7** (2.7 incl. 1.15 N·m crank torque) | > 1.5 | ✓ |
| Spider, woven QI, at the 85 MPa solid-FEA peak (1.5 mm solid) | ratio **2.9** | > 1.5 | ✓ |
| Spider as sandwich (skins carry in-plane load: peak ≈ 128 MPa) | ratio ≈ **1.9** [CALC, scaled] | > 1.5 | ✓ (margin lower; ply data needed) |
| Sandwich side-plate face stress | 59 MPa vs 300 MPa allowable; wrinkling (Hoff–Mautner) 226 MPa, **SF 3.8** | — | ✓ |
| Core shear (Rohacell-51 class, V = 40 N) | 0.36 MPa, **SF 2.2** | — | ✓ |
| Potted M3 inserts (belt + thrust / 3 bolts) | 37 N per insert, SF ≈ 10 | ~400 N [HYP] | ✓ |
| Hub–spider adhesive (torque) | 0.40 MPa | 5 MPa (epoxy, KD 0.25) | ✓ |
| **Pivot bushing p·v** (55 N, ±36° at 31 Hz) | 4 mm long: **0.54 MPa·m/s → fails**; 8 mm long: **0.27** | iglidur-J class ~0.34 [HYP] | ✓ after change |
| Rod eye (CFRP 6 × 3, Ø3.2 pin) | bearing 4.8 MPa; net tension 2.6 MPa | 150 / 300 | ✓ |
| Crank pin shear (Ø3) | 6.5 MPa | 174 | ✓ |
| **Eccentric pin** (Ø4, cantilever 18 mm, 60 N rotating resultant) | **172 MPa, fully reversed** | hardened dowel, endurance ≥ 400 | ⚠ use a **hardened Ø4 dowel** (or Ø5), or support the pin top in a bridge; added to the BOM notes |
| Blade twist (Bredt–Batho, 2-ply ±45 skin, GJ = 4.0 × 10⁷ N·mm²) | 0.036° (tennis-racket moment at 45°); 0.019° per mm of CG offset | < 1° | ✓. The torsion box removes the flexibility penalty [FT PAPER_0101] |

## 9. Model D: 7075-T6 crank, 3D solid from STEP (`crank_solid.py`)
40 544 nodes / 25 444 C3D10. Spar bore fixed; 46 N rod force at the pin location along the rod (worst case, CG 5 mm aft), plus centrifugal.
- Max von Mises **7.5 MPa** (p99 6.0). The pin load is spread over the pin footprint; a drilled pin hole adds Kt ≈ 2–3, giving about 20 MPa.
- Fatigue SF vs 7075-T6 endurance (≈ 159 MPa, R = −1, typical) ≥ **7**; static SF ≥ 25.
- **The 10 × 4 crank is oversized.** 8 × 3 would save about 5 g with SF > 5. The mechanical research's statement that "8 × 2.5 fails fatigue" assumed much larger inertial loads; reconcile before downsizing.

## 10. Campbell diagram with Coriolis (`campbell.py`, `figures/comparison_charts/campbell_v16.csv`)
Method:
- CalculiX `*COMPLEX FREQUENCY, CORIOLIS` after centrifugal prestress.
- Rigid-joint cage, rigid bearings, so **real frequencies will be somewhat lower** because the frame is flexible.
- Eigenvalues are in the **rotating frame**. Whirl modes are mapped to the stationary frame with f_s = f_r + Ω (forward) or |f_r − Ω| (backward), and checked against stationary excitations: **1P** (imbalance, frame anisotropy) and **4P** (blade passage).
| Configuration | Finding in the 1700–2000 rpm band |
|---|---|
| 1.5 mm solid spiders (shaft 15 × 13) | **Backward-whirl image 30.8–32.6 Hz coincides with 1P** (ratio 0.92–1.15). Insensitive to shaft OD (checked 15/18/20 mm), so it is a spider out-of-plane mode |
| 2.5 mm solid spiders | image 51–56 Hz (1.5–2.0 × 1P), but a forward image lands within 2 % of 4P; +16 g |
| **Sandwich spiders 0.5/4/0.5 (adopted)** | all stationary images ≥ **1.95 × 1P**; nearest to 4P **≥ 14 %** (17 % at 1700, 22 % at 1880, 14 % at 2000 rpm); 4P crossings at ≈ 1500 rpm (9 %) and ≈ 2400 rpm (9 %) lie outside the band; −6 g |
Statics with sandwich spiders: hub lateral 0.35 mm, spar 69 MPa, spider skins ≈ 52 MPa (bending) / 9 MPa (centrifugal tension).

## 11. Remaining limitations (honest list)
- Ply data, foam data and bushing ratings are typical values [HYP]. Results become **verified** only with supplier datasheets and coupon tests.
- The beam cage treats blade skins as mass only; joint stiffness is bracketed, not measured.
- Campbell uses rigid bearings and frame. A combined rotor + frame model, and an experimental run-up and tap test, are required (`experimental_testing_plan.md`).
- Aerodynamic load distribution is simplified (uniform thrust share). Replace it with CFD blade-load histories when available.

---
# Part 3: 4P resonance fix (2026-11-12)

**Problem:** with the rated speed raised to about 2140–2290 rpm (`CFD_results_v16.md` §7), blade passage (4P = 143–153 Hz) came within **3–5 %** of a rotor mode at 148–150 Hz (stationary image; 185 Hz in the rotating frame).

**Mode identification:** a prestressed real-mode run at 2284 rpm with full nodal output (`runs/modes2284.*`) shows mode 4 at **185.6 Hz (rotating frame)**:
- Spars and spider tips move **axially** by equal amounts (axial component 1.00, radial 0.06, tangential 0.00).
- Shaft and hub are motionless.
- The blades translate along the rotor axis on spiders that bend **out of plane**. It is not spar bending, so blade-skin stiffness would not move it. The lever is spider out-of-plane stiffness.

**Fix:** thicker sandwich-spider core, **0.5/6/0.5 mm (7 mm total)** instead of 0.5/4/0.5. Bending stiffness rises with the skin separation squared (×2.09); spider mass rises only ≈ +1.1 g (two spiders).

Campbell with Coriolis, rigid joints, 15 × 13 shaft (`campbell_v16_core6.csv`):
| rpm | 1P margin | 4P margin |
|---|---|---|
| 1500 | 182 % | 5 % (spin-up only, below the operating band) |
| 1700 | 149 % | 13 % |
| 1880 | 125 % | 19 % |
| 2000 | 112 % | 23 % |
| 2141 | 94 % | 26 % |
| **2284 (rated, e = 14)** | **75 %** | **30 %** |
| 2400 | 62 % | 30 % |
Core sweep at 2284 rpm, 4P margin: 4 mm 3 % → **6 mm 30 %** → 8 mm 27 %. 6 mm is adopted (8 mm adds mass with no benefit).

Statics at 2284 rpm with the 6 mm core: hub lateral 0.33 mm; spar 83 MPa (Tsai–Wu ratio ≈ 4); spider-arm equivalent 54 MPa (skin ≈ 66 MPa, ratio ≈ 1.9 at the hole peak, as before).

**Remaining:** a 4P crossing near 1500 rpm during spin-up, below the operating band. Pass it quickly and confirm with a run-up test. CAD v16 is updated (`C16_SPD_T 7.0`); the AutoCAD rebuild and clearance re-verification are pending (AutoCAD COM was unavailable on 2026-11-12).
