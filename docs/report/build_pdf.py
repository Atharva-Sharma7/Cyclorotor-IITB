"""Build Stage2_report_draft.pdf from Stage2_report.md without pandoc.

Route: markdown-it-py (tables) -> self-contained HTML next to the .md (so the relative
figure paths resolve) -> headless Google Chrome --print-to-pdf -> page numbers stamped
with matplotlib + pypdf. Run from anywhere:  python docs/report/build_pdf.py
Needs: markdown-it-py, matplotlib, pypdf (all in the project env) and Chrome.
"""
import os, re, subprocess, sys, tempfile, html as htmlmod
from markdown_it import MarkdownIt

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "Stage2_report.md")
HTML = os.path.join(HERE, "Stage2_report_draft.html")
PDF = os.path.join(HERE, "Stage2_report_draft.pdf")
CHROME = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
          r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 10pt; line-height: 1.38; color: #111; }
h1 { font-size: 20pt; margin: 0 0 6pt; }
h2 { font-size: 14pt; border-bottom: 1.5px solid #2b6cb0; padding-bottom: 2pt; margin-top: 16pt; page-break-after: avoid; }
h3 { font-size: 11.5pt; margin-top: 12pt; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-size: 8.6pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th, td { border: 0.6pt solid #a0aec0; padding: 2.5pt 4pt; vertical-align: top; text-align: left; }
th { background: #edf2f7; }
figure { margin: 8pt 0 10pt; text-align: center; page-break-inside: avoid; }
figure img { max-width: 100%; max-height: 105mm; }
figcaption { font-size: 8.6pt; color: #333; margin-top: 3pt; }
.pending { background: #fefcbf; border: 0.5pt solid #d69e2e; padding: 0 2pt; font-weight: 600; }
.pagebreak { page-break-after: always; }
.titlepage { padding-top: 40mm; }
.titlepage h1 { font-size: 24pt; }
.titlepage table { width: 80%; font-size: 10pt; margin-top: 18mm; }
code { font-family: Consolas, monospace; font-size: 8.8pt; background: #f7fafc; }
ul, ol { margin-top: 2pt; }
.draftmark { position: fixed; top: -12mm; right: 0; font-size: 7.5pt; color: #c53030; }
"""


def build_html():
    text = open(SRC, encoding="utf-8").read()
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)          # YAML front matter
    md = MarkdownIt("commonmark", {"html": True, "typographer": False}).enable("table")
    body = md.render(text)
    # markdown inside <div class="titlepage"> is rendered because of the blank lines around it
    n = [0]

    def fig(m):
        n[0] += 1
        src, alt = m.group(1), htmlmod.unescape(m.group(2))
        return (f'<figure><img src="{src}" alt="{htmlmod.escape(alt)}">'
                f'<figcaption><b>Figure {n[0]}.</b> {htmlmod.escape(alt)}</figcaption></figure>')
    body = re.sub(r'<p><img src="([^"]+)" alt="([^"]*)" ?/?></p>', fig, body)
    body = re.sub(r"\[\[(PENDING[^\]]*|[A-Z][A-Z0-9 ,()./:'’\-]*)\]\]",
                  lambda m: f'<span class="pending">[[{m.group(1)}]]</span>', body)
    page = (f'<!doctype html><html lang="en-IN"><head><meta charset="utf-8">'
            f'<title>CycloProp Stage 2 report (draft)</title><style>{CSS}</style></head>'
            f'<body>{body}</body></html>')
    open(HTML, "w", encoding="utf-8").write(page)
    return n[0]


def print_pdf(raw):
    exe = next((c for c in CHROME if os.path.exists(c)), None)
    if not exe:
        sys.exit("Chrome/Edge not found")
    url = "file:///" + HTML.replace("\\", "/")
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--allow-file-access-from-files", f"--user-data-dir={prof}",
                        f"--print-to-pdf={raw}", url], check=True, timeout=180,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def stamp(raw):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from pypdf import PdfReader, PdfWriter
    r = PdfReader(raw); npg = len(r.pages)
    ov = raw + ".ov.pdf"
    with PdfPages(ov) as pp:
        for i in range(npg):
            f = plt.figure(figsize=(8.27, 11.69))
            if i > 0:
                f.text(0.5, 0.025, f"CycloProp Stage 2 report · DRAFT v0.1 · page {i + 1} of {npg}",
                       ha="center", fontsize=7.5, color="#555")
            pp.savefig(f, transparent=True); plt.close(f)
    o = PdfReader(ov); w = PdfWriter()
    for p, q in zip(r.pages, o.pages):
        p.merge_page(q); w.add_page(p)
    w.add_metadata({"/Title": "CycloProp Stage 2 Detailed Design Report (draft v0.1)"})
    with open(PDF, "wb") as fh:
        w.write(fh)
    os.remove(ov)
    return npg


if __name__ == "__main__":
    nfig = build_html()
    raw = PDF + ".raw.pdf"
    print_pdf(raw)
    npg = stamp(raw)
    os.remove(raw)
    print(f"figures: {nfig}, pages: {npg}, pdf: {PDF}")
