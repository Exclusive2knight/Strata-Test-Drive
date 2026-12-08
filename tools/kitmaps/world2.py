# Mission Strata revamp, new world region 1: the big city (a river through downtown, kit bridges) inside the freeway ring.
# Built only from road-kit pieces snapped at their connectors; see docs/REVAMP_PLAN.md (road rules).
import math

def dist(a, b): return math.hypot(a["x"] - b["x"], a["y"] - b["y"])

def fill(a, b, base, z_ok=True):
    """straights of `base` (a *_st96 piece) from connector a up to connector b (facing each other on one line)"""
    d = dist(a, b); cur = a
    while d > 96.0005:
        cur = K.add(base, cur)["out"]; d -= 96
    if d > 0.05:
        cur = K.add(f"{base}@{d:.4f}", cur)["out"]
    return cur

def run(a, base, L):
    """L metres of straights from connector a; returns the open end"""
    cur = a
    while L > 96.0005:
        cur = K.add(base, cur)["out"]; L -= 96
    if L > 0.05: cur = K.add(f"{base}@{L:.4f}", cur)["out"]
    return cur

# ---------------------------------------------------------------- the big city: downtown split by the river (revamp, new world region 1)
# Columns every 180 m (x -720..720). North half rows: 540 (top) .. 0 (Main St, four-lane), -180 (north bank). South half rows: -800 (south bank)
# .. -1340. The river runs east-west at y = -490 between two lakes; the middle avenue (four-lane) and the avenues at x = +-540 cross it on
# the kit's concrete overpass (approach ramps up 7 m, a 60 m span, ramps down). Every street ends at a junction: no dead ends.
P = 180.0; CM = 4; COLS = range(-CM, CM + 1); NORTH = [540.0, 360.0, 180.0, 0.0, -180.0]; SOUTH = [-800.0, -980.0, -1160.0, -1340.0]; ROWS = NORTH + SOUTH
RIVER_Y = -490.0; BRIDGES = (-3, 0, 3)
OUT = {(CM, 0.0): {90}, (-CM, 0.0): {270}, (0, NORTH[0]): {0}, (0, SOUTH[-1]): {180}}      # legs that leave downtown for the freeway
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
        d = dirs(i, y); x = i * P
        if len(d) == 2: CORNERS.append((i, y, d)); continue
        if len(d) == 4:
            ns, ew = p_ns(i), p_ew(y)
            if ns == ew == "CITY4": X[i, y] = K.start("x_city4_4way", x, y, 0)
            elif ns == "CITY4": X[i, y] = K.start("x_city4_city2_4way", x, y, 0)
            elif ew == "CITY4": X[i, y] = K.start("x_city4_city2_4way", x, y, 90)
            else: X[i, y] = K.start("x_city2_4way", x, y, 0)
        else:
            miss = ({0, 90, 180, 270} - d).pop()                                  # x_city2_T has no west leg
            X[i, y] = K.start("x_city2_T", x, y, (miss - 270) % 360)

def facing(c, d):
    """the leg of node c whose heading is d (0 N, 90 E, 180 S, 270 W)"""
    for v in c.values():
        if abs(((v["h"] - d + 180) % 360) - 180) < 1: return v
    return None

def base_of(c): return {"CITY2": "city2_st96", "CITY4": "city4_st96", "CITY5": "city5_st96"}[c["prof"]]

for (i, y) in list(X):
    if (i + 1, y) in X: a = facing(X[i, y], 90); fill(a, facing(X[i + 1, y], 270), base_of(a))
    n = north_of(y)
    if n is not None and (i, n) in X: a = facing(X[i, y], 0); fill(a, facing(X[i, n], 180), base_of(a))
# corners: driven so the kit's curve (a right turn) fits: arrive from the neighbour in direction a, leave toward b = a + 270
for (i, y, d) in CORNERS:
    a, b = sorted(d)
    if (a + 270) % 360 != b: a, b = b, a
    step = {0: (0, "n"), 90: (1, None), 180: (0, "s"), 270: (-1, None)}
    def nb(dd):
        if dd in (90, 270): return (i + (1 if dd == 90 else -1), y)
        return (i, north_of(y) if dd == 0 else south_of(y))
    A, B = X[nb(a)], X[nb(b)]
    la = facing(A, (a + 180) % 360); lb = facing(B, (b + 180) % 360)
    c = run(la, "city2_st96", math.hypot(i * P - la["x"], y - la["y"]) - 18)
    c = K.add("city2_c90r18", c)["out"]
    fill(c, lb, "city2_st96")
# the bridges over the river: widen to four lanes (side avenues), add the turn lane (five lanes), ramp up 7 m, the 60 m span centred
# over the river, ramp down, and back again
for i in BRIDGES:
    n = facing(X[i, NORTH[-1]], 180); s = facing(X[i, SOUTH[0]], 0)
    pre = (["city2_to_city4_widen_48"] if n["prof"] == "CITY2" else []) + ["city4_to_city5_turnlane_48"]
    gap = (n["y"] - (RIVER_Y + 30)) - 48 * len(pre) - 144
    c = run(n, base_of(n), gap)
    for q in pre: c = K.add(q, c)["out"]
    c = K.add("approach_city5_rise7_144", c)["out"]; c = K.add("overpass_city5_concrete_60", c)["out"]
    c = K.add("approach_city5_rise7_144", c, via="out")["in"]
    c = K.add("city5_to_city4_48", c)["out"]
    if n["prof"] == "CITY2": c = K.add("city4_to_city2_narrow_48", c)["out"]
    fill(c, s, base_of(s))
K.city = [[-760, 760, -210, 580], [-760, 760, -1380, -770]]      # downtown blocks (the bank between them is park)
K.water = [{"k": "river", "name": "Harbor River", "w": 40, "bh": 7.0, "rp": 144, "pts": [[-860, RIVER_Y], [-500, RIVER_Y + 8], [0, RIVER_Y], [500, RIVER_Y - 8], [860, RIVER_Y]]},
           {"k": "lake", "name": "West Reservoir", "x": -960, "y": RIVER_Y, "rx": 170, "ry": 120},
           {"k": "lake", "name": "Harbor Basin", "x": 960, "y": RIVER_Y, "rx": 170, "ry": 120}]

# ---------------------------------------------------------------- the freeway ring (median line): sides 3200 m (east, west) and 1800 m (north, south), 400 m corners
RING = 1300.0
SIDES = [  # start point and heading of each side for the counter-clockwise carriageway, its length, and the cross street (main street) at its middle
    ((1300, -1600), 0, 3200), ((900, 2000), 270, 1800), ((-1300, 1600), 180, 3200), ((-900, -2000), 90, 1800)]

def carriageway(ccw):
    """one direction all the way round: straights, an exit and an entrance either side of each diamond, 3 x 30 deg corners"""
    sides = SIDES if ccw else [((p[0], p[1]), h, S) for (p, h, S) in SIDES]
    curve = "fwy3g_c30r400_L" if ccw else "fwy3g_c30r400_R"
    ramps = []
    if ccw:
        (x0, y0), h0, _ = SIDES[0]
        cur = K.start("fwy3g_st96@0.0001", x0, y0, h0)["out"] if False else None
    # build by walking: start piece placed at the first side's start
    order = SIDES if ccw else [SIDES[0], SIDES[3], SIDES[2], SIDES[1]]   # clockwise: east (southbound), south, west, north
    first = True
    for (p, h, S) in order:
        if ccw: start, head = p, h
        else:
            # the clockwise carriageway runs the same side the other way: from the side's far end
            hr = math.radians(h); start = (p[0] + S * math.sin(hr), p[1] + S * math.cos(hr)); head = (h + 180) % 360
        if first:
            cur = K.start("fwy3g_st96@48", start[0], start[1], head)["out"]; done = 48; first = False; first_in = (start, head)
        else: done = 0
        sc = S / 2
        cur = run(cur, "fwy3g_st96", sc - 755.8 - done)
        ex = K.add("fwy3g_exit_336", cur); cur = ex["out"]
        cur = run(cur, "fwy3g_st96", 839.6)
        en = K.add("fwy3g_entrance_432", cur); cur = en["out"]
        cur = run(cur, "fwy3g_st96", S - sc - 419.8 - 432)
        ramps.append((ex["ramp"], en["ramp"]))
        for k in range(3): cur = K.add(curve, cur)["out"]
    return ramps

RA = carriageway(True)
RB = carriageway(False)

def terminal(exit_ramp, entr_ramp):
    """the exit ramp climbs to a signalised ramp terminal on the overpass street; the entrance ramp drops back down from it"""
    c = K.add("ramp1_c30r150_R", exit_ramp)["out"]; c = K.add("ramp1_c30r150_L", c)["out"]
    c = K.add("ramp1_rise7_144", c)["out"]; c = K.add("ramp1_st96@48", c)["out"]
    T = K.add("x_city5_ramps_diamond_terminal", c, via="leg_S")
    c = K.add("ramp1_st96@48", T["leg_N"])["out"]; c = K.add("ramp1_fall7_144", c)["out"]
    c = K.add("ramp1_c30r150_L", c)["out"]; K.add("ramp1_c30r150_R", c)
    return T

def street_legs(T):
    return [T["leg_E"], T["leg_W"]]

# pair each side's two terminals (A's side k with B's matching side)
B_of = {0: 0, 1: 3, 2: 2, 3: 1}
for k in range(4):
    TA = terminal(*RA[k]); TB = terminal(*RB[B_of[k]])
    la, lb = street_legs(TA), street_legs(TB)
    ia, ib = min(((a, b) for a in la for b in lb), key=lambda q: dist(*q))      # the two legs that face each other across the freeway
    d = dist(ia, ib)                                                            # 79 m: 9.5 m of street, the 60 m overpass, 9.5 m
    c = K.add(f"city5_st96@{(d - 60) / 2:.4f}", ia)["out"]; c = K.add("overpass_city5_concrete_60", c)["out"]; K.add(f"city5_st96@{(d - 60) / 2:.4f}", c)
    oa = next(l for l in la if l is not ia); ob = next(l for l in lb if l is not ib)
    for o in (oa, ob):
        ap = K.add("approach_city5_rise7_144", o, via="out")["in"]
        # inner side: on to downtown's main street; outer side: out into the country
        if math.hypot(ap["x"], ap["y"]) < math.hypot(o["x"], o["y"]):
            d_in = {0: 90, 1: 0, 2: 270, 3: 180}[k]                               # the downtown leg facing this side
            node = {0: X[CM, 0.0], 1: X[0, NORTH[0]], 2: X[-CM, 0.0], 3: X[0, SOUTH[-1]]}[k]
            leg = facing(node, d_in)
            L = dist(ap, leg) - 48
            c = run(ap, "city5_st96", L)
            K.add("city4_to_city5_turnlane_48", c, via="out")
        else:
            c = run(ap, "city5_st96", 192)

def block(c, tee, prof):
    """a T at the end of street c (entered through its stem), then round a block clockwise back to the T's other leg"""
    L = K.add(tee, c, via="leg_E")
    q = run(L["leg_S"], "res2_st96", 160); q = K.add("res2_c90r18", q)["out"]
    q = run(q, "res2_st96", 260); q = K.add("res2_c90r18", q)["out"]
    q = run(q, "res2_st96", 2 * (160 + 22.75 + 18) - 36); q = K.add("res2_c90r18", q)["out"]
    q = run(q, "res2_st96", 260); q = K.add("res2_c90r18", q)["out"]
    fill(q, L["leg_N"], "res2_st96")

# ---------------------------------------------------------------- the outer ring road (two-lane) joining the four streets that leave the freeway,
# with a residential loop off it on each side: stem out from a T on the ring, a T at the loop, round the block clockwise and back
OX, OY = 2200.0, 2900.0
T = {}
# x_city2_T has legs N, E, S: the stem is E, turned to face inward
# the main streets cross the ring at four-ways (four-lane through, the two-lane ring across) and stop 190 m further out
for k, (x, y, inward) in enumerate([(OX, 0.05, 270), (-0.05, OY, 180), (-OX, -0.05, 90), (0.05, -OY, 0)]):
    T[k] = K.start("x_city4_city2_4way", x, y, (inward + 180) % 360)
stubs = {}
for c in K.conns:
    if not c["used"] and c["prof"] == "CITY5" and c["pi"] < len(K.place) - 4: stubs[c["pi"]] = c
for k in range(4):
    stem = facing(T[k], {0: 270, 1: 180, 2: 90, 3: 0}[k])
    st_ = min(stubs.values(), key=lambda c: dist(c, stem))
    c = K.add("city5_to_city4_48", st_)["out"]
    fill(c, stem, "city4_st96")
    # beyond the ring the main street narrows to two lanes and ends in a residential loop (no dead ends anywhere)
    c = K.add("city4_to_city2_narrow_48", facing(T[k], {0: 90, 1: 0, 2: 270, 3: 180}[k]))["out"]
    c = run(c, "city2_st96", 120)
    block(c, "x_city2_T", "city2")
# ring sides, driven clockwise from each T: along to 18 m short of the corner, the corner, on to the next T
CORN = [(OX, -OY), (-OX, -OY), (-OX, OY), (OX, OY)]          # after east T (heading south) comes the south-east corner, etc.
order = [0, 3, 2, 1]                                         # east, south, west, north going clockwise
heads = {0: 180, 3: 270, 2: 0, 1: 90}
for n, k in enumerate(order):
    a = facing(T[k], heads[k]); nk = order[(n + 1) % 4]
    corner = {0: (OX, -OY), 3: (-OX, -OY), 2: (-OX, OY), 1: (OX, OY)}[k]
    # a residential loop off the middle of each side: a T with its stem outward, a short street, a T, round the block and back
    side = math.hypot(corner[0] - a["x"], corner[1] - a["y"])
    c = run(a, "city2_st96", side / 2)
    R2 = K.add("x_city2_T", c, via="leg_N")
    c = run(R2["leg_S"], "city2_st96", side / 2 - 18 - 47.5)
    s0 = K.add("res2_st96@120", R2["leg_E"])["out"]
    block(s0, "x_res2_T", "res2")
    c = K.add("city2_c90r18", c)["out"]
    b = facing(T[nk], (heads[nk] + 180) % 360)
    fill(c, b, "city2_st96")
