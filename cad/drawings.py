"""Dimensioned A3 drawings of the main parts, projected from the CAD solids."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.collections import LineCollection, PolyCollection  # noqa: E402
import cadquery as cq  # noqa: E402

import cadlib  # noqa: E402
import model  # noqa: E402
import params as p  # noqa: E402

OUT = ROOT / "drawings"
OUT.mkdir(exist_ok=True)
A3 = (16.54, 11.69)
parts = model.build()
by = {x.name: x for x in parts}
mass = {x.name: x.mass for x in parts}
FS = 7.5

TOP = ((0, 0, 1), (1, 0, 0))        # looking down
FRONT = ((0, -1, 0), (1, 0, 0))     # looking along +y, z up
SIDE = ((1, 0, 0), (0, 1, 0))       # looking along -x, z up


class View:
    """An axes at a true scale of 1:n on an A3 sheet."""

    def __init__(self, fig, rect, scale, centre, title):
        self.ax = fig.add_axes(rect)
        w, h = rect[2] * A3[0] * 25.4 * scale, rect[3] * A3[1] * 25.4 * scale
        self.ax.set_xlim(centre[0] - w / 2, centre[0] + w / 2)
        self.ax.set_ylim(centre[1] - h / 2, centre[1] + h / 2)
        self.ax.axis("off")
        self.ax.set_title(f"{title}   (1:{scale})", fontsize=9, loc="left")

    def lines(self, shape, direction, hidden=True):
        vis, hid = cadlib.project(shape, direction[0], direction[1], hidden=hidden)
        self.ax.add_collection(LineCollection(hid, colors="0.55", linewidths=0.35, linestyles=(0, (4, 2))))
        self.ax.add_collection(LineCollection(vis, colors="black", linewidths=0.6))

    def cut_face(self, shape, origin, normal, axes=(0, 2), colour="0.78", hatch=None):
        """Shade where the plane cuts the solid. axes picks the two model axes shown."""
        plane = cq.Face.makePlane(5000, 5000, cq.Vector(*origin), cq.Vector(*normal))
        common = shape.intersect(plane)
        tris = []
        for f in common.Faces():
            verts, idx = f.tessellate(0.15, 0.15)
            for t in idx:
                tris.append([(verts[i].toTuple()[axes[0]], verts[i].toTuple()[axes[1]]) for i in t])
        self.ax.add_collection(PolyCollection(tris, facecolors=colour, edgecolors=colour, linewidths=0.2, zorder=0))

    # -- dimensions -------------------------------------------------------
    def _arrow(self, a, b):
        self.ax.annotate("", xy=a, xytext=b, arrowprops=dict(arrowstyle="<|-|>", lw=0.5, color="#1f4e79",
                                                              mutation_scale=6, shrinkA=0, shrinkB=0))

    def _ext(self, a, b):
        self.ax.plot([a[0], b[0]], [a[1], b[1]], color="#1f4e79", lw=0.35)

    def dim_h(self, x1, x2, y_from, y_dim, text=None):
        for x in (x1, x2):
            self._ext((x, y_from), (x, y_dim + math.copysign(3, y_dim - y_from) * 1.0))
        self._arrow((x1, y_dim), (x2, y_dim))
        self.ax.text((x1 + x2) / 2, y_dim, text or f"{abs(x2 - x1):g}", fontsize=FS, ha="center", va="bottom",
                     color="#1f4e79", bbox=dict(fc="white", ec="none", pad=0.4))

    def dim_v(self, y1, y2, x_from, x_dim, text=None):
        for y in (y1, y2):
            self._ext((x_from, y), (x_dim + math.copysign(3, x_dim - x_from), y))
        self._arrow((x_dim, y1), (x_dim, y2))
        self.ax.text(x_dim, (y1 + y2) / 2, text or f"{abs(y2 - y1):g}", fontsize=FS, ha="right", va="center",
                     rotation=90, color="#1f4e79", bbox=dict(fc="white", ec="none", pad=0.4))

    def note(self, tip, at, text, ha="left"):
        self.ax.annotate(text, xy=tip, xytext=at, fontsize=FS, ha=ha, va="center", color="#1f4e79",
                         arrowprops=dict(arrowstyle="-|>", lw=0.5, color="#1f4e79", mutation_scale=6))

    def centre_lines(self, cx, cy, r):
        for a, b in (((cx - r, cy), (cx + r, cy)), ((cx, cy - r), (cx, cy + r))):
            self.ax.plot([a[0], b[0]], [a[1], b[1]], color="0.35", lw=0.35, ls=(0, (10, 3, 2, 3)))

    def pcd(self, d):
        self.ax.add_patch(plt.Circle((0, 0), d / 2, fill=False, color="0.35", lw=0.35, ls=(0, (10, 3, 2, 3))))


def sheet(number, title, notes):
    fig = plt.figure(figsize=A3)
    fig.patches.append(plt.Rectangle((0.008, 0.01), 0.984, 0.98, fill=False, lw=1.0, transform=fig.transFigure))
    fig.text(0.015, 0.155, "\n".join(notes), fontsize=7.6, va="top", family="DejaVu Sans")
    fig.patches.append(plt.Rectangle((0.68, 0.015), 0.308, 0.125, fill=False, lw=0.8, transform=fig.transFigure))
    fig.text(0.688, 0.130, "PRELIMINARY CONCEPT DRAWING - NOT FOR MANUFACTURE", fontsize=9, weight="bold",
             color="#b00020", va="top")
    fig.text(0.688, 0.105, title, fontsize=11, weight="bold", va="top")
    fig.text(0.688, 0.076, f"Two-stage sealless cantilever slurry pump    Sheet {number} of 6\n"
                           "Dimensions in mm. Scales are true when printed A3 at 100%.\n"
                           "Not checked or approved by an engineer.\n"
                           "Fits and tolerances are proposals for the reviewing engineer.", fontsize=7.6, va="top")
    return fig


def centred(shape, z):
    return shape.translate(cq.Vector(0, 0, -z))


pdf = PdfPages(OUT / "drawings_A3.pdf")


def finish(fig, name):
    pdf.savefig(fig)
    fig.savefig(OUT / f"{name}.png", dpi=130)
    plt.close(fig)
    print("sheet", name)


# ------------------------------------------------------------------ 1 general arrangement
total = sum(mass.values())
fig = sheet(1, "General arrangement", [
    f"Mass as modelled: about {total:,.0f} kg complete (motor mass estimated), of which about "
    f"{json.loads((ROOT / 'cad' / 'strip.json').read_text())['rotating_mass_kg']:,} kg tilts on the trunnions.",
    "Duty (design point, calculated, untested): 20 L/s at 60 m of slurry, 20% solids by weight, 1475 rpm, 45 kW motor.",
    "Outlet and crossover: DN100 pipe, rubber lined to bore 92. Outlet flange OD 215, PCD 178, 8 x 17 holes.",
    "Floor shown is the closest allowed: 100 below the clean-out flange. Sump opening must pass the deck members.",
    "Screens, coupling guards and tilt lock pins must be fitted before running. Water level limits: see calculations."])
asm = cq.Compound.makeCompound([x.shape for x in parts])
floor = -1573.0
v = View(fig, [0.03, 0.18, 0.40, 0.78], 15, (0, 50), "Front view")
v.lines(asm, FRONT, hidden=False)
v.ax.plot([-800, 800], [floor, floor], color="black", lw=1.2)
v.dim_v(floor, 1645, -500, -760, f"{1645 - floor:.0f} overall to floor")
v.dim_v(p.DECK_Z, 1645, -475, -620, f"{1645 - p.DECK_Z:.0f} above deck")
v.dim_v(floor, p.DECK_Z, -475, -620, f"{p.DECK_Z - floor:.0f} deck to floor (min)")
v.dim_v(p.DECK_Z, p.TRUNNION_Z, 470, 620, f"{p.TRUNNION_Z - p.DECK_Z:.0f} to tilt axis")
v.dim_h(-475, 475, p.DECK_Z - 150, -1680, "950 deck width")
v.note((250, -650), (520, -650), "intake screens\nsill about 0.7 m\nabove floor")
v2 = View(fig, [0.46, 0.18, 0.52, 0.78], 15, (350, 50), "Side view")
v2.lines(asm, SIDE, hidden=False)
v2.ax.plot([-1150, 1900], [floor, floor], color="black", lw=1.2)
v2.dim_h(-1075, 1825, p.DECK_Z - 150, -1680, "2900 deck length")
v2.note((180, 1200), (500, 1350), "45 kW 4-pole motor, FF400 flange")
v2.note((0, 750), (500, 850), "coupling behind bolted guards")
v2.note((120, 300), (500, 450), "bearing housing, grease lubricated")
v2.note((-716, -430), (-1150, -200), "stirring jet\nvalve", ha="left")
v2.note((600, -1000), (900, -900), "crossover to stage 2")
v2.note((605, -1440), (900, -1350), "rodding / drain point")
finish(fig, "01_general_arrangement")

# ------------------------------------------------------------------ 2 impellers
imp = centred(by["Impeller stage 1"].shape, p.Z_C1)
fig = sheet(2, "Impellers (stage 1 shown; stage 2 differences noted)", [
    f"Material: high-chrome white iron, low-carbon corrosion-resisting grade (A49 type). Mass {mass['Impeller stage 1']:.1f} kg and "
    f"{mass['Impeller stage 2']:.1f} kg. CD4MCuN alternative for pH below about 4.",
    "4 backward-curved vanes, outlet angle 30 deg from tangent, inlet 25 deg, thickness 12. Rotation anticlockwise seen from above.",
    "Stage 2 is the mirror image (eye faces down): eye 130, hub 120, bore 80, keyway 22 wide. Vane curvature unchanged in plan.",
    "Keyway is closed 8 from the trailing face so the impeller cannot be fitted upside down (cast-in duplex hub insert suggested).",
    "Bore H7 on shaft h6 (proposed). Balance to ISO 21940-11 grade G6.3. 2 x M16 jacking/puller holes. Break all edges 1."])
v = View(fig, [0.02, 0.20, 0.46, 0.74], 3, (0, 0), "Section through passage, looking down")
low = imp.cut(cq.Solid.makeBox(500, 500, 100, cq.Vector(-250, -250, 4)))
v.lines(low, TOP, hidden=False)
v.cut_face(imp, (0, 0, 3.9), (0, 0, 1), axes=(0, 1))
v.centre_lines(0, 0, 190)
v.dim_h(-170, 170, 0, -205, "dia 340")
v.dim_h(-47.5, 47.5, 0, 195, "bore 95 H7")
v.note((47.5 * 0 + 12.5, 52), (90, 215), "keyway 25 wide, 5.4 deep")
v.note((58.5, 0), (185, 30), "2 x M16\non PCD 117")
v.note((120, 120), (185, 150), "4 vanes")
v2 = View(fig, [0.50, 0.20, 0.48, 0.74], 2, (0, 0), "Section on the axis")
xz = (0, 2)
half = imp.cut(cq.Solid.makeBox(500, 500, 200, cq.Vector(-250, -500, -100)))
v2.lines(half, FRONT, hidden=False)
v2.cut_face(imp, (0, 0.05, 0), (0, 1, 0), axes=xz)
v2.dim_h(-170, 170, 22, 80, "dia 340")
v2.dim_h(-86, 86, 22, 55, "eye dia 172")
v2.dim_h(-70, 70, -22, -55, "hub dia 140")
v2.dim_h(-47.5, 47.5, -22, -80, "bore 95")
v2.dim_v(-22, 22, -170, -200, "44 over shrouds")
v2.dim_v(-29, 29, -168, -225, "58 over pump-out vanes")
v2.dim_v(-8, 10, 170, 200, "18 passage")
v2.note((140, 16), (150, 105), "front shroud 12")
v2.note((140, -15), (150, -105), "back shroud 14")
v2.note((-100, -27), (-200, -105), "pump-out vanes 6 x 7 high x 8, both shrouds")
finish(fig, "02_impellers")

# ------------------------------------------------------------------ 3 casing ring, insert, liner
ringp = centred(by["Casing ring 1"].shape, p.Z_C1)
ins = centred(by["Throat insert 1"].shape, p.Z_C1)
fig = sheet(3, "Casing ring, outlet insert and ring liner", [
    f"Casing ring: duplex 2205, {mass['Casing ring 1']:.1f} kg, 2 per pump, identical (stage 2 is turned 180 deg).",
    f"Outlet insert: white iron, {mass['Throat insert 1']:.1f} kg, 2 per pump, identical. Draws out along its own axis. "
    "4 x M12; the lower outer screw is deliberately 8 low so it cannot go in upside down.",
    "Outlet insert joint: 1.5 mm EPDM gasket each side of the flange.",
    f"Ring liner: natural rubber on 2205 band, {mass['Ring liner 1 (rubber)'] + mass['Ring liner 1 band']:.1f} kg. "
    "Lips stand 2 proud of the band each side and seal against the discs.",
    "O-ring grooves 3.6 wide x 4 deep both faces, mean dia 492. Each ring sits inside 5 mm register lips on its plates."])
v = View(fig, [0.02, 0.20, 0.40, 0.74], 4, (20, -10), "Casing ring, plan")
v.lines(ringp, TOP, hidden=False)
v.centre_lines(0, 0, 300)
v.dim_h(-252, 252, 0, -300, "OD 504")
v.dim_h(-240, 240, 0, -270, "bore 480 H9")
v.dim_h(0, 215, 190, 275, "215 to outlet axis")
v.dim_v(0, 194, 265, 320, "194 to insert face")
v.note((235, 60), (20, -90), "rectangular slot\n70 x 61 for insert")
vr = View(fig, [0.43, 0.56, 0.22, 0.38], 7, (0, -10), "Ring liner, plan")
rl = centred(cq.Compound.makeCompound([by["Ring liner 1 (rubber)"].shape, by["Ring liner 1 band"].shape]), p.Z_C1)
vr.lines(rl, TOP, hidden=False)
vr.centre_lines(0, 0, 270)
vr.dim_h(-215, 215, 0, 0, "bore 430")
vr.dim_h(-239.75, 239.75, 0, -290, "OD 479.5")
vs = View(fig, [0.43, 0.20, 0.22, 0.34], 2, (-220, 0), "Ring and liner, wall section")
sec_box = cq.Solid.makeBox(120, 10, 140, cq.Vector(-270, 0, -70))
for name, colour in (("Casing ring 1", "0.75"), ("Ring liner 1 (rubber)", "#d9806a"), ("Ring liner 1 band", "0.55")):
    sh = centred(by[name].shape, p.Z_C1)
    vs.cut_face(sh, (0, 0.05, 0), (0, 1, 0), colour=colour)
    vs.lines(sh.intersect(sec_box), FRONT, hidden=False)
vs.dim_v(-48.5, 48.5, -252, -280, "97")
vs.dim_v(-30.5, 30.5, -215, -200, "61")
vs.dim_h(-252, -240, 48.5, 68, "12")
vs.dim_h(-240, -215, -48.5, -68, "25")
for i, (d, lab) in enumerate(((TOP, "Outlet insert, plan"), (FRONT, "Outlet insert, front"))):
    vi = View(fig, [0.67, 0.58 - 0.38 * i, 0.31, 0.36], 3, (215, 110 if i == 0 else 0), lab)
    vi.lines(ins, d, hidden=True)
    if i == 0:
        vi.dim_h(180, 250, 100, -20, "70")
        vi.dim_h(163, 270, 210.5, 232, "107 flange")
        vi.dim_v(0, 210.5, 180, 120, "210.5")
        vi.dim_h(190, 240, 194, 245 + 10, "bore 50")
    else:
        vi.dim_v(-30.5, 30.5, 178, 130, "61")
        vi.dim_v(-48.5, 48.5, 267, 300, "97")
        for x, dz in model.INSERT_BOLTS:
            vi.centre_lines(x, dz, 9)
        vi.note((258, -36), (285, -75), "odd screw\n36 below centre")
        vi.note((172, 28), (120, 70), "3 screws\n28 from centre")
finish(fig, "03_casing_ring_insert_liner")

# ------------------------------------------------------------------ 4 wear discs, sleeve, bush
fig = sheet(4, "Wear discs, interstage sleeve and bush", [
    "All discs: natural rubber 6 thick on the wet face only, 2205 core 12 thick, 18 overall. Core OD 479.5 with the O-ring "
    "groove. Every fixing is blind from the wet face.",
    "Front disc 1: bore 180, rubber OD 429; 2 pins PCD 420 at 45/225; 4 x M12 stud holes 9 deep PCD 340 at 22.5/112.5/202.5/292.5. "
    "Front disc 2: bore 180, rubber OD 429; 2 pins PCD 400 at 135/315; 4 x M12 stud holes as disc 1.",
    "Back discs: bore 150, 4 vent grooves 6 x 1 on the back at 67.5 deg + 90. Disc 2: 4 x M10 holes PCD 400 at 45/135/225/315, "
    "screwed from the diaphragm. Disc 1: 2 dowel holes at 0/180.",
    "Jacking screws bear on the back of the front disc cores on PCD 340 at 45/135/225/315. Take-up 5 mm.",
    "Sleeve: duplex 2205, plain and symmetrical, OD 115 hard-faced or ceramic coated, bore 80 H8.",
    "Bush: silicon carbide, 3 grooves 5 x 2.4, bore 116.2 (0.6 radial clearance), in an EPDM mount so it can float."])
specs = (("Front wear disc 1", p.Z_CAV1_TOP + p.DISC_T / 2, 0.02), ("Front wear disc 2", p.Z_DISC2_BOT + p.DISC_T / 2, 0.35),
         ("Back wear disc 1", p.Z_BACK1_BOT + p.DISC_T / 2, 0.68))
for name, zm, x0 in specs:
    both = centred(cq.Compound.makeCompound([by[f"{name} (rubber)"].shape, by[f"{name} core"].shape]), zm)
    label = "Back wear discs" if name.startswith("Back") else name
    v = View(fig, [x0, 0.52, 0.30, 0.42], 5, (0, -20), label + ", plan")
    v.lines(both, TOP, hidden=False)
    v.centre_lines(0, 0, 270)
    bore = 180 if name.startswith("Front") else 150
    v.dim_h(-bore / 2, bore / 2, 0, 0, f"bore {bore}")
    v.dim_h(-239.75, 239.75, 0, -275, "OD 479.5")
    v.pcd(420 if name == "Front wear disc 1" else 400)
    if name.startswith("Front"):
        v.pcd(340)
vs = View(fig, [0.02, 0.19, 0.46, 0.25], 2, (165, 0), "Front disc 1, half section")
box = cq.Solid.makeBox(160, 10, 40, cq.Vector(85, 0, -20))
for name, colour in (("Front wear disc 1 (rubber)", "#d9806a"), ("Front wear disc 1 core", "0.6")):
    sh = centred(by[name].shape, p.Z_CAV1_TOP + p.DISC_T / 2)
    vs.cut_face(sh, (0, 0.05, 0), (0, 1, 0), colour=colour)
    vs.lines(sh.intersect(box), FRONT, hidden=False)
vs.dim_v(-9, 9, 90, 65, "18")
vs.note((200, -6), (200, -35), "rubber 6, core 12")
vs.dim_h(90, 239.75, 9, 30, "149.75")
zm = (p.Z_CAV1_BOT + p.Z_CAV2_TOP) / 2
vb = View(fig, [0.52, 0.19, 0.46, 0.25], 2, (0, 0), "Sleeve, bush and mount on the axis")
for name, colour in (("Interstage sleeve", "#f2c94c"), ("Interstage bush", "#f2994a"), ("Bush rubber mount", "0.4")):
    sh = centred(by[name].shape, zm)
    vb.cut_face(sh, (0, 0.05, 0), (0, 1, 0), colour=colour)
    vb.lines(sh.cut(cq.Solid.makeBox(400, 400, 200, cq.Vector(-200, -400, -100))), FRONT, hidden=False)
zs0, zs1 = p.Z_HUB2_TOP - zm, p.Z_SLEEVE_TOP - zm
vb.dim_v(zs0, zs1, -57.5, -105, f"{zs1 - zs0:g} sleeve")
vb.dim_v(-p.BUSH_L / 2, p.BUSH_L / 2, 75, 105, f"{p.BUSH_L:g} bush")
vb.dim_h(-57.5, 57.5, zs1, 48, "sleeve OD 115")
vb.dim_h(-75, 75, -30, -48, "mount OD 150")
finish(fig, "04_discs_sleeve_bush")

# ------------------------------------------------------------------ 5 pressure plates
fig = sheet(5, "Top cover, diaphragm and bottom cover", [
    f"Duplex 2205 plate. Top cover 28 thick ({mass['Top cover']:.0f} kg), diaphragm 24 ({mass['Diaphragm']:.0f} kg), "
    f"bottom cover 28 ({mass['Bottom cover']:.0f} kg). Each has 2 x M12 lifting eye holes on the rim at 100 and 250 deg.",
    "Casing studs: 10 x M20 super duplex, PCD 570, tapped M20 in the top cover, holes 22 in the others, angles 0, 58, 90, 125, 155, 180, 238, 270, 312, 335 deg (seen from above).",
    "The pattern has no rotational symmetry, so each plate fits one way round. Tighten in a star pattern to 130 N.m (calculated; confirm "
    "with the fastener supplier and anti-seize used).",
    "3 x M16 jacking holes on PCD 600: top cover 40/164/285, diaphragm 30/140/300, bottom cover 20/195/258 deg. Seal faces Ra 3.2, flat 0.2. "
    "A 5 mm high register lip, bore 504.4, locates each casing ring."])
for name, x0, z0 in (("Top cover", 0.02, p.Z_COVER1_BOT), ("Diaphragm", 0.35, p.Z_DIAPH_BOT),
                     ("Bottom cover", 0.68, p.Z_COVER2_BOT)):
    plate = centred(by[name].shape, z0)
    v = View(fig, [x0, 0.34, 0.30, 0.60], 6, (0, 0), name + ", from above")
    v.lines(plate, TOP, hidden=False)
    v.centre_lines(0, 0, 330)
    v.pcd(p.STUD_PCD)
    v.dim_h(-310, 310, 0, -355, "OD 620")
    v.dim_h(-285, 285, 0, 345, "stud PCD 570")
    if name == "Top cover":
        v.dim_h(-90, 90, 0, -40, "bore 180")
        v.note((168, 168), (-200, -450), "column screws 12 x M16\nPCD 485\njacking 4 x M20 PCD 340\ndraw studs 4 x dia 14 at 22.5 + 90", ha="left")
    elif name == "Diaphragm":
        v.dim_h(-75, 75, 0, -40, "bore 150 H8")
        v.note((200, 0), (-75, -90), "2 x dia 16 disc dowels,\n4 x M10 countersunk, PCD 400")
    else:
        v.dim_h(-47, 47, 0, -30, "bore 94")   
        v.note((82, -34), (-160, -450), "suction flange\n8 x M16 PCD 178\njacking 4 x M20 PCD 340\ndraw studs 4 x dia 14 at 22.5 + 90", ha="left")
    ve = View(fig, [x0, 0.21, 0.30, 0.08], 6, (0, 14), "Edge")
    ve.lines(plate, FRONT, hidden=False)
    t = 24 if name == "Diaphragm" else 28
    ve.dim_v(0, t, -310, -350, str(t))
finish(fig, "05_pressure_plates")

# ------------------------------------------------------------------ 6 shaft
sh = by["Shaft"].shape
fig = sheet(6, "Shaft", [
    f"Duplex 2205, {mass['Shaft']:.0f} kg. Friction-welded or bored hollow section (dia 170 / 100 bore), bore sealed and pressure tested.",
    "Bearing seats dia 150 m6; shoulder fillet 3 max; impeller seats h6; coupling seat dia 80 m6. Run-out at impeller seats 0.05 TIR.",
    "Keys: coupling 22 x 14; impeller 1: 25 x 14; impeller 2: 22 x 14. End: 4 x M12 on PCD 50 for retainer. Top: M20 lifting eye.",
    "121 = stage centre spacing. Calculated deflection at the bush, outlets opposed, about 0.4; all loads in phase about 1.0. Bush floats to suit. See calculations."])
rot = sh.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)      # lay it flat: top end to the right
v = View(fig, [0.02, 0.45, 0.96, 0.45], 5, (-180, 0), "Side view (drive end to the right)")
v.lines(rot, FRONT, hidden=True)
v.ax.plot([p.Z_SHAFT_END - 60, p.Z_SHAFT_TOP + 60], [0, 0], color="0.35", lw=0.35, ls=(0, (10, 3, 2, 3)))


def dia(x, d, dy, text):
    v.note((x, d / 2), (x, dy), text, ha="center")


dia((p.Z_SHAFT_END + p.Z_HUB2_TOP) / 2, 80, 170, "dia 80 h6\nimpeller 2")
dia((p.Z_HUB2_TOP + p.Z_SLEEVE_TOP) / 2 + 5, 80, 250, "dia 80\nsleeve")
dia((p.Z_SLEEVE_TOP + p.Z_HUB1_TOP) / 2, 95, 170, "dia 95 h6\nimpeller 1")
dia((p.Z_HUB1_TOP + p.Z_SHAFT_HOLLOW_END) / 2, 120, 230, "dia 120")
dia(-450, p.SHAFT_MID_D, 170, "dia 170 / 100 bore")
dia(0, 150, 170, "dia 150 m6\nlower bearing")
dia(250, 150, 230, "dia 150 (spacer)")
dia(500, 150, 170, "dia 150 m6\nupper bearing")
dia(600, 130, 230, "dia 130\nlocknut side")
dia(700, 80, 150, "dia 80 m6\ncoupling")
stations = (p.Z_SHAFT_END, p.Z_HUB2_TOP, p.Z_SLEEVE_TOP, p.Z_HUB1_TOP, p.Z_SHAFT_HOLLOW_END, -28, 562, 640,
            p.Z_SHAFT_TOP)
for i, z in enumerate(stations[1:], 1):
    v.dim_h(stations[0], z, -90, -112 - 28 * (i - 1), f"{z - stations[0]:g}")
v.dim_h(p.BRG_LOWER_Z, p.BRG_UPPER_Z, 75, 320, "500 bearing centres")
v.dim_h(p.Z_C1, p.BRG_LOWER_Z, 75, 320, f"{-p.Z_C1:g} overhang to stage 1")
v.dim_h(p.Z_C2, p.Z_C1, 48, 320, f"{p.Z_C1 - p.Z_C2:g}")
finish(fig, "06_shaft")
pdf.close()
