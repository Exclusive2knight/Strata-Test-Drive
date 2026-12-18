"""The toll booths alone, to stand across a 3-lane carriageway (no plaza roads):  python3 tools/toll_booth.py
props/site/fac_toll.json (the owner's plaza) -> props/site/fac_tollb.json
 * keeps what stands within |Z| < 13 m of the booths (canopy, booths, islands, gates, lane lights, signs); drops the plaza's asphalt,
   markings, tar seams and flat concrete pad, and everything up and down the approach (its own roads, rails, poles, the far gantry)
 * squeezes it across (X) so the five booth islands stand on the carriageway's lane lines and the right shoulder edge:
   model X 0 = the middle lane's centre, +X = right. Islands are 60% as wide; the signs and lane lights keep their shape and move with
   the lane they hang over"""
import json, base64, numpy as np
LANE, SH_R = 3.6, 3.0
src = json.load(open("props/site/fac_toll.json"))
ISL = [-11.5, -5.75, 0.25, 5.9, 11.75]                     # booth island centres in the model
TGT = [-1.5 * LANE, -0.5 * LANE, 0.5 * LANE, 1.5 * LANE, 1.5 * LANE + SH_R]   # lane lines and the shoulder edge
HW, SI = 0.75, 0.6                                          # island half width in the model, and its squeeze
xs, ts = [ISL[0] - HW - 6], [TGT[0] - HW * SI - 6 * SI]
for c, t in zip(ISL, TGT): xs += [c - HW, c + HW]; ts += [t - HW * SI, t + HW * SI]
xs.append(ISL[-1] + HW + 6); ts.append(TGT[-1] + HW * SI + 6 * SI)
fx = lambda x: np.interp(x, xs, ts, left=None, right=None)
def fxe(x):   # with the end slopes carried on past the ends
    x = np.asarray(x, float); y = fx(x)
    y = np.where(x < xs[0], ts[0] + (x - xs[0]) * SI, y); return np.where(x > xs[-1], ts[-1] + (x - xs[-1]) * SI, y)
ROAD = {"Asphalt", "MarkWhite", "MarkYellow", "Tar"}; RIGID = {"SignAtlas", "LED_White", "LED_Red", "LED_Green"}; ZMAX = 13.0
out_m = {}; tris = 0
for mi, chunks in src["m"].items():
    nm = src["mats"][int(mi)]["n"]
    if nm in ROAD: continue
    keep = []
    for e in chunks:
        P = np.frombuffer(base64.b64decode(e["p"]), "<i2").reshape(-1, 3) / e["k"] + np.array(e["o"])
        I = np.frombuffer(base64.b64decode(e["i"]), "<u2").reshape(-1, 3).astype(np.int64)
        T = P[I]; ok = (np.abs(T[:, :, 2]).max(1) < ZMAX)
        if nm == "Concrete": ok &= T[:, :, 1].max(1) > 0.06
        I = I[ok]
        if not len(I): continue
        used = np.unique(I); rm = -np.ones(len(P), np.int64); rm[used] = np.arange(len(used)); P2 = P[used].copy(); I2 = rm[I]
        if nm in RIGID:   # each connected piece moves as one: its centre goes where the squeeze sends it
            par = np.arange(len(P2))
            def f(a):
                while par[a] != a: par[a] = par[par[a]]; a = par[a]
                return a
            for a, b, c in I2:
                for u, v in ((a, b), (b, c)):
                    ru, rv = f(u), f(v)
                    if ru != rv: par[ru] = rv
            roots = np.array([f(i) for i in range(len(P2))])
            for r in np.unique(roots):
                sel = roots == r; cx = (P2[sel, 0].min() + P2[sel, 0].max()) / 2; wd = P2[sel, 0].max() - P2[sel, 0].min()
                # a lane sign wider than its (narrower) lane shrinks to fit, the same both ways so the lettering keeps its shape
                sc = 1.0
                if nm == "SignAtlas":   # (one board of the atlas can carry two lanes' signs side by side)
                    sc = min(1.0, ((2 * LANE - 0.3) if wd > 8 else (LANE - 0.25)) / max(wd, 1e-6))
                    zc = P2[sel, 2].mean(); P2[sel, 2] += 0.02 * np.sign(zc)   # just proud of its frame (they were in one plane: the frame showed through)
                if sc < 1:
                    cy = (P2[sel, 1].min() + P2[sel, 1].max()) / 2; P2[sel, 1] = cy + (P2[sel, 1] - cy) * sc; P2[sel, 0] = cx + (P2[sel, 0] - cx) * sc
                    print("  sign", round(wd, 2), "m wide ->", round(wd * sc, 2))
                P2[sel, 0] += fxe(cx) - cx
        else:
            P2[:, 0] = fxe(P2[:, 0])
        N = np.frombuffer(base64.b64decode(e["n"]), "i1").reshape(-1, 3)[used]
        lo, hi = P2.min(0), P2.max(0); ctr = (lo + hi) / 2; ext = float(np.abs(P2 - ctr).max()) + 0.01; k = min(1000.0, 32000.0 / ext)
        ne = {"o": [round(float(v), 3) for v in ctr], "k": round(k, 4), "p": base64.b64encode(np.round((P2 - ctr) * k).astype("<i2").tobytes()).decode(),
              "n": base64.b64encode(N.astype("i1").tobytes()).decode(), "i": base64.b64encode(I2.astype("<u2").reshape(-1).tobytes()).decode()}
        if "t" in e:
            UV = np.frombuffer(base64.b64decode(e["t"]), "<i2").reshape(-1, 2)[used]; ne["t"] = base64.b64encode(UV.astype("<i2").tobytes()).decode(); ne["ts"] = e["ts"]
        keep.append(ne); tris += len(I2)
    if keep: out_m[mi] = keep
walls = []
for w in src["walls"]:
    X0, X1, Z0, Z1, Y0, Y1 = w
    if max(abs(Z0), abs(Z1)) >= ZMAX: continue
    a, b = float(fxe(X0)), float(fxe(X1)); walls.append([round(a, 2), round(b, 2), Z0, Z1, Y0, Y1])
out = {"mats": src["mats"], "tex": src["tex"], "m": out_m, "bb": [[float(fxe(-15.2)), 0, -ZMAX], [float(fxe(15.2)), 10.2, ZMAX]],
       "grid": {"x0": 0, "z0": 0, "s": 1, "w": 1, "h": 1, "L": 0, "d": ""}, "walls": walls}
s = json.dumps(out, separators=(",", ":")); open("props/site/fac_tollb.json", "w").write(s)
print("toll booths:", tris, "triangles,", len(walls), "walls,", len(s) // 1024, "KB; x", out["bb"][0][0], "..", out["bb"][1][0])
