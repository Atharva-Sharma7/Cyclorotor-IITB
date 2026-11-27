# Akshat: start here (Fluent wind template + cases 0, 3, 4, 8)

You run the **Fluent** side of the wind study. Pritesh and Jeet start only after **your template** is on GitHub, so tonight's first job is the template.

This file gets you started. Your full task list is `docs/team/TASKS_Akshat.md`; your Claude session reads it for you.

## Step 1. Set up Claude on your laptop (once, about 10 minutes)

1. Install the **Claude desktop app** (Windows) from https://claude.ai/download.
2. Sign in with the **team's Claude account**. Ask Atharva for it. You need the same account, otherwise our sessions cannot see each other.
3. Install **Git for Windows** from https://git-scm.com/download/win (defaults).

## Step 2. Get the project (once)

Open **PowerShell** and run:
```powershell
cd $HOME\Documents
git clone https://github.com/Atharva-Sharma7/Cyclorotor-IITB.git
cd Cyclorotor-IITB
git config --global user.name "Akshat"
git config --global user.email "your-github-email@example.com"
git fetch origin
```
- The first clone opens a browser: log in with the **team GitHub account** (ask Atharva for it) and click **Authorize**.

If you already have a clone, skip the `git clone` line and just run `git fetch origin` inside it.

## Step 3. Open your Claude session and connect it

1. In the Claude app, open the **Code** tab and start a **new session** in the folder `Documents\Cyclorotor-IITB`.
2. Turn on **Remote Control** for that session (session menu). This lets Atharva's session **"Atharva Sharma"** see your session, message it, and help when something breaks.
3. Paste the prompt in Step 4 as your **first message**. It names your session **"Akshat"**.

## Step 4. Paste this as the first message

```
Rename this session to "Akshat". I am Akshat, the Ansys/Fluent person on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "Atharva Sharma").
First: git fetch origin, then read docs/team/TASKS_Akshat.md and TASKS_ANSYS_FRIEND.md on branch origin/cad-v21_3. Work through them with me on this laptop, in order: (1) tonight the Fluent wind template (thrust axis from the hover run, wind vectors from it, fluent/wind/run_wind.jou, vectoring check), tested on Pritesh's laptop; (2) cases 0, 3, 4, then 8 (moved from Jeet on 28 Nov).
Rules: change only the outer-boundary airflow; same mesh, UDF, time step and solver as hover; never change the pitch law; never claim 10 N unless the numbers show it; push only to my branch fluent-wind-v21_3; never force-push, never touch main or cad/. Ask me before running anything that takes more than 10 minutes.
When the template is pushed, and when each case finishes, send a one-paragraph status to "Atharva Sharma" with SendMessage.
```

## Step 5. While you work

- Your session reads your full task list (`docs/team/TASKS_Akshat.md`) and works through it with you, step by step. It asks before anything long.
- It sends a short status to **"Atharva Sharma"** after each milestone, so the five of us stay in sync without chasing each other.
- **If you are stuck:** tell your session "ask Atharva Sharma about this", or message Atharva directly.
- **Keep the laptop plugged in and awake** while a case runs (Settings → System → Power → Sleep: Never).

**Deadlines:**

| What | When |
|---|---|
| CFD results | 29 Nov, 20:00 |
| Report freeze | 1 Dec, 20:00 |
| Submission | 2 Dec |

---

## Your work (full list)

Your Claude session follows this list with you. Everything below is also in `docs/team/TASKS_Akshat.md`.

**Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. All CFD results due 29 Nov, 20:00.**

You own the Fluent side. Pritesh and Jeet can only start once **your template** is on GitHub, so step 1 is tonight's priority.

Your earlier task list (`TASKS_ANSYS_FRIEND.md`: push the Fluent results, re-run at 2485/2495 rpm, the report number table) still applies. This file adds the wind study.

---

### 1. Tonight: build and test the Fluent wind template (about 2-3 h)

Start from your hover case (same mesh, UDF, solver, time step). Build **one template** that changes **only the outer-boundary airflow**.

1. **Find the thrust axis in your coordinates.**
   - Take the mean resultant force of the hover run (last 2 revolutions). Its direction is the thrust axis, about 80° from +x in the earlier Fluent results.
   - Write the unit vector **t** in `fluent/wind/AXES.md`.
2. **Define the wind vectors from t,** not from the words "head" or "tail":

   | Name | Air velocity vector | Meaning |
   |---|---|---|
   | Headwind | −V·**t** | Air moves against the thrust (like climbing) |
   | Tailwind | +V·**t** | Air moves along the thrust, into the wake: watch for reverse flow |
   | Crosswind + / − | ±V·**n** (**n** = **t** turned +90°) | Square to the thrust |
   | Oblique ±45 | V·(−cos45 **t** ± sin45 **n**) | Half head, half cross |

3. **Change the outer boundary** from the hover condition to a velocity inlet on the upwind side and a pressure outlet on the downwind side, or to a far-field type that accepts a velocity vector. Turbulence at the boundary stays as in hover (same intensity and length scale). Use the same values for every case unless the case is case 11.
4. **Journal `fluent/wind/run_wind.jou`:** one file that reads a case ID (C+4, H2, …) and sets the velocity, runs 12 revolutions, and writes the outputs listed in section 4.
5. **Test it on a second laptop (Pritesh's)**, so you know Fluent Student installs, the UDF compiles there (Fluent's built-in compiler), and 2-3 time steps run.
6. **Vectoring check (for cases 9-10):** can your UDF turn the eccentric (turntable) angle, for example 30°? If yes, write how in `AXES.md`. If not, write "not supported" and cases 9-10 are dropped and reported as a limitation. **Do not change the pitch law.**
7. Push the template (section 6).

### 2. Your cases

| ID | Case | Wind | Notes |
|---|---|---|---|
| 0 | Hover baseline at 2495 rpm | 0 | The reference for every comparison. Also the 2485 rpm run from your earlier list |
| 3 | Tailwind T2 | 2 m/s along +**t** | Check for reverse flow through the rotor |
| 4 | Tailwind T4 | 4 m/s along +**t** | Same |
| 8 | Oblique O−45 (from Jeet, 28 Nov) | 4 m/s at −45° | After case 4. Folder `C:\wind\WIND8_Om45`; record the resultant force angle and per-blade forces |
| (9-11) | Vectoring / turbulence | | Only if you are the first laptop free on 28 Nov |

All cases: 2495 rpm, e 14, the same mesh, time step (0.5° or your production step), iterations and 12 revolutions as hover. Averages over revolutions 11-12.

### 3. What to look for

- **Thrust change against hover**, and whether it stays **above 10 N** in 3D terms (2D thrust × 0.25 span × 0.95). Write exactly what the numbers show; do not claim 10 N if they don't support it.
- **Reverse flow or separation:** velocity contours at 4 instants per revolution.
- **Convergence:** residuals per time step, and the thrust per revolution settling (last two revolutions within 1 %).

### 4. Outputs per case (folder `fluent/wind/<ID>/`)

- `forces.csv`: time, Fx, Fy for each blade and the total, Mz (torque about the rotor axis). Blades only, no double counting of the stationary walls.
- `summary.md`: axial (along **t**) and lateral (along **n**) force, resultant magnitude and angle, mean / min / max / RMS thrust, torque, shaft power, comparison with hover (Δ %).
- `contours/`: pressure and velocity magnitude, 4 instants in the last revolution (PNG).
- `residuals.png`, `thrust_per_rev.png`.
- The `.cas.h5` / `.dat.h5` files stay out of git: zip them to Google Drive and put the link in `summary.md`.

---

### 5. GitHub: push the template (tonight)

```powershell
git switch -c fluent-wind-v21_3 origin/cad-v21_3
```
Copy your files into `fluent\` (the template in `fluent\wind\`), then:
```powershell
git add fluent
git status
git commit -m "Fluent wind template: axes, run_wind.jou, UDF, mesh"
git push -u origin fluent-wind-v21_3
```
Then tell Pritesh and Jeet: "the template is on `fluent-wind-v21_3`".

### 6. GitHub: push your results (as each case finishes)

```powershell
git switch fluent-wind-v21_3
git pull
git add fluent/wind
git commit -m "Wind case <ID>: results"
git push
```

**Before every session:**
```powershell
git pull
```

Before adding, check for big files:
```powershell
Get-ChildItem fluent -Recurse -File | Where-Object Length -gt 50MB
```
Anything listed goes to Google Drive, not git.

### 7. Rules

- Never `git push --force`, never push to `main`, never edit `cad/v21_3/`.
- **Conflict?** Open the file, keep the right lines, delete the `<<<<<<<` / `=======` / `>>>>>>>` markers, then `git add <file>` and `git commit`. If unsure, message Atharva.
- Every number you report names its file.

## Also yours: the earlier Fluent tasks and the report corrections

#### A1. Put your Fluent work on GitHub (today)

The "Fluent and OpenFOAM agree within 0.7 % / 3.4 %" claim can only be checked once your files are on GitHub. Push these in a folder `fluent/`:

- journals (`.jou`), UDF source (`.c`, `.h`), mesh (`.msh` / `.msh.gz`);
- the force / moment / power output files (`.csv`, `.out`) of every run you quote in the report;
- the scripts that make your figures, and the figures (`.png`);
- `CFD_Code_Comparison_OpenFOAM_vs_Fluent.docx`;
- a short `fluent/RESULTS.md`: run name, rpm, time step, revolutions averaged, thrust, power, and FM for each run in your Table 5.2.

Do **not** push the `.cas` / `.dat` files if they are over 50 MB (Part B, step 7 explains what to do instead).

#### A2. Re-run the Fluent design point at the v21.3 speed

- **Speed basis:** governed **2495 ± 10 rpm**. Thrust and T/W are quoted at the lowest governed speed, **2485 rpm**.
- **Runs:**
  - **2485 rpm** (thrust; the same settings as your FL-F2ext run: 0.5° per step, 12 iterations, 12 revolutions, average of revolutions 11-12);
  - **2495 rpm** (power).
- **What changes:** only the rotor speed in your setup. Mesh and UDF stay.
- **Output:** add both runs to `fluent/RESULTS.md`.

#### A3. Replace the old numbers in your report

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
