import numpy as np
R = r"D:\CYCLOROTOR_CLAUDE\fluent\results"
rho, A, m, g = 1.2, 0.055, 0.5051, 9.80665
def load(t): return np.genfromtxt(R + "\%s_cyclo_forces.csv" % t, delimiter=",", names=True)
def win(d, a, b):
    dt = np.diff(np.concatenate([[0.0], d["time_s"]])); k = (d["revs"] > a) & (d["revs"] <= b)
    mu = {c: np.sum(d[c][k]*dt[k])/np.sum(dt[k]) for c in ("Fx_tot","Fy_tot","P_aero_W","P_pitch_W")}
    T = np.hypot(mu["Fx_tot"], mu["Fy_tot"]); P = mu["P_aero_W"] + mu["P_pitch_W"]
    FM = T/P*np.sqrt(T/(2*rho*A))
    pk = max(np.abs(d["Mpivot_b%d" % i][k]).max() for i in range(1,5))
    mean_mp = np.mean([np.sum(d["Mpivot_b%d" % i][k]*dt[k])/np.sum(dt[k]) for i in range(1,5)])
    ang = np.degrees(np.arctan2(mu["Fy_tot"], mu["Fx_tot"]))
    return T, mu["P_aero_W"], mu["P_pitch_W"], P, FM, pk, mean_mp, ang
P, E = load("F2ext"), load("A_e14")
hdr = "%-14s %7s %7s %7s %7s %6s %7s %7s %6s %6s" % ("", "T N", "Paero", "Ppitch", "Ptot", "FM", "pkMp", "meanMp", "dir", "T/W.90")
print(hdr)
for lab, d, a, b in (("F2ext r11-12", P, 10, 12), ("A_e14 r11-12", E, 10, 12)):
    T, Pa, Pp, Pt, FM, pk, mm, ang = win(d, a, b)
    print("%-14s %7.2f %7.1f %7.1f %7.1f %6.3f %7.3f %+7.3f %6.1f %6.2f" % (lab, T, Pa, Pp, Pt, FM, pk, mm, ang, T*0.90/(m*g)))
print("\nper revolution (thrust N, total W):")
for r in range(2, 13):
    a = win(P, r-1, r); b = win(E, r-1, r)
    print("rev %2d  F2ext %6.2f %6.1f   A_e14 %6.2f %6.1f" % (r, a[0], a[3], b[0], b[3]))
