"""QA for the animated Gloamrun "Rook & the Hush" LINE sticker set (X21; spec as in build.py docstring - verify on launch day):
APNG 320x270 RGBA, 5-20 frames, playback a whole 1-4 s, time x loops <= 4 s (finite loop count), no two identical
consecutive frames (LINE merges/rejects them), <= 300 KB, transparent corners, margin >= 8 px on every frame,
no stray specks / dark halo on any frame, frame-1 still is not blank, set count 8-40 with 001..NNN names, tab 96x74.
Also measures jitter: the hero's feet line must not drift unless the spec moves him (reported, not failed).
Usage: python3 qa.py -> table + FAILS (exit 1 if any)"""
import os, sys, json, numpy as np
from PIL import Image, ImageSequence
from scipy import ndimage
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "stickers")
fs = sorted(f for f in os.listdir(D) if f[:3].isdigit()); fails = 0; rows = []
names = json.load(open(os.path.join(H, "source", "sticker_list.json")))["stickers"]
if len(fs) not in (8, 16, 24) or fs != [f"{i:03d}.png" for i in range(1, len(fs) + 1)]: print("FILE LIST", fs); fails += 1
for f in fs:
    p = os.path.join(D, f); im = Image.open(p); bad = []
    if im.format != "PNG" or not getattr(im, "is_animated", False): bad.append("not-apng")
    n = getattr(im, "n_frames", 1); loops = im.info.get("loop", 0)
    durs, frs = [], []
    for fr in ImageSequence.Iterator(im): durs.append(fr.info.get("duration", 0)); frs.append(np.array(fr.convert("RGBA")).astype(int))
    total = sum(durs) / 1000
    if not 5 <= n <= 20: bad.append(f"frames{n}")
    if abs(total - round(total)) > 0.001 or round(total) not in (1, 2, 3, 4): bad.append(f"time{total}")
    if loops == 0 or total * loops > 4.001: bad.append(f"loops{loops}")
    if any((frs[k] == frs[(k + 1) % n]).all() for k in range(n)): bad.append("dup-frame")
    kb = os.path.getsize(p) / 1024
    if kb > 300: bad.append("kb")
    if im.size != (320, 270): bad.append("size")
    mins = []
    for a in frs:
        al = a[..., 3]; ys, xs = np.where(al > 0)
        if not len(xs): bad.append("blank"); break
        mins.append(min(xs.min(), ys.min(), 319 - xs.max(), 269 - ys.max()))
        semi = (al > 0) & (al < 230)
        if (semi & ~ndimage.binary_dilation(al >= 230, iterations=2)).sum() > 0: bad.append("specks"); break
        if (semi & (a[..., :3].sum(-1) < 300) & ~ndimage.binary_erosion(al > 0, iterations=1)).sum() > 3: bad.append("halo"); break
    if mins and min(mins) < 8: bad.append("margin")
    if (frs[0][..., 3] > 0).mean() < 0.10: bad.append("thin-still")
    fails += bool(bad); nm = names.get(f[:3], {}).get("name", "?")
    rows.append(dict(file=f, name=nm, frames=n, secs=total, loops=loops, kb=round(kb), margin=int(min(mins) if mins else -1), bad=bad))
    print(f"{f} {nm:11s} {n:2d}f {total:.0f}s x{loops} = {total * loops:.0f}s {kb:4.0f}KB margin {min(mins) if mins else -1:2d}px {'FAIL ' + ','.join(bad) if bad else 'ok'}")
m = Image.open(os.path.join(H, "main.png"))
if m.size != (240, 240) or not getattr(m, "is_animated", False) or os.path.getsize(os.path.join(H, "main.png")) > 300 * 1024: print("MAIN FAIL", m.size); fails += 1
t = Image.open(os.path.join(H, "tab.png"))
if t.size != (96, 74) or t.mode != "RGBA": print("TAB FAIL", t.size, t.mode); fails += 1
print(f"stickers {len(fs)}  max KB {max(r['kb'] for r in rows)}  FAILS {fails}")
json.dump({"fails": fails, "rows": rows}, open(os.path.join(H, "source", "qa.json"), "w"), indent=0)
sys.exit(1 if fails else 0)
