"""pvpython (no rendering): read a foamToVTK legacy file, compute vorticity, keep the cell data on
the z mid-plane and save cell centres + fields + cell polygons to .npz for matplotlib.
   pvpython slice_npz.py <in.vtk> <out.npz>
"""
import sys
import numpy as np
from paraview.simple import LegacyVTKReader, Gradient, CellCenters, servermanager, CellDatatoPointData
from vtk.util.numpy_support import vtk_to_numpy

src = LegacyVTKReader(FileNames=[sys.argv[1]])
# vorticity from point-interpolated U (cell-data gradient of a 1-cell-thick 2D mesh is noisy in z only)
c2p = CellDatatoPointData(Input=src)
c2p.PassCellData = 1
try:
    g = Gradient(Input=c2p, ScalarArray=["POINTS", "U"], ComputeVorticity=1)
except Exception:  # ParaView < 5.10 name
    from paraview.simple import GradientOfUnstructuredDataSet
    g = GradientOfUnstructuredDataSet(Input=c2p, ScalarArray=["POINTS", "U"], ComputeVorticity=1)
g.UpdatePipeline()
ds = servermanager.Fetch(g)
pts = vtk_to_numpy(ds.GetPoints().GetData())
pd = ds.GetPointData()
U = vtk_to_numpy(pd.GetArray("U"))
p = vtk_to_numpy(pd.GetArray("p"))
w = vtk_to_numpy(pd.GetArray("Vorticity"))[:, 2]
# keep the z = 0 face points (the 2D mesh has two identical point layers)
z0 = pts[:, 2].min()
m = np.abs(pts[:, 2] - z0) < 1e-9
# triangulate the bottom faces of every cell for tripcolor (cells are prisms/hexes, 1 layer)
idx = -np.ones(len(pts), dtype=np.int64); idx[np.where(m)[0]] = np.arange(m.sum())
tris = []
for ci in range(ds.GetNumberOfCells()):
    cell = ds.GetCell(ci)
    ids = [cell.GetPointId(k) for k in range(cell.GetNumberOfPoints())]
    bot = [i for i in ids if m[i]]
    for k in range(1, len(bot) - 1):
        tris.append((idx[bot[0]], idx[bot[k]], idx[bot[k + 1]]))
np.savez_compressed(sys.argv[2], x=pts[m, 0], y=pts[m, 1], ux=U[m, 0], uy=U[m, 1], p=p[m], wz=w[m],
                    tri=np.array(tris, dtype=np.int32))
print("saved", sys.argv[2], m.sum(), "points", len(tris), "triangles")
