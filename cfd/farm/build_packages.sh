#!/bin/bash
# Build the team-laptop kit C:\CycloProp\cyclo_farm (farm.sh, TEAM_STEPS.md, cases/*.tar.gz, results/).
# Each case package = the committed case dictionaries (cfd/og_*) + its gmsh mesh + tools/cfd/prep_case.sh, with LF line
# endings. Meshes come from the generator folder GEN (make_cyclo2d.py output); a missing mesh is an error, never rebuilt
# silently. Run from Git Bash or WSL:  bash cfd/farm/build_packages.sh [case ...]   (default: all cases below)
set -euo pipefail
REPO=$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/../.." && pwd)
case "$REPO" in /mnt/*) W=/mnt/c ;; *) W=/c ;; esac
GEN=${GEN:-"$W/Users/ATHARV KSHATRIYA/AppData/Local/Temp/cyclo_gen"}
OUT=${OUT:-"$W/CycloProp/cyclo_farm"}

# package name | case dictionaries | mesh (md5 checked against the value recorded when the case was made)
CASES="
cyclo2d_og_rod1135|og_rod1135|rod1135|56160bd3916cc85892f2ddf993eae616
cyclo2d_og_rod1135_2495|og_rod1135_2495|rod1135_2495|56160bd3916cc85892f2ddf993eae616
cyclo2d_og_rod1135_2495_hot40|og_rod1135_2495_hot40|rod1135_2495|56160bd3916cc85892f2ddf993eae616
cyclo2d_og_rod1141|og_rod1141|rod1141|d334c734f0657c848adce54289d31669
cyclo2d_og_2495|og_2495|r2495|0e2c49064d969ee91ce2a8e1dd552eb8
cyclo2d_og_2495_xw4p|og_2495_xw4p|r2495|0e2c49064d969ee91ce2a8e1dd552eb8
cyclo2d_og_2495_xw4m|og_2495_xw4m|r2495|0e2c49064d969ee91ce2a8e1dd552eb8
cyclo2d_og_gridcheck|og_gridcheck|prod|0e2c49064d969ee91ce2a8e1dd552eb8
"
want=" ${*:-all} "
mkdir -p "$OUT/cases" "$OUT/results"
for f in farm.sh TEAM_STEPS.md; do
  [ -f "$REPO/cfd/farm/$f" ] && sed 's/\r$//' "$REPO/cfd/farm/$f" > "$OUT/$f"
done
chmod +x "$OUT/farm.sh" 2> /dev/null || true
echo "$CASES" | while IFS='|' read -r name dict mesh md5; do
  [ -n "$name" ] || continue
  [[ "$want" == *" all "* || "$want" == *" $name "* ]] || continue
  msh="$GEN/$mesh/cyclo2d.msh"
  [ -f "$msh" ] || { echo "MISSING mesh $msh for $name"; exit 1; }
  got=$(md5sum "$msh" | cut -c1-32)
  [ "$got" = "$md5" ] || { echo "MESH CHANGED for $name: md5 $got, expected $md5"; exit 1; }
  st=$(mktemp -d)
  cp -r "$REPO/cfd/$dict/0" "$REPO/cfd/$dict/constant" "$REPO/cfd/$dict/system" "$REPO/cfd/$dict/case_meta.txt" "$st/"
  rm -rf "$st/constant/polyMesh"
  cp "$REPO/tools/cfd/prep_case.sh" "$st/"
  find "$st" -type f -exec sed -i 's/\r$//' {} +
  cp "$msh" "$st/cyclo2d.msh"
  printf 'package = %s\ncase_dictionaries = cfd/%s\nmesh = %s (md5 %s)\nbuilt = %s\n' \
    "$name" "$dict" "$mesh/cyclo2d.msh" "$md5" "$(date -u)" > "$st/farm_manifest.txt"
  tar -czf "$OUT/cases/$name.tar.gz" -C "$st" .
  rm -rf "$st"
  echo "built $name.tar.gz ($(du -h "$OUT/cases/$name.tar.gz" | cut -f1))"
done
