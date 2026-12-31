"""Concept scoring and running-cost model.  Writes 03_concepts.md.

Every input below is an ESTIMATE unless the text says otherwise. Change them and
rerun: the point is to see what the decision depends on.
"""
from pathlib import Path
import itertools
import random

ROOT = Path(__file__).resolve().parent.parent

P_HYD = 14.1            # kW useful, 20 % slurry (from calculations)
HOURS = 6000            # running hours per year, ASSUMED
POWER = {"diesel generator (fuel only)": 0.42, "gas / grid": 0.15}   # A$/kWh
LIFE_YEARS, RATE = 7, 0.08
CRF = RATE * (1 + RATE) ** LIFE_YEARS / ((1 + RATE) ** LIFE_YEARS - 1)
LABOUR = 150.0          # A$ per fitter hour, ASSUMED (no sourced rate found)

CRIT = ["Wear life", "Cost per hour", "Efficiency", "Solids and dry running",
        "Ease of repair", "Build cost", "Novelty"]
WEIGHT = [20, 20, 10, 20, 15, 10, 5]

# name: (overall efficiency wire-to-water, wear parts A$ per 1000 h, fitter h per 1000 h,
#        capital A$, scores 1-5 in CRIT order with None for cost/hour and efficiency)
C = {
    "A  Two-stage sealless cantilever": dict(
        eta=0.42, wear=4500, lab=8, cap=140e3, s=[3, None, None, 4, 3, 3, 2]),
    "B  Twin tube-diaphragm, hydraulic drive": dict(
        eta=0.62, wear=2500, lab=8, cap=280e3, s=[4, None, None, 4, 3, 1, 2]),
    "C  Jet pump fed by surface water pump": dict(
        eta=0.20, wear=1200, lab=3, cap=90e3, s=[4, None, None, 4, 5, 4, 1]),
    "D  Compressed-air chamber pump": dict(
        eta=0.18, wear=1500, lab=5, cap=110e3, s=[4, None, None, 5, 4, 3, 1]),
    "E  Clean-water pump plus slurry lock chambers": dict(
        eta=0.50, wear=4000, lab=12, cap=320e3, s=[3, None, None, 2, 2, 1, 2]),
}
BENCH = dict(eta=0.39, wear=5000, lab=6, cap=70e3)   # catalogue submersible slurry pump


def cost(c, price):
    energy = P_HYD / c["eta"] * price
    wear = c["wear"] / 1000
    labour = c["lab"] * LABOUR / 1000
    capital = c["cap"] * CRF / HOURS
    return energy, wear, labour, capital, energy + wear + labour + capital


def score_from_cost(x, lo):
    return max(1.0, min(5.0, 5 - (x / lo - 1) * 5))


def scores(price):
    totals = {n: cost(c, price)[4] for n, c in C.items()}
    lo = min(totals.values())
    out = {}
    for n, c in C.items():
        s = list(c["s"])
        s[1] = round(score_from_cost(totals[n], lo), 1)
        s[2] = round(1 + 4 * (c["eta"] - 0.15) / (0.65 - 0.15), 1)
        out[n] = s
    return out


def total(s, w):
    return sum(a * b for a, b in zip(s, w)) / sum(w)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] +
                     ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]) + "\n"


md = []
md.append("""# Concepts, scoring and choice

## Can one pump do bore water, dirty water and slurry?

No, not honestly. A 20 L/s bore pump has to fit inside roughly 150 to 200 mm of casing, so it gets its 60 m
from many small stages with narrow passages at about 2900 rpm, and the makers limit sand to 50-150 parts per
million. A pump for 10 mm rock needs wide passages, thick wear parts and low speed, and will not go down that
hole. **Buy a proper bore pump for bore water** (for 20 L/s at 60 m, Grundfos' minimum borehole is 155 mm for
the SP 60-11 and 188 mm for the SP 77-5; source in the research report). Design for the other job: a sump or
pontoon pump for dirty and abrasive water that also copes with clean water.

A "common platform with swappable wet ends" was also rejected: the only parts a bore pump and a slurry pump
could share are the control gear.

## Five different ways of doing it

**A. Two-stage sealless cantilever (rotodynamic).** Vertical shaft, both bearings above the water, two
low-tip-speed impellers back to back on the overhung end. No seal, no gland water.

**B. Twin tube-diaphragm (positive displacement).** Two elastomer tubes squeezed in turn by water moved by a
hydraulic cylinder; slurry only touches tubes and check or pinch valves. Sits on a skid and can suck.

**C. Jet pump.** A clean-water multistage pump on the surface drives an ejector in the sump. No moving parts in
the slurry.

**D. Compressed-air chamber pump.** A chamber fills by gravity and air pushes it out. Only the valves move.

**E. Solids bypass.** An efficient clean-water pump does the work; slurry is pushed out of lock chambers so it
never passes through an impeller.
""")

for label, price in POWER.items():
    md.append(f"## Running cost, power from {label} at A${price}/kWh\n")
    rows = []
    for n, c in list(C.items()) + [("Benchmark: catalogue submersible slurry pump", BENCH)]:
        e, w_, l, k, t = cost(c, price)
        rows.append([n, f"{c['eta']:.2f}", f"{e:.1f}", f"{w_:.1f}", f"{l:.1f}", f"{k:.1f}", f"**{t:.1f}**"])
    md.append(table(["Concept", "Efficiency", "Energy", "Wear parts", "Fitter", "Capital", "A$ per run hour"], rows))
md.append(f"""All inputs are ESTIMATES: {HOURS} h a year, capital over {LIFE_YEARS} years at {RATE*100:.0f} %,
fitter at A${LABOUR:.0f}/h. Efficiency is wire-to-water on slurry. No capital price for any pump in this class
was found, so the capital column is the weakest one. The benchmark row assumes it can make the head, which the
closest one found (Goodwin 100 HNZB) does not quite do at 20 L/s.
""")

sc = scores(POWER["diesel generator (fuel only)"])
md.append("## Scoring (1 poor, 5 good; diesel power)\n")
rows = [[n] + s + [f"**{total(s, WEIGHT):.2f}**"] for n, s in sc.items()]
md.append(table(["Concept"] + [f"{c} ({w})" for c, w in zip(CRIT, WEIGHT)] + ["Weighted"], rows))
md.append("""Why the scores: **Wear** - A has tip speeds of 26 m/s in the slurry; B, C, D have slow flow except
at valves or the throat. **Solids and dry running** - E's chambers and high-pressure slurry valves block and
leak; A, B, C tolerate it; D is the least bothered. **Ease of repair** - C is a lump of pipe; A has a stack of
rings and discs; B adds hydraulics and controls; E has the most valves. **Novelty** - all five are known
principles.
""")

# sensitivity
random.seed(1)
wins = {n: 0 for n in C}
N = 4000
for _ in range(N):
    w = [wt * random.uniform(0.5, 1.5) for wt in WEIGHT]
    price = random.uniform(0.06, 0.46)
    s = scores(price)
    best = max(C, key=lambda n: total([min(5, max(1, x + random.uniform(-0.7, 0.7))) for x in s[n]], w))
    wins[best] += 1
md.append("## How fragile is the result?\n")
md.append(f"{N} trials with each weight varied +/-50 %, each score +/-0.7 and power price from A$0.06 to 0.46:\n")
md.append(table(["Concept", "Times it came first"], [[n, f"{100*v/N:.0f} %"] for n, v in wins.items()]))

# break-even for B against A
a, b = C["A  Two-stage sealless cantilever"], C["B  Twin tube-diaphragm, hydraulic drive"]
lo, hi = 0.0, 3.0
for _ in range(60):
    mid = (lo + hi) / 2
    if cost(a, mid)[4] > cost(b, mid)[4]:
        hi = mid
    else:
        lo = mid
md.append(f"Positive displacement (B) becomes cheaper per hour than A above about **A${hi:.2f}/kWh**.\n")

t_now = {n: total(x, WEIGHT) for n, x in sc.items()}
# what modelling showed afterwards: intake about 0.7 m above the floor, settled solids depend on a jet
revised = list(sc["A  Two-stage sealless cantilever"]); revised[3] = 3
t_rev = total(revised, WEIGHT)

md.append(f"""## Attacking the favourite

The scoring does not put A first.

**B scored highest: {t_now['B  Twin tube-diaphragm, hydraulic drive']:.2f}, against A {t_now['A  Two-stage sealless cantilever']:.2f} and C {t_now['C  Jet pump fed by surface water pump']:.2f}.** In the sensitivity trials A came first only
{100*wins['A  Two-stage sealless cantilever']/N:.0f} % of the time.

**Against B:** it is not new (US3192860, filed 1963, claims twin chambers with a shuttled drive liquid; Weir
patented a tube-type mine dewatering pump, US7707925, shown as lapsed; GEHO, ABEL and FELUWA sell
piston-diaphragm slurry pumps). One centrifugal maker's manual puts the particle limit of piston-diaphragm
poppet valves at about 6 mm, so 10 mm needs different valves, which is the unproven part. Pulsing flow, a
hydraulic power unit and sequencing controls are a lot to maintain. If you want positive displacement, buy an
established make.

**Against C and D:** two to three times the fuel. At 14 kW of useful work that is tens of thousands of dollars
a year on diesel.

**Against A:**
- Lower efficiency than a clean-water pump, about the same as a catalogue slurry submersible.
- Two sets of wear parts plus an interstage bush.
- Long overhung shaft: it must be stiff, and one load case would rub a rigid bush.
- Cannot be submerged; leaves about 0.9 m of water in the sump.
- Its intake ends up about 0.7 m above the floor, with no agitator, so settled sand depends on a stirring jet.
  Allowing for that (solids score 3 instead of 4) A drops to **{t_rev:.2f}**, third behind B and C.
- Vertical cantilever pumps and back-to-back slurry stages both already exist (Metso VS/VSHM, Sulzer VA,
  CN204163996U).

## The choice, and who made it

I didn't adjust the weights to make A win. **I went with A, the two-stage centrifugal, anyway.** The main
problems to beat are impeller and liner wear, and blockage or settled solids.

That matters. A's clearest advantages (no seal, no gland water, no submerged motor or cable) do not address
either of those. On wear, its low tip speed may help (untested). On settled solids it is probably worse than a
submersible with an agitator at its intake. With those failures, a good catalogue pump with an agitator,
or an established positive displacement pump, has real arguments in its favour.

## Does it beat a good existing pump?

**Not clearly.** On efficiency and running cost it is no better than a catalogue submersible slurry pump, and it
will cost more to build. The closest one found, the Goodwin 100 HNZB, makes about 53 m at 20 L/s on water
(read by eye from its curve) against the 68 m on water (60 m on slurry) this duty asks for, so it does not quite
do the job. If the real head is 45 m or less, **buy the Goodwin or similar**.

## What is borrowed and what might be new

| Feature | Status |
|---|---|
| Vertical cantilever, no submerged bearing or seal | Standard sump pump (Warman SP, Metso VS, Sulzer VA) |
| Two impellers back to back in series on an overhung shaft | Known (CN204163996U shows back-to-back slurry stages) |
| Rubber liners with hard metal impellers | Standard slurry practice |
| Concentric casing | Standard for low specific speed |
| Rubber-faced wear discs on steel cores | Standard slurry practice |
| Externally jacked liners | Old; check against Weir US8790077 and US9759224 before selling in those markets |
| Stirring jet off the discharge | Old and common |
| Tilting the pump on trunnions to work on the wet end | Common engineering idea; not searched |
| Outlet insert drawn out from outside without opening the casing | Not seen in the first-look search. Possibly new. Not proven novel |
| Stage 1 inlet placed at the shaft entry so that no seal is needed for either stage | Possibly new in this combination. Easy to argue it is obvious |

Do not expect a strong patent. Before spending money on one, have a patent attorney search the last two rows.
""")
(ROOT / "03_concepts.md").write_text("\n".join(md))
for n, s in sc.items():
    print(f"{total(s, WEIGHT):.2f}  {n}  {s}")
print(wins, round(hi, 2))
for label, price in POWER.items():
    for n, c in list(C.items()) + [("bench", BENCH)]:
        print(label[:6], n[:20], round(cost(c, price)[4], 1))
