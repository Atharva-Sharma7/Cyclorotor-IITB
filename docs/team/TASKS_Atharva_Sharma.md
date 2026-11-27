# Atharva Sharma: coordination + OpenFOAM crosswind case OF-1

**Written:** 27 Nov 2026 · **Stage 2 report is final on 2 Dec. CFD results due 29 Nov, 20:00; report freeze 1 Dec, 20:00.**

Your laptop does two jobs: the CAD (AutoCAD with Claude) and **one OpenFOAM case**. The CFD case runs in WSL in the background. AutoCAD and the CAD fixes keep working, just a bit slower.

---

## 1. Coordination jobs (today and tomorrow)

1. **Add Pritesh and Jeet as collaborators** (GitHub → the repository → Settings → Collaborators → Add people), and Akshat and Atharv if they are not in yet.
2. **Agree the wind case matrix with everyone** (speeds 2 and 4 m/s; cases 0-11), so that Akshat can build the template tonight.
3. **Agree the report base together:** Atharv's OpenFOAM report, updated to v21.3 (`docs/report/v21_3_report_updates.md`), plus Akshat's Fluent evidence.
4. **Collect the branches:**

   | Branch | Who |
   |---|---|
   | `fluent-wind-v21_3` | Akshat |
   | `fluent-wind-pritesh` | Pritesh |
   | `fluent-wind-jeet` | Jeet |
   | `openfoam-fea-v21_3` | Atharv |
   | `cfd-xwind-v21_3` | you, and Atharv's OF-2 |

5. **CAD (with Claude):** add the Ø1.5 crank-spar cross-pin. The FE showed the bond alone fails (0.56). Atharv then re-checks it.

## 2. Your CFD case: OF-1

| Case | What | Time |
|---|---|---|
| `cyclo2d_og_2495_xw4p` | 2495 rpm, 4 m/s crosswind along +x, OpenFOAM v14 | about 1-1½ days on 6 cores |

Atharv builds the package (`cyclo_farm\cases\cyclo2d_og_2495_xw4p.tar.gz`) and sends it to you.

**Steps** (from `cfd/farm/TEAM_STEPS.md`, tested by Atharv):

1. **Ubuntu in WSL.** Your laptop already has Ubuntu in WSL. Use it, or install fresh in PowerShell as Administrator:
   ```powershell
   wsl --install -d Ubuntu-24.04
   ```
2. **Put the kit on C:** so that this file exists: `C:\cyclo_farm\farm.sh`. Your case file goes in `C:\cyclo_farm\cases\`.
3. **In Ubuntu, once:** this installs OpenFOAM Foundation 14, about 15 minutes, and asks for your Ubuntu password.
   ```bash
   bash /mnt/c/cyclo_farm/farm.sh setup
   ```
4. **Start the case:**
   ```bash
   bash /mnt/c/cyclo_farm/farm.sh run cyclo2d_og_2495_xw4p
   ```
5. **This case has never been run.** After about 10 minutes, check that it is stepping and has no error:
   ```bash
   bash /mnt/c/cyclo_farm/farm.sh status
   ```
   If it stopped, send the last lines to Atharv.
6. **Keep the laptop plugged in, awake, and one Ubuntu window open**, or WSL stops the run.
7. **When it finishes:**
   ```bash
   bash /mnt/c/cyclo_farm/farm.sh pack
   ```
   The pack lands in `C:\cyclo_farm\results\`. Push it (section 4) or send it to Atharv.

## 3. GitHub: you already have the clone

Folder: `C:\Users\athar\OneDrive\Desktop\Techfest`. Your normal branch is `cad-v21_3`.

**Pull everyone's work** (read-only, nothing changes in your files):
```powershell
cd C:\Users\athar\OneDrive\Desktop\Techfest
git fetch origin
git branch -r
```

**Look at a teammate's results without switching branch:**
```powershell
git log --oneline origin/fluent-wind-pritesh -5
git show origin/fluent-wind-pritesh:fluent/wind/H2/summary.md
```

## 4. GitHub: push your OF-1 results

`cfd/` is in `.gitignore`, so the add needs `-f`:
```powershell
git switch cfd-xwind-v21_3
git pull
mkdir cfd\farm\results -ErrorAction SilentlyContinue
copy C:\cyclo_farm\results\cyclo2d_og_2495_xw4p__*.tar.gz cfd\farm\results\
git add -f cfd/farm/results
git commit -m "OF-1 crosswind +4 m/s: results pack"
git push
git switch cad-v21_3
```

## 5. Merging at the end (1 Dec, after the team checks)

Only you merge into `cad-v21_3`, and only after reading what changed:
```powershell
git switch cad-v21_3
git pull
git merge origin/fluent-wind-v21_3
git push
```
Repeat the merge for each branch. If git reports a conflict, ask Claude to resolve it with you. Never `--force`.
