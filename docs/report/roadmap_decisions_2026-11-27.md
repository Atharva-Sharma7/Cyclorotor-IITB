# What we take from the "95-mark" roadmap, and who does it

27 Nov 2026. The roadmap (ChatGPT, written from the 25 Nov OpenFOAM report) is a sound review, but it is a programme for months, not for the 5 days left before the 2 Dec deadline. Its score table (70 → 95) is a guess: the official marking rules are not public. Below, each work package is either taken, handed to the person who has the tools, or dropped with the reason.

**Rule kept from the roadmap:** never narrow a factor, safety factor or mass boundary to make a number pass. Where something is not closed, the report says so and names the test that closes it.

## Done or doing now (Atharva's laptop, AutoCAD + Python)

| Roadmap item | What gets done | Report section |
|---|---|---|
| §14 CAD and drawing close-outs | CAD checklist v21.3. Done: Step 0, item 1 (gearmotor mount) and item 2 (cartridge). Next: items 3-12 and 16, then all nine sheets re-plotted from the one CAD, the BOM, and an AutoCAD clearance report | 9, 10 |
| §12-13 steering actuator and control | Module-level time simulation: governor loop, plus the turntable loop driven by the real 4P torque waveform from the 26 Nov load set (mean −0.304 N·m, peak −0.610 N·m with friction), with gearmotor torque-speed, saturation, backlash, encoder steps and friction. Outputs: 90° and 180° steps, a 360° sweep, holding current, and the mean-versus-peak torque case for the margin rule. Replaces the superseded 102 °/s slew | 6, 8 |
| §3 requirements envelope | One table: official versus internal targets, the mass after the CAD changes, and T/W at the low edge against air temperature (density only, labelled as such) | 1, 3 |

## Handed over (needs tools that are only on your laptops)

**OpenFOAM friend**
1. **Grid study at a fixed time step** (roadmap §5, V1). Re-run `og_medium` (446k) with the production run's fixed time step, so grid and time step are no longer mixed. Extend the production run to 20 revolutions to settle the power drift. About 1.5 days of compute with the PC package.
2. **CalculiX.** Approve the install on your laptop and run the decks already prepared there:
   - crank / pin / insert (`run_ccx.sh`);
   - the limit-speed confirmation;
   - the modal cross-check.

   These decks and their 208 MB of data exist only on your laptop. This closes most of the "not established" rows in Table 7.2, which is the biggest gap in the report. Include the crank boss and hub (checklist items 13-14) as variants.
3. Push everything (decks, results, `facts.py`, the report build) to GitHub, in a branch.

**Ansys friend**
1. Push the Fluent results, journals and the code-comparison docx, so the 0.7 % / 3.4 % agreement can be traced.
2. Run the Fluent design point on the final geometry, and add one finer Fluent mesh as an independent grid check (the Student licence allows it).

**Both:** agree on one report base. The conflict list is `docs/report/Stage2_two_reports_conflicts.md`.

## Dropped, with the reason

| Roadmap item | Why not now |
|---|---|
| §4 architecture trade (candidates B-F: chord, radius, blade count, waveform, new drive) | Changing the geometry 5 days before submission would invalidate every CFD, FEA and CAD result. The report keeps the existing Fluent design studies (offset, chord, blade count, pivot) as the trade evidence |
| §6 finite-span 3D CFD | 4-18 M cells; the Fluent Student licence stops at about 1 M, and no cluster is available. The 3D factor band stays an assumption, stated as one |
| §6 transition model and benchmark reproduction | No time to set up and verify a second turbulence model or an external rotor case properly |
| §8 fault, start-up and installation load cases (LC5-LC7) and forced response | Needs the full rotor dynamics model first; the 26 Nov modal re-run already shows the 10 % separation is not met, so the report states that with the tap test (BT-5b) as the gate |
| §11 proving the motor's continuous rating | No hardware and no published continuous rating. BT-11 stays the gate. The drive table is re-derived at the final mass and power |
| §15 procurement quotes and the full QA plan | Short text only; quotes are next-phase work |
| Renaming to v22.0 | The design stays CAD v21.3; a new name would add confusion, not evidence |

## Order of work to 1 Dec

1. CAD items 3-12 and 16, and the drawing set (Atharva's laptop).
2. Actuator and control simulation (Atharva's laptop, in parallel).
3. CFD grid study and CalculiX runs (OpenFOAM friend, start today: they take the longest).
4. Fluent push and final run (Ansys friend).
5. 30 Nov - 1 Dec: one report, rebuilt from the final numbers; every claim names its file.
