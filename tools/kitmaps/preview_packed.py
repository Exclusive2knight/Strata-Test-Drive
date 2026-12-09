"""Top-down preview of a kit map from the packed pieces (no kit folder needed): road surfaces in grey, water in blue, junctions, open ends in red.
    python3 tools/kitmaps/preview_packed.py <kitmap.json> <merged pieces.json> <out.png>"""
import json, sys, math
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
L = json.load(open(sys.argv[1])); J = json.load(open(sys.argv[2]))["pieces"]
def shape(name):
    flags = ""; 
    while name[-2:] in ("!f", "!p", "!l", "!x"): flags += name[-2:]; name = name[:-2]
    if "%" in name: name = name[:name.index("%")]
    if "@" not in name: d = J[name]; return [(d["p"][k] / 100, d["p"][k + 2] / 100) for k in range(0, len(d["p"]), 3)], d["i"]
    base, rest = name.split("@"); R = 0.0
    if "^" in rest: rest = rest.split("^")[0]
    if "~" in rest: rest, R = rest.split("~"); R = float(R)
    Lc = float(rest); d = J[base]; full = 96.0 if "_st96" in base else 48.0 if "_st48" in base else 24.0
    pts = []
    for k in range(0, len(d["p"]), 3):
        x, z = d["p"][k] / 100, d["p"][k + 2] / 100; z = z * Lc / full if z < 0 else z
        if R:
            th = -z / R; x, z = R - (R - x) * math.cos(th), -(R - x) * math.sin(th)
        pts.append((x, z))
    return pts, d["i"]
cache = {}; polys = []
for name, x, y, h, *_ in L["place"]:
    if name not in cache: cache[name] = shape(name)
    P, I = cache[name]; c, s = math.cos(math.radians(h)), math.sin(math.radians(h))
    W = [(x + px * c + (-pz) * s, y - px * s + (-pz) * c) for px, pz in P]
    for t in range(0, len(I), 3): polys.append([W[I[t]], W[I[t + 1]], W[I[t + 2]]])
f, ax = plt.subplots(figsize=(14, 16)); ax.set_facecolor("#cfe3b5")
for w in L.get("water", []):
    if w["k"] == "lake": ax.add_patch(matplotlib.patches.Ellipse((w["x"], w["y"]), 2 * w["rx"], 2 * w["ry"], color="#5b8fd6"))
    else: ax.plot([p[0] for p in w["pts"]], [p[1] for p in w["pts"]], color="#5b8fd6", lw=w["w"] / 8, solid_capstyle="round")
ax.add_collection(PolyCollection(polys, facecolors="#555", edgecolors="none"))
if L.get("airport"):
    A = L["airport"]; ax.add_patch(matplotlib.patches.Rectangle((A["cx"] - 2500, A["cy"] - 1150), 5000, 2600, fill=False, ec="#c33", lw=2)); ax.text(A["cx"], A["cy"], "AIRPORT", color="#c33", ha="center")
if L.get("mall"):
    A = L["mall"]; ax.add_patch(matplotlib.patches.Rectangle((A["cx"] - 480, A["cy"] - 345), 906, 681, fill=False, ec="#93c", lw=2)); ax.text(A["cx"], A["cy"] + 60, "MALL", color="#93c", ha="center")
for st_ in L.get("stubs", []): ax.plot(st_[0], st_[1], "s", color="#c33", ms=7)
for n in L["nodes"]: ax.plot(n[0], n[1], "o", ms=2, color="#e8b400" if n[2] == "signal" else "#fff")
for o in L["open"]: ax.plot(o[3], o[4], "ro", ms=6)
for b in L["bad"]: ax.plot(*[0, 0], "rx")
ax.set_aspect("equal"); ax.autoscale(); plt.title(f'{len(L["place"])} pieces · {len(L["joints"])} joints · {len(L["bad"])} bad · {len(L["open"])} open ends'); plt.savefig(sys.argv[3], dpi=90, bbox_inches="tight")
