# CycloDrone-M2: your tasks (Ansys / Fluent)

**From:** Atharva · 27 Nov 2026 · **Stage 2 deadline: 2 Dec**

## Why your report differs from the other one

Your report (27 Nov) is built on the **old CAD v21.1**: 505.1 g, 2480 rpm, and structure and drive numbers from **before** the 22 Nov audit. The current design is **CAD v21.3**, on GitHub in branch **`cad-v21_3`**.

**Good news: the rotor geometry did not change** (4 × NACA 0015, chord 70, R 110, span 250, pivot at 25 %, crank 25 / rod 115.08 / e 14, shaft Ø20). **Your Fluent mesh and UDF are still valid.** What changed is the speed, the mass, the frame details, and the structure and drive results.

---

## Part A: your tasks

### A1. Put your Fluent work on GitHub (today)

The "Fluent and OpenFOAM agree within 0.7 % / 3.4 %" claim can only be checked once your files are on GitHub. Push these in a folder `fluent/`:

- journals (`.jou`), UDF source (`.c`, `.h`), mesh (`.msh` / `.msh.gz`);
- the force / moment / power output files (`.csv`, `.out`) of every run you quote in the report;
- the scripts that make your figures, and the figures (`.png`);
- `CFD_Code_Comparison_OpenFOAM_vs_Fluent.docx`;
- a short `fluent/RESULTS.md`: run name, rpm, time step, revolutions averaged, thrust, power, and FM for each run in your Table 5.2.

Do **not** push the `.cas` / `.dat` files if they are over 50 MB (Part B, step 7 explains what to do instead).

### A2. Re-run the Fluent design point at the v21.3 speed

- **Speed basis:** governed **2495 ± 10 rpm**. Thrust and T/W are quoted at the lowest governed speed, **2485 rpm**.
- **Runs:**
  - **2485 rpm** (thrust; the same settings as your FL-F2ext run: 0.5° per step, 12 iterations, 12 revolutions, average of revolutions 11-12);
  - **2495 rpm** (power).
- **What changes:** only the rotor speed in your setup. Mesh and UDF stay.
- **Output:** add both runs to `fluent/RESULTS.md`.

### A3. Replace the old numbers in your report

Every number below must come from the "Use (v21.3)" column. The files are in branch `cad-v21_3`.

| Item | Your report now (v21.1) | Use (v21.3) | File |
|---|---|---|---|
| Module mass | 505.1 g | CAD **525.6 g**; expected build **535.7 g** | `cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv`, `cad/v21_3/design_point_v21_3.json` |
| Rated speed | 2480 ± 25 rpm | **2495 ± 10 rpm** governed; thrust at **2485** | `cad/v21_2/CHANGES.md` |
| Thrust (central / low edge) | 14.55 / 13.09 N | **14.58 / 13.14 N** at 2485 rpm (update with your A2 run) | `design_point_v21_3.json` |
| T/W (central / low edge) | 2.937 / 2.642 | **2.775 / 2.501** | `design_point_v21_3.json` |
| Spar fatigue | 5.05 | **2.52** (audit-corrected) | `docs/report/Stage2_two_reports_conflicts.md` |
| Vibration margin | 10.2 % "meets" | **Not met in the 26 Nov model** (CalculiX cross-check running) | `tools/fea/rerun_2026_11_26/modes/README.md` |
| Crank pin-exit edge | 1.63 "meets" | **Not established** (FE re-run in progress) | `tools/fea/rerun_2026_11_26/crank_pin_insert/README.md` |
| Actuator margin / 90° step | 2.1× / 0.93 s | mean **1.24×** max-efficiency torque, peak **1.56×** below the gearbox limit; **0.87 s** at 6 V | `docs/research/steering_sim/README.md` |
| Motor current / ESC / belt | 28.9 A / 65 % / 1.40 | **30.3 A** central, **42.8 A** high edge / **78 %** / **1.16**, each against the maker's rating (no team rules) | `docs/report/v21_3_report_updates.md` §8 |
| Pivot bushings | iglidur J | **igus XFM-0810-08** (iglidur X) | `cad/v21_3/CHANGES.md` item 11 |
| Eccentric pre-set | 12.4 mm | **11.0-11.6 mm** (nom. 11.3), trimmed on the rig | `CHANGES.md` items 8-9 |
| Crank pins | threaded | plain, all **27.5 mm**, bonded retainers | `CHANGES.md` items 3, 10 |
| Rods | 1.5 mm, "±1 mm adjustable" | **2.0 mm**, fixed bonded | `HANDOFF_CAD.md` |
| Drawings | v21.1 | **v21.3**, 9 sheets | `cad/drawings/CycloDrone-M2_RevV21.3/` |
| BOM / cost | Rs 85,239 | **Rs 90,347** + 11 lines to quote | `docs/research/BOM_v21_3.csv` |
| AI declaration | Claude Code only | Claude Code (including the 22 Nov audit) **and ChatGPT** (draft review) | OpenFOAM report §11 |

Ready-made text for sections 1, 6, 7, 8, 9 and 10 is in `docs/report/v21_3_report_updates.md`.

**Keep:** your code-to-code comparison, the time-step check and the five design studies. They are the strongest evidence in either report.

---

## Part B: GitHub steps (Windows, PowerShell)

Repository: **https://github.com/Atharva-Sharma7/Cyclorotor-IITB** (private)

### 1. One-time setup

1. **Access:** you must be a collaborator. If GitHub shows "404" for the link above, tell Atharva your GitHub username. He adds you under **Settings → Collaborators**, and you accept the e-mail invitation.
2. **Install Git for Windows** from https://git-scm.com/download/win, with the default options. It includes Git Credential Manager, which handles the login.
3. **Tell git who you are** (once):
   ```powershell
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```
   Use the e-mail of your GitHub account.

### 2. Get the code (first time)

```powershell
cd $HOME\Documents
git clone https://github.com/Atharva-Sharma7/Cyclorotor-IITB.git
cd Cyclorotor-IITB
git switch cad-v21_3
```

The first `clone` opens a browser window: log in to GitHub and click **Authorize**. It will not ask again.

Check that you are on the right version:
```powershell
git branch --show-current
```
It must print `cad-v21_3`. The file `cad\v21_3\CHANGES.md` must exist.

### 3. Make your own branch

Never work directly on `main` or `cad-v21_3`. Make your own branch from `cad-v21_3`:

```powershell
git switch cad-v21_3
git pull
git switch -c fluent-results-v21_3
```

### 4. Add your files

Copy your Fluent folder into the clone, so it sits at `Cyclorotor-IITB\fluent\` (the same layout as the old `fluent-2d-cfd` branch). Then check what git sees:

```powershell
git status
```

Look for anything big before adding:
```powershell
Get-ChildItem fluent -Recurse -File | Where-Object Length -gt 50MB | Select-Object FullName, @{n='MB';e={[math]::Round($_.Length/1MB,1)}}
```
If this lists files, do **not** add them; see step 7.

### 5. Commit

```powershell
git add fluent
git add docs
git status
git commit -m "Fluent: results of the design studies, code comparison and 2485/2495 rpm runs"
```

Only add the folders you changed (`fluent`, and `docs` if you edited the report text there). Check `git status` before committing: green means it will be committed.

### 6. Push

```powershell
git push -u origin fluent-results-v21_3
```

Then open the repository on GitHub, pick the branch `fluent-results-v21_3`, and check that your files are there. Send Atharva the branch name.

For later pushes on the same branch, this is enough:
```powershell
git add fluent
git commit -m "what you changed"
git push
```

### 7. Files over 50 MB (case/data files)

GitHub refuses files over 100 MB and warns above 50 MB. For big `.cas.h5` / `.dat.h5` files:

1. Zip them: `Compress-Archive -Path fluent\big_files\* -DestinationPath fluent_case_data.zip`.
2. Upload the zip to Google Drive or OneDrive and make a view link.
3. Put the link and the file list in `fluent/RESULTS.md` and push that.

Keep the mesh, journals, UDF, CSV outputs and figures in git: they are small.

### 8. Get the latest changes from the others (every time before you start)

```powershell
git switch fluent-results-v21_3
git fetch origin
git merge origin/cad-v21_3
```

If git reports a **conflict**:
- Open the listed file. Keep the right lines and delete the `<<<<<<<`, `=======` and `>>>>>>>` markers.
- Then run:
  ```powershell
  git add <file>
  git commit
  ```
- If you are unsure, stop and message Atharva. Do not use `--force`.

### 9. Rules

- Never `git push --force` and never push to `main`.
- Do not change files in `cad/v21_3/` (the CAD). Ask first.
- Every number you put in the report must name its file in the repository.
