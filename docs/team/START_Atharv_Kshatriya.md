# Atharv: start here (OpenFOAM, FE, farm packages, final report)

You keep the grid study and prod20 going, build the crosswind farm packages tonight, and own the final report. (OF-2 moved to Atharva's laptop on 27 Nov.)

This file gets you started. Your full task list is `docs/team/TASKS_Atharv_Kshatriya.md`; your Claude session reads it for you.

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
git config --global user.name "Atharv Kshatriya"
git config --global user.email "your-github-email@example.com"
git fetch origin
```
- The first clone opens a browser: log in with the **team GitHub account** (ask Atharva for it) and click **Authorize**.

**You already have the clone** `C:\CycloProp\Cyclorotor-IITB`. Skip the `clone` line and just run `git fetch origin` there. Your existing session "OpenFOAM tasks" can keep running; open the new session alongside it, or paste the prompt into the existing one.

## Step 3. Open your Claude session and connect it

1. In the Claude app, open the **Code** tab and start a **new session** in the folder `C:\CycloProp\Cyclorotor-IITB`.
2. Turn on **Remote Control** for that session (session menu). This lets Atharva's session **"Atharva Sharma"** see your session, message it, and help when something breaks.
3. Paste the prompt in Step 4 as your **first message**. It names your session **"Atharv Kshatriya"**.

## Step 4. Paste this as the first message

```
Rename this session to "Atharv Kshatriya". I am Atharv Kshatriya, OpenFOAM/FE and final-report person on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "Atharva Sharma").
First: git fetch origin, then read docs/team/TASKS_Atharv_Kshatriya.md and TASKS_OPENFOAM_FRIEND.md on origin/cad-v21_3. Keep the grid study and prod20 running. Tonight: switch to branch cfd-xwind-v21_3, test 20 steps of cyclo2d_og_2495_xw4p on 2 ranks, then build the farm packages for xw4p, xw4m and og_2495 and tell Atharva. Then the FE items open in RESULTS_v21_3.md (insert edge refinement; crank-spar bond with the cross-pin once Atharva adds it to the CAD).
Rules: push to openfoam-fea-v21_3 (FE, report) and cfd-xwind-v21_3 (wind CFD, git add -f for cfd/); never edit cad/v21_3; never force-push. Report: maker ratings only, no team design rules, no bench-test gates, only computed results.
Send a status to "Atharva Sharma" with SendMessage when the packages are built, when each run finishes, and before changing anything in the report base.
```

## Step 5. While you work

- Your session reads your full task list (`docs/team/TASKS_Atharv_Kshatriya.md`) and works through it with you, step by step. It asks before anything long.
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

Your Claude session follows this list with you. Everything below is also in `docs/team/TASKS_Atharv_Kshatriya.md`.

**Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. CFD/FE due 29 Nov, 20:00; report freeze 1 Dec, 20:00.**

Thank you for today's push (`openfoam-fea-v21_3`: FE converged for the crank and the clamped pin, rod 113.5 closed, report build and audit evidence). Your earlier list (`TASKS_OPENFOAM_FRIEND.md`) still applies. This file adds the farm, the crosswind cases and the report.

---

### 1. Keep running (your laptop)

1. **Grid study** `cyclo2d_og_gridcheck`, then **production to 20 revolutions** `cyclo2d_og_prod20`, as in `cfd/rerun_v21_3/README.md`.
2. **FE still open** (`tools/fea/rerun_2026_11_26/RESULTS_v21_3.md`):
   - insert edge refinement;
   - **crank-spar bond with the Ø1.5 cross-pin credited.** Atharva adds the pin to the CAD on `cad-v21_3` and tells you. Re-run the bond check with it.
   - The rotor-modes CalculiX deck can stay "not established". The Python modal model stands.

### 2. Tonight: build the farm packages (about 15 min)

Atharva added two 4 m/s wind cases on branch **`cfd-xwind-v21_3`**, on top of your branch. Each is a copy of `og_2495` with only the outer boundary changed to `freestreamVelocity` / `freestreamPressure`, at ±4 m/s along x. **Correction 28 Nov:** along x is only about 11.5° off the thrust axis (11.47° from +x), so these are **near-axial** cases (xw4p descent-like, xw4m climb-like), not crosswind. See 1d9a184.

```bash
cd /mnt/c/CycloProp/Cyclorotor-IITB
git fetch origin
git switch cfd-xwind-v21_3
bash cfd/farm/build_packages.sh cyclo2d_og_2495_xw4p cyclo2d_og_2495_xw4m cyclo2d_og_2495
```
- Send `cyclo2d_og_2495_xw4p.tar.gz` **and** `cyclo2d_og_2495_xw4m.tar.gz` (with `farm.sh` and `TEAM_STEPS.md`) to Atharva: both run on his laptop (OF-1, OF-2). Decided 27 Nov.
- Your queue stays **gridcheck → prod20 only**. The last rod1135 revolution is dropped (the rod decision is closed).
- **The wind cases have never run.** If you can, run 20 time steps of `xw4p` on 2 ranks first to check the boundary types, before Atharva starts the full run.
- `cyclo2d_og_2495` (hover at the design speed) goes to whichever laptop frees up first. It is the still-air reference for the OpenFOAM wind cases.

### 3. Post-processing the wind cases (29 Nov)

For OF-1 and OF-2 (packs from Atharva's laptop):
- run `tools/cfd/post_forces.py`;
- report the axial and lateral force (against the hover thrust axis of `og_2495`), the resultant angle, power, and Δ % against `og_2495`.

OF-1 / OF-2 are near-axial, so they are **not** twins of the Fluent crosswind cases C+4 / C−4. OF-2 (xw4m, wind along −x) pairs roughly with Fluent WIND2_H4 (191.47°, about 11° apart): report it as a rough two-code check in wind, not an exact match.

### 4. The final report (30 Nov - 1 Dec)

**Your 25 Nov report is the base.**
- Update it to v21.3 with `docs/report/v21_3_report_updates.md`.
- The team rules are **removed**: section 8 checks against maker ratings only. Stage 2 is CAE only, so no bench-test gates.
- Add from Akshat: the code comparison, the design studies, and the 2485/2495 rpm runs.
- Add from the wind study: one table, the hover baseline and each wind case, with thrust, angle and power, and short notes on reverse flow and separation. Only what the computed results show.
- Freeze 1 Dec, 20:00. Atharva checks it before submission.

---

### 5. GitHub: pull

You already have the clone `C:\CycloProp\Cyclorotor-IITB` (or `/mnt/c/CycloProp/Cyclorotor-IITB` in WSL).

**Before every session:**
```powershell
cd C:\CycloProp\Cyclorotor-IITB
git fetch origin
git switch openfoam-fea-v21_3
git merge origin/cad-v21_3
```

**Read the teammates' results without switching:**
```powershell
git show origin/fluent-wind-jeet:fluent/wind/C+4/summary.md
```

### 6. GitHub: push

- FE, CFD summaries and report work → `openfoam-fea-v21_3`.
- Wind post-processing → `cfd-xwind-v21_3`. `cfd/` is in `.gitignore`, so use `git add -f` as before.

```powershell
git add tools/fea/rerun_2026_11_26 report_build
git add -f cfd/results cfd/rerun_v21_3
git commit -m "what changed"
git push
```

Check for big files before adding:
```powershell
Get-ChildItem cfd, tools, report_build -Recurse -File | Where-Object Length -gt 50MB
```

### 7. Rules

- Never `git push --force`, never push to `main`, never edit `cad/v21_3/` (Atharva owns the CAD).
- **Conflict?** Keep the right lines, delete the markers, then `git add <file>` and `git commit`. If unsure, message Atharva.
