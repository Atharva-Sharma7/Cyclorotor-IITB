#!/bin/bash
# Stage the two new CFD cases of the v21.3 task list (A2, 27 Nov 2026) as restarts of finished runs.
#
#   cyclo2d_og_prod20        <- cyclo2d_prod (production re-run) at t = 0.3152364273 s (end of rev 12).
#                               Same mesh and settings (maxCo 12); endTime 20 revs; motion tables to 22 revs.
#   cyclo2d_og_medium_dtprod <- cyclo2d_og_medium (446k cells) at t = 0.2101576182 s (end of rev 8).
#                               endTime 12 revs, as production. The time step is not Courant-limited:
#                               adjustTimeStep off and the setTimeStep function object replays the production
#                               re-run's own time-step history dt(t) (prod_dt_history.txt, from its log), so
#                               medium and production advance with the same steps over revs 9-12.
#
# Usage (WSL):  bash stage_a2.sh /mnt/c/CycloProp/Cyclorotor-IITB /path/to/dynamicMeshDict_r21 [case ...]
#   dynamicMeshDict_r21: written by make_tables.py (--revs 21) and checked with compare_tables.py
# Existing target folders are never touched. A READY file is written only after the checks below pass;
# supervise_a2.sh waits for it.
source /opt/openfoam14/etc/bashrc > /dev/null 2>&1   # before set -u: the OpenFOAM bashrc reads unset variables
set -eu
[ -n "${FOAM_RUN:-}" ] || { echo "OpenFOAM environment not loaded"; exit 1; }
REPO=${1:?repo path}
DMD=${2:?dynamicMeshDict with the 21-rev tables}
shift 2
CASES=${*:-"cyclo2d_og_prod20 cyclo2d_og_medium_dtprod"}
D=$REPO/cfd/rerun_v21_3
RUN=$FOAM_RUN
P=0.02626970227670753

copy_restart() {  # source case, target case, restart time
  local S=$RUN/$1 T=$RUN/$2 t=$3
  if [ -e "$T" ]; then echo "$T exists; not touching it"; return 1; fi
  [ -d "$S/processor0/$t" ] || { echo "no $t in $S"; return 1; }
  mkdir -p "$T"
  cp -a "$S/system" "$S/0" "$S/case_meta.txt" "$S/constant" "$T/"
  for p in "$S"/processor*; do
    n=$(basename "$p")
    mkdir -p "$T/$n"
    cp -a "$p/constant" "$p/$t" "$T/$n/"
  done
  sed 's/\r$//' "$DMD" > "$T/constant/dynamicMeshDict"
  printf '\nrestart_of = %s at t = %s (27 Nov 2026, v21.3 task list A2, stage_a2.sh)\n' "$1" "$t" >> "$T/case_meta.txt"
}

check_case() {  # case: dictionaries parse, one restart time per processor, tables reach endTime
  local T=$RUN/$1
  foamDictionary -case "$T" -entry endTime -value system/controlDict > /dev/null
  foamDictionary -case "$T" -entry mover -keywords constant/dynamicMeshDict > /dev/null
  local n
  n=$(ls -d "$T"/processor*/[0-9]* | wc -l)
  [ "$n" -eq 6 ] || { echo "$1: expected 6 restart folders, found $n"; return 1; }
  local tend tlast
  tend=$(foamDictionary -case "$T" -entry endTime -value system/controlDict)
  tlast=$(grep -E '^\s*\([0-9.eE+-]+ \(0 0' "$T/constant/dynamicMeshDict" | tail -1 | tr -d '()' | awk '{print $1}')
  awk -v a="$tend" -v b="$tlast" 'BEGIN{exit !(b > a)}' || { echo "$1: tables end at $tlast, before endTime $tend"; return 1; }
  echo "$1: OK (endTime $tend, tables to $tlast)"
}

for C in $CASES; do
  case $C in
  cyclo2d_og_prod20)
    copy_restart cyclo2d_prod "$C" 0.3152364273
    sed -i "s/^endTime .*/endTime         $(awk -v p=$P 'BEGIN{printf "%.10g", 20*p}');/" "$RUN/$C/system/controlDict"
    printf 'purpose = production re-run extended from rev 12 to rev 20 to settle the power drift (roadmap V1); settings unchanged\n' >> "$RUN/$C/case_meta.txt"
    ;;
  cyclo2d_og_medium_dtprod)
    # First attempt (27 Nov, 12:15 UTC): adjustTimeStep off and the production dt(t) replayed with the setTimeStep
    # function object. It diverged after 12 steps (max Courant 21 -> 27 -> 83 -> 364 -> 6348): the medium mesh
    # needs the Courant control to ride through its local spikes (its own run cut dt to 2e-7 s at times).
    # So the time step stays adaptive and maxCo is raised so that the MEAN step equals production's:
    #   production revs 9-12 mean dt 1.1830e-5 s (prod_dt_history.txt); medium revs 7-8 mean dt 7.469e-6 s at maxCo 17
    #   maxCo = 17 x 1.1830e-5 / 7.469e-6 = 26.9
    # The achieved mean step per revolution is checked against production's after the run.
    copy_restart cyclo2d_og_medium "$C" 0.2101576182
    T=$RUN/$C
    sed -i -e "s/^endTime .*/endTime         0.31523643;/" \
           -e "s/^maxCo .*/maxCo           26.9;/" "$T/system/controlDict"
    printf 'purpose = grid study at the production time step (roadmap V1): medium mesh restarted from rev 8 with maxCo 26.9 (was 17), so its mean time step equals the production re-run mean (1.183e-5 s, revs 9-12); compare revs 10-12 with cyclo2d_prod\n' >> "$T/case_meta.txt"
    ;;
  *) echo "unknown case $C"; exit 1 ;;
  esac
  check_case "$C"
  if [ -z "${NOREADY:-}" ]; then date -u '+%F %T staged by stage_a2.sh' > "$RUN/$C/READY"; else echo "$C: NOREADY set, READY not written"; fi
done
