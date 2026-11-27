# CycloDrone-M2: what to do now (27 Nov 2026, deadline 2 Dec)

**Read this first.** The two Stage 2 reports disagree because each was built on a different design version:

- The **Ansys/Fluent report** (27 Nov) uses **v21.1**: 505.1 g, 2480 rpm, and the structure and drive numbers from **before** the 22 Nov audit.
- The **OpenFOAM report** (25 Nov) uses **v21.2**: 534.0 g, 2495 ± 10 rpm, and the audit corrections.

The current design is **v21.3**. It is on GitHub in branch **`cad-v21_3`**, and from now on everyone works from it. The full list of differences is in `docs/report/Stage2_two_reports_conflicts.md`.

---

## 1. Get the current files (both of you)

Repository: https://github.com/Atharva-Sharma7/Cyclorotor-IITB (private; you already have access).

**If you have a git clone**, run these in its folder:

```powershell
git fetch origin
git switch cad-v21_3
git pull
```

**If you only have a ZIP download:** on GitHub, open the branch menu (top left, it says `main`) and pick `cad-v21_3`. Then use **Code → Download ZIP**. Do not work from an old ZIP of `main`: that is v21.1.

## 2. Which files are current

| Topic | Use this (v21.3) | Do not use (old) |
|---|---|---|
| CAD model | `cad/v21_3/cyclorotor_v21_3.stp` / `.dwg` / `.lsp` | `cad/cyclorotor_v21_1.*`, `cad/v21_2/*` |
| Mass (CAD) | `cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv`: **525.6 g**, rotating 227.2 g | 505.1 g (v21.1), 518.6 g (v21.2) |
| Design point (mass, T/W) | `cad/v21_3/design_point_v21_3.json`: expected build **535.7 g**, T/W **2.775 / 2.501** at 2485 rpm | `docs/research/design_point.json` (v21.1: 2480 rpm, 505.1 g, T/W 2.937 / 2.642) |
| What changed, and why | `cad/v21_3/CHANGES.md` (items 1-12, 16, drawings, BOM, balance) | — |
| Drawings | `cad/drawings/CycloDrone-M2_RevV21.3/` (9 PDF + PNG) | `CycloDrone-M2_RevV21.1/` |
| BOM | `docs/research/BOM_v21_3.csv`: Rs 90,347, with 11 lines still to quote | `BOM_v21_1.csv` (Rs 85,239) |
| Steering and governor | `docs/research/steering_sim/README.md` + 2 figures | the "0.67× / 1.0 s not met" text |
| Balance | `cad/v21_3/checks/balance_v21_3.py` / `.json` | "2.02 g balance masses" |
| Structural loads | `tools/fea/rerun_2026_11_26/` (26 Nov load set, modes, limit speed) | FEA values in the Fluent report (spar 5.05, vibration 10.2 %, crank 1.63, …) |

**Rotor geometry did not change from v21.1 to v21.3:** 4 × NACA 0015, chord 70, R 110, span 250, pivot at 25 %, four-bar crank 25 / rod 115.08 / e 14, shaft Ø20. So **CFD meshes made for v21.1, including the Fluent one, are still valid.** What changed is the speed, the mass, the frame and linkage details, and the structural and drive results.

## 3. Ansys friend: tasks

1. **Push your Fluent work today.**
   - What to push: the journals, UDF, case and mesh files (if under 100 MB; otherwise give a link), the force and power CSVs, the report figures, and `CFD_Code_Comparison_OpenFOAM_vs_Fluent.docx`.
   - Where: a new branch from `cad-v21_3`:
     ```powershell
     git switch -c fluent-results-v21_3
     ```
     ```powershell
     git add fluent
     ```
     ```powershell
     git commit -m "Fluent results"
     ```
     ```powershell
     git push -u origin fluent-results-v21_3
     ```
   - Why now: until these files are on GitHub, nobody can check the "within 0.7 % / 3.4 %" claim in the report.
2. **Re-run the Fluent design point at 2485 rpm**, the lowest governed speed, where thrust and T/W are quoted. Add **2495 rpm** for power. The mesh and UDF do not change; only the rotor speed does. Fluent took about 4 h a run on your PC.
3. **In your report, replace every v21.1 number** with the v21.3 source from the table above. The main ones:

   | Item | Your report (v21.1) | Use (v21.3) | Source |
   |---|---|---|---|
   | Module mass | 505.1 g | CAD 525.6 g; expected build 535.7 g | mass CSV, design_point_v21_3.json |
   | Rated speed | 2480 ± 25 rpm | 2495 ± 10 rpm governed; thrust at 2485 | v21.2 CHANGES |
   | T/W central / low edge | 2.937 / 2.642 | 2.775 / 2.501 | design_point_v21_3.json |
   | Spar fatigue / vibration margin / crank pin-exit | 5.05 / 10.2 % / 1.63 "meet" | 2.52 / no valid value (re-run) / not established | audit 22 Nov; `tools/fea/rerun_2026_11_26/` |
   | Actuator margin, 90° step | 2.1×, 0.93 s | mean 1.24× (friction) / 2.41×, peak vs gearbox 1.56×; 0.87 s at 6 V | steering_sim/README.md |
   | Belt / ESC / motor current | 1.40 / 65 % / 28.9 A | 1.16 / 78 % / 30.3 A central, 42.8 A high edge | OpenFOAM report §8 |
   | Bushings | iglidur J | igus XFM-0810-08 (iglidur X) | CHANGES item 11 |
   | Pre-set | 12.4 mm | 11.0-11.6 (nom. 11.3), trimmed on the rig | CHANGES item 8 |
   | Crank pins | threaded | plain, equal 27.5 mm, bonded retainers | CHANGES items 3, 10 |
   | Rods | 1.5 mm, "±1 mm adjustable" | 2.0 mm, fixed bonded | HANDOFF_CAD.md |
   | Drawings, BOM | v21.1, Rs 85,239 | v21.3 sheets, Rs 90,347 + lines to quote | section 2 above |
   | AI declaration | Claude Code only | Claude Code (including the 22 Nov audit) and ChatGPT (review) | OpenFOAM report §11 |

   Keep your Fluent results: the code comparison, the time-step check and the five design studies. They are strong evidence, and they become even stronger once they are on GitHub.

## 4. OpenFOAM friend: tasks (start today; they take the longest)

1. **CalculiX FE runs.** Approve the CalculiX install on your laptop, then run the decks that are already there (`tools/fea/rerun_2026_11_26/crank_pin_insert/run_ccx.sh`, the limit-speed decks and the modal cross-check).
   - Rebuild the insert decks for the **clamped pin** (CHANGES item 3) at pre-sets 11.0 / 11.6 / 10.3 mm.
   - Add the **crank boss and hub variants** (checklist items 13-14).
   - Push the decks, results and summaries to a branch, for example `fea-v21_3`.
   - Why: this closes most of the "not established" rows in Table 7.2, the report's biggest gap.
2. **CFD grid study at a fixed time step.**
   - Run `og_medium` (446k cells) with the **same fixed time step as the production run**, so grid and time step are no longer mixed.
   - Extend the production run to **20 revolutions** to settle the power drift.
   - The PC package is in branch `claude/cfd-verification-runs` (`cfd/pc_package/README.md`).
   - About 1.5 days of compute.
3. **Push the report build** (`facts.py`, the report sources, the 22 Nov audit evidence) to a branch, so the final report can be rebuilt from v21.3 numbers by anyone.

## 5. Team decision before 30 Nov

- **One report goes in.** Base it on the OpenFOAM report's audited numbers, updated to v21.3, and add the Fluent cross-check and design studies from the Ansys report.
- Anything in the final report must come from the "use this" column above.
- Where FE is still open on 1 Dec, the report says **"not established, gated by test BT-x"**. It does not keep an old v21.1 number.

## 6. Rules so this does not happen again

- Work in your own branch; never push straight to `main`.
- Before you start, run `git pull` on `cad-v21_3`.
- Every number in the report names its file. If a number has no file in the repo, it does not go in.
- Ask in the group before changing anything in `cad/v21_3/`.
