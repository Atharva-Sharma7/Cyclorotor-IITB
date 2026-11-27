"""Finish estimate from exact step counts of the archived production run (the re-run repeats it)."""
import re, datetime as dt
P = 0.02626970227670753
t = []
for ln in open("C:/CycloProp/Cyclorotor-IITB-main/cfd/results/cyclo2d_og_prod/postProcessing/forces_total/0/forces.dat"):
    if not ln.startswith("#"):
        m = re.match(r"\s*([0-9.eE+-]+)", ln)
        if m: t.append(float(m.group(1)))
per = [sum(1 for x in t if k * P < x <= (k + 1) * P) for k in range(12)]
now_t = 0.08224646823
left = sum(1 for x in t if x > now_t)
last2 = per[10] + per[11]
print("steps per period", per)
print("production steps left", left, "| steps in the last two periods", last2)
now = dt.datetime(2026, 11, 22, 15, 1, 47) + dt.timedelta(hours=5, minutes=30)
med_left = 0.2101576182 - 0.1235685026
for label, sps_side, rate_med, alone in (("as measured at the faster window", 9.0, 0.00183, 1 / 1.3),
                                         ("as measured tonight", 9.7, 0.00161, 1 / 1.15),
                                         ("with CPU competition", 10.6, 0.00141, 1.0)):
    hm = med_left / rate_med
    hp = left * sps_side / 3600
    f = alone
    # the checks run on their own once the medium case has finished
    hd = 2 * last2 * sps_side * f / 3600
    ho = last2 * 1.8 * sps_side * f / 3600
    fm = lambda h: (now + dt.timedelta(hours=h)).strftime("%d Nov %H:%M IST")
    print(f"{label:34} medium {hm:5.1f} h -> {fm(hm)} | prod {hp:5.1f} h -> {fm(hp)} | dtcheck +{hd:.1f} h, outer6 +{ho:.1f} h -> all {fm(hp+hd+ho)} ({hp+hd+ho:.0f} h)")
