"""Parametric true-size model of the two-stage back-to-back cantilever pump.

build() returns a list of cadlib.Part. All dimensions come from params.py.
Frame of reference: shaft axis = z, z = 0 at the lower bearing centreline,
stage 1 outlet on +x heading +y, stage 2 outlet on -x heading -y.
"""
import math

import cadquery as cq
from OCP.BRepCheck import BRepCheck_Analyzer

import params as p
from cadlib import Part

V = cq.Vector


# ------------------------------------------------------------ primitives
def rev(pts):
    """Solid of revolution about z from a closed list of (r, z)."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


def ring(ro, ri, z0, z1):
    return rev([(ri, z0), (ro, z0), (ro, z1), (ri, z1)])


def cyl(r, start, direction, length):
    return cq.Solid.makeCylinder(r, length, V(*start), V(*direction))


def zcyl(r, x, y, z0, z1):
    return cyl(r, (x, y, z0), (0, 0, 1), z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def polar(r, deg):
    a = math.radians(deg)
    return r * math.cos(a), r * math.sin(a)


def holes(shape, pcd, angles, d, z0, z1):
    for a in angles:
        x, y = polar(pcd / 2, a)
        shape = shape.cut(zcyl(d / 2, x, y, z0, z1))
    return shape


def hexnut(x, y, z0, h, af, bore):
    nut = cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(h).val()
    return nut.cut(zcyl(bore / 2, 0, 0, -1, h + 1)).translate(V(x, y, z0))


def compound(shapes):
    return cq.Compound.makeCompound(shapes)


def fuse(first, *rest):
    out = first
    for r in rest:
        out = out.fuse(r)
    try:
        tidy = out.clean()
        if not tidy.wrapped.IsNull() and BRepCheck_Analyzer(tidy.wrapped).IsValid():
            out = tidy
    except (ValueError, RuntimeError):
        pass
    sols = out.Solids()
    return sols[0] if len(sols) == 1 else out


# ------------------------------------------------------------ impellers
def vane_prism(r1, r2, beta1, beta2, thick, z0, z1, start_deg, n=24):
    """Backward-curved vane for anticlockwise rotation (seen from +z)."""
    pts, theta, prev_r = [], math.radians(start_deg), r1
    for i in range(n + 1):
        r = r1 + (r2 + 6 - r1) * i / n
        beta = math.radians(beta1 + (beta2 - beta1) * min(1.0, i / n))
        theta -= (r - prev_r) / (r * math.tan(beta))
        prev_r = r
        pts.append((r * math.cos(theta), r * math.sin(theta)))
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        m = math.hypot(tx, ty)
        nx, ny = -ty / m, tx / m
        t = thick / 2 * (0.55 if i == 0 else 1.0)
        left.append((x + nx * t, y + ny * t))
        right.append((x - nx * t, y - ny * t))
    solid = (cq.Workplane("XY", origin=(0, 0, z0)).polyline(left + right[::-1]).close()
             .extrude(z1 - z0).val())
    return solid.intersect(zcyl(r2, 0, 0, z0 - 1, z1 + 1))


def impeller(stage):
    """Built with the eye facing +z, then mirrored for stage 2."""
    eye, hub, bore = ((p.EYE1_D, p.HUB1_D, p.BORE1_D) if stage == 1 else (p.EYE2_D, p.HUB2_D, p.BORE2_D))
    zc = p.Z_C1 if stage == 1 else p.Z_C2
    ro, re_, rh, rb = p.D2 / 2, eye / 2, hub / 2, bore / 2
    half = p.IMP_W / 2
    zf0, zf1 = half - p.T_SHROUD_F, half                 # front shroud
    zb0, zb1 = -half, -half + p.T_SHROUD_B               # back shroud
    hub_front = (p.Z_HUB1_TOP - p.Z_C1) if stage == 1 else -(p.Z_SHAFT_END - p.Z_C2)
    hub_back = -half if stage == 1 else -(p.Z_HUB2_TOP - p.Z_C2)
    front = rev([(re_, zf0 + 4), (re_ + 4, zf0), (ro, zf0), (ro, zf1), (re_ + 6, zf1), (re_, zf1 - 6)])
    back = rev([(rb, zb0), (ro, zb0), (ro, zb1), (rb, zb1)])
    boss = rev([(rb, hub_back), (rh - 4, hub_back), (rh, hub_back + 4), (rh, zb1), (rb + 14, hub_front),
                (rb, hub_front)])
    parts = [back, boss]
    for k in range(p.Z_VANES):
        parts.append(vane_prism(re_ - 4, ro, 25, p.BETA2, p.T_VANE, zb1 - 1, zf0 + 1, k * 360 / p.Z_VANES))
    for k in range(6):
        parts.append(vane_prism(rh + 8, ro, 50, 50, 8, zb0 - p.POV_H, zb0 + 1, k * 60 + 10))
        parts.append(vane_prism(re_ + 10, ro, 50, 50, 8, zf1 - 1, zf1 + p.POV_H, k * 60 + 10))
    body = fuse(front, *parts)
    # bore, keyway, register counterbore, puller holes
    body = body.cut(zcyl(rb, 0, 0, -80, 80))
    kw = 25.0 if stage == 1 else 22.0
    # Keyway is open at the leading (upper) face only, so a flipped impeller cannot go on.
    kz0, kz1 = (-half + 8, 80) if stage == 1 else (-80, hub_front - 8)
    body = body.cut(box(-kw / 2, kw / 2, 0, rb + 5.4, kz0, kz1))
    if stage == 1:
        body = body.cut(zcyl(52.1, 0, 0, hub_front - 6.2, hub_front + 1))
        puller_z = (hub_back - 1, hub_back + 30)
    else:
        puller_z = (hub_front - 26, hub_front + 1)
    for sx in (-1, 1):
        body = body.cut(zcyl(7.0, sx * (rb + 11), 0, *puller_z))
    if stage == 2:
        body = body.mirror("XY")
    return body.translate(V(0, 0, zc))


# ------------------------------------------------------------ casing
BOSS_Y = 194.0      # machined face on the casing ring that the outlet insert seats on
# (x, height) of the four M12 screws; the fourth is deliberately off pattern
INSERT_BOLTS = ((172, 28), (172, -28), (258, 28), (258, -36))
GASKET_T = 1.5


def insert_envelope(zc):
    return box(180, 250, 0, BOSS_Y, zc - p.CAV_W / 2, zc + p.CAV_W / 2)


def stage_local(shape, stage):
    return shape if stage == 1 else shape.rotate(V(0, 0, 0), V(0, 0, 1), 180)


LINER_ANG = (108, 212, 292)      # clear of the outlet boss, lifting holes and studs


def radial(r_out, angle, z, radius, length):
    """Cylinder starting at radius r_out and pointing at the axis."""
    x, y = polar(1.0, angle)
    return cyl(radius, (r_out * x, r_out * y, z), (-x, -y, 0), length)


def liner_screws(stage):
    zc = p.Z_C1 if stage == 1 else p.Z_C2
    out = []
    for a in LINER_ANG:
        washer = radial(247.5, a, zc, 6.5, 1.5).cut(radial(248, a, zc, 4.05, 3))
        out.append(fuse(radial(251.9, a, zc, 6.5, 4.4), washer, radial(248, a, zc, 4.0, 16)))
    return stage_local(compound(out), stage)


def shell_ring(stage):
    zc = p.Z_C1 if stage == 1 else p.Z_C2
    z0, z1 = zc - p.CAV_W / 2 - p.DISC_T, zc + p.CAV_W / 2 + p.DISC_T
    body = ring(p.SHELL_OD / 2, p.RING_OD / 2, z0, z1)
    boss = box(160, 272, -40, BOSS_Y, z0, z1).cut(zcyl(p.RING_OD / 2, 0, 0, z0 - 1, z1 + 1))
    body = fuse(body, boss)
    body = body.cut(insert_envelope(zc))
    body = body.cut(ring(249.6, 242.4, z1 - 4, z1 + 1)).cut(ring(249.6, 242.4, z0 - 1, z0 + 4))
    for a in LINER_ANG:
        body = body.cut(radial(253, a, zc, 4.0, 14)).cut(radial(253, a, zc, 6.7, 7))
    for x, dz in INSERT_BOLTS:
            body = body.cut(cyl(6.0, (x, BOSS_Y + 2, zc + dz), (0, -1, 0), 19))   # blind: must not reach the bore
    # lifting eye bosses (M12) on the rim
    body = body.cut(cyl(6.0, (0, p.SHELL_OD / 2 + 1, zc), (0, -1, 0), 10))
    body = body.cut(cyl(6.0, (0, -p.SHELL_OD / 2 - 1, zc), (0, 1, 0), 10))
    return stage_local(body, stage)


def ring_liner(stage):
    zc = p.Z_C1 if stage == 1 else p.Z_C2
    h = p.CAV_W
    env = insert_envelope(zc)
    band = ring(p.RING_OD / 2 - 0.25, 231, zc - h / 2 + 2, zc + h / 2 - 2).cut(env)
    for a in LINER_ANG:
        band = band.cut(radial(241, a, zc, 4.0, 11))
    rubber = ring(p.RING_OD / 2 - 0.25, p.D3 / 2, zc - h / 2, zc + h / 2).cut(env).cut(
        ring(p.RING_OD / 2 - 0.25, 231, zc - h / 2 + 2, zc + h / 2 - 2))
    return stage_local(compound(rubber.Solids()), stage), stage_local(band, stage)


def throat_insert(stage):
    zc = p.Z_C1 if stage == 1 else p.Z_C2
    body = box(180, 250, 0, BOSS_Y + GASKET_T, zc - p.CAV_W / 2, zc + p.CAV_W / 2).cut(
        zcyl(p.D3 / 2, 0, 0, zc - 60, zc + 60))
    flange = box(163, 270, BOSS_Y + GASKET_T, BOSS_Y + 18 - GASKET_T, zc - 48.5, zc + 48.5)
    body = fuse(body, flange)
    body = body.cut(cyl(p.THROAT_D / 2, (p.D3 / 2, -10, zc), (0, 1, 0), 240))
    for x, dz in INSERT_BOLTS:
            body = body.cut(cyl(6.3, (x, BOSS_Y + 19, zc + dz), (0, -1, 0), 22))
    return stage_local(body, stage)


def insert_gaskets(stage):
    """One gasket each side of the insert flange, sealing the insert to the casing and to the diffuser."""
    zc = p.Z_C1 if stage == 1 else p.Z_C2
    out = []
    for y0, window in ((BOSS_Y, box(180, 250, BOSS_Y - 1, BOSS_Y + 3, zc - p.CAV_W / 2, zc + p.CAV_W / 2)),
                       (BOSS_Y + 18 - GASKET_T, cyl(p.THROAT_D / 2, (p.D3 / 2, BOSS_Y, zc), (0, 1, 0), 40))):
        g = box(163, 270, y0, y0 + GASKET_T, zc - 48.5, zc + 48.5).cut(window)
        for x, dz in INSERT_BOLTS:
            g = g.cut(cyl(6.3, (x, y0 - 1, zc + dz), (0, 1, 0), 4))
        out.append(g)
    return stage_local(compound(out), stage)


PIN_PCD = {1: (420, (45, 225)), 2: (400, (135, 315))}
BACK_PINS = (400, (0, 180))
JACK_PCD, JACK_ANG = 340, (45, 135, 225, 315)
DRAW_ANG = (22.5, 112.5, 202.5, 292.5)   # draw screws: hold disc 1 up; clear of the column fins
BACK2_ANG = (45, 135, 225, 315)           # screws that hold back disc 2 up to the diaphragm


def csk(x, y, z_face, d):
    """M10 countersink, head face at z_face, narrowing in direction d (+1 up, -1 down)."""
    return cq.Solid.makeCone(10.0, 5.0, 5.0, V(x, y, z_face), V(0, 0, d))


SPACER = 30.0      # under the stage 1 nuts, to lift them into reach of the intake windows


def draw_screws(stage):
    """Studs into the disc core, nut and sealed washer outside the cover. They pull the disc back onto the
    jacking screws; the free thread lets the disc travel."""
    out = []
    face, s = (p.Z_COVER1_TOP, 1) if stage == 1 else (p.Z_COVER2_BOT, -1)
    z_tip = p.Z_COVER1_BOT - 9 if stage == 1 else p.Z_DISC2_BOT + 9
    sp = SPACER if stage == 1 else 0.0
    for a in DRAW_ANG:
        x, y = polar(JACK_PCD / 2, a)

        def zz(a_, b_):
            return tuple(sorted((face + s * a_, face + s * b_)))

        parts = [zcyl(6.0, x, y, *sorted((z_tip, face + s * (22 + sp)))), ring(12, 6, *zz(0, 2.5)).translate(V(x, y, 0)),
                 hexnut(x, y, zz(2.5 + sp, 12.5 + sp)[0], 10, 18, 12)]
        if sp:
            parts.append(ring(9, 6, *zz(2.5, 2.5 + sp)).translate(V(x, y, 0)))
        out.append(fuse(*parts))
    return compound(out)


def back_screws():
    """M10 countersunk screws from the top of the diaphragm into back disc 2. Back disc 1 sits over the heads."""
    out = []
    for a in BACK2_ANG:
        x, y = polar(BACK_PINS[0] / 2, a)
        z_head, z_tip = p.Z_BACK1_BOT, p.Z_DIAPH_BOT - 9
        out.append(fuse(csk(x, y, z_head, -1), zcyl(5.0, x, y, z_tip, z_head - 4)))
    return compound(out)


def back_dowels():
    """Stop back disc 1 turning; gravity holds it down."""
    pcd, angs = BACK_PINS
    return compound([zcyl(8, *polar(pcd / 2, a), p.Z_BACK1_BOT - 12, p.Z_BACK1_BOT + 5) for a in angs])


def disc_wet_direction(name):
    """+1 if the rubber face of the disc looks up, -1 if it looks down."""
    return {"front1": -1, "back1": 1, "back2": -1, "front2": 1}[name]


def wear_disc(name, z0, r_in):
    """Rubber on the wet face only, 12 mm duplex core behind it. All fixings are blind from the wet face.

    Front discs: the rubber face is smaller than the liner bore and the rim behind it is set back, so the
    disc can be jacked DISC_TRAVEL into the casing. The core never crosses into the cavity.
    """
    wet = disc_wet_direction(name)
    back = z0 if wet > 0 else z0 + p.DISC_T
    face = back + wet * p.DISC_CORE_T
    zm = (back + face) / 2
    ro = p.RING_OD / 2 - 0.25
    front = name.startswith("front")
    core = ring(ro, r_in, min(back, face), max(back, face)).cut(ring(ro + 1, ro - 4.0, zm - 3.5, zm + 3.5))
    rubber = ring(p.FRONT_RUBBER_D / 2 if front else ro, r_in, min(face, back + wet * p.DISC_T),
                  max(face, back + wet * p.DISC_T))

    def blind(x, y, r, depth):
        return zcyl(r, x, y, min(back, back + wet * depth), max(back, back + wet * depth))

    if name == "front1":
        for a in PIN_PCD[1][1]:
            core = core.cut(blind(*polar(PIN_PCD[1][0] / 2, a), 8.2, 10))
        for a in DRAW_ANG:
            core = core.cut(blind(*polar(JACK_PCD / 2, a), 6.0, 9))
    if name == "front2":
        for a in PIN_PCD[2][1]:
            core = core.cut(blind(*polar(PIN_PCD[2][0] / 2, a), 8.2, 10))
        for a in DRAW_ANG:
            core = core.cut(blind(*polar(JACK_PCD / 2, a), 6.0, 9))
    if name == "back1":
        for a in BACK_PINS[1]:
            core = core.cut(blind(*polar(BACK_PINS[0] / 2, a), 8.2, 6))
    if name == "back2":
        for a in BACK2_ANG:
            core = core.cut(blind(*polar(BACK_PINS[0] / 2, a), 5.0, 9))
    if name.startswith("back"):                  # vent grooves: no pressure can be trapped behind the disc
        for k in range(4):
            g = box(70, ro - 4.5, -3, 3, min(back, back + wet * 1.0), max(back, back + wet * 1.0))
            core = core.cut(g.rotate(V(0, 0, 0), V(0, 0, 1), 67.5 + 90 * k))
    return rubber, core


LIP_OUT, LIP_H = 258.0, 5.0


def register_lip(body, z_face, direction, stage):
    """A lip on a plate face that the casing ring sits inside, so it cannot drop when the pump is horizontal."""
    z0, z1 = sorted((z_face, z_face + direction * LIP_H))
    lip = ring(LIP_OUT, p.SHELL_OD / 2 + 0.2, z0, z1).cut(stage_local(box(150, 280, -42, 216, z0 - 1, z1 + 1), stage))
    return fuse(body, lip)


def plate_common(body, z0, z1, jack_angles, stud_hole=p.STUD_D + 2):
    """Stud holes, jacking holes and lifting holes shared by covers and diaphragm."""
    body = holes(body, p.STUD_PCD, p.STUD_ANGLES, stud_hole, z0 - 1, z1 + 1)
    # M16 jacking: clocked differently on every plate so each screw bears on solid metal opposite
    body = holes(body, 600, jack_angles, 14, z0 - 1, z1 + 1)
    zm = (z0 + z1) / 2
    for a in (100, 250):
        x, y = polar(p.COVER_OD / 2 + 1, a)
        body = body.cut(cyl(6.0, (x, y, zm), (-x, -y, 0), 24))           # M12 lifting eye
    return body


def cover1():
    z0, z1 = p.Z_COVER1_BOT, p.Z_COVER1_TOP
    ro, ri = p.COVER_OD / 2, p.EYE1_D / 2 + 4
    body = rev([(ri, z0), (ro - 3, z0), (ro, z0 + 3), (ro, z1 - 3), (ro - 3, z1), (ri + 14, z1),
                (ri, z1 - 14)])
    body = plate_common(body, z0, z1, (40, 164, 285), stud_hole=p.STUD_D)    # tapped M20
    body = holes(body, JACK_PCD, JACK_ANG, 20, z0 - 1, z1 + 1)
    body = holes(body, JACK_PCD, DRAW_ANG, 14, z0 - 1, z1 + 1)
    pcd, angs = PIN_PCD[1]
    body = holes(body, pcd, angs, 16, z0 - 1, z0 + 14)
    body = holes(body, 485, range(15, 375, 30), 16, z1 - 22, z1 + 1)      # column bolts
    body = fuse(body, ring(265, 260.2, z1, z1 + 5))                       # locates the intake column
    return register_lip(body, z0, -1, 1)


def cover2():
    z0, z1 = p.Z_COVER2_BOT, p.Z_DISC2_BOT
    ro, ri = p.COVER_OD / 2, p.DISCH_D / 2 + 1
    body = rev([(ri, z0), (ro - 3, z0), (ro, z0 + 3), (ro, z1 - 3), (ro - 3, z1), (ri + 20, z1),
                (ri, z1 - 20)])
    body = plate_common(body, z0, z1, (20, 195, 258))
    body = holes(body, JACK_PCD, JACK_ANG, 20, z0 - 1, z1 + 1)
    body = holes(body, JACK_PCD, DRAW_ANG, 14, z0 - 1, z1 + 1)
    pcd, angs = PIN_PCD[2]
    body = holes(body, pcd, angs, 16, z1 - 14, z1 + 1)
    body = holes(body, 178, [22.5 + 45 * k for k in range(8)], 16, z0 - 1, z0 + 20)   # inlet flange
    return register_lip(body, z1, 1, 2)


def diaphragm():
    z0, z1 = p.Z_DIAPH_BOT, p.Z_BACK1_BOT
    body = ring(p.COVER_OD / 2, 75, z0, z1)
    body = plate_common(body, z0, z1, (30, 140, 300))
    # shoulder above the bush mount (pressure pushes it up) and a circlip groove below it
    body = fuse(body, ring(75.5, 71, z1 - 4, z1))
    body = body.cut(box(-5.2, 5.2, 73, 77.3, z0 - 1, z1 - 4))
    body = body.cut(ring(77, 74.9, z0 + 2, z0 + 6))
    pcd, angs = BACK_PINS
    body = holes(body, pcd, angs, 16, z1 - 12, z1 + 1)                    # dowels for back disc 1
    for a in BACK2_ANG:                                                    # screws up into back disc 2
        x, y = polar(pcd / 2, a)
        body = body.cut(zcyl(5.5, x, y, z0 - 1, z1 + 1)).cut(csk(x, y, z1, -1))
    body = register_lip(body, z1, 1, 1)
    return register_lip(body, z0, -1, 2)


def shaft():
    outer = [(0, p.Z_SHAFT_TOP), (p.COUPLING_D / 2 - 2, p.Z_SHAFT_TOP), (p.COUPLING_D / 2, p.Z_SHAFT_TOP - 2),
             (p.COUPLING_D / 2, p.Z_COUPLING_BOT), (65, p.Z_COUPLING_BOT), (65, 568), (75, 562),
             (75, -28), (p.SHAFT_MID_D / 2, -28), (p.SHAFT_MID_D / 2, p.Z_SHAFT_HOLLOW_END),
             (p.NECK_D / 2, p.Z_SHAFT_HOLLOW_END - 12), (p.NECK_D / 2, p.Z_HUB1_TOP), (52, p.Z_HUB1_TOP),
             (52, p.Z_HUB1_TOP - 6), (p.BORE1_D / 2, p.Z_HUB1_TOP - 6), (p.BORE1_D / 2, p.Z_SLEEVE_TOP),
             (p.BORE2_D / 2, p.Z_SLEEVE_TOP), (p.BORE2_D / 2, p.Z_SHAFT_END + 0.5), (0, p.Z_SHAFT_END + 0.5)]
    body = rev(outer)
    body = body.cut(zcyl(p.SHAFT_ID / 2, 0, 0, p.Z_SHAFT_HOLLOW_END + 10, 560))   # plugged hollow bar
    body = body.cut(box(-11, 11, p.COUPLING_D / 2 - 9, 60, p.Z_COUPLING_BOT + 5, p.Z_SHAFT_TOP + 1))
    body = body.cut(zcyl(10, 0, 0, p.Z_SHAFT_TOP - 45, p.Z_SHAFT_TOP + 1))          # M20 lifting eye
    # drive keys sit in these seats
    body = body.cut(box(-12.5, 12.5, p.BORE1_D / 2 - 9, 60, p.Z_SLEEVE_TOP + 9, p.Z_HUB1_TOP - 9))
    body = body.cut(box(-11, 11, p.BORE2_D / 2 - 8, 45, p.Z_SHAFT_END + 9, p.Z_HUB2_TOP - 7))
    return holes(body, 50, (45, 135, 225, 315), 12, p.Z_SHAFT_END, p.Z_SHAFT_END + 30)


def keys():
    k1 = box(-12.5, 12.5, p.BORE1_D / 2 - 9, p.BORE1_D / 2 + 5, p.Z_SLEEVE_TOP + 9, p.Z_HUB1_TOP - 9)
    k2 = box(-11, 11, p.BORE2_D / 2 - 8, p.BORE2_D / 2 + 5, p.Z_SHAFT_END + 9, p.Z_HUB2_TOP - 7)
    return k1, k2


def sleeve():
    """Plain symmetrical sleeve: it has no wrong way round."""
    return ring(p.SLEEVE_OD / 2, p.BORE2_D / 2, p.Z_HUB2_TOP, p.Z_SLEEVE_TOP)


def bush():
    zm = (p.Z_CAV1_BOT + p.Z_CAV2_TOP) / 2
    z0, z1 = zm - p.BUSH_L / 2, zm + p.BUSH_L / 2
    ri = p.SLEEVE_OD / 2 + p.BUSH_CLR
    sic = ring(67, ri, z0, z1)
    for dz in (-15, 0, 15):                                    # labyrinth grooves
        sic = sic.cut(ring(ri + 3, ri - 1, zm + dz - 2.5, zm + dz + 2.5))
    # the bush is bonded into its mount; the mount sits between the diaphragm shoulder and a circlip
    collar = ring(75, 69.9, p.Z_DIAPH_BOT + 6, p.Z_BACK1_BOT - 4)
    lug = box(-5, 5, 72, 77, p.Z_DIAPH_BOT + 6, p.Z_BACK1_BOT - 4)     # stops it turning
    mount = fuse(ring(70, 67, z0, z1), collar, lug)
    return sic, mount


def circlip():
    c = ring(76.8, 71.0, p.Z_DIAPH_BOT + 2.1, p.Z_DIAPH_BOT + 5.9)
    return c.cut(box(60, 90, -5, 5, p.Z_DIAPH_BOT, p.Z_DIAPH_BOT + 8))


def retainer():
    """Clamps the impeller stack. Low and small so 10 mm stones pass through the stage 2 eye."""
    z1 = p.Z_SHAFT_END
    r = p.RETAINER_D / 2
    body = rev([(0, z1), (r, z1), (r, z1 - 12), (r - 10, z1 - 22), (0, z1 - 22)])
    body = holes(body, 50, (45, 135, 225, 315), 13, z1 - 23, z1 + 1)
    body = holes(body, 50, (45, 135, 225, 315), 21, z1 - 23, z1 - 7)
    bolts = []
    for a in (45, 135, 225, 315):
        x, y = polar(25, a)
        washer = ring(9.9, 6.0, z1 - 9.5, z1 - 7).translate(V(x, y, 0))
        head = zcyl(9, x, y, z1 - 21.5, z1 - 9.5).cut(zcyl(5.8, x, y, z1 - 22, z1 - 15))
        bolts.append(fuse(zcyl(6, x, y, z1 - 9.5, z1 + 24), washer, head))
    return body, compound(bolts)


# ------------------------------------------------------------ pipework
def annulus_face(center, normal, ro, ri):
    outer = cq.Wire.makeCircle(ro, V(*center), V(*normal))
    inner = cq.Wire.makeCircle(ri, V(*center), V(*normal))
    return cq.Face.makeFromWires(outer, [inner])


def bend_core(start, heading, turn_to, radius, r):
    """Solid plug filling the bore of a 90 degree bend."""
    st, h, t = V(*start), V(*heading).normalized(), V(*turn_to).normalized()
    centre = st + t * radius
    face = cq.Face.makeFromWires(cq.Wire.makeCircle(r, st, h))
    return cq.Solid.revolve(face, 90, centre, centre + h.cross(t))


def pipe(a, b, ro=p.PIPE_OD / 2, ri=p.DISCH_D / 2):
    d = V(*b) - V(*a)
    n = d.normalized()
    return cyl(ro, a, (n.x, n.y, n.z), d.Length).cut(cyl(ri, a, (n.x, n.y, n.z), d.Length))


def bend(start, heading, turn_to, radius, ro=p.PIPE_OD / 2, ri=p.DISCH_D / 2):
    """90 degree bend from `start` travelling `heading`, ending travelling `turn_to`."""
    s, h, t = V(*start), V(*heading).normalized(), V(*turn_to).normalized()
    centre = s + t * radius
    axis = h.cross(t)
    face = annulus_face((s.x, s.y, s.z), (h.x, h.y, h.z), ro, ri)
    solid = cq.Solid.revolve(face, 90, centre, centre + axis)
    end = centre + h * radius
    return solid, (end.x, end.y, end.z)


def flange(center, normal, od=215.0, t=18.0, bore=p.DISCH_D, pcd=178.0, n=8, hole=17.0):
    """Disc from `center` extending t along `normal`."""
    nv = V(*normal).normalized()
    body = cyl(od / 2, center, (nv.x, nv.y, nv.z), t).cut(cyl(bore / 2, center, (nv.x, nv.y, nv.z), t))
    ref = V(0, 0, 1) if abs(nv.z) < 0.9 else V(1, 0, 0)
    u = nv.cross(ref).normalized()
    w = nv.cross(u)
    for k in range(n):
        a = math.radians(360 / n * k + 22.5)
        q = V(*center) + u * (pcd / 2 * math.cos(a)) + w * (pcd / 2 * math.sin(a))
        body = body.cut(cyl(hole / 2, (q.x, q.y, q.z), (nv.x, nv.y, nv.z), t))
    return body


def diffuser(stage):
    zc = p.Z_C1 if stage == 1 else p.Z_C2
    x = p.D3 / 2
    y0, y1 = BOSS_Y + 18, 400.0
    flg = box(163, 270, y0, y0 + 18, zc - 48.5, zc + 48.5)
    cone = cq.Solid.makeCone(36, p.PIPE_OD / 2, y1 - y0 - 18, V(x, y0 + 18, zc), V(0, 1, 0))
    end = flange((x, y1 - 18, zc), (0, 1, 0))
    body = fuse(flg, cone, end)
    body = body.cut(cq.Solid.makeCone(p.THROAT_D / 2, p.DISCH_D / 2, y1 - y0, V(x, y0, zc), V(0, 1, 0)))
    for xx, dz in INSERT_BOLTS:
            body = body.cut(cyl(6.3, (xx, y0 - 1, zc + dz), (0, 1, 0), 22))
    return stage_local(body, stage)


def crossover_upper():
    x, y1, zc = p.D3 / 2, 400.0, p.Z_C1
    f1 = flange((x, y1, zc), (0, 1, 0))
    s1 = pipe((x, y1 + 18, zc), (x, p.XOVER_Y - 150, zc))
    b1, end = bend((x, p.XOVER_Y - 150, zc), (0, 1, 0), (0, 0, -1), 150)
    s2 = pipe(end, (x, p.XOVER_Y, p.Z_XOVER_JOINT))
    f2 = flange((x, p.XOVER_Y, p.Z_XOVER_JOINT), (0, 0, 1))
    return fuse(f1, s1, b1, s2.cut(f2), f2)


def crossover_lower():
    """Bottom spool: drop from the joint, turn to the axis, up into the stage 2
    suction. A short branch below the first bend is the rodding and drain point.
    Built as (solid outside) minus (each bore), which is robust at the branch."""
    x, yk = p.D3 / 2, p.XOVER_Y
    zj, zl = p.Z_XOVER_JOINT, p.Z_XOVER_LOW
    d = V(-x, -yk, 0).normalized()
    d = (d.x, d.y, 0.0)
    R1, R2, ro, ri = 150.0, 140.0, p.PIPE_OD / 2, p.DISCH_D / 2
    bend_start = (x, yk, zl + R1)
    end = (x + d[0] * R1, yk + d[1] * R1, zl)
    start_up = (-d[0] * R2, -d[1] * R2, zl)
    top = (0.0, 0.0, zl + R2)
    cover_face = p.Z_COVER2_BOT - 18
    stub_end = (x, yk, zl - 80)     # flange face clear below the bend

    BR_RO, BR_RI = 44.45, 38.0       # DN80 branch: smaller than the main so the tee is a clean cut

    def runs(radius, branch):
        return [cyl(radius, bend_start, (0, 0, 1), zj - bend_start[2]),
                bend_core(bend_start, (0, 0, -1), d, R1, radius),
                cyl(radius, end, d, (V(*start_up) - V(*end)).Length),
                bend_core(start_up, d, (0, 0, 1), R2, radius),
                cyl(radius, top, (0, 0, 1), p.Z_COVER2_BOT - top[2]),
                cyl(branch, stub_end, (0, 0, 1), bend_start[2] - stub_end[2])]

    blank = [cyl(215 / 2, (x, yk, zj - 18), (0, 0, 1), 18), cyl(215 / 2, (0, 0, cover_face), (0, 0, 1), 18),
             cyl(185 / 2, stub_end, (0, 0, 1), 18)]
    outer = runs(ro, BR_RO)
    body = fuse(*outer, *blank)
    for core in runs(ri, BR_RI):
        body = body.cut(core)
    for c, z0, r_bc in (((x, yk), zj - 18, 89), ((0.0, 0.0), cover_face, 89), ((x, yk), stub_end[2], 73)):
        for k in range(8):
            a = math.radians(45 * k + 22.5)
            body = body.cut(zcyl(8.5, c[0] + r_bc * math.cos(a), c[1] + r_bc * math.sin(a), z0 - 1, z0 + 19))
    solids = body.Solids()
    if len(solids) != 1:
        raise RuntimeError(f"bottom spool came out as {len(solids)} solids")
    body = solids[0]
    blind = cyl(185 / 2, (x, yk, zl - 98), (0, 0, 1), 18)
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        blind = blind.cut(zcyl(8.5, x + 73 * math.cos(a), yk + 73 * math.sin(a), zl - 112, zl - 66))
    return body, blind


def riser():
    x, y1, zc = -p.D3 / 2, -400.0, p.Z_C2
    f1 = flange((x, y1, zc), (0, -1, 0))
    s1 = pipe((x, y1 - 18, zc), (x, -p.XOVER_Y + 150, zc))
    b1, end = bend((x, -p.XOVER_Y + 150, zc), (0, -1, 0), (0, 0, 1), 150)
    s2 = pipe(end, (x, -p.XOVER_Y, 250))
    f2 = flange((x, -p.XOVER_Y, 232), (0, 0, 1))
    tee = cyl(30, (x, -p.XOVER_Y, p.Z_JET_TAP), (0, -1, 0), 130).cut(cyl(20, (x, -p.XOVER_Y, p.Z_JET_TAP), (0, -1, 0), 130))
    body = fuse(f1, s1, b1, s2, f2, tee.cut(cyl(p.PIPE_OD / 2, (x, -p.XOVER_Y, p.Z_JET_TAP - 80), (0, 0, 1), 160)))
    body = body.cut(cyl(20, (x, -p.XOVER_Y, p.Z_JET_TAP), (0, -1, 0), 135))
    return body


def stir_jet():
    """Tap off the discharge, pinch valve above the deck, nozzle near the floor."""
    x, y = -p.D3 / 2, -p.XOVER_Y - 130
    zt = p.Z_JET_TAP
    s0, end = bend((x, y, zt), (0, -1, 0), (0, 0, -1), 60, ro=24, ri=20)
    y2 = end[1]
    v1, v0 = zt - 70, zt - 190
    pipe_top = pipe(end, (x, y2, v1), 24, 20)
    valve = ring(60, 20, v0, v1).translate(V(x, y2, 0))
    drop = pipe((x, y2, v0), (x, y2, p.Z_JET_END), 24, 20)
    nozzle = rev([(12, -60), (20, 0), (24, 0), (18, -60), (p.JET_NOZZLE_D / 2, -60),
                  (p.JET_NOZZLE_D / 2, -50)]).translate(V(x, y2, p.Z_JET_END))
    zh = (v0 + v1) / 2
    handle = fuse(cyl(8, (x, y2 - 58, zh), (0, -1, 0), 80), cyl(45, (x, y2 - 138, zh), (0, -1, 0), 10))
    return fuse(s0, pipe_top, drop), nozzle, fuse(valve, handle)


def riser_stay():
    """Arm from the intake column that carries the weight of the riser and hose."""
    z = -250.0
    ux, uy = -p.D3 / 2, -p.XOVER_Y
    dist = math.hypot(ux, uy)
    ang = math.degrees(math.atan2(uy, ux))
    bar = box(222, dist - p.PIPE_OD / 2 - 6, -30, 30, z - 6, z + 6)
    saddle = ring(p.PIPE_OD / 2 + 10, p.PIPE_OD / 2, z - 25, z + 25).translate(V(dist, 0, 0))
    saddle = saddle.cut(box(dist, dist + 90, -90, 90, z - 30, z + 30))
    arm = fuse(bar, saddle).rotate(V(0, 0, 0), V(0, 0, 1), ang)
    arm = arm.cut(zcyl(225, 0, 0, z - 40, z + 40))
    strap = ring(p.PIPE_OD / 2 + 8, p.PIPE_OD / 2, z - 15, z + 15).translate(V(dist, 0, 0))
    strap = strap.cut(box(dist - 90, dist, -90, 90, z - 30, z + 30)).rotate(V(0, 0, 0), V(0, 0, 1), ang)
    return arm, strap


# ------------------------------------------------------------ column, bearings, drive
def column():
    z0, z1 = p.Z_COVER1_TOP, -90.0
    body = ring(225, 217, z0, z1)
    body = fuse(body, ring(260, 217, z0, z0 + 16), ring(260, 217, z1 - 16, z1))
    for a in (45, 135, 225, 315):                              # intake windows
        w = box(150, 300, -115, 115, z0 + 16, -470).rotate(V(0, 0, 0), V(0, 0, 1), a)
        body = body.cut(w)
    body = holes(body, 485, range(15, 375, 30), 17, z0 - 1, z0 + 17)
    body = holes(body, 485, range(0, 360, 30), 17, z1 - 17, z1 + 1)
    fins = []
    for a in (0, 90, 180, 270):                                # anti-swirl vanes
        fins.append(box(112, 218, -4, 4, z0 + 30, -480).rotate(V(0, 0, 0), V(0, 0, 1), a))
    return fuse(body, *fins)


def screens():
    out = []
    z0, z1 = p.Z_COVER1_TOP + 27, -450     # clears the flange screw heads; 11 mm gap below
    panel = ring(230, 225.2, z0, z1).intersect(box(120, 300, -135, 135, z0, z1))
    for k in range(-5, 6):
        a = k * 5.6
        slot = box(180, 300, -6, 6, z0 + 35, z1 - 35).rotate(V(0, 0, 0), V(0, 0, 1), a)
        panel = panel.cut(slot)
    for a in (45, 135, 225, 315):
        out.append(panel.rotate(V(0, 0, 0), V(0, 0, 1), a))
    return compound(out)


def housing():
    body = rev([(112.5, -90), (260, -90), (260, -65), (178, -65), (175, -50), (175, 60), (150, 85), (150, 440),
                (175, 465), (175, 545), (135, 545),
                (135, 463.5), (122, 463.5), (122, 45), (112.5, 45)])
    trunnions = []
    for sx in (-1, 1):
        trunnions.append(cyl(75, (sx * 130, 0, p.TRUNNION_Z), (sx, 0, 0), 75))
        trunnions.append(cyl(40, (sx * 200, 0, p.TRUNNION_Z), (sx, 0, 0), 268))
    bore = zcyl(122, 0, 0, 45, 463.5)
    body = fuse(body, *[t.cut(bore) for t in trunnions])
    body = fuse(body, ring(216.8, 208, -95, -90))              # spigot into the column bore
    body = holes(body, 485, range(0, 360, 30), 17, -91, -64)
    body = holes(body, 270, range(22, 382, 45), 12, -91, -60)
    body = holes(body, 310, range(22, 382, 45), 12, 515, 546)            # tapped M12
    body = holes(body, 300, range(0, 360, 90), 12, 515, 546)             # tapped M12
    for sy in (-1, 1):                                         # external lifting lugs, clear of the covers
        lug = box(-10, 10, *sorted((sy * 146, sy * 218)), 375, 445)
        lug = lug.cut(cyl(14, (-11, sy * 190, 410), (1, 0, 0), 22))
        body = fuse(body, lug)
    body = body.cut(cyl(5, (0, 180, 0), (0, -1, 0), 75)).cut(cyl(5, (0, 180, 500), (0, -1, 0), 60))
    return body


def lower_cover():
    body = ring(150, p.SHAFT_MID_D / 2 + 0.8, -112, -90)
    for z in (-108, -101):
        body = body.cut(ring(p.SHAFT_MID_D / 2 + 6, 84, z, z + 3.5))
    return holes(body, 270, range(22, 382, 45), 13, -113, -89)


def upper_cover():
    body = rev([(102, 537), (134.8, 537), (134.8, 545), (170, 545), (170, 590), (66, 590), (66, 568),
                (102, 563)])
    body = holes(body, 310, range(22, 382, 45), 14, 544, 591)
    body = holes(body, 310, range(22, 382, 45), 22, 577, 591)
    body = holes(body, 300, range(0, 360, 90), 14, 544, 591)
    body = holes(body, 230, (60, 240), 10, 572, 591)                  # M10 lifting eyes
    return fuse(body, ring(134.8, 128, 590, 595))                     # spigot into the stool


def v_ring(z0, ri, ro):
    return rev([(ri, z0), (ro, z0), (ri + 6, z0 + 12), (ri, z0 + 12)])


def bearing(z, od, width, bore=p.BRG_BORE):
    ri, ro = bore / 2, od / 2
    t = (ro - ri)
    inner = ring(ri + 0.30 * t, ri, z - width / 2, z + width / 2)
    outer = ring(ro, ro - 0.26 * t, z - width / 2, z + width / 2)
    r_mid = ri + 0.52 * t
    r_roll = 0.21 * t
    n = int(2 * math.pi * r_mid / (2.25 * r_roll))
    rollers = []
    for row in (-1, 1):
        for k in range(n):
            x, y = polar(r_mid, 360 * k / n + (row > 0) * 180 / n)
            rollers.append(zcyl(r_roll, x, y, z + row * width * 0.22 - width * 0.16,
                                z + row * width * 0.22 + width * 0.16))
    return compound([inner, outer] + rollers)


def spacer():
    return ring(84, 75.1, p.BRG_LOWER_Z + p.BRG_W / 2, p.BRG_UPPER_Z - p.BRG_U_W / 2)


def locknut():
    z0 = p.BRG_UPPER_Z + p.BRG_U_W / 2
    nut = ring(100, 75, z0, z0 + 25.5)
    for a in range(0, 360, 90):
        nut = nut.cut(box(92, 110, -9, 9, z0 - 1, z0 + 27).rotate(V(0, 0, 0), V(0, 0, 1), a))
    return nut


def motor_stool():
    z0, z1 = 590.0, 890.0
    body = rev([(135, z0), (178, z0), (178, z0 + 18), (170, z0 + 18), (182, z1 - 20), (225, z1 - 20),
                (225, z1), (165, z1), (165, z0 + 18), (135, z0 + 18)])
    for a in (0, 180):
        w = box(100, 260, -90, 90, z0 + 55, z1 - 55).rotate(V(0, 0, 0), V(0, 0, 1), a)
        body = body.cut(w)
    body = body.cut(ring(175.1, 160, z1 - 6, z1 + 1))                  # motor spigot recess
    body = holes(body, 300, range(0, 360, 90), 14, z0 - 1, z0 + 19)
    return holes(body, 400, range(45, 405, 90), 18, z1 - 21, z1 + 1)


def coupling_guards():
    out = []
    for a in (0, 180):
        panel = ring(189, 186.5, 630, 850).intersect(box(100, 260, -110, 110, 630, 850))
        for k in range(-3, 4):
            for z in range(665, 830, 26):
                panel = panel.cut(box(150, 260, k * 24 - 8, k * 24 + 8, z - 9, z + 9))
        out.append(panel.rotate(V(0, 0, 0), V(0, 0, 1), a))
    return compound(out)


def coupling():
    pump_half = rev([(40, 650), (80, 650), (80, 668), (58, 668), (58, 747), (40, 747)])
    element = rev([(62, 700), (118, 712), (122, 750), (118, 788), (62, 800), (62, 786), (100, 770),
                   (102, 750), (100, 730), (62, 714)])
    motor_half = rev([(30, 753), (58, 753), (58, 832), (80, 832), (80, 850), (30, 850)])
    return compound([pump_half]), compound([element]), compound([motor_half])


def motor():
    flange_ = ring(225, 30, 890, 912)
    flange_ = holes(flange_, 400, range(45, 405, 90), 18, 889, 913)
    shaft_ = fuse(zcyl(30, 0, 0, 750, 915))
    endshield = rev([(0, 912), (170, 912), (195, 960), (0, 960)])
    frame = zcyl(190, 0, 0, 960, 1440)
    fins = []
    for k in range(32):
        fins.append(box(188, 222, -3.5, 3.5, 975, 1425).rotate(V(0, 0, 0), V(0, 0, 1), k * 11.25 + 5.6))
    cowl = rev([(0, 1440), (208, 1440), (208, 1575), (175, 1600), (0, 1600)])
    tbox = box(-110, 110, 185, 300, 1070, 1320)
    eye = rev([(20, 1600), (38, 1600), (38, 1645), (20, 1645)])
    body = fuse(flange_, endshield, frame, cowl, tbox, eye, shaft_, ring(175, 160, 885, 890), *fins)
    return body


# ------------------------------------------------------------ frame
def frame():
    zd = p.DECK_Z
    zt = p.TRUNNION_Z
    deck = []
    for sx in (-1, 1):                                          # long channels
        x0, x1 = sorted((sx * 400, sx * 475))
        ch = box(x0, x1, -1000, 1750, zd - 150, zd)
        ix0, ix1 = sorted((sx * 409, sx * 475))
        deck.append(ch.cut(box(ix0, ix1, -1001, 1751, zd - 140, zd - 10)))
    for y in (-1075, 1750):
        ch = box(-475, 475, y, y + 75, zd - 150, zd)
        deck.append(ch.cut(box(-476, 476, y + 9, y + 76, zd - 140, zd - 10)))
    for sx in (-1, 1):                                          # 4 lifting lugs, rated for the complete unit
        for y in (-700, 700):
            x0 = 427 if sx > 0 else -447
            lug = box(x0, x0 + 20, y - 60, y + 60, zd, zd + 340).cut(cyl(16, (x0 - 1, y, zd + 302), (1, 0, 0), 22))
            deck.append(lug)
    posts = []
    for sx in (-1, 1):
        x0 = 400 if sx > 0 else -425
        profile = [(-330, zd), (330, zd), (150, zt - 20), (150, zt + 30), (80, zt + 70), (-80, zt + 70), (-100, zt)]
        plate = cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(profile).close().extrude(25).val()
        inner = [(-230, zd + 70), (230, zd + 70), (0, zt - 130)]
        plate = plate.cut(cq.Workplane("YZ", origin=(x0 - 1, 0, 0)).polyline(inner).close().extrude(27).val())
        plate = plate.cut(cyl(40.3, (x0 - 1, 0, zt), (1, 0, 0), 27))
        plate = plate.cut(box(x0 - 1, x0 + 26, -40.3, 40.3, zt, zt + 90))       # open-topped saddle
        for y in (-60, 60):
            plate = plate.cut(zcyl(8, sx * 410, y, zt + 30, zt + 75))
        for y, z in ((0, zt - 115), (115, zt)):                # lock pin: upright / horizontal
            plate = plate.cut(cyl(12.2, (x0 - 1, y, z), (1, 0, 0), 27))
        posts.append(plate)
    return compound(deck), compound(posts)


def keepers():
    """Caps that hold the trunnions in the saddles, and their screws."""
    zt = p.TRUNNION_Z
    caps, screws = [], []
    for sx in (-1, 1):
        x0 = 400 if sx > 0 else -425
        cap = fuse(box(x0, x0 + 25, -78, 78, zt + 70, zt + 90), box(x0, x0 + 25, -40, 40, zt, zt + 71))
        cap = cap.cut(cyl(40.3, (x0 - 1, 0, zt), (1, 0, 0), 27))
        for y in (-60, 60):
            cap = cap.cut(zcyl(8, sx * 410, y, zt + 60, zt + 95))
            screws.append((sx * 410, y, zt + 90))
        caps.append(cap)
    return compound(caps), screws


def lock_plates_and_pins():
    """Lock plates are welded to the trunnions at fabrication and lift out with the pump."""
    zt = p.TRUNNION_Z
    plates, pins = [], []
    for sx in (-1, 1):
        x0 = 427 if sx > 0 else -445
        disc = cyl(140, (x0, 0, zt), (1, 0, 0), 18).cut(cyl(40, (x0, 0, zt), (1, 0, 0), 18))
        disc = disc.cut(cyl(12.2, (x0, 0, zt - 115), (1, 0, 0), 18))
        plates.append(disc)
        px = 398 if sx > 0 else -447
        pin = cyl(12, (px, 0, zt - 115), (1, 0, 0), 49)
        head_x = 447 if sx > 0 else -457
        pins.append(fuse(pin, cyl(20, (head_x, 0, zt - 115), (1, 0, 0), 10)))
    return compound(plates), compound(pins)


# ------------------------------------------------------------ fasteners
def studs():
    out = []
    zt, zb = p.Z_COVER1_TOP, p.Z_COVER2_BOT
    for a in p.STUD_ANGLES:
        x, y = polar(p.STUD_PCD / 2, a)
        out.append(zcyl(p.STUD_D / 2, x, y, zb - 24, zt))
    nuts = []
    for a in p.STUD_ANGLES:
        x, y = polar(p.STUD_PCD / 2, a)
        nuts.append(hexnut(x, y, zb - 18, 18, 30, p.STUD_D))
    return compound(out), compound(nuts)


def jack_screws(stage):
    """Bear on the back of the disc core. Sealed washer and sealing locknut; free thread above it."""
    out = []
    for a in JACK_ANG:
        x, y = polar(JACK_PCD / 2, a)
        if stage == 1:
            tip, face, s, sp = p.Z_COVER1_BOT, p.Z_COVER1_TOP, 1, SPACER
        else:
            tip, face, s, sp = p.Z_DISC2_BOT, p.Z_COVER2_BOT, -1, 0.0

        def zz(a_, b_):
            return tuple(sorted((face + s * a_, face + s * b_)))

        parts = [zcyl(10, x, y, *sorted((tip, face + s * (22 + sp)))), ring(16, 10, *zz(0, 3)).translate(V(x, y, 0)),
                 hexnut(x, y, zz(3 + sp, 13 + sp)[0], 10, 30, 20), hexnut(x, y, zz(21 + sp, 34 + sp)[0], 13, 30, 0.1)]
        if sp:
            parts.append(ring(15, 10, *zz(3, 3 + sp)).translate(V(x, y, 0)))
        out.append(fuse(*parts))
    return compound(out)


def pins(stage):
    pcd, angs = PIN_PCD[stage]
    out = []
    for a in angs:
        x, y = polar(pcd / 2, a)
        if stage == 1:
            out.append(zcyl(8, x, y, p.Z_COVER1_BOT - 9, p.Z_COVER1_BOT + 14))
        else:
            out.append(zcyl(8, x, y, p.Z_DISC2_BOT - 14, p.Z_DISC2_BOT + 9))
    return compound(out)


def o_rings():
    """O-rings grouped by the part that carries them."""
    out = {}
    for stage, zc in ((1, p.Z_C1), (2, p.Z_C2)):
        z0, z1 = zc - p.CAV_W / 2 - p.DISC_T, zc + p.CAV_W / 2 + p.DISC_T
        out[f"O-rings, casing ring {stage}"] = [ring(248.6, 243.4, z1 - 4, z1), ring(248.6, 243.4, z0, z0 + 4)]
    ro = p.RING_OD / 2 - 0.25
    for name, key, z0 in (("front disc 1", "front1", p.Z_CAV1_TOP), ("back disc 1", "back1", p.Z_BACK1_BOT),
                          ("back disc 2", "back2", p.Z_CAV2_TOP), ("front disc 2", "front2", p.Z_DISC2_BOT)):
        wet = disc_wet_direction(key)
        back = z0 if wet > 0 else z0 + p.DISC_T
        zm = back + wet * p.DISC_CORE_T / 2
        out[f"O-ring, {name}"] = [ring(ro + 0.2, ro - 4.0, zm - 2.65, zm + 2.65)]
    return {k: compound(v) for k, v in out.items()}


# ------------------------------------------------------------ flange joints
#        size: (across flats, socket or spanner-head outside diameter)
TOOL = {12: (18, 26), 16: (24, 34), 20: (30, 44)}
SOCKETS = {}          # joint name -> [(cylinder a tool needs, which end)]


def place(shape, origin, direction):
    """Move a shape built along +z so it starts at origin and runs along direction."""
    n = V(*direction).normalized()
    ref = V(1, 0, 0) if abs(n.x) < 0.9 else V(0, 1, 0)
    xd = ref - n * ref.dot(n)
    return shape.located(cq.Location(cq.Plane(origin=V(*origin), xDir=xd, normal=n)))


def bolt_set(joint, positions, direction, d, grip, nut=True, head="hex", reach=55):
    """Bolts whose heads bear on `positions`, running `grip` along `direction`.

    Records the clear space a socket needs on each tightened end in SOCKETS.
    head="cap" is a socket head screw sitting in a counterbore (key access only).
    """
    af, so = TOOL[d]
    hh = d if head == "cap" else round(0.65 * d)
    nh = round(0.8 * d)
    out, space = [], []
    for pos in positions:
        if head == "cap":
            h = cyl(0.75 * d, (0, 0, -hh), (0, 0, 1), hh)
        else:
            h = hexnut(0, 0, -hh, hh, af, 0.1)
        length = grip + (nh + 3 if nut else 0)
        parts = [h, zcyl(d / 2, 0, 0, 0, length)]
        if nut:
            parts.append(hexnut(0, 0, grip, nh, af, d))
        out.append(place(compound(parts), pos, direction))
        n = V(*direction).normalized()
        head_end = V(*pos) - n * hh
        dia = 14 if head == "cap" else so
        space.append(place(cyl(dia / 2, (0, 0, 0), (0, 0, 1), reach), (head_end.x, head_end.y, head_end.z),
                           (-n.x, -n.y, -n.z)))
        if nut:
            nut_end = V(*pos) + n * length
            space.append(place(cyl(so / 2, (0, 0, 0), (0, 0, 1), reach), (nut_end.x, nut_end.y, nut_end.z), direction))
    SOCKETS[joint] = space
    return compound(out)


def circle(pcd, angles, z, cx=0.0, cy=0.0):
    return [(cx + pcd / 2 * math.cos(math.radians(a)), cy + pcd / 2 * math.sin(math.radians(a)), z) for a in angles]


EIGHT = [22.5 + 45 * k for k in range(8)]


def y_circle(x, y, z):
    """Bolt positions of a pipe flange lying in an x-z plane."""
    return [(x + 89 * math.cos(math.radians(a)), y, z + 89 * math.sin(math.radians(a))) for a in EIGHT]


def flange_bolts():
    """(part name, compound, explode vector) for every bolted joint."""
    x = p.D3 / 2
    zj, zl, yk = p.Z_XOVER_JOINT, p.Z_XOVER_LOW, p.XOVER_Y
    out = []
    for stage, name in ((1, "Outlet screws 1 (M12)"), (2, "Outlet screws 2 (M12)")):
        zc = p.Z_C1 if stage == 1 else p.Z_C2
        sign = 1 if stage == 1 else -1
        pos = [(sign * bx, sign * (BOSS_Y + 36), zc + dz) for bx, dz in INSERT_BOLTS]
        comp = bolt_set(name, pos, (0, -sign, 0), 12, 36 + 16, nut=False, head="cap")
        out.append((name, comp, (0, sign * 800, -470 if stage == 1 else -1500)))
    out.append(("Flange bolts, outlet 1 (M16)",
                bolt_set("Flange bolts, outlet 1 (M16)", y_circle(x, 382, p.Z_C1), (0, 1, 0), 16, 36), (0, 830, -600)))
    out.append(("Flange bolts, outlet 2 (M16)",
                bolt_set("Flange bolts, outlet 2 (M16)", y_circle(-x, -382, p.Z_C2), (0, -1, 0), 16, 36),
                (0, -830, -1500)))
    out.append(("Flange bolts, crossover joint (M16)",
                bolt_set("Flange bolts, crossover joint (M16)", circle(178, EIGHT, zj - 18, x, yk), (0, 0, 1), 16, 36),
                (0, 950, -1400)))
    out.append(("Suction flange screws (M16)",
                bolt_set("Suction flange screws (M16)", circle(178, EIGHT, p.Z_COVER2_BOT - 18), (0, 0, 1), 16, 36,
                         nut=False), (0, 0, -2100)))
    out.append(("Clean-out bolts (M16)",
                bolt_set("Clean-out bolts (M16)", circle(146, EIGHT, zl - 98, x, yk), (0, 0, 1), 16, 36),
                (0, 750, -2300)))
    out.append(("Column to cover screws (M16)",
                bolt_set("Column to cover screws (M16)", circle(485, range(15, 375, 30), p.Z_COVER1_TOP + 16),
                         (0, 0, -1), 16, 36, nut=False), (0, 0, 120)))
    out.append(("Housing to column bolts (M16)",
                bolt_set("Housing to column bolts (M16)", circle(485, range(0, 360, 30), -106), (0, 0, 1), 16, 41),
                (-900, 0, 300)))
    out.append(("Lower cover screws (M12)",
                bolt_set("Lower cover screws (M12)", circle(270, range(22, 382, 45), -112), (0, 0, 1), 12, 40,
                         nut=False), (0, 0, -150)))
    out.append(("Upper cover screws (M12 cap)",
                bolt_set("Upper cover screws (M12 cap)", circle(310, range(22, 382, 45), 577), (0, 0, -1), 12, 57,
                         nut=False, head="cap"), (0, 0, 1230)))
    out.append(("Stool screws (M12)",
                bolt_set("Stool screws (M12)", circle(300, range(0, 360, 90), 608), (0, 0, -1), 12, 88, nut=False),
                (0, 0, 1600)))
    out.append(("Keeper screws (M16)",
                bolt_set("Keeper screws (M16)", keepers()[1], (0, 0, -1), 16, 58, nut=False), (900, 0, 250)))
    out.append(("Motor bolts (M16)",
                bolt_set("Motor bolts (M16)", circle(400, range(45, 405, 90), 870), (0, 0, 1), 16, 42,
                         reach=12),      # ring spanner only, against the motor frame
                (0, 0, 2450)))
    socket_space()
    return out


def socket_space():
    """Clear space for a tool on the hand-built screws and nuts."""
    def up(x, y, z, r, reach=55, d=1):
        return cyl(r, (x, y, z), (0, 0, d), reach)

    z1 = p.Z_SHAFT_END
    SOCKETS["Retainer bolts"] = [up(*polar(25, a), z1 - 21.5, 6.0, 80, -1) for a in (45, 135, 225, 315)]
    SOCKETS["Draw screws disc 1"] = [up(*polar(JACK_PCD / 2, a), p.Z_COVER1_TOP + 12.5 + SPACER, 12.0) for a in DRAW_ANG]
    SOCKETS["Draw screws disc 2"] = [up(*polar(JACK_PCD / 2, a), p.Z_COVER2_BOT - 12.5, 12.0, 55, -1)
                                     for a in DRAW_ANG]
    SOCKETS["Jacking screws disc 1"] = [up(*polar(JACK_PCD / 2, a), p.Z_COVER1_TOP + 34 + SPACER, 22.0) for a in JACK_ANG]
    SOCKETS["Jacking screws disc 2"] = [up(*polar(JACK_PCD / 2, a), p.Z_COVER2_BOT - 34, 22.0, 55, -1)
                                        for a in JACK_ANG]


# ------------------------------------------------------------ assembly
def build():
    P = []

    def add(name, shape, material, group="structure", explode=(0, 0, 0), number=0, mass=None, colour=None):
        P.append(Part(name, shape, material, group, explode, number, mass, colour))

    # rotor
    add("Shaft", shaft(), "Duplex 2205", "drive", (0, 0, 0), 1)
    k1, k2 = keys()
    add("Key stage 1", k1, "Duplex 2205", "drive", (0, 260, -500), 2)
    add("Key stage 2", k2, "Duplex 2205", "drive", (0, 230, -1100), 2)
    add("Impeller stage 1", impeller(1), "White iron 28Cr (A49 type)", "wear", (0, 0, -650), 3)
    add("Interstage sleeve", sleeve(), "Duplex 2205", "wear", (0, 0, -900), 4, colour=(0.95, 0.75, 0.2))
    add("Impeller stage 2", impeller(2), "White iron 28Cr (A49 type)", "wear", (0, 0, -1350), 3)
    ret, bolts = retainer()
    add("Impeller retainer plate", ret, "Duplex 2205", "drive", (0, 0, -1500), 5)
    add("Retainer bolts", bolts, "Duplex 2205", "fastener", (0, 0, -1640), 6)

    # casing stack
    add("Top cover", cover1(), "Duplex 2205", "structure", (0, 0, 0), 7)
    r, c = wear_disc("front1", p.Z_CAV1_TOP, p.EYE1_D / 2 + 4)
    add("Front wear disc 1 (rubber)", r, "Natural rubber", "wear", (0, 0, -300), 8)
    add("Front wear disc 1 core", c, "Duplex 2205", "wear", (0, 0, -300))
    rl, band = ring_liner(1)
    add("Ring liner 1 (rubber)", rl, "Natural rubber", "wear", (0, 0, -470), 9)
    add("Ring liner 1 band", band, "Duplex 2205", "wear", (0, 0, -470))
    add("Liner screws 1", liner_screws(1), "Duplex 2205", "fastener", (700, 0, -470), 9)
    add("Liner screws 2", liner_screws(2), "Duplex 2205", "fastener", (-700, 0, -1500), 9)
    add("Casing ring 1", shell_ring(1), "Duplex 2205", "structure", (620, 0, -470), 10)
    add("Throat insert 1", throat_insert(1), "White iron 28Cr (A49 type)", "wear", (0, 330, -470), 11,
        colour=(0.80, 0.25, 0.15))
    add("Insert gaskets 1", insert_gaskets(1), "EPDM", "wear", (0, 450, -470), 18, colour=(0.05, 0.05, 0.05))
    add("Insert gaskets 2", insert_gaskets(2), "EPDM", "wear", (0, -450, -1500), 18, colour=(0.05, 0.05, 0.05))
    r, c = wear_disc("back1", p.Z_BACK1_BOT, 75)
    add("Back wear disc 1 (rubber)", r, "Natural rubber", "wear", (0, 0, -780), 12)
    add("Back wear disc 1 core", c, "Duplex 2205", "wear", (0, 0, -780))
    add("Diaphragm", diaphragm(), "Duplex 2205", "structure", (0, 0, -1010), 13)
    add("Back disc 2 screws", back_screws(), "Duplex 2205", "fastener", (0, 0, -880), 22)
    add("Back disc 1 dowels", back_dowels(), "Duplex 2205", "fastener", (0, 0, -860), 22)
    add("Bush circlip", circlip(), "Duplex 2205", "fastener", (0, 0, -1100), 15)
    sic, mount = bush()
    add("Interstage bush", sic, "Silicon carbide", "wear", (0, 0, -950), 14, colour=(0.9, 0.55, 0.1))
    add("Bush rubber mount", mount, "EPDM", "wear", (0, 0, -950), 15)
    r, c = wear_disc("back2", p.Z_CAV2_TOP, 75)
    add("Back wear disc 2 (rubber)", r, "Natural rubber", "wear", (0, 0, -1150), 12)
    add("Back wear disc 2 core", c, "Duplex 2205", "wear", (0, 0, -1150))
    rl, band = ring_liner(2)
    add("Ring liner 2 (rubber)", rl, "Natural rubber", "wear", (0, 0, -1500), 9)
    add("Ring liner 2 band", band, "Duplex 2205", "wear", (0, 0, -1500))
    add("Casing ring 2", shell_ring(2), "Duplex 2205", "structure", (-620, 0, -1500), 10)
    add("Throat insert 2", throat_insert(2), "White iron 28Cr (A49 type)", "wear", (0, -330, -1500), 11,
        colour=(0.80, 0.25, 0.15))
    r, c = wear_disc("front2", p.Z_DISC2_BOT, p.EYE2_D / 2 + 4)
    add("Front wear disc 2 (rubber)", r, "Natural rubber", "wear", (0, 0, -1700), 16)
    add("Front wear disc 2 core", c, "Duplex 2205", "wear", (0, 0, -1700))
    add("Bottom cover", cover2(), "Duplex 2205", "structure", (0, 0, -1900), 17)
    for name, shape in o_rings().items():
        add(name, shape, "EPDM", "wear", (-700, 0, -1000), 18, colour=(0.05, 0.05, 0.05))
    st, nuts = studs()
    add("Casing studs", st, "Super duplex 2507", "fastener", (0, -800, 0), 19)
    add("Casing nuts", nuts, "Duplex 2205", "fastener", (0, -900, 0), 20)
    add("Jacking screws disc 1", jack_screws(1), "Duplex 2205", "fastener", (0, 0, 200), 21)
    add("Jacking screws disc 2", jack_screws(2), "Duplex 2205", "fastener", (0, 0, -2100), 21)
    add("Draw screws disc 1", draw_screws(1), "Duplex 2205", "fastener", (0, 0, 290), 21)
    add("Draw screws disc 2", draw_screws(2), "Duplex 2205", "fastener", (0, 0, -2190), 21)
    add("Disc pins 1", pins(1), "Duplex 2205", "fastener", (0, 0, -150), 22)
    add("Disc pins 2", pins(2), "Duplex 2205", "fastener", (0, 0, -1800), 22)

    # pipework
    add("Outlet diffuser 1", diffuser(1), "Duplex 2205", "wear", (0, 650, -470), 23)
    add("Outlet diffuser 2", diffuser(2), "Duplex 2205", "wear", (0, -650, -1500), 23)
    add("Crossover upper spool", crossover_upper(), "Duplex 2205", "wear", (0, 950, -600), 24)
    low, blind = crossover_lower()
    add("Crossover lower spool", low, "Duplex 2205", "wear", (0, 750, -1900), 25)
    add("Clean-out blind flange", blind, "Duplex 2205", "structure", (0, 750, -2100), 26)
    add("Riser spool", riser(), "Duplex 2205", "wear", (0, -950, -900), 27)
    jp, jn, jv = stir_jet()
    add("Stir jet pipe", jp, "Duplex 2205", "wear", (0, -1350, -900), 28)
    add("Stir jet nozzle", jn, "Tungsten carbide", "wear", (0, -1350, -1100), 28)
    add("Stir jet pinch valve", jv, "Purchased assembly", "structure", (0, -1350, -900), 29, mass=9.0)

    arm, strap = riser_stay()
    add("Riser stay arm", arm, "Duplex 2205", "structure", (-500, 0, 0), 50)
    add("Riser stay strap", strap, "Duplex 2205", "structure", (-500, -500, 0), 50)

    # column, bearings, drive
    add("Intake column", column(), "Duplex 2205", "structure", (0, 0, 0), 30)
    add("Intake screens", screens(), "Duplex 2205", "guard", (-750, 0, 0), 31)
    add("Lower bearing cover", lower_cover(), "Duplex 2205", "structure", (0, 0, -60), 32)
    add("Lower V-ring", v_ring(-124, p.SHAFT_MID_D / 2, 100), "EPDM", "wear", (0, 0, -90), 33)
    add("Bearing housing", housing(), "S355 steel, painted", "structure", (-900, 0, 500), 34)
    add("Lower bearing 23030", bearing(p.BRG_LOWER_Z, p.BRG_OD, p.BRG_W), "4140 steel", "drive",
        (0, 0, 420), 35, mass=7.95)
    add("Bearing spacer", spacer(), "4140 steel", "drive", (0, 0, 650), 36)
    add("Upper bearing 22230", bearing(p.BRG_UPPER_Z, p.BRG_U_OD, p.BRG_U_W), "4140 steel", "drive",
        (0, 0, 850), 37, mass=18.0)
    add("Locknut KM30", locknut(), "4140 steel", "fastener", (0, 0, 1000), 38)
    add("Upper bearing cover", upper_cover(), "S355 steel, painted", "structure", (0, 0, 1150), 39)
    add("Motor stool", motor_stool(), "S355 steel, painted", "structure", (0, 0, 1500), 40)
    add("Coupling guards", coupling_guards(), "S355 steel, galvanised", "guard", (0, 700, 1500), 41,
        colour=(0.95, 0.80, 0.05))
    ph, el, mh = coupling()
    add("Coupling hub, pump", ph, "Cast iron", "drive", (0, 0, 1280), 42)
    add("Coupling element", el, "Reinforced rubber", "drive", (0, 0, 1800), 43)
    add("Coupling hub, motor", mh, "Cast iron", "drive", (0, 0, 2050), 44)
    add("Motor 45 kW 4-pole", motor(), "Purchased assembly", "drive", (0, 0, 2300), 45, mass=p.MOTOR_MASS)

    deck, posts = frame()
    add("Deck frame", deck, "S355 steel, galvanised", "structure", (-2100, 0, -900), 46)
    add("Trunnion posts", posts, "S355 steel, galvanised", "structure", (900, 0, 0), 47)
    add("Trunnion keepers", keepers()[0], "S355 steel, galvanised", "structure", (900, 0, 150), 52)
    plates, lpins = lock_plates_and_pins()
    add("Tilt lock plates", plates, "S355 steel, galvanised", "structure", (1100, 0, 0), 48)
    add("Tilt lock pins", lpins, "4140 steel", "fastener", (1350, 0, 0), 49)
    for name, comp, explode in flange_bolts():
        add(name, comp, "Duplex 2205", "fastener", explode, 51)
    return P
