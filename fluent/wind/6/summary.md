# Wind case 6: C-4

crosswind -: -V n. Wind vector [0.7954, -3.9201] m/s (281.47° from +x); 2495 rpm, 1°/step × 8 iterations, revolutions 11–12 averaged. Files: `forces.csv` (per step), `summary.json`, `../../results/WIND6_Cm4_summary.json`.

| Quantity | Value |
|---|---|
| Force along t (axial, thrust) | 13.624 N (2D × 0.25 m) |
| Force along n (lateral) | -15.521 N |
| Resultant, angle from t | 20.652 N, -48.72° |
| Axial force per step: mean / min / max / RMS | 13.62 / 11.28 / 16.16 / 1.20 N |
| 3D thrust (× 0.95; band × 0.90–1.00) | **12.94 N** (12.26–13.62 N); above 10 N |
| Torque about the rotor axis | 0.3299 N·m |
| Aero power / blade pitching power | 86.2 W / 11.2 W (2D) |
| Shaft power, 3D ((aero + pitching) × 1.35 ÷ 0.9) | 146 W |
| Last-revolution thrust change | +2.41 % |
| Against hover (WIND0_HOVER_summary.json, 2495 rpm): axial / aero power | -13.1 % / -62.1 % |

Mean force per blade over the last revolution (revolution 12; 2D × 0.25 m):

| Blade | Fx (N) | Fy (N) | Along t (N) | Along n (N) | Magnitude (N) |
|---|---|---|---|---|---|
| 1 | 4.083 | -3.110 | 3.383 | -3.860 | 5.133 |
| 2 | 4.109 | -3.224 | 3.386 | -3.977 | 5.222 |
| 3 | 4.191 | -3.307 | 3.450 | -4.075 | 5.339 |
| 4 | 4.067 | -3.053 | 3.378 | -3.801 | 5.086 |

![thrust per revolution](thrust_per_rev.png)

![residuals](residuals.png)

Contours: `contours/` (pressure, velocity magnitude and velocity vectors at 90/180/270/360° of the last revolution) from `snap1-4`, made by `make_contours.py`. Case/data files are not in git: zipped as `WIND6_Cm4_cas_dat.zip` (part01-05, snap1-4 and the starting case; about 429 MB) in the team Google Drive folder: https://drive.google.com/drive/folders/122kH1_QCXV4WYXpoAfKWSpZTUkG0SF8_ . The originals are also kept on Jeet’s laptop in `E:\wind\WIND6_Cm4\`.

## Settling check and C+4 / C−4 comparison (Jeet, 29 Nov 2026)

**Status: computed. Settled on the axial value: thrust along t changed −0.7 % from revolution 11 to 12 (≤ 3 %).** Lateral force −4.8 % (−15.15 → −15.89 N, still growing slowly in magnitude); |F| +2.41 %. Restart files (`part05.cas.h5`/`.dat.h5`, `snap1-4`) are kept on E:\wind\WIND6_Cm4.

Per revolution, time-weighted, 2D × 0.25 m. Revolutions are counted by rotor angle as in post_cyclo.py, so the 11–12 means match `summary.json` (axial 13.624 N):

| Rev | Axial, along t (N) | Lateral, along n (N) | \|F\| (N) | Axial change |
|---|---|---|---|---|
| 8 | 12.425 | −13.019 | 17.996 | +10.1 % |
| 9 | 13.799 | −12.707 | 18.758 | +11.1 % |
| 10 | 13.541 | −14.806 | 20.057 | −1.9 % |
| 11 | 13.671 | −15.153 | 20.411 | +1.0 % |
| 12 | 13.578 | −15.889 | 20.903 | **−0.7 %** |

Earlier revolutions (axial N): 12.98, 11.71, 12.92, 12.25, 11.75, 11.01, 11.29 for revolutions 1–7.

**Against case 5 (C+4) and hover (WIND0_HOVER axial 15.676 N), revolutions 11–12:**

| Case | Axial (N) | vs hover | Lateral (N) | Resultant angle from t | Aero power (W, 2D) | vs hover |
|---|---|---|---|---|---|---|
| C+4 (case 5) | 33.470 | +113.5 % | +19.790 | +30.6° | 564.0 | +148.0 % |
| C−4 (case 6) | 13.624 | −13.1 % | −15.521 | −48.7° | 86.2 | −62.1 % |

Folders 5 and 6 differ only in the wind sign (inlet direction and initial velocity). The rotor turns one way only, so +n and −n crosswind are not mirror images. Akshat's verdict (29 Nov): **rotation-direction (advancing/retreating side) asymmetry; set-up clean.** The lateral force flips sign as expected. Pritesh's case 7 (O+45, +n crosswind part) is the next check: its thrust should rise.

Per blade (revolution 12, above): all four blades carry about 5.1–5.3 N (C−4), against 9.5–10.2 N for C+4. In the revolution mean the load is spread evenly over the blades in both cases. The crosswind side changes the load on every blade together, not on one blade.

Run checks: no NaN or divergence; pitch_check error 0.000000° on all 4500 steps; TE-to-pivot distance 0.05250 m (max deviation about 1e-7 m); outlet reversed flow 1 face (1.7 %) on 308 iterations, never more. The "translational and rotational mesh motion" warning is printed every step (harmless, Akshat).

Run: Jeet's laptop, Fluent 2026 R1 Student, 2D double precision, 4 processes; started automatically after case 5, 28 Nov 19:16 → 29 Nov 05:05 (about 6–10 s/step).


## Wake extent (wide velocity pictures, snap4 = 360° of the last revolution)

`contours/snap4_velocity_wide_domain.png` (whole domain, far boundary r = 2.2 m) and `contours/snap4_velocity_wide_2m.png`: the jet is much weaker than in C+4. It is about 10–15 m/s within about 1.5 m of the rotor and reaches the far boundary only weakly (below about 10 m/s, lower left). Recirculation cells sit on both sides of the jet. Outlet reversed flow stayed at 1 face (1.7 %).
