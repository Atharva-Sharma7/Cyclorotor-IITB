# CAD v21.3 inputs for the structural re-runs (26 Nov 2026)

Source: the session that built `cad/v21_3` (script `cad/v21_3/checks/build_v21_3.py`, checks `verify_v21_3.py` ALL PASS, notes `cad/v21_3/CHANGES.md`). Values are from the v21.3 STEP/CSV unless marked. v21.3 is derived by script from v21.2 and has not been built in AutoCAD.

## Crank pins (4, equal)
- Ø4 × 27.5 mm, z −42.5 to −15.0, on the v21.2 axes.
- 2.7128 g each, centre of gravity at z −28.75.
- Bearing: each pin spans the full 4 mm width of its 684ZZ. The audit's "2.5 of 4 mm" referred to this bearing, not to the crank.
- Crank: the pin passes through the full 4.5 mm crank thickness (z −19.5 to −15.0); unchanged from v21.2.
- Fit, as drawn on sheet 05: Ø4 H7 bore, hardened dowel m6/p6, Loctite 648.
- Retainer: not chosen (e-clip or bonded collar, the same on all four), not modelled, mass not booked.

## Rods (4)
- 6 × 2.0 mm quasi-isotropic CFRP strip. The top face is unchanged (z −23.5 / −28.5 / −33.5 / −38.5 for layers 1-4); the strip grows 0.5 mm downward outside the eyes. Eye bosses and bearings are unchanged. `C211_TT_GAP` is 5.5, so the turntable underside stays at z −50.0.
- 2.6380 g each (10.55 g for 4).
- Centre of gravity on the rod axis, 54.756 mm from the crank-pin centre (rod length 115.08 mm), 1.218 mm below the strip top face.
- Izz about the centre of gravity: 4090 g·mm² (CFRP 1550 kg/m³; rod bearings not included).
- Rod length stays 115.08 mm in v21.3. A 113.5 mm rod is being checked by CFD (`cyclo2d_og_rod1135`); if it is adopted, only `C211_ROD` and the linkage load set change.

## Blades and pitching masses
- Per-blade pitching mass, rod excluded (old value − old pin + new pin; same basis as the old 27.76 / 28.25 / 28.75 / 29.24 g): **29.388 / 29.384 / 29.391 / 29.388 g**. The blades are now equal within 0.01 g in CAD.
- The CAD blade solid is still 14.50 g (CSV 58.01 g for 4). The expected build uses **16.13 g** per blade, from the audit lay-up ledger (`audit_2026-11-22/evidence/auditors/07`), not from CAD.
- **Primary case: 16.13 g** (the expected-build basis behind the 534 g T/W mass; heavier, so conservative for loads and lower for frequencies). Give 14.50 g as a sensitivity where it is cheap, and state how the CG and inertia of the 16.13 g blade are set.

## Pivot bushings (8)
- iglidur X, 1440 kg/m³ (igus data sheet), 5.18 g for 8.
- Size unchanged: ID 8, OD 11, flange 14 × 1, L 8.
- The real part number is open: BOM JFM-0810-07 reads as OD 10 × L 7 in igus naming. If L becomes 7 mm, p·v scales by 8/7.

## Crank (4)
- Unchanged: 14.01 g for 4.
- The Ø4 hole is not cut in the CAD solid (audit A07-006). Take the hole and the edge, chamfer and fillet radii from the sheet 05 notes.

## Eccentric-pin clamp and insert seat
- Unchanged in v21.3. A07-011 (the drawn nut does not fit) is still open. Model the pin bearing on the slotted Ø4 × 7 seat, with the clamp as a positional restraint, and state that assumption.

## Unchanged parts and totals
- `verify_v21_3.py`: the other 76 solids match v21.2 in volume and bounding box, including the turntable stack (ttz −50.0), the rotor cage and the frame.
- CAD module 524.24 g, rotating 228.41 g; expected build about 534.1 g.
- The 2.02 g balance masses are only in the expected-build ledger, not in the CAD. Dropping them needs a balance check; the equal pitching masses support it but are not a balance check.

## Tools
- *(26 Nov)* CalculiX is not installed on this laptop (no `ccx` in WSL or on C:). The install needs the user's approval. Until then, prepare decks and run the Python parts only, and do not install anything.
- **27 Nov update:** the install was approved in `TASKS_OPENFOAM_FRIEND.md`. CalculiX 2.21 (Ubuntu package) is in `~/opt/calculix` in WSL.
  - CAD v21.3 as built in AutoCAD on 27 Nov changes the eccentric-pin inputs above (checklist item 3): ttz −51.5, boss 4 mm, a clamped pin with collar, nut and channel, and pre-set 11.0-11.6 mm. Those are in `crank_pin_insert/build_insert_v213.py`.
  - The crank inputs above still hold (the Ø4 hole of item 12 was already modelled).
  - Results: `RESULTS_v21_3.md`.
- A CFD run uses 6 of the 12 threads: set `OMP_NUM_THREADS=2` and `OPENBLAS_NUM_THREADS=2` for heavy numpy work.
