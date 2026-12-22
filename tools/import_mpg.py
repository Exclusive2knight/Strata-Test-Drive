"""The Michigan Proving Ground package (Ford_MPG.glb + MPG_Wheel_Surfaces.glb + data/) -> streamed tiles: props/mpg/

    python3 tools/import_mpg.py /path/to/MPG

site.json   textures, materials, the light version of the whole site (far ground, roads, buildings, per tile), a 10 m height grid, start points, map lines
surf.json   everything the tyres touch (the package's wheel mesh), loaded once when you arrive
t_<i>_<j>.json   one 450 m tile: full-detail meshes, the land (drawn and driven on), trees and solid things
Model space: metres, +X east, +Y up, -Z north. Positions are int16 per chunk. The county aerial isn't shipped (its terms aren't ours to give):
only a coarse woods / grass / bare-ground mask is taken from it, and the land is painted in the game's own colours.
"""
import sys, os, io, json, base64, re, glob
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbscene import GLB
Image.MAX_IMAGE_PIXELS = None
SRC = sys.argv[1]; OUT = "props/mpg"; TS = 450.0; X0, Z0 = -2700.0, -1800.0; NX, NZ = 12, 8
os.makedirs(OUT, exist_ok=True)
for f in glob.glob(OUT + "/*"): os.remove(f)
G = GLB(SRC + "/Ford_MPG.glb"); J = G.J; W = GLB(SRC + "/MPG_Wheel_Surfaces.glb")
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

# ---- height (1 m DEM through the drawn land) and the woods / grass / bare mask
dem = np.array(Image.open(glob.glob(SRC + "/source/rasters/*DEM*.tif")[0])).astype(float) - 290
def H(x, z):
    fx = np.clip(x + 2700 - .5, 0, 5398.99); fz = np.clip(z + 1800 - .5, 0, 3598.99); i = fx.astype(int); j = fz.astype(int); a = fx - i; b = fz - j
    return (dem[j, i] * (1 - a) + dem[j, i + 1] * a) * (1 - b) + (dem[j + 1, i] * (1 - a) + dem[j + 1, i + 1] * a) * b
air = Image.open(glob.glob(SRC + "/source/rasters/*Aerial*.tif")[0]).convert("RGB").resize((450, 300), Image.BOX)   # 12 m a pixel
lum = np.asarray(air).astype(float)[:, :, 1]
def cover(x, z):
    fx = np.clip((x + 2700) / 12 - .5, 0, 448.99); fz = np.clip((z + 1800) / 12 - .5, 0, 298.99); i = fx.astype(int); j = fz.astype(int); a = fx - i; b = fz - j
    return (lum[j, i] * (1 - a) + lum[j, i + 1] * a) * (1 - b) + (lum[j + 1, i] * (1 - a) + lum[j + 1, i + 1] * a) * b
CP = np.array([[70, .060, .072, .030], [108, .075, .100, .036], [128, .125, .165, .058], [160, .165, .185, .075], [195, .27, .235, .135], [225, .34, .31, .22]])
def gcol(x, z, strip=False):
    v = cover(x, z)
    if strip: v = np.clip(v, 126, 165)
    return np.stack([np.interp(v, CP[:, 0], CP[:, k]) for k in (1, 2, 3)], -1)

# ---- textures (baked linear, the game's shader works in linear light) and materials
tex = []; tmap = {}
SZ = {"oval": (1024, 1024), "straight": (1024, 1024), "sign_faces": (2048, 1024), "leaf": (1024, 512), "lake": (256, 256), "roof": (256, 256), "rock": (256, 256), "mud": (512, 512)}
for i, im in enumerate(J["images"]):
    if im["name"] in ("spring_2024", "field"): continue
    I = Image.open(io.BytesIO(G.img(i)[0])); a = I.mode == "RGBA"; w, h = I.size; I = I.resize(SZ.get(im["name"], (512, 1024 if h > w else 512)), Image.LANCZOS)
    A = np.asarray(I).astype(float) / 255; A[..., :3] = lin(A[..., :3]); I = Image.fromarray(np.round(A * 255).astype("u1")); fn = f"{OUT}/{im['name']}." + ("png" if a else "jpg")
    I.save(fn, **({"optimize": True} if a else {"quality": 86})); tmap[i] = len(tex); tex.append({"u": fn, "clamp": im["name"] in ("leaf", "sign_faces")})
mats = []; midx = {}
def mat(key, **k):
    if key not in midx: midx[key] = len(mats); mats.append(dict({"n": key, "f": [1, 1, 1], "t": -1, "r": .86, "m": 0}, **k))
    return midx[key]
def srcmat(mi):
    M = J["materials"][mi]; pb = M["pbrMetallicRoughness"]; n = M["name"][4:]
    if n in ("spring_2024", "field"): return mat("land", v=1)
    if n == "base": return mat("base", v=1)
    if "baseColorTexture" in pb: return mat(n, t=tmap[J["textures"][pb["baseColorTexture"]["index"]]["source"]], r=pb["roughnessFactor"], a=1 if n == "leaf" else 0)
    return mat(n, f=[round(float(v), 4) for v in pb["baseColorFactor"][:3]], r=pb["roughnessFactor"], m=pb["metallicFactor"])

# ---- overlaps: where a trail, verge or lesser road runs across a better one at nearly the same height, it dips under it (they used to poke through
# each other in jagged teeth). rank: oval / straight 5, numbered roads 4, plain roads and pads 3, concrete 2, gravel and trails 1, verges 0
from collections import defaultdict
def rank(nm, mn):
    if mn in ("aggregate", "mud"): return 0
    if mn == "asphalt" and "Shoulders" in nm: return 2.5
    return {"oval": 5, "straight": 5, "road": 4, "handling": 3.5, "plain": 3, "asphalt": 3, "slab": 2, "gravel": 1.2, "trail": 1}.get(mn)
ORDER = {}; RT = []; RR = []
for n in J["nodes"]:
    if "mesh" not in n or n["name"][:2] > "09": continue
    for p in J["meshes"][n["mesh"]]["primitives"]:
        mn = J["materials"][p["material"]]["name"][4:]; k = rank(n["name"], mn)
        if k is None: continue
        if n["name"] == "06 Southwest trials / Climb strips" or n["name"] == "07 Infield / Fisher underpass": k += .1
        k += len(ORDER) * 1e-4 if k >= 1 else 0; ORDER.setdefault(n["name"], k)
        if k >= 1: P = G.acc(p["attributes"]["POSITION"]).astype(float); T = P[G.acc(p["indices"]).reshape(-1, 3).astype(int)]; RT.append(T); RR.append(np.full(len(T), ORDER[n["name"]]))
RT = np.concatenate(RT); RR = np.concatenate(RR); GC = 6.; grid = defaultdict(list)
lo = np.floor((RT.min(1)[:, [0, 2]] - [X0, Z0]) / GC).astype(int); hi = np.floor((RT.max(1)[:, [0, 2]] - [X0, Z0]) / GC).astype(int)
for t in range(len(RT)):
    for i in range(lo[t, 0], hi[t, 0] + 1):
        for j in range(lo[t, 1], hi[t, 1] + 1): grid[i, j].append(t)
grid = {k: np.array(v) for k, v in grid.items()}
def dip(P, k):
    """each point that lies on a better surface (within 45 cm) goes 7 cm under it"""
    P = P.copy(); q = np.floor((P[:, [0, 2]] - [X0, Z0]) / GC).astype(int); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); o = np.argsort(inv); st = np.searchsorted(inv[o], np.arange(len(u) + 1)); c = 0
    for a in range(len(u)):
        L = grid.get((u[a][0], u[a][1]))
        if L is None: continue
        L = L[RR[L] > k + 1e-6]
        if not len(L): continue
        id_ = o[st[a]:st[a + 1]]; T = RT[L]; x, z = P[id_, 0][:, None], P[id_, 2][:, None]; A, B, C = T[:, 0], T[:, 1], T[:, 2]
        d = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2]); d = np.where(np.abs(d) < 1e-9, 1e9, d)
        l1 = ((B[:, 2] - C[:, 2]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (z - C[:, 2])) / d; l2 = ((C[:, 2] - A[:, 2]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (z - C[:, 2])) / d; l3 = 1 - l1 - l2
        y = l1 * A[:, 1] + l2 * B[:, 1] + l3 * C[:, 1]; ok = (l1 > -.001) & (l2 > -.001) & (l3 > -.001) & (np.abs(y - P[id_, 1][:, None]) < .45); y = np.where(ok, y, 1e9).min(1); h = y < 1e8
        y2 = np.minimum(P[id_, 1], y - .07); P[id_[h], 1] = y2[h]; c += int(h.sum())
    return P, c
dips = 0
tiles = {(i, j): {"m": {}, "tr": [], "bx": []} for i in range(NX) for j in range(NZ)}
def tid(c): return np.clip(((c[:, 0] - X0) // TS).astype(int), 0, NX - 1), np.clip(((c[:, 2] - Z0) // TS).astype(int), 0, NZ - 1)
parts = {}   # (tile, mat) -> list of (P,N,UV,C,I)
def put(mi, P, N, UV, C, I):
    ti, tj = tid(P[I].mean(1)); k = ti * 100 + tj
    for q in np.unique(k):
        Ii = I[k == q]; u, r = np.unique(Ii, return_inverse=True); parts.setdefault((q // 100, q % 100, mi), []).append((P[u], N[u], None if UV is None else UV[u], None if C is None else C[u], r.reshape(-1, 3)))
def quant(P):
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; ex = max(float(np.abs(P - c)[:, [0, 2]].max()), .01); ey = max(float(np.abs(P - c)[:, 1].max()), .01)
    k = min(1000., 32000 / ex); ky = min(2000., 32000 / ey); q = np.round((P - c) * [k, ky, k]).astype("<i2"); return {"o": [round(float(v), 3) for v in c], "k": round(k, 4), "ky": round(ky, 4), "p": b64(q)}
def chunks(L):
    cur = None; out = []
    for t in L:
        if cur is None or cur[1] + len(t[0]) > 65000: cur = [[], 0]; out.append(cur)
        cur[0].append(t); cur[1] += len(t[0])
    for ps, _ in out:
        o = np.cumsum([0] + [len(p[0]) for p in ps[:-1]]); yield [np.concatenate([p[k] for p in ps]) if ps[0][k] is not None else None for k in range(4)] + [np.concatenate([p[4] + a for p, a in zip(ps, o)])]

DRIVE = {}   # route name -> surface
for n in J["nodes"]:
    e = n.get("extras") or {}
    if e.get("physics") == "drive": DRIVE[n["name"]] = e
def boxes(P, I):
    """separate closed boxes (24 vertices each) in a primitive: yields (centre x,z, half u, half v, angle, y0, y1)"""
    if len(P) % 24: return
    for q in P.reshape(-1, 24, 3):
        y0, y1 = q[:, 1].min(), q[:, 1].max(); b = q[np.abs(q[:, 1] - y0) < (y1 - y0) * .3 + .01][:, [0, 2]]
        if len(b) < 4: continue
        b = np.unique(b.round(3), axis=0); c = b.mean(0)
        if len(b) < 4: continue
        d = b - b[0]; l = np.hypot(*d.T); s = np.argsort(l); u = d[s[1]] / max(l[s[1]], 1e-6); v = np.array([-u[1], u[0]]); hu = np.ptp(b @ u) / 2; hv = np.ptp(b @ v) / 2
        yield c[0], c[1], hu, hv, float(np.arctan2(u[1], u[0])), y0, y1
def solid(x, z, hu, hv, a, y0, y1):
    ti, tj = tid(np.array([[x, 0, z]])); T = tiles[(ti[0], tj[0])]["bx"]; T.append([round(float(v), 2) for v in (x, z, hu, hv, a, y0, y1)])
nt = 0; build = []
for n in J["nodes"]:
    if "mesh" not in n: continue
    nm = n["name"]; grp = nm[:2]
    if nm.endswith("Landscape / Edge"): continue
    for p in J["meshes"][n["mesh"]]["primitives"]:
        at = p["attributes"]; P = G.acc(at["POSITION"]).astype(float); N = G.acc(at["NORMAL"]).astype(float); I = G.acc(p["indices"]).reshape(-1, 3).astype(int); UV = G.acc(at["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in at else None
        mn = J["materials"][p["material"]]["name"][4:]; mi = srcmat(p["material"]); C = None; nt += len(I)
        if grp <= "09" and rank(nm, mn) is not None: P, c = dip(P, ORDER[nm] if rank(nm, mn) >= 1 else 0); dips += c
        if mn in ("spring_2024", "field"): C = gcol(P[:, 0], P[:, 2], mn == "field"); UV = None
        elif mn == "base": C = G.acc(at["COLOR_0"]).astype(float)[:, :3] * (.72 if grp == "14" else 1)
        elif mats[mi]["t"] < 0: UV = None
        if mn == "leaf":   # crossed cards: tint groups, and one trunk per tree (the first half of the quads are one card of each tree)
            col = G.acc(at["COLOR_0"]).astype(float)[::4, :3] ; t = col[:, 1] ; b = np.digitize(t, np.quantile(t, [.25, .5, .75])); L = len(P) // 8
            for g in range(4):
                s = b == g; f = col[s].mean(0); m = mat(f"leaf{g}", t=mats[mi]["t"], a=1, r=.9, f=[round(float(v), 3) for v in np.clip(f * 1.25, 0, 1.4)]); put(m, P, N, UV, None, I.reshape(-1, 2, 3)[s].reshape(-1, 3))
            B = P[:L * 4].reshape(-1, 4, 3); c = (B[:, 0] + B[:, 3]) / 2; ti, tj = tid(c)
            for a_, b_, q, hh in zip(ti, tj, c, B[:, 1, 1] - B[:, 0, 1]): tiles[(a_, b_)]["tr"].append((q[0], q[1], q[2], hh))
            continue
        put(mi, P, N, UV, C, I)
        if grp in ("10", "11", "15") or nm.endswith(("W beam", "Climb rails")):
            bl = list(boxes(P, I))
            if nm.endswith(("W beam", "Climb rails")) and mn == "steel":   # posts in order: a rail from each to the next
                for a_, b_ in zip(bl, bl[1:] + bl[:1]):
                    dx, dz = b_[0] - a_[0], b_[1] - a_[1]; l = np.hypot(dx, dz)
                    if .5 < l < 7: solid((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2, l / 2 + .05, .12, float(np.arctan2(dz, dx)), min(a_[5], b_[5]) - .3, max(a_[6], b_[6]) + .3)
            elif grp in ("10", "11", "15") and mn not in ("glass", "yellow", "white", "roof") or mn == "yellow" and grp == "11":
                for x, z, hu, hv, a, y0, y1 in bl:
                    g = float(H(np.array([x]), np.array([z]))[0])
                    if y1 - y0 < .5 or y0 > g + 1.6 or y1 < g + .35 or hu * hv > 6000 or max(hu, hv) < .03: continue
                    solid(x, z, hu, hv, a, y0 - .5, y1); hu * hv > 40 and build.append((x, z, hu, hv, a, y0, y1))
# ---- write the tiles
tot = 0
for (i, j), T in tiles.items():
    for mi in range(len(mats)):
        L = parts.get((i, j, mi))
        if not L: continue
        for P, N, UV, C, I in chunks(L):
            e = quant(P); e["n"] = b64(np.clip(np.round(N * 127), -127, 127).astype("i1")); e["i"] = b64(I.astype("<u2"))
            if UV is not None:
                if not tex[mats[mi]["t"]]["clamp"]: UV = UV - np.floor(UV.min(0))
                s = min(4096., 32000 / (float(np.abs(UV).max()) + 1e-6)); e["ts"] = round(s, 3); e["t"] = b64(np.round(UV * s).astype("<i2"))
            if C is not None: e["c"] = b64(np.clip(np.round(C * 255), 0, 255).astype("u1"))
            T["m"].setdefault(str(mi), []).append(e)
    tr = np.array(T["tr"]).reshape(-1, 4); ox, oz = X0 + (i + .5) * TS, Z0 + (j + .5) * TS
    T["tr"] = b64(np.round((tr - [ox, 0, oz, 0]) * [100, 100, 100, 100]).astype("<i2")) if len(tr) else ""
    s = json.dumps(T, separators=(",", ":")); open(f"{OUT}/t_{i}_{j}.json", "w").write(s); tot += len(s)
# ---- tyre surfaces. kinds: 0 paved road, 1 concrete, 2 gravel / trail, 3 rough, 4 wet
KIND = {"mpg_road": 0, "mpg_deck": 1, "mpg_slab": 1, "mpg_trail": 2, "mpg_rough": 3}; sf = []
for n in W.J["nodes"]:
    if "mesh" not in n: continue
    for p in W.J["meshes"][n["mesh"]]["primitives"]:
        P = W.acc(p["attributes"]["POSITION"]).astype(float); I = W.acc(p["indices"]).reshape(-1, 3).astype(int); k = KIND[W.J["materials"][p["material"]]["name"]]
        if "Wet" in n["name"]: k = 4
        if n["name"] in ORDER: P, _ = dip(P, ORDER[n["name"]])
        c = P[I].mean(1); key = ((c[:, 0] - X0) // 900).astype(int) * 100 + ((c[:, 2] - Z0) // 900).astype(int)
        for q in np.unique(key):
            for a in range(0, int((key == q).sum()), 20000):
                u, r = np.unique(I[key == q][a:a + 20000], return_inverse=True); e = quant(P[u]); e["i"] = b64(r.astype("<u2")); e["s"] = k; e["nm"] = n["name"].split(" / ")[-1]; sf.append(e)
s = json.dumps(sf, separators=(",", ":")); open(f"{OUT}/surf.json", "w").write(s); print("surfaces", len(sf), len(s) // 1024, "KB")
# ---- the light version: per tile a 30 m ground grid (woods stand up as a canopy), roads as ribbons, buildings as blocks
import csv
R = {}
for r in csv.DictReader(open(SRC + "/data/centerlines.csv")): R.setdefault(r["route"], []).append((float(r["x"]), float(r["y"]), float(r["z"])))
RI = {r["name"]: r for r in csv.DictReader(open(SRC + "/data/routes.csv"))}
RC = {"oval": (.115, .118, .125), "straight": (.115, .118, .125), "gravel": (.36, .29, .2), "trail": (.34, .27, .19), "slab": (.38, .38, .35)}
wat = [n for n in J["nodes"] if "mesh" in n and re.search("/ (Fisher Lake|Hidden Lake|Dynamics pond)$", n["name"])]
far = {}
def fput(P, N, C, I):
    ti, tj = tid(P[I].mean(1)); k = ti * 100 + tj
    for q in np.unique(k):
        u, r = np.unique(I[k == q], return_inverse=True); far.setdefault((int(q) // 100, int(q) % 100), []).append((P[u], N[u], None, C[u], r.reshape(-1, 3)))
S = 30; gx = np.arange(0, 181) * S + X0; gz = np.arange(0, 121) * S + Z0; XX, ZZ = np.meshgrid(gx, gz); xx, zz = XX.ravel(), ZZ.ravel()
tr = np.concatenate([np.frombuffer(base64.b64decode(json.load(open(f"{OUT}/t_{i}_{j}.json"))["tr"]), "<i2").reshape(-1, 4) / 100 + [X0 + (i + .5) * TS, 0, Z0 + (j + .5) * TS, 0] for i in range(NX) for j in range(NZ)])
den = np.zeros((121, 181)); np.add.at(den, (np.clip(np.round((tr[:, 2] - Z0) / S).astype(int), 0, 120), np.clip(np.round((tr[:, 0] - X0) / S).astype(int), 0, 180)), 1)
yy = H(xx, zz); can = np.clip((den.ravel() - 1) / 5, 0, 1); cc = gcol(xx, zz) * (1 - can[:, None]) + np.array([.055, .085, .025]) * can[:, None]; yt = yy - 1.6 + can * 10
gy, gxg = np.gradient(yy.reshape(121, 181), S); NN = np.stack([-gxg.ravel(), np.ones(len(xx)), -gy.ravel()], -1); NN /= np.linalg.norm(NN, axis=1)[:, None]
a = (np.arange(120)[:, None] * 181 + np.arange(180)[None]).ravel(); I = np.concatenate([np.stack([a, a + 181, a + 1], 1), np.stack([a + 1, a + 181, a + 182], 1)]); fput(np.stack([xx, yt, zz], 1), NN, cc, I)
lines = []
for nm, L in R.items():
    A = np.array(L); w = float(RI[nm]["width_m"]); sfc = RI[nm]["surface"]; st = max(1, int(24 / max(.5, np.hypot(*(A[1] - A[0])[[0, 2]])))); B = np.concatenate([A[:-1][::st], A[-1:]]); t = np.gradient(B[:, [0, 2]], axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    side = np.stack([-t[:, 1], 0 * t[:, 0], t[:, 0]], 1) * (w / 2 + 1); P = np.stack([B - side, B + side], 1).reshape(-1, 3) + [0, .9, 0]; m = np.arange(len(B) - 1) * 2; I = np.concatenate([np.stack([m, m + 1, m + 2], 1), np.stack([m + 1, m + 3, m + 2], 1)])
    fput(P, np.tile([0, 1., 0], (len(P), 1)), np.tile(RC.get(sfc, (.17, .165, .155)), (len(P), 1)), I)
    lines.append([nm, w, {"gravel": 1, "trail": 1}.get(sfc, 0), [round(float(v), 1) for q in B[::(1 if len(B) < 40 else 2)] for v in (q[0], q[2])] + [round(float(B[-1][0]), 1), round(float(B[-1][2]), 1)]])
for x, z, hu, hv, an, y0, y1 in build:
    c, s_ = np.cos(an), np.sin(an); q = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]; P = np.array([[x + u * c - v * s_, y, z + u * s_ + v * c] for y in (y0, y1) for u, v in q]); I = np.array([[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7], [4, 5, 6], [4, 6, 7]]); P = P[I].reshape(-1, 3); I = np.arange(30).reshape(-1, 3)
    n_ = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); n_ /= np.linalg.norm(n_, axis=1)[:, None] + 1e-9; fput(P, np.repeat(n_, 3, 0), np.tile((.58, .56, .49), (30, 1)), I)
for f, cl in (("pad", (.42, .42, .39)),):
    for n in W.J["nodes"]:
        if "mesh" in n and "Vehicle dynamics" in n["name"]:
            for p in W.J["meshes"][n["mesh"]]["primitives"]: P = W.acc(p["attributes"]["POSITION"]).astype(float) + [0, .6, 0]; fput(P, np.tile([0, 1., 0], (len(P), 1)), np.tile(cl, (len(P), 1)), W.acc(p["indices"]).reshape(-1, 3).astype(int))
lakes = []
for n in wat:
    for p in J["meshes"][n["mesh"]]["primitives"]:
        P = G.acc(p["attributes"]["POSITION"]).astype(float); I = G.acc(p["indices"]).reshape(-1, 3).astype(int); fput(P + [0, .8, 0], np.tile([0, 1., 0], (len(P), 1)), np.tile((.03, .1, .12), (len(P), 1)), I)
        e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); nb = {}
        for a_, b_ in u[c == 1]: nb.setdefault(a_, []).append(b_); nb.setdefault(b_, []).append(a_)
        s0 = next(iter(nb)); path = [s0]; pv = None
        while True:
            nx_ = [q for q in nb[path[-1]] if q != pv]; pv = path[-1]
            if not nx_ or nx_[0] == s0: break
            path.append(nx_[0])
            if len(path) > 5000: break
        lakes.append([n["name"].split(" / ")[-1], round(float(P[0, 1]), 2), [round(float(v), 1) for q in path[::2] for v in (P[q, 0], P[q, 2])]])
F = {}
for (i, j), L in far.items():
    F[f"{i}_{j}"] = []
    for P, N, _, C, I in chunks(L): e = quant(P); e["n"] = b64(np.clip(np.round(N * 127), -127, 127).astype("i1")); e["c"] = b64(np.clip(np.round(C * 255), 0, 255).astype("u1")); e["i"] = b64(I.astype("<u2")); F[f"{i}_{j}"].append(e)
hx, hz = np.meshgrid(np.arange(541) * 10. + X0, np.arange(361) * 10. + Z0)
site = {"x0": X0, "z0": Z0, "ts": TS, "nx": NX, "nz": NZ, "tex": tex, "mats": mats, "far": F, "hg": b64(np.round(H(hx, hz) * 100).astype("<i2")), "spawns": json.load(open(SRC + "/data/spawns.json")), "lakes": lakes}
s = json.dumps(site, separators=(",", ":")); open(f"{OUT}/site.json", "w").write(s)
def rdp(A, e):
    if len(A) < 3: return A
    d = A[-1] - A[0]; l = np.hypot(*d); v = A - A[0]; D = np.abs(v[:, 0] * d[1] - v[:, 1] * d[0]) / l if l > 1e-6 else np.hypot(*v.T); i = int(D.argmax())
    return np.concatenate([rdp(A[:i + 1], e)[:-1], rdp(A[i:], e)]) if D[i] > e else A[[0, -1]]
mp = []
for nm, w, d, L in lines:   # the lines for the game's maps, in pieces of up to about 700 m
    A = np.array(R[nm])[:, [0, 2]]; c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))]); n = max(1, int(np.ceil(c[-1] / 700))); cut = [int(np.searchsorted(c, c[-1] * q / n)) for q in range(n + 1)]; cut[-1] = len(A) - 1
    for a, b in zip(cut, cut[1:]):
        if b > a: mp.append([nm, w, d, round(float(c[b] - c[a])), [round(float(v)) for q in rdp(A[a:b + 1], 1.2) for v in q]])
json.dump(mp, open(f"{OUT}/map.json", "w"), separators=(",", ":")); print("map", len(mp), os.path.getsize(f"{OUT}/map.json") // 1024, "KB", "lakes", [(l[0], l[1], len(l[2])) for l in lakes])
sz = [os.path.getsize(f) // 1024 for f in glob.glob(OUT + "/t_*.json")]
print("dipped points", dips); print("tris", nt, "tiles", len(sz), "avg KB", sum(sz) // len(sz), "max", max(sz), "total MB", tot >> 20, "| site", len(s) // 1024, "KB | trees", len(tr), "| solids", sum(len(T["bx"]) for T in tiles.values()), "| buildings", len(build), "| textures KB", sum(os.path.getsize(t["u"]) for t in tex) // 1024)
