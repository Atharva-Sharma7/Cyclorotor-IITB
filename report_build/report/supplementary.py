"""Supplementary package of the Stage 2 report: the files Table 10.1 and Appendix A name, in one ZIP with an index
(README.md) and SHA-256 checksums (MANIFEST.txt). Caches, scratch files and secrets are never packed; the CalculiX
result dumps (*.dat under tools/fea/runs) are left out because the decks regenerate them.

python report/supplementary.py   ->   out/<PACKAGE>.zip   (exit 1 if the scan finds a possible secret)
"""
from __future__ import annotations

import hashlib
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2])
PACKAGE = "CycloProp_Stage2_TM-68617291604_VAYU_CRAFT_supplementary"
REPORT_PDF = "CycloProp_Stage2_TM-68617291604_VAYU_CRAFT.pdf"

# (base folder, glob patterns relative to it, prefix inside the package); repository paths are kept as they are
SPEC = [
    (REPO, ["cad/cyclorotor_v21_1.stp", "cad/cyclorotor_v21_1.dwg", "cad/cyclorotor_v21_1.SAT",
            "cad/cyclorotor_v21_1_mass_breakdown.csv", "cad/v21_2/**/*",
            "cad/v21_1/cyclorotor_v21_1.lsp", "cad/v21_1/cyclorotor_v21_1_drawings.lsp", "cad/v21_1/cyclorotor_v21_1_figures.lsp"], ""),
    (REPO, ["docs/report/figures/drawings/CycloDrone-M2_RevV21.1_*.png"], ""),
    (REPO, ["cfd/results/**/*", "cfd/og_checks/**/*", "tools/cfd/**/*"], ""),
    (REPO, ["tools/cyclo/**/*", "tools/tests/**/*", "tools/fea/*.py", "tools/fea/runs/**/*", "requirements.txt"], ""),
    (REPO, ["docs/research/" + f for f in ("FEA_template_tables.md", "CFD_results_v18.md", "design_margin_study.md",
                                           "aerodynamic_findings.md", "stage1_vs_stage2.md", "BOM_v21_1.csv",
                                           "risk_register.md", "build_test_plan.md")]
     + ["docs/research/figures/fea_template/**/*"], ""),
    (REPO, ["docs/competition/Grand Challenge CycloProp Advanced UAV Propulsion Challenge_TM-68617291604.docx"], "stage1/"),
    (ROOT, ["facts.py", "SOURCES.md", "figs/*.py", "report/*.py", "tools/*.ps1", "data/forces/*", "figures/*.png"],
     "report_build/"),
]

EXCLUDE = re.compile(
    r"(^|/)(\.git|__pycache__|\.pytest_cache|\.mypy_cache|_edge_profile|out|node_modules|\.venv)(/|$)"
    r"|\.py[co]$|(^|/)~\$|(^|/)(Thumbs\.db|desktop\.ini|\.DS_Store)$"
    r"|(^|/)\.env|\.(key|pem|pfx|p12)$|(^|/)(credentials|secrets?)[^/]*$"
    r"|^tools/fea/runs/.*\.dat$", re.I)
STORED = {".png", ".jpg", ".jpeg", ".npz", ".docx", ".zip", ".pdf", ".gz", ".7z"}     # already compressed
TEXT = {".py", ".md", ".txt", ".csv", ".json", ".lsp", ".sh", ".ps1", ".log", ".inp", ".cfg", ".ini", ".yml",
        ".yaml", ".toml"}
SECRET = re.compile(r"(?i)\b(api[_-]?key|secret|token|passw(?:or)?d)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}"
                    r"|ghp_[A-Za-z0-9]{20,}|\bsk-[A-Za-z0-9_\-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----")
THESIS = re.compile(r"(?i)\bKareer\b|\bDDP\b|IIT\s*Bombay\s+(?:thesis|dual|study|prototype)")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")


def collect(spec) -> list[tuple[Path, str]]:
    """(source file, path inside the package) for every file the spec names, sorted, without excluded files."""
    seen: dict[str, Path] = {}
    for base, patterns, prefix in spec:
        base = Path(base)
        for pat in patterns:
            for p in sorted(base.glob(pat)):
                if not p.is_file():
                    continue
                rel = p.relative_to(base).as_posix()
                if EXCLUDE.search(rel):
                    continue
                seen.setdefault(prefix + rel, p)
    return sorted(((src, dest) for dest, src in seen.items()), key=lambda t: t[1])


def missing(spec) -> list[str]:
    return [f"{base}/{pat}" for base, patterns, _ in spec for pat in patterns
            if not any(p.is_file() for p in Path(base).glob(pat))]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest(files) -> str:
    lines = ["# SHA-256                                                          size (bytes)  path"]
    lines += [f"{_sha256(src)}  {src.stat().st_size:>12}  {dest}" for src, dest in files]
    return "\n".join(lines) + "\n"


def _text(src: Path) -> str | None:
    if src.suffix.lower() == ".docx":
        try:
            x = zipfile.ZipFile(src).read("word/document.xml").decode("utf-8", errors="ignore")
        except (KeyError, zipfile.BadZipFile):
            return None
        return " ".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", x))
    if src.suffix.lower() in TEXT and src.stat().st_size <= 5_000_000:
        return src.read_text(encoding="utf-8", errors="ignore")
    return None


def scan(files) -> list[str]:
    """Possible secrets, mentions of the background thesis and e-mail addresses in the packed text files."""
    found = []
    for src, dest in files:
        s = _text(src)
        if s is None:
            continue
        if SECRET.search(s):
            found.append(f"{dest}: possible secret")
        if THESIS.search(s):
            found.append(f"{dest}: names the background thesis")
        found += [f"{dest}: e-mail address {e}" for e in sorted(set(EMAIL.findall(s)))]
    return found


def build_zip(files, out: Path, top: str, readme: str) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(out.name + ".part")
    with zipfile.ZipFile(part, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.writestr(f"{top}/README.md", readme)
        z.writestr(f"{top}/MANIFEST.txt", manifest(files))
        for src, dest in files:
            kind = zipfile.ZIP_STORED if src.suffix.lower() in STORED else zipfile.ZIP_DEFLATED
            z.write(src, f"{top}/{dest}", compress_type=kind)
    part.replace(out)
    return out


README = f"""# CycloProp Stage 2: supplementary package

Team VAYU CRAFT (TM-68617291604), design CycloDrone-M2. This package accompanies the Stage 2 report
({REPORT_PDF}) and holds the files named in its Table 10.1 and Appendix A, at the paths given there.
MANIFEST.txt lists every file with its size and SHA-256 checksum.

| Folder or file | Contents | Report |
|---|---|---|
| cad/cyclorotor_v21_1.* | CAD v21.1 of the module (STEP, DWG, SAT) and its mass breakdown | Sections 3, 9, 10; Figures 1.1, 3.1, D.1 |
| cad/v21_2/ | v21.2 change package: CHANGES.md, STEP, mass ledger, AutoLISP source and the check scripts (values_v21_2.py, fixes_2026_11_25.py and others) | Sections 1, 4, 10 |
| cyclorotor_v21_1*.lsp | AutoLISP source that generates the v21.1 model, its drawings and CAD figures | Table 11.2 |
| docs/report/figures/drawings/ | the nine v21.1 drawing sheets at full size; the report's copies with the v21.2 notes are report_build/figures/E_dwg_*.png | Figures 10.1-10.3, D.13-D.18 |
| cfd/results/ | archived OpenFOAM v14 runs: force histories (postProcessing), logs, checkMesh, run summaries, field extracts of the production run | Section 5 |
| cfd/og_checks/, tools/cfd/ | uncertainty comparison (compare_runs.py) and the case generators | Sections 5.1, 5.6 |
| tools/cyclo/, tools/tests/ | four-bar pitch-linkage solver, LOM-1 rotor model, loads, and their automated tests | Sections 4, 6 |
| tools/fea/ | CalculiX model scripts and decks (runs/*/*.inp) with result summaries (*.json) | Section 7 |
| docs/research/ | CFD results and uncertainty study, FEA template tables and plots, design-margin study, aerodynamic findings, Stage 1 comparison, BOM v21.1, risk register, build-and-test plan | Sections 2, 5, 7, 9, 10 |
| stage1/ | the Stage 1 report (reference 16) | Section 2 |
| report_build/ | the scripts that build the report: facts.py (every number with its source), figs/ (figure scripts), report/ (document builder and checker), SOURCES.md (figure sources and checks), figures/ (every report figure at full resolution), data/forces/ (force tables behind the CFD figures), tools/ (PDF page render, Word field update) | Section 11 |
| requirements.txt | Python packages the scripts were run with | - |

Notes
- Where a file here differs from the report, the report governs; some older documents still carry values from before the 22 Nov audit.
- Left out for size and available on request: the CalculiX result dumps (*.dat, regenerated by running the decks) and the flow-field slices behind the flow-field figures (130 MB; the figures themselves are in report_build/figures).
- The scripts were run on the team's computer; to re-run them, set REPO at the top of each script to the folder of this package, and TEMPLATE in report_build/report/build_report.py to the official Stage 2 template.
"""


def main() -> int:
    files = collect(SPEC)
    for m in missing(SPEC):
        print("no files match:", m)
    found = scan(files)
    for f in found:
        print("scan:", f)
    if any(f.endswith("possible secret") for f in found):
        print("possible secret found: package not written")
        return 1
    out = build_zip(files, ROOT / "out" / f"{PACKAGE}.zip", top=PACKAGE, readme=README)
    print(f"{out}: {len(files)} files, {out.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
