"""Live view of the running Stage A part: every iteration and every time step, with the wall-clock time.

Read-only: closing this window does NOT stop the CFD. Started by fluent\\parts\\LIVE_VIEW.cmd.
The file is opened only for each read, so Fluent and the queue are never blocked.
"""
import re
import sys
import time
from pathlib import Path

PARTS = Path(__file__).resolve().parents[1] / "parts"
ITER = re.compile(r"^\s*\d+\s+\S+e[+-]\d+.*\d:\d\d:\d\d\s+\d+\s*$")
STEP = re.compile(r"Flow time = (\S+)s, time step = (\d+)")


RUN = PARTS / sys.argv[1] if len(sys.argv) > 1 else None   # optional: follow one run folder (e.g. F2ext via its RUN.cmd)


def current():
    """newest 'running TAG partNN' line of the most recently written STAGE_*.status,
    or with a run folder given, its newest partNN.trn"""
    if RUN:
        trn = sorted(RUN.glob("part[0-9][0-9].trn"))
        return trn[-1] if trn else None
    try:
        st = max(PARTS.glob("STAGE_*.status"), key=lambda p: p.stat().st_mtime)
        hits = re.findall(r"running (\S+) (part\d+)", st.read_text())
    except (OSError, ValueError):
        return None
    return PARTS / hits[-1][0] / (hits[-1][1] + ".trn") if hits else None


print("LIVE VIEW of the running CFD stage (read-only; closing this window does not stop the CFD)\n")
shown, pos, prev, rest = None, 0, None, b""
while True:
    f = current()
    if f and f.exists():
        if f != shown:
            shown, pos, prev, rest = f, max(f.stat().st_size - 3000, 0), None, b""
            print("\n===== now following %s\\%s =====" % (f.parent.name, f.name))
            print("  iter  continuity  x-velocity  y-velocity           k       omega     time/iter  left")
        with open(f, "rb") as fh:
            fh.seek(pos)
            new = fh.read()
        pos += len(new)
        *lines, rest = (rest + new).split(b"\n")
        for raw in lines:
            line = raw.decode("ascii", "ignore").rstrip()
            m = STEP.search(line)
            if m:
                now = time.time()
                took = "  (%.1f s for this step)" % (now - prev) if prev and now - prev > 0.5 else ""
                print("[%s]  %s  TIME STEP %s  flow time %s s%s\n"
                      % (time.strftime("%H:%M:%S"), f.parent.name, m.group(2), m.group(1), took), flush=True)
                prev = now
            elif ITER.match(line):
                print(line, flush=True)
    time.sleep(0.5)
