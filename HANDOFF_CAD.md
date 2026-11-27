# CAD hand-over: v21.3 fixes (rods, crank pins, pivot bushings)

Written 25 Nov 2026 for the teammate who has AutoCAD. The laptop this was prepared on has no AutoCAD, so none of this has been built or checked in AutoCAD yet.

> **Update, 26 Nov 2026: the edits below are already done by script.**
> - `cad/v21_3/` now holds `cyclorotor_v21_3.lsp`, `.stp` and `_mass_breakdown.csv`, made by `cad/v21_3/checks/build_v21_3.py`.
> - The checks in `verify_v21_3.py` all pass. Details are in `cad/v21_3/CHANGES.md`.
> - **What is left for you:**
>   1. Load `cyclorotor_v21_3.lsp` in AutoCAD, build it, and run the checks in §4.
>   2. Choose the pin retainer (§3.2).
>   3. Find the real iglidur X part (§3.3).
>   4. Re-plot the sheets.
>   5. Send back what §6 asks for.
> - Don't apply the §3 edits again: they are already in the v21.3 LISP. Use §3 to check them.
> - The rod length (`C211_ROD` 115.08) may change to 113.5 mm if the CFD case started on 26 Nov confirms the thrust gain. That is one parameter, and it would come as a separate note.
> - **New, 26 Nov (from the load re-run): the eccentric stop on drawing 06 cannot reach the pre-set the rotor needs.**
>   - The stop covers 12.0-12.9 mm, but the needed static pre-set is about 11.0-11.6 mm, and it must be able to go down to about 10.3 mm.
>   - The drawn 12.4 mm would run e_eff to 16 mm or more at 2495 rpm.
>   - Please change the stop (set-screw length or lug) to reach 10.3 mm, re-run `(c211:stop-check)`, and change the drawing-06 note to "pre-set trimmed on the rig, about 11.0-11.6 mm".
>   - Details are in `cad/v21_3/CHANGES.md`, open item 7.
> - **Bushings:** keep the 8 mm length and grease them. A 7 mm part (like JFM-0810-07) fails the p·v check (CHANGES.md item 4).
> - **Likely crank and insert changes** (CHANGES.md items 8-10). These are hand-check results, not yet confirmed by FE, so don't redraw yet. Please check whether these fit in AutoCAD:
>   - a 2-3.5 mm × Ø8 boss under each crank around the pin (0.5 mm clear of the blade-1 rod eye at z −23.5), with a slip fit and Loctite 648 instead of H7/p6;
>   - an OD 10 hub of each crank about 10 mm long up the spar (it needs the whole 5.5 mm up to the bushing flange at z −9);
>   - the eccentric-pin clamp (A07-011) still has to be designed. It must hold 1.47 N·m and 107 N along the slot.
> - **Shaft tube note** (CHANGES.md item 11, from a Python modal model; CalculiX cross-check pending): the 20 × 17.5 CFRP tube's drawing and BOM line should state a lay-up with ±45° plies giving a shear modulus G of at least 15 GPa, with E stated as well. Today's roll-wrapped tube has unknown E and G. The test plan also gains a modal tap test of the assembled rotor before any spin. That is a test item, not a CAD one.

## 1. What and why

Three findings from the 22 Nov audit have paper fixes, agreed on 25 Nov. They now need to go into the CAD.

| # | Part | Change | Why (audit finding) | Mass |
|---|---|---|---|---|
| 1 | Rods (×4) | CFRP plate **1.5 → 2.0 mm** thick; same 6 mm width, eyes, bosses and bearings | C09: buckling safety factor only 1.32 at 47.6 N compression (target 2). With 2.0 mm it is 3.13 | about +1.92 g |
| 2 | Crank pins (×4) | **All four pins the same length, 27.5 mm**, each through the full width of its bearing; add a bearing retainer | C02 (actuator torque) and A07-015 (rotor balance): the pins are 11, 16, 21 and 26 mm long today. A07-012: each pin stops 1.5 mm inside its 4 mm bearing, and nothing retains the bearing | +3.55 g in CAD (see §5) |
| 3 | Pivot bushings (×8) | Material **iglidur J → iglidur X**, same size | C11: the lower bushings run at p·v up to 1.17 MPa·m/s. Greased iglidur J allows about 0.68; iglidur X allows 1.32 dry and about 2.6 greased | about 0 g |

The actuator stays as it is: Pololu #5200 380:1 and the 68T/15T gear (team decision of 25 Nov). Item 2 is the CAD part of the actuator fix:
- equal pins raise its torque margin from 0.65× to 0.90× with the real skin-and-foam blade (1.07× with a uniform blade);
- the team's 2× rule is still not met, and that is disclosed in the report.

Background, all in this repository:
- `cad/v21_2/CHANGES.md` section 9 (the fixes) and section 8 (still open).
- `cad/v21_2/checks/fixes_2026_11_25.py`: the hand calculations, which print every number above.

Audit evidence, outside the repository: `C:\CycloProp\audit_2026-11-22\evidence\auditors\07\findings.json` (A07-006, A07-012, A07-015).

## 2. Before you start

1. Work in a **new folder `cad/v21_3/`**.
   - Copy `cad/v21_2/cyclorotor_v21_2.lsp` to `cad/v21_3/cyclorotor_v21_3.lsp`.
   - Do not change any v21.1 or v21.2 file. The current report copy is built on v21.2.
2. **Build v21.2 once as it is, first.**
   - v21.2 was made by a Python script (`cad/v21_2/checks/build_v21_2.py`) and has **never been run in AutoCAD** either.
   - Load it, run `CY211` and `CY211MASS`, and compare with `cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv`.
   - The CAD total there is 518.6 g (geometric 483.0 + purchased 35.7).
   - Doing this first means that any v21.2 problem is not mixed up with the v21.3 edits.
3. **Fix the two hard-coded paths** in the copied LISP so they point at your checkout and at `v21_3`:
   - line 938: `*c211-source*`;
   - line 1113: the `CY211CSV` output file.
4. **LISP rule** (from the file header): in the parameter blocks, every comment goes on its own line.

## 3. The edits (line numbers are from `cyclorotor_v21_2.lsp`)

### 3.0 Header
Add a header line, in the same style as lines 1-6:

```lisp
;;; cyclorotor_v21_3.lsp = v21.2 + audit fixes of 2026-11-25 (HANDOFF_CAD.md): rods 2.0 mm, equal crank
;;;  pins 27.5 mm through the full bearing width + retainer, pivot bushings iglidur X. TT_GAP 5.5 keeps the
;;;  turntable stack at its v21.2 height.
```

### 3.1 Rods 2.0 mm (line 204), and keep the turntable where it is (line 218)

```lisp
      ;; v21.3 audit C09: rods back to 2.0 mm QI plate (buckling SF 3.13 at 47.6 N, pinned ends); bosses unchanged
      C211_ROD_W 6.0  C211_ROD_T 2.0  C211_ROD_PITCH 5.0  C211_ROD_BOSS_E 3.0
```

```lisp
      ;; v21.3: TT_GAP 6.0 -> 5.5 so that the turntable stack keeps its v21.2 height with the 2.0 mm rods
      C211_TT_T 4.0  C211_TT_R 24.0  C211_TT_GAP 5.5
```

**Why the second edit.** `rod0` is the strip's bottom face. It is defined so that the strip's top face stays fixed, so a thicker rod moves `rod0` down 0.5 mm (line 414). The turntable height `ttz` (line 978) and the lower side plate (line 972) are derived from `rod0`. With `TT_GAP` left at 6.0, the whole lower stack drops 0.5 mm: turntable, insert, gearmotor, lower plate, and longer standoffs.

With `TT_GAP` 5.5, the positions work out as follows (hand calculation from the parameters; please confirm in CAD):

| Item (z, mm) | v21.2 | v21.3 |
|---|---|---|
| Rod strip top face, `rod0 + ROD_T` | -23.5 | -23.5 (unchanged) |
| Rod strip bottom face, layer 1 / layer 4 | -25.0 / -40.0 | -25.5 / -40.5 |
| Lowest eccentric-end eye, bottom | -41.5 | -41.5 (unchanged) |
| Turntable underside `ttz` | -50.0 | -50.0 (unchanged) |
| `lowest_rod_eye_above_ttz_mm` (line 650) | 8.5 | 8.5 |
| Eccentric pin top, `rod0 + ROD_T + 2` | -21.5 | -21.5 (unchanged) |

The eye bosses keep their height, because they are built down from the strip's top face (lines 473-476). Only the strip between the eyes gets thicker, downward.

### 3.2 Equal crank pins (lines 440 and 469-470)

Today each pin runs from the crank top down to "its rod plane minus 1 mm", so the four pins are 11, 16, 21 and 26 mm long. Each engages only 2.5 mm of its 4 mm wide 684ZZ bearing, stopping 1.5 mm short of the bearing's lower face.

**Change:** all four pins run down to the **bottom of the lowest crank-end bearing**.
- With these parameters each pin is 27.5 mm long, from z -15.0 to -42.5.
- Each pin carries its own bearing over the full 4 mm width.
- The extra length below the bearing carries no load, and the bearing centre stays where it is. The pin stress check (Goodman 1.63 at the press-fit exit) should therefore not get worse, but the analysis owner re-checks it with full-width engagement.

Add `zpin` to the local variables of `c211:build-moving` (line 440):

```lisp
(defun c211:build-moving (theta / j st p q zc zr e rodz z0 zl zh zb s zpin)
```

Replace lines 469-470 with:

```lisp
    ;; v21.3 audit C02 / A07-012 / A07-015: all four crank pins the same length, down to the bottom of the
    ;; LOWEST crank-end bearing, so every pin carries its bearing over the full width and the rotor is balanced
    (setq zpin (- (c211:zv "rod0") (* (1- C211_N) C211_ROD_PITCH) (- C211_ROD_BOSS C211_ROD_T)))
    (c211:add (c211:cyl (car q) (cadr q) zpin C211_PIN_R (- (+ zc C211_CRANK_T) zpin))
             (strcat "CrankPin_" (itoa (1+ j))) "STEEL" T)
```

**Bearing retainer (needs a design choice by you).** Nothing holds the 684ZZ on its pin today (A07-012).
- Add one retainer per pin, just below each bearing. Examples: a DIN 6799 e-clip in a groove, or a bonded collar. Pick something the workshop can make on a hardened Ø4 dowel.
- Use the **same part on all four pins**. Its height on the pin may differ from blade to blade, but its mass must be the same, or the balance is lost again.
- The crank end stays as it is: Ø4 H7 bore, m6/p6 dowel, Loctite 648 (sheet 05 note).

**While you are in there (optional, audit A07-006):** the crank has no Ø4 H7 hole cut for the pin, so the pin and crank solids overlap. Cutting the hole is mass-neutral against the expected build mass, because the audit already took a credit for missing holes.

### 3.3 Bushings iglidur X (comment at line 105, material and BOM text)

There is no geometry change: ID 8 (spar OD 8), OD 11, flange 14 × 1, length 8. Replace the comment on line 105, which also holds an old, wrong p·v value:

```lisp
      ;; v21.3 audit C11: pivot bushings iglidur X (was J), same size ID 8 / OD 11 / flange 14 x 1 / L 8.
      ;; Lower-bushing p*v up to 1.17 MPa m/s at 2505 rpm; X 1.32 dry / about 2.6 greased (fixes_2026_11_25.py)
```

- **Density.** The bushings use material `"POLY"` at 1400 kg/m³ (line 287). Set it to the igus datasheet density for iglidur X, or add an `"IGLIDUR_X"` entry and use it on line 464.
- **Part number.** The BOM lists igus JFM-0810-07, which by igus naming (bore-OD-length) is OD 10 and length 7, not the OD 11 × L 8 drawn. The BOM itself says the size is still to be confirmed. Find the real iglidur X flange bushing for an 8 mm shaft, then make the spider bore and the CAD match it.
- **Length matters.** The p·v check used an 8 mm length, and p·v scales with 1/length. **If the real part is shorter than 8 mm, tell the analysis owner**: at 7 mm, greased X drops from 2.25× to about 1.97× and dry X falls below 1.

## 4. Build, check, export

1. `APPLOAD` `cyclorotor_v21_3.lsp`, then `CY211`.
2. `CY211MASS`, then compare with the expected values in §5.
3. Run the same collision sweeps as for v21.1 with `(c211:check step)`: rotor angles and vector angles, 9 sweeps, 0 collisions.
   - `c211:check` skips same-blade pairs and fixed-to-fixed pairs (audit A07-006).
   - So also run AutoCAD `INTERFERE` on the pin, rod, bearing and crank solids of each blade, and on the longest pins against the lower side plate and turntable.
4. `(c211:param-check)` and `(c211:table-check)`. The pitch schedule must not change: the crank length, rod centre distance (115.08) and eccentricity are untouched.
5. Export into `cad/v21_3/`:
   - `CY211CSV` (mass CSV);
   - `(c211:stepout ".../cad/v21_3/cyclorotor_v21_3.stp")`;
   - `(c211:satout ...)`;
   - the DWG.
6. Re-plot the drawing sheets (v21.1 set in `cad/drawings/CycloDrone-M2_RevV21.1/`):

| Sheet | What changes |
|---|---|
| 05 crank_rod | Rod thickness 2.0; pin length 27.5 (all four the same); retainer and groove; full-width bearing seat |
| 03 spider | Bushing callout: iglidur X, igus part number |
| 09 parts_list | Rod, CrankPin, PivotBushing rows and masses; module mass |
| 01 general_arrangement | Mass note |
| 06 turntable_insert | Only if the turntable stack moved (it should not, with `TT_GAP` 5.5) |

## 5. Expected numbers (so you can tell if something went wrong)

**CAD mass CSV**

| CSV row | v21.2 | v21.3 expected | Basis |
|---|---|---|---|
| Rod (×4) | 8.63 g | about 10.55 g | Only the strip outside the two eyes thickens: 618 mm² × 0.5 mm × 1550 kg/m³ × 4 = +1.92 g. The BOM's 10.36 g is from v21, which had a smaller eccentric boss |
| CrankPin (×4) | 7.30 g (1.09 / 1.58 / 2.07 / 2.56) | **10.85 g (2.71 each)** | Ø4 × 27.5 mm steel at 7850 kg/m³, before the retainer groove |
| PivotBushing (×8) | 5.04 g at 1400 kg/m³ | 5.04 g × (iglidur X density / 1400) | Same volume |
| MODULE_TOTAL | 518.6 g | about 524.1 g before the bushing density, retainers and any holes cut | Sum of the rows above |

**Expected build mass and T/W at the low edge** (13.14 N at 2485 rpm, from the report copy; limit 536.1 g for T/W 2.5):

| Case | Build mass | Low-edge T/W | Spare to 2.5 |
|---|---|---|---|
| v21.2 today | 531.1 g | 2.523 | 5.0 g |
| + rods only | 533.0 g | 2.514 | 3.1 g |
| + rods + equal pins, the 2.02 g of balance masses for unequal pins dropped | 534.0 g | 2.510 | 2.1 g |
| + rods + equal pins, balance masses kept | 536.0 g | 2.500 | 0.1 g |

These are printed by `cad/v21_2/checks/fixes_2026_11_25.py`, section 4. How they were worked out:
- The 531.1 g already books the 1.5 mm pin extensions (+0.60 g) and 2.02 g of rotor balance masses for the unequal pins (audit A07-015).
- Equal pins add 2.95 g over what is booked, and they remove the reason for those 2.02 g. Please confirm the 2.02 g can go with a two-plane balance check of the new STEP.
- Retainers are not booked: weigh them and report the mass.

## 6. What to send back

- The `cad/v21_3/` folder:
  - `cyclorotor_v21_3.lsp`, `.stp`, `.sat`, `_mass_breakdown.csv`;
  - the drawings DWG and the re-plotted PDF sheets.
- A short note with:
  - the CAD masses of Rod, CrankPin, PivotBushing, MODULE_TOTAL and ROTATING;
  - the per-blade pitching mass (it was 27.76 / 28.25 / 28.75 / 29.24 g; all four should now be equal);
  - the collision and `INTERFERE` results;
  - the retainer you chose and its mass;
  - the igus part number and the real bushing length.
- A `cad/v21_3/CHANGES.md` in the style of `cad/v21_2/CHANGES.md`.

## 7. Not part of this hand-over (others do these afterwards)

- **Actuator torque.** Re-check it with the new pin and rod masses (the audit's dynamics model): the 0.353 N·m figure assumed equal pins of unknown mass and massless rods.
- **Rotor balance.** Run the two-plane balance calculation on the v21.3 STEP.
- **BOM** rows 3 (PivotBushing), 11 (CrankPin) and 12 (Rod): `docs/research/BOM_v21_1.csv`.
- **Mass and T/W values** in `cad/v21_2/checks/values_v21_2.py` and the report copy in `C:\CycloProp\report_v21_2`. Another session owns these.
- **BT-8.** Widen the torque sensor range to at least 0.75 N·m.
- **Flight model.** `tools/flight/model.py` uses 102 °/s for the turntable; with the corrected torque it is about 79-91 °/s.
- `design_point.json` and the official report: team decision.
- **Other open CAD findings from the audit, not covered here:**
  - bearing axial location (H20);
  - eccentric-pin clamp nut does not fit (A07-011);
  - no gearmotor mount (A07-013);
  - the remaining static overlaps (20 pairs in total, A07-006).
