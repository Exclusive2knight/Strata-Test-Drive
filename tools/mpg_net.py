"""The proving ground's centre lines (data/centerlines.csv, routes.csv) -> a road graph for the game: src/mpg_net.json, spliced in by build.py

    python3 tools/mpg_net.py /path/to/MPG [/path/to/MPG_Signs_V2]

Routes are cut where they meet (an end near another route, or two centre lines crossing at the same height; the underpass isn't a crossing), the cuts
that are close together become one junction, and long stretches are split so nothing is over about 600 m. Every route has its own rank, so the bigger
road through a junction has the right of way. Output: nodes [x, y, z], edges [kind, name, node a, node b, limit, lane offset, no AI, points, heights every 8 m]
in game metres; posted speeds [x, y, heading, mph].
"""
import csv, json, sys, math
import numpy as np
SRC = sys.argv[1]; CX, CY, CZ = 7900, -1500, 45
R = {r["name"]: r for r in csv.DictReader(open(SRC + "/data/routes.csv"))}; P = {}
for r in csv.DictReader(open(SRC + "/data/centerlines.csv")): P.setdefault(r["route"], []).append((float(r["x"]) + CX, CY - float(r["z"]), float(r["y"]) + CZ))
P = {k: np.array(v) for k, v in P.items() if R[k]["surface"] != "trail"}; ACC = (7425.4, -3103.0)
f = P["Fisher Road"]; k = np.hypot(f[:, 0] - ACC[0], f[:, 1] - ACC[1]); a = k.argmin(); f = f[a:] if a < len(f) / 2 else f[:a + 1][::-1]; P["Fisher Road"] = np.concatenate([[[*ACC, f[0, 2]]], f[1:]])   # starts where the road in ends
W = {k: float(R[k]["width_m"]) for k in P}; CL = {k: R[k]["closed"] == "True" for k in P}; S = {}
for k in P:
    if CL[k] and np.hypot(*(P[k][0] - P[k][-1])[:2]) > .1: P[k] = np.vstack([P[k], P[k][:1]])
    S[k] = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[k][:, :2], axis=0).T))])
order = sorted(P, key=lambda k: ({"oval": 9, "straight": 8, "road": 6, "handling": 5, "plain": 4, "slab": 3, "gravel": 2}[R[k]["surface"]], W[k], S[k][-1])); RK = {k: round(1 + 8 * i / len(order), 3) for i, k in enumerate(order)}
at = lambda k, s: np.array([np.interp(s, S[k], P[k][:, c]) for c in range(3)])
def near(k, p):
    A, B = P[k][:-1], P[k][1:]; d = (B - A)[:, :2]; t = np.clip(((p[:2] - A[:, :2]) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1); q = A[:, :2] + d * t[:, None]; D = np.hypot(*(q - p[:2]).T); z = A[:, 2] + (B - A)[:, 2] * t; D = np.where(np.abs(z - p[2]) > 2.5, 1e9, D); i = D.argmin(); return D[i], S[k][i] + t[i] * (S[k][i + 1] - S[k][i])
ev = []   # (route, s, route, s)
for k in P:
    if CL[k]: continue
    for s in (0, S[k][-1]):
        p = at(k, s); c = sorted((*near(q, p), q) for q in P if q != k)
        for d, sq, q in c[:3]:
            if d < W[q] / 2 + W[k] / 4 + 6 and (d <= c[0][0] + 3): ev.append((k, s, q, sq)); break
ks = list(P)
for i, a in enumerate(ks):
    for b in ks[i + 1:]:
        A, B = P[a], P[b]
        if (A[:, :2].min(0) > B[:, :2].max(0)).any() or (B[:, :2].min(0) > A[:, :2].max(0)).any(): continue
        p, r = A[:-1, None, :2], (A[1:] - A[:-1])[:, None, :2]; q, s = B[None, :-1, :2], (B[1:] - B[:-1])[None, :, :2]; c = r[..., 0] * s[..., 1] - r[..., 1] * s[..., 0]; c = np.where(np.abs(c) < 1e-9, np.nan, c); w = q - p
        t = (w[..., 0] * s[..., 1] - w[..., 1] * s[..., 0]) / c; u = (w[..., 0] * r[..., 1] - w[..., 1] * r[..., 0]) / c
        for x, y in zip(*np.where((t >= 0) & (t < 1) & (u >= 0) & (u < 1))):
            sa = S[a][x] + t[x, y] * (S[a][x + 1] - S[a][x]); sb = S[b][y] + u[x, y] * (S[b][y + 1] - S[b][y])
            if abs(at(a, sa)[2] - at(b, sb)[2]) < 1.5: ev.append((a, sa, b, sb))
# ---- cuts close together on the same road are one junction
pts = [(e[0], e[1], i) for i, e in enumerate(ev)] + [(e[2], e[3], i) for i, e in enumerate(ev)]; par = list(range(len(ev)))
def fd(i):
    while par[i] != i: i = par[i]
    return i
for k in P:
    L = sorted((s, i) for q, s, i in pts if q == k); n = len(L)
    for j in range(n):
        if j + 1 < n and L[j + 1][0] - L[j][0] < 24: par[fd(L[j][1])] = fd(L[j + 1][1])
        if CL[k] and j == 0 and n > 1 and L[0][0] + S[k][-1] - L[-1][0] < 24: par[fd(L[0][1])] = fd(L[-1][1])
nodes = []; cut = {k: [] for k in P}
for g in sorted(set(fd(i) for i in range(len(ev)))):
    M = {}
    for q, s, i in pts:
        if fd(i) == g: M.setdefault(q, []).append(s)
    top = max(M, key=lambda q: RK[q]); best = float(np.median(M[top])) if max(M[top]) - min(M[top]) < 200 else M[top][0]; p = at(top, best); n = len(nodes); nodes.append([round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]), 2)])
    for q, L in M.items():
        L = sorted(L); grp = [[L[0]]]
        for s in L[1:]: grp[-1].append(s) if s - grp[-1][-1] < 24 else grp.append([s])
        if CL[q] and len(grp) > 1 and grp[0][0] + S[q][-1] - grp[-1][-1] < 24: grp.pop()
        for h in grp: cut[q].append((best if q == top and h[0] - 1 <= best <= h[-1] + 1 else float(np.mean(h)), n))
def node(p): nodes.append([round(float(v), 2) for v in p]); return len(nodes) - 1
LIM = {"oval": 75, "straight": 60, "road": 45, "handling": 40, "plain": 30, "slab": 20, "gravel": 30}; KIND = {"oval": "mpgo", "straight": "mpgs", "gravel": "mpgd"}
def rdp(A, e):
    if len(A) < 3: return A
    d = A[-1] - A[0]; l = np.hypot(*d); v = A - A[0]; D = np.abs(v[:, 0] * d[1] - v[:, 1] * d[0]) / l if l > 1e-6 else np.hypot(*v.T); i = int(D.argmax()); return np.concatenate([rdp(A[:i + 1], e)[:-1], rdp(A[i:], e)]) if D[i] > e else A[[0, -1]]
def even(X):
    """equal chords, short enough for the tightest bend (6 cm off at most): the game rounds each corner to its two chords, so uneven ones read as bends tighter than they are"""
    d = np.hypot(*np.diff(X, axis=0).T); X = X[np.concatenate([[True], d > .05])]; c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(X, axis=0).T))]); L = c[-1]; n = max(2, int(L / 12)); u = np.linspace(0, L, n + 1); Y = np.stack([np.interp(u, c, X[:, i]) for i in (0, 1)], 1)
    h = np.unwrap(np.arctan2(*np.diff(Y, axis=0).T[::-1])); k = np.abs(np.diff(h)) / (L / n) if len(h) > 1 else np.array([0]); Rm = 1 / max(k.max(), 1e-4); ch = min(24, max(5, math.sqrt(8 * Rm * .06))); n = max(1, int(round(L / ch))); u = np.linspace(0, L, n + 1); return np.stack([np.interp(u, c, X[:, i]) for i in (0, 1)], 1)
edges = []; drop = 0
for k in P:
    T = S[k][-1]; C = sorted(cut[k])
    if CL[k]:
        if not C: C = [(0., node(at(k, 0)))]
        C = C + [(C[0][0] + T, C[0][1])]
    else:
        if not C or C[0][0] > 14: C = [(0., node(at(k, 0)))] + C
        if C[-1][0] < T - 14: C.append((T, node(at(k, T))))
    D = [C[0]]
    for s, n in C[1:]:   # long stretches in pieces (a loop is never one piece)
        s0, n0 = D[-1]; m = max(int(math.ceil((s - s0) / 600)), 3 if n == n0 else 1)
        for j in range(1, m): t = s0 + (s - s0) * j / m; D.append((t, node(at(k, t % T if CL[k] else t))))
        D.append((s, n))
    for (s0, a), (s1, b) in zip(D, D[1:]):
        L = s1 - s0
        if a == b or L < 9: drop += 1; continue
        tr = min(14, L / 3); f0 = np.hypot(*(at(k, s0 % T if CL[k] else s0)[:2] - nodes[a][:2])); f1 = np.hypot(*(at(k, s1 % T if CL[k] else s1)[:2] - nodes[b][:2])); u = np.linspace(s0 + (tr if f0 > .05 else 0), s1 - (tr if f1 > .05 else 0), max(2, int(L / 4))); q = np.array([at(k, t % T if CL[k] else t) for t in u])
        X = np.array([p for p in q[:, :2]]); X = np.vstack([nodes[a][:2], X if f0 > .05 else X[1:]]); X = np.vstack([X if f1 > .05 else X[:-1], nodes[b][:2]]); X = even(X)
        nz = max(2, int(math.ceil(L / 8)) + 1); v = np.linspace(s0, s1, nz); z = np.array([at(k, t % T if CL[k] else t)[2] for t in v]); w = np.clip(1 - (v - s0) / 16, 0, 1); z = z + (nodes[a][2] - z[0]) * w; w = np.clip(1 - (s1 - v) / 16, 0, 1); z = z + (nodes[b][2] - z[-1]) * w
        sf = R[k]["surface"]; ai = sf in ("oval", "straight", "road", "handling", "plain") and W[k] >= 7 and float(R[k]["peak_grade_pct"]) < 21 and R[k]["group"][:2] != "06"
        edges.append([KIND.get(sf, "mpgr"), k, a, b, LIM[sf] if W[k] >= 6.5 else min(LIM[sf], 25), round(max(-1.2, 2 * (W[k] * .24 - 1.8)), 2), RK[k], 0 if ai else 1, [round(float(c), 2) for p in X for c in p], [int(round(float(c) * 100)) for c in z]])
used = sorted(set(n for e in edges for n in e[2:4])); ren = {n: i for i, n in enumerate(used)}
for e in edges: e[2], e[3] = ren[e[2]], ren[e[3]]
sg = []
if len(sys.argv) > 2:
    for i in json.load(open(sys.argv[2] + "/manifest.json"))["instances"]:
        if i["asset"].startswith("speed_") and "mph_road" in i["asset"]: x, y, z = i["position_m"]; a = i["yaw_rad"]; sg.append([round(x + CX, 1), round(CY - z, 1), round(math.atan2(math.cos(a), -math.sin(a)), 3), int(i["asset"].split("_")[1])])
json.dump({"n": [nodes[i] for i in used], "e": edges, "s": sg}, open("src/mpg_net.json", "w"), separators=(",", ":")); import os
deg = {}
for e in edges:
    for n in e[2:4]: deg[n] = deg.get(n, 0) + 1
from collections import Counter
print("nodes", len(used), "edges", len(edges), "dropped", drop, "degrees", sorted(Counter(deg.values()).items()), "km", round(sum(len(e[9]) - 1 for e in edges) * 8 / 1000, 1), os.path.getsize("src/mpg_net.json") // 1024, "KB signs", sg)
g = {i: i for i in range(len(used))}
def fg(i):
    while g[i] != i: i = g[i]
    return i
for e in edges: g[fg(e[2])] = fg(e[3])
C = Counter(fg(i) for i in g); print("separate pieces", len(C), C.most_common(5), [sorted(set(e[1] for e in edges if fg(e[2]) == c)) for c, _ in C.most_common()[1:]])
print([(e[1], len(e[9]) * 8) for e in edges if len(e[9]) < 4])
