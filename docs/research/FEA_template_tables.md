# Structural Evidence for the Report Template (CAD v20)

## Design point S / CAD v21 update (2026-11-13): read first
CAD v21 = v20 final + design point S (`design_margin_study.md`):
- 2400 rpm rated;
- shaft 15 × 11.5;
- spar 8 × 6.4 (M3);
- crank 10 × 4.5;
- M1 standoffs;
- 477.4 g.

**ESC:** iFlight BLITZ E55 Single (55 A continuous, 4.7 g). 24.1 A at S = 44 % of rating (`component_selection.md` §3a).

**Campbell at S** (`cage_netload.py final` with v21 parameters, `netload_final_S.json`; figure `campbell_S.png`):
- 1P margin ≥ 86 % and 4P ≥ 23 % around 2400 rpm.
- **2P fails: the cage forward-whirl image (74–79 Hz) sits on 2P (80 Hz) at 2400 rpm**, with margin 1.8 % (rigid bearings) to 7.2 % (15 N/µm).

**Support stiffness bracket** (`tools/fea/bearing_stiffness.py`, `runs/frame_kbrg_v21.json`):
- Hertz radial stiffness of the bearings: 6802 54–73 N/µm and 61804 57–77 N/µm at 200–500 N.
- In series with the calibrated frame (12.5 N/µm at the lower seat, 11.8 N/µm at the upper), this gives ≈ 10 N/µm nominal.
- **Justified bracket: 7–14 N/µm.** The earlier 30 N/µm and rigid-support cases are not physical for this frame and are dropped.

**Safe-rpm window** (`tools/fea/window_v21.py`; mode tracks rebuilt by continuity; evaluated at 7.5 and 15 N/µm):
- `safe_rpm_window_v21.png`: v21 as built has no window containing 2400 rpm. Margin at 2400 is 11.8 % / 7.2 % (7.5 / 15 N/µm).
- **Recommended fix (handover "v21.1 update"): 20 × 17 CFRP shaft on SKF 61804-2RS1, bearing span unchanged at 50 mm.**
  - Window 2 350–2 450 rpm (`safe_rpm_window_*_bracket7-15.png`); 2400 rpm margin 13.5 % / 12.0 %.
  - No fold below 3 000 rpm, nominal or at +25 % compliance.
  - Shaft 47 MPa at the 60 N design load → FOS ≈ 3.2; 61804 L10 ≈ 1.3 × 10⁴ h, s0 7.1; pre-set 12.6 mm.
  - ≈ +31 g → ≈ 509 g, T/W ≈ 2.66 / 2.60 (best / low-end thrust).
  - It is the lightest option that meets all four targets: window containing 2400 rpm, ≥ 13 N, fold robust at +25 % compliance, shaft FOS ≥ 2. The span-70 alternative (20 × 17.5) gives 2 300–2 500 rpm for +35 g.
- Option table, CAD parameters and the other mass levers: in the handover.
- **v21 as built also misses the fold-robustness target:** 2 595 rpm at +25 % compliance, against 2 640.

**Lower-spider boss, refined sub-model** (`tools/fea/boss_submodel.py`):
- Model: cut from the v20 STEP, skin / core / skin + 0.5 mm doubler; bonded iglidur bushing; 123.6 N at 2400 rpm (M3 spar); C3D10.
- **The hole-edge peak is a bimaterial-corner singularity.** It keeps rising as the mesh is refined (bonded: 138 → 152 → 143 MPa; pin-bearing: 192 → 213 → 215 MPa), so it is not a design value.
- **The design measure is the Whitney–Nuismer point stress:** max principal at d0 = 1 mm from the hole edge. The 2 mm average stress (a0) is also reported.
- Three load-transfer cases, each at three mesh levels (h = 0.4 / 0.2 / 0.14 mm at the hole; 47 k–274 k nodes; `runs/boss/boss_convergence.json`):

| Case | Skin point stress d0 (MPa) | Change, last two levels | Skin average stress a0 (MPa) | Doubler point stress (MPa) |
|---|---|---|---|---|
| Bushing bonded, no potting (as designed) | 33.7 / 32.2 / 34.2 | +6 % | 29.6 / 33.5 / 39.5 | 8.7 / 8.9 / 9.0 |
| Bushing bonded + potted core insert | 14.3 / 13.5 / 13.9 | +3 % | 13.2 / 11.7 / 12.8 | 6.3 / 6.3 / 6.3 |
| **No bushing bond: pin bears on the skins (worst case)** | **41.7 / 37.8 / 40.0** | +6 % | 42.3 / 50.7 / 62.8 | 20.0 / 21.5 / 20.8 |

- **True FOS, worst case** (pin bearing; highest value at any level):
  - point stress 41.7 MPa → **FOS 7.2** against the 300 MPa knock-down strength and **3.6** against the 150 MPa screen;
  - average stress 62.8 MPa (h 0.14) → FOS 4.8 / 2.4.
  - The a0 average keeps rising with refinement in the pin-bearing case because the averaging line starts at the singular hole edge. The point stress, which does not sample that edge, stays within ±6 %.
- **As designed** (bonded bushing): point stress ≈ 34 MPa → FOS ≈ 8.8 / 4.4.
- **No doubler change is needed:** every case has FOS ≥ 2 against the 150 MPa screen. A potted core insert would halve the skin stress (≈ 14 MPa) if a further margin is wanted, but it is not required.
- Bearing pressure on the skins is 7.4 MPa, well below the bearing strength of woven CFRP (> 300 MPa [HYP, typical]). The bushing shear peak is 18 MPa (p99 4.6 MPa) at h 0.14.

**Upper-spider boss, refined sub-model** (`BOSS_SIDE=upper python tools/fea/boss_submodel.py`; `runs/boss_upper/boss_convergence.json`):
- Model: cut from the CAD v21 STEP upper spider (z 258–265, 0.5 / 6 / 0.5 sandwich [same layup as the lower, HYP]), hole r 5.55 at (110, 0). **No doubler**, as built. Bonded iglidur bushing; C3D10; three mesh levels (40 k–243 k nodes).
- Load: blade centrifugal only (no rod reaction at the upper spider), plus the spider's own centrifugal load. The runs used **81.2 N at 2445 rpm**, the load behind the optimiser's p99 1.997.
- **Final point (2490 rpm, 84.2 N):** both loads scale with rpm² and the model is linear, so every stress is ×(2490/2445)² = **1.037** exactly. The shaft / span change (20 × 17.5, span 70) does not load the upper bosses.

| Case | Skin point stress d0 at 2445 rpm (MPa), h 0.4 / 0.2 / 0.14 | Change, last two levels | At 2490 rpm (MPa) | FOS vs 150 / 300 MPa at 2490 rpm |
|---|---|---|---|---|
| Bushing bonded (as designed) | 32.3 / 30.2 / 29.3 | −3 % | 30.4 (worst level 33.5) | **4.9** (4.4) / 9.9 |
| **No bond: pin bears on the skins (worst)** | 55.3 / 50.7 / 49.7 | −2 % | 51.6 (worst level 57.4) | **2.9 (2.6)** / 5.8 |

- **The coarse-model p99 of 1.926 (−3.7 %) was conservative.** The converged point stress gives FOS ≥ 2.6 against the 150 MPa screen even in the worst case. **No local fix is needed** (0 g).
- Two cross-checks against a p99-type measure:
  - Bonded case, skin vM p99.9 within 8 mm of the hole: 72.9 → 57.0 → 55.1 MPa, ×1.037 = 57 MPa → FOS 2.6.
  - Pin-bearing case, 2 mm average stress: rises with refinement (53.5 → 67.7 → 88.8 MPa), as at the lower boss, because the averaging line starts at the singular edge. At the finest level it is 92 MPa at 2490 rpm → FOS 3.3 against 300 MPa, 1.6 against 150. The converged point stress is the design value.
- Bushing shear peak 13.8 MPa at 2490 rpm (bonded case, h 0.14).


## v20 update (2026-11-13): read this before the v19 tables below
CAD v20 as built (`cyclorotor_v20.lsp`, `cad/cyclorotor_v20.stp`):
- 3 CFRP 5 × 3 struts, from a cartridge-top Al collar to Al feet on the standoff tops;
- motor pad 46 mm wide, 0.5/10/0.5;
- lower plate 0.3/12/0.3 (L10);
- one-face 0.5 mm doublers on the 4 lower-spider bosses;
- Ø4 hardened crank pins with 684ZZ;
- rods 2 mm (L12), cuts L9–L15;
- **module 474.7 g → T/W 2.58 at 12 N** (v20.1 re-export with the pad-root fix: **468.4 g → T/W 2.61**).

**Model correction (applies to every frame number in this file):**
- The beam frame model gave the CFRP/Rohacell sandwich plate arms the transverse-shear and twisting stiffness of a solid section.
- A layered skin/core/skin solid model of the real plate outline (`tools/fea/plate_solid.py`, C3D15, 36 k nodes, mass check 24.9 g vs CAD 25.1 g) gives the true hub tilt stiffness:

| Plate | Layered tilt stiffness (N·m/rad) | Beam model (N·m/rad) | Ratio |
|---|---|---|---|
| upper 0.5/5/0.5 | 197 | 366 | **0.54** |
| lower 0.5/8/0.5 | 394 | ≈ 880 | 0.45 |
| lower 0.3/12/0.3 | 531 | ≈ 1 100 | 0.48 |

- The frame beam model (`tools/fea/frame_opt.py`) is now run with the plate modulus scaled by these factors ("calibrated").
- Consequences:
  - **The v19 plate as drawn is worse than reported below**: 0.50 mm/N (not 0.27), and frame modes at **39 Hz (on 1P)** and 119 Hz (in the 4P band).
  - **The 0.5/8/0.5 lower plate first planned for v20 would only reach 164 Hz (2 % from 4P). L10 (0.3/12/0.3) is required: 188 Hz, 17.7 %.**

| Item (v20 as built, calibrated) | Value | Requirement | Status |
|---|---|---|---|
| Frame compliance at the rods (worst of 4 directions) | 0.0080 mm/N | — | |
| Total compliance (shaft 0.076 + frame) | 0.084 mm/N | ≤ 0.104 (fold ≥ 2 520 rpm) | ✓ |
| Slot pre-set for e_eff = 14 mm at 2290 rpm | **11.3 mm** | 10–16 mm | ✓ |
| Fold speed (pre-set) / with +25 % compliance | **2 640 / 2 360 rpm** | ≥ 2 520 / > 2 290 | ✓ |
| Frame modes | 188, 190, 374, 384 Hz | ≥ 10 % from 1P/2P/4P over 1 700–2 400 rpm | ✓ (min 17.7 %) |
| **Motor pad under belt pull, as built** (layered solid `pad_v20.py`, hub held by the struts) | **pad tilt 20° at 130 N (15° at 100 N), pulley lean 19 mm, plate skins ≈ 970 MPa** | tilt ≤ ≈ 0.25–0.5° (timing-belt alignment) | **✗ fails.** The 11 mm pad starts at r 26 and butts against the 6 mm hub, so its top skin ends free and the root moment goes through soft core |
| **Motor pad with the fix** (PAD_R0 26 → 14.5 bonded to the cartridge OD; cartridge flange covering the motor side; Rohacell-200-class root insert to s = 42 mm, ≈ +2.5 g) | **tilt 0.26° at 130 N (0.20° at 100 N), lean 0.23 mm**; pad skin 44 MPa; core transverse shear p99 0.2 MPa (Rohacell 51 strength ≈ 0.8 MPa) | as above | **✓ (sent to cad-v20).** Without the dense root insert the Rohacell 51 root sees p99 8.6 MPa shear |
| **Motor pad, CAD v20.1 as built** (re-export 00:30, 468.4 g: pad bonded round the cartridge OD over 11 mm; 4th lug pair 10 × 23 mm at 30° on the pad skins; 90/330° lugs recessed; `MotorPadRoot` dense core to s = 42) | **tilt 0.21° at 100 N / 0.28° at 130 N, lean 0.19 / 0.25 mm**; pad skin p99 35–45 MPa (max 69–90); root-insert shear p99 0.23–0.30 MPa (max 2.9); Rohacell 51 pad core p99 0.19 MPa | tilt ≤ ≈ 0.25–0.5° | **✓ PASS.** Condition: the lug pairs are rigid parts of the cartridge, bonded to the pad skins. If the lugs were free plates, the tilt would be ≈ 1.25° (checked) |
| Strut axial force / Euler SF | 252 N / 3.3 | SF ≥ 3 | ✓ |
| Upper plate / pad / strut stress | 11 / 25 / 25 MPa | < 150 / 1.23 | ✓ |
| Rotor Campbell, bearings 15 N/µm (`netload_final_v20.json`) | 1P ≥ 61 %, 4P ≥ 14 % in band; 2P crossing at ≈ 1 880 rpm (0.9 %); at rated 1P 68 % / 2P 16 % / 4P 29 % | | 2P crossing on spin-up only |
| 6802 L10 (mean 31.6 / peak 45.5 / design 60 N + 130 belt) | 1 737 / 844 / 370 h, s0 2.14 | ≥ 500 h at the peak | ✓ |
| Shaft (rotating bending) | 71.5 MPa at 35 N, 120 MPa at the design load | 150 screen | FOS 2.1 / 1.25 |
| Lower-spider boss (one-face 0.5 mm doubler, membrane share ×0.67) | peak 207 → **≈ 138 MPa**, p99 102 → ≈ 68 MPa [CALC from the v19 FEA] | 150 | FOS 1.09 (peak) / 2.2 (p99). One-sided doubler: check the bending eccentricity on a boss coupon |
| Crank + Ø4 hardened crank pin + 684ZZ [FEA `crank_v20`, rod 39.5 N] | pin **120 MPa** (p99 87); crank 82 MPa (was 161 with Ø3); pin tip 0.13 mm (≈ 0.3° pitch) | Goodman ≥ 2 | **pin FOS ≈ 5.5, crank FOS ≈ 3.2** ✓ |
| 684ZZ (4 × 9 × 4, C 0.54 kN), crank end, oscillating | L10 ≈ 9 100 h at 68 N | ≥ 500 h | ✓ |
| Rods 6 × 2 CFRP (L12) | Euler P_cr ≈ 330 N vs 39.5 N | SF ≥ 3 | SF 8.3 ✓ |

v20 figures (`docs/research/figures/fea_template/`, data `stats_v20.json`):
- `v20_pad_asbuilt_vm/disp.png` (the v20 failure), `v20_pad_fixed_vm/disp.png` (the fix as specified) and `v20_1_pad_asbuilt_vm/disp.png` (**final v20.1 as built**);
- `v20_frame_vm/disp.png` and `v20_frame_mode1..2.png` (188 / 371 Hz);
- `v20_cage_vm/disp.png` and `v20_cage_mode1..4.png` (62.4 / 95.8 / 247.9 / 275.4 Hz, rotating frame);
- `v20_crank_vm/disp.png`;
- `frame_opt.csv` (mass vs compliance / fold / modes table).

Note: the von Mises peaks in core elements next to skins or the Al regions in the layered models are interface artefacts. The core is judged on transverse shear (txz, tyz), as above.

Minimum-mass study (`docs/research/figures/fea_template/frame_opt.csv`, `runs/frameopt/frame_opt*.json`): the v20 strut configuration is the lightest that meets the requirement. Alternatives:
- **Plate-only stiffening fails:** even a 0.3/28/0.3 upper plate reaches only K = 2 023 N·m/rad, which gives 0.048 mm/N.
- **Two struts** are anisotropic and buckle. Struts **thinner than 5 × 3** (4 × 2, 4 × 3) buckle (SF 0.9–1.5).
- **A motor strut instead of the pad** saves 1.5 g but triples the pulley lean.
- **0.3/14/0.3 upper plate + pad (M2):** −3.6 g, same compliance and modes; it adds 8.6 mm to the plate thickness.
- **6 × 5 standoffs (M1):** −11.3 g, no change in compliance or modes in this model, because the struts anchor at the standoff tops / vehicle mounts.

---

# CAD v19 final tables (kept for the record; frame rows superseded above)

Date: 2026-11-12. Geometry is CAD v19 as frozen (`handover/bom-manufacturing.md`):
- 6802 pair with centres 50 mm apart in a 55 mm cartridge hung 8 mm below the upper plate, bearings at z = 269.5 and 319.5 (L8);
- blade shell 14.5 g, 2 × 93 gsm skin (L1);
- upper hub OD 23 (L4);
- slotted Al eccentric insert, e = 10–16 mm;
- 7075 pinion (L3);
- module 465.5 g, rotating 198.7 g.

All loads are at the rated **2290 rpm**.

Tags:
- **[FEA]** CalculiX run (file named in the row);
- **[CALC]** hand or post-processing calculation;
- **[HYP]** assumed value to be verified.

Scripts:
- `tools/fea/template_fea.py`: blade, spiders, crank, eccentric pin, frame;
- `tools/fea/cage_netload.py final`: rotor cage, shaft and Campbell;
- `tools/fea/post_final.py`: bearings, compliance and Campbell margins;
- `tools/fea/render_template.py`: the figures and per-set stress percentiles.

Runs are in `tools/fea/runs/template/` and `tools/fea/runs/netload/*_v19f*`. Numbers are in `docs/research/figures/fea_template/stats.json`, `final_summary.json` and `campbell_2P.csv`. CalculiX ran with at most 2 threads; the CFD production run was not touched.

> **Margins that drop: read this first.**
> 1. **Frame (new finding):** the v18/v19 upper side plate is far too flexible against the rod-resultant couple.
>    - The cartridge tilts 0.051 rad (2.9°) at the design load.
>    - The frame adds 0.27 mm/N of rotor shift at the rods, 3.3 × the shaft's own 0.081 mm/N.
>    - With that plate, keeping e_eff = 14 mm at rated would need a slot pre-set of ≈ 3 mm. That is outside the 10–16 mm slot and not credible.
>    - **Design action:**
>      - three CFRP struts from the cartridge top to the standoff tops, plus a 46 mm-wide motor pad with a 10 mm core;
>      - this gives frame compliance 0.005 mm/N, slot pre-set 11.3 mm and fold speed 2 630 rpm (+15 %).
>      - Cost ≈ +20 g [CALC est.], so **T/W drops from 2.63 to ≈ 2.52**.
> 2. **2P resonance (C-15):** 2P crosses the rotor forward-whirl image at ≈ 1 880–2 000 rpm. Margin there is 0.5–2.3 %; at rated it is 11.5–15 %. This is a spin-up crossing, not a dwell.
> 3. The **lower spider boss** peak is 207 MPa (p99 102 MPa) against the 150 MPa screening allowable. Add a local doubler.
> 4. The **Ø3 crank pin** reaches 273 MPa (FOS 2.4 on assumed hardened-dowel data). Its 0.26 mm tip deflection is a ≈ 0.6° pitch error.
> 5. **Frame lower-plate mode at 162.5 Hz** (lower plate with the ≈ 40 g turntable + servo; present in v18 too) is only **6.4 % above 4P at rated** and crosses 4P at ≈ 2 440 rpm.
>    - Action: lower-plate core 5 → 8 mm, about +1.5 g. The estimate is f ∝ skin separation, so ≈ 250 Hz [CALC est.].
>    - Confirm with the frame tap test.

---

## 1. Structural model setup

| Component | Model / mesh | Loads (2290 rpm) | Constraints / BCs | Materials (source) | Failure criterion |
|---|---|---|---|---|---|
| **Blade** (new) | 3D solid, NACA 0015, c 70, span 250. Skin 0.19 mm (1 element through), Rohacell core, 8 × 6 spar, extruded **C3D15** quadratic wedges. **60 758 nodes / 21 288 el.** `runs/template/blade.*` | Centrifugal (`CENTRIF`) with the blade at its pitched position (gives the CG-offset moment). Pitch acceleration θ̈ = 28 860 rad/s² and pitch-rate body forces. LOM-1 aero force 9.2 N near the pivot. All at the azimuth of the largest pivot moment, 0.95 N·m (LOAD-1, v19 blade: az 178°, θ −26.2°) | Spar end at the crank (z = 0): x, y fixed (pitch held by the crank). Far end: mean x, y = 0 by `*EQUATION` (pitch free). One node in z | Woven CFRP skin: E 60 GPa, ρ mass-matched to 14.5 g CAD shell [HYP, T300 class]. Rohacell 31 IG-F: E 36 MPa (Evonik TDS, `component_catalog.csv`). Spar CFRP: E 110 GPa | vM against woven 300 MPa (600 × 0.5 knock-down) and 150 MPa fatigue screen (FEA v16 §composite). Foam against 0.4 MPa (TDS). Tip twist < 1° |
| **Shaft + rotor cage** | Beam cage (B32R, expanded): shaft, spiders, spars, Ø3 crank pins. **549 nodes / 282 beams.** `runs/netload/st_S50_*_v19f` | Centrifugal; thrust 12 N; torque 0.93 N·m; 46 N self-cancelling rod pulls; **net rod resultant 35 / 60 N** at the crank pins; belt 100 / 130 N at the pulley | 6802 at z 269.5 / 319.5: rigid, or 15 N/µm radial springs [HYP] | CFRP 110 GPa; 7 mm sandwich spiders equivalent (FEA Part 3) | vM against 150 MPa screen (rotating bending) / 240 MPa UD R = −1 [HYP]. 6802 ISO 281 L10 ≥ 500 h, s0 ≥ 1.5 (SKF 61802: C 1.9 kN, C0 1.1 kN) |
| **Hub / spiders** | v18 STEP lower spider, C3D10, **55 225 nodes / 28 713 el.** 7 mm sandwich as an equivalent membrane solid: E_eq 7.14 GPa, **skin = 7 × reported**. `runs/template/spider_*` | Own centrifugal + boss load radial outward. **Lower: 118.9 N** (76.8 N blade + spar centrifugal + 42.1 N rod reaction). **Upper: 76.8 N** | Hub bond footprint fixed: r ≤ 13.5 (lower), **r ≤ 11.5 (upper, L4)** | CFRP QI skins, E 50 GPa | Skin vM against 150 MPa open-hole/fatigue screen (FEA v16 §1) |
| **Frame** | Beam (B32R): 2 sandwich plates (t_eq 4.5 × 20), 3 standoffs, cartridge, motor post; variants v18 / core 10 / core 15 / struts / struts + pad. **340 nodes / 172 beams.** `runs/template/frame_*` | Rotor → frame: minus the 6802 reactions (60 N net, belt 130 N); motor belt reaction; pin load 60 N + 1.6 N·m on the lower plate; 3 g lateral on lumped masses. "Unit" case: 35 N net only (compliance) | Both plates bolted (6 bolts, all DOF) | Sandwich E 50 GPa; CFRP tube 110 GPa; Al 70 GPa | Plate skin vM (×1.23, FEA v16) against 150 MPa; compliance at the rods ≪ shaft; f1 outside 1P/2P/4P |
| **Crank + crank pin** | OCC solid, C3D10, **32 162 nodes / 19 515 el.** 7075 crank 10 × 4, 25 c-c, bonded Ø3 steel pin down to the lowest rod (20.5 mm lever). `runs/template/crank.*` | Rod force **39.5 N** (LOAD-1 max at 2290 rpm, v19) along the rod at the pin tip; centrifugal | Spar bore fixed | 7075-T6: Sy 503, Su 572, Se 159 MPa @ 5 × 10⁸ (quickparts, catalogue). Steel dowel: E 210 GPa, Se ≥ 400 [HYP] | Static vs Sy; Goodman fatigue (T_rod −3.4 … −39.5 N, R ≈ 0.09) |
| **Eccentric pin + turntable** | OCC solid, C3D10. PA-CF disc r 27.2 × 4, Ø5 steel pin; **as built** (pin in 4 mm PA-CF, 18 895 nodes) and **v19 Al insert** Ø12 × 8 (17 310 nodes). `runs/template/ecc_*` | 60 N design resultant along the eccentric, split over the 4 rod levels (v19 mean 31.6 N, peak 45.5 N) | Bearing seat annulus (r ≤ 9.5) fixed; pinion mesh point held tangentially | PAHT-CF: E 3.86 GPa XY, σ 92 XY / 47 Z MPa (Bambu TDS). 6061-T6: Sy 276, Se ≈ 96. Steel dowel | PA-CF static vs 92 MPa, fatigue screen 0.4 × 92 = 37 MPa [HYP]; Al Goodman; pin vs 400 MPa |
| **Rods** | Hand calc (two-force members) | 39.5 N compression | Pin-pin | CFRP strip 6 × 3, E 110 GPa [HYP] | Euler buckling SF ≥ 3; eye bearing / net tension |

## 2. Results

| Component | Critical load case | Max stress | Max deflection | FOS | Design action |
|---|---|---|---|---|---|
| **Blade: skin** [FEA] | 2290 rpm, max pivot moment 0.95 N·m + aero 9.2 N | **33.8 MPa** (p99 32.1, median 14.6) | 1.26 mm; **tip twist 0.58°** | **8.9** static (300 MPa); **4.4** fatigue screen (150 MPa) | None. The twist is below the 1° limit but 10 × the hand estimate (0.06°): measure GJ on the first blade (coupon / twist test) |
| Blade: spar 8 × 6 [FEA] | same | **53.0 MPa** (p99 46.4) | (bending in the blade) | **2.8** vs 150 screen (Tsai–Wu ratio ≈ 4, FEA v16) | None |
| Blade: core [FEA] | same | median **0.02 MPa**; p95 4.0 / max 20.9 MPa only in distorted skin-interface elements (mesh artefact: 20.9 MPa would need 58 % strain) | — | **20** on the median (0.4 MPa) | None; core shear not resolved by this mesh, so it is covered by the coupon test |
| **Shaft 15 × 13** [FEA] | 60 N net + belt 130 N, sprung bearings (design) / 31.6 N mean (v19 nominal) | **116.3 MPa** (p99 105) rotating bending; ≈ 61 MPa at 31.6 N | Rotor cage **4.67 mm** at 60 N (crank level). Shift per N: 0.081 mm/N (shaft + bearings) | **1.29** (150 screen) / **2.06** (240 UD) at 60 N; **2.5 / 3.9** at the mean | Al sleeve / bonded bearing seat (no fretting). Stiffness governs, not strength (§3) |
| **Main bearings 6802** [CALC + FEA statics] | 31.6 N mean / 45.5 N peak / 60 N + belt 130 N | P = 306 / 390 / 513 N | — | **L10 1 737 / 844 / 370 h; s0 3.6 / 2.8 / 2.1** | 50 mm spacing kept |
| **Hub: lower spider** [FEA] | 118.9 N per boss + own centrifugal | skin **207 MPa** at the loaded half of the bushing hole; **p99 102 MPa** | 0.50 mm | **0.72** (peak) / **1.47** (p99) vs 150 screen; ≈ 1.45 static on the peak (300 MPa = 600 × 0.5) | **Local 2-ply doubler** (Ø25) at the four bosses, +≈ 1 g [CALC est.]. The flanged bushing spreads the real load more than the half-hole node load modelled here |
| Hub: upper spider, **L4 hub OD 23** [FEA] | 76.8 N per boss | skin **140 MPa** (p99 71); **bond-edge region ≤ 3.9 MPa** (r < 15.5) | 0.40 mm | **2.1** (p99) / 1.07 (peak) | L4 accepted: the hub-edge stress is lower than with OD 27 (7.7 MPa), the peak stays at the bosses; bond 0.67 MPa vs 5 MPa (`bom-manufacturing.md`) |
| **Frame: v19 as drawn** [FEA] | Rotor reactions (60 N net, belt 130 N) + pin load + 3 g | plate beam 104.7 MPa → **skin 129 MPa** | **cartridge tilt 2.9°**; cartridge top 2.2 mm | **1.16** (strength) | **Stiffness fails** (0.27 mm/N → eccentricity runaway, §3) |
| **Frame: + 3 struts + motor pad** [FEA] | same | plate 8.3, motor pad 19.8, strut 17.5 MPa (beam) | **0.44 mm**; frame compliance **0.005 mm/N**; f1 **162.5 Hz** (lower-plate mode, see §3) | **6.2** (pad skin vs 150) | **Adopt for v19:** 3 × CFRP tube 5 × 3 (buckling SF ≈ 4), cartridge-top collar to standoff tops; motor pad 46 mm wide, 10 mm core. ≈ +20 g (`frame_struts_pad_*`) |
| **Pitch linkage: crank 7075** [FEA] | Rod 39.5 N at the pin tip + centrifugal | **161 MPa** peak at the pin junction (p99 32) | crank-pin tip **0.26 mm** | **3.1** static; **1.6** Goodman (σa 74, σm 87) | Keep 10 × 4 |
| Pitch linkage: **Ø3 crank pin** [FEA] | same; 20.5 mm lever (lowest rod) | **273 MPa** (p99 222; hand 305 MPa) | 0.26 mm → **≈ 0.6° pitch error** | **2.4** Goodman with a hardened dowel (σa 125, σm 148; Se 400, Su 1 500 [HYP]) | Specify hardened Ø3 dowel (≥ 50 HRC). Option Ø4 (stress × 0.42, deflection × 0.32, +3.4 g) if the pitch error matters on the rig |
| Pitch linkage: rods 6 × 3 CFRP [CALC] | 39.5 N compression | eye 1.6 MPa bearing, 3.3 MPa net tension (MR85 in R6 eye) | — | **28** Euler (P_cr 1 108 N) | None |
| Pitch linkage: **eccentric pin Ø5** [FEA] | 60 N design resultant | **84.7 MPa** as built / **50.2 MPa** with insert | 0.40 / **0.12 mm** | **4.7 / 8.0** vs 400 MPa | Hardened dowel in the Al insert |
| Pitch linkage: **turntable insert** [FEA] | same | PA-CF **39.2 MPa** (p99 18.9) as built; with insert PA-CF **12.3**, Al insert **113 MPa** peak at the bonded pin corner (p99 49) | 0.18 / 0.06 mm (turntable) | as built: 2.3 static, **0.94** fatigue screen ✗. Insert: PA-CF **7.5 / 3.0**; Al **2.4** static; Goodman ≈ 2.2 (mostly steady load: 31.6 N ± 13.8) | **Al insert adopted (v19)**. 7075 pinion Lewis 47 MPa, SF 3.4 (L3) |

Turntable torque demand (v19 blade): ±0.126 N·m, zero mean [LOAD-1]. XL330 margin > 15 × (C-4).

## 3. Stiffness, eccentricity runaway and dynamics (CAD v19 final)

| Item | v19 as drawn (v18 plate) | Plate core 10 mm | Plate core 15 mm | **Struts (+ pad)** |
|---|---|---|---|---|
| Frame compliance at the rods [FEA] | 0.268 mm/N | 0.077 | 0.037 | **0.005** |
| Total compliance (shaft 0.081 + frame) | 0.349 mm/N | 0.159 | 0.118 | **0.086** |
| Fold speed, slot at 14 mm | 970 rpm | 1 440 | 1 670 | 1 955 |
| Slot pre-set for e_eff = 14 mm at 2290 rpm | **3.0 mm** ✗ (slot 10–16) | 9.0 ✗ | 10.3 | **11.3** |
| Fold speed with that pre-set | 2 365 rpm | 2 345 | 2 455 | **2 630 (+15 %)** |
| Fold speed if the compliance is 25 % higher | 2 115 ✗ | 2 095 ✗ | 2 195 ✗ | **2 350** ✓ |
| e_eff at 1880 / 2141 rpm | 7.4 / 8.8 | 11.4 / 12.7 | 12.3 / 13.2 | 12.9 / 13.5 |

Method: v19 pin-resultant curve F(e) = 31.6 N at e = 14 (I_p 8.19 × 10⁻⁶ kg·m²) from LOAD-1; equilibrium e − e_set = c · F(e) · (n/2290)². Source: `final_summary.json`, figure `eeff_final.png`.

Rotor modes and Campbell, CAD v19 final (`campbell_v19_template.png`, `campbell_2P.csv`), 1700–2400 rpm:

| Bearings | 1P min | 4P min | **2P min (C-15)** | At 2290 rpm: 1P / 2P / 4P | Lowest prestressed mode |
|---|---|---|---|---|---|
| Rigid | 70 % | 12 % | **0.5 % at 2000 rpm** | 77 % / 12 % / 27 % | 67.1 Hz (rotating frame) |
| 15 N/µm | 63 % | 13 % | **2.3 % at 1880 rpm** | 70 % / 15 % / 29 % | 63.6 Hz |
| Frame modes (struts + pad) | **162.5 Hz lower-plate mode: 4P margin 6.4 % at 2290 rpm**, crosses 4P at ≈ 2 440 rpm ✗ (< 10 %); 252.8 Hz next | | | | v18 plate tilt mode 52.8 Hz (crosses 2P at 1 584 rpm) is removed by the struts |

**C-15 resolution:**
- 2P crosses the rotor's lowest forward-whirl image (≈ 64–67 Hz stationary) between ≈ 1 880 and 2 000 rpm. That is inside the band but below rated; at 2290 rpm the margin is 12–15 %.
- 2P forcing needs blade-to-blade dissimilarity (mass, CG, pitch) or support anisotropy. It is weak for a balanced four-blade rotor.
- Actions:
  - match blade masses to ±0.2 g and pitch to ±0.3°;
  - accelerate through 1 800–2 050 rpm without dwelling;
  - confirm on the run-up test (BT-6).
- The struts remove the upper-plate tilt mode (52.8 Hz), and with it the ≈ 1 600–1 740 rpm frame 2P crossing noted in C-15.
- The remaining frame mode near the band is the lower plate at 162.5 Hz (a 4P issue, not 2P): see margin item 5.

Spin-up 4P crossing near 1500 rpm: margin 6 % (sprung) / 1.3 % (rigid). Pass quickly, as before.

## 4. Figures (`docs/research/figures/fea_template/`)
| File | Shows |
|---|---|
| `blade_skin_vm.png`, `blade_skin_disp.png`, `blade_spar_vm.png` | Blade skin and spar von Mises; displacement (×20) |
| `cage_v19_vm.png`, `cage_v19_disp.png` | Rotor cage + shaft at 60 N net / belt 130 N (crank-pin beams hidden; ×10) |
| `cage_v19_mode1..4.png` | Prestressed rotor modes at 2290 rpm (63.6, 97.0, 250.1, 278.0 Hz, rotating frame) |
| `spider_lower_vm.png`, `spider_upper_L4_vm.png` (+ `_disp`) | Spider skin stress (7 × equivalent) |
| `frame_v18_vm/disp.png`, `frame_struts_vm/disp.png`, `frame_struts_pad_vm/disp.png`, `frame_v18_mode1..2.png`, `frame_struts_pad_mode1..2.png` | Frame as drawn vs stiffened; modes (162.5 Hz = lower plate) |
| `crank_vm.png`, `crank_disp.png` | Crank + crank pin (×20) |
| `ecc_asbuilt_vm.png`, `ecc_insert_vm.png`, `ecc_*_tt_vm.png` | Eccentric pin and turntable, as built vs insert |
| `campbell_v19_template.png` | Campbell with 1P/2P/4P and frame modes |
| `eeff_final.png` | Eccentricity vs rpm for the frame options |
| `../workflow/power_signal_flow.png` | Power and signal flow |

## 5. Limitations
- **Beam models** (cage, frame): the frame plate arms run from the centre (a real hub of r 24 is stiffer, so the frame compliance may be over-predicted by ≈ 20–30 %). The vehicle mount is rigid. Bearing stiffness of 15 N/µm is assumed.
- **Equivalent sandwich solid** for the spiders (membrane equivalence); boss loads are applied to the loaded half of the hole (a peak singularity), so p99 values are reported alongside the peaks.
- **Blade:** 12 spanwise layers. The skin is one quadratic element through its 0.19 mm thickness. Woven-CFRP properties are typical values [HYP].
- **Bonded contacts** at the pins (fragment meshes) give corner singularities, so p99 values are quoted.
- The fold speeds depend on LOAD-1 (rigid blades, x_cp = 0) and on the compliances above. **Verify on the spin rig before running above 1 500 rpm at e = 14 mm.**

**Cage plot v21.1 (`v20_cage_vm.png`) vs the spar FOS 2.08: why 115 MPa and 72 MPa differ** (`tools/fea/render_cage_v21_1.py`, 2026-11-13):
- The 115 MPa nodal peak (104 MPa at the integration points) sits at the spar mid-span. It is the **same with 0 N or 60 N net rod load and with a 100 N or 130 N belt** (re-run `st_S70_F0_B100_k15000_2490_v211`), so it comes from blade + spar centrifugal load alone at 2490 rpm.
- The beam model puts the 14.5 g blade-shell mass on the spar tube (`BLADE_FACTOR` in `cage_netload.py`) but **not the shell's bending stiffness**, so the 8 × 6.4 tube carries all of the blade's centrifugal bending.
  - Hand check: 167 N over 265 mm on the tube, Z 29.7 mm³ → 62 MPa (fixed-fixed mid-span) to 186 MPa (pinned).
- In the 3D blade FEA, the skin and core share that bending: in the radial direction, the two 0.19 mm skins give ≈ 3 × the spar's EI. With pitch acceleration and LOM-1 aero added, the spar is at 53 MPa (8 × 6 tube, 2290 rpm) → 61 MPa (8 × 6.4) → **72 MPa at 2490 rpm, FOS 2.08 vs 150**. This is the design value.
- The 115 MPa is therefore **not a joint artifact**. It is a no-shell-stiffness upper bound, valid only if the skin–spar bond failed: FOS 1.30 vs the 150 MPa screen, 2.6 vs the 300 MPa woven strength.

## Final-geometry checks at 2490 rpm, CAD v21.1, no rpm² scaling (2026-11-13)
Script: `tools/fea/final_checks_v21_1.py` (`blade` / `crank` / `campbell` / `motor`). Results: `tools/fea/runs/final_v21_1/*.json`.
- Loads come from LOAD-1 (`tools/cyclo/vectoring.py`) at 2490 rpm with the final pitching masses: shell 14.5 g, spar 8 × 6.4, crank 10 × 4.5, Ø4 crank pin + 684ZZ.
- Each model is one mesh with **25 load steps**: 24 azimuths at 15° plus the worst one. Each step applies the centrifugal load (lumped nodal forces about the rotor axis), the pitch-acceleration and pitch-rate body forces, and the LOM-1 aero force (blade) or the rod force −T_rod·u (crank).
- **Criteria** (these two numbers are used everywhere; the same line goes next to the cage plot): composite parts are checked against the **150 MPa screening allowable** (¼ of the 600 MPa woven-CFRP strength, used as a fatigue screen) and the **300 MPa static design strength** (600 × 0.5 knock-down). FOS is quoted against 150 unless stated. Metals: Goodman with 7075-T6 Se 159 / Su 572 / Sy 503 MPa.

| Item | Result (verified, final geometry, 2490 rpm) | Criterion | FOS |
|---|---|---|---|
| **Blade spar 8 × 6.4, static** (3D blade, 60 809 nodes) | worst azimuth 255°: vM **74.1 MPa** at the crank-end root (z ≈ 10 mm, next to the pitch-hold boundary); **65.6 MPa** max over the span (z 30–240) | 150 / 300 | **2.02** root, **2.29** span / 4.05 vs 300 |
| **Blade spar fatigue** (axial stress per point over one revolution) | max amplitude 13.3 MPa, mean −51.3 MPa (the steady centrifugal bending dominates; pitch changes swing it by about ±13 MPa) | Goodman, S-N slope k = 10 (the wind-turbine certification value for glass-epoxy at R = −1 (Technical Soaring / OSTIV); conservative for CFRP), 600 MPa reference, 10⁷ cycles (67 h at 2490 rpm) → S_N = 120 MPa | **5.1** |
| **Crank 7075 10 × 4.5** (37 k nodes, C3D10), static | vM max 79.0 MPa (bonded pin exit edge) | Sy 503 | **6.4** |
| **Crank fatigue** (rod force −34.3 … +20.1 N over the rev at the final geometry: R ≈ −0.6, not the 0.09 assumed before) | at the pin-hole exit edge, 0.08 mm from the pin: σa 91, σm 23 → **1.63** (bonded bimaterial corner, singular, mesh-dependent). 0.25–0.5 mm from the pin: **2.47**. Crank arm: **≥ 4.2**. 99.9 % of points: ≥ 4.2 | Goodman ≥ 1.5 | **1.63** edge / 2.47 at 0.25 mm / 4.2 arm |
| **Ø4 crank pin** | vM 118 MPa; σa 128, σm 31 | Goodman, Se 400 / Su 1500 [HYP, hardened dowel] | **2.95** |
| **Modes**: cage, 20 × 17.5 shaft, span 70, 88T pulley 11.7 g, bearings 7.5 / 15 / 30 N/µm, frame 186 Hz (M2) | min margin over 2465–2515 rpm: **10.3 %**. Limited by 2P vs the 92.5 Hz forward whirl (7.5 N/µm, at 2515 rpm) and by 4P vs the 186 Hz frame mode (15–30 N/µm, at 2515 rpm). At 2490 rpm exactly: 11.4 / 12.0 / 12.0 %. The rigid-support case (2 %) is outside the justified 7–14 N/µm bracket | ≥ 10 % | **10.3 %** |

**Crank: the earlier 1.52 was the v19 Ø3-pin peak scaled by rpm².** At the final geometry the arm is ≥ 4.2. Only the bonded pin-exit edge is low (1.63), and that value comes from a singular corner. A 5.0 mm crank changes it only from 1.63 to 1.59 (`crank_v211_t5.json`), so thickness is not the lever.
- **Recommended improvement** (not verified through the CAD → kinematics → FEA loop, so not counted):
  - a 0.5 × 45° chamfer at the crank-bore exit on the pin side, plus an H7/p6 press fit with Loctite 648, so the pin bears on a relieved edge; 0 g;
  - check by the BT crank-pin coupon (10⁶ cycles at ±35 N).

**Spar: final value FOS 2.02** (root) / 2.29 (span), confirming the scaled 2.08.
- **Recommended improvement** (not looped): a 20 mm pultruded CF plug (Ø6.4 / 4) bonded inside the spar at the crank end. It stiffens the root where the peak sits. +0.6 g per blade, +2.4 g module; mass at the pitch axis, so ≈ 0 change to the pitch inertia.

**Modes: final value 10.3 %.**
- Cheap changes tried:
  - pulley 11.7 → 9 g: no change (the limiting modes are cage modes);
  - dropping M2 (frame 186 → 188.3 Hz, +3.6 g) lifts the stiff-support limit to 12.3 %, but the soft-support 2P limit stays at 10.3 %.
- **No cheap change reaches 12 % over the whole 7.5–30 N/µm bracket.** The soft end is set by the bearing support stiffness; the BT tap test measures it.

**Motor fallback ladder (a plan, not a closed risk)**, if the BT-11 thermal test shows the V2812 cannot hold the 25.8 A central current continuously:
- Speed cap with the V2812, central current vs rpm at 5.5 : 1:

  | Continuous current | Speed cap | T/W, low end of band | T/W, rated |
  |---|---|---|---|
  | 25.8 A | 2490 rpm | 2.69 | 2.99 |
  | 24.0 A | 2400 rpm | 2.49 | 2.77 |
  | 22.0 A | 2295 rpm | 2.28 | 2.54 |
  | 20.0 A | 2180 rpm | 2.06 | 2.29 |

  - Below ≈ 24.1 A (≈ 2400 rpm) the low-end T/W drops under 2.5.
  - The vibration window covers 2300–2500 rpm, but it must be re-checked at any cap.
- **Rung 1:** a printed cooling shroud fed by the rotor wake (+2–3 g [HYP]); re-test.
- **Rung 2:** the T-Motor Velox V3115 900KV (111.2 g, official page): **+32.6 g → 534 g**, T/W 2.52 low / 2.80 rated.
  - Same 4 × M3 / Ø19 mount, so the standoff riser fits.
  - 25.4 A central with 28 W copper loss (V2812: 40 W); 31.2 A at the high edge = 48 % of its 64.4 A peak; throttle 82–83 %.
  - It keeps T/W ≥ 2.5 but is below the 2.625 floor.

### As-built loop for the adopted changes (CAD v21.1 rev 6, 505.1 g, 2026-11-13). **FINAL: loop closed** (CAD rev 6 → kinematics `design_point.json` 2480 ± 25 rpm, 505.1 g, T/W 2.937 / 2.642 → re-check below)
**Final verified values at the design point:**
- Spar: FOS **2.28** vs 150, 4.55 vs 300; fatigue 5.05. Computed at 2490 rpm, so conservative for 2480.
- Crank: arm ≥ 4.2; pin edge **1.63** (singular); 2.47 at 0.25 mm. Ø4 pin 2.95. Computed at 2490 rpm, conservative.
- Vibration margin over 2455–2505 rpm: **10.2 %** soft support (2P vs 92.0 Hz at 2505), 11.4 % frame-4P.
- Motor ladder: a plan, not a closed risk (rung 1 shroud, rung 2 V3115).
- **Spar root plug** (Ø6.35 h9 / 4.0 × 20 mm pultruded CFRP, DP490 / EA 9466, from the blade-root face z +4 to +24 in CAD; FEA `blade_v211_plug20`, 71 280 nodes, 25 azimuth steps at 2490 rpm):
  - Root peak drops from 74.1 to 44.7 MPa. The spar is now governed mid-span (z ≈ 130): **65.9 MPa → FOS 2.28 vs 150, 4.55 vs 300**.
  - Fatigue Goodman **5.05**. Blade mass 22.1 g (+0.61 g).
- **Crank bore-exit chamfer 0.5 × 45°** (FEA `crank_v211_ch05`): **no gain in the model.** The bonded pin creates a new sharp corner at the chamfer root, and the edge value drops to 1.22. Banded Goodman: 2.68 at 0.25–0.5 mm, 3.49 at 0.5–0.75 mm, arm 4.24.
  - The chamfer stays as a manufacturing edge break, with the press fit + Loctite 648, but **gets no margin credit**.
  - Crank values stay as verified: arm ≥ 4.2; pin edge 1.63 (singular); 2.47 at 0.25 mm. The crank-pin coupon test is the gate.
- **Campbell at the as-built rotating mass** (plug mass smeared on the spar; it matches whole-cage participation: −0.5 % in frequency for +2.4 g on ≈ 216 g):
  - The forward whirl drops from 92.5 to 92.0 Hz.
  - Band minimum (2465–2515 rpm, 7.5 N/µm) is **9.8 %** at 2515 rpm; 10.9 % at 2490. The frame-4P limit (15–30 N/µm) is unchanged at 10.9 %.
  - A lumped-mass variant was discarded: the mass elements carry no spin softening, so their frequency reads too high.
  - **Needed:** rated 2480 ± 25 rpm (top 2505 → 10.2 % / 11.4 %; low-end T/W ≈ 2.65 at 505.1 g) or a ±15 rpm governor band at 2490 (10.2 %). Sent to kinematics.
