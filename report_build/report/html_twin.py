"""HTML twin of the report, printed by Edge into the submission PDF.

build_html(blocks, out_html, letterhead=None, pages=None); print_pdf(html, pdf, profile);
make_letterhead(template, png): the template's own header and footer banners on a blank Letter page;
toc_entries(blocks) and toc_pages(heads, page_texts, start): contents entries and the PDF page each one lands on."""
from __future__ import annotations

import html
import io
import re
import subprocess
import zipfile
from pathlib import Path

from PIL import Image

from .model import Bullets, Figure, Heading, PageBreak, Para, Table, TOC, heading_numbers, parse_inline, plain

EMU = 914400
TOP_IN, RIGHT_IN, BOTTOM_IN, LEFT_IN = 1.306, 0.75, 0.82, 1.0      # the template's page margins
MARGINS = f"{TOP_IN}in {RIGHT_IN}in {BOTTOM_IN}in {LEFT_IN:g}in"
KEEP_ROWS = 15            # tables this short are kept on one page (no header-plus-one-row stub at a page foot)

CSS = """
@page { size: Letter; margin: @@MARGINS@@; @@BG@@}
body { font-family: Arial, 'Segoe UI', sans-serif; font-size: 11pt; line-height: 1.3; color: #111; }
h1, h2, p.cover-h { font-size: 16pt; font-weight: bold; margin: 16pt 0 6pt; page-break-after: avoid; }
h2 { margin-top: 13pt; }
h3 { font-size: 11pt; font-weight: bold; margin: 9pt 0 3pt; page-break-after: avoid; }
p { margin: 3pt 0 6pt; }
p.small { font-size: 9pt; }
p.title { font-size: 20pt; font-weight: bold; margin: 4pt 0 2pt; }
p.subtitle { font-size: 11pt; font-weight: bold; margin: 0 0 10pt; }
table { border-collapse: collapse; width: 100%; margin: 3pt 0 8pt; page-break-inside: auto; }
table.keep { page-break-inside: avoid; break-inside: avoid; }
tr { page-break-inside: avoid; }
th, td { border: 1pt solid #ccc; padding: 2pt 4pt; vertical-align: top; text-align: left; }
th { font-weight: bold; }
.tcap { font-style: italic; font-size: 9pt; margin: 8pt 0 2pt; page-break-after: avoid; }
figure { margin: 8pt 0 10pt; text-align: center; page-break-inside: avoid; }
figure img { max-width: 100%; max-height: 7.9in; }
figcaption { font-style: italic; font-size: 9pt; text-align: left; margin-top: 3pt; }
ul { margin: 2pt 0 6pt 16pt; padding-left: 8pt; }
li { margin: 1pt 0; }
.pb { page-break-after: always; }
.toc-title { font-size: 16pt; font-weight: bold; margin: 0 0 10pt; }
.toc p { display: flex; align-items: baseline; margin: 2pt 0; }
.toc p.l1 { margin-top: 6pt; }
.toc .dots { flex: 1; border-bottom: 1pt dotted #888; margin: 0 4pt; }
.toc .pg { min-width: 2em; text-align: right; }
"""


def _inline(text: str) -> str:
    out = []
    for r in parse_inline(text):
        s = html.escape(r.text, quote=False).replace("\n", "<br>")
        if r.bold:
            s = f"<b>{s}</b>"
        if r.italic:
            s = f"<i>{s}</i>"
        if r.sup:
            s = f"<sup>{s}</sup>"
        if r.sub:
            s = f"<sub>{s}</sub>"
        out.append(s)
    return "".join(out)


def make_letterhead(template: Path, out_png: Path, dpi: int = 200) -> Path:
    """A blank Letter page carrying the template's header and footer images at their anchored positions and sizes."""
    z = zipfile.ZipFile(template)
    page = Image.new("RGB", (round(8.5 * dpi), round(11 * dpi)), "white")
    for part in ("word/header1.xml", "word/footer1.xml"):
        xml = z.read(part).decode("utf-8")
        rels = z.read(part.replace("word/", "word/_rels/") + ".rels").decode("utf-8")
        rid = re.search(r'r:embed="([^"]+)"', xml).group(1)
        target = re.search(r'Id="%s"[^>]*Target="([^"]+)"' % rid, rels).group(1)
        cx, cy = (int(v) for v in re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', xml).groups())
        x, y = (int(v) for v in re.findall(r"<wp:posOffset>(-?\d+)</wp:posOffset>", xml)[:2])
        im = Image.open(io.BytesIO(z.read("word/" + target))).convert("RGB")
        im = im.resize((round(cx / EMU * dpi), round(cy / EMU * dpi)), Image.LANCZOS)
        page.paste(im, (round(x / EMU * dpi), round(y / EMU * dpi)))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    page.save(out_png, optimize=True)
    return out_png


def toc_entries(blocks) -> list[tuple[int, int, str]]:
    """(block index, level, label as printed) for every heading listed in the contents."""
    nums = heading_numbers(blocks)
    return [(i, b.level, f"{nums.get(i, '')} {plain(b.text)}".strip()) for i, b in enumerate(blocks)
            if isinstance(b, Heading) and b.level in (1, 2) and b.toc]


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def toc_pages(heads: list[str], page_texts: list[str], start: int = 0) -> list[int | None]:
    """1-based page of each heading, searched in order from page index `start` (the page after the contents)."""
    texts = [_norm(t) for t in page_texts]
    out, k = [], start
    for h in heads:
        hn = _norm(h)
        j = next((j for j in range(k, len(texts)) if hn in texts[j]), None)
        out.append(None if j is None else j + 1)
        k = k if j is None else j
    return out


def build_html(blocks, out_html: Path, letterhead: Path | None = None, pages: list | None = None) -> None:
    nums = heading_numbers(blocks)
    entries = toc_entries(blocks)
    parts = []
    for i, b in enumerate(blocks):
        if isinstance(b, Heading):
            if b.level in (1, 2) and not b.toc:
                parts.append(f'<p class="cover-h">{_inline(b.text)}</p>')
                continue
            tag = {1: "h1", 2: "h2", 3: "h3"}[b.level]
            pre = (nums.get(i, "") + " ") if i in nums else ""
            parts.append(f"<{tag}>{html.escape(pre)}{_inline(b.text)}</{tag}>")
        elif isinstance(b, Para):
            cls = {"Small": "small", "Title": "title", "Subtitle": "subtitle"}.get(b.style, "")
            rules = (["text-align:center"] if b.align == "center" else []) + \
                (["page-break-after: avoid; break-after: avoid; break-inside: avoid"] if b.keep_next else [])
            sty = f' style="{"; ".join(rules)}"' if rules else ""
            parts.append(f'<p class="{cls}"{sty}>{_inline(b.text)}</p>')
        elif isinstance(b, Bullets):
            parts.append("<ul>" + "".join(f"<li>{_inline(x)}</li>" for x in b.items) + "</ul>")
        elif isinstance(b, Table):
            cap = f'<p class="tcap">{_inline(b.caption)}</p>' if b.caption else ""
            fs = f' style="font-size:{b.font_size}pt"'
            head = "".join(f"<th>{_inline(h)}</th>" for h in b.header)
            body = "".join("<tr>" + "".join(
                f"<td>{'<b>' if (b.bold_first_col and j == 0) else ''}{_inline(str(v))}{'</b>' if (b.bold_first_col and j == 0) else ''}</td>"
                for j, v in enumerate(r)) + "</tr>" for r in b.rows)
            keep = ' class="keep"' if len(b.rows) <= KEEP_ROWS else ""
            parts.append(f"{cap}<table{keep}{fs}><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
        elif isinstance(b, Figure):
            src = Path(b.path).resolve().as_uri()
            parts.append(f'<figure><img src="{src}" style="width:{min(b.width_in, 6.75)}in">'
                         f"<figcaption>{_inline(b.caption)}</figcaption></figure>")
        elif isinstance(b, PageBreak):
            parts.append('<div class="pb"></div>')
        elif isinstance(b, TOC):
            toc = ['<div class="toc"><p class="toc-title">Contents</p>']
            for k, (_j, lvl, label) in enumerate(entries):
                pg = pages[k] if pages and k < len(pages) and pages[k] else ""
                toc.append(f'<p class="l{lvl}" style="padding-left:{0 if lvl == 1 else 18}pt">'
                           f'<span>{_inline(label)}</span><span class="dots"></span><span class="pg">{pg}</span></p>')
            parts.append("".join(toc) + "</div>")
    bg = ""
    if letterhead:
        bg = (f"background: url('{Path(letterhead).resolve().as_uri()}') no-repeat -{LEFT_IN:g}in -{TOP_IN}in "
              f"/ 8.5in 11in; ")
    css = CSS.replace("@@MARGINS@@", MARGINS).replace("@@BG@@", bg)
    doc = ('<!doctype html><html><head><meta charset="utf-8">'
           "<title>CycloProp Stage 2 Report: CycloDrone-M2 (VAYU CRAFT, TM-68617291604)</title>"
           f"<style>{css}</style></head><body>{''.join(parts)}</body></html>")
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(doc, encoding="utf-8")


def print_pdf(out_html: Path, out_pdf: Path, profile: Path) -> None:
    """Headless Edge, own profile directory (Edge refuses to print headless while sharing the user profile)."""
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    ps = ("$p = Start-Process -FilePath '{e}' -ArgumentList @('--headless=new','--disable-gpu','--no-first-run',"
          "'--no-pdf-header-footer','--user-data-dir=\"{u}\"','--print-to-pdf=\"{o}\"','\"{i}\"') -PassThru -WindowStyle Hidden; "
          "$null = $p.WaitForExit(180000)").format(e=edge, u=profile, o=out_pdf, i=out_html.resolve().as_uri())
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
