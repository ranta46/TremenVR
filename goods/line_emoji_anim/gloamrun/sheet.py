"""contact sheets for the animated set: python3 sheet.py [stills|frames|dark|inline]
stills = frame 1 of every emoji (what LINE shows as the still) on a checkerboard
frames = every frame of every emoji, one row per emoji (motion check: jitter, cropping, halos)
dark   = stills on a dark chat colour; inline = 40 px inside a chat line (light + dark)"""
import sys, os
from PIL import Image, ImageDraw, ImageSequence
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "emoji")
fs = sorted(f for f in os.listdir(D) if f[:3].isdigit()); mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
def frames(f): return [fr.convert("RGBA") for fr in ImageSequence.Iterator(Image.open(os.path.join(D, f)))]
def checker(dr, x, y, t):
    for yy in range(0, t, 15):
        for xx in range(0, t, 15):
            dr.rectangle((x + xx, y + yy, x + xx + 14, y + yy + 14), fill=(205, 205, 205) if (xx + yy) // 15 % 2 else (240, 240, 240))
if mode == "frames":
    t = 90; n = max(len(frames(f)) for f in fs)
    sheet = Image.new("RGB", (60 + n * t, len(fs) * t), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for r, f in enumerate(fs):
        dr.text((4, r * t + 38), f[:3], fill=(200, 0, 0))
        for k, fr in enumerate(frames(f)):
            x, y = 60 + k * t, r * t; checker(dr, x, y, t); im = fr.resize((t, t), Image.LANCZOS); sheet.paste(im, (x, y), im)
elif mode == "inline":
    sheet = Image.new("RGB", (len(fs) * 44 + 40, 240), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for row, bg in enumerate(((255, 255, 255), (34, 40, 52))):
        dr.rectangle((0, row * 120, sheet.width, row * 120 + 119), fill=bg)
        for i, f in enumerate(fs):
            im = frames(f)[0].resize((40, 40), Image.LANCZOS); sheet.paste(im, (20 + i * 44, row * 120 + 40), im)
else:
    cols, t = 9, 180; rows = (len(fs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * t, rows * t), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(fs):
        x, y = (i % cols) * t, (i // cols) * t
        if mode == "stills": checker(dr, x, y, t)
        else: dr.rectangle((x, y, x + t, y + t), fill=(34, 40, 52))
        im = frames(f)[0]; sheet.paste(im, (x, y), im)
        dr.rectangle((x, y, x + t - 1, y + t - 1), outline=(255, 80, 80)); dr.text((x + 3, y + 2), f[:3], fill=(200, 0, 0))
out = os.path.join(H, f"contact_sheet_{mode}.png"); sheet.save(out); print(out)
