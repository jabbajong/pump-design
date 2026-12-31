"""Shared helpers: part records, rendering, clash checking and 2D projection.

Units: millimetres and kilograms throughout.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import cadquery as cq
import vtk
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepLib import BRepLib
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

# material name -> (density kg/m3, render colour)
MATERIALS = {
    "S355 steel, painted": (7850, (0.16, 0.36, 0.56)),
    "S355 steel, rubber lined": (7850, (0.20, 0.45, 0.62)),
    "S355 steel, galvanised": (7850, (0.62, 0.66, 0.70)),
    "Duplex 2205": (7800, (0.75, 0.76, 0.78)),
    "Super duplex 2507": (7800, (0.82, 0.83, 0.86)),
    "4140 steel": (7850, (0.45, 0.46, 0.50)),
    "4140, hard chrome": (7850, (0.88, 0.90, 0.93)),
    "Natural rubber": (1100, (0.72, 0.30, 0.20)),
    "Reinforced rubber": (1250, (0.55, 0.22, 0.16)),
    "EPDM": (1150, (0.22, 0.22, 0.24)),
    "Polyurethane 90A": (1200, (0.90, 0.62, 0.10)),
    "UHMWPE": (940, (0.92, 0.92, 0.85)),
    "Bronze": (8800, (0.72, 0.52, 0.25)),
    "Purchased assembly": (3000, (0.35, 0.55, 0.35)),
    "Cast iron": (7200, (0.30, 0.32, 0.34)),
    "White iron 28Cr (A49 type)": (7600, (0.55, 0.50, 0.45)),
    "Silicon carbide": (3100, (0.15, 0.15, 0.17)),
    "Tungsten carbide": (14500, (0.25, 0.25, 0.28)),
}


@dataclass
class Part:
    name: str
    shape: cq.Shape
    material: str
    group: str = "structure"          # structure | wear | drive | fastener | guard
    explode: tuple = (0.0, 0.0, 0.0)  # offset used in exploded view, mm
    number: int = 0                   # balloon / parts-list number
    mass_override: float | None = None
    colour: tuple | None = None

    @property
    def volume_mm3(self) -> float:
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(self.shape.wrapped, props)
        return props.Mass()

    @property
    def mass(self) -> float:
        if self.mass_override is not None:
            return self.mass_override
        return self.volume_mm3 * 1e-9 * MATERIALS[self.material][0]

    @property
    def rgb(self):
        return self.colour or MATERIALS[self.material][1]


def is_valid(shape: cq.Shape) -> bool:
    return BRepCheck_Analyzer(shape.wrapped).IsValid()


def common_volume(a: cq.Shape, b: cq.Shape) -> float:
    op = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    op.Build()
    if not op.IsDone():
        raise RuntimeError("boolean common failed")
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(op.Shape(), props)
    return props.Mass()


def bbox_overlap(a, b, tol=0.05):
    return not (a.xmax < b.xmin + tol or b.xmax < a.xmin + tol or
                a.ymax < b.ymin + tol or b.ymax < a.ymin + tol or
                a.zmax < b.zmin + tol or b.zmax < a.zmin + tol)


def clash_check(parts, tol_mm3=50.0):
    """Return [(name_a, name_b, volume_mm3)] for every interfering pair."""
    boxes = [p.shape.BoundingBox() for p in parts]
    clashes, tested = [], 0
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            if not bbox_overlap(boxes[i], boxes[j]):
                continue
            tested += 1
            v = common_volume(parts[i].shape, parts[j].shape)
            if v > tol_mm3:
                clashes.append((parts[i].name, parts[j].name, v))
    return clashes, tested


# ---------------------------------------------------------------- rendering
def _polydata(shape: cq.Shape, tol=0.6):
    verts, tris = shape.tessellate(tol, 0.25)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3)
        for i in t:
            cells.InsertCellPoint(i)
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    return pd


def _balloons(ren, anchors, corners, view, up, spacing=135.0):
    """Item numbers in a column each side of the picture, with leader lines."""
    def unit(v):
        n = math.sqrt(sum(c * c for c in v))
        return [c / n for c in v]

    def cross(a, b):
        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

    def dot(a, b):
        return sum(i * j for i, j in zip(a, b))

    fwd = unit([-c for c in view])
    right = unit(cross(fwd, up))
    vert = cross(right, fwd)
    xs = [dot(c, right) for c in corners]
    edges = (min(xs) - 130, max(xs) + 130)
    mid = 0.0                                       # the pump axis
    for side, edge in enumerate(edges):
        group = [(n, c) for n, c in anchors if (dot(c, right) >= mid) == bool(side)]
        group.sort(key=lambda g: -dot(g[1], vert))
        last = None
        for n, c in group:
            v = dot(c, vert)
            if last is not None and last - v < spacing:
                v = last - spacing
            last = v
            d = dot(c, fwd)
            tip = [c[i] - 3000 * fwd[i] for i in range(3)]          # in front of the model
            pos = [right[i] * edge + vert[i] * v + (d - 3000) * fwd[i] for i in range(3)]
            line = vtk.vtkLineSource()
            line.SetPoint1(*tip)
            line.SetPoint2(*pos)
            m = vtk.vtkPolyDataMapper()
            m.SetInputConnection(line.GetOutputPort())
            a = vtk.vtkActor()
            a.SetMapper(m)
            a.GetProperty().SetColor(0.35, 0.35, 0.35)
            a.GetProperty().SetLighting(False)
            ren.AddActor(a)
            t = vtk.vtkBillboardTextActor3D()
            t.SetInput(str(n))
            t.SetPosition(*pos)
            tp = t.GetTextProperty()
            tp.SetFontSize(26)
            tp.SetColor(0, 0, 0)
            tp.SetBackgroundColor(1, 1, 1)
            tp.SetBackgroundOpacity(1.0)
            tp.SetFrame(True)
            tp.SetFrameColor(0, 0, 0)
            tp.SetJustificationToCentered()
            tp.SetVerticalJustificationToCentered()
            ren.AddActor(t)


def render(parts, filename, view=(1, -1, 0.6), up=(0, 0, 1), size=(1800, 1400),
           explode=0.0, cut=None, labels=False, zoom=1.0, focus=None):
    """cut = a cq.Shape removed from every part before rendering (section view)."""
    ren = vtk.vtkRenderer()
    ren.SetBackground(1, 1, 1)
    seen, anchors, corners = set(), [], []
    for p in parts:
        shape = p.shape
        if cut is not None:
            shape = shape.cut(cut)
            if not shape.Solids():
                continue
        if explode:
            shape = shape.translate(cq.Vector(*[c * explode for c in p.explode]))
        pd = _polydata(shape)
        norms = vtk.vtkPolyDataNormals()
        norms.SetInputData(pd)
        norms.SetFeatureAngle(35)
        norms.SplittingOn()
        m = vtk.vtkPolyDataMapper()
        m.SetInputConnection(norms.GetOutputPort())
        a = vtk.vtkActor()
        a.SetMapper(m)
        pr = a.GetProperty()
        pr.SetColor(*p.rgb)
        pr.SetAmbient(0.28)
        pr.SetDiffuse(0.72)
        pr.SetSpecular(0.12)
        ren.AddActor(a)
        fe = vtk.vtkFeatureEdges()
        fe.SetInputData(pd)
        fe.BoundaryEdgesOn()
        fe.FeatureEdgesOn()
        fe.SetFeatureAngle(30)
        fe.ManifoldEdgesOff()
        fe.NonManifoldEdgesOff()
        fe.ColoringOff()
        em = vtk.vtkPolyDataMapper()
        em.SetInputConnection(fe.GetOutputPort())
        ea = vtk.vtkActor()
        ea.SetMapper(em)
        ea.GetProperty().SetColor(0.08, 0.08, 0.1)
        ea.GetProperty().SetLineWidth(1.2)
        ren.AddActor(ea)
        if labels and p.number and p.number not in seen:
            seen.add(p.number)
            bb = shape.BoundingBox()
            sols = shape.Solids()
            c = max(sols, key=lambda q: q.Volume()).Center() if sols else bb.center
            anchors.append((p.number, (c.x, c.y, c.z)))
        if labels:
            bb = shape.BoundingBox()
            corners += [(x, y, z) for x in (bb.xmin, bb.xmax) for y in (bb.ymin, bb.ymax) for z in (bb.zmin, bb.zmax)]
    if labels and anchors:
        _balloons(ren, anchors, corners, view, up)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetMultiSamples(8)
    win.AddRenderer(ren)
    win.SetSize(*size)
    cam = ren.GetActiveCamera()
    cam.ParallelProjectionOn()
    ren.ResetCamera()
    f = focus or cam.GetFocalPoint()
    d = cam.GetDistance()
    n = math.sqrt(sum(c * c for c in view))
    cam.SetFocalPoint(*f)
    cam.SetPosition(*[f[i] + d * view[i] / n for i in range(3)])
    cam.SetViewUp(*up)
    ren.ResetCamera()
    cam.Zoom(zoom)
    ren.ResetCameraClippingRange()
    win.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.Update()
    wr = vtk.vtkPNGWriter()
    wr.SetFileName(str(filename))
    wr.SetInputConnection(w2i.GetOutputPort())
    wr.Write()


# ---------------------------------------------------------------- 2D views
def _edges_to_polylines(compound, deflection=0.3):
    lines = []
    if compound is None or compound.IsNull():
        return lines
    BRepLib.BuildCurves3d_s(compound)
    ex = TopExp_Explorer(compound, TopAbs_EDGE)
    while ex.More():
        edge = TopoDS.Edge_s(ex.Current())
        ex.Next()
        if BRep_Tool.Degenerated_s(edge):
            continue
        curve = BRepAdaptor_Curve(edge)
        d = GCPnts_QuasiUniformDeflection(curve, deflection)
        if not d.IsDone() or d.NbPoints() < 2:
            continue
        pts = []
        for i in range(1, d.NbPoints() + 1):
            p = d.Value(i)
            pts.append((p.X(), p.Y()))
        lines.append(pts)
    return lines


def project(shape: cq.Shape, direction, xdir, hidden=True):
    """Hidden-line projection. Returns (visible_polylines, hidden_polylines).

    direction points from the model towards the viewer; xdir is the model
    axis that should run to the right on the page.
    """
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    ax = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*direction), gp_Dir(*xdir))
    algo.Projector(HLRAlgo_Projector(ax))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    vis = []
    for c in (h.VCompound(), h.OutLineVCompound(), h.Rg1LineVCompound()):
        vis += _edges_to_polylines(c)
    hid = []
    if hidden:
        for c in (h.HCompound(), h.OutLineHCompound()):
            hid += _edges_to_polylines(c)
    return vis, hid
