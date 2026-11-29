"""Build the Stage 2 report: check -> .docx (template parts) -> HTML twin -> Edge PDF (template letterhead, contents
page numbers from a first print) -> page PNGs.

python report/build_report.py [--no-pages]
"""
from __future__ import annotations

import glob
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from report.check_report import check  # noqa: E402
from report.content import build_blocks  # noqa: E402
from report.html_twin import build_html, make_letterhead, print_pdf, toc_entries, toc_pages  # noqa: E402
from report.ooxml import build_docx  # noqa: E402

TEMPLATE = (Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2]) / "Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx")
OUT = ROOT / "out"
NAME = "CycloProp_Stage2_TM-68617291604_VAYU_CRAFT"
DOCX = OUT / f"{NAME}.docx"
PDF = OUT / f"{NAME}.pdf"
HTML = OUT / "report_twin.html"
LETTERHEAD = OUT / "letterhead.png"
PAGES = OUT / "pages"
PROFILE = OUT / "_edge_profile"


def _pdftotext() -> str | None:
    found = shutil.which("pdftotext")
    if found:
        return found
    for pat in (r"E:\Git\mingw64\bin\pdftotext.exe", r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"):
        hits = glob.glob(pat)
        if hits:
            return hits[0]
    return None


def page_texts(pdf: Path) -> list[str]:
    exe = _pdftotext()
    if not exe:
        return []
    r = subprocess.run([exe, "-enc", "UTF-8", str(pdf), "-"], capture_output=True)
    pages = r.stdout.decode("utf-8", errors="replace").split("\f")
    return pages[:-1] if pages and not pages[-1].strip() else pages


def main(pages: bool = True) -> int:
    blocks = build_blocks()
    probs = check(blocks, ROOT / "SOURCES.md")
    if probs:
        print("check FAILED:\n" + "\n".join(probs))
        return 1
    print(f"check: clean ({len(blocks)} blocks)")
    OUT.mkdir(exist_ok=True)
    build_docx(blocks, TEMPLATE, DOCX)
    print(f"docx: {DOCX} ({DOCX.stat().st_size / 1e6:.1f} MB)")
    lh = make_letterhead(TEMPLATE, LETTERHEAD)
    build_html(blocks, HTML, letterhead=lh)
    if PDF.exists():
        PDF.unlink()
    print_pdf(HTML, PDF, PROFILE)
    if not PDF.exists():
        print("Edge did not write the PDF")
        return 1
    texts = page_texts(PDF)
    if texts:            # second pass: the contents get the page each heading landed on in the first print
        entries = toc_entries(blocks)
        start = next((k for k, s in enumerate(texts) if "Contents" in s), 0) + 1
        nums = toc_pages([e[2] for e in entries], texts, start=start)
        missing = [e[2] for e, n in zip(entries, nums) if n is None]
        if missing:
            print("contents: headings not found in the PDF text:", missing)
        build_html(blocks, HTML, letterhead=lh, pages=nums)
        PDF.unlink()
        print_pdf(HTML, PDF, PROFILE)
        n2 = len(page_texts(PDF))
        if n2 != len(texts):
            print(f"warning: page count changed between the two prints ({len(texts)} -> {n2})")
    else:
        print("pdftotext not found: contents printed without page numbers")
    print(f"pdf: {PDF} ({PDF.stat().st_size / 1e6:.1f} MB, {len(texts)} pages)")
    if pages:
        shutil.rmtree(PAGES, ignore_errors=True)
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            str(ROOT / "tools" / "render_pdf.ps1"), "-PdfPath", str(PDF), "-OutDir", str(PAGES),
                            "-Width", "1100"], capture_output=True, text=True)
        print(r.stdout.strip().splitlines()[0] if r.stdout.strip() else r.stderr.strip()[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main(pages="--no-pages" not in sys.argv))
