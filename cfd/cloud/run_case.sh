#!/bin/bash
# Stage and run one packaged cyclo2d case on the cloud VM, restart-safe (startFrom latestTime). Usage:
#   bash run_case.sh <case.tar.gz> [ranks]      (default ranks = nproc)
# Log: ~/run/<case>/log.mpirun ; status: ~/run/<case>.status . Survives logout (nohup/setsid).
set -e
source /opt/openfoam14/etc/bashrc
TAR=$1; NP=${2:-$(nproc)}; C=$(basename "$TAR" .tar.gz); D=~/run/$C; mkdir -p ~/run
if [ ! -d "$D/processor0" ]; then
  rm -rf "$D"; mkdir -p "$D"; tar -xzf "$TAR" -C "$D"
  find "$D" -type f ! -name "*.msh" -exec sed -i 's/\r$//' {} +
  (cd "$D" && bash prep_case.sh "$NP")
fi
cd "$D"
if [ -f log.mpirun ] && tail -n 5 log.mpirun | grep -q "^End"; then echo "$C already ended"; exit 0; fi
echo "$C start $(date -u) np $NP" >> ~/run/$C.status
setsid nohup bash -c "mpirun -np $NP --bind-to core foamRun -parallel >> log.mpirun 2>&1; echo \"$C exit \$? \$(date -u)\" >> ~/run/$C.status" > /dev/null 2>&1 < /dev/null &
echo "started $C on $NP ranks"
