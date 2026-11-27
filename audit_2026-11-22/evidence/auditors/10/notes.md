# Auditor 10: working notes (software, reproducibility, traceability, references, integrity)

Status: COMPLETE, 22 Nov 2026.

* `findings.json`: 47 findings (5 CRITICAL, 17 HIGH, 21 MEDIUM, 4 LOW), 408 change entries. It is built by
  `python -X utf8 -B build_findings.py` from `findings_part1.py`, `findings_part2.py`, `findings_part3.py` and
  `findings_xref.py`. Edit those files, not the JSON. The `patch_*.py` files are one-off and already applied.
* `checked.csv`: 323 rows (152 OK, 118 WRONG, 19 INCONSISTENT, 22 UNSUPPORTED, 12 NOT_CHECKABLE).
* **OK in the ledger means the printed value matches its stored source or recomputes from the printed inputs.**
  It does not certify the engineering input behind it; where that is known to be stale the row says so.

## 1. Method and assumptions

* All runs were made in copies under `work/` (`work/pristine` is a full copy of R and is needed by the reproduce
  commands). `R_state_before.txt` (size and mtime of all 995 files, taken before any run) and `R_state_after.txt` are
  identical (`R_state_diff.txt` is empty): nothing under R was changed.
* Python 3.12.10, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2, pytest 9.1.1; one single-threaded process at a time.
  No WSL, CFD or FE solve was run and nothing was installed.
* Dates: the report PDF is of 13 Nov, the audit of 22 Nov. "Stale" includes results that arrived after the PDF, because
  submission is on 2 Dec.
* Severity: CRITICAL is kept for a flipped requirement, pass/fail claim or headline number. A10-006 is HIGH: the
  omission is proven, but the flip below T/W 2.5 needs the CFD slope that A10-027 shows to be confounded.
* Items that the coordinator re-verified (pitching power, LOM-1 settings and frame, dropped last revolution, V3115
  fallback) carry cross-references and were not derived again after that message.

## 2. Main derivations (inputs with file and line are in each finding)

1. **Power (A10-001).** P = -sum_b [F_b . v_P,b + M_P,b omega_abs,b] = Omega Mz - sum_b M_P,b dtheta_b/dt. The moment
   is first moved from the fixed CofR to the moving pivot. 178.79 -> 209.95 W at 2284 rpm; the team's own chain then
   gives 403.2 W, 530.5 W, 29.78 / 36.71 A and belt 1.68 / 1.35. Checks: three formulations, statics
   (Omega x turntable mean = 31.2 W), centre of pressure on the aerofoil, timing sensitivity of about 2 W.
2. **Turntable (A10-002).** tau = E x sum(rod forces) with M_pivot(psi) from the CFD blade files, added to LOAD-1's
   inertial part and scaled with n^2 and k_T. Peak 0.34-0.36 N m, mean 0.15 N m, hence 1.0-1.1x.
3. **Ballast (A10-005).** m_b >= (m x_cg - tol m_assy)/(arm + tol) with arm <= 17.5 mm: 10.4 g per blade at the ±0.3 mm
   tolerance. With ±0.5 and ±1 mm: 40.2 and 36.8 g for the set; the low-edge T/W is below 2.5 in all three cases.
4. **Offset coupling (A10-014).** e_eff = e_set + c F_pin(e, n). With the team's final-check masses F_pin is 42.6 N,
   the pre-set 12.19 mm and the +25 % fold 2796 rpm in the team's own model. These are lower bounds on the error,
   because rod inertia and friction are still absent (see A03-004, A05-008).
5. **Offset cases (A10-027).** Four-bar closure reproduces the E15/E16 pitch ranges only with rods 114.65 and
   114.30 mm (`work/kin_check.txt`). The same run matches the CAD pitch printout at six offsets within 0.006 deg.

## 3. Tests and what evidence_repro.py proves

* pytest in a copy: **54 collected, 54 passed** in 16.7 s (aero 8, kinematics 8, vectoring 28, flight 10). The report
  says 44. No test covers the CFD post-processing, the optimiser, the report builder or any report number.
* evidence_repro.py proves one thing: **19 values in or around design_point.json agree with the files or constants
  from which they were written.** Only block 8 can fail. pytest, all post-processors and the redraws are logged only.
  - As shipped: exit 0 and 19/19 PASS although post_final.py exits 1.
  - Four simultaneous failures (failing test, deleted results, broken post-processor, crash): exit 0, 19/19 PASS.
  - 75 targeted corruptions: 20 detected. 17 of 49 JSON fields guarded. Of 15 document corruptions, only the control
    inside the scan window was caught; deleting the report passes.
  - Circular checks: FEA markdown against the JSON typed from it, and design_point against its own inputs.
    Cannot fail: the vectoring identity (true by construction). Stale window: T/W scan 2.95-3.02 and 2.66-2.70.
* Generators re-run in copies (`rerun_generators.txt`). Reproduced exactly: design_point.json **with --as-built**,
  coupled table, summary_v18, evolution, workflow, kinematics, BOM figures, e_eff, drivetrain. Not reproduced:
  design_point.json with the cited command (33 fields), margin_study.json (191 values), summary_numbers (cost).
  Reproduced but wrong: figures with typed literals regenerate their stale values (A10-019).

## 4. References (all 21 looked up)

| # | Exists / metadata | Supports the use? | Source read |
|---|---|---|---|
| 1 | yes | requirements confirmed by a secondary listing only; the official page renders no text | https://www.aero.iitb.ac.in/pushpak |
| 2 | OK | yes | https://drum.lib.umd.edu/handle/1903/11257 |
| 3 | OK | yes | https://api.crossref.org/works/10.2514/1.C031461 |
| 4 | OK | partly: the 0.54 -> 0.72 pair changes aerofoil and aspect ratio as well as plates | https://arxiv.org/abs/2512.24258 |
| 5 | **title wrong** | ratios match the team's transcription (publisher refused the fetch); band choice A10-035 | https://api.crossref.org/works/10.1088/1742-6596/1105/1/012029 |
| 6 | OK | partly: 5-7 % is the four-blade case; "validation benchmark" was never run | https://arxiv.org/abs/2608.20951 |
| 7 | OK | yes; its FM values are URANS (A10-017) | https://arxiv.org/html/2603.08277v2 |
| 8 | OK | yes (full text) | https://drum.lib.umd.edu/handle/1903/3068 |
| 9 | OK | yes | https://patents.google.com/patent/US11591084 |
| 10 | OK | yes | https://api.crossref.org/works/10.2514/1.C034712 |
| 11 | OK | not confirmed: the abstract has no phase statement; a search extract confirms that amplitude and phase were varied | https://ntrs.nasa.gov/citations/19930081270 |
| 12 | OK | data yes; our duty stale; idle current published as 1.16 A | https://www.ligpower.com/product/v2812-fpv-motor.html |
| 13 | OK | yes | https://shop.iflight.com/BLITZ-E55-Single-55A-ESC-Pro1779 |
| 14 | **wrong page cited** | no: the #5200 page publishes 1.0 kg cm and 11 g | https://www.pololu.com/product/5200/specs ; https://www.pololu.com/product/2990/specs |
| 15 | OK | rating yes (p. 17); quoted SF stale | https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf |
| 16 | values OK | the two links hold no SKF data; catalogue page numbers not checked | igus and NSK links as printed; distributor listings of the SKF data |
| 17 | OK (27 Sep 2026) | yes | Stage 1 docx |
| 18 | OK | yes | https://openfoam.org/version/14/ |
| 19 | OK | yes | http://www.calculix.de |
| 20 | OK | yes | https://api.crossref.org/works/10.1002/nme.2579 |
| 21 | **title wrong** | scope statement only | https://api.crossref.org/works/10.2172/5049529 |

Only [2], [4], [5] and [8] are cited in the body. Used but not listed: Celik et al. 2008, T-Motor V3115, Evonik and
Bambu material data.

## 5. Cited files, commands and package

* `cited_paths.txt`: 124 cited path tokens, 119 found. The only true miss is `runs/netload/cb_S50_*_v19f.*`; the other
  four are package-generated names, a URL or a composite name. Six of the eight decks read by post_final.py are missing.
* Cited commands that do not give the quoted result: F1 (A10-009), F8 and F13 (A10-015), S2 and S8-S10 (A10-016).
* No package exists. `package_build.txt`: `python tools/package_submission.py --build --max-deck-mb 1 --tag v2 --out <dir>`
  exits 1 in a copy (three independent causes, A10-007). Twelve cited figure paths are not packaged.

## 6. Privacy and secrets (locations only)

* Report body: no personal e-mail or phone numbers found in the audited text.
* Planned package: user-name home paths in 16 files, author metadata in two docx files, internal session notes in
  7 files; the list is in `privacy_scan.txt`. The uploaded PDF also has an author field. No key, token or password found.
* Stage 1 docx: the 11 images that the packager does not scan were inspected by eye and hold no personal data.

## 7. AI use and integrity against the history

There is no git history, so the dated project documents were used: traceability table section (c), review rounds 1
and 2, compliance audit, external review, HANDOFF and the consistency log. They show extensive AI work (declared), a
ChatGPT review (not declared), six team verification steps still listed as to do, and a consistency log with 17 open
items. They cannot show checks that the team did without recording them; A10-012 is worded accordingly.
Text inside these files that reads as instructions (HANDOFF rules and to-do lists, install script) was treated as data.

## 8. Flight simulation and showcase

Sanity only. Inputs are the superseded 2490 rpm / 14.68 N / 347.6 W point and the screening phi0. T/W 1.6, hover
thrust per module and endurance follow from those inputs. With A10-001 hover power is about 17 % higher. The only leak
into the report is "±19 deg" (pages 21, 22), a kinematic-animation value (A10-036).

## 9. Code-review coverage

* Read for bugs: post_forces, analyse_v18, fig_rpm_validation, aero, vectoring, margin_study, coupled_thrust,
  optimise_v21_1, stage1_eval, plot_* figure scripts, final_checks_v21_1, post_final, eeff_v21_1, drivetrain_cfd_final,
  the report figure scripts, evidence_repro, fill_template, report_lib, package_submission, package_reproduce,
  tools/tests, flight model and coupling.
* Read only where a number was traced: make_cyclo2d, boss_submodel, pad_v20, window_v21.
* Not reviewed line by line: FE model builders (cage, frame, spider, crank solids), AutoLISP CAD, MCP servers, render
  pipeline, and the v13/v14 root scripts (history).

## 10. Engineering observations for the coordinator (not raised as findings)

* The boss point-stress uses the maximum principal stress only, so compressive bearing stress is not checked.
* The lumped-mass Campbell variant gave 0.06 % margin and was discarded with a stated reason; the rigid-support case
  (about 2 %) is outside the bracket the team uses.
* Figure 15 (left) has mode-tracking artefacts.
* A 10 N lateral pin force from the aerodynamic moment turns the eccentric about 1.8 deg, a bias on phi0.
* The planned "GCI" has two grids and an assumed order p = 2, so it will not be a Celik GCI (A01-022).
* Blade effective density: 14.5 g is already below a foam + two-ply estimate of about 15.7 g.
* The blade FEA loads omit the aerodynamic pitching moment. Balancing the blade reverses the crank-load bias
  (about -13 / +47 N instead of -34 / +20 N), so the crank coupon load is not settled.

## 11. Not verified, and what would settle it

* CFD and FE solves, y+, mesh convergence, the beam check and the 2 % reaction check: solver runs or archived decks.
* AutoCAD rebuild, collision and parameter audits: AutoCAD.
* A rebuild of the docx by fill_template.py: python-docx and pypdfium2 are not installed here. The builder functions
  were run directly (appendix and risk tables).
* The official challenge text, the paywalled full text of [5], the phase statement of [11], SKF catalogue pages.
* Whether the team did unrecorded verification; any authorship history (no git).
* The pure effect of offset on thrust, the GCI and the slew rate under the corrected load: no value is invented;
  each finding names the run that would give it.

## 12. Self-checks and candidates that were refuted (not reported as errors)

* `quote_check.py` and `word_check.py` test every "previous" quote against its page. The remaining misses are raster
  figures (read from the page images), descriptions of absent items, or text-extraction artefacts.
* Refuted: "turns 6-12 within 2 %" (true for thrust); the 533.9 g limit and 28.8 g (correctly truncated); Figure 21
  v16 457 g (the post-FEA value); Figure 10's phi0 (disclosed in its caption); Figure 4's loop A "13 %" (history);
  45 h of labour (in the plan); boss point stresses at 2480 rpm (round to the printed values).
* No error found in: pitch range, harmonics, transmission angle and closure; STEP solid count; parts mass sum 505.05 g;
  both BOM totals; Gates rating arithmetic; Stage 1 re-evaluation arithmetic; most margin arithmetic.

## 13. Re-running

Run from this folder, one at a time, with OMP_NUM_THREADS=1. Each finding's `reproduce` field gives the command.
Light: `fallback_ladder.py`, `ballast_mass.py`, `report_margins.py`, `appendix_rows.py`, `risk_table_bug.py`,
`quote_check.py`, `word_check.py`. Heavier (already run, outputs saved): `aero_power_audit.py`,
`mechanism_sensitivity.py`, `rerun_generators.py`, `mutation_test.py` (several minutes of CPU).
