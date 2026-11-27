#!/bin/bash
# Quick diagnosis when a queue stops: VM boot time, log tails, latest written times.
R=$HOME/OpenFOAM/atharv_kshatriya-14/run
echo "WSL booted: $(uptime -s)   now: $(date -u)"
for c in cyclo2d_og_medium cyclo2d_og_1880 cyclo2d_prod; do
  [ -f "$R/$c/log.mpirun" ] || continue
  echo "== $c (log modified $(date -u -r "$R/$c/log.mpirun" '+%F %H:%M UTC'))"
  tail -n 4 "$R/$c/log.mpirun"
  echo "latest written times: $(ls -d "$R/$c"/processor0/[0-9]* | xargs -n1 basename | sort -g | tail -2 | tr '\n' ' ')"
done
