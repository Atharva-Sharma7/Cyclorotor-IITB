# Evidence links for the Stage 2 report (29 Nov 2026)

Use these as the "click here" proof links in the report's Evidence columns. Every link opens without sign-in (folder shared "Anyone with the link: Viewer", checked 29 Nov through the Drive connector).

**Evidence pack (whole folder):** https://drive.google.com/drive/folders/1Yf2KuEzN20y1UnuLH4Pfy44ckcNuJeG1
**Index of the pack:** [00_INDEX.pdf](https://drive.google.com/file/d/1p7RT8pE-uoJE_gSVSeZm4dCUbFaC6cJE/view)

**Project repository (all sources, CAD, CFD, FE, scripts):** https://github.com/Atharva-Sharma7/Cyclorotor-IITB
- Put it in the report in three places: the Executive Summary (one line, "Full project repository: click here"), Section 4 (methodology and workflow: "every model is generated from source in the repository"), and Section 11 (references, data traceability and design integrity, together with the Drive evidence pack).
- The repository's default branch is `stage2-submission` (the clean submission branch), so the plain URL above opens its homepage. Until the default branch is switched, use https://github.com/Atharva-Sharma7/Cyclorotor-IITB/tree/stage2-submission.
- The repository is private today. Before submission it must be made public, or the judges added as viewers, otherwise the link shows a 404.

## Design point (report Sections 1 and 3)
| Proof | Link |
|---|---|
| Thrust 14.84 N (band 13.83-15.88 N), T/W 2.797 / 2.607, expected build 540.9 g, with sources | [design_point_v21_3.json](https://drive.google.com/file/d/1FHcphVrw3ufCzlRLweIP-5z8lVQ7QLbI/view) |

## Aerodynamics and CFD (Section 5)
| Proof | Link |
|---|---|
| Production run, per-revolution thrust and power, settled over revolutions 13-20 | [revs_9_20.txt](https://drive.google.com/file/d/1GXq-rOHeXk4IYyI8PiKSoVawBovHiDx9/view) |
| Production run, full force history | [history_prod20.csv](https://drive.google.com/file/d/12u8poKksPPBXpJnqYaYfXSdC7-Vgk4v0/view) |
| OpenFOAM hover at 2495 rpm and the two OpenFOAM wind cases | [post_OF1_OF2.txt](https://drive.google.com/file/d/1AwKQAtoIi8kEXpwCablQFxARFLFhjuGK/view) |
| Fluent hover at 2495 rpm (two-code hover check) | [WIND0_HOVER_summary.json](https://drive.google.com/file/d/17peP3QvVQz5Oi-8VYT77wkFRie-Rm3Wt/view) |
| Two-code check of the descent-like wind (Fluent matched to OpenFOAM) | [COMPARISON.md](https://drive.google.com/file/d/1wl-5ISNyK2ogDOPWlacsAxgi0Bm8gK7l/view) |
| Wind study, all cases (summaries, thrust per revolution, contours) | [Fluent_wind folder](https://drive.google.com/drive/folders/1aBGfqbxo1dum3x6KYza4TOdTtso0ZJGc) |

| Wind case | Summary | Case folder (plots and contours) |
|---|---|---|
| 1 H2 (2 m/s headwind) | [summary](https://drive.google.com/file/d/1jRy7dTJuFeg47oEgRgYCXoStOrlBSbHX/view) | [case_1](https://drive.google.com/drive/folders/17tPnFaFeincVNtx_ylm_dgPffq_H68Ud) |
| 2 H4 (4 m/s headwind) | [summary](https://drive.google.com/file/d/1YTnERyYBmsvK0b67IUk4vOIHstYsfMXw/view) | [case_2](https://drive.google.com/drive/folders/1T-x5kk1WeOUM-cVh5bdd9hXKOV5CmGb2) |
| 3 T2 (2 m/s tailwind) | [summary](https://drive.google.com/file/d/10jynZ-MEtyQBVhfOHcYV0U8tDgtWKkIy/view) | [case_3](https://drive.google.com/drive/folders/1HsFaRnZU4v5_zoHWvlF3xt58mjUAjISx) |
| 4 T4 (4 m/s tailwind) | [summary](https://drive.google.com/file/d/1U6NfkfE5xRr58OkMTT_BMgONvS1sQrAf/view) | [case_4](https://drive.google.com/drive/folders/1dufDN2SOP3VhrcKCjzHCwMCxnkbhH6PX) |
| 4m (matched to OpenFOAM) | [summary](https://drive.google.com/file/d/1qKcptphkJKkD9l7AhA3iljoggziZ_lM3/view) | [case_4m](https://drive.google.com/drive/folders/1rTznyrgM5adbfAdnCqfIK7E6jmn9t15I) |
| 5 C+4 (4 m/s crosswind, +n) | [summary](https://drive.google.com/file/d/1EdKEcu1-MapRBBrOu6uR9Ak4LAId5V4H/view) | [case_5](https://drive.google.com/drive/folders/1Qc_Lv4JHN363jd8l_AwKb04YOdCQFlsm) |
| 6 C−4 (4 m/s crosswind, −n) | [summary](https://drive.google.com/file/d/1f9VnL40pRU-AAyyqyObWPSFIF0dAWJS1/view) | [case_6](https://drive.google.com/drive/folders/1Vb0lmU3Iur24fA0elgAjxnXFTpeTFYd_) |
| 7 O+45 (4 m/s oblique) | [summary](https://drive.google.com/file/d/1I7bdBqyC__j8x-r1XSlBwuBze8KOWIaM/view) | [case_7](https://drive.google.com/drive/folders/1L5iQNIKN9_Jz4Jx4OAcGulj_a4XUivYE) |
| 8 O−45 (4 m/s oblique) | [summary](https://drive.google.com/file/d/1h1hyWTw_iTAk1vtDipVLZlbmDrryX0_g/view) | [case_8](https://drive.google.com/drive/folders/1QvK1V4tymiE50_Rl_X_2r_tQM5oP3JgZ) |

## Structures (Section 7)
| Proof | Link |
|---|---|
| FE fatigue maps (Goodman) of the crank and the eccentric insert | [07_Structures_FE folder](https://drive.google.com/drive/folders/1rSeaQq3jjndIJVUwM2MWHxC0lXh1xX1F) |

## DFMA (Section 9)
| Proof | Link |
|---|---|
| Manufacturing and assembly plan (processes, fits, jigs, assembly sequence, balancing, commissioning, build plan) | [manufacturing_assembly_plan.md](https://drive.google.com/file/d/1eWjd68yWEGYT-Hvg5MAFw2rQAiqanq1X/view) |
| Bill of materials with suppliers, masses and costs | [BOM_CycloDrone-M2_v21_3.csv](https://drive.google.com/file/d/1aOO5NGGWocu-pYHqmLFCjt8jhdkPlctI/view) |

## Build package (Section 10)
| Proof | Link |
|---|---|
| STEP model, 112 solids | [cyclorotor_v21_3.stp](https://drive.google.com/file/d/1ZXGThdhlGR429PL1CoDh11q-f0fOnAeD/view) |
| Mass breakdown, 530.8 g CAD | [cyclorotor_v21_3_mass_breakdown.csv](https://drive.google.com/file/d/1LDFLpMZwW7J4TA8XVa5voG2Ytluv0Xhp/view) |
| Sheet 01: general arrangement | [01_general_arrangement.pdf](https://drive.google.com/file/d/1zu4575yfFJHR-Qjlp3r4w8FkgG6QKrXs/view) |
| Sheet 02: blade | [02_blade.pdf](https://drive.google.com/file/d/1vYkJ0A7wvSR8jgEsPcvvpK7Cz7yJeM3U/view) |
| Sheet 03: spider | [03_spider.pdf](https://drive.google.com/file/d/19sDBh77r19ogdhB0kUHoGfX13OLKSJuH/view) |
| Sheet 04: shaft | [04_shaft.pdf](https://drive.google.com/file/d/1FznqYxaHmxiZZfHTkhM4aSbTb2kTPiGc/view) |
| Sheet 05: crank and pitch rod (cross-pin) | [05_crank_rod.pdf](https://drive.google.com/file/d/1SxQK8GqROz7A8a_MPaexL9HR8ike-kJk/view) |
| Sheet 06: turntable and insert | [06_turntable_insert.pdf](https://drive.google.com/file/d/1YHAA8xEAxlOD49wGYiZ1jS2hOroNJBXy/view) |
| Sheet 07: side plate | [07_side_plate.pdf](https://drive.google.com/file/d/1P5XR1hDG2-fAK8KOsGmU1FyPt67Zm_Ri/view) |
| Sheet 08: bearing cartridge | [08_bearing_cartridge.pdf](https://drive.google.com/file/d/1NviSEmcnMyvF7kDDFqaMUyYludGRS-S2/view) |
| Sheet 09: parts list | [09_parts_list.pdf](https://drive.google.com/file/d/1pweKcISu-iQUE-IUjEBjpDPwp8jIgCN3/view) |

## Full Fluent case and data files (solver results, about 450 MB per case)
- cases 1, 2, 7: https://drive.google.com/drive/folders/1cg18i4_0CdXA1sZQrWHnr93gicQM-a5O
- cases 3, 4, 8: https://drive.google.com/drive/folders/13yPjytvmarTlPmhQ7xlS2k_lB9cA424W
- cases 5, 6: https://drive.google.com/drive/folders/122kH1_QCXV4WYXpoAfKWSpZTUkG0SF8_
