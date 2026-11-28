# Adding a vehicle or a part

## A vehicle

1. Add the trim to the game as usual (`src/app_template.html`), then refresh the list the weights pipeline reads:
   add an entry for it to `tools/weights/trims.json` (key, name, group, model, the game's mass in kg, kW, tank in L, hybrid/phev/ice flags), copying a sibling's entry.
2. Research it: the maker's spec page first, then KBB, Edmunds or Cars.com for that exact trim. Add a line to the brand's research file with the compact appender:

   ```
   echo '["^my_trim_key$", {"curb": 4120, "fr": [2410, 1710], "gvwr": 5480, "payload": 1360, "tow": 5000, "tank": 18.5},
          "M", "Toyota", "https://www.toyota.com/...", "XLE AWD"]' | python3 tools/weights/add.py tools/weights/research/12_toyota.json
   ```

   `M` = from manufacturer (only with the maker's page as the URL), `T` = from third-party source (name it), `E` = estimated (the note must name the sibling, like `sibling: 2026 RAV4 XLE AWD (Toyota: 3,620 lb) + 120 lb for the bigger battery`). Unpublished values: write `not found` in the note and give the sibling's value as an estimate. If sources disagree, add `"conflict": "curb_weight_lb: Toyota 4,120 (primary) / KBB 4,065 https://..."`.
3. `python3 tools/weights/build.py`, then `python3 tools/weights/test_data.py` (tests 1-4 must pass), then `python3 build.py`.
4. Anything not researched falls back to the class defaults in `tools/weights/build.py` (`TYP`, `FRONT`, `LI_CLASS`); check `klass()` puts the new vehicle in the right class.

## A part

Parts that change weight live in `WT_PARTS` in `src/app_template.html`:

```
mypart:{n:"Name in the shop",lb:+60,x:0.9,z:0.6,p:900,fit:T=>isTruckT(T),d:"What it does, and its drawback"}
```

- `lb`: weight in lb, negative for a lighter part.
- `x`: where it sits, as a share of the wheelbase behind the front axle (0 = front axle, 1 = rear axle, below 0 = ahead of the front axle).
- `z`: its height in m, or `"roof"`.
- `p`: price in dollars; `fit`: which vehicles can take it.

It appears in the shop's tune list and is counted by `wtTick` once fitted. A part with a side effect (like `lift` raising the CG or `wr2` taking out the rear seats) also needs a line in `wtPartsRefresh()`.
