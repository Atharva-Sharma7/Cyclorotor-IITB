#!/bin/bash
# One-shot contour pipeline (run inside WSL, CPU-light):
#   bash render_case.sh <wsl_case_dir> <name> [n_times=4]
# Takes the last n written times, exports VTK (extract_vtk.sh), slices with pvpython (slice_npz.py),
# then renders with matplotlib (render_fields.py, run with the Windows Python so the figure style
# matches the other figures) into docs/research/figures/cfd_v18/<name>_*.png.
set -e
CASE=$1; NAME=$2; N=${3:-4}
W=/mnt/c/Users/athar/OneDrive/Desktop/Techfest
H=$W/cfd/results/cyclo2d_og_prod/render
OUT=/tmp/vtk_$NAME
TIMES=$(ls -d $CASE/processor0/[0-9]* | xargs -n1 basename | sort -g | grep -v "^0$" | tail -n $N)
echo "times: $TIMES"
rm -rf $OUT
bash $H/extract_vtk.sh $CASE $OUT $TIMES
NPZ=$W/cfd/results/cyclo2d_og_prod/render/npz_$NAME
mkdir -p $NPZ; cp $OUT/case_meta.txt $NPZ/
for t in $TIMES; do
  nice -n 19 pvpython $H/slice_npz.py $OUT/t$t.vtk $NPZ/t$t.npz
done
echo "npz in $NPZ"
