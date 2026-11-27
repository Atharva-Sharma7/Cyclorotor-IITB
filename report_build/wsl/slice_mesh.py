"""pvpython: cell edges of the z0 face of a 2D (one-cell-thick) OpenFOAM mesh, for drawing the mesh.
   pvpython slice_mesh.py <in.vtk> <out.npz>
Saves seg (N, 2, 2) unique edges, bseg (M, 2, 2) edges used by one cell only (walls, far field and the
non-conformal interfaces) and ncells."""
import sys

import numpy as np
from paraview.simple import LegacyVTKReader, servermanager
from vtk.util.numpy_support import vtk_to_numpy

ds = servermanager.Fetch(LegacyVTKReader(FileNames=[sys.argv[1]]))
pts = vtk_to_numpy(ds.GetPoints().GetData())
z0 = pts[:, 2].min()
m = np.abs(pts[:, 2] - z0) < 1e-9
count = {}
for ci in range(ds.GetNumberOfCells()):
    cell = ds.GetCell(ci)
    ids = [cell.GetPointId(k) for k in range(cell.GetNumberOfPoints())]
    bot = [i for i in ids if m[i]]
    # order the bottom-face points by angle about their centroid (faces are convex polygons)
    c = pts[bot, :2].mean(axis=0)
    ang = np.arctan2(pts[bot, 1] - c[1], pts[bot, 0] - c[0])
    ring = [bot[j] for j in np.argsort(ang)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        key = (a, b) if a < b else (b, a)
        count[key] = count.get(key, 0) + 1
keys = np.array(list(count.keys()), dtype=np.int64)
cnt = np.array(list(count.values()))
seg = pts[keys][:, :, :2].astype(np.float32)
np.savez_compressed(sys.argv[2], seg=seg, bseg=seg[cnt == 1], ncells=ds.GetNumberOfCells())
print("saved", sys.argv[2], len(seg), "edges", int((cnt == 1).sum()), "boundary edges", ds.GetNumberOfCells(), "cells")
