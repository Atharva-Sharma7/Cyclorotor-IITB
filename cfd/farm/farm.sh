#!/bin/bash
# CycloProp CFD farm: each team laptop runs ONE whole 2D CFD case (OpenFOAM Foundation 14, build 20261008, the same
# build as the main laptop) inside WSL Ubuntu. One case cannot be split usefully across laptops: every time step needs
# the one before it, and the mesh parts would have to talk to each other thousands of times a second over Wi-Fi.
#
# Use inside Ubuntu (the kit folder is C:\cyclo_farm on Windows = /mnt/c/cyclo_farm in Ubuntu):
#   bash /mnt/c/cyclo_farm/farm.sh setup          one time: installs OpenFOAM 14 (asks for your Ubuntu password)
#   bash /mnt/c/cyclo_farm/farm.sh list           cases in the kit
#   bash /mnt/c/cyclo_farm/farm.sh run <case>     start, or continue after a stop / restart / crash
#   bash /mnt/c/cyclo_farm/farm.sh status         progress, time left, health
#   bash /mnt/c/cyclo_farm/farm.sh stop           save now and stop (continue later with run)
#   bash /mnt/c/cyclo_farm/farm.sh pack           results file -> C:\cyclo_farm\results (send that file back)
# Ranks: 6 by default (the split of all earlier runs, so results compare like-for-like). Change only if the team lead
# asks: NP=4 bash .../farm.sh run <case>. The number is fixed once a case has started.
set -u
KIT=$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)
RUNS=$HOME/cyclo_runs
OF_BUILD=20261008
OF_RC=/opt/openfoam14/etc/bashrc
mkdir -p "$RUNS"

die()  { echo; echo "ERROR: $*" >&2; exit 1; }
note() { echo ">> $*"; }
of_env() {
  [ -f "$OF_RC" ] || die "OpenFOAM 14 is not installed yet. Run: bash $KIT/farm.sh setup"
  set +u; source "$OF_RC"; set -u
}
running() {   # a farm case is computing (foamRun whose working folder is under ~/cyclo_runs)
  local p
  for p in $(pgrep -x foamRun); do
    case "$(readlink "/proc/$p/cwd" 2> /dev/null)" in "$RUNS"/*) return 0 ;; esac
  done
  return 1
}
current() { [ -f "$RUNS/CURRENT" ] && cat "$RUNS/CURRENT"; }
meta()    { grep -m1 "^$2 = " "$1/case_meta.txt" | sed "s/^$2 = //"; }
cdict()   { grep -m1 "^$2 " "$1/system/controlDict" | awk '{print $2}' | tr -d ';'; }
ended() {     # finished = the solver ended normally AND reached endTime ('stop' also ends normally, earlier)
  [ -f "$1/log.mpirun" ] && tail -n 5 "$1/log.mpirun" | grep -q "^End" || return 1
  local t te
  t=$(tac "$1/log.mpirun" | grep -m1 "^Time = " | awk '{print $3}' | tr -d s); te=$(cdict "$1" endTime)
  awk -v t="$t" -v te="$te" 'BEGIN { exit !(t + 0 >= (te + 0) * (1 - 1e-6)) }'
}

machine_report() {
  {
    echo "host = $(hostname)"
    echo "cpu = $(lscpu | sed -n 's/^Model name: *//p' | head -1)"
    echo "logical_cpus_in_wsl = $(nproc)"
    echo "ram_in_wsl_GB = $(awk '/MemTotal/ {printf "%.1f", $2/1048576}' /proc/meminfo)"
    echo "ubuntu = $(. /etc/os-release; echo "$VERSION_ID $VERSION_CODENAME")"
    echo "openfoam14_build = $(dpkg-query -W -f '${Version}' openfoam14 2>/dev/null)"
    echo "written = $(date -u)"
  } > "$RUNS/machine.txt"
  cat "$RUNS/machine.txt"
}

default_np() {   # 6 ranks = the split of every earlier run (production, medium, dtcheck, outer6, rod1135): like-for-like
  local n=6
  [ "$(nproc)" -lt "$n" ] && n=$(nproc)
  echo "$n"
}

case_tar() {   # accepts "cyclo2d_og_rod1141", "og_rod1141", "rod1141" or a path to a .tar.gz
  local a=${1%.tar.gz}
  if [ -f "$1" ]; then readlink -f "$1"; return; fi
  for c in "$KIT/cases/$a.tar.gz" "$KIT/cases/cyclo2d_$a.tar.gz" "$KIT/cases/cyclo2d_og_$a.tar.gz"; do
    [ -f "$c" ] && { echo "$c"; return; }
  done
  die "no case called '$1' in $KIT/cases. See: bash $KIT/farm.sh list"
}

cmd_setup() {
  . /etc/os-release
  case "$VERSION_CODENAME" in resolute|noble) ;; *) die "this is Ubuntu $VERSION_ID. Install Ubuntu 26.04 (see TEAM_STEPS)";; esac
  note "Adding the OpenFOAM Foundation package source and installing build $OF_BUILD (about 1 GB download)"
  command -v wget > /dev/null || sudo apt-get install -y -q wget
  sudo sh -c "wget -qO - https://dl.openfoam.org/gpg.key > /etc/apt/trusted.gpg.d/openfoam.asc" || die "could not get the OpenFOAM key"
  sudo add-apt-repository -y http://dl.openfoam.org/ubuntu || die "add-apt-repository failed"
  sudo apt-get update -q || die "apt update failed (internet?)"
  sudo apt-get install -y -q --allow-downgrades "openfoam14=$OF_BUILD" python3 || die "install failed"
  sudo apt-mark hold openfoam14 > /dev/null   # every laptop keeps the same build during the campaign
  of_env
  foamRun -help > /dev/null 2>&1 || die "foamRun does not start"
  note "OpenFOAM 14 OK. This laptop:"
  machine_report
  note "Default ranks for this laptop: $(default_np)"
}

cmd_list() {
  ls "$KIT"/cases/*.tar.gz > /dev/null 2>&1 || die "no cases in $KIT/cases"
  for t in "$KIT"/cases/*.tar.gz; do
    echo "$(basename "$t" .tar.gz)  ($(du -h "$t" | cut -f1))"
    tar -xzOf "$t" ./case_meta.txt 2>/dev/null | sed -n 's/^purpose = //p' | cut -c1-150 | sed 's/^/    /'
  done
}

cmd_run() {
  [ $# -ge 1 ] || die "which case? See: bash $KIT/farm.sh list"
  of_env
  local np_asked=${NP:-} tar C D NP
  tar=$(case_tar "$1") || exit 1
  C=$(basename "$tar" .tar.gz); D=$RUNS/$C
  if running; then
    [ "$(current)" = "$C" ] && { note "$C is already running."; cmd_status; return; }
    die "another case ($(current)) is running on this laptop. One case per laptop: stop it first, or wait."
  fi
  [ -n "$(current)" ] && [ "$(current)" != "$C" ] && ! ended "$RUNS/$(current)" && \
    note "note: $(current) is not finished on this laptop (it stays on disk and can be continued later)"
  if [ ! -d "$D/processor0" ]; then
    NP=${np_asked:-$(default_np)}
    note "Unpacking $C and preparing the mesh for $NP ranks (2-5 minutes)"
    gzip -t "$tar" 2> /dev/null || die "$tar is damaged (download it again)"
    rm -rf "$D"; mkdir -p "$D"; tar -xzf "$tar" -C "$D" || die "unpack failed"
    find "$D" -type f ! -name "*.msh" -exec sed -i 's/\r$//' {} +
    (cd "$D" && bash prep_case.sh "$NP") || die "mesh preparation failed, see the log.* files in $D"
    grep -q "Mesh OK" "$D/log.checkMesh" || note "WARNING: checkMesh did not report 'Mesh OK' (see $D/log.checkMesh)"
  fi
  NP=$(ls -d "$D"/processor* | wc -l)        # a restart always uses the split already on disk
  if ended "$D"; then note "$C has finished. Next: bash $KIT/farm.sh pack"; return; fi
  foamDictionary -entry stopAt -set endTime "$D/system/controlDict" > /dev/null   # undo an earlier 'stop'
  echo "$C" > "$RUNS/CURRENT"
  echo "start $(date -u) np $NP host $(hostname)" >> "$D/farm.status"
  cd "$D"
  setsid nohup bash -c "mpirun -np $NP --bind-to none foamRun -parallel >> log.mpirun 2>&1; echo \"exit \$? \$(date -u)\" >> farm.status" \
    > /dev/null 2>&1 < /dev/null &
  note "Started $C on $NP ranks. Checking the first steps..."
  sleep 45
  if grep -q "FOAM FATAL\|FOAM exiting" log.mpirun 2> /dev/null || ! running; then
    tail -n 30 log.mpirun
    die "the run stopped at the start (see above). Send this screen to the team."
  fi
  cmd_status
  note "Leave this window open (you can minimise it). Keep the laptop plugged in and awake."
}

cmd_status() {
  local C=${1:-$(current)} D
  [ -n "$C" ] || die "no case started on this laptop yet"
  D=$RUNS/$C
  [ -f "$D/log.mpirun" ] || die "$C has no log yet"
  local tend period
  tend=$(cdict "$D" endTime); period=$(meta "$D" period)
  # (time, execution time) pairs; rate over the last ~30 min of computing gives the time left (rough: the time step
  # shrinks while the rotor spins up, so early estimates are too optimistic)
  awk -v tend="$tend" -v per="$period" -v run="$(running && echo yes || echo no)" -v C="$C" '
    /^Time = /          { t = $3; sub(/s$/, "", t) }
    /^ExecutionTime = / { n++; T[n] = t; E[n] = $3 }
    /Courant Number mean/ { co = $0 }
    END {
      if (n == 0) { print C ": no time steps yet"; exit }
      i = n; while (i > 1 && E[n] - E[i] < 1800) i--
      rate = (E[n] > E[i]) ? (T[n] - T[i]) / (E[n] - E[i]) : 0
      left = (rate > 0) ? (tend - T[n]) / rate / 3600 : -1
      printf "case        %s (running: %s)\n", C, run
      printf "progress    %.2f of %d revolutions (%.1f %%), %d steps, %.1f h of computing so far\n", T[n]/per, tend/per + 0.5, 100*T[n]/tend, n, E[n]/3600
      if (E[n] - E[1] < 1200) print "time left   known after about 20 minutes of computing"
      else if (left >= 0) printf "time left   about %.0f h at the recent speed (rough)\n", left
      sub(/^ */, "", co); print "last step   " co
    }' "$D/log.mpirun"
  local bad
  bad=$(grep -c -E 'FOAM FATAL|(^|[^A-Za-z])-?nan([^A-Za-z]|$)' "$D/log.mpirun")
  [ "$bad" -eq 0 ] && echo "health      no errors in the log" || echo "health      WARNING: $bad error/nan lines in the log - send 'pack' results to the team"
  ended "$D" && echo "finished    yes. Next: bash $KIT/farm.sh pack"
  tail -n 3 "$D/farm.status" 2> /dev/null | sed 's/^/history     /'
}

cmd_stop() {
  local C D
  C=$(current); [ -n "$C" ] || die "nothing started on this laptop"
  D=$RUNS/$C
  running || { note "$C is not running."; return; }
  of_env
  foamDictionary -entry stopAt -set writeNow "$D/system/controlDict" > /dev/null
  note "Asked $C to save and stop; waiting (up to 5 minutes)..."
  for i in $(seq 60); do running || break; sleep 5; done
  running && die "still running after 5 minutes; try again, or ask the team"
  echo "stopped by user $(date -u)" >> "$D/farm.status"
  note "Saved and stopped. Continue later with: bash $KIT/farm.sh run $C"
}

cmd_pack() {
  local C=${1:-$(current)} D out
  [ -n "$C" ] || die "no case started on this laptop yet"
  C=$(basename "${C%.tar.gz}"); D=$RUNS/$C
  [ -d "$D/postProcessing" ] || die "$C has no results yet"
  cmd_status "$C" > "$D/status.txt" 2>&1
  [ -f "$RUNS/machine.txt" ] || machine_report > /dev/null
  cp "$RUNS/machine.txt" "$D/machine.txt"
  mkdir -p "$KIT/results"
  out=$KIT/results/${C}__$(hostname)__$(date -u +%Y%m%dT%H%MZ).tar.gz
  tar -czf "$out" -C "$D" postProcessing case_meta.txt system constant/dynamicMeshDict constant/physicalProperties \
      constant/momentumTransport log.checkMesh log.decomposePar log.mpirun farm.status status.txt machine.txt 2> /dev/null
  [ -s "$out" ] || die "packing failed"
  note "Results file: $out ($(du -h "$out" | cut -f1))"
  note "On Windows: C:\\cyclo_farm\\results\\$(basename "$out")  -> send this file to the team."
  ended "$D" || note "(the run is not finished: this is a part result, which is fine to send for a first look)"
}

case "${1:-}" in
  setup)  cmd_setup ;;
  list)   cmd_list ;;
  run)    shift; cmd_run "$@" ;;
  status) shift; cmd_status "$@" ;;
  stop)   cmd_stop ;;
  pack)   shift; cmd_pack "$@" ;;
  *) sed -n '2,14p' "${BASH_SOURCE[0]}" ;;
esac
