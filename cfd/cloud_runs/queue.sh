#!/bin/bash
# Run the cases listed in queue.txt in order (one at a time, 4 ranks). A case counts as done when its
# log.mpirun ends with "End". Re-reads queue.txt each pass, so cases can be appended while it runs.
# Safe to relaunch after a container restart: each case resumes from its latest written time.
Q=/home/user/cfdruns
exec >> $Q/queue.log 2>&1
echo "queue start $(date -u +%FT%TZ) pid $$"
while true; do
  next=""
  while read -r c; do
    [ -z "$c" ] && continue
    tail -n 3 "$Q/$c/log.mpirun" 2>/dev/null | grep -q "^End" && continue
    next=$c; break
  done < $Q/queue.txt
  [ -z "$next" ] && { echo "queue empty $(date -u +%FT%TZ)"; exit 0; }
  while pgrep -x foamRun > /dev/null; do sleep 60; done
  tail -n 3 "$Q/$next/log.mpirun" 2>/dev/null | grep -q "^End" && continue
  n=$(grep -c "^start" "$Q/$next/chain.status" 2>/dev/null || echo 0)
  if [ "$n" -ge 6 ]; then echo "giving up on $next after $n starts $(date -u +%FT%TZ)"; sed -i "/^$next\$/d" $Q/queue.txt; continue; fi
  echo "running $next $(date -u +%FT%TZ)"
  $Q/run_case.sh "$Q/$next"
  echo "finished $next: $(tail -n 1 $Q/$next/chain.status)"
done
