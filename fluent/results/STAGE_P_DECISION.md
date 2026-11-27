# Stage P decision - pivot position (24-11-2026)

Run P_p33: pivot at 33 % chord, otherwise identical to A_e14 (4 blades, e = 14 mm, 70 mm chord, NACA 0015, 2480 rpm).
Stopped after part 4 of 5 (9.5 revolutions) by decision; part 5 not run (`parts\P_p33\SKIPPED`).

Comparison over the same window, revolutions 8-9 (time-weighted means, 2D, T/W with k_T 0.90 at 505.1 g):

| | P_p33 (33 %) | A_e14 (25 %) | change |
|---|--:|--:|--:|
| Thrust | 14.30 N | 15.24 N | -6.2 % |
| Aero power | 213.8 W | 217.5 W | -1.7 % |
| Pitching power | 26.9 W | 41.9 W | -36 % |
| Total power | 240.7 W | 259.4 W | -7.2 % |
| FM with pitching | 0.619 | 0.631 | -1.9 % |
| Peak linkage moment | 0.227 N m | 0.340 N m | -33 % |
| Thrust direction | 85.9 deg | 78.5 deg (rev 11-12) | |
| Cautious T/W | 2.60 | 2.77 | |

P_p33 thrust was lower than A_e14 in every revolution from 2 to 9 (by 0.4-1.1 N).
P_p33 was not fully settled (revolution-to-revolution change 1.9 %, blade spread 14 % vs 4 %), but the trend is consistent.

**Decision: keep the 25 % pivot.** The 33 % pivot gives less thrust and a lower FM; it needs more power for equal thrust.
Its only benefit is a one-third lower linkage moment - revisit only if the linkage or servo cannot carry 0.344 N m peak.
