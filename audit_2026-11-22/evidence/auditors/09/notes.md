# Auditor 09: line-by-line audit of the uploaded Stage 2 report (54 pages)

## 1. Files
| file | content |
|---|---|
| findings.json | 74 findings, 454 changes. Extra keys: `see_also`, and per change `quote_source`, `previous_full_cell` |
| checked.csv | coverage ledger: 798 rows, all 54 pages. Each of the 2114 distinct page/number tokens in the text is named in a row of its page |
| claim_register.csv | 78 repeated quantities: every printed variant, every page, figure occurrences entered by hand |
| arithmetic.csv | 170 recomputations (119 OK) with the rounding rule and margin convention of each |
| work/media_map.json, work/media/ | the 40 embedded images and their source files; each was read at source resolution |

A ledger row is one claim, or a group of values in one cell with one verdict. "OK" means that the printed value reproduces.
It does not certify the model behind it.

## 2. Re-run (from this folder; light)
    python -I -B -X utf8 build_findings.py <S> [R]     # findings.json; fails loudly on a bad quote
    python -I -B -X utf8 build_checked.py <S>          # checked.csv + uncovered_tokens.txt (empty = complete)
    python -I -B -X utf8 ledger_consistency.py         # every finding/page pair is in the ledger
    python -I -B -X utf8 quote_cell_check.py <S> findings.json   # no quote stitched across table cells
    python -I -B -X utf8 recompute.py | register.py <S> | refs_check.py <S> <R> | template_check.py <S>
Physics checks made before the usage limit (they use copies in work/proj, nothing runs in R):
lom_check.py, cfd_check.py, kin_check.py, linkage_load_check.py, balance_check.py, stage1_check.py, motor_check.py.
Do not re-run these while the CFD job needs the CPU.

## 3. Quote rule
- `report_text`: contiguous on that page of report_full.txt (whitespace ignored).
- `report_text_pieces`: wrapped table cell. Verbatim pieces joined by " … " (the PDF text interleaves columns);
  the whole cell is in `previous_full_cell` and was confirmed contiguous in the docx cell text.
- `figure_image`: transcribed from the image; the location says "[text inside the figure image]".
- `new_text`: previous is null.
Self-test with a private copy of the coordinator's checker: 393 EXACT, 30 ADD, 28 figure text, and 3 other figure-text
items that also happen to match report words.

## 4. Margin conventions, as printed
A = value/limit - 1. B = 1 - value/limit. C = limit/value - 1. D = difference. E = plain ratio.

| table | row | convention | verdict |
|---|---|---|---|
| section 1 | thrust; T/W | A | OK except 30.9 for 30.8 |
| section 1 | mass 2.625; mass 2.5 | D | 508.4 / 3.3 instead of 508.5 / 3.4; second row OK |
| section 1 | motor current, two rows | B | high edge rounds up (5.1, not 5.2) |
| section 1 | throttle; ESC | C | mixed with B; B gives 4.0 and 7.2 / 18.4 |
| section 1 | belt | A | arithmetic OK |
| section 1 | actuator; bearings | E | ratios under a margin heading |
| section 1 | shaft; spar; skin; bosses; crank; pins; buckling | A | several FOS rounded up (A09-026) |
| section 1 | vibration | A applied to a percentage | +2.0 % is 0.2 percentage points |
| section 1 | limit speed | A | arithmetic OK |
| section 3 | thrust; T/W vs 2.75 and vs 2.5 | A | 30.9; 6.8 |
| section 3 | shortfall "3.9 % under" | B | rounds up to 4.0 |
The team's code (tools/cyclo/margin_study.py) defines A for minimum limits and B for maximum limits.

## 5. How corrections combine (for the merge)
1. CFD power: A01-001 / A02-001 / A06-001 (re-verified): 343.4 -> 403.2 W. Not derived again here.
2. Density A09-010: x 1.0208 on top of 1.
3. Rounding and convention findings (A09-027, 028, 060) describe arithmetic on the printed inputs. Apply them after 1-2.
4. Mass: A09-009 (+2.6 g) and A09-003 (>= 17.2 g) add. A09-002 and A09-068 are separate T/W cases, not additive to
   each other by default. A01-003 / A02-003 (k_T floor) act on thrust.
5. Actuator about 1x: A01-002 / A02-002 / A06-002. A09-013 covers the mass effect on pin force only. One linkage
   re-run must carry both effects.

## 6. Key derivations
- Blade sweep: r^2 = R^2 + l^2 + 2 R l sin|theta|, outermost at theta = -27.13 deg: D 283.7 (304 uses +45.7 wrongly).
- Four-bar: |P + a u(theta) - E| = L, clockwise, nose-out positive. Reproduces every printed pitch. At e = 0 theta is
  a constant +5.408 deg (A09-074).
- Balance ballast lower bound: first moment about the pivot / 17.5 mm. The blade-section CG of the project's model is
  used. A skin-dominated blade needs more.
- Crank with balanced blade: the FEA edge stresses are scaled with alternating and mean rod force (LIKELY; needs FE).
- Throttle: voltage drop implied by the maker's 100 % rows (LIKELY; needs bench data).

## 7. Template compliance
- All required tables and rows are present; contents page numbers 28/28 correct; rubric and philosophy unchanged.
- Not answered: which parts are marginal; deflection/stress cells in 7.2; bearing and battery mass in section 8;
  human verification of AI use. Unfilled: submission date, signature, declaration date.
- Vocabulary/units deviations: A09-066.

## 8. Not verified, and why
- FE runs, meshes' raw stresses for v19/v20 method rows (S1-S10): only the arithmetic on quoted values was checked.
- AutoCAD collision sweeps and parameter audits: need AutoCAD. The STEP solid count was checked (83; v20 73).
- Grid and time-step uncertainty of the CFD: no result exists.
- Paper contents: k_T/k_P tables, calibration measurements, "best profile", refs 3, 9, 10 and 13; SKF catalogue pages.
- Material datasheet values; labour hours; vehicle +-19 deg; 2-5 Hz speed-channel bandwidth.
- The uploaded PDF is taken as identical to the repository PDF on the coordinator's pixel comparison.
- Web pages read 22 Nov 2026: pololu.com/product/5200/specs, pololu.com/product-info-merged/5200,
  ligpower.com/product/v2812-fpv-motor.html. Titles/ids only from search: arXiv 2512.24258, 2603.08277, 2608.20951,
  NTRS 19930081270, sfu-kras record of ref 5, UNT scan of ref 21.

## 9. INCIDENT (22 Nov 2026 19:59:35 IST): one write outside this folder, by my mistake
- My private copy of S/tools/quote_check.py still held one hard-coded output path. Running it OVERWROTE
  S/verify/quote_check.csv (coordinator's derived file). It now holds 451 A09 rows from an intermediate state.
  The rows of the other auditors that it held before are gone. No backup was made.
- The copy was corrected and later runs write only to work/verify/ (modification time of the shared file checked).
- I did not write the shared file again. The coordinator regenerates it with:
  python -I <S>/tools/quote_check.py <S>
- No file under C:/CycloProp is newer than BRIEF.md (checked with find at the end).
