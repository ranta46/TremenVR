"""side-by-side v1.0 vs v1.1 (frame 1 = LINE still) for the stickers changed in the 2026-12-27 weekly remaster, at real chat size on LINE blue.
Usage: python3 compare.py <dir with v1.0 stickers> [ids...]  -> compare_v10_v11.jpg"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageSequence
H = os.path.dirname(os.path.abspath(__file__)); old = sys.argv[1]
ids = sys.argv[2:] or ["002", "004", "006", "007", "010", "019", "020", "021", "024"]
def still(p): return next(ImageSequence.Iterator(Image.open(p))).convert("RGBA")
w, h = 320, 270; pad = 16; top = 44
sheet = Image.new("RGB", (len(ids) * (w + pad) + pad, top + 2 * (h + pad) + 30), (140, 171, 216)); dr = ImageDraw.Draw(sheet)
try: f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except OSError: f = ImageFont.load_default()
dr.text((pad, 10), "Plink animated stickers: v1.0 (top) vs v1.1 (bottom), frame 1, LINE chat blue", fill=(20, 30, 50), font=f)
for i, n in enumerate(ids):
    x = pad + i * (w + pad)
    for r, d in enumerate((old, os.path.join(H, "stickers"))):
        im = still(os.path.join(d, f"{n}.png")); sheet.paste(im, (x, top + r * (h + pad)), im)
    dr.text((x, top + 2 * (h + pad)), n, fill=(20, 30, 50), font=f)
out = os.path.join(H, "compare_v10_v11.jpg"); sheet.save(out, quality=90); print(out)
