# CycloProp Stage 2: hand-over roadmap

**Team:** VAYU CRAFT, Team ID TM-68617291604, leader Atharva Rajesh Sharma
**Challenge:** IIT Bombay Techfest PUSHPAK Grand Challenge 2026, *CycloProp: Advanced UAV Propulsion*
**Stage 2 deadline:** 2 Dec 2026. **Finale:** 16–18 Dec 2026, IIT Bombay.
**Hand-over date:** 13 Nov 2026, about 13:00 IST. Written by the Claude coordinator session on Atharva's laptop.

This file is the starting point. Read it fully before changing anything.

---

## 1. Where we stand: about 95 % done

Stage 2 is **report-only**: the official Word template, filled with CAD, CFD, FEA and kinematics evidence. No hardware is built.

| Area | Status |
|---|---|
| Final design (CAD v21.1 rev 6) | **Frozen.** 505.1 g, 83 solids, 0 collisions |
| Design point (`docs/research/design_point.json`) | **Final.** 2480 ± 25 rpm |
| CFD production run (2D URANS, wall-resolved) | **Done.** 13.01 N / 178.8 W (2D) |
| FEA (all parts, as-built geometry) | **Final** (`docs/research/FEA_template_tables.md`) |
| BOM / cost / manufacturing plan | Needs a **last refresh** to rev 6 (§4, step 2) |
| Risk register / test plan / evidence matrix | Needs a **last refresh** to rev 6 (§4, step 3) |
| Report docx/PDF | Fixes staged; the **final rebuild has not been run** (§4, step 4) |
| CFD mesh-accuracy (GCI) and 1880 rpm runs | **Stopped at hand-over**; must be re-run (§4, step 1) |
| Submission package v2 | Not built yet (§4, step 5) |

### Final design: CycloDrone-M2, CAD v21.1 rev 6

| Item | Value |
|---|---|
| Rotor | 3 blades, NACA 0012, Ø150 class, four-bar pitch linkage, pitch +45.7° / −27.1° |
| Vectoring | 360° eccentric turntable, Pololu **#5200 380:1** gearmotor + DRV8838, 2.1× torque margin vs max-efficiency point |
| Shaft / bearings | 20 × 17.5 CFRP shaft, SKF 61804-2RS1, 70 mm span |
| Drive | T-Motor V2812 KV925, hubless threaded 16T → 88T (5.5 : 1), Gates 2MGT 12 mm 130T belt, BLITZ E55 ESC |
| Eccentric | static pre-set 12.42 mm (adjustable M3 set-screw stop); build trim e_eff 14.0–14.5 mm at 2480 rpm |
| Spar | 8 × 6.4 CFRP with Ø6.35 CF root plugs (z 4–24) |
| **Module mass** | **505.1 g** (includes motor, ESC, actuator and mounts; conservative) |
| **Rated speed** | **2480 ± 25 rpm** |
| **Thrust** | 14.55 N central, band 13.09–16.10 N |
| **T/W** | **2.937 central / 2.642 low edge** (official limit 2.5) |
| Shaft power | 343.4 W central |
| Motor current | ≈ 25.6 A central |
| Vibration margin | 10.2 % (soft supports) / 11.4 % (stiff), over 2455–2505 rpm |
| Spar FOS | 2.28 vs 150 MPa screen, 4.55 vs 300 MPa, fatigue 5.05 |
| Crank | arm ≥ 4.2; pin edge 1.63 (singular); the coupon test is the gate |
| Weight headroom | **≈ 3.3 g** to the 2.625 team floor (2.5 × 1.05). Don't add mass casually. |

**Official requirements:** thrust ≥ 10 N ✓; T/W > 2.5 ✓; cycloidal rotor with pitch variation ✓; vectoring shown ✓. See `docs/research/challenge_requirements.md` and `docs/report/compliance_audit_v21_1.md`.

---

## 2. Rules we work by (keep these)

1. **Never invent or inflate numbers.** The team signs an integrity declaration. Every number traces to a source file. Round in the conservative direction (thrust and margins down, mass and power up).
2. **Single source of truth:** `docs/research/design_point.json` for thrust, T/W, rpm and mass. Scripts read it; nobody types these values by hand. `evidence_repro.py` fails if a document disagrees.
3. **Confident but calibrated wording** (from the external review, 73/100):
   - "predicted to meet", not "Met";
   - "lower edge of the modelled band", not "conservative bound";
   - keep **verification** (mesh/time-step, numerics) separate from **validation** (vs measured data);
   - keep completed mitigations separate from planned tests: a fallback plan does not close a risk;
   - a margin improvement counts only after CAD → kinematics → FEA has closed the loop.
4. **Show strengths, no "we failed / couldn't"** wording, plain English, proof for every claim. No placeholders (TBD, V19, rev 3).
5. **No e-mail addresses or phone numbers** in the report or package.
6. **Margins:** stay ≥ 5 % away from every official limit. Targets: composite FOS ≥ 2, metal ≥ 1.5, vibration ≥ 10 %, motor current ≤ 80 % of rating, actuator ≥ 2×, fold speed ≥ 1.1× rated.
7. **AutoCAD:** drive it only through the AutoCAD MCP (AutoLISP). Never send keystrokes or GUI input. Only one Claude session uses AutoCAD at a time, each in its own document.
8. **Renders:** photo-real renders are optional. The report has labelled empty frames for them.

The Claude memory files with these rules are copied in `docs/handoff/claude_memory/`. Tell your Claude to read them, or copy them into its memory folder.

---

## 3. Where everything is

| What | Path |
|---|---|
| Official template (**never modify**) | `Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx` |
| Stage 1 report (contains a personal contact; the packager redacts it) | `Grand Challenge CycloProp … _TM-68617291604.docx` |
| **Report output** | `docs/report/Stage2_CycloProp_Report.docx` / `.pdf` (last full build 09:20 is **stale**) |
| Report builder | `docs/report/fill_template.py`, `report_lib.py`, `export_pdf_word.py`, `figures/make_report_figs.py` |
| Reviews | `docs/report/review_round1.md`, `review_round2.md`, `compliance_audit_v21_1.md` |
| Evidence matrix + checker | `docs/report/evidence_matrix.md`, `docs/report/evidence_repro.py` |
| Design point / margins | `docs/research/design_point.json`, `design_margin_study.md` §9 |
| CFD write-up | `docs/research/CFD_results_v18.md`, `CFD_template_tables.md`, figures in `docs/research/figures/cfd_v18/` |
| FEA write-up | `docs/research/FEA_template_tables.md`, figures in `docs/research/figures/fea_template/`, scripts in `tools/fea/` |
| Kinematics | `docs/research/kinematics_template_tables.md`, `tools/cyclo/` (54 tests in `tools/tests`) |
| Drivetrain | `docs/research/component_selection.md` §3c |
| BOM / cost / manufacturing | `docs/research/BOM_v21_1.csv`, `mass_ledger_*`, `manufacturing_assembly_plan.md`, `DFMA_template_tables.md` |
| Risk / test plan | `docs/research/risk_register.md`, `build_test_plan.md` |
| CAD source (AutoLISP) | `cyclorotor_v21_1.lsp`, `cyclorotor_v21_1_drawings.lsp`, `cyclorotor_v21_1_figures.lsp` |
| CAD outputs | `cad/cyclorotor_v21_1.{dwg,stp,SAT}`, `cad/cyclorotor_v21_1_mass_breakdown.csv`, `cad/drawings/CycloDrone-M2_RevV21.1/` (9 sheets) |
| Per-area hand-overs (detailed history) | `docs/research/handover/*.md`; `cad-v21-1.md` is the newest CAD one |
| Progress log | `docs/research/research_progress_log.md` |
| Packager | `tools/package_submission.py` (self-tests the zip it builds) |
| MCP servers | `autocad_mcp/server.py`, `openfoam_mcp/server.py`, config `.mcp.json` |
| Showcase drone (optional extra) | `cyclocopter_v21_1.lsp`, `docs/research/flight_simulation_report.md`, `render/` |

**Not in git (too large; regenerable):** `tools/fea/runs/` (except the evidence sets the checker needs), CFD case time directories, the WSL OpenFOAM run folders, and `Bills/` (personal). Ask Atharva for a OneDrive link if you need the raw FEA runs (≈ 6.8 GB).

---

## 4. Remaining work, in order

### Step 1: CFD accuracy runs (long; start first)
They were stopped at hand-over. Re-run them on your machine; they need WSL Ubuntu 24.04 + OpenFOAM Foundation v14 (install it from openfoam.org; `install_esi_openfoam.sh` installs the *ESI* version, which we did not use for these runs). The case setups are in `cfd/` (`og_prod`, `og_medium`, `og_1880`, `og_checks/dtcheck`, `og_checks/outer6`, each with `Allrun`, `case_meta.txt` and a chain script). Meshes are excluded from git; regenerate them with `tools/cfd/mesh_ogrid.py` / `make_cyclo2d.py` and `prep_case.sh`, and post-process with `tools/cfd/post_forces.py`:
1. **Medium-mesh GCI** (`og_medium`): 8 revolutions, endTime 0.2101576182 s, about 21 h on 8 cores. Compare revs 7–8 with the production run.
2. **1880 rpm point** (`og_1880`): 8 revolutions, endTime 0.2553191489 s, about 10 h. Report the revs 7–8 mean with **no** correction factor.
3. **Time-step check** (maxCo halved, 2 revs from a converged restart) and **outer-corrector check** (6 outer correctors): each a few hours. Setup in `cfd/og_checks/`.

Then fill `gci_percent` and the 1880 row in `CFD_results_v18.md` / `CFD_template_tables.md`, and re-run `python tools/cyclo/optimise_v21_1.py --final` so the GCI band replaces the ±5 % allowance in `design_point.json`. **The report is still valid without these:** the two cells read "verification runs in progress".

### Step 2: BOM refresh to rev 6
Read `cad/cyclorotor_v21_1_mass_breakdown.csv` (505.1 g, 83 solids, 12:14) and add:
- spar root plugs ×4 (Ø6.35 × 20 CF rod);
- DP490 or EA 9466 epoxy;
- Loctite 648;
- the M3 set screw + jam nut (already in).

Use listed prices with sources. The #5200 mass is an **estimate** (Pololu publishes none). Update the ledger, DFMA, manufacturing plan and `figures/bom`.

### Step 3: Risk / test plan / evidence refresh
- Use 2480 rpm and 505.1 g everywhere.
- R43 trim window: e_eff 14.0–14.5 mm, pre-set 12.42 mm.
- Add coupon tests: spar-plug bond and crank-pin press fit.
- Add a "weight growth during build" risk: 3.3 g headroom, weigh-in gate per part.
- Then run `python docs/report/evidence_repro.py`. Expect 16/17 PASS until the report is rebuilt.

### Step 4: Final report rebuild
- The report session already staged all fixes in a scratch build (54 pages): review round 2, the reviewer rules, the compliance-audit fixes, and the top-risk and test-plan tables in §10.
- Run `fill_template.py`, then `export_pdf_word.py` (Word export).
- Render every PDF page and check it visually.
- Search the text for stale strings: 2490, 501.6, 502.6, 2.986, 2.687, #5198, XL330, 6802, "9 mm" belt.
- `evidence_repro.py` must give 17/17.

**Status 13 Nov 12:53:** the final report is built (54 pages, evidence_repro 19/19). One wording fix is left for the next rebuild: pages 12 and 31 say the #5200 is a "drop-in for the #5198 modelled in the CAD", but the CAD now labels the #5200 itself. Change it to "same body as the #5198 used in earlier revisions".

### Step 5: Submission package v2
- Run `python tools/package_submission.py --build --max-deck-mb 1 --tag v2`.
- It extracts the zip into a clean folder, runs `reproduce.py` (pytest + evidence_repro) and records the result in the README. It refuses to finish on any failure. The expected size is about 100 MB.

### Step 5b: Online evidence link (Atharva's idea)
Put the self-tested **package v2** online, so judges can click through to every proof:
1. Upload **only the package v2 zip** (or its extracted folder) to a **Google Drive folder set to "Anyone with the link: Viewer"**, or to a separate **public** GitHub repo holding just the package contents. **Don't make this main repo public:** it contains the un-redacted Stage 1 report and internal history. The package is already scanned clean of e-mail/phone numbers.
2. Paste the URL into `docs/report/evidence_link.txt` (one line).
3. Re-run the report build. The builder inserts a clickable "Full evidence package" link on the summary page, at the top of Appendix C and in §11. If the file is empty, no link appears.
4. Rebuild package v2 so the zip carries the report with the link (the link points to a folder, so it stays valid). Re-upload, and open the link in a private browser window to check that it works without a login.
5. The report must still stand on its own: the link is extra evidence, not a replacement. Check the competition rules for any limit on external links.

### Step 6: Team-only items (people, not Claude)
- Fill the yellow **date** and **signature** fields in the docx and sign the declaration.
- Confirm the AI-use statement (`11_ai_use_statement.md` / the template table).
- Optional: e-mail the organisers to ask whether the ESC counts in module mass (we include it either way).
- Optional: add renders to the empty frames.
- **Submit before 2 Dec 2026.**

### After Stage 2 (finale prep)
- Bench tests in `build_test_plan.md`: BT-11 motor thermal (the continuous rating is unknown, and the motor ladder is the fallback), BT-5b/BT-6 eccentric trim, belt side-load, coupons.
- Viva prep: the external judge-style review and its 8 points are in `docs/report/external_review_2026-11-13.md`. Main topics:
  - the 3D-correction uncertainty;
  - LOM-1 vs CFD disagreement;
  - CFD oscillation source;
  - thin margins (vibration 10.2 %, weight 3.3 g).

---

## 5. Setting up on your laptop

1. **Clone:** `git clone https://github.com/Atharva-Sharma7/Cyclorotor-IITB.git` (private; Atharva adds you as a collaborator) into a local folder. OneDrive is not required.
2. **Python 3.13:** `pip install -r requirements.txt` (plus `python-docx`, `pymupdf`, `matplotlib`, `numpy`, `scipy`, `pytest` if missing). Test with `python -m pytest tools/tests -q` (54 pass).
3. **Windows tools:**
   - Microsoft Word: PDF export.
   - AutoCAD Mechanical 2027: only if you need CAD changes. The web installer was in the project root; get it from Autodesk.
4. **WSL Ubuntu 24.04:**
   - OpenFOAM Foundation v14 at `/opt/openfoam14`;
   - gmsh;
   - CalculiX `ccx` for FEA re-runs.
5. **MCP servers:** edit `.mcp.json` so the Python path and `server.py` paths match your machine (they currently point to `C:\Users\athar\…`), and set `OPENFOAM_WSL_DISTRO` to your distro name.
6. **Claude Code:** open the cloned folder in the Claude desktop app (Code tab). The sessions on Atharva's laptop don't transfer, so start fresh: paste this file's §2 rules and the step you're on. One session per area (CFD, report, BOM, risk) works well; keep a coordinator session that routes decisions.

## 6. Key decisions already made (don't re-open without a reason)

- **Rated speed 2480 ± 25 rpm.** 2490 was dropped when the spar plugs lowered the 2P/whirl margin to 9.8 %. A ±15 rpm governor was rejected as unverifiable without hardware.
- **Drive:** V2812 + 5.5 : 1 + 12 mm belt. The V3115 (+32–45 g) was rejected because it breaks the T/W floor; it stays as fallback rung 2.
- **Actuator #5200 380:1** over #5198, for the 2× margin on Pololu's max-efficiency point, not on the stall torque.
- **Adjustable eccentric stop + build trim** was chosen because a ±25 % compliance uncertainty could drop the low-edge T/W below the floor.
- **Shaft 20 × 17.5 at a 70 mm span.** It sits in the vibration window; the 61804 bearings fit it.
- The ESC is **counted** in the module mass (conservative).
