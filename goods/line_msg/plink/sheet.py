"""Contact sheets: python3 sheet.py check|dark|guide|chat
check = stickers on a transparency grid, dark = dark chat theme, guide = text boxes from text_areas.json (red),
chat = previews/ (sample words) on a LINE-like chat background. Writes contact_sheet_<kind>.png"""
import sys, os, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
kind = sys.argv[1] if len(sys.argv) > 1 else "check"
src = os.path.join(HERE, "previews" if kind == "chat" else "stickers")
fs = sorted(f for f in os.listdir(src) if f[:2].isdigit())
areas = json.load(open(os.path.join(HERE, "text_areas.json")))["stickers"] if kind == "guide" else {}
cols = 6; tw, th = 370, 320; rows = (len(fs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
for i, f in enumerate(fs):
    x, y = (i % cols) * tw, (i // cols) * th
    if kind in ("check", "guide"):
        for yy in range(0, th, 20):
            for xx in range(0, tw, 20):
                dr.rectangle((x + xx, y + yy, x + xx + 19, y + yy + 19), fill=(205, 205, 205) if (xx + yy) // 20 % 2 else (240, 240, 240))
    elif kind == "dark": dr.rectangle((x, y, x + tw, y + th), fill=(34, 40, 52))
    else: dr.rectangle((x, y, x + tw, y + th), fill=(140, 170, 205))
    im = Image.open(os.path.join(src, f)); sheet.paste(im, (x, y), im)
    if kind == "guide":
        b = areas[f[:2]]["box_px"]; dr.rectangle((x + b[0], y + b[1], x + b[2], y + b[3]), outline=(230, 0, 0), width=3)
    dr.rectangle((x, y, x + tw - 1, y + th - 1), outline=(255, 80, 80)); dr.text((x + 4, y + 2), f[:2], fill=(200, 0, 0))
out = os.path.join(HERE, f"contact_sheet_{kind}.png"); sheet.save(out); print(out)
