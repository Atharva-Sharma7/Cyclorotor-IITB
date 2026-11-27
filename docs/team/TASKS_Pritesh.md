# Pritesh: Fluent wind cases (headwind + oblique)

**Team lead:** Atharva Sharma · **Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. Your results are due 29 Nov, 20:00.**

Your laptop runs **Ansys Fluent** (free Student licence). Akshat builds the Fluent wind template and tests it on your laptop tonight. You then run three cases with it.

---

## 1. Tonight: install (about 1-2 h, mostly download)

1. **Ansys Student 2026 R1** (free): https://www.ansys.com/academic/students → *Download*. Make an Ansys account with your college e-mail. Install with the defaults; you need Fluent.
   - You need about 40 GB free on C:, a Windows 10/11 laptop with 16 GB RAM or more, and the laptop plugged in.
2. **Git for Windows:** https://git-scm.com/download/win (defaults).
3. Tell Akshat when Fluent opens. He checks with you that the UDF compiles and 2-3 time steps run.

## 2. Your cases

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

## 3. What each case must produce (`fluent\wind\<ID>\`)

- `forces.csv`, `summary.md`, `contours\` (PNG), `residuals.png`, `thrust_per_rev.png`.
- The big `.cas.h5` / `.dat.h5` files: zip them to Google Drive and put the link in `summary.md`. **Not in git.**

---

## 4. GitHub: get the template (first time)

Repository: https://github.com/Atharva-Sharma7/Cyclorotor-IITB (private). If you get a 404, send Atharva your GitHub username; he adds you, and you accept the e-mail invitation.

```powershell
cd $HOME\Documents
git clone https://github.com/Atharva-Sharma7/Cyclorotor-IITB.git
cd Cyclorotor-IITB
git config --global user.name "Pritesh"
git config --global user.email "your-github-email@example.com"
git switch fluent-wind-v21_3
git switch -c fluent-wind-pritesh
```
- The first clone opens a browser: log in and click **Authorize**.
- `fluent-wind-v21_3` is Akshat's template branch. If git says it does not exist, Akshat has not pushed yet: wait for his message.

## 5. GitHub: push your results (after each case)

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

## 6. GitHub: get Akshat's template updates

If Akshat fixes the template, he tells you. Then:
```powershell
git fetch origin
git merge origin/fluent-wind-v21_3
```

## 7. Rules

- Never `git push --force`, never push to `main`, never edit `cad/` or anything outside `fluent/wind/`.
- **Conflict?** Open the file, keep the right lines, delete the `<<<<<<<` / `=======` / `>>>>>>>` markers, then `git add <file>` and `git commit`. If unsure, stop and message Atharva.
