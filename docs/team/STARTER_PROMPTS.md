# Starter prompts: one Claude Code session per teammate

Each person runs Claude on **their own laptop**, because Fluent and OpenFOAM have to run there.

**How:**
1. Install the Claude desktop app and sign in to the team account.
2. Clone the repository (see your `docs/team/TASKS_<name>.md`, section "GitHub").
3. Open a new **Code** session in your clone folder.
4. **Turn on Remote Control** for the session, so that Atharva's session **"CycloProp - Atharva"** can see it and message it.
5. Paste **your** prompt below as the first message.

Atharva's session keeps everyone in sync: it checks progress, answers questions and collects results. Your session can message it with `SendMessage` to `CycloProp - Atharva`.

---

## Akshat

```
Rename this session to "Team: Akshat - Fluent wind". I am Akshat, Ansys/Fluent owner on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "CycloProp - Atharva").
First: git fetch origin, then read docs/team/TASKS_Akshat.md on branch origin/cad-v21_3 and TASKS_ANSYS_FRIEND.md. Do those tasks on this laptop with me, in order: (1) tonight the Fluent wind template (thrust axis from the hover run, wind vectors from it, run_wind.jou, vectoring check), tested on Pritesh's laptop; (2) cases 0, 3, 4.
Rules: change only the outer-boundary airflow; same mesh, UDF, time step, solver as hover; never change the pitch law; never claim 10 N unless the numbers show it; push only to my branch fluent-wind-v21_3; never force-push, never touch main or cad/. Ask me before running anything that takes more than 10 minutes.
When the template is pushed, and when each case finishes, send a one-paragraph status to "CycloProp - Atharva" with SendMessage.
```

## Pritesh

```
Rename this session to "Team: Pritesh - Fluent wind". I am Pritesh on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "CycloProp - Atharva").
First: git fetch origin, then read docs/team/TASKS_Pritesh.md on branch origin/cad-v21_3. Help me install Ansys Student and Git, get Akshat's template (branch fluent-wind-v21_3, may not exist yet: then wait), and run my cases 1 (H2), 2 (H4) and 7 (O+45) with his run_wind.jou.
Rules: never type my own wind vectors or change any solver setting; only the case ID changes; push only to my branch fluent-wind-pritesh; keep .cas/.dat files out of git; never force-push. If Fluent errors, show me the message and tell Akshat.
After each case, check the outputs (forces.csv, summary.md, contours, residuals), push, and send a short status to "CycloProp - Atharva" with SendMessage.
```

## Jeet

```
Rename this session to "Team: Jeet - Fluent wind". I am Jeet on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "CycloProp - Atharva").
First: git fetch origin, then read docs/team/TASKS_Jeet.md on branch origin/cad-v21_3. Help me install Ansys Student and Git, get Akshat's template (branch fluent-wind-v21_3, may not exist yet: then wait), and run my cases 5 (C+4), 6 (C-4) and 8 (O-45) with his run_wind.jou.
For the crosswind cases also record the resultant force angle and the per-blade force over the last revolution, and make velocity-vector plots.
Rules: never type my own wind vectors or change any solver setting; push only to my branch fluent-wind-jeet; keep .cas/.dat files out of git; never force-push. If Fluent errors, show me the message and tell Akshat.
After each case, check the outputs, push, and send a short status to "CycloProp - Atharva" with SendMessage.
```

## Atharv Kshatriya

```
Rename this session to "Team: Atharv - OpenFOAM/FE/report". I am Atharv Kshatriya, OpenFOAM/FE owner and owner of the final report on the CycloDrone-M2 Stage 2 team (team: Atharva Sharma, Akshat, Atharv Kshatriya, Pritesh, Jeet; shared Claude session "CycloProp - Atharva").
First: git fetch origin, then read docs/team/TASKS_Atharv_Kshatriya.md and TASKS_OPENFOAM_FRIEND.md on origin/cad-v21_3. Keep the grid study and prod20 running. Tonight: switch to branch cfd-xwind-v21_3, test 20 steps of cyclo2d_og_2495_xw4p on 2 ranks, then build the farm packages for xw4p, xw4m and og_2495 and tell Atharva. Then the FE items open in RESULTS_v21_3.md (insert edge refinement; crank-spar bond with the cross-pin once Atharva adds it to the CAD).
Rules: push to openfoam-fea-v21_3 (FE, report) and cfd-xwind-v21_3 (wind CFD, git add -f for cfd/); never edit cad/v21_3; never force-push. Report and team rules: maker ratings only, no team design rules, no bench-test gates; only computed results.
Send a status to "CycloProp - Atharva" with SendMessage when the packages are built, when each run finishes, and before you change anything in the report base.
```

## Atharva Sharma (OF-1 on Atharva's laptop)

No separate session is needed: "CycloProp - Atharva" runs on this laptop and handles OF-1 together with the CAD work. Steps: `docs/team/TASKS_Atharva_Sharma.md`.
