# Mission Strata (formerly Strata Test Drive) — notes for Claude

A realistic driving simulator in one HTML page, hosted on GitHub Pages:
https://exclusive2knight.github.io/Strata-Test-Drive/

## Layout

- `src/app_template.html` — **the game source**. All HTML, CSS and JS live here. Edit this, never `index.html`.
- `src/mesh_data.js` — built-in meshes, spliced in at `/*MESH_DATA*/`.
- `build.py` — builds `dev.html` (readable, for tests; not committed) from `src/`, then runs `tools/protect.py` to make the published builds: `index.html` (minified, site-locked to exclusive2knight.github.io; GitHub Pages serves it) and `dist/artifact.html` (minified, no lock; published to the private Claude artifact; not committed). Run `python3 build.py` after every edit.
- `LICENSE` — all rights reserved. Never publish a readable build.
- `models/<key>.json` — one file per car model, fetched on demand.
- `acc_out/*.json` — people, animals and accessories (rigid-part skinned characters with `anims`).
- `sounds/` — audio.
- `autobrowser/` — the AutoBrowser package (carmakers' websites, the `dist/` of AutoBrowser_US_Source.zip, minus `qa/`). The phone's Safari/Chrome app shows it on the phone screen (`WEB`, `abOpen`; one iframe `#abFr` laid over the app area by `abSync`, never re-created); its "Use this build" sends the car to `abApply`, which maps it through `AB_MAP` (website model → game model group), picks the closest trim and colour and opens the game's own configurator to buy it with game money. Only works where it's served from the same origin (GitHub Pages, the local server), so the artifact build hides the app.
- `src/phone/` — the new phone apps (the user's Mission_Strata_Phone_Apps package: `core.js` state + rules, `runtime.js`, `apps.js` screens, `events.js`, `styles.css`; game edits are marked "game edit"/"game hooks"). `tools/build_phone.py` (run by `build.py`) wraps them into `src/phone/bundle.gen.js` (scoped CSS `PH2_CSS` + `PH2_MAKE`), spliced into the game at `/*PHONE_APPS*/`: the code runs inside the phone itself (no iframe, no separate page) in a shadow root on `#npHost`, put in the app area by `ph2Place` after each phone render and scaled by `ph2Fit`. `PH2_APPS` maps every game phone app to its new app. For the game systems (Northline bank, Stocks, Gig Jobs, Auction, Lottery, Uber, Rent-A-Car, Garage, App Store, Google, the three map apps, Safari) `ph2Gx(k)` puts the game's data in `model.gx` and `src/phone/game_apps.js` draws it in the package's style; their buttons send `game.act {a,v}` (run through the old `phAct` actions) or `game.form`. The live map canvas (`#phMap`), the AutoBrowser slot (`.pWebSlot`) and Google's result pages stay real game elements in `#npHost`'s light DOM, shown through `<slot name="g">` (`ph2Slot`); the game pushes its data with `ph2Proj()` and handles every action in `ph2Act` (anything it doesn't handle runs the app's own `StrataCore.apply`, and money it moves comes out of game cash). Phone-only data is saved in `strata.phone2`. 
- Phone service: `docs/phone_service.sql` (run in Supabase) gives players a (555) number from a carrier (`CELL_CO`, the Cellular app, billed every 30 game days in `cellBill`) and server texts (`phone_send`/`phone_inbox`, polled by `cellPoll`) that arrive even when the other player is offline. Car insurance is required to drive your own car (`insNeed` in `shiftTo`). Calls between players (voice, or video as FaceTime / Google Meet) are WebRTC between the two browsers (`RTC`, `rtcCall`/`rtcAccept`/`rtcHang`, polled by `rtcPoll`), signalled through `phone_call_*` in the same SQL file; public STUN only, no relay. Microphone, camera, contacts, location and messages need the player's OK first (`PERM`, `permAsk`, Settings › Privacy). Voice assistants (`vaStart` on the "va" key, ' by default, `vaDo` parses the command; Siri / Google Assistant on CarPlay / Android Auto, else the car's own by brand) use the browser's speech recognition. Weather "Live" (the default) follows the real weather in southeast Michigan from Open-Meteo (`WXL`, `wxLiveFetch`).
- `access.txt` — who can open the revamp test build (https://exclusive2knight.github.io/Mission-Strata/, the `test` remote): one line per tester, the SHA-256 of `strata-access:<discord username lowercased>:<CODE>` then `u:` + the first 10 hex of the SHA-256 of the username. The gate (`<script data-rv>` in the template, only on /Mission-Strata/) fetches it on every load. To add a tester: make a random 8-character code from `ABCDEFGHJKMNPQRSTUVWXYZ23456789` (shown as XXXX-XXXX), append the line, push it to both `revamp` and the test site. Delete the line to lock someone out. When pushing a snapshot to the test site, keep the test repo's `access.txt` if it differs. Once `DC` (Discord client ID, server ID, tester role ID) is filled in at the top of that gate script, the test build switches to "Log in with Discord" (implicit OAuth, scopes `identify guilds.members.read`, redirect = the page address) and lets in only server members with that role; `access.txt` is then unused.
- `props/mpg/` — the full-size Michigan Proving Ground (streamed tiles, made by `tools/import_mpg.py`; `MPG`/`mpg*` in the template). Read `docs/PROVING_GROUND.md`. The old course is behind `?pg=1`.
- `docs/CARS.md` — every car with its current data and research status. `docs/RESEARCH_PLAN.md` — what still needs research and the data formats.
- `tools/` — test and screenshot tools (see below). `tools/research/` holds the raw research JSON behind the drive-mode (`DMODES`) and suspension (`SUSR`) tables that are embedded in the template.

## Workflow for every change

0. Before starting work on an update: `sh tools/maint.sh on` (players see the yellow "Under maintenance" screen; it expires on its own after 40 minutes, so a session that ends early never leaves the game locked).
1. Edit `src/app_template.html`.
2. `python3 build.py`, then syntax-check the game script:
   `python3 -c "import re;open('/tmp/c.js','w').write(max(re.findall(r'<script>(.*?)</script>',open('dev.html').read(),re.S),key=len))" && node --check /tmp/c.js`
3. Test (below). Look at screenshots for anything visual.
4. Release:
   - Add a changelog entry: in the "What's new" panel, the newest version gets an `<h2>Version N · title</h2>` header, and the previous header becomes `<h4 class="old">…</h4>` inside the same `.nb` block.
   - Bump `const APP_VER="N"` (this resets players' saved games; that's expected).
   - If models/props/acc_out/sounds changed: commit those files FIRST, then run `python3 build.py` (the artifact build pins its jsDelivr model/prop URLs to the last commit that touched them; `@main` is cached for hours), then commit the build, and push both.
   - `sh tools/maint.sh off N` (N = the new APP_VER; turns maintenance off and tells older open copies to reload), then commit and push to `main`. GitHub Pages updates the site in a minute or two.
   - Hotfix without a save reset: keep `APP_VER`, bump `BUILD_VER` and set `"build"` in `maint.json` to it, so open copies get the "A new version is out" bar.
5. Write changelog text in plain, specific words for a player (what changed and what they'll notice).

## Testing

- `sh tools/serve.sh` serves the repo at http://127.0.0.1:8765 (the tools load `dev.html`; the locked `index.html` refuses to run on localhost) (needs Python; Playwright + Chromium for the tools).
- `python3 tools/run.py tools/tests/<test>.js` runs a JS test in headless Chromium. `tests/h.js` gives `SIM(seconds, fn)` / `SIMSTEP(dt)` to step the game without rendering, and a `hits` crash counter.
  - `t_all.js` driver assists (ACC, Pilot, LKA, AEB, BSM) · `tai.js` 5-minute AI traffic (overlaps / stuck) · `tfw.js` freeway and overpasses · `tgr.js` grass poking through roads (should be 0) · `pa1-5.js` park assist in the garage, lots, parallel, chargers · `thill.js` proving-ground hills and rails · `tev.js` plug-in battery modes · `tstab.js` suspension roll/ride per car · `tcpu.js` per-frame CPU cost. Revamp (run with `Q="?world=kit"`): `tgr` `tcoll` `tovl` `tkitclr` `twater` `tai` `tpwr` `tucut` `tmach` `tsemi` `tjobs` `tpass` `trail` `tsurf` `tramp` (on-ramp merge speed, freeway flow, keep-right lane split) `tdrift` (stopped cars must not move) `tyaw` (cars turning smoothly, no sliding round corners) `tspace` (freeway following gaps, side-by-side driving, horns) `thorn` (traffic-horn setting) `tfac` (rest area, weigh station, toll ramps).
  - Long simulations are slow in headless Chromium: keep sims short (≤ 20 s) and run several tests in parallel.
- `tools/shots/` — screenshot scripts: `multi.py out_prefix '[["name","x,y,heading","yaw,pitch,dist",cam,"extraJS"],…]'`, `hud.py 0|1` (PC / phone HUD), `set.py tabs` (settings), `glstat.py scenario` (draw calls and triangles per frame).

## Things to know about the code

- The revamp world (kit map) is the live default since v44: `KITW` is true unless `?world=old`. The closed screen is switched by `SHUT` near the end of the template. A `<ul>` directly after the newest `newsVer` header is what the Discord bot posts in #strata-news, so keep the newest notes in one list.
- World: road graph `EDGES`/`NODES`, `groundAt(x,y)` gives the drivable height (picks the floor nearest `GREF` in multi-level places), `collAdd` registers obstacles (`COLL_KEEP` keeps proving-ground colliders across `collReset`).
- Garage on Fort St is a 2-bay double-threaded helix: `GAR`, `garZ(bay,n,x)`, `garStalls()`.
- Car physics: `physics(dt)` — tyres, 4-corner suspension from `TRIMS[k].sus` (derived from `SUSR` by `susDerive`), anti-roll sized from a target roll gradient. Drive modes: `DMODES` → `dmApply()`; EV / battery modes `T.eModes`.
- Driver assists per brand: `adp()` returns the current trim's real-system profile (speed windows for lane keeping, lane centring, lane changes, ESA, emergency lane keeping and AEB; stop & go resume time; hands-off timings and what happens next). `assist(dt)` reads it as `PF`. Scenario test: `tools/tests/tadas.js`.
- AI traffic: `updateTraffic`, IDM following, `aiVsPlayer` (horn, high beams, passing, brake checks), `aiSusp`.
- Rendering: big static meshes are tiled and frustum/distance culled (`meshChunked`, `CULL`); graphics tiers in `GQ` (lowest/low/medium/high) with an fps cap.
- Textured models: `tools/import_tmodel.py` (vehicles, e.g. the semi trucks in `props/semi/`) and `tools/import_site2.py` (driveable buildings in `props/site/`: floor layers per cell + wall boxes). Shared walker `tools/glbscene.py`. In the game: `txLoad`/`txDraw`, `SEMI` (`semiTick`, `semiDraw`, the 555-0100 line `HOT`), `SITES` (`siteGround` picks the floor layer nearest your height, `siteHole` cuts the land over ramp openings).
- Road kit look (`props/kitold.json`): after changing roads in `buildNet2`, re-export with `tools/export_net.js` (keep the old `M` list of merge pieces) into `tools/kitmaps/oldnet.json`, then `python3 tools/kit_map.py /path/to/roadkit tools/kitmaps/oldmap.py props/kitold.json` (about 6 minutes).
- The game also runs as a Claude artifact; `window.claude` multiplayer code is skipped when it isn't available, so the GitHub version just has no online players.
- Per-model fixes without editing the model files: `MODEL_POST` (after load: `meshRepaint` gives connected pieces another material), `MAT_KEY` (materials per frame, gets `lit`), `CAB_X` (missing interior parts, e.g. the 2019 RAV4 shift lever), `LAMP_OWN` (no painted blinker zones), keyed by the first 7 letters of the model name. `K.steerT` is the steering column tilt, measured from the rim.
