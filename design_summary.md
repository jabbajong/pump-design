# Design summary

A two-stage, vertical, sealless slurry pump for a sump or pontoon. It's a paper design: nothing has been built or
tested, and no engineer has signed it off.

The flow sim ([09_simulation.md](09_simulation.md)) came out after most of the numbers below. It says the pump
draws 16 to 20 % more power than I'd estimated (about 37 to 41 kW on slurry, not 32), and head is somewhere
between 5 % short and 3 % over. I haven't gone back and reworked the figures.

## What it is

- Hangs from a deck over a sump or pontoon. It doesn't go down a bore.
- Two impellers back to back on a stiff overhung shaft. Bearings and motor are up top.
- No shaft seal and no gland water. No seal or bearing goes under water.
- Rubber-faced wear discs that jack up, lift-out liners, white iron impellers, and an outlet wear insert that
  draws out from outside.
- Tilts on trunnions so the wet end comes up to where you can work on it.

| | Value | Basis |
|---|---|---|
| Target duty | 20 L/s, 60 m, 20 % solids, 10 mm | placeholder |
| Speed, impeller | 1475 rpm, 340 mm, tip 26 m/s | calculated |
| Efficiency on slurry | about 46 % (40 to 53) | estimated, sim says lower |
| Shaft power, motor | 32 kW, 45 kW on a VSD | calculated, sim says higher |
| Discharge pipe | 90 mm bore | calculated |
| Mass | about 1.7 t | from CAD |
| Water level it works in | a 350 mm band | from CAD |
| First unit cost | about A$180,000 (-30 / +60 %) | estimated, no quotes |

## Against a bought pump

Compared with the Goodwin 100 HNZB submersible slurry pump, from its data sheet.

| | This design | Goodwin | Better |
|---|---|---|---|
| Head at 20 L/s on water | about 65 to 70 m (stage 1 simulated, doubled) | about 53 m (read off curve) | This |
| Tip speed | 26 m/s | 32 m/s | This, maybe longer part life |
| Parts that wear | two sets | one set | Goodwin |
| Shaft seal and motor under water | none | yes | This |
| Settled solids | stirring jet, intake 0.7 m up | agitator at the intake | Goodwin, clearly |
| Mass | 1.7 t | 770 kg | Goodwin |
| Water level | 350 mm band | any level | Goodwin, clearly |
| Proven | no | yes | Goodwin |

The Goodwin on its own doesn't quite make 60 m.

## Where it falls down

- The main problems I wanted to beat were wear and settled solids. Its biggest advantage (no seal, no submerged
  motor) helps with neither.
- Settled solids are the weak point. It relies on a jet that uses about a third of the duty flow while open.
- Water has to stay in a 350 mm band. Lower and it snores, higher and it drowns the bearing seal.
- The deck frame and welds sit in the water and will corrode without a better coating or material.
- There's a pocket behind each front disc rim where fines can pack and stop the disc jacking.
- The outlet diffuser is bare stainless and I'd expect it to wear through.
- Heavy, more parts, costs more, leaves about 0.9 m of water in the sump.
- On my own scoring a twin tube-diaphragm pump beat it (3.73 to 3.47). See [03_concepts.md](03_concepts.md).

## What might be new

Probably not much. Two things didn't turn up in a first-look patent search:

1. An outlet wear insert that draws out from outside without opening the casing.
2. Putting the first stage inlet where the shaft comes in, so neither stage needs a shaft seal.

Everything else (cantilever sump pumps, back-to-back slurry stages, rubber liners, stirring jets) is borrowed.

## Faults that were fixed

The first CAD version didn't work as a layout: a 10 mm stone couldn't get into stage 2, the front wear discs
couldn't move, several screws had nothing to thread into, and there were unsealed leak paths. Those are changed.
One thing was given up: the wear discs no longer flip, so each gives one life.

The last round of fixes has only had a quick check. The model checks cover clashes, thread engagement, stone
passage, disc travel, strip order and tool room. They don't test sealing, strength or how it runs.

## Still to do (if anyone ever did)

- FEA of covers, disc cores, deck frame, trunnions and lifting lugs.
- Pressure test of every seal.
- Keep fines out of the pocket behind the front disc rims.
- More metal round the outlet insert screw holes.
- Line or recast the outlet diffuser.
- Check spanner access on the disc screws.
- A mounting that holds the water band, and a way to flush the low crossover bend.
- Bearing labyrinth and grease details, galvanic isolation, fits and tolerances.
- Real water and solids data. d50 and normal percent solids are assumed.
