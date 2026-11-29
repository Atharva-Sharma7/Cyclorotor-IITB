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
| 4 T4 (4 m/s tailwind), revs 16-17 after the extension, still rising slowly | 515 | 38.0 | 92 % | 69 % |
| 5 C+4 (4 m/s crosswind, +n) | 916 | 67.5 | **163 %** | **123 %** |
| 6 C−4 (4 m/s crosswind, −n) | 146 | 10.8 | 26 % | 20 % |
| 7 O+45 (4 m/s oblique), revs 16-17 after the extension, settled (+2.66 %) | 701 | 51.7 | **125 %** | 94 % |
| 8 O−45 (4 m/s oblique) | 235 | 17.3 | 42 % | 31 % |

**Hover rows on the prod20 anchor.** The design point now uses the settled prod20 mean (2D power 215.16 W, +2.46 % on 210.0 W; `cad/v21_3/design_point_v21_3.json`). On that basis the hover central is about 421 W, 31.0 A (75 % of the motor peak, 56 % of the ESC), and the section 8 high-power edge about 600 W, 44.2 A (107 % of the motor peak, 80 % of the ESC). The wind rows are direct 2495 rpm Fluent results and do not change.

**Grid effect on power.** The production mesh reads about 5 % low on power against the medium mesh (`cfd/results/unum_v21_3.txt`, openfoam-fea-v21_3 c557f3a), and the 8.1 % power allowance in the band does not cover it. With +5 %: the high edge is about 630 W, 46.5 A (112 % of the motor peak, 84 % of the ESC); case 5 about 961 W, 70.9 A (171 % / 129 %); case 7 (revs 16-17, fluent-wind-pritesh ec40d8e) about 736 W, 54.2 A (131 % / 99 %). Case 4 (revs 16-17, fluent-wind-v21_3 0bbcc67) about 541 W, 39.9 A (96 % / 73 %): inside both ratings but close to the motor peak, and still rising. The other wind cases stay well inside both ratings.

**What it shows**
- Six of the eight wind cases sit inside both ratings. Five are below the hover current; case 4 (515 W) is above it and, with the grid effect, at 96 % of the motor peak.
- The two cases with the wind on the +n side (5 and 7) need more shaft power than the drive is rated for at the full 2495 rpm setting: case 5 is above the motor peak and the ESC continuous rating; case 7 is above the motor peak and, with the +5 % grid effect, at 99 % of the ESC rating.
- In the same two cases the thrust is also far above hover (case 5 +113.5 %, case 7 +50.9 %), so these are full-setting results with thrust to spare, not the setting needed to hold the vehicle.

**What the report must say (CAE only, no new numbers)**
- State the table as computed at the fixed rated setting (2495 rpm, design pitch schedule).
- State plainly that at that setting, wind from the +n side exceeds the motor peak rating (cases 5 and 7) and the ESC rating (case 5), and that the drive is then the limit, not the rotor.
- How the vehicle stays inside the ratings in those winds (lower setting while the thrust surplus lasts) is not computed here and must not be claimed as computed. It goes in as a stated limit with the next step: a run at a reduced setting in the C+4 wind.
- Case 5's wake reaches the far boundary, so its numbers are an upper estimate.

Current scales linearly with shaft power here (constant voltage, as in the section 8 table); the section 8 table's own 586 W edge gives 42.8 A, 1 % below this ratio, so the ratio is slightly conservative at high power.
