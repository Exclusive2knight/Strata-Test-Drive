# The proving ground

Full-size model of Ford's Michigan Proving Ground, made by the owner (`Ford_MPG_Mission_Strata_1.zip`), 5.4 x 3.6 km, streamed.

## Files (`props/mpg/`, all made by `python3 tools/import_mpg.py /path/to/MPG`; never edit by hand)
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
- Start points `MPG_ST` (from the package's spawns.json). No speed limits, no traffic, a fence round the edge.
- `?mpg=0` turns it off. Test: `Q="?world=kit" python3 tools/run.py tools/tests/tmpg.js`.

## Not done
- No road joins it to the county: you get there from a start point or the map. The nearest county road is at (3853, -1263); the site's own south entrance is Fisher Road at site X -473, Z 1614. Navigation refuses routes in or out.
- No AI traffic or lane data on its roads, so lane keeping and Pilot features have nothing to follow there. The package's centerlines.csv could give both.

## The old course
Off since `TC_OLD=false`. `?pg=1` brings it back for the old tests (`thill`, `tstab`, `twt`, `twt2`, `twt3`, `twx`: run them with `Q="?world=kit&pg=1"`). The certified scale is at the Strata County Weigh Station.
