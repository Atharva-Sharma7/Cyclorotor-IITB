import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from facts import v, t, FACTS, STRUCT_ROWS, LEVEL_CHECK  # noqa: E402


def test_mass_basis():
    assert abs(v("mass_build_g") - 533.954) < 0.01 and t("mass_build_g") == "534.0 g"


def test_tw_at_2485():
    assert t("tw_central") == "2.785" and t("tw_low") == "2.510"
    assert t("mass_limit_g") == "536.1 g" and t("mass_spare_g") == "2.1 g"


def test_thrust_and_power():
    assert t("T_2485_c") == "14.58 N" and t("T_2485_low") == "13.14 N" and t("T_2485_high") == "16.11 N"
    assert t("P2D_2284") == "210.0 W" and t("P2D_2284_pitch") == "31.2 W" and t("T2D_1880") == "8.66 N"
    assert t("shaft_2495_c") == "411 W" and t("motor_I_high") == "42.8 A" and t("belt_sf_high") == "1.16"


def test_fm_ct_z():
    assert t("FM_2D") == "0.615" and t("FM_3D") == "0.42" and t("CT_3D") == "0.27"
    assert 0.53 < v("Z_3D_2284") < 0.56 and 0.56 < v("Z_2D_2284") < 0.58


def test_every_fact_has_source():
    assert all(f.source.strip() for f in FACTS.values())
    assert all(r["source"] for r in STRUCT_ROWS) and all(r["source"] for r in LEVEL_CHECK)


def test_minus_and_times_format():
    assert t("pitch_bot") == "−27.1°" and t("d_bal_g") == "−2.02 g"
    assert t("act_m_uniform") == "1.07×" and t("medium_dT") == "−0.65 %"
