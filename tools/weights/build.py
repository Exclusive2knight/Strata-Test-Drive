"""Vehicle weights: research + class estimates -> weights/vehicle_weights.csv, weights/mass/<key>.json and props/weights.json (spliced into the game).

    python3 tools/weights/build.py            (reads tools/weights/trims.json and tools/weights/research/*.json)

Every value is [value, tag, source, url, note]. Tags: "from manufacturer", "from third-party source", "estimated for this class", "typical".
Research files: a list of {"match": regex on the trim key or name, "fields": {field: [value, tag, source, url, note]}}; later entries win.
US units in every file a person reads (lb, in, gal); the game converts to SI once at load.
"""
import json, re, os, glob, csv, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
TRIMS = json.load(open(os.path.join(HERE, "trims.json")))
LB = 2.20462; GAL = 0.264172
FUEL_LB_GAL = {"gasoline": 6.1, "diesel": 7.1}   # typical densities (EIA / ASTM ranges: gasoline 6.0-6.3, diesel 7.0-7.2 lb/gal)
FIELDS = ["curb_weight_lb", "front_curb_lb", "rear_curb_lb", "gvwr_lb", "front_gawr_lb", "rear_gawr_lb", "payload_lb", "tow_lb", "gcwr_lb",
          "tongue_lb", "tank_gal", "battery_lb", "cg_height_in", "fuel_type"]

def klass(t):
    g = (t["group"] + " " + t["name"]).lower()
    if re.search(r"express|savana|transit|promaster", g): return "van"
    if re.search(r"chassis cab|4500|5500|work trucks", g): return "chassis"
    if re.search(r"super duty|silverado hd|2500|3500|sierra 2500|sierra 3500", g): return "hd_pickup"
    if re.search(r"f-150|silverado|sierra 1500|ram 1500|tundra|cybertruck|r1t|hummer ev pickup|sierra ev|silverado ev", g): return "pickup"
    if re.search(r"tacoma|ranger|colorado|canyon|frontier|gladiator|ridgeline|maverick|santa cruz", g): return "mid_pickup"
    if re.search(r"sienna|odyssey|pacifica|carnival|id\. buzz", g): return "minivan"
    if re.search(r"corvette|911|cayman|boxster|roadster|prelude|mustang|charger|type r", g): return "sports"
    if re.search(r"camry|civic|accord|corolla|altima|sentra|sonata|k4|k5|optima|malibu|fusion|jetta|impreza|mazda3|integra|model 3|model s|panamera|taycan|lucid air|g70|g80|g90|5 series|7 series|celestiq|town car|prius|sx4|a6|v60|golf|soul|leaf|bolt|venue|kicks|trax|hornet|niro|ex30|velora|solace", g): return "car"
    if re.search(r"tahoe|suburban|yukon|escalade|expedition|navigator|sequoia|armada|qx80|grand wagoneer|land cruiser|lexus lx|lx 600|lx 700|g-class|gls|x7|range rover\b|hummer", g): return "full_suv"
    return "suv"
TYP = {   # class: payload, tow, cg height (in), body share of curb for the breakdown; values are "typical" for the class (US spec sheets)
    "car": dict(payload=950, tow=1000, cg=21.0, gvwr_k=None), "sports": dict(payload=700, tow=0, cg=18.5), "suv": dict(payload=1200, tow=3500, cg=25.0),
    "full_suv": dict(payload=1700, tow=8000, cg=28.0), "minivan": dict(payload=1300, tow=3500, cg=25.0), "van": dict(payload=3500, tow=6000, cg=30.0),
    "mid_pickup": dict(payload=1400, tow=6500, cg=28.0), "pickup": dict(payload=1700, tow=11000, cg=30.0), "hd_pickup": dict(payload=3300, tow=18000, cg=32.0),
    "chassis": dict(payload=7500, tow=20000, cg=34.0)}
FRONT = {"car": 0.61, "sports": 0.45, "suv": 0.57, "full_suv": 0.53, "minivan": 0.57, "van": 0.55, "mid_pickup": 0.58, "pickup": 0.58, "hd_pickup": 0.63, "chassis": 0.68}

def tagged(v, tag, src="", url="", note=""): return [v, tag, src, url, note]

def defaults(t):
    k = klass(t); ty = TYP[k]; ev = not t["ice"] and not t["hybrid"]
    curb = round(t["mass_kg"] * LB / 10) * 10
    fr = t.get("fwd") or FRONT[k]
    if k == "sports" and re.search(r"911|cayman|boxster", t["name"].lower()): fr = 0.39 if "911" in t["name"] else 0.44
    if ev and k in ("car", "suv", "full_suv"): fr = min(fr, 0.52)
    payload = ty["payload"]; gvwr = curb + payload; tow = ty["tow"] if not (ev and k == "car") else 0
    out = {
        "curb_weight_lb": tagged(curb, "estimated for this class", "game data (model-level mass)", "", "not yet researched for this trim"),
        "front_curb_lb": tagged(round(curb * fr), "estimated for this class", "", "", f"front share {fr:.0%} for this class / layout"),
        "rear_curb_lb": tagged(curb - round(curb * fr), "estimated for this class", "", "", ""),
        "gvwr_lb": tagged(gvwr, "estimated for this class", "", "", f"curb + {payload} lb typical {k} payload"),
        "front_gawr_lb": tagged(round(gvwr * max(fr, 0.5) * 1.08 / 10) * 10, "estimated for this class", "", "", "front share of GVWR + 8% margin (typical)"),
        "rear_gawr_lb": tagged(round(gvwr * max(1 - fr + 0.08, 0.5) * 1.08 / 10) * 10, "estimated for this class", "", "", "rear share of GVWR + 8% margin, load sits rearward (typical)"),
        "payload_lb": tagged(payload, "typical", "", "", f"typical {k} payload"),
        "tow_lb": tagged(tow, "typical", "", "", f"typical {k} tow rating"),
        "gcwr_lb": tagged(gvwr + tow if tow else 0, "estimated for this class", "", "", "GVWR + tow rating (typical relation)"),
        "tongue_lb": tagged(round(tow * 0.10 / 10) * 10, "typical", "", "", "10% of the tow rating (typical tongue limit)"),
        "tank_gal": tagged(round(t["tank"] * GAL, 1) if t.get("tank") and not ev else 0, "estimated for this class", "game data", "", "") ,
        "battery_lb": tagged(round((t.get("kWh") or 0) * 13) if ev or t["phev"] else (95 if t["hybrid"] else 0), "typical", "", "", "about 13 lb per kWh for a pack (pack-level energy density ~170 Wh/kg); hybrid packs ~70-110 lb"),
        "cg_height_in": tagged(round(ty["cg"] - (1.5 if ev else 0), 1), "typical", "", "", f"typical {k}" + (", EV pack lowers it ~1.5 in" if ev else "")),
        "fuel_type": tagged("electric" if ev else ("diesel" if re.search(r"diesel|duramax|power stroke|cummins|ecodiesel|6\.7|6\.6l", t["name"].lower()) else "gasoline"), "typical", "", "", ""),
    }
    return k, out

MODEL = {}
PARTS = ["body_and_frame_lb", "engine_lb", "transmission_or_motors_lb", "battery_lb", "fuel_and_fluids_lb", "interior_lb", "wheels_and_tires_lb", "brakes_lb", "suspension_and_steering_lb"]
def model_meta(t):
    k = t.get("mesh") or t["model"]
    if k not in MODEL:
        try: d = json.load(open(os.path.join(ROOT, "models", k + ".json"))); MODEL[k] = dict(d["meta"], wheelR=d.get("wheelR", 0.36))
        except Exception: MODEL[k] = {"length": 4.8, "width": 1.9, "height": 1.6, "wb": 2.8, "track": 1.6, "wheelR": 0.36}
    return MODEL[k]
HS = {"car": 1.0, "sports": 0.9, "suv": 1.18, "full_suv": 1.3, "minivan": 1.15, "van": 1.35, "mid_pickup": 1.3, "pickup": 1.42, "hd_pickup": 1.55, "chassis": 1.6}
WHEEL_LB = {"car": 48, "sports": 52, "suv": 58, "full_suv": 72, "minivan": 56, "van": 70, "mid_pickup": 68, "pickup": 78, "hd_pickup": 98, "chassis": 105}   # one wheel and tire (typical: OEM alloy + tire)
BRAKE_LB = {"car": 19, "sports": 24, "suv": 23, "full_suv": 30, "minivan": 22, "van": 30, "mid_pickup": 26, "pickup": 30, "hd_pickup": 42, "chassis": 46}   # rotor + caliper + pads per corner (typical)

def breakdown(t, k, F):
    """Mass breakdown (lb), CG height (in) and inertias (lb*ft^2) from typical component masses and heights for the class; every item 'typical'.
    The body and frame take what's left of the researched curb weight, so the parts always sum to it."""
    c = F["curb_weight_lb"][0]; ev = not t["ice"] and not t["hybrid"]; truck = k in ("pickup", "mid_pickup", "hd_pickup", "chassis", "van")
    M = model_meta(t); s = HS[k]; wr = M["wheelR"] * 39.37
    fuel = F["tank_gal"][0] * FUEL_LB_GAL.get(F["fuel_type"][0], 0); fluids = 0 if ev else (55 if truck else 32)
    eng = 0 if ev else {"car": 290, "sports": 430, "suv": 340, "full_suv": 520, "minivan": 360, "van": 520, "mid_pickup": 420, "pickup": 520, "hd_pickup": 900 if F["fuel_type"][0] == "diesel" else 640, "chassis": 1000}[k]
    if not ev and t["kW"] and t["kW"] > 300 and k not in ("hd_pickup", "chassis"): eng += 80
    motors = (2 if t.get("awd") else 1) * (170 if t["kW"] and t["kW"] > 250 else 120) if ev else (110 if t["hybrid"] else 0)
    trans = 0 if ev else (165 if truck or k == "full_suv" else 120) + (90 if t.get("awd") and not ev else 0)
    bat = min(F["battery_lb"][0], c * 0.3) + 35   # + the 12 V battery
    wheels = 4 * WHEEL_LB[k] * (1.5 if "dually" in t["name"].lower() else 1); brakes = 4 * BRAKE_LB[k]
    susp = round(c * (0.075 if truck else 0.07)); interior = round(c * (0.10 if truck else 0.125))
    parts = {"engine_lb": eng, "transmission_or_motors_lb": trans + motors, "battery_lb": bat, "fuel_and_fluids_lb": round(fuel + fluids), "interior_lb": interior,
             "wheels_and_tires_lb": round(wheels), "brakes_lb": brakes, "suspension_and_steering_lb": susp}
    body = c - sum(parts.values()); parts = {"body_and_frame_lb": body, **parts}
    H = {"body_and_frame_lb": 23.5 * s, "engine_lb": 20 * s, "transmission_or_motors_lb": (12 if ev else 17) * s, "battery_lb": (10.5 * s if ev else 16 * s if t["hybrid"] or t["phev"] else 24 * s),
         "fuel_and_fluids_lb": 14 * s, "interior_lb": 25 * s, "wheels_and_tires_lb": wr, "brakes_lb": wr, "suspension_and_steering_lb": wr * 1.12}
    cg = sum(parts[p] * H[p] for p in parts) / c
    L, W, Hh = M["length"] * 3.281, M["width"] * 3.281 * 0.93, M["height"] * 3.281   # ft (width without mirrors)
    yaw = c * (L * L + W * W) / 12; pitch = c * (L * L + (Hh * 0.75) ** 2) / 12 * 0.92; roll = c * (W * W + (Hh * 0.75) ** 2) / 12
    solid_rear = truck and k != "van" or "wrangler" in t["name"].lower() or "4runner" in t["name"].lower()
    corner = lambda a: WHEEL_LB[k] + BRAKE_LB[k] + susp * (0.18 if a == 0 else (0.0 if solid_rear else 0.16)) * 0.5 + (0 if a == 0 or not solid_rear else (210 if k in ("hd_pickup", "chassis") else 140) / 2)
    uf, ur = round(corner(0)), round(corner(1))
    return parts, round(cg, 1), {"unsprung_front_corner_lb": uf, "unsprung_rear_corner_lb": ur, "sprung_lb": c - 2 * uf - 2 * ur,
                                 "inertia_yaw_lb_ft2": round(yaw), "inertia_pitch_lb_ft2": round(pitch), "inertia_roll_lb_ft2": round(roll),
                                 "length_in": round(M["length"] * 39.37, 1), "track_in": round(M["track"] * 39.37, 1), "wheelbase_in": round(M["wb"] * 39.37, 1)}

LI_CLASS = {"car": 94, "sports": 95, "suv": 104, "full_suv": 116, "minivan": 104, "van": 120, "mid_pickup": 112, "pickup": 116, "hd_pickup": 126, "chassis": 121}
LI_KG = [(75, 387), (80, 450), (85, 515), (90, 600), (91, 615), (93, 650), (94, 670), (95, 690), (96, 710), (100, 800), (101, 825), (103, 875), (104, 900), (105, 925), (107, 975), (109, 1030),
         (110, 1060), (112, 1120), (113, 1150), (115, 1215), (116, 1250), (118, 1320), (120, 1400), (121, 1450), (123, 1550), (125, 1650), (126, 1700), (128, 1800), (130, 1900)]
def li_lb(li):
    for (a, ka), (b, kb) in zip(LI_KG, LI_KG[1:]):
        if a <= li <= b: return (ka * (kb / ka) ** ((li - a) / (b - a))) / 0.45359237
    return LI_KG[-1][1] / 0.45359237 if li > 130 else LI_KG[0][1] / 0.45359237

def research():
    R = []
    for f in sorted(glob.glob(os.path.join(HERE, "research", "*.json"))): R += json.load(open(f))
    return R

def main():
    global BRK
    BRK = {}
    R = research(); rows = []; prof = {}; review = {"not found": [], "conflicts": [], "estimates": []}
    os.makedirs(os.path.join(ROOT, "weights", "mass"), exist_ok=True)
    for t in TRIMS:
        k, F = defaults(t)
        for r in R:
            if re.search(r["match"], t["key"]) or re.search(r["match"], t["name"]):
                for f, v in r["fields"].items():
                    if f == "conflict": review["conflicts"].append([t["key"], v]); continue
                    F[f] = v
        # keep the axle split consistent with a researched curb weight that came without one
        c = F["curb_weight_lb"][0]
        if F["front_curb_lb"][1] != "from manufacturer" and F["front_curb_lb"][1] != "from third-party source":
            fr = F["front_curb_lb"][0] / max(1, F["front_curb_lb"][0] + F["rear_curb_lb"][0])
            F["front_curb_lb"][0] = round(c * fr); F["rear_curb_lb"][0] = c - F["front_curb_lb"][0]
        if F["gvwr_lb"][1] in ("estimated for this class",) and F["payload_lb"][1] not in ("estimated for this class", "typical"):
            F["gvwr_lb"] = tagged(c + F["payload_lb"][0], "estimated for this class", "", "", "curb + researched payload")
        if F["payload_lb"][1] in ("typical", "estimated for this class") and F["gvwr_lb"][1] in ("from manufacturer", "from third-party source"):
            F["payload_lb"] = tagged(F["gvwr_lb"][0] - c, "estimated for this class", "", "", "GVWR - curb")
        if "battery_kwh" in F and F["battery_lb"][1] == "typical":
            F["battery_lb"] = tagged(round(F["battery_kwh"][0] * 13), "estimated for this class", F["battery_kwh"][2], F["battery_kwh"][3], f"{F['battery_kwh'][0]} kWh pack x ~13 lb/kWh (pack-level ~170 Wh/kg, typical)")
        # tire load rating: the load index from the researched tire size when there is one, else the class's typical OE index (Tire & Rim Association table)
        tz = F.get("tire"); m = re.search(r"(\d{2,3})(?:/(\d{2,3}))?\s*[A-Z]{1,2}\s*$", str(tz[0])) if tz else None
        if m: F["tire_load_index"] = tagged(int(m.group(1)), tz[1], tz[2], tz[3], f"from the tire size {tz[0]}")
        else: F["tire_load_index"] = tagged(LI_CLASS[k], "typical", "", "", "typical original-equipment load index for the class")
        li = F["tire_load_index"][0]; lt = k in ("van", "hd_pickup", "chassis")
        F["tire_max_load_lb"] = tagged(round(li_lb(li)), "from third-party source" if m else "typical", "Tire & Rim Association load index table", "", f"load index {li}" + (" (dual rear wheels carry twice this per corner)" if k == "chassis" else ""))
        F["tire_ref_psi"] = tagged(80 if lt else 35, "typical", "", "", "the pressure the max load is rated at: LT load range E 80 psi" if lt else "the pressure the max load is rated at: standard-load P-metric 35 psi")
        parts, cgb, geo = breakdown(t, k, F)
        if F["cg_height_in"][1] == "typical":
            F["cg_height_in"] = tagged(cgb, "estimated for this class", "", "", "computed from the mass breakdown (typical component heights for the class, wheel radius from the 3D model)")
        for f, v in F.items():
            if v[1] == "estimated for this class": review["estimates"].append([t["key"], f, v[0], v[4]])
            if "not found" in (v[4] or ""): review["not found"].append([t["key"], f, v[4]])
        srcs = sorted({v[2] for v in F.values() if v[2]}); urls = sorted({v[3] for v in F.values() if v[3]})
        conf = "high" if F["curb_weight_lb"][1] == "from manufacturer" else "medium" if F["curb_weight_lb"][1] == "from third-party source" else "low"
        rows.append([t["key"], t["name"]] + [F[f][0] for f in FIELDS[:12]] + ["; ".join(srcs), " ".join(urls), conf, F["curb_weight_lb"][4]])
        J = {"id": t["key"], "trim": t["name"], "class": k, **{f: {"value": v[0], "tag": v[1], "source": v[2], "url": v[3], "note": v[4]} for f, v in F.items()},
             "breakdown": {p: {"value": v, "tag": "typical", "note": "body and frame = curb weight minus every other part" if p == "body_and_frame_lb" else "typical for the class and powertrain"} for p, v in parts.items()},
             **{g: {"value": v, "tag": "estimated for this class" if "inertia" in g or "unsprung" in g or "sprung" in g else "from third-party source", "note": "uniform box over the body's length/width/height" if "inertia" in g else "from the game's 3D model of this car" if g.endswith("_in") else "typical wheel, tire, brake and suspension share per corner"} for g, v in geo.items()}}
        BRK[t["key"]] = parts
        json.dump(J, open(os.path.join(ROOT, "weights", "mass", t["key"] + ".json"), "w"), indent=1)
        # the game's copy (US units; converted once at load): curb, front, gvwr, gawrF, gawrR, payload, tow, gcwr, tongue, tank, battery, cg, class, fuel, tag of curb
        prof[t["key"]] = [F[f][0] for f in FIELDS[:13]] + [k, F["fuel_type"][0], F["curb_weight_lb"][1][:4], [parts[p] for p in PARTS], geo["unsprung_front_corner_lb"], geo["unsprung_rear_corner_lb"], F["tire_max_load_lb"][0], F["tire_ref_psi"][0], 2 if k == "chassis" else 1, F["tire_load_index"][0]]
    with open(os.path.join(ROOT, "weights", "vehicle_weights.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["id", "trim"] + FIELDS[:12] + ["source", "source_url", "confidence", "notes"]); w.writerows(rows)
    json.dump(prof, open(os.path.join(ROOT, "props", "weights.json"), "w"), separators=(",", ":"))
    json.dump(BRK, open(os.path.join(HERE, "breakdown.json"), "w"))
    json.dump(review, open(os.path.join(ROOT, "weights", "review.json"), "w"), indent=0)
    review_md(review, rows)
    n = len(rows); rs = sum(1 for r in rows if r[-2] != "low")
    print(f"{n} trims, {rs} with a researched curb weight; {len(review['estimates'])} estimated values, {len(review['conflicts'])} conflicts, {len(review['not found'])} not found")

def review_md(R, rows):
    """weights/REVIEW.md: the conflicts, the not-found values and the estimates, for a person to read."""
    import collections
    tags = collections.Counter(r[-2] for r in rows)
    out = ["# Weights review lists", "", f"Generated by `python3 tools/weights/build.py` from the research files. {len(rows)} trims.", "",
           "Curb weight confidence: " + ", ".join(f"{k} {v}" for k, v in tags.most_common()) + " (high = from the maker's page, medium = a named third-party source, low = estimated from a sibling or the class)", "",
           "## Conflicts (sources disagree; the primary is first)", ""]
    out += [f"- `{k}`: {v}" for k, v in R["conflicts"]]
    out += ["", "## Not found (blank in every source checked; the value used is an estimate from the named sibling)", ""]
    by = collections.defaultdict(list)
    for k, f, n in R["not found"]: by[n].append(f"`{k}`.{f}")
    for n, l in sorted(by.items(), key=lambda x: -len(x[1])): out.append(f"- {n}: " + ", ".join(l[:40]) + (f" … and {len(l) - 40} more" if len(l) > 40 else ""))
    out += ["", "## Estimates (tag \"estimated for this class\"), counted by field", "",
            "Every estimated value with its reasoning is in `weights/review.json` (\"estimates\": trim, field, value, note) and in each trim's `weights/mass/<id>.json`.", "",
            "| field | estimated trims |", "|---|---|"]
    out += [f"| {f} | {n} |" for f, n in collections.Counter(f for k, f, v, n in R["estimates"]).most_common()]
    open(os.path.join(ROOT, "weights", "REVIEW.md"), "w").write("\n".join(out) + "\n")

if __name__ == "__main__": main()
