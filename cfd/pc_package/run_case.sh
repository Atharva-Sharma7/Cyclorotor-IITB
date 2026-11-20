#!/bin/bash
# Run (or resume from its latest written time) one decomposed case. Status lines go to <case>/chain.status.
C=$1; RUN=$(dirname "$(realpath "$0")"); NP=$(cat "$RUN/NP" 2>/dev/null || echo 8)
cd "$C" || exit 1
source /opt/openfoam14/etc/bashrc
ROOTFLAG=""; [ "$(id -u)" = 0 ] && ROOTFLAG="--allow-run-as-root"
last=$(ls -d processor0/[0-9]* 2>/dev/null | sed 's|.*/||' | sort -g | tail -1)
echo "start $(date -u +%FT%TZ) from ${last:-0} on $NP ranks" >> chain.status
mpirun $ROOTFLAG -np "$NP" foamRun -parallel >> log.mpirun 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> chain.status
