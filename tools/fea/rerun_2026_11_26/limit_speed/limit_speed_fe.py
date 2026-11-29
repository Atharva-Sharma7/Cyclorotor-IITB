"""Limit speed re-run with the CalculiX values of 27 Nov 2026 (the 26 Nov outputs stay unchanged).

    python limit_speed_fe.py          -> fe_27nov/limit_speed.json, fe_27nov/eeff_vs_rpm.png, fe_27nov/summary.txt

Runs limit_speed.py unchanged except for two inputs, both from CalculiX:
  - C_ECC_PIN: the eccentric pin + collar clamp + insert compliance of the v21.3 insert FE (ecc_compliance_fe.json,
    insert213_e110_L1), in place of the bare-cantilever hand value fixed at the old boss top;
  - the cage compliance: the 26 Nov superposition is kept, because the CalculiX cage decks (ccx_decks/,
    post_decks.json) confirm it within 0.07 % at 7.5 / 15 / 30 N/um.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import limit_speed as LS      # noqa: E402

fe = json.loads((HERE / "ecc_compliance_fe.json").read_text())
c_fe = fe["insert213_e110_L1"]["c_ecc_mm_per_N"]
c_hand = LS.C_ECC_PIN
LS.C_ECC_PIN = c_fe
out_dir = HERE / "fe_27nov"
out_dir.mkdir(exist_ok=True)
LS.HERE = out_dir
LS.main()
res = json.loads((out_dir / "limit_speed.json").read_text())
lines = ["C_ECC_PIN: hand %.3e -> FE %.3e mm/N" % (c_hand, c_fe),
         "c_total (7.5 / 15 / 30 N/um): " + " / ".join("%.5f" % v for v in res["compliance"]["cases"].values())]
(out_dir / "summary.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
