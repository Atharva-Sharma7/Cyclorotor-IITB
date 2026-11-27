#!/bin/bash
# Run the two review cases one after the other (6 ranks; the rest of the laptop is left for FEA):
#   cyclo2d_og_gridcheck (8 revs) -> cyclo2d_og_2495 (12 revs)
# Restart-safe: both cases use startFrom latestTime; a case whose log already ends in "End" is skipped.
# Status: $FOAM_RUN/queue_review.status
source /opt/openfoam14/etc/bashrc
RUN=$FOAM_RUN; NP=${NP:-6}; ST=$RUN/queue_review.status

done_ok() { [ -f "$RUN/$1/log.mpirun" ] && tail -n 5 "$RUN/$1/log.mpirun" | grep -q "^End"; }

run() {
  local c=$1
  if done_ok "$c"; then echo "$c already ended, skipped $(date)" >> "$ST"; return 0; fi
  if pgrep -x foamRun > /dev/null; then echo "foamRun already running; $c not started $(date)" >> "$ST"; return 1; fi
  cd "$RUN/$c" || return 1
  echo "$c start $(date)" >> "$ST"
  mpirun -np "$NP" --bind-to none foamRun -parallel >> log.mpirun 2>&1
  local rc=$?
  echo "$c exit $rc $(date)" >> "$ST"
  done_ok "$c"
}

run cyclo2d_og_gridcheck && run cyclo2d_og_2495
echo "review queue finished $(date)" >> "$ST"
