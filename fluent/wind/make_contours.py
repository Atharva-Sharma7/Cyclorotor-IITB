"""Contour pictures from the 4 flow snapshots of a finished wind case (28-11-2026).
  python make_contours.py <case folder>      -> writes <case>/contours.jou and <case>/CONTOURS.cmd
Double-click CONTOURS.cmd (Ansys Fluent 2026 R1, batch, no window): for each snapN.dat.h5 it saves
contours/snapN_pressure.png, snapN_velocity.png and snapN_vectors.png, zoomed on the rotor (0.9 m x 0.68 m view).
GUI equivalent: File > Read > Case (partNN.cas.h5) and Data (snapN.dat.h5); Results > Graphics > Contours
(Static Pressure / Velocity Magnitude, filled) and Vectors (Velocity, coloured by Velocity Magnitude); File > Save Picture."""
import sys
from pathlib import Path

C = Path(sys.argv[1]).resolve()
cas = sorted(C.glob("part[0-9][0-9].cas.h5"))[-1].name
snaps = sorted(C.glob("snap[0-9].dat.h5"))
assert snaps, "no snapN.dat.h5 in %s" % C
VIEW = ['/display/set/picture/driver png',
     '/display/set/picture/use-window-resolution? no',
     '/display/set/picture/x-resolution 1600',
     '/display/set/picture/y-resolution 1200',
     '/display/set/contours/filled-contours? yes',
     '/display/set/contours/node-values? yes',
     '/views/camera/target 0 0 0',
     '/views/camera/position 0 0 2',
     '/views/camera/up-vector 0 1 0',
        '/views/camera/field 0.9 0.675']
j = ['/file/set-batch-options no yes yes no', '/file/start-transcript "contours.trn"']
if not all(s.with_name("snap%s.cas.h5" % s.name[4]).exists() for s in snaps):
    j += ['/file/read-case "%s"' % cas]                 # fallback path: data-only snapshots go into the last case
for s in snaps:
    k = s.name[4]
    sc = s.with_name("snap%s.cas.h5" % k)
    # case + data written together (folders from 43df831 on): blades are at the snapshot's position.
    # Older folders have data only: read into the last case; check that snap1-3 vectors line up with the blades.
    # The picture and view settings may live in the case, so they are set again after every read.
    j += ['/file/read-case-data "%s"' % sc.name if sc.exists() else '/file/read-data "%s"' % s.name] + VIEW
    j += ['/display/contour pressure , ,',
          '/display/save-picture "contours/snap%s_pressure.png"' % k,
          '/display/contour velocity-magnitude , ,',
          '/display/save-picture "contours/snap%s_velocity.png"' % k,
          '/display/vector velocity velocity-magnitude , , 0.4 10',   # scale 0.4, every 10th cell (2 2 was a tangle, test 28-11)
          '/display/save-picture "contours/snap%s_vectors.png"' % k]
j += ['(display "CONTOURS-COMPLETE")', '/file/stop-transcript', '/exit yes', '']
(C / "contours.jou").write_text("\n".join(j), encoding="ascii")
(C / "CONTOURS.cmd").write_text(
    '@echo off\ncd /d "%~dp0"\nif not exist contours mkdir contours\n'
    'set "FL=%AWP_ROOT261%\\fluent\\ntbin\\win64\\fluent.exe"\n'
    # -hidden (Windows): full graphics, no window. -g has no graphics, so save-picture fails (test 28-11-2026 12:47);
    # -hidden checked 13:48 on A2_2485: pressure and velocity pictures correct
    '"%FL%" 2ddp -hidden -t1 -wait -i contours.jou >contours.log 2>&1\n'
    'findstr /c:"CONTOURS-COMPLETE" contours.trn >nul 2>&1 && echo Pictures are in the contours folder. || echo FAILED: see contours.log\n'
    'if /i not "%~1"=="auto" pause\n', encoding="ascii")
print("wrote", C / "contours.jou", "for", len(snaps), "snapshots, case", cas)
