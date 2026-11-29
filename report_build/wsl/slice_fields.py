"""pvpython (no rendering): read a foamToVTK legacy file, compute vorticity, keep the z0 face points and
save points + fields + triangles to .npz for matplotlib.   pvpython slice_fields.py <in.vtk> <out.npz>
Adapted from repo cfd/results/cyclo2d_og_prod/render/slice_npz.py (same method, vectorised triangulation)."""
import sys

import numpy as np
from paraview.simple import LegacyVTKReader, CellDatatoPointData, servermanager
from vtk.util.numpy_support import vtk_to_numpy

src = LegacyVTKReader(FileNames=[sys.argv[1]])
c2p = CellDatatoPointData(Input=src)
c2p.PassCellData = 1
try:
    from paraview.simple import Gradient
    g = Gradient(Input=c2p, ScalarArray=["POINTS", "U"], ComputeVorticity=1)
except Exception:  # older ParaView name
    from paraview.simple import GradientOfUnstructuredDataSet
    g = GradientOfUnstructuredDataSet(Input=c2p, ScalarArray=["POINTS", "U"], ComputeVorticity=1)
g.UpdatePipeline()
ds = servermanager.Fetch(g)
pts = vtk_to_numpy(ds.GetPoints().GetData())
pd = ds.GetPointData()
U = vtk_to_numpy(pd.GetArray("U"))
p = vtk_to_numpy(pd.GetArray("p"))
w = vtk_to_numpy(pd.GetArray("Vorticity"))[:, 2]
z0 = pts[:, 2].min()
m = np.abs(pts[:, 2] - z0) < 1e-9
idx = -np.ones(len(pts), dtype=np.int64)
idx[np.where(m)[0]] = np.arange(m.sum())
tris = []
for ci in range(ds.GetNumberOfCells()):
    cell = ds.GetCell(ci)
    bot = [i for i in (cell.GetPointId(k) for k in range(cell.GetNumberOfPoints())) if m[i]]
    for k in range(1, len(bot) - 1):
        tris.append((idx[bot[0]], idx[bot[k]], idx[bot[k + 1]]))
np.savez_compressed(sys.argv[2], x=pts[m, 0].astype(np.float32), y=pts[m, 1].astype(np.float32),
                    ux=U[m, 0].astype(np.float32), uy=U[m, 1].astype(np.float32), p=p[m].astype(np.float32),
                    wz=w[m].astype(np.float32), tri=np.array(tris, dtype=np.int32))
print("saved", sys.argv[2], int(m.sum()), "points", len(tris), "triangles")
