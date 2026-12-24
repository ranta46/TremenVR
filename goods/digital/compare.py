"""v1.0 vs v1.1 side-by-side (CONTENT_VERSIONING.md s4: ship only if clearly better).
Usage: python3 compare.py <v1.0 copy dir> [out.jpg]"""
import os, sys, glob
from PIL import Image
import digilib as D
HERE = os.path.dirname(os.path.abspath(__file__)); OLD = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "compare_v10_v11.jpg")
def strip(root, ip, sz, names):
    im = Image.new("RGBA", (len(names) * (sz + sz // 4) + sz // 4, sz + sz // 2), (40, 40, 50, 255)); x = sz // 4
    for n in names:
        ic = Image.open(os.path.join(root, ip, "icons", f"{ip}_{n}.png")).convert("RGBA").resize((sz, sz), Image.LANCZOS)
        im.paste(ic, (x, sz // 4), D.squircle_mask(sz)); x += sz + sz // 4
    return im
names = ["icon_" + n for n in ("phone", "messages", "camera", "mail", "music", "maps", "settings")]
rows = []
for ip in ("ranta", "plink", "gloamrun"):
    rows.append([(strip(OLD, ip, 180, names), f"{ip} v1.0 icons"), (strip(OLD, ip, 60, names), "v1.0 rendered at 60 px (shown enlarged)")])
    rows.append([(strip(HERE, ip, 180, names), f"{ip} v1.1 icons (glyph +19 %)"), (strip(HERE, ip, 60, names), "v1.1 rendered at 60 px (shown enlarged)")])
andr = []
for ip in ("ranta", "plink", "gloamrun"):
    for f in sorted(glob.glob(os.path.join(HERE, ip, "wallpapers", "*_1080x2400.png")))[:2]:
        andr.append((D.safe_overlay(Image.open(f), "phone"), os.path.basename(f)[:-4] + " (NEW Android)"))
rows.append(andr)
D.contact_sheet(rows, out, "Digital packs v1.0 -> v1.1: bigger icon glyphs + Android 1080x2400 wallpapers", heights=[290] * 6 + [900])
print(out)
