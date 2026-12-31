"""Build an OpenFOAM case for stage 1 of the pump (clean water).

Run with the CAD Python:  python make_case.py CASE_DIR
Geometry comes from cad/model.py and cad/params.py, so it is the same impeller as the CAD.
Simplifications: no sand, no interstage bush leak, no liner gaps or screw heads, one stage only.
"""
import math
import os
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cad"))
import params as p  # noqa: E402
import model  # noqa: E402

CASE = Path(sys.argv[1])
Q = p.Q_DUTY
OMEGA = p.N_RPM * math.pi / 30
NU = 7.0e-7

zc = p.Z_C1
zt, zb = zc + p.CAV_W / 2, zc - p.CAV_W / 2
Z_IN = zt + 200.0          # inlet face
Z_ROT_TOP = zt + 60.0      # top of the rotating mesh zone
R_ROT = 180.0
Y_OUT = 500.0              # outlet face
V = cq.Vector


def cyl(r, start, direction, length):
    return cq.Solid.makeCylinder(r, length, V(*start), V(*direction))


# ---- water space (stationary walls) -----------------------------------------
x = p.D3 / 2
y0 = model.BOSS_Y + 18
water = cyl(p.D3 / 2, (0, 0, zb), (0, 0, 1), p.CAV_W)
water = water.fuse(cyl(p.EYE1_D / 2 + 4, (0, 0, zt - 2), (0, 0, 1), Z_IN - zt + 2),
                   cyl(p.THROAT_D / 2, (x, -10, zc), (0, 1, 0), y0 + 10),
                   cq.Solid.makeCone(p.THROAT_D / 2, p.DISCH_D / 2, 400 - y0, V(x, y0, zc), V(0, 1, 0)),
                   cyl(p.DISCH_D / 2, (x, 400, zc), (0, 1, 0), Y_OUT - 400))

groups = {"casing": [], "inlet": [], "outlet": []}
for f in water.Faces():
    c = f.Center()
    if f.geomType() == "PLANE" and abs(c.z - Z_IN) < 0.01:
        groups["inlet"].append(f)
    elif f.geomType() == "PLANE" and abs(c.y - Y_OUT) < 0.01:
        groups["outlet"].append(f)
    else:
        groups["casing"].append(f)
assert all(groups.values()), {k: len(v) for k, v in groups.items()}

# ---- rotating parts ----------------------------------------------------------
imp = model.impeller(1)
plug = cyl(p.HUB1_D / 2 - 2, (0, 0, zc - p.IMP_W / 2 + 0.5), (0, 0, 1), zt - (zc - p.IMP_W / 2 + 0.5))
rotor = imp.fuse(plug, cyl(p.NECK_D / 2, (0, 0, zt - 1), (0, 0, 1), Z_ROT_TOP - zt + 1))
shaft = cyl(p.NECK_D / 2, (0, 0, Z_ROT_TOP), (0, 0, 1), Z_IN - Z_ROT_TOP + 60)


def write_stl(shape, name):
    path = CASE / "constant" / "triSurface" / f"{name}.stl"
    path.parent.mkdir(parents=True, exist_ok=True)
    shape.scale(0.001).exportStl(str(path), 0.00008, 0.15, ascii=True)


for name, faces in groups.items():
    write_stl(cq.Compound.makeCompound(faces), name)
write_stl(rotor, "rotor")
write_stl(shaft, "shaft")
print("rotor solids:", len(rotor.Solids()), "valid:", rotor.isValid())


def foam(rel, cls, body, obj=None):
    path = CASE / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    head = f"FoamFile {{ version 2.0; format ascii; class {cls}; object {obj or path.name}; }}\n"
    path.write_text(head + body)


# ---- mesh ---------------------------------------------------------------------
m = 0.001
lo = (-0.2251, -0.2249, (zb - 40) * m)
hi = (0.2697, 0.5203, (Z_IN + 10) * m)
h = float(os.environ.get("CASE_H", "0.006"))   # background cell size, m
n = [round((hi[i] - lo[i]) / h) for i in range(3)]
verts = [(lo[0], lo[1], lo[2]), (hi[0], lo[1], lo[2]), (hi[0], hi[1], lo[2]), (lo[0], hi[1], lo[2]),
         (lo[0], lo[1], hi[2]), (hi[0], lo[1], hi[2]), (hi[0], hi[1], hi[2]), (lo[0], hi[1], hi[2])]
foam("system/blockMeshDict", "dictionary", f"""
scale 1;
vertices ({' '.join('(%g %g %g)' % v for v in verts)});
blocks (hex (0 1 2 3 4 5 6 7) ({n[0]} {n[1]} {n[2]}) simpleGrading (1 1 1));
boundary ();
""")

surf = "".join(f'    {s} {{ type triSurfaceMesh; file "{s}.stl"; }}\n' for s in
               ("casing", "inlet", "outlet", "rotor", "shaft"))
cylgeo = (f"    rotZone {{ type searchableCylinder; point1 (0 0 {(zb-20)*m}); point2 (0 0 {Z_ROT_TOP*m}); "
          f"radius {R_ROT*m}; }}\n")
foam("system/snappyHexMeshDict", "dictionary", f"""
castellatedMesh true; snap true; addLayers false;
geometry {{
{surf}{cylgeo}}}
castellatedMeshControls {{
    maxLocalCells 2000000; maxGlobalCells 6000000; minRefinementCells 10;
    nCellsBetweenLevels 2; resolveFeatureAngle 30; allowFreeStandingZoneFaces false;
    features ();
    refinementSurfaces {{
        casing {{ level (1 1); patchInfo {{ type wall; }} }}
        inlet  {{ level (1 1); patchInfo {{ type patch; }} }}
        outlet {{ level (1 1); patchInfo {{ type patch; }} }}
        rotor  {{ level (2 2); patchInfo {{ type wall; }} }}
        shaft  {{ level (1 1); patchInfo {{ type wall; }} }}
        rotZone {{ level (1 1); faceType boundary; cellZone rotZone; faceZone rotZone; cellZoneInside inside; }}
    }}
    refinementRegions {{ rotZone {{ mode inside; levels ((1E15 1)); }} }}
    locationInMesh (0.00013 0.20017 {(zc+1.3)*m});
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 80; nRelaxIter 5; nFeatureSnapIter 10;
    implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{}} expansionRatio 1.0; finalLayerThickness 0.3; minThickness 0.1;
    nGrow 0; featureAngle 30; nRelaxIter 3; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10;
    maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0;
    nLayerIter 50; }}
meshQualityControls {{ maxNonOrtho 65; maxBoundarySkewness 20; maxInternalSkewness 4; maxConcave 80;
    minVol 1e-14; minTetQuality 1e-30; minArea -1; minTwist 0.02; minDeterminant 0.001; minFaceWeight 0.05;
    minVolRatio 0.01; minTriangleTwist -1; nSmoothScale 4; errorReduction 0.75;
    relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")

foam("system/createPatchDict", "dictionary", """
pointSync false;
patches (
  { name AMI1; patchInfo { type cyclicAMI; neighbourPatch AMI2; transform noOrdering; matchTolerance 0.001; }
    constructFrom patches; patches (rotZone); }
  { name AMI2; patchInfo { type cyclicAMI; neighbourPatch AMI1; transform noOrdering; matchTolerance 0.001; }
    constructFrom patches; patches (rotZone_slave); }
);
""")

foam("system/decomposeParDict", "dictionary", "numberOfSubdomains 12;\nmethod scotch;\n")

# ---- physics ---------------------------------------------------------------------
foam("constant/transportProperties", "dictionary", f"transportModel Newtonian;\nnu {NU};\n")
foam("constant/turbulenceProperties", "dictionary",
     "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }\n")
foam("constant/MRFProperties", "dictionary", f"""
MRF1 {{ cellZone rotZone; active yes; nonRotatingPatches (casing inlet outlet AMI1 AMI2);
        origin (0 0 0); axis (0 0 1); omega {OMEGA:.3f}; }}
""")

K, W = 0.05, 100.0


def field(name, cls, dims, internal, bcs):
    body = f"dimensions {dims};\ninternalField uniform {internal};\nboundaryField {{\n"
    body += "".join(f'    {k} {{ {v} }}\n' for k, v in bcs.items())
    body += '    "AMI.*" { type cyclicAMI; value $internalField; }\n}\n'
    foam(f"0.orig/{name}", cls, body)


wall = '"(casing|rotor|shaft)"'
field("U", "volVectorField", "[0 1 -1 0 0 0 0]", "(0 0 0)", {
    "casing": "type noSlip;",
    "rotor": f"type rotatingWallVelocity; origin (0 0 0); axis (0 0 1); omega {OMEGA:.3f}; value uniform (0 0 0);",
    "shaft": f"type rotatingWallVelocity; origin (0 0 0); axis (0 0 1); omega {OMEGA:.3f}; value uniform (0 0 0);",
    "inlet": f"type flowRateInletVelocity; volumetricFlowRate {Q}; value uniform (0 0 -1);",
    "outlet": "type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0);"})
field("p", "volScalarField", "[0 2 -2 0 0 0 0]", "0", {
    wall: "type zeroGradient;", "inlet": "type zeroGradient;", "outlet": "type fixedValue; value uniform 0;"})
field("k", "volScalarField", "[0 2 -2 0 0 0 0]", str(K), {
    wall: f"type kqRWallFunction; value uniform {K};", "inlet": f"type fixedValue; value uniform {K};",
    "outlet": f"type inletOutlet; inletValue uniform {K}; value uniform {K};"})
field("omega", "volScalarField", "[0 0 -1 0 0 0 0]", str(W), {
    wall: f"type omegaWallFunction; value uniform {W};", "inlet": f"type fixedValue; value uniform {W};",
    "outlet": f"type inletOutlet; inletValue uniform {W}; value uniform {W};"})
field("nut", "volScalarField", "[0 2 -1 0 0 0 0]", "0", {
    wall: "type nutUSpaldingWallFunction; value uniform 0;", "inlet": "type calculated; value uniform 0;",
    "outlet": "type calculated; value uniform 0;"})

# ---- steady run -------------------------------------------------------------------
functions = """
functions {
    ptot { type pressure; libs (fieldFunctionObjects); mode total; rho rhoInf; rhoInf 1; pRef 0;
           result ptot; writeControl writeTime; executeControl timeStep; executeInterval 1; }
    inH  { type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name inlet;
           operation weightedAverage; weightField phi; fields (ptot); writeFields false; log false;
           writeControl timeStep; writeInterval 1; executeControl timeStep; }
    outH { $inH; name outlet; }
    torque { type forces; libs (forces); patches (rotor shaft); rho rhoInf; rhoInf 1000; CofR (0 0 0);
             writeControl timeStep; writeInterval 1; log false; }
}
"""
foam("system/controlDict.steady", "dictionary", f"""
application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime 2500; deltaT 1;
writeControl timeStep; writeInterval 500; purgeWrite 2; writeFormat binary; writePrecision 8;
timeFormat general; timePrecision 8; runTimeModifiable true;
{functions}""", obj="controlDict")
foam("system/fvSchemes.steady", "dictionary", """
ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; limited cellLimited Gauss linear 1; grad(U) $limited; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind limited;
    div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited corrected 0.33; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.33; }
wallDist { method meshWave; }
""", obj="fvSchemes")
foam("system/fvSolution.steady", "dictionary", """
solvers {
    p { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.05; }
    Phi { $p; }
    "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }
}
SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; }
potentialFlow { nNonOrthogonalCorrectors 3; }
relaxationFactors { fields { p 0.3; } equations { U 0.6; k 0.5; omega 0.5; } }
""", obj="fvSolution")

# ---- turning (sliding mesh) run ----------------------------------------------------
DEG = 1.0
dt = DEG * math.pi / 180 / OMEGA
REV = 2 * math.pi / OMEGA
foam("constant/dynamicMeshDict.turning", "dictionary", f"""
dynamicFvMesh dynamicMotionSolverFvMesh;
motionSolverLibs (fvMotionSolvers);
motionSolver solidBody;
cellZone rotZone;
solidBodyMotionFunction rotatingMotion;
origin (0 0 0); axis (0 0 1); omega {OMEGA:.3f};
""", obj="dynamicMeshDict")
foam("system/fvSchemes.turning", "dictionary", """
ddtSchemes { default Euler; }
gradSchemes { default Gauss linear; limited cellLimited Gauss linear 1; grad(U) $limited; }
divSchemes { default none; div(phi,U) Gauss linearUpwind limited;
    div(phi,k) Gauss upwind; div(phi,omega) Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited corrected 0.33; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.33; }
wallDist { method meshWave; }
""", obj="fvSchemes")
foam("system/fvSolution.turning", "dictionary", """
solvers {
    "pcorr.*" { solver GAMG; smoother DICGaussSeidel; tolerance 1e-2; relTol 0; }
    p { solver GAMG; smoother DICGaussSeidel; tolerance 1e-5; relTol 0.02; }
    pFinal { $p; tolerance 1e-6; relTol 0; }
    Phi { $p; }
    "(U|k|omega).*" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-6; relTol 0; }
}
PIMPLE { correctPhi no; nOuterCorrectors 2; nCorrectors 2; nNonOrthogonalCorrectors 0; }
relaxationFactors { equations { ".*" 1; } }
""", obj="fvSolution")
foam("system/controlDict.turning", "dictionary", f"""
application pimpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime {{END}}; deltaT {dt:.9g};
writeControl timeStep; writeInterval 360; purgeWrite 2; writeFormat binary; writePrecision 8;
timeFormat general; timePrecision 10; runTimeModifiable true;
{functions.rstrip()[:-1]}
    mid {{ type surfaces; libs (sampling); writeControl timeStep; writeInterval 3; surfaceFormat vtk;
          interpolationScheme cellPoint; fields (U p);
          surfaces {{ plane {{ type cuttingPlane; planeType pointAndNormal;
                    pointAndNormalDict {{ point (0 0 {zc * 0.001:.6f}); normal (0 0 1); }} interpolate true; }} }} }}
}}
""", obj="controlDict")
(CASE / "rev_seconds.txt").write_text(f"{REV:.9f} {dt:.9g}\n")
for a in ("controlDict", "fvSchemes", "fvSolution"):
    (CASE / "system" / a).write_text((CASE / "system" / f"{a}.steady").read_text())
print(f"omega {OMEGA:.2f} rad/s, dt {dt*1e6:.1f} us, cavity z {zb:.1f}..{zt:.1f}")
