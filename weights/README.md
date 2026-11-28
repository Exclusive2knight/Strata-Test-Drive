# Vehicle weights

Every trim in the game has a weight profile. The data is built by `python3 tools/weights/build.py` (run it before `python3 build.py`, which splices `props/weights.json` into the game).

| File | What it is |
|---|---|
| `weights/vehicle_weights.csv` | One row per trim: the spec-sheet numbers, sources, confidence and notes |
| `weights/mass/<id>.json` | One file per trim: every value with its tag, source, URL and note, the mass breakdown, CG, inertias, unsprung weight, tire rating |
| `weights/REVIEW.md` | The review lists: conflicts, not-found values, estimates |
| `weights/review.json` | The same lists as data (every estimate with its reasoning) |
| `props/weights.json` | The game's compact copy (US units; the game converts to SI once at load in `wtProf`) |
| `tools/weights/research/NN_brand.json` | The research: what each source said, per trim |

Every value is tagged `from manufacturer` (only with the maker's own page as its URL), `from third-party source` (the source is named: KBB, Edmunds, Cars.com, Car and Driver, MotorTrend, the maker's media site), `estimated for this class` (the note names the sibling or the rule), or `typical`.

## Fields

| Field | Unit | Where it comes from |
|---|---|---|
| `curb_weight_lb` | lb | Maker's spec page, else KBB / Edmunds / Cars.com for that exact trim, else the nearest published sibling (same platform, body, powertrain) adjusted for known differences (AWD about +150 lb, a bigger engine or battery) and tagged estimated |
| `front_curb_lb`, `rear_curb_lb` | lb | Published axle weights where a maker lists them (GM, Ford Super Duty, Ram), else the class's typical front share for the layout (FWD car 61%, pickup 58%, HD diesel pickup 63%, mid-engine 41%...) |
| `gvwr_lb` | lb | Maker's spec page (often on the door-jamb label data for trucks), else curb + researched payload, else curb + the class's typical payload |
| `front_gawr_lb`, `rear_gawr_lb` | lb | Maker (trucks and vans publish them), else estimated from the GVWR with the class's usual margins |
| `payload_lb` | lb | Maker, else GVWR − curb |
| `tow_lb`, `gcwr_lb`, `tongue_lb` | lb | Maker's towing guide (Ford, GM, Ram, Toyota publish them), else the class's typical rating; tongue limit is 10% of the conventional tow rating unless published |
| `tank_gal` | gal | Maker's spec page |
| `battery_lb` | lb | Published pack weight where it exists, else kWh × 13 lb/kWh (pack-level about 170 Wh/kg) |
| `battery_kwh` | kWh | Maker |
| `cg_height_in` | in | Computed from the mass breakdown with typical component heights for the class and the wheel radius from the game's 3D model |
| `fuel_type` | — | Maker |
| `tire`, `tire_load_index`, `tire_max_load_lb`, `tire_ref_psi` | —, —, lb, psi | The tire size from the maker's page where researched (the load index is read from it); otherwise the class's typical original-equipment load index. Max load from the Tire & Rim Association load-index table, at 35 psi (standard-load P-metric) or 80 psi (LT load range E) |
| `breakdown` | lb | Typical component weights for the class and powertrain (engine, transmission or motors, battery, fuel and fluids, interior, wheels and tires, brakes, suspension); the body and frame take what's left, so the parts sum to the curb weight |
| `unsprung_front_corner_lb`, `unsprung_rear_corner_lb` | lb | Wheel, tire, brake and part of the suspension per corner; a solid rear axle puts its housing in the rear |
| `inertia_yaw_lb_ft2`, `inertia_pitch_lb_ft2`, `inertia_roll_lb_ft2` | lb·ft² | A uniform box over the body's length, width and height, scaled by the curb weight |
| `length_in`, `track_in`, `wheelbase_in` | in | The game's 3D model of the car |

Fuel weights: gasoline 6.1 lb/gal, diesel 7.1 lb/gal (EIA / ASTM ranges 6.0-6.3 and 7.0-7.2), DEF 9.0 lb/gal. The curb weight already includes a full tank; the game subtracts what has been burned.

## In the game

- `wtProf(key)` converts a profile to SI. `wtApply()` sets each trim's mass, front share and CG height before the suspension is sized.
- `wtTick()` adds every load as a point mass (driver, passengers at their seats, cargo where you put it, roof, fuel burned off, work loads, part weights, mud, snow, the trailer's tongue) and returns the total mass; the physics uses its axle loads, CG height, pitch/roll/yaw inertias and the static stability factor.
- Heavy trucks: `htAxles()` gives steer, drive and trailer tandem loads from tractor tare, trailer tare and cargo, with the tandem slide (`kt`) and fifth wheel (`fw`); `HT_LIM` holds the federal limits (23 U.S.C. 127 / 23 CFR 658.17: 80,000 lb gross, 34,000 lb tandem, 20,000 lb single). `htSlideFor()` finds a legal slide; AI semis get a random legal load in `htAssign()`.
- The certified scale is in the middle of the proving-ground skidpad. Stop on it for 1.5 s for a ticket. `SCALE.on(fn)` receives every ticket (the weigh-station hook); `scaleTicketRig(htAxles(...))` makes a ticket for any rig.
- Collisions use the real masses (`WT.M`, `WT.Iz`, AI `mdlMass` + their load, a semi's gross); `hitResponse` returns `sev`, the damage factor from the mass ratio.

See `weights/ADDING.md` to add a vehicle or a part.
