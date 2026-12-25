"""QA for Ranta LINE message stickers (X32). python3 qa.py -> table + qa.json; exit 1 on any FAIL.
Checks (LINE message-sticker spec 2026-12-25): 370x320 (even), RGBA PNG, <= 1 MB, ~10 px margin (>= 8), 24 stickers,
main 240x240, tab 96x74; text box inside the image, >= 150x90 px, and CLEAN (only card colour inside: no line/prop/Ranta
under the buyer's words); halo = soft-edge pixels must be light (white die-cut), never dark fringe; Ranta body share."""
import os, sys, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILLS = {"card": None}
def load(p): return np.array(Image.open(p).convert("RGBA")).astype(int)
def margin(a):
    ys, xs = np.where(a[..., 3] > 0); h, w = a.shape[:2]
    return int(min(xs.min(), ys.min(), w - 1 - xs.max(), h - 1 - ys.max()))
def halo(a):
    soft = (a[..., 3] > 10) & (a[..., 3] < 200)
    dark = soft & (a[..., :3].sum(-1) < 300)
    return int(dark.sum())
def glass_share(a):
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    glass = (al > 200) & (r > 230) & (g > 150) & (g < 215) & (b > 80) & (b < 150)
    ys = np.where(glass.any(1))[0]
    return 0 if not len(ys) else (ys.max() - ys.min()) / a.shape[0]
if __name__ == "__main__":
    import build as B
    areas = json.load(open(os.path.join(HERE, "text_areas.json")))["stickers"]
    rows, fails = [], []
    fs = sorted(f for f in os.listdir(os.path.join(HERE, "stickers")) if f[:2].isdigit())
    if len(fs) not in (8, 16, 24): fails.append(f"count {len(fs)}")
    for f in fs:
        p = os.path.join(HERE, "stickers", f); im = Image.open(p); a = load(p); k = f[:2]
        sp = B.SPECS[int(k) - 1]; fill = np.array(B.FILLS[sp["fill"]])
        x0, y0, x1, y1 = areas[k]["box_px"]
        box = a[y0:y1, x0:x1]
        dirty = int(((np.abs(box[..., :3] - fill).sum(-1) > 24) | (box[..., 3] < 250)).sum())
        r = dict(id=k, name=sp["name"], size=im.size, mode=im.mode, kb=os.path.getsize(p) // 1024, margin=margin(a),
                 box=[x1 - x0, y1 - y0], box_dirty_px=dirty, dark_halo_px=halo(a), ranta_share=round(glass_share(a), 3))
        bad = []
        if im.size != (370, 320): bad.append("size")
        if im.mode != "RGBA": bad.append("mode")
        if r["kb"] >= 1000: bad.append("kb")
        if r["margin"] < 8: bad.append("margin")
        if not (0 <= x0 < x1 <= 370 and 0 <= y0 < y1 <= 320): bad.append("box outside")
        if x1 - x0 < 150 or y1 - y0 < 90: bad.append("box small")
        if dirty: bad.append("box dirty")
        if r["dark_halo_px"] > 40: bad.append("halo")
        r["fail"] = bad; rows.append(r)
        if bad: fails.append(f"{k} {bad}")
        print(f"{k} {sp['name']:16s} {r['kb']:3d}KB margin {r['margin']:2d} box {r['box'][0]}x{r['box'][1]} dirty {dirty} halo {r['dark_halo_px']} ranta {r['ranta_share']:.2f} {'FAIL ' + str(bad) if bad else 'ok'}")
    for n, sz in (("main.png", (240, 240)), ("tab.png", (96, 74))):
        im = Image.open(os.path.join(HERE, n))
        if im.size != sz or im.mode != "RGBA": fails.append(n)
        print(n, im.size, im.mode, margin(load(os.path.join(HERE, n))), "px margin")
    sh = [r["ranta_share"] for r in rows]
    summary = dict(stickers=len(rows), fails=fails, ranta_share_mean=round(float(np.mean(sh)), 3), ranta_share_min=min(sh),
                   box_min=[min(r["box"][0] for r in rows), min(r["box"][1] for r in rows)])
    json.dump(dict(summary=summary, rows=rows), open(os.path.join(HERE, "qa.json"), "w"), indent=1)
    print("FAILS", len(fails), fails, "| ranta share mean", summary["ranta_share_mean"], "min", summary["ranta_share_min"], "| smallest box", summary["box_min"])
    sys.exit(1 if fails else 0)
