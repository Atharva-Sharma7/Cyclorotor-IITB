"""Run all of Stage A on this PC, one part after another, resumable.

Started by fluent\\parts\\STAGE_A.cmd (double-click to start or resume).
- waits for any running Fluent session to finish
- order A_e14, A_e13, A_e15, A_e12, A_e16 (e15 moved up on request 22-11-2026 16:11)
- any run can move to a second laptop: put a file ON_LAPTOP2 in its folder
- adaptive plan agreed 22-11-2026, judged on finished runs only (revolutions 11-12, FM includes pitching power):
    A_e12 only if A_e13 has 2D thrust >= 14.6 N and FM >= 0.626
    A_e16 only if A_e15 has FM > 0.639, whatever its thrust
  both are held: the queue pauses after A_e15 and says what the limits give.
  After the decision put a file RUN_APPROVED or SKIPPED in that run's folder, then resume
- pauses for a break after --session parts (4 = about 3.5 h)
- gate: A_e14 must match F2 within 2 % on thrust and power over the same revolutions, else nothing else starts
- post-processes every finished run; never goes on to Stage B
- stop safely: create fluent\\parts\\STOP (STOP_STAGE_A.cmd does it)
Uses the same .done / STATUS.txt files as each folder's RUN.cmd.
Stage B (23-11-2026): --stage B runs B_c60 (60 mm chord on e = 14), logs to STAGE_B.status, started by STAGE_B.cmd.
All stages share one lock file, so only one Fluent session ever runs.
"""
import argparse
import json
import msvcrt
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

FL = Path(__file__).resolve().parents[1]
PARTS, RES, CASE = FL / "parts", FL / "results", FL / "case"
ORDERS = {"A": ["A_e14", "A_e13", "A_e15", "A_e12", "A_e16"], "B": ["B_c60"], "C": ["C_n5"],
          "P": ["P_p33"]}     # Stage P (24-11-2026): pivot at 33 % chord on the final 4-blade e = 14 design
LIMIT = 2.0          # percent
DECIDED_BY = {"A_e12": "A_e13", "A_e16": "A_e15"}   # held run: the finished run that decides it
T_MIN, T_FOR_E12 = 13.76, 14.6                      # N, 2D (13.76 = T/W 2.5 at 505.1 g with k_T 0.90)
FM_FOR_E12, FM_FOR_E16 = 0.626, 0.639               # A_e14 itself, and 2 % better than it
EXE = Path(os.environ["AWP_ROOT261"]) / "fluent" / "ntbin" / "win64" / "fluent.exe"

ap = argparse.ArgumentParser()
ap.add_argument("--session", type=int, default=4)
ap.add_argument("--check", action="store_true", help="show what would run and test the gate arithmetic; start nothing")
ap.add_argument("--stage", default="A", choices=sorted(ORDERS))
a = ap.parse_args()
ORDER, STATUS = ORDERS[a.stage], PARTS / ("STAGE_%s.status" % a.stage)


def say(msg, folder=None):
    line = "%s  %s" % (time.strftime("%d-%m-%Y %H:%M:%S"), msg)
    print(line, flush=True)
    with open((folder / "STATUS.txt") if folder else STATUS, "a") as fh:
        fh.write(line + "\n")


def info(tag):
    return json.loads((PARTS / tag / "run_info.json").read_text())


def todo(tag):
    return [i for i in range(1, info(tag)["parts"] + 1) if not (PARTS / tag / ("part%02d.done" % i)).exists()]


def last_step(tag, i):
    f = PARTS / tag / ("forces_part%02d.out" % i)
    try:
        return f.read_text().splitlines()[-1].split()[0]
    except (OSError, IndexError):
        return "-"


def wait_for_fluent():
    while True:
        out = subprocess.run(["tasklist", "/fi", "imagename eq fl2610.exe"], capture_output=True, text=True).stdout
        if "fl2610" not in out:
            return
        print("%s  another Fluent session is running; Stage %s starts when it ends" % (time.strftime("%H:%M:%S"), a.stage),
              flush=True)
        time.sleep(30)


def postprocess(tag, ramp, ecc, before=None):
    py, d = [sys.executable, "-I"], PARTS / tag
    cmds = [py + ["merge_parts.py", str(d)] + (["--before", str(before)] if before else []),
            py + ["post_cyclo.py", str(d / ("cyclo_forces_%s.out" % tag)), "--rpm", "2480", "--ramp", str(ramp),
                  "--avg_revs", "2", "--ecc", str(ecc), "--tag", tag],
            py + ["plot_cyclo.py", "--tag", tag, "--pitch", str(d / "pitch_check.csv")],
            py + ["plot_behaviour.py", "--tag", tag, "--ecc", str(ecc), "--pitch", str(d / "pitch_check.csv")]]
    for c in cmds:
        r = subprocess.run(c, cwd=RES, capture_output=True, text=True)
        if r.returncode:
            say("post-processing problem in %s (%s): %s" % (tag, c[2], r.stderr.strip()[-300:]))
            return False
    return True


def gate(fast, ref):
    """percent differences over the last two whole revolutions that both runs have"""
    A, B = [np.genfromtxt(RES / ("%s_cyclo_forces.csv" % t), delimiter=",", names=True) for t in (fast, ref)]
    end = int(np.floor(min(A["revs"][-1], B["revs"][-1]) + 1e-4))
    val = []
    for d in (A, B):
        dt = np.diff(np.concatenate([[0.0], d["time_s"]]))
        m = (d["revs"] > end - 2) & (d["revs"] <= end)
        mean = {k: np.sum(d[k][m] * dt[m]) / np.sum(dt[m]) for k in ("Fx_tot", "Fy_tot", "P_aero_W", "P_pitch_W")}
        val.append((np.hypot(mean["Fx_tot"], mean["Fy_tot"]), mean["P_aero_W"] + mean["P_pitch_W"]))
    return end, [100 * (x - y) / y for x, y in zip(*val)]


def check_gate():
    ref = "F2ext" if (RES / "F2ext_cyclo_forces.csv").exists() else "F2"
    end, (dT, dP) = gate("A_e14", ref)
    ok = abs(dT) <= LIMIT and abs(dP) <= LIMIT
    say("2 %% check against %s, revolutions %d-%d: thrust %+.2f %%, total power %+.2f %% -> %s"
        % (ref, end - 1, end, dT, dP, "PASS" if ok else "FAIL"))
    return ok


def held(tag):
    return (tag in DECIDED_BY and bool(todo(tag))
            and not any((PARTS / tag / f).exists() for f in ("RUN_APPROVED", "SKIPPED", "ON_LAPTOP2")))


def advise(tag):
    """what the agreed limits say about a held run"""
    src = DECIDED_BY[tag]
    f = RES / ("%s_summary.json" % src)
    if todo(src) or not f.exists():
        return "limits for %s: waiting for the final result of %s" % (tag, src)
    s = json.loads(f.read_text())
    if s["complete_revs"] < 12:
        return "limits for %s: %s has not been post-processed to 12 revolutions" % (tag, src)
    T, P = s["T2D_N"], s["P_aero_W"] + s["P_pitch_W"]
    FM = s["FM2D"] * s["P_aero_W"] / P
    if tag == "A_e12":
        run = T >= T_FOR_E12 and FM >= FM_FOR_E12
    else:
        run = FM > FM_FOR_E16
    return "limits for %s: %s has thrust %.2f N%s, total power %.1f W, FM %.4f -> %s" % (
        tag, src, T, " (fails cautious T/W)" if T < T_MIN else "", P, FM, "RUN it" if run else "SKIP it")


def run_part(tag, i):
    d, p = PARTS / tag, "part%02d" % i
    for name in (p + ".trn", "forces_%s.out" % p):
        if (d / name).exists():
            (d / name).replace(d / ("aborted_%d_%s" % (time.time(), name)))
    say("started %s of %d" % (p, info(tag)["parts"]), d)
    say("running %s %s" % (tag, p))
    env = {k: v for k, v in os.environ.items() if k.upper() != "NODEFAULTCURRENTDIRECTORYINEXEPATH"}
    with open(d / (p + ".log"), "w") as log:
        proc = subprocess.Popen([str(EXE), "2ddp", "-g", "-t4", "-wait", "-i", p + ".jou"], cwd=d, env=env,
                                stdout=log, stderr=subprocess.STDOUT)
        while True:
            try:
                proc.wait(60)
                break
            except subprocess.TimeoutExpired:
                print("%s  %s %s: time step %s of 4500" % (time.strftime("%H:%M:%S"), tag, p, last_step(tag, i)), flush=True)
    trn = d / (p + ".trn")
    if not (trn.exists() and ("PART-%02d-COMPLETE" % i) in trn.read_text(errors="ignore")):
        say("FAILED %s - see %s.log" % (p, p), d)
        say("FAILED %s %s; nothing else started" % (tag, p))
        return False
    (d / (p + ".done")).write_text("done\n")
    say("finished %s of %d" % (p, info(tag)["parts"]), d)
    return True


def main():
    if a.check:
        for t in ORDER:
            skip = any((PARTS / t / f).exists() for f in ("ON_LAPTOP2", "SKIPPED"))
            print(t, "ecc", info(t)["ecc"], "parts to do", todo(t),
                  "skip" if skip else "HELD (%s)" % advise(t) if held(t) else "")
        print("gate self-test (F2 against itself):", gate("F2", "F2"), "| Fluent found:", EXE.exists())
        return
    lock = open(PARTS / "STAGE_A.lock", "a+")
    try:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        print("A stage is already running in another window.")
        return
    stop = PARTS / "STOP"
    if stop.exists():
        stop.unlink()
    say("Stage %s window opened" % a.stage)
    wait_for_fluent()
    if (PARTS / "F2ext" / "part01.done").exists():
        postprocess("F2ext", 2, 0.014, CASE / "cyclo_forces_F2.out")
    ran = 0
    for tag in ORDER:
        if (PARTS / tag / "ON_LAPTOP2").exists():
            say("%s skipped (second laptop)" % tag)
            continue
        if (PARTS / tag / "SKIPPED").exists():
            say("%s skipped (decision)" % tag)
            continue
        if held(tag):
            continue
        if tag != "A_e14" and not check_gate():
            say("Stage %s halted by the 2 %% check. Tell Claude." % a.stage)
            return
        nfo, pending = info(tag), todo(tag)
        for i in pending:
            if stop.exists():
                say("stopped on request; double-click STAGE_%s.cmd to resume" % a.stage)
                return
            if ran >= a.session:
                say("saved and paused for a break; double-click STAGE_%s.cmd to resume" % a.stage)
                return
            if not run_part(tag, i):
                return
            ran += 1
            if i == nfo["parts"]:
                say("RUN COMPLETE", PARTS / tag)
            if i >= nfo["parts"] - 1:
                # second-last part: early look at the 2 % check; last part: final numbers
                if not postprocess(tag, nfo["ramp"], nfo["ecc"]):
                    return
                if tag == "A_e14" and not check_gate():
                    say("Stage A halted by the 2 % check. Tell Claude.")
                    return
                if i == nfo["parts"]:
                    for h, src in DECIDED_BY.items():
                        if src == tag and held(h):
                            say(advise(h))
    waiting = [t for t in ORDER if held(t)]
    if waiting:
        for t in waiting:
            say(advise(t))
        say("paused for a decision on %s. Tell Claude; nothing else started." % ", ".join(waiting))
        return
    say("STAGE %s FINISHED. The next stage is not started." % a.stage)


if __name__ == "__main__":
    main()
