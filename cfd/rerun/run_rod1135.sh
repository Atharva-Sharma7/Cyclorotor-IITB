#!/bin/bash
# Run cyclo2d_og_rod1135 (rods 113.5 mm, 26 Nov 2026) next to the review queue, 6 ranks. Restart-safe (startFrom latestTime).
# The review queue (run_queue_review.sh) does not start a case while any foamRun is running, so when this case ends,
# re-launch that queue if it is no longer alive and its cases are not all ended (it skips ended cases itself).
source /opt/openfoam14/etc/bashrc
RUN=$FOAM_RUN; NP=${NP:-6}; ST=$RUN/rod1135.status; C=$RUN/cyclo2d_og_rod1135
REPO=/mnt/c/CycloProp/Cyclorotor-IITB-main
done_ok() { [ -f "$RUN/$1/log.mpirun" ] && tail -n 5 "$RUN/$1/log.mpirun" | grep -q "^End"; }
if done_ok cyclo2d_og_rod1135; then echo "rod1135 already ended $(date)" >> "$ST"
elif pgrep -f "cyclo2d_og_rod1135" > /dev/null && pgrep -fa foamRun | grep -q rod1135; then echo "rod1135 already running $(date)" >> "$ST"; exit 0
else
  cd "$C" || exit 1
  echo "rod1135 start $(date)" >> "$ST"
  mpirun -np "$NP" --bind-to none foamRun -parallel -case "$C" >> log.mpirun 2>&1
  echo "rod1135 exit $? $(date)" >> "$ST"
fi
if done_ok cyclo2d_og_rod1135 && ! pgrep -f run_queue_review.sh > /dev/null && ! pgrep -x foamRun > /dev/null; then
  if ! (done_ok cyclo2d_og_gridcheck && done_ok cyclo2d_og_2495); then
    echo "re-launching review queue $(date)" >> "$ST"
    bash <(sed 's/\r$//' "$REPO/cfd/rerun/run_queue_review.sh")
  fi
fi
