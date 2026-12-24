"""QA for the Plink LINE set: spec checks (size, margin, file size, no halo-grey edge pixels) + body share from source/build_log.json,
and a before/after sheet. Usage: python3 qa.py [old_dir]  (old_dir = v1.0 store PNGs) -> writes compare_v10_v11.jpg"""
import os, sys, json, numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.join(HERE, "stickers")
def spec(p):
    im = Image.open(p).convert("RGBA"); a = np.array(im); al = a[..., 3]; ys, xs = np.where(al > 0)
    m = min(xs.min(), ys.min(), im.width - 1 - xs.max(), im.height - 1 - ys.max())
    edge = (al > 0) & (al < 200); dark = edge & (a[..., :3].max(-1) < 60)          # dark fringe = premultiply halo
    return im.size, m, os.path.getsize(p) // 1024, int(dark.sum())
if __name__ == "__main__":
    old = sys.argv[1] if len(sys.argv) > 1 else None
    log = json.load(open(os.path.join(HERE, "source", "build_log.json")))["stickers"]
    fs = sorted(f for f in os.listdir(ST) if f[:2].isdigit()); bad = 0
    for f in fs:
        (w, h), m, kb, halo = spec(os.path.join(ST, f)); ok = (w, h) == (370, 320) and m >= 8 and kb < 1000 and halo < 40
        bad += not ok
        print(f"{f} {log[f[:2]]['name']:<16} body {log[f[:2]]['body_share']:.3f}  margin {m}px  {kb}KB  halo {halo}{'' if ok else '  SPEC!'}")
    print(f"mean body share {sum(v['body_share'] for v in log.values()) / len(log):.3f}   spec failures: {bad}")
    for n, size in (("main.png", (240, 240)), ("tab.png", (96, 74))):
        print(n, Image.open(os.path.join(HERE, n)).size, "OK" if Image.open(os.path.join(HERE, n)).size == size else "SPEC!")
    if old:
        cols = 8; tw, th = 370, 320; rows = (len(fs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * th * 2 + 10), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
        for j, (d, y0) in enumerate(((old, 0), (ST, rows * th + 10))):
            for i, f in enumerate(fs):
                x, y = (i % cols) * tw, y0 + (i // cols) * th
                dr.rectangle((x, y, x + tw - 1, y + th - 1), fill=(225, 232, 240) if j else (240, 232, 225), outline=(200, 80, 80))
                im = Image.open(os.path.join(d, f)); sheet.paste(im, (x, y), im); dr.text((x + 4, y + 2), ("v1.0 " if not j else "v1.1 ") + f[:2], fill=(160, 0, 0))
        sheet.save(os.path.join(HERE, "compare_v10_v11.jpg"), quality=85)
