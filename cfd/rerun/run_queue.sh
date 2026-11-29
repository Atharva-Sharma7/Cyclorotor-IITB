#!/bin/bash
# HANDOFF §4 step-1 run queues on a 6-core / 12-thread laptop (two queues of 6 ranks side by side).
#   bash run_queue.sh A   ->  cyclo2d_og_medium                        (GCI medium mesh, 8 revs)
#   bash run_queue.sh B   ->  cyclo2d_og_1880 -> cyclo2d_prod (re-run, 12 revs: restart source)
#                             -> cyclo2d_og_dtcheck -> cyclo2d_og_outer6   (2-rev restarts from prod)
# Restart-safe: every case uses startFrom latestTime; a case whose log already ends in "End" is skipped.
source /opt/openfoam14/etc/bashrc
RUN=$FOAM_RUN; NP=${NP:-6}; ST=$RUN/queue.status

done_ok() { [ -f "$RUN/$1/log.mpirun" ] && tail -n 5 "$RUN/$1/log.mpirun" | grep -q "^End"; }

run() {
  local c=$1
  if done_ok "$c"; then echo "$c already ended, skipped $(date)" >> "$ST"; return 0; fi
  cd "$RUN/$c" || return 1
  echo "$c start $(date)" >> "$ST"
  mpirun -np "$NP" --bind-to none foamRun -parallel >> log.mpirun 2>&1
  local rc=$?
  echo "$c exit $rc $(date)" >> "$ST"
  done_ok "$c"
}

seed_from_prod() {  # copy the converged production state (mesh + latest time) into a restart case
  local c=$1 P=$RUN/cyclo2d_prod
  [ -d "$RUN/$c/processor0" ] && return 0
  local t; t=$(ls -d "$P"/processor0/[0-9]* | xargs -n1 basename | sort -g | tail -1)
  for p in "$P"/processor*; do
    q=$RUN/$c/$(basename "$p"); mkdir -p "$q"
    cp -r "$p/constant" "$p/$t" "$q"/
    rm -rf "$q/$t/uniform/functionObjects" 2>/dev/null
  done
  echo "$c seeded from cyclo2d_prod t=$t $(date)" >> "$ST"
}

case "$1" in
  A) run cyclo2d_og_medium ;;
  B) run cyclo2d_og_1880
     if run cyclo2d_prod; then
       for c in cyclo2d_og_dtcheck cyclo2d_og_outer6; do seed_from_prod $c; run $c; done
     else
       echo "production did not end cleanly; restart checks NOT started $(date)" >> "$ST"
     fi ;;
  *) echo "usage: run_queue.sh A|B"; exit 2 ;;
esac
echo "queue $1 finished $(date)" >> "$ST"
