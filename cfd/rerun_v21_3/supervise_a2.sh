#!/bin/bash
# CFD queue for the v21.3 task list (A2), 27 Nov 2026. Runs the cases one after another at NP ranks:
#   1. cyclo2d_og_rod1135        finish its last revolution (rev 12), restart from latestTime
#   2. cyclo2d_og_gridcheck      grid study without a time-step difference: the production (coarse) mesh at the
#                                medium run's time step (maxCo 7.526), 8 revs, compared with cyclo2d_og_medium
#                                over revs 7-8 (staged 26 Nov; restarts from its last write)
#   3. cyclo2d_og_prod20         production re-run restarted from rev 12 and extended to rev 20
# The first plan for item 2, the medium mesh at the production time step (cyclo2d_og_medium_dtprod), was dropped
# on 27 Nov: replaying the production dt diverged in 12 steps, and maxCo 26.9 drove its mean step down to
# 4.3e-6 s through Courant spikes (see README.md).
# Each case is restart-safe: foamRun starts from latestTime and appends to log.mpirun. A case is done when
# log.mpirun ends with "End". A case is only started when its folder holds a READY file (written by
# stage_a2.sh after its checks), so the queue can start before the later cases are staged.
# This queue never starts run_queue_review.sh or any other case.
# Start (WSL):  setsid nohup bash supervise_a2.sh > /dev/null 2>&1 &
# Status:       cat $FOAM_RUN/a2_v21_3.status
source /opt/openfoam14/etc/bashrc > /dev/null 2>&1
RUN=$FOAM_RUN
NP=${NP:-6}
ST=$RUN/a2_v21_3.status
LOCK=${LOCK:-$RUN/a2_v21_3.lock}
CASES=${CASES:-"cyclo2d_og_rod1135 cyclo2d_og_gridcheck cyclo2d_og_prod20"}
MAXTRY=${MAXTRY:-3}

exec 9> "$LOCK"
if ! flock -n 9; then echo "$(date -u '+%F %T') another supervisor holds the lock; exiting" >> "$ST"; exit 0; fi

log() { echo "$(date -u '+%F %T') $*" >> "$ST"; }
ended() { [ -f "$RUN/$1/log.mpirun" ] && tail -n 5 "$RUN/$1/log.mpirun" | grep -q "^End"; }

log "supervisor start (pid $$, NP $NP, cases: $CASES)"
for C in $CASES; do
  if ended "$C"; then log "$C already ended"; continue; fi
  while [ ! -f "$RUN/$C/READY" ]; do sleep 60; done
  try=0
  while ! ended "$C" && [ $try -lt $MAXTRY ]; do
    try=$((try + 1))
    # never two solvers on the same case
    if pgrep -f "foamRun -parallel -case $RUN/$C\$" > /dev/null; then log "$C is already running outside this queue; waiting"; while pgrep -f "foamRun -parallel -case $RUN/$C\$" > /dev/null; do sleep 60; done; continue; fi
    last=$(ls -d "$RUN/$C"/processor0/[0-9]* 2>/dev/null | xargs -n1 basename | sort -g | tail -1)
    # an aborted earlier attempt from the same restart time left a force segment there: move it aside, so the
    # new run writes a clean segment (post_forces.py lets later segments supersede earlier ones by start time)
    if [ -n "$last" ] && ls -d "$RUN/$C"/postProcessing/*/"$last" > /dev/null 2>&1; then
      A="$RUN/$C/postProcessing_superseded/${last}_$(date -u +%Y%m%dT%H%M%S)"
      for d in "$RUN/$C"/postProcessing/*/"$last"; do mkdir -p "$A/$(basename "$(dirname "$d")")"; mv "$d" "$A/$(basename "$(dirname "$d")")/"; done
      log "$C: force segment from an aborted attempt at $last moved to $A"
    fi
    log "$C start (try $try) from $last"
    ( cd "$RUN/$C" && mpirun -np "$NP" --bind-to none foamRun -parallel -case "$RUN/$C" >> log.mpirun 2>&1 9>&- )
    rc=$?
    log "$C exit $rc"
    ended "$C" || sleep 30
  done
  if ended "$C"; then log "$C DONE"; else log "$C FAILED after $try tries; queue stops here"; exit 1; fi
done
log "queue finished"
