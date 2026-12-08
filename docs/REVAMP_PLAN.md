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
- [ ] Cascaded shadows: a second, wider shadow map for buildings far away (High/Ultra).
- [ ] Night: headlights and streetlights cast shadows; wet roads mirror lights.
- [ ] Better sky: physically based scattering (blue overhead, warm sunsets), sun disc, stars and moon at night.
- [ ] Car paint options: metallic flake, matte, pearl (uses the existing paint list).
- [ ] Brake lights/headlights glow (lens flare and bloom tuned per lamp).

## Stage 2 · Graphics: world surfaces and post effects
- Textured terrain (grass, dirt, gravel blending by slope and wear), road wetness puddles, tyre marks that stay.
- Building materials: window reflections, roughness, night interior lights.
- Colour grading per weather/time of day, better anti-aliasing (TAA on Ultra), screen-space reflections on wet roads (Ultra).
- Volumetric-looking fog banks, rain streaks on the windshield from inside the car, snow buildup.
- Performance budget check on Low/Medium after every change (`tools/tests/tcpu.js`, draw-call count).

## Stage 3 · New world (see `NEW_WORLD_PLAN.md`)
Big city with river and bridges, second city, East Coast-style small town, farmland, the mountain,
proving ground, real 3D highway interchanges. Built region by region, each playable when it lands.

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

## Stage 6 · New UI
- Redesigned HUD, menus, map, phone, garage and dealer; one consistent style for PC and phone.
- Job board and career progress screens; an outage/road-closure map layer.
- Clean first-time flow: start screen, choose car, tutorial drive.

## Release
1. Everything on `revamp`, tested per CLAUDE.md (assist tests, traffic, freeway, park assist, CPU cost, screenshots).
2. Merge to `main`, bump `APP_VER` (save reset is expected for a relaunch), changelog "Version N · The Revamp", `maint.sh off N`.
3. Announce in #strata-news.
