# CycloProp CFD verification runs on your PC

These five runs finish the CFD part of `HANDOFF.md` §4 step 1:

| # | Case | What it gives the report | Time on 8 cores (estimate) |
|---|---|---|---|
| 1 | `og_1880` | Second rpm point, 1880 rpm, 8 rev: revs 7–8 mean, no correction factor | ~10 h |
| 2 | `og_medium` | Medium mesh (446k cells), 8 rev: grid convergence (GCI), replaces the ± 5 % / ± 8 % allowance | ~21 h |
| 3 | `og_prod` | Production re-run, 12 rev: the start state for 4 and 5, and a reproducibility check of 13.01 N | ~10 h |
| 4 | `og_dtcheck` | Time-step check: 2 rev restart at half the Courant limit | ~3.5 h |
| 5 | `og_outer6` | PIMPLE check: 2 rev restart with 6 outer correctors | ~3.5 h |

**About 2 days in total.** The queue runs them one after another by itself. It resumes after a stop, a reboot or an unplugged drive, from the last saved point (every 1/16 revolution).

Disk: about 10 GB in total. RAM: about 2 GB.

---

## Step 1: Install Ubuntu (WSL) on the external drive (once)

1. Format the external drive as **NTFS**. These steps assume it is drive **E:**; change the letter if yours differs.
2. Open **PowerShell as Administrator** (Start menu → type `PowerShell` → right-click → *Run as administrator*) and run:
   ```
   wsl --install -d Ubuntu-24.04 --location E:\WSL\Ubuntu
   ```
   If WSL says `--location` is not recognised, run `wsl --update`, then try again.
3. Restart the PC if asked. Then open **Ubuntu 24.04** from the Start menu and choose a user name and password. Remember the password, because `sudo` asks for it.

## Step 2: Copy two files into Ubuntu

1. On GitHub, open **Atharva-Sharma7/Cyclorotor-IITB** → green **Code** button → **Download ZIP**. You get `Cyclorotor-IITB-main.zip`.
2. Also take **`cycloprop_pc_package.zip`** (this package).
3. In Windows Explorer, type `\\wsl$\Ubuntu-24.04\home` in the address bar, open your user folder, and drag both zip files into it.
4. In the Ubuntu window:
   ```
   cd ~
   unzip -q Cyclorotor-IITB-main.zip
   unzip -q cycloprop_pc_package.zip
   ```

## Step 3: Install OpenFOAM and Gmsh (once, about 10 minutes)

```
bash ~/cycloprop_pc_package/1_setup.sh
```
At the end it should print `Build: 14-a4867fc914c1` and `4.15.2`, the same versions the production run used.

## Step 4: Build the five cases (about 2 minutes)

```
source /opt/openfoam14/etc/bashrc
bash ~/cycloprop_pc_package/2_make_cases.sh ~/Cyclorotor-IITB-main
```
Check the last lines:
- `og_1880 248110 Mesh OK`
- `og_medium 446106 Mesh OK`
- `og_prod 248110 Mesh OK`

## Step 5: Start the runs

```
bash ~/cycloprop_runs/queue.sh start
```

**While it runs:**
- Keep the **Ubuntu window open**. You can minimise it, but don't close it: closing the last Ubuntu window can stop WSL.
- Stop the PC sleeping: **Settings → System → Power → Screen and sleep → "Never"** for sleep, and keep the charger connected.
- Keep the external drive plugged in.
- You can use the PC normally, but it will be slower because all 8 cores are busy.

**Check progress** at any time:
```
bash ~/cycloprop_runs/status.sh
```
This shows the percentage done, the revolutions done, hours so far and a rough estimate of hours left for every case.

**If the PC restarts or the drive was unplugged:** open Ubuntu and run `bash ~/cycloprop_runs/queue.sh start` again. Finished cases are skipped, and the running one continues from its last saved point.

**To pause:** run `bash ~/cycloprop_runs/queue.sh stop`. Resume later with `start`.

## Step 6: Send the results back

When `status.sh` shows **DONE** for all five cases (or at any point, for a progress check):
```
bash ~/cycloprop_runs/4_collect.sh
```
It packs the force histories and logs into one small zip (tens of MB) and opens the folder in Windows Explorer. Upload that zip in the chat, and Claude will post-process it:
- GCI;
- the 1880 rpm point;
- the time-step and PIMPLE checks;
- the updates to `CFD_results_v18.md`, `CFD_template_tables.md` and `design_point.json`.

---

### What was checked before this package was handed over
- OpenFOAM build `14-a4867fc914c1` and Gmsh 4.15.2 are the versions behind the production run.
- The generated case files are **byte-identical** to the committed as-run cases (`cfd/og_prod`, `cfd/og_1880`), apart from the hand-over edits to `controlDict` that this package copies in.
- The coarse mesh has 248,110 cells against the original 248,194: the unstructured fill differs slightly between Linux and Windows. The `checkMesh` maxima are identical.
- `remesh.py` for the medium mesh was not in git. It was rebuilt from `CFD_results_v18.md` §4 and gives 446,106 cells against 446,196 as run, the same small offset. The package includes it.
- The whole chain was test-run in the cloud on shortened end times: build, solver start, "End" detection, the production → check restart hand-off, status and collect.

### If something goes wrong
- `status.sh` shows **ERROR**: run `tail -n 40 ~/cycloprop_runs/<case>/log.mpirun` and send the output.
- `2_make_cases.sh` stops: send its last 20 lines.
