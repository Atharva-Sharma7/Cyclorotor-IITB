#!/usr/bin/env bash
# PENDING: CalculiX is NOT installed on this laptop (26 Nov 2026); installing it needs the user's approval.
# Runs the prepared decks one at a time with 2 threads (a CFD run uses 6 of the 12 threads).
# Usage (WSL or Linux):   CCX=/path/to/ccx bash run_ccx.sh [job ...]      default: all decks, coarse first
# Then:                    python post_ccx.py crank crank_v213_L1 crank_v213_L2 crank_v213_L3
#                          python post_ccx.py crank crank_v212_L1 crank_v212_L2 crank_v212_L3
#                          python post_ccx.py insert insert_e124_L1 insert_e124_L2 insert_e124_L3
set -u
cd "$(dirname "$0")/decks" || exit 1
CCX=${CCX:-ccx}
export OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 OPENBLAS_NUM_THREADS=2
jobs=("$@")
if [ ${#jobs[@]} -eq 0 ]; then
  jobs=(crank_v213_L1 insert_e124_L1 crank_v212_L1 crank_v213_L2 insert_e124_L2 crank_v212_L2
        insert_e120_L2 insert_e129_L2 crank_v213_L3 insert_e124_L3 crank_v212_L3)
fi
for j in "${jobs[@]}"; do
  echo "== $j  $(date)"
  "$CCX" -i "$j" > "$j.log" 2>&1
  echo "   exit $?"; tail -3 "$j.log"
done
