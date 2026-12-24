"""contact sheets for the digital packs: wallpapers with UI safe zones, icons as squircles at 3 sizes, on a fake home screen.
Usage: python3 check.py <ip> [out.jpg]"""
import os, sys, glob
from PIL import Image
import digilib as D
HERE = os.path.dirname(os.path.abspath(__file__))
ip = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, ip, f"check_{ip}.jpg")
wp = sorted(glob.glob(os.path.join(HERE, ip, "wallpapers", "*.png")))
pick = lambda key: [f for f in wp if key in os.path.basename(f)]
def kind(f): return "phone" if "_phone_" in f else "story" if "_story_" in f else "desktop"
phones = [f for f in pick("_phone_") if "1290x" not in f]
desks = [f for f in pick("_desktop_") if "2560x" not in f and "3840x" not in f]
stories = pick("_story_")
row1 = [(Image.open(f).convert("RGBA"), os.path.basename(f).replace(".png", "")) for f in phones + stories]
row2 = [(D.safe_overlay(Image.open(f), kind(f)), "safe zones") for f in phones + stories]
row3 = [(Image.open(f).convert("RGBA"), os.path.basename(f).replace(".png", "")) for f in desks]
row3b = [(D.safe_overlay(Image.open(f), "desktop"), "safe zones") for f in desks[:1]]
icons = sorted(glob.glob(os.path.join(HERE, ip, "icons", "*.png")))
def iconrow(sz, bg):
    w = len(icons) * (sz + sz // 4) + sz // 4
    im = Image.new("RGBA", (w, sz + sz // 2), bg + (255,)); x = sz // 4
    for f in icons:
        ic = Image.open(f).convert("RGBA").resize((sz, sz), Image.LANCZOS); m = D.squircle_mask(sz)
        im.paste(ic, (x, sz // 4), m); x += sz + sz // 4
    return im
allicons = icons
icons = allicons[:7]; a1 = iconrow(180, (40, 40, 50)); b1 = iconrow(60, (235, 235, 240)); c1 = iconrow(60, (20, 20, 24))
icons = allicons[7:]; a2 = iconrow(180, (40, 40, 50)); b2 = iconrow(60, (235, 235, 240)); c2 = iconrow(60, (20, 20, 24))
icons = allicons
small = Image.new("RGBA", (max(b1.width, b2.width) * 2 + 40, b1.height * 2), (26, 26, 34, 255))
small.alpha_composite(b1, (0, 0)); small.alpha_composite(b2, (0, b1.height)); small.alpha_composite(c1, (b1.width + 40, 0)); small.alpha_composite(c2, (b1.width + 40, b1.height))
rows = [row1, row2, row3 + row3b,
        [(a1, "icons (squircle mask) 180 px"), (a2, "")],
        [(small, "icons at 60 px (real home-screen size), light / dark")]]
# fake home screen: first phone wallpaper + 4x4 icons
if phones and icons:
    hs = Image.open(phones[0]).convert("RGBA").copy(); W, H = hs.size; s = int(W * .16); gx = (W - 4 * s) / 5
    for i, f in enumerate(icons[:16]):
        r, c = divmod(i, 4); ic = Image.open(f).convert("RGBA").resize((s, s), Image.LANCZOS)
        hs.paste(ic, (int(gx + c * (s + gx)), int(H * .08 + r * (s * 1.5))), D.squircle_mask(s))
    rows[0] = [(hs, "home screen mock")] + rows[0]
D.contact_sheet(rows, out, f"{ip} digital pack (X4) - check", heights=[1100, 900, 700, 330, 280])
print(out)
