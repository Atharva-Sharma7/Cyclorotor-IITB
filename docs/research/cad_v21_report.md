# CAD v21 (CycloDrone-M2 Rev v21): Margin-Study Design Point S (AutoCAD Mechanical 2027)

Date: 2026-11-13. Supersedes `cad_v20_report.md` as the current module description. v20 is unchanged: `cyclorotor_v20*.lsp` hashes verified, and `cad/cyclorotor_v20.*` still dated 00:30.

**Status: 73 solids; pitch +45.70° / −27.13° at e = 14 (rated, loaded) and +38.51° / −22.44° at the 12.0 mm static pre-set; 0 collisions in every sweep. Envelope 331.8 × 312.5 × 441.1 mm. Module 477.4 g.**

| Thrust | T/W | Note |
|---|---|---|
| **13.27 N** (design point S, 2400 rpm, best estimate, `design_point.json`) | **2.83** | target ≥ 2.75: +3.0 % |
| 13.00 N (S, low end of the literature band) | 2.78 | target ≥ 2.75: +1.0 % |
| **12 N** (Stage 2 reference) | **2.56** | ≥ 2.5 met |

All checks were run in a fresh AutoCAD drawing on the final file. T/W = thrust / (0.4774 kg × 9.80665).

## 1. Files
| File | Content |
|---|---|
| `cyclorotor_v21.lsp` | v20 final (M1 + pad-root fix) renamed (`c21:` / `C21_` / `*c21-` / layer `C21_MODEL` / `CY21*`) + the changes in §2 |
| `cyclorotor_v21_drawings.lsp`, `cyclorotor_v21_figures.lsp` | Drawing generator (REV "v21", file prefix `CycloDrone-M2_RevV21_`) and figure generator (`v21_*` names) |
| `cad/cyclorotor_v21.dwg`, `.stp` (AP214, **73 bodies = 73 solids**, 1.28 MB), `.SAT` (1.39 MB) | Exports from the verified build (rotor 0°, eccentric 0°, e = 14), 2026-11-13 01:04 |
| `cad/cyclorotor_v21_mass_breakdown.csv` (MODULE_TOTAL **477.4**) | Re-exported 2026-11-13 01:08 with the selected ESC (purchased mass only; geometry unchanged) |
| `cad/drawings/CycloDrone-M2_RevV21/` | **Official Rev v21 drawing set**: 9 PDFs + DWG, 2026-11-13 |
| `docs/research/figures/v21_*.png` | New figure set; the `v20_*` set is kept unchanged |

## 2. Changes from v20 (design point S, `design_margin_study.md` §3–§6)
| Item | v20 | **v21** | Parameter | Reason (study §4–§5) |
|---|---|---|---|---|
| Rated speed / rpm limit | 2290 / 2400 | **2400 / 2420** | (controller) | rpm is the thrust lever on the simulated geometry; limit = fold at +25 % compliance (2669) / 1.1 |
| Main shaft | CFRP 15 × 13 | **15 × 11.5** | `C21_SHAFT_RI` 6.5 → **5.75** | Shaft FOS 2.33 at peak load; fold at +25 % compliance 2669 rpm ≥ 2640. Bearing seats unchanged (OD 15) |
| Crank | 7075 10 × 4 | **10 × 4.5** | `C21_CRANK_T` 4.0 → **4.5** | Crank Goodman 1.48 → 1.64. The z-stack moves 0.5 mm down (crank pins +0.5 mm, bbox +0.5 mm in z) |
| Spar (cut M3) | CFRP 8 × 6 | **8 × 6.4**, custom roll-wrapped | `C21_SPAR_RI` 3.0 → **3.2** | Spar FOS 2.24 at 2400 rpm. 7 % less blade + spar centrifugal load keeps both spider bosses at p99 ≥ 2. **The crank-spar joint is BONDED AND PINNED** (drawing sheet 5) |
| ESC | Tekko32 F4 45 A (6.8 g with capacitor) | **iFlight BLITZ E55 Single**: 55 A continuous / 60 A 10 s, 2–6S, BLHeli_32, 4.7 g + 1.0 g capacitor = **5.7 g**, ≈ 35 × 13 mm | `C21_ESC_NAME "ESC_BLITZ_E55"`, `C21_ESC_G 5.7` | 24.1 A at 2400 rpm is 44 % of 55 A (target ≤ 50 %). Selected by drivetrain-select (`component_selection.md` §3a). Fallback if the production CFD lifts rated current above 27.5 A: BLITZ E80 Single (80 A, 9.5–14.5 g) |
| Static slot pre-set | 11.3 mm (2290 rpm) | **12.0 mm** (2400 rpm) | `C21_ECC_STATIC 12.0` | Matches the study (§0 and §6, "≈ 12.0 mm static"); slot 10–16 unchanged; trim on the rig |
| Rods / e_eff | 115.08 / 14 | **unchanged** | `C21_ROD`, `C21_ECC` | Keeps the CFD-simulated schedule |

Everything else is v20 final, unchanged:
- 3-strut stiffening and the motor pad with its root fix;
- M1 standoffs and the strut-foot bond (FOS 3.9);
- L9–L15;
- Ø4 crank pin and 684ZZ;
- boss doublers;
- lower plate 0.3/12/0.3.

## 3. Verification (fresh drawing, final file, 2026-11-13)
| # | Check | Result |
|---|---|---|
| 1 | `(c21:param-check)` / `(c21:table-check)` | none nil / none missing ✓ |
| 2 | `(c21:build 0.0)` | **73 solids** ✓; STEP 73 bodies |
| 3 | Pitch at e = 14 (rated, loaded) | **(45.70 −27.13)** ✓, identical at eccentric 90/180/270° |
| 3b | Pitch at the **12.0 mm** static pre-set | **(38.51 −22.44)**. Slot ends: e 10 → 32.07/−17.82, e 16 → 54.13/−31.92 |
| 4 | `(c21:check 5.0)`, e = 14, eccentric 0° | **0** ✓ (387 s) |
| 4b | `(c21:check 15.0)`, e = 14, eccentric 90°, 180°, 270° | **0** ✓ |
| 4c | `(c21:check 15.0)` at e = 10, **e = 12.0 (pre-set)**, e = 16 | **0** ✓ |
| 5 | `(c21:mass)` | **477.4 g** (geometric 450.2 + purchased 27.2, ESC BLITZ E55), rotating 209.7 g. The ESC change was a purchased-mass edit only: re-checked with `(c21:mass)`, audits clean, bbox unchanged |
| 6 | `(c21:bbox)` | (−165.9, −122.5, −102.1) to (165.9, 190.0, 339.0) = **331.8 × 312.5 × 441.1 mm** |
| 7 | `(c21:foot-bond)` / `(c21:epin)` | FOS 3.9 / 56 MPa (unchanged) |
| — | `CMDACTIVE` after all exports | 0 ✓ |

## 4. Mass delta v20 → v21
| Part | v20 (g) | **v21 (g)** | Δ |
|---|---|---|---|
| MainShaft (15 × 13 → 15 × 11.5) | 23.11 | 38.28 | +15.17 |
| Spar × 4 (8 × 6 → 8 × 6.4, M3) | 39.13 | 32.26 | −6.87 |
| Crank × 4 (10 × 4 → 10 × 4.5) | 12.45 | 14.01 | +1.56 |
| CrankPin × 4 (0.5 mm longer) | 7.30 | 7.50 | +0.20 |
| **Geometric** | 440.1 | **450.2** | +10.1 |
| Purchased (ESC Tekko32 6.8 → BLITZ E55 5.7) | 28.3 | **27.2** | −1.1 |
| **Module** | **468.4** | **477.4** | **+9.0** |

**Against the margin study.** The study's 473.0 g was computed from the pre-M1 v20 CSV (474.7 g) and did not include the motor-pad-root fix (+4.0 g). The CAD gives 477.4 g:
- the study's ≥ 2.75 low-end limit is 482.2 g, so **4.8 g of headroom remains**;
- best-estimate T/W is 2.83, against the study's 2.86 at 473 g.

## 5. Evidence for the report
- **Official drawing set: `cad/drawings/CycloDrone-M2_RevV21/`**: `CycloDrone-M2_RevV21_01_general_arrangement.pdf` … `_08_bearing_cartridge.pdf`, `_09_parts_list.pdf`, `CycloDrone-M2_RevV21_drawings.dwg`.
  - Title block: DESIGN CycloDrone-M2 | **REV v21** | TEAM VAYU CRAFT | TM-68617291604 | DRAWN A. R. Sharma | 2026-11-13 | SHEET n of 9.
  - Sheet 2: spar 8 × 6.4.
  - Sheets 3 and 4: shaft 15 × 11.5.
  - Sheet 5: crank 10 × 4.5, "joint to the 8 × 6.4 spar BONDED AND PINNED".
  - Sheet 6: static pre-set 12.0 at rated 2400 rpm.
  - Sheets 7 and 8: the v20 pad-root and lug notes.
- **Figures** (`docs/research/figures/`): a new **`v21_*`** set, white background, produced as for v20 (`-PLOT` PNG + crop). The **`v20_*` set is kept unchanged** for the v20 record.
  - `v21_iso/top/front/exploded/pitch_mechanism.png`;
  - `v21_vectoring_0/90/180/270.png`;
  - `v21_asm_01…07.png`;
  - `v21_section_drive.png` (shaft 15 × 11.5 labelled);
  - `v21_architecture_callouts.png` (title mass 477.4 g).

## 6. Open items
1. **ESC:** BLITZ E55 selected and in the CAD. Weigh on receipt; if the production CFD lifts the rated current above 27.5 A, switch to the BLITZ E80 (+4 … +9 g; every +1 g lowers T/W at 13.27 N by about 0.006).
2. **FEA (study §6):**
   - re-run Campbell and the cage statics with the 15 × 11.5 shaft and the 8 × 6.4 spar. The stiffer shaft (+50 % EI) moves the cage modes; the 20 × 18 study put a mode on 4P;
   - re-check the crank at 10 × 4.5.
3. **Motor:** BT-11 must show ≥ 30.2 A continuous (24.1 A at 2400 rpm), or choose a motor with a published rating.
4. **Lower-spider boss single-node peak:** FOS 1.04 (p99 2.11). Closed by the boss coupon test.
5. Carried from v20:
   - [HYP] 684ZZ mass, V2812 shaft stick-out ≥ 18 mm, XL330 orientation;
   - epoxy lap-shear coupon;
   - Rohacell 200 WF availability;
   - 8 × 6.4 roll-wrapped spar lead time.
