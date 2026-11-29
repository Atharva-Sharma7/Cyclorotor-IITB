#!/bin/bash
# Wait for the production run to finish, then start the medium-mesh run on the same 8 cores.
P=$HOME/OpenFOAM/atharva-14/run/cyclo2d_prod
M=$HOME/OpenFOAM/atharva-14/run/cyclo2d_og_medium
while pgrep -x foamRun >/dev/null; do sleep 60; done
sleep 30
if tail -n 5 $P/log.mpirun | grep -q "^End"; then
  cd $M; source /opt/openfoam14/etc/bashrc
  echo "medium start $(date)" > chain.status
  mpirun -np 8 foamRun -parallel > log.mpirun 2>&1
  echo "medium exit $? $(date)" >> chain.status
else
  echo "prod did not end cleanly; medium NOT started $(date)" > $M/chain.status
fi
