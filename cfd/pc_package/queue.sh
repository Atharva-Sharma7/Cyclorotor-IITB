#!/bin/bash
# Runs the cases in queue.txt one after another. Safe to start again after a reboot or a stop:
# finished cases (log ends with "End") are skipped and an unfinished case resumes from its latest time.
#   bash queue.sh start    start in the background (keep the Ubuntu window open)
#   bash queue.sh stop     stop the queue and the running solver (resume later with start)
RUN=$(dirname "$(realpath "$0")")
case "$1" in
  start)
    if pgrep -f "queue.sh run" > /dev/null; then echo "queue already running"; exit 0; fi
    setsid nohup bash "$RUN/queue.sh" run > /dev/null 2>&1 < /dev/null &
    sleep 3; echo "queue started; check progress with: bash $RUN/status.sh"; exit 0;;
  stop)
    pkill -f "queue.sh run"; pkill -f "run_case.sh"; pkill -x foamRun; pkill -f "mpirun.*foamRun"
    echo "stopped; resume with: bash $RUN/queue.sh start"; exit 0;;
  run) ;;
  *) echo "usage: bash queue.sh start|stop"; exit 1;;
esac

exec >> "$RUN/queue.log" 2>&1
source /opt/openfoam14/etc/bashrc
NP=$(cat "$RUN/NP" 2>/dev/null || echo 8)
done_case() { tail -n 3 "$RUN/$1/log.mpirun" 2>/dev/null | grep -q "^End"; }

restart_from() {  # copy the final state of the source case into a restart case and decompose it
  local C=$RUN/$1 S=$RUN/$(cat "$RUN/$1/RESTART_FROM") T
  done_case "$(basename "$S")" || { echo "$1 waits: $(basename "$S") not finished"; return 1; }
  T=$(ls -d "$S"/processor0/[0-9]* | sed 's|.*/||' | sort -g | tail -1)
  echo "$1: restart state from $(basename "$S") t = $T"
  (cd "$S" && reconstructPar -time "$T" > log.reconstructPar.$T 2>&1) || return 1
  rm -rf "$C/$T"; cp -r "$S/$T" "$C/$T"
  (cd "$C" && decomposePar -force -time "$T" > log.decomposePar 2>&1) || return 1
  mv "$C/RESTART_FROM" "$C/RESTARTED_FROM"; echo "$(basename "$S") t=$T $(date -u +%FT%TZ)" >> "$C/RESTARTED_FROM"
}

echo "queue start $(date -u +%FT%TZ) pid $$ ranks $NP"
while true; do
  next=""
  while read -r c; do
    [ -z "$c" ] && continue
    done_case "$c" && continue
    next=$c; break
  done < "$RUN/queue.txt"
  [ -z "$next" ] && { echo "all cases finished $(date -u +%FT%TZ). Next: bash $RUN/4_collect.sh"; exit 0; }
  while pgrep -x foamRun > /dev/null; do sleep 60; done
  if [ -f "$RUN/$next/RESTART_FROM" ]; then restart_from "$next" || { echo "cannot prepare $next; stopping"; exit 1; }; fi
  n=$(grep -c "^start" "$RUN/$next/chain.status" 2>/dev/null); n=${n:-0}
  if [ "$n" -ge 8 ]; then echo "$next failed to finish after $n starts; stopping. See $RUN/$next/log.mpirun"; exit 1; fi
  echo "running $next $(date -u +%FT%TZ)"
  bash "$RUN/run_case.sh" "$RUN/$next"
  echo "$next: $(tail -n 1 "$RUN/$next/chain.status")"
  done_case "$next" || sleep 30
done
