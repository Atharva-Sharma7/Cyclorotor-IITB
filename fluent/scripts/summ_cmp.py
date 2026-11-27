import json
R = r"D:\CYCLOROTOR_CLAUDE\fluent\results"
for t in ("A_e14", "C_n5"):
    s = json.load(open(R + "\\%s_summary.json" % t))
    print(t, {k: s[k] for k in ("revs_simulated", "complete_revs", "T2D_N", "direction_deg", "P_aero_W", "P_pitch_W", "FM2D",
                                "last_rev_change_pct", "blade_spread_pct")})
    print("  per-rev T", ["%.2f" % r["T"] for r in s["per_rev"]])
    print("  per-rev P", ["%.1f" % r["P"] for r in s["per_rev"]])
    print("  pivot moment", {j: "%.3f..%.3f" % (v["min"], v["max"]) for j, v in s["blade_pitch_moment_Nm"].items()})
