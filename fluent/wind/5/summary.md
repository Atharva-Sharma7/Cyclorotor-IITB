# Wind case 5: C+4

crosswind +: +V n, n = t turned +90 deg. Wind vector [-0.7954, 3.9201] m/s (101.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND5_Cp4_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 33.470 N (2D × 0.25 m) |
| Force along n (lateral) | +19.790 N |
| Resultant, angle from t | 38.883 N, +30.59° |
| Axial force per step: mean / min / max / RMS | 33.47 / 7.32 / 67.13 / 13.23 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **31.80 N** (30.12–33.47 N); above 10 N |
| Torque about the rotor axis | 2.1588 N·m |
| Aero power / blade pitching power | 564.0 W / 46.3 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 916 W |
| Last-revolution thrust change | +2.05 % |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | +113.5 % / +148.0 % |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 7.997 | 6.343 | 9.098 | +4.626 | 10.207 |
| 2 | 7.293 | 7.003 | 8.540 | +5.413 | 10.111 |
| 3 | 7.069 | 6.302 | 8.181 | +4.770 | 9.470 |
| 4 | 7.416 | 6.675 | 8.596 | +5.067 | 9.978 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: zipped as `WIND5_Cp4_cas_dat.zip` (part01-05, snap1-4 and the starting case; about 429 MB) in the team Google Drive folder: https://drive.google.com/drive/folders/122kH1_QCXV4WYXpoAfKWSpZTUkG0SF8_ . The originals are also kept on Jeet’s laptop in `E:\wind\WIND5_Cp4\`.

## Settling check (Jeet, 29 Nov 2026; replaces the 28 Nov |F|-based flag)

**Status: computed. Set-up clean; the large change is a rotation-direction (advancing/retreating side) asymmetry (Akshat, 29 Nov).** C−4 (case 6) gives axial −13.1 % and aero power −62.1 % against hover, while this case gives +113.5 % / +148.0 %. Folders 5 and 6 differ only in the wind sign. Pritesh's case 7 (O+45) is the next check. See `../6/summary.md` for the side-by-side table.

**Settled on the axial value: thrust along t changed +2.0 % from revolution 11 to 12 (≤ 3 %).** Lateral force +1.6 %, |F| +2.05 %. Restart files are kept on E:\wind\WIND5_Cp4 in case an extension is wanted.

Per revolution, time-weighted, 2D × 0.25 m. Revolutions are counted by rotor angle as in post_cyclo.py (revolution 1 includes the 1-revolution spin-up), so the 11–12 means match `summary.json` (axial 33.470 N):

| Rev | Axial, along t (N) | Lateral, along n (N) | \|F\| (N) | Axial change |
|---|---|---|---|---|
| 8 | 30.833 | +16.381 | 34.914 | +1.7 % |
| 9 | 32.391 | +17.430 | 36.783 | +5.1 % |
| 10 | 32.137 | +18.299 | 36.952 | −0.8 % |
| 11 | 33.138 | +19.629 | 38.501 | +3.1 % |
| 12 | 33.804 | +19.951 | 39.291 | **+2.0 %** |

Earlier revolutions (axial N): 13.10, 14.97, 20.63, 23.39, 24.66, 27.59, 30.31 for revolutions 1–7. Note: the 28 Nov run-time log counted revolutions as 360-step blocks from step 1. That count is offset by half a revolution by the spin-up and gave +4.8 % for its last block; it is superseded by this table.

Run checks: no NaN or divergence; pitch_check error 0.000000° on all 4500 steps; TE-to-pivot distance 0.05250 m (max deviation about 1e-7 m); outlet reversed flow 1 face (1.7 %) on most iterations, 2 faces (3.4 %) on 352 and 3 faces (5.2 %) on 3; below Akshat's 10 % note level. The "translational and rotational mesh motion" warning is printed every step; Akshat confirmed it is harmless.

Run: Jeet's laptop, Fluent 2026 R1 Student, 2D double precision, 4 processes; 28 Nov 11:07 → 19:13 (about 5.6–8.7 s/step). Final case/data (`part05.cas.h5`/`.dat.h5`, `snap1-4`) kept on E:\wind\WIND5_Cp4 for a possible extension.


## Wake extent (wide velocity pictures, snap4 = 360° of the last revolution)

`contours/snap4_velocity_wide_domain.png` (whole domain, far boundary r = 2.2 m) and `contours/snap4_velocity_wide_2m.png`: the rotor jet leaves towards the lower left, skewed by the crosswind. A weaker plume (about 20–25 m/s) **reaches the far boundary on the upper left, at about 155° from +x**. That is on the outlet (downwind) half, which fits the 1–3 outlet faces with reversed flow during the run. Two large slow recirculation cells sit above and below the jet. The wake touching the boundary may affect the C+4 result somewhat; a larger domain would show how much.
