# Jeet: start here (Fluent wind cases 5, 6, 8)

Your laptop runs **Ansys Fluent** with Akshat's wind template: crosswind ±4 m/s and oblique −45°. Your crosswind cases are also run in OpenFOAM, so they become a two-code check.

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
- The first clone opens a browser: log in to GitHub and click **Authorize**.
- If GitHub says **404 / not found**, send Atharva your GitHub username. He adds you as a collaborator, and you accept the e-mail invitation.

**Also tonight:** install **Ansys Student 2026 R1** (free, https://www.ansys.com/academic/students, about 40 GB free disk). Your Claude session helps with it.

## Step 3. Open your Claude session and connect it

1. In the Claude app, open the **Code** tab and start a **new session** in the folder `Documents\Cyclorotor-IITB`.
2. Turn on **Remote Control** for that session (session menu). This lets Atharva's session **"CycloProp - Atharva"** see your session, message it, and help when something breaks.
3. Paste the prompt in Step 4 as your **first message**. It names your session **"Team: Jeet - Fluent wind"**.

## Step 4. Paste this as the first message

```
Rename this session to "Team: Jeet - Fluent wind". I am Jeet on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "CycloProp - Atharva").
First: git fetch origin, then read docs/team/TASKS_Jeet.md on branch origin/cad-v21_3. Help me install Ansys Student and Git, get Akshat's template (branch fluent-wind-v21_3; if it does not exist yet, wait), and run my cases 5 (C+4), 6 (C-4) and 8 (O-45) with his run_wind.jou. For the crosswind cases also record the resultant force angle and the per-blade force over the last revolution, and make velocity-vector plots.
Rules: never type my own wind vectors or change any solver setting; push only to my branch fluent-wind-jeet; keep .cas/.dat files out of git; never force-push. If Fluent errors, show me the message and tell Akshat.
After each case, check the outputs, push, and send a short status to "CycloProp - Atharva" with SendMessage.
```

## Step 5. While you work

- Your session reads your full task list (`docs/team/TASKS_Jeet.md`) and works through it with you, step by step. It asks before anything long.
- It sends a short status to **"CycloProp - Atharva"** after each milestone, so the five of us stay in sync without chasing each other.
- **If you are stuck:** tell your session "ask CycloProp - Atharva about this", or message Atharva directly.
- **Keep the laptop plugged in and awake** while a case runs (Settings → System → Power → Sleep: Never).

**Deadlines:**

| What | When |
|---|---|
| CFD results | 29 Nov, 20:00 |
| Report freeze | 1 Dec, 20:00 |
| Submission | 2 Dec |
