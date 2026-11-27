"""Raw-OOXML writer: the template's styles, numbering, header and footer, with a new body built from blocks.

build_docx(blocks, template, out)."""
from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

from .model import Bullets, Figure, Heading, PageBreak, Para, Table, TOC, parse_inline

TEXT_W_DXA = 12240 - 1440 - 1080            # Letter width minus the template margins = 9720 dxa (6.75 in)
BODY_HP, HEAD_HP, INK = 22, 32, "111111"    # template: 11 pt body, 16 pt bold Heading 1, text colour #111111
KEEP_ROWS = 15                               # tables this short are kept on one page
MAX_H_IN = 7.9
EMU = 914400
MEDIA_MAX = 1_500_000

NS = ('xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
      'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
      'xmlns:o="urn:schemas-microsoft-com:office:office" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
      'xmlns:v="urn:schemas-microsoft-com:vml" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:w10="urn:schemas-microsoft-com:office:word" '
      'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')


def _runs(text: str, size_hp: int | None = None, color: str | None = None, italic_all=False, bold_all=False) -> str:
    out = []
    for r in parse_inline(text):
        rpr = []
        if r.bold or bold_all:
            rpr.append("<w:b/><w:bCs/>")
        if r.italic or italic_all:
            rpr.append("<w:i/><w:iCs/>")
        if color:
            rpr.append(f'<w:color w:val="{color}"/>')
        if size_hp:
            rpr.append(f'<w:sz w:val="{size_hp}"/><w:szCs w:val="{size_hp}"/>')
        if r.sup:
            rpr.append('<w:vertAlign w:val="superscript"/>')
        if r.sub:
            rpr.append('<w:vertAlign w:val="subscript"/>')
        rp = f"<w:rPr>{''.join(rpr)}</w:rPr>" if rpr else ""
        out.append(f'<w:r>{rp}<w:t xml:space="preserve">{escape(r.text)}</w:t></w:r>')
    return "".join(out)


def _p(text, style="BodyText", before=60, after=100, align=None, keep_next=False, size_hp=None, color=None,
       italic=False, bold=False, extra_ppr=""):
    ppr = [f'<w:pStyle w:val="{style}"/>']
    if keep_next:
        ppr.append("<w:keepNext/>")
    ppr.append(extra_ppr)
    ppr.append(f'<w:spacing w:before="{before}" w:after="{after}" w:line="264" w:lineRule="auto"/>')
    if align:
        ppr.append(f'<w:jc w:val="{align}"/>')
    return f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{_runs(text, size_hp, color, italic, bold)}</w:p>"


class _Doc:
    def __init__(self):
        self.body: list[str] = []
        self.media: list[tuple[str, bytes]] = []    # (name, data)
        self.rels: list[tuple[str, str]] = []       # (rId, target)
        self.pic_id = 100

    def image(self, path: str) -> tuple[str, int, int]:
        im = Image.open(path)
        w, h = im.size
        data = Path(path).read_bytes()
        ext = "png"
        if len(data) > MEDIA_MAX:
            # JPEG at falling quality, then smaller pixel size, until the file fits (aspect ratio is kept)
            rgb, ext = im.convert("RGB"), "jpeg"
            for _ in range(8):
                for q in (90, 80, 70):
                    buf = io.BytesIO()
                    rgb.save(buf, "JPEG", quality=q, optimize=True)
                    data = buf.getvalue()
                    if len(data) <= MEDIA_MAX:
                        break
                if len(data) <= MEDIA_MAX:
                    break
                rgb = rgb.resize((int(rgb.width * 0.8), int(rgb.height * 0.8)), Image.LANCZOS)
        n = len(self.media) + 1
        name = f"image_r{n}.{ext}"
        rid = f"rIdImg{n}"
        self.media.append((name, data))
        self.rels.append((rid, f"media/{name}"))
        return rid, w, h

    def add(self, b) -> None:
        if isinstance(b, Heading):
            self.heading(b)
        elif isinstance(b, Para):
            self.para(b)
        elif isinstance(b, Bullets):
            for it in b.items:
                self.body.append(_p(it, style="ListParagraph", before=20, after=40, size_hp=BODY_HP, color=INK,
                                    extra_ppr='<w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr>'
                                              '<w:ind w:left="360" w:hanging="220"/>'))
        elif isinstance(b, Table):
            self.table(b)
        elif isinstance(b, Figure):
            self.figure(b)
        elif isinstance(b, PageBreak):
            self.body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
        elif isinstance(b, TOC):
            self.body.append(_p("Contents", before=0, after=160, size_hp=HEAD_HP, color=INK, bold=True))
            self.body.append(
                '<w:p><w:pPr><w:pStyle w:val="BodyText"/></w:pPr>'
                '<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
                '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
                '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
                '<w:r><w:t xml:space="preserve">Contents: in Word, right-click here and choose Update Field (F9).</w:t></w:r>'
                '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')

    def heading(self, b: Heading) -> None:
        if b.level == 3:
            self.body.append(_p(b.text, before=160, after=60, keep_next=True, bold=True, size_hp=BODY_HP, color=INK))
            return
        if not b.toc:          # cover-page heading: the template's look, but kept out of Word's contents
            self.body.append(_p(b.text, before=300, after=100, keep_next=True, bold=True, size_hp=HEAD_HP, color=INK))
            return
        num = ""
        if b.numbered:
            ilvl = 0 if b.level == 1 else 1
            tab = 360 if b.level == 1 else 560
            num = (f'<w:numPr><w:ilvl w:val="{ilvl}"/><w:numId w:val="1"/></w:numPr>'
                   f'<w:tabs><w:tab w:val="left" w:pos="{tab}"/></w:tabs>')
            ind = f'<w:ind w:left="{tab}" w:hanging="{tab}"/>'
        else:
            ind = '<w:ind w:left="0" w:firstLine="0"/>'
        before = 300 if b.level == 1 else 240        # template: sub-sections use the same 16 pt Heading 1 style
        self.body.append(
            f'<w:p><w:pPr><w:pStyle w:val="Heading1"/><w:keepNext/><w:keepLines/>{num}'
            f'<w:spacing w:before="{before}" w:after="100"/>{ind}</w:pPr>'
            f'{_runs(b.text, size_hp=HEAD_HP, color=INK)}</w:p>')

    def para(self, b: Para) -> None:
        if b.style == "Title":
            self.body.append(_p(b.text, style="Title", before=200, after=80, align=b.align))
        elif b.style == "Subtitle":
            self.body.append(_p(b.text, before=40, after=160, size_hp=BODY_HP, color=INK, bold=True, align=b.align))
        elif b.style == "Prompt":
            self.body.append(_p(b.text, before=60, after=60, size_hp=19, color="595959", italic=True,
                                keep_next=b.keep_next))
        elif b.style == "Small":
            self.body.append(_p(b.text, before=20, after=60, size_hp=18, align=b.align, keep_next=b.keep_next))
        else:
            self.body.append(_p(b.text, before=60, after=100, size_hp=BODY_HP, color=INK, align=b.align,
                                keep_next=b.keep_next))

    def table(self, t: Table) -> None:
        if t.caption:
            self.body.append(_p(t.caption, before=160, after=60, size_hp=18, italic=True, keep_next=True))
        n = len(t.header)
        wts = t.widths or [1.0] * n
        cols = [int(TEXT_W_DXA * w / sum(wts)) for w in wts]
        cols[-1] += TEXT_W_DXA - sum(cols)
        hp = int(round(t.font_size * 2))
        grid = "".join(f'<w:gridCol w:w="{c}"/>' for c in cols)
        bd = '<w:{0} w:val="single" w:sz="8" w:space="0" w:color="CCCCCC"/>'      # template: 1 pt light grey, no fill
        borders = "".join(bd.format(s) for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
        rows = []

        keep = len(t.rows) <= KEEP_ROWS          # short tables stay on one page: keep-with-next on all but the last row

        def cell(txt, w, header=False, bold=False, kn=False):
            paras = "".join(_p(line, style="TableParagraph", before=20, after=20, size_hp=hp, color=INK,
                               bold=header or bold, keep_next=kn) for line in str(txt).split("\n"))
            return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{paras}</w:tc>')

        rows.append('<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' +
                    "".join(cell(h, c, header=True, kn=True) for h, c in zip(t.header, cols)) + "</w:tr>")
        for k, r in enumerate(t.rows):
            kn = keep and k < len(t.rows) - 1
            rows.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>' +
                        "".join(cell(v, c, bold=(t.bold_first_col and j == 0), kn=kn)
                                for j, (v, c) in enumerate(zip(r, cols))) + "</w:tr>")
        self.body.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{TEXT_W_DXA}" w:type="dxa"/><w:tblBorders>{borders}</w:tblBorders>'
            '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="30" w:type="dxa"/><w:left w:w="70" w:type="dxa"/>'
            '<w:bottom w:w="30" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar></w:tblPr>'
            f'<w:tblGrid>{grid}</w:tblGrid>{"".join(rows)}</w:tbl>')
        self.body.append(_p("", before=0, after=60, size_hp=12))

    def figure(self, f: Figure) -> None:
        rid, w, h = self.image(f.path)
        win = min(f.width_in, TEXT_W_DXA / 1440)
        hin = win * h / w
        if hin > MAX_H_IN:
            win, hin = win * MAX_H_IN / hin, MAX_H_IN
        cx, cy = int(win * EMU), int(hin * EMU)
        self.pic_id += 1
        pid = self.pic_id
        drawing = (
            f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{pid}" name="Picture {pid}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
            f'<pic:nvPicPr><pic:cNvPr id="{pid}" name="fig{pid}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            '</wp:inline></w:drawing>')
        self.body.append('<w:p><w:pPr><w:pStyle w:val="BodyText"/><w:keepNext/>'
                         '<w:spacing w:before="160" w:after="40"/><w:jc w:val="center"/></w:pPr>'
                         f'<w:r>{drawing}</w:r></w:p>')
        self.body.append(_p(f.caption, before=20, after=200, size_hp=18, italic=True))


def build_docx(blocks, template: Path, out: Path) -> None:
    tz = zipfile.ZipFile(template)
    tdoc = tz.read("word/document.xml").decode("utf8")
    sect = re.findall(r"<w:sectPr>.*?</w:sectPr>", tdoc, flags=re.S)[0]
    sect = sect.replace('<w:type w:val="continuous"/>', "")
    d = _Doc()
    for b in blocks:
        d.add(b)
    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document {NS}><w:body>'
                + "".join(d.body) + sect + "</w:body></w:document>")
    rels = tz.read("word/_rels/document.xml.rels").decode("utf8")
    extra = "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                    f'relationships/image" Target="{tgt}"/>' for rid, tgt in d.rels)
    rels = rels.replace("</Relationships>", extra + "</Relationships>")
    ct = tz.read("[Content_Types].xml").decode("utf8")
    for ext, mime in (("png", "image/png"), ("jpeg", "image/jpeg")):
        if f'Extension="{ext}"' not in ct:
            ct = ct.replace("</Types>", f'<Default Extension="{ext}" ContentType="{mime}"/></Types>')
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for item in tz.infolist():
            if item.filename.endswith("/"):
                continue
            if item.filename == "word/document.xml":
                z.writestr(item.filename, document)
            elif item.filename == "word/_rels/document.xml.rels":
                z.writestr(item.filename, rels)
            elif item.filename == "[Content_Types].xml":
                z.writestr(item.filename, ct)
            else:
                z.writestr(item.filename, tz.read(item.filename))
        for name, data in d.media:
            z.writestr(f"word/media/{name}", data)
