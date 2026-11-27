#!/bin/bash
# Stage the two CFD runs added on 26 Nov 2026 after the external review (OpenFOAM Foundation v14, WSL, 6 ranks):
#   cyclo2d_og_gridcheck  production mesh at the medium run's time step (maxCo 7.526), 8 revs  -> grid-only effect
#   cyclo2d_og_2495       production settings at the governed set-point 2495 rpm, 12 revs     -> direct design-speed point
# Meshes: $GEN/prod/cyclo2d.msh (production) and $GEN/r2495/cyclo2d.msh (byte-identical to it).
# Case dictionaries: the committed cfd/og_gridcheck and cfd/og_2495 (see their case_meta.txt).
set -e
source /opt/openfoam14/etc/bashrc
REPO=/mnt/c/CycloProp/Cyclorotor-IITB-main
GEN=${GEN:-"/mnt/c/Users/ATHARV KSHATRIYA/AppData/Local/Temp/cyclo_gen"}
RUN=$FOAM_RUN; mkdir -p "$RUN"
NP=${NP:-6}

stage() {  # name  src_case_dir  msh
  local d=$RUN/$1
  if [ -e "$d" ]; then echo "$d exists, not overwritten"; return 1; fi
  mkdir -p "$d"
  cp -r "$2"/0 "$2"/constant "$2"/system "$2"/case_meta.txt "$d"/
  cp "$3" "$d"/cyclo2d.msh
  find "$d" -type f -exec sed -i 's/\r$//' {} +
  (cd "$d" && bash <(sed 's/\r$//' "$REPO"/tools/cfd/prep_case.sh) "$NP")
  echo "staged $1"
}

stage cyclo2d_og_gridcheck "$REPO/cfd/og_gridcheck" "$GEN/prod/cyclo2d.msh"
stage cyclo2d_og_2495      "$REPO/cfd/og_2495"      "$GEN/r2495/cyclo2d.msh"
