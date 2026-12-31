"""Write STEP files: whole assembly (named parts) plus one file per wear part."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))

import cadquery as cq  # noqa: E402

import model  # noqa: E402
import params as p  # noqa: E402

OUT = ROOT / "step"
(OUT / "wear_parts").mkdir(parents=True, exist_ok=True)
parts = model.build()
by = {x.name: x for x in parts}

asm = cq.Assembly(name="sump_pump_concept_A")
for x in parts:
    asm.add(cq.Workplane(obj=x.shape), name=x.name, color=cq.Color(*x.rgb))
asm.export(str(OUT / "assembly.step"))


def slug(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


# each wear part as it is handled on site (bonded pieces together)
WEAR = {
    "impeller_stage_1": ["Impeller stage 1"], "impeller_stage_2": ["Impeller stage 2"],
    "front_wear_disc_1": ["Front wear disc 1 (rubber)", "Front wear disc 1 core"],
    "front_wear_disc_2": ["Front wear disc 2 (rubber)", "Front wear disc 2 core"],
    "back_wear_disc_both_stages": ["Back wear disc 1 (rubber)", "Back wear disc 1 core"],
    "ring_liner_both_stages": ["Ring liner 1 (rubber)", "Ring liner 1 band"],
    "outlet_insert_both_stages": ["Throat insert 1"], "interstage_sleeve": ["Interstage sleeve"],
    "interstage_bush": ["Interstage bush", "Bush rubber mount"], "jet_nozzle": ["Stir jet nozzle"],
}
for name, members in WEAR.items():
    shapes = [by[m].shape for m in members]
    cq.exporters.export(cq.Compound.makeCompound(shapes), str(OUT / "wear_parts" / f"{name}.step"))
print("exported", len(parts), "parts;", len(WEAR), "wear part files")
