"""Strip-down check: remove parts in the order of the written procedure.

For every step each part being removed is slid along its removal path in small
steps and tested for interference with everything still fitted. Tool space for
every bolted joint undone in the step is tested the same way. The rebuild is the
same sequence in reverse, so this also shows it can be assembled.
Also checks the tilt movement and works out the centre of gravity.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))

import cadquery as cq  # noqa: E402

import cadlib  # noqa: E402
import model  # noqa: E402
import params as p  # noqa: E402

TOL = 60.0      # mm3 ignored (tangent faces)
parts = model.build()
by = {x.name: x for x in parts}


def group(*names):
    missing = [n for n in names if n not in by]
    assert not missing, missing
    return list(names)


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
MX, MY, MZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
_u = cq.Vector(-p.D3 / 2, -p.XOVER_Y, 0).normalized()
U = (_u.x, _u.y, 0.0)          # radially out toward the riser

# (step text, bolted joints undone, parts lifted out as one, path)
# path = list of (direction, travel mm); None = bolts / loose items simply removed
TILTED = [
    ("Remove intake screens", [], ["Intake screens"], [("radial", 160)]),
    ("Uncouple stirring jet; pull it clear and lift it out", [],
     ["Stir jet pipe", "Stir jet nozzle", "Stir jet pinch valve"], [(MY, 60), (Z, 700)]),
    ("Undo crossover joint and suction flange; drop bottom spool",
     ["Flange bolts, crossover joint (M16)", "Suction flange screws (M16)"],
     ["Crossover lower spool", "Clean-out blind flange", "Clean-out bolts (M16)"], [(MZ, 500)]),
    ("Remove crossover upper spool", ["Flange bolts, outlet 1 (M16)"], ["Crossover upper spool"], [(Y, 500)]),
    ("Remove outlet diffuser 1", ["Outlet screws 1 (M12)"], ["Outlet diffuser 1"], [(Y, 300)]),
    ("Remove riser strap", ["Flange bolts, outlet 2 (M16)"], ["Riser stay strap"], [(U, 200)]),
    ("Take off riser spool", [], ["Riser spool"], [(U, 90), (MY, 250)]),
    ("Remove outlet diffuser 2", ["Outlet screws 2 (M12)"], ["Outlet diffuser 2"], [(MY, 300)]),
    ("Draw out outlet insert 1", [], ["Throat insert 1", "Insert gaskets 1"], [(Y, 200)]),
    ("Draw out outlet insert 2", [], ["Throat insert 2", "Insert gaskets 2"], [(MY, 200)]),
    ("Run the bottom nuts off; leave the studs in to carry the plates", [], ["Casing nuts"], None),
    ("Remove bottom cover", ["Draw screws disc 2"], ["Bottom cover", "Disc pins 2", "Jacking screws disc 2"], [(MZ, 400)]),
    ("Remove front wear disc 2", [], ["Front wear disc 2 (rubber)", "Front wear disc 2 core", "O-ring, front disc 2"],
     [(MZ, 350)]),
    ("Remove casing ring 2 with its liner", [],
     ["Casing ring 2", "Liner screws 2", "Ring liner 2 (rubber)", "Ring liner 2 band", "O-rings, casing ring 2"], [(MZ, 350)]),
    ("Undo retainer bolts and plate", ["Retainer bolts"], ["Impeller retainer plate"], [(MZ, 350)]),
    ("Pull impeller 2", [], ["Impeller stage 2"], [(MZ, 350)]),
    ("Remove diaphragm, back discs and bush", [],
     ["Diaphragm", "Back disc 2 screws", "Back disc 1 dowels", "Bush circlip", "Interstage bush", "Bush rubber mount", "Back wear disc 2 (rubber)",
      "Back wear disc 2 core", "O-ring, back disc 2", "Back wear disc 1 (rubber)", "Back wear disc 1 core",
      "O-ring, back disc 1"], [(MZ, 400)]),
    ("Lift out key 2", [], ["Key stage 2"], [(Y, 60)]),
    ("Slide off sleeve", [], ["Interstage sleeve"], [(MZ, 300)]),
    ("Pull impeller 1", [], ["Impeller stage 1"], [(MZ, 350)]),
    ("Remove casing ring 1 with its liner", [],
     ["Casing ring 1", "Liner screws 1", "Ring liner 1 (rubber)", "Ring liner 1 band", "O-rings, casing ring 1"], [(MZ, 400)]),
    ("Remove front wear disc 1", ["Draw screws disc 1"], ["Front wear disc 1 (rubber)", "Front wear disc 1 core", "O-ring, front disc 1"],
     [(MZ, 350)]),
    ("Pull the casing studs out of the top cover", [], ["Casing studs"], [(MZ, 500)]),
]
UPRIGHT = [     # workshop job: pump back upright, lifted out of the frame and stood on the top cover
    ("Remove coupling guards", [], ["Coupling guards"], [("radialx", 150)]),
    ("Unbolt and lift motor", ["Motor bolts (M16)"], ["Motor 45 kW 4-pole", "Coupling hub, motor"], [(Z, 600)]),
    ("Lift out coupling element and stool", ["Stool screws (M12)"], ["Coupling element", "Motor stool"], [(Z, 450)]),
    ("Pull pump coupling hub", [], ["Coupling hub, pump"], [(Z, 200)]),
    ("Pull tilt lock pins", [], ["Tilt lock pins"], [("pins", 70)]),
    ("Remove trunnion keepers", ["Keeper screws (M16)"], ["Trunnion keepers"], [(Z, 150)]),
    ("Unbolt housing from column; lift bearing cartridge out", ["Housing to column bolts (M16)"],
     ["Bearing housing", "Shaft", "Key stage 1", "Lower bearing 23030", "Bearing spacer", "Upper bearing 22230",
      "Locknut KM30", "Upper bearing cover", "Upper cover screws (M12 cap)", "Lower bearing cover",
      "Lower cover screws (M12)", "Lower V-ring", "Tilt lock plates"], [(Z, 1300)]),
    ("Take intake column off top cover", ["Column to cover screws (M16)"], ["Intake column", "Riser stay arm"],
     [(Z, 500)]),
    ("Slide off V-ring", [], ["Lower V-ring"], [(MZ, 1100)]),
    ("Remove lower bearing cover", ["Lower cover screws (M12)"], ["Lower bearing cover"], None),
    ("Remove upper bearing cover", ["Upper cover screws (M12 cap)"], ["Upper bearing cover"], [(Z, 250)]),
    ("Press shaft with bearings up out of housing", [],
     ["Shaft", "Key stage 1", "Lower bearing 23030", "Bearing spacer", "Upper bearing 22230", "Locknut KM30"],
     [(Z, 1300)]),
]
STEPS = TILTED + UPRIGHT
FIXED = ["Deck frame", "Trunnion posts", "Tilt lock pins", "Trunnion keepers", "Keeper screws (M16)"]
AXIS0, AXIS1 = cq.Vector(0, 0, p.TRUNNION_Z), cq.Vector(1, 0, p.TRUNNION_Z)


def moved(x, direction, d):
    if direction == "pins":                         # each lock pin drawn out sideways
        return cq.Compound.makeCompound([s.translate(cq.Vector(math.copysign(d, s.Center().x), 0, 0))
                                         for s in x.shape.Solids()])
    if direction == "radial":                       # each screen panel moves straight out
        out = []
        for s in x.shape.Solids():
            c = s.Center()
            r = math.hypot(c.x, c.y)
            out.append(s.translate(cq.Vector(c.x / r * d, c.y / r * d, 0)))
        return cq.Compound.makeCompound(out)
    if direction == "radialx":
        out = []
        for s in x.shape.Solids():
            c = s.Center()
            out.append(s.translate(cq.Vector(math.copysign(d, c.x), 0, 0)))
        return cq.Compound.makeCompound(out)
    return x.shape.translate(cq.Vector(direction[0] * d, direction[1] * d, direction[2] * d))


def hits(shape, others):
    bb = shape.BoundingBox()
    out = []
    for o in others:
        ob = o.shape.BoundingBox()
        if (bb.xmax < ob.xmin or ob.xmax < bb.xmin or bb.ymax < ob.ymin or ob.ymax < bb.ymin
                or bb.zmax < ob.zmin or ob.zmax < bb.zmin):
            continue
        v = cadlib.common_volume(shape, o.shape)
        if v > TOL:
            out.append((o.name, v))
    return out


def moment(fitted):
    """Gravity moment about the trunnion with the pump horizontal, N m (+ = motor end wants to drop)."""
    return sum(x.mass * 9.81 * (x.shape.Center().z - p.TRUNNION_Z) / 1000
               for x in fitted.values() if x.name not in FIXED)


if __name__ == "__main__":
    fitted = dict(by)
    # while the pump is tilted the frame sits at -90 degrees in the pump's own axes
    for name in FIXED:
        x = by[name]
        fitted[name] = cadlib.Part(x.name, x.shape.rotate(AXIS0, AXIS1, -90), x.material, x.group,
                                   mass_override=x.mass)
    log, problems, moments, upright_cg = [], 0, [], []
    for n, (text, joints, moving, path) in enumerate(STEPS, 1):
        if n == len(TILTED) + 1:                    # back upright
            for name in FIXED:
                if name in fitted:
                    fitted[name] = by[name]
        issues = []
        if n <= len(TILTED):
            moments.append((n, text, round(moment(fitted))))
        for j in joints:                            # tool space on each joint undone here
            fitted.pop(j, None)
            for env in model.SOCKETS[j]:
                for name, v in hits(env, fitted.values()):
                    issues.append(f"tool space, {j}: {name} ({v:,.0f} mm3)")
        movers = [fitted.pop(m) for m in moving if m in fitted]
        if n > len(TILTED):                        # balance when upright, after this step
            r = [x for x in fitted.values() if x.name not in FIXED]
            if r:
                zg = sum(x.mass * x.shape.Center().z for x in r) / sum(x.mass for x in r)
                upright_cg.append((n, text, round(zg - p.TRUNNION_Z)))
        found = {}
        shapes = {m.name: m for m in movers}
        for direction, travel in (path or []):
            d = 6.0
            last = 0.0
            while last < travel:
                last = min(d, travel)
                for m in shapes.values():
                    for name, v in hits(moved(m, direction, last), fitted.values()):
                        found.setdefault((m.name, name), (last, v))
                d += 6.0 if d < 90 else 24.0
            shapes = {k: cadlib.Part(k, moved(m, direction, travel), m.material, m.group, mass_override=m.mass)
                      for k, m in shapes.items()}
        issues += [f"{a} hits {b} after {d:.0f} mm ({v:,.0f} mm3)" for (a, b), (d, v) in found.items()]
        uniq = sorted(set(issues))
        problems += bool(uniq)
        log.append({"step": n, "text": text, "tilted": n <= len(TILTED), "issues": uniq})
        print(f"{n:2d}. {text}: {'OK' if not uniq else ''}")
        for i in uniq[:12]:
            print("      ", i)
    print("steps with issues:", problems, "| parts left:", sorted(fitted))

    # ---- tilt movement and centre of gravity
    rot = [x for x in parts if x.name not in FIXED]
    tilt_hits = {}
    for ang in range(5, 91, 5):
        for x in rot:
            s = x.shape.rotate(AXIS0, AXIS1, ang)
            for name, v in hits(s, [by[f] for f in FIXED if f != "Tilt lock pins"]):
                tilt_hits.setdefault((x.name, name), ang)
    m = sum(x.mass for x in rot)
    cz = sum(x.mass * x.shape.Center().z for x in rot) / m
    result = {"rotating_mass_kg": round(m), "cg_above_trunnion_mm": round(cz - p.TRUNNION_Z),
              "moment_horizontal_complete_Nm": round(m * 9.81 * (cz - p.TRUNNION_Z) / 1000),
              "moment_while_stripping_Nm": moments, "cg_above_trunnion_upright_mm": upright_cg,
              "tilt_clashes": [f"{a} / {b} at {v} deg" for (a, b), v in tilt_hits.items()], "steps": log}
    (ROOT / "cad" / "strip.json").write_text(json.dumps(result, indent=1))
    print({k: v for k, v in result.items() if k != "steps"})
