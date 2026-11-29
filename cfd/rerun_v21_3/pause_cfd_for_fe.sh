#!/bin/bash
# Pause the running CFD case while CalculiX jobs run, then resume it (27 Nov 2026).
# Both are memory-bandwidth bound (single-channel RAM): with three single-thread CalculiX jobs next to it the
# 6-rank CFD slowed from about 3.6 to 14 s/step, so running them one after the other is faster for both.
#   bash pause_cfd_for_fe.sh [max_hours]   (default 6)
# SIGSTOPs every foamRun rank, waits until no ccx process and no FE queue (run_fe_v21_3.sh) is left (checked each
# minute, after a 3-minute grace period for queued jobs to start; the queue check covers the gap between two
# jobs) or max_hours have passed, then SIGCONTs the ranks. Log: $FOAM_RUN/a2_v21_3.status
RUN=$HOME/OpenFOAM/atharv_kshatriya-14/run
ST=$RUN/a2_v21_3.status
MAXH=${1:-6}
pids=$(pgrep -x foamRun | tr '\n' ' ')
[ -z "$pids" ] && { echo "$(date -u '+%F %T') pause_cfd_for_fe: no foamRun running" >> "$ST"; exit 0; }
kill -STOP $pids
echo "$(date -u '+%F %T') CFD paused for CalculiX (ranks $pids), at most ${MAXH} h" >> "$ST"
trap 'kill -CONT $pids; echo "$(date -u "+%F %T") CFD resumed (signal)" >> "$ST"; exit 0' INT TERM
start=$(date +%s); sleep 180
busy() { pgrep -x ccx > /dev/null || pgrep -f 'run_fe_v21_[3][.]sh' > /dev/null; }   # [3]: never matches itself
while busy && [ $(( $(date +%s) - start )) -lt $(( MAXH * 3600 )) ]; do sleep 60; done
kill -CONT $pids
echo "$(date -u '+%F %T') CFD resumed (no CalculiX job left, or ${MAXH} h passed)" >> "$ST"
