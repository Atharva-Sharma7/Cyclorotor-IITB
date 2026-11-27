# Pritesh: start here (Fluent wind cases 1, 2, 7)

Your laptop runs **Ansys Fluent** with Akshat's wind template: headwind 2 and 4 m/s, and oblique +45°.

This file gets you started. Your full task list is `docs/team/TASKS_Pritesh.md`; your Claude session reads it for you.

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
git config --global user.name "Pritesh"
git config --global user.email "your-github-email@example.com"
git fetch origin
```
- The first clone opens a browser: log in to GitHub and click **Authorize**.
- If GitHub says **404 / not found**, send Atharva your GitHub username. He adds you as a collaborator, and you accept the e-mail invitation.

**Also tonight:** install **Ansys Student 2026 R1** (free, https://www.ansys.com/academic/students, about 40 GB free disk). Your Claude session helps with it.

## Step 3. Open your Claude session and connect it

1. In the Claude app, open the **Code** tab and start a **new session** in the folder `Documents\Cyclorotor-IITB`.
2. Turn on **Remote Control** for that session (session menu). This lets Atharva's session **"CycloProp - Atharva"** see your session, message it, and help when something breaks.
3. Paste the prompt in Step 4 as your **first message**. It names your session **"Team: Pritesh - Fluent wind"**.

## Step 4. Paste this as the first message

```
Rename this session to "Team: Pritesh - Fluent wind". I am Pritesh on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "CycloProp - Atharva").
First: git fetch origin, then read docs/team/TASKS_Pritesh.md on branch origin/cad-v21_3. Help me install Ansys Student and Git, get Akshat's template (branch fluent-wind-v21_3; if it does not exist yet, wait), and run my cases 1 (H2), 2 (H4) and 7 (O+45) with his run_wind.jou.
Rules: never type my own wind vectors or change any solver setting, only the case ID changes; push only to my branch fluent-wind-pritesh; keep .cas/.dat files out of git; never force-push. If Fluent errors, show me the message and tell Akshat.
After each case, check the outputs (forces.csv, summary.md, contours, residuals), push, and send a short status to "CycloProp - Atharva" with SendMessage.
```

## Step 5. While you work

- Your session reads your full task list (`docs/team/TASKS_Pritesh.md`) and works through it with you, step by step. It asks before anything long.
- It sends a short status to **"CycloProp - Atharva"** after each milestone, so the five of us stay in sync without chasing each other.
- **If you are stuck:** tell your session "ask CycloProp - Atharva about this", or message Atharva directly.
- **Keep the laptop plugged in and awake** while a case runs (Settings → System → Power → Sleep: Never).

**Deadlines:**

| What | When |
|---|---|
| CFD results | 29 Nov, 20:00 |
| Report freeze | 1 Dec, 20:00 |
| Submission | 2 Dec |

---

## Your work (full list)

Your Claude session follows this list with you. Everything below is also in `docs/team/TASKS_Pritesh.md`.

**Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. Your results are due 29 Nov, 20:00.**

Your laptop runs **Ansys Fluent** (free Student licence). Akshat builds the Fluent wind template and tests it on your laptop tonight. You then run three cases with it.

---

### 1. Tonight: install (about 1-2 h, mostly download)

1. **Ansys Student 2026 R1** (free): https://www.ansys.com/academic/students → *Download*. Make an Ansys account with your college e-mail. Install with the defaults; you need Fluent.
   - You need about 40 GB free on C:, a Windows 10/11 laptop with 16 GB RAM or more, and the laptop plugged in.
2. **Git for Windows:** https://git-scm.com/download/win (defaults).
3. Tell Akshat when Fluent opens. He checks with you that the UDF compiles and 2-3 time steps run.

### 2. Your cases

| ID | Case | Wind |
|---|---|---|
| 1 | Headwind H2 | 2 m/s, against the thrust axis |
| 2 | Headwind H4 | 4 m/s, against the thrust axis |
| 7 | Oblique O+45 | 4 m/s at +45° (half head, half cross) |
| (9-11) | Vectoring / turbulence | Only if Atharva asks; whichever laptop is free first on 28 Nov |

The wind directions are fixed in Akshat's template (`fluent/wind/AXES.md`). **Do not type your own vectors**: run the journal with the case ID.

**How to run one case** (Akshat's template says the exact command):
1. Open Fluent (2D, double precision, 4 processes).
2. File → Read → Journal → `fluent\wind\run_wind.jou`, and enter the case ID, for example `H2`.
3. Each case runs 12 revolutions, about 4-8 h. Keep the laptop plugged in, and set it to never sleep (Settings → System → Power → Sleep: Never).
4. When it finishes, the outputs are in `fluent\wind\<ID>\`.

**Check while it runs:** the residuals should drop and stay flat, and the thrust per revolution should settle. If Fluent stops with an error, or the residuals blow up, take a screenshot and send it to Akshat. Don't change settings yourself.

### 3. What each case must produce (`fluent\wind\<ID>\`)

- `forces.csv`, `summary.md`, `contours\` (PNG), `residuals.png`, `thrust_per_rev.png`.
- The big `.cas.h5` / `.dat.h5` files: zip them to Google Drive and put the link in `summary.md`. **Not in git.**

---

### 4. GitHub: push your results (after each case)

```powershell
cd $HOME\Documents\Cyclorotor-IITB
git status
git add fluent/wind
git commit -m "Wind case H2: results"
git push -u origin fluent-wind-pritesh
```
- After the first push, `git push` alone is enough.
- Then message Atharva and Akshat: "H2 pushed on `fluent-wind-pritesh`".

Before adding, check that nothing big slipped in:
```powershell
Get-ChildItem fluent -Recurse -File | Where-Object Length -gt 50MB
```
If anything is listed, move it out of the folder (Google Drive) before `git add`.

### 5. GitHub: get Akshat's template updates

If Akshat fixes the template, he tells you. Then:
```powershell
git fetch origin
git merge origin/fluent-wind-v21_3
```

### 6. Rules

- Never `git push --force`, never push to `main`, never edit `cad/` or anything outside `fluent/wind/`.
- **Conflict?** Open the file, keep the right lines, delete the `<<<<<<<` / `=======` / `>>>>>>>` markers, then `git add <file>` and `git commit`. If unsure, stop and message Atharva.
