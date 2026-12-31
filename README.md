# Two-stage sealless slurry pump

**Parked.** A two-stage pump train (two off-the-shelf slurry pumps in series) can easily replace this idea, with
parts you can actually buy. There isn't much point building my own.

I'm putting it up in case the work is useful to someone.

![stage 1 running in the flow sim](sim/output/stage1_running.gif)

*Stage 1 in the flow sim. Clean water, no sand, slowed right down.*

**Don't build this.** It's a paper design. Nothing has been built or tested and no engineer has signed it off.

## The idea

A pump for dirty, abrasive water out of a mine sump or off a pontoon. Aimed at 20 L/s and 60 m head with up to
20 % solids, 10 mm top size.

It's a vertical cantilever pump with two impellers back to back. Bearings and motor sit above the water, so there's
no shaft seal, no gland water and no submerged motor. Wear parts are meant to be changed with ordinary tools and no
hot work.

![assembly](renders/01_assembly_iso.png)

## Where it got to

- Head looks about right in the sim, somewhere from 5 % short to 3 % over.
- Power doesn't. It draws 16 to 20 % more than I'd estimated.
- Settled solids are still its weak spot, and that was one of the main things I wanted to beat.
- It's 1.7 t, only works in a 350 mm water level band, and a first one would be somewhere around A$180k.

The longer version is in [design_summary.md](design_summary.md).

## What's in here

| | |
|---|---|
| [02_research_report.md](02_research_report.md) | Existing pumps, failures, materials, standards, patents |
| [03_concepts.md](03_concepts.md) | Five concepts and how they scored |
| [04_calculations.md](04_calculations.md) | The working and assumptions |
| [05_parts_list.md](05_parts_list.md) | Parts, materials, masses, rough costs |
| [06_strip_rebuild.md](06_strip_rebuild.md) | Strip and rebuild procedure |
| [07_failure_list.md](07_failure_list.md) | What can go wrong |
| [08_test_plan.md](08_test_plan.md) | Cheapest ways to prove it wrong |
| [09_simulation.md](09_simulation.md) | Flow sim of stage 1 |
| `step/` | Assembly and wear parts |
| [drawings](drawings/drawings_A3.pdf), `renders/` | Preliminary drawings and pictures |
| `cad/`, `calcs/`, `sim/` | Scripts |

The patent notes are a first look only. Some of those patents are still live, so check properly before making or
selling anything like this.

## Running the scripts

Dimensions all come from `cad/params.py`. You'll need Python with CadQuery, NumPy, Matplotlib, VTK and Pillow.

```
python calcs/design.py
python cad/check.py
python cad/drawings.py
```

The sim uses OpenFOAM 2412 and Blender for the video. Steps are in [09_simulation.md](09_simulation.md).
