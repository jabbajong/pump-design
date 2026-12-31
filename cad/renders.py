"""Render the model to renders/*.png."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))

import cadquery as cq  # noqa: E402

import cadlib  # noqa: E402
import model  # noqa: E402
import params as p  # noqa: E402

OUT = ROOT / "renders"
parts = model.build()
by = {x.name: x for x in parts}
which = sys.argv[1:] or ["all"]


def want(n):
    return "all" in which or n in which


if want("iso"):
    cadlib.render(parts, OUT / "01_assembly_iso.png", view=(1.0, -0.8, 0.45), size=(1600, 1900))
    cadlib.render(parts, OUT / "02_assembly_rear.png", view=(-1.0, 0.7, 0.35), size=(1600, 1900))
if want("section"):
    # remove the half on the -y side, looking along +y
    cut = cq.Solid.makeBox(4000, 3000, 5000, cq.Vector(-2000, -3000, -2000))
    keep = [x for x in parts if x.name not in ("Riser spool", "Stir jet pipe", "Stir jet nozzle", "Stir jet pinch valve")]
    cadlib.render(keep, OUT / "03_section.png", view=(0, -1, 0), size=(1800, 2400), cut=cut)
    wet = [x for x in parts if x.shape.BoundingBox().zmin < -880 and x.shape.BoundingBox().zmax < -100]
    wet += [by["Shaft"], by["Casing studs"], by["Casing nuts"]]
    clip = cq.Solid.makeBox(900, 500, 560, cq.Vector(-450, 0, -1300))
    cropped = []
    for x in wet:
        s = x.shape.intersect(clip)
        if s.Solids():
            cropped.append(cadlib.Part(x.name, s, x.material, x.group, colour=x.colour))
    cadlib.render(cropped, OUT / "04_wet_end_section.png", view=(0, -1, 0), size=(2200, 1400))
if want("plan"):
    # horizontal cut through stage 1, looking down
    z = p.Z_C1
    stage = [x for x in parts if x.name in ("Impeller stage 1", "Ring liner 1 (rubber)", "Ring liner 1 band",
                                            "Casing ring 1", "Throat insert 1", "Casing studs", "Shaft",
                                            "Key stage 1", "Outlet diffuser 1")]
    cut = cq.Solid.makeBox(3000, 3000, 2000, cq.Vector(-1500, -1500, z))
    cadlib.render(stage, OUT / "05_stage1_plan_section.png", view=(0, 0, 1), up=(0, 1, 0), size=(1600, 1600), cut=cut)
if want("exploded"):
    cadlib.render(parts, OUT / "06_exploded.png", view=(0.55, -1.0, 0.28), size=(2400, 2400), explode=1.0, zoom=1.15,
                  labels=True)
if want("wear"):
    names = ["Impeller stage 1", "Impeller stage 2", "Front wear disc 1 (rubber)", "Ring liner 1 (rubber)",
             "Back wear disc 1 (rubber)", "Throat insert 1", "Interstage sleeve", "Interstage bush"]
    spots = [(-600, 0, 350), (-150, 0, 350), (330, 0, 350), (-600, 0, -200), (-60, 0, -200), (420, 0, -200),
             (-600, 0, -600), (-330, 0, -600)]
    laid = []
    for n, at in zip(names, spots):
        x = by[n]
        c = x.shape.BoundingBox().center
        s = x.shape.translate(cq.Vector(at[0] - c.x, at[1] - c.y, at[2] - c.z))
        laid.append(cadlib.Part(x.name, s, x.material, x.group, colour=x.colour, number=x.number))
    cadlib.render(laid, OUT / "07_wear_parts.png", view=(0.25, -0.75, 0.62), size=(2200, 1600), labels=True)
if want("impeller"):
    a = by["Impeller stage 1"]
    s = a.shape.translate(cq.Vector(0, 0, -p.Z_C1))
    cut = cq.Solid.makeBox(500, 500, 60, cq.Vector(-250, -250, p.B2 - 8))
    cadlib.render([cadlib.Part("i", s, a.material, colour=a.colour)], OUT / "08_impeller.png",
                  view=(0.3, -0.5, 0.8), size=(1400, 1100))
    cadlib.render([cadlib.Part("i", s.cut(cq.Solid.makeBox(500, 500, 100, cq.Vector(-250, -250, 9.5))), a.material,
                               colour=a.colour)], OUT / "09_impeller_vanes.png", view=(0, 0, 1), up=(0, 1, 0),
                  size=(1200, 1200))
print("rendered")
