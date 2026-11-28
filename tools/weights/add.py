"""Append researched rows to a research file in a compact form:
   python3 tools/weights/add.py FILE <<'J'
   [["^key$", {"curb":3188, "fr":62, "tank":12.4, "tire":"...", "gvwr":..., "payload":..., "tow":..., "gcwr":..., "front":..., "rear":..., "kwh":...}, "M|T|E", "source name", "url", "note"], ...]
   J
   fr = front % (or front/rear lb via front+rear). M = from manufacturer, T = from third-party source, E = estimated (name the sibling in the note)."""
import json, sys, os
TAG = {"M": "from manufacturer", "T": "from third-party source", "E": "estimated for this class"}
f = sys.argv[1]; out = json.load(open(f)) if os.path.exists(f) else []
for m, d, t, src, url, note in json.load(sys.stdin):
    tg = TAG[t]; F = {}; v = lambda x, n="": [x, tg, src, url, n or note]
    c = d.get("curb")
    if c: F["curb_weight_lb"] = v(c)
    if "front" in d: F["front_curb_lb"] = v(d["front"]); F["rear_curb_lb"] = v(d["rear"])
    elif "fr" in d and c: fl = round(c * d["fr"] / 100); F["front_curb_lb"] = v(fl, f"{d['fr']}% front"); F["rear_curb_lb"] = v(c - fl, f"{100 - d['fr']}% rear")
    for k, n in (("tank", "tank_gal"), ("gvwr", "gvwr_lb"), ("payload", "payload_lb"), ("tow", "tow_lb"), ("gcwr", "gcwr_lb"), ("gawrf", "front_gawr_lb"), ("gawrr", "rear_gawr_lb"), ("tongue", "tongue_lb"), ("tire", "tire"), ("kwh", "battery_kwh")):
        if k in d: F[n] = v(d[k])
    if "conflict" in d: F["conflict"] = d["conflict"]
    out.append({"match": m, "fields": F})
json.dump(out, open(f, "w"), indent=0)
print(len(out), "entries in", f)
