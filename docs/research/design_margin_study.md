# Design-Margin Study: Moving Every Value Away from the Official Limits

Date: 2026-11-13 (revision 2: design point chosen on the simulated geometry).
- Code: `tools/cyclo/margin_study.py`. Run `python tools/cyclo/margin_study.py` (about 2 min, one core).
- Data: `docs/research/figures/summary/margin_study.json`.
- Figure: `docs/research/figures/summary/s5_design_margins.png` (today vs the recommended point, every check).
- Design point for the report: `docs/research/design_point.json` (§8).

> **Status (13 Nov, revision 7: as-built CAD v21.1 rev 6, rated 2480 ± 25 rpm). §9 "CAD v21.1 final spec" supersedes §0, §4–§6 and §8; §9.8 supersedes the 2490 rpm values in §9.3–§9.7 where they differ.**
> - **Final point:** rated **2480 rpm** (governor ceiling, band ± 25 rpm; §9.8); 20 × 17.5 CFRP shaft on SKF 61804-2RS1 (span 70); drive C (V2812 + E55, 16T/88T 5.5 : 1, 12 mm Gates 2MGT belt); e_eff 14; all five mass levers; static pre-set 12.4 mm.
> - **As built (CAD v21.1 rev 6, with the eccentric-pin stop and the four spar root plugs, CSV 11:36): 505.1 g**, 83 solids, rotating 216.4 g (spec 501.4 g; §9.6). The plug's axial position is still being confirmed between CAD and drivetrain-select (≤ 0.2 g). Thrust 14.55 N central, 13.09 N at the low edge at 2480 rpm (offset–speed coupling included). **T/W 2.937 central, 2.642 at the low edge** (+0.6 % over the 2.625 floor, about 3.3 g of mass; 2.646 if the slot is trimmed to e_eff ≥ 14.0 mm). T/W = 13.09 / (0.5051 × 9.80665) = 2.64266 → 2.642.
> - `design_point.json` is **final** on the as-built mass (`optimise_v21_1.py --final --as-built`).
> - Campbell, as built (rotating 216.4 g with the spar plugs, §9.8): **10.2 %** (2P vs the 92.0 Hz forward whirl at 7.5 N/µm) / 11.4 % (frame 4P) over **2480 ± 25 rpm** (top 2505). 2490 ± 25 rpm would give 9.8 %. Fold at +25 % compliance **2980 rpm** (+9.2 % over 1.1 × 2480).
> - **No open structural items.** The upper-spider boss is closed by the refined sub-model (FOS 2.6 worst case). One drive item misses its target: central motor current 62.1 % against the 60 % proxy (−3.5 %). The low-edge T/W misses the 2.75 study target (2.685) but holds the official floor (§9.5).
> - Coupled thrust curve (§9.7): 10 N is reached at 2089 rpm (central) and 2191 rpm (low edge); the fixed-e estimate was 2054 / 2166 rpm. Vectoring actuator: margin 1.6 × on Pololu's maximum-efficiency torque, so the drop-in **380:1 (#5200)** is recommended (2.1 ×).
> - Strut length confirmed in the model at 161.1 mm, so the strut Euler SF stays 2.25 (§9.6).
> - §0–§8 below are the screening-anchor study (revision 2), kept for the record.

Tags: [CALC] this study; [CFD] screening 2D CFD; [FEA] v20 FEA (`FEA_template_tables.md`, `figures/fea_template/final_summary.json`); [LOM-1] converged low-order model; [M] maker data; [HYP] assumption.

**Margin targets** (from the user):
| Quantity | Target |
|---|---|
| Thrust | ≥ 12.5 N |
| T/W | ≥ 2.75 (2.8+ preferred) |
| Motor current | ≤ 80 % of the continuous rating |
| Actuator margin | ≥ 2× |
| FOS, composites | ≥ 2 |
| FOS, metals | ≥ 1.5 |
| Campbell margins | ≥ 10 % |
| Eccentric fold speed | ≥ 10 % above rated |

## 0. Answer in brief
**Recommended design point S: on the simulated geometry (rods 115.08 mm, e_eff = 14 mm, the CAD-exact schedule used in every CFD run), with rpm as the thrust lever.**

| Parameter | Value |
|---|---|
| Rated speed | **2400 rpm** |
| rpm limit | **2420 rpm** (§6) |
| Static slot pre-set | ≈ 12.0 mm |
| Shaft | **15 × 11.5** CFRP |
| Crank | **10 × 4.5** 7075 |
| Mass cuts | **M1** (standoffs 6 × 5) and **M3** (spar 8 × 6.4) |
| Module mass | **473.0 g** (read from the CAD CSV, §4) |
| Thrust | **13.28 N** best estimate, **13.00 N** at the low end of the literature band |
| T/W | **2.86** best estimate, **2.80** at the low end |

What it achieves:
- Thrust, T/W, fold speed (including +25 % compliance), Campbell, bearings, belt, actuator, and every composite and metal FOS on the representative stress meet the targets.
- **Two items need action outside this study (the same as for any option):**
  1. **ESC:** 24.1 A on the 45 A Tekko32 is 54 %. **Fit an ESC rated ≥ 55 A continuous.**
     - The motor current (24.1 A) is within the 0.6 × 10-s proxy (+2.8 %).
     - **The V2812 continuous rating is not published, so "≤ 80 % of continuous" needs BT-11 to show ≥ 30.2 A continuous**, or a motor that publishes it.
  2. **Lower-spider boss single-node peak:** FOS 1.04, about the same as today (1.09). The p99 value passes (2.11). The FEA owner treats the peak as a half-hole node-load artefact; the boss coupon test closes it.

**Why not the rod change (R2 of revision 1):** shortening the rods to 114.1 mm moves the pitch bias by 2.6°. **No CFD run represents that schedule.** Every run uses rods 115.08 at e = 14, or the E15/E16 variants with their own rods. Option S reaches the same margins without leaving the simulated geometry, so R2 is **not adopted**; it is kept in §3 as a possible future gain.

**Why not the e = 15 slot:**
- The E15 CFD case used rods 114.65 mm, so it does not represent e = 15 on the 115.08 mm rods either.
- LOM-1 gives only +0.6 to +1.0 % thrust for e = 15 on the 115.08 rods, for +15 % pin force.

## 1. What today's design misses (CAD v20, 2290 rpm, 474.7 g)
| Check | Today | Target | Margin |
|---|---|---|---|
| Thrust, best estimate / low end | 12.1 / 11.8 N | ≥ 12.5 N | −3 % / −5 % |
| T/W, best estimate / low end | 2.60 / 2.54 | ≥ 2.75 | −6 % / −8 % |
| Fold speed with +25 % compliance | 2367 rpm | ≥ 2519 rpm | −6 % |
| Shaft at peak load, vs the 150 MPa screen | FOS 1.70 | ≥ 2 | −15 % |
| Lower-spider boss, single-node peak | FOS 1.09 | ≥ 2 | −46 % |
| ESC at 50 % of 45 A | 22.1 A | ≤ 22.5 A | +2 % (only just) |

## 2. Thrust and power model (how the numbers are made)
**Thrust:** T = 8.40 N × k_T × (n/1880)².
- 8.40 N is the 2D screening CFD for B0 at 1880 rpm, on the simulated geometry [CFD].
- **Best estimate:** k_T 0.97.
- **Low end of the literature band:** k_T 0.95; high end 0.99.
- **Conservative band:** k_T 0.80–1.00. At S this gives 10.95–13.68 N, still above the official 10 N.

**Cross-check with the production CFD in progress:**
- Screening scaled to 2284 rpm gives 12.40 N 2D.
- The production run (wall-resolved, rods 115.08, e 14) read **11.9 N 2D at revolution 5, still rising ≈ 6 %/rev** (`cfd-production-status.md`, 18:10). The two agree within 4 %.
- **Extrapolation from 2284 to 2400 rpm (+5 %) uses T ∝ n², which the screening runs follow on the same geometry.**
- Re-run this study when the final number lands; only the anchor changes (§8).

**Power:** P = 223 W × (n/2290)³ (screening CFD shaft power, including the 2D→3D factor and 10 % tare). Band 202–364 W scaled the same way. **No schedule change, so no LOM-1 power correction is needed.**

**Loads:**
- Pin force (mean 31.6 / peak 45.5 / design 60 N at 2290 rpm [FEA]) and blade/spar centrifugal load scale with rpm².
- Stresses are the FEA v20 values scaled linearly with their load.
- Crank Goodman FOS scales with arm thickness (in-plane bending, section t·w²/6).

**Fold speed:** e − e_set = c · F(e) · (n/2290)², with the FEA F(e) curve.
- This reproduces the FEA's 2640 / 2360 rpm within 1 % [CALC].
- Shaft compliance scales with 1/I (shaft bending is 0.076 of the 0.084 mm/N total).

## 3. Levers compared
| Lever | Thrust | Power | Loads | On the simulated geometry? | Verdict |
|---|---|---|---|---|---|
| **rpm** (S: 2290 → 2400) | +9.8 % (∝ n²) | +15 % (∝ n³) | +9.8 % | **yes** | **Adopted.** Overloads the crank, shaft and fold robustness unless they are reinforced (§4) |
| rpm only, nothing else changed (A: 2380) | +8 % | +12 % | +8 % | yes | Crank Goodman 1.48, upper spider p99 1.96, shaft 1.57 / 1.91, fold +25 % −8 %: **fails** |
| Slot e 14 → 15, rods 115.08 | +0.6 / +1.0 % (LOM-1) | +11 / +9 % | pin +15 % | **no** (E15 CFD used rods 114.65) | Rejected |
| Rods 115.08 → 114.1 (R2 of rev. 1) | +7.9 / +11.4 % (LOM-1) | +3–4 % (LOM-1); ≈ +10 % after the CFD correction | pin −5.5 % | **no** | Not adopted. A future gain, if one CFD case at L = 114.1 confirms it |

## 4. Changes in S and the mass lever
All masses come from the newest `cad/cyclorotor_v<N>_mass_breakdown.csv` (now v20, 474.7 g, 2026-11-12 23:38). The script checks which changes the CSV already contains and applies only the missing ones (CSV row mass × area or thickness ratio).
| Change | Mass | Why | Status |
|---|---|---|---|
| **M1** standoffs 6 × 4 → 6 × 5 | **−11.46 g** (CSV rows × area ratio; the BOM quotes −11.3) | T/W. Frame model: no change in compliance or modes (`FEA_template_tables.md` v20) | Being applied in v20 (LISP bore 2.5 mm); **the CSV is not re-exported yet**, so the script applies it |
| **M3** spar 8 × 6 → 8 × 6.4 | **−6.93 g** | T/W. Spar FOS 2.24 at 2400 rpm (≥ 2). Lowers the blade+spar centrifugal load 7 %, which keeps both spider bosses' p99 ≥ 2 at 2400 rpm | Custom roll-wrapped tube; crank joint bonded and pinned |
| **Shaft** 15 × 13 → **15 × 11.5** | **+15.17 g** | Shaft FOS at peak load 2.33 (≥ 2) and fold speed with +25 % compliance 2669 rpm (≥ 1.1 × 2400 = 2640). 15 × 12 is not enough at 2400 rpm (fold +25 % 2591 rpm) | Bearing seats unchanged (15 mm OD); bending stiffness +50 % |
| **Crank** 10 × 4 → **10 × 4.5** | **+1.56 g** | Crank Goodman 1.48 → 1.64 (≥ 1.5) at 2400 rpm | Changes the z-stack by 0.5 mm: re-run the collision sweep |
| M2 upper plate 0.3/14/0.3 + pad | −3.6 g | Insert pull-out in 0.3 mm skins unverified | Reserve |
| M4 lighter actuator | −6 … −9 g | No part identified (actuator margin 13× today) | Reserve |

**Net mass:** 474.7 − 11.46 − 6.93 + 15.17 + 1.56 = **473.0 g** (473.1 g rounded up in `design_point.json`).
- **The motor-pad-root fix announced for v20 will add mass.** Every 1 g lowers the low-end T/W by about 0.006.
- At 2400 rpm the low-end T/W stays ≥ 2.75 up to **482.2 g** (13.00 N / (2.75 × g)), i.e. +9.2 g of headroom. Above that, use M2 or M4.

## 5. Compliance table for the recommended point S
2400 rpm, rods 115.08 mm, e_eff 14 mm (pre-set ≈ 12.0 mm), shaft 15 × 11.5, crank 10 × 4.5, M1 + M3, 473.0 g.
| Check | Value | Limit | Margin |
|---|---|---|---|
| Thrust, best estimate (k_T 0.97) | 13.28 N | ≥ 12.5 N | **+6.2 %** |
| Thrust, low end of literature band (k_T 0.95) | 13.00 N | ≥ 12.5 N | +4.0 % |
| Thrust, conservative low end (k_T 0.80) | 10.95 N | ≥ 10 N (official) | +9.5 % |
| T/W, best estimate | 2.86 | ≥ 2.75 | **+4.1 %** |
| T/W, low end of band | 2.80 | ≥ 2.75 | +1.9 % |
| Motor phase current (P 256.7 W) | 24.1 A | ≤ 0.8 × continuous (**not published**) | **open**: needs ≥ 30.2 A continuous (BT-11). Proxy 0.6 × 41.4 A (10 s) = 24.8 A: +2.8 % |
| ESC current | 24.1 A | ≤ 50 % of the ESC rating | **45 A: −7.3 % → change to ≥ 55 A** (then +12 %) |
| Throttle (late 6S pack) | 65.8 % | ≤ 85 % | +22.6 % |
| Belt SF (9 mm 2MGT) | 1.78 | ≥ 1.5 | +18.6 % |
| Vectoring actuator | 13.1× | ≥ 2× | +555 % |
| Fold speed (compliance 0.059 mm/N) | 2984 rpm | ≥ 2640 rpm | +13.0 % |
| Fold speed, +25 % compliance | 2669 rpm | ≥ 2640 rpm | +1.1 % |
| Campbell 1P / 2P / 4P | 63.2 / 18.4 / 30.6 % | ≥ 10 % | +532 / +84 / +206 % |
| 6802 L10 at the peak load (50.0 N) | 658 h | ≥ 500 h | +31.5 % |
| 6802 s0 at the design load | 2.01 | ≥ 1.5 | +33.7 % |
| Blade spar 8 × 6.4 | FOS 2.24 | ≥ 2 | +11.9 % |
| Blade skin | FOS 4.04 | ≥ 2 | +102 % |
| Shaft 15 × 11.5 at peak load, vs 150 MPa screen | FOS 2.33 | ≥ 2 | +16.3 % |
| Shaft at the 60 N-class design load, vs 240 MPa UD fatigue [HYP] | FOS 2.82 | ≥ 2 | +41 % |
| Lower-spider boss, p99 (with doubler) | FOS 2.11 | ≥ 2 | +5.3 % |
| Lower-spider boss, single-node peak | FOS 1.04 | ≥ 2 | **−48 %** (as today; boss coupon test) |
| Upper-spider boss, p99 | FOS 2.07 | ≥ 2 | +3.6 % |
| Rods, Euler | 7.56 | ≥ 2 | +278 % |
| Crank 7075 10 × 4.5, Goodman | 1.64 | ≥ 1.5 | +9.3 % |
| Crank pin Ø4, Goodman | 5.28 | ≥ 1.5 | +252 % |
| Turntable Al insert, Goodman | 2.00 | ≥ 1.5 | +33.5 % |
| Eccentric pin Ø5 | 7.28 | ≥ 1.5 | +386 % |

**Thinnest margins that are met:**
- fold speed with +25 % compliance (+1.1 %);
- T/W at the low end of the band (+1.9 %);
- motor proxy (+2.8 %);
- upper-spider p99 (+3.6 %).

The rig trim of the eccentric pre-set and the rpm limit cover the fold item.

**Check at the old 2290 rpm with the S hardware:** thrust 12.09 N best (−3 %), so the rpm rise is what meets the thrust target.

**Campbell note:**
- Margins are from the v19-final sprung-bearing table, interpolated to 2400 rpm (which is in the table). v20 reads within 2 points at 2290.
- **The 15 × 11.5 shaft (bending stiffness +50 %) and the M3 spar change the cage modes, so the FEA owner must re-run Campbell before freezing.** The 20 × 18 shaft study moved a mode into 4P (FEA v19 §5).

## 6. Changes to route
**CAD (v21):**
1. Rods **unchanged** at 115.08 mm; e_eff 14 mm at rated.
2. **Slot pre-set ≈ 12.0 mm static** (was 11.3); slot range 10–16 mm unchanged; trim on the rig.
3. **Shaft bore 13 → 11.5 mm** (15 × 11.5 CFRP; +15.2 g). Bearing seats unchanged.
4. **Crank arm 4 → 4.5 mm** (+1.6 g). Collision sweep; check the z-stack.
5. **M1** (in progress) and **M3** spar 8 × 6.4 (bonded and pinned crank joint).
6. Include the motor-pad-root fix. T/W stays ≥ 2.75 at the low end up to 482.2 g.

**Drive:**
1. **ESC ≥ 55 A continuous**, same mass class.
2. **Motor:** BT-11 must show a continuous rating ≥ 30.2 A in the module (no slipstream). Otherwise choose a motor with a published continuous rating ≥ 30.2 A at ≤ 80 g; motor speed 10 800 rpm at rated.
3. Belt unchanged (SF 1.78).

**Controller:** rated **2400 rpm**; **limit 2420 rpm** = fold speed with +25 % compliance (2669 rpm) / 1.1.

**FEA:** re-run Campbell and cage statics with the 15 × 11.5 shaft and the 8 × 6.4 spar; re-check the crank at 10 × 4.5.

**CFD:** none needed for S, because it is on the simulated geometry. Re-anchor on the production result.

## 7. Limitations
- **Power is uncertain by about ±10 % (2D CFD power).** The production band uses k_P 1.35 central (screening 1.10), so power and motor current may rise when it lands. That would push the motor and ESC further; the drive changes in §6 are sized with that in mind (≥ 30.2 A continuous needed at today's estimate).
- **Thrust at 2400 rpm is an rpm² extrapolation** from 1880 rpm (screening) or 2284 rpm (production) on the same geometry.
- **Stresses are FEA v20 values scaled linearly with their load.** No new FEA was run here.
- **The motor continuous rating is unknown** until BT-11.

## 8. Machine-readable design point (`docs/research/design_point.json`)
Written by every run of `margin_study.py` for point S. All values are numbers, with units in the key names, and each has a `source` entry naming the section of this file and the anchor. Rounding never favours us:
- thrust, T/W and margins are rounded down;
- mass, power, current, throttle and torque are rounded up;
- `rpm_for_10N` is rounded outward.

| Key | Provisional value (2026-11-13, screening anchor) |
|---|---|
| status | provisional |
| T_rated_N / rpm_rated | 13.27 / 2400 |
| P_shaft_W / P_elec_W | 256.8 / 337.8 (P_elec = P_shaft / 0.95 belt / 0.80 motor+ESC) |
| T_lit_band_N | [13.00, 13.55] |
| T_cons_band_N | [10.95, 13.68] |
| rpm_for_10N | [2061, 2294] |
| rpm_limit | 2420 |
| motor_phase_A / motor_throttle_pct | 24.2 / 65.8 |
| servo_torque_Nm / servo_margin_x | 0.0397 (at the servo shaft) / 13.1 |
| mass_g, TW_rated, TW_lit_low | 473.1, 2.862, 2.803 |

**Status `final`:** `python tools/cyclo/margin_study.py --final` writes status `final`, and refuses unless the production CFD band is converged (≥ 6 revolutions averaged, < 2 % cycle change) and its handover or results file exists.

**With the production anchor, every thrust and power value is re-based on the production band** (low / central / high with its own k_T, k_P). The §5 checks are re-done before `--final` is used. If the production thrust is lower than the screening value, the rated speed may need to rise; it cannot go above ≈ 2420 rpm without more shaft stiffness.

## 9. CAD v21.1 final spec (revision 4, 13 Nov, production CFD, 12 mm belt)
How to run: `python tools/cyclo/optimise_v21_1.py --final` (≈ 1 min, one core; three drive packages).
- Data: `docs/research/figures/summary/optimise_v21_1.json`.
- Design point: `docs/research/design_point.json` (status **final**).
- The production band passes the convergence test: 12 revolutions, last-cycle change +0.04 %. `--production` forces the production anchor if the hand-over files are missing.

### 9.1 Inputs
**Thrust and power: production CFD.**
- Sources: `docs/research/CFD_results_v18.md`, the headline block of `handover/cfd-production.md`, and `cfd/results/cyclo2d_og_prod/summary_v18.json` ('band').
- Values at 2284 rpm:

  | | Low | Central | High |
  |---|---|---|---|
  | 3D thrust | 11.12 N | 12.36 N | 13.66 N |
  | Shaft power (aero / 0.9) | 333 W | 268 W | 210 W |

- 2D result: 13.01 N and 178.8 W, with the thrust 9° off vertical.
- Numerical uncertainty: ±5.0 % on thrust and ±8.1 % on power, until the medium-mesh GCI replaces it.
- **Scaling: thrust ∝ rpm², power ∝ rpm³, both from the 2284 rpm point.** The high-power edge is paired with the low-thrust edge.

**Mass:** `cad/cyclorotor_v21_mass_breakdown.csv` (477.4 g), plus the shaft/bearing option, the drive package and the levers (tables in drivetrain-select.md and component_selection.md §3b/§3c).

**Vibration windows:** `tools/fea/runs/netload/window_v21.json`. The margin is the worst of 1P/2P/4P/frame over supports of 7.5–15 N/µm. It must hold over rated ± 25 rpm (the governor band).

**Drive limits:** drivetrain-select, component_selection.md §3c. No continuous rating is published, so these are proxies until the bench thermal test (BT-11).

| Limit | Central | High-power edge |
|---|---|---|
| Motor current | ≤ 0.6 × 41.4 A | ≤ 0.8 × 41.4 A |
| ESC current | ≤ 50 % of continuous | ≤ 70 % of continuous |
| Throttle (late 6S, 19.95 V) | ≤ 85 % | — |
| Belt SF | ≥ 1.5 | ≥ 1.4 |

**Rules:**
- vibration margin ≥ 10 %;
- fold speed at +25 % compliance ≥ 1.1 × rated;
- ≥ 5 % margin on every official limit (10 N, T/W 2.5), judged at the **low** edge;
- low-edge thrust ≥ 12.5 N;
- T/W ≥ 2.75 as the target;
- all FOS targets as in §5.

### 9.2 Drive package
The best point for each package (all options × levers × e_eff × rpm searched):

| Package | Δm | Best point | Mass | T/W central / low | Motor current, central / high edge (% of 41.4 or 64.4 A) | Belt SF central / high | Result |
|---|---|---|---|---|---|---|---|
| **C: V2812 + E55 + 12 mm Gates 2MGT belt, 16T/88T 5.5 : 1** | +4.7 g | 20 × 17.5 span 70, **2490 rpm** | **501.4 g** | **2.987 / 2.688** | **25.7 / 31.7 A (62 / 76 %)** | **1.96 / 1.57** | **chosen** |
| A: V2812 + BLITZ E80 + 9 mm, 4.5 : 1 | +8.8 g (+3.8 to +8.8) | 20 × 17.5 span 70, 2490 rpm | 505.5 g | 2.963 / 2.666 | 31.2 / 38.5 A (75 / 93 %) | 1.36 / 1.10 | motor fails both rules; belt fails |
| B: V3115 900KV + E80 + 12 mm belt, 4.5 : 1 | +45.4 g | 17 × 14 span 70, 2440 rpm | 518.3 g | 2.775 / **2.497** | 29.6 / 36.4 A (46 / 57 %) | 1.89 / 1.53 [HYP 12 mm rating] | **breaks the official T/W 2.5 at the low edge**; vibration < 10 % |

**Drive C belt (revision 4, drivetrain-select 13 Nov):** the 9 mm belt fails at the motor speed, so drive C uses a **12 mm Gates 2MGT** belt.
- Rating source: Gates LP&P manual p. 17, 16T / 6 mm: 2.07 lb-in at 12 000 rpm, 1.88 lb-in at 14 000 rpm.
- Interpolated at the motor speed of 13 695 rpm (2490 × 5.5): 1.909 lb-in = 0.2157 N·m.
- × 2.32 (12 mm width factor) × 1.00 (130T length factor) = **0.500 N·m** at the motor pulley.
- drivetrain-select's 0.507 N·m is the same calculation at 13 450 rpm. This study uses the lower value at the actual motor speed.
- The 9 mm belt would give SF 1.46 / 1.17 (drivetrain-select). It fails.
- Mass: **+2.8 g** over the 9 mm drive (belt +0.8, 16T pulley +0.4, 88T face 11 → 14 mm +1.6). Drive C is now +4.7 g over v21 in total.
- The only 9 mm alternative is 20T / 110T (SF 1.53), at about +3.1 g with a Ø70 shaft pulley. The 12 mm belt is lighter.

**Why C:**
- **B breaks an official limit.** It covers the high edge with real margin, but its +45 g brings the low-edge T/W below 2.5 at any speed the vibration windows allow.
- **A misses the motor rules at both edges, and its 9 mm belt fails.**
- **C meets the coordinator's motor rule (≤ 80 % at the high edge), the ESC rules and the belt rules.** It misses drivetrain-select's central-current proxy (≤ 60 %) by 3.5 % (§9.5).
- Note: the earlier "A fails at 40–43.5 A, B needed" result came from scaling 373 W from 2251 rpm. 373 W is the 12 N power at 2373 rpm. The correct high-power edge is 333 W × (rpm / 2284)³, i.e. 431 W at 2490 rpm.

### 9.3 Result
**Chosen design point (revision 4):**
- 20 × 17.5 CFRP shaft on SKF 61804-2RS1 bearings, span 70.
- Drive C (5.5 : 1, 12 mm belt).
- 2490 rpm, e_eff 14.
- All five mass levers.
- **501.4 g.**

**Why the point moved from revision 3 (20 × 17, span 50, 2445 rpm, 494.8 g):**
- The 12 mm belt adds 2.8 g, so the 20 × 17 / span-50 module becomes 497.6 g.
- At 2445 rpm its low-edge T/W is then **2.611**, below the 2.625 floor (−0.5 %).
- The speed cannot rise to recover it. That shaft's vibration margin is 10.1 % at 2450 rpm and 9.9 % at 2455 rpm.
- The **20 × 17.5 / span-70** option (drivetrain-select's earlier v21.1 recommendation) has a window up to 2500 rpm. It is 3.8 g heavier than 20 × 17 / span 50, but it can run fast enough to clear the floor.

**How the speed is set:**
- **Floor: thrust.** The low-edge T/W must be ≥ 2.625 (5 % over the official 2.5). At 501.4 g that needs ≥ 2461 rpm (2.624 at 2460 rpm).
- **Ceiling: vibration.** The 20 × 17.5 / span-70 window ends at 2490 rpm with the ± 25 rpm governor band inside it. The worst margin over 2465–2515 rpm is 10.3 %.
- Every hard rule holds from 2470 to 2490 rpm. The optimiser takes **2490 rpm**, the top of the window, for the most T/W margin.
- **The low-edge T/W of 2.75 is not reached** (2.688, −2.3 %). On the central value the target is met (2.987).
- **Why the T/W target is judged on the central value:** the low edge stacks the lowest 3D factor (k_T 0.95) with the full −5 % numerical allowance, which is a placeholder until the GCI. **The official limits are held at the low edge with ≥ 5 %.**
- **e_eff 15 is not used.** It gives +0.6–1.0 % thrust (LOM-1) for +29 % power.

**Plain statement on margin:**
- The official T/W limit now has some room: 2.688 against the 2.625 floor (+2.4 %, about 12 g of mass).
- **One item still misses its target** (§9.5): the central motor current, 62.1 % against drivetrain-select's 60 % proxy (−3.5 %).
- The upper-spider boss is closed by the refined sub-model: FOS 2.6 in the worst no-bond case.
- The coordinator's motor rule (≤ 80 % at the high edge) is met at 76.5 %.
- The vibration margin is 10.3 % against 10 % and the crank is 1.52 against 1.5: both are met, but with little to spare.
- **The high-power edge is a pessimistic bound.** It pairs the lowest thrust factor with the highest power factor plus the full +8.1 % numerical allowance. The medium-mesh GCI is expected to narrow it.
- **The governor must cap the speed at 2490 rpm, and the ESC current limit must be set accordingly**, so the motor cannot be driven past the checked point. These are firmware settings to make; they are not in place yet.

**Compliance at 2490 rpm (central / high-power or low-thrust edge; `design_point.json`, values rounded against us):**

| Check | Value | Limit | Margin |
|---|---|---|---|
| Thrust, central / low edge | 14.68 / 13.21 N | 12.5 N | +17.4 / +5.6 % |
| Official 10 N at the low edge | 13.21 N | 10.5 N (10 + 5 %) | +25.8 % |
| T/W central / low edge | 2.987 / 2.688 | 2.75 | +8.6 / **−2.3 %** (target missed at the low edge) |
| Official T/W 2.5 at the low edge | 2.688 | 2.625 (2.5 + 5 %) | +2.4 % |
| **Motor current, central (vs 0.6 × 41.4 A)** | **25.71 A (62.1 %)** | 24.84 A | **−3.5 %** |
| Motor current, high edge (vs 0.8 × 41.4 A) | 31.65 A (76.5 %) | 33.12 A | +4.4 % |
| ESC, central / high edge (E55) | 47 / 58 % | 50 / 70 % | +6.5 / +17.8 % |
| Throttle, late 6S | 82.0 % | 85 % | +3.6 % |
| Belt SF, central (12 mm, 0.500 N·m) | 1.96 | 1.5 | +30.6 % |
| Belt SF, high edge | 1.57 | 1.4 | +12.1 % |
| Copper loss, central / high edge | 40 / 61 W [HYP Ri] | bench test | — |
| Vibration, 7.5–15 N/µm, 2465–2515 rpm | 10.3 % | 10 % | +3.5 % |
| Fold at +25 % compliance / nominal | **2980** / 3346 rpm (2993 in this model; FEA 2980 taken, the lower) | 2739 rpm (1.1 × 2490) | **+8.8** / +22.2 % |
| 61804 L10 at peak load / s0 at design load | 10 050 h / 5.01 | 500 h / 1.5 | ≫ |
| Shaft at peak load (vs 150 / 240) | 3.06 / 4.90 | 2.0 | +53 / +145 % |
| Shaft at the 60 N design load (vs 240) | 3.72 | 2.0 | +86 % |
| Lower-spider boss, sub-model worst case | 3.32 | 2.0 | +66 % |
| Upper-spider boss, refined sub-model, worst case (no bond, coarsest mesh level) / as designed (bonded) | **2.61** / 4.4 | 2.0 | +30 / +120 % |
| Blade spar / skin (vs 150) | **2.02** (root; 2.29 span; final-geometry FEA) / 3.75 | 2.0 | +1.0 / +88 % |
| Rods 1.5 mm wall, Euler | 2.96 | 2.0 | +48 % |
| Frame struts 4.5 × 2.5, Euler | 2.25 | 2.0 | +12.5 % |
| Crank 7075 10 × 4.5 (Goodman) | **1.63** (bonded pin-exit edge, singular; 2.47 at 0.25 mm; arm ≥ 4.2) | 1.5 | +8.7 % |
| Eccentric pin Ø4 / crank pin Ø4 / turntable insert | 3.46 / **2.95** / 1.86 | 1.5 | ≥ +24 % |
| Vectoring actuator (Pololu #5198) | 7.7× | 2× | +287 % |

**Sources for the table:**
- Thrust, T/W, current, ESC, throttle, belt, power: production band (§9.1) scaled T ∝ rpm², P ∝ rpm³ from 2284 rpm; motor model Kt = 60/(2π·925), I0 1 A, Ri 0.06 Ω [HYP]; ratio 5.5; belt 0.500 N·m (§9.2).
- Shaft, L10/s0, fold, vibration: the 20 × 17.5 / span-70 entry of `tools/fea/runs/netload/window_v21.json` (FEA von Mises at the 35 N net load scaled by load; bearing reaction 262 N at 35 N scaled; fold from `fold_at_2400` c_total 0.0416 + 0.001 mm/N struts).
- Spar, skin, spider bosses, rods, struts, crank, pins: the v20 FEA and LOAD-1 values of §5 scaled by (rpm / 2290)², with the lever changes; these parts do not depend on the shaft option.
- All values from `design_point.json` / `optimise_v21_1.json`, rounded against us.

**Upper-spider boss (refined sub-model, drivetrain-select 13 Nov; `FEA_template_tables.md` "Upper-spider boss, refined sub-model", `tools/fea/runs/boss_upper/boss_convergence.json`):**
- It replaces the coarse-model p99 of 1.926 used in the first revision-4 table.
- Model: the CAD v21 upper spider, no doubler, bonded iglidur bushing, three mesh levels (40 k–243 k nodes). Layup as the lower spider [HYP].
- Load: 81.2 N per boss at 2445 rpm, blade centrifugal plus the spider's own. The model is linear, so stresses scale by (2490 / 2445)² = 1.037.
- **No bond (pin bears on the skins), worst case:** skin point stress 55.3 / 50.7 / 49.7 MPa at 2445 rpm. Taking the highest level, 55.3 × 1.037 = 57.4 MPa gives **FOS 2.61** vs 150 MPa (2.9 at the converged level).
- **Bonded (as designed):** 32.3 / 30.2 / 29.3 MPa. At the worst level, 33.5 MPa at 2490 rpm gives FOS 4.4 (4.9 at the converged level).
- The shaft and span change does not load the upper bosses.
- Cross-checks, stated for the record:
  - Bonded, skin p99.9 within 8 mm of the hole: 57 MPa at 2490 rpm, FOS 2.6.
  - No bond, 2 mm line average: rises with refinement (53.5 → 67.7 → 88.8 MPa) because the line starts at the singular hole edge. At 2490 rpm the finest level is 92 MPa, FOS 1.6 vs 150. The converged point stress is taken as the design value, the same method as the lower-spider boss.
- **Result: no local fix; 0 g.**

**Campbell margins at 2490 rpm ± 25 (governor band, 2465–2515 rpm).** Mode frequencies are from `window_v21.json` (20 × 17.5 / span 70, retracked as `window_v21.windows()`), interpolated linearly in rpm between the 50 rpm FEA points. The margin is |f_mode − h·f_rot| / (h·f_rot), the worst over the band.

| Crossing | Mode at 2490 rpm | Support | Worst margin, 2465–2515 rpm | Where |
|---|---|---|---|---|
| **2P vs forward whirl** | 92.5 Hz | 7.5 N/µm | **10.3 %** (governs) | 2515 rpm; 2P rises toward the mode |
| 2P vs forward whirl | 97.4 Hz | 15 N/µm | 16.2 % | 2515 rpm |
| 4P vs frame | 188.3 Hz | — | 12.3 % | 2515 rpm |
| 4P vs backward whirl | 140.4 / 136.1 Hz | 15 / 7.5 N/µm | 14.8 / 17.4 % | — |
| 4P vs non-whirling mode | 127.5 Hz | all | 22.4 % | — |
| 1P (any mode) | ≥ 92.5 Hz | all | > 100 % | — |
| Info only: 4P vs backward whirl, 30 N/µm | 142.8 Hz | 30 N/µm | 13.3 % | — |

- **≥ 10 % is met over the whole governor band; the margin is 10.3 %.** The FEA grid gives 11.0 % at 2500 rpm and 8.8 % at 2550 rpm. The margin falls by about 0.04 % per rpm between 2500 and 2550, so **the governor must hold 2490 + 25 rpm**: 2490 is the set-point ceiling and 2515 is the hardest overspeed checked.
- Drivetrain-select's table gives the window as 2300–2500 (2350–2500 elsewhere); the ≥ 10 % grid points here are 2300–2500, in agreement.
- If the governor band cannot be held to ± 25 rpm, the rated speed must come down, and T/W drops by about 0.8 % per 10 rpm (2470 rpm gives a low-edge T/W of 2.645).

**Power and torque at 2490 rpm:**

| | Shaft power | Rotor torque |
|---|---|---|
| Central | 348 W | 1.333 N·m |
| High-power edge | 432 W | 1.653 N·m |

- Shaft-power band: 272–432 W.
- Electrical power: 458 W (P_shaft / 0.95 / 0.80).
- Motor speed: 13 695 rpm.

### 9.4 CAD v21.1 parameters (exact)
| Item | Value | Source |
|---|---|---|
| Shaft | CFRP 20 × 17.5, roll-wrapped: `C21_SHAFT_RO` / `C21_SHAFT_RI` **10.0 / 8.75** | drivetrain-select.md "Recommended (v21.1)" parameter table |
| Main bearings | SKF 61804-2RS1 (20 × 32 × 7): `C21_BRG_RO` **16.0**, `C21_BRG_RI` **10.0**, `C21_BRG_W` **7.0** | same |
| Bearing span | `C21_BRG_SPAN` 50 → **70**. The lower bearing stays at z ≈ 269.5; the cartridge and pulleys move up 20 mm | same |
| Cartridge | 6061, wall 1.5: `C21_CART_RO` / `C21_CART_RO_MID` / `C21_CART_LAND` **17.5 / 17.0 / 8**; length **77** (span + W) | same |
| Hubs | `C21_HUB_RI` **10.05** (both); `C21_HUB_RO_UP` **13.5** (≈ +2.5 g) | same |
| Spider hub bore / shaft pulley bore | **20 / 20** | same |
| Upper plate | pad bore **18.0**; strut collar and lugs follow the cartridge OD 35 (lug end r 23 → **26.5**) | same |
| Pulley / motor z-shift | the cartridge, shaft pulley and spider stack move up **20 mm** (span 50 → 70; lower bearing fixed at z ≈ 269.5); raise the motor seat **20 mm** (riser) so the belt plane follows; the 88T face grows 11 → 14 mm, so centre the 12 mm belt on the new face and re-check the plane | drivetrain-select.md parameter table; drivetrain-select 13 Nov |
| **Shaft pulley** | **88T** 2MGT, PD **56.02 mm**, face **14 mm** (for the 12 mm belt), bore **20**, PA-CF spoked | component_selection.md §3c; drivetrain-select 13 Nov |
| Motor pulley | **16T**, 12 mm-belt width (+0.4 g) → ratio **5.5 : 1** | same |
| **Belt** | Gates 2MGT **12 mm, 130T (260 mm)**; centre distance **≈ 74.5 mm** on the motor slot | same |
| Motor / ESC | T-Motor Velox V2812 KV925 / BLITZ E55 (unchanged) | §3c |
| M2 upper plate | sandwich **0.3 / 14 / 0.3** incl. pad; plate 14.6 mm (z-stack **+8.6 mm**) | drivetrain-select.md levers table |
| M4 actuator | **Pololu #5198** 298:1 micro gearmotor + encoder with a **DRV8838 #2990** driver, replacing the XL330-M288-T; envelope ≈ 10 × 12 × 34 mm; pinion on the 3 mm D-shaft | drivetrain-select.md "M4 actuator option" |
| Eccentric pin | **Ø4** hardened dowel; insert bore Ø4 | levers table |
| Pitch rods | wall **1.5 mm** (eye bosses kept); length **115.08 mm**, unchanged (the CFD schedule) | levers table; §0 |
| Frame struts | CFRP tube **4.5 × 2.5** (3 off) | levers table |
| Crank | 7075, **10 × 4.5** | §0 |
| Slot | e_eff **14.0 mm** at rated; **static pre-set 12.4 mm** (12.41 calculated at 2490 rpm, c_total 0.043 mm/N incl. struts); trim on the spin rig by pitch measurement | window_v21.json fold_at_2400 |
| Speed / governor | rated **2490 rpm** = governor set-point ceiling (`rpm_limit` 2490); the governor must hold **± 25 rpm** (checked band 2465–2515, worst Campbell margin 10.3 %); motor speed 13 695 rpm; ESC current limit to be set so the high-power edge (31.65 A) is not exceeded | §9.3; design_point.json |
| Module mass | **501.4 g** = 477.4 (v21 CSV) + 35.0 (shaft/bearings/cartridge/hub) + 4.7 (88T pulley + 12 mm belt drive) − 3.6 − 6.7 − 1.6 − 2.6 − 1.2 | design_point.json mass_basis |

**Pre-set note:** the CFD note gives ≈ 10.7–11.1 mm for e_eff 14. That figure is for the v19–v21 compliance (15 mm shaft, c_total 0.065 mm/N). The 20 × 17.5 shaft cuts the shift, so its pre-set is 12.4 mm.

**Re-check after the CAD build** (drivetrain-select): collision sweep; pad-root model at the new bore; frame modes (cartridge +14 g); Campbell on the as-built v21.1 (`window_v21.py`).

### 9.5 Residuals and what closes them
**Margins that are short or thin:**

| Item | Value | Short by | How it closes |
|---|---|---|---|
| Motor current, central (vs 60 % proxy) | 25.71 A (62.1 %) | 3.5 % | The 60 % is a proxy; no continuous rating is published. The BT-11 bench thermal test sets the real limit. The coordinator's ≤ 80 % rule at the high edge is met (76.5 %). |
| Low-edge T/W vs the 2.75 target | 2.688 | 2.3 % | Not reachable inside the vibration window; the official 2.5 + 5 % floor is met with +2.4 %. |
| Vibration margin | 10.3 % (2P vs forward whirl, 7.5 N/µm, at 2515 rpm) | +3.5 % over the limit | Governor held to ± 25 rpm; Campbell re-run on the as-built CAD. |
| Crank 7075 | 1.63 (edge) | +8.7 % over the limit | Final-geometry FEA; the edge value is a singular bonded corner. Improvement (not counted): 0.5 × 45° bore-exit chamfer + H7/p6 press fit with Loctite 648, 0 g; BT crank-pin coupon 10⁶ cycles at ±35 N. |
| Blade spar | 2.02 at the root (without the plug) | +1.0 % over the limit | Final-geometry FEA (2.29 over the span, fatigue Goodman 5.1). The spar root plug is now built (CAD rev 6, +2.43 g, −0.014 T/W); no credit is taken for it until the FEA is re-run with it. |
| Fold at +25 % compliance | 2980 rpm (FEA) | +8.8 % over 1.1 × rated | Spin-rig pitch check at the pre-set. |

**Final-geometry FEA (drivetrain-select, 13 Nov; `FEA_template_tables.md` "Final-geometry checks at 2490 rpm", `tools/fea/final_checks_v21_1.py`):** run at 2490 rpm on the CAD v21.1 geometry without rpm² scaling. No geometry change is needed. `optimise_v21_1.py` now uses these values for the chosen geometry (spar 2.02, crank 1.63, crank pin 2.95; `FINAL_FEA`). Modes over 2465–2515 rpm and 7.5–30 N/µm: 10.3 %, matching §9.3.

**Motor fallback (drivetrain-select plan, not part of the design point):** if the bench test (BT-11) shows a continuous current below 24.1 A, the rpm cap falls below 2400 and the low-edge T/W below 2.5. Rung 2 is the V3115 (+32.6 g; T/W 2.52 / 2.80 per drivetrain-select).

**Pending input:** the medium-mesh GCI (~20–24 h) replaces the ±5 % / ±8.1 % allowance.
- If the GCI narrows the band, the low-edge thrust rises and the high-edge power falls, which frees margin on every row above.
- If it lowers the central value, re-run this script.

### 9.6 As-built check (CAD v21.1 rev 6, 505.1 g with the eccentric-pin stop and spar root plugs)
Run: `python tools/cyclo/optimise_v21_1.py --final --production --as-built`. Geometry, drive and levers are fixed at the build. The mass is `MODULE_TOTAL_g` from `cad/cyclorotor_v21_1_mass_breakdown.csv` (505.1 g, rev 6 exported 11:36 with the stop and the spar root plugs). Only the rated speed is re-searched, and it stays at **2490 rpm** (the window top).

**Mass:** 505.1 g against the spec's 501.4 g, +3.7 g: the 501.6 g build below, plus **+1.0 g for the eccentric-pin stop** (§9.7; CSV 10:50) and **+2.43 g for four CF spar root plugs** (CSV 11:36; rotating mass 214.0 → 216.4 g; per-blade pitching mass 27.76 / 28.25 / 28.75 / 29.24 g, `cad_v21_1_report.md`). The 501.6 g build, line by line in `cad_v21_1_report.md` §4:
- shaft + z-shift −2.21 g (4 Al standoffs +5.57 g replace the PA-CF riser);
- drive −0.19 g (hubless threaded 16T −1.34 g);
- M2 +0.84 g;
- PIN4 +1.03 g (MR84ZZ bearing);
- ROD15 +0.67 g;
- STRUT +0.03 g.

**What changes (only the mass-dependent rows):**

| Check | Spec (501.4 g) | As built (505.1 g) | Limit | Margin as built |
|---|---|---|---|---|
| T/W central (2480 rpm) | 2.987 | **2.937** | 2.75 | +6.8 % |
| T/W low edge (2480 rpm) | 2.688 | **2.642** | 2.75 target / 2.625 official + 5 % | −4.0 % / **+0.6 %** |
| Mass headroom to the official floor | ≈ 12 g | **≈ 3.3 g** (floor at 508.4 g) | — | — |

- **Generated values (revision 5, §9.7):** T = 14.6895 / 13.2175 N at a fixed e = 14 mm (production band × (2490 / 2284)²) × the coupling factor 0.99955 (e_eff 13.989 mm from the 12.4 mm pre-set) = **14.683 / 13.212 N**, reported rounded down as **14.68 / 13.21 N**. Weight 0.5051 kg × 9.80665 = 4.95334 N. **T/W = 14.68 / 4.95334 = 2.96366 → 2.963; 13.21 / 4.95334 = 2.66689 → 2.666.** Every document and figure takes these two values from `design_point.json`. (At 502.6 g, before the plugs: 2.978 / 2.680; at 501.6 g, before the stop: 2.984 / 2.685. Revision 4 quoted 2.986 / 2.687, without the coupling and from the unrounded thrust.) **At the final 2480 rpm (§9.8):** 14.6895 / 13.2175 × (2480/2490)² × 0.99892 (e_eff 13.972 mm) = 14.556 / 13.097 → **14.55 / 13.09 N**; weight 4.95334 N; **T/W 2.93741 → 2.937; 2.64266 → 2.642.**
- **Unchanged:**
  - thrust, power, motor/ESC current, throttle, belt SF: these depend on rpm, not mass;
  - vibration margin 10.3 %, fold 2980 rpm, static pre-set 12.4 mm;
  - every FOS row.
- **Strut length:** measured in the model at 161.1 mm (v21: 161.0). The collar rises 20 mm, but the 14.6 mm plate lifts the feet too. The 4.5 × 2.5 strut Euler SF of 2.25 stands.
- The optimiser takes the FEA fold (2980 rpm) whenever it is lower than its own model. It rounds `vibration_margin_pct` and every displayed value against us.
- Figures refreshed:
  - `figures/summary/s1`–`s4` (`plot_summary.py` reads the newest CAD/BOM revision, v21.1, and the rated speed from `design_point.json`);
  - `s5_design_margins` (drawn by `optimise_v21_1.py` for the final point; the revision-2 screening comparison is `s5_screening_margins`).
- The kinematics figures (`plot_kinematics.py`) do not use the pre-set, so nothing changes there. They still show loads at the earlier 2290 rpm rating: a separate refresh if the report needs loads at 2490 rpm.

### 9.7 Offset–speed coupling, one generated T/W, actuator basis, vectoring accuracy (revision 5, 13 Nov; external review)
Run: `python tools/cyclo/coupled_thrust.py` (figure and `figures/summary/coupled_thrust.json`), then `python tools/cyclo/optimise_v21_1.py --final --production --as-built` (writes `design_point.json` with the coupling).

**Coupled thrust curve** (`figures/summary/s6_thrust_vs_rpm_coupled.png`):
- The production CFD was run at the geometric e = 14 mm. In the build the slot is pre-set to 12.4 mm (machined to 0.1 mm) and opens under load: e_eff(n) = 12.4 + c_total F_pin(e_eff) (n/2290)², c_total 0.04258 mm/N, giving 13.14 mm at 1800 rpm, 13.68 mm at 2284 rpm and **13.989 mm at 2490 rpm**.
- Thrust: T(n) = T3D_band(2284) × (n/2284)² × k_e(n), with k_e the LOM-1 thrust at e_eff(n) over the thrust at 14 mm (both calibrations, tabulated once in `figures/summary/coupled_k_table.json`). The lower calibration ratio is used for the low and central curves and the higher one for the high edge.
- k_e: 0.94–0.96 at 1800 rpm, 0.96–0.98 at 2000 rpm, 0.986–0.996 at 2284 rpm, **0.99955–0.99991 at 2490 rpm**.

| Quantity | Fixed e = 14 mm (rev 4) | **Coupled (rev 5)** |
|---|---|---|
| Thrust at 2490 rpm, central / band | 14.68 / 13.21–16.23 N | **14.68 / 13.21–16.23 N** (14.683 / 13.212–16.237 unrounded) |
| rpm for 10 N, band high / central / low | 1953 / 2054 / 2166 | **1976 / 2089 / 2191** |
| rpm for T/W 2.5 at the low edge (12.38 N at 505.1 g) | 2411 | **2417** |
| T/W central / low edge (505.1 g) | 2.986 / 2.687 (rev 4, 501.6 g) | **2.963 / 2.666** |

- **What changes in `design_point.json`:**
  - `rpm_for_10N` [1953, 2166] → **[1976, 2191]** (the old pair is kept as `rpm_for_10N_fixed_e14`);
  - `TW_rated` 2.986 → **2.963**; `TW_lit_low` 2.687 → **2.666** (coupling, the reported-thrust rule and the 505.1 g mass with the stop and plugs);
  - new fields `e_eff_rated_mm` 13.989, `k_couple_rated` [0.99955, 0.99991], `c_total_mm_per_N` 0.04258.
- Thrust at rated, the power band, the motor and belt rows and every structural row are unchanged at the reported precision. Power is not reduced by the coupling (LOM-1 gives −0.1 % at 2490 rpm; no credit taken).
- At the official 10 N the rotor runs 23–25 rpm faster than the fixed-e estimate said, because the slot has not fully opened there. The rated point is unaffected, because the pre-set was chosen so that e_eff = 14 mm at 2490 rpm.

**One generated T/W.** `design_point.json` now computes T/W from the thrust as reported (rounded down to 0.01 N) and the reported mass, so 13.21 N / (501.6 g × 9.80665 m/s²) reproduces the printed 2.685 exactly. `plot_summary.py`, `plot_workflow.py`, `stage1_eval.py` (e2, e3) and the s5 margin chart read these two values; none recomputes T/W.

**Vectoring actuator on a realistic torque basis** (`kinematics_template_tables.md` §6.5; Pololu #5198 specs page and category page, read 13 Nov):
- Pololu calls the 3.4 kg·cm stall torque theoretical and gives an instantaneous limit of 2 kg·cm for 298:1. Its maximum-efficiency point is 0.74 kg·cm at 85 rpm.
- Demand: 0.436 kg·cm peak at the gearmotor (0.165 N·m at the turntable, 2490 rpm).
- Margin of the 298:1: **1.6 ×** on the max-efficiency torque, 1.9 × on 25 % of stall torque, 1.3 × on 25 % of stall current, 4.5 × on the instantaneous limit. **Below 2 × on a continuous basis.**
- **Selected (coordinator, 13 Nov): Pololu #5200 (380:1 HPCB 6 V, 12 CPR encoder, back connector).** `design_point.json` `servo_margin_x` 2.1 on this basis (`servo_margin_basis` names it); `servo_margin_stall_x` 11.4 is reference only. Same frame, encoder and connector, so a drop-in; ≈ 11 g (no published mass; 0 g change assumed, weigh on receipt). Margin **2.1 ×** on its max-efficiency torque (0.94 kg·cm, scaled from the 298:1 by the ratio [HYP]), 2.8 × on 25 % of stall torque, 5.7 × on its 2.5 kg·cm instantaneous limit.
- Response, loaded: 298:1 126 °/s, 0 → 90° 0.77 s, 0 → 180° 1.48 s, ±5° bandwidth 4.0 Hz. **380:1: 102 °/s, 0 → 90° 0.93 s, 0 → 180° 1.81 s, ±5° bandwidth 3.2 Hz.**

**Vectoring accuracy** (`kinematics_template_tables.md` §6.9):
- The 10⁻¹² result proves an identity of the ideal rigid model: turning the pin by ε rotates the whole periodic force field by ε, so F(ε) = R(ε)F(0). It does not cover the physical system.
- Error budget for the thrust direction: mechanism only **±0.54° RSS (±1.09° worst case)**, dominated by gearmotor backlash (±0.33°) and homing (±0.34°). With a φ₀ calibrated on the test stand (±1° [HYP]): **±1.14° RSS (±2.11° worst case)**. Without calibration the model band for φ₀ is −5° … +22°.


**Compliance uncertainty and the build trim** (input from cfd-production: thrust ≈ −14 % per mm of e_eff below 14 mm, `CFD_results_v18.md` §5; figure `s6_thrust_vs_rpm_coupled.png`, bottom panel; numbers in `figures/summary/coupled_thrust.json` → `compliance_pm25`, `trim`):
- The 14.0 mm working offset at 2490 rpm comes from the 12.4 mm static pre-set plus the hub shift c_total × F_pin. The pin force at rated is 37.4 N, so a 0.0426 mm/N compliance gives a 1.59 mm shift.
- c_total comes from one static FEA case at 15 N/µm bearing support plus 0.008 mm/N of frame (`tools/fea/window_v21.py`). The 7.5–30 N/µm bracket was not re-run for c_total, because that needs new CalculiX runs. The ±25 % band below stands in for it, the same band the fold check uses.

| c_total | e_eff at 2490 rpm (pre-set fixed at 12.4) | Top pitch | T/W low edge, LOM-1 / CFD sensitivity | Pre-set that would give 14.0 mm |
|---|---|---|---|---|
| −25 % (0.0319 mm/N) | **13.52 mm** | +43.9° | **2.600 / 2.487** | 12.81 mm |
| nominal (0.0426) | 13.99 mm | +45.7° | 2.666 / 2.662 | 12.41 mm |
| +25 % (0.0532) | 14.54 mm | +47.8° | 2.666 / 2.666 (no credit above 14 mm) | 12.01 mm |

- **Flag: with the pre-set fixed, −25 % compliance takes the low-edge T/W below 2.625** (2.487 with the CFD sensitivity, 2.600 with LOM-1; 505.1 g). The floor needs e_eff ≥ 13.89 mm at rated (CFD sensitivity).
- **Pre-setting for the low-compliance case is rejected.** A 12.81 mm pre-set gives 14.51 mm at nominal compliance and 15.14 mm at +25 %. That is a top pitch of +50.3°, where CFD case E16 (+50.6°) is past stall, with more power and less fold margin.
- **Fix: trim the slot at build, with an adjustable stop.**
  1. **Static compliance test** (rotor at rest): pull the eccentric pin carrier along the eccentric with 37.4 N (spring balance or a hanging weight over a pulley) and read the hub shift with a dial gauge (0.01 mm). c_meas = shift / 37.4 N.
  2. **Set the pre-set** e_set = 14.0 − c_meas × 37.4 N. That is 12.81 / 12.41 / 12.01 mm for −25 % / nominal / +25 % compliance. Set it against the stop with a gauge block, ±0.05 mm.
  3. **Spin check at 2490 rpm:** read the top pitch with a strobe (14.0 mm ↔ +45.7°, ≈ 3.9° per mm) and the thrust on the load cell. Trim the stop by Δe = (45.7° − θ_top) / 3.9° per mm.
  4. **Acceptance window:** e_eff(2490) = **13.95–14.5 mm** (top pitch +45.5° … +47.7°); target 14.0–14.1 mm. At 13.95 mm the low-edge T/W is 2.648 (CFD sensitivity); the lower bound was raised from 13.9 mm (2.630 at 505.1 g, only 0.2 % over the floor). Reading 0.05 mm needs ≈ ±0.2° of top pitch, so use a pitch encoder or high-speed camera rather than a strobe scale [HYP: method to be confirmed on the rig]. 14.5 mm is inside the +25 % compliance case already checked for fold (2980 rpm) and below the +50° stall pitch.
- **Adjustable stop (CAD addition, for the CAD owner):** an M3 set screw (0.5 mm pitch) in the turntable insert, bearing on the pin carrier along the slot, locked with a jam nut and thread-locker. 1/8 turn = 0.06 mm. Modelled by CAD (session cad-v21-1): **+1.0 g** in the 10:50 CSV, which costs 0.005 of T/W (2.685 → 2.680). As modelled (`cad_v21_1_report.md` §4a): M3 × 10 set screw 0.41 g + jam nut 0.29 g + insert lug 0.50 g − PA-CF 0.14 g. Pre-set range 12.0–12.9 mm (1/8 turn = 0.06 mm), which covers the 12.01–12.81 mm the ±25 % compliance band needs; 0 collisions at e = 10 / 12.0 / 12.4 / 12.9 / 16 mm.
- With the trim, the design value stays **T/W 2.963 / 2.666** for any compliance in the ±25 % band. Without it, the design does not meet the official floor at −25 % compliance.

### 9.8 As-built Campbell with the spar root plugs; governor band ± 15 rpm (revision 6, 13 Nov)
Input: drivetrain-select's re-check on CAD v21.1 rev 6 (`FEA_template_tables.md` "Final-geometry checks"; rotating mass 216.4 g, per-blade pitching mass 27.76–29.24 g).
- **Spar with the plug:** the root peak falls from 74 to 45 MPa, so the spar is now span-governed. 65.9 MPa gives **FOS 2.28** vs 150 MPa (4.55 vs 300; fatigue 5.05). `optimise_v21_1.py` (`SPAR_PLUG_FOS`) uses it in as-built mode; the s5 chart shows 2.27 because it rounds down.
- **Crank:** the bore chamfer gives no FE gain (it creates a new sharp corner). Values are unchanged: arm ≥ 4.2, pin-exit edge 1.63 (singular), 2.47 at 0.25 mm. The crank-pin coupon test is the gate.
- **Campbell:** the plug's rotating mass lowers the 7.5 N/µm forward whirl from 92.5 to 92.0 Hz. The 2P margin is 10.9 % at 2490 rpm but **9.8 % at 2515 rpm**, the top of 2490 ± 25, which is below the 10 % rule. The 15–30 N/µm frame-4P limit is 10.9 %.
- **Options** (drivetrain-select) and the choice:

| Option | Rated / band | Vibration | T/W central / low edge (505.1 g) | Low edge over 2.625 |
|---|---|---|---|---|
| **(a), chosen (coordinator)** | **2480 ± 25 rpm** (top 2505) | **10.2 %** soft / 11.4 % frame | **2.937 / 2.642** (`optimise_v21_1.py --final --as-built`) | **+0.6 %** (2.646 with the slot trimmed to ≥ 14.0 mm) |
| (b) | 2490 ± 15 rpm (top 2505) | 10.2 % | 2.963 / 2.666 | +1.5 % |

- **Decision (coordinator, 13 Nov): (a).** A ± 15 rpm governor band is a control claim that cannot be verified without hardware; the ± 25 rpm band stays. The cost is T/W margin: the low edge is 2.642, only +0.6 % over the 2.625 floor (≈ 3.3 g of mass). This session had first picked (b) for its larger T/W margin; that choice is withdrawn.
- `design_point.json`: `rpm_rated` / `rpm_limit` **2480**, `governor_band_rpm` 25, `vibration_margin_pct` 10.2, T/W 2.937 / 2.642, thrust 14.55 / 13.09–16.10 N, shaft power 343 W (268–426 W), motor current 61.6 / 75.9 %, belt SF 1.97 / 1.59, throttle 81.6 %, #5200 margin 2.1×.
- **Build trim at 2480 rpm:** the floor needs e_eff ≥ 13.94 mm (CFD sensitivity), so the acceptance window becomes **14.0–14.5 mm** (target 14.0–14.1; the pre-set for 14.0 mm at 2480 rpm is 12.42 mm at nominal compliance, 7/8 turn of the stop above 12.0). At 13.95 mm the low-edge T/W would be 2.626. Reading e_eff to 0.05 mm (≈ 0.2° of top pitch) needs a pitch encoder or a high-speed camera [HYP: method to be confirmed on the rig].
- Loads, torques and the Campbell table elsewhere in §9 and in the kinematics tables were computed at 2490 / 2515 rpm; at 2480 rpm with a 2505 rpm top they are conservative bounds (loads ∝ rpm²).
- §9.3 and the kinematics tables quote loads and torques at 2515 rpm (the old ± 25 rpm top). With the ± 15 rpm band the top is 2505 rpm, so those values remain conservative bounds.
