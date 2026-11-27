# Atharv: start here (OpenFOAM, FE, farm packages, final report)

You keep the grid study and FE going, build the crosswind farm packages tonight, run OF-2, and own the final report.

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
- The first clone opens a browser: log in to GitHub and click **Authorize**.
- If GitHub says **404 / not found**, send Atharva your GitHub username. He adds you as a collaborator, and you accept the e-mail invitation.

**You already have the clone** `C:\CycloProp\Cyclorotor-IITB`. Skip the `clone` line and just run `git fetch origin` there. Your existing session "OpenFOAM tasks" can keep running; open the new session alongside it, or paste the prompt into the existing one.

## Step 3. Open your Claude session and connect it

1. In the Claude app, open the **Code** tab and start a **new session** in the folder `C:\CycloProp\Cyclorotor-IITB`.
2. Turn on **Remote Control** for that session (session menu). This lets Atharva's session **"CycloProp - Atharva"** see your session, message it, and help when something breaks.
3. Paste the prompt in Step 4 as your **first message**. It names your session **"Team: Atharv - OpenFOAM/FE/report"**.

## Step 4. Paste this as the first message

```
Rename this session to "Team: Atharv - OpenFOAM/FE/report". I am Atharv Kshatriya, OpenFOAM/FE and final-report person on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "CycloProp - Atharva").
First: git fetch origin, then read docs/team/TASKS_Atharv_Kshatriya.md and TASKS_OPENFOAM_FRIEND.md on origin/cad-v21_3. Keep the grid study and prod20 running. Tonight: switch to branch cfd-xwind-v21_3, test 20 steps of cyclo2d_og_2495_xw4p on 2 ranks, then build the farm packages for xw4p, xw4m and og_2495 and tell Atharva. Then the FE items open in RESULTS_v21_3.md (insert edge refinement; crank-spar bond with the cross-pin once Atharva adds it to the CAD).
Rules: push to openfoam-fea-v21_3 (FE, report) and cfd-xwind-v21_3 (wind CFD, git add -f for cfd/); never edit cad/v21_3; never force-push. Report: maker ratings only, no team design rules, no bench-test gates, only computed results.
Send a status to "CycloProp - Atharva" with SendMessage when the packages are built, when each run finishes, and before changing anything in the report base.
```

## Step 5. While you work

- Your session reads your full task list (`docs/team/TASKS_Atharv_Kshatriya.md`) and works through it with you, step by step. It asks before anything long.
- It sends a short status to **"CycloProp - Atharva"** after each milestone, so the five of us stay in sync without chasing each other.
- **If you are stuck:** tell your session "ask CycloProp - Atharva about this", or message Atharva directly.
- **Keep the laptop plugged in and awake** while a case runs (Settings → System → Power → Sleep: Never).

**Deadlines:**

| What | When |
|---|---|
| CFD results | 29 Nov, 20:00 |
| Report freeze | 1 Dec, 20:00 |
| Submission | 2 Dec |
