"""X28 v1.0 -> v1.1 compare: phone 1170x2532 Sunday, 6 months per IP, v1.0 (git HEAD~ files rebuilt? no: taken from the
v1.0 contact sheets in git) vs v1.1 (current files). Usage: python3 compare_walls.py <v1.0 git rev>"""
import os, sys, io, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); rev = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
months = [1, 4, 6, 7, 9, 12]; tw, th = 300, 650
rows = []
for ip in ("ranta", "plink", "gloamrun"):
    old = Image.open(io.BytesIO(subprocess.check_output(["git", "-C", HERE, "show", f"{rev}:goods/calendar/{ip}/contact_sheet_wallpapers.jpg"])))
    new = Image.open(os.path.join(HERE, ip, "contact_sheet_wallpapers.jpg"))
    rows.append((ip, old, new))
# crop the 12 phone tiles from the sheets (same layout both versions): the sheets share geometry, so crop by ratio
out = Image.new("RGB", (len(months) * (tw + 10) * 2 + 60, len(rows) * (th + 60) + 70), (24, 24, 32)); d = ImageDraw.Draw(out)
d.text((20, 15), "2027 calendar phone wallpapers: v1.0.0 (left) vs v1.1.0 (right) - character scaled by itself, not the sky decorations", font=F, fill=(240, 240, 240))
for r, (ip, old, new) in enumerate(rows):
    y = 70 + r * (th + 60); d.text((20, y), ip, font=F, fill=(255, 200, 120))
    for side, sh in enumerate((old, new)):
        for i, m in enumerate(months):
            k = m - 1; rr, cc = (0, k + 1) if k < 6 else (1, k - 6)          # sheet: row 0 = safe zones + Jan-Jun, row 1 = Jul-Dec
            W, H = sh.size; s = W / 3309
            x0 = int((24 + cc * 326) * s); y0 = int(((115 + rr * 722)) * s)
            tile = sh.crop((x0, y0, x0 + int(302 * s), y0 + int(653 * s))).resize((tw, th))
            out.paste(tile, (30 + side * (len(months) * (tw + 10) + 20) + i * (tw + 10), y + 45))
out.save(os.path.join(HERE, "compare_walls_v10_v11.jpg"), quality=88)
