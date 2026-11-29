"""Shared figure style for the fresh Stage 2 report: fonts, colour-blind-safe palette, save helper."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "figures"

# Okabe-Ito, colour-blind safe
PALETTE = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "vermillion": "#D55E00",
           "purple": "#CC79A7", "sky": "#56B4E9", "black": "#000000", "grey": "#7F7F7F", "ink": "#333333"}
# fixed categorical order, validated with the dataviz validator (light): high-contrast hues first;
# orange / purple / sky are below 3:1 on white, so they always carry a direct label or legend entry.
SERIES = [PALETTE[k] for k in ("blue", "vermillion", "green", "orange", "purple", "sky")]
CMAP_DIV = "RdBu_r"          # diverging, neutral midpoint (Cp, vorticity)
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

# sequential = one hue, light -> dark (speed); no rainbow
CMAP_SPEED = LinearSegmentedColormap.from_list("speed_blue", ["#F7FBFF", "#C6DBEF", "#6BAED6", "#2171B5", "#08306B", "#041B3A"])


def setup() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
        "axes.edgecolor": PALETTE["ink"], "axes.labelcolor": PALETTE["ink"], "xtick.color": PALETTE["ink"],
        "ytick.color": PALETTE["ink"], "axes.grid": True, "grid.color": "#DDDDDD", "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "figure.facecolor": "white", "savefig.facecolor": "white", "axes.prop_cycle": matplotlib.cycler(color=SERIES),
    })


import re  # noqa: E402

# plain-typed engineering symbols (U_T, k_P, e_eff, θ_max, C_p, U_tip, φ_T, ε_cmd, f_n ...) -> real subscripts,
# set in the regular text font (\mathregular) so the label font does not change
_SUBTOK = re.compile(r"(?<![\w$\\])([A-Za-zθφωεψ])_(eff|tip|max|cmd|[A-Za-z])(?![A-Za-z0-9_])")   # ² may follow


def mathsub(s: str) -> str:
    if not s or "$" in s or "_" not in s:
        return s
    return _SUBTOK.sub(lambda m: "$\\mathregular{" + m.group(1) + "_{" + m.group(2) + "}}$", s)


def save(fig, name: str, dpi: int = 220, subscripts: bool = True) -> Path:
    """Save to figures/<name>.png (max 2400 px wide) and close the figure.

    With subscripts=True every text in the figure gets mathsub (code-excerpt figures pass False)."""
    if subscripts:
        from matplotlib.text import Text
        for txt in fig.findobj(Text):
            new = mathsub(txt.get_text())
            if new != txt.get_text():
                txt.set_text(new)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    w_in = fig.get_size_inches()[0]
    dpi = min(dpi, int(2400 / w_in)) if w_in * dpi > 2400 else dpi
    out = FIG_DIR / f"{name}.png"
    fig.savefig(out, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return out
