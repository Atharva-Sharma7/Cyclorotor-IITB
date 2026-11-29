# Running one CycloProp CFD case on your laptop

Each laptop runs **one whole case** from start to finish. With six laptops, six cases run at the same time, so all six
results come in about the time one case takes (about 1 to 1½ days), not six times that.

**You need:**
- a Windows 10 or 11 laptop with 8 or more logical CPUs, 8 GB RAM or more, and 5 GB of free disk space;
- internet for the one-time setup (about 1 GB download);
- the laptop plugged in and awake for 1 to 2 days.

## Which case is yours

Atharva tells you your case name.

> **27 Nov: do not run the three cases marked "Do not run".** The 113.5 mm rod gave less thrust in CFD, so they no longer answer anything. A new case list is coming.

| Case name | What it answers |
|---|---|
| `cyclo2d_og_rod1135` | 113.5 mm rods at 2284 rpm. **Already running on the main laptop.** |
| `cyclo2d_og_rod1135_2495` | **Do not run.** (113.5 mm rods at 2495 rpm) |
| `cyclo2d_og_2495` | Today's 115.08 mm rods at 2495 rpm, the design point |
| `cyclo2d_og_rod1135_2495_hot40` | **Do not run.** (113.5 mm rods in 40 °C air) |
| `cyclo2d_og_rod1141` | **Do not run.** (114.1 mm rods) |
| `cyclo2d_og_gridcheck` | Grid check for the review (8 revolutions) |
| `cyclo2d_og_2495_xw4p` | **New 27 Nov.** Design point 2495 rpm in a 4 m/s wind along +x. **Near-axial, not a crosswind** (corrected 28 Nov): about 11.5° off the thrust axis, blowing against the wake (descent-like) |
| `cyclo2d_og_2495_xw4m` | **New 27 Nov.** The same with the wind along -x: about 11.5° off the thrust axis, blowing with the wake (climb-like) |

Give `og_2495` to the fastest laptop.

> **28 Nov correction, wind direction:** `xw4p` and `xw4m` were called crosswind cases on 27 Nov. They are not. In the OpenFOAM frame the hover thrust points about 11.4° from +x (`cyclo2d_og_dtcheck`, second-half mean Fx 13.18 N, Fy 2.67 N; `post_forces.py` prints atan2(Fx, Fy), the angle from +y, about 78.6°), so a wind along ±x is about 11.5° off the thrust axis: near-axial. Both runs still go to the end. A true crosswind, 90° from the 11.47° thrust axis, needs a freestream of (−0.79, +3.92) or (+0.79, −3.92) m/s, which would be a new case. The `case_meta.txt` inside the two `.tar.gz` packages keeps the old wording; `cfd/og_2495_xw4p/case_meta.txt` and `cfd/og_2495_xw4m/case_meta.txt` are corrected.

> **27 Nov, case list for the three free laptops:** `cyclo2d_og_2495`, `cyclo2d_og_2495_xw4p`, `cyclo2d_og_2495_xw4m`. The two wind cases are new and untested: after `run`, check the log after about 50 time steps (`status`) and tell the team if it stops with an error.

## Step 1. Install Ubuntu (one time, about 10 minutes)

1. Open **PowerShell as Administrator** (Start → type PowerShell → right-click → Run as administrator).
2. Type:
   ```
   wsl --install -d Ubuntu-26.04
   ```
3. Restart the laptop if it asks.
4. An Ubuntu window opens. Choose a username and password, and remember the password.

If you already have Ubuntu 24.04 in WSL, you can use that instead.

If it says virtualisation is off, turn on "Virtualization" (it may be called VT-x, AMD-V or SVM) in the laptop's BIOS. Then try again.

## Step 2. Put the kit on C:

Copy the `cyclo_farm` folder so that this file exists: `C:\cyclo_farm\farm.sh`.
In `C:\cyclo_farm\cases\` you only need your own case file (about 17 MB).

## Step 3. Install OpenFOAM (one time, 10 to 20 minutes)

Open **Ubuntu** from the Start menu and type:
```
bash /mnt/c/cyclo_farm/farm.sh setup
```
Type your Ubuntu password when it asks.

It should end with `OpenFOAM 14 OK` and a few lines about your laptop. Every laptop gets exactly the same OpenFOAM build, 20261008.

## Step 4. Start your case

In Ubuntu, type the command with your case name, for example:
```
bash /mnt/c/cyclo_farm/farm.sh run cyclo2d_og_2495
```
It prepares the mesh for 2 to 5 minutes, starts, and prints a short status.

- **Leave the Ubuntu window open.** You can minimise it.
- Keep the laptop plugged in.
- Set Windows to never sleep while plugged in: Settings → System → Power → "When plugged in, put my device to sleep after" → **Never**. The screen may turn off; that is fine.
- The laptop will run hot and loud. Keep the vents clear.

## While it runs

To check progress at any time, type:
```
bash /mnt/c/cyclo_farm/farm.sh status
```
It shows the revolutions done (out of 12, or 8 for the grid check), the time left (shown after about 20 minutes) and whether there are errors.

**If you need the laptop or have to shut it down:**
```
bash /mnt/c/cyclo_farm/farm.sh stop
```
Later, run the same `run` command again. It continues where it stopped.

**If the laptop restarted, crashed or the window closed:** run the same `run` command again. It continues from the last automatic save, which happens every quarter turn of the rotor (about 30 to 60 minutes of computing).

## Step 5. Send the results

When `status` shows `finished    yes`, or when Atharva asks for a part result, type:
```
bash /mnt/c/cyclo_farm/farm.sh pack
```
Then send the file it names, in `C:\cyclo_farm\results\` (about 10 to 30 MB), to Atharva by Google Drive or WhatsApp.

## Please don't

- Run two cases on one laptop. The script refuses this anyway.
- Edit any file in the case.
- Update OpenFOAM. The setup holds it at build 20261008 so that all laptops match.

## If something goes wrong

- Send a screenshot of the Ubuntu window to Atharva.
- Every case runs in 6 parallel parts, the same as all our earlier runs, so the results compare like-for-like.
  Don't change this unless Atharva asks.
