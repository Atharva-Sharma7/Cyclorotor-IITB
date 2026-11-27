# Akshat: start here (Fluent wind template + cases 0, 3, 4)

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
- The first clone opens a browser: log in to GitHub and click **Authorize**.
- If GitHub says **404 / not found**, send Atharva your GitHub username. He adds you as a collaborator, and you accept the e-mail invitation.

If you already have a clone, skip the `git clone` line and just run `git fetch origin` inside it.

## Step 3. Open your Claude session and connect it

1. In the Claude app, open the **Code** tab and start a **new session** in the folder `Documents\Cyclorotor-IITB`.
2. Turn on **Remote Control** for that session (session menu). This lets Atharva's session **"CycloProp - Atharva"** see your session, message it, and help when something breaks.
3. Paste the prompt in Step 4 as your **first message**. It names your session **"Team: Akshat - Fluent wind"**.

## Step 4. Paste this as the first message

```
Rename this session to "Team: Akshat - Fluent wind". I am Akshat, the Ansys/Fluent person on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "CycloProp - Atharva").
First: git fetch origin, then read docs/team/TASKS_Akshat.md and TASKS_ANSYS_FRIEND.md on branch origin/cad-v21_3. Work through them with me on this laptop, in order: (1) tonight the Fluent wind template (thrust axis from the hover run, wind vectors from it, fluent/wind/run_wind.jou, vectoring check), tested on Pritesh's laptop; (2) cases 0, 3, 4.
Rules: change only the outer-boundary airflow; same mesh, UDF, time step and solver as hover; never change the pitch law; never claim 10 N unless the numbers show it; push only to my branch fluent-wind-v21_3; never force-push, never touch main or cad/. Ask me before running anything that takes more than 10 minutes.
When the template is pushed, and when each case finishes, send a one-paragraph status to "CycloProp - Atharva" with SendMessage.
```

## Step 5. While you work

- Your session reads your full task list (`docs/team/TASKS_Akshat.md`) and works through it with you, step by step. It asks before anything long.
- It sends a short status to **"CycloProp - Atharva"** after each milestone, so the five of us stay in sync without chasing each other.
- **If you are stuck:** tell your session "ask CycloProp - Atharva about this", or message Atharva directly.
- **Keep the laptop plugged in and awake** while a case runs (Settings → System → Power → Sleep: Never).

**Deadlines:**

| What | When |
|---|---|
| CFD results | 29 Nov, 20:00 |
| Report freeze | 1 Dec, 20:00 |
| Submission | 2 Dec |
