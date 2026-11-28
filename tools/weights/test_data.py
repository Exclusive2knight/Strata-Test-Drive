"""Weight data tests (spec tests 1-4): python3 tools/weights/test_data.py  -> PASS / FAIL lines with the numbers."""
import csv, json, os, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
TAGS = {"from manufacturer", "from third-party source", "estimated for this class", "typical"}
T = json.load(open(os.path.join(HERE, "trims.json"))); rows = list(csv.DictReader(open(os.path.join(ROOT, "weights", "vehicle_weights.csv"))))
out = []; P = lambda ok, s: out.append(("PASS " if ok else "FAIL ") + s)

# 1: a row per trim, no empty required field, every value tagged, units lint
REQ = ["curb_weight_lb", "front_curb_lb", "rear_curb_lb", "gvwr_lb", "front_gawr_lb", "rear_gawr_lb", "payload_lb", "tow_lb", "gcwr_lb", "tongue_lb", "tank_gal", "battery_lb"]
ids = {r["id"] for r in rows}; miss = [t["key"] for t in T if t["key"] not in ids]
empty = [(r["id"], f) for r in rows for f in REQ if r[f] in ("", None)]
untag = []; lint = []
for f in glob.glob(os.path.join(ROOT, "weights", "mass", "*.json")):
    J = json.load(open(f))
    for k, v in J.items():
        if isinstance(v, dict) and "value" in v:
            if v.get("tag") not in TAGS: untag.append((J["id"], k))
            if not re.search(r"_(lb|in|gal|ft|lb_ft2|kwh|psi)$|^fuel_type$|^tire$|^battery_kwh$|^tire_load_index$", k): lint.append((J["id"], k))
            if v.get("tag") == "from manufacturer" and not v.get("url"): untag.append((J["id"], k, "maker tag without the maker's page"))
        if k == "breakdown":
            for p, q in v.items():
                if q.get("tag") not in TAGS: untag.append((J["id"], p))
                if not p.endswith("_lb"): lint.append((J["id"], p))
P(not miss and not empty and not untag and not lint, f"T1 {len(rows)} rows for {len(T)} trims; missing {len(miss)}, empty required fields {len(empty)}, untagged values {len(untag)}, unit-lint problems {len(lint)} {(miss + empty + untag + lint)[:5]}")

# 2: the verified reference values (within 1%)
R = {r["id"]: r for r in rows}
ref = [("honda_civic_type_r_tr", "curb_weight_lb", 3188), ("honda_civic_type_r_tr", "front_curb_lb", 3188 * 0.62), ("toy_rav4_26_lim", "curb_weight_lb", 3920),
       ("toy_rav4_26_phse", "curb_weight_lb", 4435), ("toy_rav4_26_phxse", "curb_weight_lb", 4540), ("toy_rav4_26_phgr", "curb_weight_lb", 4430),
       ("camry_le", "curb_weight_lb", 3450), ("camry25", "curb_weight_lb", 3682), ("chv_silverado_1500_lt", "curb_weight_lb", 4594),
       ("chv_silverado_1500_lt", "front_curb_lb", 2682), ("chv_silverado_1500_lt", "rear_curb_lb", 1912), ("chv_silverado_1500_lt", "gvwr_lb", 6800), ("chv_silverado_1500_lt", "gcwr_lb", 14500)]
bad = []
for k, f, v in ref:
    got = float(R[k][f]); e = abs(got - v) / v
    if e > 0.01: bad.append(f"{k}.{f} {got:.0f} vs {v:.0f}")
P(not bad, f"T2 {len(ref)} reference values within 1% " + ("; ".join(bad) if bad else "(Civic Type R 3,188 lb 62/38; RAV4 Limited hybrid 3,920; RAV4 PHEV 4,430-4,540; Camry hybrid 3,450-3,682; Silverado LT 4,594 lb 2,682/1,912, GVWR 6,800, GCWR 14,500)")
      + ". Not in the game's list (no row to check): F-150 Regular Cab 5.0 (4,344 lb) and SuperCab 2.7 (4,895 lb); the Cascadia's 80,000 lb is the heavy-truck test (9)")

# 3: axles sum to curb within 0.5%, curb <= GVWR
ax = [r["id"] for r in rows if abs(float(r["front_curb_lb"]) + float(r["rear_curb_lb"]) - float(r["curb_weight_lb"])) > 0.005 * float(r["curb_weight_lb"])]
ov = [r["id"] for r in rows if float(r["curb_weight_lb"]) > float(r["gvwr_lb"])]
P(not ax and not ov, f"T3 axle sums off by >0.5%: {len(ax)} {ax[:5]}; curb over GVWR: {len(ov)} {ov[:5]}")

# 4: breakdown sums to curb within 1%; CG height per class
RANGE = {"car": (18, 23), "sports": (16, 21), "suv": (21, 28), "full_suv": (24, 30), "minivan": (22, 28), "van": (25, 32), "mid_pickup": (25, 32), "pickup": (25, 34), "hd_pickup": (28, 36), "chassis": (30, 38)}
bsum = []; cls = {}; outl = []
for f in glob.glob(os.path.join(ROOT, "weights", "mass", "*.json")):
    J = json.load(open(f)); c = J["curb_weight_lb"]["value"]; s = sum(v["value"] for v in J["breakdown"].values())
    if abs(s - c) > 0.01 * c or J["breakdown"]["body_and_frame_lb"]["value"] < 0.2 * c: bsum.append((J["id"], s, c))
    h = J["cg_height_in"]["value"]; cls.setdefault(J["class"], []).append(h); lo, hi = RANGE[J["class"]]
    if not lo <= h <= hi: outl.append((J["id"], J["class"], h))
tbl = "  ".join(f"{k} {min(v):.1f}-{max(v):.1f} (median {sorted(v)[len(v) // 2]:.1f}, n={len(v)})" for k, v in sorted(cls.items()))
P(not bsum and not outl, f"T4 breakdown off by >1% or body <20%: {len(bsum)} {bsum[:4]}; CG height by class (in): {tbl}; outliers {len(outl)} {outl[:8]}")
print("\n".join(out))
