#!/bin/bash
# CalculiX queue (WSL) for the v21.3 task list, 27 Nov 2026. Runs jobs one at a time next to the CFD queue.
#
#   bash run_fe_v21_3.sh <repo> <dir>/<job> [<dir>/<job> ...]
#        <dir> is relative to tools/fea/rerun_2026_11_26, e.g. crank_pin_insert/decks/crank_v213_L1
#
# Per job: the deck is copied to a scratch folder in the WSL home (native disk), ccx runs there with NT threads
# under /usr/bin/time, and <job>.dat/.frd/.sta/.cvg plus <job>.log and <job>.time are copied back next to the
# deck. A job whose .log next to the deck already reports "Job finished" (CalculiX prints it to the console) is skipped.
#
# Safety next to the CFD runs:
#   - a job waits until MemAvailable >= MINMEM_GB (default 3);
#   - ccx runs with oom_score_adj 1000, so if memory runs out the kernel kills ccx, not an OpenFOAM rank;
#   - ccx runs under ulimit -v VMEM_KB (default 4.5 GB): it stops with an allocation error before the WSL VM
#     runs out of memory. On 27 Nov a 194k-node deck with the direct solver (SPOOLES) reached 7.1 GB; the
#     kernel killed it, but WSL then stopped the whole distro (and the CFD) twice;
#   - SOLVER=iterative switches every *STATIC to SOLVER=ITERATIVE CHOLESKY in the scratch copy (much less
#     memory; checked against SPOOLES on crank_v213_L1 before use) and adds SUFFIX (default _it) to the job name;
#   - default NT = 4 threads (the CFD uses 6 of the 12).
# CalculiX: Ubuntu calculix-ccx 2.21-1build1 (SPOOLES), unpacked without root to ~/opt/calculix on 27 Nov 2026;
# the .deb files match the SHA256 in the Ubuntu archive index. Override with CCX=/path/to/ccx.
set -u
REPO=${1:?repo path}; shift
B=$REPO/tools/fea/rerun_2026_11_26
CCX=${CCX:-$HOME/opt/calculix/ccx}
NT=${NT:-4}
MINMEM_GB=${MINMEM_GB:-3}
VMEM_KB=${VMEM_KB:-4718592}
SOLVER=${SOLVER:-spooles}
if [ "$SOLVER" = iterative ]; then SUFFIX=${SUFFIX:-_it}; else SUFFIX=${SUFFIX:-}; fi
SCR=${SCR:-$HOME/fea_v21_3/run}
ST=${ST:-$HOME/fea_v21_3/fe_queue.status}
mkdir -p "$SCR"
log() { echo "$(date -u '+%F %T') $*" | tee -a "$ST"; }
memgb() { awk '/MemAvailable/ {printf "%.1f", $2 / 1048576}' /proc/meminfo; }

for spec in "$@"; do
  dir=$(dirname "$spec"); deck=$(basename "$spec"); job=$deck$SUFFIX
  src=$B/$dir
  if [ ! -f "$src/$deck.inp" ]; then log "$spec: no deck"; continue; fi
  if [ -f "$src/$job.log" ] && grep -q "Job finished" "$src/$job.log"; then log "$spec ($job): already finished, skipped"; continue; fi
  while awk -v m="$(memgb)" -v t="$MINMEM_GB" 'BEGIN{exit !(m < t)}'; do sleep 60; done
  w=$SCR/$dir/$job
  rm -rf "$w"; mkdir -p "$w"
  if [ "$SOLVER" = iterative ]; then
    sed -e 's/\r$//' -e 's/^\*STATIC$/*STATIC,SOLVER=ITERATIVE CHOLESKY/' "$src/$deck.inp" > "$w/$job.inp"
  else
    sed 's/\r$//' "$src/$deck.inp" > "$w/$job.inp"
  fi
  log "$spec: start $job ($SOLVER, $NT threads, $(memgb) GB free, vmem cap $((VMEM_KB / 1024)) MB)"
  ( cd "$w" && echo 1000 > /proc/self/oom_score_adj && ulimit -v "$VMEM_KB" && \
    OMP_NUM_THREADS=$NT CCX_NPROC_EQUATION_SOLVER=$NT CCX_NPROC_RESULTS=$NT CCX_NPROC_STIFFNESS=$NT \
    /usr/bin/time -f "wall %e s, max RSS %M kB, exit %x" -o "$job.time" "$CCX" -i "$job" > "$job.log" 2>&1 )
  rc=$?
  for ext in dat frd sta cvg log time; do [ -f "$w/$job.$ext" ] && cp "$w/$job.$ext" "$src/"; done
  if grep -q "Job finished" "$w/$job.log" 2>/dev/null; then
    log "$spec: done ($(cat "$w/$job.time" | tail -1))"
  else
    log "$spec: FAILED rc $rc ($(tail -1 "$w/$job.time" 2>/dev/null)); last log line: $(tail -1 "$w/$job.log")"
  fi
done
log "queue end"
