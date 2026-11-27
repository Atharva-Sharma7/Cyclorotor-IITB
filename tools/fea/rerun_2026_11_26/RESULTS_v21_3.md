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

So no thermal-analogue case is taken from the iterative solver:
- **Crank press fit:** comes from the SPOOLES levels L1-L2 only.
- **Insert preload:** applied with a `*PRE-TENSION SECTION` in the decks that need the iterative solver (`insert213p_*`). It was checked against the thermal analogue on the same mesh with SPOOLES. *Pending.*

**SPOOLES memory on this laptop:**

| Deck | Nodes | Peak memory |
|---|---|---|
| `crank_v213_L1` | 47k | 1.4 GB |
| `crank_v213_L2` | 106k | 4.4 GB |
| `insert213_e110_L1` | 87k | 2.9 GB |
| `crank_v213_L3` | 194k | over 7 GB: killed by the kernel, after which WSL stopped the distribution and the CFD with it |

## 2. Summary for Table 7.2

*Pending:* the crank, crank pin, bond, eccentric pin and insert rows, after the L2-L3 runs.

| Component | Critical load case | Max stress | Max deflection | FOS (target) | Status |
|---|---|---|---|---|---|
| Eccentric limit speed (CalculiX confirmation) | +25 % compliance, pre-set re-trimmed to e_eff 14.0-14.4 mm at 2495 rpm | | | 2618-2718 rpm, against 2756 rpm needed | **Not met** at +25 % compliance. At nominal compliance it is met at 15 and 30 N/µm; at 7.5 N/µm it is missed by 30 rpm with the 14.4 trim. The CalculiX cage compliance confirms the Python value within 0.07 %. The FE pin and insert compliance lowers every limit by 3-5 rpm. Gate: static pull test, then trim |
| Strut spigot joints (6061 spigot Ø2.46 bonded 6 mm into the Ø4.5/2.5 CFRP strut) | 252 N axial strut load | Bond shear: average 5.39 MPa; peak 20.0 MPa at 0.1 mm from the bond end. Peel 19.0 MPa | | 1.48 on the project's 8 MPa average-shear allowable | Meets the project rule. The peaks are 3.7× the average: the joint is not established until a bond coupon at the real gap and adhesive is tested |
| Rotor modes (CalculiX cross-check) | 0 and 2505 rpm | | | | Not achieved: the prepared decks do not run correctly in CalculiX (§6). The Python modal model stands with its own checks |

## 3. Crank, crank pin and crank-spar bond (*pending*)

## 4. Clamped eccentric pin and insert (*pending*)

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

The bearings need their own nodes, tied to the beam nodes, and the rigid bodies need rebuilding in `modes/ccx_deck.py`. That was not done today. So the 26 Nov modal results (`modes/README.md`) stay Python-only, backed by their own checks K1-K7 (audit lower bound, exact overhung-rotor solution, mesh study, Dunkerley/Rayleigh bracket). The report should say "CalculiX cross-check not run".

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

**Verdict.** It meets the project's 8 MPa average-shear rule at 1.48×, the same as the hand check. The end peaks (20 MPa shear and 19 MPa peel at 0.1 mm) are typical of a short, stiff, thin bond line. Whether they hold depends on the adhesive and the real gap, which are not specified, so a bond coupon at the real gap is the gate.

## 8. Mesh convergence (*pending for crank and insert*)

## 9. Files and raw data

- **In git:** decks, scripts, logs, `.time`, the JSON summaries and the plots.
- **Outside git** (Part B step 7): CalculiX `.frd` / `.dat` output and the mesh arrays `meshes/*.npz`, packed in `fe_raw_v21_3.zip`. **Link: (to be added after the upload).**

## 10. Limitations

- Typical (not A/B-basis) strengths at 50 % reliability, as in the 26 Nov hand checks (`crank_pin_insert/README.md` §2.3).
- Linear models: the bonded and clamped joints are modelled as neither slipping nor separating. The hand margins for that are in CHANGES.md item 3, and the FE checks gapping under the collar and the nut.
- The CAD and the drawings have no internal fillets. Values on sharp re-entrant edges are singular and are not read; read-outs are at 0.25 / 0.5 / 1.0 mm from them.
