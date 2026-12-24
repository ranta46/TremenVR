"""Overview contact sheet of the standard build: contact_sheet_digital.jpg (all 3 IPs). Usage: python3 sheet_all.py"""
import os, glob
from PIL import Image
import digilib as D
HERE = os.path.dirname(os.path.abspath(__file__))
rows, hs = [], []
for ip in ("ranta", "plink", "gloamrun"):
    wp = sorted(glob.glob(os.path.join(HERE, ip, "wallpapers", "*.png")))
    order = [f for f in wp if "_phone_" in f and "1170x" in f] + [f for f in wp if "_phone_" in f and "1080x2400" in f][:1] \
          + [f for f in wp if "_story_" in f] + [f for f in wp if "_desktop_" in f]
    rows.append([(Image.open(f).convert("RGBA"), os.path.basename(f)[:-4]) for f in order]); hs.append(640)
    icons = sorted(glob.glob(os.path.join(HERE, ip, "icons", "*.png"))); sz = 150
    strip = Image.new("RGBA", (len(icons) * (sz + 30) + 30, sz + 40), (26, 26, 34, 255))
    for i, f in enumerate(icons):
        strip.paste(Image.open(f).convert("RGBA").resize((sz, sz), Image.LANCZOS), (30 + i * (sz + 30), 20), D.squircle_mask(sz))
    rows.append([(strip, f"{ip}: 13 icons + avatar (1024 px)")]); hs.append(240)
D.contact_sheet(rows, os.path.join(HERE, "contact_sheet_digital.jpg"), f"Digital packs v{D.VERSION}: wallpapers + icon packs - Ranta / Plink / Gloamrun", heights=hs)
print("contact_sheet_digital.jpg")
