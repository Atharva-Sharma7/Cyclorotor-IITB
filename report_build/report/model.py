"""Content model shared by the .docx writer and the HTML twin.

Inline markup in any text: **bold**, *italic*, ^{superscript}, _{subscript}."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Union


@dataclass
class Heading:
    text: str
    level: int = 1            # 1 = section ("5."), 2 = sub-section ("5.1"), 3 = run-in bold heading (unnumbered)
    numbered: bool = True
    toc: bool = True          # False: same look, but not a Word heading and not listed in the contents (cover page)


@dataclass
class Para:
    text: str
    style: str = "BodyText"   # BodyText | Prompt (template lead-in, italic grey) | Small | Title | Subtitle
    align: str | None = None  # None | "center"
    keep_next: bool = False


@dataclass
class Bullets:
    items: list[str]


@dataclass
class Table:
    header: list[str]
    rows: list[list[str]]
    widths: list[float] | None = None     # relative column weights
    caption: str | None = None            # placed above the table
    font_size: float = 8.5
    bold_first_col: bool = False


@dataclass
class Figure:
    path: str
    width_in: float
    caption: str                          # full caption text, starting "Figure x.y."
    fig_id: str = ""


@dataclass
class PageBreak:
    pass


@dataclass
class TOC:
    pass


Block = Union[Heading, Para, Bullets, Table, Figure, PageBreak, TOC]


@dataclass
class Run:
    text: str
    bold: bool = False
    italic: bool = False
    sup: bool = False
    sub: bool = False


_TOK = re.compile(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|\^\{[^}]*\}|_\{[^}]*\})")
# engineering symbols written plainly (U_T, k_P, e_eff, U_tip, ...) are set with a subscript automatically
_SYM = re.compile(r"(?<![\w.\\])([ekUCωφθε])_(eff|tip|cmd|T|P|z|j)(?!\w)")


_SUP = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+−"))
_SUB = dict(zip("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
# Arial (the template's body font on Windows) has no glyph for ₀, ⁺ or ⁻: set all such characters as real
# subscript / superscript runs instead
_SUP_RUN = re.compile("[" + "".join(_SUP) + "]+")
_SUB_RUN = re.compile("[" + "".join(_SUB) + "]+")


def parse_inline(text: str) -> list[Run]:
    runs: list[Run] = []
    text = _SUP_RUN.sub(lambda m: "^{" + "".join(_SUP[c] for c in m.group()) + "}", text)
    text = _SUB_RUN.sub(lambda m: "_{" + "".join(_SUB[c] for c in m.group()) + "}", text)
    text = _SYM.sub(lambda m: f"{m.group(1)}_{{{m.group(2)}}}", text)
    for part in _TOK.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            runs.append(Run(part[2:-2], bold=True))
        elif part.startswith("^{") and part.endswith("}"):
            runs.append(Run(part[2:-1], sup=True))
        elif part.startswith("_{") and part.endswith("}"):
            runs.append(Run(part[2:-1], sub=True))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            runs.append(Run(part[1:-1], italic=True))
        else:
            runs.append(Run(part))
    return runs


def plain(text: str) -> str:
    return "".join(r.text for r in parse_inline(text))


def heading_numbers(blocks: list[Block]) -> dict[int, str]:
    """Visible number of each numbered heading (index in blocks -> '5.' or '5.1'), as Word's numId 1 renders it."""
    out, n1, n2 = {}, 0, 0
    for i, b in enumerate(blocks):
        if isinstance(b, Heading) and b.numbered and b.level in (1, 2):
            if b.level == 1:
                n1 += 1; n2 = 0; out[i] = f"{n1}."
            else:
                n2 += 1; out[i] = f"{n1}.{n2}"
    return out
