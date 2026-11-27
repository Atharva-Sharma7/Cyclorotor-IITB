# Eccentric pre-set and limit speed, CAD v21.3, re-run of 26 Nov 2026 (task 2)

**Status.** Done in Python. The CalculiX confirmation decks are prepared but **not run**: CalculiX is not installed, and installing it needs the user's approval (§6).

The preparation notes written during the pause are replaced by this file.

**Result.** The 2756 rpm target (1.1 x 2505 rpm) is **not met** in the +25 % compliance case: 2621-2722 rpm with the pre-set re-trimmed, 2441-2572 rpm with it left at the nominal-compliance value.

At the modelled (nominal) compliance it is met for 15 and 30 N/µm. It is missed by 27 rpm at 7.5 N/µm when e_eff is trimmed to the top of its 14.0-14.4 mm window.

**The required static pre-set is about 11.0-11.6 mm.** This is:
- below the 12.4 mm on drawing 06;
- below the 12.0-12.9 mm range of the adjustable stop.

## 1. Method (`limit_speed.py`)

**Pin force.** F(e) is the mean force of the four rods on the eccentric pin over one revolution, split along the eccentric direction (F_a, which opens e) and across it (F_c).
- It comes from the task-1 model (`../loads/linkage_model.py`), on an e grid from 8.0 to 19.9 mm in 0.05 mm steps.
- The toggle limit is 19.92 mm for the 115.08 mm rod.
- n_ref is 2505 rpm. Inertia, aero and friction all scale with n².
- Aero is the e = 14 CFD mapped by blade azimuth (an approximation away from e = 14).

**Equilibrium,** vector form with an isotropic compliance c and the pre-set along the slot:

    e = e_set cos φ + c s F_a(e),    e_set sin φ = c s F_c(e),    s = (n/2505)²

- The operating point is the first root above the static setting.
- The limit speed is where that root disappears (a fold). It is found by bisection on n.
- The pre-set for a target e_eff at 2495 rpm follows in closed form.

**Cases.**
- Pin-force curves: SF16 (primary) with aero x 1.0, μ 0. This case has the largest mean force along the slot in the design set. Also aero 1.25, aero 0, μ 0.09, U16 and SF14.
- Support: 7.5 / 15 / 30 N/µm, each also at +25 % compliance.
- Trim targets: e_eff 14.0 and 14.4 mm at 2495 rpm.
- The drawing pre-set, 12.4 mm.

**+25 % compliance, two variants.**
- **Re-trimmed:** the build trim (CHANGES.md v21.2 fix 2) brings e_eff back to 14.0-14.4 mm at 2495 rpm with the real compliance. This matches the current build procedure.
- **Untrimmed:** the pre-set is computed for the nominal compliance and kept. This is the project's old rule behind 2980 rpm.

**Solver check.** With the old inputs (LOAD-1, v19 masses, no aero, c 0.043, 2490 rpm), this code reproduces the project's result:
- F(14) = 31.6046 N (auditor 05: 31.604583);
- pre-set 12.393 mm;
- +25 % fold 2980 rpm with the project's 5-rpm grid method, 2983 rpm with bisection;
- nominal fold 3335 rpm (auditor 05: 3342).

## 2. Compliance at the crank pins (mm per N of net rod load)

| Term | 7.5 N/µm | 15 N/µm | 30 N/µm | Source |
|---|---|---|---|---|
| Rotor cage, rigid bearings, Ø4 pins, x 1.01 | 0.02861 | 0.02861 | 0.02861 | Project CalculiX value at 15 N/µm, 0.033576 (`window_v21.json`, `s20x17_5_span70`; c_total 0.041576 minus `C_FRAME` 0.008); minus its spring term 46.72/15000; minus the Ø2-pin artefact 0.00213 (audit A05, CalculiX replica; my Euler-Bernoulli hand value 0.00227). The x 1.01 accounts for the CAD rod loads sitting 1 mm lower than in the deck (estimate) |
| Bearing springs, A2/k | 0.00627 | 0.00313 | 0.00157 | Exact rigid-body superposition for the statically determinate two-bearing support. A2 = a1² + a2² = 46.99 for the bearings at z 269.5 / 339.5 and the load centroid at −33. The same formula reproduces the project's own rigid-to-sprung differences (0.0354 against 0.036 at S20; 0.0062 against 0.006 at S50, FEA_report_v19_netload.md §4.1) |
| Frame + struts | 0.009 | 0.009 | 0.009 | `window_v21.py` `C_FRAME` 0.008 (v20 frame) + 0.001 struts (design_margin_study.md §9) |
| Eccentric pin Ø4, cantilever above the insert boss | 0.00017 | 0.00017 | 0.00017 | Hand formula: four equal loads at h = 18 / 13 / 8 / 3 mm |
| **Total c** | **0.0440** | **0.0409** | **0.0394** | |
| +25 % | 0.0551 | 0.0511 | 0.0492 | |

**Stiffness values against their sources.**
- 15 N/µm is the project's hypothesis for the 6802 / 61804 bearing in series with the frame seat (`window_v21.py`; FEA_report_v19 "[HYP]").
- The 61804 alone is 44-64 N/µm at 100-300 N (`runs/bearing_stiffness.json`).
- The frame seats are 11.8-12.5 N/µm (`frame_kbrg_v21.json`; per auditor 05 this is the v20 frame).
- In series these give about 9.5-10 N/µm, between the 7.5 and 15 cases.
- The separate frame term 0.008 may count part of the seat compliance twice. That is conservative, and it was kept as the project did.

**Agreement with the auditors.**
- Auditor 05's corrected total is 0.0389 (0.0349-0.0462) mm/N.
- Auditor 03's cage 0.0323 + frame 0.009 = 0.0413 mm/N.
- Both are inside or at the edge of the 0.0394-0.0440 range above.

## 3. Results (`limit_speed.json`, `limit_speed_stdout.txt`, figure `eeff_vs_rpm.png`)

Pin-force curve SF16, aero x 1.0, μ 0. Its mean force at e 14 and 2505 rpm is 68.2 N along the slot and −11.2 N across it.

| Support | Pre-set for e_eff 14.0 / 14.4 at 2495 rpm (mm) | e_eff at 2505 / 2515 rpm (14.4 trim) | Limit, nominal c, trim 14.0 / 14.4 (rpm) | Limit, +25 % re-trimmed, 14.0 / 14.4 | Limit, +25 % untrimmed, 14.0 / 14.4 | Target | Verdict |
|---|---|---|---|---|---|---|---|
| 7.5 N/µm | 11.03 / 11.26 | 14.45 / 14.49 | 2788 / **2729** | 2664 / **2621** | 2494 / 2441 | ≥ 2756 | **Nominal: fails at the 14.4 trim, by 27 rpm (−1.0 %). +25 %: fails, by 92-135 rpm re-trimmed** |
| 15 N/µm | 11.24 / 11.48 | 14.44 / 14.48 | 2837 / 2773 | 2701 / **2653** | 2537 / 2480 | ≥ 2756 | Nominal: passes (+17 rpm at 14.4). **+25 %: fails, by 55-103 rpm** |
| 30 N/µm | 11.35 / 11.59 | 14.44 / 14.48 | 2864 / 2797 | 2722 / **2672** | 2562 / 2502 | ≥ 2756 | Nominal: passes (+41 rpm). **+25 %: fails, by 34-84 rpm** |
| Rigid bearings (reference) | | | 2894 / 2824 | 2746 / 2692 | | ≥ 2756 | +25 % re-trimmed fails even with rigid bearings |

**Pre-set for the +25 % re-trimmed case:** 10.30-10.96 mm.

**Other loading cases** (deltas against SF16 aero 1.0 μ 0):

| Case | Change in the limit speed |
|---|---|
| Aero x 1.25 | −5 to −7 rpm (the lowest case) |
| μ 0.09 | +9 to +12 rpm |
| No aero | +27 to +32 rpm |
| CAD 14.5 g blade (SF14) | +34 to +43 rpm |
| Uniform 16.13 g blade (U16) | +146 to +182 rpm |

The skin-and-foam 16.13 g blade governs.

**Drawing pre-set 12.4 mm, left as drawn:**
- e_eff at 2495 rpm is 16.4 mm at 15 N/µm and 16.0 mm at 30 N/µm, far outside the trim window;
- at 7.5 N/µm there is no equilibrium below 2495 rpm: the fold is at 2436 rpm (runaway, risk R39).

**Pre-set hardware.**
- The adjustable stop (M3 set screw) covers 12.0-12.9 mm (design_margin_study.md), which does not reach 11.0-11.6 mm.
- The slot (10-16 mm) does.
- **The stop must reach about 10.3 mm** to cover the +25 % compliance trim.

**Other outputs.**
- **Loop gain** c s dF_a/de at 2495 rpm: 0.35-0.45 for the SF16 cases. That is below 1, so the operating point is stable; the runaway is a global fold.
- **Direction shift** from the across-slot pin force: the effective eccentric turns by −2.2 to −2.5° (μ 0) or −4.2 to −4.9° (μ 0.09) at 2495 rpm. This is a thrust-vector offset to calibrate.
- **Without trim at −25 % compliance**, e_eff at 2495 rpm is only 13.0-13.5 mm, below the window. The trim gate is needed in both directions.

**What would meet 2756 rpm** (SF16, aero 1.0; bisection in `limit_speed.json` "requirement"):

1. **Compliance.** The real compliance must be at most 0.0421 mm/N (trim top 14.4) or 0.0464 mm/N (trim 14.0).
   - To cover +25 % model uncertainty, the modelled compliance must be at most 0.0337 / 0.0371 mm/N. That is 18 % / 9 % below the 15 N/µm value.
   - Stiffer bearings alone cannot reach it: rigid bearings give 0.0378.
   - From the project's own sweep (`window_v21.json`), a 20 x 17 shaft saves 0.0035 mm/N (−8 %) but adds about 7.6 g of shaft. That would use up the 2.1 g T/W spare.
2. **Measure the compliance and narrow the trim window.**
   - Measure c before the first spin with the static pull test of design_margin_study.md: pull the pin carrier with a known load and read the hub shift with a dial gauge. This removes most of the ±25 %.
   - Then trim to e_eff 14.0-14.2 mm. At nominal compliance this gives 2758 rpm at 7.5 N/µm, 2804 at 15 and 2830 at 30.
   - Each 0.1 mm of e_eff costs about 15-17 rpm of limit speed.
3. **113.5 mm rod.** It reduces the mean pin force by 8 % and moves the toggle out to 21.5 mm.
   - Inertia only, +25 % re-trimmed: 2784-2861 rpm (14.4) and 2835-2919 rpm (14.0). It would meet 2756 at every stiffness, before aero is added.
   - On the 115.08 mm rod, aero lowered the limit by about 20-30 rpm.
   - `limit_speed_rod1135.py` takes the rod1135 CFD npz once it exists.
4. **Lower speed band.** This does not work: the worst +25 % case (2621 rpm) would need a 2383 rpm top speed, below the 2467 rpm the low-edge T/W needs.
5. **Margin over the watchdog.** The 1.1 x rule is the team's own design rule. Even the worst re-trimmed +25 % case (2621 rpm) is 4.2 % above the 2515 rpm watchdog trip. The untrimmed +25 % case (2441 rpm) is below the operating band. This is why the static compliance test and a stepped trim from a low pre-set are needed.

## 4. Comparison with earlier values

| Quantity | Report (v21.1) | Audit, 22 Nov | This re-run |
|---|---|---|---|
| Static pre-set | 12.4 mm | about 11.5-12.1 mm | **11.0-11.6 mm** at nominal compliance (14.0-14.4 mm at 2495 rpm); 10.3-11.0 mm at +25 % |
| Limit speed, +25 % compliance | 2980 rpm (untrimmed rule; LOAD-1 masses, no aero; c 0.043) | about 2390-2960 rpm | **2441-2572 rpm** on the untrimmed rule; **2621-2722 rpm** re-trimmed |
| Limit speed, nominal | > 3000 (3335-3346) | 2653-3265 rpm | 2729-2864 rpm |

**Why the limit speed fell** from 2980 rpm (old rule):
- **Pin force:** at the same speed the mean force along the slot is 1.80 times the old value. The old 31.6 N at 2290 rpm is 37.8 N at 2505 rpm; the new value is 68.2 N. The causes are current masses (16.13 g skin-and-foam blade, 2.71 g pins, rods with mass) and the CFD aero.
- **Compliance:** 0.0394-0.0440 mm/N against 0.043 (Ø4 pins lower it; the springs are bracketed).

## 5. Checks

1. **Old project result reproduced** (§1).
2. **Spring superposition.** It reproduces the project's CalculiX rigid-to-sprung differences (§2).
3. **Pin-force model.** Task-1 verification (`../loads/checks_loads.json`): Newton-Euler residuals 1e-9, energy 4e-8, LOAD-1 limit case within 2e-7 N.
4. **Equilibrium.** e_eff at 2495 rpm returns the target (14.0 / 14.4 mm) for every trimmed case, and the fold agrees with c s dF/de → 1 at the fold point.
5. **Stiffness values** against their sources: see §2.

## 6. CalculiX decks: prepared, not run (`ccx_decks/`)

`make_decks.py` imports `tools/fea/cage_netload.py` read-only (its `static_case` writes into the repository and is not called). It writes 8 decks:
- support 7.5, 15 and 30 N/µm and rigid;
- net rod load 0 and 35 N;
- 2505 rpm, belt 100 N.

**v21.3 changes** against the project deck:
- shaft 20 x 17.5;
- spar wall 0.8;
- crank pins `SECTION=CIRC` **4** (diameter);
- rod load nodes at the CAD 684ZZ centres, z −25.5 / −30.5 / −35.5 / −40.5;
- crank mid-plane −17.25;
- bearings at 269.5 / 339.5.

**Generator check.** With the v19f settings it reproduces the archived `runs/netload/st_S50_F35_B100_k15000_2290_v19f.inp` line for line (numerically).

**Parser check.** `post_decks.py --check` reads the archived .dat and returns the stored pin displacement exactly.

**What the runs will compute:** c_cage = −(u_pins(35 N) − u_pins(0)) / 35 for each support case. That replaces the superposition, the 0.00213 pin artefact and the x 1.01 z estimate in §2 with direct CalculiX values.

**To run** (WSL, `OMP_NUM_THREADS=2`, one job at a time): `bash run_decks.sh` from `ccx_decks/`, then `python -P -E -B post_decks.py`, then re-run `limit_speed.py` with the new c values.

## 7. Files

| File | Content |
|---|---|
| `limit_speed.py` → `limit_speed.json`, `limit_speed_stdout.txt`, `eeff_vs_rpm.png` | Main analysis |
| `limit_speed_rod1135.py` → `limit_speed_rod1135.json` | 113.5 against 115.08 mm rod, inertia and friction only; takes `--aero <npz>` later |
| `ccx_decks/make_decks.py`, `run_decks.sh`, `post_decks.py`, `*.inp` | CalculiX confirmation, not run |

## 8. Limitations

1. **Compliance comes from earlier runs.** It is the project's CalculiX beam model at 15 N/µm, corrected by superposition and by the audit's pin artefact. The decks in §6 confirm it.
   - The stationary side beyond the pin bending is not modelled: insert, slot and set-screw contact, 6800 tilt and clearance, and the lower plate. It adds compliance and lowers the limit speed.
   - Free play (61804 clearance 0.02-0.10 mm, turntable bearing up to about 0.07 mm; auditor 05) shifts e_eff without load. The rig trim covers it.
   - Measure the total with the static pull test.
2. **The thrust counter-shift is not credited.** The thrust pushes the rotor towards the eccentric and reduces e_eff (auditor 05: 0.22-0.28 mm at rated). Leaving it out is conservative.
3. **Aero away from e = 14 is approximate.** At other e the e = 14 CFD is used. Near the fold (e 16-17 mm, top pitch above +55°) the real aero is unknown (stall). Aero changes the limit by only about 30 rpm here.
4. **Blade-mass sensitivity is large.** The uniform 16.13 g blade gives 145-182 rpm more than the skin-and-foam one. Measure the blade's chordwise CG and pitch inertia.
5. **Quasi-static and isotropic.** The frame anisotropy (3 standoffs, motor arm), vibration and transients are not modelled. A fold is a static loss of equilibrium; dynamic overshoot during a speed transient would reach it earlier.
