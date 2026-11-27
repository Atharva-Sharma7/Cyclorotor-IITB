#!/bin/bash
# Stage the HANDOFF §4 step-1 CFD cases in WSL (OpenFOAM Foundation v14), 6 MPI ranks each.
# Meshes come from the Windows-side generator output in $GEN:
#   $GEN/prod/cyclo2d.msh       make_cyclo2d.py --ogrid ... --rpm 2284 --revs 12   (coarse, 248194 cells)
#   $GEN/m_31_5/cyclo2d.msh     cfd/og_medium/remesh.py --nbl 31 --nte 5          (medium, 446224 cells)
#   $GEN/chk15/constant         make_cyclo2d.py --ogrid ... --rpm 2284 --revs 15   (motion tables for the restarts)
# The case dictionaries are the committed ones in cfd/og_*.
set -e
source /opt/openfoam14/etc/bashrc
REPO=/mnt/c/CycloProp/Cyclorotor-IITB-main
GEN=${GEN:-"/mnt/c/Users/ATHARV KSHATRIYA/AppData/Local/Temp/cyclo_gen"}
RUN=$FOAM_RUN; mkdir -p "$RUN"
NP=${NP:-6}

stage() {  # name  src_case_dir  msh
  local d=$RUN/$1
  rm -rf "$d"; mkdir -p "$d"
  cp -r "$2"/0 "$2"/constant "$2"/system "$2"/case_meta.txt "$d"/
  cp "$3" "$d"/cyclo2d.msh
  find "$d" -type f -exec sed -i 's/\r$//' {} +
  (cd "$d" && bash <(sed 's/\r$//' "$REPO"/tools/cfd/prep_case.sh) "$NP")
  echo "staged $1"
}

stage cyclo2d_og_medium "$REPO/cfd/og_medium" "$GEN/m_31_5/cyclo2d.msh"
stage cyclo2d_og_1880   "$REPO/cfd/og_1880"   "$GEN/prod/cyclo2d.msh"
stage cyclo2d_prod      "$REPO/cfd/og_prod"   "$GEN/prod/cyclo2d.msh"

# restart checks: system from cfd/og_checks/*, constant (15-rev motion tables) from chk15;
# mesh + fields are copied from cyclo2d_prod's processor dirs once production has ended (run_queue_B.sh)
for c in dtcheck outer6; do
  d=$RUN/cyclo2d_og_$c
  rm -rf "$d"; mkdir -p "$d"
  cp -r "$REPO/cfd/og_checks/$c/system" "$REPO/cfd/og_checks/$c/case_meta.txt" "$d"/
  cp -r "$GEN/chk15/constant" "$d"/
  find "$d" -type f -exec sed -i 's/\r$//' {} +
  foamDictionary -entry numberOfSubdomains -set "$NP" "$d"/system/decomposeParDict > /dev/null
  echo "staged cyclo2d_og_$c (waits for production)"
done
