#!/bin/bash
# Build all five verification cases from the repo's own generator and as-run case files.
#   bash 2_make_cases.sh <Cyclorotor-IITB folder> [run folder, default ~/cycloprop_runs] [MPI ranks, default 8]
# Cases (queue order):
#   og_1880    1880 rpm O-grid point, 8 rev            (cfd/og_1880 as run)
#   og_medium  medium mesh for the GCI, 8 rev, 2284 rpm (cfd/og_medium as run; mesh from remesh.py)
#   og_prod    production re-run, 12 rev, 2284 rpm      (cfd/og_prod as run); needed by the two checks
#   og_dtcheck time-step check: restart from og_prod, maxCo 6, 2 rev       (cfd/og_checks/dtcheck)
#   og_outer6  PIMPLE check: restart from og_prod, 6 outer correctors, 2 rev (cfd/og_checks/outer6)
set -e
[ -n "$1" ] || { echo "usage: bash 2_make_cases.sh <Cyclorotor-IITB folder> [run folder] [ranks]"; exit 1; }
REPO=$(realpath "$1"); PKG=$(dirname "$(realpath "$0")"); RUN=${2:-$HOME/cycloprop_runs}; NP=${3:-8}
[ -f "$REPO/tools/cfd/make_cyclo2d.py" ] || { echo "not the repo folder: $REPO"; exit 1; }
source /opt/openfoam14/etc/bashrc
PY=$HOME/cfd-venv/bin/python
mkdir -p "$RUN"; RUN=$(realpath "$RUN")
GEN="--ogrid --dtheta 0.5 --maxco 12 --ramp_revs 2 --y1 2e-5 --nbl_layers 22 --nsurf 150 --nte 4"
[ -f "$REPO/cfd/og_medium/remesh.py" ] || cp "$PKG/remesh.py" "$REPO/cfd/og_medium/remesh.py"

gen() {  # gen <name> <generator args...>
  local n=$1; shift
  if [ -f "$RUN/$n/cyclo2d.msh" ]; then echo "[$n] exists, kept"; return; fi
  echo "[$n] generating"; "$PY" "$REPO/tools/cfd/make_cyclo2d.py" "$RUN/$n" "$@" | grep -o "cells [0-9]*"
}
prep() {  # gmshToFoam, patch types, NCC couples, checkMesh, decomposePar
  local n=$1
  if [ -d "$RUN/$n/processor0" ]; then echo "[$n] already prepared"; return; fi
  (cd "$RUN/$n" && bash "$REPO/tools/cfd/prep_case.sh" "$NP" | sed "s/^/[$n] /")
}

gen og_1880 --rpm 1880 --revs 8 $GEN
cp "$REPO/cfd/og_1880/system/controlDict" "$RUN/og_1880/system/controlDict"

if [ ! -f "$RUN/og_medium/cyclo2d.msh" ]; then
  echo "[og_medium] generating (remesh.py, r = 1.414)"
  "$PY" "$REPO/cfd/og_medium/remesh.py" "$RUN/og_medium" | grep -o "cells [0-9]*"
fi
cp "$REPO/cfd/og_medium/system/controlDict" "$RUN/og_medium/system/controlDict"
cp "$REPO/cfd/og_medium/constant/dynamicMeshDict" "$RUN/og_medium/constant/dynamicMeshDict"

gen og_prod --rpm 2284 --revs 12 $GEN
gen tables15 --rpm 2284 --revs 15 $GEN        # 15-rev motion tables for the two restarts

for n in og_1880 og_medium og_prod; do prep $n; done

for chk in dtcheck outer6; do
  C=$RUN/og_$chk
  if [ -d "$C/constant/polyMesh" ]; then echo "[og_$chk] exists, kept"; continue; fi
  mkdir -p "$C"
  cp -r "$RUN/og_prod/constant" "$C/constant"                                  # same mesh, with NCC couples
  cp "$RUN/tables15/constant/dynamicMeshDict" "$C/constant/dynamicMeshDict"
  cp -r "$REPO/cfd/og_checks/$chk/system" "$C/system"
  cp "$REPO/cfd/og_checks/$chk/case_meta.txt" "$C/case_meta.txt"
  foamDictionary -entry numberOfSubdomains -set "$NP" "$C/system/decomposeParDict" > /dev/null
  echo "og_prod" > "$C/RESTART_FROM"                                            # queue copies the final state in
  echo "[og_$chk] set up; starts from the end of og_prod"
done

printf "og_1880\nog_medium\nog_prod\nog_dtcheck\nog_outer6\n" > "$RUN/queue.txt"
cp "$PKG/queue.sh" "$PKG/run_case.sh" "$PKG/status.sh" "$PKG/4_collect.sh" "$RUN/"
echo "$NP" > "$RUN/NP"
echo
echo "Cells (expected: og_1880 and og_prod 248110, og_medium 446106):"
for n in og_1880 og_medium og_prod; do echo "  $n $(grep -m1 'cells:' "$RUN/$n/log.checkMesh" | awk '{print $2}')  $(grep -m1 -o 'Mesh OK' "$RUN/$n/log.checkMesh")"; done
echo "Cases ready in $RUN. Next: bash $RUN/queue.sh start"
