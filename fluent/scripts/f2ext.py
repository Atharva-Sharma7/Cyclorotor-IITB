import json
R = r"D:\CYCLOROTOR_CLAUDE\fluent\results"
for t in ("F2", "F2ext", "A_e14"):
    s = json.load(open(R + "\\%s_summary.json" % t))
    P = s["P_aero_W"] + s["P_pitch_W"]
    print("%-6s revs %.2f window %s T %.2f N dir %.1f Pa %.1f Pp %.1f Ptot %.1f FMp %.3f last-rev %.2f %%" % (
        t, s["revs_simulated"], s["avg_window_revs"], s["T2D_N"], s["direction_deg"], s["P_aero_W"], s["P_pitch_W"], P,
        s["FM2D"] * s["P_aero_W"] / P, s["last_rev_change_pct"] or 0))
