#!/bin/bash
# Queue: start the 1880 rpm O-grid run after the medium-mesh run has exited (any exit) and no foamRun is left.
M=$HOME/OpenFOAM/atharva-14/run/cyclo2d_og_medium
C=$HOME/OpenFOAM/atharva-14/run/cyclo2d_og_1880
until grep -qE "medium exit|NOT started" $M/chain.status 2>/dev/null; do sleep 60; done
while pgrep -x foamRun >/dev/null; do sleep 60; done
sleep 30
cd $C; source /opt/openfoam14/etc/bashrc
echo "1880 start $(date)" > chain.status
mpirun -np 8 foamRun -parallel > log.mpirun 2>&1
echo "1880 exit $? $(date)" >> chain.status
