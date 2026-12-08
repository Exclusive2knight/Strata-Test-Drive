"""Make a road-kit root (manifest.json with every piece's connectors) from the pieces already packed in the repo
(props/kitmap_pieces.json + props/kitold_pieces.json), so kit_map.py can lay out maps without the full 473-piece kit folder.
Also writes the merged pieces file the game loads for the kit world.

    python3 tools/kitmaps/packed_kit.py <out kit root dir> <out merged pieces json>
"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); repo = os.path.dirname(os.path.dirname(here))
root, merged = sys.argv[1], sys.argv[2]
P = {}
for f in ("props/kitold_pieces.json", "props/kitmap_pieces.json"):
    d = json.load(open(os.path.join(repo, f)))
    for k, v in d.get("pieces", d).items():
        if "@" in k or k in P: continue           # bases only: the game cuts / bends / grades them itself (kitShape)
        P[k] = v
man = []
for k, v in sorted(P.items()):
    cs = v["c"] if isinstance(v["c"], list) else json.loads(v["c"])
    man.append({"name": k, "file": k, "connectors": [{"name": c[0], "pos": [c[1], c[2], c[3]], "heading": c[4], "profile": c[5], "flow": c[6] if len(c) > 6 else "both"} for c in cs]})
os.makedirs(root, exist_ok=True)
json.dump({"pieces": man}, open(os.path.join(root, "manifest.json"), "w"))
base = json.load(open(os.path.join(repo, "props/kitmap_pieces.json")))
json.dump({"cycle": base.get("cycle"), "pieces": P}, open(merged, "w"), separators=(",", ":"))
print(len(man), "pieces")
for m in man:
    if m["name"].startswith("x_"): print(" ", m["name"], [(c["name"], round(c["pos"][0], 2), round(c["pos"][2], 2)) for c in m["connectors"] if c["profile"] != "PROP"])
