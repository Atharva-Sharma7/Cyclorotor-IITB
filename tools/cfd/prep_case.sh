#!/usr/bin/env bash
# Prepare an imported cyclo2d case inside WSL (run from the case directory, OpenFOAM env loaded):
#   gmshToFoam -> patch types (empty / wall) -> NCC couples -> checkMesh -> decomposePar
set -e
NP=${1:-8}
gmshToFoam cyclo2d.msh > log.gmshToFoam 2>&1
python3 - <<'EOF'
import re
p = "constant/polyMesh/boundary"; s = open(p).read()
s = re.sub(r"(\n\s*frontAndBack\s*\n\s*\{[^}]*?type\s+)patch;", r"\1empty;", s)
names = ["farInterface", "rotorInterface", "shaft"] + ["rotorHole%d" % i for i in range(1, 5)] \
      + ["bladeDisc%d" % i for i in range(1, 5)] + ["blade%dWall" % i for i in range(1, 5)]
for n in names:
    s = re.sub(r"(\n\s*%s\s*\n\s*\{[^}]*?type\s+)patch;" % n, r"\1wall;", s)
open(p, "w").write(s)
EOF
createNonConformalCouples -overwrite > log.ncc 2>&1
checkMesh > log.checkMesh 2>&1 || true
grep -E "cells:|non-orthogonality|skewness|aspect ratio|Mesh OK|Failed|\*\*\*" log.checkMesh | head -12
foamDictionary -entry numberOfSubdomains -set "$NP" system/decomposeParDict > /dev/null
decomposePar -force > log.decomposePar 2>&1
echo "decomposed into $(ls -d processor* | wc -l) parts"
