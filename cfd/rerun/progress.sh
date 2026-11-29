#!/bin/bash
# One-shot progress report for the step-1 CFD queues (run inside WSL).
# Per case: % of simulated time done, revolutions, s/step over the last ~200 steps, ETA from current speed.
source /opt/openfoam14/etc/bashrc >/dev/null 2>&1
RUN=$FOAM_RUN
echo "report $(date -u '+%Y-%m-%d %H:%M UTC') | foamRun ranks: $(pgrep -c foamRun) | load $(cut -d' ' -f1-3 /proc/loadavg) | mem used $(free -m | awk '/Mem/{print $3"/"$2" MB"}')"
for c in cyclo2d_og_medium cyclo2d_og_1880 cyclo2d_prod cyclo2d_og_dtcheck cyclo2d_og_outer6; do
  L=$RUN/$c/log.mpirun; M=$RUN/$c/case_meta.txt
  if [ ! -f "$L" ]; then echo "$c | queued"; continue; fi
  python3 - "$L" "$RUN/$c/system/controlDict" "$M" "$c" <<'EOF'
import re, sys
log, cd, meta, name = sys.argv[1:5]
txt = open(log, errors="ignore").read()
end = float(re.search(r"^endTime\s+([0-9.eE+-]+);", open(cd).read(), re.M).group(1))
period = float(re.search(r"period = ([0-9.eE+-]+)", open(meta).read()).group(1))
T = [float(x) for x in re.findall(r"^Time = ([0-9.eE+-]+)s", txt, re.M)]
C = [float(x) for x in re.findall(r"ClockTime = ([0-9.]+) s", txt)]
done = bool(re.search(r"^End\s*$", txt, re.M))
fatal = "FOAM FATAL" in txt or "nan" in txt[-20000:].lower()
if not T:
    print(f"{name} | starting"); sys.exit()
t, n = T[-1], len(T)
# restart cases start mid-run: progress relative to their start time
t0 = T[0] - (T[1] - T[0] if n > 1 else 0)
frac = (t - t0) / (end - t0) if end > t0 else 1
# the log is appended across restarts and ClockTime restarts at 0: total wall = sum of segment ends,
# speed only from the latest segment
seg_ends, s0 = [], 0
for i in range(1, len(C)):
    if C[i] < C[i - 1]:
        seg_ends.append(C[i - 1]); s0 = i
wall = sum(seg_ends) + (C[-1] if C else 0)
m = min(len(C), len(T))
T, C = T[:m], C[:m]
k = min(200, m - 1 - s0)
eta = ""
if not done and k > 0:
    dsim = T[-1] - T[-1 - k]; dclk = C[-1] - C[-1 - k]
    if dsim > 0:
        h = (end - t) / dsim * dclk / 3600
        eta = f"| {dclk / k:.1f} s/step, {360 * dsim / period / k:.2f} deg/step | ETA ~{h:.1f} h at current speed"
state = "DONE" if done else ("ERROR" if fatal else "running")
print(f"{name} | {state} | {100 * frac:.1f}% | rev {t / period:.2f} of {end / period:.2f} | wall {wall / 3600:.2f} h ({len(seg_ends)} restarts) {eta}")
EOF
done
[ -f "$RUN/queue.status" ] && { echo "--- queue.status"; cat "$RUN/queue.status"; }
