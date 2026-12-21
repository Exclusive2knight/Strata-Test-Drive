"""Speed bump pack (Strata_Speed_Bumps.zip: five low-poly GLBs, metres, Z up, X = travel, Y = across) -> the game's SBP table.
   python3 tools/import_bumps.py /path/to/unzipped_pack   (rewrites the /*SBP*/ ... /*SBP_END*/ block in src/app_template.html)
   Each piece: its parts as [colour, positions in mm (x along, y across, z up), triangle indices], its size, and a height profile along X
   (sampled every 2.5 cm off the base part's top surface) that the wheels ride."""
import sys, os, json, re, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbscene import GLB, walk
SRC = sys.argv[1]
FILES = {"hump": "01_Asphalt_Speed_Hump", "rubber": "02_Yellow_Black_Rubber_Bump", "table": "03_Concrete_Speed_Table", "lotb": "04_Parking_Lot_Bump", "cush": "05_Speed_Cushions"}
COL = {(33, 36, 39): "asph", (235, 235, 225): "paint", (233, 184, 32): "yel", (136, 137, 132): "conc", (55, 56, 53): "rub", (113, 113, 109): "cush"}
out = {}
for key, fn in FILES.items():
    G = GLB(os.path.join(SRC, fn + ".glb")); J = G.J; parts = []; base = []; seen = set()
    for i, path, M, mi in walk(G):
        if key == "cush" and path[-1] != "part_0": continue      # the pack's two cushion units share one spot; the game lays out the pads itself
        seen.add(mi)
        for pr in J["meshes"][mi]["primitives"]:
            P = G.acc(pr["attributes"]["POSITION"]).astype(float); P = (np.c_[P, np.ones(len(P))] @ M.T)[:, :3]
            I = G.acc(pr["indices"]).reshape(-1, 3).astype(int) if "indices" in pr else np.arange(len(P)).reshape(-1, 3)
            c = tuple((G.acc(pr["attributes"]["COLOR_0"])[0, :3] * 255).round().astype(int).tolist())
            parts.append([COL[c], np.round(P * 1000).astype(int).reshape(-1).tolist(), I.reshape(-1).tolist()])
            if path[-1] == "part_0": base.append(P[I])
    T = np.concatenate(base); lo = T.reshape(-1, 3).min(0); hi = T.reshape(-1, 3).max(0)
    xs = np.arange(lo[0], hi[0] + 1e-9, 0.025); prof = []
    for x in xs:   # the top of the base part along the centre line
        z = 0.0
        for a, b, c in T:
            v0 = b - a; v1 = c - a; d = v0[0] * v1[1] - v1[0] * v0[1]
            if abs(d) < 1e-12: continue
            px = x - a[0]; py = 0 - a[1]; u = (px * v1[1] - v1[0] * py) / d; v = (v0[0] * py - px * v0[1]) / d
            if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: z = max(z, a[2] + u * v0[2] + v * v1[2])
        prof.append(int(round(z * 1000)))
    out[key] = {"x0": round(float(lo[0]), 3), "len": round(float(hi[0] - lo[0]), 3), "w": round(float(hi[1] - lo[1]), 3), "h": round(float(hi[2]), 3), "dx": 0.025, "prof": prof, "parts": parts}
    print(key, len(parts), "parts", sum(len(p[2]) // 3 for p in parts), "tris, len", out[key]["len"], "w", out[key]["w"], "h", out[key]["h"])
js = "/*SBP*/const SBP=" + json.dumps(out, separators=(",", ":")) + ";/*SBP_END*/"
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src/app_template.html"); s = open(p).read()
if "/*SBP*/" in s: s = re.sub(r"/\*SBP\*/.*?/\*SBP_END\*/", lambda m: js, s, flags=re.S)
else: s = s.replace("const BUMPS={", js + "\n" + "const BUMPS={", 1)
open(p, "w").write(s); print("SBP", len(js) // 1024, "KB")
