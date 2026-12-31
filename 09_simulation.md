# Flow simulation check: stage 1, clean water

**This is a computer model of a paper design. It is not a test.** Run 31 December 2026, OpenFOAM 2412,
k-omega SST turbulence, 20 L/s, 1475 rpm.

## Results (simulated) against my earlier figures (estimated)

| | Coarse mesh, frozen rotor | Fine mesh, frozen rotor | Coarse mesh, turning | Earlier figure |
|---|---|---|---|---|
| Cells | 0.63 million | 1.38 million | 0.63 million | |
| Head, stage 1, m of water | 34.5 | 32.9 | 35.5 | 34.5 needed |
| Shaft power, stage 1, kW | 16.3 | 16.2 | 15.8 | 13.6 |
| Efficiency, stage 1 | 41 % | 40 % | 44 % | 52 % |

## What it means

- **Power and efficiency were optimistic.** All three runs draw 16 to 20 % more than I estimated.
- On 20 % slurry that suggests **about 37 to 41 kW shaft power, not 32 kW** (scaled from the water result, not
  simulated). On a 45 kW motor, about 43 kW usable at 45 C, that leaves little margin.
- **Head is uncertain.** It ranges from about 5 % short to 3 % over. If it is short, speeding up to make it up
  adds more power, and the calculations say not to run above 1500 rpm.
- So the motor, drive, running cost, starting margin and shaft figures need reworking before anyone relies on
  them. I have not reworked them.

## Outlet diffuser: a wear gap

The water goes through the outlet diffuser at up to about 13 m/s, favouring the left wall seen from above.
The diffuser is drawn as bare duplex stainless and was left out of the wear table. With sand, expect that wall to
wear. Options, neither drawn: a thicker white iron casting (check against the water sample for corrosion), or a
rubber lining (10 mm sharp rock is beyond the usual particle limit).

## Limits

One stage only. No sand. No leak through the interstage bush, no surface roughness, no screw heads or disc
pockets. Stage 2 and its crossover were not modelled. Two mesh sizes only, which is not a full mesh study, and
the 1.5 mm pump-out vane gaps are coarsely resolved. In the turning run the pressure jumps from step to step
(solver noise); the quoted figures are averages over a turn and the video's pressure is smoothed.

## Files and how to repeat it

- `sim/make_case.py CASE_DIR` builds the case from the CAD (set `CASE_H=0.0045` for the fine mesh).
- Frozen rotor: `blockMesh`, `snappyHexMesh -overwrite`, `createPatch -overwrite`, copy `0.orig` to `0`,
  `decomposePar`, then `potentialFoam` and `simpleFoam` in parallel.
- Turning: reconstruct the frozen rotor result in ASCII, copy its fields to a new case's `0`, use the `.turning`
  dictionaries, change the `rotor` velocity condition to `movingWallVelocity`, run `pimpleFoam` for 2.5 turns.
- `sim/results.py` (run inside a case) prints head and power. `sim/video.py` and `sim/mp4.py` make the video.
- `sim/output/stage1_running.mp4` and `.gif`: the video. `sim/output/data/`: the logged results.
