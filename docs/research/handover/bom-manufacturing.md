# Handover: BOM, mass ledger, manufacturing plan (Stage 2 deliverables 6, 8, 9)

Session: bom-manufacturing, 2026-11-12. **Revision 2:** drive and actuation now follow `component_selection.md` / `handover/drivetrain-select.md`. Inputs: CAD v18 (`cad/cyclorotor_v18_mass_breakdown.csv`, `cyclorotor_v18.lsp` read-only), `cad_v16/17/18_report.md`, `FEA_report_v16.md`, `mechanical_design_research.md`, `component_catalog.csv`, `component_selection.md`, `Bills/`.

## Files (only these were written)
- `docs/research/BOM_v18.csv`: 43 item rows + TOTAL. That is 26 CAD v18 part ids covering all 51 solids (v19 names, with the v18 CAD name in `cad_v18_solid_name`), 2 new rod-eye bearing rows, 5 purchased items (ESC, wiring, belt, fasteners, hall index), 6 consumables and 4 tooling/NRE rows. The mass columns are `mass_cad_v18_g`, `mass_v19_projected_g` and `delta_g`. Cost columns give prototype and 5-off unit/total INR, with a source URL or [HYP] basis.
- `docs/research/mass_ledger_v18.md`: v18 vs v19-projected ledger, groups, itemised lumps, material/component selection justification, as-built estimate.
- `docs/research/manufacturing_assembly_plan.md`: processes, fits (61802 spacing, rod-eye bearings, greased pivots, m 0.8 gear, 9 mm belt, hall gap), fixtures, assembly with the XL330/hall bench check, balancing, inspection (adds I-7b motor bench test), DFM, schedule, **§9.1 purchase lead-time list**, cost summary.

## Numbers
| | CAD v18 | **v19 projected** |
|---|---|---|
| Module | 460.9 g, T/W 2.65 | **476.7 g, T/W 2.57**: 473.7 g / 2.58 per `component_selection.md` §7, plus the brass pinion (+3.0 g), which that table leaves out |
| Rotating | 197.9 g | 207.5 g |
| Margin to T/W 2.5 (489.5 g) | 28.6 g | 12.7 g |
| Cost, prototype | ₹63,800 (rev 1, placeholders) | **₹61,229** |
| Cost, 5-off per module | ₹34,730 | **₹32,602** (₹1,63,010 for 5) |

## Findings for other sessions
1. **CAD v19 session:** `ServoPinion` becomes brass m 0.8 15T: 3.54 g, not 0.54 g PA-CF. Add a brass density (≈ 8 500 kg/m³) to the density table. The gear centre distance becomes 33.2 mm (68T + 15T at m 0.8), not 33.0. The rod-eye bearings (8 solids) take v19 to 59 solids.
2. **T/W risk:** the as-built estimate beyond v19 is ≈ 491 g (T/W 2.49). It adds blades at the layup estimate (+10 g), the turntable insert (+2), the cartridge flange (+1.5), a hubbed 16T pulley (+2.6) and a longer shaft (+1.4), and subtracts trimmed motor leads (−3). The blade mass decides whether the module passes. Make and weigh the first blade early. Mass levers are listed in ledger §5.
3. **Long-lead purchases (order 12–13 Nov):**
   - XL330-M288-T: import, 2–3 weeks + customs.
   - V2812 KV925: thin Indian stock; the back-up motor is import-only.
   - Gates 2MGT 9 mm belt: import.
   - NTN 6802LLU: ~3-week backorder, so use the SKF 61802 pack via Moglix.

## Still open
- Turntable Al insert, cartridge flange and standard igus bushing size need a CAD decision (plan §8). None were applied.
- Quotes to obtain: CNC parts, sandwich skins + Rohacell core, 8×6 and 15×13 roll-wrapped tubes, XL330 landed cost, Gates belt.
- When CAD v19 publishes its mass CSV, replace the `mass_v19_projected_g` column with it. The generator scripts are in this session's scratchpad (`make_bom_v19.py`, not in the repo), so other sessions should edit the CSV by hand.

---

# Revision 3 (2026-11-12, evening): DFMA tables + mass-reduction list for cad-v19

New file: `docs/research/DFMA_template_tables.md`. It holds the DFMA table (Blade, Frame, Shaft, Hub, Pitch mechanism, Linkages), the assembly sequence with the difficult steps marked ⚠, how DFMA changed the design, and the BOM summary. BOM totals tie to `BOM_v18.csv` (476.7 g, ₹61,229, ₹32,602 per module). I also fixed an error in my own files: XT30 → XT60, because XT30 is rated ≈ 15 A against ≈ 22 A.

## A. Mass baseline (realistic as-built)
| Item | g |
|---|---|
| As-built estimate, ledger rev. 2 | 491.2 |
| + cartridge 45 → 55 mm (`FEA_report_v19_netload.md` §6) | +4.4 |
| + motor riser for the pulleys raised 30 mm (§6.1 of that report; not costed anywhere yet) [HYP] | +3.0 |
| **Baseline** | **498.6 g → T/W 2.45 at 12 N (fails; limit 489.5 g)** |

## B. Mass reductions for cad-v19

### Low risk: apply all of these
FEA margins are kept or improved for every item below.

| # | Change | Δ g | CAD parameter / item | FEA check (margin kept) |
|---|---|---|---|---|
| L1 | **Blade skin: 2 plies of ≈ 93 gsm (1K twill or spread-tow) instead of 2 × 150 gsm**. Keeps the ±45/0-90 two-ply architecture. Blade 18.8 g (layup estimate) → 14.5 g; CAD 16.3 → 14.5 g | **−17.2** vs as-built (−7.2 in CAD terms) | `C18_RHO` "BLADE" 145 → **129** kg/m³ | Torsion GJ ×0.6 → twist 0.036° → ≈ 0.06° (limit 1°, FEA §8). Bending is carried by the unchanged spar (Tsai–Wu ≈ 4). Lower blade mass and pitch inertia **reduce** centrifugal load, spar stress and the rod resultant (F ∝ I_p Ω², netload §1), which raises the runaway fold speed. **Must re-run** `cage_model.py`/Campbell, because blade mass moves the axial blade-translation mode (4P-fix mode). Supply risk: 1K or spread-tow fabric may be import (≈ 2 weeks); fallback is 1 ply 200 gsm ±45 + UD 0° strip at the root |
| L2 | **Ti Gr5 screws** for all 14 M3/M2.5 screws (standoffs, motor, cartridge, spigot) | **−3.0** | `C18_PURCHASED` Fasteners_adhesive 15 → **12** | Ti-6Al-4V ≥ class 8.8 strength; inserts unchanged (SF ≈ 10) |
| L3 | **15T m 0.8 pinion in 7075-T6 hard-anodised** (RC-type alloy pinion) instead of brass | **−2.4** | ServoPinion material brass → `AL7075` (3.54 → 1.17 g) | Lewis 47 MPa at the SF-2 load vs 7075 endurance 159 MPa → SF 3.4. Low cycle count (servo moves only when vectoring) |
| L4 | **Upper hub OD 27 → 23** (lower hub unchanged) | **−2.5** | new `C19_HUB_RO_UP` 11.5 (`C18_HUB_RO` 13.5 kept for the lower hub) | Hub–spider bond 0.40 → 0.67 MPa vs 5 MPa (SF 7.5). The **lower** hub stays at 27 because it is in the lateral compliance path of the rod resultant (netload §4.1) |
| L5 | **Machined hub-less 16T motor pulley** (D-bore, bonded + cross-pin) instead of the hubbed off-the-shelf part assumed in the as-built estimate | **−2.6** vs as-built | none (CAD already 2.44 g) | Torque 0.218 N·m on a bonded Ø4–5 bore: < 1 MPa |
| L6 | **Wiring 10 → 8 g**: ESC on the upper plate beside the motor, 18 AWG battery pair 100 mm to an XT60, thin TTL lead | **−2.0** | `C18_PURCHASED` Wiring 10 → **8** | 18 AWG silicone at 22 A over 100 mm is acceptable (short, cooled); the motor leads are already in the motor mass |
| L7 | **ESC capacitor 2 g → 1 g** (35 V 220 µF low-ESR radial) | **−1.0** | ESC 7.8 → **6.8** | Verify ripple on the bench |
| L8 | **Extend the cartridge 14 mm downward through the upper plate**, into the free 10 mm side gap plus the plate thickness. Keep the 50 mm bearing spacing; the lower bearing centre moves from z 283.5 to ≈ 269.5 | **−1.5** (motor riser 30 → 16 mm) | cartridge start z = `plate_hi` − 8 (2 mm above the rotating upper spider) instead of `plate_hi` + `C18_PLATE_T`; plate bore to Ø28.2 | Shorter overhang to the crank pins (≈ −5 %) → **lower** bearing loads and hub shift. Re-run `cage_netload.py` to confirm the fold speed rises. Clearance to the upper spider must be checked (spider top at z 265) |
| | **Low-risk total** | **−32.2 g** | | **498.6 → 466.4 g → T/W 2.62 at 12 N**. Without L1: 483.6 g → T/W 2.53 |

### Medium risk: only after a `frame_model.py` / joint re-check
| # | Change | Δ g | CAD parameter | Why medium |
|---|---|---|---|---|
| M1 | Lower side plate skins 0.5 → 0.3 mm | −7.2 | new lower-plate density 300 → 197 (`SANDWICH_LO`) | Lower-plate stress is < 1 MPa (FEA §4), but plate bending stiffness ×0.6. The frame first mode (57.9 Hz) must stay ≥ 1.3 × 1P (38.2 Hz at 2290 rpm). Insert pull-out capacity also drops |
| M2 | Crank arm 4 → 3 mm, keeping a 4 mm clamp boss | −2.3 (−3.1 without the boss) | `C18_CRANK_T` 4 → 3 + boss | Fatigue SF ≈ 7 → 5 (FEA §9). The spar bond needs the boss (3.8 MPa without it vs 5 MPa allowable). It changes the z-stack, so re-run collision and pitch-range |
| M3 | Rod-eye 693ZZ → 683ZZ (3 × 7 × 3, ≈ 0.5 g) | −1.3 | rod-eye bearing | 683 rating UNVERIFIED (`component_catalog.csv`). Use it only if the datasheet gives C ≥ 400 N |

### Do not touch (margin marginal or the part is in a critical path)
- **Spiders:** Tsai–Wu ≈ 1.9 at the hole; the 6 mm core is the 4P fix.
- **Shaft 15 × 13:** SF 1.3 at 60 N rotating bending; it is also the main compliance source of the runaway.
- **Cartridge wall and main bearings:** L10 and tilt sit in the compliance path.
- **Lower hub.**
- **Spars:** 8 × 6 is the only stock size, and the crank-clamp crush risk.
- **Eccentric pin Ø5:** R10.
- **Turntable:** the rim carries Lewis SF 2.9, and the slot plus insert occupy the web, so ≤ 1 g is available.
- **Standoffs:** stress < 1 MPa, but they set the frame modes, and the next frame mode (172 Hz) is only ≈ 13 % above 4P at 2290 rpm.
- **Upper side plate:** skin 59 MPa; carries the bearing, belt and motor loads.

## C. Alternative: rate the module at 12.5 N
| Mass | T/W at 12 N | T/W at 12.5 N |
|---|---|---|
| 491.2 g (ledger rev. 2) | 2.49 | 2.60 |
| 498.6 g (baseline A) | 2.45 | 2.56 |
| 466.4 g (after the low-risk cuts) | 2.62 | 2.73 |

**Note:** a 12.5 N rating passes T/W on paper, but it moves the margin onto the least certain numbers.
1. **Thrust evidence:** at 2290 rpm the 3D band is 11.8–12.3 N (k_T 0.95–0.99) and 10.0–12.4 N (k_T 0.80–1.00). 12.5 N lies above every band, so the claim rests on extrapolation.
2. **Speed:** at a fixed schedule, 12.5 N needs ≈ 2 337 rpm (×√(12.5/12)). At k_T 0.8 it would need ≈ 2 560 rpm. That is above the predicted fold speed (≈ 2 515 rpm with the pre-set eccentric) and the ≤ 2 400 rpm limiter (`FEA_report_v19_netload.md` §4.4). Raising e instead (the e = 15 point gives ≈ 13.7 N) lowers the fold speed to ≈ 2 405 rpm (+5 %).
3. **Drive:** shaft power +6 % (≈ 237 W), motor current ≈ 23.5 A, belt SF 1.95 → ≈ 1.84. Motor thermal (the residual R2 risk) gets worse; the ESC is fine.
4. **Recommendation:**
   - Keep the **12 N rating** and apply the low-risk mass cuts (T/W 2.62).
   - Report 12.5 N only as a **test-demonstrated stretch point**, measured on the spin rig after the eccentric trim.
   - T/W is defined at the demonstrated thrust, so a measured ≥ 12.5 N would add margin without being relied on now.

**Status:** the cuts in B are proposals for cad-v19 and are **not** applied in `BOM_v18.csv` or `mass_ledger_v18.md`. Those files still show the v19 projection of 476.7 g. Update them once CAD v19 publishes its mass CSV.

---

# Revision 4 (2026-11-12): report charts

Folder `docs/research/figures/bom/`. Each figure is a 300 dpi PNG plus an SVG at 6.3 in wide (Word text width). Built with the dataviz method: the reference palette was validated (slots 1–3, plus the blue/red pair), thin rounded bars, hairline grid, legends and direct labels. Regenerate with `python docs/research/figures/bom/make_bom_figs.py` (run from the repo root; matplotlib is in the user site, so do not use `python -I`).

| File | Content |
|---|---|
| `fig_bom_mass_by_subsystem` | Ranked bars across 8 subsystems: rotor/blades 163.4, drivetrain 92.3, frame 91.1, pitch mechanism 49.5, bearings 24.5, actuator 22.1, electronics 18.8, fasteners 15.0 → 476.7 g (v19 projected). Computed from the BOM CSV |
| `fig_bom_mass_waterfall` | Left: CAD versions v15 707 / v16 457 / v17 459 / v18 461 g. Right: v18 → v19 bridge (+15.8 selected parts, +7.4 cartridge + riser, +14.5 as-built allowances → 498.6 g; −32.2 low-risk cuts → 466.4 g), with the 489.5 g T/W 2.5 limit line. The right axis starts at 450 g and totals are drawn as level markers, not truncated bars |
| `fig_bom_cost_by_category` | Prototype vs 5-off per module across 10 categories (₹61,229 / ₹32,602) |
| `fig_bom_tw_vs_mass` | T/W against mass at 10 / 12 / 12.5 N, with the 2.5 line and markers at 460.9, 466.4 and 498.6 g |

**Part (2) is pending:** `docs/research/cad_v19_report.md` and `cad/cyclorotor_v19_mass_breakdown.csv` did not exist when this revision finished. When they appear:
1. Create `BOM_v19.csv`: copy of `BOM_v18.csv` with a new column `mass_v19_cad_g` (CAD masses, v19 part names) and a recomputed TOTAL.
2. Update `mass_ledger_v18.md`, or create `mass_ledger_v19.md`.
3. Re-run the figure script. It switches to `BOM_v19.csv` / `mass_v19_cad_g` automatically. The subsystem mapping is by part-name keywords and asserts if a part is unmapped.
4. Edit the hard-coded waterfall steps (`steps`/`bridge`) to the final CAD numbers.

---

# Revision 5 (2026-11-12, 21:20): final v19 BOM, ledger and charts

Input: `cad/cyclorotor_v19_mass_breakdown.csv` re-exported at 21:11, which reads MODULE_TOTAL **465.5 g**. The earlier 20:44 export (484.4 g) predates the cuts; a copy was kept only as the "before cuts" reference.

| File | Change |
|---|---|
| `docs/research/BOM_v19.csv` (new) | 45 item rows + TOTAL. Columns: `mass_cad_v18_g`, `mass_v19_projected_g`, **`mass_v19_cad_g`**, `cad_v19_solid_name`, `delta_v19cad_vs_v18_g`, and costs. New rows: TurntableInsert_6061 (5.18 g) and MotorRiser (1.81 g). Pinion now 7075 (1.27 g). Purchased masses come from `C19_PURCHASED` in the LISP, because the CSV writer can round them to whole grams. The sum of rows is 465.43 g = CAD 465.5 g; rotating 198.72 g = CAD 198.7 g |
| `docs/research/mass_ledger_v19.md` (new) | Supersedes `mass_ledger_v18.md`, which is kept for history. Contains the itemised ledger (v18 / v19 projected / v19 CAD), subsystems, the applied cuts with per-part grams (−18.9 g total), the remaining as-built uncertainty (≈ 461–474 g → T/W 2.58–2.65) and cost |
| `docs/research/DFMA_template_tables.md` | BOM summary now at CAD v19 (465.5 g, ₹63,529 / ₹33,942). Adds a "design for weight" row; blade skin text updated |
| `figures/bom/*.png/.svg` | Regenerated from `BOM_v19.csv`. The waterfall goes v18 460.9 → +15.8 selected parts → +7.7 FEA/DFM → 484.4 → −18.9 cuts → 465.5 g, with the 489.5 g limit line. The T/W markers are at 460.9 / 465.5 / 484.4 g |

**Final numbers:**
- Module 465.5 g (geometric 434.7 + purchased 30.8), rotating 198.7 g, 61 solids.
- **T/W 2.63 at 12 N**; the minimum thrust for T/W 2.5 is 11.41 N; mass margin 24.0 g.
- Cost: **prototype ₹63,529**, **₹33,942 per module for 5** (₹1,69,710). The +₹2,300 vs rev. 2 comes from 1K blade fabric, Ti screws, the longer cartridge, and the insert and riser.

**Not updated** (not my files): `docs/report/Stage2_report.md` still quotes 476.7 / 491.2 g and ₹61,229 / ₹32,602. Its figure `r2_tw_vs_mass.png` should switch to 465.5 g, or use `figures/bom/fig_bom_tw_vs_mass.png`. `manufacturing_assembly_plan.md` §1/§10 still describe the rev. 2 projection; this ledger and BOM are authoritative.

---

# Revision 6 (2026-11-12): supplementary-files packager (dry run only)

New: `tools/package_submission.py`. It builds `submission/VAYU_CRAFT_TM-68617291604_Stage2/` with the layout of `docs/report/template_tables_traceability.md` §(f).
- It only ever copies: `shutil.copy2`, sources read-only.
- The default is a **dry run**: it prints a manifest per folder, the raw size and an estimated zip size (deflate per file).
- `--list` shows every file.
- `--build` copies the files, writes `00_README.md` (each file → its source → report section) and zips the folder. `--force` is needed to replace an existing build.
- Run it with plain `python` from the repo root (≈ 10 s).

**Dry run 2026-11-12: 655 files, 104.1 MB raw, ≈ 41.5 MB zipped.** Nothing was built (`submission/` does not exist).
- Largest groups:
  - FEA input decks: 294 `.inp`, 56 MB;
  - CFD case set-ups: 131 files, 15.9 MB, mostly the 2.9–4.2 MB `dynamicMeshDict` motion tables, which the cases need;
  - CFD force histories: 43 files, 11.8 MB;
  - report PDF + DOCX: 6.5 MB.
- Excluded: `*.bak`, `*.dwl*`, `__pycache__`, `*.pyc`, animation frames `frame_NNNN.png`, `*.msh`/`polyMesh`, CFD time and processor directories, `.frd` and other CalculiX outputs. The FEA `frame_v18_*.png` structure plots are kept.
- Only the Windows-side `cfd/` case dictionaries are read; the WSL run is untouched.
- **Pending:** `docs/research/CFD_results_v18.md` does not exist yet. It is listed as missing, and the README records it as "not yet available".
- The AI-use statement (folder 11) has no file of its own: the README points to table (c) of `template_tables_traceability.md`.
- Folder `12_supporting_reports` adds the background research reports. Internal handover notes are not packaged.

**Before the final `--build`:**
1. Wait for the final CFD v18 and FEA results.
2. If the size limit is tight, the FEA decks can drop the `runs/template/*` solid decks: −35 MB raw. Do this by editing the `05_structures/decks` rule.
3. Confirm the size limit with the organisers.

---

# Mass round 2 for CAD v20 (2026-11-12)

**Inputs:**
- Masses: `cad/cyclorotor_v19_mass_breakdown.csv` (465.5 g).
- Margins: `FEA_template_tables.md` (CAD v19 final, 2290 rpm).
- Rule: no cut on a part whose FOS is < 2. Every cut keeps its part at FOS ≥ 2.

**Planned v20 additions, per the request:**
- upper-plate stiffening +10 … +20 g;
- Ø4 crank pin +3.4 g;
- spider-boss doublers ≈ +1 g;
- lower-plate core 5 → 8 mm ≈ +1.5 g.

That gives **481.4 – 491.4 g**. T/W ≥ 2.6 at 12 N needs ≤ **470.6 g**.

## Low risk (recommended: apply all)
| # | Cut | Δ g | CAD parameter | FEA check (FOS after the cut) |
|---|---|---|---|---|
| **L9** | Turntable web pockets. Through-windows in the PA-CF web between the insert hub (R 11) and the rim root (R ≈ 26); 3 spokes ≥ 6 mm wide. The insert web/pin-boss sector (9 mm wide toward the pin, slot 10–16 + boss R 4.5) and the hall-magnet pocket stay solid | **−3.0** | new `C20_TT_POCKETS 3`, `C20_TT_POCKET_RI 12.5`, `C20_TT_POCKET_RO 23.0`, spoke width 6, sector to skip = insert web ± 15° | PA-CF with insert: 12.3 MPa → FOS 7.5 static / 3.0 fatigue. The load path pin → Al insert → 61800 bypasses the web. The rim (Lewis 32 MPa, SF 2.9) is untouched. Turntable torque ±0.126 N·m through the spokes is trivial. The 162.5 Hz lower-plate mode carries the turntable mass, so less mass raises it |
| **L10** | Lower side plate **0.3/12/0.3** instead of the planned 0.5/8/0.5: thin skins, thick core | **−4.8 vs plan** (22.97 → 18.16 g; −2.9 g vs v19) | new material `SANDWICH_LO` (2 × 0.3 × 1550 + 12 × 52) / 12.6 = **123 kg/m³**; lower-plate thickness `C20_PLATE_T_LO 12.6` | Bending stiffness D ∝ t_f·h² = 45.4 vs 36.1 for the plan (**+26 % stiffer**) at −21 % mass, so the 162.5 Hz mode rises further than with the plan. Lower-plate skin stress < 10 MPa (FEA v16 < 1 MPa; frame runs 8 MPa beam) → FOS > 10. Core shear (60 N on a 20 × 12 arm) 0.25 MPa vs 0.8 MPa → SF 3.2. Inserts for spigot/servo/standoffs: potted, ≤ 60 N. **Cost:** the stack grows 6 mm downward (re-run collision/bbox) |
| **L11** | Motor leads trimmed from 250 mm to ≈ 60 mm, now counted in CAD | **−2.6** | `C20_MOTOR_G` 78.6 → **76.0** | n/a (wiring) |
| **L12** | Rods from 2 mm QI CFRP plate. Eye bosses kept at 4 mm (693, crank end) and 2.5 mm (MR85) as bonded doublers | **−3.5** (rotating) | `C20_ROD_T` 3.0 → **2.0**; new `C20_ROD_BOSS_E 2.5` (`ROD_BOSS` 4.0 kept) | Euler P_cr 1 108 → 328 N vs 39.5 N → **FOS 8.3**. Eye bearing stress is unchanged (bosses). Net tension ≈ 5 MPa. Note: if the Ø4 crank pin forces 693 → 694ZZ (4 × 11 × 4), the crank-end eye needs R ≥ 7.5. Coordinate with the crank-pin change |
| **L13** | Wiring 8 → 6 g: XL330 TTL + hall in one 28 AWG silicone harness (≈ 0.8 g), short JST connectors; XT60 kept (≈ 22 A) | **−2.0** | `C18/C19_PURCHASED` Wiring 8.0 → **6.0** | n/a |
| **L14** | Turntable spigot bored hollow Ø5 (can take a through-bolt) | **−0.8** | new `C20_SPIGOT_RI 2.5` | Root bending 1.6 N·m + 60 N: 16.3 → 17.4 MPa; FOS 16 vs Sy 276 / 5.5 vs Se 96. The 61800 k6 seat is unaffected |
| **L15** | Ti Gr5 for the remaining steel M2 hardware: 4 crank pinch screws, 4 crank-pin nuts, 2 servo screws (≈ 1.2 g of the 12 g lump) | **−0.5** | Fasteners_adhesive 12.0 → **11.5** | Ti-6Al-4V ≥ 8.8 class; pinch torque 0.15 N·m unchanged |
| | **Low-risk total** | **−17.2 g** | | v20 = 481.4 … 491.4 − 17.2 = **464.2 … 474.2 g → T/W 2.64 … 2.58** at 12 N |

## Medium risk: need a check
**Sent to drivetrain-select (`local_ed52736e`) on 2026-11-12; no answer yet.**

| # | Cut | Δ g | CAD parameter | Why it needs a check |
|---|---|---|---|---|
| M1 | Standoffs 6 × 4 → 6 × 5 pultruded | −11.3 | `C19_STANDOFF_RI` 2.0 → 2.5 | Stress < 1 MPa (v16), but the standoffs now anchor the stiffening struts. EI ×0.645 → frame compliance and modes (162.5 / 252.8 Hz vs 4P) need the frame FEA re-run |
| M2 | Upper plate / motor pad as a thin-skin/thick-core sandwich, e.g. 0.3/14/0.3, instead of a 0.5/10/0.5 pad | ≈ −20 % of the plate's areal mass (≈ −4 … −6 g) | upper-plate material/thickness | Same stiffness at lower mass. Risk: potted-insert pull-out in 0.3 mm skins at the cartridge (513 N bearing reaction) and the strut anchors |
| **M3** | Spar 8 × 6 → **8 × 6.4** custom roll-wrapped | **−6.9** (rotating) | `C19_SPAR_RI` 3.0 → **3.2** | Stress 53 → 61 MPa → **FOS 2.45** (≥ 2) vs the 150 MPa screen; crank torsion τ 19 MPa. Lower rotating mass also lowers the lower-spider boss load (its FOS is 0.72 peak). Risks: crank pinch clamp on a 0.8 mm wall (go bonded + pinned) and custom-tube lead time. **Needed if the stiffening comes in at +20 g:** with M3, worst case 467.3 g → T/W 2.62 |
| M4 | Lighter vectoring actuator or a lower gear ratio. Turntable torque ±0.126 N·m; XL330 margin > 15× | −6 … −9 | servo envelope / `C19_SERVO_G` | Needs a multi-turn + encoder part in that mass class. Drivetrain-select's call |

## Checked and rejected
| Part | Reason |
|---|---|
| Blade skin thinner (beyond L1) | Skin FOS 8.9, but **tip twist 0.58° vs the 1° limit**, and the FEA twist is 10× the hand estimate (GJ unverified). Thinning by 30 % would put the twist ≈ 0.85° |
| Spiders (both) | Lower FOS **0.72** peak / 1.47 p99 (needs a doubler); upper 2.1 p99 → no cut |
| Crank 10 × 4 | Goodman **1.6** < 2 |
| Main shaft 15 × 13, cartridge | Shaft FOS 1.29; both set the runaway compliance |
| Lower hub | In the rotor lateral-compliance path |
| Shaft pulley rim lightening | A 3 → 2 mm rim between 4 spokes takes the belt-span bending to ≈ 35 MPa → fatigue screen 37 MPa, FOS ≈ 1.07 |
| Motor pulley hub-less | Rejected by cad-v19 (no saving in the stack) |
| Pivot bushings | Greased p·v SF 1.4 |
| Belt width | Belt SF 1.43 at the slot point |
| Turntable Al insert | FOS 2.4 static / 2.2 Goodman: too close to 2 to trim |
| Eccentric pin Ø5 | Ø5 is fixed by the MR85 bore; FOS 8 but only ≈ 1 g available (hollow), not worth the press-fit risk |
| Servo bracket | There is no bracket in CAD v19 (XL330 screwed to the lower plate) |
| Fasteners to Al 7075 | Standoff and cartridge screws carry the frame loads; Ti (L2, L15) is the floor |

**T/W summary at 12 N (v20):**

| Stiffening | With L9–L15 | With L9–L15 + M3 |
|---|---|---|
| +10 g | 464.2 g → 2.64 | 457.3 g → 2.68 |
| +20 g | 474.2 g → **2.58** | 467.3 g → 2.62 |

M1/M2/M4 are upside if drivetrain-select's frame FEA confirms them.

---

# Revision 7 (2026-11-12, ≈ 23:50): v20 preparation (M1–M4 dropped as instructed)

- **Packager → v20:** `tools/package_submission.py --cad-version N` (default **20**).
  - Picks up the v20 DWG/STEP/SAT/CSV, `cyclorotor_v20*.lsp` (model, drawings, figures), `cad_v20_report.md`, `cad/drawings/cyclorotor_v20_*.pdf`, the `v20_*` renders, `BOM_v20.csv` and `mass_ledger_v20.md`.
  - Also picks up `docs/report/evidence_matrix.md`, the final report PDF/DOCX, and `FEA_template_tables.md` with `figures/fea_template` CSV/JSON.
  - The v19 CAD CSV and the v18/v19 BOM and ledgers go into the history folders.
  - Wildcard rules that match nothing are now reported as missing.
- **Dry run 23:45:** 763 files, 120.9 MB raw, ≈ 49.4 MB zipped. Missing:
  - v20 CAD files and v20 drawings;
  - `cad_v20_report.md`;
  - `evidence_matrix.md`;
  - `CFD_results_v18.md`;
  - `BOM_v20.csv` and `mass_ledger_v20.md`.

  **No `--build` until the coordinator says so.**
- **BOM v20 generator** is ready (scratchpad `make_bom_v20.py`) and tested on a mock v20 CSV.
  - New rows: StrutCollar, StrutFoot ×3, Strut ×3, MotorPad, and RodEyeBearing_694ZZ if the Ø4 crank pin needs it.
  - Text for the L9–L15 cuts is in place.
- **Charts:** `make_bom_figs.py` picks the newest `BOM_vNN.csv` and accepts `--bom/--cad/--out` for testing.
  - For v20 the waterfall shows CAD versions v15–v19 on the left.
  - On the right: v19 465.5 → frame stiffening → other FEA changes → cuts L9–L15 → v20.
  - The axis grows if v20 is heavier than 496 g.
- A background watcher is waiting for `cad/cyclorotor_v20_mass_breakdown.csv` (newer than the v20 LISP) plus `docs/research/cad_v20_report.md`.

---

# Revision 8 (2026-11-12, ≈ 23:58): CAD v20 BOM, ledger, charts, packager

Input: `cad/cyclorotor_v20_mass_breakdown.csv` (23:38) + `cad_v20_report.md` (23:39). CAD v20 totals:
- module **474.7 g** (geometric 446.4 + purchased 28.3);
- rotating 199.7 g;
- 72 solids;
- **T/W 2.58 at 12 N**, 14.8 g margin to the 2.5 limit.

| File | Change |
|---|---|
| `docs/research/BOM_v20.csv` (new) | 49 rows + TOTAL. Columns: v18 / v19 / **v20** CAD mass, Δ v20 − v19, costs. New rows: MotorPad, StrutCollar, Strut ×3, StrutFoot ×3, RodEyeBearing_684ZZ ×4, BossDoubler ×4. Two v19 rows (693ZZ, MotorRiser) are kept at 0 g / ₹0 marked "removed in v20", so the v19 column still sums to 465.43. The row sum of 474.66 matches the CAD's 474.7; rotating 199.66 matches 199.7 |
| `docs/research/mass_ledger_v20.md` (new) | Supersedes v19. v19 → v20 bridge: +19.2 g stiffening, +5.5 g other FEA fixes, −15.4 g cuts L9–L15. Itemised list, subsystems, as-built range 474–483 g (T/W 2.53–2.58), cost |
| `figures/bom/*` | Regenerated from `BOM_v20.csv`. Waterfall: CAD versions v15–v19, then v19 465.5 → +19.2 → +5.5 → −15.4 → **474.7 g**, with the 489.5 g limit line. T/W markers at 465.5 and 474.7 g. Doubler mapped to the rotor; struts and pad to the frame |
| `DFMA_template_tables.md` | Updated to v20 in plain words: frame row (struts, pad, 0.3/12/0.3 lower plate), Ø4 pins and 684ZZ, turntable windows, SA4/F3 assembly steps, design-for-weight row, BOM summary (474.7 g, ₹66,709 / ₹35,372) |
| `tools/package_submission.py` | Dry run 23:58: **805 files, 130.4 MB raw, ≈ 52.6 MB zipped**. Still missing: `docs/report/evidence_matrix.md` and `CFD_results_v18.md`. **Not built**; waiting for the coordinator's go |

**Cost v20:** prototype **₹66,709**; batch of 5 **₹35,372 per module** (₹1,76,860). That is +₹3,180 / +₹1,430 vs v19, for the strut frame, 684ZZ bearings and doublers.

**Note for the coordinator:** v20 is at **T/W 2.58**, below the 2.6 goal (≤ 470.6 g needed, 4.1 g short); `cad_v20_report.md` §5 says the same. Per your instruction M1–M4 stay off. If 2.6 is wanted after all, M3 (spar 8 × 6.4, −6.9 g → T/W 2.62) is the ready next step once the FEA confirms it.

`manufacturing_assembly_plan.md` §1/§10 still describe the rev. 2 projection; `BOM_v20.csv`, `mass_ledger_v20.md` and `DFMA_template_tables.md` are the current numbers.

---

# Revision 9 (2026-11-13): drivetrain-select's answers on M1–M4 (recorded, not applied)

The coordinator asked to skip M1–M4 for v20, so nothing below is in CAD v20, the BOM or the ledger. Drivetrain-select checked the four cuts with its corrected frame model (sandwich core shear included); details are in `handover/drivetrain-select.md`, section "CAD v20 changes".

| # | Verdict | Δ g | Conditions |
|---|---|---|---|
| M1 standoffs 6 × 5 | **OK** | −11.3 | compliance and modes unchanged (the struts anchor at the standoff ends); keep the module bolted at both plates; check the strut-foot bond (252 N) |
| M2 upper plate 0.3/14/0.3 everywhere (pad included) | **usable** | −3.6 vs the v20 plate + pad | same compliance 0.007 mm/N, modes 186/188 Hz; plate becomes 14.6 mm thick; bond the cartridge with its flange through the full plate thickness (≈ 10 MPa skin bearing) |
| M3 spar 8 × 6.4 | **no objection** | −6.9 (rotating) | 61 MPa, FOS 2.45; bonded and cross-pinned crank joint instead of the pinch clamp; custom tube availability is the risk |
| M4 actuator | feasible later | ≈ −6 | 298:1 micro gearmotor + magnetic encoder ≈ 11–12 g [HYP]; position control and homing move to the Pico firmware. Keep the XL330 for v20 |

Also confirmed: the lower plate stays 0.3/12/0.3 (L10); 0.5/8/0.5 would only reach 164 Hz, 2 % from 4P.

**If the team wants T/W ≥ 2.6 later (one CAD parameter pass each):**

| Option | Module | T/W at 12 N |
|---|---|---|
| v20 as built | 474.7 g | 2.58 |
| + M1 (stock tube, no new risk) | 463.4 g | **2.64** |
| + M1 + M2 | 459.8 g | 2.66 |
| + M1 + M2 + M3 | 452.9 g | 2.70 |

M1 alone clears 2.6, uses a standard tube size, and is the lowest-effort option.

---

# Revision 10 (2026-11-12, ≈ 23:55): official drawings folder; M1 going into v20

- **Packager:** for v20 the drawings come **only** from `cad/drawings/CycloDrone-M2_RevV20/*.pdf` (9 sheets).
  - The root-level `CycloDrone-M2_RevV20_*` and `cyclorotor_v20_*` PDFs in `cad/drawings/` are superseded and excluded.
  - Other versions keep the old `cyclorotor_vNN_*.pdf` pattern (`DRAWINGS` map in the script).
  - Dry run: **836 files, 139.6 MB raw, ≈ 55.6 MB zipped**. Only `CFD_results_v18.md` is still missing; `evidence_matrix.md` is now picked up.
  - **Not built.**
- **M1 (standoffs 6 × 5, −11.3 g → ≈ 463.4 g, T/W ≈ 2.64)** is being applied to CAD v20 by cad-v20. A background watcher waits for the re-exported `cad/cyclorotor_v20_mass_breakdown.csv` with a total < 470 g.
  - The BOM generator marks the standoff row "Cut M1" (6 × 5 tube) when it sees the lighter standoffs.
  - The waterfall labels the cut step "L9-L15, M1".
  - `BOM_v20.csv`, `mass_ledger_v20.md`, the charts and the DFMA summary will be regenerated from that CSV.

---

# Revision 11 (2026-11-13, 00:15): CAD v20 with M1, final BOM, ledger, charts

Input: `cad/cyclorotor_v20_mass_breakdown.csv` re-exported at **00:04** with M1 (standoffs 6 × 5). CAD v20:
- module **464.4 g** (geometric 436.1 + purchased 28.3);
- rotating 199.7 g;
- 72 solids;
- **T/W 2.63 at 12 N**, 25.1 g margin to the 2.5 limit.

M1 saved 11.46 g on the standoff walls. The strut feet grew 0.41 g each (+1.23 g) for a larger bond footprint. **Net −10.2 g**, so the result is 464.4 g, not the 463.4 g estimated.

| File | Change |
|---|---|
| `BOM_v20.csv` | Regenerated. The standoff row is marked "Cut M1" (6 × 5 tube, 14.01 g). The row sum of 464.43 g matches the CAD's 464.4; rotating 199.66 matches 199.7. Cost unchanged: **₹66,709 / ₹35,372** |
| `mass_ledger_v20.md` | Rewritten. v19 → v20: +20.4 stiffening, +5.1 other FEA fixes, −15.4 L9–L15, −11.0 M1 → **−1.0 g net**. As-built 464–473 g → T/W 2.59–2.63 |
| `figures/bom/*` | Regenerated. Waterfall: v19 465.5 → +20.4 → +5.0 → −26.5 (L9–L15, M1) → 464.4. The T/W chart marks the v20 CAD (2.63) and the as-built upper end, 473 g (2.59) |
| `DFMA_template_tables.md` | Frame 6 × 5 standoffs; summary 464.4 g, T/W 2.63; design-for-weight row updated |

`cad_v20_report.md` (last saved 23:51) still describes M1 as "not applied"; cad-v20 owns that file. **Package not built**; the dry run is above. Waiting for the coordinator's go.

**Packager size note (00:20):** the full dry run is now **859 files, 163.4 MB raw, ≈ 64.4 MB zipped**. The growth came from new FEA runs: 443 decks, 107 MB. A new option, `--max-deck-mb N`, leaves out FEA decks larger than N MB; the packaged `05_structures/scripts` regenerate them, and the README records what was left out.
- `--max-deck-mb 1`: **≈ 34 MB zipped**; 32 large solid-mesh decks (97 MB raw) left out.
- `--max-deck-mb 2`: ≈ 38 MB zipped.
- Default: everything is packaged.

Pick one once the organisers' size limit is known. **Still not built.**

---

# Revision 12 (2026-11-13, ≈ 00:50): v20 at 468.4 g (pad-root fix); v21 pipeline ready

**CAD v20, final export 00:30** (with M1 and the motor-pad root fix, `cad_v20_report.md` §2d):
- **468.4 g** (geometric 440.1 + purchased 28.3);
- rotating 199.7 g;
- **73 solids**;
- **T/W 2.61 at 12 N**; margin to the 2.5 limit 21.1 g; as-built 468–477 g → T/W 2.57–2.61.

| File | Change |
|---|---|
| `BOM_v20.csv` | Regenerated. New row **MotorPadRoot** (dense-core root insert, ₹900 / ₹400 [HYP]). BearingCartridge row updated for the motor-side lug pair (21.94 g). Sum 468.43 = CAD 468.4. **Prototype ₹67,609; batch of 5 ₹35,772 per module** |
| `mass_ledger_v20.md` | Regenerated with the new generator. v19 → v20: +24.4 stiffening incl. pad root, +5.1 other FEA fixes, −15.4 L9–L15, −11.0 M1 → **+2.9 g** |
| `figures/bom/*` | Regenerated. The T/W chart marks the v20 CAD point and the as-built upper end (CAD + 8.5 g). The waterfall's limit line moved into the legend (it collided with the +24.4 label) |
| `DFMA_template_tables.md` | Frame row (pad root, lug pair), summary 468.4 g / T/W 2.61 / ₹67,609 / ₹35,772 |

**v21 preparation** (15 × 11.5 shaft, 10 × 4.5 crank, 8 × 6.4 spar, ≥ 55 A ESC, 2400 rpm):
- **Generators** in the session scratchpad, version-generic and tested on mock v21 data:
  - `make_bom_next.py` builds BOM_vN from BOM_v(N−1). It maps CAD names through the previous BOM's solid-name column, warns on new parts and keeps removed parts at 0 g.
  - `make_ledger.py` writes `mass_ledger_vN.md` from the BOM plus a hand-written "what changed" section.
- **`make_bom_figs.py`** picks the newest `BOM_vNN.csv`.
  - For v ≥ 21 the waterfall shows v(N−1) → each part that changed by ≥ 1 g (up to 5) → "Other" → vN.
  - The history panel adds v20.
- **`tools/package_submission.py`** now defaults to the **newest CAD version** it finds (`cad/cyclorotor_vNN_mass_breakdown.csv`). It uses `cad/drawings/CycloDrone-M2_RevV21/*.pdf` for v21. **Not built.**
- A background watcher is waiting for `cad/cyclorotor_v21_mass_breakdown.csv` and `docs/research/cad_v21_report.md`.

---

# Revision 13 (2026-11-13, ≈ 01:35): CAD v21 BOM, ledger, charts, DFMA, packager

Input: `cad/cyclorotor_v21_mass_breakdown.csv` (01:08, with the BLITZ E55 ESC) + `cad_v21_report.md` (01:09). CAD v21:
- **477.4 g** (geometric 450.2 + purchased 27.2);
- rotating 209.7 g;
- 73 solids;
- T/W **2.83 at the 13.27 N design point (2400 rpm)**, 2.78 at 13.00 N, **2.56 at 12 N**;
- margin to T/W 2.5 at 12 N: 12.1 g.

| File | Change |
|---|---|
| `docs/research/BOM_v21.csv` (new) | Built with the generic `make_bom_next.py` + `patch_bom_v21.py` (scratchpad). Columns: v18/v19/v20/**v21** CAD mass, Δ v21 − v20. Changes: shaft 15 × 11.5 (+15.17 g, ₹2,200 [HYP]); spar 8 × 6.4 custom (−6.87 g, ₹700/spar, 2–3 weeks); crank 10 × 4.5 bonded + cross-pinned (+1.56 g); crank pins +0.20 g; **ESC iFlight BLITZ E55** (5.7 g, ₹3,300 import [HYP]); the Tekko32 row is kept at 0 g as "removed in v21". Sum 477.39 = CAD 477.4; rotating 209.72 = 209.7. **Prototype ₹69,909; batch of 5 ₹37,492 per module (₹1,87,460)** |
| `docs/research/mass_ledger_v21.md` (new) | Generated by `make_ledger.py`. Design-point T/W table, v20 → v21 changes (+9.0 g), itemised list, subsystems. As-built 477–486 g → T/W 2.52–2.56 at 12 N, **2.78–2.83 at 13.27 N** |
| `figures/bom/*` | Regenerated for v21. Waterfall: history v15–v20, then v20 468.4 → main shaft +15.2 → spar −6.9 → crank +1.6 → ESC swap −1.1 → other +0.2 → **477.4 g**. The T/W chart adds a **13.27 N design-point line** (palette slot 4, validated) with a marker at T/W 2.83; the limit line moved into the legend |
| `DFMA_template_tables.md` | Shaft 15 × 11.5, spar 8 × 6.4, crank 10 × 4.5 bonded + pinned, BLITZ E55, pre-set 12.0 mm / 2400 rpm (limit 2420), summary 477.4 g / ₹69,909 / ₹37,492 |
| `tools/package_submission.py` | Now defaults to **CAD v21**: v21 DWG/STEP/SAT/CSV/LISP and `cad/drawings/CycloDrone-M2_RevV21/*.pdf` (9 sheets). Dry run 01:35: **976 files, 244 MB raw, ≈ 92 MB zipped**, because the FEA decks grew again. With `--max-deck-mb 1`: **933 files, ≈ 35 MB zipped** (43 large decks, 176 MB raw, left out and regenerable). Missing: `CFD_results_v18.md` only. **Not built** |

`manufacturing_assembly_plan.md` §1/§10 still describe the rev. 2 projection. `BOM_v21.csv`, `mass_ledger_v21.md` and `DFMA_template_tables.md` are current.

---

# Revision 14 (2026-11-13, ≈ 08:25): CAD v21.1 final (rev 4): BOM, ledger, charts, DFMA, manufacturing plan rev 3, packager

**Source:**
- `cad/cyclorotor_v21_1_mass_breakdown.csv` (08:11, MODULE_TOTAL 504.5 g, 74 solids);
- `cad_v21_1_report.md`;
- `handover/cad-v21-1.md`;
- `design_point.json` (2490 rpm; 14.68 N central / 13.21 N low edge).

**Written:**
- `BOM_v21_1.csv` (new). The rows add up to 504.43 g against the 504.5 g the CAD prints; the rotating mass is 213.98 g against 214.0 g.
  - **Prototype ₹75,355; batch of 5 ₹41,231 per module (₹2,06,155 for 5)**. That is +₹5,446 / +₹3,739 on v21.
  - New rows: SKF 61804-2RS1 ×2, Pololu #5198 + DRV8838, MR84ZZ ×4, Gates 2MGT 12 mm 130T belt.
  - Rows renamed or reworded: 88T pulley (was 72T), 16T at a 14 mm face, motor riser (back), 20 × 17.5 shaft, cartridge L 77 / OD 35, Ø4 pin, 1.5 mm rods, 4.5 × 2.5 struts, upper plate 0.3/14/0.3, hub bores 20.1.
  - Replaced parts stay as 0 g / ₹0 rows (61802, XL330, 9 mm belt, MR85ZZ).
- `mass_ledger_v21_1.md` (new). T/W is quoted at the design-point thrust:
  - 2.97 at 14.68 N;
  - **2.670 at the 13.21 N low edge**: margin 8.7 g to the agreed 2.625 floor (513.2 g) and 34 g to the official 2.5;
  - as-built 504–513 g gives T/W 2.63–2.67 at 13.21 N. The upper end sits 0.2 g under the floor, so I added a weight-control paragraph.
  - The 12 N reference is retired; at 12 N the module would read 2.42.
- `figures/bom/*` were regenerated:
  - **waterfall:** v21 477.4 → main bearings +21.2 → actuator swap −6.7 → motor riser +6.7 → cartridge +4.6 → 88T pulley +4.5 → shaft +3.3 → other −6.5 → 504.5, against the 2.625 limit at 13.21 N;
  - **T/W chart:** 14.68 / 13.21 / 12 / 10 N lines with the 2.5 and 2.625 lines;
  - **cost chart:** axis ticks fixed (₹2.5K, not ₹2K).

  `make_bom_figs.py` now reads tagged versions (`BOM_v21_1.csv`, `mass_v21_1_cad_g`).
- `DFMA_template_tables.md`: every v21 reference is moved to v21.1, and the BOM summary groups are recomputed from BOM_v21_1:

  | Group | Mass (g) | Prototype (₹) | Batch, per module (₹) |
  |---|---|---|---|
  | Rotor | 165.4 | 15,800 | 7,880 |
  | Linkage | 36.1 | 6,180 | 2,480 |
  | Frame | 113.8 | 14,890 | 6,850 |
  | Bearings | 41.0 | 3,671 | 2,871 |
  | Drive | 102.6 | 10,404 | 9,150 |
  | Vectoring | 28.0 | 6,410 | 4,950 |
  | Wiring | 17.5 | 2,100 | 1,550 |
  | Consumables | — | 7,900 | 1,700 |
  | Tooling | — | 8,000 | 3,800 |

- `manufacturing_assembly_plan.md` **revision 3**: a full rewrite to v21.1 (the open §1/§10 item from revision 13 is closed). It covers:
  - make/buy split (74 solids);
  - processes;
  - fits for 61804 Ø32 H7 / Ø20 shaft, the Ø4 pin with MR84ZZ, and the 684ZZ Ø9 eyes;
  - belt C 74.5;
  - V2812 stick-out ≥ 21 mm;
  - frame jig F9;
  - assembly with the riser and struts;
  - balancing at 2490 rpm / 214.0 g (G6.3 = 0.024 g per plane at R 110);
  - proof spin 2620 rpm, kept below the 2720 rpm fold limit;
  - weight alarm at 513 g;
  - lead-time list (12 mm belt, Pololu, 61804 and E55 first);
  - cost from BOM_v21_1.
- `tools/package_submission.py`:
  - version tags are strings, and the default is the newest tag (`21_1`);
  - `DRAWINGS["21_1"]` = `cad/drawings/CycloDrone-M2_RevV21.1/*.pdf`;
  - `design_point.json` and `design_margin_study.md` are added to `04_aero`.

  v21 and rev-3 files are out of the package. The {V} rules pick only v21_1 files, the `.bak` (rev-3, 07:44) is excluded, and all `v21_1_*` renders date from 08:12–08:13 (rev 4).

  Dry run: **1970 files, 438.5 MB raw, ≈ 168 MB zipped**. The FEA decks have grown to 1501 files / 346 MB; with `--max-deck-mb 1` it is ≈ 60 MB zipped. Nothing is missing. **Not built.**

**Prices found for the new parts:**

| Part | Price used | Basis |
|---|---|---|
| SKF 61804-2RS1 | ₹1,545 incl. GST | Moglix, SKF India; ₹779 imported alternative |
| Pololu #5198 | US$32.45 (US$29.85 at 5) | pololu.com |
| DRV8838 | ₹904 | Tenettech |

The 12 mm 2GT 130T belt has no stock listing, so it is priced at ₹1,500 [HYP]. The 9 mm 130T belt is off the shelf, about US$6. MR84ZZ is priced at ₹200 [HYP] (reference: EZO, £2.98).

**Open:**
- The upper-spider boss doubler (≈ +1 g) would move the ledger to ≈ 505.5 g.
- Re-run the generators if the CAD is re-exported:
  - BOM: `make_bom_next.py . 21_1 --prev 21 --pfx C211 --map ...`, then `patch_bom_v21_1.py`;
  - ledger: `make_ledger_v211.py . 21_1 changes.md --prev 21 --tlow 13.21 --floor 2.625`;
  - charts: `make_bom_figs.py`.

---

# Revision 15 (2026-11-13, ≈ 08:33): listed-price pass on BOM v21.1; package size

**Prices.** These lines now carry listed prices with URLs, checked 13 Nov 2026:

| Part | Listed price | Per unit (₹) | Basis |
|---|---|---|---|
| Pololu #5198 | US$32.45 | 3,955 incl. DRV8838 | DRV8838 ₹904 incl. GST from Tenettech |
| BLITZ E55 | US$33.99 | 3,196 | in stock at iFlight |
| MR84ZZ (EZO) | £2.98 | 371 | Indian landed alternative: cart2india ₹770 each |
| 684ZZ | ₹26 + GST | 31 | Electronicscomp |
| igus JFM-0810-07 | SGD 1.02 | 76 | RS Singapore |
| m0.8 15T pinion | US$7.90 | 743 | price proxy: GPM steel, 3.175 bore; no 7075 listed; steel would add ≈ 2.3 g, so the CAD keeps 7075 |

Exchange rates: USD 94.03 and GBP 124.46 (x-rates.com, 13 Nov 2026 02:58 UTC); SGD 74.62 (BookMyForex, 15 Jul 2026, the latest dated rate found).

- **Import row:** a new row, `IMPORT_landing` (category `import`), is 40 % of the imported list value: ₹3,633 prototype / ₹3,535 batch [HYP]. Charts and DFMA show it as "Import duty and freight".
- **12 mm 130T 2MGT belt:** **no listing exists**. I checked Misumi (4/6/9 mm only), SDP-SI, B&B (custom widths on request), RobotDigg and Indian sellers. The row is a ₹1,500 [QUOTE] budget. Nearest listed:
  - 9 mm 130T VXB 10-pack, US$61.95;
  - 6 mm 130T RobotDigg 10-pack, ₹5,100 landed.
- **Still estimates:** made parts (CNC, panels, prints, tubes), wiring, fasteners and consumables. These need RFQs.
- **New totals: prototype ₹78,218; batch of 5 ₹45,652 per module (₹2,28,260 for 5).**
- **Files synced:** BOM, ledger, charts, DFMA §4 and plan §10 (the plan's labour figure is now 45 h in the DFMA too).

**Pipeline** (repeatable, checked to reproduce the same totals): `scratchpad/run_v21_1.sh`. It runs:
1. `make_bom_next`;
2. `patch_bom_v21_1`;
3. the optional `patch_reexport_v21_1`;
4. `patch_prices_v21_1`;
5. `make_ledger_v211`, which now writes the weight-control note itself;
6. `make_bom_figs`;
7. `sync_costs_v21_1`.

**Package size.** The FEA input decks are 346 MB of the 438.5 MB raw total:

| Folder | Size | Files |
|---|---|---|
| `boss` | 116 MB | 9 |
| `plates` | 95 MB | 29 |
| `boss_upper` | 62 MB | 6 |
| `netload` | 32 MB | 1203 |
| `template` | 29 MB | 20 |

The five largest files:
- `boss/boss_h0.14_pot.inp`, 24.6 MB;
- `boss/boss_h0.14_nopot.inp`, 24.2 MB;
- `boss_upper/boss_h0.14_nopot.inp`, 21.9 MB;
- `boss/boss_h0.2_pot.inp`, 14.7 MB;
- `boss/boss_h0.14_nopot_nobush1.inp`, 14.5 MB.

`--max-deck-mb 1` brings the zip to ≈ 60 MB. The package is not built.

**Waiting:** the CAD re-export (16T hubless threaded 7075 pulley; 5 × 3 struts if they come out at 181 mm). A background watcher is on `cad/cyclorotor_v21_1_mass_breakdown.csv`.

---

# Revision 16 (2026-11-13, ≈ 08:50): CAD v21.1 final (CSV 08:38, 501.6 g): one-pass refresh

**Source:**
- `cad/cyclorotor_v21_1_mass_breakdown.csv`, 08:38: 77 solids; geometric 473.1 + purchased 28.5 = **501.6 g**; rotating 214.0 g;
- `cad_v21_1_report.md` and `handover/cad-v21-1.md`, both 08:41.

**Changes from rev 4:**
- The 16T pulley is now **hubless and threaded** (7075, M5, seated on the bell hub face): 2.41 g, against 4.19 g for the hubbed one. The real V2812 shaft is 14 mm, so the hub could not fit.
- The PA-CF riser (6.66 g) is replaced by **4 × Al M3 male-female standoffs Ø5.5/3.2 × 32.8** (5.57 g, FOS 4.9).
- The struts are still 4.5 × 2.5 (2.75 g each). CAD is confirming the length; switching to 5 × 3 would add 1.2 g.

**Results:**
- The BOM rows add up to 501.56 g against the 501.6 g the CAD prints; the rotating mass is 213.98 g against 214.0 g.
- **T/W:**

  | Thrust | T/W |
  |---|---|
  | 14.68 N | 2.98 |
  | 13.21 N | **2.685** |
  | 12 N | 2.44 |

- **Margin:** 11.6 g to the 2.625 floor and 37 g to the official 2.5.
- **As-built range:** 502–510 g.
- **Cost:** prototype **₹78,270**; batch of 5 **₹45,854** per module (₹2,29,270 for 5).
  - The hubless pulley is a CNC part priced at ₹500 / ₹250 [HYP, RFQ].
  - The standoffs use a listed price: Indian Robo Store, M3 30 + 6 male-female Al, ₹316 for 5, so ₹63 each.

**Files refreshed in one pass** (`scratchpad/run_v21_1.sh`, now including `patch_reexport_v21_1.py`):
- `BOM_v21_1.csv`;
- `mass_ledger_v21_1.md`;
- `figures/bom/*` (waterfall step "Motor standoffs +5.6"; other −8.3);
- DFMA §4 summary plus the frame, drive and SA4 rows;
- manufacturing plan: header, §1 make/buy (77 solids; metal 78.6 g, PA-CF 17.7 g, bought 177.7 g), §2.5, the fits table, SA4 steps 4–5, I-1, I-2, §8 open item 2 (the shaft-length question is closed by the T-Motor drawing), the schedule and the lead-time rows, and §10.

**Packager:** the drawings and renders are 08:39–08:40 and are picked up automatically. The dry run is 1970 files, 167.8 MB zipped, or 60.0 MB with `--max-deck-mb 1`. **Not built.**

**If the struts change to 5 × 3:** edit the `Strut` row in `patch_bom_v21_1.py` and the strut line in `v21_1_changes.md`, then run `run_v21_1.sh`. Text to touch: the DFMA frame rows and the plan §2.3 strut row.

**Closed (coordinator):** CAD measured the struts at 161.1 mm, so the 4.5 × 2.5 struts stay (SF 2.25). **BOM v21.1 at 501.56 g is final.** The watcher is stopped. Package build: only on the coordinator's signal, with `python tools/package_submission.py --build --max-deck-mb 1`.

---

# Revision 17 (2026-11-13, 09:26): submission package v1 built

**Command:** `python tools/package_submission.py --build --force --max-deck-mb 1 --tag v1`

**Result:**
- **Zip:** `submission/VAYU_CRAFT_TM-68617291604_Stage2_v1.zip`, 62.9 MB (62,883,295 B).
- **Contents:** 1,935 files; 134.4 MB uncompressed. The unzipped copy is in `submission/VAYU_CRAFT_TM-68617291604_Stage2_v1/`.
- **Integrity:** `testzip` is clean.
- **Skipped:** none; no locked files.

**Packager changes for this build:**
- `--tag` sets the version suffix in the package name.
- Unreadable source files (for example, Acrobat-locked) are skipped and listed in the README.
- The README now has a table **"FEA input decks left out for size"**: each of the 55 decks over 1 MB (310 MB), with its generator in `05_structures/scripts/`. The generators are:
  - `boss_submodel.py`;
  - `pad_v20.py`;
  - `plate_solid.py`;
  - `template_fea.py`;
  - `crank_solid.py`;
  - `spider_solid.py`.
- `11_ai_use_statement.md` is generated verbatim from `template_tables_traceability.md` section (c), as layout (f) promises.
- E-mail addresses and phone numbers are redacted in the packaged copies of text files. Only one was found: the organiser's address in `challenge_requirements.md`. The source file is untouched.
- **Files the report cites are now packaged:**
  - `01_report/scripts/evidence_repro.py`;
  - `01_report/scripts/figures/make_report_figs.py`;
  - `02_cad/history`: `cad_v20_report.md`, `cyclorotor_v19.stp`, `cyclorotor_v20.stp` and the v20 mass CSV;
  - `04_aero/CFD_template_tables.md`;
  - `06_kinematics_control/kinematics_template_tables.md`;
  - `07_components/handover/drivetrain-select.md`;
  - `08_bom_manufacturing/history/BOM_v20.csv` and `mass_ledger_v20.md`;
  - `12_supporting_reports/figures/evolution/evolution_numbers.json`.

**Checks** (`scratchpad/check_package.py`, run on the zip itself):

| Check | Result |
|---|---|
| E-mail / phone scan | 0 hits in 1,779 text files and the docx XML; 0 in the 49-page PDF text |
| README deck section | present, 55 rows, every generator script is in the zip |
| Paths cited in the report | 92 of 94 present. The two missing, `template/blade.inp` (5.0 MB) and `crank.inp` (2.5 MB), are excluded decks listed in the README with `template_fea.py` |

**Next:** rebuild on 14 Nov as `--tag v2` after the GCI and 1880 rpm CFD cells are filled.

---

# Revision 18 (2026-11-13, ≈ 10:05): package v2 prepared (review fixes); not built

Fixes in `tools/package_submission.py` (plus the new `tools/package_reproduce.py`) for the external review of v1:

1. **Stage 1 report** is packaged as `01_report/stage1/Grand Challenge CycloProp Advanced UAV Propulsion Challenge_TM-68617291604.docx`. No PDF of it exists in the project.
   - It contained a personal e-mail address and a phone number. The packager now redacts e-mail/phone **inside .docx copies** too (XML parts and mailto/tel links). The source is untouched, and the redacted copy opens in python-docx (246 paragraphs).
2. **Scripts run from the extracted zip:**
   - `path_map.csv` maps each package path to its project path.
   - `reproduce.py` at the package root copies files into `./_project` in the project layout and runs `pytest tools/tests` and `docs/report/evidence_repro.py` there.
   - The README has a new **"How to reproduce"** section with the exact commands.
   - The 10 CalculiX result sets that evidence_repro parses (`.dat/.inp/.log`) are now packaged in `05_structures/evidence_runs/`. This adds about 36 MB to the zip.
   - Unknown deck folders map to their generator automatically: the new `final_v21_1/` maps to `final_checks_v21_1.py`.
3. **Tested on a clean extraction of the test build** (scratch `testbuild/`, tag `v2test`):
   - `python reproduce.py` gives 44/44 tests passed;
   - evidence_repro exits 0 with every block run: kinematics, LOM-1, 3 CFD post-processing runs, **10/10 FEA parses**, post_final, report figures, stage1_eval, mass, cost, bearings, motor and actuator.
   - v1 had all 10 FEA blocks "missing".
4. **Superseded marking:**
   - The old `Stage2_report.md` draft moved to `01_report/history/`.
   - Every non-final markdown copy now opens with a banner:
     - **SUPERSEDED** on 10 files in `history/` folders;
     - **Earlier design stage** on 21 files;
     - **Contains design history** on 7 mixed files.
   - Each banner quotes the final v21.1 numbers and the files that hold them.
   - The README has a **"Document status"** table listing FINAL, MIXED, EARLIER and SUPERSEDED.

**Test build checks:**

| Check | Result |
|---|---|
| Files / size | 1,972 files, 99.7 MB |
| E-mail / phone | 0 hits |
| README | 56 left-out decks (328 MB), each with its generator |
| Report-cited paths | **94/94 in the zip** |

**For the report owner:** `evidence_repro.py` still checks the v19 baseline (v19 mass CSV, BOM_v19, 6802 bearings, 2290 rpm), not v21.1. That is outside these files.

**v2 build command, on the coordinator's signal:**

```
python tools/package_submission.py --build --max-deck-mb 1 --tag v2
```

**Rev 18a (≈ 10:06): clean-extract self-test built into the packager.** After zipping, `--build` now runs a self-test (`--no-selftest` skips it):
1. Extract the zip just built into an empty temp folder.
2. Run `python reproduce.py` there, which runs pytest and `evidence_repro.py`.
3. Fail the build (exit 1, no note) if:
   - any test fails;
   - an evidence check is "missing" or has rc ≠ 0;
   - the summary is not "all passed".
4. On a pass, write **"Tested from clean extract: <date time UTC+0530>, OS, Python: pytest N passed, 0 failed; evidence_repro exit 0, N checks run, 0 missing, 0 failed (incl. N FEA result parses); content digest …"** under "How to reproduce" in `00_README.md`.
5. Put that README into the zip. A sha256 digest over every other member is checked before and after, so the shipped zip is byte-identical to the tested one apart from the README note.

Scratch test build `v2test`, 10:04:

| Check | Result |
|---|---|
| Self-test | PASSED |
| pytest | 44 passed |
| evidence_repro | 38 checks, 0 missing, 0 failed |
| Zip | 99.7 MB, `testzip` clean |

v2 itself is not built; that waits for the coordinator's signal.

**Rev 18b (≈ 10:15): actuator Pololu #5198 298:1 → #5200 380:1** (coordinator decision: margin 2.1× vs 1.6× against Pololu's max-efficiency point, kinematics tables §6.5/§6.7).

- **BOM:** the row is now `VectorServo_Pololu5200`. The CAD solid name is still `VectorServo_Pololu5198`.
- **Price:** listed at https://www.pololu.com/product/5200, US$32.45 each (13 Nov 2026), plus the DRV8838 at ₹904, so ₹3,955.
  - No 5-off price was confirmed for #5200, so the 1-off price is used in both columns (batch +₹244).
- **Mass:** 11.0 g estimate (family basis; weigh on receipt) [HYP]. Pololu publishes no mass for #5200 or #5198 (corrected 13 Nov after a CAD check; the earlier "Pololu lists 11 g" was wrong). The CAD 11.3 g is kept, so there is **no mass change**.
- **Totals:** prototype ₹78,270 (unchanged); **batch ₹46,196 per module** (₹2,30,980 for 5).
- **Updated:** ledger change table, DFMA §1/§4, plan header, SA5, lead-time row and §10. Synced through `run_v21_1.sh`.

**Rev 18c (≈ 10:55): adjustable eccentric stop + build equipment.**
- **CAD CSV 10:50: 79 solids, 502.6 g** (+1.0 g on 501.6):
  - `EccStop_SetScrew_M3x10`, 0.41 g;
  - `EccStop_JamNut_M3`, 0.29 g;
  - turntable insert 5.43 → 5.93 g (the boss for the stop);
  - gear 5.21 → 5.07 g.

  The CAD now names the actuator solid `VectorServo_Pololu5200`.
- **Prices (listed):**
  - set screw: APL 3 × 10 SS304, DIN 916 cup point, pack of 100 at ₹328 on industrybuying.com (minimum order 2 packs), so ₹4 each;
  - jam nut: M3 DIN 439 A2 from PTS UK, £2.73 per 100, so ₹4 each.
- **New totals:** prototype **₹78,278**, batch **₹46,204**.
- **Build equipment** (BOM category `build_equipment`, ₹0 in the module cost, listed in plan §4 as T5/T6 and in §10):
  - dial indicator + magnetic stand, GoodsBazaar on Flipkart, ₹1,755;
  - HTC DT-2229 stroboscope, Moglix, ₹9,191.
- **Thrust-to-weight:** 2.97 central and **2.680** at the low edge. The margin to the 2.625 floor is **10.6 g**; as-built 503–511 g.
- **Updated:** ledger, DFMA, plan (header, §1, SA5 step 2 with the stop set by dial indicator, the insert row's M3 tapped hole) and charts.
- **The repo `evidence_repro.py` now fails 3 of 17 checks:**
  - `mass_csv`, because `design_point.json` mass is still 501.6;
  - `step_solids`, which expects 77 but the export has 79;
  - `tw_consistency`.

  Owners: design_point.json, the risk/test session's evidence script, and the report. Not my files.

## Revision 19 (13 Nov, CAD v21.1 rev 6, CSV 12:14; design_point.json 12:00)
- BOM/ledger/figures regenerated by `scratchpad/run_v21_1.sh`; the thrust, rpm and governor values are now read from `design_point.json` (figures, BOM total row, ledger, change table). Nothing is hand-typed.
- 505.1 g, 83 solids; T/W 2.937 at 14.55 N / 2.642 at 13.09 N (rounded down); floor limit 508.4 g, margin 3.3 g. The as-built allowance (+8.5 g) exceeds that, so the ledger and I-2 now set a hard 508.4 g build budget.
- New rows: SparRootPlug ×4 (DragonPlate .254 × .158 in pultruded tube, US$4.58 per stick, sanded to Ø6.35 h9); CONS_structural_adhesive is now listed 3M DP490 (RS UK GBP 39.15; EA 9466 alternative); CONS_Loctite648 (Henkel India ₹735 / 50 ml); EQ_epx_applicator (US$118.89, equipment, not module cost). Import landing covers the plug tube and DP490.
- Cost: prototype ₹85,239, batch ₹47,538 per module (₹2,37,690 for 5). Drive and actuation ≈ ₹23,967, with duty now counted only on its own imported parts.
- Plan/DFMA: 2480 ± 25 rpm, proof spin 2604 rpm, Ω 259.7, rotating mass 216.4 g; plug bond step (§2.1 step 2) with depth rod F10 and applicator E3; crank pin H7/m6 press fit with Loctite 648 (M2.5 nut kept as backup); order rows for the plug tube and adhesives. The rev 5 value (502.6 g) appears only as a labelled history note.
