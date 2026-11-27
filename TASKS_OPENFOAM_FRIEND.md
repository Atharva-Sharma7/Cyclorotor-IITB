# CycloDrone-M2: your tasks (OpenFOAM / FE / report)

**From:** Atharva · 27 Nov 2026 · **Stage 2 deadline: 2 Dec**

## Where things stand

Your v21.2 and v21.3 files (from the zip you sent) are now on GitHub in branch **`cad-v21_3`**. On top of them I built **CAD v21.3** in AutoCAD and did the checklist:
- items 1-12 and 16;
- 0 overlaps, 0 collisions;
- 9 drawing sheets;
- BOM v21.3;
- a two-plane balance check;
- a steering and governor simulation.

Everything is described in `cad/v21_3/CHANGES.md`.

**Numbers that changed against your 25 Nov report:**
- CAD mass **525.6 g**.
- Expected build **535.7 g** = your 534.0 g + 1.4 g of CAD changes + 0.3 g of balance correction.
- T/W **2.775 / 2.501** at 2485 rpm (`cad/v21_3/design_point_v21_3.json`).
- The 2.02 g of balance masses are confirmed not needed. The rod stack leaves a small couple, so 0.14 g per spider plane is booked (`cad/v21_3/checks/balance_v21_3.py`).

**Your report is the base for the final report.** The other friend's Fluent report was built on v21.1, so its mass, structure and drive numbers are out of date; only its Fluent CFD evidence will be added to yours.

---

## Part A: your tasks (in this order; the long runs first)

### A1. CalculiX: install, then run the decks you already prepared (start today)

You held the install for approval. **Approved:** install CalculiX in WSL, for example
`sudo apt install calculix-ccx`, or the conda-forge `calculix` package in a micromamba environment.

Then run, in this order:

1. **Crank, crank pin and insert:** `tools/fea/rerun_2026_11_26/crank_pin_insert/run_ccx.sh`.
   - **Rebuild the insert decks first** for the v21.3 clamped pin (`CHANGES.md` item 3):
     - a 7 × 1.5 collar on the boss top (the boss is now 4 mm high);
     - an M3 tail into a DIN 562 nut in a 5.7 × 2 channel under the web;
     - about 1.2 kN preload.
   - Build them at pre-sets **11.0 / 11.6 / 10.3 mm**.
   - Add the **crank boss** and **crank hub** variants (checklist items 13-14).
2. **Limit speed:** the confirmation decks in `tools/fea/rerun_2026_11_26/limit_speed/`.
3. **Modes:** the CalculiX cross-check deck in `tools/fea/rerun_2026_11_26/modes/ccx/`.
4. **New joints from v21.3,** if time allows:
   - the strut spigot joints (a Ø2.46 × 6 Al spigot bonded into the strut; `CHANGES.md` items 6/16);
   - the spar at the bushing section (1.68 against 2).

**Output:** for each part, the Table 7.2 row (max stress, deflection, FOS against its target), one stress plot, and the mesh-convergence numbers. Put them in `tools/fea/rerun_2026_11_26/RESULTS_v21_3.md`.

### A2. CFD grid study and longer production run

The PC package is in branch `claude/cfd-verification-runs` (`cfd/pc_package/README.md`).
- **Grid study:** run `og_medium` (446k cells) **with the same fixed time step as the production run**, so grid and time step are no longer mixed.
- **Production run:** extend it to **20 revolutions** to settle the power drift.
- **Rod CFD:** if the 113.5 mm rod case (`cyclo2d_og_rod1135`) has finished, add its result: checklist item 15 waits on it.

That is about 1.5 days of compute. Put the summaries in `cfd/results/SUMMARY_v21_3.md`.

### A3. Push the report build and the evidence

Push `report_build/` (`facts.py`, `SOURCES.md`, the figure scripts), the 22 Nov audit evidence folder, and the CFD and FE summaries. With those on GitHub, anyone can rebuild the final report and the numbers can be traced.

### A4. Update the report to v21.3 (30 Nov - 1 Dec)

- **Text:** use `docs/report/v21_3_report_updates.md`, ready for sections 1, 6, 7, 8, 9 and 10. Where it says `[CalculiX result]`, use your A1 results.
- **Drawings:** `cad/drawings/CycloDrone-M2_RevV21.3/` (PNG and PDF).
- **BOM:** `docs/research/BOM_v21_3.csv`.
- **Fluent evidence:** add the code comparison and the design studies from branch `fluent-results-v21_3` when your teammate pushes it.
- Anything still open on 1 Dec is written as "not established (FE open)". Do not put in an old number.
- **Team decision 27 Nov:** drop the team's own extra design rules (60 % / 80 % motor current, 50 % / 70 % ESC, 1.5 / 1.4 belt, 85 % throttle, 2× actuator). Check each part against its **maker's rating** instead; the table is in `docs/report/v21_3_report_updates.md` §8. Keep the test plan to a short next-phase note: Stage 2 is CAE only.

---

## Part B: GitHub steps (Windows, PowerShell)

Repository: **https://github.com/Atharva-Sharma7/Cyclorotor-IITB** (private)

> Your folder `C:\CycloProp\Cyclorotor-IITB-main` is a **ZIP download**, not a git clone, so git cannot push from it. Make a real clone next to it (steps 1-3), then copy your new work into the clone (step 4). Keep the old folder until everything is pushed.

### 1. One-time setup

1. **Access:** if the link above shows "404", tell Atharva your GitHub username. He adds you under **Settings → Collaborators**, and you accept the e-mail invitation.
2. **Install Git for Windows** from https://git-scm.com/download/win, with the default options (it includes the login helper).
3. **Tell git who you are** (once):
   ```powershell
   git config --global user.name "Your Name"
   git config --global user.email "you@example.com"
   ```

### 2. Clone

```powershell
cd C:\CycloProp
git clone https://github.com/Atharva-Sharma7/Cyclorotor-IITB.git
cd Cyclorotor-IITB
git switch cad-v21_3
git branch --show-current
```

- The first clone opens a browser: log in to GitHub and click **Authorize**.
- The last command must print `cad-v21_3`.
- **From WSL** the same folder is `/mnt/c/CycloProp/Cyclorotor-IITB`, so you can run CalculiX and OpenFOAM there and use git from PowerShell.

### 3. Make your own branch

```powershell
git switch -c openfoam-fea-v21_3
```

### 4. Copy your new work into the clone

From `C:\CycloProp\Cyclorotor-IITB-main` (the ZIP folder), copy **only the files that are not on GitHub yet**:
- the FE decks, scripts and summaries in `tools/fea/rerun_2026_11_26/` (the `.py`, `.sh`, `.inp`, `.json`, `.md` files);
- `report_build/` (`facts.py`, `SOURCES.md`, the figure scripts);
- the CFD summaries and the force CSVs that your report figures use.

Do **not** copy over `cad/v21_3/`: the GitHub version is newer (built in AutoCAD).

Check for big files before adding:
```powershell
Get-ChildItem tools, report_build, cfd -Recurse -File | Where-Object Length -gt 50MB | Select-Object FullName, @{n='MB';e={[math]::Round($_.Length/1MB,1)}}
```

### 5. Commit

```powershell
git status
git add tools/fea/rerun_2026_11_26 report_build cfd
git status
git commit -m "FE decks and results for v21.3, report build, CFD summaries"
```

Only add folders you meant to change. In `git status`, green means it will be committed.

### 6. Push

```powershell
git push -u origin openfoam-fea-v21_3
```

Open the repository on GitHub, pick the branch `openfoam-fea-v21_3`, and check that the files are there. Send Atharva the branch name.

For later pushes:
```powershell
git add <folders you changed>
git commit -m "what you changed"
git push
```

### 7. Big files (FE results, CFD fields)

GitHub refuses files over 100 MB and warns above 50 MB. The 208 MB of FE results and the CFD time directories stay **out of git**:
1. Zip them: `Compress-Archive -Path tools\fea\rerun_2026_11_26\*\results_raw -DestinationPath fe_raw_v21_3.zip`.
2. Upload the zip to Google Drive or OneDrive and make a view link.
3. Put the link in `RESULTS_v21_3.md` and push that.

Decks, scripts, summaries, CSVs and plots are small: those go in git.

### 8. Get the latest changes (every time before you start)

```powershell
git switch openfoam-fea-v21_3
git fetch origin
git merge origin/cad-v21_3
```

To read your teammate's Fluent work without switching branch:
```powershell
git fetch origin
git log --oneline origin/fluent-results-v21_3 -5
git checkout origin/fluent-results-v21_3 -- fluent
```
The last command copies their `fluent/` folder into your working copy.

If git reports a **conflict**:
- Open the file. Keep the right lines and delete the `<<<<<<<`, `=======` and `>>>>>>>` markers.
- Then run:
  ```powershell
  git add <file>
  git commit
  ```
- If unsure, stop and message Atharva.

### 9. Rules

- Never `git push --force` and never push to `main`.
- Do not change `cad/v21_3/`; ask first.
- Every number in the report names its file in the repository.
