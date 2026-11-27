#!/bin/bash
# Runs every field export needed by the report (Task 3). Log: data/npz/export.log
RUN=/home/atharv_kshatriya/OpenFOAM/atharv_kshatriya-14/run
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=$(cd "$HERE/.." && pwd)/data/npz
mkdir -p "$OUT"
MESH_AT=0.3152364273 bash "$HERE/export_slices.sh" "$RUN/cyclo2d_prod" "$OUT/prod" \
  0.006567425569 0.01313485114 0.01970227671 0.02626970228 \
  0.2692644483 0.2758318739 0.2823992995 0.288966725 0.2955341506 0.3021015762 0.3086690018 0.3152364273
bash "$HERE/export_slices.sh" "$RUN/cyclo2d_og_medium" "$OUT/medium" \
  0.1986646234 0.2003064798 0.2019483362 0.2035901926 0.205232049 0.2068739054 0.2085157618 0.2101576182
echo ALL_EXPORTS_DONE
