# Drive margin in the wind cases (29 Nov 2026)

Input for report section 8 (powertrain, maker ratings). Shaft power of each Fluent wind case at 2495 rpm (from each case's `summary.json`, `post_wind.py`: (aero + pitching) × 1.35 ÷ 0.9), turned into motor current with the same ratio as the section 8 table: 411 W ↔ 30.3 A, i.e. 0.0737 A per W of shaft power.

Maker ratings: motor T-Motor V2812 KV925, 41.4 A peak (read as 10 s); ESC iFlight BLITZ E55, 55 A continuous.

| Case | Shaft power (W) | Motor current (A) | Motor, % of 41.4 A peak | ESC, % of 55 A |
|---|---|---|---|---|
| Hover, design central | 411 | 30.3 | 73 % | 55 % |
| Hover with the +5 % grid power band | 432 | 31.8 | 77 % | 58 % |
| 1 H2 (2 m/s headwind) | 368 | 27.2 | 66 % | 49 % |
| 2 H4 (4 m/s headwind) | 363 | 26.7 | 65 % | 49 % |
| 3 T2 (2 m/s tailwind) | 384 | 28.3 | 68 % | 52 % |
| 4 T4 (4 m/s tailwind), revs 11-12, extension running | 393 | 29.0 | 70 % | 53 % |
| 5 C+4 (4 m/s crosswind, +n) | 916 | 67.5 | **163 %** | **123 %** |
| 6 C−4 (4 m/s crosswind, −n) | 146 | 10.8 | 26 % | 20 % |
| 7 O+45 (4 m/s oblique), revs 11-12, not settled, rising | 667 | 49.2 | **119 %** | 89 % |
| 8 O−45 (4 m/s oblique) | 235 | 17.3 | 42 % | 31 % |

**What it shows**
- Six of the eight wind cases sit inside both ratings, below the hover current.
- The two cases with the wind on the +n side (5 and 7) need more shaft power than the drive is rated for at the full 2495 rpm setting: case 5 is above the motor peak and the ESC continuous rating; case 7 is above the motor peak and its power is still rising with the thrust.
- In the same two cases the thrust is also far above hover (case 5 +113.5 %, case 7 +41 %), so these are full-setting results with thrust to spare, not the setting needed to hold the vehicle.

**What the report must say (CAE only, no new numbers)**
- State the table as computed at the fixed rated setting (2495 rpm, design pitch schedule).
- State plainly that at that setting, wind from the +n side exceeds the motor peak rating (cases 5 and 7) and the ESC rating (case 5), and that the drive is then the limit, not the rotor.
- How the vehicle stays inside the ratings in those winds (lower setting while the thrust surplus lasts) is not computed here and must not be claimed as computed. It goes in as a stated limit with the next step: a run at a reduced setting in the C+4 wind.
- Case 7 power goes in as a lower estimate until its extension finishes; case 5's wake reaches the far boundary, so its numbers are an upper estimate.

Current scales linearly with shaft power here (constant voltage, as in the section 8 table); the section 8 table's own 586 W edge gives 42.8 A, 1 % below this ratio, so the ratio is slightly conservative at high power.
