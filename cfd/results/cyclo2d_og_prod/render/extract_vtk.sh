#!/bin/bash
# Headless field export for a (decomposed, moving-mesh) cyclo2d case, CPU-light (nice 19, serial).
#   bash extract_vtk.sh <wsl_case_dir> <out_dir> <time> [<time> ...]
# Copies only the requested times into a scratch case (the source case is never written to),
# reconstructs them and writes legacy VTK of the internal field (U, p) as <out_dir>/t<time>.vtk.
set -e
SRC=$1; OUT=$2; shift 2
source /opt/openfoam14/etc/bashrc
TMP=$(mktemp -d $HOME/OpenFOAM/atharva-14/run/render_XXXX)
trap 'rm -rf "$TMP"' EXIT
cp -r $SRC/system $SRC/constant $SRC/case_meta.txt $TMP/
for p in $SRC/processor*; do
  q=$TMP/$(basename $p); mkdir -p $q; cp -r $p/constant $q/
  for t in "$@"; do cp -r $p/$t $q/; done
done
cd $TMP
mkdir -p $OUT; cp case_meta.txt $OUT/
for t in "$@"; do
  nice -n 19 reconstructPar -time "$t" > log.reconstructPar.$t 2>&1
  rm -rf VTK
  nice -n 19 foamToVTK -time "$t" -noFunctionObjects -fields "(U p)" > log.foamToVTK.$t 2>&1
  cp VTK/*.vtk $OUT/t$t.vtk
done
ls $OUT
