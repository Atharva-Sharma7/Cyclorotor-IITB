# CAD v20 (CycloDrone-M2): FEA Structural Fixes, Upper-Plate Stiffening with Pad-Root Fix, Mass Rounds 2 + M1 (AutoCAD Mechanical 2027)

Date: 2026-11-13 (final state: M1 + pad-root fix; first v20 issue 2026-11-12). Supersedes `cad_v19_report.md` as the current module description. `cyclorotor_v19.lsp` and `cad/cyclorotor_v19.*` are unchanged (exports still dated 2026-11-12 21:11).

**Status (final, exports 2026-11-13 00:30):**
- 73 solids; 0 collisions in every sweep;
- pitch +45.70° / −27.13° at e = 14 (loaded) and +36.18° / −20.82° at the 11.3 mm static pre-set;
- envelope **331.8 × 312.5 × 440.6 mm**;
- **module 468.4 g → T/W 2.61 at 12 N** (minimum thrust for 2.5: 11.48 N; margin to 2.6: 2.2 g);
- strut-foot bond FOS 3.9 at 252 N;
- motor-pad root fixed after the layered FEA (§2d).

All checks were run in a fresh AutoCAD drawing on the final file.

## 1. Files
| File | Content |
|---|---|
| `cyclorotor_v20.lsp` | v19 renamed (`c20:` / `C20_` / `*c20-` / layer `C20_MODEL` / `CY20*`) + the changes in §2. Parameter-block comments are on their own lines |
| `cyclorotor_v20_drawings.lsp`, `cyclorotor_v20_figures.lsp` | Drawing generator (`c20d:all`) and figure generator (`c20f:*`) |
| `cad/cyclorotor_v20.dwg`, `.stp` (AP214, **73 bodies = 73 solids**, 1.28 MB), `.SAT` (1.39 MB), `cyclorotor_v20_mass_breakdown.csv` (MODULE_TOTAL 468.4) | Exports from the verified build (rotor 0°, eccentric 0°, e = 14), 2026-11-13 00:30 |
| `cad/drawings/CycloDrone-M2_RevV20/` | **Official drawing set** (9 PDFs + DWG), 2026-11-13 00:40 (§5) |
| `docs/research/figures/v20_*.png` | Figures (white background), 2026-11-13 00:33 (§5) |

## 2. Changes from v19
### 2a. FEA structural fixes (`FEA_template_tables.md`)
| Item | FEA finding | v20 |
|---|---|---|
| **Upper plate** | Cartridge tilt 2.9° (0.27 mm/N); the pre-set would have to be ≈ 3 mm | **3 CFRP struts 5 × 3** from an Al **cartridge-top collar** (5 high, 2 wall, lugs to r 22) to Al **feet on the standoff tops** (Ø10 × 6 + bonded spigot, §2c), at 90 / 210 / 330°. Plus a **motor pad 46 wide, 0.5/10/0.5 = 11 mm** (188 kg/m³) under the motor arm, **with the pad-root fix of §2d**. Frame FEA: **PASS with the pad-root fix** (§6 item 1) |
| Lower-plate mode 162.5 Hz (6.4 % from 4P) | Core 5 → 8 mm planned | Built as **L10: 0.3/12/0.3 = 12.6 mm** (123 kg/m³). The frame FEA gives 188/190 Hz; 0.5/8/0.5 would only reach 164 Hz. The plate grows downward, so the turntable stack keeps its z |
| Lower-spider bosses: peak 207 MPa | 2-ply doubler | **`BossDoubler_1..4`**: CFRP Ø25 × 0.5 on the inboard face of each lower-spider boss. Blade gap 4 → 3.5 mm at the boss |
| Crank pin Ø3: 273 MPa, 0.6° pitch error | Hardened dowel; Ø4 as an option | **Ø4 hardened dowel (≥ 50 HRC)**, which fits with 0 collisions. The crank-end rod bearing is now a **684ZZ 4 × 9 × 4** (1.0 g [HYP]) in an eye of R 6.5 (wall 2) |

**Single-parameter swap for the stiffening:**
- `C20_STRUT_N` (0 = none), `C20_STRUT_RO/RI`;
- `C20_COLLAR_H/T/LUG_R/LUG_W`, `C20_FOOT_R/H/SPIGOT_L`;
- `C20_PAD_W/CORE/SKIN/R0`.

The motor seat and cartridge drop are derived (`c20:derive`). The 11 mm pad lifts the motor seat 5 mm, which removes v19's 5 mm riser. Teeth stay in line at 325–336 on both pulleys, and the V2812 still needs an 18 mm shaft stick-out [HYP].

### 2b. Mass round 2 (`handover/bom-manufacturing.md`, low-risk list)
| # | Change | Applied as | Δ CAD (g) |
|---|---|---|---|
| L9 | 3 web windows in the PA-CF turntable (R 12.5–23, spokes 6) | `C20_TT_POCKETS 3` etc. Solid sector at the eccentric **±32°** (proposed ±15°), because the insert web and boss are 9 wide | −3.74 |
| L10 | Lower plate 0.3/12/0.3 | `C20_PLATE_T_LO 12.6`, `SANDWICH_LO` 123 | −2.92 |
| L11 | Motor leads trimmed | `C20_MOTOR_G` 76.0 | −2.6 |
| L12 | Rods 2 mm, eye bosses 4 / 2.5 | `C20_ROD_T 2.0`, `C20_ROD_BOSS_E 2.5` | −3.93 |
| L13 | Wiring 8 → 6 | purchased | −2.0 |
| L14 | Spigot bored Ø5 | `C20_SPIGOT_RI 2.5` (taller with the thicker plate) | +0.26 |
| L15 | Ti M2 hardware | fasteners 12 → 11.5 | −0.5 |

### 2c. Cut M1: standoffs 6 × 4 → 6 × 5, with the strut-foot bond check
- **Change:** `C20_STANDOFF_RI` 2.0 → 2.5. Each standoff weighs 4.67 g instead of 8.49 g, **−11.46 g** in total.
- **Why it is allowed:** drivetrain-select's frame FEA rates it neutral for compliance and modes, because the struts anchor at the standoff ends, on two conditions:
  - **the module is bolted at both plates**: M3 through each standoff end plug, 6 places. This is stated on drawing sheets 1 and 7 and in the assembly notes;
  - **the strut-foot bond carries 252 N.**
- **Foot redesign:** each Al strut foot now has an **8 mm spigot (Ø4.9, 0.05 bond gap on radius) bonded into the standoff bore** (`C20_FOOT_SPIGOT_L 8`). This adds +0.41 g per foot, **+1.23 g** in total.
- **Bond check** (`(c20:foot-bond)`, from the CAD geometry):

| Quantity | Value |
|---|---|
| Bonded area, spigot only | π × 4.9 × 8 = **123.2 mm²** (foot-base annulus 50.3 mm² **not counted**) |
| Design lap-shear allowable | **8 MPa**. 3M DP460 ≈ 31 MPa and Araldite 2015 ≈ 20 MPa on etched Al (datasheets); derated ≈ 0.25 × DP460 for pultruded CFRP adherend, hot/wet and ageing |
| Capacity | 123.2 × 8 = **985 N** |
| Load | **252 N** (strut-foot reaction, frame FEA v20) |
| **FOS** | **3.9 ≥ 2 ✓** |
| Standoff wall | 0.5 mm; through-wall shear at the bond 1.7 MPa (negligible) |

No saddle or through-bolt is needed. If a stronger joint is wanted, the M3 end-plug bolt that already clamps the foot-plate-standoff stack carries the load in parallel; it is not counted here.

**Net effect of M1: −10.23 g** (474.7 → 464.4 g, before §2d).

### 2d. Motor-pad root fix (drivetrain-select layered sandwich FEA, 2026-11-13)
**Finding.** As first drawn, the 11 mm pad started at r 26 and butted against the 6 mm plate hub. Its top skin ended free, so the belt-pull root moment (130 N, ≈ 50 mm above the pad mid-plane) went through soft core and the thin plate:
- pad tilt **20°** at 130 N (15° at 100 N);
- pulley lean 19 mm;
- plate skins ≈ 970 MPa.

That would not work.

**Fix, as modelled** (`C20_PAD_R0 14.5`, `C20_PAD_ROOT_S 42`, `C20_PAD_ROOT_CORE_RHO 205`, `C20_PAD_LUG_W 10`):
1. **The pad is bonded round the cartridge OD over its full 11 mm.** The pad footprint now starts at the rotor axis and is bored to the cartridge OD (+0.05 bond). It wraps the motor-side half of the cartridge, and the 90°/330° flange lugs are recessed into the pad (cut with a copy of the cartridge).
2. **A 4th cartridge lug pair at the motor angle (30°)**, 10 wide, reaching r 23 (the "full-round to r 23" radius). One lug sits on the pad top skin (z 286–288.5) and one under the plate, i.e. on the pad bottom skin (z 272.5–275). Both are machined integral with the one-piece 6061 cartridge and bonded to the pad skins (`BearingCartridge` 20.77 → 21.94 g). **This is a stated condition of the FEA PASS:** if the lugs acted as loose plates, the tilt would rise to ≈ 1.25°. Sheets 7 and 8 carry it as a note.
3. **`MotorPadRoot`, a dense-core root insert** from the bore to s = 42 mm along the motor arm: Rohacell 200 WF class (≥ 200 kg/m³, shear ≥ 3 MPa, G ≈ 150 MPa) replacing the Rohacell 51 core there (0.5/10/0.5 sandwich 327 kg/m³). The outer pad (`MotorPad`, s > 42) keeps 188 kg/m³.

**Result** (drivetrain-select FEA of this fix):
- pad tilt **0.26°** at 130 N (0.20° at 100 N);
- pulley lean **0.23 mm**;
- pad skin 44 MPa;
- core shear p99 0.2 MPa.

Without the dense root, the Rohacell 51 there would see p99 8.6 MPa and fail.

**Confirmation run on the exact as-modelled geometry** (drivetrain-select, 2026-11-13; bore-wrapping pad, 10 × r 23 lug pair on both skins, root to s = 42; `FEA_template_tables.md` "v20 update"): **PASS**.
- Tilt 0.21° at 100 N and 0.28° at 130 N; pulley lean 0.19 / 0.25 mm.
- Pad skin p99 35–45 MPa (max 90 vs 150 allowable).
- Root-core shear p99 0.3 MPa (max 2.9 vs strength ≈ 3.5).
- Frame modes (188/190 Hz), fold (2 640 rpm) and pre-set (11.3 mm) are unchanged.

**Mass:** +4.0 g against the ≈ 2.5 g FEA estimate, because the bore-wrapping pad is larger than the FEA strip:
- MotorPad + MotorPadRoot 6.47 → 10.69 g (+4.22);
- cartridge lugs +1.17;
- upper plate −1.39 (cut by the pad and lugs).

Module: 464.4 → **468.4 g**, T/W 2.63 → **2.61**.

The medium-risk items M2–M4 are not applied (see §6).

## 3. Verification (fresh drawing, final file, 2026-11-13)
| # | Check | Result |
|---|---|---|
| 1 | `(c20:param-check)` / `(c20:table-check)` (18 materials) | none nil / none missing ✓ |
| 2 | `(c20:build 0.0)` | **73 solids** ✓ (pad split into MotorPad + MotorPadRoot); STEP 73 bodies |
| 3 | Pitch at e = 14 | **(45.70 −27.13)** ✓, identical at eccentric 90/180/270° |
| 3b | Pitch at the static pre-set **e = 11.3** (frame FEA, struts) | **(36.18 −20.82)**. Slot ends: e 10 → 32.07/−17.82, e 16 → 54.13/−31.92 |
| 4 | `(c20:check 5.0)` at eccentric 0° | **0** ✓ (428 s) |
| 4b | `(c20:check 15.0)` at eccentric 90°, 180°, 270° | **0** ✓ |
| 4c | `(c20:check 15.0)` at e = 10 and e = 16 | **0** ✓ |
| 5 | `(c20:mass)` | **468.4 g** (geometric 440.1 + purchased 28.3), rotating 199.7 g → **T/W = 12 / (0.4684 × 9.80665) = 2.61 at 12 N** |
| 6 | `(c20:bbox)` | (−165.9, −122.5, −101.6) to (165.9, 190.0, 339.0) = **331.8 × 312.5 × 440.6 mm** (x × y × z; rotor axis z) |
| 7 | `(c20:foot-bond)` | FOS **3.9** (§2c) |
| — | `CMDACTIVE` after all exports | 0 ✓ |

**Derived checks:**
- **Eccentric pin (`c20:epin`):** 7 mm in the Al insert, arm 11.5 mm → 56 MPa at 60 N.
- **Rod eye at the MR85 (`c20:eye-check 60`):** bearing 3.0 MPa, net tension 6 MPa.

**Drive-end clearances:**
- Strut top and collar top (z ≈ 322) stay 3 mm below the 72T pulley (325).
- The motor-angle lugs (r ≤ 23) sit 35 mm inside the motor bell's edge (r 58.4). The lower lug is 7.5 mm above the rotating upper spider.
- The struts run 60° from the motor arm.

## 4. Mass delta v19 → v20 (final)
| Part | v19 (g) | **v20 (g)** | Δ |
|---|---|---|---|
| Struts × 3 + collar + feet × 3 (with spigots) | — | 9.42 + 4.54 + 5.04 | +19.00 |
| MotorPad + MotorPadRoot / UpperSidePlate (pad area cut out) | — / 23.29 | 4.95 + 5.74 / 18.62 | +6.02 |
| BearingCartridge (motor-angle lug pair) | 20.77 | 21.94 | +1.17 |
| MotorRiser | 1.81 | — | −1.81 |
| **Upper-plate stiffening incl. pad-root fix, net** | | | **+24.38** |
| Standoffs × 3 (M1: 6 × 5) | 25.05 | 14.01 | −11.04 |
| CrankPin × 4 (Ø3 → Ø4) | 4.33 | 7.30 | +2.97 |
| Crank-end bearings 693ZZ → 684ZZ | 3.32 | 4.00 | +0.68 |
| BossDoubler × 4 | — | 1.22 | +1.22 |
| Rod × 4 (2 mm) | 14.29 | 10.36 | −3.93 |
| VectorTurntable_Gear (windows) | 8.95 | 5.21 | −3.74 |
| LowerSidePlate (0.3/12/0.3) | 21.03 | 18.11 | −2.92 |
| Motor (leads) | 78.60 | 76.00 | −2.60 |
| Spigot, servo shaft (lower plate thicker) / eccentric pin | | | +0.63 / −0.15 |
| **Geometric** | 434.7 | **440.1** | +5.4 |
| Purchased (wiring 6, fasteners 11.5) | 30.8 | **28.3** | −2.5 |
| **Module** | **465.5** | **468.4** | **+2.9** |

## 5. Evidence for the report (all from the final build: M1 + pad-root fix)
Design name on all report material: **CycloDrone-M2** (the Stage 1 design was CycloDrone-M1). The CAD revision **v20** appears only in the drawings' REV field.

- **Official drawing set: `cad/drawings/CycloDrone-M2_RevV20/`** (2026-11-13 00:40):
  - `CycloDrone-M2_RevV20_01_general_arrangement.pdf`, `_02_blade`, `_03_spider`, `_04_shaft`, `_05_crank_rod`, `_06_turntable_insert`, `_07_side_plate`, `_08_bearing_cartridge`;
  - `_09_parts_list.pdf` (46 lines, totals, T/W 2.61);
  - `CycloDrone-M2_RevV20_drawings.dwg`.

  Title block (labelled grid): DESIGN CycloDrone-M2 | REV v20 / TITLE / TEAM VAYU CRAFT | TEAM ID TM-68617291604 / DRAWN A. R. Sharma | DATE 2026-11-13 | SCALE | SHEET "n of 9". Dimension text is 3 mm; the sheet note reads "DIMENSIONS IN mm".
  - Sheet 1 carries the mounting note: **bolted at both side plates, M3 through each standoff end plug (6 places)**.
  - Sheet 5 shows the Ø4 pin, 2 mm rods and 684ZZ.
  - Sheet 6 shows the turntable windows and the 11.3 mm pre-set.
  - Sheet 7 shows the plate with the motor pad (bonded round the cartridge, dense root to s = 42, 30° lug pair), the 20 mm arm width, section H-H, and the strut-foot spigot/bond + "BOLTED AT BOTH PLATES" note.
  - Sheet 8 notes the cartridge's 30° lug pair: integral with the one-piece 6061 cartridge, bonded to both pad skins, not loose plates. Sheet 7 carries the same note.
- **Superseded PDFs, to exclude from packaging** (Acrobat-locked; move or delete once Acrobat is closed):
  - `cad/drawings/cyclorotor_v20_01…09_*.pdf`: old title block;
  - `cad/drawings/CycloDrone-M2_RevV20_01…09_*.pdf` in the drawings ROOT, not the subfolder: pre-M1 first plot, sheet 7 arm chord 20.92;
  - `cad/drawings/cyclorotor_v20_drawings.dwg` (+ `.dwl`/`.dwl2`).
- **Figures** (`docs/research/figures/`), white background:
  - `-PLOT` to `PublishToWeb PNG.pc3` (1600 × 1280 px), Realistic shading, no RENDER;
  - cropped with `tools/cad/whiten_png.py`; AutoCAD preferences unchanged.

  The files:
  - `v20_iso/top/front.png`, `v20_exploded.png`, `v20_pitch_mechanism.png`;
  - `v20_vectoring_0/90/180/270.png`;
  - `v20_asm_01…07.png` (SA1–SA6 + final);
  - `v20_section_drive.png` (annotated: 50 mm dimension, pad root, motor-side lug pair);
  - `v20_architecture_callouts.png` (13 callouts, title mass 468.4 g).

## 6. Open items
1. **Frame check: PASS with the motor-pad root fix (pad tilt 0.26° at 130 N, skin 44 MPa)**. Sources: `tools/fea/pad_v20.py` (layered skin/core/skin solid of plate + pad), `FEA_template_tables.md` "v20 update", and `handover/drivetrain-select.md` "CAD v20 changes, addendum". All three v20.1 table rows are applied in this CAD (§2d); the pad as first drawn FAILED (20° tilt).
   - Compliance: frame 0.008 mm/N, total 0.084 mm/N.
   - Slot pre-set: **11.3 mm** (inside 10–16).
   - Fold speed: 2 640 rpm (2 360 rpm at +25 % compliance).
   - Frame modes: 188 / 190 Hz, ≥ 17.7 % from 1P/2P/4P.
   - Struts: buckling SF 3.3. Pulley lean: 0.64 mm.

   - Pad with root fix: tilt 0.26°, lean 0.23 mm, skin 44 MPa, core shear p99 0.2 MPa.
   - **Confirmation on the exact as-modelled pad root: PASS.** Tilt 0.28° at 130 N, lean 0.25 mm, skin p99 ≤ 45 MPa, root-core shear p99 0.3 MPa. Condition: the 30° lugs are rigid with the cartridge (§2d), which the CAD satisfies.
   - Also confirmed: Ø4 crank pin 120 MPa (FOS ≈ 5.5), crank 82 MPa (FOS ≈ 3.2), tip 0.13 mm.

   M1 is neutral under the two conditions above, both now satisfied in the CAD and drawings. **Still open:** Campbell with the 2 mm rods and doublers.
2. Remaining mass options, not applied:
   - M2: upper plate 0.3/14/0.3, −3.6 g, but a 14.6 mm plate; drivetrain-select advises against it for v20;
   - M3: spar 8 × 6.4, −6.9 g, needs the rotor FEA.
3. [HYP] items to confirm on receipt:
   - 684ZZ mass;
   - V2812 shaft stick-out ≥ 18 mm and bell envelope;
   - XL330 orientation;
   - epoxy allowable: run a 3-specimen lap-shear test on the actual CFRP tube;
   - Rohacell 200 WF availability (fallback: a 6061 or G10 root block of equal stiffness, mass to be checked).
4. Bushing–blade gap at the doublers is 3.5 mm. Check it in assembly (I-3).
