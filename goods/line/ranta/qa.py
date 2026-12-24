"""QA for the Ranta LINE set: Ranta's height share per sticker (detected by his glass colour + ink), spec checks, before/after sheet.
Usage: python3 qa.py [old_dir]  -> prints table, writes compare_v10_v11.jpg when old_dir is given."""
import os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "stickers")
def share(p):
    a = np.array(Image.open(p).convert("RGBA")).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    glass = (al > 200) & (r > 230) & (g > 150) & (g < 215) & (b > 80) & (b < 150)     # Ranta's amber glass
    lab, n = ndimage.label(ndimage.binary_closing(glass, iterations=3))
    if not n: return 0.0
    k = np.argmax(ndimage.sum(glass, lab, range(1, n + 1))) + 1
    ys = np.where(lab == k)[0]
    return (ys.max() - ys.min()) / a.shape[0]          # glass body height / sticker height
def spec(p):
    im = Image.open(p); a = np.array(im.getchannel("A")); ys, xs = np.where(a > 0)
    m = min(xs.min(), ys.min(), im.width - 1 - xs.max(), im.height - 1 - ys.max())
    return im.size, m, os.path.getsize(p) // 1024
if __name__ == "__main__":
    old = sys.argv[1] if len(sys.argv) > 1 else None
    fs = sorted(f for f in os.listdir(ST) if f[:2].isdigit()); tot_o = tot_n = 0
    for f in fs:
        n = share(os.path.join(ST, f)); (w, h), m, kb = spec(os.path.join(ST, f)); tot_n += n
        o = share(os.path.join(old, f)) if old else 0; tot_o += o
        flag = "" if (w, h) == (370, 320) and m >= 8 and kb < 1000 else "  SPEC!"
        print(f"{f} body {o:.2f} -> {n:.2f}  margin {m}px  {kb}KB{flag}")
    print(f"mean body share {tot_o/len(fs):.3f} -> {tot_n/len(fs):.3f}")
    if old:
        cols = 8; tw, th = 370, 320; rows = (len(fs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * th * 2 + 10), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
        for j, (d, y0) in enumerate(((old, 0), (ST, rows * th + 10))):
            for i, f in enumerate(fs):
                x, y = (i % cols) * tw, y0 + (i // cols) * th
                dr.rectangle((x, y, x + tw - 1, y + th - 1), fill=(225, 232, 240) if j else (240, 232, 225), outline=(200, 80, 80))
                im = Image.open(os.path.join(d, f)); sheet.paste(im, (x, y), im); dr.text((x + 4, y + 2), ("v1.0 " if not j else "v1.1 ") + f[:2], fill=(160, 0, 0))
        sheet.save(os.path.join(HERE, "compare_v10_v11.jpg"), quality=85)
