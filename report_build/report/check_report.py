"""Integrity checker for the report blocks: check(blocks, sources_md) -> list of problems (empty = clean).

- banned stale values (PLAN Global Constraints / DESIGN section 3);
- numeric whitelist: every T/W, mass (g), thrust (N) and power (W) figure printed must be one that facts.py holds;
- figures: file exists, numbered in order, referenced in the text, every reference resolves, SOURCES.md row checked.
CLI: python report/check_report.py  (exit 1 on problems)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import facts as F  # noqa: E402
from report.model import Bullets, Figure, Heading, Para, Table, plain  # noqa: E402

BANNED = [
    (r"343\.4\s*W", "stale power 343.4 W"),
    (r"505\.1\s*g", "stale mass 505.1 g"),
    (r"\b2\.937\b", "stale T/W 2.937"),
    (r"\b2\.642\b", "stale T/W 2.642"),
    (r"2480\s*±\s*25", "stale band 2480 ± 25"),
    (r"81\.6\s*%", "stale throttle 81.6 %"),
    (r"\b2\.1\s*×", "stale actuator margin 2.1×"),
    (r"\b10\.2\s*%", "stale vibration margin 10.2 %"),
    (r"\b1\.63\b", "stale crank factor 1.63"),
    (r"\b2\.96\b", "stale rod factor 2.96"),
    (r"(?i)every part passes", "claim 'every part passes'"),
    (r"within\s*±\s*5\s*%", "claim 'within ±5 % of two measured rotors'"),
    (r"(?i)(\bFM\b|figure of merit)[^.]{0,40}?\b0\.(72|50)\b", "stale FM 0.72 / 0.50"),
    (r"\b14 Nov\b", "stale date 14 Nov"),
]
NUM = r"\d+(?:\.\d+)?"
RE_G = re.compile(rf"(?<![\d.])({NUM})\s?g(?![A-Za-z/·²])")
RE_N = re.compile(rf"(?<![\d.])({NUM})\s?N(?![A-Za-z/·²])")
RE_W = re.compile(rf"(?<![\d.])({NUM})\s?W(?![A-Za-z/·²])")
RE_ACCEL = re.compile(r"\d+\s?g (?:sideways|lateral)")          # accelerations, not masses
RE_TW = re.compile(r"T/W((?:[^.;\n]|\.(?=\d)){0,45})")
RE_TWNUM = re.compile(r"(?<![\d.])([1-5]\.\d{1,3})(?![\d.])(?!\s?(?:g\b|N\b|W\b|%|mm|°|s\b|×|kg|A\b|V\b|rpm))")
ID = r"(?:\d{1,2}|[A-D])\.\d{1,2}"
RE_REF = re.compile(rf"Figures?\s+({ID}(?:\([a-z]\))?(?:\s*(?:,|-|–|and)\s*{ID}(?:\([a-z]\))?)*)")
TEMPLATE_BUILD_READY = ("Build-ready CAE-supported design", "Final Build-Ready Design Package",
                        "Final build-ready design package", "build-ready engineering decisions",
                        "Top three reasons why the design is considered build-ready")
NO_GLYPH = "∝"     # not in Arial and not mapped to a sub/superscript run by model.parse_inline
CLUTTER = [(r"§", "section sign"), (r"\[(?:CALC|M|FEA|CFD|LOM-1)[^\]]*\]", "source tag"), (r"--", "double dash")]
# user, 25 Nov: the background thesis (last reference) is named in the reference list and nowhere else
THESIS = re.compile(r"(?i)\bKareer\b|IIT\s*Bombay|\bIITB\b|\bDDP\b|study our figures follow")
# user, 25 Nov: "remove all the presubmission notes" (notes to the team or about the document's own upkeep)
# 26 Nov: finding codes of the 22 Nov audit (H19, C07 ...) point into a document that is not in the package
AUDIT_CODE = re.compile(r"(?i:audit)[^.;)]{0,14}?\b[HCM]\d{2}\b|\((?:[HCM]\d{2})(?:\s*[,/]\s*[HCM]\d{2})*\)")
PRESUB = [r"(?i)to be entered", r"(?i)submission note", r"(?i)\bthis template\b", r"(?i)to be attached",
          r"(?i)before signing", r"(?i)\bto be updated\b", r"(?i)being regenerated", r"(?i)\bto be quoted\b",
          r"(?i)not yet priced", r"(?i)\bTBD\b", r"(?i)placeholder"]


def _texts(blocks):
    """(where, text, is_caption, in_reference_list) for every piece of text, markup removed."""
    for i, b in enumerate(blocks):
        if isinstance(b, Heading):
            yield f"heading {i}", plain(b.text), False, False
        elif isinstance(b, Para):
            yield f"para {i}", plain(b.text), False, False
        elif isinstance(b, Bullets):
            for j, x in enumerate(b.items):
                yield f"bullet {i}.{j}", plain(x), False, False
        elif isinstance(b, Table):
            refs = "Reference / Source" in b.header
            if b.caption:
                yield f"table {i} caption", plain(b.caption), False, False
            for r, row in enumerate([b.header] + list(b.rows)):
                for c, v in enumerate(row):
                    yield f"table {i} r{r}c{c}", plain(str(v)), False, refs and r > 0
        elif isinstance(b, Figure):
            yield f"figure {b.fig_id}", plain(b.caption), True, False


def _allowed(pred) -> set[str]:
    out = set()
    for f in F.FACTS.values():
        if pred(f):
            out.update(m.lstrip("+") for m in re.findall(NUM, f.text))
    return out


def _whitelists():
    unit_in = lambda u, rx: (lambda f: f.unit == u or bool(re.search(rx, f.text)))  # noqa: E731
    g = _allowed(unit_in("g", rf"{NUM}\s?g\b"))
    n = _allowed(unit_in("N", rf"{NUM}\s?N\b")) | {"10"}
    w = _allowed(unit_in("W", rf"{NUM}\s?W\b"))
    tw = _allowed(lambda f: f.key.startswith("tw_") or f.key.startswith("S1_") and "TW" in f.key) | {"2.5"}
    return g, n, w, tw


def _expand(run: str) -> list[str]:
    ids = []
    parts = re.split(r"\s*(,|and|-|–)\s*", re.sub(r"\([a-z]\)", "", run))
    k = 0
    while k < len(parts):
        tok = parts[k]
        if re.fullmatch(ID, tok):
            if k + 2 < len(parts) and parts[k + 1] in ("-", "–") and re.fullmatch(ID, parts[k + 2]):
                pa, a = tok.split("."); pb, b = parts[k + 2].split(".")
                ids += [f"{pa}.{x}" for x in range(int(a), int(b) + 1)] if pa == pb else [tok, parts[k + 2]]
                k += 3
                continue
            ids.append(tok)
        k += 1
    return ids


def _sources_rows(sources_md: Path) -> dict[str, str]:
    rows = {}
    for line in Path(sources_md).read_text(encoding="utf-8").splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and cells[0].lower() != "file":
                rows[cells[0]] = cells[-1]
    return rows


def check(blocks, sources_md: Path) -> list[str]:
    probs: list[str] = []
    g_ok, n_ok, w_ok, tw_ok = _whitelists()
    texts = list(_texts(blocks))
    for i, b in enumerate(blocks):
        if isinstance(b, Para) and b.style == "Prompt":
            probs.append(f"para {i}: template prompt left in the report: '{plain(b.text)[:90]}'")
    for where, s, _cap, in_refs in texts:
        if not in_refs and THESIS.search(s):
            probs.append(f"{where}: names the reference thesis outside the reference list: '{s[:90]}'")
        for rx in PRESUB:
            for m in re.finditer(rx, s):
                probs.append(f"{where}: pre-submission note '{m.group()}': '{s[:90]}'")
        for c in NO_GLYPH:
            if c in s:
                probs.append(f"{where}: character {c} has no glyph in Arial (Word may show a box): '{s[:90]}'")
        for rx, msg in CLUTTER:
            for m in re.finditer(rx, s):
                probs.append(f"{where}: {msg} '{m.group()}' (user asked for these to be removed): '{s[:90]}'")
        for rx, msg in BANNED:
            if re.search(rx, s):
                probs.append(f"{where}: {msg}: '{s[:90]}'")
        for m in AUDIT_CODE.finditer(s):
            probs.append(f"{where}: audit finding code '{m.group()}' (the audit file is not in the package): '{s[:90]}'")
        for m in re.finditer(r"178\.8\s*W", s):
            if "orbital" not in s[max(0, m.start() - 40): m.end() + 40]:
                probs.append(f"{where}: 178.8 W without 'orbital': '{s[:90]}'")
        for sent in re.split(r"(?<=[.;])\s+", s):
            if re.search(r"(?i)build-ready", sent) and not re.search(r"not yet|after", sent) \
                    and not any(p in sent for p in TEMPLATE_BUILD_READY):
                probs.append(f"{where}: 'build-ready' without 'not yet' or 'after': '{sent[:90]}'")
        if re.search(r"\bvalidated\b", s) and not re.search(r"(?i)\b(not|no|never)\b[^.]{0,25}validated", s):
            probs.append(f"{where}: 'validated' used for a model result: '{s[:90]}'")
        s2 = RE_ACCEL.sub("", s)
        for rx, ok, unit in ((RE_G, g_ok, "g"), (RE_N, n_ok, "N"), (RE_W, w_ok, "W")):
            for m in rx.finditer(s2):
                if m.group(1) not in ok:
                    probs.append(f"{where}: {m.group(1)} {unit} is not a facts.py value: '{s[:90]}'")
        for m in RE_TW.finditer(s):
            for x in RE_TWNUM.findall(m.group(1)):
                if x not in tw_ok:
                    probs.append(f"{where}: T/W {x} is not a facts.py value: '{s[:90]}'")
    # figures
    figs = [b for b in blocks if isinstance(b, Figure)]
    ids = [f.fig_id for f in figs]
    rows = _sources_rows(sources_md)
    for f in figs:
        p = Path(f.path)
        if not p.exists():
            probs.append(f"figure {f.fig_id}: file missing {p}")
        if not rows.get(p.name):
            probs.append(f"figure {f.fig_id}: {p.stem} has no checked row in SOURCES.md")
        if not plain(f.caption).startswith(f"Figure {f.fig_id}."):
            probs.append(f"figure {f.fig_id}: caption does not start with 'Figure {f.fig_id}.'")
    seen: dict[str, list[int]] = {}
    for fid in ids:
        pre, n = fid.split(".")
        seen.setdefault(pre, []).append(int(n))
    for pre, ns in seen.items():
        if ns != list(range(1, len(ns) + 1)):
            probs.append(f"figures {pre}.x out of order or with gaps: {', '.join(f'{pre}.{n}' for n in ns)}")
    refs = set()
    for where, s, cap, _refs in texts:
        if cap:
            continue
        for m in RE_REF.finditer(s):
            for r in _expand(m.group(1)):
                refs.add(r)
                if r not in ids:
                    probs.append(f"{where}: reference to missing Figure {r}")
    for fid in ids:
        if fid not in refs:
            probs.append(f"figure {fid}: not referenced in the text")
    return probs


if __name__ == "__main__":
    from report.content import build_blocks
    out = check(build_blocks(), ROOT / "SOURCES.md")
    print("\n".join(out) if out else "check: clean")
    sys.exit(1 if out else 0)
