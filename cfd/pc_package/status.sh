#!/bin/bash
# Progress of every case: simulated time vs end time, revolutions, wall time so far, rough time left.
RUN=$(dirname "$(realpath "$0")")
python3 - "$RUN" <<'EOF'
import re, sys, os, subprocess
run = sys.argv[1]
cases = [c.strip() for c in open(os.path.join(run, "queue.txt")) if c.strip()]
alive = subprocess.run(["pgrep", "-x", "foamRun"], capture_output=True).returncode == 0
print(f"solver running: {'yes' if alive else 'NO'}\n")
print(f"{'case':12s} {'progress':>9s} {'revs':>11s} {'wall h':>7s} {'left h':>7s}  state")
for c in cases:
    d = os.path.join(run, c); log = os.path.join(d, "log.mpirun")
    cd = open(os.path.join(d, "system/controlDict")).read()
    t_end = float(re.search(r"^endTime\s+([0-9.eE+-]+);", cd, re.M).group(1))
    meta = dict(l.split(" = ", 1) for l in open(os.path.join(d, "case_meta.txt")).read().splitlines() if " = " in l)
    period = float(meta["period"])
    t0 = 0.0
    if os.path.exists(os.path.join(d, "RESTARTED_FROM")):
        m = re.search(r"t=([0-9.eE+-]+)", open(os.path.join(d, "RESTARTED_FROM")).read()); t0 = float(m.group(1)) if m else 0.0
    if not os.path.exists(log):
        state = "waiting for og_prod" if os.path.exists(os.path.join(d, "RESTART_FROM")) else "queued"
        print(f"{c:12s} {'0 %':>9s} {'-':>11s} {'-':>7s} {'-':>7s}  {state}"); continue
    txt = open(log, errors="ignore").read()
    ts = re.findall(r"^Time = ([0-9.eE+-]+)s?$", txt, re.M)
    t = float(ts[-1]) if ts else t0
    ex = re.findall(r"ExecutionTime = ([0-9.]+) s", txt)
    # wall time summed over restarts: ExecutionTime resets at each start
    wall = 0.0; prev = 0.0
    for e in map(float, ex):
        if e < prev: wall += prev
        prev = e
    wall += prev
    frac = max(0.0, min(1.0, (t - t0) / (t_end - t0)))
    done = txt.rstrip().endswith("End") or "\nEnd\n" in txt[-200:]
    if done: frac, t = 1.0, t_end
    left = wall * (1 - frac) / frac / 3600 if 0 < frac < 1 else 0.0
    fatal = "FOAM FATAL" in txt
    state = "DONE" if done else ("ERROR (see log)" if fatal else ("running" if alive else "stopped"))
    print(f"{c:12s} {frac*100:8.1f} % {t/period:5.2f}/{t_end/period:5.2f} {wall/3600:7.1f} {left:7.1f}  {state}")
print("\n'left h' is a rough estimate from the speed so far; the first revolutions run faster (larger time steps).")
EOF
tail -n 3 "$RUN/queue.log" 2>/dev/null
