"""Small python-docx helpers shared by the two report builders."""
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

HEAD_FILL = "D9E2F3"


def shade(cell, fill=HEAD_FILL):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell(cell, text, bold=False, size=9, align=None, italic=False):
    """replace a cell's text, keeping its first paragraph's style; '**x**' segments are bold"""
    paras = cell.paragraphs
    for p in paras[1:]:
        p._p.getparent().remove(p._p)
    p = paras[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    for k, line in enumerate(str(text).split("\n")):
        if k:
            p = cell.add_paragraph()
        parts = line.split("**")
        for i, seg in enumerate(parts):
            if not seg:
                continue
            r = p.add_run(seg)
            r.bold = bold or (i % 2 == 1)
            r.italic = italic
            r.font.size = Pt(size)
        if align is not None:
            p.alignment = align
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.space_before = Pt(1)


def add_table(doc, rows, widths_cm=None, header=True, size=9, style="Table Grid"):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    try:
        t.style = style
    except Exception:
        pass
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            set_cell(c, val, bold=(header and i == 0), size=size)
            if header and i == 0:
                shade(c)
            if widths_cm:
                c.width = Cm(widths_cm[j])
    if header:
        tr = t.rows[0]._tr
        trPr = tr.get_or_add_trPr()
        h = OxmlElement("w:tblHeader")
        h.set(qn("w:val"), "true")
        trPr.append(h)
    return t


def para(doc_or_cell, text, size=10.5, bold=False, italic=False, align=None, after=4, style=None):
    p = doc_or_cell.add_paragraph(style=style) if style else doc_or_cell.add_paragraph()
    parts = str(text).split("**")
    for i, seg in enumerate(parts):
        if seg:
            r = p.add_run(seg)
            r.bold = bold or (i % 2 == 1)
            r.italic = italic
            r.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    return p


def caption(doc, text, size=9):
    p = para(doc, text, size=size, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
    return p


def picture(doc, path, width_cm=16.0):
    doc.add_picture(str(path), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.keep_with_next = True


def move_after(anchor_el, new_el):
    """move an element (table or paragraph XML) to sit right after anchor_el"""
    anchor_el.addnext(new_el)
    return new_el
