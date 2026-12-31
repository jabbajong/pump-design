# Research report

Checked 31 December 2026. Paper research only.

Spot check on 31 December: the Goodwin, Flygt, Grundfos, Metso and AusIMM figures that the decision leans on, the WA regulation compilation and three patent statuses were re-read at source and matched.

**How to read the tags**
- **[P]** read on the page or PDF linked. **[S]** seen only in a search summary: treat as a lead, not a fact. **[C]** calculated. **[E]** my estimate or judgement. **[U]** could not verify.
- **V** after a source means a manufacturer or vendor wrote it.


## 1. What the research changed

1. No pump found does the whole duty and also fits down a bore. A bore pump and a slurry pump are different machines.
2. The closest thing you can buy is a submersible slurry pump, the Goodwin 100 HNZB. At 20 L/s it falls a bit short on head [P, V].
3. One rubber impeller cannot make 60 m within the maker's tip speed and particle limits [P, V; C]. It takes two stages or hard metal.
4. At the top salinity, white iron is not automatically the right choice. A maker's chart puts pH 4.2 to 7.2 in the duplex stainless region [P, V; read off a graph].
5. Good hour-based wear data for 10 mm silica in a pump this size was not found. Every wear life in this package is an estimate.

## 2. Existing pumps

| Type | Does well | How it fails | Wear life found | Efficiency found |
|---|---|---|---|---|
| Horizontal centrifugal slurry | Coarse abrasive solids, high flow | Impeller and liner erosion, gland, dirty bearings | 670 to 8,300 h, mill duties [S, V] | 55 to 71 % [P, V] |
| Multistage bore (submersible) | High head, narrow hole, clean water | Sand wear, scale, iron bacteria, motor heat, cable | None in hours | 72 to 77 % [P, V, read off curves] |
| Submersible slurry | Sumps; agitator lifts settled solids | Mechanical seals, cable, water in motor, wear | None | 49 to 55 % [P, V] |
| High-head submersible dewatering | Dirty water at high head | Wear, blocked strainer | None | 63 to 73 % [P, V] |
| Vertical cantilever sump | No seal, no submerged bearing | Wear, shaft deflection, critical speed | None | None |
| Helical rotor / progressive cavity | High head, self-priming | Stator wear and burning when dry | About 3 months in one slurry case [P, V] | None |
| Hose (peristaltic) | No seal, no valves | Hose fatigue | About 3,200 h in one case [S] | None |
| Air diaphragm | Portable, runs dry, can dead-head | Diaphragm, check balls | None | None |
| Piston or tube diaphragm | Very high pressure, fine slurry | Valves, diaphragm | Diaphragm 8,000 to 20,000 h if designed right [P, V] | 96 to 97 % hydraulic claimed [S, V] |
| Jet pump / airlift | Nothing moving down the hole | Nozzle and throat wear | None | Jet 20 to 42 % on clean water [S] |
| Recessed impeller (vortex) | Stringy or big solids | Casing wear | None | 48 % in one comparison [S] |
| Disc (Tesla, Discflo) | Viscous, gassy, delicate fluids | Not found | None | 27 % for a lab Tesla pump [S] |

Sources: [Metso Slurry Pump Basic handbook](https://www.ausimm.com/globalassets/insights-and-resources/minerals-processing-toolbox/slurry-pump-basic_metso.pdf) [P, V] · [Grundfos SP data booklet](https://cdn.shopify.com/s/files/1/0090/8368/2921/files/Grundfos_SP_Data_Booklet_0423.pdf) [P, V] · [NETZSCH case study](https://pumps-systems.netzsch.com/_Resources/Persistent/6/b/3/1/6b317696da2c7fe52f64b526e7c537d7694ccef3/CS002_Mining_BY_Slurry_Pump_USA.pdf) [P, V] · [Kuenen, piston diaphragm pumps](https://papers.acg.uwa.edu.au/d/1104_37_Kuenen/37_Kuenen.pdf) [P, V] · [hose pump life](https://www.mining.com/web/why-you-should-pump-slurries-with-a-peristaltic-pump/) [S, which page held the figure is uncertain] · [jet pump tests](https://dergipark.org.tr/en/download/article-file/3115282) [S] · [vortex comparison](https://www.pumpindustry.com.au/how-lower-efficiency-can-reduce-overall-cost/) [S] · [Tesla prototype](https://flore.unifi.it/retrieve/97544d91-6b00-43da-8b3a-091077cb0731/Multidisciplinary%20design%20and%20manufacturing%20of%20a%20Tesla%20pump%20prototype.pdf) [S] · [FELUWA figure](https://www.miningweekly.com/article/feluwa-pumpen-gmbh-2019-10-04) [S, V] · [Warman AH listing, third party, low trust](https://madeinchina.com/mall/show-1049488.html) [P].

Dry-running behaviour in the table is mostly general engineering knowledge, not sourced [U].

### 2.1 The benchmarks that matter

**Goodwin 100 HNZB submersible slurry pump** [P, V] ([data sheet](https://www.goodwinafrica.com/wp-content/uploads/2021/01/Goodwin-Pumps-50Hz-100mm-HNZB-SSP.pdf))

| | |
|---|---|
| Motor | 30 kW, 4 pole |
| Solids | 25 % by weight, 12 mm, SG up to 1.5 |
| pH | 4 to 10 |
| Mass | 770 kg |
| Shut-off head | 60 m |
| At 20 L/s on water (read by eye) | about 53 m, about 49 % efficiency |
| Features | agitator at the intake, NiHard wet parts, silicon carbide seal |

**Flygt 2201 SH, two-stage dewatering** [P, V] ([data sheet](https://prod.xylem.com/siteassets/brand/flygt/resources/2201/datasheet_flygt_2201_012_sh_50hz_en-us.pdf)): 62.9 % pump efficiency at 26.3 L/s and 86 m, 270 kg, but liquid density no more than 1100 kg/m3 and pH 5 to 8. Your 20 % slurry is about SG 1.14 to 1.21 [C], so it is outside that limit.

**Bore pumps for 20 L/s at 60 m** [P, V] ([Grundfos booklet](https://cdn.shopify.com/s/files/1/0090/8368/2921/files/Grundfos_SP_Data_Booklet_0423.pdf)): SP 60-11 needs a borehole of at least 155 mm; SP 77-5 needs 188 mm (215 mm with the 5 inch flange). Sand limit is 50 to 150 ppm. That is pump clearance only: motor cooling velocity still has to be checked.

**Other limits worth knowing**
- Vertical cantilever sump pumps mostly top out around 40 to 50 m ([Metso handbook](https://www.ausimm.com/globalassets/insights-and-resources/minerals-processing-toolbox/slurry-pump-basic_metso.pdf), [P, V]). [Sulzer VA](https://www.sulzer.com/en/-/media/files/products/pumps/vertical-pumps/brochures/va_cantilever_sump_pumps_e10771.pdf) quotes 100 m as a series maximum [P, V].
- Piston-diaphragm poppet valves: particles to about 6 mm, according to the [Warman manual](https://pompdirect.nl/website/images/stories/pdf/warman/warman-slurry-handboek.pdf) [P, V, a competing pump type].

## 3. How they fail on site

| Failure | What was found | Source |
|---|---|---|
| Gland and seal water | Flush water carrying tailings into bearing frames; 3 months between failures in one case | [AESSEAL case](https://www.aesseal.com/en/resources/case-studies/improved-safety-and-production-efficiency-while-reducing-water-consumption/) [S, V] |
| Mechanical seal run dry | Faces fail within seconds; sensitive to shaft deflection | [Metso handbook](https://www.ausimm.com/globalassets/insights-and-resources/minerals-processing-toolbox/slurry-pump-basic_metso.pdf) [P, V] |
| Impeller and throatbush wear | Front-face gap goes first; worse off best efficiency point and when snoring | Same [P, V] |
| Coarse solids settling in the casing | Rotating the discharge lowered settling; 40 % longer wear part life on a large mill pump | [Weir note](https://www.global.weir/siteassets/pdfs/newsroom/recommendationsmillpumps-final-final-r0.pdf) [P, V] |
| Corrosion with abrasion | In a light-sand, 3.5 % salt jet test, high chrome irons did no better than stainless | [Giourntas et al., Wear 2021](https://strathprints.strath.ac.uk/77678/1/Giourntas_etal_Wear_2021_Influence_of_metallic_matrix_on_erosion_corrosion_behaviour_of_high_chromium_cast_irons.pdf) [P, independent] |
| Bore pumps in the Pilbara | Off-the-shelf units "typically failing within 12 weeks or less"; gas lock, iron bacteria, heat and salt | [KSB article](https://mine.nridigital.com/mine_australia_may25/ksb_australia_company_insight) [P, V] |
| Motor and cable | One oilfield: motor 40 %, cable 26 %, pump 22 % of failures. Not mine water | [review](https://www.mdpi.com/1996-1073/18/15/3943) [P] |
| Check valves and water hammer | Backspin restart, hammer, broken cable | [Franklin AIM manual](https://manualzilla.com/doc/6001690/50-hz-aim-manual---franklin-electric) [P, V] |
| Iron bacteria in WA bores | Bore bore reduced by about 30 %, cleaned chemically | [Boresaver](https://www.boresaver.com.au/post/bore-cleaning-at-cooljarloo-west-2008) [S, V] |

Not found: mine-specific failure statistics for slurry submersibles, and anything useful on scaling in hypersaline mine water.

## 4. Materials and their limits

| Material | Good for | Limit | Source |
|---|---|---|---|
| High chrome white iron (standard) | Coarse sharp solids; about 650 BHN | pH down to about 3.5, depending on chloride | [Metso](https://www.ausimm.com/globalassets/insights-and-resources/minerals-processing-toolbox/slurry-pump-basic_metso.pdf) [P, V] |
| Warman A49 (28 % Cr, low carbon) | Low pH, under 4 | Wear resistance only about Ni-Hard 1. No chloride limit published | [Weir Warman handbook, third-party copy](https://abyaran.com/public/pdf/technical-papers/pumps/Slurry%20Pumping%20Handbook%20-%202009.pdf) [P, V] |
| Duplex 2205 | Structure and brine | Yield at least 450 to 485 MPa. Not hard enough to be a primary wear face. Can still pit under biofilm [S] | [Alleima 2205](https://www.alleima.com/jp/technical-center/material-datasheets/tube-and-pipe-seamless/saf-2205?show=pdf) [P, V] |
| Super duplex 2507 | Crevices, fasteners | Yield at least 550 MPa; pitting number at least 41 | [Alleima 2507](https://www.alleima.com/en/technical-center/material-datasheets/bar-and-hollow-bar/bar/saf-2507/?show=pdf) [P, V] |
| Austenitic 316L | Not recommended here | Stress corrosion cracking in chloride above 60 C | Alleima 2205 sheet [P, V] |
| Natural rubber | Fine to medium solids, rounded | 65 C; particles 5 to 8 mm (impellers 6.35 mm, liners 12.7 mm in Weir's book); tip speed 27 m/s | Metso, Weir books above [P, V] |
| Polyurethane | Fines under 0.15 mm | 50 C; poor with coarse sharp particles | Metso, Weir [P, V] |
| Ceramics (silicon carbide, alumina) | Bushes, nozzles | Brittle; no impact data for 10 mm rock | [Morgan SiC sheet](https://www.morgantechnicalceramics.com/media/p2rjmjlo/nilcra-silicon-carbide-sintered-grade.pdf) [S, V] |
| Tungsten carbide coatings | Sleeves | The metal binder corrodes first | [review](https://www.degruyterbrill.com/document/doi/10.1515/rams-2024-0066/html) [S, attribution uncertain] |
| Chromium carbide hardfacing | | Nothing found for brine. Also needs hot work to renew | [U] |

**Chloride arithmetic.** 100,000 mg/L of dissolved solids, taken as salt, is about 57,000 ppm chloride [C]. On the [Metso selection chart (p.22)](https://www.metso.com/globalassets/industry-pages/mining-industry-pages/slurry-handling/downloads/slurry-pumps-and-seals/handbook/slurry-pump-handbook_full_mo_web.pdf) that puts pH 4.2 to 7.2 in the duplex region, above 7.2 in 30 % chrome iron, and below 4.2 beyond duplex [P, V, read by eye].

**Galvanic.** In seawater, passive stainless sits about 0.5 to 0.7 V above steel and cast iron ([ABYC series](https://archive.nordhavn.com/tech/images/Galvanic_Series.pdf) [P; C]). That is a strong couple in brine. Duplex and white iron are not on that list, so treating them like passive 316 and cast iron is my inference [U].

## 5. Slurry hydraulics used

| Item | Source |
|---|---|
| Head and efficiency ratio: HR = ER = 1 - 0.000385 (S-1)(1+4/S) Cw ln(d50/22.7). Fitted to single-stage pumps, short lines | [AusIMM](https://www.ausimm.com/globalassets/insights-and-resources/minerals-processing-toolbox/slurryp0503.pdf) [P] |
| Durand settling velocity, factor 1.34 (coarse) to 1.55 (peak) | [Miedema, LibreTexts](https://eng.libretexts.org/Bookshelves/Civil_Engineering/Slurry_Transport_(Miedema)/06%3A_Slurry_Transport_a_Historical_Overview/6.27%3A_The_Limit_Deposit_Velocity_(LDV)) [P] |
| Wear goes with speed to the power 2.5 to 3 | [report](https://core.ac.uk/download/208290406.pdf) [S, page refused the fetch] |

## 6. Standards and rules (WA, mining)

No paid standard was read, so no clause-level limit in this package is verified against one.

| Item | Edition / status | Why it matters | Source |
|---|---|---|---|
| WHS (Mines) Regulations 2022 (WA) | Compilation 02-c0-00, 1 Dec 2026 | Guarding (reg 189, 208), noise, electrical (641A, 641D) | [legislation site](https://www.legislation.wa.gov.au/legislation/statutes.nsf/law_s53266_currencies.html) [P] |
| WHS Act 2020 (WA) s 22 | Current | Designer's duty: calculate, test, give information | [Act](https://www.legislation.wa.gov.au/legislation/prod/filestore.nsf/FileURL/mrdoc_49498.htm/$FILE/Work%20Health%20and%20Safety%20Act%202020%20-%20%5B00-h0-02%5D.html) [P] |
| Plant design registration | Pumps not on the list | Check any pressure vessel or accumulator separately | [WA guide](https://www.wa.gov.au/government/multi-step-guides/plant-and-design-registration/plant-design-registration) [P] |
| AS ISO 9906:2018 | Current | Pump acceptance test, on clean water only | [store](https://store.standards.org.au/product/as-iso-9906-2018) [S] |
| ANSI/HI 12.1-12.6:2021 | Current | Slurry pump service class and operating limits | [Hydraulic Institute](https://www.pumps.org/product/12-1-12-6-2022/) [P] |
| ANSI/HI 9.8:2024 | Current | Sump intake design | [contents](https://www.pumps.org/wp-content/uploads/2025/02/TOC-HI-9.8-2024.pdf) [S] |
| AS/NZS 4024.1601:2024 and series | Current | Guards | [store](https://store.standards.org.au/product/as-nzs-4024-1601-2024) [S] |
| AS/NZS 4024.1603:2019 | Current | Prevention of unexpected start-up | [store](https://store.standards.org.au/product/as-nzs-4024-1603-2019) [S] |
| Isolation guideline, WA mining | On WorkSafe site, 2025 | Lockable isolation; manual must give the method | [WorkSafe](https://www.worksafe.wa.gov.au/system/files/documents/2025-02/MSH_G_IsolationofHazardousEnergies.pdf) [P] |
| AS/NZS 3000:2018, 3007:2013 | Current | Electrical; mine surface equipment | [3000](https://store.standards.org.au/product/as-nzs-3000-2018-amd-3-2023), [3007](https://store.standards.org.au/product/as-nzs-3007-2013) [S] |
| AS/NZS 3008.1.1:2025 | Applies to WA licence holders from 19 Jun 2026 | Cable sizing | [WA notice](https://www.wa.gov.au/government/announcements/updated-electrical-installation-standards-battery-systems-and-cable-selection) [P] |
| GEMS motor determination 2019 | In force | Surface motors must meet minimum efficiency | [determination](https://www.legislation.gov.au/F2019L00968/asmade/2019-07-09/text/original/epub/OEBPS/document_1/document_1.html) [P] |
| AS 1403-2004 | Listed current | Shaft design | [store](https://store.standards.org.au/product/as-1403-2004) [S] |
| ISO 281:2007 | Current | Bearing life | [ISO](https://www.iso.org/standard/80221.html) [S] |
| ISO 21940-11:2016 | Current | Balancing | [ISO](https://www.iso.org/standard/54074.html) [S] |
| ISO 10816-7:2009 | Current, to be replaced | Vibration limits | [ISO](https://www.iso.org/standard/41726.html) [S] |
| AS 4991-2004 | Pending revision | Lifting devices you supply | [store](https://store.standards.org.au/product/as-4991-2004) [S] |

## 7. Patents (first look, not legal clearance)

Status is as Google Patents shows it. No Australian register was checked, AusPat was not searched, and no classification search was done.

| Patent | Covers | Status shown |
|---|---|---|
| [US8790077](https://patents.google.com/patent/US8790077) (Weir) | Side liner turned and moved from outside to spread wear | Live, about 2031 [P] |
| [US9759224](https://patents.google.com/patent/US9759224) (Weir) | Threaded-ring side liner adjuster | Live, about 2030 [P] |
| [EP2894352B1](https://patents.google.com/patent/EP2894352B1/en) (Weir) | Related externally actuated liner | Live, about 2029 [P] |
| [US9057385](https://patents.google.com/patent/US9057385B2/en) (Weir) | Two-part liner with reinforced cutwater | Live, about 2029 [P] |
| [US8192155](https://patents.google.com/patent/US8192155) (Flowserve) | Two-stage partial-emission slurry pump with diffuser | Live, about 2031 [P] |
| [CN204163996U](https://patents.google.com/patent/CN204163996U/en) | Back-to-back slurry impellers in series | Expired [P] |
| [US3973871](https://patents.google.com/patent/US3973871) | Vertical two-impeller sump pump (has a lower bearing) | Expired [P] |
| [US4135852](https://patents.google.com/patent/US4135852A/en) | Stacked vortex stages slurry pump (flushed lower bearing) | Expired [P] |
| [US5238363](https://patents.google.com/patent/US5238363) | Cantilever vertical slurry pump with auger | Expired [P] |
| [US2890659](https://patents.google.com/patent/US2890659A) | Jets to stir settled solids | Expired [P] |
| [US7707925](https://patents.google.com/patent/US7707925), [US8336445](https://patents.google.com/patent/US8336445) (Weir) | Fluid-driven tube pump | Shown as lapsed [P] |
| [US3192860](https://patents.google.com/patent/US3192860) | Twin chambers with shuttled drive liquid | Expired [P] |

This was a first look only, not legal clearance. Some of these patents are live. Check properly before making or selling anything like this.

## 8. Prices

| Item | Figure | Source |
|---|---|---|
| WEG 37 kW IE3 motor | A$4,855 to 8,000 | [supplier](https://mnpelectrical.com.au/product/37kw-weg-w22-ie3-industrial/) [P, V] |
| 37 kW IP55 variable speed drive | A$14,452 ex GST | [DigiKey](https://www.digikey.com.au/en/products/detail/schneider-electric/ATV650D37N4EU/26844537) [P] |
| Duplex 2205 sheet | US$3.5 to 10.5 /kg, mid 2025, not Australian | [supplier](https://www.mwalloys.com/astm-a240-type-2205-sheet-price/) [P, V] |
| Rubber lining | A$80 to 250 /m2 supplied; 150 to 600 installed | [supplier](https://www.australianminingservices.com.au/products/wear-linings/rubber-linings/) [P, V] |
| Diesel terminal gate price, Perth | 212.2 c/L inc GST | [Mobil](https://www.mobil.com.au/en-au/commercial-fuels/terminal-gate) [P] |
| Diesel fuel tax credit | 53.7 c/L | [secondary source](https://marcos.com.au/fuel-tax-credit-rates-2026/) [P] |
| Genset fuel use | 0.264 to 0.311 L/kWh | [Ampol case study](https://ampol.com.au/-/media/files/ampol-au/your-vehicle/fuels-and-oils/fuels-case-studies/june-2023-updates/a---ampol-amplify-diesel-hd-roy-hill.ashx) [S] |
| Diesel power, fuel only | A$0.37 to 0.46 /kWh | [C from the three rows above] |
| WA gas price 2024-25 | A$7.45 /GJ | [WA statistics digest](https://www.wa.gov.au/system/files/2026-05/statistics_digest-2024-2025.pdf) [P] |

Not found: a 45 kW 4 pole motor price, any new slurry pump price, white iron or super duplex per kg, a WA fitter charge-out rate. Those are estimates in the parts list.
