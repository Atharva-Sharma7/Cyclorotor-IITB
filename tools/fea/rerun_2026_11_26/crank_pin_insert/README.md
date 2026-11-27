# Crank, crank pin and turntable insert: re-run of 26 Nov 2026 (task 3)

## Update 27 Nov 2026: CalculiX runs

CalculiX 2.21 is installed, and the runs of task A1 are in `../RESULTS_v21_3.md`.

**New decks:**
- `build_insert_v213.py` (`insert213_*`, `insert213p_*`): the insert and the clamped pin of CAD v21.3 as built in AutoCAD (checklist item 3), at pre-sets 11.0 / 11.6 / 10.3 mm. The preload is a thermal analogue on the shank (`insert213_*`); the pre-tension version (`insert213p_*`) was dropped (RESULTS §1).
- Levels `L2e` / `L3e` of `build_insert_v213.py`: the L2 mesh plus a fine band along the boss-base arc, where the insert's governing point sits in 1 mm elements on L1-L3 (RESULTS §4).
- `build_crank.py` variants `v213b20h10` and `v213b35h10`: crank boss and hub, checklist items 13-14.

**Commands** (Windows Python for building and post-processing, WSL for CalculiX):
- build: `python build_insert_v213.py e110 L2e L3e`, `python build_crank.py v213b20h10 L1 L2` (variant, then levels);
- run: `SOLVER=iterative bash ../run_fe_v21_3.sh <repo> crank_pin_insert/decks/<job>` (and `bash ../../../../cfd/rerun_v21_3/pause_cfd_for_fe.sh` next to it while the CFD runs);
- post: `python post_v213.py crank <job> ...`, `python post_v213.py insert <job> ...`, `python post_v213.py contact <job> ...`, `python post_v213.py plot <job> "<title>" <png>`.

**Fixes to the 26 Nov decks:**
- every crank step now has a temperature card (`patch_temperature.py`);
- the old insert decks (12.0 / 12.4 / 12.9 mm, unclamped pin) are superseded.

**Post-processing:** `post_v213.py`, with read-outs at 0.25 / 0.5 / 1.0 mm from every singular line, including the unfilleted re-entrant edges.

**Solver check:** `compare_solvers.py`.

The text below is the 26 Nov preparation record.

## Status (26 Nov 2026, evening)

**Model preparation and hand checks are done. The FE results are pending.**
- Geometry: CAD v21.3 (`cad/v21_3`, `../V21_3_INPUTS.md`).
- Loads: the v21.3 load set (`../loads/LOADS.md`, rod 115.08 mm, 16.13 g skin-and-foam blade, 2505 rpm, μ 0.09).
- **CalculiX is not installed on this laptop.** Installing it needs the user's approval, so nothing was installed. Every deck is ready, and the exact runs are listed in §4.4.
- **There is no FE stress in this folder.** All numbers in §5 are hand checks. The rows marked SCREENING use an approximate method and are early warnings, not results.
- No existing file was changed. Every new file is in this folder.

Main hand-check findings (design / bound; target 1.5 unless stated):
1. **Crank pin, blade 4 (hardened Ø4 steel):** nominal-bending Goodman 3.57 / 3.35. It meets 1.5 if the fretting / press-fit notch factor at the bore exit is at most 2.2. That factor is not yet established; it needs the FE and a coupon.
2. **Crank arm (7075):** 4.02 / 3.64. Pass.
3. **Crank bore edge (7075), SCREENING:** 0.95 / 0.87 without interference, 0.76 / 0.70 at H7/m6 maximum interference, 0.67 / 0.63 at H7/p6. **This is the likely weak point.**
   - The crank is only 4.5 mm thick for a 21.5 mm pin lever, so the pin's bending couple loads the bore edge hard.
   - The press fit adds a static hoop stress of 152-254 MPa.
   - Fix options with numbers are in §5.2: a boss under the crank, plus a fit without interference or H7/m6.
4. **Insert (6061):**
   - The flat slot walls take the Ø4 pin in **line contact**. If the walls also carry the pin's bending moment, the Hertz pressure at the boss-top edge is 2.3 × the 6061 first-yield value (0.44 / 0.42).
   - If the clamp carries the moments (the "positional restraint" assumption), the walls pass at 1.92 / 1.81.
   - **So the insert depends on a clamp that is still not designed (A07-011).** That clamp must hold up to 1.47 N·m and 107 N along the slot.
   - Stop thread, bridge and wall shear-out pass by large margins.
5. **Crank-spar bond:**
   - Torsion alone gives 1.06 / 1.03 against the project's 5 MPa allowable.
   - With the pin's out-of-plane moment (1.48 N·m) the SCREENING shear factor is 0.78 / 0.75, and the edge radial (peel) stress is about 36 MPa, for which no allowable is defined.
   - **The bond is not shown to be adequate.**
   - A 10 mm bonded hub would give 1.73 / 1.67 for +1.67 g (§5.3).

## 1. Files

| File | What it does |
|---|---|
| `common.py` | Inputs with sources (geometry, materials, unit-case scales), C3D10 utilities, consistent nodal loads, deck writers |
| `build_crank.py` | Crank + crank pin + spar-stub model and decks. Variants `v213` (equal 27.5 mm pins) and `v212` (blade 4 as drawn, 2.5 mm in its 684ZZ); levels L1-L3 |
| `build_insert.py` | Insert + eccentric-pin model and decks: pin at 12.4 mm (L1-L3), 12.0 and 12.9 mm (L2) |
| `decks/*.inp`, `decks/*.json` | CalculiX decks (unit load cases) and their meta data: mesh statistics, checks, unit cases |
| `meshes/*.npz` | Node coordinates and connectivity of each deck, for the post-processor |
| `hand_checks.py` → `hand_checks.json`, `hand_checks.md` | Hand checks on the v21.3 load histories, all 10 written load cases |
| `post_ccx.py` | After ccx: frd reader, stress recovery per material, superposition, critical-plane Goodman, read-out at fixed distances, convergence table. `selftest` and `coeffs` run now (both pass) |
| `verify_load_mapping.py` → `verify_load_mapping.json` | Pre-ccx check: the decks' unit cases × coefficients reproduce the load set's resultants |
| `check_decks.py` → `check_decks.json` | Static check of all 11 decks: element nodes exist, sets and surfaces valid, step count, each unit load sums to 1 N at its stated height, screw pair balanced. **All OK** |
| `run_ccx.sh` | The pending CalculiX runs, 2 threads, one at a time |
| `coefficients_summary.json` | Range of every unit-case coefficient per load case |
| `build_crank_log.txt`, `build_insert_log2.txt`, `hand_checks_stdout.txt` | Console output of the builds and checks (the first insert L1 build log was overwritten; its statistics are in `decks/insert_e124_L1.json`) |

## 2. Inputs and their sources

### 2.1 Geometry (CAD v21.3)

**Sources:**
- `cad/v21_3/cyclorotor_v21_3.lsp`: parameter block, `c211:z`, `c211:build-moving`, `c211:tt-insert`, `c211:build-fixed`;
- `cyclorotor_v21_3.stp` / `_mass_breakdown.csv` and `../V21_3_INPUTS.md`;
- sheets 05 and 06: `docs/report/figures/drawings/CycloDrone-M2_RevV21.1_05/06*.png`, with the amber v21.2 notes in `C:\CycloProp\report_stage2_fresh\figures\E_dwg_05/06*.png`.

| Item | Value | Source |
|---|---|---|
| Crank | 7075-T6, 10 × 4.5, 25 mm pivot to pin, R5 ends, z −19.5..−15.0 | lsp `C211_CRANK*`, `c211:z`; sheet 05 |
| Spar bore / spar | Ø8.1 (spar R4.0 + 0.05) / CFRP 8 × 6.4 | lsp `c211:build-moving`; sheet 05. Wall around the bore (10 − 8.1)/2 = 0.95 mm |
| Crank pin bore | Ø4 H7 through, hardened Ø4 m6/p6 dowel, Loctite 648. 0.5 × 45° chamfer at the exit, pin side only; no edge radius drawn | Sheet 05. **The CAD has no hole (A07-006); it is modelled as the drawing intends** |
| Crank pin, v21.3 | Ø4 × 27.5, z −42.5..−15.0, all four equal, 2.7128 g, full 4 mm in its 684ZZ | V21_3_INPUTS.md; `verify_v21_3.py` |
| Crank pin, v21.2 as drawn (blade 4) | z −41.0..−15.0; engaged on 2.5 of the 4 mm of its 684ZZ (−42.5..−38.5) | lsp v21.2 l. 469; A07-012 |
| 684ZZ centres, blades 1-4 | z −25.5 / −30.5 / −35.5 / −40.5 (lever from the crank face 6 / 11 / 16 / 21 mm) | lsp; LOADS.md; unchanged in v21.3 |
| Retainer | Not chosen, not modelled | V21_3_INPUTS.md |
| Insert | 6061-T6. Body R11 z −54.5..−46; web 9 wide to e 16; boss e 10..16, 9 wide, z −50..−43 (7 mm seat = disc 4 + boss 3); stop lug r 16..23 × 9 × 8; M3 bore on the slot axis at z −44.5 (smooth R1.35); jam-nut window r 20.4-22.4 × 6.6 from z −47.4; 6800 seat R9.5 z −55..−50; spigot clearance Ø10.6; slot 4 wide, e 10..16 | lsp `c211:tt-insert`; sheet 06. **Model mass 5.934 g against CSV 5.93 g** |
| Eccentric pin | Ø4, z −50.0..−21.5. At the static pre-set **e 12.4 mm** (12.0-12.9); the CAD shows it at the loaded 14 mm | Sheet 06 notes; HANDOFF_CAD §3.1 |
| MR84ZZ centres | z −25 / −30 / −35 / −40 (h 18 / 13 / 8 / 3 mm above the boss top) | LOADS.md |
| Fits | Ø4 H7 0/+12 µm (sheet 05); m6 +4/+12; p6 +12/+20; F7 +10/+22 (ISO 286-2, **to be confirmed against the standard**). H7/m6 = 8 µm clearance to 12 µm interference; H7/p6 = 0-20 µm | Sheet 05 / 06 |

### 2.2 Loads

**Source:** `../loads/LOADS.md` and its CSVs.
- Per-blade histories `per_blade_L115p08_<case>.csv` and rotor histories `rotor_L115p08_<case>.csv`, every 1° at 2505 rpm.
- Design case `SF16_e14_n2505_mu0.09_a1`. "Bound" = the lowest factor over all 10 written cases (U16 and SF16, e 14.0 and 14.4, μ 0 and 0.09, aero 0 to 1.25).

How the loads are applied (per LOADS.md "How to apply these loads in the FEA"):
- **Crank deck:**
  - Crank-pin force (684ZZ on the pin): `FC_par` along the crank, `FC_perp` across, applied at the bearing centre.
  - Crank and pin inertia as body loads from a_P, ω and α. The pin-axis acceleration a_C follows from them; checked to 0.05 m/s² against the CSV.
- **Insert deck:** each rod's force on the eccentric pin at its MR84ZZ level.
- **Check of the mapping, without ccx** (`verify_load_mapping.json`): the unit-case resultants × coefficients reproduce the load set at every azimuth, as tabulated below. The FE reactions must show the same.

| Quantity | Load set | Unit cases × coefficients | Largest difference over the revolution |
|---|---|---|---|
| Crank moment into the spar, max | 2.1283 N·m | 2.1275 N·m | 0.0009 N·m |
| Crank root force | — | — | 0.04 N |
| Eccentric-pin resultant, along / across the slot | — | — | 5e-4 / 2e-4 N |
| Insert Σh·F | 1.5583 N·m | 1.5583 N·m | 5e-6 N·m |

  The 0.0009 N·m is the 0.005 g chamfer that the load set does not remove from the crank mass. I also reproduced the load set's blade-4 pin-face moment (max 1.3200 N·m) exactly, to about 1e-4 N·m.
- Speed: 2505 rpm is the governed top. Loads scale with rpm² (× 0.992 at 2495 rpm).

### 2.3 Materials and fatigue data

| Item | Value | Source |
|---|---|---|
| 7075-T6 | E 71.7 GPa, ν 0.33, ρ 2810; Su 572, Sy 503 MPa; fatigue strength 159 MPa at 5e8 cycles (R.R. Moore, completely reversed) | ASM typical values, as used by the project (`final_checks_v21_1.py:254`, "quickparts, catalogue" = ASM data sheet). The ASM / MatWeb page could not be fetched on 26 Nov: confirm against MMPDS |
| 6061-T6 | E 69 GPa, ν 0.33, ρ 2700; Su 310, Sy 276, shear 207 MPa; fatigue 96.5 MPa at 5e8 (R.R. Moore) | ASM / Aluminum Association typical values; the 96.5, 276 and 207 MPa were confirmed on 26 Nov from the ASM-based Quickparts data sheet (web search summary) |
| Steel pins | E 210 GPa, ν 0.3, ρ 7850; ≥ 50 HRC (sheet 05). Su taken as ≥ 1400 MPa, the value above which Shigley caps Se′ (a ≥ 50 HRC steel is well above it) | Sheet 05; Shigley |
| Endurance limit and Marin factors | Steel Se′ = 700 MPa (Su > 1400). ka = a·Su^b: machined 4.51 / −0.265, ground 1.58 / −0.085. kb from the equivalent diameter (0.370 d round, 0.808 √(hb) rectangle), taken ≤ 1. kc = 1 (bending / critical-plane normal stress), 0.59 torsion; kd = 1; ke = 1 (50 % reliability; × 0.814 for 99 % also reported). Goodman 1/n = σa/Se + σm/Su; for σm ≤ 0, n = Se/σa. Ssu = 0.67 Su for shear | Shigley's Mechanical Engineering Design, Budynas & Nisbett, 10th ed., ch. 6 (Se′, Marin factors, Table 6-2, Table 6-5, Goodman). Applying Shigley's steel-derived Marin factors to aluminium is common practice; it is an assumption here |
| Resulting Se | 7075 133.3 MPa (ka 0.838); 6061 95.2 MPa (ka 0.986); pin 579.7 MPa (ka 0.828 at 2000 MPa, conservative) | Computed in `hand_checks.py` |
| Hertz line contact | First yield p0 = 3.3k = 1.67 Sy (Tresca); shakedown p0 = 4k = 2.0 Sy | K.L. Johnson, *Contact Mechanics* (CUP 1985), §4.2 / ch. 9 |
| Rectangle torsion | τmax = T / (α b c²), α from the exact series (0.251 for 10 × 4.5) | Timoshenko & Goodier, *Theory of Elasticity*, rectangular bar |
| Press fit | Lamé thick-cylinder interference pressure and bore hoop stress, hub OD 10 (the R5 crank end taken as a full ring) | Standard (e.g. Shigley §3-16) |
| Crank-spar bond allowable | 5 MPa shear | The project's epoxy allowable (auditor 04 notes §5). No tensile / peel allowable is defined anywhere in the project |

### 2.4 Assumptions (labelled)

- **Crank pin joint.** Bonded (press fit + Loctite 648). The press-fit stress is a separate linear case.
- **Spar stub.** CFRP isotropic 110 GPa (the project's value), with the 0.05 mm bond line meshed as spar. Clamped at z −4.0, the lower pivot-bushing centre. The Ø1.5 cross-pin is not in the CAD and is not modelled.
- **Eccentric pin.**
  - It bears on the slot walls through ties of ± 15° (about ± 0.5 mm) around each line contact.
  - The tie also represents the clamp as a **positional restraint** (no slip, no tilt). This is the coordinator's instruction; the clamp itself is not modelled (A07-011).
  - The tie is bonded, so it shares an across-slot load between the two walls. The hand check therefore loads one wall in Hertz contact.
- **Insert supports.**
  - 6800 seat radial.
  - Outer-ring land r 8.2-9.5 axial. The land is ASSUMED; no 6800 drawing was read.
  - Gear torque taken tangentially at the disc OD (R11) inside the PA-CF pocket. The PA-CF is not modelled.
- **Set-screw cup patch.** Radius 0.7 mm, assumed. It only sizes the load patch of the screw-pair case.

## 3. Errors found in the old models (and how the new decks fix them)

Confirmed in the code on 26 Nov unless marked "audit".

| # | Where | Error or limit | Fix in this folder |
|---|---|---|---|
| 1 | `final_checks_v21_1.py:313` | The rod force on the crank pin is applied as −T·u. `vectoring.py:475` defines −T·u as the force on the **eccentric** pin; the force on the crank pin is +T·u (audit C08, A04-013, A03-009) | The load set's crank-pin force is used directly, with its sign checked: crank moment and pin-face moment reproduced (§2.2) |
| 2 | `template_fea.py:353` | The same reversed sign in the v19 crank | Not reused |
| 3 | `final_checks_v21_1.py:280` | The pin is fragment-bonded, so the bore exit is a singular corner. The 1.63 / 1.22 are single integration points there (C08) | 3 mesh levels with local refinement. Read-out at fixed distances from the corner and convergence; corner values only to show divergence (§4.3) |
| 4 | `final_checks_v21_1.py:285` | One global mesh, no convergence study | L1 / L2 / L3 with notch size 0.24 / 0.12 / 0.06 mm |
| 5 | `final_checks_v21_1.py:266, 278, 293` | Crank at z −19.0..−14.5 (CAD −19.5..−15.0); load smeared over the bottom 3 mm of the pin; lever 20.5 against 21.0 mm | CAD z levels; consistent traction on the 684ZZ seat, resultant at the bearing centre (checked) |
| 6 | `final_checks_v21_1.py:292, 299` | Spar bore fixed (rigid spar); bond, cross-pin and the 0.95 mm ring not represented (H03) | Bonded CFRP spar stub, clamped 11 mm above the crank. The cross-pin is still absent (not in the CAD) |
| 7 | `final_checks_v21_1.py:336` | "Signed principal" Goodman, mean clipped at 0 | Critical-plane normal stress, 200 directions (`post_ccx.py`) |
| 8 | `final_checks_v21_1.py:254, 333` | Polished Se without Marin factors; pin data [HYP]; no fretting factor | Shigley Marin factors; fretting / notch factor shown as the allowable Kf |
| 9 | Whole crank check | Press-fit mean stress missing (A04-014) | Unit case PF (thermal analogue), scaled for slip, m6 and p6 |
| 10 | `final_checks_v21_1.py:37-55` | LOAD-1 at 2490 rpm with superseded masses (C12) | v21.3 load set at 2505 rpm |
| 11 | `final_checks_v21_1.py:338` | Whole-part percentile reported as a factor | Values at named locations only |
| 12 | `crank_solid.py` | v16 crank, no pin lever, 1880 rpm | Not reused |
| 13 | `template_fea.py:405-461`, `optimise_v21_1.py:263` | The insert 1.86 is the v19 round Ø12 sleeve with a Ø5 pin, never re-run for the Ø4 × 7 slot (H03, A04-007) | New slotted-insert model |
| 14 | Old insert check | No across-slot load, no along-slot path, no load history | Per-rod histories, plus a set-screw-pair case |
| 15 | `parse_dat.py:15-25` | Misreads two-line C3D15 records (C10). Affects the blade, not C3D10 | Own readers |
| 16 | `ccx.sh` | `OMP_NUM_THREADS=8` | `run_ccx.sh` uses 2 threads |

## 4. FE models prepared (CalculiX decks, pending)

### 4.1 Crank + crank pin + spar stub (`build_crank.py`)

Crank local frame: spar axis at x = y = 0, crank along +x (pivot to pin), y = z × crank, z = CAD z.

**Unit load cases, one step each, superposed with the load history:**
- **BjX / BjY:** 1 N along / across the crank on the 684ZZ seat of blade j.
  - v213: uniform traction over 4 mm; resultant checked at −25.5 / −30.5 / −35.5 / −40.5.
  - v212: triangular over the engaged 2.5 mm, resultant at −40.17. Non-negative contact over 2.5 mm cannot put the resultant at the bearing centre, so the inner ring rides on the pin end.
- **GX / GY:** body acceleration 1 m/s² (represents −a_P).
- **CF:** centrifugal about the pivot axis, ω² = 1000.
- **AL:** α = 1000 rad/s², as consistent nodal forces.
- **PF:** 10 µm press fit. Thermal analogue: the pin expands radially only, ΔT 250 at α 1e-5.

**Outputs per step:**
- U to the .frd (stresses are recovered per material by `post_ccx.py`), plus nodal S for L1/L2 plots;
- reaction totals at the clamp;
- integration-point S of a 45-element check set;
- section forces and moments of the pin at z −19.5, −19.0 and −21.0.

| Deck | Nodes | Elements (crank / pin / spar) | Notch / bore / ring / global size, mm |
|---|---|---|---|
| `crank_v213_L1` | 46 657 | 15 048 / 7 423 / 6 015 | 0.24 / 0.40 / 0.36 / 1.0 |
| `crank_v213_L2` | 105 767 | 36 219 / 20 302 / 12 042 | 0.12 / 0.24 / 0.26 / 0.8 |
| `crank_v213_L3` | 193 955 | 65 906 / 49 743 / 15 068 | 0.06 / 0.16 / 0.24 / 0.75 |
| `crank_v212_L1` / `L2` / `L3` | 45 916 / 104 641 / 192 949 | same sizes | same |

**Mesh checks:**
- Volumes against the exact geometry: crank −4e-8, pin −2e-5, spar +6e-6 (relative).
- No negative Jacobian at any Gauss point (gmsh high-order optimisation is on).
- Mid-node offset at most 6 % of the edge.
- Mesh mass: crank 3.339 g, pin 2.713 g.

### 4.2 Insert + eccentric pin (`build_insert.py`)

**Load path:** as stated in §2.4. Module frame: slot along +x, z = CAD z.

**Unit load cases:**
- **RjX / RjY:** 1 N along +x (opening e) / +y on the MR84ZZ seat of rod j; resultants checked at −25 / −30 / −35 / −40.
- **SP:** set-screw pair. +1 N +x on the M3 bore of the bridge (x 17.5-20.4, 22.5 mm²) and −1 N −x on the pin cup patch at z −44.5. Self-balanced to 1e-16 N.
- Variant "along-slot force through the stop" = rod cases + ΣFx × SP.

**Outputs:** U; S for L1/L2; reaction totals in global axes; check-set S; pin section at the boss top (z −43).

| Deck | Nodes | Elements (insert / pin) | Contact-line / wall / global size, mm |
|---|---|---|---|
| `insert_e124_L1` | 57 727 | 23 717 / 10 680 | 0.26 / 0.50 / 1.0 |
| `insert_e124_L2` | 111 989 | 47 935 / 22 562 | 0.18 / 0.34 / 0.85 |
| `insert_e124_L3` | 255 331 | 109 418 / 60 715 | 0.12 / 0.24 / 0.75 |
| `insert_e120_L2` / `insert_e129_L2` | 112 350 / 111 901 | 47 939 / 22 903; 47 871 / 22 562 | as L2 |

**Mesh checks:** insert mass 5.934 g (CSV 5.93 g); pin volume error −3e-5; no negative Jacobian.

The insert refinement ratio is about 1.5 per level, not 2. A ratio of 2 would have made L3 about 600k nodes, too heavy for two threads next to the CFD run. The singular points of the insert are the sharp re-entrant corners (window, lug-to-boss) and the edges of the tie strips; they get the same read-out treatment as the crank.

### 4.3 Post-processing and read-out method (`post_ccx.py`)

- **Stresses.** Recovered from U at the four Gauss points (σ = D B u, minus the thermal strain in the press-fit case), extrapolated to the corners and averaged **only within one material**. This avoids the pin / crank averaging error in ccx's nodal output.
- **Superposition.** Over 360 azimuths, press fit at 0 / 1.2 / 2.0 × 10 µm (slip / m6 max / p6 max), followed by critical-plane Goodman.
- **No stress is read at a singular line.**
  - Minima are listed for nodes at least 0.25, 0.5 and 1.0 mm from the bonded-corner circles (crank) or from the contact lines (insert), for L1, L2 and L3.
  - Those distances count as converged when L2 → L3 changes by less than about 5 %.
  - Where the converged value still depends on the distance, it is reported against the distance, with a notch / fretting factor from a named source, and the singular-corner value is shown only as diverging.
- **Verification to report:**
  - reaction totals of every unit step against the applied loads (they must match §2.2);
  - pin section moments against the hand calculation (M = F × lever + pin inertia);
  - mesh convergence at the reported location.
- **Self-test, done.** Patch test 3e-13; quadratic field (straightened elements) 1e-12; GP-to-corner extrapolation exact; critical-plane Goodman matches the analytic value; frd reader. Result: SELFTEST PASS.

### 4.4 Pending runs (need CalculiX; not run)

`bash run_ccx.sh` (WSL / Linux, `CCX=` path to ccx), then:

```
python post_ccx.py crank crank_v213_L1 crank_v213_L2 crank_v213_L3
python post_ccx.py crank crank_v212_L1 crank_v212_L2 crank_v212_L3
python post_ccx.py insert insert_e124_L1 insert_e124_L2 insert_e124_L3
```

| Run | Steps | What it settles |
|---|---|---|
| `crank_v213_L1-L3` | 13 | Crank bore edge and chamfer (replaces the SCREENING rows), pin exit (local factor at the bonded exit), crank arm, spar ring, bond tractions, press-fit stress field |
| `crank_v212_L1-L3` | 7 | As-drawn 2.5 mm engagement (blade 4) for comparison |
| `insert_e124_L1-L3` | 9 | Slot walls, boss-top edge, slot ends, bridge and window corners, spigot ligament, eccentric pin; along-slot force through the walls or through the stop |
| `insert_e120_L2`, `insert_e129_L2` | 9 | Pre-set range 12.0-12.9 mm |

Not prepared: decks for the fix options in §5.2. They are a parameter change in `build_crank.py` (boss under the crank) once the team picks one.

## 5. Hand-check results (no FEA)

`hand_checks.py`, every written load case. "Bound" is the lowest factor over the 10 cases; the bound case is almost always SF16, e 14.4, μ 0.09, aero 1.25.

**Method:**
- Nominal beam and bearing formulas.
- Mean and alternating parts on the critical plane over one revolution.
- No notch factor (Kf = 1). The last column gives the largest Kf that still meets 1.5 (Kf applied to σa and σm).

### 5.1 Results

| Part | Location, load | σa / σm design (MPa) | Factor design | Factor bound | Target | Verdict |
|---|---|---|---|---|---|---|
| Crank pin, v21.3, blade 4 (lever 21.5 mm) | End of the bonded bore z −19.0, nominal bending, Kf = 1 | 128.4 / 82.3 (max 216) | **3.57** (99 %: 3.02) | **3.35** | 1.5 | Pass if Kf ≤ 2.2 (bound). Kf of the press-fit exit: FE + coupon |
| Crank pin, v21.3, blades 1-3 | Same section | ≤ 107.9 / 48.9 | 9.50 / 6.13 / 4.52 | 8.98 / 5.76 / 4.24 | 1.5 | Pass |
| Crank pin, v21.2 as drawn, blade 4 | Same section, resultant 1/3 from the pin end | 126.6 / 77.7 | 3.65 | 3.43 | 1.5 | About 2 % lower moment than full engagement. The 2.5 mm engagement changes the bearing seating (ring rides on the pin end), not the pin root |
| Crank arm (7075), blade 4 | Section at the spar-bore edge (x′ 4.05), corner; torsion 1.45, in-plane 1.76, out-of-plane 0.85 N·m | 29.6 / 15.3 (static vM 44.9) | **4.02** (99 %: 3.34) | **3.64** | 1.5 | Pass |
| Crank bore edge (7075), SCREENING | Lower edge z −19.0: rigid-pin edge pressure 144 MPa × Lamé 1.38, no interference | 129.0 / 49.0 | **0.95** | **0.87** | 1.5 | **Fails screening** |
| Same | + H7/m6 max interference (hoop 152 MPa) | 129.0 / 201.4 | **0.76** | **0.70** | 1.5 | **Fails screening** |
| Same | + H7/p6 max interference (hoop 254 MPa); static 1.11 on Sy | 129.0 / 302.9 | **0.67** | **0.63** | 1.5 | **Fails screening** |
| Press fit, Lamé (hub OD 10) | 12 µm / 20 µm interference | p 110 / 184; hoop 152 / 254 MPa | | | | Mean stress at the bore |
| Eccentric pin (by-product) | Boss top z −43, M max 1.56 N·m, Kf = 1 | 116.7 / 130.9 (max 248) | 3.39 | 3.02 | 1.5 | Pass if Kf ≤ 2.0 |
| Insert slot wall | Line contact at the boss-top edge, walls carrying the pin moment: q 118 N/mm, Hertz p0 1044 MPa | | **0.44** (first yield, 461 MPa) | **0.42** | 1 | **Fails** (also on shakedown, 0.53) |
| Insert slot wall | Across-slot force only (clamp carries both moments): p0 240 MPa | | 1.92 | 1.81 | 1 | Pass |
| Insert slot-wall shear-out | Across force, 2 × 2.5 × 7 mm² | τ 1.25 | 166 | 148 | — | Pass |
| Insert stop thread, M3 in 2.4 mm of 6061 | Along-slot force 39-107 N through the set screw; half the pitch-diameter cylinder, 10.1 mm² | τa 3.4 / τm 7.3 | 10.5 | 9.5 | 1.5 | Pass |
| Insert stop bridge (x 18-20.4), SCREENING | Simply supported beam, net 5.3 × 2.4 | 10.9 / 23.4 | 5.28 | 4.76 | 1.5 | Pass |
| Clamp requirement (information) | Along-slot moment about the boss top (Σ h Fx): max 1.47, mean 0.71 N·m. Along-slot force 39-107 N (mean 67.7); across-slot −43.6 to +2 N (mean −21.7) | | | | | The open clamp design (A07-011) must carry these |
| Crank-spar bond | Torsion only, 2.13 N·m, uniform shear on Ø8 × 4.5 | τ max 4.70 | **1.06** | **1.03** | ≥ 1 on 5 MPa | Marginal |
| Crank-spar bond, SCREENING | + in-plane force 99 N and out-of-plane moment 1.48 N·m (bonded-sleeve formulas) | τ 6.4; radial 36.5 MPa | **0.78** | **0.75** | ≥ 1 on 5 MPa | **Fails screening**. Radial (peel) stress has no allowable |

**Notes:**
- **Crank pin static strength:** factor ≥ 6.5 against the 1400 MPa lower bound of Su.
- **Crank-bore screening:** it uses the Lamé internal-pressure factor on the local rigid-pin edge pressure. It is an approximation: the hoop stress of a localised bearing pressure is not exactly Lamé's. It reproduces the order of the old FE: σa 91 MPa at the corner for a 27 N amplitude, against about 3.5 MPa/N here.
- **Status of the crank bore:** it stays **not established until the FE**, but no reading of the hand check reaches 1.5 with the drawn 4.5 mm crank.

### 5.2 Crank bore: fix options (SCREENING, same method)

A boss under the crank around the pin lengthens the bonded length and shortens the lever. The blade-1 rod eye top is at z −23.5, so the boss can be at most 3.5 mm with 0.5 mm clearance. The mass is for four cranks, 7075.

| Boss height | Boss OD | Fit | Fit hoop | Design | Bound | Mass |
|---|---|---|---|---|---|---|
| 0 (as drawn) | — | slip fit + Loctite 648 | 0 | 0.95 | 0.87 | 0 |
| 0 | — | H7/m6 max 12 µm | 152 MPa | 0.76 | 0.70 | 0 |
| 0 | — | H7/p6 max 20 µm | 254 MPa | 0.67 | 0.63 | 0 |
| 2.0 | 10 | slip fit + Loctite 648 | 0 | 2.20 | 2.01 | +1.48 g |
| 2.0 | 8 | slip fit + Loctite 648 | 0 | 1.82 | 1.67 | +0.85 g |
| 2.0 | 10 | H7/m6 max | 152 MPa | 1.39 | 1.31 | +1.48 g |
| 2.0 | 8 | H7/m6 max | 160 MPa | 1.21 | 1.14 | +0.85 g |
| 2.0 | 10 | H7/p6 max | 254 MPa | 1.11 | 1.06 | +1.48 g |
| 3.5 | 10 | slip fit + Loctite 648 | 0 | 3.52 | 3.21 | +2.60 g |
| 3.5 | 8 | slip fit + Loctite 648 | 0 | 2.92 | 2.66 | +1.48 g |
| 3.5 | 10 | H7/m6 max | 152 MPa | 1.82 | 1.73 | +2.60 g |
| 3.5 | 8 | H7/m6 max | 160 MPa | 1.61 | 1.52 | +1.48 g |
| 3.5 | 10 | H7/p6 max | 254 MPa | 1.37 | 1.32 | +2.60 g |
| 3.5 | 8 | H7/p6 max | 267 MPa | 1.23 | 1.19 | +1.48 g |

**Reading of the table:**
- With the drawn H7/p6, no boss that fits reaches 1.5.
- The cheapest passing options in this screening are:
  - a 2 mm × Ø8 boss with a slip fit and Loctite 648 (+0.85 g);
  - a 3.5 mm × Ø8 boss with H7/m6 (+1.48 g).

  The spare mass to T/W 2.5 was 2.1 g at 534.0 g (HANDOFF_CAD §5).
- A slip fit makes the joint rely on the Loctite 648 bond and on the pin seating, so it needs a coupon test.
- The boss also lowers the pin's lever, by 2-3.5 mm.
- These options are **not verified**. They need the FE (a deck parameter) and a CAD change.

### 5.3 Crank-spar bond: fix options (SCREENING)

The option is a hub (collar) of the crank, OD 10, extending up the spar above the crank. There is 5.5 mm of room up to the pivot-bushing flange at z −9. The shear factor is against the project's 5 MPa allowable; the formulas are as in §5.1.

| Bond length | Shear factor design | Shear factor bound | Radial (peel) peak | Shear peak | Mass, 4 cranks |
|---|---|---|---|---|---|
| 4.5 mm (as drawn) | 0.78 | 0.75 | 36.5 MPa | 6.42 MPa | 0 |
| 7.0 mm | 1.21 | 1.17 | 16.3 MPa | 4.13 MPa | +0.76 g |
| 10.0 mm | 1.73 | 1.67 | 8.8 MPa | 2.89 MPa | +1.67 g |

**Caveats:**
- The Ø1.5 cross-pin is not credited.
- The radial stress has no allowable in the project.
- The FE of `crank_v213` (bonded spar stub) gives the real interface tractions; a deck for the hub option is a parameter change.
- The pin-moment part of the bond load would also fall with the crank-bore boss of §5.2 (shorter lever).

## 6. Interim loads (comparison only)

No hand check was run on interim loads: the v21.3 set arrived first. These are the interim values collected during the pause, from auditor 03 (v21.1 masses, 14.5 g blade), against the v21.3 set:

| Quantity (2505 rpm, μ 0.09) | Interim A03 central / bound | v21.3 design / bound |
|---|---|---|
| Crank-pin force, max | 57.0 / 60.6 N | 55.0 / 62.6 N |
| Rod axial | −50.6 / +64.7 N | −48.7 (crank eye) / +65.4 (eccentric eye) N |
| Eccentric-pin resultant, mean / peak | 64.4 / 111.5 N | 72.7 / 110.4 N (bound peak 120.7) |
| Along / across slot, mean | 61.0 / −20.5 N | 67.7 / −21.7 N |
| Eccentric-pin bending, Ø4 | 208 / 222 MPa | 248 MPa at 1.56 N·m (bound 1.76 N·m) |

## 7. Limitations and caveats

1. **No FE yet.** The crank-bore and bond rows are SCREENING estimates. Their verdicts are early warnings and must be replaced by the converged FE read-out. The pin and arm rows are nominal (Kf = 1).
2. **The crank-pin joint is idealised as bonded.**
   - A press fit can slip at the edge and fret.
   - No named handbook value for the fretting Kf at a press-fit exit was found today. The Kf allowance is reported instead (pin 2.2, eccentric pin 2.0).
   - A coupon at the real load is the proper gate. A04-030: 1e6 cycles at ± 35 N is too little.
3. **The insert's load path depends on the undefined eccentric-pin clamp (A07-011).**
   - The FE tie stands for "positional restraint" and shares the across-slot load between the two walls.
   - The physical line contact is covered by the Hertz hand check.
4. **Loads.** The 2D CFD is used unreduced; the bound covers aero 0-1.25 and e 14.4. Rigid-link loads; dynamic amplification up to about 10 % is not included (LOADS.md). The crank-pin retainer mass is not included.
5. **Materials.**
   - Typical, not A/B-basis, values with 50 % reliability. At 99 % (ke 0.814) every fatigue factor drops by about 15 % (in the JSON).
   - The 5e8-cycle strengths cover about 3300 h at 2505 rpm.
   - The ISO 286 deviations and the 6800 land are to be confirmed.
6. **Not modelled.** Threads (smooth M3 bore), the PA-CF turntable, the Ø1.5 cross-pin, the retainer groove (its position is not chosen; a groove above a bearing would sit in the pin's bending zone), and rotor unbalance and start-stop loads.

## 8. Record of the preparation pass (26 Nov, paused 19:40)

**Files read before the pause:**
- the audit (§1-5, change rows) and auditors 03, 04 and 07 (notes, findings);
- `cad/v21_2/CHANGES.md`, `fixes_2026_11_25.py`, `HANDOFF_CAD.md` and the v21.2 LISP;
- sheets 05 / 06;
- `crank_solid.py`, `final_checks_v21_1.py`, `template_fea.py`, `parse_dat.py`, `ccx.sh`, `runs/final_v21_1/crank_v211*.json`, `FEA_template_tables.md`, `vectoring.py` (`link_loads`) and `optimise_v21_1.py` (225-284).

**Read after resuming:** `cad/v21_3/*` (CHANGES, LISP diff, mass CSV, `verify_v21_3.py`), `../V21_3_INPUTS.md`, `../loads/LOADS.md` and its CSVs.

**Old values, for comparison only (not results):**
- `crank_v211.json`: crank 1.629, pin 2.946.
- `crank_v211_ch05.json`: crank 1.221, pin 2.326.
- All four have the reversed load, 2490 rpm LOAD-1 loads and a singular corner.
- Insert 1.86: the v19 Ø5 sleeve basis.
