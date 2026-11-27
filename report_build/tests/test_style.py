"""Figure labels: plain-typed engineering symbols are set as real subscripts when a figure is saved."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "figs"))

from style import mathsub  # noqa: E402


def test_symbols_become_mathtext_subscripts():
    assert mathsub("U_T 4.86 %") == r"$\mathregular{U_{T}}$ 4.86 %"
    assert mathsub("top pitch θ_max (°)") == r"top pitch $\mathregular{θ_{max}}$ (°)"
    assert mathsub("C_p = p / (½ ρ U_tip²)") == r"$\mathregular{C_{p}}$ = p / (½ ρ $\mathregular{U_{tip}}$²)"


def test_paths_code_and_existing_math_untouched():
    for s in ("fea_template", "U_T_stat", "ramp_revs", "$x_1$", "values_v21_2.py"):
        assert mathsub(s) == s
