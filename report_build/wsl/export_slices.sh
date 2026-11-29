#!/bin/bash
# Export mid-plane field slices (npz) of a decomposed, moving-mesh cyclo2d case, read-only on the source.
#   bash export_slices.sh <wsl_case_dir> <npz_out_dir> <time> [<time> ...]
# Optional: MESH_AT=<time> also writes <npz_out_dir>/mesh.npz (cell edges) for that time.
# Copies only the requested times into a scratch case, reconstructs them, writes legacy VTK (U p),
# slices with pvpython (slice_fields.py) and deletes the scratch case. CPU-light (nice 19, serial).
set -e
SRC=$1; OUT=$2; shift 2
HERE=$(cd "$(dirname "$0")" && pwd)
source /opt/openfoam14/etc/bashrc
TMP=$(mktemp -d /home/atharv_kshatriya/OpenFOAM/atharv_kshatriya-14/run/render_XXXX)
trap 'rm -rf "$TMP"' EXIT
cp -r "$SRC/system" "$SRC/constant" "$TMP/"
[ -f "$SRC/case_meta.txt" ] && cp "$SRC/case_meta.txt" "$TMP/"
for p in "$SRC"/processor*; do
  q=$TMP/$(basename "$p"); mkdir -p "$q"; cp -r "$p/constant" "$q/"
  for t in "$@"; do cp -r "$p/$t" "$q/"; done
done
cd "$TMP"
mkdir -p "$OUT"; [ -f case_meta.txt ] && cp case_meta.txt "$OUT/"
for t in "$@"; do
  echo "[$(date +%H:%M:%S)] time $t"
  nice -n 19 reconstructPar -time "$t" > "log.reconstructPar.$t" 2>&1
  rm -rf VTK
  nice -n 19 foamToVTK -time "$t" -noFunctionObjects -fields "(U p)" > "log.foamToVTK.$t" 2>&1
  vtk=$(ls VTK/*.vtk | head -1)
  nice -n 19 pvpython "$HERE/slice_fields.py" "$vtk" "$OUT/t$t.npz"
  if [ "${MESH_AT:-}" = "$t" ]; then nice -n 19 pvpython "$HERE/slice_mesh.py" "$vtk" "$OUT/mesh.npz"; fi
done
echo "[$(date +%H:%M:%S)] done: $OUT"
