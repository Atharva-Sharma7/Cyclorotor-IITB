# Akshat: Fluent wind study (template + hover baseline + tailwind)

**Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. All CFD results due 29 Nov, 20:00.**

You own the Fluent side. Pritesh and Jeet can only start once **your template** is on GitHub, so step 1 is tonight's priority.

Your earlier task list (`TASKS_ANSYS_FRIEND.md`: push the Fluent results, re-run at 2485/2495 rpm, the report number table) still applies. This file adds the wind study.

---

## 1. Tonight: build and test the Fluent wind template (about 2-3 h)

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

## 2. Your cases

| ID | Case | Wind | Notes |
|---|---|---|---|
| 0 | Hover baseline at 2495 rpm | 0 | The reference for every comparison. Also the 2485 rpm run from your earlier list |
| 3 | Tailwind T2 | 2 m/s along +**t** | Check for reverse flow through the rotor |
| 4 | Tailwind T4 | 4 m/s along +**t** | Same |
| 8 | Oblique O−45 (from Jeet, 28 Nov) | 4 m/s at −45° | After case 4. Folder `C:\wind\WIND8_Om45`; record the resultant force angle and per-blade forces |
| (9-11) | Vectoring / turbulence | | Only if you are the first laptop free on 28 Nov |

All cases: 2495 rpm, e 14, the same mesh, time step (0.5° or your production step), iterations and 12 revolutions as hover. Averages over revolutions 11-12.

## 3. What to look for

- **Thrust change against hover**, and whether it stays **above 10 N** in 3D terms (2D thrust × 0.25 span × 0.95). Write exactly what the numbers show; do not claim 10 N if they don't support it.
- **Reverse flow or separation:** velocity contours at 4 instants per revolution.
- **Convergence:** residuals per time step, and the thrust per revolution settling (last two revolutions within 1 %).

## 4. Outputs per case (folder `fluent/wind/<ID>/`)

- `forces.csv`: time, Fx, Fy for each blade and the total, Mz (torque about the rotor axis). Blades only, no double counting of the stationary walls.
- `summary.md`: axial (along **t**) and lateral (along **n**) force, resultant magnitude and angle, mean / min / max / RMS thrust, torque, shaft power, comparison with hover (Δ %).
- `contours/`: pressure and velocity magnitude, 4 instants in the last revolution (PNG).
- `residuals.png`, `thrust_per_rev.png`.
- The `.cas.h5` / `.dat.h5` files stay out of git: zip them to Google Drive and put the link in `summary.md`.

---

## 5. GitHub: get the code

Repository: https://github.com/Atharva-Sharma7/Cyclorotor-IITB (private). Log in with the **team GitHub account** (ask Atharva).

First time:
```powershell
cd $HOME\Documents
git clone https://github.com/Atharva-Sharma7/Cyclorotor-IITB.git
cd Cyclorotor-IITB
git config --global user.name "Akshat"
git config --global user.email "your-github-email@example.com"
```
The first clone opens a browser: log in with the **team GitHub account** and click **Authorize**.

Already cloned: just pull the latest.
```powershell
cd $HOME\Documents\Cyclorotor-IITB
git fetch origin
```

## 6. GitHub: push the template (tonight)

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

## 7. GitHub: push your results (as each case finishes)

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

## 8. Rules

- Never `git push --force`, never push to `main`, never edit `cad/v21_3/`.
- **Conflict?** Open the file, keep the right lines, delete the `<<<<<<<` / `=======` / `>>>>>>>` markers, then `git add <file>` and `git commit`. If unsure, message Atharva.
- Every number you report names its file.
