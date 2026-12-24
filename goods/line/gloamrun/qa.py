"""QA for the Gloamrun LINE set (v1.1): spec (370x320, >=8 px margin, <1 MB, RGBA), main 240x240 / tab 96x74,
no semi-transparent dust outside the die-cut, Rook's size per sticker (height of his blue coat+cap region / sticker height),
optional before/after sheet.
Usage: python3 qa.py [old_dir]  -> table + FAILS count; writes compare_v10_v11.jpg when old_dir is given."""
import os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "stickers")

def rook_share(p):
    a = np.array(Image.open(p).convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    coat = (al > 200) & (b > 150) & (r < 90) & (g > 50) & (g < 120)          # COAT (42, 82, 200)
    lab, n = ndimage.label(ndimage.binary_closing(coat, iterations=4))
    if not n: return 0.0
    ys = np.where(np.isin(lab, [k + 1 for k, s in enumerate(ndimage.sum(coat, lab, range(1, n + 1))) if s > 150]))[0]
    return (ys.max() - ys.min()) / a.shape[0] if len(ys) else 0.0

def spec(p, size, min_margin):
    im = Image.open(p); fails = []
    if im.size != size: fails.append(f"size {im.size}")
    if im.mode != "RGBA": fails.append("mode " + im.mode)
    a = np.array(im.convert("RGBA").getchannel("A")); ys, xs = np.where(a > 0)
    m = min(xs.min(), ys.min(), im.width - 1 - xs.max(), im.height - 1 - ys.max())
    if m < min_margin: fails.append(f"margin {m}")
    if os.path.getsize(p) >= 1_000_000: fails.append("size>1MB")
    lab, n = ndimage.label(a > 0)                       # dust = tiny pixel islands apart from the sticker body
    sizes = ndimage.sum(a > 0, lab, range(1, n + 1)) if n else []
    dust = int(sum(s for s in sizes if s < 30))
    if dust > 0: fails.append(f"dust {dust}px")
    if (a.max() if a.size else 0) < 255: fails.append("no opaque px")
    return m, os.path.getsize(p) // 1024, fails

if __name__ == "__main__":
    old = sys.argv[1] if len(sys.argv) > 1 else None
    fs = sorted(f for f in os.listdir(ST) if f[:2].isdigit()); nf = 0; so = sn = []; so, sn = [], []
    for f in fs:
        m, kb, fails = spec(os.path.join(ST, f), (370, 320), 8); nf += len(fails)
        n = rook_share(os.path.join(ST, f)); o = rook_share(os.path.join(old, f)) if old else 0
        if n > 0 and (not old or o > 0): sn.append(n); so.append(o)
        print(f"{f} rook {o:.2f} -> {n:.2f}  margin {m}px  {kb}KB  {' '.join(fails)}")
    for name, size, mm in (("main.png", (240, 240), 6), ("tab.png", (96, 74), 1)):
        m, kb, fails = spec(os.path.join(HERE, name), size, mm); nf += len(fails); print(name, size, f"margin {m}", " ".join(fails))
    print(f"mean Rook share (Rook stickers) {np.mean(so) if old else 0:.3f} -> {np.mean(sn):.3f}   FAILS {nf}")
    if old:
        cols = 8; tw, th = 370, 320; rows = (len(fs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * th * 2 + 40), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
        for j, (d, y0) in enumerate(((old, 0), (ST, rows * th + 40))):
            for i, f in enumerate(fs):
                x, y = (i % cols) * tw, y0 + (i // cols) * th
                dr.rectangle((x, y, x + tw - 1, y + th - 1), fill=(34, 40, 52) if j else (60, 50, 50), outline=(200, 80, 80))
                im = Image.open(os.path.join(d, f)); sheet.paste(im, (x, y), im)
                dr.text((x + 4, y + 2), ("v1.0 " if not j else "v1.1 ") + f[:2], fill=(255, 200, 120))
        sheet.save(os.path.join(HERE, "compare_v10_v11.jpg"), quality=85)
