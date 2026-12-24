"""POD QA (v1.1.0): spec + print-safety checks for every IP folder (or a masters/<preset> folder).
Checks: tee 4500x5400 RGBA, no soft transparency (DTG-safe, <= 1 % semi-transparent art pixels);
die-cut stickers: cut path is ONE piece, no neck thinner than 3 mm (erode 1.5 mm -> still one main piece),
art >= 1.5 mm inside the cut, art share of the sticker area (more art, less empty white = better);
A5 sheet: >= 5 mm margin; acrylic: white-ink layer = art silhouette, cut >= 2.5 mm off the art, base slot present.
Usage: python3 qa.py [ip ...] [--dir masters/max] [--json]   -> prints a table, exits 1 on any spec failure
"""
import os, sys, glob, json
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
IPS = ["ranta", "plink", "gloamrun"]

def dpi_of(im): return int(round(im.info.get("dpi", (300, 300))[0]))
def alpha(im, t=128): return np.array(im.getchannel("A")) > t

def cut_piece(cut_png):
    """fill the magenta cut line -> solid sticker mask"""
    line = alpha(Image.open(cut_png), 40)
    return ndimage.binary_fill_holes(line)

def art_share(im):
    a = alpha(im); rgb = np.array(im.convert("RGB")).astype(int)
    return float((a & ~(rgb > 246).all(2)).sum() / max(1, a.sum()))

def sticker_checks(png, dpi):
    mmpx = dpi / 25.4; fails = []
    im = Image.open(png); m = cut_piece(png[:-4] + "_cut.png")
    lab, n = ndimage.label(m)
    if n != 1: fails.append(f"cut in {n} pieces")
    er = ndimage.binary_erosion(m, iterations=max(1, int(1.5 * mmpx)))
    lab2, n2 = ndimage.label(er); sizes = ndimage.sum(er, lab2, range(1, n2 + 1)) if n2 else []
    big = [s for s in sizes if s > 0.03 * m.sum()]
    if len(big) > 1: fails.append("neck < 3 mm")
    rgb = np.array(im.convert("RGB")).astype(int); art = alpha(im) & ~(rgb > 246).all(2)
    inside = ndimage.distance_transform_edt(m)
    if art.any() and inside[art].min() < 1.5 * mmpx - 2: fails.append(f"art {inside[art].min() / mmpx:.1f} mm from cut")
    return fails, art_share(im)

def check_dir(d, name):
    rows, fails = {}, []
    dpi_sheet = None
    for t in ("tshirt_4500x5400.png", "tshirt_dark_4500x5400.png"):
        p = os.path.join(d, t)
        if not os.path.exists(p): continue
        im = Image.open(p); a = np.array(im.getchannel("A")).astype(int)
        semi = ((a > 10) & (a < 245)).sum() / max(1, (a > 10).sum())
        if im.size != (4500, 5400) or im.mode != "RGBA": fails.append(f"{t} size/mode {im.size} {im.mode}")
        if semi > 0.01: fails.append(f"{t} soft transparency {semi:.1%}")
        rows[t] = {"semi": round(float(semi), 4)}
    shares = {}
    for p in sorted(glob.glob(os.path.join(d, "stickers", "die_*.png"))):
        if p.endswith("_cut.png"): continue
        f, s = sticker_checks(p, dpi_of(Image.open(p))); shares[os.path.basename(p)[4:-4]] = round(s, 3)
        fails += [f"{os.path.basename(p)}: {x}" for x in f]
    rows["stickers"] = {"n": len(shares), "art_share_mean": round(float(np.mean(list(shares.values()))), 3) if shares else None, "art_share": shares}
    sp = os.path.join(d, "sticker_sheet_A5.png")
    if os.path.exists(sp):
        im = Image.open(sp); dp = dpi_of(im); mmpx = dp / 25.4
        if abs(im.width / mmpx - 148) > 1 or abs(im.height / mmpx - 210) > 1: fails.append(f"sheet not A5: {im.size} @ {dp}")
        bb = im.getchannel("A").getbbox(); mg = min(bb[0], bb[1], im.width - bb[2], im.height - bb[3]) / mmpx
        if mg < 5: fails.append(f"sheet margin {mg:.1f} mm")
        lab, n = ndimage.label(ndimage.binary_fill_holes(alpha(Image.open(sp[:-4] + "_cut.png"), 40)))
        rows["sheet"] = {"dpi": dp, "margin_mm": round(mg, 1), "pieces": int(n)}
    ap = os.path.join(d, "acrylic_stand_art.png")
    if os.path.exists(ap):
        art = Image.open(ap); mmpx = dpi_of(art) / 25.4
        wa = alpha(Image.open(os.path.join(d, "acrylic_stand_white.png"))); aa = alpha(art)
        if (wa ^ aa).mean() > 0.002: fails.append("acrylic white layer != art")
        cm = cut_piece(os.path.join(d, "acrylic_stand_cut.png"))
        dist = ndimage.distance_transform_edt(cm)[aa].min() / mmpx
        if dist < 2.5: fails.append(f"acrylic cut {dist:.1f} mm from art")
        if ndimage.label(cm)[1] != 1: fails.append("acrylic cut not one piece")
        base_cut = alpha(Image.open(os.path.join(d, "acrylic_base_cut.png")), 40)
        if ndimage.label(base_cut)[1] < 2: fails.append("acrylic base: no slot")
        rows["acrylic"] = {"cut_to_art_mm": round(float(dist), 1)}
    return rows, fails

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sub = sys.argv[sys.argv.index("--dir") + 1] if "--dir" in sys.argv else ""
    if sub in args: args.remove(sub)
    out, nfail = {}, 0
    for ip in (args or IPS):
        rows, fails = check_dir(os.path.join(HERE, ip, sub), ip)
        out[ip] = {"rows": rows, "fails": fails}; nfail += len(fails)
        print(f"{ip:9s} {sub or 'store'}: art share {rows['stickers']['art_share_mean']}  tees {[v['semi'] for k, v in rows.items() if k.startswith('tshirt')]}  "
              f"sheet {rows.get('sheet')}  acrylic {rows.get('acrylic')}  FAILS {len(fails)}")
        for f in fails: print("   -", f)
    if "--json" in sys.argv: json.dump(out, open(os.path.join(HERE, f"qa_{(sub or 'store').replace('/', '_')}.json"), "w"), indent=1)
    sys.exit(1 if nfail else 0)
