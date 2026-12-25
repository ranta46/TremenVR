"""v1.1 vs v1.2 side-by-side for the phone wallpapers changed in v1.2 (CONTENT_VERSIONING.md s4: ship only if clearly better).
Character height share = hero bbox height / screen height, measured by drawing the hero alone with the v1.1 and v1.2 parameters.
Usage: python3 compare_v12.py <v1.1 copy dir (holds <ip>/wallpapers)> [out.jpg]"""
import os, sys, importlib.util, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import digilib as D
OLD = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "compare_v11_v12.jpg")
def load(ip):
    sys.modules.pop("make_stickers", None)   # ranta + plink each have their own make_stickers.py
    spec = importlib.util.spec_from_file_location("md_" + ip, os.path.join(HERE, ip, "make_digital.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
R, P, G = load("ranta"), load("plink"), load("gloamrun")
W, H = 1170, 2532; u = 1.0
def hgt(img):
    a = np.asarray(img.getchannel("A")) > 8; ys = np.nonzero(a.any(1))[0]; return (ys.max() - ys.min() + 1) / H
def ranta_h(sc):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = H * .835
    R.E.draw_ranta(im, 0.35, R.E.ranta(x=W * .45, y=g, sc=sc, mouth="smile", flame=1.15), ground=g, shadow=False); return hgt(im)
def plink_h(r):
    s, c = P.surface(W, H); P.plink_at(c, W * .5, H * .7, r, eyes="open", mouth="grin", baton="up", left="wave"); return hgt(P.done(s))
def rook_h(sc):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); G.rook(im, x=W * .5, y=H * .6, sc=sc, face=1, pose="wave"); return hgt(im)
M = {"ranta_phone_glow": (ranta_h(1.55), ranta_h(2.15)), "ranta_phone_wish": (ranta_h(1.1), ranta_h(1.6)),
     "plink_phone_parade": (plink_h(190), plink_h(255)), "gloamrun_phone_longback": (rook_h(.7), rook_h(1.0))}
rows = []
for name, (a, b) in M.items():
    ip = name.split("_")[0]; f = f"{name}_{W}x{H}.png"
    rows.append([(D.safe_overlay(Image.open(os.path.join(OLD, ip, f)), "phone"), f"v1.1 {name.split("_")[-1]}: {a:.3f}"),
                 (D.safe_overlay(Image.open(os.path.join(HERE, ip, "wallpapers", f)), "phone"), f"v1.2: {b:.3f} (+{(b / a - 1) * 100:.0f} %)")])
row = [x for r in rows for x in r]
D.contact_sheet([row[:4], row[4:]], out, "Wallpapers v1.1 -> v1.2: hero height share", heights=[900, 900])
json.dump({k: {"v1.1": round(a, 3), "v1.2": round(b, 3)} for k, (a, b) in M.items()}, open(os.path.join(HERE, "source", "hero_share_v12.json"), "w"), indent=1)
print(out); print(json.dumps({k: (round(a, 3), round(b, 3)) for k, (a, b) in M.items()}))
