# Mission Strata revamp plan

One big relaunch. All work happens on the `revamp` branch; `main` (the live site, currently on the
Version 43 "closed until further notice" screen) is untouched until the whole revamp ships as one new version.
Each stage below is playable on its own when it lands, so it can be tested on the branch build.

Owner's rules that still apply:
- **Keep the original car models.** Cars get better *rendering* (paint, glass, lights, shadows), not new meshes. No new cars from Claude.
- Buildings in the new world use the owner's own models; placeholders until they arrive (see `NEW_WORLD_PLAN.md`).

## Stage 1 · Graphics: lighting and car rendering (started)
- [x] Real sun shadows (shadow map around the player; cars, trees, poles, buildings). Settings > Graphics > Sun shadows.
- [x] Sky/ground ambient light instead of one flat ambient.
- [x] Clear-coat paint, glass and chrome reflect the sky and horizon (Fresnel).
- [x] Haze tinted by the sun; soft highlight roll-off.
- [x] Sky: deeper blue overhead, sunrise/sunset glow, the sun's disc, stars and the moon at night.
- [x] Grass colour variation (dry and lush patches, clumps up close); wet roads mirror the sky with puddles.
- [ ] Cascaded shadows: a second, wider shadow map for buildings far away (High/Ultra).
- [ ] Night: headlights and streetlights cast shadows; wet roads mirror lights.
- [ ] Car paint options: metallic flake, matte, pearl (uses the existing paint list).
- [ ] Brake lights/headlights glow (lens flare and bloom tuned per lamp).

## Stage 2 · Graphics: world surfaces and post effects
- Textured terrain (grass, dirt, gravel blending by slope and wear), road wetness puddles, tyre marks that stay.
- Building materials: window reflections, roughness, night interior lights.
- Colour grading per weather/time of day, better anti-aliasing (TAA on Ultra), screen-space reflections on wet roads (Ultra).
- Volumetric-looking fog banks, rain streaks on the windshield from inside the car, snow buildup.
- Performance budget check on Low/Medium after every change (`tools/tests/tcpu.js`, draw-call count).
- [x] Colour grading by time of day and weather (High/Ultra; Settings > Graphics > Colour grading).
- [x] Wet kit roads: darker, mirror the sky, long warm streaks from the streetlights at night.
- [x] Steep banks show earth and bare rock.

## Stage 3 · New world (see `NEW_WORLD_PLAN.md`)
Big city with river and bridges, second city, East Coast-style small town, farmland, the mountain,
proving ground, real 3D highway interchanges. Built region by region, each playable when it lands.

### Progress
- [x] Organic layout v2 (`tools/kitmaps/world3.py`, open with `?world=kit`): irregular six-sided freeway loop, a diamond on every side,
      downtown turned 12 degrees and split by a winding river between two irregular lakes (three kit bridges), curving connectors,
      two neighbourhoods inside the loop, a winding country loop with villages outside. `join()` links any two road ends with two
      circular arcs of bent kit straights. 1520 pieces, 0 bad joints, 0 open ends; tgr 0, tovl 0, twater 0, tkit 0.15 m, tai 0 stuck.
- [x] Animated water (wave trains, swell, ripples, Fresnel sky reflection, sun glints, rain).
- [x] Places brought across: the airport (County Rd 40 to Dingell and Rogell), the mall (Grand River Ave through it), the Fort St
      garage (its own block, kit driveways in and out), the car wash (downtown by the river), the service plaza (Woodward Ave south,
      kit aprons over the kerb), the city park (the block under Jefferson Ave), the proving ground (farmland east of County Rd 5,
      driveway in from it), dealers and gas stations (the lot builders). The parallel-parking street with chargers is now Park Ln in
      Parkside, a subdivision off Woodward Ave north (island-divided entrance, res2p ring with parking both sides, cul-de-sac).
- [x] Street names for kit roads (`kitNames`): straight-through edges chained into streets; I-38, downtown keeps the Westport names,
      arterials, County Rds, village streets, County Rd 40 by the airport, Park Ln / Parkside Dr.
- [x] Worksite pack imported (`tools/import_worksite.sh` -> `props/ws/`): Cat 320 excavator, Cat 950 loader, Cat CB13 roller, Cat AP655
      paver (they replace the old roadwork machines; the backhoe, on-road dump truck, generator and site office stay), Volvo A40 hauler
      (for off-road sites and the construction job), three boats, eight roadwork items. Machines are split at their joints (`WS_DEF`,
      `wsDraw(kind, M, pose)`: slew/boom/stick/bucket, lift/tilt, bed, hopper, wheel/drum roll) so they can be driven and worked later.
      Work-zone excavators dig and loaders lift on a loop; the utility trench has the pump, pipe, saw, rammer and real steel plates.
- [x] Boats (not driveable): cruise the river on the right and loop both lakes, U-turning before any bridge they can't fit under
      (street bridges leave ~1.1 m). `BOATS.br[i].open = true` (a raised drawbridge) lets them through once `boatsBuild()` is rerun:
      that's the hook for the owner's drawbridge. Positions are a function of the clock (same for every player).
- [x] River and lakes dug to a proper bed (hills used to poke up through the water inside the river).
- [x] Drawbridge (owner's Chicago-style double-leaf bascule, `tools/import_drawbridge.sh` -> `props/db/`) on Woodward Ave over the
      Harbor River. The kit lays a hidden straight (`!x`) for traffic and physics; the game draws the model, its leaves (72 deg), barrier
      arms, sidewalk gates and flashing lenses from the old DBR cycle (bells, gates, lift, hold, lower), every 8 minutes on the real clock.
      Gate stop lines, leaf physics (a gap past the tips) and AI stops are the DBR code. One boat waits 150 m off and goes through each lift.
- [x] Town welcome signs in the kit world: one on each road out of downtown (they were going on every block edge, one in the river).
- [ ] Start points (Spawn menu) other than downtown; the Jefferson Ave drawbridge (no lifting bridge in the kit world yet).
- [x] New test `tcoll.js`: obstacles standing on a road's driving surface (0 outside work zones and the airport deck's columns).
- [x] Full road kit received (473 pieces). The 47 pieces in use are byte-identical to it (the fixed versions). River crossings now use
      `bridge_river_city4_144` / `city2_144` (street-level steel girder bridges) instead of overpass decks with 7 m ramps.
- [x] Freeway merges: ramp paths traced from the kit pieces' pavement (they cut across the gore before).
- [x] Bent kit straights are sliced before bending (they drew as straight chords: up to 14 m off on tight bends, kinks on the freeway).
- [x] Builders keep off the kit's real pavement: per-road kit widths (kw) and boxes round junctions / terminals / merges / bridges (ex);
      footprints checked all the way round, not just at the corners. World bounds follow the layout. Drives start downtown.
- [x] Five footbridges over I-38 (walkable: stairs, deck, railings; piers kept off the lanes, `tcoll` 0).
- [x] Strata Peak: a wooded mountain west of the country loop, Strata Peak Rd climbs it in switchbacks (kit rise and hairpin pieces), land baked to fit (`MTN`).
- [x] Passing zones (kit RURAL2P) on two country-loop stretches; AI and FSD overtake there (test `tpass.js`).
- [x] Strata Railroad: the train runs a 19.8 km loop between the freeway and the country loop with six level crossings (`RAILK`, test `trail.js`).
- [x] Maple Grove suburb (3 x 3 residential grid with cul-de-sacs) off Woodward Ave north.
- [x] Clinton River: in from the north-east edge under County Rd 1, the railroad and I-38 into Clinton Lake. Kit roads over water get
      a girder bridge built round them (`abrBuild`: deck, girders, parapets with colliders, piers to the bed); the railroad stays level.
- [x] Full cloverleaf on the east side (replaces that diamond), built from modular pieces so every lane has a path: I-38 rises 7 m over
      M-59 (a short four-lane barrier-median freeway) on a weaving section, four graded loop ramps (60 m corners, 25 mph) and four outer
      ramps (40 mph); M-59 weaves between its loops too. Elevated stretches stand on decks with parapets and piers (`abrBuild`, kept off
      the road below). M-59 hands over to 60 m of the game's own road and a five-lane street at each end (no U-turns there); the railroad
      bulges round its outer end. Layout: `cloverleaf()` in `tools/kitmaps/world3.py`; weave / fwy2b ramp paths in `kit_map.py` (`RAMPJ`).
      Test `tclover.js` (cars through loops and ramps, overlaps, stuck, height off the deck).
- [ ] Not done: stack / DDI / turbine (the `ix*` pieces are single meshes with no lane paths for the AI).
- [x] Small town (Millbrook) and second city (Lakeport).

### Road rules (owner's requirement, checked on every region before it lands)
Every road is built from the road kit with a layout script in `tools/kit_map.py` (pieces snap at their connectors), never drawn freehand.
A region doesn't land until all of these pass:
- **Perfect connections:** `kit_map.py` reports **0 bad joints** (every joint within 2 cm / 0.5°, same road profile) and **0 open ends**.
- **No overlaps:** `tools/tests/tovl.js` finds **0** places where one road's pavement lies on another road's at the same level (away from a shared junction).
- **No grass in the road:** `tools/tests/tgr.js` reports **bad 0**.
- **Nothing standing in the road:** `tools/tests/tkitclr.js` lists **no** building, pole, sign or lot on the kit surface (driveway aprons meet the road by design).
- **Merges:** `tools/tests/tmerge.js`: ramp cars never inside the through lanes, no sideways jumps.
- **Ground follows the kit:** `tools/tests/tkit.js` worst gap under 0.2 m on every ramp and overpass.
- AI traffic: `tools/tests/tai.js` 0 stuck in 5 minutes.
- **No road in the water:** `tools/tests/twater.js` reports **0** (except over a kit bridge span).

## Stage 4 · Working city systems
### Power grid
- Real poles and lines along roads, substations, transformers. Every streetlight, traffic light, building, gas pump and EV charger is fed by a circuit.
- Outages: a crash into a pole, a storm, ice, or a tree falling on a line knocks a circuit out. Traffic lights go dark (AI treats them as all-way stops), streetlights and buildings go dark, chargers and pumps stop.
- Downed lines lie in the road and spark; driving over them is dangerous.
### Underground pipes
- Water, gas and sewer mains under the roads, laid out per street; hydrants, manholes and valve covers sit on top of them.
- Breaks happen (age, freezing, construction mistakes): a water main break floods the street and undermines the road, a gas leak closes the block.
- Crews dig them up: cut the asphalt, excavate a trench, expose the pipe, repair it, backfill, patch the road. The patch stays visible.
### Weather that affects things
- Already in: rain, snow, fog, storm, blizzard, wet/snowy grip. Adding: ice on bridges first, black ice at night, standing water and hydroplaning, flooding of low crossings, wind pushing tall trucks and trailers, hail dents, visibility for AI drivers, school closures/traffic changes, snow plows and salt trucks out in snow, outages from storms (power grid above).

### Progress
- [x] Power grid (`PWR`, test `tpwr.js`): poles and wires on every kit street, 7 substations, transformers, insulators. Storms, ice and pole knock-downs trip circuits: signals go dark (all-way stop), streetlights off, pumps and chargers stop, downed lines spark and jolt. A crew restores it.
- [x] Pipes (`UCUT`, test `tucut.js`): water/gas main breaks (twice as often in a freeze), crew phases break, cones, saw, dig, repair, backfill, pave; flood is slippery; patches saved for good; hydrants on kerbed streets gush when hit.
- [x] Weather: kit bridges and overpass decks freeze first (black ice); hail in warm storms dents panels unless under cover.
- [ ] Hydroplaning in standing water, wind on tall trucks, plows and salt trucks.

## Stage 5 · Jobs (realistic) and drivable work vehicles
Current gig jobs (delivery, food, packages, rideshare, valet) get reworked, and new careers are added. Each job has real steps, tools and pay, and you level up in it.
- **Construction:** drive the excavator, backhoe, wheel loader, dump truck, road roller, paver (the `rwv_*` models) with working arms/buckets/drums. Dig trenches (ties to pipes), load dump trucks, pave and roll roads, set up work zones with cones and flaggers.
- **Utility lineworker:** bucket truck, restore outages (ties to the power grid), replace poles after crashes.
- **Water/gas crew:** find leaks, dig up and repair mains (ties to the pipes).
- **Semi truck freight:** pick up trailers at warehouses, back into docks, weigh stations, route planning, delivery deadlines, hours of service, fuel stops. Uses the existing semis.
- **Tow truck:** clear crashes and broken-down cars (AI crashes and player breakdowns), impound lot.
- **Snow plow / salt truck:** clear routes in winter storms.
- **City bus, garbage truck, street sweeper:** fixed routes with stops.
- Existing gig jobs made more realistic: ratings, tips, traffic-dependent timing, package sizes that need the right vehicle.

### Progress
- [x] Construction machines you operate (`MACH`, test `tmach.js`): Strata Earthworks yard with the excavator, A40 hauler, loader, roller, paver; dig, load, tip, $45 a bucket; touch buttons on phones.
- [x] Drivable semi tractor (Freightliner Cascadia day cab, Work Trucks > Semi Trucks).
- [x] Gigs (tests `tsemi.js`, `tjobs.js`): Strata Freight Lines (hook a loaded 53-ft trailer at one freight terminal, back it into a dock door at the other, +$35 for a clean dock), line crew (restore an outage), water crew (run a main-break job), earthworks (haul N buckets).
- [x] Two freight terminals in the kit world (warehouse, 8 dock doors, staging row, paved yard).
- [x] Garbage routes (Strata Sanitation) and street cleaning (sweeper); careers: a level per service, +5% pay a level; semi loads have a delivery deadline (+$40 on time, −20% late).
- [x] (already in) tow, repo, roadside, plow gigs; AI plows in snow; crosswind on tall vehicles.
- [x] Drivable city bus (windows made glass by `tools/bus_glass.py`) and Strata Transit bus routes; the Strata County Weigh Station on semi runs; paved access drives to the terminals, yard and weigh station.

## Stage 6 · New UI
- Redesigned HUD, menus, map, phone, garage and dealer; one consistent style for PC and phone.
- Job board and career progress screens; an outage/road-closure map layer.
- Clean first-time flow: start screen, choose car, tutorial drive.

## Release
1. Everything on `revamp`, tested per CLAUDE.md (assist tests, traffic, freeway, park assist, CPU cost, screenshots).
2. Merge to `main`, bump `APP_VER` (save reset is expected for a relaunch), changelog "Version N · The Revamp", `maint.sh off N`.
3. Announce in #strata-news.
