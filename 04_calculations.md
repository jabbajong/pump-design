# Calculations - two-stage back-to-back sealless cantilever pump

Paper design. Nothing here has been built or tested. Needs checking and sign-off by a qualified engineer.
Every figure is calculated by `calcs/design.py` from `cad/params.py`; assumptions are labelled.
> **Read [09_simulation.md](09_simulation.md) with this.** A later flow simulation found the stage drawing 16 to 20 % more power than estimated here (about 37 to 41 kW on slurry, not 32 kW), and head within -5 to +3 %. The figures below have not been reworked.


## 1. Duty, slurry properties and what was assumed

| Item | Value | Label |
|---|---|---|
| Flow | 20 L/s (72 m3/h) | target (placeholder) |
| Total head | 60 m of slurry | target (placeholder) |
| Solids, design maximum | 20 % w/w, top size 10 mm | target |
| Solids, assumed usual running | 5 % w/w | ASSUMED |
| Median particle size d50 | 1.0 mm | ASSUMED - measure it |
| Solids SG | 2.65 | silica sand; handbook value |
| Liquid density (100 g/L NaCl, 45 C) | 1056 kg/m3 | calculated from published correlation |
| Slurry SG at 20 % / 5 % | 1.200 / 1.089 | calculated |
| Volume concentration at 20 % / 5 % | 9.1 % / 2.1 % | calculated |
| Solids pumped at 20 % | 17.3 t/h (138 kt per 8000 h) | calculated |

Sm = 1 / (Cw/Ss + (1-Cw)/Sl);  Cv = Cw Sm / Ss

**About that target.** 20 % by weight continuous is about 17 t of rock an hour. That is a slurry duty, not mine dewatering. The pump is designed to survive it, but check a real water sample before believing any wear life.

## 2. Pipeline: velocity needed so solids do not settle

Durand: V_L = F_L sqrt(2 g D (Ss - Sl)/Sl), with F_L = 1.34 (coarse) to 1.55 (peak).

| Pipe bore, mm | Velocity, m/s | Settling velocity, m/s | OK? | Friction, m/100 m |
|---|---|---|---|---|
| 80 | 3.98 | 2.06 - 2.39 | yes | 14.4 |
| 90 | 3.14 | 2.19 - 2.53 | yes | 8.1 |
| 100 | 2.55 | 2.31 - 2.67 | marginal | 4.8 |
| 125 | 1.63 | 2.58 - 2.98 | NO - settles | 1.6 |

Vertical pipe: a 10 mm stone falls at about 0.66 m/s (Cd = 0.45); the upward velocity must be several times this.

**Choose 90 mm bore** (for example PE100 110 mm OD SDR11): 3.14 m/s, friction 8.1 m per 100 m. Do not go up to 125 mm: it will sand up. Do not slow the pump below the speed that keeps about 2.6 m/s (16.5 L/s).

Example system used for the curves: 30 m static lift + 30 m friction, which is about 371 m of 90 mm pipe including fittings (ASSUMED layout).

## 3. Loss of head and efficiency from the solids

HR = ER = 1 - 0.000385 (Ss-1)(1 + 4/Ss) Cw ln(d50/22.7)   (Cw in %, d50 in microns)

| d50, mm | HR=ER at 20 % | HR=ER at 5 % |
|---|---|---|
| 0.1 | 0.953 | 0.988 |
| 0.3 | 0.918 | 0.979 |
| 1 | 0.879 | 0.970 |
| 2 | 0.857 | 0.964 |
| 5 | 0.828 | 0.957 |

Design: HR = ER = **0.879**. The pump must be able to make 68.2 m on clean water to deliver 60 m of slurry. This formula was fitted to single-stage pumps and ignores impeller size; treat it as +/- 0.05.

## 4. Hydraulics: speed, impeller size, estimated curve and efficiency

| Quantity | Value | How |
|---|---|---|
| Speed | 1475 rpm | 4-pole motor, VSD |
| Clean-water head per stage (incl. half the crossover loss) | 34.5 m | calculated |
| Specific speed nq | 14.7 | n sqrt(Q) / H^0.75 |
| Impeller outer diameter D2 | 340 mm | chosen |
| Tip speed u2 | 26.3 m/s | pi D2 n / 60 |
| Head coefficient g H / u2^2 | 0.490 | typical radial slurry 0.45-0.55 (assumed range) |
| Outlet width b2 / vane angle / vanes | 18 mm / 30 deg / 4 | b2 set by 10 mm solids |
| Slip factor (Wiesner) | 0.732 | 1 - sqrt(sin b2)/Z^0.7 |
| Meridional velocity at outlet | 1.34 m/s | Q/(pi D2 b2 0.9) |
| Euler head with slip | 45.3 m | u2/g (slip u2 - vm2/tan b2) |
| Hydraulic efficiency this needs | 0.76 | H / H_euler; 0.70-0.78 is believable |

| Per stage, clean water | kW |
|---|---|
| Power into the fluid passing the impeller (incl. leakage) | 10.27 |
| Disc friction on two shrouds (Daily-Nece x 1.5 for roughness) | 1.28 |
| Pump-out vanes, both shrouds (ESTIMATE) | 2.00 |
| Total per stage | 13.55 |
| Useful water power | 6.76 |

Loss budget gives 0.50. **Design value: 0.52 +/- 0.06 on clean water.** On slurry: 0.52 x 0.879 = **0.457**. This is low. It is the price of 10 mm passages at a small flow, plus pump-out vanes. A two-stage dewatering pump with tighter passages publishes about 0.63.

![Estimated pump curve](calcs/pump_curve.png)

| Flow, L/s | Head on slurry, m | Efficiency on slurry, % | Shaft kW |
|---|---|---|---|
| 10 | 67.4 | 29 | 27.1 |
| 15 | 64.3 | 39 | 29.1 |
| 20 | 59.9 | 46 | 30.9 |
| 24 | 55.6 | 49 | 32.3 |
| 28 | 50.5 | 50 | 33.5 |

Best-efficiency flow is estimated at 28 L/s, so duty sits at 71 % of it.

## 5. Suction requirement and minimum water level

NPSHa = (Patm - Pv)/(rho g) + submergence - inlet loss = 7.8 m (sea level, 45 C, 0.25 m over the inlet).
NPSHr estimate from suction specific speed 140: 1.7 m. Margin ratio 4.6. Cavitation is not the limit; air drawn in by a vortex is.
Stage 1 takes water from the top, so the level must stay about 250 mm above the stage 1 cover. With the pump set 100 mm off the floor, **it leaves about 0.91 m of water behind.** Below that it snores; with no submerged seal or bearing that does no harm, but it does not strip a sump.

**The water level window is narrow.** The top limit is 350 mm above the bottom one: above it, water comes within 176 mm of the lower bearing seal. On a fixed sump the level control (VSD) has to hold that band; on a pontoon the floats set it and must be designed to do so (not done here). The deck frame runs from z = -680 to -530, so **it sits in the water at every permitted level**. It needs a coating that suits the water or an upgrade in material, and its lifting lugs (brought up above the water) need inspection before each lift. This is a real limit that an ordinary submersible does not have.

## 6. Shaft power, motor and starting

| Item | Value |
|---|---|
| Useful hydraulic power, 20 % slurry | 14.1 kW |
| Shaft power incl. bearings and seals | 31.9 kW |
| Motor | 45 kW 4-pole IE3, 43 kW usable at 45 C (ESTIMATE: 5 % derate) |
| Margin | 34 % |
| Electrical input (motor 0.94, VSD 0.97) | 35.0 kW |
| Specific energy | 0.49 kWh/m3 |
| Full-load current at 415 V (pf 0.86) | about 77 A |

**Starting with both casings full of settled solids.** Treat the bed as shearing at 5 kPa on both faces and the rim of each impeller (ESTIMATE, deliberately high):

T = 2 stages x [2 x (2 pi tau r^3 / 3) + 2 pi r^2 width tau] = **311 N m**. Motor rated torque 290 N m; a VSD holding 150 % gives 436 N m (margin 1.40). A direct-on-line start would also manage it but hits the coupling hard. Test this: packed sand can lock far harder than the estimate (jamming between vane and disc).

## 7. Loads on the shaft

Radial hydraulic load per stage, Stepanoff: F = K rho g H D2 B2 = 0.36 x 11776 x 39.7 x 0.34 x 0.044 = **2.5 kN** (shut-off value). The two outlets face opposite ways so the forces tend to cancel; the shaft is sized as if they add.

Axial load (up positive), back-to-back impellers:
| Part | kN |
|---|---|
| Stage 1 (inlet faces up) | +3.2 |
| Stage 2 (inlet faces down), incl. interstage pressure on the shaft | +1.0 |
| Rotor weight (260 kg from the CAD model) | -2.6 |
| Net | +1.7 |

The net is small, and **may reverse in service**: its sign depends on pressures behind the shrouds that only a test will give. The locating bearing is checked for +/- 10 kN.
Unbalance from uneven wear: allow 300 g lost at 150 mm radius = 1.1 kN rotating.

## 8. Shaft: stress, deflection and critical speed

Beam finite-element model of the shaft (2205 hollow bar 170 OD x 100 ID, solid spigots), bearings as springs, impellers 18 kg each plus 9 kg of liquid. Ignores gyroscopic effect (which raises the first critical slightly) and frame rocking.

| Bearing + housing stiffness | First critical, rpm | Run speed / critical |
|---|---|---|
| soft (1e8 N/m) | 1941 | 0.76 |
| expected (3e8 N/m) | 2548 | 0.58 |
| rigid | 3161 | 0.47 |

Target: run below 0.75 of the first critical. Do not overspeed on the VSD above 1500 rpm. The mounting frame must be checked by bump test on the real build.
| Check | Value | Limit |
|---|---|---|
| Deflection at stage 1 / bush / stage 2. Outlets opposed, 40 % mismatch, unbalance in phase (design) | 0.40 / 0.42 / 0.44 mm | bush radial clearance 0.6 mm; bush floats +/- 1 mm |
| Deflection at stage 1 / bush / stage 2. Everything in phase (should not happen) | 0.98 / 1.05 / 1.10 mm | bush radial clearance 0.6 mm; bush floats +/- 1 mm |
| Bending moment at lower bearing | 7.5 kN m | - |
| Bending stress at lower bearing seat | 28 MPa | - |
| Bending stress at 95 mm seat | 8 MPa | - |
| Torsion at 80 mm tip, 150 % torque | 4 MPa | - |
| Von Mises with Kt = 3 and shear doubled for keyway | 85 MPa | about 150 MPa corrected fatigue limit for 2205 in brine (ESTIMATE) -> factor 1.8 |

The shaft is sized by stiffness, not strength. In the all-in-phase case a rigid bush would rub, so the bush is a grooved sleeve carried in a rubber mount that lets it follow the shaft. Check to AS 1403 with real fillet details before machining.

## 9. Bearings

Lower (non-locating): spherical roller 23030 CC/W33 (150 x 225 x 56), C = 531 kN (SKF catalogue table 9.1).
Upper (locating, takes thrust both ways): spherical roller 22230 CC/W33 (150 x 270 x 73), C = 898 kN (SKF catalogue table 9.1).

Design thrust 10 kN, 6.0 times the calculated +1.7 kN.

| Bearing | Fr kN | Fa kN | P kN | L10 h | L10 x 0.2 (dirty grease allowance) |
|---|---|---|---|---|---|
| Lower | 23.2 | 0.0 | 23.2 | 385,442 | 77,088 |
| Upper | 16.0 | 10.0 | 52.7 | 143,670 | 28,734 |

ISO 281 basic life, L10 = (C/P)^(10/3) x 10^6 / (60 n). The radial loads are the worst-case (in-phase) reactions plus 1 kN. The bearings are sized by shaft diameter; they will die from water and grit long before fatigue if the seals are neglected. Lightly loaded spherical rollers can skid, so check temperature on the prototype; a CARB toroidal roller is the alternative for the lower position.

## 10. Casing pressure, studs and covers

Shut-off head at 1475 rpm about 79 m -> 9.4 bar on slurry. **Design pressure 12 bar, hydrotest 18 bar.** The VSD must be capped so that overspeed cannot exceed it.
| Check | Value |
|---|---|
| End force inside O-ring (497 mm) at design pressure | 233 kN |
| Load per stud (10 x M20 duplex) | 23.3 kN, 95 MPa |
| Preload to set (1.6 x load) | 37 kN, 152 MPa; torque about 134 N m with anti-seize (K = 0.18, ESTIMATE) |
| Hoop stress in 12 mm shell ring | 24 MPa (2205 yield at least 450 MPa) |
| Flat cover 28 mm, simply supported plate, design pressure | 71 MPa, centre deflection 0.73 mm |
| Cover deflection at 9 bar working | 0.55 mm against 1.5 mm front clearance |

The covers have a central hole and are clamped, so simple plate theory is only indicative. **Get an FEA of the covers and nozzle penetrations before casting or cutting.** AS 1210 excludes pump casings from pressure-vessel registration (confirm wording), but it is good practice to design to it.

**Front wear discs.** Pressure pushes a front disc away from its impeller, onto the jacking screws.
| Check | Value |
|---|---|
| Pressure force on one front disc (average 0.6 of stage pressure, ESTIMATE) | 38 kN |
| Per jacking screw, 4 x M20 | 9.5 kN, 39 MPa |
| Order-of-size bow of a 12 mm core once jacked off the cover | about 0.4 mm |

The bow is away from the impeller, so it costs efficiency rather than causing a rub. **Check by FEA.** Each front disc has four M12 draw studs with nuts outside its cover. They hold the disc on the jacking screws when the pump is stopped and pull it back after a clearance adjustment, against O-ring friction (not calculated).

**Back discs.** Pressure in the spinning cavity rises with radius, while the back of each disc is vented to the pressure at its inner edge, so the net force pushes each back disc **onto** the diaphragm: about 15 kN in service (swirl factor 0.5, ESTIMATE). Their screws and dowels only position them. This depends on the vent grooves on the back of each core: a trapped 4 bar behind a disc would be about 65 kN, far more than the fixings could hold. Keep the grooves clear and check them at every strip.
The interstage bush carries about 2.9 kN upward (4 bar, ESTIMATE). A shoulder in the diaphragm takes it; a circlip below stops the bush dropping and a lug stops it turning.

## 11. Sealing - no gland water, no mechanical seal in the slurry

- The shaft leaves the pressure parts only through the stage 1 inlet, which is at sump pressure. There is nothing to seal there.
- Casing joints are static EPDM O-rings; the outlet inserts have flat gaskets both sides; the jacking screws and draw studs through the bottom cover have sealed washers and sealing nuts; the back disc screws go in with sealant. None of these has been pressure tested.
- Between stages there is a throttle bush. It leaks by design, from stage 2 back to stage 1, inside the casing.
| Bush radial clearance, mm | Leakage, L/s |
|---|---|
| 0.6 | 3.1 |
| 0.8 | 4.5 |
| 1.2 | 7.3 |

So bush wear costs flow and efficiency: replace the sleeve and bush when clearance passes about 1.2 mm.
- Bearings sit at the top in a sealed grease housing with a labyrinth, V-ring and flinger. The lower seal is 176 mm above the highest permitted water level (z = -300). Fit a high level trip: flooding the seal will kill the bearing.

## 12. Wear: where first, expected life, take-up

There is no published wear data for this pump. These are ESTIMATES scaled from mill-duty experience (tip speed about 26 m/s; wear goes roughly with speed^2.5-3 and with solids concentration). Treat them as a factor of three either way until tested.

| Order | Part | 20 % solids, h | 5 % solids, h | How it is taken up or replaced |
|---|---|---|---|---|
| 1 | Outlet throat inserts (tongue) | 800 - 2,500 | 2,500 - 8,000 | Unbolt from outside; casing stays shut |
| 2 | Interstage sleeve and bush | 1,500 - 4,000 | 4,000 - 10,000 | Slide-off sleeve, pressed bush |
| 3 | Front wear discs | 1,500 - 4,000 | 4,000 - 10,000 | Jacking screws close up to 5 mm; then replace |
| 4 | Impellers (A49-type iron) | 2,000 - 4,000 | 5,000 - 12,000 | Slide off, puller holes |
| 5 | Ring liners (rubber on steel) | 3,000 - 8,000 | 8,000 - 20,000 | Lift out with the shell ring |
| 6 | Back discs, crossover bends | 4,000 - 10,000 | 10,000 + | Lift out discs; unbolt spools |

Reducing speed to suit a lower system head is the cheapest life extension available: 10 % less speed gives roughly 25 to 30 % less wear rate.

## 13. Stirring jet off the discharge

Stage 1 draws from above and the intake window sill is about 0.7 m above the floor, so settled sand has to be lifted to it. A nozzle tapped off the discharge does that. It is **not free**: every litre through the jet is a litre not delivered.

| With the jet valve open (example system) | Value |
|---|---|
| Nozzle bore (passes 10 mm) | 16 mm, tungsten carbide |
| Total pump flow | 24.4 L/s at 55 m |
| Jet flow | 6.1 L/s at 31 m/s |
| Flow still delivered | 18.2 L/s (from 20) |
| Shaft power | 33.2 kW against 43 kW usable |
| Free-jet speed 1 m from the nozzle (6 d u0 / x) | 2.9 m/s |

**Run it in bursts, not continuously:** about 60 s before stopping and after starting, and on a timer (ASSUMED; set on site). A bed of sand kills a jet quickly and the floor area it keeps clean is not something this calculation can give: test it in the real sump shape. The jet line also wears and can block.

## 14. Tilting, lifting and the tilt lock

| Item | Value |
|---|---|
| Mass carried on the trunnions, complete | 1447 kg |
| Centre of gravity below the tilt axis (upright) | 148 mm, so it hangs stable |
| Moment to hold it horizontal, complete | 2.1 kN m, wet end wants to drop |
| Moment with the wet end stripped | 2.5 kN m the other way: **motor end wants to drop** |
| Shear per 24 mm lock pin, 2 pins at 115 radius, worst case | 11.1 kN, 24 MPa |
| Same with one pin taking it all | 22.1 kN, 49 MPa |
| Bending in 80 mm trunnion, 207 mm arm | 29 MPa |

The balance reverses when the bottom cover and discs come off. Upright with the wet end off and the motor on, the centre of gravity is about 265 mm ABOVE the tilt axis: it will go over if the pins are pulled. Rules: never pull a lock pin with the pump horizontal; put a stand under the motor end before stripping; keep the crane hooked on until both pins are in; take the motor off before pulling the pins. These figures come from CAD masses with an estimated motor mass: weigh the real thing. Lifting lugs, trunnions, keepers and welds need a proper lifting design and proof load by an engineer.
