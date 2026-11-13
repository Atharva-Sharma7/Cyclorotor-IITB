"""Build the Stage 2 supplementary-files package (copy only, never move).

    python tools/package_submission.py            # dry run: manifest + raw and estimated zip size
    python tools/package_submission.py --list     # dry run with every file listed
    python tools/package_submission.py --build    # copy into submission/<NAME>/, write 00_README.md, zip it
    python tools/package_submission.py --cad-version 21   # package an older CAD version (default: newest, e.g. 21_1)

Layout follows docs/report/template_tables_traceability.md section (f). Sources are read only.
Excluded everywhere: *.bak, *.dwl, *.dwl2, __pycache__, *.pyc, animation frames (frame_NNNN.png),
meshes (*.msh, polyMesh/), CFD time and processor directories, FEA result files (*.frd and the other
CalculiX outputs). The CFD production run in WSL is never touched: only the Windows-side case
dictionaries under cfd/ are read.
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import shutil
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "VAYU_CRAFT_TM-68617291604_Stage2"
OUT = ROOT / "submission"
R = "docs/research"

EXCLUDE_NAMES = ["*.bak", "*.dwl", "*.dwl2", "*.pyc", "*.frd", "*.msh", "*.tmp", "~$*", "Thumbs.db", "desktop.ini"]
EXCLUDE_DIRS = {"__pycache__", "polyMesh", ".ipynb_checkpoints"}
FRAME_RE = re.compile(r"^frame_\d+\.png$", re.I)
TIME_DIR_RE = re.compile(r"^(processor\d+|\d+(\.\d+)?(e[-+]?\d+)?)$")  # CFD time / processor directories

# FEA result sets that docs/report/evidence_repro.py parses (block 4); shipped so the evidence re-run works from the package
EVID_TEMPLATE = ["blade", "crank", "ecc_insert", "ecc_asbuilt", "spider_lower", "spider_upper_L4", "frame_v18_design", "frame_struts_pad_design"]
EVID_NETLOAD = ["st_S50_F60_B130_k15000_2290_v19f", "st_S50_F35_B100_k15000_2290_v19f"]
# (destination folder, source base, glob patterns, report section). {V} = CAD version tag (--cad-version, default newest, e.g. "21_1").
RULES_T = [
    ("01_report", "docs/report", ["Stage2_CycloProp_Report.pdf", "Stage2_CycloProp_Report.docx",
                                  "evidence_matrix.md", "template_tables_traceability.md"], "Whole report"),
    ("01_report/history", "docs/report", ["Stage2_report.md"], "Earlier markdown draft of the report (superseded by the .docx/.pdf)"),
    ("01_report/stage1", ".", ["Grand Challenge CycloProp Advanced UAV Propulsion Challenge_TM-68617291604.docx"], "§1 Stage 1 report (traceability, template tables 7-8)"),
    ("01_report/scripts", "docs/report", ["evidence_repro.py"], "Appendix C evidence re-run (python docs/report/evidence_repro.py)"),
    ("01_report/scripts/figures", "docs/report/figures", ["make_report_figs.py"], "Report figures r1-r3"),
    ("02_cad", "cad", ["cyclorotor_v{V}.dwg", "cyclorotor_v{V}.stp", "cyclorotor_v{V}.SAT", "cyclorotor_v{V}_mass_breakdown.csv"],
     "§10 CAD model (item 1); §3 mass"),
    ("02_cad", ".", ["cyclorotor_v{V}.lsp", "cyclorotor_v{V}_drawings.lsp", "cyclorotor_v{V}_figures.lsp"], "§10 CAD model (parametric source)"),
    ("02_cad", R, ["cad_v{V}_report.md"], "§10 CAD model"),
    ("02_cad/history", R, ["cad_v15_report.md", "cad_v16_report.md", "cad_v17_report.md", "cad_v18_report.md", "cad_v19_report.md"],
     "§1.3 design evolution"),
    ("02_cad/history", R, ["cad_v20_report.md"], "§1.3 design evolution (v20)"),
    ("02_cad/history", "cad", ["cyclorotor_v19_mass_breakdown.csv", "cyclorotor_v20_mass_breakdown.csv", "cyclorotor_v19.stp", "cyclorotor_v20.stp"],
     "§1.3 design evolution (v19/v20 models and mass)"),
    ("02_cad/renders", f"{R}/figures", ["v{V}_*.png"], "§10 CAD model"),
    ("03_drawings", "{DRAWDIR}", ["{DRAWPAT}"], "§10 CAD model; §8 manufacturing"),
    ("04_aero", R, ["design_point.json", "design_margin_study.md"], "§2, §4 design point (thrust band, rated rpm, T/W basis)"),
    ("04_aero", R, ["CFD_methodology.md", "CFD_results_v16.md", "CFD_results_v18.md", "CFD_validation_plan.md",
                    "aerodynamic_findings.md", "CFD_template_tables.md"], "§2 aerodynamic analysis (item 3)"),
    ("04_aero/cases", "cfd", ["CASES"], "§2.1 CFD set-up"),
    ("04_aero/results", "cfd/results", ["**/*"], "§2.2-2.4 CFD force histories"),
    ("04_aero/scripts", "tools/cfd", ["*"], "§2.1 CFD generator and post-processing"),
    ("04_aero/plots", f"{R}/figures/cfd_v18", ["*"], "§2 plots"),
    ("05_structures", R, ["FEA_report_v16.md", "FEA_report_v19_netload.md", "FEA_template_tables.md"], "§6 structural analysis (item 4)"),
    ("05_structures/scripts", "tools/fea", ["*.py", "*.sh"], "§6.1 FEA method"),
    ("05_structures/decks", "tools/fea/runs", ["**/*.inp"], "§6 FEA input decks"),
    ("05_structures/evidence_runs/template", "tools/fea/runs/template", [f"{s}.{e}" for s in EVID_TEMPLATE for e in ("dat", "inp", "log")],
     "Appendix C: CalculiX results parsed by evidence_repro.py"),
    ("05_structures/evidence_runs/netload", "tools/fea/runs/netload", [f"{s}.{e}" for s in EVID_NETLOAD for e in ("dat", "inp", "log")],
     "Appendix C: CalculiX results parsed by evidence_repro.py"),
    ("05_structures/results", "tools/fea/runs", ["**/*.csv", "**/*.json"], "§6 parsed results"),
    ("05_structures/results", f"{R}/figures/fea_v19", ["*.csv"], "§6.5 net-load results"),
    ("05_structures/results", f"{R}/figures/fea_template", ["*.csv", "*.json"], "§6.2 template results"),
    ("05_structures/results", f"{R}/figures/comparison_charts", ["*.csv"], "§6.4 Campbell / composite checks"),
    ("05_structures/plots", f"{R}/figures/fea_v19", ["*.png"], "§6.5 plots"),
    ("05_structures/plots", f"{R}/figures/fea_template", ["*.png"], "§6.2 plots"),
    ("06_kinematics_control", R, ["kinematics_vectoring_report.md", "kinematics_template_tables.md"], "§5 kinematics and vectoring (item 2)"),
    ("06_kinematics_control/code/tools/cyclo", "tools/cyclo", ["*.py"], "§2.3 LOM-1 (aero.py); §3 mass (massmodel.py); §5 kinematics"),
    ("06_kinematics_control/code/tools", "tools", ["sweep_sizing.py"], "§2 sizing sweep"),
    ("06_kinematics_control/code/tools/tests", "tools/tests", ["*.py"], "§5.1 model verification (tests)"),
    ("06_kinematics_control/plots", f"{R}/figures/kinematics", ["*"], "§5 plots"),
    ("07_components", R, ["component_selection.md", "component_catalog.csv"], "§7 motor, actuator, bearing selection (item 5)"),
    ("07_components/handover", f"{R}/handover", ["drivetrain-select.md"], "§7 drive package (belt, motor, ESC checks)"),
    ("08_bom_manufacturing", R, ["BOM_v{V}.csv", "mass_ledger_v{V}.md", "manufacturing_assembly_plan.md", "DFMA_template_tables.md"],
     "§3 mass (item 6); §8 manufacturing (item 8); §9 BOM and cost (item 9)"),
    ("08_bom_manufacturing/history", R, ["BOM_v18.csv", "mass_ledger_v18.md", "BOM_v19.csv", "mass_ledger_v19.md", "BOM_v20.csv", "mass_ledger_v20.md"],
     "§3.3 mass history"),
    ("08_bom_manufacturing/plots", f"{R}/figures/bom", ["*.png", "*.svg", "*.py"], "§3-4, §9 charts"),
    ("09_risk_and_test", R, ["risk_register.md", "build_test_plan.md", "experimental_testing_plan.md"],
     "§11 risks (item 10); §12 build and test plan (item 11)"),
    ("09_risk_and_test/plots", f"{R}/figures/risk", ["*"], "§11 plots"),
    ("09_risk_and_test/plots", f"{R}/figures/testplan", ["*"], "§12 plots"),
    ("10_references", R, ["paper_library.bib", "paper_catalog.csv"], "References"),
    ("12_supporting_reports", R, ["design_recommendation.md", "mechanical_design_research.md", "equation_catalog.md",
                                  "challenge_requirements.md", "CYCLOROTOR_RESEARCH_MASTER.md", "research_scope_and_search_method.md",
                                  "unresolved_research_questions.md", "cyclocopter_showcase_report.md", "stage1_vs_stage2.md"],
     "Background research cited in §1 and throughout"),
    ("12_supporting_reports/figures/evolution", f"{R}/figures/evolution", ["evolution_numbers.json"], "§1.3 Stage 1 re-evaluation numbers"),
]
RULES = []
DRAWINGS = {"20": ("cad/drawings/CycloDrone-M2_RevV20", "*.pdf"), "21": ("cad/drawings/CycloDrone-M2_RevV21", "*.pdf"),
            "21_1": ("cad/drawings/CycloDrone-M2_RevV21.1", "*.pdf")}   # official sets only; v21.1 = rev 4 (final), 08:14
CADV = "21_1"
vnum = lambda t: float(str(t).replace("_", "."))


def set_version(v: str):
    global CADV
    CADV = v
    RULES.clear()
    # official drawing sets: v20 = only the CycloDrone-M2_RevV20 folder (root-level v20 PDFs are superseded)
    v = str(v)
    ddir, dpat = DRAWINGS.get(v, ("cad/drawings", "cyclorotor_v{V}_*.pdf"))
    for dest, base, pats, sec in RULES_T:
        base = base.replace("{DRAWDIR}", ddir)
        RULES.append((dest, base, [p.replace("{DRAWPAT}", dpat).replace("{V}", v) for p in pats], sec))


DECKS_OUT, SKIPPED, DECK_LIMIT = [], [], 0.0
DECK_GEN = [("boss_upper/", "boss_submodel.py"), ("boss/", "boss_submodel.py"), ("plates/pad", "pad_v20.py"), ("plates/plate", "plate_solid.py"),
            ("template/", "template_fea.py"), ("netload/", "cage_netload.py"), ("frameopt/", "frame_opt.py"),
            ("crank_solid.inp", "crank_solid.py"), ("spider_solid.inp", "spider_solid.py")]


def deck_generator(dst: Path) -> str:
    rel = "/".join(dst.parts[2:])
    for key, script in DECK_GEN:
        if rel.startswith(key):
            assert (ROOT / "tools/fea" / script).exists(), script
            return script
    # unknown folder or deck: the script that names it (e.g. final_v21_1/ -> final_checks_v21_1.py)
    key = dst.parts[2] if len(dst.parts) > 3 else Path(rel).stem
    hits = sorted(p.name for p in (ROOT / "tools/fea").glob("*.py") if key in p.read_text(encoding="utf-8", errors="ignore"))
    if hits:
        return hits[0]
    raise SystemExit(f"no generator known for deck {rel}; add it to DECK_GEN")


CASE_FILES = ["Allrun", "case_meta.txt", "*.sh", "*.py"]
CASE_DIRS = {"system", "constant", "0", "0.orig"}


def excluded(p: Path) -> bool:
    if any(part in EXCLUDE_DIRS for part in p.parts):
        return True
    n = p.name
    return FRAME_RE.match(n) is not None or any(fnmatch.fnmatch(n, pat) for pat in EXCLUDE_NAMES)


def cfd_case_files(base: Path):
    """Case set-ups only: system/, constant/ (no polyMesh), 0/, plus run scripts. No meshes, no time dirs."""
    for case in sorted(d for d in base.iterdir() if d.is_dir() and d.name != "results"):
        for f in sorted(case.iterdir()):
            if f.is_file() and any(fnmatch.fnmatch(f.name, pat) for pat in CASE_FILES):
                yield f, Path(case.name) / f.name
            elif f.is_dir() and f.name in CASE_DIRS:
                for g in sorted(f.rglob("*")):
                    if g.is_file() and not any(TIME_DIR_RE.match(x) and x != "0" for x in g.relative_to(case).parts[:-1]):
                        yield g, g.relative_to(base)


def collect():
    items, missing = [], []
    for dest, base, pats, section in RULES:
        b = ROOT / base
        if pats == ["CASES"]:
            found = list(cfd_case_files(b))
        else:
            found = []
            for pat in pats:
                hits = sorted(b.glob(pat)) if b.exists() else []
                hits = [h for h in hits if h.is_file()]
                if not hits and "*" not in pat:
                    missing.append(f"{base}/{pat}")
                elif not hits and "**" not in pat and pat != "*":
                    missing.append(f"{base}/{pat} (no match)")
                for h in hits:
                    rel = h.relative_to(b) if "**" in pat else Path(h.name)
                    found.append((h, rel))
        for src, rel in found:
            if excluded(src.relative_to(ROOT)):
                continue
            items.append((src, Path(dest) / rel, section))
    seen, uniq = set(), []
    for it in items:
        if it[1] not in seen:
            seen.add(it[1]); uniq.append(it)
    return uniq, missing


def est_zip(path: Path) -> int:
    data = path.read_bytes()
    return len(zlib.compress(data, 6)) + 100 + 2 * len(str(path.name))  # + local/central headers


def mb(n): return f"{n / 1e6:,.1f} MB"


FINAL_REF = ("The final design is **CAD v21.1**: 501.6 g, rated 2490 rpm, thrust 14.68 N central / 13.21 N low edge, T/W 2.98 / 2.685. "
             "Final values: `02_cad/cad_v21_1_report.md`, `04_aero/design_point.json`, `08_bom_manufacturing/BOM_v21_1.csv`, "
             "`08_bom_manufacturing/mass_ledger_v21_1.md` and the report in `01_report/`.")
# document status in the package, by package path. Anything under a history/ folder is SUPERSEDED.
STATUS = {
    "FINAL": ["02_cad/cad_v{V}_report.md", "04_aero/design_point.json", "08_bom_manufacturing/BOM_v{V}.csv",
              "08_bom_manufacturing/mass_ledger_v{V}.md", "08_bom_manufacturing/DFMA_template_tables.md",
              "08_bom_manufacturing/manufacturing_assembly_plan.md", "01_report/Stage2_CycloProp_Report.pdf",
              "01_report/Stage2_CycloProp_Report.docx", "11_ai_use_statement.md"],
    "MIXED": ["01_report/evidence_matrix.md", "04_aero/design_margin_study.md", "05_structures/FEA_template_tables.md",
              "07_components/component_selection.md", "07_components/handover/drivetrain-select.md",
              "09_risk_and_test/risk_register.md", "09_risk_and_test/build_test_plan.md"],
}
BANNER = {
    "SUPERSEDED": "> **SUPERSEDED: history only.** This file describes an earlier design or an earlier draft. It is kept to show how the design evolved; do not take values from it. ",
    "EARLIER": "> **Earlier design stage.** Written before the final design point. Its method and results stand for the configuration it states (mostly CAD v16–v20, rated 2290–2400 rpm, 12 N reference); where its numbers differ from the final design, the v21.1 files govern. ",
    "MIXED": "> **Contains design history.** Entries for CAD v21.1 / 2490 rpm are final; entries for earlier versions (v18–v21, 2290–2400 rpm, 12 N reference) are kept as history. ",
}


def doc_status(dst: Path) -> str:
    d = dst.as_posix()
    if "/history/" in d:
        return "SUPERSEDED"
    for k in ("FINAL", "MIXED"):
        if d in [p.replace("{V}", str(CADV)) for p in STATUS[k]]:
            return k
    return "EARLIER"


def document_status_section(items) -> list:
    rows = {"FINAL": [], "MIXED": [], "EARLIER": [], "SUPERSEDED": []}
    skip_dirs = {"results", "cases", "plots", "decks", "evidence_runs", "scripts", "code", "renders"}
    for _, dst, _ in items:
        ext = dst.suffix.lower()
        if ext not in (".md", ".pdf", ".docx", ".csv", ".json") or skip_dirs & set(dst.parts[1:-1]) or dst.parts[0] == "03_drawings":
            continue
        if ext == ".json" and dst.name != "design_point.json":
            continue
        if ext == ".csv" and not dst.name.startswith("BOM_"):
            continue
        rows[doc_status(dst)].append(dst.as_posix())
    rows["FINAL"].append("11_ai_use_statement.md")
    out = ["## Document status", "", FINAL_REF, "",
           "Text documents that are not final carry a banner on their first line saying so.", "",
           "| Status | Meaning | Documents |", "|---|---|---|"]
    meaning = {"FINAL": "the final v21.1 design", "MIXED": "final v21.1 entries plus earlier entries kept as history",
               "EARLIER": "method and results for an earlier configuration; background", "SUPERSEDED": "history only (`history/` folders)"}
    for k in ("FINAL", "MIXED", "EARLIER", "SUPERSEDED"):
        out.append(f"| **{k}** | {meaning[k]} | " + ", ".join(f"`{x}`" for x in sorted(set(rows[k]))) + " |")
    return out + [""]


def readme(items, missing) -> str:
    lines = [f"# {NAME}: supplementary files", "",
             f"Team VAYU CRAFT (TM-68617291604), IIIT Nagpur. CycloProp vectored cyclorotor module, CAD v{str(CADV).replace('_', '.')}.",
             "Generated by `tools/package_submission.py` (copies of the working files; nothing was moved).", "",
             "## How to reproduce", "",
             "Python 3.11+ with numpy, matplotlib and pytest (`pip install numpy matplotlib pytest`). From this folder:", "",
             "```", "python reproduce.py", "```", "",
             "This copies every packaged file to its project path under `./_project` (the map is `path_map.csv`), then runs, with `./_project` as the working directory:", "",
             "1. `python -m pytest tools/tests -q`: the 44 model-verification tests (kinematics, LOM-1, vectoring).",
             "2. `python docs/report/evidence_repro.py`: the report's Appendix C re-run (tests, kinematics, LOM-1, CFD post-processing, FEA result parsing, figures, Stage 1 re-evaluation, mass, cost, bearing, motor and actuator checks); about 1 minute. Its log goes to a temporary folder printed at the end.", "",
             "Any other script runs the same way: `python reproduce.py --setup`, then `cd _project` and use the command the report gives (for example `python tools/cyclo/stage1_eval.py`). "
             "CFD cases need OpenFOAM (each case's `Allrun`; meshes are regenerated by `tools/cfd/make_cyclo2d.py` / `mesh_ogrid.py`). FEA decks need CalculiX `ccx` (`tools/fea/ccx.sh`).", "",
             "Excluded on purpose: meshes, CFD time directories, CalculiX result files (.frd, and .dat except the evidence sets in `05_structures/evidence_runs/`), editor backups, animation frames. "
             "AI-use statement: `11_ai_use_statement.md` (from `01_report/template_tables_traceability.md` table (c)).", ""]
    lines += document_status_section(items)
    folders = {}
    for src, dst, sec in items:
        folders.setdefault(dst.parts[0], []).append((src, dst, sec))
    for folder in sorted(folders):
        rows = folders[folder]
        lines += [f"## {folder}", "", "| File | Source in the project | Report section |", "|---|---|---|"]
        if len(rows) > 40:  # collapse large groups by sub-folder
            groups = {}
            for src, dst, sec in rows:
                key = str(dst.parent).replace("\\", "/")
                g = groups.setdefault((key, sec), [0, 0, str(src.relative_to(ROOT).parent).replace("\\", "/")])
                g[0] += 1; g[1] += src.stat().st_size
            for (key, sec), (n, sz, s) in sorted(groups.items()):
                lines.append(f"| `{key}/` ({n} files, {mb(sz)}) | `{s}/` | {sec} |")
        else:
            for src, dst, sec in rows:
                lines.append(f"| `{str(dst).replace(chr(92), '/')}` | `{str(src.relative_to(ROOT)).replace(chr(92), '/')}` | {sec} |")
        lines.append("")
    if missing:
        lines += ["## Not yet available at packaging time", ""] + [f"- `{m}`" for m in missing] + [""]
    if DECKS_OUT:
        lines += ["## FEA input decks left out for size", "",
                  f"{len(DECKS_OUT)} CalculiX decks larger than {DECK_LIMIT:g} MB ({sum(s.stat().st_size for s, _ in DECKS_OUT) / 1e6:.0f} MB) are not in this package. "
                  "Each one is written again by the script named next to it. All scripts are in `05_structures/scripts/`; run them from the project root, "
                  "then solve with CalculiX `ccx` (see `05_structures/scripts/ccx.sh`).", "",
                  "| Deck (package path it would have) | Size | Regenerated by |", "|---|---|---|"]
        for src, dst in DECKS_OUT:
            lines.append(f"| `{str(dst).replace(chr(92), '/')}` | {mb(src.stat().st_size)} | `05_structures/scripts/{deck_generator(dst)}` |")
        lines.append("")
    if SKIPPED:
        lines += ["## Files that could not be read at packaging time", ""] + [f"- `{x}`" for x in SKIPPED] + [""]
    return "\n".join(lines)


def main():
    try:
        sys.stdout.reconfigure(errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true", help="copy files, write the README and zip (default: dry run)")
    ap.add_argument("--list", action="store_true", help="list every file in the dry run")
    ap.add_argument("--force", action="store_true", help="replace an existing package folder/zip")
    ap.add_argument("--cad-version", type=str, default=None, help="CAD version tag to package, e.g. 21 or 21_1 (default: newest cad/cyclorotor_v*_mass_breakdown.csv)")
    ap.add_argument("--max-deck-mb", type=float, default=None, help="skip FEA .inp decks larger than this (they are regenerated by the packaged scripts)")
    ap.add_argument("--tag", default="", help="version suffix for the package name, e.g. v1 -> <NAME>_v1.zip")
    ap.add_argument("--out", default=None, help="output folder (default: submission/); use a scratch folder for test builds")
    ap.add_argument("--no-selftest", action="store_true", help="skip the clean-extract self-test after --build")
    a = ap.parse_args()
    global NAME, DECK_LIMIT, OUT
    if a.out:
        OUT = Path(a.out).resolve()
    if a.tag:
        NAME = f"{NAME}_{a.tag}"
    if a.cad_version is None:
        a.cad_version = max((m.group(1) for m in (re.match(r"cyclorotor_v(\d+(?:_\d+)?)_mass_breakdown\.csv$", f.name) for f in (ROOT / "cad").iterdir()) if m), key=vnum)
    set_version(a.cad_version)
    items, missing = collect()
    if a.max_deck_mb:
        big = [it for it in items if it[1].parts[:2] == ("05_structures", "decks") and it[0].stat().st_size > a.max_deck_mb * 1e6]
        items = [it for it in items if it not in big]
        DECK_LIMIT = a.max_deck_mb
        DECKS_OUT.extend((b[0], b[1]) for b in big)
        for b in big:
            deck_generator(b[1])   # fail early if a deck has no known generator
        if big:
            print(f"left out: {len(big)} FEA decks > {a.max_deck_mb:g} MB ({sum(b[0].stat().st_size for b in big)/1e6:.0f} MB), listed in the README with their generators")
    raw = sum(s.stat().st_size for s, _, _ in items)
    by = {}
    for s, d, _ in items:
        k = "/".join(d.parts[:2]) if len(d.parts) > 2 else d.parts[0]
        by.setdefault(k, [0, 0]); by[k][0] += 1; by[k][1] += s.stat().st_size
    print(f"{NAME}  ({'BUILD' if a.build else 'DRY RUN'}, CAD v{a.cad_version.replace('_', '.')})")
    print(f"{'folder':45s} {'files':>6s} {'raw':>11s}")
    for k in sorted(by):
        print(f"{k:45s} {by[k][0]:6d} {mb(by[k][1]):>11s}")
    if a.list:
        for s, d, _ in items:
            print(f"  {str(d):90s} <- {s.relative_to(ROOT)}  ({s.stat().st_size:,} B)")
    if missing:
        print("missing (listed in README as pending):", ", ".join(missing))
    if not a.build:
        z = sum(est_zip(s) for s, _, _ in items)
        print(f"TOTAL {len(items)} files, raw {mb(raw)}, estimated zip {mb(z)} (deflate level 6)")
        print("Dry run only: nothing copied. Use --build to create", OUT / NAME)
        return
    target, zpath = OUT / NAME, OUT / f"{NAME}.zip"
    if (target.exists() or zpath.exists()) and not a.force:
        sys.exit(f"{target} or its zip exists; use --force to replace")
    if target.exists():
        assert target.resolve().is_relative_to(OUT.resolve()); shutil.rmtree(target)
    copied = []
    for s, d, sec in items:
        (target / d).parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.copy2(s, target / d)
            copied.append((s, d, sec))
        except OSError as e:   # e.g. a PDF locked by Acrobat
            SKIPPED.append(f"{s.relative_to(ROOT)} ({e.__class__.__name__}: {e.strerror or e})")
    items = copied
    # 11_ai_use_statement.md: extracted verbatim from template_tables_traceability.md section (c), as the report's layout (f) states
    tt = (ROOT / "docs/report/template_tables_traceability.md").read_text(encoding="utf-8")
    i0 = tt.index("## (c) Digital / AI / CAE Tools Used"); i1 = tt.index("\n## (d)", i0)
    (target / "11_ai_use_statement.md").write_text(
        "# AI use statement\n\nExtracted from `01_report/template_tables_traceability.md` section (c) (template table 27) at packaging time.\n\n"
        + tt[i0:i1].strip() + "\n", encoding="utf-8")
    # no e-mail addresses or phone numbers in packaged text files (copies only; sources untouched)
    email = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
    phone = re.compile(r"(?<![\w.+-])(?:\+91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?![\w.])")
    redacted = []
    for f in target.rglob("*"):
        if f.is_file() and f.suffix.lower() in {".md", ".csv", ".json", ".py", ".sh", ".txt", ".lsp", ".bib", ".html"}:
            t = f.read_text(encoding="utf-8", errors="surrogateescape")
            t2 = phone.sub("[phone removed]", email.sub("[e-mail removed]", t))
            if t2 != t:
                f.write_text(t2, encoding="utf-8", errors="surrogateescape"); redacted.append(str(f.relative_to(target)))
    for f in target.rglob("*.docx"):   # same rule inside Word files (XML parts and mailto/tel links)
        src_z = zipfile.ZipFile(f); parts = {n: src_z.read(n) for n in src_z.namelist()}; infos = src_z.infolist(); src_z.close()
        changed = False
        for n, data in parts.items():
            if n.endswith((".xml", ".rels")):
                t = data.decode("utf-8")
                t2 = re.sub(r"(mailto:|tel:)[^\"<\s]*", r"\1removed", t)
                t2 = phone.sub("[phone removed]", email.sub("[e-mail removed]", t2))
                if t2 != t:
                    parts[n] = t2.encode("utf-8"); changed = True
        if changed:
            tmp = f.with_suffix(".tmp")
            with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
                for info in infos:
                    zo.writestr(info, parts[info.filename])
            tmp.replace(f); redacted.append(str(f.relative_to(target)))
    if redacted:
        print("redacted e-mail/phone in:", *redacted)
    # status banners on non-final markdown copies (sources untouched)
    nb = {}
    for s, d, _ in items:
        st = doc_status(d)
        if d.suffix.lower() == ".md" and st in BANNER:
            f = target / d
            f.write_text(BANNER[st] + FINAL_REF + "\n\n" + f.read_text(encoding="utf-8", errors="surrogateescape"), encoding="utf-8", errors="surrogateescape")
            nb[st] = nb.get(st, 0) + 1
    print("status banners:", nb)
    # path map + reproduce.py so the project scripts run from the extracted package
    with open(target / "path_map.csv", "w", newline="", encoding="utf-8") as fh:
        fh.write("package_path,project_path\n")
        for s, d, _ in items:
            fh.write(f"\"{d.as_posix()}\",\"{s.relative_to(ROOT).as_posix()}\"\n")
    shutil.copy2(ROOT / "tools" / "package_reproduce.py", target / "reproduce.py")
    raw = sum(s.stat().st_size for s, _, _ in items)
    if SKIPPED:
        print("SKIPPED (could not read):", *SKIPPED, sep="\n  ")
    (target / "00_README.md").write_text(readme(items, missing), encoding="utf-8")
    if zpath.exists():
        zpath.unlink()
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in sorted(target.rglob("*")):
            if f.is_file():
                zf.write(f, Path(NAME) / f.relative_to(target))
    with zipfile.ZipFile(zpath) as zf:
        nfiles = sum(1 for i in zf.infolist() if not i.is_dir())
    print(f"TOTAL {nfiles} files in the zip, raw {mb(raw)}; zip {zpath} = {mb(zpath.stat().st_size)}")
    if not a.no_selftest:
        selftest(zpath, target)


def _digest(zpath: Path) -> str:
    """sha256 over every member except 00_README.md (name + bytes), so the README note can be added without changing the tested content."""
    import hashlib
    h = hashlib.sha256()
    with zipfile.ZipFile(zpath) as zf:
        for n in sorted(zf.namelist()):
            if not n.endswith("/") and not n.endswith("/00_README.md"):
                h.update(n.encode()); h.update(zf.read(n))
    return h.hexdigest()


def selftest(zpath: Path, target: Path) -> None:
    """Extract the built zip into a fresh temp folder, run its README commands there, record the result in the README."""
    import datetime, platform, subprocess, tempfile
    d0 = _digest(zpath)
    tmp = Path(tempfile.mkdtemp(prefix="pkg_selftest_"))
    try:
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall(tmp)
        root = tmp / NAME
        t0 = datetime.datetime.now()
        p = subprocess.run([sys.executable, "reproduce.py"], cwd=root, capture_output=True, text=True, timeout=1800,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        out = p.stdout + p.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    tests = re.findall(r"^(\d+) passed(?:, (\d+) failed)?", out, re.M)
    ev = re.findall(r"^\[([\w.]+(?:/[\w.]+)?)\] (.*)$", out, re.M)
    missing = [k for k, v in ev if v.strip() == "missing"]
    bad = [k for k, v in ev if re.search(r"\brc=[1-9]", v)]
    fin = re.search(r"v21\.1 FINAL-DESIGN CHECKS: (\d+)/(\d+) PASS", out)
    fails = [k for k, v in ev if v.startswith("FAIL")]
    ok = p.returncode == 0 and tests and not missing and not bad and not fails and "SUMMARY: all passed" in out
    npass = tests[0][0] if tests else "0"
    note = (f"**Tested from clean extract: {t0.astimezone():%Y-%m-%d %H:%M (UTC%z)}**, this zip extracted into an empty temporary folder on {platform.system()} {platform.release()}, "
            f"Python {platform.python_version()}: `python reproduce.py` → pytest **{npass} passed, 0 failed**; `evidence_repro.py` **exit 0, "
            f"{len(ev)} checks run, 0 missing, 0 failed" + (f"; v21.1 final-design checks {fin.group(1)}/{fin.group(2)} PASS" if fin else "") + "** (incl. {sum(1 for k, _ in ev if k.startswith('fea.') and k != 'fea.post_final')} FEA result parses). "
            f"Content digest (sha256 of every file except this README): `{d0[:16]}…`.")
    if not ok:
        print("SELF-TEST FAILED: rc", p.returncode, "missing", missing, "failed", bad + fails, "\n", out[-3000:])
        sys.exit(1)
    rd = target / "00_README.md"
    t = rd.read_text(encoding="utf-8")
    t = t.replace("## How to reproduce\n\n", "## How to reproduce\n\n" + note + "\n\n", 1)
    rd.write_text(t, encoding="utf-8")
    tmpz = zpath.with_suffix(".tmp")
    with zipfile.ZipFile(zpath) as zi, zipfile.ZipFile(tmpz, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zo:
        for info in zi.infolist():
            data = rd.read_bytes() if info.filename.endswith("/00_README.md") and info.filename.count("/") == 1 else zi.read(info.filename)
            zo.writestr(info, data)
    tmpz.replace(zpath)
    assert _digest(zpath) == d0, "content changed while adding the README note"
    print("SELF-TEST PASSED:", note)
    print(f"zip {zpath} = {mb(zpath.stat().st_size)} (README note added; all other files byte-identical to the tested zip)")


if __name__ == "__main__":
    main()
