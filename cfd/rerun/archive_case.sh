#!/bin/bash
# Copy a finished case's evidence (force histories, meta, checkMesh, log head/tail) into the repo's
# cfd/results/<case>/ — same layout as cfd/results/cyclo2d_og_prod. Usage: archive_case.sh <case_name>
c=$1
R=$HOME/OpenFOAM/atharv_kshatriya-14/run/$c
D=/mnt/c/CycloProp/Cyclorotor-IITB-main/cfd/results/$c
mkdir -p "$D"
rm -rf "$D/postProcessing"; cp -r "$R/postProcessing" "$D"/
cp "$R/case_meta.txt" "$D"/
cp "$R/log.checkMesh" "$D"/ 2>/dev/null
head -n 60 "$R/log.mpirun" > "$D/log.mpirun.head"
tail -n 60 "$R/log.mpirun" > "$D/log.mpirun.tail"
grep -c "FOAM Warning" "$R/log.mpirun" | sed 's/^/FOAM warnings in log: /' > "$D/log.warnings.txt"
echo "archived $c -> $D ($(du -sh "$D" | cut -f1))"
