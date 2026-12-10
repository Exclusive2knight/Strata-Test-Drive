# Mission Strata revamp, new world v2: an organic map built only from road-kit pieces (see docs/REVAMP_PLAN.md, road rules).
#   python3 tools/kit_map.py <kit root> tools/kitmaps/world3.py props/kitmap.json
# Nothing is a square: an irregular six-sided freeway loop with a diamond interchange on every side, downtown turned off the compass
# and split by a winding river that runs between two irregular lakes, curving connector roads, two neighbourhoods inside the loop,
# and a winding country loop outside it with villages on curvy streets. Every road between two fixed ends is joined with
# `join` (two circular arcs made of bent kit straights, so any two road ends meet exactly); kit_map.py checks every joint.
import math, random
rnd = random.Random(20261208)
D2R = math.pi / 180

def dist(a, b): return math.hypot(a["x"] - b["x"], a["y"] - b["y"])
def dirv(h): return (math.sin(h * D2R), math.cos(h * D2R))
def hd(dx, dy): return math.degrees(math.atan2(dx, dy)) % 360

GR = [0.0]      # revamp: climb per metre for the pieces being laid (a ramp graded between two levels), see graded()
def run(a, base, L):
    cur = a
    while L > 96.0005:
        cur = K.add(f"{base}@96^{GR[0] * 96:.4f}" if GR[0] else base, cur)["out"]; L -= 96
    if L > 0.05: cur = K.add(f"{base}@{L:.4f}" + (f"^{GR[0] * L:.4f}" if GR[0] else ""), cur)["out"]
    return cur

def fill(a, b, base): return run(a, base, dist(a, b))

MINR = {"city4_st96": 60, "city2_st96": 24, "res2_st96": 22, "rural2_st96": 45, "rural2p_st96": 45, "city4_st96": 60, "city5_st96": 70, "fwy3g_st96": 450}
ARCS = []

def arc(cur, base, P, T, Q):
    """one circular arc from the open end `cur` (at P heading along T) to the point Q, as bent straights of <= 96 m"""
    cx, cy = Q[0] - P[0], Q[1] - P[1]; c = math.hypot(cx, cy)
    if c < 0.01: return cur
    ang = math.atan2(T[0] * cy - T[1] * cx, T[0] * cx + T[1] * cy)      # + : the chord is to the left of the heading
    turn = 2 * ang
    if abs(turn) < 1e-5: return run(cur, base, c)
    R = c / (2 * math.sin(abs(turn) / 2)); L = R * abs(turn); Rk = R if turn < 0 else -R    # kit: R > 0 bends right
    if R < MINR.get(base, 20): raise ValueError(f"{base}: radius {R:.1f} m too tight at {P[0]:.0f},{P[1]:.0f}")
    ARCS.append((base, R))
    n = max(1, math.ceil(L / 96 - 1e-9))
    for _ in range(n): cur = K.add(f"{base}@{L / n:.4f}~{Rk:.4f}" + (f"^{GR[0] * L / n:.4f}" if GR[0] else ""), cur)["out"]
    return cur

def join(a, x, y, h_arrive, base):
    """from the open end a to the point (x, y) arriving heading h_arrive: a biarc (two arcs, equal tangent lengths)"""
    p1 = (a["x"], a["y"]); t1 = dirv(a["h"]); p2 = (x, y); t2 = dirv(h_arrive)
    v = (p2[0] - p1[0], p2[1] - p1[1]); t = (t1[0] + t2[0], t1[1] + t2[1]); vt = v[0] * t[0] + v[1] * t[1]; vv = v[0] ** 2 + v[1] ** 2
    k = 2 * (1 - (t1[0] * t2[0] + t1[1] * t2[1]))
    d = vv / (4 * (v[0] * t2[0] + v[1] * t2[1])) if abs(k) < 1e-9 else (-vt + math.sqrt(vt * vt + k * vv)) / k
    q1 = (p1[0] + d * t1[0], p1[1] + d * t1[1]); q2 = (p2[0] - d * t2[0], p2[1] - d * t2[1]); pm = ((q1[0] + q2[0]) / 2, (q1[1] + q2[1]) / 2)
    cur = arc(a, base, p1, t1, pm)
    return arc(cur, base, (cur["x"], cur["y"]), dirv(cur["h"]), p2)

def join_to(a, b, base, via=()):
    """from open end a to open end b (b faces back at us), through waypoints (x, y, heading)"""
    cur = a
    for (x, y, h) in via: cur = join(cur, x, y, h, base)
    join(cur, b["x"], b["y"], (b["h"] + 180) % 360, base)

def graded(a, b, base, via=()):
    """join_to from a to b, climbing evenly from a's height to b's: laid once to measure, taken up, and laid again graded"""
    n_p, n_c, n_a = len(K.place), len(K.conns), len(ARCS)
    join_to(a, b, base, via)
    L = sum(float(nm.split("@")[1].split("~")[0].split("^")[0]) for nm, *_ in K.place[n_p:])
    del K.place[n_p:]; del K.conns[n_c:]; del ARCS[n_a:]; a["used"] = False
    GR[0] = (b["z"] - a["z"]) / L; join_to(a, b, base, via); GR[0] = 0.0

def wiggle(a, b, n, amp):
    """n waypoints between a and b, pushed sideways at random up to amp metres, headings along the way"""
    pts = []
    for k in range(1, n + 1):
        f = k / (n + 1); x = a["x"] + (b["x"] - a["x"]) * f; y = a["y"] + (b["y"] - a["y"]) * f
        h = hd(b["x"] - a["x"], b["y"] - a["y"]); s = rnd.uniform(-amp, amp); nx, ny = dirv(h + 90)
        pts.append([x + nx * s, y + ny * s])
    out = []
    for k, (x, y) in enumerate(pts):
        px, py = (pts[k - 1] if k else (a["x"], a["y"])); qx, qy = (pts[k + 1] if k + 1 < len(pts) else (b["x"], b["y"]))
        out.append((x, y, hd(qx - px, qy - py)))
    return out

def facing(c, d):
    best = min(c.values(), key=lambda v: abs(((v["h"] - d + 180) % 360) - 180))
    return best

# ---------------------------------------------------------------- downtown: a grid split by a winding river
TH = 0.0   # due north: the airport, mall, garage and the old map's places were all built for an unturned grid
CT, ST = math.cos(TH * D2R), math.sin(TH * D2R)
def rot(x, y): return (x * CT + y * ST, -x * ST + y * CT)              # local grid -> world (clockwise by TH)
def loc(x, y): return (x * CT - y * ST, x * ST + y * CT)
P = 180.0; CM = 4; COLS = range(-CM, CM + 1)
# column positions: every 180 m, except that the block between -360 and -206.4 is exactly the old Fort St garage's block (153.6 m between street
# centres), so the garage's ways in and out meet the streets as they did
XS_ = {i: i * P for i in COLS}; XS_[-1] = -206.4
def XS(i): return XS_[i]
NORTH = [540.0, 360.0, 180.0, 0.0, -180.0]; SOUTH = [-800.0, -980.0, -1160.0, -1340.0]; ROWS = NORTH + SOUTH
RIVER_Y = -490.0; BRIDGES = (-3, 0, 3)
OUT = {(CM, 0.0): {90}, (-CM, 0.0): {270}, (0, NORTH[0]): {0}, (0, SOUTH[-1]): {180}}
def p_ns(i): return "CITY4" if i == 0 else "CITY2"
def p_ew(y): return "CITY4" if y == 0.0 else "CITY2"
def north_of(y):
    L = NORTH if y in NORTH else SOUTH; k = L.index(y); return L[k - 1] if k > 0 else None
def south_of(y):
    L = NORTH if y in NORTH else SOUTH; k = L.index(y); return L[k + 1] if k < len(L) - 1 else None
def dirs(i, y):
    d = set(OUT.get((i, y), set()))
    if i < CM: d.add(90)
    if i > -CM: d.add(270)
    if north_of(y) is not None or (y == SOUTH[0] and i in BRIDGES): d.add(0)
    if south_of(y) is not None or (y == NORTH[-1] and i in BRIDGES): d.add(180)
    return d
X = {}; CORNERS = []
for y in ROWS:
    for i in COLS:
        d = dirs(i, y); wx, wy = rot(XS(i), y)
        if len(d) == 2: CORNERS.append((i, y, d)); continue
        if len(d) == 4:
            ns, ew = p_ns(i), p_ew(y)
            nm, h = ("x_city4_4way", 0) if ns == ew == "CITY4" else ("x_city4_city2_4way", 0) if ns == "CITY4" else ("x_city4_city2_4way", 90) if ew == "CITY4" else ("x_city2_4way", 0)
        else:
            miss = ({0, 90, 180, 270} - d).pop(); nm, h = "x_city2_T", (miss - 270) % 360
        X[i, y] = K.start(nm, wx, wy, (h + TH) % 360)
def leg(i, y, d): return facing(X[i, y], (d + TH) % 360)
def base_of(c): return {"CITY2": "city2_st96", "CITY4": "city4_st96", "CITY5": "city5_st96", "RES2": "res2_st96", "RURAL2": "rural2_st96"}[c["prof"]]
for (i, y) in list(X):
    if (i + 1, y) in X: a = leg(i, y, 90); fill(a, leg(i + 1, y, 270), base_of(a))
    n = north_of(y)
    if n is not None and (i, n) in X: a = leg(i, y, 0); fill(a, leg(i, n, 180), base_of(a))
for (i, y, d) in CORNERS:
    a, b = sorted(d)
    if (a + 270) % 360 != b: a, b = b, a
    nb = lambda dd: (i + (1 if dd == 90 else -1), y) if dd in (90, 270) else (i, north_of(y) if dd == 0 else south_of(y))
    la = leg(*nb(a), (a + 180) % 360); lb = leg(*nb(b), (b + 180) % 360)
    cx, cy = rot(XS(i), y)
    c = run(la, "city2_st96", math.hypot(cx - la["x"], cy - la["y"]) - 18)
    c = K.add("city2_c90r18", c)["out"]; fill(c, lb, "city2_st96")
for i in BRIDGES:
    # the kit's steel-girder river bridge (144 m, deck level with the street, piers in the river), centred over the water
    n = leg(i, NORTH[-1], 180); s = leg(i, SOUTH[0], 0)
    br = "bridge_river_city4_144" if n["prof"] == "CITY4" else "bridge_river_city2_144"
    if i == 0:
        # Woodward Ave crosses on the Chicago-style double-leaf drawbridge (props/db): 110 m from road end to road end. The kit lays a plain
        # straight there that it doesn't draw (!x): the road for traffic and physics; the game draws the bridge model on it
        c = run(n, base_of(n), (loc(n["x"], n["y"])[1] - RIVER_Y) - 55)
        K.drawbridge = {"x": c["x"] + dirv(c["h"])[0] * 55, "y": c["y"] + dirv(c["h"])[1] * 55, "h": c["h"]}
        c = K.add("city4_st96@110.0000!x", c)["out"]
        fill(c, s, base_of(s)); continue
    c = run(n, base_of(n), (loc(n["x"], n["y"])[1] - RIVER_Y) - 72)
    c = K.add(br, c)["out"]
    fill(c, s, base_of(s))
# the Fort St parking garage: in the block north of Main St between the streets at x = -360 and -206.4, 45 m south of the street above it
K.garage = {"cx": (XS(-2) + XS(-1)) / 2, "cy": NORTH[2] - 45.0}
DT_OUT = {"N": leg(0, NORTH[0], 0), "E": leg(CM, 0.0, 90), "S": leg(0, SOUTH[-1], 180), "W": leg(-CM, 0.0, 270)}

# the river: through the gap, crossing under each bridge square-on and wandering between them, then curving off to the lakes
riv = []
for k in range(-46, 47):
    lx = k * 20.0
    if abs(lx) <= 3 * P: off = 55 * math.sin(math.pi * lx / (3 * P))       # zero at each bridge (x = 0, +-540)
    else: s = (abs(lx) - 3 * P) / 380; off = (1 if lx > 0 else -1) * 0 - 140 * s * s * (1 if lx > 0 else -0.6)
    riv.append(rot(lx, RIVER_Y + off))
def blob(lx, ly, parts):
    return [{"k": "lake", "name": nm, "x": rot(lx + dx, ly + dy)[0], "y": rot(lx + dx, ly + dy)[1], "rx": rx, "ry": ry} for (nm, dx, dy, rx, ry) in parts]
E0 = loc(*riv[-1]); W0 = loc(*riv[0])
K.water = [{"k": "river", "name": "Harbor River", "w": 40, "bh": 7.0, "rp": 144, "pts": [[round(x, 2), round(y, 2)] for x, y in riv]}]
K.water += blob(W0[0] - 130, W0[1] + 20, [("West Reservoir", 0, 0, 190, 130), ("West Reservoir", -150, 90, 140, 110), ("West Reservoir", 60, -110, 120, 80)])
K.water += blob(E0[0] + 150, E0[1] - 40, [("Harbor Basin", 0, 0, 210, 140), ("Harbor Basin", 170, -80, 150, 120), ("Harbor Basin", -40, -170, 110, 90)])
# downtown zones (axis boxes round each turned half; the river bank between them stays park)
def bbox(pts, m):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; return [round(min(xs) - m), round(max(xs) + m), round(min(ys) - m), round(max(ys) + m)]
# one box per block (the grid is turned, so one big box would spill over the river bank); a block's box reaches to the middle of its streets
K.city = []
for half in (NORTH, SOUTH):
    for r in range(len(half) - 1):
        for i in range(-CM, CM):
            K.city.append(bbox([rot(x, y) for x in (XS(i), XS(i + 1)) for y in (half[r], half[r + 1])], 6))
# strips along the outside of the outer streets (shopfronts face them), never on the river side
for (y0, y1) in ((NORTH[0], NORTH[0] + 40), (SOUTH[-1] - 40, SOUTH[-1])):
    for i in range(-CM, CM): K.city.append(bbox([rot(x, y) for x in (XS(i), XS(i + 1)) for y in (y0, y1)], 0))
for half in (NORTH, SOUTH):
    for r in range(len(half) - 1):
        for (x0, x1) in ((XS(-CM) - 40, XS(-CM)), (XS(CM), XS(CM) + 40)):
            K.city.append(bbox([rot(x, y) for x in (x0, x1) for y in (half[r], half[r + 1])], 0))


# where a drive starts: eastbound on Main St, outside lane, between the middle avenue and the next street (psi: radians from east, ccw)
_sx, _sy = rot(100.0, -5.4); K.start_pt = {"x": round(_sx, 2), "y": round(_sy, 2), "h": round(-TH * D2R, 4)}

# ---------------------------------------------------------------- the freeway: an irregular six-sided loop (median line), 650 m curves
C0 = (0.0, -400.0)
SPEC = [(8, 3150), (62, 2800), (128, 3300), (188, 2900), (245, 3250), (305, 2950)]      # math angle (deg, ccw from east), distance from C0
V = [(C0[0] + r * math.cos(a * D2R), C0[1] + r * math.sin(a * D2R)) for a, r in SPEC][::-1]  # listed clockwise, so the A carriageway turns right
NV = len(V); FR = 650.0
def vh(k): a, b = V[k % NV], V[(k + 1) % NV]; return hd(b[0] - a[0], b[1] - a[1])
def tl(k): t = ((vh(k) - vh(k - 1) + 540) % 360) - 180; return FR * math.tan(abs(t) * D2R / 2)
SIDES = []
for k in range(NV):
    a, b = V[k], V[(k + 1) % NV]; h = vh(k); ux, uy = dirv(h)
    s0 = (a[0] + ux * tl(k), a[1] + uy * tl(k)); L = math.dist(a, b) - tl(k) - tl(k + 1)
    SIDES.append((s0, h, L))

def carriageway(rev):
    """one direction all the way round; returns [(exit ramp, entrance ramp)] per side (in side order)"""
    order = list(range(NV)) if not rev else [(-k) % NV for k in range(NV)]
    ramps = {}; first = None; cur = None
    for n, k in enumerate(order):
        s0, h, L = SIDES[k]
        if rev: ux, uy = dirv(h); s0 = (s0[0] + ux * L, s0[1] + uy * L); h = (h + 180) % 360
        if cur is None: st = K.start("fwy3g_st96@48", s0[0], s0[1], h); first = st["in"]; cur = st["out"]; done = 48
        else: cur = join(cur, s0[0], s0[1], h, "fwy3g_st96"); done = 0
        if k == CL:          # the cloverleaf: exit, up 7 m over M-59 on the weaving section between the two loops, down, entrance
            cur = run(cur, "fwy3g_st96", L / 2 - 804 - done); ex = K.add("fwy3g_exit_336", cur); cur = K.add("fwy3g_rise7_240", ex["out"])["out"]
            W = K.add("fwy3g_weave_aux_lane_456", cur); cur = K.add("fwy3g_fall7_240", W["out"])["out"]
            en = K.add("fwy3g_entrance_432", cur); cur = run(en["out"], "fwy3g_st96", L - L / 2 - 900)
            ramps[k] = (ex["ramp"], en["ramp"], W["ramp_in"], W["ramp_out"]); continue
        pre = L / 2 - 755.8 - done
        cur = run(cur, "fwy3g_st96", pre); ex = K.add("fwy3g_exit_336", cur); cur = run(ex["out"], "fwy3g_st96", 839.6)
        en = K.add("fwy3g_entrance_432", cur); cur = run(en["out"], "fwy3g_st96", L - L / 2 - 419.8 - 432)
        ramps[k] = (ex["ramp"], en["ramp"])
    join(cur, first["x"], first["y"], (first["h"] + 180) % 360, "fwy3g_st96")
    return ramps
CL = 5          # the east side: a full cloverleaf with M-59 instead of a diamond
RA = carriageway(False); RB = carriageway(True)

def terminal(exit_ramp, entr_ramp):
    c = K.add("ramp1_c30r150_R", exit_ramp)["out"]; c = K.add("ramp1_c30r150_L", c)["out"]
    c = K.add("ramp1_rise7_144", c)["out"]; c = K.add("ramp1_st96@48", c)["out"]
    T = K.add("x_city5_ramps_diamond_terminal", c, via="leg_S")
    c = K.add("ramp1_st96@48", T["leg_N"])["out"]; c = K.add("ramp1_fall7_144", c)["out"]
    c = K.add("ramp1_c30r150_L", c)["out"]; K.add("ramp1_c30r150_R", c)
    return T

def centroid(): return (sum(v[0] for v in V) / NV, sum(v[1] for v in V) / NV)
GC = centroid()
DIAM = {}
def cloverleaf(k):
    """I-38 (up on the weaving section) over M-59, a short four-lane freeway: a loop ramp in each quadrant for the left turns,
    an outer ramp round it for the right turns, each freeway weaving between its two loops. M-59 hands over to the game's own
    road at each end (60 m), then a five-lane street carries on. Local frame: y along I-38's A carriageway, x to its right."""
    s0, h, L = SIDES[k]; F = dirv(h); R = dirv(h + 90); P0 = (s0[0] + F[0] * L / 2, s0[1] + F[1] * L / 2)
    W = lambda x, y: (P0[0] + x * R[0] + y * F[0], P0[1] + x * R[1] + y * F[1])
    H = lambda vx, vy: hd(vx * R[0] + vy * F[0], vx * R[1] + vy * F[1])
    gB = 150.0; XE = 228 + gB + 432
    def fwy(x0, sg):      # one M-59 carriageway from x0 heading sg (+1 inward, along +x): st, exit, st, weave, st, entrance
        st = K.start("fwy2b_st96", *W(x0, 0), H(sg, 0)); c = K.add("fwy2b_exit_336", st["out"]); ex = c["ramp"]
        c = run(c["out"], "fwy2b_st96", gB); w = K.add("fwy2b_weave_aux_lane_456", c); c = run(w["out"], "fwy2b_st96", gB)
        en = K.add("fwy2b_entrance_432", c); return st["in"], en["out"], ex, en["ramp"], w["ramp_in"], w["ramp_out"]
    eb = fwy(-XE, 1); wb = fwy(XE, -1)
    # the north-east quadrant in local terms (x, y, direction): the loop from I-38 A to M-59 westbound, the outer ramp from M-59
    # westbound to I-38 A; the other three are this turned round and mirrored
    LOOP = [(81.35, 273, 1, 0), (228, 273, 1, 0), (288, 213, 0, -1), (288, 86.75, 0, -1)]   # (a tighter first corner: off the freeway's falling embankment sooner)
    OUTR = [(318, 86.75, 0, 1), (318, 318, 0, 1), (258, 378, -1, 0), (126.35, 378, -1, 0)]
    def tf(P, sx, sy, rev):
        Q = [(x * sx, y * sy, vx * sx, vy * sy) for (x, y, vx, vy) in P]
        if rev: Q = [(x, y, -vx, -vy) for (x, y, vx, vy) in Q[::-1]]
        return [(*W(x, y), H(vx, vy)) for (x, y, vx, vy) in Q]
    A, B = RA[k], RB[k]
    # (from, to, waypoints): A = I-38 A (+y), B = I-38 B (-y); eb = M-59 inward (+x), wb = outward (-x)
    graded(A[3], wb[4], "ramp1_st96", tf(LOOP, 1, 1, False))        # NE loop: A -> wb
    graded(B[3], eb[4], "ramp1_st96", tf(LOOP, -1, -1, False))      # SW loop: B -> eb
    graded(eb[5], A[2], "ramp1_st96", tf(LOOP, 1, -1, True))        # SE loop: eb -> A
    graded(wb[5], B[2], "ramp1_st96", tf(LOOP, -1, 1, True))        # NW loop: wb -> B
    join_to(wb[2], A[1], "ramp1_st96", tf(OUTR, 1, 1, False))       # NE outer: wb -> A
    join_to(eb[2], B[1], "ramp1_st96", tf(OUTR, -1, -1, False))     # SW outer: eb -> B
    join_to(A[0], eb[3], "ramp1_st96", tf(OUTR, 1, -1, True))       # SE outer: A -> eb
    join_to(B[0], wb[3], "ramp1_st96", tf(OUTR, -1, 1, True))       # NW outer: B -> wb
    # the hand-overs: M-59's ends (both carriageways meet on the median line), 60 m of the game's road, then a five-lane street
    ends = {}; K.clover = {"name": "M-59", "c": [round(P0[0], 2), round(P0[1], 2)], "r": XE + 80, "links": []}
    for sg in (1, -1):
        P = W(sg * XE, 0); Q = W(sg * (XE + 60), 0); st = K.start("city5_st96@24", *Q, H(sg, 0))
        CLS.extend([st["in"]] + [c for c in K.conns if c["used"] is False and abs(c["x"] - P[0]) < 0.05 and abs(c["y"] - P[1]) < 0.05])
        K.clover["links"].append([round(P[0], 3), round(P[1], 3), round(Q[0], 3), round(Q[1], 3)]); ends[sg] = st["out"]
    inner = min((1, -1), key=lambda sg: math.hypot(ends[sg]["x"] - GC[0], ends[sg]["y"] - GC[1]))
    K.clover["out"] = [round(v, 2) for v in W(-inner * (XE + 84), 0)]
    return {"in": ends[inner], "out": ends[-inner], "c": P0}

CLS = []          # the cloverleaf's hand-overs (listed with K.stubs below)
for k in range(NV):
    if k == CL: DIAM[k] = cloverleaf(k); continue
    TA = terminal(*RA[k]); TB = terminal(*RB[k])
    la, lb = [TA["leg_E"], TA["leg_W"]], [TB["leg_E"], TB["leg_W"]]
    ia, ib = min(((a, b) for a in la for b in lb), key=lambda q: dist(*q))
    d = dist(ia, ib)
    c = K.add(f"city5_st96@{(d - 60) / 2:.4f}", ia)["out"]; c = K.add("overpass_city5_concrete_60", c)["out"]; K.add(f"city5_st96@{(d - 60) / 2:.4f}", c)
    oa = next(l for l in la if l is not ia); ob = next(l for l in lb if l is not ib)
    ends = [K.add("approach_city5_rise7_144", o, via="out")["in"] for o in (oa, ob)]
    inner = min(ends, key=lambda e: math.hypot(e["x"] - GC[0], e["y"] - GC[1])); outer = next(e for e in ends if e is not inner)
    s0, h, L = SIDES[k]; ux, uy = dirv(h)
    DIAM[k] = {"in": inner, "out": outer, "c": (s0[0] + ux * L / 2, s0[1] + uy * L / 2)}

# ---------------------------------------------------------------- the Clinton River: in from the north-east edge of the map, under
# the country road, the railroad and I-38 (between two interchanges, clear of the ramps), into Clinton Lake inside the loop
_ra = 18.0 * D2R
def _rp(r, off=0.0): return (C0[0] + math.cos(_ra) * r - math.sin(_ra) * off, C0[1] + math.sin(_ra) * r + math.cos(_ra) * off)
K.water.append({"k": "river", "name": "Clinton River", "w": 36, "bh": 6.0, "rp": 0, "pts": [[round(v, 2) for v in _rp(r, 22 * math.sin(r / 260.0) * min(1.0, abs(r - 2860) / 220.0, abs(r - 3500) / 220.0))] for r in range(2330, 5420, 30)]})
K.water += [{"k": "lake", "name": "Clinton Lake", "x": round(_rp(2250)[0], 1), "y": round(_rp(2250)[1], 1), "rx": 150, "ry": 105},
            {"k": "lake", "name": "Clinton Lake", "x": round(_rp(2180, 70)[0], 1), "y": round(_rp(2180, 70)[1], 1), "rx": 110, "ry": 85}]

# ---------------------------------------------------------------- inside the loop: four interchanges lead downtown, two to neighbourhoods
def ang_from(p, q): return hd(q[0] - p[0], q[1] - p[1])
left = set(DIAM); link = {}
for nm, hdg in (("N", TH), ("E", TH + 90), ("S", TH + 180), ("W", TH + 270)):
    k = min(left, key=lambda k: abs(((ang_from(C0, DIAM[k]["c"]) - hdg + 180) % 360) - 180)); left.discard(k); link[k] = nm
def suburb(entry, D=160.0):
    """a grid of x_res2_4way crossroads D apart, entered from `entry` (a RES2 end heading in); cul-de-sacs off the outside"""
    hw = 22.75; gap = D - 2 * hw; X = {}
    X[0, 0] = K.add("x_res2_4way", run(entry, "res2_st96", 60.0), via="leg_E")
    for i in (1, 2): X[i, 0] = K.add("x_res2_4way", run(X[i - 1, 0]["leg_W"], "res2_st96", gap), via="leg_E")
    for i in range(3):
        X[i, 1] = K.add("x_res2_4way", run(X[i, 0]["leg_N"], "res2_st96", gap), via="leg_S")
        X[i, -1] = K.add("x_res2_4way", run(X[i, 0]["leg_S"], "res2_st96", gap), via="leg_N")
    for j in (1, -1):
        for i in (0, 1): fill(X[i, j]["leg_W"], X[i + 1, j]["leg_E"], "res2_st96")
    def cds(leg, L): K.add("res2_culdesac", run(leg, "res2_st96", L))
    for j in (-1, 0, 1): cds(X[2, j]["leg_W"], 70.0)
    for i in range(3): cds(X[i, 1]["leg_N"], 60.0); cds(X[i, -1]["leg_S"], 60.0)
    for j in (1, -1): cds(X[0, j]["leg_E"], 30.0)
    return X

# the Somerset Collection mall, on the road from downtown to the west interchange. Its six-lane Grand River Ave runs due east-west through the
# middle of it (the mall model can't turn) and is the game's own road (the model was made round it): the kit brings a road to each end.
# Old map: mall centre (-3100, 0), the boulevard from x = -2710 (east end) to -3600 (west end). Here the centre is MC.
MC = (-1520.0, 470.0); K.mall = {"cx": MC[0], "cy": MC[1]}
ME = (MC[0] + 390.0, MC[1]); MW = (MC[0] - 500.0, MC[1])
K.stubs = list(CLS)
for k, nm in link.items():
    if nm == "W":
        t = K.add("city4_to_city5_turnlane_48", DT_OUT[nm]); end = join(t["out"], ME[0], ME[1], 270.0, "city5_st96"); K.stubs.append(end)
        end = join(DIAM[k]["in"], MW[0], MW[1], 90.0, "city5_st96"); K.stubs.append(end)
        continue
    t = K.add("city4_to_city5_turnlane_48", DT_OUT[nm]); a = DIAM[k]["in"]; b = t["out"]
    if nm == "N":
        # Woodward Ave north: 250 m out of downtown, the island-divided entrance to Parkside, a little subdivision east of it
        c = run(b, "city5_st96", 250.0); S = K.add("x_city5_subdivision_entry_T", c, via="leg_S"); b = S["leg_N"]
        e = K.add("res2_subdivision_entry_36", S["leg_E"], via="out")["in"]
        c = run(e, "res2_st96", 60.0); X1 = K.add("x_res2p_res2_4way", c, via="leg_W")
        c = run(X1["leg_E"], "res2_st96", 260.0 - 49.2); X2 = K.add("x_res2p_res2_4way", c, via="leg_W")
        c = run(X2["leg_E"], "res2_st96", 40.0); K.add("res2_culdesac", c)
        # Park Ln: a parking street (cars parked along both kerbs, two of the spaces with chargers) that rings the middle street:
        # out of each crossroads north and south, a 24 m corner, 212 m straight along, a corner back and into the other crossroads
        R = 24.0
        for lg, sg in (("leg_N", 1), ("leg_S", -1)):
            c = run(X1[lg], "res2p_st96", 30.0); c = join(c, c["x"] + R, c["y"] + sg * R, 90.0, "res2p_st96")
            c = run(c, "res2p_st96", X2[lg]["x"] - R - c["x"]); c = join(c, c["x"] + R, c["y"] - sg * R, 180.0 if sg > 0 else 0.0, "res2p_st96")
            fill(c, X2[lg], "res2p_st96")
            if sg > 0: K.park = {"x": (X1[lg]["x"] + X2[lg]["x"]) / 2, "y": c["y"] + 0.0}
        # Maple Grove, a suburb west of Woodward Ave further north: an island-divided entrance, then a 3 x 3 grid of residential
        # streets (blocks 160 m apart) with cul-de-sacs off every outer side
        c = run(b, "city5_st96", 300.0); S2 = K.add("x_city5_subdivision_entry_T", c, via="leg_N"); b = S2["leg_S"]
        suburb(K.add("res2_subdivision_entry_36", S2["leg_E"], via="out")["in"])
    mx, my = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2
    join_to(a, b, "city5_st96", via=[(mx, my, hd(b["x"] - a["x"], b["y"] - a["y"]))])

def village(entry, home, size, base="res2_st96", tee="x_res2_T"):
    """a T where the road comes in, then a curvy residential loop round `home` back to the T (no dead ends)"""
    h_in = hd(home[0] - entry["x"], home[1] - entry["y"])
    ex, ey = dirv(h_in); tx, ty = home[0] - ex * size, home[1] - ey * size
    # the T's stem (leg_E) faces back along the road: leg_E heading = h_in + 180 -> piece heading = h_in + 90
    T = K.start(tee, tx, ty, (h_in + 90) % 360)
    cur = join(entry, T["leg_E"]["x"], T["leg_E"]["y"], (T["leg_E"]["h"] + 180) % 360, base if entry["prof"] in ("RES2", "CITY2") else "rural2_st96")
    # loop: out of leg_N, round the far side of `home`, back into leg_S; waypoints on a lumpy circle
    pts = []; n = 5; side = 1
    for j in range(1, n + 1):
        a = (h_in + 90 * side - 180 * side * j / (n + 1)) % 360    # sweeps from one side round the far end to the other
        r = size * rnd.uniform(0.85, 1.15); dx, dy = dirv(a); pts.append((home[0] + dx * r, home[1] + dy * r))
    via = []
    for j, (x, y) in enumerate(pts):
        px, py = pts[j - 1] if j else (T["leg_N"]["x"], T["leg_N"]["y"]); qx, qy = pts[j + 1] if j + 1 < len(pts) else (T["leg_S"]["x"], T["leg_S"]["y"])
        via.append((x, y, hd(qx - px, qy - py)))
    start, end = (T["leg_N"], T["leg_S"])
    # go round whichever way the waypoints run
    if dist(start, {"x": pts[0][0], "y": pts[0][1]}) > dist(end, {"x": pts[0][0], "y": pts[0][1]}): start, end = end, start
    join_to(start, end, base, via=via)
    return T

def town(entry, home, D=120.0):
    """Millbrook: a small town. A 3 x 3 grid of town streets D apart (corner blocks of shops), its outer ends tied together in pairs
    by crescents and one loop so there are no dead ends; the road in arrives at the top-left corner"""
    h_in = round(hd(home[0] - entry["x"], home[1] - entry["y"]) / 90.0) * 90.0 % 360; g = D - 47.5   # square to the map, so each block is one box
    X = {}; ux, uy = dirv(h_in); tx, ty = home[0] - ux * D, home[1] - uy * D
    X[0, 1] = K.start("x_city2_4way", tx - dirv(h_in + 90)[0] * D, ty - dirv(h_in + 90)[1] * D, (h_in + 180) % 360)   # leg_N faces the road in
    join(entry, X[0, 1]["leg_N"]["x"], X[0, 1]["leg_N"]["y"], (X[0, 1]["leg_N"]["h"] + 180) % 360, "city2_st96")
    for i in (1, 2): X[i, 1] = K.add("x_city2_4way", run(X[i - 1, 1]["leg_E"], "city2_st96", g), via="leg_W")
    X[0, 0] = K.add("x_city2_4way", run(X[0, 1]["leg_S"], "city2_st96", g), via="leg_N")
    X[1, 0] = K.add("x_city2_4way", run(X[1, 1]["leg_S"], "city2_st96", g), via="leg_N")
    T = K.add("x_city2_T", run(X[2, 1]["leg_S"], "city2_st96", g), via="leg_S")      # turned round: leg_S north, leg_E west, leg_N south
    X[2, 0] = {"leg_N": T["leg_S"], "leg_W": T["leg_E"], "leg_S": T["leg_N"]}
    for i in range(3): X[i, -1] = K.add("x_city2_4way", run(X[i, 0]["leg_S"], "city2_st96", g), via="leg_N")
    fill(X[0, 0]["leg_E"], X[1, 0]["leg_W"], "city2_st96"); fill(X[1, 0]["leg_E"], X[2, 0]["leg_W"], "city2_st96")
    fill(X[0, -1]["leg_E"], X[1, -1]["leg_W"], "city2_st96"); fill(X[1, -1]["leg_E"], X[2, -1]["leg_W"], "city2_st96")
    def cres(a, b, out=40.0):
        """two outward ends side by side: out, a half circle round, and back in"""
        ox, oy = dirv(a["h"]); a2 = run(a, "city2_st96", out); b2 = run(b, "city2_st96", out); R = dist(a2, b2) / 2
        mx, my = (a2["x"] + b2["x"]) / 2 + ox * R, (a2["y"] + b2["y"]) / 2 + oy * R
        join_to(a2, b2, "city2_st96", via=[(mx, my, hd(b2["x"] - a2["x"], b2["y"] - a2["y"]))])
    cres(X[1, 1]["leg_N"], X[2, 1]["leg_N"]); cres(X[2, 1]["leg_E"], X[2, -1]["leg_E"]); cres(X[2, -1]["leg_S"], X[1, -1]["leg_S"]); cres(X[0, 0]["leg_W"], X[0, 1]["leg_W"])
    # the last corner: out of the bottom-left crossroads' south leg, round, and back in from the west
    a = run(X[0, -1]["leg_S"], "city2_st96", 30.0); b = run(X[0, -1]["leg_W"], "city2_st96", 30.0); sx, sy = dirv(a["h"]); wx, wy = dirv(b["h"])
    join_to(a, b, "city2_st96", via=[(a["x"] + sx * 45 + wx * 30, a["y"] + sy * 45 + wy * 30, b["h"]), (b["x"] + wx * 45 + sx * 30, b["y"] + wy * 45 + sy * 30, (a["h"] + 180) % 360)])
    # the shops: each block between the crossroads is town (the builders fill it with low brick buildings facing the streets)
    cen = {k: ((v["leg_N"]["x"] + v["leg_S"]["x"]) / 2, (v["leg_N"]["y"] + v["leg_S"]["y"]) / 2) for k, v in X.items()}
    for i in range(2):
        for j in (0, -1):
            K.city.append(bbox([cen[i, j], cen[i + 1, j], cen[i, j + 1], cen[i + 1, j + 1]], 6))
    K.town = {"name": "Millbrook", "x": round(home[0], 1), "y": round(home[1], 1)}

TOWN_K = sorted(left)[0] if left else None
for k in sorted(left):
    a = DIAM[k]["in"]; c = K.add("city5_to_city4_48", a)["out"]; c = K.add("city4_to_city2_narrow_48", c)["out"]
    cx, cy = DIAM[k]["c"]; home = (cx + (C0[0] - cx) * 0.30, cy + (C0[1] - cy) * 0.30)
    if k == TOWN_K:
        for _ in range(5): rnd.uniform(0.85, 1.15)          # keep the random stream as the village had it, so the rest of the map stays put
        town(c, home)
    else: village(c, home, 190, base="city2_st96", tee="x_city2_T")

def bigcity(entry, home, nx=4, ny=3, D=150.0):
    """Lakeport, the second city: a nx x ny grid of four-lane avenues D apart (each block filled by the builders, towers in the middle),
    entered at the top-left corner from the country road. The outer ends pair off round the outside (crescents, and a loop at the corner
    where two meet on one crossroads); the one left over at the top-left leads out to a residential suburb"""
    h_in = round(hd(home[0] - entry["x"], home[1] - entry["y"]) / 90.0) * 90.0 % 360; g = D - 50.5
    ux, uy = dirv(h_in); rx, ry = dirv(h_in + 90); tx, ty = home[0] - ux * D * (ny - 1) / 2 - rx * D * (nx - 1) / 2, home[1] - uy * D * (ny - 1) / 2 - ry * D * (nx - 1) / 2
    X = {}; top = ny - 1
    X[0, top] = K.start("x_city4_4way", tx, ty, (h_in + 180) % 360)        # leg_N faces the road in, leg_E runs along the top row
    c = K.add("city2_to_city4_widen_48", entry)["out"]
    join(c, X[0, top]["leg_N"]["x"], X[0, top]["leg_N"]["y"], (X[0, top]["leg_N"]["h"] + 180) % 360, "city4_st96")
    for i in range(1, nx): X[i, top] = K.add("x_city4_4way", run(X[i - 1, top]["leg_E"], "city4_st96", g), via="leg_W")
    for i in range(nx):
        for j in range(top - 1, -1, -1): X[i, j] = K.add("x_city4_4way", run(X[i, j + 1]["leg_S"], "city4_st96", g), via="leg_N")
    for j in range(top):
        for i in range(nx - 1): fill(X[i, j]["leg_E"], X[i + 1, j]["leg_W"], "city4_st96")
    # the outside, clockwise from the road in
    ring = [((i, top), "leg_N") for i in range(1, nx)] + [((nx - 1, j), "leg_E") for j in range(top, -1, -1)] + [((i, 0), "leg_S") for i in range(nx - 1, -1, -1)] + [((0, j), "leg_W") for j in range(0, top + 1)]
    left_over = ring.pop()
    for n in range(0, len(ring), 2):
        (ka, la), (kb, lb) = ring[n], ring[n + 1]; a, b = X[ka][la], X[kb][lb]
        if ka == kb:          # one crossroads: out, round the corner, back in
            a2 = run(a, "city4_st96", 30.0); b2 = run(b, "city4_st96", 30.0); sx, sy = dirv(a2["h"]); wx, wy = dirv(b2["h"])
            join_to(a2, b2, "city4_st96", via=[(a2["x"] + sx * 120 + wx * 80, a2["y"] + sy * 120 + wy * 80, b2["h"]), (b2["x"] + wx * 120 + sx * 80, b2["y"] + wy * 120 + sy * 80, (a2["h"] + 180) % 360)])
        else:
            ox, oy = dirv(a["h"]); a2 = run(a, "city4_st96", 40.0); b2 = run(b, "city4_st96", 40.0); R = dist(a2, b2) / 2
            join_to(a2, b2, "city4_st96", via=[((a2["x"] + b2["x"]) / 2 + ox * R, (a2["y"] + b2["y"]) / 2 + oy * R, hd(b2["x"] - a2["x"], b2["y"] - a2["y"]))])
    k0, l0 = left_over; c = K.add("city4_to_city2_narrow_48", run(X[k0][l0], "city4_st96", 60.0))["out"]; c = run(c, "city2_st96", 120.0); suburb(c)
    cen = {k: ((v["leg_N"]["x"] + v["leg_S"]["x"]) / 2, (v["leg_N"]["y"] + v["leg_S"]["y"]) / 2) for k, v in X.items()}
    for i in range(nx - 1):
        for j in range(top): K.city.append(bbox([cen[i, j], cen[i + 1, j], cen[i, j + 1], cen[i + 1, j + 1]], 6))
    mx = sum(v[0] for v in cen.values()) / len(cen); my = sum(v[1] for v in cen.values()) / len(cen)
    K.city2 = {"name": "Lakeport", "x": round(mx, 1), "y": round(my, 1)}

# ---------------------------------------------------------------- outside: a winding country loop through a crossroads off each interchange
order = sorted(DIAM, key=lambda k: -ang_from(C0, DIAM[k]["c"]))     # clockwise round the map
SOUTH_K = min(DIAM, key=lambda k: DIAM[k]["c"][1])                 # the interchange furthest south
NORTH_K = max(DIAM, key=lambda k: DIAM[k]["c"][1])                 # the interchange furthest north
J = {}
for k in order:
    cx, cy = DIAM[k]["c"]; h_out = ang_from(C0, (cx, cy)) + rnd.uniform(-8, 8); ux, uy = dirv(h_out); r = rnd.uniform(950, 1250)
    if k == CL: r += 550                              # the cloverleaf reaches further out: its crossroads too
    J[k] = K.start("x_rural2_4way", cx + ux * r, cy + uy * r, h_out % 360)       # leg_S faces back to the interchange, leg_N out
    a = DIAM[k]["out"]; c = K.add("city5_to_city4_48", a)["out"]; c = K.add("city4_to_city2_narrow_48", c)["out"]
    b = J[k]["leg_S"]; join_to(c, b, "rural2_st96", via=wiggle(c, b, 1, 90))
    vh_ = h_out + rnd.choice([-1, 1]) * rnd.uniform(25, 55); vx, vy = dirv(vh_); r2 = rnd.uniform(450, 950); vs = rnd.uniform(160, 320)
    if k == SOUTH_K: continue                     # the southern crossroads leads to the airport instead (below)
    if k == NORTH_K:                              # the northern crossroads leads out to Lakeport, the second city
        for _ in range(5): rnd.uniform(0.85, 1.15)
        hx, hy = dirv(h_out); bigcity(J[k]["leg_N"], (J[k]["leg_N"]["x"] + hx * 620, J[k]["leg_N"]["y"] + hy * 620)); continue
    village(J[k]["leg_N"], (J[k]["leg_N"]["x"] + vx * r2, J[k]["leg_N"]["y"] + vy * r2), vs)
def mountain(entry, D):
    """Strata Peak: a T at the foot of a mountain, then two switchback roads climb its face from the T's two legs (four legs of three
    4 m rises each, 180-degree hairpins of two 90-degree r18 turns with 48 m between them), meeting across the top 48 m up. D: uphill"""
    ux, uy = dirv(D); fx, fy = entry["x"] + ux * 180, entry["y"] + uy * 180
    T = K.start("x_rural2_T", fx, fy, (D + 90) % 360)                     # leg_E (the stem) faces back down to the entry road
    join(entry, T["leg_E"]["x"], T["leg_E"]["y"], (T["leg_E"]["h"] + 180) % 360, "rural2_st96")
    def climb(c, first_left):
        c = run(c, "rural2_st96", 50.0); left = first_left
        for leg in range(4):
            for _ in range(3): c = K.add("rural2_rise4_96", c)["out"]
            if leg == 3: break
            turn = (lambda q: K.add("rural2_c90r18", q, via="out")["in"]) if left else (lambda q: K.add("rural2_c90r18", q)["out"])
            c = turn(c); c = run(c, "rural2_st96", 48.0); c = turn(c); left = not left
        return c
    a = climb(T["leg_N"], True); b = climb(T["leg_S"], False)        # leg_N heads right of D (uphill on its left), leg_S left of D
    fill(a, b, "rural2_st96")
    K.mtn = {"x": fx, "y": fy, "h": D}
    return T

MT_N = min((n for n in range(len(order)) if n % 2 == 1), key=lambda n: abs(((ang_from(C0, ((J[order[n]]["leg_S"]["x"] + J[order[(n + 1) % len(order)]]["leg_S"]["x"]) / 2, (J[order[n]]["leg_S"]["y"] + J[order[(n + 1) % len(order)]]["leg_S"]["y"]) / 2)) - 315 + 180) % 360) - 180))
for n, k in enumerate(order):
    k2 = order[(n + 1) % len(order)]
    a = facing(J[k], ang_from((J[k]["leg_S"]["x"], J[k]["leg_S"]["y"]), (J[k2]["leg_S"]["x"], J[k2]["leg_S"]["y"])))
    b = facing(J[k2], ang_from((J[k2]["leg_S"]["x"], J[k2]["leg_S"]["y"]), (J[k]["leg_S"]["x"], J[k]["leg_S"]["y"])))
    if n % 2 == 0:     # a hamlet half way along every other stretch: a T on the country road with a lane out to its own loop
        mx, my = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2; h_out = ang_from(C0, (mx, my)); ox, oy = dirv(h_out); mx += ox * 260; my += oy * 260
        Tq = K.start("x_rural2_T", mx, my, (h_out - 90) % 360)                  # leg_E (the stem) points out
        p_in, p_out = (Tq["leg_N"], Tq["leg_S"]) if dist(a, Tq["leg_N"]) < dist(a, Tq["leg_S"]) else (Tq["leg_S"], Tq["leg_N"])
        join_to(a, p_in, "rural2_st96", via=wiggle(a, p_in, 1, 120)); join_to(p_out, b, "rural2_st96", via=wiggle(p_out, b, 1, 120))
        va = h_out + rnd.uniform(-40, 40); qx, qy = dirv(va); rr = rnd.uniform(400, 800)
        village(Tq["leg_E"], (mx + qx * rr, my + qy * rr), rnd.uniform(180, 300))
    elif n == MT_N:    # Strata Peak, out past this stretch: a T on the country road and a road out to the mountain's foot
        mx, my = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2; h_out = ang_from(C0, (mx, my)); ox, oy = dirv(h_out); mx += ox * 200; my += oy * 200
        Tq = K.start("x_rural2_T", mx, my, (h_out - 90) % 360)
        p_in, p_out = (Tq["leg_N"], Tq["leg_S"]) if dist(a, Tq["leg_N"]) < dist(a, Tq["leg_S"]) else (Tq["leg_S"], Tq["leg_N"])
        join_to(a, p_in, "rural2_st96", via=wiggle(a, p_in, 1, 100)); join_to(p_out, b, "rural2_st96", via=wiggle(p_out, b, 1, 100))
        c = run(Tq["leg_E"], "rural2_st96", 160.0); mountain(c, h_out)
    else:              # a passing zone the whole way between the crossroads (dashed centre line: overtake when the other lane is clear)
        p0 = K.add("rural2_to_passing_12", a)["out"]; p1 = K.add("rural2_passing_end_12", b, via="out")["in"]
        join_to(p0, p1, "rural2p_st96", via=wiggle(a, b, 2, 160))
print("tightest arcs:", sorted(ARCS, key=lambda q: q[1] / MINR.get(q[0], 20))[:3])

# ---------------------------------------------------------------- Strata Metro Airport, south of the country loop
# The airport's own roads (John D. Dingell Dr to McNamara, W.G. Rogell Dr to Evans, the terminal curbs, the cargo road) are built by the game
# round the airport's centre (they have no kit pieces); the kit brings County Rd 40 to the two points where they start, arriving heading south.
# Old map: centre (1000, -5000), Dingell starts at (-1800, -3300), Rogell at (3700, -3300). Here everything moves by AO.
AO = (-800.0, -2000.0)
K.airport = {"cx": 1000.0 + AO[0], "cy": -5000.0 + AO[1]}
SD = (-1800.0 + AO[0], -3300.0 + AO[1]); SR = (3700.0 + AO[0], -3300.0 + AO[1])
jl = J[SOUTH_K]["leg_N"]                              # out of the southern crossroads, on toward the airport
M = K.start("x_city4_res2_T", jl["x"] + rnd.uniform(-60, 60), SD[1] + 260, 270)   # County Rd 40 through it east-west, its stem (leg_E) pointing north
join_to(jl, M["leg_E"], "rural2_st96", via=wiggle(jl, M["leg_E"], 1, 80))
w = M["leg_N"]                                        # heading west: the four-lane road curving round to arrive at Dingell Dr heading south
c = join(w, SD[0] + 360, w["y"], 270.0, "city4_st96"); end = join(c, SD[0], SD[1], 180.0, "city4_st96"); K.stubs.append(end)   # straight along, then one curve south
e_ = M["leg_S"]                                       # heading east to Rogell Dr: narrowing to two lanes before it
c = join(e_, SR[0] - 360, e_["y"], 90.0, "city4_st96"); end = join(c, SR[0], SR[1] + 48, 180.0, "city4_st96"); end = K.add("city4_to_city2_narrow_48", end)["out"]; K.stubs.append(end)

# ---------------------------------------------------------------- places from the old map, given spots on this one
# the service plaza (fuel and fast chargers): beside Woodward Ave south of downtown, on the side with room; the game picks the side
K.pad = {"x": 0.0, "y": -2050.0}
# the city park: one downtown block (north of Main St, between Cass Ave and Park Ave, under Jefferson Ave), its lawn inside the sidewalks
K.citypark = [XS(1) + 12.0, XS(2) - 12.0, NORTH[2] + 12.0, NORTH[1] - 12.0]
# the proving ground: on open farmland east of County Rd (the country loop's east side), its driveway in from that road
K.tc = {"x0": 3990.0, "y0": -1500.0}           # (east of County Rd 4, which the cloverleaf pushed out)
