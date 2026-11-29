#!/bin/bash
# Verify the latest written time is complete on every processor before a restart.
# Usage: check_restart.sh [--fix]   (--fix deletes an incomplete latest time so latestTime falls back one step)
R=$HOME/OpenFOAM/atharv_kshatriya-14/run
for c in cyclo2d_og_medium cyclo2d_og_1880 cyclo2d_prod cyclo2d_og_dtcheck cyclo2d_og_outer6; do
  [ -d "$R/$c/processor0" ] || continue
  t=$(ls -d "$R/$c"/processor0/[0-9]* | xargs -n1 basename | sort -g | tail -1)
  ref=$(ls "$R/$c/processor0/$t" | wc -l); ok=1
  for p in "$R/$c"/processor*; do
    [ -d "$p/$t" ] || { ok=0; echo "$c: $t missing in $(basename $p)"; continue; }
    n=$(ls "$p/$t" | wc -l); [ "$n" = "$ref" ] || { ok=0; echo "$c: $(basename $p)/$t has $n entries vs $ref"; }
    for f in U p k omega nut; do [ -s "$p/$t/$f" ] || { ok=0; echo "$c: $(basename $p)/$t/$f empty or missing"; }; done
  done
  if [ $ok = 1 ]; then echo "$c: latest time $t complete on all processors ($ref entries)"
  elif [ "$1" = "--fix" ]; then rm -rf "$R/$c"/processor*/"$t"; echo "$c: removed incomplete $t"; fi
done
