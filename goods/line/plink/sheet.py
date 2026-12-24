import sys, os
from PIL import Image, ImageDraw, ImageFont
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stickers")
fs = sorted(f for f in os.listdir(d) if f[:2].isdigit())
cols = 8; tw, th = 370, 320; rows = (len(fs) + cols - 1) // cols
bgc = sys.argv[1] if len(sys.argv) > 1 else "check"
sheet = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
for i, f in enumerate(fs):
    x, y = (i % cols) * tw, (i // cols) * th
    if bgc == "check":
        for yy in range(0, th, 20):
            for xx in range(0, tw, 20):
                dr.rectangle((x + xx, y + yy, x + xx + 19, y + yy + 19), fill=(205, 205, 205) if (xx + yy) // 20 % 2 else (240, 240, 240))
    elif bgc == "dark": dr.rectangle((x, y, x + tw, y + th), fill=(34, 40, 52))
    else: dr.rectangle((x, y, x + tw, y + th), fill=(140, 170, 205))
    im = Image.open(os.path.join(d, f)); sheet.paste(im, (x, y), im)
    dr.rectangle((x, y, x + tw - 1, y + th - 1), outline=(255, 80, 80)); dr.text((x + 4, y + 2), f[:2], fill=(200, 0, 0))
out = os.path.join(os.path.dirname(d), f"contact_sheet_{bgc}.png"); sheet.save(out); print(out)
