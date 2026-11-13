# CAD v21.1 (CycloDrone-M2 Rev v21.1): Final Spec, §9.4 Rev 4 + Real V2812 Mount (AutoCAD Mechanical 2027)

Date: 2026-11-13. Implements:
- `design_margin_study.md` §9.4 **rev 4** and `design_point.json` (status final, 07:36);
- drivetrain-select's motor-side correction (official T-Motor 2812 drawing, hubless 16T pulley, 4-standoff riser, option (b)).

**Rev 6 (12:14, FEA final-geometry checks; spec from drivetrain-select):**
- **spar root CF plug** ×4: pultruded CFRP tube Ø6.35 h9 / 4.0 × 20 mm, bonded (DP490 / EA 9466, 0.025–0.04 mm gap) inside each 8 × 6.4 spar, **flush with the blade-root face (z 4–24, inside the blade, where the FEA root peak sits)**, **+2.43 g**. The 11:38 export had it at the crank end (z −19.5 … +0.5); drivetrain-select corrected the position;
- **crank pin bore**: Ø4 H7, m6/p6 dowel pressed with Loctite 648, 0.5 × 45° chamfer at the bore exit on the pin (lower) face only; drawing note on sheet 05, 0 g.

The module is now **505.1 g**, 83 solids. Line by line in §4a.

**Rev 5 (10:50, external review; `design_margin_study.md` §9.7):**
- adjustable eccentric stop: M3 × 10 set screw + M3 jam nut in a new 6061 lug on the turntable insert;
- vectoring actuator Pololu **#5200 380:1** (same envelope as #5198);
- sheet 09 reads the design point from `design_point.json` (T/W **2.984 / 2.685**).

The module is now **502.6 g** (+1.0 g, all from the stop; §4). `design_point.json` was re-run at 502.6 g (10:54): T/W **2.978 / 2.680**; sheet 09 re-plotted at 11:00 shows these values.

Supersedes `cad_v21_report.md` and every earlier v21.1 build (rev 3 at 07:44; rev 4 with a hubbed pulley at 08:11), whose files were overwritten. v21 is unchanged: `cyclorotor_v21*.lsp` hashes verified, and `cad/cyclorotor_v21.*` still dated 01:04.

**Status:**
- **83 solids** (rev 5: + set screw, + jam nut; rev 6: + 4 spar root plugs); parameter and material audits clean;
- pitch +45.70° / −27.13° at e_eff 14 (rated, loaded) and +39.87° / −23.37° at the **12.4 mm static pre-set**;
- 0 collisions in every sweep;
- envelope 331.8 × 312.5 × 465.6 mm;
- **module 505.1 g** (rev 6), +3.7 g against the 501.4 g target; 502.6 g at rev 5, 501.6 g before the stop.

T/W below is `design_point.json` at its 501.6 g mass basis. The rev-5 value at 502.6 g comes from the kinematics re-run; nothing is recomputed here.

| Thrust at 2490 rpm (`design_point.json`) | T/W at 501.6 g | Against |
|---|---|---|
| 14.68 N, central | **2.98** | target 2.75: +8.5 % |
| 13.21 N, low edge | **2.685** | official 2.5: +7.4 %; agreed floor 2.625: **+2.3 %**; target 2.75: −2.4 % (study: not reachable inside the window) |

## 1. Files
| File | Content |
|---|---|
| `cyclorotor_v21_1.lsp` | v21 renamed (`c211:` / `C211_` / `*c211-` / layer `C211_MODEL` / `CY211*`) + §2 |
| `cyclorotor_v21_1_drawings.lsp`, `cyclorotor_v21_1_figures.lsp` | Drawing generator (REV "v21.1", prefix `CycloDrone-M2_RevV21.1_`) and figures (`v21_1_*`) |
| `cad/cyclorotor_v21_1.dwg`, `.stp` (AP214, **83 bodies = 83 solids**, 1.34 MB), `.SAT` (1.45 MB), `cyclorotor_v21_1_mass_breakdown.csv` (MODULE_TOTAL **505.1**) | Exports from the verified build (rotor 0°, eccentric 0°, e = 14), **2026-11-13 12:14 (rev 6)** |
| `cad/drawings/CycloDrone-M2_RevV21.1/` | **Official Rev v21.1 drawing set**: 9 PDFs + DWG, re-plotted **12:20 (rev 6)**; PNGs at 220 dpi in `docs/report/figures/drawings/` |
| `docs/research/figures/v21_1_*.png` | Figure set (white background), regenerated **10:53 (rev 5)**, except `section_drive` (09:09; its plane does not cut the stop) |

## 2. Changes from v21
| Item | v21 | **v21.1** | Parameter |
|---|---|---|---|
| Shaft | CFRP 15 × 11.5 | **20 × 17.5** | `C211_SHAFT_RO/RI` 10.0 / 8.75 |
| Main bearings | 6802-2RS (7.4 g) | **SKF 61804-2RS1** 20 × 32 × 7 (**18 g** each) | `C211_BRG_RO/RI/W` 16 / 10 / 7; part `MainBearing_61804` |
| Span / cartridge | 50 / RO 14, L 55 | **span 70**; 6061 cartridge **RO 17.5 / relief RO 17.0 / lands 8 / L 77**, hanging 8 below the plate | `C211_BRG_SPAN` 70, `C211_CART_*` |
| z-stack | lower bearing z 269.5 | **lower 61804 centre z 270.5**; **cartridge top, 88T pulley and strut collar +20 mm**; belt plane z 347–361 | `c211:derive` |
| Hubs / bores | hub RI 7.55, upper RO 11.5 | hub and spider bore **20.1**; **upper hub RO 13.5**; 88T pulley bore 20 | `C211_HUB_RO_UP` 13.5 |
| Flange, 30° lugs, collar | lug end r 23, collar lug r 22 | follow the OD 35: **lug end r 26.5**, collar lug r 25.5 | `C211_CFL_R` 22.5, `C211_COLLAR_LUG_R` 25.5 |
| Drive | 72T / 16T, 9 mm 122T, C 75.9 | **88T (PD 56.02, face 14, PA-CF) / 16T = 5.5 : 1; Gates 2MGT 12 mm 130T** (pitch length 260.05 = 130.0T at **C 74.5**) | `C211_PUL_TEETH` 88, `C211_PUL_H` 14, `C211_MOTOR_DIST` 74.5; purchased belt 4.3 g |
| **Motor (real drawing)** | envelope Ø35 × 32 [HYP] | **V2812 Ø32.9 × 24.55 body** (38.55 overall − 14 shaft), **shaft Ø5 × 14** out of the bell (5 plain + 9 M5), 76.0 g | `C211_MOTOR_R/H` 16.45 / 24.55, `C211_MSHAFT_L` 14 |
| **Motor pulley** | hubbed 16T (hub 6 + gap 1) | **hubless threaded 16T 2MGT**: tip Ø9.7, flanges Ø14 × 0.8, length 14.1, bore Ø5 (+ M5 thread), **seated on the bell hub face**, centred on the 88T face. Belt centreline 7.05 mm above the bell; the shaft engages 14 of the 14.1 mm (fully threaded in), **2.41 g** | `C211_MPUL_H` 14.1, `C211_MPUL_HUB_H` 0, `C211_MPUL_GAP` 0 |
| **Motor riser** | PA-CF ring | **4 × Al M3 male-female standoffs Ø5.5 / 3.2 × 32.8 mm** (6061-T6 or 7075) on the motor's Ø19 square pattern, two of them in the motor-arm plane. Male end ≤ 3.5 mm into the motor base; female end M3 through-bolt + washer through the motor pad (±311 N per post; no self-tapping). drivetrain-select: 57 MPa vs 276 MPa yield, **FOS 4.9**, lean at the belt 0.06 mm, open base for motor cooling. **5.57 g** | `C211_RISER_POST_RO/RI` 2.75 / 1.6, `C211_RISER_BC_R` 9.5; parts `MotorStandoff_1..4` |
| Speed / pre-set | 2400 / 12.0 | **rated 2490 rpm** (governor ceiling, ± 25 rpm); e_eff 14; **static pre-set 12.4 mm** | `C211_ECC_STATIC` 12.4 |
| **M2** upper plate | 0.5/5/0.5 + pad 0.5/10/0.5 | **0.3/14/0.3 = 14.6 mm incl. pad** (113.6 kg/m³), z +8.6; pad bore 18; v20.1 pad-root fix kept | `C211_PLATE_T` 14.6, `C211_PAD_*` |
| **M4** actuator | XL330-M288-T 18 g | **Pololu #5200** 380:1 HPCB 6 V gearmotor + 12 CPR encoder (back connector) + **DRV8838 #2990**, **11.3 g**, 12 × 10 × 34. Rev 5: changed from #5198 298:1 for torque margin. Pololu drawing 0J949 (03 Apr 2024) gives gearbox L 9 mm for every ratio except 1000:1, OL max 32.5 mm and a 10 × 12 section, so the envelope is identical. Pololu publishes no mass; the 11.0 g basis is kept (weigh on receipt) | `C211_SERVO_G` 11.3; part `VectorServo_Pololu5200` |
| **Rev 6: spar root plug** | none | Pultruded CFRP tube **Ø6.35 h9 / 4.0 × 20** in each spar bore, **flush with the blade-root face, z 4 → 24 inside the blade** (drivetrain-select: the FEA peak, 74 MPa, is 0–20 mm into the blade from its root). Bond gap 0.025–0.04 per side, 3M DP490 or Loctite EA 9466. Modelled line-on-line at Ø6.4. Stiffens the root where the FEA peak sits (spar FOS 2.02) | `C211_PLUG_ON/L/RI`; parts `SparRootPlug_1..4` (CFRP 1550) |
| **Rev 6: crank pin bore** | press fit not specified | Ø4 **H7** (4.000–4.012), hardened Ø4 **m6/p6** dowel pressed with **Loctite 648**, **0.5 × 45° chamfer** at the bore exit on the pin (lower) face only. Drawing note, not modelled (0 g). Reason: Goodman 1.63 at the bonded pin-exit edge | sheet 05 note |
| **Rev 5: eccentric stop** | none | **M3 × 10 set screw** (ISO 4029, cup point, A2) on the slot axis, 5.5 mm above the turntable underside, in a **6061 lug R16–23 × 9 wide × 8 high** on the insert. M3 tapped **2.4 mm (4.8 threads)** before a nut window R20.4–22.4 × 6.6 wide, open at the top. **M3 thin jam nut** (ISO 4035, A2, s 5.5 / m 1.8) tightened on the window face, plus threadlock. Sets the static pre-set over 12.0–12.9 mm (1/8 turn = 0.06 mm); usable with full nut engagement over **e = 10.35–16**. M3 × 10 instead of the suggested ~8 mm: with 8 mm, only 1.6 mm of thread fits before the window | `C211_STOP_*`, `C211_SS_*`, `C211_JN_*`; parts `EccStop_SetScrew_M3x10`, `EccStop_JamNut_M3`; material `STAINLESS` 7930 kg/m³ |
| **PIN4** | Ø5 pin, MR85ZZ | **Ø4** dowel, insert slot 4; **MR84ZZ 4 × 8 × 3** eye bearings (a Ø4 pin cannot run in the MR85ZZ); eccentric eye boss 3 | `C211_EPIN_R` 2.0, `C211_RBE` (2 4 3) |
| **ROD15** | 2 mm | **1.5 mm**, eye bosses kept, length 115.08 | `C211_ROD_T` 1.5 |
| **STRUT** | 5 × 3 | **4.5 × 2.5** (3 off) | `C211_STRUT_RO/RI` 2.25 / 1.25 |
| ESC / crank / spar | E55 / 10 × 4.5 / 8 × 6.4 | unchanged | — |

**Corrections made while building:**
- The 6800 turntable bearing width now has its own `C211_TTB_W 5`; it was shared with the 7 mm 61804.
- The earlier [HYP] "V2812 shaft stick-out ≥ 18 / 21 mm" is closed by the real drawing: 14 mm, so the hub pulley could not work and the hubless pulley is used.

## 3. Verification (fresh drawing, final file)
| # | Check | Result |
|---|---|---|
| 1 | `(c211:param-check)` / `(c211:table-check)` | none nil / none missing ✓ |
| 2 | `(c211:build 0.0)` | **77 solids** ✓ (v21 73 + 4 motor standoffs); STEP 77 bodies |
| 3 | Pitch at e = 14 | **(45.70 −27.13)** ✓, identical at eccentric 90/180/270° |
| 3b | Pitch at the **12.4 mm** pre-set / slot ends | **(39.87 −23.37)** / e 10: 32.07/−17.82, e 16: 54.13/−31.92 |
| 4 | `(c211:check 5.0)`, e = 14, eccentric 0° | **0** ✓ (309 s) |
| 4b | `(c211:check 15.0)` at **e = 10**, **e = 12.4**, **e = 16** | **0** ✓ |
| 4c | `(c211:check 15.0)`, e = 14, eccentric 90°, 180°, 270° | **0** ✓; re-run after the final standoff orientation, also 0 |
| 5 | `(c211:mass)` | **501.6 g** (geometric 473.1 + purchased 28.5), rotating 214.0 g |
| 6 | `(c211:bbox)` | (−165.9, −122.5, −101.6) to (165.9, 190.0, 364.0) = **331.8 × 312.5 × 465.6 mm** |
| 7 | `(c211:brg)` / `(c211:drive-stack)` / `(c211:belt)` | 61804 centres z 270.5 / 340.5, span 70, L 77; motor seat 289.6 + **riser 32.8**, motor top 346.95, 16T 346.95–361.05 vs belt plane 347–361; shaft engagement 14 / 14.1; ratio 5.5, 130.0T at C 74.5 |
| 8 | `(c211:epin)` / `(c211:foot-bond)` | Ø4 pin, 7 mm in Al, 107 MPa at 60 N on the CAD arm (study FOS 3.59) / bond FOS 3.9 |
| **R5-1** | `(c211:param-check)` / `(c211:table-check)` / `(c211:build 0.0)`, rev 5 | none nil / none missing / **79 solids**; STEP 79 bodies ✓ |
| **R5-2** | `(c211:stop-geom)` at e = 14 | thread before the window **2.4 mm = 4.8 threads** (0.8 d); jam nut m 1.8. Walls around the M3 major Ø: **1.0 above** (lug top), 4.0 below, 3.0 each side; window side walls 1.2. Screw underside 0.16 above the turntable top (hex-key access over the rim); nut top ttz + 8.25 vs the lowest rod eye at ttz + 8.5. Strip capacity of the 2.4 mm in 6061-T6 (shear 207 MPa, half the pitch cylinder) **2087 N vs the 37.4 N pin force at rated (FOS 56)**. Thread length is below the usual 1.5 d. That is acceptable for a positioning stop at 37 N, and the pin stays clamped by its M4 nut |
| **R5-3** | `(c211:stop-check)`: static interference of screw and nut with every solid, at e = 10, 12.0, 12.4, 12.9, 14, 16 and eccentric 0/90/180/270° | **none** ✓ |
| **R5-4** | `(c211:check 15.0)` with the stop fitted at e = **10, 12.0, 12.4, 12.9, 16** (eccentric 0°); e = 14 and e = 12.4 at eccentric **90/180/270°**; `(c211:check 5.0)` at e = 14, 0° | **0 collisions in all 12 sweeps** ✓ |
| **R5-5** | Pitch with the stop fitted | e 10: 32.07 / −17.82; **12.0: 38.51 / −22.44; 12.4: 39.87 / −23.37; 12.9: 41.63 / −24.54**; 14: 45.70 / −27.13 (also at 90/180/270°); 16: 54.13 / −31.92. Unchanged: the stop moves no linkage point |
| **R5-6** | Slot range | slot 4 F7 still runs e = 10–16 (pin at 16.0 with the screw tip at 18.05 in the tapped bore). At e = 10 the screw sits at its innermost full-nut position, 0.35 mm off the pin |
| **R6-1** | `(c211:param-check)` / `(c211:table-check)` / `(c211:build 0.0)`, rev 6 | none nil / none missing / **83 solids**; STEP 83 bodies ✓; plug bbox z 4.0 … 24.0 inside the Ø6.4 bore, flush with the blade root (blade z 4–254) ✓ |
| **R6-2** | Re-run after the plug move (12:00–12:14): `(c211:check 5.0)` at e = 14 / 0°; `(c211:check 15.0)` at e = 10, 12.0, 12.4, 12.9, 16 and at 90/180/270° (e = 14); `(c211:stop-check)` in each | **0 collisions in all 9 sweeps**, stop clean ✓; pitch unchanged (45.70 / −27.13) |
| **R6-3** | Per-blade pitching mass (shell + spar + plug + crank + crank pin), from the solids | 14.50 + 8.06 + 0.61 + 3.50 + pin = **27.76 / 28.25 / 28.75 / 29.24 g** (blades 1–4; the crank pin runs down to that blade's rod layer: 1.09 / 1.58 / 2.07 / 2.56 g) |
| **R5-7** | `(c211:bbox)` | unchanged, 331.8 × 312.5 × 465.6 mm (at e = 16 the screw back end reaches R 30.05, 0.16 mm above the pinion top; covered by R5-4) |

## 4. Mass: 502.6 g (rev 5) against 501.4 g, line by line

### 4a-6. Rev 6 change: 502.6 → 505.1 g (CSV 10:50 → 12:14)
| Line | Before (g) | Rev 6 (g) | Δ (g) | Why |
|---|---|---|---|---|
| `SparRootPlug` ×4 (new, CFRP) | — | 2.43 | **+2.43** | 4 × 0.61 g, Ø6.4 / 4 × 20 at 1550 kg/m³ (FEA estimate 2.4 g) |
| Crank pin bore chamfer + fit | — | — | 0 | drawing note only |
| **Geometric / module** | **474.1 / 502.6** | **476.6 / 505.1** | **+2.5** | 2.43 g; the totals round to 0.1 g. Rotating 214.0 → **216.4 g** |

### 4a. Rev 5 change: 501.6 → 502.6 g (CSV 10:17 → 10:50)
| Line | Before (g) | Rev 5 (g) | Δ (g) | Why |
|---|---|---|---|---|
| `EccStop_SetScrew_M3x10` (new, A2) | — | 0.41 | **+0.41** | M3 × 10 at the pitch Ø 2.675, hex socket 1.5 × 2 |
| `EccStop_JamNut_M3` (new, A2) | — | 0.29 | **+0.29** | ISO 4035 M3, s 5.5 × m 1.8 |
| `TurntableInsert_6061` | 5.43 | 5.93 | **+0.50** | stop lug R16–23 × 9 × 8, minus the tapped bore and the nut window |
| `VectorTurntable_Gear_m08_68T` (PA-CF) | 5.21 | 5.07 | **−0.14** | pocket for the lug and the nut window |
| `VectorServo_Pololu5198` → `_Pololu5200` | 11.30 | 11.30 | 0 | same body; Pololu publishes no mass |
| **Geometric / module** | **473.1 / 501.6** | **474.1 / 502.6** | **+1.0** | purchased lumps unchanged at 28.5; rotating unchanged at 214.0 |

The brief estimated ≈ +0.3 g, which is the screw and nut alone (CAD 0.70 g). The lug that carries the thread adds a net +0.36 g of Al over the PA-CF it replaces.

### 4b. v21.1 against the 501.4 g specification (before rev 5)
The basis is `design_point.json` `mass_basis` (477.4 + 35.0 + 4.7 − 3.6 − 6.7 − 1.6 − 2.6 − 1.2 = 501.4). CAD deltas come from the v21 and v21.1 CSVs.

| Spec line | Spec Δ (g) | CAD Δ (g) | CAD − spec | CAD detail |
|---|---|---|---|---|
| Shaft 20 × 17.5 + 61804 + cartridge + hubs, incl. the z-shift / riser | +35.00 | +32.79 | −2.21 | shaft +3.26, bearings +21.20, cartridge +4.65, collar +0.57, upper hub +0.30, lower hub −2.24, spiders −0.52, **4 Al standoffs +5.57** |
| 88T pulley + 12 mm belt drive | +4.70 | +4.51 | −0.19 | 88T at 14 face +4.55; **hubless 16T 3.75 → 2.41 (−1.34)**; belt 3.0 → 4.3 (+1.30) |
| M2 upper plate | −3.60 | −2.76 | +0.84 | plate −1.76, pad −1.09, root −0.24, standoffs +0.33. Dense root core kept |
| M4 actuator | −6.70 | −6.70 | 0 | |
| PIN4 | −1.60 | −0.57 | +1.03 | pin −1.66; MR84ZZ +0.84; insert +0.25 |
| ROD15 | −2.60 | −1.93 | +0.67 | rods −1.73 (bosses kept), crank pins −0.20 |
| STRUT | −1.20 | −1.17 | +0.03 | 3 × −0.39; strut length measured in the model **161.1 mm** (v21: 161.0). The collar rises 20 mm but the 14.6 mm plate lifts the feet too, so the axis length is unchanged and the 4.5 × 2.5 Euler SF 2.25 stands |
| **Total** | **501.4** | **501.6** | **+0.2** | within 1 g |
| Rev 5 stop (not in the spec) | — | +1.0 | +1.0 | §4a |
| **Total, rev 5** | **501.4** | **502.6** | **+1.2** | |
| Rev 6 spar plugs (not in the spec) | — | +2.5 | +2.5 | §4a-6 |
| **Total, rev 6** | **501.4** | **505.1** | **+3.7** | |

## 5. Evidence for the report
- **Drawings: `cad/drawings/CycloDrone-M2_RevV21.1/`**: `CycloDrone-M2_RevV21.1_01_general_arrangement.pdf` … `_09_parts_list.pdf` (08:40), `CycloDrone-M2_RevV21.1_drawings.dwg`.
  - Title block REV **v21.1**, CycloDrone-M2, VAYU CRAFT, TM-68617291604, 2026-11-13, "n of 9".
  - Sheet 1: 61804 centres 70, belt 88T/16T 12 mm 130T, 2490 rpm, height 465.6.
  - Sheet 4: shaft 20 × 17.5.
  - Sheet 5: rods 1.5, MR84ZZ / 684ZZ.
  - Sheet 5: **rev 6 notes** for the crank pin bore (H7, m6/p6 + Loctite 648, 0.5 × 45° chamfer on the pin face) and the spar root plug (Ø6.35 h9 / 4.0 × 20, flush with the blade-root face, z 4–24, DP490 / EA 9466).
  - Sheet 9: 50 rows from rev 6; the summary block moved down 8 mm so row 50 no longer overlaps it.
  - Sheet 6: pin Ø4, pre-set 12.4 at 2490; **rev 5: the adjustable stop** in section F-F (lug 7 long, M3 axis 5.5), with a note on parts, thread, window, the 12.0–12.9 setting range and the build trim.
  - Sheet 7: plate 0.3/14/0.3, struts 4.5 × 2.5.
  - Sheet 8: cartridge OD 35 / L 77, centres 70.
  - Sheet 9: parts list incl. the motor standoffs and the hubless pulley; **rev 5:** `VectorServo_Pololu5200`, `EccStop_SetScrew_M3x10` 0.41 g, `EccStop_JamNut_M3` 0.29 g, total 502.6 g. The design-point note is **read from `design_point.json` at plot time** (status, rpm, mass basis, thrust 14.68 / 13.21 N, T/W **2.984 / 2.685**).
- **Figures** (`docs/research/figures/v21_1_*`):
  - iso, top, front, exploded, pitch_mechanism;
  - vectoring_0/90/180/270;
  - asm_01…07;
  - **section_drive** (61804 centres 70, 20 × 17.5 shaft, V2812 body, 4 standoffs, hubless 16T);
  - **architecture_callouts** (rev 6: 505.1 g; the plugs are internal, so no other figure changes; callout 6 "Eccentric turntable, 6061 insert, M3 stop"; callout 11 "Pololu 380:1"; 9 pt at 16 cm).

## 6. Open items
1. **Upper-spider boss p99 1.926 (−3.7 %):** a possible small local doubler from the FEA sub-model, as a separate change. The floor margin is 2.3 % (≈ 11 g).
2. Study residuals: motor current at the central point vs the 60 % proxy (BT-11), vibration margin 10.3 % (governor ± 25 rpm), crank Goodman 1.52, fold at +25 % compliance 2980 rpm.
3. drivetrain-select re-checks on the as-built geometry: pad-root at the 18 mm bore / 14.6 mm plate, frame modes (taller cartridge and motor stack), Campbell.
4. Assembly: confirm the allowable M3 screw depth in the delivered V2812 base (≤ 3.5 mm assumed); threadlock the hubless pulley on the M5 thread (the direction of rotation tightens it, to be checked).
5. Firmware: governor ceiling 2490 rpm; ESC current limit (31.65 A high edge); Pololu encoder PID and homing.
6a. Rev 6: `design_point.json` regenerated at 505.1 g. The 12:00 file reads **rated 2480 rpm, 14.55 / 13.09 N, T/W 2.937 / 2.642**, and sheet 09 (12:20) shows exactly that. Confirmed by the coordinator (rated 2480 ± 25 rpm). Sheets 01 and 06 re-plotted at ~12:35: they read rated rpm and the stored pre-set from `design_point.json`, and state the 12.42 mm nominal pre-set for e_eff 14.0 at 2480 rpm and the build-trim acceptance e_eff 14.0–14.5 mm at 2480 rpm (kinematics / coordinator, 13 Nov). The JSON reader now prefers numeric values, because keys repeat as strings in `source`. drivetrain-select re-checks spar / crank / Campbell at the per-blade pitching mass.
6. Rev 5: design point re-run at 502.6 g (10:54, T/W 2.978 / 2.680); sheet 09 and its PNG re-plotted. Closed.
7. Rev 5 build: the static compliance test, the set and the spin check per `design_margin_study.md` §9.7; threadlock the set screw and the jam nut.
8. [HYP]: MR84ZZ mass; Pololu pinion fit on the 3 mm D-shaft; 12 mm belt mass 4.3 g.
