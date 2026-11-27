# Atharv Kshatriya: OpenFOAM, FE and the final report

**Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. CFD/FE due 29 Nov, 20:00; report freeze 1 Dec, 20:00.**

Thank you for today's push (`openfoam-fea-v21_3`: FE converged for the crank and the clamped pin, rod 113.5 closed, report build and audit evidence). Your earlier list (`TASKS_OPENFOAM_FRIEND.md`) still applies. This file adds the farm, the crosswind cases and the report.

---

## 1. Keep running (your laptop)

1. **Grid study** `cyclo2d_og_gridcheck`, then **production to 20 revolutions** `cyclo2d_og_prod20`, as in `cfd/rerun_v21_3/README.md`.
2. **FE still open** (`tools/fea/rerun_2026_11_26/RESULTS_v21_3.md`):
   - insert edge refinement;
   - **crank-spar bond with the Ø1.5 cross-pin credited.** Atharva adds the pin to the CAD on `cad-v21_3` and tells you. Re-run the bond check with it.
   - The rotor-modes CalculiX deck can stay "not established". The Python modal model stands.

## 2. Tonight: build the farm packages (about 15 min)

Atharva added two crosswind cases on branch **`cfd-xwind-v21_3`**, on top of your branch. Each is a copy of `og_2495` with only the outer boundary changed to `freestreamVelocity` / `freestreamPressure`, at ±4 m/s along x.

```bash
cd /mnt/c/CycloProp/Cyclorotor-IITB
git fetch origin
git switch cfd-xwind-v21_3
bash cfd/farm/build_packages.sh cyclo2d_og_2495_xw4p cyclo2d_og_2495_xw4m cyclo2d_og_2495
```
- Send `cyclo2d_og_2495_xw4p.tar.gz` **and** `cyclo2d_og_2495_xw4m.tar.gz` (with `farm.sh` and `TEAM_STEPS.md`) to Atharva: both run on his laptop (OF-1, OF-2). Decided 27 Nov.
- Your queue stays **gridcheck → prod20 only**. The last rod1135 revolution is dropped (the rod decision is closed).
- **The crosswind cases have never run.** If you can, run 20 time steps of `xw4p` on 2 ranks first to check the boundary types, before Atharva starts the full run.
- `cyclo2d_og_2495` (hover at the design speed) goes to whichever laptop frees up first. It is the still-air reference for the OpenFOAM crosswind cases.

## 3. Post-processing the wind cases (29 Nov)

For OF-1 and OF-2 (packs from Atharva's laptop):
- run `tools/cfd/post_forces.py`;
- report the axial and lateral force (against the hover thrust axis of `og_2495`), the resultant angle, power, and Δ % against `og_2495`.

Akshat, Pritesh and Jeet produce the Fluent twins: C+4 and C−4. Compare OF-1 / OF-2 with them, which gives a two-code check in crosswind.

## 4. The final report (30 Nov - 1 Dec)

**Your 25 Nov report is the base.**
- Update it to v21.3 with `docs/report/v21_3_report_updates.md`.
- The team rules are **removed**: section 8 checks against maker ratings only. Stage 2 is CAE only, so no bench-test gates.
- Add from Akshat: the code comparison, the design studies, and the 2485/2495 rpm runs.
- Add from the wind study: one table, the hover baseline and each wind case, with thrust, angle and power, and short notes on reverse flow and separation. Only what the computed results show.
- Freeze 1 Dec, 20:00. Atharva checks it before submission.

---

## 5. GitHub: pull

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

## 6. GitHub: push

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

## 7. Rules

- Never `git push --force`, never push to `main`, never edit `cad/v21_3/` (Atharva owns the CAD).
- **Conflict?** Keep the right lines, delete the markers, then `git add <file>` and `git commit`. If unsure, message Atharva.
