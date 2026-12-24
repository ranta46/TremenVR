"""QA for the Plink LINE emoji set: LINE emoji spec (180x180 RGBA, transparent corners, >= 4 px margin, < 1 MB, 001-040 + tab 96x74),
speck check (stray soft pixels away from the shape), halo check (dark semi-transparent rim on the outer edge = halo on dark chat),
Plink body share (drip body height / emoji height, from build) for the Plink emoji 001-028.
Usage: python3 qa.py  -> table + FAILS count (exit 1 if any)"""
import os, sys, json, numpy as np
from PIL import Image
from scipy import ndimage
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "emoji")
fails = 0; rows = []
log = json.load(open(os.path.join(H, "source", "emoji_list.json")))["emoji"]
fs = sorted(f for f in os.listdir(D) if f[:3].isdigit())
if fs != [f"{i:03d}.png" for i in range(1, 41)]: print("FILE LIST", fs); fails += 1
for f in fs:
    p = os.path.join(D, f); im = Image.open(p); a = np.array(im.convert("RGBA")).astype(int); al = a[..., 3]
    ys, xs = np.where(al > 0); m = min(xs.min(), ys.min(), 179 - xs.max(), 179 - ys.max())
    semi = (al > 0) & (al < 230); edge = semi & ~ndimage.binary_dilation(al >= 230, iterations=2)
    dark_fringe = semi & (a[..., :3].sum(-1) < 300) & ~ndimage.binary_erosion(al > 0, iterations=1)
    kb = os.path.getsize(p) // 1024; e = log.get(f[:3], {"name": "?", "body_share": 0}); sh = e["body_share"]
    bad = [x for x, c in (("size", im.size != (180, 180) or im.mode != "RGBA"), ("margin", m < 4), ("kb", kb >= 1000),
                          ("specks", edge.sum() > 0), ("halo", dark_fringe.sum() > 3), ("small", int(f[:3]) <= 28 and sh < 0.45)) if c]
    fails += bool(bad); rows.append((f, e["name"], int(m), int(kb), sh, bad))
    print(f"{f} {e['name']:14s} margin {m:2d}px {kb:3d}KB body {sh:.3f} {'FAIL ' + ','.join(bad) if bad else 'ok'}")
t = Image.open(os.path.join(H, "tab.png"))
if t.size != (96, 74) or t.mode != "RGBA": print("TAB FAIL", t.size, t.mode); fails += 1
rs = [r[4] for r in rows if r[4] > 0]
print(f"emoji {len(fs)}  plink emoji {len(rs)}  mean Plink body share {np.mean(rs):.3f}  FAILS {fails}")
json.dump({"fails": fails, "plink_mean_body_share": round(float(np.mean(rs)), 3), "rows": rows}, open(os.path.join(H, "source", "qa.json"), "w"), indent=0)
sys.exit(1 if fails else 0)
