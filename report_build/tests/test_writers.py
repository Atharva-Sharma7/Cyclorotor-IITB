import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from report.model import Heading, Para, Bullets, Table, Figure  # noqa: E402
from report.ooxml import build_docx  # noqa: E402
from report.html_twin import build_html  # noqa: E402

TEMPLATE = (Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2]) / "Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SPECIAL = "A & B < C > D ± ½ θ ψ ² ° · φ₀"


def _img(tmp_path, name="f.png", noise=False, size=(400, 300)):
    p = tmp_path / name
    arr = (np.random.default_rng(0).integers(0, 255, size=(size[1], size[0], 3)) if noise
           else np.full((size[1], size[0], 3), 200))
    Image.fromarray(arr.astype("uint8")).save(p)
    return p


def _blocks(tmp_path, img):
    return [Heading("Executive summary & scope", 1), Heading("Sub-section", 2), Para(SPECIAL),
            Para("**bold** and *italic* and C_{T} and m^{2}"), Bullets(["one & two", "three"]),
            Table(["Quantity", "Value"], [["thrust", "14.58 N"], ["T/W", "2.785"]], caption="Table 1.1. Test"),
            Figure(str(img), 3.0, "Figure 1.1. Test figure", "1.1")]


def test_docx_roundtrip_special_chars(tmp_path):
    out = tmp_path / "t.docx"
    build_docx(_blocks(tmp_path, _img(tmp_path)), TEMPLATE, out)
    z = zipfile.ZipFile(out)
    names = z.namelist()
    assert "[Content_Types].xml" in names and "word/document.xml" in names
    assert not any(n.endswith("/") for n in names)                       # no folder entries
    root = ET.fromstring(z.read("word/document.xml"))
    text = "".join(t.text or "" for t in root.iter(W + "t"))
    # ² and ₀ are set as superscript / subscript runs (Arial has no ₀ glyph), the rest stays literal
    assert "A & B < C > D ± ½ θ ψ 2 ° · φ0" in text and "Executive summary & scope" in text
    xml = z.read("word/document.xml").decode("utf-8")
    assert 'w:vertAlign w:val="superscript"' in xml and 'w:vertAlign w:val="subscript"' in xml
    assert 'Extension="png"' in z.read("[Content_Types].xml").decode()


def test_images_resolve(tmp_path):
    out = tmp_path / "t.docx"
    build_docx(_blocks(tmp_path, _img(tmp_path)), TEMPLATE, out)
    z = zipfile.ZipFile(out)
    doc = z.read("word/document.xml").decode()
    rels = z.read("word/_rels/document.xml.rels").decode()
    ids = re.findall(r'r:embed="([^"]+)"', doc)
    assert ids
    for rid in ids:
        m = re.search(r'Id="%s"[^>]*Target="([^"]+)"' % rid, rels)
        assert m and ("word/" + m.group(1)) in z.namelist()


def test_headings_numbered(tmp_path):
    out = tmp_path / "t.docx"
    build_docx(_blocks(tmp_path, _img(tmp_path)), TEMPLATE, out)
    doc = zipfile.ZipFile(out).read("word/document.xml").decode()
    h1 = re.search(r"<w:p>(?:(?!</w:p>).)*Executive summary &amp; scope", doc, flags=re.S).group(0)
    h2 = re.search(r"<w:p>(?:(?!</w:p>).)*Sub-section", doc, flags=re.S).group(0)
    assert '<w:ilvl w:val="0"/><w:numId w:val="1"/>' in h1
    assert '<w:ilvl w:val="1"/><w:numId w:val="1"/>' in h2


def test_media_size_limits(tmp_path):
    big = _img(tmp_path, "big.png", noise=True, size=(2400, 1800))
    assert big.stat().st_size > 1.5e6
    out = tmp_path / "t.docx"
    build_docx(_blocks(tmp_path, big), TEMPLATE, out)
    z = zipfile.ZipFile(out)
    media = [i for i in z.infolist() if i.filename.startswith("word/media/") and "image" in i.filename]
    assert media and all(i.file_size <= 1.5e6 for i in media)


def test_html_charset_utf8(tmp_path):
    out = tmp_path / "t.html"
    build_html(_blocks(tmp_path, _img(tmp_path)), out)
    s = out.read_text(encoding="utf-8")
    assert '<meta charset="utf-8">' in s and "± ½ θ ψ <sup>2</sup> ° · φ<sub>0</sub>" in s and "&amp; B &lt; C" in s


def test_docx_matches_template_style(tmp_path):
    # official template: unshaded tables with 1 pt light-grey rules, 16 pt bold headings (sub-sections use the same
    # Heading 1 style), 11 pt body text
    out = tmp_path / "t.docx"
    build_docx(_blocks(tmp_path, _img(tmp_path)), TEMPLATE, out)
    doc = zipfile.ZipFile(out).read("word/document.xml").decode()
    assert "D9E2F3" not in doc and "<w:shd" not in doc
    assert '<w:top w:val="single" w:sz="8" w:space="0" w:color="CCCCCC"/>' in doc
    h1 = re.search(r"<w:p>(?:(?!</w:p>).)*Executive summary &amp; scope", doc, flags=re.S).group(0)
    h2 = re.search(r"<w:p>(?:(?!</w:p>).)*Sub-section", doc, flags=re.S).group(0)
    assert '<w:sz w:val="32"/>' in h1 and '<w:sz w:val="32"/>' in h2
    bullet = re.search(r"<w:p>(?:(?!</w:p>).)*one &amp; two", doc, flags=re.S).group(0)
    assert '<w:sz w:val="22"/>' in bullet


def test_letterhead_from_template(tmp_path):
    from report.html_twin import make_letterhead
    im = Image.open(make_letterhead(TEMPLATE, tmp_path / "lh.png", dpi=100)).convert("RGB")
    assert im.size == (850, 1100)
    assert sum(im.getpixel((10, 50))) < 250            # navy header band at the top of the page
    assert sum(im.getpixel((10, 1090))) < 250          # navy footer band at the bottom
    assert im.getpixel((425, 550)) == (255, 255, 255)  # text area stays white


def test_html_uses_letterhead_and_template_margins(tmp_path):
    lh = tmp_path / "lh.png"
    Image.new("RGB", (10, 10), "white").save(lh)
    out = tmp_path / "t.html"
    build_html(_blocks(tmp_path, _img(tmp_path)), out, letterhead=lh)
    s = out.read_text(encoding="utf-8")
    assert "margin: 1.306in 0.75in 0.82in 1in" in s and lh.resolve().as_uri() in s
    assert "D9E2F3" not in s


def test_short_tables_kept_together(tmp_path):
    blocks = [Table(["a", "b"], [["1", "2"], ["3", "4"], ["5", "6"]])]
    out = tmp_path / "t.docx"
    build_docx(blocks, TEMPLATE, out)
    rows = re.findall(r"<w:tr>.*?</w:tr>", zipfile.ZipFile(out).read("word/document.xml").decode(), flags=re.S)
    assert all("<w:keepNext/>" in r for r in rows[:-1]) and "<w:keepNext/>" not in rows[-1]
    html_out = tmp_path / "t.html"
    build_html(blocks, html_out)
    assert '<table class="keep"' in html_out.read_text(encoding="utf-8")


def test_html_keep_next_paragraph(tmp_path):
    out = tmp_path / "t.html"
    build_html([Para("We confirm ...", keep_next=True), Table(["Particular", "Details"], [["Date", "x"]])], out)
    assert re.search(r'<p class=""[^>]*break-after: avoid[^>]*>We confirm', out.read_text(encoding="utf-8"))


def test_toc_pages_from_page_text():
    from report.html_twin import toc_pages
    heads = ["1 Executive Design Summary [5 Marks]", "1.1 Sub one", "2 Second"]
    pages = ["Title page", "Contents\n1 Executive Design Summary [5 Marks] ..... 3\n1.1 Sub one\n2 Second",
             "1 Executive Design\nSummary [5 Marks]\ntext 1.1 Sub one", "more text", "2 Second"]
    assert toc_pages(heads, pages, start=2) == [3, 3, 5]
    assert toc_pages(["9 Missing"], pages, start=2) == [None]


def test_symbol_subscripts():
    from report.model import parse_inline
    runs = parse_inline("U_T 4.86 %, e_eff 14 mm, |U|/U_tip; file values_v21_2.py and og_prod")
    assert [(r.text, r.sub) for r in runs[:2]] == [("U", False), ("T", True)]
    assert any(r.text == "eff" and r.sub for r in runs) and any(r.text == "tip" and r.sub for r in runs)
    assert "values_v21_2.py and og_prod" in "".join(r.text for r in runs)


def test_arial_missing_glyphs_become_runs():
    from report.model import parse_inline
    runs = parse_inline("φ₀ 9.1°, first-cell y⁺ 1.0, ν 1.5 × 10⁻⁵")
    text = "".join(r.text for r in runs)
    assert not any(c in text for c in "₀⁺⁻")
    assert any(r.text == "0" and r.sub for r in runs)
    assert any(r.sup and r.text == "+" for r in runs) and any(r.sup and r.text == "−5" for r in runs)
