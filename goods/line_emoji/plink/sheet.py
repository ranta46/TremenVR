"""contact sheets: python3 sheet.py [check|dark|light|inline]  (inline = 40 px inside a chat line, how emoji are really seen)"""
import sys, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); d = os.path.join(H, "emoji")
fs = sorted(f for f in os.listdir(d) if f[:3].isdigit()); mode = sys.argv[1] if len(sys.argv) > 1 else "check"
if mode == "inline":
    sheet = Image.new("RGB", (40 * 44 + 40, 2 * 120), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for row, bg in enumerate(((255, 255, 255), (34, 40, 52))):
        dr.rectangle((0, row * 120, sheet.width, row * 120 + 119), fill=bg)
        for i, f in enumerate(fs):
            im = Image.open(os.path.join(d, f)).resize((40, 40), Image.LANCZOS); sheet.paste(im, (20 + i * 44, row * 120 + 40), im)
else:
    cols, t = 8, 180; rows = (len(fs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * t, rows * t), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(fs):
        x, y = (i % cols) * t, (i // cols) * t
        if mode == "check":
            for yy in range(0, t, 15):
                for xx in range(0, t, 15):
                    dr.rectangle((x + xx, y + yy, x + xx + 14, y + yy + 14), fill=(205, 205, 205) if (xx + yy) // 15 % 2 else (240, 240, 240))
        else: dr.rectangle((x, y, x + t, y + t), fill=(34, 40, 52) if mode == "dark" else (140, 170, 205))
        im = Image.open(os.path.join(d, f)); sheet.paste(im, (x, y), im)
        dr.rectangle((x, y, x + t - 1, y + t - 1), outline=(255, 80, 80)); dr.text((x + 3, y + 2), f[:3], fill=(200, 0, 0))
out = os.path.join(H, f"contact_sheet_{mode}.png"); sheet.save(out); print(out)
