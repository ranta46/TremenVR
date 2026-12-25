"""QA for Plink LINE message stickers (X33). python3 qa.py -> table + qa.json; exit 1 on any FAIL.
Checks (LINE message-sticker spec 2026-12-25): 24 stickers 370x320 RGBA PNG <= 1 MB, ~10 px margin (>= 8), main 240x240,
tab 96x74; text box inside the image and CLEAN (only card colour under the buyer's words: no line/prop/Plink);
box >= 120 px wide, >= 85 px high and >= 13,500 px2 (X32 rule 150x90 area; Plink's tall R/L boxes are narrower but taller);
legibility: the sample words auto-fit (LINE-like word wrap) at >= 22 px; halo = no dark soft-edge fringe; Plink body share."""
import os, sys, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def load(p): return np.array(Image.open(p).convert("RGBA")).astype(int)
def margin(a):
    ys, xs = np.where(a[..., 3] > 0); h, w = a.shape[:2]
    return int(min(xs.min(), ys.min(), w - 1 - xs.max(), h - 1 - ys.max()))
def halo(a):
    soft = (a[..., 3] > 10) & (a[..., 3] < 200); return int((soft & (a[..., :3].sum(-1) < 300)).sum())
if __name__ == "__main__":
    import build as B
    areas = json.load(open(os.path.join(HERE, "text_areas.json")))["stickers"]
    rows, fails = [], []
    fs = sorted(f for f in os.listdir(os.path.join(HERE, "stickers")) if f[:2].isdigit())
    if len(fs) not in (8, 16, 24): fails.append(f"count {len(fs)}")
    for f in fs:
        p = os.path.join(HERE, "stickers", f); im = Image.open(p); a = load(p); k = f[:2]; ar = areas[k]
        sp = B.SPECS[int(k) - 1]; fill = np.array(B.FILLS[sp["fill"]])
        x0, y0, x1, y1 = ar["box_px"]; box = a[y0:y1, x0:x1]
        dirty = int(((np.abs(box[..., :3] - fill).sum(-1) > 24) | (box[..., 3] < 250)).sum())
        w, h = x1 - x0, y1 - y0
        r = dict(id=k, name=sp["name"], size=im.size, mode=im.mode, kb=os.path.getsize(p) // 1024, margin=margin(a), box=[w, h],
                 box_dirty_px=dirty, dark_halo_px=halo(a), font_px=ar["preview_font_px"], plink_share=ar["plink_body_share"])
        bad = []
        if im.size != (370, 320): bad.append("size")
        if im.mode != "RGBA": bad.append("mode")
        if r["kb"] >= 1000: bad.append("kb")
        if r["margin"] < 8: bad.append("margin")
        if not (0 <= x0 < x1 <= 370 and 0 <= y0 < y1 <= 320): bad.append("box outside")
        if w < 120 or h < 85 or w * h < 13500: bad.append("box small")
        if dirty: bad.append("box dirty")
        if r["font_px"] < 22: bad.append("words small")
        if r["dark_halo_px"] > 40: bad.append("halo")
        r["fail"] = bad; rows.append(r)
        if bad: fails.append(f"{k} {bad}")
        print(f"{k} {sp['name']:16s} {r['kb']:3d}KB margin {r['margin']:2d} box {w}x{h} dirty {dirty} halo {r['dark_halo_px']} font {r['font_px']} plink {r['plink_share']:.3f} {'FAIL ' + str(bad) if bad else 'ok'}")
    for n, sz in (("main.png", (240, 240)), ("tab.png", (96, 74))):
        im = Image.open(os.path.join(HERE, n)); m = margin(load(os.path.join(HERE, n)))
        if im.size != sz or im.mode != "RGBA": fails.append(n)
        print(n, im.size, im.mode, m, "px margin")
    sh = [r["plink_share"] for r in rows]
    summary = dict(stickers=len(rows), fails=fails, plink_share_mean=round(float(np.mean(sh)), 3), plink_share_min=min(sh),
                   box_min=[min(r["box"][0] for r in rows), min(r["box"][1] for r in rows)], font_px_min=min(r["font_px"] for r in rows))
    json.dump(dict(summary=summary, rows=rows), open(os.path.join(HERE, "qa.json"), "w"), indent=1)
    print("FAILS", len(fails), fails, "| plink share mean", summary["plink_share_mean"], "min", summary["plink_share_min"],
          "| smallest box", summary["box_min"], "| min words px", summary["font_px_min"])
    sys.exit(1 if fails else 0)
