# Jeet: start here (Fluent wind cases 5, 6)

Your laptop runs **Ansys Fluent** with Akshat's wind template: crosswind ±4 m/s and oblique −45°. (Correction 28 Nov: the OpenFOAM wind runs turned out to be near-axial, so your crosswind cases are Fluent-only for now.)

This file gets you started. Your full task list is `docs/team/TASKS_Jeet.md`; your Claude session reads it for you.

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
git config --global user.name "Jeet"
git config --global user.email "your-github-email@example.com"
git fetch origin
```
- The first clone opens a browser: log in with the **team GitHub account** (ask Atharva for it) and click **Authorize**.

**Also tonight:** install **Ansys Student 2026 R1** (free, https://www.ansys.com/academic/students, about 40 GB free disk). Your Claude session helps with it.

## Step 3. Open your Claude session and connect it

1. In the Claude app, open the **Code** tab and start a **new session** in the folder `Documents\Cyclorotor-IITB`.
2. Turn on **Remote Control** for that session (session menu). This lets Atharva's session **"Atharva Sharma"** see your session, message it, and help when something breaks.
3. Paste the prompt in Step 4 as your **first message**. It names your session **"Jeet"**.

## Step 4. Paste this as the first message

```
Rename this session to "Jeet". I am Jeet on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "Atharva Sharma").
First: git fetch origin, then read docs/team/TASKS_Jeet.md on branch origin/cad-v21_3. Help me install Ansys Student and Git, get Akshat's template (branch fluent-wind-v21_3; if it does not exist yet, wait), and run my cases 5 (C+4) and 6 (C-4) with his per-case folders (fluent/wind/<number>/RUN.cmd). For the crosswind cases also record the resultant force angle and the per-blade force over the last revolution, and make velocity-vector plots.
Rules: never type my own wind vectors or change any solver setting; push only to my branch fluent-wind-jeet; keep .cas/.dat files out of git; never force-push. If Fluent errors, show me the message and tell Akshat.
After each case, check the outputs, push, and send a short status to "Atharva Sharma" with SendMessage.
```

## Step 5. While you work

- Your session reads your full task list (`docs/team/TASKS_Jeet.md`) and works through it with you, step by step. It asks before anything long.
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

Your Claude session follows this list with you. Everything below is also in `docs/team/TASKS_Jeet.md`.

**Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. Your results are due 29 Nov, 20:00.**

Your laptop runs **Ansys Fluent** (free Student licence) with Akshat's wind template. Your crosswind cases are Fluent-only for now: the OpenFOAM wind runs turned out to be near-axial (28 Nov). Run them exactly as the template says.

---

### 1. Tonight: install (about 1-2 h, mostly download)

1. **Ansys Student 2026 R1** (free): https://www.ansys.com/academic/students → *Download*. Make an Ansys account with your college e-mail. Install with the defaults; you need Fluent.
   - You need about 40 GB free on C:, a Windows 10/11 laptop with 16 GB RAM or more, and the laptop plugged in.
2. **Git for Windows:** https://git-scm.com/download/win (defaults).
3. Tell Akshat when Fluent opens, so he can check the UDF compiles on your laptop too.

### 2. Your cases

| ID | Case | Wind |
|---|---|---|
| 5 | Crosswind C+4 | 4 m/s, square to the thrust axis, + side |
| 6 | Crosswind C−4 | 4 m/s, square to the thrust axis, − side |
| ~~8~~ | ~~Oblique O−45~~ | moved to Akshat on 28 Nov (Jeet's Ansys install came late) |
| (9-11) | Vectoring / turbulence | Only if Atharva asks; whichever laptop is free first on 28 Nov |

The wind directions are fixed in Akshat's template (`fluent/wind/AXES.md`). **Do not type your own vectors**: run the case folder Akshat built for it.

**How to run one case** (Akshat's template, `fluent/wind/AXES.md`):
1. Each case is a ready folder: `fluent\wind\<number>\` (yours: 5, 6). It holds the mesh, UDF, journals and `RUN.cmd`.
2. Copy the folder to `C:\wind\<tag>` (the folder name **must** be the tag, or post-processing fails): `5` → `C:\wind\WIND5_Cp4` and `6` → `C:\wind\WIND6_Cm4` (or `E:\wind\...` if C: is full). Double-click `RUN.cmd` inside it. Fluent 2026 R1 Student starts and runs it: 2495 rpm, 12 revolutions, about 4-5 h; it resumes if stopped.
3. Keep the laptop plugged in, and set it to never sleep (Settings → System → Power → Sleep: Never). Run one case at a time.
4. When it finishes, from the repo folder run `python fluent\wind\post_wind.py C:\wind\WIND5_Cp4` (for the next cases, use their tag and folder number). Then run `python fluent\wind\make_contours.py C:\wind\WIND5_Cp4` and double-click `CONTOURS.cmd` in that folder (pressure, velocity and vector pictures; the script is new, so send your first set to Akshat). Then copy `forces.csv`, `summary.md`, `summary.json`, the PNGs and the `contours\` folder from `C:\wind\WIND5_Cp4` into `fluent\wind\5\` and commit those. **Not** the `.msh` / `.h5` files.
5. Run your first case (5) first and send Atharva and Akshat a screenshot after the first revolution: no wind case had run before 28 Nov.

**Extra for the crosswind cases:**
- Note the **resultant force angle**: how far the thrust turns away from the hover direction.
- Note the **force per blade** over the last revolution. The two crosswind sides should load different blades.
- Both go in `summary.md`.

**Check while it runs:** the residuals should drop and stay flat, and the thrust per revolution should settle. On an error, screenshot it and send it to Akshat. Don't change settings yourself.

### 3. What each case must produce (`fluent\wind\<number>\`)

- `forces.csv` (per blade and the total), `summary.md`, `contours\` (pressure, velocity, and velocity vectors: PNG), `residuals.png`, `thrust_per_rev.png`.
- The big `.cas.h5` / `.dat.h5` files: zip them to Google Drive and put the link in `summary.md`. **Not in git.**

---

### 4. GitHub: push your results (after each case)

```powershell
cd $HOME\Documents\Cyclorotor-IITB
git status
git add fluent/wind
git commit -m "Wind case C+4: results"
git push -u origin fluent-wind-jeet
```
- After the first push, `git push` alone is enough.
- Then message Atharva and Akshat: "C+4 pushed on `fluent-wind-jeet`".

Before adding, check that nothing big slipped in:
```powershell
Get-ChildItem fluent -Recurse -File | Where-Object Length -gt 50MB
```
If anything is listed, move it out (Google Drive) before `git add`.

### 5. GitHub: get Akshat's template updates

```powershell
git fetch origin
git merge origin/fluent-wind-v21_3
```

### 6. Rules

- Never `git push --force`, never push to `main`, never edit `cad/` or anything outside `fluent/wind/`.
- **Conflict?** Open the file, keep the right lines, delete the `<<<<<<<` / `=======` / `>>>>>>>` markers, then `git add <file>` and `git commit`. If unsure, stop and message Atharva.
