#!/usr/bin/env bash
# Run CalculiX (conda-forge, WSL user env) on a deck: tools/fea/ccx.sh <dir> <jobname>
cd "$1" && OMP_NUM_THREADS=8 ~/mamba/envs/fea/bin/ccx -i "$2" > "$2.log" 2>&1; echo "exit $?"; tail -3 "$2.log"
