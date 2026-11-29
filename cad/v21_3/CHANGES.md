# CAD v21.3: audit fixes (rods 2.0 mm, equal crank pins, iglidur X bushings)

**Status, 26 Nov 2026:** derived by script from v21.2 (`checks/build_v21_3.py`). This is the same method that made v21.2, which has also never been run in AutoCAD.
- Independent checks pass (`checks/verify_v21_3.py`, "ALL PASS").
- **Not yet built in AutoCAD.** No AutoCAD is reachable from the laptop that made these files.
- The v21.2 files are unchanged.

## What changed

| Item | v21.2 | v21.3 | Why |
|---|---|---|---|
| Rods (`C211_ROD_T`) | 1.5 mm | 2.0 mm QI CFRP | Buckling SF 1.32 → 3.13 at 47.6 N, pinned ends (`cad/v21_2/checks/fixes_2026_11_25.py` §2) |
| `C211_TT_GAP` | 6.0 | 5.5 | Keeps the turntable underside at z −50.0 with the thicker rods |
| Crank pins | 11 / 16 / 21 / 26 mm (to rod plane − 1) | all 27.5 mm, z −15.0 to −42.5 | Every pin now runs through the full width of its 684ZZ (was 2.5 of 4 mm). Equal masses, so no balance masses (audit A07-012, A07-015) |
| Pivot bushings | material `POLY` 1400 kg/m³ (iglidur J) | `IGLIDUR_X` 1440 kg/m³ | p·v (`fixes_2026_11_25.py` §1). Density from the igus iglidur X data sheet (1.44 g/cm³) |

**Geometry (STEP).**
- The rod strip grows 0.5 mm downward, outside the two eye circles (crank end R 6.5, eccentric end R 6.0). Its top face stays at z −23.5 / −28.5 / −33.5 / −38.5 for layers 1-4.
- The eye bosses keep their height, so every bearing stays at its v21.2 height.
- The pins are replaced by Ø4 cylinders from z −42.5 to −15.0 on the same axes.
- The other 76 solids are unchanged: each matches in volume and bounding box.

## Masses (`cyclorotor_v21_3_mass_breakdown.csv`)

| Part | v21.2 | v21.3 | Change |
|---|---|---|---|
| Rods (4) | 8.63 g | 10.55 g | +1.92 g |
| Crank pins (4) | 7.30 g | 10.85 g (2.71 each) | +3.55 g |
| Pivot bushings (8) | 5.04 g | 5.18 g | +0.14 g |
| **CAD module** | **518.62 g** | **524.24 g** | **+5.62 g** |
| Rotating | 222.79 g | 228.41 g | +5.62 g |

**Expected build mass:** 531.1 g − 2.02 g balance masses + 1.92 g rods + 2.95 g pins over the booked extension + 0.14 g bushings ≈ **534.1 g**.
- The 2.02 g of balance masses can go only after a balance check on this model confirms the rotor is balanced without them.
- The report basis of 534.0 g did not include the +0.14 g bushing density change. It is 0.1 g, inside the rounding of the spare.

## Checks done (`verify_v21_3.py`)

- 84 solids. 76 are unchanged. The 4 rods and 4 pins changed exactly as intended, with volumes against hand formulas: rod 1392.7 → 1701.9 mm³, pin π·2²·27.5 = 345.58 mm³.
- **Overlaps of the 8 changed solids with everything else, in the STEP's single rotor angle:** only the 4 known pin-in-crank overlaps (56.55 mm³ each). The crank has no Ø4 hole cut (audit A07-006).
- **Swept band (separate check, 26 Nov):** the pin tips now reach 1.5 mm lower than the old longest pin (z −42.5 instead of −41.0). In that band, within the radii the crank pins can reach (83-137 mm), the only parts are the blade-4 rod, the blade-4 684ZZ and the pins themselves. All of them move with the blades, and no fixed part is there.
- **z-stack from the LISP parameters:** strip top −23.5, `ttz` −50.0, pin bottom −42.5, lowest rod eye 8.5 above `ttz`. All are unchanged from v21.2 except the pin bottom.
- CSV sums and LISP bracket balance pass.

## Still open (needs AutoCAD or a decision)

1. **Build in AutoCAD:** run `CY211`, `CY211MASS`, `(c211:check step)` (all angles), `(c211:param-check)` and `(c211:table-check)`. Re-plot sheets 05, 03, 09 and 01. Fix the hard-coded paths at the two `Techfest/cad/v21_3/...` lines first.
2. **Bearing retainer on each crank pin:** e-clip or bonded collar, the same part on all four. Not modelled, so its mass is not booked.
3. **Crank Ø4 H7 hole (A07-006):** optional, mass-neutral against the expected build.
4. **Real iglidur X part number and length:** the BOM part JFM-0810-07 is OD 10 × 7 mm by igus naming. The length matters.
   - Lower bushing, blade 4, design case (`tools/fea/rerun_2026_11_26/loads/derived_checks.json`, 26 Nov):

     | Length | Mean p·v (MPa·m/s) | Peak p·v (MPa·m/s) |
     |---|---|---|
     | 8 mm | 1.17 | 1.98 |
     | 7 mm | 1.34 | 2.26 |

   - Dry iglidur X is rated 1.32, so a 7 mm bushing fails dry even on the mean, and both lengths fail dry on the peak.
   - Greased (about 2.6), the margin on the peak is 1.31 at 8 mm and 1.15 at 7 mm (bound case at 7 mm: 1.03).
   - So: keep 8 mm and grease it.
5. **Balance check** before the 2.02 g balance masses are dropped from the mass budget.
6. **Rod length:** v21.3 keeps 115.08 mm between pin centres. A 113.5 mm rod is being tested in CFD (`cfd/og_rod1135`, started 26 Nov).
   - **LOM-1:** +8.4 / +12.3 % thrust, +3.4 % power, −13 % peak pin load and −18 % actuator torque.
   - **Review-session linkage re-run** (`tools/fea/rerun_2026_11_26/loads/LOADS.md` and `limit_speed/README.md`, 26 Nov; kinematics and inertia only, aero to be added from the rod1135 CFD):
     - eccentric-pin peak about −13 %;
     - turntable torque −12 to −19 %;
     - crank-pin and rod forces about +1 %;
     - toggle limit 19.92 → 21.5 mm;
     - limit speed 2784-2861 rpm at +25 % compliance, re-trimmed to the 14.4 mm top of the trim window. That passes the 2756 rpm target, which 115.08 mm fails (2621-2672 rpm).
   - If the CFD confirms it, only `C211_ROD` and the linkage load set change. The crank, pin and insert geometry stay the same.
7. **Eccentric pre-set and the adjustable stop (drawing 06), found by the review session on 26 Nov** (`tools/fea/rerun_2026_11_26/limit_speed/README.md`; Python, the CalculiX confirmation not yet run).
   - **Required static pre-set:**
     - 11.0-11.6 mm for e_eff 14.0-14.4 mm at 2495 rpm (nominal compliance);
     - 10.3-11.0 mm if the compliance is 25 % higher than modelled.
   - **The drawn 12.4 mm (`C211_ECC_STATIC`) is too large:**
     - it gives e_eff 16.0-16.4 mm at 2495 rpm (15-30 N/µm);
     - at 7.5 N/µm the eccentric has no equilibrium above 2436 rpm (runaway, risk R39).
   - **The stop is out of range:** its set screw covers 12.0-12.9 mm (`C211_SS_L` and the lug window; `(c211:stop-geom)`). It must reach down to about **10.3 mm**. The slot (10-16 mm) already does.
   - **To do:**
     - change the stop so that its range reaches about 10.3 mm;
     - change `C211_ECC_STATIC` and the drawing note to "trimmed on the rig, about 11.0-11.6 mm";
     - re-run `(c211:stop-check)` at the new extreme.
   - **Build procedure** (same file): measure the compliance with the static pull test before the first spin, then trim stepwise from a low pre-set.

**Items 8-10: screening, FE to confirm.** These are hand checks by the review session on 26 Nov, on the v21.3 loads (`tools/fea/rerun_2026_11_26/crank_pin_insert/README.md` §4-5 and `hand_checks.md`). The figures are safety factors as design / bound, against a target of 1.5. The CalculiX decks are built but not run, because CalculiX is not installed. They are likely CAD changes.

8. **Crank bore edge (7075) around the crank pin: fails screening as drawn.**

   | Fit | Factor (design / bound) |
   |---|---|
   | No interference | 0.95 / 0.87 |
   | H7/m6 | 0.76 / 0.70 |
   | Drawn H7/p6 | 0.67 / 0.63 |

   - **Fix:** a boss under the crank around the pin, with a slip fit and Loctite 648 instead of the press fit:
     - 2 mm × Ø8 boss: 1.82 / 1.67, +0.85 g for 4 cranks;
     - 3.5 mm × Ø8 boss: 2.92 / 2.66, +1.48 g.
   - **Room:** at most 3.5 mm. The blade-1 rod eye top is at z −23.5, which leaves 0.5 mm.
   - With H7/p6, no boss that fits reaches 1.5.
   - A slip fit relies on the Loctite bond, so it needs a coupon test.
   - The boss also shortens the pin's lever by 2-3.5 mm.
9. **Crank-to-spar bond (Ø8 × 4.5 mm): fails screening.**
   - Torsion only: 1.06 / 1.03 against the project's 5 MPa allowable.
   - With the pin's out-of-plane moment (1.48 N·m): 0.78 / 0.75. The peel stress (about 36 MPa) has no allowable.
   - **Fix:** a bonded OD 10 hub (collar) of the crank, extending up the spar.
     - 10 mm bond length: 1.73 / 1.67, +1.67 g for 4 cranks.
     - 7 mm bond length: only 1.21 / 1.17.
   - **Clearance check needed in AutoCAD:** the 10 mm length uses the whole 5.5 mm of room above the crank, up to the pivot-bushing flange at z −9.
   - The Ø1.5 cross-pin is not credited.
10. **Insert slot wall (6061) under the eccentric pin: depends on the clamp (A07-011).**
    - If the flat slot walls carry the pin's bending moment (line contact at the boss-top edge): 0.44 / 0.42 to first yield. It fails.
    - If a clamp carries the moments: 1.92 / 1.81. It passes.
    - So the clamp, still not designed, must hold up to **1.47 N·m** and **107 N along the slot**.
    - The insert FE decks were built at the old 12.0 / 12.4 / 12.9 mm pre-sets. The review session will rebuild them at 11.0-11.6 mm (and 10.3 mm, item 7) before running.

**Passes (screening):**
- crank arm: 4.02 / 3.64;
- crank pin: 3.57 / 3.35, if the press-fit fretting notch factor Kf is at most 2.2 (not established; needs FE and a coupon);
- eccentric pin: 3.39 / 3.02, if Kf is at most 2.0;
- insert stop thread and shear-out.

**Mass of items 8-9:** the cheapest passing fixes add about 2.5 g (0.85 + 1.67) against a low-edge spare of about 2.1 g. With 115.08 mm rods the low-edge T/W would be about 13.144 N / (536.5 g × g) = 2.498, just under 2.5. The 113.5 mm rod (item 6) would cover this if the CFD confirms its gain.

**Item 11: Python model, CalculiX cross-check pending.** This is the review session's rotor modal check of 26 Nov (`tools/fea/rerun_2026_11_26/modes/README.md` and `results/summary.md`).

11. **Rotor modes: the 10 % separation target is not met in any case checked.**
    - **Model:** v21.3, 16.13 g blades, sandwich spiders, at 2495 rpm.
    - **Cases:** seats 4.1 / 7.5 / 15 / 30 N/µm and the audit frame seats; CFRP shaft-tube shear modulus G 5 and 9 GPa.
    - **Exclusion bands** (10 % either side of each order): 37.3-45.9, 74.5-91.9, 111.8-137.8 and 149.1-183.7 Hz.

    | Mode | Frequency at 2495 rpm | Nearest order | Margin |
    |---|---|---|---|
    | First forward whirl | 80-96 Hz | 2P = 83.2 Hz | 0.3-8.7 %. Passes only at 15-30 N/µm with G 9 GPa. In soft cases it crosses 2P at 2404 / 2481 / 2513 rpm, inside the band |
    | Cage whirl and torsion | about 112-120 Hz; torsion 118 Hz at G 5, 130 Hz at G 9 | 3P = 124.8 Hz | 3-9 % |
    | Cage whirl | 178-181 Hz | 4P = 166.3 Hz | 6-8 % |
    | Frame (audit) | 183.7 Hz | 4P | exactly 10.0 %. A coupled cage-frame mode near 4P is likely; not modelled |
    | Drive torsion | 38.7-46.9 Hz | 1P = 41.6 Hz | motor inertia and belt stiffness still to be added |
    | Backward whirl, blade pitch held by the rods (screening model) | 34-47 Hz | 1P | — |

    - **Moving the speed band does not help:** clearing 2P needs at most 2326 or at least 2815 rpm. The low-edge T/W needs at least 2467 rpm, and the watchdog trips at 2515 rpm.
    - **Checks on the model** (all pass):
      - the audit lower bound in all 20 runs;
      - an exact overhung-rotor solution to 1e-13;
      - 10 mm and 2.5 mm elements agree within 0.08 Hz;
      - the Dunkerley and Rayleigh estimates bracket the first whirl;
      - the old inputs reproduce the audit replica within about 2 %.
    - **Implications for the CAD, BOM and test plan:**
      1. **Shaft tube (20 × 17.5 CFRP): specify the lay-up.**
         - With ±45° plies for G ≥ 15 GPa (E kept at 110 GPa in the model), the forward whirl rises to at least 91.9 Hz. That clears 2P at 7.5 N/µm and also clears the 3P cage torsion (141.9 Hz).
         - Alternative: G 9 GPa with bearing seats of at least 12 N/µm.
         - The ±45° plies that raise G lower E, so specify E and G together and re-run the model with both.
         - Today's roll-wrapped tube has unknown E and G (probably mostly 0°), so measure them.
      2. **The 3P and 4P cage modes can't be placed by analysis.** No seat stiffness or tube G clears them, and the spider core's ±30 % shear uncertainty alone moves them across those orders.
         - A modal tap test of the assembled rotor (BT-5b) must come before any spin, as a prerequisite for BT-6 (run-up with order tracking).
         - Tune the spider if needed.
      3. **Hold the planned 2750 rpm proof run until the tap test.** It would add crossings. Treat 2485-2505 rpm as unverified until BT-6.

## Step 0: built and checked in AutoCAD (27 Nov 2026)

AutoCAD Mechanical 2027 (ACADVER 26.0s), driven through the AutoCAD MCP. The hard-coded paths at lines 950 and 1125 already point at this checkout, so no edit was needed.

- **v21.2 baseline first** (hand-over §2.2): `cyclorotor_v21_2.lsp` builds 84 solids, MODULE_TOTAL 518.6 g, rotating 222.8 g, matching its CSV.
- **v21.3 build:** 84 solids, no errors.

| Check | Result |
|---|---|
| Mass (`CY211MASS`) | MODULE_TOTAL **524.2 g** (geometric 488.5 + purchased 35.69), ROTATING **228.4 g**. Rod 10.55 g, CrankPin 10.85 g (2.71 g each), PivotBushing 5.19 g. Matches the script CSV apart from row order and 0.01 g rounding |
| Pitching mass per blade (blade + spar + root plug + crank + crank pin) | **29.39 / 29.39 / 29.39 / 29.39 g** (v21.2: 27.76 / 28.25 / 28.75 / 29.24 g) |
| `(c211:param-check)` | nil: every C211_* parameter is set |
| `(c211:table-check)` | nil: every material has a density and a colour |
| Pitch range | +45.70° / −27.13°, unchanged (rod 115.08, e 14.0, crank 25.0) |
| Collision sweep `(c211:check 10)` | **0 collisions** at turntable angles 0, 45, 90, 135, 180, 225, 270 and 315°, each over 36 rotor angles (288 positions) |
| `(c211:stop-check)` | 0 interferences at all 8 turntable angles |
| All moving pairs, including same-blade pairs (pin, rod, bearings, crank), 36 rotor angles | 0 interferences (crank pin in crank excluded: no hole yet, item 12) |
| All pairs, static (INTERFERE equivalent) | 20 overlaps, all modelling gaps with no hole or socket (checklist item 16): CrankPin_1-4 in Crank_1-4; Standoff_90/210/330 in both side plates; TurntableSpigot in LowerSidePlate; Strut_90/210/330 in StrutFoot and StrutCollar; StrutFoot_90/210/330 in UpperSidePlate |
| Envelope at rotor angle 0 | 331.8 × 312.5 × 465.6 mm |
| `c211:stop-geom` | full-nut range e 10.35-16.0 mm; lowest rod eye 8.5 mm above the turntable underside (unchanged) |

Exports, written by AutoCAD into this folder; the script-made STEP and CSV of 26 Nov are replaced:
- `cyclorotor_v21_3.dwg`
- `cyclorotor_v21_3.stp` (84 solids)
- `cyclorotor_v21_3.SAT`
- `cyclorotor_v21_3_mass_breakdown.csv`

Not done in Step 0: the retainer choice and the igus part number (checklist items 10 and 11), the two-plane balance check, and the drawing re-plots.

## Checklist item 1: gearmotor mount and drive reach (27 Nov 2026, audit A07-013)

**Problem.** The #5200 gearmotor hung under the lower plate with nothing holding it. It also sat where the plate has no material: x 27-39 mm, between the plate's arms. Its face was at the plate bottom (z −67.6), so its 10 mm D-shaft could not reach the 15T pinion at z −50.0 to −46.0. A steel "ServoOutputShaft" of 17.6 mm filled the gap; it does not exist on the real part, and its 0.98 g was counted on top of the 11.3 g gearmotor.

**Fix (parameters `C211_GM_*` and `C211_PIN_HUB_*`, lines 256-268; geometry in the lower-plate and gearmotor blocks of the fixed build):**
- **Plate tab:** the lower side plate gets a tab out to x 41.2 mm, 26 mm wide, with a 15.2 × 13.2 mm window for the gearbox.
- **Gearbox position:** the gearbox passes up through the window with its face flush with the plate top (z −55.0). The shaft now runs z −55.0 to −45.0, through the whole pinion. Gear centre distance is unchanged at 33.2 mm.
- **Cradle, `GearmotorCradle` (PA-CF, 2.71 g):**
  - sleeve 15 × 13 mm with 0.05 mm clearance on the gearbox, bonded into the window; it also closes out the sandwich edge;
  - 2 mm flange, 32 × 16 mm, under the plate;
  - two M2 slots, 2.2 × 3.0 mm at x ±11.5, so the gearmotor slides along x to set the gear backlash (DFMA: 33.2 +0.05/+0.10);
  - the sleeve continues 8 mm below the flange to grip the motor can;
  - torque is reacted by the rectangular sleeve itself.
- **Pinion:** gets a Ø7 hub from 0.5 mm above the plate up to the gear, with a Ø3 bore. The shaft engages 8.5 mm (hub and gear), with an M2 set screw on the D flat (not modelled).
- **Shaft:** the output shaft is now Ø3 × 10 mm in material SERVO, inside the 11.3 g of the bought gearmotor. The separate steel shaft is gone.

| Quantity | Before | After |
|---|---|---|
| Solids | 84 | 85 (+ GearmotorCradle) |
| GearmotorCradle | — | 2.71 g |
| LowerSidePlate | 18.11 g | 18.77 g (tab minus window) |
| ServoPinion | 1.27 g | 1.59 g (hub) |
| Steel output shaft | 0.98 g | 0 (now part of the 11.3 g gearmotor) |
| MODULE_TOTAL | 524.2 g | **527.0 g** (+2.8 g) |
| ROTATING | 228.4 g | 228.4 g |
| Envelope height | 465.6 mm | **453.0 mm** (gearmotor bottom z −101.6 → −89.0) |

**Mass budget note.** The 14.5 g of estimated build items behind the 531.1 g / 534.0 g expected build already include a "gearmotor cradle" allowance, but no split is recorded. The cradle is now in the CAD at 2.71 g, so take its allowance out of the estimate to avoid counting it twice. The net change to the expected build is +2.8 g of CAD minus that allowance.

**Checks after the change (AutoCAD):**
- `param-check` and `table-check` return nil.
- Pitch is +45.70° / −27.13°.
- Collision sweep: 0 collisions over 8 turntable angles × 36 rotor angles.
- `stop-check`: 0.
- Turntable, insert, stop and eccentric pin against the plate, cradle, pinion, shaft and gearmotor at all 8 turntable angles: 0 interferences.
- Static all-pairs: still only the 20 known item-16 overlaps, none new.

**Still to do for item 1:**
- Two M2 potted inserts in the plate tab.
- Drawing sheet 07 (side plate: tab, window, insert holes).
- A cradle detail on sheet 06 or a new sheet.
- BOM rows: cradle, inserts and M2 screws.
- Sheet 01 envelope: 453.0 mm high.

## Checklist item 2: bearing cartridge that fits (27 Nov 2026)

**Problem.** The one-piece 6061 cartridge carried lugs on both sides of the 14.6 mm upper plate:
- above: the 3-lug flange at the plate top and the upper motor-pad lug;
- below: the lower motor-pad lug at 30°, reaching r 26.5.

The plate has only a closed Ø35.1 hole (the cartridge land is Ø35.0), so the part could not be fitted from either side.

**Fix: the lower pad lug becomes its own part, `CartridgeLowerLug` (6061, 1.53 g).**
- **Function and parameters:** `c211:cart-lower-lug`, with `C211_CLUG_RING` 1.5 and `C211_CLUG_GAP` 0.05.
- **Shape:** a ring, bore Ø35.1 and wall 1.5 mm, with the same lug outline (10 mm wide, to r 26.5) and thickness (2.5 mm) as the old integral lug. It sits at z 272.5-275.0 on the cartridge's lower land (z 267-275).
- **Clamp bolt:** one M2.5 hole at r 22.5 on the 30° line, cut in both the upper pad lug and the new ring. They clamp the pad root between them. The matching hole in the pad root belongs to item 6, like the flange holes.
- **Integral lugs kept:** the cartridge keeps the 3-lug flange and the upper pad lug.

**Assembly (SA4, before the rotor shaft goes in):**
1. Drop the cartridge into the plate from the top until the flange seats.
2. Slide the ring up the lower land from below.
3. Bond the ring to the land with Loctite 638.
4. Fit the M2.5 bolt.

Once bonded the cartridge cannot be taken out of the plate without heat. Leave out the bond if the clamp bolt and land fit prove enough on the bench.

**Fit check (AutoCAD):** a copy of the cartridge was intersected with the region outside r 17.55 below the plate top. The overlap is 0.0 mm³, so the cartridge drops in from the top. The same test gives 261.6 mm³ at r 17.2 and 433.5 mm³ at r 17.0 (the Ø35 lands), which shows the test works.

| Quantity | Before | After |
|---|---|---|
| Solids | 85 | 86 (+ CartridgeLowerLug) |
| BearingCartridge | 26.59 g | 26.00 g |
| CartridgeLowerLug | — | 1.53 g |
| MODULE_TOTAL | 527.0 g | **527.9 g** (+0.9 g) |
| ROTATING | 228.4 g | 228.4 g |

**Checks:**
- `param-check` and `table-check` return nil.
- Pitch is +45.70° / −27.13°.
- Static all-pairs: still only the 20 known item-16 overlaps.
- Collision sweep over 36 rotor angles: 0. The change is far from the turntable, so one turntable angle was enough.

**Still to do for item 2:**
- The M2.5 hole through the pad root (item 6).
- Drawing sheet 08: show the ring as its own part, with the bond and the bolt.
- BOM rows: ring, M2.5 bolt and nut.

## Checklist item 3: eccentric-pin clamp (27 Nov 2026, audit A07-011)

**Problem.** The eccentric pin was a plain Ø4 dowel with no thread. The drawn M4 nut could not be fitted anywhere:
- **Under the web:** at the small pre-sets now needed (10.3-12.9 mm) it hits the 6800 bearing and the insert skirt.
- **Above the boss:** only 1.5 mm of room was left under the lowest eccentric-end MR84 bearing.

The insert hand checks (`tools/fea/rerun_2026_11_26/crank_pin_insert`) pass only if a clamp, rather than line contact in the slot walls, carries the pin's moment. The clamp must hold 1.47-1.76 N·m and 107 N along the slot.

**Fix (parameters `C211_EPIN_*`; functions `c211:epin-channel` and `c211:epin-parts`):**
- **Pin:** the dowel becomes a turned, hardened pin:
  - M3 thread tail;
  - Ø4 body through the slot;
  - Ø7 × 1.5 mm collar on the boss top, with spanner flats to be added on sheet 06;
  - plain Ø4 above for the four MR84 bearings.
- **Nut:** a DIN 562 M3 thin square nut (5.5 × 1.8) sits captive in a 5.7 × 2.0 mm channel cut into the underside of the insert web. The channel is above the turntable plane, so it is clear of the bearing and the skirt. Its walls stop the nut turning, and it runs past both slot ends.
- **Clamping:** turning the pin clamps the collar down and the nut up on 6 mm of 6061 (the 2 mm channel ceiling plus the 4 mm boss). The clamp carries the moment as a couple.
- **Slot force:** the existing stop set screw stays the positive restraint. The load set's slot force is +39 to +107 N, always outward onto the stop, so friction only has to keep the pin seated.
- **Boss height:** `C211_INS_BOSS_H` 3 → 4, flush with the stop-lug top, so the collar can pass over the lug at any slot position.
- **Lower stack:** `C211_TT_GAP` 5.5 → 7.0 lowers the whole lower stack by 1.5 mm (turntable, insert, lower plate, gearmotor) to make room for the collar. The rods and the pitch schedule do not move.
- **Pinion hub gap 0.5 → 1.5 mm** (`C211_PIN_HUB_GAP`). Pololu describes the #5200 shaft as 9 mm long but adding 10 mm, so allow for a face boss of about 1 mm. The shaft still reaches the pinion top.

**Hand estimates (to be confirmed by the crank / pin / insert FE).** Preload 1.2 kN, which is about 0.6 N·m on an M3 at μ 0.14:

| Check | Value | Against |
|---|---|---|
| Slip resistance along the slot (2 faces, μ 0.15) | about 360 N | 107 N peak: 3.4×; the stop also restrains +x |
| Collar separation moment (preload × about 3 mm) | about 3.6 N·m | 1.76 N·m bound: 2.0× |
| Bearing pressure under the collar (about 14 mm² of land) | about 85 MPa | 6061-T6 yield 276 MPa: 3.2× |
| Bearing pressure under the nut (about 8 mm² of land in total: two 0.75 mm strips beside the slot) | about 145 MPa | 276 MPa: 1.9×. Lowest margin. A hardened 0.5 mm washer plate in the channel would spread it |
| M3 tail tension (minor area 5.03 mm²) | about 240 MPa | hardened pin: OK |

**AutoCAD checks:**
- The collar clears every rod and MR84 over 36 rotor angles. With the collar raised 0.6 mm the same check hits `RodBrgMR84_4`, so the clearance is 0.5 mm and the check is live.
- Pin and nut against every solid with the pin at e 10.3, 11.3, 12.9 and 16.0 mm: 0 interferences.
- Collision sweep, 8 turntable angles × 36 rotor angles: 0. `stop-check`: 0.
- Static all-pairs: only the 20 known item-16 overlaps.
- `param-check` and `table-check` return nil. Pitch is +45.70° / −27.13°.

| Quantity | Before | After |
|---|---|---|
| Solids | 86 | 87 (+ EccPinNut_DIN562_M3) |
| EccentricPin | 2.81 g | 3.17 g (collar, longer body) |
| MODULE_TOTAL | 527.9 g | **528.5 g** (+0.6 g) |
| ROTATING | 228.4 g | 228.4 g |
| Envelope height | 453.0 mm | **454.5 mm** |
| Turntable underside `ttz` | −50.0 | −51.5 |

**Still to do for item 3:**
- Sheet 06: pin detail, channel, nut, the tightening torque and the spanner flats.
- BOM: the custom pin (replacing the dowel) and the DIN 562 nut.
- The FE (OpenFOAM friend's decks) must use the clamped pin seat.

## Checklist item 4: rotor axial location (27 Nov 2026, audit H20)

**Problem.** Nothing located the rotor axially except retaining compound on the CFRP tube:
- No part bore on the outer faces of the two 61804 inner rings. The v21.2 stepped spacer only sits between them.
- The cartridge bore was plain, so the outer rings were held by their fit alone.

**Fix (parameters `C211_AXL_*`), using parts the shaft already relies on structurally rather than clamp collars.** Two split collars on a CFRP tube, with the internal plugs a tube needs under a clamp, would add about 10 g.
- **Inner rings:**
  - `AxialRing_Lower` (6061, 0.27 g, bore 20.1 / OD 21.6) fills the 2 mm between the upper spider top face (z 265) and the lower inner ring.
  - `AxialRing_Upper` (0.40 g, same section) fills the 3 mm between the upper inner ring (z 344) and the pulley hub (z 347).
  - So the inner-ring stack (ring, inner ring, stepped spacer, inner ring, ring) is trapped between the spider, which is bonded to the hub and carries the rotor, and the pulley, which carries the drive torque.
  - Rotor weight hangs on the pulley; upward loads go into the spider.
- **Outer rings:** the upper 61804 is the locating bearing.
  - An integral 1 mm lip in the cartridge (r 14.5-16, z 336-337) sits under its outer ring.
  - A 1 mm lip on the `StrutCollar` (z 344-345, from r 14.5) sits over the outer ring and the cartridge top face. It is fitted after the bearing.
  - The lower 61804 floats axially in the bottom land, with a slip fit, to allow for thermal growth.
  - Both lips bear on the outer ring only. The rotating rings and spacer stay inside r 11.
- **Assembly order:**
  1. Fit the cartridge into the plate (item 2).
  2. Fit the upper 61804 from the top onto the lip.
  3. Fit the strut collar with its lip.
  4. Fit the stepped spacer and the lower 61804 from below.
  5. Slide the shaft with the spider, hub and `AxialRing_Lower` up into the stack.
  6. Fit `AxialRing_Upper` and the pulley, then bond and clamp.

**Checks (AutoCAD):**
- Static all-pairs: only the 20 known item-16 overlaps.
- Collision sweep over 36 rotor angles: 0.
- `param-check` and `table-check` return nil. Pitch is unchanged.
- The rings sit exactly in the gaps: z 265-267 and 344-347.
- The pulley clears the collar lip: 2 mm axially and 1.5 mm radially.

| Quantity | Before | After |
|---|---|---|
| Solids | 87 | 89 (+ AxialRing_Lower, AxialRing_Upper) |
| BearingCartridge | 26.00 g | 26.39 g (lip) |
| StrutCollar | 5.11 g | 6.56 g (lip). Three 60° tabs instead of a full ring would save about 0.7 g, but the full ring also keeps dirt out of the bearing |
| MODULE_TOTAL | 528.5 g | **531.0 g** (+2.5 g) |
| ROTATING | 228.4 g | 229.1 g |
| Envelope | 331.8 × 312.5 × 454.5 mm | unchanged |

**Still to do for item 4:**
- Sheet 08: the lip, the floating and locating fits (upper bearing outer ring located; lower outer ring as a slip fit, for example G6 against 32 h5), both rings, and the strut-collar lip.
- Sheet 04: the ring seats.
- BOM rows for the two rings.
- The pulley-to-shaft joint (bond plus pin or clamp) must be specified on sheet 04, because it now also carries the rotor weight.

## Mass recovery after items 1-4 (27 Nov 2026)

Items 1-4 added 6.8 g of CAD mass (524.2 → 531.0 g), which would put the expected build at about 540.8 g against the 536.1 g limit for low-edge T/W 2.5.

**Screening rule:**
- Nothing in the frame stiffness chain was touched (plates, cartridge, standoffs, struts), because the eccentric limit speed depends on it. The cartridge slots were already rejected by FEA on 22 Nov.
- Nothing was touched on rotor parts whose structural checks are still open (spiders, hubs, crank, shaft).

| Cut | Basis | Saving (AutoCAD) |
|---|---|---|
| Gearmotor cradle: no sleeve below the flange (`C211_GM_SLV_BELOW` 0); flange 2.0 → 1.5 mm | The 9 mm gearbox is held inside the 12.6 mm plate window. Pololu's brackets also clamp only the gearbox. The bonded sleeve carries the pinion loads | 2.71 → 1.78 g: **0.93 g** |
| Gearmotor tab 26 → 20 mm wide | Still 2 mm each side of the 16 mm flange | 18.77 → 18.50 g: **0.27 g** |
| Turntable spigot bore Ø5 → Ø7 (`C211_SPIGOT_RI` 3.5) | Wall 1.5 mm; bending at the 120 N pin load about 11 MPa | 3.44 → 2.34 g: **1.10 g** |
| 88T pulley hub wall 3 → 2 mm (`C211_PUL_HUB_T`) | PA-CF torsion about 1.6 MPa at 2.24 N·m. The bond bore and the seat for `AxialRing_Upper` are unchanged. The 22 Nov modal note says pulley mass does not move the limiting modes | 12.45 → 11.17 g: **1.28 g** |
| Strut-collar lip: three 8 mm tabs at the strut angles instead of a full ring (`C211_AXL_TAB_W`) | Three points retain the upper outer ring; the 2RS1 seals keep dirt out | 6.56 → 5.44 g: **1.12 g** |
| **Total** | | **4.70 g** |

**Result:** module **526.3 g**, rotating 227.8 g. That is net +2.1 g over the v21.3 start (524.2 g) after items 1-4.

**Checks:**
- Static all-pairs: only the 20 known item-16 overlaps.
- Collision sweep: 0 at turntable angles 0, 90, 180 and 270° (36 rotor angles each, before the last two trims), and 0 at 0° after them.
- Turntable parts against the gearmotor, mount and spigot: 0.
- `param-check` and `table-check` return nil. Pitch is unchanged.

**T/W, using the expected-build method of `fixes_2026_11_25.py`** (534.0 g expected build + the CAD change). Thrust is 13.14 N at the low edge and 14.58 N central, at 2485 rpm.

| Expected build | Low-edge T/W | Central T/W |
|---|---|---|
| 534.0 g (before items 1-4) | 2.509 | 2.784 |
| 536.1 g (534.0 + 2.1 g) | **2.499** | 2.773 |

- The low edge sits on the 2.5 line. It goes back above 2.5 as soon as the gearmotor-cradle allowance inside the 14.5 g of estimated build items is removed, because the cradle is now in the CAD. Its size is not recorded: whoever owns the mass ledger should book it.
- Items 5-7 (spar stops, inserts, motor model) will add mass again, so each must be weighed against this line.

## Checklist item 5: blade spar axial stops (27 Nov 2026)

**Problem.** Each spar, with its blade and crank, could slide 5.5 mm along its axis: up 2.0 mm until the blade top met the upper bushing flange, and down 3.5 mm until the blade root met the lower boss doubler. That shift tilts the rod by up to 1.7°.

**Fix (`C211_SPAR_STOP` = OD 10, length 1.2, gap 0.1).** Two 6061 stop rings are bonded on each spar, 8 in all at 0.09 g each:
- `SparStop_Lo_j` (z −10.3 to −9.1) sits under the lower bushing flange, so the spar cannot rise.
- `SparStop_Up_j` (z 265.1 to 266.3) sits on the upper bushing end, flush with the spider top, so the spar cannot drop.

Both faces are iglidur X, so the bushings act as the thrust washers for the ±36° pitch oscillation. The end play is 0.2 mm in total, which allows a rod tilt of about 0.06°. Bond the rings with the blade set in a jig at mid-play.

**Link to items 13-14.** The lower ring sits in the 5.5 mm between the crank top (−15.0) and the flange. If FE confirms the item-14 crank hub (an OD 10 collar up to the flange), the hub takes over the lower stop and this ring is removed.

**AutoCAD checks:**
- The rings sit 0.1 mm off the bushing faces. Moving `SparStop_Lo_1` 0.2 mm up makes it hit `PivotBushing_1`, which shows the check is live.
- Stop rings against every solid at 12 rotor angles: 0.
- Collision sweep over 36 rotor angles: 0.
- Static all-pairs: only the 20 known item-16 overlaps.
- `param-check` and `table-check` return nil. Pitch is +45.70° / −27.13°.

| Quantity | Before | After |
|---|---|---|
| Solids | 89 | 97 (+ 8 stop rings) |
| MODULE_TOTAL | 526.3 g | **527.1 g** (+0.8 g; 0.72 g of rings plus rounding) |
| ROTATING | 227.8 g | 228.5 g |

The expected build is about 536.9 g, giving low-edge T/W 2.495 before the cradle allowance is taken out of the 14.5 g estimate.

**Still to do for item 5:**
- Sheet 05 or 02: the stop rings and their bond.
- BOM row.
- The assembly step: set mid-play in the jig before the bond cures.

## Checklist items 6 and 16: mounting holes, vehicle interface, frame joints (27 Nov 2026)

**Problem:**
- Neither side plate had vehicle mounting points.
- There were no holes for the motor-riser bolts, the cartridge-flange bolts or the gearmotor-cradle screws.
- The standoffs had no end plugs.
- 16 of the 20 static overlaps were frame joints with no hole or socket: standoffs and the turntable spigot in the plates, and struts in their feet and the collar.

**Fix (`c211:cut-holes`, `c211:strut-cyl`, parameters under `C211_FOOT_*`):**
- **Vehicle interface: six M3 points at the standoff ends (r 180 mm, at 90 / 210 / 330°).** These are the frame's stiffest nodes.
  - **Upper plate:** a 5 mm-deep M3 tapped blind hole in the top of each strut foot.
  - **Lower plate:** a tapped 6061 plug, `StandoffPlug_*` (0.20 g, 5 mm long), bonded flush in the bottom end of each standoff tube.
  - A vehicle bracket clamps against the plate face and bolts into these.
- **Plate holes**, all potted at build. The potting is not modelled; it falls under the "inserts" item in the 14.5 g of estimated build items.
  - **Standoffs:** Ø6.1 through both plates. The tubes run through and are bonded, as intended.
  - **Turntable spigot:** Ø10.1 in the lower plate.
  - **Cartridge flange:** Ø2.7 at r 22.5 at the three standoff angles and at the motor-pad lug (30°). These are the clamp bolt for item 2 and the three flange bolts, through the upper plate and pad root, with nuts below. The spider runs 7.5 mm below the bolt tails.
  - **Motor risers:** Ø3.2 through the pad under the four riser posts. M3 screws go from under the pad through the risers into the V2812 (Ø19 pattern).
  - **Gearmotor cradle:** Ø3.5 in the lower-plate tab for the two M2 potted inserts under the flange slots (item 1).
- **Strut joints: a real design gap, not just a missing socket.** The Ø4.5 strut meets a 5 mm-tall collar lug at 18°, so a socket would leave walls of about 0.1 mm. The strut also entered the foot by only about 1 mm. So the tube now stops outside both parts (`C211_STRUT_IN0` 7.0 / `IN1` 2.6 mm along its axis), and a Ø2.46 6061 spigot on the lug and on the foot goes 6 mm into the tube bore, bonded.
  - Bond shear at the 252 N design strut load: π × 2.5 × 6 = 47 mm², giving about 5.3 MPa against the project's 8 MPa allowable, so a factor of 1.5.
  - The strut-foot and strut FE row in Table 7.2 is still open.
- **Overlaps:** 20 → **4**. Only the four crank pins in their cranks remain; item 12 cuts those holes.

**Checks (AutoCAD):**
- Static all-pairs: only the 4 crank-pin overlaps.
- Collision sweep over 36 rotor angles: 0.
- `param-check` and `table-check` return nil. Pitch is +45.70° / −27.13°.
- Envelope unchanged at 331.8 × 312.5 × 454.5 mm.

| Quantity | Before | After |
|---|---|---|
| Solids | 97 | 100 (+ 3 standoff plugs) |
| Plates, pad, pad root | 16.86 / 18.50 / 3.86 / 5.50 g | 16.71 / 18.21 / 3.80 / 5.44 g (holes) |
| Struts (each) | 2.75 g | 2.60 g (shorter tube) |
| Collar / feet | 5.44 / 1.68 g | 5.69 / 1.70 g (spigots) |
| MODULE_TOTAL | 527.1 g | **526.9 g** (−0.2 g) |
| ROTATING | 228.5 g | 228.5 g |

The expected build is about 536.7 g, giving low-edge T/W 2.497 before the cradle allowance is taken out.

**Still to do for items 6 and 16:**
- Sheets 07 and 08: hole tables, potting notes and the vehicle-interface pattern (6 × M3 at r 180).
- BOM: plugs, M2 inserts, bolts and nuts.
- Item 12: the crank-pin holes.

## Checklist item 7: motor model and pulley (27 Nov 2026)

**Claim checked.** The checklist says the CAD motor is "a different T-Motor 2812 with a 5 mm shaft" and asks for the V2812's "4 mm shaft". Retailer data for the V2812 925KV, read on 27 Nov:

| Source | Shaft | Size | Mass | Current rating |
|---|---|---|---|---|
| RMRC (TM-V2812-925KV) | **Propeller shaft 5 mm, motor-bell shaft 4 mm** | stator 28 × 12 | 78 g with 3 cm of wire | 63.1 A for 5 s; 1520.6 W max continuous |
| HobbyRC | "Shaft diameter 4 mm"; lock nut in the box | Φ41 × 33.4 mm | 78.6 g with cable | **41.4 A peak for 60 s**; 1013.3 W for 60 s |
| Lumenier | 4 mm | — | 78.6 g | — |
| T-Motor technical drawing (2812 KV900, the family drawing used in the CAD) | 5 mm | Φ32.9 × 38.55 | 73.4 g | — |

- **Conclusion:** the "4 mm" is the internal shaft through the bell bearings. The pulley sits on the 5 mm / M5 propeller stub, which the CAD already models (Ø5 × 5 plain + M5 × 9, `C211_MSHAFT_R` 2.5). **The bore stays Ø5 / M5.** Measure the stub on receipt (BT-2).
- **Envelope:** a test cylinder up to Φ44 × 38.6 mm at the motor position hits nothing (motor, risers and pulley excluded). So the Φ41 listing would also fit, and the model is kept.
- **Mass:** stays 76.0 g, which is 78.6 g with the 250 mm leads trimmed to 60 mm (v20 cut L11).

**Positive pulley lock.** The hubless 16T pulley is threaded on the M5 stub, so it is its own nut. With the motor turning in the rotor's direction, the belt load turns the pulley backwards on the shaft, which unscrews a right-hand thread. The new torque path does not depend on the thread hand:
- The pulley's lower flange face is bonded to the bell hub face (Ø5.5-Ø10 annulus, about 55 mm² at a mean radius of 3.9 mm), and the M5 thread is set with Loctite 638 (9 mm engaged).
- At a working shear of 10 MPa, the face gives about 2.1 N·m and the thread about 3.2 N·m, so about 5 N·m together. The motor torque is 0.30 N·m central and 0.43 N·m at the high-power edge, so the margin is more than 10×.
- Removal needs heat (about 250 °C). No machining of the motor shaft or bell is needed. Add a witness mark across the pulley and bell, and check it at every inspection.

**Geometry change: none.** Only spec comments were added to the LISP. A rebuild gives 100 solids, 526.9 g and the same checks.

**Finding for report Section 8.** The reports call 41.4 A a 10 s rating. HobbyRC lists it as a 60 s peak. RMRC lists a different set (63.1 A for 5 s, 1520 W), which may be a later batch. The motor-current margins in Section 8 depend on which is right. Ask T-Motor or the seller for the datasheet. Until then keep the 10 s reading, which is the conservative one, and BT-11 as the gate.

## Checklist items 8-9: eccentric pre-set and stop range (27 Nov 2026)

**Where "12.0-12.9 mm" came from.** It was the trim range the 13 Nov design needed (`design_margin_study.md` §9.7, ±25 % compliance at the old loads). It was never a geometric limit of the stop. With the M3 × 10 screw, the screw tip could not come in past r 12.4 (window outer face 22.4 − 10), so the stop reached down to e 10.35. The 26 Nov load re-run needs a static pre-set of about 11.0-11.6 mm, and about 10.3 mm at +25 % compliance.

**Item 8: `C211_ECC_STATIC` 12.4 → 11.3** (the middle of 11.0-11.6).
- It is now marked "trimmed on the rig". It is a documentation value: the CAD pin sits at the loaded eccentricity `C211_ECC` 14.0, and no geometry reads the static value.
- **Drawing 06 note:** "Eccentric pre-set trimmed on the rig to e_eff 14.0-14.4 mm at 2495 rpm; expected static setting about 11.0-11.6 mm, range 10.0-16.0 mm."

**Item 9: set screw M3 × 10 → M3 × 12** (`C211_SS_L` 12.0; ISO 4029 A2, cup point).
- The tip can now reach r 10.4, so the slot end (e 10.0) is the limit. The full-nut range is e 8.35-16.0, limited to 10.0-16.0 by the slot.
- The lug, window, jam nut, thread engagement (2.4 mm, 4.8 threads, inner strip capacity 2.1 kN) and 1/8 turn = 0.06 mm are unchanged.
- The screw's back end reaches r 24.0-30.0. It passes 0.16 mm above the gear and pinion top, and stays 1.65 mm short of the gearmotor shaft (x 31.7) at e 16.

**AutoCAD checks:**
- The stop parts against every solid, with the pin and stop at e 10.0, 10.3, 11.0, 11.3, 11.6, 12.9, 14.0 and 15.9 mm (turntable at 0°, the pinion side): 0 interferences. The tip follows the pin at 0.05 mm everywhere.
- The stop parts against every solid at 8 turntable angles: 0. Rotor sweep (24 rotor angles at each of 8 turntable angles): 0.
- Static all-pairs: only the 4 crank-pin overlaps (item 12).
- `param-check` and `table-check` return nil. Pitch is unchanged.

**Mass:** set screw 0.41 → 0.50 g. Module **527.0 g** (+0.1 g), rotating 228.5 g.

**Still to do for items 8-9:**
- Sheet 06: the pre-set note above, the M3 × 12 screw, and the range 10.0-16.0.
- BOM: set screw size.
- The insert FE decks must be rebuilt at 11.0-11.6 mm and 10.3 mm (already planned in item 10's note).

## Checklist items 10-12: crank-pin retainer, real bushing, crank-pin hole (27 Nov 2026)

**Item 10: 684ZZ retainers.**
- Nothing held the crank-end 684ZZ axially on its pin. Each bearing sits at a different height on the equal 27.5 mm pins (z −25.5 / −30.5 / −35.5 / −40.5).
- **Fix:** two bonded 6061 collars per pin (`PinRetainer_Lo_j`, `PinRetainer_Up_j`; Ø4.04 / Ø5.6 × 1.0 mm, 0.033 g each, Loctite 638), one each side of the inner ring with 0.1 mm play.
  - They bear on the inner ring only (r ≤ 2.8), clear of the ZZ shields.
  - The same part is used on all four pins, 8 in all, 0.26 g.
- **Why collars rather than an e-clip:**
  - A DIN 6799-3.2 e-clip (OD 7.3) would rub the shields unless a washer were added.
  - Its groove above the bearing would sit in the loaded span of the pin.
  - A bonded collar needs no groove. Axial capacity is about 120 N each (12.6 mm² at 10 MPa), and the axial loads are only the small tilt components.
- **Balance:** the per-blade pitching mass (blade, spar, plug, crank, pin, retainers, stop rings) is **29.474 g on all four blades**.

**Item 11: real pivot bushing.**
- The CAD bushing (OD 11, flange 14 × 1) is not an igus part. The BOM's JFM-0810-07 is iglidur J and 7 mm long, and 7 mm fails the p·v check.
- **Chosen: igus XFM-0810-08** (iglidur X flange bearing; igus.eu lists it at 714.54 INR each, ready to ship in 24 h, read 27 Nov).
  - Bore 8, OD 10, length 8, flange Ø15 × 1. The FM-0810 series dimensions are confirmed by RS for GFM-0810-08 (bore 8 / OD 10 / width 8). The igus product page itself returned an error, so check the flange against the igus drawing on order.
- **CAD:** `C211_BUSH_RO` 5.5 → 5.0 and `C211_BUSH_FL` 7.0 → 7.5. The spider bores follow (Ø10.1). Length 8 is kept, greased, as before.
- The spar stop rings (OD 10, item 5) still bear on the flange and on the bushing end.
- p·v depends only on the bore and length, so it is unchanged.
- **Mass:** 8 bushings 5.19 → 3.93 g.

**Item 12: crank-pin hole (A07-006).** A Ø4 H7 hole is cut in each crank, modelled line-on-line. The four crank-pin-in-crank overlaps are gone. Cranks 14.01 → 13.38 g for 4.

**Result: static all-pairs = 0.** The model has no overlaps at all (20 at Step 0, then 4, now 0).

**Checks (AutoCAD):**
- All moving pairs at 12 rotor angles: 0.
- Collision sweep over 36 rotor angles: 0.
- **Retainer live control:** `PinRetainer_Lo_1` moved +0.2 mm hits `RodBrg684_1`, and `PinRetainer_Up_4` moved −0.2 mm hits `RodBrg684_4`. As built they touch nothing.
- `param-check` and `table-check` return nil. Pitch is +45.70° / −27.13°.

| Quantity | Before | After |
|---|---|---|
| Solids | 100 | 108 (+ 8 retainers) |
| MODULE_TOTAL | 527.0 g | **525.6 g** (−1.4 g) |
| ROTATING | 228.5 g | 227.2 g |

The expected build is about 535.4 g, giving **low-edge T/W 2.503** and central 2.777. That is back above 2.5 with no other change, even before the cradle allowance comes out of the estimate.

**Still to do for items 10-12:**
- Sheet 05: the retainer collars, the hole and its fit.
- Sheet 03: XFM-0810-08 and the Ø10.1 bore.
- BOM rows: bushing part number, retainers.

## Drawings and BOM for v21.3 (27 Nov 2026)

**Drawings.**
- **Generator:** `cad/v21_3/cyclorotor_v21_3_drawings.lsp`, a copy of the v21.1 generator. It sections the built solids and adds ActiveX dimensions.
- **Run:** `(c211d:all ".../cad/drawings/CycloDrone-M2_RevV21.3/")` with the model built at e 14 and turntable 0°, in a **plan view** (it plots the model-space window as seen).
- **Output** in `cad/drawings/CycloDrone-M2_RevV21.3/`: sheets 01-09 as PDF (A3) and PNG (150 dpi), plus `CycloDrone-M2_RevV21.3_drawings.dwg`.
- **What changed on the sheets:**
  - **Title blocks:** REV v21.3, 2026-11-27.
  - **01:** vehicle interface (6 × M3), 525.6 g, envelope 331.8 × 312.5 × 454.5, 2495 rpm governed.
  - **02:** spar stops.
  - **03:** igus XFM-0810-08 and the Ø10.1 bores.
  - **04:** axial-location rings, locating and floating bearings, and the rings in section E-E.
  - **05:** rod 2.0 mm, equal pins, pin retainers (in the rod section), and "bore-edge check: FE re-run pending" in place of the old Goodman 1.63 claim.
  - **06:** clamped pin (collar, M3 tail, DIN 562 nut, 0.6 N·m), pre-set 11.0-11.6 trimmed on the rig, M3 × 12 stop usable over e 10.0-16, and the gearmotor window and cradle with the gearmotor in section F-F.
  - **07:** hole list, lower-plate tab, strut spigot joints, M3 vehicle taps. The "FOS ≥ 2 at 252 N" strut-foot claim is removed.
  - **08:** separate lower lug ring, internal lip, locating and floating bearings.
  - **09:** 64-row parts list from the CAD.
- **Design point.** Sheets 01, 06 and 09 read the design point from `cad/v21_3/design_point_v21_3.json`: the v21.2 performance basis (14.58 / 13.14 N at 2485 rpm, governed 2495 ± 10) with the expected build of 535.4 g, giving T/W 2.776 / 2.502. `docs/research/design_point.json` (v21.1, 2480 rpm, 505.1 g) is left unchanged until the team picks the report basis.
- **Check:** every sheet was looked at after plotting. Notes were moved clear of the title blocks and views. The A-A label overlap on sheet 01 is unchanged from v21.1.

**BOM.**
- **Generator:** `cad/v21_3/checks/make_bom_v21_3.py` writes `docs/research/BOM_v21_3.csv`. The v21.1 BOM is unchanged.
- **New column:** `mass_v21_3_cad_g`. Its rows sum to **525.63 g**, matching the CAD's 525.6 g.
- **Updated rows:** bushing, crank pin, rod, eccentric pin, set screw, pulley, spigot, collar, cartridge, struts, feet, plates, pad, pinion, gearmotor, crank.
- **New rows:** cradle, lower lug, 2 axial rings, pin nut, 8 spar stops, 8 pin retainers, 3 standoff plugs, fasteners. Also two v21.2 parts that were missing from the v21.1 BOM: the stepped bearing spacer (6.36 g) and the panel film adhesive (7.2 g).
- **Cost:** the prototype sums to **Rs 90,347** (v21.1: Rs 85,239) and the batch-of-5 module to Rs 52,646 (v21.1: Rs 47,538).
  - The +Rs 5,108 is the real igus X bushings: 8 × Rs 714.54 = Rs 5,716, against Rs 608 before (igus.eu, 27 Nov).
  - **11 lines are still "to quote"** and are left out of the total, which says so. No prices were invented.

**Item 1 check against Pololu drawing 0J949** ("Micro Metal Gearmotors with 12 CPR Encoder, Back Connector", 03 Apr 2024; the PDF is in the project root, not committed):
- **Shaft:** Ø3 D, 10.0 mm out from the gearbox face, with a Ø4.0 × 0.7 boss at the face. The pinion hub starts 1.5 mm above the face, so it clears the boss, and the shaft reaches the pinion top.
- **Gearbox:** 12.0 × 10.0 section, L 9 for every ratio except 1000:1, OL max 32.5. This matches the window and sleeve.
- **Encoder end:** 13.6 × 13, wider than the gearbox, but it stays below the plate.
- **Face holes:** 2 × M1.6 tapped at ±4.5 mm from the shaft. They are an option for positive axial retention: a 0.5 mm strap across the face, under the 1.5 mm hub gap, with M1.6 heads. Today retention is by bonding the gearbox in the sleeve, which is how Pololu's brackets clamp the gearbox.

## Two-plane balance check (27 Nov 2026, checklist "After the CAD")

**Method.** `cad/v21_3/checks/balance_v21_3.py`, with its output in `balance_v21_3.json`.
- At 24 rotor angles, AutoCAD gives the mass, from volume × density, and the centroid of every moving solid. The model is at e 14 and turntable 0°.
- The once-per-revolution (1P) harmonic is the unbalance that turns with the shaft.
- It is resolved into the two spider mid-planes (z −3.5 and 261.5), and compared with ISO 21940-11 **G6.3 at 2505 rpm** (e_per 24.0 µm). That gives 5.46 g·mm for the 227.2 g rotor, or 2.73 g·mm per plane.
- The mean part is a centre-of-mass offset fixed in the frame (the pitch pattern and the eccentric). It does not rotate, so it does not excite 1P.

| 1P unbalance | Value | Allowance |
|---|---|---|
| Static, whole rotor | **0** (4-fold symmetric with the equal pins) | 5.46 g·mm |
| Couple, rotor-fixed parts | 0.39 g·mm per plane (retainers at four heights) | 2.73 g·mm per plane |
| Couple, rod stack (rods and eye bearings at four heights, 90° apart) | **14.6 g·mm per plane** | 2.73 g·mm per plane |
| Total | 14.96 g·mm per plane | 2.73 g·mm per plane |

**Conclusions:**
- **The 2.02 g of balance masses for the unequal v21.2 pins are not needed.** The 534.0 g expected build already assumed dropping them, and this confirms it.
- **A design couple remains from the rod stack.** It needs about **0.14 g per spider plane at r 110** (0.27 g in total). It is booked as **+0.3 g** in `design_point_v21_3.json`: expected build 535.7 g, T/W 2.775 / 2.501. Sheets 01 and 09 were re-plotted with these values.
- **Option to halve it:** give opposite blades rod layers 5 mm apart (layer order 0 / 10 / 5 / 15 instead of 0 / 5 / 10 / 15). That changes the crank-pin bearing heights, so it is next-phase work.
- **The assembled rotor is still shop-balanced to G6.3** (BT-5). Blade matching to ±0.02 g at r 110 alone gives up to 2.2 g·mm per blade.

## Checklist item 17: crank-spar cross-pin (28 Nov 2026)

**Problem.** The FE bond check on `openfoam-fea-v21_3` (`tools/fea/rerun_2026_11_26/RESULTS_v21_3.md` §3) gives the bond alone **0.56 / 0.50** on the 5 MPa allowable, and 0.84 / 0.77 with the boss + 10 mm hub. The Ø1.5 cross-pin of the assembly plan was in neither the CAD nor the FE model, so it could not be credited.

**Fix (parameters `C211_XPIN_R 0.75`, `C211_XPIN_L 10.0`; helper `c211:hcyl`; parts `CrossPin_1..4`):**
- Hardened steel dowel, ISO 8734, Ø1.5 × 10 (m6), drilled and fitted after the bond cures (manufacturing plan, assembly step 2).
- Radial through the crank ring and both spar walls, square to the crank arm, at crank mid-thickness (z −17.25; crank z −19.5 to −15.0).
- Length = crank width (10 mm), so both ends are flush with the ring and stay inside the crank's own swept envelope. No new part can meet it.
- Holes cut line-on-line in `Crank_1..4` and `Spar_1..4`.

**AutoCAD checks (rebuilt from the script, 112 solids):**
- Cross-pins against every solid, static: 0.
- Liveness: a Ø1.6 copy of `CrossPin_1` hits only `Spar_1`, `Crank_1` and `CrossPin_1`, so the pin sits in the joint and the check is live.
- Collision sweep `(c211:check 10)`, with `CrossPin_*` added to the moving-pair list: 0.
- `(c211:stop-check)`, `(c211:param-check)` and `(c211:table-check)`: nil.
- STEP: 115 solid bodies (111 before, + 4 pins).

| Quantity | Before | After |
|---|---|---|
| Solids | 108 | 112 (+ 4 cross-pins) |
| CrossPin (4) | — | 0.55 g |
| Crank (4) | 13.38 g | 13.34 g (holes) |
| Spar (4) | 32.26 g | 32.24 g (holes) |
| MODULE_TOTAL | 525.6 g | **526.1 g** (+0.5 g) |
| ROTATING | 227.2 g | 227.7 g |

**Still to do for item 17:**
- Atharv re-runs the crank-spar bond FE with the pin (pin shear, bearing on the 0.8 mm CFRP spar wall and on the 0.95 mm crank ring wall). Until then the pin is in the CAD but **not credited**.
- Drawing sheet 05 (crank) needs the Ø1.5 H7 cross hole added at the next re-plot.

## Checklist item 17b: spar runs 3 mm past the crank (29 Nov 2026)

**Problem.** Atharv's hand check of the cross-pin joint (`openfoam-fea-v21_3`, eefc740) gives shear-out of the spar wall at the spar end **1.1–1.6** against the 1.5 target. The spar ended flush with the crank's lower face (z −19.5), so the material beyond the pin hole was only the 2.25 mm from the pin axis (z −17.25) to that face.

**Fix (parameter `C211_SPAR_EXT 3.0`):** the spar ring starts 3 mm below the crank face, at z −22.5, and keeps its upper end. Spar material beyond the pin axis goes from 2.25 mm to 5.25 mm. Nothing else changes.

**AutoCAD checks (rebuilt from the script, 112 solids):**
- Clearance of the extension checked earlier with a 3 mm test ring over the full revolution: 0 hits with anything outside the spar–crank–pin joint.
- Spar and cross-pins against every solid, static: 0.
- Collision sweep `(c211:check 10)`: 0.
- `(c211:stop-check)`, `(c211:param-check)` and `(c211:table-check)`: nil.
- STEP: 115 solid bodies (unchanged).

| Quantity | Before (item 17) | After |
|---|---|---|
| Spar (4) | 32.24 g | 32.57 g |
| MODULE_TOTAL | 526.1 g | **526.5 g** (+0.33 g) |
| ROTATING | 227.7 g | 228.0 g |

**Still to do:** Atharv's cross-pin FE uses the extended spar (5.25 mm end distance from the pin axis). Drawing sheet 05/spar detail shows the 3 mm extension at the next re-plot.

## Checklist item 18: R0.5 internal radius on the turntable insert (29 Nov 2026)

**Source.** Insert FE (`openfoam-fea-v21_3`, `tools/fea/rerun_2026_11_26/RESULTS_v21_3.md`, insert row and §3): the insert meets 1.5 at 2.32 / 2.07 on the edge-refined mesh, read 0.5 mm from the unfilleted edge where the boss stands on the disc. The factor rises with each refinement, so it is a lower estimate. The FE asks drawing 06 for an internal radius (R0.5) at the boss base and at the web-to-disc junctions.

**Change.** Drawing 06 only: a note ("Internal radius R0.5 at the boss base (boss to disc top) and at the web-to-disc junctions") and an R0.5 callout with a leader at the boss-base edge in section F-F. Not modelled in the solid: a 0.5 mm concave radius adds about 0.01 g and only fills internal corners, so masses, clearances and the STEP are unchanged. The FE value (2.07, lower estimate on the sharp edge) stands and is conservative for the radiused part.

## Checklist item 19: 12 mm crank ring for the cross-pin (29 Nov 2026)

**Source.** Bearing-load FE of the pin-loaded hole after a bond failure (`openfoam-fea-v21_3`, crank_v213_bear_L1 and crank_v213w12_bear_L1): with the 10 mm ring (0.95 mm wall beside the Ø1.5 hole) the fatigue factor is 1.50 / 1.56 at the project read-out, exactly at the 1.5 target with no fretting allowance. With a 12 mm ring (1.95 mm wall) it is **3.29 / 3.42** (statics from the 12 mm crank mass).

**Change (parameters `C211_CRANK_W` 10 → 12, `C211_XPIN_L` 10 → 12).** The crank link is 12 mm wide; the cross-pin becomes ISO 8734 Ø1.5 × 12 m6, still flush with the ring. Nothing else moves.

**AutoCAD checks (rebuilt from the script, 112 solids):**
- Crank, cross-pin and spar against every solid, static: 0.
- Collision sweep `(c211:check 10)`: 0 (pre-checked also at 14 mm: 0, so 12 mm has at least 1 mm a side).
- `(c211:stop-check)`, `(c211:param-check)`, `(c211:table-check)`: nil.
- STEP: 115 solid bodies.

| Quantity | Before (item 18) | After |
|---|---|---|
| Crank (4) | 13.34 g | 17.57 g |
| CrossPin (4) | 0.55 g | 0.67 g |
| MODULE_TOTAL | 526.5 g | **530.8 g** |
| ROTATING | 228.0 g | 232.4 g |
| Expected build | 536.5 g | **540.9 g** |
| T/W (14.84 / 13.83 N) | 2.820 / 2.628 | **2.797 / 2.607** |

Drawings 05 and 09 re-plotted (crank 12 × 4.5, pin 1.5 × 12, bore-edge note), BOM and assembly plan updated.
