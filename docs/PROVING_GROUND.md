# The proving ground

Full-size model of Ford's Michigan Proving Ground, made by the owner (`Ford_MPG_Mission_Strata_1.zip`), 5.4 x 3.6 km, streamed.

## Files (`props/mpg/`, all made by `python3 tools/import_mpg.py /path/to/MPG /path/to/MPG_Signs_V2`; never edit by hand)
- `site.json`: materials, the light version of every tile (30 m ground with woods as a raised canopy, road ribbons, building blocks), 10 m height grid, lakes. `map.json`: road lines for the maps.
- `surf.json`: every triangle the tyres touch (the package's wheel mesh) with a kind: 0 paved, 1 concrete, 2 gravel / trail, 3 rough, 4 wet pad.
- `t_<i>_<j>.json`: 12 x 8 tiles of 450 m: full meshes, trees, solid boxes (rails, buildings, sign posts).
- The zip's aerial photo isn't shipped or copied: its README says to check the imagery terms before redistributing. Only a 12 m woods / grass / bare mask is used to pick the game's own land colours.
- Where two surfaces overlap at the same height the lesser one is pushed 7 cm under the better one (`dip`), or they show through each other in teeth.

## In the game (`MPG`, search for `mpgGround`)
- Middle of the site at game (7900, -1500), its height 0 at 45 m. Site X = x - cx, Z = cy - y.
- `mpgGround`: wheel surface (highest one that isn't above you, so the underpass and the oval deck over it both work), then lakes, then the drawn land of a loaded tile, then the 10 m grid. The wheel surfaces are loaded whole, so a tile that is late can't drop the car.
- `mpgTick`: loads tiles within 460-760 m (by graphics quality), judged from where the car is and where it will be in 6 s; drops them 260 m further out. `mpgWork` uploads 3 ms a frame.
- `mpgHold`: after a spawn there the car waits behind a loading card until the ground is in.
- Start points `MPG_ST` (from the package's spawns.json). No speed limits, no traffic, a fence round the edge with a gap at the road in.
- `?mpg=0` turns it off. Test: `Q="?world=kit" python3 tools/run.py tools/tests/tmpg.js`.

## The signs (`MPG_Signs_V2`, the owner's pack)
- 123 placed signs from the pack's combined model replace the map's built-in group 15; leaving the second path out brings the old ones back, never both. Atlas: `signs.jpg` (4096) or `signs_2k.jpg` (phones, low graphics).
- Solid parts are boxes for each plate and post. The pack is laid out for the V2 map; this map's test-lane pad is higher, so the importer lifts posted signs that would be under a surface (15 of them) onto it.

## The road in
- `MPG_RD` / `mpgNet`: Proving Ground Rd, 5 km, a real graph edge pair off County Rd 1 at (3437, -2421) to the south end of the site's Fisher Road. Traffic and navigation use it. A route to any proving-ground place ends at the entrance.
- `mpgRdZ` is its climb; `mpgOut` / `mpgLand` / `mpgRoadside` are the land, verges and trees round the site. If the line changes: `Q="?world=kit" python3 tools/run.py tools/tests/mpg_road.js | head -1 > tools/mpg_road.json`, then run the importer again.
- The importer also fills the land under pads that had air below them (`RAISE`).

## Not done
- No traffic or lane data on the site's own roads, so lane keeping and Pilot features have nothing to follow there. The package's centerlines.csv could give both.

## The old course
Off since `TC_OLD=false`. `?pg=1` brings it back for the old tests (`thill`, `tstab`, `twt`, `twt2`, `twt3`, `twx`: run them with `Q="?world=kit&pg=1"`). The certified scale is at the Strata County Weigh Station.
