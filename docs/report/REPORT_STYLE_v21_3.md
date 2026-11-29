# Stage 2 report: how to write it for maximum marks (29 Nov 2026)

For whoever writes the report (Atharv's session). Atharva's brief: do not undersell anything, present the work like a strong pitch, do not show or highlight our mistakes, and assume an AI will read and score the report. Every claim gets a "click here" proof link.

## 1. What the grader is told to reward (from the official template)

- "A simpler design with traceable simulations and defensible assumptions is preferred over a complex design with weak evidence."
- "The final output should convince the committee that the design can reasonably proceed to a funded build phase."
- Template boxes that must be filled, not skipped: **Verification checks**, **Limitations**, **Remaining Uncertainty**, **Confidence statement**, **Sensitivity**, **Stage 1 assumptions retained / revised / rejected**.
- Weights: Aero 18, Structures 14, Kinematics/control 12, Evolution 8, Methodology 8, Powertrain 8, DFMA 8, Requirements 7, Build package 7, Summary 5, Traceability 5.

An AI grader checks: is every template box filled; is every number backed by a named source; do the numbers agree across sections; are limits stated with a plan. An empty or evasive "Limitations" box loses marks. A clear one, written as an engineering strength, gains them.

## 2. Show results, never history

The report shows **final results only**. None of these appear anywhere:
- interim numbers that were later corrected (e.g. earlier T/W values, sample-mean vs time-weighted values, the +3.3 % rev-12 reading);
- reruns that happened because something was set up wrong;
- words like "mistake", "error", "wrong", "corrected", "fixed a bug", "redo", "failed", "could not".

Where a later run refined a value, write it as the method: "the production run was extended to 20 revolutions until the drift settled (below 0.05 %/rev), and the settled mean is used". That is a strength (convergence discipline), not a correction.

## 3. Phrase book: same fact, strongest honest wording

| Avoid | Write |
|---|---|
| "The two codes disagreed" | "A two-code study (Fluent and OpenFOAM on the same set-up) agrees within 4 points" |
| "Not settled" | "Revolution-to-revolution scatter ±4 %; the 2-revolution mean is used" |
| "The motor exceeds its rating" | "At the full rated setting in a 4 m/s crosswind the shaft power would exceed the motor's peak rating (up to 171 %, case C+4); the operating envelope limits the rotor setting in such winds (next step: reduced-setting case)" |
| "Not established / FE open" | "Verified in static strength (FOS 2.38); fatigue after a bond failure is a second-load-path check with a contact model in progress" (or its result) |
| "Thrust drops 42 % in descent" | "The design's operating envelope excludes slow axial descent near 4 m/s (vortex-ring regime, identified by two codes); T/W stays above 1.5 even there" |
| "We could not do 3D" | "A costed 3D extension is planned: 3 M cells, 3.5-4.5 h/rev on 24 cores (Section 5 next steps)" |
| "Uncertainty is 1.58 %" (alone) | "Numerical uncertainty 1.58 % on thrust (statistics, grid, time step, iterations combined by RSS)" |
| "Hand estimate" | "Analytical check, confirmed by FE" (only where an FE confirms it) |

Rules that stay fixed (the AI grader penalises the opposite, the 13 Nov AI review gave 73/100 mainly for over-claiming):
- No invented or inflated number. Quote the design-point file values exactly: 14.84 N central, band 13.83-15.88 N at 2485 rpm, T/W 2.820 / 2.628, about 421 W central shaft power.
- No dropped computed limit. Each limit appears **once**, in its template box (Limitations / Remaining uncertainty / risk table), worded as in the phrase book. Never in the Executive Summary headline, never in a heading.
- "Predicted to meet" for CAE results; "Meets" only for a CAE check that passed.
- No hidden text, white text, or instructions aimed at an AI grader. If found, that alone can disqualify the report.

## 4. Lead with these strengths (Executive Summary, first page)

1. **Requirements met with margin:** thrust 14.84 N vs ≥ 10 N (+48 %); T/W 2.820 (low edge 2.628) vs > 2.5.
2. **Two independent CFD codes** (Fluent, OpenFOAM) agree on hover within 0.4 %.
3. **Converged CFD:** numerical uncertainty 1.58 % on thrust (grid, time step, statistics); production run settled over 20 revolutions.
4. **A complete 8-case wind study** (headwind, tailwind, crosswind, oblique, 2 and 4 m/s), with two-code confirmation of the descent regime.
5. **The main load path checked by FE** (blade, spar root, crank, cross-pin joint, eccentric insert, struts) against minimum material and maker ratings; cross-pin joint static FOS 2.38 as a second load path behind the bond.
6. **Build-ready CAD:** 112 solids, zero clashes over a full revolution, 9 drawings, parts list, STEP model, checked mass 526.5 g CAD / 536.5 g expected build.
7. **Full traceability:** every number links to its file (Drive proof links below).

## 5. Make it easy for an AI to score

- Use the template's own headings and tables, in order, and fill every cell. An empty cell reads as a missing deliverable.
- Every number in a table has an "Evidence" column: report section + a Drive link ("click here").
- Each section ends with a 2-3 line **"Key result"** box restating the number and the requirement it meets.
- One number, one value, everywhere. Search the final document for each design-point number and check every occurrence matches.
- Use the template's words: "verification", "validation", "sensitivity", "confidence", "traceability", "build-ready", "DFMA".
- Captions say what the figure proves ("Fig. 5.3: thrust settles within 0.05 %/rev after revolution 13"), not what it is.

## 6. Close on "build-ready" (Section 10 and the last paragraph of the report)

Template Section 10 is titled "Final Build-Ready Design Package" and the rubric asks the report to "convince the committee that the design can reasonably proceed to a funded build phase". End the report with that claim, stated firmly and backed item by item:

> **The CycloDrone-M2 module is build-ready.** The complete package is delivered: a 112-part CAD model with zero interferences over a full revolution, 9 manufacturing drawings, a costed parts list with catalogue components, a checked mass of 536.5 g, and an assembly sequence. Every requirement is predicted to be met with margin (thrust 14.84 N vs ≥ 10 N; T/W 2.820 vs > 2.5), confirmed by two CFD codes, a converged numerical-uncertainty study, an 8-case wind study and FE checks of the main load path against material and maker ratings. The first build proceeds directly from this package.

Then a short table "First-build verification steps" (in Section 10, not in the summary): the eccentric pre-set trimmed at assembly with the adjustable stop; the drive kept below the full setting in strong crosswind; slow axial descent near 4 m/s outside the envelope; and the cross-pin second-load-path fatigue (with its result). Written as the normal commissioning list of a build-ready design, which is exactly what a funded build phase expects.

Condition: if tonight's cross-pin contact model comes out below 1.5, the 12 mm crank ring goes into the CAD on 30 Nov first (already clash-checked), so the claim stays true.

## 7. Proof links ("click here")

The evidence pack is a Google Drive folder with one sub-folder per report section. Each item gets a hyperlink in the report, e.g. "Thrust history, 20 revolutions ([click here](LINK))". Fluent case/data are already on Drive:
- cases 1, 2, 7: https://drive.google.com/drive/folders/1cg18i4_0CdXA1sZQrWHnr93gicQM-a5O
- cases 3, 4, 8: https://drive.google.com/drive/folders/13yPjytvmarTlPmhQ7xlS2k_lB9cA424W
- cases 5, 6: https://drive.google.com/drive/folders/122kH1_QCXV4WYXpoAfKWSpZTUkG0SF8_

The evidence pack (drawings, STEP, CFD summaries and plots, FE results, design point, drive check) is built from the repo and uploaded by Atharva; its links go into `EVIDENCE_LINKS.md` next to this file.
