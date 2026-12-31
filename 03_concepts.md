# Concepts, scoring and choice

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

## Running cost, power from diesel generator (fuel only) at A$0.42/kWh

| Concept | Efficiency | Energy | Wear parts | Fitter | Capital | A$ per run hour |
|---|---|---|---|---|---|---|
| A  Two-stage sealless cantilever | 0.42 | 14.1 | 4.5 | 1.2 | 4.5 | **24.3** |
| B  Twin tube-diaphragm, hydraulic drive | 0.62 | 9.6 | 2.5 | 1.2 | 9.0 | **22.2** |
| C  Jet pump fed by surface water pump | 0.20 | 29.6 | 1.2 | 0.5 | 2.9 | **34.1** |
| D  Compressed-air chamber pump | 0.18 | 32.9 | 1.5 | 0.8 | 3.5 | **38.7** |
| E  Clean-water pump plus slurry lock chambers | 0.50 | 11.8 | 4.0 | 1.8 | 10.2 | **27.9** |
| Benchmark: catalogue submersible slurry pump | 0.39 | 15.2 | 5.0 | 0.9 | 2.2 | **23.3** |

## Running cost, power from gas / grid at A$0.15/kWh

| Concept | Efficiency | Energy | Wear parts | Fitter | Capital | A$ per run hour |
|---|---|---|---|---|---|---|
| A  Two-stage sealless cantilever | 0.42 | 5.0 | 4.5 | 1.2 | 4.5 | **15.2** |
| B  Twin tube-diaphragm, hydraulic drive | 0.62 | 3.4 | 2.5 | 1.2 | 9.0 | **16.1** |
| C  Jet pump fed by surface water pump | 0.20 | 10.6 | 1.2 | 0.5 | 2.9 | **15.1** |
| D  Compressed-air chamber pump | 0.18 | 11.7 | 1.5 | 0.8 | 3.5 | **17.5** |
| E  Clean-water pump plus slurry lock chambers | 0.50 | 4.2 | 4.0 | 1.8 | 10.2 | **20.3** |
| Benchmark: catalogue submersible slurry pump | 0.39 | 5.4 | 5.0 | 0.9 | 2.2 | **13.6** |

All inputs are ESTIMATES: 6000 h a year, capital over 7 years at 8 %,
fitter at A$150/h. Efficiency is wire-to-water on slurry. No capital price for any pump in this class
was found, so the capital column is the weakest one. The benchmark row assumes it can make the head, which the
closest one found (Goodwin 100 HNZB) does not quite do at 20 L/s.

## Scoring (1 poor, 5 good; diesel power)

| Concept | Wear life (20) | Cost per hour (20) | Efficiency (10) | Solids and dry running (20) | Ease of repair (15) | Build cost (10) | Novelty (5) | Weighted |
|---|---|---|---|---|---|---|---|---|
| A  Two-stage sealless cantilever | 3 | 4.5 | 3.2 | 4 | 3 | 3 | 2 | **3.47** |
| B  Twin tube-diaphragm, hydraulic drive | 4 | 5.0 | 4.8 | 4 | 3 | 1 | 2 | **3.73** |
| C  Jet pump fed by surface water pump | 4 | 2.3 | 1.4 | 4 | 5 | 4 | 1 | **3.40** |
| D  Compressed-air chamber pump | 4 | 1.3 | 1.2 | 5 | 4 | 3 | 1 | **3.13** |
| E  Clean-water pump plus slurry lock chambers | 3 | 3.7 | 3.8 | 2 | 2 | 1 | 2 | **2.62** |

Why the scores: **Wear** - A has tip speeds of 26 m/s in the slurry; B, C, D have slow flow except
at valves or the throat. **Solids and dry running** - E's chambers and high-pressure slurry valves block and
leak; A, B, C tolerate it; D is the least bothered. **Ease of repair** - C is a lump of pipe; A has a stack of
rings and discs; B adds hydraulics and controls; E has the most valves. **Novelty** - all five are known
principles.

## How fragile is the result?

4000 trials with each weight varied +/-50 %, each score +/-0.7 and power price from A$0.06 to 0.46:

| Concept | Times it came first |
|---|---|
| A  Two-stage sealless cantilever | 8 % |
| B  Twin tube-diaphragm, hydraulic drive | 40 % |
| C  Jet pump fed by surface water pump | 45 % |
| D  Compressed-air chamber pump | 8 % |
| E  Clean-water pump plus slurry lock chambers | 0 % |

Positive displacement (B) becomes cheaper per hour than A above about **A$0.23/kWh**.

## Attacking the favourite

The scoring does not put A first.

**B scored highest: 3.73, against A 3.47 and C 3.40.** In the sensitivity trials A came first only
8 % of the time.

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
  Allowing for that (solids score 3 instead of 4) A drops to **3.27**, third behind B and C.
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
