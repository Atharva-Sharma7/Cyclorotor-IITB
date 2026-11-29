import sys, math
from pathlib import Path
import numpy as np
import power_check_core as pc
R = Path(sys.argv[1]) / "cfd" / "results"
for case, n in (("cyclo2d_og_prod", 12), ("cyclo2d_og_1880", 8)):
    d = R / case; T = float(pc.meta(d)["period"])
    a = pc.load(d, "forces_total"); t = a[:, 0]
    def avg(col, k0, k1):
        g = np.linspace(k0 * T, min(k1 * T, t[-1]), 4001)
        return float(np.trapezoid(np.interp(g, t, a[:, col] * 250), g) / (g[-1] - g[0]))
    print("==", case)
    for k in range(5, n):
        x, y, m = [avg(c, k, k + 1) for c in (1, 2, 3)]
        print("  period %2d Fx %6.3f Fy %6.3f |F| %6.3f phi %5.2f orbit W %6.2f" % (k+1, x, y, math.hypot(x, y), math.degrees(math.atan2(y, x)), abs(m)*2*math.pi/T))
    x, y = avg(1, 6, 8), avg(2, 6, 8)
    print("  periods 7-8 phi %.2f" % math.degrees(math.atan2(y, x)))
