# Report text for CAD v21.3 (27 Nov 2026)

Drop-in text for the final Stage 2 report, built on the audited OpenFOAM report of 25 Nov and updated to CAD v21.3. Each block names the section it replaces or extends, and every number names its source file in branch `cad-v21_3`. Structural rows that wait for the CalculiX runs are marked, and are filled in when the OpenFOAM friend pushes the results.

---

## Section 1: summary values (Table 1.1 and the text)

- **Module mass:** 525.6 g from the CAD solids and catalogue parts (`cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv`); **535.7 g expected build**, with the estimated build items and 0.3 g of balance correction (`cad/v21_3/design_point_v21_3.json`).
- **Thrust at 2485 rpm**, the lowest governed speed: 14.58 N central, band 13.14-16.11 N (2D CFD × 3D factor).
- **T/W:** **2.775 central, 2.501 at the low edge.**
- **Envelope:** 331.8 × 312.5 × 454.5 mm (CAD bounding box; drawing 01).
- **Build-ready evidence:**
  - 108 CAD solids, with 0 static overlaps and 0 collisions over 8 turntable angles × 24 rotor angles, and over 36 rotor angles after the last change (`cad/v21_3/CHANGES.md`);
  - nine dimensioned drawing sheets (`cad/drawings/CycloDrone-M2_RevV21.3/`);
  - a costed BOM: Rs 90,347 for the prototype, with 11 new lines still to quote (`docs/research/BOM_v21_3.csv`).

## Section 6: actuator sizing and control feasibility (replaces the actuator paragraph)

> **Actuator torque.**
> - The turntable carries the 4P torque of the four rods: −0.304 ± 0.303 N·m with pivot friction (μ 0.09) and −0.157 ± 0.297 N·m without it, at 2505 rpm (26 Nov load set, `tools/fea/rerun_2026_11_26/loads/LOADS.md`).
> - At 167 Hz the ripple is far above the actuator's bandwidth. The gearmotor's reflected inertia limits the resulting turntable motion to 0.0005-0.0027°. So the motor current follows the mean load, while the gear teeth carry the peak.
> - **Mean demand:** 0.80 kg·cm with friction (0.42 without), against Pololu's maximum-efficiency torque of 1.0 kg·cm. That is **1.24×** (2.41× without friction).
> - **Peak demand:** 1.61 kg·cm, against the gearbox's 2.5 kg·cm instantaneous limit, so **1.56×**. Pololu's (theoretical) stall torque is 5.0 kg·cm, so 3.1× the peak.
> - So the gearmotor works inside every Pololu limit: the mean below the maximum-efficiency torque, and the peak below the gearbox limit.
>
> **Response** (time simulation, `tools/cyclo/steering_sim.py`, `docs/research/steering_sim/`).
> - **Model:** the gearmotor fitted to Pololu's stall and no-load data (it reproduces the maximum-efficiency point: 0.42 A and 68 rpm); 1 kHz PD position control on the 12-count encoder; the 4P load above.
> - **90° step against the load reaches 90 % in 0.87 s at 6 V**, which meets the 1.0 s target. With the load, 0.66 s. At 5 V it takes 1.11 s, so the DRV8838 runs from a regulated 6.0 V supply.
> - Holding current is 0.08-0.21 A, half the maximum-efficiency current or less. The final error is at most 0.2°, inside the ±1.14° direction budget.
>
> **Backlash.** With pivot friction the gear stays on one flank. Without it, the load torque changes sign four times per rotor turn, which would rattle the gears. A light anti-backlash bias (a torsion spring of about 0.15-0.2 N·m on the turntable) prevents it.
>
> **Speed governor.**
> - **Model:** PI control on ESC telemetry, rotor inertia 1.76 × 10⁻³ kg·m² from the CAD solids.
> - It holds **2495 rpm within 2.5-4.7 rpm** for ±10 % rotor-torque steps, inside the ±10 rpm band.
> - The throttle stays below 100 % at the central point for any motor + ESC + wiring resistance up to 0.17 Ω, even late in the pack (21.0 V).

## Section 8: powertrain, checked against the makers' ratings

Each drive part is checked against its manufacturer's rating, at the central power (411 W at 2495 rpm) and at the high-power edge of the prediction band (586 W, the most pessimistic CFD and 3D-factor combination).

| Part | Maker rating | Central | High-power edge | Within the rating? |
|---|---|---|---|---|
| Motor T-Motor V2812 KV925 | 41.4 A peak (read as 10 s; one retailer lists 60 s) | 30.3 A (73 %) | 42.8 A (103 %) | Central: yes. High edge: at the peak rating |
| ESC iFlight BLITZ E55 | 55 A continuous | 55 % | 78 % | Yes |
| Belt Gates 2MGT 12 mm | 0.500 N·m at the motor pulley | factor 1.66 | factor 1.16 | Yes |
| Battery 6S at 21.0 V (end of pack) | throttle ≤ 100 % | 78-95 % | 81-105 % | Yes, except the high edge with a high-resistance ESC and wiring (0.17 Ω) |
| Gearmotor Pololu #5200 | 1.0 kg·cm max-efficiency, 2.5 kg·cm gearbox | mean 0.80 | peak 1.61 | Yes |

- Only the motor at the pessimistic edge of the band reaches its peak rating. At the central prediction it runs at 73 %.
- The fixed-time-step CFD grid study narrows the power band, which decides where that edge falls.
- If T-Motor confirms the 41.4 A figure is a 60 s rating, the high edge is a 60 s peak, not a 10 s one.

- **Throttle against resistance** (`docs/research/steering_sim/README.md`): at 21.0 V the central point needs 78 / 85 / 95 % throttle for 0.05 / 0.10 / 0.17 Ω, and the high-power edge needs 81 / 91 / 105 %.
- **Motor data check:** one retailer lists the V2812 925KV's 41.4 A peak as a 60 s rating, not 10 s. The table keeps the 10 s reading, which is the conservative one, until T-Motor's datasheet confirms it (`cad/v21_3/CHANGES.md` item 7).
- **Motor pulley:** the 16T pulley sits on the 5 mm / M5 propeller stub. It is bonded to the bell face, with Loctite 638 on the face and the thread, giving about 5 N·m of capacity against 0.43 N·m at the high-power edge. This torque path does not depend on the thread hand.

## Section 7: structural table changes that come from the CAD

| Part | Text |
|---|---|
| Pivot bushings | igus XFM-0810-08 (iglidur X, 8 × 10 × 8, flange 15 × 1), greased; p·v unchanged by the change of OD |
| Eccentric pin and insert | Clamped pin: a 7 × 1.5 collar and an M3 tail into a captive DIN 562 nut, so the clamp carries the moment rather than line contact in the slot. Hand estimates: slip 3.4×, separation moment 2.0×, aluminium under the nut 1.9× on yield. FE: [CalculiX result] |
| Struts | Bonded onto 6 mm aluminium spigots: bond shear 5.3 MPa at 252 N against an 8 MPa allowable (1.5×). FE: [CalculiX result] |
| Crank, crank pin, bond, boss and hub | FE: [CalculiX result]. Items 13-14 drawn only if FE confirms them |
| Rotor balance | Two-plane check from the CAD (`cad/v21_3/checks/balance_v21_3.py`): static 1P unbalance 0 (4-fold symmetric); the rod-stack couple is 14.96 g·mm per spider plane against the G6.3 allowance of 2.73 at 2505 rpm, so 0.14 g per plane at r 110 is booked. The 2.02 g of unequal-pin balance masses are not needed |

## Section 9: DFMA, design changes from the CAD review (new table)

| Finding (22 Nov audit, 26 Nov checks) | Change in CAD v21.3 | Mass |
|---|---|---|
| Gearmotor bolted to nothing; 10 mm shaft 7.6 mm short of the pinion | Lower-plate tab with a window; gearbox face flush with the plate top; bonded PA-CF cradle with backlash slots; pinion hub (Pololu drawing 0J949) | +2.8 g |
| One-piece cartridge could not be fitted (lugs above and below the plate) | Lower pad lug made a separate bonded and bolted 6061 ring; fit checked by AutoCAD intersection | +0.9 g |
| M4 clamp nut did not fit anywhere; plain dowel | Clamped turned pin with a captive square nut; boss 4 mm; lower stack 1.5 mm lower | +0.6 g |
| Rotor axially located only by retaining compound | Inner-ring stack trapped between the spider and the pulley by two thin rings; upper 61804 locating (lips), lower floating | +2.5 g |
| Spars could slide 5.5 mm (rod tilt 1.7°) | 8 bonded stop rings; end play 0.2 mm | +0.8 g |
| No mounting holes or vehicle interface; 20 overlapping joints | 6 × M3 vehicle points at the standoff ends; all plate holes; strut spigot joints | −0.2 g |
| Pre-set 12.4 too large; stop could not reach it | Pre-set 11.0-11.6 trimmed on the rig; M3 × 12 stop reaches e 10.0 | +0.1 g |
| No retainer on the crank-pin bearings; bushing not a real part; no crank hole | Bonded pin collars; igus XFM-0810-08; Ø4 H7 hole | −1.4 g |
| Mass growth | Five cuts outside the stiffness chain (cradle, tab, spigot bore, pulley hub, collar tabs) | −4.7 g |

Net: CAD 524.2 → **525.6 g** (+1.4 g) for a model that can be assembled, with every interface drawn.

## Section 10: package table

| Item | Status |
|---|---|
| Final CAD assembly | **Yes:** `cad/v21_3/cyclorotor_v21_3.stp` / `.dwg` / `.lsp`, 108 solids, 0 overlaps, 0 collisions |
| Dimensioned drawings | **Yes:** 9 sheets, `cad/drawings/CycloDrone-M2_RevV21.3/` |
| Bill of materials | **Yes:** `docs/research/BOM_v21_3.csv` (11 lines to quote, listed) |
| Kinematic and control model | **Yes:** `tools/cyclo/vectoring.py`, `tools/cyclo/steering_sim.py` |
| Structural files | Partly, until the CalculiX runs are pushed |
