# Failure list

Likelihood is my **estimate** for the first year of an untested machine: High = expect it, Medium = could well happen, Low = unlikely. Nothing here comes from running experience.

## Pumping and solids

| Failure | Likelihood | How you'd notice | What the design does | What is still weak |
|---|---|---|---|---|
| Sand builds up below the intake and is never picked up | **High** | Sump fills with sand; flow is normal but level of sand rises | Stirring jet off the discharge | Intake sill is about 0.7 m above the floor. Jet takes about 6 L/s while open. A submersible with an agitator is better here |
| Jet nozzle or line blocks or wears | Medium | No disturbance in the sump; pressure at jet unchanged or flow up as nozzle wears | 16 mm tungsten carbide nozzle passes 10 mm | No flow indication on the jet |
| Solids settle back into the crossover low bend on stopping | **High** | Motor trips or high amps on restart | Clean-out flange with drain on the bend; VSD start torque margin 1.4; non-return valve on the discharge | Needs a flush procedure or an automatic dump valve. Not designed |
| Impeller jammed by settled solids at start | Medium | Trips on start | VSD holds 150 % torque against an estimated 311 N m | Packed sand can lock much harder than the estimate |
| Rock or tramp item blocks throat or impeller | Medium | Flow drops, amps drop, vibration | Screens; 12 mm side gap at intake should be confirmed; clean-out | Screen opening size must be set on site to 10 mm or less |
| Passages scale up | Medium | Flow and head creep down | Wet end comes apart without heat | Acid cleaning compatibility with rubber not checked |
| Iron bacteria slime on screens | Medium | Level rises, flow drops | Screens come off | No backflush |

## Running dry and air

| Failure | Likelihood | How you'd notice | What the design does | What is still weak |
|---|---|---|---|---|
| Snoring on air | **High** (it will happen) | Noise, amps swinging, vibration | No seal or submerged bearing to burn; front discs are held off the impellers | Vibration loads the shaft and bush; wear rises when snoring |
| Long dry run | Medium | Level switch; temperature | Nothing rubs by design (1.5 mm front clearance, 0.6 mm bush) | The bush has no flush when dry. Silicon carbide against the sleeve can crack from heat if it touches. **Fit a dry-run trip** |
| Air in stage 1 stalls stage 2 | Medium | No delivery with motor running | Restarts when submerged | Priming behaviour of the crossover is untested. It has a high point that can trap air |

## Wear

| Failure | Likelihood | How you'd notice | What the design does | What is still weak |
|---|---|---|---|---|
| Outlet insert (tongue) worn out | **High** | Head drops; insert thickness at inspection | Draws out from outside | Needs the spools off and the pump tilted |
| Front discs and vanes worn, clearance opens | **High** | Head and flow drop | Jacking screws and draw studs, 5 mm travel, then replace | Disc core may bow about 0.4 mm once jacked (rough). Needs FEA |
| Solids pack in the pocket behind a front disc rim | Medium | Screws tight or disc will not move | Strip and clean | **Open fault.** A 25 x 6 mm pocket sits behind each rubber rim, reached through a 0.5 mm slit. Fines can collect where the disc has to travel. Needs a flexible skirt or a flush |
| Back disc vent grooves block and trap pressure | Low | Sudden knock or head loss after a stop | Four grooves behind each back disc | A trapped 4 bar is about 65 kN, far beyond the screws and dowels |
| Rubber torn or debonded by sharp 10 mm rock | Medium | Sudden head loss, rubber in discharge | Thick rubber, encapsulated core | Outside the 5 to 8 mm that a maker quotes for rubber. White iron or urethane discs may be needed |
| Outlet diffuser worn through (bare stainless) | **High** (my judgement) | Leak into sump (not visible), head drops | Nothing yet | **Open fault.** Found from the flow simulation: up to about 13 m/s, favouring one wall. Needs a white iron casting or a lining |
| Interstage bush and sleeve wear | Medium | Head drops, more so at low flow | Slide-off sleeve | About 3 L/s leaks back even when new |
| Crossover lining holed at bends | Medium | Leak into sump (not visible), pressure drop | Bolted spools | It is under water: add to the inspection list |
| Corrosion with abrasion attacks white iron in brine | Medium | Pitted, spongy impeller surface | A49 type or CD4MCuN | Test a coupon in your water first |

## Mechanical

| Failure | Likelihood | How you'd notice | What the design does | What is still weak |
|---|---|---|---|---|
| Water or grit into bearings | Medium | Temperature, noise, rusty grease | Bearings at the top, V-ring, labyrinth; lower seal about 180 mm above the highest permitted water | Labyrinth and flinger not yet drawn. Water above the permitted band will kill them. **Fit a high level trip** |
| Bearing skidding (lightly loaded rollers) | Medium | Heat, noise | Preload is not set; grease choice open | A CARB or a different lower arrangement may be needed |
| Bush cracks or rubs from shaft deflection | Medium | Leakage up, noise | Floating rubber mount; 0.6 mm clearance | Deflection is 0.4 mm expected, 1.05 mm if both stages load the same way |
| Vibration from uneven wear | Medium | Vibration trend | First critical about 2550 rpm against 1475 running | Falls to about 1900 rpm if the frame is soft. Bump test it |
| Deck frame or sump mounting resonance | Medium | Vibration at one speed | VSD can skip the speed | Frame not analysed at all |
| Shaft fatigue at keyway or shoulder | Low | Crack at dye test; sudden failure | Von Mises about 85 MPa against about 150 estimated limit | Factor 1.8 on an estimate. Check to AS 1403 |
| Casing leak at an O-ring, gasket or sealed screw | **Medium** | Drop in head (under water, so hard to see) | O-rings, insert gaskets, sealed washers; 12 bar design, 18 bar test | None of the seals is pressure tested. Covers need FEA |
| Deck frame and lifting lugs corrode | **High** | Rust, blistered coating, pitting at welds | Coating; lugs stand above the water | **The frame is under water at every permitted level.** Inspect lug welds before every lift; a failed lug drops the pump |
| Liner screw or draw stud seal leaks | Medium | Not visible; flow creeps down | Sealed washers and sealing nuts | Six more holes through the pressure boundary |
| Insert screw holes leak or strip | Medium | Weep at the outlet insert | Gaskets | Only about 2 mm of metal between each tapped hole and the insert slot, and a narrow gasket land. Widen at detail design |
| Thrust reverses and the upper bearing shuttles | Medium | Knocking, temperature | Upper bearing locates both ways, sized for 10 kN | Calculated net thrust is only about 1.7 kN and its direction is uncertain |
| Water level leaves the 350 mm band | **High** on a fixed sump | Snoring below it; flooded bearings above it | Level control on the drive; trips | Narrow band. A submersible has no such limit |
| Retainer bolts back off | Low | Knock, lost head | Wedge-lock washers | Single point of failure for the impeller stack |
| Stainless threads gall and seize | **High** if assembled dry | On strip-down | Anti-seize | Confirm fastener grades |
| Galvanic corrosion at stainless to carbon steel joints | Medium | Rust at flanges | Isolate or paint | Isolating hardware not detailed |

## Electrical and drive

| Failure | Likelihood | How you'd notice | What the design does |
|---|---|---|---|
| Motor overheats at 45 C | Low | Thermistor trip | 45 kW against about 32 kW shaft load; still confirm the maker's derating |
| Drive trips on heat | Medium | Trips in summer | Shade and ventilate or cool the enclosure |
| Wrong rotation after electrical work | Medium | Low head, retainer loading | Bump test in the procedure |

## Hazards to people

| Hazard | Likelihood | Control |
|---|---|---|
| Pump swings or topples during strip-down | **High if the rules are not followed** | Pins, keepers, motor stand, motor off before pins. See the strip procedure |
| Pressurised or trapped slurry released | Medium | Isolate discharge, drain, crack clean-out from the side |
| Rotating coupling | Low | Bolted guards |
| Unexpected start | Medium | Lock off; disable auto start |
| Drowning or fall into the sump | Medium | Not addressed by the pump design. Deck grating and handrails needed |
| Silica dust from dried slurry | Medium | Wash down before stripping |
