"""Task 9: report checker (banned values, numeric whitelist, figures, SOURCES.md)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import facts as F  # noqa: E402
from report.check_report import check  # noqa: E402
from report.model import Bullets, Figure, Para, Table  # noqa: E402

SRC = ROOT / "SOURCES.md"
FIG = str(ROOT / "figures" / "N1_orbit.png")


def _fig(fid="1.1"):
    return Figure(FIG, 5.0, f"Figure {fid}. Orbit.", fid)


def test_banned_found():
    probs = check([Para("The module mass is 505.1 g.")], SRC)
    assert any("505.1" in p for p in probs)


def test_clean_passes():
    assert check([Para(f"T/W is {F.t('tw_low')} at the low edge, {F.t('mass_build_g')} module.")], SRC) == []


def test_tw_values_whitelisted():
    assert any("T/W" in p for p in check([Para("T/W 2.9 at the low edge.")], SRC))
    assert check([Bullets([f"T/W **{F.t('tw_central')}** central"])], SRC) == []


def test_unknown_mass_thrust_power_flagged():
    probs = check([Table(["a", "b"], [["motor", "77.7 g, 12.34 N, 999 W"]])], SRC)
    assert sum(("77.7" in p) or ("12.34" in p) or ("999" in p) for p in probs) == 3


def test_178_needs_orbital_label():
    assert any("178.8" in p for p in check([Para("Power 178.8 W at 2284 rpm.")], SRC))
    assert check([Para(f"{F.t('P2D_2284')} = {F.t('P2D_2284_orb')} orbital + {F.t('P2D_2284_pitch')} pitching")], SRC) == []


def test_build_ready_needs_qualifier():
    assert any("build-ready" in p for p in check([Para("The design is build-ready.")], SRC))
    assert check([Para("The design is build-ready after the close-outs.")], SRC) == []


def test_every_reused_image_has_checked_entry(tmp_path):
    src = tmp_path / "SOURCES.md"
    head = "| file | analogue | source | checked |\n|---|---|---|---|\n"
    blocks = [_fig(), Para("See Figure 1.1.")]
    src.write_text(head + "| N1_orbit.png | 1.1 | fig | |\n", encoding="utf-8")
    assert any("N1_orbit" in p for p in check(blocks, src))
    src.write_text(head + "| N1_orbit.png | 1.1 | fig | checked 25 Nov |\n", encoding="utf-8")
    assert check(blocks, src) == []


def test_figures_referenced():
    assert any("1.1" in p and "not referenced" in p for p in check([_fig()], SRC))
    assert check([_fig(), Para("As Figure 1.1 shows.")], SRC) == []


def test_dangling_reference_and_numbering_gap():
    probs = check([_fig("5.1"), _fig("5.3"), Para("Figures 5.1, 5.3 and Figure 5.9.")], SRC)
    assert any("5.9" in p for p in probs)          # reference to a figure that does not exist
    assert any("5.3" in p and "order" in p for p in probs)   # 5.2 missing


def test_ranges_count_as_references():
    blocks = [_fig("D.1"), _fig("D.2"), _fig("D.3"), Para("Figures D.1-D.3.")]
    assert check(blocks, SRC) == []


def test_report_is_clean():
    from report.content import build_blocks
    assert check(build_blocks(), SRC) == []


def test_glyph_missing_in_arial_flagged():
    assert any("∝" in p for p in check([Para("thrust ∝ rpm²")], SRC))


def test_clutter_symbols_flagged():
    probs = check([Para("See §5.3 [CALC]."), Table(["Unit"], [["--"]])], SRC)
    assert any("§" in p for p in probs) and any("[CALC]" in p for p in probs) and any("--" in p for p in probs)


def test_reference_thesis_named_only_in_references_table():
    # user, 25 Nov: the IIT Bombay thesis is a reference only; it may appear in the reference list and nowhere else
    for s in ("The figures follow an IIT Bombay cyclorotor study (Kareer 2024).",
              "The study our figures follow compares rotors with Z."):
        assert any("reference thesis" in p for p in check([Para(s)], SRC)), s
    refs = Table(["No.", "Reference / Source", "Link / DOI / Datasheet", "Application in Design"],
                 [["18", "Kareer, S., Design & Development of a Cyclorotor, DDP report, IIT Bombay, 2024",
                   "IIT Bombay (DDP report)", "Background reading"]])
    assert check([refs], SRC) == []


def test_presubmission_notes_flagged():
    # user, 25 Nov: "remove all the presubmission notes"
    for s in ("to be entered by the team leader", "Submission note: keep the report short.",
              "This template is intended for the Stage 2 detailed-design submission.",
              "The files are to be attached as a supplementary package.",
              "the team records its own checks before signing", "the gate value in the plan is to be updated",
              "44 risks (being regenerated after the audit)", "local shops (to be quoted)",
              "provisional; the v21.2 rows are not yet priced"):
        assert any("pre-submission note" in p for p in check([Para(s)], SRC)), s


def test_template_prompts_flagged():
    assert any("template prompt" in p for p in check([Para("Describe the final design.", style="Prompt")], SRC))


def test_audit_finding_codes_flagged():
    # 26 Nov: the audit document is not in the supplementary package, so its finding codes (H19, C07 ...) point
    # nowhere for a reader; the audit itself may be named, and fits (H7) or screws (M3) are not codes
    for s in ("a pin clamp is an open design item (audit H19).", "an input error found by the audit (C07).",
              "set after measuring the motor (audit H16, H18)."):
        assert any("audit finding code" in p for p in check([Para(s)], SRC)), s
    assert check([Para("The 22 Nov audit corrected the power pipeline; seats 32 H7, pin fits m6 / H7, M3 set screw.")],
                 SRC) == []
