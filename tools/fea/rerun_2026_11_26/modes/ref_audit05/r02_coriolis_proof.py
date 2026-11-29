"""A05 r02: the Coriolis proof.  Uses the project's deck builder (copy in work/fea) and ccx_replica.py.
1) rigorous lower bound on the lowest whirl from the project's OWN stored real/complex eigenvalues;
2) replica with exact Coriolis assembly vs replica with the CalculiX 2.23 mafillcorio.f sign slip, vs the stored
   CalculiX *COMPLEX FREQUENCY values (netload_final.json)."""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.update(CART_Z0="267", BLADE_SHELL_G="14.5")
sys.path.insert(0, str(HERE / "work" / "fea"))
import cage_netload as cn  # noqa: E402  (copy; only its deck writer is used)
from ccx_replica import Replica  # noqa: E402

NL = Path("C:/CycloProp/Cyclorotor-IITB-main/tools/fea/runs/netload")
res = {}

# ---- 1) bound: for skew G with |x* G x| <= 2 Omega x* M x and K > 0 the lowest root of
#         (-w^2 M + i w G + K) x = 0 is >= -Omega + sqrt(Omega^2 + w_min^2) (min-max, Duffin 1955);
#         likewise the k-th root lies within Omega of the k-th root of K + Omega^2 M.
bound = []
for f in ("netload_final.json", "netload_final_v20.json", "netload_final_S.json", "netload_results.json"):
    for r in json.loads((NL / f).read_text())["campbell"]:
        O = r["rpm"] / 60.0
        kmin = min(r["real"])
        lo = math.sqrt(O * O + kmin * kmin) - O
        cx = min(r["complex"])
        bound.append(dict(file=f, shaft=r["shaft"], S=r["S"], k=r["k"], rpm=r["rpm"], Omega_Hz=O, lowest_real=kmin,
                          lower_bound=lo, reported_lowest_complex=cx, violated=bool(cx < lo - 1e-6)))
n_bad = sum(b["violated"] for b in bound)
print("BOUND: %d of %d stored Campbell cases violate the mathematical lower bound" % (n_bad, len(bound)))
for b in bound:
    if b["file"] == "netload_final.json" and b["rpm"] in (1500, 2290, 2400):
        print("  %s k=%s %4d rpm: real %.2f -> lowest possible %.2f Hz; CalculiX complex %.2f Hz" % (
            b["file"], b["k"], b["rpm"], b["lowest_real"], b["lower_bound"], b["reported_lowest_complex"]))
res["bound"] = bound
res["bound_violations"] = [n_bad, len(bound)]

# ---- 2) replica
rows = []
stored = json.loads((NL / "netload_final.json").read_text())["campbell"]
for s in stored:
    if s["rpm"] not in (1500, 2290, 2400):
        continue
    rpm = s["rpm"]
    om = rpm * 2 * math.pi / 60
    M = cn.Model(50, s["k"])
    R = Replica(M.deck(M.campbell_steps(float(rpm)), "cb"))
    R.static(om * om, cload=False)
    R.tangent()
    real = R.modes(16)
    ok = R.whirl(om, as_ccx=False)
    cc_ok = R.cc.copy()
    bad = R.whirl(om, as_ccx=True)
    cc_bad = R.cc.copy()
    n_ok, n_bad_ = (np.abs(np.linalg.eigvals(cc)).max() / (2 * om) for cc in (cc_ok, cc_bad))
    print("\nk=%s rpm=%d  max|eig C|/(2 Omega): exact %.3f  ccx-assembly %.3f  (must be <= 1)" % (s["k"], rpm, n_ok, n_bad_))
    print(" real  ccx stored   ", np.round(s["real"][:12], 2).tolist())
    print(" real  replica      ", np.round(real[:12], 2).tolist())
    print(" cplx  ccx stored   ", np.round(s["complex"][:10], 2).tolist())
    print(" cplx  replica,slip ", np.round(bad[:10], 2).tolist())
    print(" cplx  replica,exact", np.round(ok[:10], 2).tolist())
    rows.append(dict(k=s["k"], rpm=rpm, norm_exact=float(n_ok), norm_ccx=float(n_bad_), real_stored=s["real"][:12],
                     real_replica=real.tolist(), complex_stored=s["complex"][:10], complex_replica_as_ccx=bad.tolist(),
                     complex_replica_exact=ok.tolist()))
    del R
res["replica"] = rows
(HERE / "r02_coriolis_proof.json").write_text(json.dumps(res, indent=1, default=float))
