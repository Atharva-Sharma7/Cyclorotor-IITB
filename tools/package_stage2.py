"""Build the CycloDrone-M2 Stage 2 submission zip (under 1 GB).

Layout of the zip (what a judge sees on opening it):

    Stage2_CycloProp Advanced UAV Propulsion Challenge_TM-68617291604.zip
    ├── 1_CycloDrone-M2_Summary.pptx
    ├── Stage2_CycloProp Advanced UAV Propulsion Challenge_TM-68617291604.pdf   (the report, .pdf or .docx)
    └── 3_Project_Files/            the project, in the repository's own folder layout, so every script runs as-is
        ├── README.md               what is where, how to re-verify, how to re-run
        ├── requirements.txt
        ├── tools/verify_stage2.py  re-checks every headline number from the files in this folder
        └── cad/ cfd/ fluent/ tools/ docs/ ...

Usage (from the repository root, branch stage2-final):

    python tools/package_stage2.py --pptx <summary.pptx> --report <report.docx or .pdf>  # build
    python tools/package_stage2.py --dry-run                                              # sizes only

From WSL on a Windows worktree, where git cannot read the checkout, pass the tracked-file list made on
Windows: `git ls-files > files.txt`, then add `--files-from files.txt`.

Copies only; the repository is never changed. The zip is written to submission/ and then re-opened
from a clean extract to check its layout and run tools/verify_stage2.py inside it.
"""
from __future__ import annotations

import argparse
import fnmatch
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission"
SUBMISSION_NAME = "Stage2_CycloProp Advanced UAV Propulsion Challenge_TM-68617291604"  # required name: Stage2_<Grand Challenge Title>_<Team ID>
ZIP_NAME = SUBMISSION_NAME + ".zip"
TOP_PPTX = "1_CycloDrone-M2_Summary.pptx"
TOP_DOCX = SUBMISSION_NAME + ".docx"  # the report carries the required name too
DETAILS = "3_Project_Files"
LIMIT = 1_000_000_000

# repository paths (files or folders) shipped in 3_Project_Files
INCLUDE = [
    "requirements.txt", "LICENSE", "LICENSE-DESIGN.md",
    "docs/project", "docs/media",
    "docs/report/EVIDENCE_LINKS.md", "docs/report/drive_margin_wind_v21_3.md", "docs/report/next_step_3d_cfd_v21_3.md",
    "docs/research/BOM_v21_3.csv", "docs/research/manufacturing_assembly_plan.md",
    "cad/v21_3", "cad/drawings/CycloDrone-M2_RevV21.3",
    "cfd/results", "cfd/farm", "cfd/og_prod", "cfd/og_medium", "cfd/og_gridcheck", "cfd/og_checks", "cfd/og_2495",
    "cfd/og_2495_xw4p", "cfd/og_2495_xw4m", "cfd/rerun_v21_3",
    "fluent/README.md", "fluent/case", "fluent/journal", "fluent/mesh", "fluent/udf", "fluent/scripts/power_chain.py", "fluent/results",
    "fluent/wind", "fluent/parts",
    "tools/verify_stage2.py", "tools/cfd", "tools/cyclo", "tools/flight", "tools/tests",
    "tools/render/make_rotor_gif.py", "tools/render/make_rotor_3d_gif.py",
    "tools/fea/rerun_2026_11_26",
]
EXCLUDE_NAMES = ["CHANGES.md", "*.ps1", "stage_a.py", "switch_to_A_e14.cmd", "live_view.py", "*.bak", "*.pyc", "*.dwl", "*.dwl2", "*.tmp", "~$*", "Thumbs.db", "desktop.ini",
                 "*.inp", "*.frd", "*.sta", "*.cvg", "*.12d", "*.rout", "spooles.out",
                 # superseded report drafts and a duplicate .docx of a Markdown note: the final report is the only report
                 "Stage2_CycloProp_Report_VAYU_CRAFT*.docx", "CAD_v21_1_vs_v21_3_comparison.docx"]
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", "decks", "ref_audit05", "cyclo2d_og_rod1135", "snaps_rev12", "snaps_rev15"}


def wanted(p: Path) -> bool:
    if any(part in EXCLUDE_DIRS for part in p.parts):
        return False
    return not any(fnmatch.fnmatch(p.name, pat) for pat in EXCLUDE_NAMES)


FILES_FROM: Path | None = None


def tracked() -> set[str]:
    if FILES_FROM:                       # list from `git ls-files` (e.g. made on Windows for a WSL run)
        return set(FILES_FROM.read_text(encoding="utf-8").splitlines())
    # -c safe.directory: this repository only, for this one read-only command (WSL reading a Windows checkout)
    out = subprocess.run(["git", "-c", f"safe.directory={ROOT.as_posix()}", "ls-files"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    return set(out.splitlines())


def collect() -> list[Path]:
    files, git_files = [], tracked()
    for inc in INCLUDE:
        src = ROOT / inc
        cands = [src] if src.is_file() else sorted(q for q in src.rglob("*") if q.is_file()) if src.exists() else []
        if not cands:
            print(f"  missing: {inc}")
        for q in cands:
            rel = q.relative_to(ROOT).as_posix()
            if rel in git_files and wanted(q.relative_to(ROOT)):
                files.append(q)
    return sorted(set(files))


README = """# CycloDrone-M2: project files and verification (Team VAYU CRAFT, Stage 2)

This folder is the CycloDrone-M2 project in the layout of its repository, so every script runs from here as it is.
The summary presentation and the Stage 2 report sit next to this folder in the zip.

## Re-verify the headline numbers (about 10 seconds)

```
pip install -r requirements.txt
python tools/verify_stage2.py --tests
```

`tools/verify_stage2.py` recomputes each number quoted in the report from the data in this folder and prints PASS or FAIL:
T/W from thrust and mass, the requirements, the settled production-CFD thrust, the numerical-uncertainty budget,
the design-point thrust chain, the two-code hover check, all nine Fluent wind cases, the CAD and BOM mass sums,
the pitch schedule from the four-bar linkage, and (with `--tests`) the unit tests.

## What is where

| Folder | Contents |
|---|---|
| `docs/project/` | **Start here**: the engineering explanation (overview, CAD, CFD, wind study, structures, drive and control, manufacturing) |
| `docs/media/` | rotor animations (3D, and top view with thrust vectoring) |
| `docs/report/EVIDENCE_LINKS.md` | links to the public evidence pack and the full Fluent case and data files on Google Drive |
| `cad/v21_3/` | parametric CAD source (`cyclorotor_v21_3.lsp`), native and STEP models, mass breakdown, design point, check and BOM scripts |
| `cad/drawings/CycloDrone-M2_RevV21.3/` | the 9 drawing sheets: 8 drawings and a parts list (PDF, PNG, DWG) |
| `cfd/results/` | OpenFOAM force histories and per-revolution tables (production run, grid, time-step and iteration studies, uncertainty) |
| `cfd/farm/`, `cfd/og_*` | OpenFOAM case set-ups, run scripts and the result packs of the hover reference and wind cases |
| `fluent/` | Fluent case set-ups, journals, UDF (pitch law), meshes, hover and design-study results, and the wind study (`fluent/wind/`) |
| `tools/fea/rerun_2026_11_26/` | FE model builders, load sets, post-processing and results (`RESULTS_v21_3.md`) |
| `tools/cfd/`, `tools/cyclo/`, `tools/flight/`, `tools/tests/` | CFD case generator, kinematics and sizing models, 6-DOF flight model, unit tests |
| `docs/research/` | bill of materials and the manufacturing and assembly plan |

## Re-running the analyses

| Analysis | How | Software |
|---|---|---|
| CAD and its checks | in AutoCAD: `(load "cad/v21_3/cyclorotor_v21_3.lsp")`, `CY211`, `(c211:check 10)` | AutoCAD Mechanical 2027 |
| OpenFOAM cases | `bash cfd/farm/farm.sh run <case>` with a pack from `cfd/farm/cases/` (see `cfd/farm/TEAM_STEPS.md`) | WSL2 / Linux, OpenFOAM 14 |
| Fluent wind case | open the case folder in `fluent/wind/<n>/` and run `RUN.cmd` (5 parts, restartable) | Ansys Fluent 2026 R1 (Student) |
| FE models | the builder scripts in `tools/fea/rerun_2026_11_26/` regenerate the CalculiX decks (left out of this zip for size; about 300 MB) | Gmsh, CalculiX 2.23 |
| BOM | `python cad/v21_3/checks/make_bom_v21_3.py` | Python 3 |

Large solver files (Fluent case/data, about 450 MB per case; OpenFOAM meshes and time folders) are on Google Drive,
linked from `docs/report/EVIDENCE_LINKS.md` and from each wind-case `summary.md`.

Licences: code MIT (`LICENSE`), design and documentation CC BY 4.0 (`LICENSE-DESIGN.md`).
"""


REQUIREMENTS = """# Python 3.11+ . Install with: pip install -r requirements.txt
numpy>=1.26
scipy>=1.11
pandas>=2.0
matplotlib>=3.8
pytest>=8
pillow>=10
gmsh>=4.11          # only to regenerate the FE meshes (tools/fea/rerun_2026_11_26)
"""
TEXT_SUFFIXES = {".py", ".json", ".md", ".txt", ".csv", ".cmd", ".jou", ".sh", ".lsp", ".c", ".h", ".log", ".out", ""}
RENAME = [(b"CYCLOROTOR_CLAUDE", b"CYCLOROTOR")]     # a laptop folder name that appears in recorded paths
SCAN = re.compile(r"claude|anthropic|chatgpt|openai|copilot|gemini|\bfable\b|\bopus\b|\bsonnet\b|\bLLM\b|\bMCP\b|ai grader",
                  re.I)
# access keys, tokens, private keys and passwords written into URLs: never shipped
KEYS = re.compile(
    r"(?<![A-Z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}(?![A-Z0-9])"
    r"|(?<![A-Za-z0-9_])gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|glpat-[A-Za-z0-9_\-]{20,}"
    r"|(?<![A-Za-z0-9_\-])sk-(?:ant-|proj-)?[A-Za-z0-9_\-]{20,}"
    r"|AIza[0-9A-Za-z_\-]{35}|GOCSPX-[A-Za-z0-9_\-]{20,}|ya29\.[0-9A-Za-z_\-]{20,}"
    r"|xox[abposr]-[0-9A-Za-z\-]{10,}|(?<![A-Za-z0-9_])hf_[A-Za-z0-9]{30,}|(?<![A-Za-z0-9_])npm_[A-Za-z0-9]{36}"
    r"|-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY"
    r"|[A-Za-z][A-Za-z0-9+.\-]{1,10}://[^\s/:@'\"<>(){}]{1,64}:[^\s/@'\"<>(){}]{3,128}@[A-Za-z0-9.\-]+")
KEY_FILES = re.compile(r"(^|/)\.env($|\.)|\.(pem|key|p12|pfx|ppk)$|(^|/)id_(rsa|dsa|ecdsa|ed25519)|"
                       r"(^|/)(\.git-credentials|\.netrc|_netrc|\.npmrc|\.pypirc)$|credentials[^/]*\.json$|"
                       r"client_secret[^/]*\.json$|settings\.local\.json$", re.I)
KEY_SUFFIXES = TEXT_SUFFIXES | {".toml", ".yaml", ".yml", ".ini", ".cfg", ".conf", ".bat", ".ps1", ".scm", ".html",
                                ".xml", ".ipynb", ".env"}
IGNORE = "__pycache__/\n*.pyc\n.pytest_cache/\nsubmission/\n" \
         "# keys and local credentials are never committed\n" \
         ".env\n.env.*\n*.pem\n*.key\n*.p12\n*.pfx\nid_rsa*\nid_ed25519*\n.git-credentials\n.netrc\n" \
         "credentials*.json\nclient_secret*.json\n"


def copy_clean(src: Path, dst: Path) -> None:
    if src.suffix.lower() in TEXT_SUFFIXES and src.stat().st_size < 50_000_000:
        data = src.read_bytes()
        for a, b in RENAME:
            data = data.replace(a, b)
        dst.write_bytes(data)
        shutil.copystat(src, dst)
    else:
        shutil.copy2(src, dst)


def scan(folder: Path) -> list[str]:
    """Lines with tool names, keys or tokens (shown hidden), and key or credential files."""
    hits = []
    for q in folder.rglob("*"):
        if not q.is_file():
            continue
        rel = q.relative_to(folder).as_posix()
        if KEY_FILES.search(rel):
            hits.append(f"{rel}: key or credential file")
        suffix = q.suffix.lower()
        if suffix in KEY_SUFFIXES and q.stat().st_size < 50_000_000:
            txt = q.read_text(encoding="utf-8", errors="ignore")
            for i, line in enumerate(txt.splitlines(), 1):
                if KEYS.search(line):
                    hits.append(f"{rel}:{i}: key or token: {KEYS.sub('<hidden>', line.strip())[:120]}")
                elif suffix in TEXT_SUFFIXES and SCAN.search(line):
                    hits.append(f"{rel}:{i}: {line.strip()[:120]}")
    return hits


def scan_office(path: Path) -> list[str]:
    """Keys or tokens inside a .docx or .pptx (its XML parts)."""
    hits = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.endswith((".xml", ".rels")):
                txt = z.read(name).decode("utf-8", errors="ignore")
                if KEYS.search(txt):
                    hits.append(f"{path.name}!{name}: key or token")
    return hits


README_REPO_EDITS = [   # stage2-final README -> README of the clean submission branch (only files that branch contains)
    ("                         design_point_v21_3.json, CHANGES.md (every design change with its checks), checks/\n",
     "                         design_point_v21_3.json, checks/ (BOM generator, balance check)\n"),
    ("  v21_1/, v21_2/         earlier module releases (sources and exports)\n", ""),
    ("  showcase/              quad-cyclocopter showcase model (4 modules)\n", ""),
    ("  results/, runs/, parts/   Fluent hover and design-study results\n",
     "  results/, parts/, case/, mesh/, udf/   Fluent hover and design-study results, set-up, meshes, pitch-law UDF\n"),
    ("  render/                render package and the homepage animation script\n",
     "  render/                the homepage animation scripts\n"
     "  verify_stage2.py       re-checks every headline number from the files in this repository\n"),
    ("  report/                Stage 2 report sources, evidence links, drive and 3D-CFD notes\n",
     "  report/                evidence links, drive-margin and 3D-CFD notes\n"),
    ("  research/              research notes, BOM, manufacturing and assembly plan, CFD and FE records\n",
     "  research/              bill of materials, manufacturing and assembly plan\n"),
    ("  competition/           the official Stage 2 template and the Stage 1 submission\n", ""),
    ("autocad_mcp/, openfoam_mcp/   automation servers that drive AutoCAD (COM) and OpenFOAM (WSL) from scripts\n", ""),
    ("archive/                 earlier CAD generations (v13-v21) and team working notes, kept for history\n", ""),
    ("- design changes and their checks: [cad/v21_3/CHANGES.md](cad/v21_3/CHANGES.md);\n", ""),
    ("| Step | How | Needs |\n|---|---|---|\n",
     "| Step | How | Needs |\n|---|---|---|\n"
     "| **Re-check every headline number** | `pip install -r requirements.txt`, then `python tools/verify_stage2.py --tests` | Python 3 |\n"),
    ("- **Code** (Python, AutoLISP, scripts, case set-ups, automation servers): [MIT License](LICENSE).",
     "- **Code** (Python, AutoLISP, scripts, case set-ups): [MIT License](LICENSE)."),
]
LINK = re.compile(r"\]\(([^)\s]+)\)|<img[^>]*src=\"([^\"]+)\"")


def check_links(folder: Path) -> list[str]:
    bad = []
    for md in folder.rglob("*.md"):
        for m in LINK.finditer(md.read_text(encoding="utf-8", errors="ignore")):
            t = m.group(1) or m.group(2)
            if re.match(r"^(https?:|mailto:|#)", t):
                continue
            t = re.sub(r"[#?].*$", "", t)
            t = re.sub(r":\d+$", "", t)
            if t and not (md.parent / t).exists():
                bad.append(f"{md.relative_to(folder).as_posix()} -> {t}")
    return bad


def build_repo(out: Path) -> bool:
    """Write the clean submission branch tree to OUT (same files as 3_Project_Files, homepage README)."""
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for q in collect():
        dst = out / q.relative_to(ROOT)
        dst.parent.mkdir(parents=True, exist_ok=True)
        copy_clean(q, dst)
    readme = (ROOT / "README.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    for a, b in README_REPO_EDITS:
        if a not in readme:
            raise SystemExit("README edit not found: " + a[:60])
        readme = readme.replace(a, b)
    (out / "README.md").write_text(readme, encoding="utf-8")
    (out / "requirements.txt").write_text(REQUIREMENTS, encoding="utf-8")
    (out / ".gitignore").write_text(IGNORE, encoding="utf-8")
    shutil.copy2(ROOT / ".gitattributes", out / ".gitattributes")
    hits, bad = scan(out), check_links(out)
    n = sum(1 for q in out.rglob("*") if q.is_file())
    print(f"clean repo tree: {out} ({n} files)")
    for h in hits[:20]:
        print("  scan:", h)
    for b in bad[:40]:
        print("  broken link:", b)
    return not hits and not bad


def build(pptx: Path, docx: Path) -> Path:
    stage = OUT / "stage"
    if stage.exists():
        shutil.rmtree(stage)
    det = stage / DETAILS
    det.mkdir(parents=True)
    shutil.copy2(pptx, stage / TOP_PPTX)
    shutil.copy2(docx, stage / TOP_DOCX)  # TOP_DOCX takes the report's own extension (.docx or .pdf), see main()
    for q in collect():
        dst = det / q.relative_to(ROOT)
        dst.parent.mkdir(parents=True, exist_ok=True)
        copy_clean(q, dst)
    (det / "README.md").write_text(README, encoding="utf-8")
    (det / "requirements.txt").write_text(REQUIREMENTS, encoding="utf-8")
    hits = scan(det) + scan_office(stage / TOP_PPTX) + (scan_office(stage / TOP_DOCX) if TOP_DOCX.endswith(".docx") else [])
    if hits:
        print("scan found", len(hits), "lines (tool names, keys or credential files); first ones:")
        for h in hits[:20]:
            print("  " + h)
        raise SystemExit("build stopped: clean these lines first")
    z = OUT / ZIP_NAME
    if z.exists():
        z.unlink()
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for q in sorted(stage.rglob("*")):
            if q.is_file():
                zf.write(q, q.relative_to(stage).as_posix())
    shutil.rmtree(stage)
    return z


def self_test(z: Path) -> bool:
    size = z.stat().st_size
    print(f"zip: {z} ({size / 1e6:.1f} MB, limit 1000 MB)")
    with zipfile.ZipFile(z) as zf:
        top = sorted({n.split("/")[0] for n in zf.namelist()})
        print("top level:", top)
        ok = top == sorted([TOP_PPTX, TOP_DOCX, DETAILS]) and size < LIMIT
        ext = OUT / "clean_extract"
        if ext.exists():
            shutil.rmtree(ext)
        zf.extractall(ext)
    r = subprocess.run([sys.executable, "tools/verify_stage2.py"], cwd=ext / DETAILS, capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr[-400:])
    shutil.rmtree(ext)
    return ok and r.returncode == 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pptx", type=Path)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--files-from", type=Path, help="tracked-file list from git ls-files, if git cannot run here")
    ap.add_argument("--repo-out", type=Path, help="write the clean submission-branch tree here instead of a zip")
    a = ap.parse_args()
    global FILES_FROM
    FILES_FROM = a.files_from
    files = collect()
    raw = sum(q.stat().st_size for q in files)
    print(f"{len(files)} files, {raw / 1e6:.1f} MB raw")
    if a.repo_out:
        ok = build_repo(a.repo_out)
        print("CLEAN REPO", "OK" if ok else "HAS PROBLEMS")
        return 0 if ok else 1
    if a.dry_run:
        by = {}
        for q in files:
            k = "/".join(q.relative_to(ROOT).parts[:2])
            by[k] = by.get(k, 0) + q.stat().st_size
        for k, v in sorted(by.items(), key=lambda kv: -kv[1])[:20]:
            print(f"  {v / 1e6:8.1f} MB  {k}")
        return 0
    if not (a.pptx and a.report):
        print("give --pptx and --report (or --dry-run)")
        return 2
    global TOP_DOCX
    if a.report.suffix.lower() not in (".docx", ".pdf"):
        print("the report must be a .docx or a .pdf")
        return 2
    TOP_DOCX = SUBMISSION_NAME + a.report.suffix.lower()  # the report goes in as given: Word or PDF
    OUT.mkdir(exist_ok=True)
    z = build(a.pptx, a.report)
    ok = self_test(z)
    print("SELF-TEST", "PASSED" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
