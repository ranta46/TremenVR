"""QA for the Ranta LINE emoji set: LINE emoji spec (180x180 RGBA, transparent corners, >= 4 px margin, < 1 MB, 001-040 + tab 96x74),
halo check (no semi-transparent coloured fringe outside the white border), Ranta height share (glass colour) for Ranta emoji.
Usage: python3 qa.py  -> table + FAILS count (exit 1 if any)"""
import os, sys, json, numpy as np
from PIL import Image
from scipy import ndimage
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "emoji")
def ranta_share(a):
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    glass = (al > 200) & (r > 230) & (g > 150) & (g < 215) & (b > 80) & (b < 150)
    lab, n = ndimage.label(ndimage.binary_closing(glass, iterations=2))
    if not n: return 0.0
    k = np.argmax(ndimage.sum(glass, lab, range(1, n + 1))) + 1; ys = np.where(lab == k)[0]
    return (ys.max() - ys.min()) / a.shape[0]
fails = 0; rows = []
names = json.load(open(os.path.join(H, "source", "emoji_list.json")))["emoji"]
fs = sorted(f for f in os.listdir(D) if f[:3].isdigit())
if fs != [f"{i:03d}.png" for i in range(1, 41)]: print("FILE LIST", fs); fails += 1
for f in fs:
    p = os.path.join(D, f); im = Image.open(p); a = np.array(im.convert("RGBA")).astype(int); al = a[..., 3]
    ys, xs = np.where(al > 0); m = min(xs.min(), ys.min(), 179 - xs.max(), 179 - ys.max())
    semi = (al > 0) & (al < 230); edge = semi & ~ndimage.binary_dilation(al >= 230, iterations=2)   # stray soft pixels away from the shape
    dark_fringe = semi & (a[..., :3].sum(-1) < 300) & ~ndimage.binary_erosion(al > 0, iterations=1)  # dark rim on the outer edge = halo on dark chat
    kb = os.path.getsize(p) // 1024; sh = ranta_share(a) if int(f[:3]) <= 28 else 0.0   # 001-028 show Ranta
    bad = [x for x, c in (("size", im.size != (180, 180) or im.mode != "RGBA"), ("margin", m < 4), ("kb", kb >= 1000),
                          ("specks", edge.sum() > 0), ("halo", dark_fringe.sum() > 3)) if c]
    fails += bool(bad); rows.append((f, names.get(f[:3], "?"), int(m), int(kb), round(float(sh), 2), bad))
    print(f"{f} {names.get(f[:3], '?'):14s} margin {m:2d}px {kb:3d}KB ranta {sh:.2f} {'FAIL ' + ','.join(bad) if bad else 'ok'}")
t = Image.open(os.path.join(H, "tab.png")); 
if t.size != (96, 74) or t.mode != "RGBA": print("TAB FAIL", t.size, t.mode); fails += 1
rs = [r[4] for r in rows if r[4] > 0]
print(f"emoji {len(fs)}  ranta emoji {len(rs)}  mean Ranta glass height {np.mean(rs):.3f}  FAILS {fails}")
json.dump({"fails": fails, "ranta_mean_share": round(float(np.mean(rs)), 3), "rows": rows}, open(os.path.join(H, "source", "qa.json"), "w"), indent=0)
sys.exit(1 if fails else 0)
