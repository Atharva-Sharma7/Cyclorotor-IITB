#!/bin/bash
# Run (or resume from latestTime) one decomposed case on 4 MPI ranks; status in chain.status.
C=$1
cd "$C" || exit 1
source /opt/openfoam14/etc/bashrc
echo "start $(date -u +%FT%TZ) from $(ls -d processor0/[0-9]* 2>/dev/null | sed 's|.*/||' | sort -g | tail -1)" >> chain.status
mpirun --allow-run-as-root -np 4 foamRun -parallel >> log.mpirun 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> chain.status
