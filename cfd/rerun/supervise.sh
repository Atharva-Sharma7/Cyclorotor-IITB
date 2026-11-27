#!/bin/bash
# Supervisor for the step-1 CFD queues, started by the temporary Windows task "CycloProp-CFD-rerun"
# (at sign-in and every 15 min until 3 Dec 2026).
#   - one instance only (flock), and never starts beside a solver it did not start
#   - resumes each queue from its latest complete checkpoint
#   - an incomplete checkpoint is moved to <case>/incomplete/, never deleted
#   - holds a queue on a solver error, or after 3 starts from the same checkpoint
# Status: $FOAM_RUN/supervisor.log. After fixing a held case: remove <case>/.starts (and the error from the log tail).
source /opt/openfoam14/etc/bashrc
HERE=$(cd "$(dirname "$0")" && pwd)
RUN=$FOAM_RUN; NP=6; LOG=$RUN/supervisor.log

exec 9>"$RUN/supervisor.lock"
flock -n 9 || exit 0

say() { echo "$(date -u '+%F %T') UTC $*" >> "$LOG"; }

if pgrep -x foamRun > /dev/null; then
  say "solver already running outside the supervisor; not starting a second copy"
  exit 0
fi

done_ok() { [ -f "$RUN/$1/log.mpirun" ] && tail -n 5 "$RUN/$1/log.mpirun" | grep -q "^End"; }

complete() {  # case time
  local i p f
  for ((i = 0; i < NP; i++)); do
    p=$RUN/$1/processor$i/$2
    for f in U p k omega nut; do [ -s "$p/$f" ] || return 1; done
    if [ "$2" != 0 ]; then
      for f in uniform/time polyMesh/points; do [ -s "$p/$f" ] || return 1; done
    fi
  done
}

ready() {  # case: succeeds if it is safe to start
  local c=$1 d=$RUN/$1 t times dest p n last
  if [ -f "$d/log.mpirun" ] && tail -n 80 "$d/log.mpirun" | grep -qE "FOAM FATAL|sigFpe|sigSegv"; then
    say "HOLD $c: solver error at the end of log.mpirun"; return 1
  fi
  [ -d "$d/processor0" ] || return 0   # not seeded yet; run_queue.sh seeds it from production
  while :; do
    times=$(ls -d "$d"/processor*/[0-9]* 2>/dev/null | xargs -r -n1 basename | sort -gu)
    t=$(echo "$times" | tail -1)
    [ -n "$t" ] || { say "HOLD $c: no checkpoint found"; return 1; }
    complete "$c" "$t" && break
    [ "$(echo "$times" | wc -l)" -gt 1 ] || { say "HOLD $c: only checkpoint $t is incomplete"; return 1; }
    dest=$d/incomplete/$(date -u +%Y%m%dT%H%M%S)_$t
    for p in "$d"/processor*; do
      [ -d "$p/$t" ] || continue
      mkdir -p "$dest/$(basename "$p")"
      mv "$p/$t" "$dest/$(basename "$p")/" || { say "HOLD $c: cannot move incomplete $t"; return 1; }
    done
    say "$c: incomplete checkpoint $t moved to $dest"
  done
  n=0; last=
  [ -f "$d/.starts" ] && read -r last n < "$d/.starts"
  [ "$last" = "$t" ] || n=0
  [ "$n" -lt 3 ] || { say "HOLD $c: 3 starts from $t without a new checkpoint"; return 1; }
  echo "$t $((n + 1))" > "$d/.starts"
  say "$c: starting from checkpoint $t (start $((n + 1)) from here)"
}

supervise() {  # queue cases...
  local q=$1 c next; shift
  while :; do
    next=
    for c in "$@"; do done_ok "$c" || { next=$c; break; }; done
    [ -n "$next" ] || return 0
    ready "$next" || return 1
    bash "$HERE/run_queue.sh" "$q"
    sleep 20
  done
}

supervise A cyclo2d_og_medium &
supervise B cyclo2d_og_1880 cyclo2d_prod cyclo2d_og_dtcheck cyclo2d_og_outer6 &
wait
