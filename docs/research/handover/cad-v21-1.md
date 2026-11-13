# Hand-over: CAD v21.1, CycloDrone-M2 Rev v21.1 (§9.4 rev 4 + real V2812 mount, final)

Date: 2026-11-13. Full write-up: `docs/research/cad_v21_1_report.md`. This replaces all earlier v21.1 builds (rev 3 at 07:44; rev 4 with a hubbed pulley at 08:11); their files were overwritten. v21 is unchanged. CAD owner from 10:20: session cad-v21-1. AutoCAD is shared with the showcase session; use only your own documents.

## Rev 6 (2026-11-13 12:14): spar root CF plug + crank pin bore note
**Module 505.1 g** (geometric 476.6 + purchased 28.5), rotating **216.4 g**, **83 solids**, 0 collisions (9 sweeps), pitch unchanged. Spec from drivetrain-select, per `FEA_template_tables.md` "Final-geometry checks".
- `SparRootPlug` ×4: CFRP Ø6.35 h9 / 4.0 × 20, **flush with the blade-root face, z 4 → 24 inside the blade** (where the FEA peak is), DP490 / EA 9466, gap 0.025–0.04; modelled line-on-line at Ø6.4. **+2.43 g** (0.61 each).
  - The 11:38 export had it at the crank end (z −19.5 … +0.5); it was moved at 12:14 on drivetrain-select's correction. Same mass.
- Crank pin bore: Ø4 H7, m6/p6 dowel + Loctite 648, 0.5 × 45° chamfer on the pin (lower) face only. Sheet 05 note, 0 g.
- Per-blade pitching mass (shell 14.50 + spar 8.06 + plug 0.61 + crank 3.50 + pin): **27.76 / 28.25 / 28.75 / 29.24 g** (blades 1–4, pins 1.09 / 1.58 / 2.07 / 2.56 g).
- Outputs:
  - DWG, STEP (83 bodies), SAT and CSV;
  - all 9 sheets re-plotted (05 notes, 09 parts list, 01 mass), 220-dpi PNGs, drawings DWG;
  - `v21_1_architecture_callouts.png` (505.1 g).
- Sheet 09 re-plotted at 12:20 from `design_point.json` (12:00): **rated 2480 rpm, 14.55 / 13.09 N, T/W 2.937 / 2.642** at 505.1 g. The summary block was moved down so row 50 doesn't overlap it.
- **Rated 2480 ± 25 rpm confirmed.** Sheets 01 and 06 re-plotted (~12:35) with PNGs:
  - rated rpm and the stored pre-set are read from `design_point.json`;
  - nominal pre-set 12.42 mm for e_eff 14.0 at 2480 rpm; stop range 12.0–12.9;
  - build trim: accept e_eff 14.0–14.5 mm at 2480 rpm.
- No other geometry changes are planned (coordinator).

## Rev 5 (2026-11-13 10:50, CAD session cad-v21-1, which took over from cad-v19): adjustable eccentric stop, #5200, sheet-09 design point
**Module 502.6 g** (geometric 474.1 + purchased 28.5), rotating 214.0 g; **+1.0 g** against the 501.6 g of the 08:38 build. **79 solids, 0 collisions.** Line by line in `cad_v21_1_report.md` §4a.

| Line | Before | Rev 5 | Δ g |
|---|---|---|---|
| `EccStop_SetScrew_M3x10` (ISO 4029, cup point, A2) | — | 0.41 | +0.41 |
| `EccStop_JamNut_M3` (ISO 4035 thin, A2) | — | 0.29 | +0.29 |
| `TurntableInsert_6061` (+ stop lug R16–23 × 9 × 8) | 5.43 | 5.93 | +0.50 |
| `VectorTurntable_Gear_m08_68T` (lug pocket) | 5.21 | 5.07 | −0.14 |
| `VectorServo_Pololu5200` (was 5198) | 11.30 | 11.30 | 0 |

**Stop design.** The set screw sits on the slot axis, 5.5 mm above the turntable underside. It is tapped 2.4 mm (4.8 threads) into the lug before a nut window (R20.4–22.4 × 6.6, open at the top). The jam nut is tightened on the window face; add threadlock.
- **Setting:** static pre-set 12.0–12.9 (nominal 12.4); 1/8 turn = 0.06 mm; full nut engagement over e = 10.35–16.
- **Why M3 × 10, not ~8:** with an 8 mm screw only 1.6 mm of thread fits before the window, and the nut loses engagement below e ≈ 12.

**Checks:**
- **Walls** around the M3 major Ø: 1.0 above, 4.0 below, 3.0 each side; window side walls 1.2.
- **Thread strength:** strip capacity 2087 N vs the 37.4 N pin force, FOS 56. The 0.8 d engagement is below the 1.5 d rule; that is fine for a 37 N positioning stop (the pin stays clamped by its M4 nut).
- **Slot:** still runs e = 10–16.
- **Static interference** of the stop with every solid: none, at e = 10, 12.0, 12.4, 12.9, 14 and 16 and at eccentric 0/90/180/270°.
- **Collision sweeps:** `(c211:check 15.0)` at e = 10 / 12.0 / 12.4 / 12.9 / 16 (0°), and at e = 14 and 12.4 at 90/180/270°; `(c211:check 5.0)` at e = 14: **0 hits in all 12**.
- **Pitch:** unchanged. 12.0: 38.51 / −22.44; 12.4: 39.87 / −23.37; 12.9: 41.63 / −24.54; 14: 45.70 / −27.13.

**#5200:** Pololu drawing 0J949 (03 Apr 2024) gives gearbox L 9 mm for every ratio except 1000:1, OL max 32.5 mm and a 10 × 12 section, so the envelope matches #5198. **Pololu publishes no mass** (an earlier note said "11 g per Pololu"; that was wrong). The 11.0 g + 0.3 g DRV8838 basis is kept; weigh on receipt.

**Sheet 09:** the design-point note is read from `docs/research/design_point.json` at plot time. It shows status final, 2490 rpm, mass basis 501.6 g, 14.68 / 13.21 N and T/W **2.984 / 2.685**. After kinematics re-runs at 502.6 g, a re-plot (`(c211d:all dir)`) picks up the new values with no code change.

**Outputs at 10:50–10:53:**
- `cad/cyclorotor_v21_1.dwg`, `.stp` (79 bodies), `.SAT`, `cad/cyclorotor_v21_1_mass_breakdown.csv`;
- all 9 sheets + `CycloDrone-M2_RevV21.1_drawings.dwg`; sheets 01 (mass), 06 (stop) and 09 (parts list) changed;
- `docs/report/figures/drawings/CycloDrone-M2_RevV21.1_0*.png` (220 dpi, pypdfium2);
- `docs/research/figures/v21_1_*`: iso, top, front, exploded, pitch_mechanism, vectoring_*, asm_01…07, architecture base/anchors/callouts (502.6 g, callout 6 "M3 stop"). `section_drive` is unchanged (its plane misses the stop).

**Next:**
- Done: design_point.json re-run at 502.6 g (10:54, T/W 2.978 / 2.680); all sheets re-plotted, sheet-09 PNG re-rendered, drawings DWG saved (~11:00).
- **AutoCAD:** worked only in documents this session created (`cyclorotor_v21_1.dwg`, then saved as the drawings DWG; figures in an unsaved scratch `Drawing3.dwg`). The showcase session's `cyclocopter_v21_1.dwg` was not touched.

## Result before rev 5 (exports 08:38, drawings 08:40)
- **77 solids, 0 collisions:**
  - 5° steps at e = 14;
  - 15° steps at e = 10, **12.4 (pre-set)** and 16;
  - 15° steps at 90/180/270°.
- **Pitch:** +45.70 / −27.13° at e_eff 14; +39.87 / −23.37° at the 12.4 mm pre-set.
- **Mass 501.6 g** (geometric 473.1 + purchased 28.5), rotating 214.0 g. **+0.2 g against the 501.4 g target**; line by line in the report §4.
- **T/W at 2490 rpm:** 2.98 central; **2.685 at the low edge** (+2.3 % over the 2.625 floor, +7.4 % over the official 2.5).
- **Envelope:** 331.8 × 312.5 × 465.6 mm.
- **Applied:**
  - 20 × 17.5 shaft; 61804 at span 70; cartridge OD 35 / L 77;
  - 88T/16T 5.5 : 1 with 14 mm faces, Gates 2MGT 12 mm 130T at C 74.5;
  - pre-set 12.4; rated 2490;
  - M2, M4, PIN4 (MR84ZZ), ROD15, STRUT; E55; dense pad-root core; `C211_TTB_W` fix.
- **Motor side (drivetrain-select):**
  - real V2812 (Ø32.9 × 24.55 body, 14 mm shaft);
  - **hubless threaded 16T** seated on the bell (2.41 g);
  - **4 × Al M3 standoffs Ø5.5/3.2 × 32.8** on the Ø19 pattern as the riser (5.57 g, FOS 4.9).

## Outputs
| What | Path |
|---|---|
| CAD source | `cyclorotor_v21_1.lsp`, `cyclorotor_v21_1_drawings.lsp`, `cyclorotor_v21_1_figures.lsp` |
| Model exports | `cad/cyclorotor_v21_1.dwg`, `.stp` (77 bodies), `.SAT`, `cad/cyclorotor_v21_1_mass_breakdown.csv` (MODULE_TOTAL 501.6) |
| **Drawings (official Rev v21.1)** | `cad/drawings/CycloDrone-M2_RevV21.1/CycloDrone-M2_RevV21.1_01_general_arrangement.pdf` … `_09_parts_list.pdf`, `CycloDrone-M2_RevV21.1_drawings.dwg` |
| **Figures** | `docs/research/figures/v21_1_*`: iso, top, front, exploded, pitch_mechanism, vectoring_0/90/180/270, asm_01…07, section_drive, architecture_callouts (+ base, anchors). The `v20_*` and `v21_*` sets are kept |

## Pending small change
Upper-spider boss doubler, if the FEA sub-model asks for it. The lower-spider `BossDoubler` code is the template, and there is ≈ 11 g of floor margin.

## For other owners
- **drivetrain-select / FEA:** pad-root at the 18 mm bore and 14.6 mm plate; frame modes with the taller cartridge and the 32.8 mm standoff motor stack; Campbell.
- **BOM** (parts changed vs v21):
  - `MainShaft` 20 × 17.5 41.54 g; `MainBearing_61804` 2 × 18 g; `BearingCartridge` 26.59 g;
  - `ShaftPulley_2MGT_88T` 12.45 g; `MotorPulley_2MGT_16T_hubless` 2.41 g; `MotorStandoff` 4 × 1.39 g (Al M3 M-F, Ø5.5 × 32.8); belt 12 mm 130T 4.3 g;
  - `VectorServo_Pololu5200` 11.3 g (rev 5; was 5198);
  - rev 6: `SparRootPlug` 4 × 0.61 g;
  - rev 5: `EccStop_SetScrew_M3x10` 0.41 g, `EccStop_JamNut_M3` 0.29 g, `TurntableInsert_6061` 5.93 g;
  - `RodBrgMR84` 4 × 0.55 g; `EccentricPin` Ø4 2.81 g;
  - `Rod` 1.5 mm 8.63 g (4);
  - `Strut_*` 4.5 × 2.5 2.75 g each (axis length 161.1 mm, same as v21);
  - `UpperSidePlate` 0.3/14/0.3 16.86 g.

  `MotorRiser` is gone.
- **Assembly:** standoff male end ≤ 3.5 mm into the motor base (confirm the screw depth on the delivered motor); M3 through-bolts + washers through the pad (no self-tapping); threadlock the hubless pulley.
- **Firmware:** governor 2490 rpm ± 25; ESC current limit; Pololu encoder PID and homing.

**FEA note (drivetrain-select, after 10:20):** the final 2490 rpm FEA checks need no v21.1 geometry change; every checked item passes as built. Two optional improvements are recommended but not adopted, so do not model them unless the coordinator asks:
- a 0.5 × 45° chamfer at the crank-bore exit on the pin side;
- a 20 mm CF plug (Ø6.4/4) bonded into each spar at the crank end, +0.6 g per blade.
