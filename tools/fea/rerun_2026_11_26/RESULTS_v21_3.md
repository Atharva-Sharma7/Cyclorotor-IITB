# CalculiX results for CAD v21.3 (task A1), 27 Nov 2026

**Status: in progress.** Sections marked *pending* fill in as the runs finish; every number here names its file.

Geometry is CAD v21.3 as built in AutoCAD on 27 Nov 2026 (branch `cad-v21_3`, `cad/v21_3/CHANGES.md`, items 1-12 and 16). Loads are the 26 Nov v21.3 load set (`loads/LOADS.md`): 115.08 mm rods, 16.13 g blade, 2505 rpm.
- **Design case:** `SF16_e14_n2505_mu0.09_a1`.
- **Bound:** the lowest factor over all 10 written cases.

## 1. Tools and checks

**CalculiX 2.21.** This is the Ubuntu package `calculix-ccx 2.21-1build1` with SPOOLES (`libspooles2.2t64 2.2-16`). It was unpacked without root into `~/opt/calculix` in WSL on 27 Nov, and both `.deb` files match the SHA256 in the Ubuntu archive index. Runs go through `run_fe_v21_3.sh`, one job per queue. Each job:
- has a 4.5 GB virtual-memory cap;
- waits until enough memory is free;
- runs with oom_score_adj 1000;
- records wall time and peak memory in `<job>.time`.

**Direct and iterative solvers.** SPOOLES is direct. For the meshes too big for it, the iterative solver (`SOLVER=ITERATIVE CHOLESKY`) was used, after this check on `crank_v213_L1` (`crank_pin_insert/compare_solvers_crank_v213_L1.json`):

| Unit cases | Largest displacement difference, iterative vs SPOOLES |
|---|---|
| 8 bearing loads, 2 body accelerations, centrifugal, angular acceleration | ≤ 6.5e-4 of the step's peak |
| Press-fit case PF (thermal analogue) | **31 %**: the iterative solver stops a thermal step after 185 iterations; its limit scales with the load |

So the iterative solver is used only where it was checked:
- **Crank press fit:** comes from the SPOOLES levels L1-L2 only. The crank L3 run (iterative) covers the mechanical cases, that is, the slip-fit read-outs.
- **Insert preload** (thermal analogue on the shank): here the iterative solver does converge.
  - On `insert213_e110_L1` it gives the same shank force per unit case as SPOOLES (597.32 N) and every read-out to within ±0.01 (`crank_pin_insert/post_v213_insert_insert213_e110_L1.json`).
  - On the L2 meshes the shank force per unit case is within 0.6 % of L1 at all three pre-sets: 594.0 / 559.4 / 648.6 N against 597.3 / 562.4 / 651.8 N (`post_v213_insert_insert213_*_L2_it.json`).
- A `*PRE-TENSION SECTION` version of the insert deck (`insert213p_e110_L1`) was tried first and dropped. On a tetrahedral mesh, elements that touch the cut plane only at an edge or a corner bridge it, so the section did not carry the applied pre-tension.

**Run records on this laptop** (`crank_pin_insert/decks/<job>.time`):

| Deck | Nodes | Solver | Peak memory | Wall time |
|---|---|---|---|---|
| `crank_v213_L1` | 47k | SPOOLES | 1.4 GB | 4 min |
| `crank_v213_L2` | 106k | SPOOLES | 4.4 GB | 21 min |
| `crank_v213_L3` | 194k | SPOOLES | over 7 GB: killed by the kernel, after which WSL stopped the distribution and the CFD with it | |
| `crank_v213_L3_it` | 194k | iterative | 0.95 GB | 89 min |
| `crank_v213b20h10_L1_it` / `_L2_it` | 52k / 121k | iterative | 0.27 / 0.63 GB | 27 / 49 min |
| `insert213_e110_L1` (and e116, e103) | 87k | SPOOLES | 2.8-2.9 GB | 8-9 min |
| `insert213_e110_L2_it` (and e116, e103) | 180-184k | iterative | 0.89-0.92 GB | 46-55 min |

On the same L1 decks the iterative solver used a sixth to a seventh of the SPOOLES memory, at about 4 times the run time.

## 2. Summary for Table 7.2

FOS is the critical-plane Goodman factor at the read-out point (at least 0.5 mm from every singular line), design case / bound over all 10 cases. Max stress is the alternating / mean normal stress on the critical plane at that point. Converged means the last mesh step changes the factor by 3 % or less (§8).

| Component | Critical load case | Max stress | Max deflection | FOS (target) | Status |
|---|---|---|---|---|---|
| Crank, 7075, as drawn (H7/p6 pin, 20 µm) | Design case, blade 4 (longest lever); bound case e 14.4, a 1.25 | Bore edge, inboard, 0.3-0.5 mm above the chamfer: σa 17.9, σm 232 MPa (press-fit mean) | 0.404 mm, blade-4 pin end | 1.85 / 1.80 (1.5) | **Meets**, converged (L1-L2 for the press fit; L1-L3 slip fit 2.04 / 1.84) |
| Crank pin, hardened steel Ø4 | As above | At the bore exit: σa 124, σm 187 MPa (p6) | as above | 2.88 / 2.74 with Kf = 1 (1.5) | **Not established (FE open)**: meets only if the fretting factor at the press-fit exit is at most 1.9 (2.4 with a slip fit); no handbook value found |
| Crank-spar bond, CFRP spar in the Ø8.1 bore, 4.5 mm | Worst instant of the revolution | Area-weighted mean shear 9.00 / 9.96 MPa | | 0.56 / 0.50 on the 5 MPa epoxy allowable (1.0) | **Not established (FE open)**. The boss + 10 mm hub variant gives 0.84 / 0.77, still short. A credited cross-pin or a joint-qualified allowable is needed |
| Eccentric pin, clamped (Ø7 × 1.5 collar, M3 tail, 1.2 kN) | Preload + design case, pre-set 11.0 mm, along-slot force through the stop | Above the collar: σa 127, σm 124 MPa. Shank: σa 31, σm 164 MPa | 0.16 mm, pin top | Above the collar 3.25 / 2.88; shank 5.86 / 5.54; thread tail 17 without a thread Kf (1.5) | **Meets**, converged L1-L2 (3 %) |
| Insert, 6061 (4 mm boss, web, disc) | Preload + design case, pre-set 11.0 mm | Disc top, 0.6 mm from the unfilleted boss-base edge: σa 30.5, σm 50.6 MPa (L2) | (0.16 mm, as above) | 2.07 / 1.85 on L2 (1.5) | *Pending*: the L2 mesh has 1 mm elements at that point; edge-refined runs in §4 |
| Eccentric limit speed (CalculiX confirmation) | +25 % compliance, pre-set re-trimmed to e_eff 14.0-14.4 mm at 2495 rpm | | | 2618-2718 rpm, against 2756 rpm needed | **Not met** at +25 % compliance. At nominal compliance it is met at 15 and 30 N/µm; at 7.5 N/µm it is missed by 30 rpm with the 14.4 trim. The CalculiX cage compliance confirms the Python value within 0.07 %. The FE pin and insert compliance lowers every limit by 3-5 rpm. The pre-set is trimmed on the rig (drawing 06) |
| Strut spigot joints (6061 spigot Ø2.46 bonded 6 mm into the Ø4.5/2.5 CFRP strut) | 252 N axial strut load | Bond shear: average 5.39 MPa; peak 20.0 MPa at 0.1 mm from the bond end. Peel 19.0 MPa | | 1.48 on the project's 8 MPa average-shear allowable | Meets the project's average-shear rule. The end peaks are 3.7× the average, so the joint depends on the adhesive and the gap, which are not yet specified |
| Rotor modes (CalculiX cross-check) | 0 and 2505 rpm | | | | Not established (FE open): the prepared CalculiX decks do not run correctly (§6). The Python modal model stands, with its own checks |

## 3. Crank, crank pin and crank-spar bond (L1-L3 done; the variant L1-L2)

**Model** (`crank_pin_insert/build_crank.py`, README §4.1):
- 7075 crank 10 × 4.5 with the Ø4 H7 bore that checklist item 12 has now cut in the CAD, and a 0.5 × 45° chamfer at the bore exit;
- hardened Ø4 × 27.5 pin (all four blades equal);
- CFRP spar stub bonded in the Ø8.1 bore and clamped at the lower bushing centre.

**Unit cases:**
- the four 684ZZ seat loads;
- crank and pin inertia (two accelerations, centrifugal, angular acceleration);
- the press fit, as a 10 µm thermal analogue.

They are superposed over the revolution with the 26 Nov load set, with critical-plane Goodman (7075: Se 133.3, Su 572 MPa; pin: Se 579.7, Su 1400 MPa).

**Variants (items 13-14):**

| Variant | Boss | Hub (bond) | Mass, 4 cranks | Fit |
|---|---|---|---|---|
| `v213` | none (as drawn) | none (4.5 mm bond) | | H7/p6 press fit |
| `v213b20h10` | 2 mm × Ø8 under the crank | OD 10 hub to z −9.5 (10 mm bond) | +0.63 g per crank, 2.52 g in all | slip fit + Loctite 648 |
| `v213b35h10` | 3.5 mm boss | as above | | slip fit + Loctite 648 |

The 3.5 mm boss would clash with blade 1's upper pin retainer at z −23.4 (item 10), so it is a sensitivity case only.

**Meshes:**

| Level | Nodes | Notch size | Solver |
|---|---|---|---|
| L1 | 47k | 0.24 mm | SPOOLES |
| L2 | 106k | 0.12 mm | SPOOLES |
| L3 | 194k | 0.06 mm | iterative, without the press-fit case (§1) |

**As drawn (`v213`), blade 4** (longest lever, the governing blade). Design / bound, L1 → L2, and → L3 for the slip fit (`crank_pin_insert/post_v213_crank_v213.json`):

| Location | Fit | d ≥ 0.25 mm | d ≥ 0.5 mm | d ≥ 1.0 mm |
|---|---|---|---|---|
| Crank bore edge (7075) | slip (bond only) | 1.70 / 1.56 → 1.39 / 1.25 → 1.31 / 1.19 | 2.13 / 1.91 → 2.07 / 1.88 → **2.04 / 1.84** | 3.06 / 2.71 → 3.08 / 2.72 → 3.08 / 2.72 (arm root) |
| Crank bore edge | H7/m6 max (12 µm) | 1.80 / 1.65 → 1.49 / 1.30 | 2.23 / 1.98 → 2.18 / 1.97 | 3.06 / 2.71 → 3.08 / 2.72 |
| Crank bore edge | **H7/p6 max (20 µm, as drawn)** | 1.71 / 1.62 → 1.49 / 1.30 | 1.85 / 1.81 → **1.85 / 1.80** | 2.00 / 1.97 → 2.01 / 1.97 |
| Crank pin at the bore exit | slip | 3.67 / 3.46 → 3.28 / 3.11 → 3.33 / 3.09 | 3.67 / 3.46 → 3.66 / 3.44 → 3.68 / 3.46 | 3.84 / 3.62 → 3.81 / 3.58 → 3.83 / 3.60 |
| Crank pin at the bore exit | H7/p6 | 2.85 / 2.73 → 2.59 / 2.46 | 2.85 / 2.73 → **2.88 / 2.74** | 3.40 / 3.26 → 3.32 / 3.18 |

- **Stresses at the read-out point** (design case, d ≥ 0.5 mm, L2):
  - crank bore edge, slip: σa 59.5, σm 21.7 MPa;
  - crank bore edge, p6: σa 17.9, σm 232 MPa (the press fit sets the mean);
  - pin, p6: σa 124, σm 187 MPa.
- **Convergence.** At d ≥ 0.5 and 1.0 mm, L2 → L3 changes by at most 2 % (slip fit), and L1 → L2 by at most 3 % for every fit. So those read-outs are converged. At 0.25 mm the crank value keeps dropping (−18 % L1 → L2, −6 % L2 → L3). That is the pull of the bonded corner, so it is not read as a result.
- **Governing point.** The inboard side of the bore, 0.3-0.5 mm above the chamfer top (`crank_pin_insert/crank_v213_L2_goodman.png`; grey marks the nodes nearer than 0.5 mm to a singular line, which are not read).
- **Against the 26 Nov screening** (0.95 / 0.87 slip; 0.67 / 0.63 p6): the FE shows the bore edge meets 1.5 as drawn, and the Lamé edge-pressure screening was over-conservative. The press fit lowers the factor through its mean stress (hoop 230-260 MPa at the governing point).
- **Crank pin** (hardened steel, Kf = 1). It meets 1.5 if the fretting factor at the press-fit exit is at most 2.88 / 1.5 = 1.9 (p6), or 2.4 with a slip fit. No handbook fretting factor for this exit was found, so the pin is not established until that factor is known (FE open).
- **Largest deflection** (design history): the blade-4 pin end, 0.403 / 0.404 / 0.404 mm (L1 / L2 / L3). Blades 1-3: 0.22 / 0.28 / 0.34 mm.

**Crank-spar bond.** Tractions are taken on the crank side of the bonded bore. Measures:
- **area-weighted mean shear:** torsion plus the pin's out-of-plane moment and the in-plane force, at the worst instant of the revolution;
- **local peak** at 1 mm from the bond ends.

Both are compared with the project's 5 MPa epoxy allowable, which is an average-shear value.

| Variant | Bond length | Area-weighted mean shear (design / bound) | Factor on 5 MPa | Peak shear / peel at 1 mm from the ends |
|---|---|---|---|---|
| As drawn | 4.5 mm | 9.00 / 9.96 MPa (L2; L1 9.11 / 10.08, L3 8.95 / 9.91) | **0.56 / 0.50** | L2 19.0 / 21.0 MPa, peel 5.4 / 6.1 MPa; L3 17.6 / 18.9 MPa, peel 5.6 / 6.4 MPa |
| Boss + 10 mm hub | 10 mm | 5.94 / 6.51 MPa (L2; L1 6.01 / 6.58) | **0.84 / 0.77** | L2 17.0 / 18.8 MPa, peel 16.2 / 18.4 MPa |

- The hand screening gave 6.4 MPa (4.5 mm) and 2.9 MPa (10 mm).
- The FE averages are higher, because the bond also carries the pin's out-of-plane moment as an axial shear couple along the spar.
- The model bonds rigidly (no adhesive layer), so the end peaks are upper bounds. The area-weighted mean is the measure to compare with the allowable.
- **Verdict.** The hub cuts the bond stress by a third, but neither variant meets the 5 MPa allowable: **not established (FE open)**. The Ø1.5 cross-pin is in neither the CAD nor the model. A credited mechanical key (the cross-pin), or an adhesive allowable qualified for this joint, is needed to close it.

**Boss + hub (`v213b20h10`), slip fit, blade 4**, L1 → L2 (iterative solver, `post_v213_crank_v213b20h10.json`):
- crank bore edge 2.11 / 1.92 → 1.87 / 1.72 (0.25 mm), 2.74 / 2.50 → **2.49 / 2.27** (0.5 mm; σa 49.5, σm 17.3 MPa), 3.69 / 3.38 → 3.63 / 3.28 (1.0 mm);
- pin 4.01 / 3.79 → 4.05 / 3.81 (0.5 mm);
- largest deflection 0.323 → 0.324 mm.

On L2 the boss raises the bore-edge factor by 20 % at 0.5 mm (2.49 against 2.07). The variant's 0.5 mm read-out still drops 9 % from L1 to L2, so it is not converged. Its L3, and the 3.5 mm boss (`crank_v213b35h10_L2.inp`, built), were not run, to give the CFD the machine back. The as-drawn crank is the reference.

## 4. Clamped eccentric pin and insert (L1 and L2 done)

**Model** (`crank_pin_insert/build_insert_v213.py`, CAD v21.3 as built in AutoCAD, checklist item 3).

*Geometry:*
- 6061 insert: 4 mm boss, ttz −51.5.
- 5.7 × 2.0 nut channel under the web.
- Hardened pin: Ø7 × 1.5 collar on the boss top, M3 tail, DIN 562 M3 nut.
- Mesh masses: insert 5.914 g, pin 3.167 g, nut 0.328 g, against 5.91 / 3.17 / 0.33 g in the CAD.

*Joint* (preloaded, modelled as neither separating nor slipping):
- the collar underside is tied to the boss top, and the nut top to the channel ceiling;
- the pin body is free in the slot;
- the 1.2 kN preload is an axial thermal analogue on the shank, scaled by the shank's section force (`SSHANK` section print, step PL).

*Unit cases and supports:*
- Rod loads at the four MR84ZZ seats.
- Set-screw pair, for the variant where the along-slot force goes through the stop.
- Supports as on 26 Nov: 6800 seat, assumed shoulder land, gear-torque reaction at the disc OD.

**Solver check** (`post_v213_insert_insert213_e110_L1.json`). The iterative solver reproduces every SPOOLES read-out of `insert213_e110_L1` to within ±0.01, preload included. So the L2 meshes (183k nodes, too big for SPOOLES here) are run with it.

**L1 results** (86-87k nodes; SPOOLES). Design / bound. Read-outs are at a distance from:
- the collar and nut rims;
- the slot edge where it runs under them;
- every unfilleted concave edge;
- the supports.

| Pre-set | 6061 insert, d ≥ 0.25 mm | d ≥ 0.5 mm | d ≥ 1.0 mm | Pin above the collar, d ≥ 0.5 mm | Shank, d ≥ 0.5 mm | Thread tail, d ≥ 0.5 mm (no thread Kf) |
|---|---|---|---|---|---|---|
| 11.0 mm | 2.10 / 1.87 | 2.62 / 2.34 | 3.45 / 3.09 | 3.34 / 2.97 | 6.02 / 5.70 | 17.1 / 17.0 |
| 11.6 mm | 1.88 / 1.67 | 2.61 / 2.34 | 3.03 / 2.71 | 3.29 / 2.92 | 5.98 / 5.56 | 16.8 / 16.6 |
| 10.3 mm | 2.19 / 1.96 | 2.45 / 2.18 | 3.32 / 2.97 | 3.37 / 3.00 | 5.68 / 5.42 | 18.1 / 17.9 |

The along-slot force through the stop (set-screw variant) changes the insert factors by at most 0.2.

**Clamp** (preload only, mean bearing pressure on the 6061):

| Pre-set | Under the collar | Under the nut |
|---|---|---|
| 11.0 mm | 87 MPa | 114 MPa |
| 11.6 mm | 94 MPa | 130 MPa |
| 10.3 mm | 78 MPa | 103 MPa |

- The hand estimates were 85 and 145 MPa (CHANGES.md item 3).
- At the rims the peaks are 260-350 MPa. They are singular, and as local bearing they are bounded by yield.
- **Gapping** (least compressive normal stress over every case, at least 0.25 / 0.5 / 1.0 mm in from the rim):

  | Pre-set | Collar | Nut |
  |---|---|---|
  | 11.0 mm | −9.9 / −18.1 / −36.7 MPa | −39 MPa |
  | 11.6 mm | −6.6 / −20.0 / −45.7 MPa | −50 MPa |
  | 10.3 mm | −2.1 / −8.7 / −30.7 MPa | −32 / −40 MPa |

  - Only the outer 0.25 mm of the collar rim lifts locally (up to +18 MPa right at the rim).
  - At the 10.3 mm pre-set the collar is close to opening at 0.25 mm. That is the smallest margin of the clamp.
  - The hand separation margin (2.0×) is about the whole collar; the FE confirms the clamp does not open, but with less margin at the low pre-set.

**L2 results** (180-184k nodes; iterative solver). Design / bound, L1 → L2:

| Pre-set | 6061 insert, d ≥ 0.5 mm | d ≥ 1.0 mm | Pin above the collar, d ≥ 0.5 mm | Shank, d ≥ 0.5 mm | Thread tail, d ≥ 0.5 mm |
|---|---|---|---|---|---|
| 11.0 mm | 2.62 / 2.34 → **2.07 / 1.85** | 3.45 / 3.09 → 3.46 / 3.10 | 3.34 / 2.97 → 3.25 / 2.88 | 6.02 / 5.70 → 5.86 / 5.54 | 17.1 → 17.2 |
| 11.6 mm | 2.61 / 2.34 → **2.27 / 2.03** | 3.03 / 2.71 → 3.50 / 3.14 | 3.29 / 2.92 → 3.26 / 2.90 | 5.98 / 5.56 → 5.78 / 5.44 | 16.8 → 16.8 |
| 10.3 mm | 2.45 / 2.18 → **2.24 / 1.99** | 3.32 / 2.97 → 3.63 / 3.24 | 3.37 / 3.00 → 3.25 / 2.88 | 5.68 / 5.42 → 5.67 / 5.41 | 18.1 → 17.7 |

- **Pin, shank and thread tail:** converged within 3 %.
- **Insert body at d ≥ 0.5 mm:** drops 9-21 % from L1 to L2, so it is not converged.
  - On L2 the governing point is on the disc top, 0.6 mm outside the unfilleted edge where the boss's left arc (R4.5 about the slot end) stands on it: x 5.9-6.9, y 3.0-3.3, z −47.5 / −46.9 (`post_v213_insert_insert213_*_L2_it.json`; plot `crank_pin_insert/insert213_e110_L2_goodman.png`).
  - **The levels L1-L3 do not refine there.** Their local refinement follows the clamp rims and the slot walls. The tetrahedra within 1 mm of the point have edges of 1.2 / 1.0 / 0.87 mm on L1 / L2 / L3 (read from the decks, 27 Nov), so the point lies inside the first element from the edge on every level. The L1 → L2 drop is the mesh, not a trend, and the built L3 deck (413k nodes) would not settle it, so it was not run.
  - **Edge-refined levels** (`build_insert_v213.py` levels `L2e`, `L3e`): the L2 mesh plus a band along the boss-base arc, with 0.24 mm and 0.12 mm elements within 0.7 mm of the edge. Results: *pending*.
  - **Drawing 06 should give an internal radius** (for example R0.5) at the boss-base edge and at the web-to-disc junctions. That removes the sharp edge the factor depends on.
- **Largest deflection** (preload plus the design history, along-slot force through the stop): 0.16 mm at the top of the pin (L2).

**Clamp contact, area-weighted** (`post_v213_contact.json`; insert side, worst instant over every case, with and without the stop):

| Pre-set (L1 / L2) | Collar land | Collar preload mean | Collar share in tension | Collar, least compressive ≥ 0.25 / 0.5 mm from both edges | Nut land | Nut preload mean | Nut share in tension | Nut, least compressive |
|---|---|---|---|---|---|---|---|---|
| 11.0 mm | 14.9-15.0 mm² | 74-75 MPa | 8.6 / 10.0 % | −1.7 / −26 → +4.2 / −22 MPa | 9.1-9.5 mm² | 109-113 MPa | 4.4 / 2.8 % | −56 / −57 MPa |
| 11.6 mm | 12.8 mm² | 85-86 MPa | 4.1 / 3.7 % | −14 / −29 → −11 / −27 MPa | 8.4-8.8 mm² | 122-125 MPa | 4.7 / 3.1 % | −72 / −74 MPa |
| 10.3 mm | 17.8 mm² | 64 MPa | 11.4 / 11.1 % | +5.4 / +0.1 → +7.9 / +0.4 MPa | 11.6-12.0 mm² | 90-92 MPa | 3.5 / 2.1 % | −32 / −36 MPa |

The hand estimates were collar land about 14 mm² at 85 MPa, nut land about 8 mm² at 145 MPa.
- At the worst instant, opening is confined to the edges of the lands: at most 11 % of the collar land and 5 % of the nut land.
- The clamp does not separate at any pre-set.
- The margin is smallest at the 10.3 mm pre-set, where the middle of the collar land just reaches zero contact pressure.
- The linear tied model cannot follow the local opening itself. The load path near the edges would shift slightly onto the compressed part of the land.

**What this settles against the 26 Nov screening** (`hand_checks.md`): the line contact that gave 0.44 / 0.42 is gone. With the clamp carrying the moments, every fatigue check meets 1.5 at 0.5 mm on L2, at all three pre-sets: the 6061 insert, the pin, the shank and the thread tail. Bearing under the collar and the nut, preload means of 64-125 MPa, is 2.2-4.3 times below the 276 MPa yield of 6061 (hand estimate under the nut: 1.9×). The lowest is the insert body, at 1.85 bound (11.0 mm pre-set), which is not yet converged at the unfilleted boss-to-web edge.

## 5. Eccentric limit speed: CalculiX confirmation

**Cage compliance** (`limit_speed/ccx_decks/`, 8 decks, all run, `post_decks.json`). c_total in mm/N, with the frame, strut and pin terms added as in `limit_speed.py`:

| Bearing seats | CalculiX | Superposition used on 26 Nov | Difference |
|---|---|---|---|
| 7.5 N/µm | 0.044022 | 0.044049 | −0.06 % |
| 15 N/µm | 0.040890 | 0.040917 | −0.07 % |
| 30 N/µm | 0.039323 | 0.039350 | −0.07 % |
| Rigid | 0.037757 | (not computed) | |

The parser check `post_decks.py --check` passes against the stored v19 job.

**Eccentric pin with the v21.3 clamp** (`limit_speed/ecc_compliance_fe.py` → `ecc_compliance_fe.json`). The insert FE (`insert213_e110_L1`: pin, collar clamp, boss, web and disc, on the idealised 6800 and disc supports) gives c_ecc = 4.76e-4 mm/N. The 26 Nov hand value was 1.69e-4, for a bare cantilever fixed at the old boss top. The insert's own bending makes the difference.

**Re-run** (`limit_speed/limit_speed_fe.py` → `limit_speed/fe_27nov/`; the 26 Nov outputs are unchanged). SF16 blade, μ 0, aero ×1:

| Seats | e_eff trim at 2495 | Pre-set (mm) | Limit, nominal compliance | +25 %, re-trimmed | +25 %, not re-trimmed |
|---|---|---|---|---|---|
| 7.5 N/µm | 14.0 | 11.01 | 2784 | 2660 | 2490 |
| 7.5 N/µm | 14.4 | 11.24 | **2726** | 2618 | 2438 |
| 15 N/µm | 14.0 | 11.22 | 2832 | 2697 | 2533 |
| 15 N/µm | 14.4 | 11.46 | 2768 | 2650 | 2476 |
| 30 N/µm | 14.0 | 11.33 | 2859 | 2718 | 2557 |
| 30 N/µm | 14.4 | 11.57 | 2792 | 2668 | 2497 |

Target 2756 rpm (1.1 × 2505). The 26 Nov values were 3-5 rpm higher (`limit_speed/limit_speed.json`), so the verdict is unchanged. The pre-sets fall in the drawn 11.0-11.6 mm, nominal 11.3 (sheet 06).

## 6. Rotor modes: CalculiX cross-check not achieved

The decks `modes/ccx/xcheck_K7.5_f0.inp` (0 rpm) and `xcheck_K7.5_ps2505.inp` (2505 rpm with prestress) were run on 27 Nov:
- **0 rpm deck.** It finishes, but gives 12 modes at 0.01 Hz, which is a free body. The two bearing springs are on nodes 59 and 74. These are the reference nodes of rigid bodies whose node sets also contain them (RB2, RB17), and they are also beam (B32R) nodes. CalculiX turns them into dependent nodes, so the springs act on constrained degrees of freedom.
- **2505 rpm deck.** The static prestress step stops with "*ERROR in add_sm_st: coefficient should be 0". The cause is the same, because the deck runs once the springs are removed.
- **Fixes tried** (`modes/ccx/fix_springs.py`, `*_fixed.inp`): taking the reference nodes out of their rigid-body sets, and replacing the grounded SPRINGA by SPRING1. Neither ran.

The bearings need their own nodes, tied to the beam nodes, and the rigid bodies need rebuilding in `modes/ccx_deck.py`. That was not done today. So the 26 Nov modal results (`modes/README.md`) stay Python-only, backed by their own checks K1-K7 (audit lower bound, exact overhung-rotor solution, mesh study, Dunkerley/Rayleigh bracket). In the report the CalculiX cross-check is "not established (FE open)".

## 7. Strut spigot joints (`strut_spigot/`)

**Model.** Axisymmetric CAX8 in CalculiX (`build_strut_spigot.py`):
- 6061 spigot Ø2.46, bonded 6.0 mm into the Ø4.5/2.5 CFRP strut;
- 0.02 mm bond line meshed with 4 elements through its thickness;
- epoxy E 2.5 GPa (assumed, a typical structural epoxy);
- 252 N axial on the tube end 20 mm away, spigot root fixed 2 mm outside the tube;
- three meshes, smallest element at the bond ends 0.010 / 0.005 / 0.0025 mm.

**Checks.** The axial reaction is 252.0 N. The FE average bond shear, 5.393 MPa, equals the hand value 252 / (2π · 1.24 · 6) = 5.391 MPa.

Bond line at mid-thickness (`post_strut.json`, `strut_spigot.png`):

| Distance from the bond end | Shear max L1 / L2 / L3 (MPa) | Peel max L3 (MPa) |
|---|---|---|
| 0 (end) | 25.7 / 24.4 / 24.5 | 31.0 |
| 0.05 mm | 21.3 / 21.5 / 21.6 | 25.2 |
| 0.10 mm | 19.7 / 20.0 / 20.0 | 19.0 |
| 0.25 mm | 16.4 / 16.5 / 16.6 | 11.3 |

- The load passes mostly at the tube-end side. There the aluminium spigot (EA 0.33 MN) still carries the whole 252 N, against the stiffer tube (EA 1.21 MN).
- The middle of the bond carries about 2 MPa.
- **Axial stress, nominal:** spigot 53 MPa, tube 23 MPa.
- **Axial stress at the corners where the parts end:** 154 and 45 MPa, singular and not converged. Read them only as "higher near the ends".

**Verdict.** It meets the project's 8 MPa average-shear rule at 1.48×, the same as the hand check. The end peaks (20 MPa shear and 19 MPa peel at 0.1 mm) are typical of a short, stiff, thin bond line. Whether they hold depends on the adhesive and the real gap, which are not specified. A thicker bond line or a softer, toughened adhesive lowers them; a scarfed tube end lowers the peel. Next phase: name the adhesive and the gap on drawing 07, and coupon-test the joint.

## 8. Mesh convergence

Factors are design / bound at the stated read-out distance; "change" is the last mesh step. The local element size is the mean tetrahedron edge within 1 mm of the governing point, read from the decks.

| Part and read-out | L1 | L2 | L3 | Change | Verdict |
|---|---|---|---|---|---|
| Crank bore edge, slip fit, d ≥ 0.5 mm | 2.13 / 1.91 | 2.07 / 1.88 | 2.04 / 1.84 | −1.4 / −2.1 % | converged |
| Crank bore edge, H7/p6 (as drawn), d ≥ 0.5 mm | 1.85 / 1.81 | 1.85 / 1.80 | (press fit not on L3, §1) | 0 / −0.6 % | converged |
| Crank pin, slip fit, d ≥ 0.5 mm | 3.67 / 3.46 | 3.66 / 3.44 | 3.68 / 3.46 | +0.5 / +0.6 % | converged |
| Crank pin, H7/p6, d ≥ 0.5 mm | 2.85 / 2.73 | 2.88 / 2.74 | | +1.1 / +0.4 % | converged |
| Blade-4 pin-end deflection | 0.403 mm | 0.404 mm | 0.404 mm | 0 % | converged |
| Crank-spar bond, area-weighted mean shear | 9.11 / 10.08 MPa | 9.00 / 9.96 MPa | 8.95 / 9.91 MPa | −0.6 / −0.5 % | converged |
| Crank bore edge, d ≥ 0.25 mm (not used) | 1.70 / 1.56 | 1.39 / 1.25 | 1.31 / 1.19 | −6 % | not converged: the bonded corner |
| Variant b20h10 crank bore edge, d ≥ 0.5 mm | 2.74 / 2.50 | 2.49 / 2.27 | | −9 % | not converged (L3 not run) |
| Variant b20h10 bond mean shear | 6.01 / 6.58 MPa | 5.94 / 6.51 MPa | | −1 % | converged |
| Eccentric pin above the collar, d ≥ 0.5 mm | 3.34 / 2.97 | 3.25 / 2.88 | | −3 % | converged |
| Eccentric pin shank, d ≥ 0.5 mm | 6.02 / 5.70 | 5.86 / 5.54 | | −3 % | converged |
| Insert body, pre-set 11.0, d ≥ 1.0 mm | 3.45 / 3.09 | 3.46 / 3.10 | | 0 % | stable, but see the next row |
| Insert body, pre-set 11.0, d ≥ 0.5 mm | 2.62 / 2.34 | 2.07 / 1.85 | | −21 % | not resolved: elements of 1.2 / 1.0 mm at the point; edge-refined levels in §4 |
| Insert preload, shank force per unit case | 597.3 N | 594.0 N | | −0.6 % | converged |
| Strut bond shear at 0.1 mm from the end | 19.7 MPa | 20.0 MPa | 20.0 MPa | 0 % | converged (§7) |

Mesh levels:
- crank: 47k / 106k / 194k nodes, notch size 0.24 / 0.12 / 0.06 mm (`decks/crank_v213_L*.json`);
- insert: 87k / 183k nodes (`decks/insert213_e110_L*.json`), plus the edge-refined `L2e` / `L3e` (§4);
- strut: smallest element at the bond ends 0.010 / 0.005 / 0.0025 mm.

## 9. Files and raw data

- **In git:** decks, scripts, logs, `.time`, the JSON summaries and the plots.
- **Outside git** (Part B step 7): CalculiX `.frd` / `.dat` output and the mesh arrays `meshes/*.npz`, packed in `fe_raw_v21_3.zip`. **Link: (to be added after the upload).**

## 10. Limitations

- Typical (not A/B-basis) strengths at 50 % reliability, as in the 26 Nov hand checks (`crank_pin_insert/README.md` §2.3).
- Linear models: the bonded and clamped joints are modelled as neither slipping nor separating. The hand margins for that are in CHANGES.md item 3, and the FE checks gapping under the collar and the nut.
- The CAD and the drawings have no internal fillets. Values on sharp re-entrant edges are singular and are not read; read-outs are at 0.25 / 0.5 / 1.0 mm from them.
