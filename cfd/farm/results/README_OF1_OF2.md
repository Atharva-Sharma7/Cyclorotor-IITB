# OF-1 / OF-2: near-axial 4 m/s wind at 2495 rpm (OpenFOAM 14, Atharva's laptop, 27-28 Nov 2026)

> **29 Nov: quote the time-weighted values in `post_OF1_OF2.txt` (c19eab0), not the numbers below.** The tables here are quick sample means from `revmeans.py`, which read about 1-2 % high with the adaptive time step. Final against og_2495: OF-2 14.96 N axial, -4.2 % thrust / +6.9 % power; OF-1 8.98 N, -42.4 % / -11.6 % (unsteady, range 7.4-11.5 N).

Packs (from `farm.sh pack`): `cyclo2d_og_2495_xw4p__...tar.gz` (OF-1, wind +4 m/s along +x) and
`cyclo2d_og_2495_xw4m__...tar.gz` (OF-2, wind -4 m/s along -x). Both ran 12 revolutions on 6 ranks with no errors
(one laptop restart at rev 9.76 / 9.25, continued from the last saved time). The wind is about 11.5 deg off the
thrust axis (near-axial, see 1d9a184), not crosswind.

Per-revolution means of `forces_total` (pressure + viscous), scaled from the 1 mm mesh depth to the 0.25 m span
(x 250), from `revmeans.py`. "Axial" is the component along the 11.47 deg thrust axis. 2D values, before the 3D factor.

| Rev | OF-1 axial (N) | OF-1 angle from +x | OF-2 axial (N) | OF-2 angle from +x |
|---|---|---|---|---|
| 7 | 7.5 | -3.1 | 14.5 | 15.8 |
| 8 | 9.8 | 0.4 | 14.5 | 16.3 |
| 9 | 11.8 | -6.3 | 14.8 | 17.6 |
| 10 | 10.8 | -0.8 | 15.0 | 16.9 |
| 11 | 9.3 | 21.0 | 15.0 | 18.7 |
| 12 | 8.5 | 42.0 | 15.2 | 18.9 |

- **OF-2 (xw4m)** is close to settled: revs 11-12 mean about 15.1 N, change rev 11 -> 12 about +1 %, direction 18-19 deg
  and still turning slowly.
- **OF-1 (xw4p)** is not settled: the wind opposes the rotor's own wake (descent-like), the axial force swings 7.5-11.8 N
  and the direction swung to 21 and 42 deg in the last two revolutions. Report it as unsteady (mean of revs 7-12 about
  9.6 N, range 7.5-11.8 N), not as one value.
- The comparison with the still-air OpenFOAM reference (og_2495 at the same settings) and the power are left to the
  post-processing with `tools/cfd/post_forces.py` (TEAM_STEPS step 3).
