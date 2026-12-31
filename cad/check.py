"""Build the model, check every solid, list interferences and export masses."""
import json
import pickle
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))

import cadlib  # noqa: E402
import model  # noqa: E402

t = time.time()
parts = model.build()
print(f"built {len(parts)} parts in {time.time()-t:.0f} s")
bad = [x.name for x in parts if not cadlib.is_valid(x.shape)]
print("invalid shapes:", bad or "none")
for x in parts:
    n = len(x.shape.Solids())
    if n != 1:
        print(f"  note: {x.name}: {n} solids")
t = time.time()
clashes, tested = cadlib.clash_check(parts)
print(f"clash check: {tested} overlapping boxes tested in {time.time()-t:.0f} s")
for a, b, v in sorted(clashes, key=lambda c: -c[2]):
    print(f"  CLASH {a}  x  {b}: {v:,.0f} mm3")
print("clashes:", len(clashes))
masses = {x.name: round(x.mass, 1) for x in parts}
(ROOT / "cad" / "masses.json").write_text(json.dumps({"parts": masses, "total": round(sum(masses.values()), 1)}, indent=1))
print("total mass", round(sum(masses.values())))


# ---------------------------------------------------------------- functional checks
# A clash check only shows that parts do not overlap. These test that they also work.
import cadquery as cq  # noqa: E402
import params as p  # noqa: E402
from OCP.BRepExtrema import BRepExtrema_DistShapeShape  # noqa: E402

by = {x.name: x for x in parts}
failures = []


def report(ok, text):
    print(("  ok    " if ok else "  FAIL  ") + text)
    if not ok:
        failures.append(text)


# 1. every screw has something to screw into (or a nut)
def thread_length(x, y, z0, z1, d, direction="z"):
    """Length of the span z0..z1 around a screw of diameter d that has solid metal at thread radius."""
    tube = cq.Solid.makeCylinder(d / 2 + 0.3, z1 - z0, cq.Vector(x, y, z0) if direction == "z" else cq.Vector(x, z0, y),
                                 cq.Vector(0, 0, 1) if direction == "z" else cq.Vector(0, 1, 0))
    core = cq.Solid.makeCylinder(d / 2 + 0.05, z1 - z0, cq.Vector(x, y, z0) if direction == "z" else cq.Vector(x, z0, y),
                                 cq.Vector(0, 0, 1) if direction == "z" else cq.Vector(0, 1, 0))
    tube = tube.cut(core)
    best = 0.0
    for x_ in parts:
        if x_.group == "fastener" or not cadlib.bbox_overlap(tube.BoundingBox(), x_.shape.BoundingBox()):
            continue
        best = max(best, cadlib.common_volume(tube, x_.shape) / tube.Volume() * (z1 - z0))
    return best


print("thread engagement (at least 0.72 d at the bottom of the screw; screw positions typed here, not read from solids)")
engage = []                              # name, x, y, z0, z1, d, axis
for a in range(22, 382, 45):
    x, y = model.polar(155, a)
    engage.append(("Upper cover screws", x, y, 520, 545, 12, "z"))
    x, y = model.polar(135, a)
    engage.append(("Lower cover screws", x, y, -90, -72, 12, "z"))
for a in range(0, 360, 90):
    x, y = model.polar(150, a)
    engage.append(("Stool screws", x, y, 520, 545, 12, "z"))
for a in range(15, 375, 30):
    x, y = model.polar(242.5, a)
    engage.append(("Column to cover screws", x, y, p.Z_COVER1_TOP - 20, p.Z_COVER1_TOP, 16, "z"))
for a in model.EIGHT:
    x, y = model.polar(89, a)
    engage.append(("Suction flange screws", x, y, p.Z_COVER2_BOT, p.Z_COVER2_BOT + 18, 16, "z"))
for a in (45, 135, 225, 315):
    x, y = model.polar(25, a)
    engage.append(("Retainer bolts", x, y, p.Z_SHAFT_END + 1, p.Z_SHAFT_END + 24, 12, "z"))
for a in model.JACK_ANG:
    x, y = model.polar(model.JACK_PCD / 2, a)
    engage.append(("Jacking screws disc 1", x, y, p.Z_COVER1_BOT, p.Z_COVER1_TOP, 20, "z"))
    engage.append(("Jacking screws disc 2", x, y, p.Z_COVER2_BOT, p.Z_DISC2_BOT, 20, "z"))
for a in model.DRAW_ANG:
    x, y = model.polar(model.JACK_PCD / 2, a)
    engage.append(("Draw screws disc 1", x, y, p.Z_COVER1_BOT - 9, p.Z_COVER1_BOT, 12, "z"))
    engage.append(("Draw screws disc 2", x, y, p.Z_DISC2_BOT, p.Z_DISC2_BOT + 9, 12, "z"))
for a in model.BACK2_ANG:
    x, y = model.polar(200, a)
    engage.append(("Back disc 2 screws", x, y, p.Z_DIAPH_BOT - 9, p.Z_DIAPH_BOT, 10, "z"))
for a in p.STUD_ANGLES:
    x, y = model.polar(p.STUD_PCD / 2, a)
    engage.append(("Casing studs", x, y, p.Z_COVER1_BOT, p.Z_COVER1_TOP, 20, "z"))
for stage in (1, 2):
    s = 1 if stage == 1 else -1
    zc = p.Z_C1 if stage == 1 else p.Z_C2
    for bx, dz in model.INSERT_BOLTS:
        y0, y1 = sorted((s * (model.BOSS_Y - 16), s * model.BOSS_Y))
        engage.append((f"Outlet screws {stage}", s * bx, zc + dz, y0, y1, 12, "y"))
worst = {}
for name, x, y, z0, z1, d, axis in engage:
    got = thread_length(x, y, z0, z1, d, axis)
    worst[name] = min(got / d, worst.get(name, 99))
for name, r in worst.items():
    report(r >= 0.72, f"{name}: {r:.2f} d of thread")


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def group(*names):
    return cq.Compound.makeCompound([by[n].shape for n in names])


# 2. a 10 mm stone can get into each stage
print("inlet passages (need 10 mm plus 2 mm margin)")
need = p.D_MAX + 2
report(dist(group("Retainer bolts", "Impeller retainer plate"),
            group("Front wear disc 2 (rubber)", "Front wear disc 2 core", "Bottom cover", "Crossover lower spool")) >= need,
       "stage 2: retainer to eye, %.1f mm" % dist(group("Retainer bolts", "Impeller retainer plate"),
            group("Front wear disc 2 (rubber)", "Front wear disc 2 core", "Bottom cover", "Crossover lower spool")))
for stage, eye, hub in ((1, p.EYE1_D, p.HUB1_D), (2, p.EYE2_D, p.HUB2_D)):
    inner = max(hub, p.RETAINER_D) if stage == 2 else hub
    report((eye - inner) / 2 >= need, f"stage {stage}: eye to hub or retainer annulus {(eye - inner) / 2:.0f} mm")

# 3. the front discs can actually travel
print("front disc take-up")
fixed_names = ["Ring liner 1 (rubber)", "Ring liner 1 band", "Throat insert 1", "Casing ring 1", "Top cover",
               "Disc pins 1", "Ring liner 2 (rubber)", "Ring liner 2 band", "Throat insert 2", "Casing ring 2",
               "Bottom cover", "Disc pins 2", "Insert gaskets 1", "Insert gaskets 2"]
for n, sign in ((1, -1), (2, 1)):
    hit = 0.0
    for t in range(1, int(p.DISC_TRAVEL) + 1):
        for m in (f"Front wear disc {n} (rubber)", f"Front wear disc {n} core", f"O-ring, front disc {n}"):
            s = by[m].shape.translate(cq.Vector(0, 0, sign * t))
            for f in fixed_names:
                if cadlib.bbox_overlap(s.BoundingBox(), by[f].shape.BoundingBox()):
                    hit = max(hit, cadlib.common_volume(s, by[f].shape) - cadlib.common_volume(by[m].shape, by[f].shape))
    report(hit < 50, f"disc {n} moves {p.DISC_TRAVEL:.0f} mm; worst new interference {hit:,.0f} mm3")

# 4. casing rings are carried when the pump lies over
for ring, plates in (("Casing ring 1", ("Top cover", "Diaphragm")), ("Casing ring 2", ("Diaphragm", "Bottom cover"))):
    for n in plates:
        held = all(cadlib.common_volume(by[ring].shape.translate(cq.Vector(0, dy, 0)), by[n].shape) > 1.0 for dy in (1, -1))
        report(held, f"{ring} is caught by the lip on the {n.lower()}, both ways")

# 5. water window
report(p.Z_WATER_MAX - p.Z_WATER_MIN >= 300,
       f"water level may range {p.Z_WATER_MIN:.0f} to {p.Z_WATER_MAX:.0f} mm ({p.Z_WATER_MAX - p.Z_WATER_MIN:.0f} mm band)")
report(by["Lower V-ring"].shape.BoundingBox().zmin - p.Z_WATER_MAX >= 150, "bearing seal clear of highest water")
report(by["Stir jet pinch valve"].shape.BoundingBox().zmin > p.Z_WATER_MAX, "jet valve above highest water")
report(dist(by["Lower V-ring"].shape, by["Lower bearing cover"].shape) < 0.05, "V-ring is at its sealing face (compression not modelled)")
print("functional failures:", len(failures))
