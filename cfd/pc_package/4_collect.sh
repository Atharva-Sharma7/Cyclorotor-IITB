#!/bin/bash
# Pack the results needed for post-processing (force histories, logs, case set-up) into one small zip.
# Send that zip back for analysis; the large time folders stay on the drive.
RUN=$(dirname "$(realpath "$0")")
OUT=$RUN/cycloprop_cfd_results_$(date -u +%Y%m%d_%H%M).zip
cd "$RUN" || exit 1
files=()
for c in $(cat queue.txt); do
  [ -d "$c" ] || continue
  gzip -kf "$c/log.mpirun" 2>/dev/null
  for f in "$c"/postProcessing "$c"/log.mpirun.gz "$c"/log.checkMesh "$c"/log.decomposePar "$c"/chain.status \
           "$c"/case_meta.txt "$c"/RESTARTED_FROM "$c"/system "$c"/constant/dynamicMeshDict; do
    [ -e "$f" ] && files+=("$f")
  done
done
files+=(queue.log queue.txt NP)
zip -qr "$OUT" "${files[@]}"
echo "Results packed: $OUT ($(du -h "$OUT" | cut -f1))"
echo "Opening the folder in Windows Explorer: copy the zip from there and send it back."
command -v explorer.exe > /dev/null && (cd "$RUN" && explorer.exe . ) || true
