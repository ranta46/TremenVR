"""contact sheets: python3 sheet.py [stills|frames|dark|chat]
stills = frame 1 of every sticker (LINE's still) on a checkerboard; frames = every 2nd frame per sticker (motion check)
dark = stills on a dark chat colour; chat = stickers at real chat size (~half) on light + dark talk backgrounds"""
import sys, os
from PIL import Image, ImageDraw, ImageSequence
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "stickers")
fs = sorted(f for f in os.listdir(D) if f[:3].isdigit()); mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
def frames(f): return [fr.convert("RGBA") for fr in ImageSequence.Iterator(Image.open(os.path.join(D, f)))]
def checker(dr, x, y, w, h):
    for yy in range(0, h, 15):
        for xx in range(0, w, 15):
            dr.rectangle((x + xx, y + yy, min(x + w, x + xx + 14), min(y + h, y + yy + 14)), fill=(205, 205, 205) if (xx + yy) // 15 % 2 else (240, 240, 240))
W, Hh = 320, 270
if mode == "frames":
    t = 0.5; w, h = int(W * t), int(Hh * t); n = max((len(frames(f)) + 1) // 2 for f in fs)
    sheet = Image.new("RGB", (40 + n * w, len(fs) * h), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for r, f in enumerate(fs):
        dr.text((4, r * h + 60), f[:3], fill=(200, 0, 0))
        for k, fr in enumerate(frames(f)[::2]):
            x, y = 40 + k * w, r * h; checker(dr, x, y, w, h); im = fr.resize((w, h), Image.LANCZOS); sheet.paste(im, (x, y), im)
elif mode == "chat":
    cols = 6; w, h = 160, 135; rows = (len(fs) + cols - 1) // cols
    sheet = Image.new("RGB", (2 * cols * (w + 10) + 30, rows * (h + 10) + 20), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    dr.rectangle((0, 0, cols * (w + 10) + 10, sheet.height), fill=(140, 171, 216))       # LINE default talk blue
    dr.rectangle((cols * (w + 10) + 20, 0, sheet.width, sheet.height), fill=(34, 40, 52))
    for side in (0, 1):
        for i, f in enumerate(fs):
            im = frames(f)[0].resize((w, h), Image.LANCZOS)
            sheet.paste(im, (10 + side * (cols * (w + 10) + 20) + (i % cols) * (w + 10), 10 + (i // cols) * (h + 10)), im)
else:
    cols = 6; rows = (len(fs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W, rows * Hh), (255, 255, 255)); dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(fs):
        x, y = (i % cols) * W, (i // cols) * Hh
        if mode == "stills": checker(dr, x, y, W, Hh)
        else: dr.rectangle((x, y, x + W, y + Hh), fill=(34, 40, 52))
        im = frames(f)[0]; sheet.paste(im, (x, y), im)
        dr.rectangle((x, y, x + W - 1, y + Hh - 1), outline=(255, 80, 80)); dr.text((x + 3, y + 2), f[:3], fill=(200, 0, 0))
out = os.path.join(H, f"contact_sheet_{mode}.png"); sheet.save(out); print(out)
