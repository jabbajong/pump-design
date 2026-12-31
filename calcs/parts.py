"""Parts list with estimated costs.  Writes 05_parts_list.md and 05_parts_list.csv.

Names, materials, item numbers come from the CAD model and masses from cad/masses.json.
Prices are ESTIMATES unless a row says otherwise.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))
import model  # noqa: E402

SHOP = 160.0          # A$ per shop hour, ESTIMATE

# material: (A$ per kg of stock, ESTIMATE)
RATE = {"Duplex 2205": 22.0, "S355 steel, painted": 4.0, "S355 steel, galvanised": 5.0,
        "4140 steel": 8.0, "White iron 28Cr (A49 type)": 28.0}

# fabricated or cast parts: name stem -> (stock kg / finished kg, shop hours each, how made)
MADE = {
    "Shaft": (2.0, 40, "machined from hollow bar, spigots welded or solid ends (decide at detail design)"),
    "Key stage": (2.0, 1, "key steel"),
    "Impeller stage": (1.0, 10, "cast, hard machined bore and back face; duplex hub insert cast in"),
    "Interstage sleeve": (2.0, 5, "turned and ground; hard coating optional"),
    "Impeller retainer plate": (1.8, 2, "turned"),
    "Top cover": (1.8, 18, "profile cut plate, machined"),
    "Bottom cover": (1.8, 18, "profile cut plate, machined"),
    "Diaphragm": (1.8, 22, "plate, machined both faces"),
    "Casing ring": (1.8, 12, "rolled and welded or ring forging, machined"),
    "Throat insert": (1.0, 4, "cast, ground on joint faces"),
    "Outlet diffuser": (1.6, 10, "fabricated"),
    "Crossover upper spool": (1.3, 16, "pipe spool, welded and pickled in the shop, rubber lined"),
    "Crossover lower spool": (1.3, 28, "pipe spool with clean-out branch, rubber lined"),
    "Riser spool": (1.2, 12, "pipe spool, rubber lined"),
    "Clean-out blind flange": (1.4, 2, "plate"),
    "Stir jet pipe": (1.2, 4, "small bore spool"),
    "Intake column": (1.3, 24, "pipe with windows, flanged"),
    "Intake screens": (1.3, 6, "punched plate"),
    "Lower bearing cover": (1.8, 8, "machined"),
    "Bearing housing": (1.4, 45, "fabricated, stress relieved, then line bored"),
    "Bearing spacer": (1.6, 3, "turned"),
    "Upper bearing cover": (1.6, 10, "machined"),
    "Motor stool": (1.3, 14, "fabricated, faces machined after welding"),
    "Coupling guards": (1.5, 3, "sheet"),
    "Deck frame": (1.15, 24, "welded channel with posts and lugs, galvanised"),
    "Trunnion posts": (1.3, 8, "profile cut; welded to the deck frame"),
    "Trunnion keepers": (1.5, 3, "machined"),
    "Tilt lock plates": (1.4, 5, "profile cut; welded to trunnions"),
    "Tilt lock pins": (1.5, 1, "turned"),
    "Riser stay": (1.3, 1.5, "flat bar"),
}

# bought or specially moulded items: name stem -> (A$ each, basis)
BOUGHT = {
    "Front wear disc": (650, "rubber moulded onto the core (core priced separately)"),
    "Back wear disc": (600, "rubber moulded onto the core (core priced separately)"),
    "Ring liner": (500, "rubber moulded in the band (band priced separately)"),
    "Interstage bush": (1200, "silicon carbide, made to drawing"),
    "Bush rubber mount": (250, "moulded EPDM"),
    "O-ring": (60, "5.33 mm section, about 470-500 mm ID, jointed or moulded"),
    "Stir jet nozzle": (600, "tungsten carbide, 16 mm bore"),
    "Stir jet pinch valve": (2500, "DN40 pinch valve with actuator for timed use"),
    "Lower V-ring": (60, "standard V-ring"),
    "Lower bearing 23030": (900, "SKF 23030 CC/W33"),
    "Upper bearing 22230": (1700, "SKF 22230 CC/W33"),
    "Locknut KM30": (90, "KM30 nut with MB30 lock washer"),
    "Coupling hub, pump": (250, "tyre or jaw coupling sized for 45 kW"),
    "Coupling element": (200, "as above"),
    "Coupling hub, motor": (250, "as above"),
    "Motor 45 kW": (8500, "IE3 4-pole, vertical mount, thrust not required. Based on a sourced 37 kW range of A$4,855-8,000"),
    "Casing studs": (450, "set of 10, M20 2507"),
    "Casing nuts": (200, "set, M20 2205"),
    "Retainer bolts": (60, "set"),
    "Jacking screws": (140, "set of 4 M20 studs with welded heads, sealing locknuts"),
    "Back disc 2 screws": (40, "set of 4 M10 countersunk, fitted with sealant"),
    "Back disc 1 dowels": (30, "pair"),
    "Bush circlip": (60, "laser cut, duplex"),
    "Liner screws": (30, "set of 3 M8 button head with sealed washers"),
    "Insert gaskets 1": (40, "cut from 1.5 mm EPDM sheet"),
    "Insert gaskets 2": (40, "cut from 1.5 mm EPDM sheet"),
    "Draw screws": (60, "set of 4 M12 studs, sealing nuts, spacers (stage 1) and sealed washers"),
    "Disc pins": (30, "set"),
    "Outlet screws": (50, "set, M12"),
    "Flange bolts": (80, "set, M16"),
    "Suction flange screws": (60, "set, M16"),
    "Clean-out bolts": (80, "set, M16"),
    "Column to cover screws": (90, "set, M16"),
    "Housing to column bolts": (130, "set, M16"),
    "Lower cover screws": (40, "set, M12"),
    "Upper cover screws": (60, "set, M12 cap"),
    "Stool screws": (30, "set, M12"),
    "Keeper screws": (30, "set, M16"),
    "Motor bolts": (30, "set, M16"),
}

# needed to make it work but not in the CAD model
EXTRA = [
    ("Variable speed drive, 45 kW, IP55", 17500, "Based on a sourced 37 kW drive at A$14,452 ex GST"),
    ("Isolator, emergency stop, control panel, cable", 6000, "very rough; depends on the run"),
    ("Level switches, pressure gauge, bearing temperature and vibration sensors", 3500, ""),
    ("Non-return valve and drain/flush valve on the discharge", 3000, "stops the line draining solids back into the pump"),
    ("Pipe flange gaskets, grooved coupling for the jet, grease, anti-seize, spare O-ring set", 900, "gaskets and jet coupling are not modelled"),
    ("Strip stand for the motor end, and two lifting slings", 1800, "needed before the first strip-down"),
]
PATTERNS = [
    ("Impeller patterns (two, mirrored hands differ)", 14000),
    ("Throat insert pattern", 2000),
    ("Rubber moulds (front disc, back disc, ring liner, bush mount)", 12000),
]


def stem(table, name):
    hits = [k for k in table if name.startswith(k)]
    return max(hits, key=len) if hits else None


def main():
    masses = json.loads((ROOT / "cad" / "masses.json").read_text())["parts"]
    rows = []
    for part in model.build():
        n, mat, kg = part.name, part.material, masses.get(part.name, 0.0)
        core = n.endswith((" core", " band"))
        if core:
            price, how = 2.0 * kg * RATE["Duplex 2205"] + 3 * SHOP, "steel carrier: cut and turned"
            label = "ESTIMATE"
        elif stem(BOUGHT, n):
            price, how = BOUGHT[stem(BOUGHT, n)]
            label = "ESTIMATE"
        elif stem(MADE, n):
            factor, hours, how = MADE[stem(MADE, n)]
            price = factor * kg * RATE[mat] + hours * SHOP
            label = "ESTIMATE"
        else:
            raise SystemExit(f"no price rule for {n}")
        lift = ""
        if kg > 20:
            lift = next((v for k, v in LIFT.items() if n.startswith(k)), "NONE - fix before building")
        item = part.number if part.number else ""
        rows.append([item, n, 1, mat, f"{kg:.1f}", how, round(price, -1), label, lift])
    rows.sort(key=lambda r: (r[0] == "", r[0] if r[0] != "" else 0, r[1]))

    head = ["Item", "Part", "Qty", "Material", "kg", "How made / what to buy", "A$ each", "Label", "Lifting (over 20 kg)"]
    with open(ROOT / "05_parts_list.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(head)
        wr.writerows(rows)

    made = sum(r[6] for r in rows)
    extra = sum(e[1] for e in EXTRA)
    patt = sum(e[1] for e in PATTERNS)
    wear = sum(r[6] for r in rows if re.match(
        r"(Impeller stage|Front wear|Back wear|Ring liner|Throat insert|Interstage|Bush rubber|O-ring)", r[1]))
    total_kg = sum(float(r[4]) for r in rows)

    md = ["# Parts list, materials and estimated cost", "",
          "All prices are **ESTIMATES** in A$ ex GST unless the note says a price was sourced. No supplier has "
          "quoted anything. Treat totals as -30 % / +60 %. Masses are calculated from the CAD solids, except the "
          "motor and bought items.", "",
          f"Estimating basis: shop time A${SHOP:.0f}/h; stock A$/kg: " +
          ", ".join(f"{k} {v:.0f}" for k, v in RATE.items()) + ".", "",
          "## Totals", "",
          "| | A$ |", "|---|---|",
          f"| Pump, motor and frame as modelled ({total_kg:,.0f} kg) | {made:,.0f} |",
          f"| Drive, controls and site items not modelled | {extra:,.0f} |",
          f"| One-off patterns and moulds | {patt:,.0f} |",
          f"| **First unit** | **{made + extra + patt:,.0f}** |",
          f"| of which one full set of wear parts | {wear:,.0f} |", "",
          "Not included: engineering design and sign-off, FEA, testing, freight, installation, discharge pipeline, "
          "pontoon or sump works.", "",
          "## Parts in the CAD model", "",
          "Item numbers match the balloons on `renders/06_exploded.png`.", "",
          "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    md += ["| " + " | ".join(f"{c:,.0f}" if i == 6 else str(c) for i, c in enumerate(r)) + " |" for r in rows]
    md += ["", "## Not in the CAD model", "", "| Item | A$ | Note |", "|---|---|---|"]
    md += [f"| {a} | {b:,.0f} | {c} |" for a, b, c in EXTRA]
    md += ["", "## One-off tooling", "", "| Item | A$ |", "|---|---|"]
    md += [f"| {a} | {b:,.0f} |" for a, b in PATTERNS]
    md += ["", "## Things to settle before ordering", "",
           "- **Duplex and super duplex fasteners** are specialist stock. Confirm supply in Australia before "
           "committing; this was not checked. Standard 316 is not a safe swap in warm brine.",
           "- **Galling.** Stainless nuts on stainless studs seize. Use a nickel anti-seize on every thread, or "
           "specify an anti-galling nut grade.",
           "- **Galvanic.** The bearing housing, stool and deck are carbon steel bolted to duplex. Fit isolating "
           "sleeves and washers, or paint both sides of each joint.",
           "- **The deck frame sits in the water** at every permitted level. Galvanising alone will not last in hot, "
           "salty, acidic water: price a heavy coating or a stainless frame once the water has been sampled, and inspect "
           "the lifting lug welds before every lift.",
           "- **Casing rings** sit inside register lips on their plates. Fits and tolerances are not yet set.",
           "- **Pipe spools** are drawn as 11 mm wall. The intent is DN100 Sch 10S duplex with 8 mm rubber lining; "
           "confirm the lined bore gives 90 mm.",
           "- **Bearing seals:** the CAD shows the V-ring; the labyrinth and flinger detail still needs drawing."]
    (ROOT / "05_parts_list.md").write_text("\n".join(md) + "\n")
    print(f"made {made:,.0f}  extra {extra:,.0f}  tooling {patt:,.0f}  total {made+extra+patt:,.0f}  wear set {wear:,.0f}")
    print("over 20 kg:", [(r[1], r[4], r[8]) for r in rows if float(r[4]) > 20])


LIFT = {
    "Motor 45 kW": "eye bolt on the motor",
    "Bearing housing": "2 side lugs",
    "Shaft": "M20 thread in the top end",
    "Deck frame": "4 lugs on the long channels, rated for the whole unit",
    "Trunnion posts": "welded to the deck frame; lifts with it",
    "Intake column": "sling through the windows",
    "Bottom cover": "2 x M12 eyes in the rim",
    "Top cover": "2 x M12 eyes in the rim",
    "Diaphragm": "2 x M12 eyes in the rim",
    "Riser spool": "soft sling",
    "Motor stool": "sling through the windows",
    "Crossover lower spool": "soft sling",
    "Upper bearing cover": "M10 lifting holes",
}

main()
