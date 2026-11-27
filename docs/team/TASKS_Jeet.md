# Jeet: Fluent wind cases (crosswind + oblique)

**Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. Your results are due 29 Nov, 20:00.**

Your laptop runs **Ansys Fluent** (free Student licence) with Akshat's wind template. Your crosswind cases are also run in OpenFOAM on Atharva's and Atharv's laptops, so they become a **two-code check**. Run them exactly as the template says.

---

## 1. Tonight: install (about 1-2 h, mostly download)

1. **Ansys Student 2026 R1** (free): https://www.ansys.com/academic/students → *Download*. Make an Ansys account with your college e-mail. Install with the defaults; you need Fluent.
   - You need about 40 GB free on C:, a Windows 10/11 laptop with 16 GB RAM or more, and the laptop plugged in.
2. **Git for Windows:** https://git-scm.com/download/win (defaults).
3. Tell Akshat when Fluent opens, so he can check the UDF compiles on your laptop too.

## 2. Your cases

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

## 3. What each case must produce (`fluent\wind\<number>\`)

- `forces.csv` (per blade and the total), `summary.md`, `contours\` (pressure, velocity, and velocity vectors: PNG), `residuals.png`, `thrust_per_rev.png`.
- The big `.cas.h5` / `.dat.h5` files: zip them to Google Drive and put the link in `summary.md`. **Not in git.**

---

## 4. GitHub: get the template (first time)

Repository: https://github.com/Atharva-Sharma7/Cyclorotor-IITB (private). Log in with the **team GitHub account** (ask Atharva).

```powershell
cd $HOME\Documents
git clone https://github.com/Atharva-Sharma7/Cyclorotor-IITB.git
cd Cyclorotor-IITB
git config --global user.name "Jeet"
git config --global user.email "your-github-email@example.com"
git switch fluent-wind-v21_3
git switch -c fluent-wind-jeet
```
- The first clone opens a browser: log in with the **team GitHub account** and click **Authorize**.
- If `fluent-wind-v21_3` does not exist yet, Akshat has not pushed the template: wait for his message.

## 5. GitHub: push your results (after each case)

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

## 6. GitHub: get Akshat's template updates

```powershell
git fetch origin
git merge origin/fluent-wind-v21_3
```

## 7. Rules

- Never `git push --force`, never push to `main`, never edit `cad/` or anything outside `fluent/wind/`.
- **Conflict?** Open the file, keep the right lines, delete the `<<<<<<<` / `=======` / `>>>>>>>` markers, then `git add <file>` and `git commit`. If unsure, stop and message Atharva.
