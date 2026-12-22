# Replacing the proving ground

The owner is modelling a new one from Ford's Michigan Proving Ground (Bruce Township, Macomb County aerial, spring 2024).

## Taking the old one out
- `TC_OLD` in `src/app_template.html`: set to `false`. Try it first with `?pg=0` in the address (add it after `?world=kit`: `?world=kit&pg=0`).
- What goes: the 320 x 790 m pad and its test lanes, skidpad, brake strip, off-road lane, signs, driveway, the "Proving ground" start point and map place.
- What stays: the Kestrel off-road park (`ORP`). The certified truck scale moves to the Strata County Weigh Station.
- `tools/tests/`: `thill`, `tstab`, `twt`, `twt2`, `twt3`, `twx` drive the old course. Point them at the new one before deleting the old code.

## Size and place (measured off the aerial's 1 km scale bar: 2.64 m per pixel)
- The property is about 4.9 km east-west by 3.2 km north-south. The high-speed oval is about 3.2 x 1.5 km, the long straight about 4 km.
- The kit world runs x -3930..4220, y -7470..4060 m. Its largest empty rectangle is about 5.5 x 1.1 km, so the full-size site only fits beside the
  world (the east side, past x = 4300, where the old one is), with the ground (`WORLD`, `TERR`) extended to cover it.

## The model
- glTF binary (.glb), metres, +Y up, 1 unit = 1 m, real size, origin at the site's south-west corner at road level; X east, -Z north.
- Split into tiles or named parts (oval, straightaway, dynamics pad, handling loops, hills, buildings, trees), so they can be drawn and hidden by distance.
- Name driving surfaces for what they are: `road_`, `pad_`, `gravel_`, `cobble_`, `water_`. Trees as instances of a few trees. No aerial photo as a texture.
- Banking and hills must be in the mesh: the game drives on the surface it's given (`tools/import_site2.py`, floor layers per cell). At 0.5 m cells the whole
  property is about 63 million cells, far too many, so only roads and pads should be rasterised and the woods left to the game's own terrain.

## Decided: full size, streamed (22 Dec 2026). Not built yet
- Full size, beside the world on the east side. Nothing of it loads until the player gets near the gate or picks it as a start point.
- Cut into 500 m tiles by the importer (about 10 x 7). The modeller doesn't cut tiles: any pieces are fine as long as they all share one origin.
- Near tiles: full mesh plus drivable surface. Far tiles: one light, low-detail version of the whole site, so the oval is visible from across it.
- Surface data only for roads and pads. The tiles under and ahead of the car load first; if one isn't ready, the car must never fall through (hold the
  light version's height until it is).
- Fast travel there waits behind the loading screen until the first tiles are in. Leaving drops the tiles again (phones).
