"""Take the model's own parking-lot light poles out of props/mall_somerset.json (the game puts its real, working
streetlights in their place). Removes every triangle that lies wholly within R m (across) of a lot lamp head and
above the kerb.   python3 tools/mall_strip_poles.py [--dry]"""
import json, base64, sys, numpy as np
R, YLO, YHI, LAMPY = 2.2, 0.3, 10.5, 8.6
d = json.load(open("props/mall_somerset.json"))
L = np.array([[q[0], q[2]] for q in d["lamps"] if q[3] and q[1] == LAMPY])
gone = {}; tot = 0
for mi, chunks in d["m"].items():
    for e in chunks:
        P = np.frombuffer(base64.b64decode(e["p"]), "<i2").reshape(-1, 3) / e["k"] + np.array(e["o"])
        I = np.frombuffer(base64.b64decode(e["i"]), "<u2").reshape(-1, 3)
        T = P[I]                                     # tris x 3 x 3
        y_ok = (T[:, :, 1].max(1) > YLO) & (T[:, :, 1].min(1) > -0.6) & (T[:, :, 1].max(1) < YHI)
        c = T.mean(1)[:, [0, 2]]
        near = np.zeros(len(I), bool)
        for lx, lz in L:
            dd = np.hypot(T[:, :, 0] - lx, T[:, :, 2] - lz).max(1); near |= dd < R
        kill = y_ok & near
        if kill.any():
            nm = d["mats"][int(mi)]["n"]; gone[nm] = gone.get(nm, 0) + int(kill.sum()); tot += int(kill.sum())
            if "--dry" not in sys.argv: e["i"] = base64.b64encode(I[~kill].astype("<u2").reshape(-1).tobytes()).decode()
print(len(L), "lot lamps;", tot, "triangles removed", gone)
if "--dry" not in sys.argv:
    d["lamps"] = [q + ([1] if (q[3] and q[1] == LAMPY) else []) for q in d["lamps"]]   # 5th field 1 = replaced by a game streetlight
    open("props/mall_somerset.json", "w").write(json.dumps(d, separators=(",", ":")))
