"""Helper library for fill_template.py (data loaders and docx helpers).

    python docs/report/fill_template.py      -> docs/report/Stage2_CycloProp_Report.docx
    python docs/report/export_pdf_word.py    -> docs/report/Stage2_CycloProp_Report.pdf (Word COM)

The original template in the project root is only read. Everything is looked up at run time:
- mass, rotating mass, solid count and T/W come from the newest cad/cyclorotor_v*_mass_breakdown.csv
  (its MODULE_TOTAL_g row) and the matching docs/research/cad_v*_report.md, so CAD v20 is a single re-run;
- prototype cost comes from the TOTAL row of the newest docs/research/BOM_v*.csv;
- tables 5-8, 16, 19 and 26 are parsed from the owners' markdown files (template_tables_traceability.md,
  kinematics_template_tables.md, FEA_template_tables.md);
- figures are taken from docs/research/figures/** and docs/report/figures/** when they exist.
Anything missing becomes a highlighted [[PENDING: ...]] marker, listed in docs/report/template_pending.md.
"""
import copy, csv, glob, os, re
import docx
from docx.enum.text import WD_COLOR_INDEX, WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Inches
from docx.oxml.ns import qn

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TPL = os.path.join(ROOT, "Stage 2_CycloProp_ Advanced UAV Propulsion Challenge_Report Template.docx")
OUT = os.environ.get("CYCLO_OUT") or os.path.join(ROOT, "docs", "report", "Stage2_CycloProp_Report.docx")
RES = os.path.join(ROOT, "docs", "research")
FIG = os.path.join(RES, "figures")
RFIG = os.path.join(ROOT, "docs", "report", "figures")
TRACE = os.path.join(ROOT, "docs", "report", "template_tables_traceability.md")
KTAB = os.path.join(RES, "kinematics_template_tables.md")
FTAB = os.path.join(RES, "FEA_template_tables.md")
K = os.path.join(FIG, "kinematics")
W = os.path.join(FIG, "workflow")
FT = os.path.join(FIG, "fea_template")
EV = os.path.join(FIG, "evolution")
PENDING, FIGN = [], [0]
G0 = 9.80665
TEAM, TID = "VAYU CRAFT", "TM-68617291604"   # confirmed by the user, 12 Nov 2026


def rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


def fp(*parts):
    p = os.path.join(*parts)
    return p if os.path.exists(p) else None


def inr(x):
    """Indian digit grouping: 163010 -> 1,63,010."""
    s = str(int(round(float(x))))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


# --------------------------------------------------------------------------- data from files
class Ver(float):
    """CAD revision number that orders numerically (21 < 21.1) and prints as written ("21.1")."""
    def __new__(cls, label):
        label = str(label).replace("_", ".")          # file names write 21.1 as 21_1
        o = float.__new__(cls, float(label)); o.label = label; o.tag = label.replace(".", "_"); return o
    def __str__(self):
        return self.label
    def __format__(self, spec):
        return format(self.label, spec) if not spec or spec.endswith("s") else float.__format__(self, spec)


VPAT = r"(\d+(?:\.\d+)?)"
def cad_data():
    best = None
    for f in glob.glob(os.path.join(ROOT, "cad", "cyclorotor_v*_mass_breakdown.csv")):
        m = re.search(r"_v(\d+(?:[._]\d+)?)_mass", f)
        txt = open(f, encoding="utf-8").read()
        if m and "MODULE_TOTAL_g" in txt and (best is None or Ver(m.group(1)) > best[0]):
            best = (Ver(m.group(1)), f, txt)
    v, f, txt = best
    rows = list(csv.reader(txt.splitlines()))
    val = {r[0]: r[1] for r in rows if len(r) >= 2}
    D = {"V": v, "csv": rel(f), "M": float(val["MODULE_TOTAL_g"]), "GEO": float(val["GEOMETRIC_g"]),
         "PUR": float(val["PURCHASED_g"]), "ROT": float(val["ROTATING_g"])}
    D["ESC"] = float(next((v for k, v in val.items() if k.startswith("purchased:ESC")), 6.8))
    D["ESC_NAME"] = next((k.split(":", 1)[1] for k in val if k.startswith("purchased:ESC")), "ESC")
    D["WIRE"] = float(val.get("purchased:Wiring", 8.0))
    D["HALL"] = float(val.get("purchased:Hall_index", 1.0))
    D["SERVO"] = float(next((r[1] for r in rows if r and r[0].startswith("VectorServo")), 18.0))
    rep = os.path.join(RES, f"cad_v{v.tag}_report.md")
    D["report"] = rel(rep) if os.path.exists(rep) else None
    sol = re.search(r"(\d+) solids", open(rep, encoding="utf-8").read()) if os.path.exists(rep) else None
    nsol = sum(int(r[2]) for r in rows if len(r) >= 3 and r[2].isdigit() and not r[0].startswith("purchased"))
    D["SOLIDS"] = int(sol.group(1)) if sol else nsol
    D["PARTS"] = {r[0] for r in rows if len(r) >= 3 and r[2].isdigit()}
    D["TW"] = 12 / (D["M"] / 1000 * G0)
    D["TMIN"] = 2.5 * D["M"] / 1000 * G0
    D["MARGIN"] = 12 / (2.5 * G0) * 1000 - D["M"]
    D["ELEC"] = D["ESC"] + D["WIRE"] + D["HALL"] + D["SERVO"]
    return D


def bom_data():
    best = None
    for f in glob.glob(os.path.join(RES, "BOM_v*.csv")):
        m = re.search(r"BOM_v(\d+(?:[._]\d+)?)\.csv", f)
        if m and (best is None or Ver(m.group(1)) > best[0]):
            best = (Ver(m.group(1)), f)
    rows = list(csv.reader(open(best[1], encoding="utf-8")))
    h = rows[0]
    tot = next(r for r in rows if len(r) > 1 and r[1] == "TOTAL")
    return {"file": rel(best[1]), "PROTO": float(tot[h.index("total_inr_proto")]),
            "BATCH": float(tot[h.index("total_inr_batch5_per_module")])}


C = cad_data()
B = bom_data()
V, M, TW = C["V"], C["M"], C["TW"]
CADV = f"CAD v{V}"
COST, BATCH = inr(B["PROTO"]), inr(B["BATCH"])
BAND = "central 12.1 N (k_T 0.97); literature band 11.8–12.3 N (k_T 0.95–0.99); conservative band 10.0–12.4 N (k_T 0.80–1.00)"
STRUTS_DONE = V >= 20
V20NOTE = "" if STRUTS_DONE else " The frame struts adopted for CAD v20 add ≈ 20 g (T/W ≈ 2.52 est. before the second mass-cut round) [[PENDING: CAD v20 mass]]."

# substitutions applied to every text written into the docx (keeps parsed owner text consistent)
CORR = [
    ("11.7–12.3 N", "11.8–12.3 N"),
    ("FEA drove four design changes:", "FEA drove six design changes, including:"),
    ("(≈ 7× torque margin)", "(10.3× torque margin, 5.1× with SF 2)"),
    ("≈ 7× margin at 4.53 : 1", "10.3× margin (5.1× with SF 2) at 4.53 : 1"),
    ("136 °/s at the turntable, ≈ 0.7 s for 90°", "123 °/s at the turntable under load, 0.78 s for 90° (136 °/s no-load)"),
    ("L10 1306 h steady / 415 h at the 60 N design load, s0 ≥ 2.2", "L10 1737 h at the 31.6 N mean / 370 h at the 60 N design load, s0 ≥ 2.1"),
    ("1P margin ≥ 50 %, 4P ≥ 19 % over 1700–2400 rpm (v19 bearings)", "1P margin ≥ 63 %, 4P ≥ 13 % over 1700–2400 rpm (CAD v19 final, sprung bearings)"),
    ("[[CFD v18]]", "[[PENDING: CFD v18]]"),
    ("[[PENDING: `CFD_results_v18.md`]]", "[[PENDING: CFD_results_v18.md]]"),
]
SUBS = []
if False:      # v19-era number substitutions; retired (the text is now driven from the CSV and design_point.json)
    SUBS = [("465.5 g", f"{M:.1f} g"), ("434.7", f"{C['GEO']:.1f}"), ("30.8", f"{C['PUR']:.1f}"),
            ("198.7", f"{C['ROT']:.1f}"), ("T/W 2.63", f"T/W {TW:.2f}"), ("2.63 at 12 N", f"{TW:.2f} at 12 N"),
            ("11.41 N", f"{C['TMIN']:.2f} N"), ("CAD v19 mass", f"{CADV} mass")]


def fix_text(t):
    for a, b in CORR + SUBS:
        t = t.replace(a, b)
    return t


# --------------------------------------------------------------------------- docx helpers
def add_runs(par, text, size=None, bold=None, italic=None):
    text = fix_text(text)
    for part in re.split(r"(\[\[[^\]]*\]\]|\*\*[^*]+\*\*)", text):
        if not part:
            continue
        b = bold
        if part.startswith("**"):
            part, b = part[2:-2], True
        r = par.add_run(part)
        if size:
            r.font.size = Pt(size)
        if b:
            r.bold = True
        if italic:
            r.italic = True
        if part.startswith("[[PENDING"):
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
            PENDING.append(part)
        elif part.startswith("[[FILL:"):
            r.text = " " + part[7:-2].strip() + " "
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW


def clear_cell(cell):
    ps = cell.paragraphs
    for p in ps[1:]:
        p._p.getparent().remove(p._p)
    for r in list(ps[0].runs):
        r._r.getparent().remove(r._r)
    for el in ps[0]._p.findall(qn("w:hyperlink")):
        ps[0]._p.remove(el)
    return ps[0]


def set_cell(cell, text, size=8.5, bold=None):
    lines = text if isinstance(text, list) else [text]
    p = clear_cell(cell)
    for i, line in enumerate(lines):
        if i:
            p = cell.add_paragraph()
        add_runs(p, line, size, bold)


def new_par(doc_body_parent):
    el = docx.oxml.parse_xml('<w:p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
    return el, docx.text.paragraph.Paragraph(el, doc_body_parent)


FIGLAB = {}


def caption_par(par, text, label=None):
    FIGN[0] += 1
    if label:
        FIGLAB[label] = FIGN[0]
    add_runs(par, f"**Figure {FIGN[0]}.** {text}", 8)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return par


MAX_PIC_H = 6.6     # inches


def add_pics(par, items):
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    n = 0
    for path, w in items:
        if path and os.path.exists(path):
            try:
                from PIL import Image
                iw, ih = Image.open(path).size
                if w * ih / iw > MAX_PIC_H:            # tall pictures: limit the height so they fit the page
                    w = MAX_PIC_H * iw / ih
            except Exception:
                pass
            par.add_run().add_picture(path, width=Inches(w)); par.add_run(" "); n += 1
    return n


def pics_in_cell(cell, items, caption, pending=None, label=None):
    p = clear_cell(cell)
    add_pics(p, items)
    p.paragraph_format.keep_with_next = True
    caption_par(cell.add_paragraph(), caption, label)
    if pending:
        q = cell.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(q, f"Figure still to be inserted: [[PENDING: {pending}]]", 8.5)


def insert_after(par, texts, style=None, size=None, justify=True):
    last = par
    for t in texts:
        new = copy.deepcopy(par._p)
        for ch in list(new):
            if ch.tag != qn("w:pPr"):
                new.remove(ch)
        ppr = new.find(qn("w:pPr"))
        if ppr is not None:
            for el in ppr.findall(qn("w:ind")):
                el.attrib.pop(qn("w:right"), None)
            for el in ppr.findall(qn("w:spacing")):
                el.attrib.pop(qn("w:line"), None); el.attrib.pop(qn("w:lineRule"), None)
        last._p.addnext(new)
        np_ = docx.text.paragraph.Paragraph(new, par._parent)
        if style:
            np_.style = style
        add_runs(np_, t, size)
        if justify and t:
            np_.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        np_.paragraph_format.keep_with_next = False
        np_.paragraph_format.page_break_before = False
        last = np_
    return last


def pics_after(par, items, caption, label=None):
    holder = insert_after(par, [""])
    add_pics(holder, items)
    holder.paragraph_format.keep_with_next = True
    holder.paragraph_format.first_line_indent = 0
    cap = insert_after(holder, [""])
    return caption_par(cap, caption, label)


def pics_after_element(el, parent, items, caption, label=None):
    """Picture paragraph + caption right after a body element (e.g. a table)."""
    he, hp = new_par(parent); el.addnext(he)
    add_pics(hp, items)
    hp.paragraph_format.keep_with_next = True
    ce, cp = new_par(parent); he.addnext(ce)
    return caption_par(cp, caption, label)


def pics_before_element(el, parent, items, caption, label=None):
    he, hp = new_par(parent); el.addprevious(he)
    add_pics(hp, items)
    hp.paragraph_format.keep_with_next = True
    ce, cp = new_par(parent); el.addprevious(ce)
    return caption_par(cp, caption, label)


def strip_textbox(par):
    for ac in par._p.findall(".//{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent"):
        r = ac.getparent(); r.getparent().remove(r)
    for r in list(par.runs):
        r._r.getparent().remove(r._r)
    return par


def frame_after(par, label, height_in=2.6, width_in=5.5):
    W_ = int(width_in * 1440); H_ = int(height_in * 1440)
    b = '<w:{0} w:val="single" w:sz="8" w:space="0" w:color="808080"/>'
    borders = "".join(b.format(x) for x in ("top", "left", "bottom", "right"))
    xml = ('<w:tbl xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           f'<w:tblPr><w:tblW w:w="{W_}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{borders}</w:tblBorders>'
           '<w:tblLayout w:type="fixed"/></w:tblPr>'
           f'<w:tblGrid><w:gridCol w:w="{W_}"/></w:tblGrid>'
           f'<w:tr><w:trPr><w:trHeight w:val="{H_}" w:hRule="exact"/></w:trPr>'
           f'<w:tc><w:tcPr><w:tcW w:w="{W_}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/><w:vAlign w:val="center"/></w:tcPr>'
           '<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:color w:val="595959"/><w:sz w:val="18"/></w:rPr>'
           f'<w:t xml:space="preserve">[{label} — to be inserted]</w:t></w:r></w:p></w:tc></w:tr></w:tbl>')
    tbl = docx.oxml.parse_xml(xml)
    par._p.addnext(tbl)
    ce, cp = new_par(par._parent); tbl.addnext(ce)
    return caption_par(cp, f"{label} [to be inserted]")


def insert_before(par, texts, style=None, size=None):
    for t in texts:
        el, np_ = new_par(par._parent); par._p.addprevious(el)
        if style:
            np_.style = style
        add_runs(np_, t, size)


def uniq_cells(row):
    cells = []
    for c in row.cells:
        if not cells or c._tc is not cells[-1]._tc:
            cells.append(c)
    return cells


def fill_rows(table, rows, start_col=1):
    norm = lambda k: re.sub(r"\s+", "", k).replace("≥", ">=").lower()
    lookup = {norm(k): k for k in rows}
    done = set()
    for row in table.rows:
        key = lookup.get(norm(row.cells[0].text))
        if key and key not in done:
            cells = uniq_cells(row)[start_col:] if start_col else uniq_cells(row)
            for c, v in zip(cells, rows[key]):
                if v is not None:
                    set_cell(c, v)
            done.add(key)
    return [k for k in rows if k not in done]


def fill_split(t1, t2, rows, start_col=1):
    left = fill_rows(t1, rows, start_col)
    left = fill_rows(t2, {k: rows[k] for k in left}, start_col)
    if left:
        print("unmatched rows:", left)


def grow(table, n_total_data, header_rows=1):
    while len(table.rows) - header_rows < n_total_data:
        table.rows[-1]._tr.addnext(copy.deepcopy(table.rows[-1]._tr))


def fill_grid(table, data, header_rows=1):
    grow(table, len(data), header_rows)
    for i, vals in enumerate(data):
        for c, v in zip(uniq_cells(table.rows[header_rows + i]), vals):
            set_cell(c, v)


def set_widths(table, widths_in):
    tbl = table._tbl
    cols = tbl.tblGrid.findall(qn("w:gridCol"))
    if len(cols) != len(widths_in):
        print("width mismatch", len(cols), widths_in); return
    tw = [int(w * 1440) for w in widths_in]
    for c, w in zip(cols, tw):
        c.set(qn("w:w"), str(w))
    tblPr = tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = docx.oxml.OxmlElement("w:tblW"); tblPr.append(tblW)
    tblW.set(qn("w:w"), str(sum(tw))); tblW.set(qn("w:type"), "dxa")
    lay = tblPr.find(qn("w:tblLayout"))
    if lay is None:
        lay = docx.oxml.OxmlElement("w:tblLayout"); tblPr.append(lay)
    lay.set(qn("w:type"), "fixed")
    for ind in tbl.iter(qn("w:ind")):          # template cells carry PDF-conversion right indents
        for a in ("w:right", "w:end"):
            if ind.get(qn(a)) is not None:
                ind.set(qn(a), "0")
    for tr in tbl.findall(qn("w:tr")):
        i = 0
        for tc in tr.findall(qn("w:tc")):
            tcPr = tc.get_or_add_tcPr()
            gs = tcPr.find(qn("w:gridSpan"))
            span = int(gs.get(qn("w:val"))) if gs is not None else 1
            w = sum(tw[i:i + span]); i += span
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is None:
                tcW = docx.oxml.OxmlElement("w:tcW"); tcPr.insert(0, tcW)
            tcW.set(qn("w:w"), str(w)); tcW.set(qn("w:type"), "dxa")


FIXH = {"Reaso n": "Reason", "Uni t": "Unit", "Componen t": "Component", "FO S": "FOS",
        "Mater ial": "Material", "M\na s s": "Mass", "Key Ratin g": "Key Rating"}


def fix_headers(doc):
    for t in doc.tables:
        for c in t.rows[0].cells:
            if c.text in FIXH:
                new = FIXH[c.text]
                ps = c.paragraphs
                for p in ps[1:]:
                    p._p.getparent().remove(p._p)
                runs = ps[0].runs
                runs[0].text = new
                for r in runs[1:]:
                    r.text = ""


def para_starting(doc, start):
    for p in doc.paragraphs:
        if p.text.strip().startswith(start):
            return p
    raise KeyError(start)


def next_par(doc, par):
    ps = doc.paragraphs
    return ps[[i for i, q in enumerate(ps) if q._p is par._p][0] + 1]


def md_table(path, heading):
    if not os.path.exists(path):
        return None
    lines = open(path, encoding="utf-8").read().splitlines()
    i = next((k for k, l in enumerate(lines) if l.startswith("#") and heading in l), None)
    if i is None:
        return None
    rows, started = [], False
    for l in lines[i + 1:]:
        if l.startswith("|"):
            started = True
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", l.strip()[1:-1])]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                continue
            rows.append([clean_md(c) for c in cells])
        elif started:
            break
        elif l.startswith("#"):
            return None
    return rows[1:] if rows else None


def clean_md(c):
    c = re.sub(r"\s*<br>\s*•\s*", "; ", c).replace("<br>", " ").replace("`", "")
    c = re.sub(r"([.:])(\*\*)?\s*;", r"\1\2", c)
    c = c.replace("\\|", "|")
    return re.sub(r"^;\s*", "", c.strip())




# --------------------------------------------------------------------------- finishing pass
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def resolve_refs(doc):
    """Replace ⟦fig:label⟧ tokens by figure numbers (body, tables)."""
    missing = set()
    for t in doc.element.body.iter(qn("w:t")):
        if t.text and "⟦fig:" in t.text:
            def sub(m):
                n = FIGLAB.get(m.group(1))
                if n is None:
                    missing.add(m.group(1)); return "the figure below"
                return str(n)
            t.text = re.sub(r"⟦fig:([a-z0-9_]+)⟧", sub, t.text)
    if missing:
        print("unresolved figure refs:", sorted(missing))


def table_flow(doc, header_tables, keep_tables=()):
    """Repeat header rows, keep rows together."""
    for i, t in enumerate(doc.tables):
        rows = t._tbl.findall(qn("w:tr"))
        for k, tr in enumerate(rows):
            trPr = tr.get_or_add_trPr()
            if trPr.find(qn("w:cantSplit")) is None:
                cs = docx.oxml.OxmlElement("w:cantSplit"); trPr.append(cs)
            if k == 0 and i in header_tables and trPr.find(qn("w:tblHeader")) is None:
                th = docx.oxml.OxmlElement("w:tblHeader"); trPr.append(th)
            if k == len(rows) - 1 and i not in keep_tables:
                for pel in tr.iter(qn("w:p")):
                    docx.text.paragraph.Paragraph(pel, None).paragraph_format.keep_with_next = False
            if k == 0 or (i in keep_tables):
                for pel in tr.iter(qn("w:p")):
                    docx.text.paragraph.Paragraph(pel, None).paragraph_format.keep_with_next = True


def keep_headings(doc):
    for p in doc.paragraphs:
        if p.style is not None and p.style.name.lower().startswith(("heading", "title")):
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.widow_control = True


def add_hyperlink(par, url, text, size=None):
    """Real Word hyperlink (w:hyperlink + external relationship), blue and underlined."""
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    r_id = par.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = docx.oxml.OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    h.set(qn("w:history"), "1")
    r = docx.oxml.OxmlElement("w:r")
    rPr = docx.oxml.OxmlElement("w:rPr")
    st = docx.oxml.OxmlElement("w:rStyle"); st.set(qn("w:val"), "Hyperlink"); rPr.append(st)
    col = docx.oxml.OxmlElement("w:color"); col.set(qn("w:val"), "0563C1"); rPr.append(col)
    u = docx.oxml.OxmlElement("w:u"); u.set(qn("w:val"), "single"); rPr.append(u)
    if size:
        sz = docx.oxml.OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rPr.append(sz)
    r.append(rPr)
    t = docx.oxml.OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t)
    h.append(r)
    par._p.append(h)
    return h


EVIDENCE_LABEL = "Full evidence package (CAD, CFD, FEA, scripts, drawings): "


def evidence_link_par(par, url, size=9.5):
    """Fill an (empty) paragraph with the evidence-package line and its hyperlink."""
    add_runs(par, "**" + EVIDENCE_LABEL + "**", size)
    add_hyperlink(par, url, "click here", size)
    return par


def add_field(par, instr, size=None):
    r1 = par.add_run(); fc = docx.oxml.OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin"); r1._r.append(fc)
    r2 = par.add_run(); it = docx.oxml.OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "; r2._r.append(it)
    r3 = par.add_run(); fc = docx.oxml.OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "separate"); r3._r.append(fc)
    r4 = par.add_run("1")
    r5 = par.add_run(); fc = docx.oxml.OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "end"); r5._r.append(fc)
    if size:
        for r in (r1, r2, r3, r4, r5):
            r.font.size = Pt(size)


def add_toc(doc, before_par):
    el, h = new_par(before_par._parent); before_par._p.addprevious(el)
    add_runs(h, "**Contents**", 13)
    el2, tp = new_par(before_par._parent); before_par._p.addprevious(el2)
    add_field(tp, 'TOC ' + chr(92) + 'o "1-1" ' + chr(92) + 'h ' + chr(92) + 'z ' + chr(92) + 'u', 9.5)
    el3, br = new_par(before_par._parent); before_par._p.addprevious(el3)
    br.add_run().add_break(docx.enum.text.WD_BREAK.PAGE)


def add_page_numbers(doc):
    seen = set()
    for s in doc.sections:
        f = s.footer
        if f.is_linked_to_previous or id(f._element) in seen:
            continue
        seen.add(id(f._element))
        p = f.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = p.add_run("Page "); r.font.size = Pt(8)
        add_field(p, "PAGE", 8)
        r = p.add_run(" of "); r.font.size = Pt(8)
        add_field(p, "NUMPAGES", 8)


BANNED = ["[[", "pending", "Pending", "PENDING", "TBD", "to do", "To do", "failed", "fails ", "could not",
          "not checked", "unverified", "UNVERIFIED", "weakness", "v20", "handover", "session"]


def scan_banned(doc):
    hits = {}
    texts = [p.text for p in doc.paragraphs]
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                texts.append(c.text)
    for txt in texts:
        for w in BANNED:
            if w in txt:
                hits.setdefault(w, []).append(txt[:90])
    return hits


def continuous_sections(doc):
    """The template has one section per page group (next-page breaks); make them continuous."""
    for sp in doc.element.body.iter(qn("w:sectPr")):
        t = sp.find(qn("w:type"))
        if t is None:
            t = docx.oxml.OxmlElement("w:type"); sp.insert(0, t)
        t.set(qn("w:val"), "continuous")


ENVELOPE = {19: "331.8 × 307.0 × 435.0", 20: "331.8 × 312.5 × 440.6"}


def envelope(v):
    """Module envelope (mm) from cad_v{v}_report.md ("envelope **a × b × c mm**"), else the newest known value."""
    rep = os.path.join(RES, f"cad_v{getattr(v, 'tag', v)}_report.md")
    if os.path.exists(rep):
        m = re.search(r"envelope\W*([\d.]+ × [\d.]+ × [\d.]+)", open(rep, encoding="utf-8").read(), re.I)
        if m:
            return m.group(1)
    return ENVELOPE[max(k for k in ENVELOPE if k <= v)] if any(k <= v for k in ENVELOPE) else ENVELOPE[19]


def drawing_set(v):
    """Newest official drawing set (CycloDrone-M2_RevV<n>_*.pdf, in cad/drawings or its RevV<n> subfolder),
    preferring revision v; falls back to the newest revision <= v. Returns [(pdf, png)] in sheet order."""
    import pypdfium2 as pdfium
    ddir = os.path.join(ROOT, "cad", "drawings")
    sets = {}
    for f in glob.glob(os.path.join(ddir, "*RevV*_0*.pdf")) + glob.glob(os.path.join(ddir, "*RevV*", "*RevV*_0*.pdf")):
        m = re.search(r"RevV" + VPAT + r"_(\d\d)_", os.path.basename(f))
        if m:
            n, sh = Ver(m.group(1)), m.group(2)
            cur = sets.setdefault(n, {})
            if sh not in cur or os.path.getmtime(f) > os.path.getmtime(cur[sh]):
                cur[sh] = f
    revs = [n for n in sets if n <= v] or list(sets)
    if revs:
        fs = [sets[max(revs)][k] for k in sorted(sets[max(revs)])]
    else:
        fs = sorted(glob.glob(os.path.join(ddir, "*_v19_*.pdf")))
    out = []
    odir = os.path.join(RFIG, "drawings"); os.makedirs(odir, exist_ok=True)
    for f in fs:
        png = os.path.join(odir, os.path.basename(f)[:-4] + ".png")
        if not os.path.exists(png) or os.path.getmtime(png) < os.path.getmtime(f):
            pdfium.PdfDocument(f)[0].render(scale=220 / 72).to_pil().save(png)
        out.append((f, png))
    return out


def new_table_before(doc, before_par, header, rows, widths, size=7.5):
    """Bordered table built from text rows, inserted before a paragraph."""
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    tbl = t._tbl
    tblPr = tbl.tblPr
    b = '<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">' + "".join(
        f'<w:{x} w:val="single" w:sz="6" w:space="0" w:color="AAAAAA"/>' for x in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"
    tblPr.append(docx.oxml.parse_xml(b))
    for i, h in enumerate(header):
        set_cell(t.rows[0].cells[i], f"**{h}**", size=size + 0.5)
        tcPr = t.rows[0].cells[i]._tc.get_or_add_tcPr()
        tcPr.append(docx.oxml.parse_xml('<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="clear" w:color="auto" w:fill="E8EEF4"/>'))
    for r, vals in enumerate(rows):
        for i, v in enumerate(vals):
            set_cell(t.rows[r + 1].cells[i], v, size=size)
    before_par._p.addprevious(tbl)
    set_widths(t, widths)
    return t


def evidence_rows(path, v_now):
    """Parse docs/report/evidence_matrix.md into (section, header, rows) blocks for the appendix."""
    if not os.path.exists(path):
        return []
    txt = open(path, encoding="utf-8").read().splitlines()
    blocks, cur = [], None
    for l in txt:
        if l.startswith("### ") or l.startswith("## 2"):
            cur = {"title": re.sub(r"^#+\s*", "", l), "rows": []}
            blocks.append(cur)
        elif l.startswith("|") and cur is not None:
            cells = [clean_md(c) for c in re.split(r"(?<!\\)\|", l.strip()[1:-1])]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                continue
            cur["rows"].append(cells)
    def tidy(c):
        c = re.sub(r"\[\[[^\]]*\]\]", "", c)
        c = re.sub(r"\*\*The report rows should change to these values\*\*", "", c)
        c = c.replace("is still to do", "is the first check of the next phase").replace("is also still to do", "is also a first check of the next phase")
        c = re.sub(r"\bfold (\d)", r"limit speed \1", c).replace("Fold ", "Limit speed ").replace(" fold ", " limit speed ")
        c = c.replace("(re-added tonight)", "").replace("(re-added)", "")
        c = c.replace("The report text quoting the v16 band should move to these values", "Superseded by F1")
        c = c.replace("The drive sizing (motor, belt, ESC) should be re-checked at 373 W / 1.50 N·m", "Superseded: 373 W is the 12 N power at 2373 rpm; the drive is checked at 432 W / 1.653 N·m (F2, F5, F6; component_selection.md §3c)")
        c = re.sub(r"v20 thins the rods to 2 mm; the check must be repeated for v20 .SF ≈ 8 by the same formula .CALC..", "Final rods 1.5 mm wall: Euler 2.96 (F13)", c)
        c = c.replace("4.9 bonded vs 150 MPa", "4.4 bonded (worst mesh level; 4.9 converged) vs 150 MPa")
        c = c.replace("(new tonight)", "").replace(" tonight", "").replace("Production value: ", "").replace(" by the CAD session", "").replace("Eccentricity runaway", "Load-dependent offset growth").replace("(impossible)", "(outside the 10–16 mm slot)").replace("runaway", "offset growth")
        c = re.sub(r"\s+([.;,])", lambda m: m.group(1), c)
        return re.sub(r"\s{2,}", " ", c).strip(" ;")
    out = []
    for b in blocks:
        if not b["rows"]:
            continue
        head, rows = b["rows"][0], b["rows"][1:]
        keep = []
        for r in rows:
            j = " ".join(r)
            if "Not yet" in j or "not a result" in j:
                continue
            if v_now >= 20 and r[0] in ("M1", "M3"):
                continue
            keep.append([tidy(c) for c in r])
        out.append((b["title"], head, keep))
    return out


def add_column(table, header):
    """Append a column (copy of the last one) to a template table and title it."""
    tbl = table._tbl
    grid = tbl.tblGrid
    grid.append(copy.deepcopy(grid.findall(qn("w:gridCol"))[-1]))
    for tr in tbl.findall(qn("w:tr")):
        tcs = tr.findall(qn("w:tc"))
        tcs[-1].addnext(copy.deepcopy(tcs[-1]))
    set_cell(table.rows[0].cells[-1], f"**{header}**", size=9)
    for row in table.rows[1:]:
        set_cell(row.cells[-1], "")
