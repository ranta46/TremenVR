"""Plink POD designs (X3) - Plink drawn ONLY by the canonical cairo geometry in goods/line/plink/make_stickers.py
(= paintparade ip/plink_draw.py = index.html plinkDraw). Vector, so print sizes are just a cairo scale.
Words: simple English, Fredoka Bold (the game's font). Outputs: see ../README.md. Usage: python3 make_pod.py [--preset draft|standard|max]
"""
import os, sys, math
import cairocffi as cairo
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "plink"))
import podlib as L
import make_stickers as M

def surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); return s, c

def scene(name, K=2.2):
    """a LINE sticker scene re-rendered K x bigger (vector), no outline (the die-cut adds the white border)"""
    sp = next(s for s in M.SPECS if s["name"] == name)
    s, c = surface(int(M.CW * K), int((M.CH + 200) * K)); c.scale(K, K)
    if sp["back"]: sp["back"](c)
    M.plink(c, **sp["pl"])
    if sp["front"]: c.set_line_cap(cairo.LINE_CAP_ROUND); sp["front"](c)
    img = M.to_pil(s)
    for (t, x, y, size, col, *rot) in sp["w"]: M.words(img, t, x * K, y * K, int(size * K), col, *(rot or [0]))
    return L.trim(img)

def tshirt():
    W, H = 4500, 5400
    s, c = surface(W, H)
    # paint splats + loose pixels behind (parade colours)
    for (x, y, r, col, sd) in [(780, 1150, 330, M.PINK, 1), (3720, 1000, 290, M.BLUE, 2), (3900, 2900, 220, M.YELLOW, 3),
                               (650, 3050, 240, M.GREEN, 4), (1350, 600, 150, M.ORANGE, 5), (3150, 520, 130, M.VIOLET, 6)]:
        M.splat(c, x, y, r, col, sd)
    M.pixels(c, W / 2, 2350, 1900, n=20, seed=7, avoid=(1000, 1100, 3500, 4200), s=(70, 120))
    M.sparkle(c, 1100, 2000, 120); M.sparkle(c, 3500, 2050, 100)
    M.plink(c, W / 2, 2550, 1050, eyes="happy", mouth="grin", baton="up", left="up", sq=1.04)
    img = M.to_pil(s)
    M.words(img, "Pop it!", W / 2, 4720, 760, M.RED, -3)
    return img

def acrylic_art():
    s, c = surface(3000, 3400)
    M.plink(c, 1500, 1700, 800, eyes="open", mouth="grin", left="wave", baton="up", rot=-0.05)
    return M.to_pil(s)

STICKERS = ["pop_it", "hi", "thank_you", "love_it", "one_more_parade", "so_clean", "on_fire", "you_can_do_it", "good_night", "team", "haha", "bye"]

def preset_arg():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=L.PRESETS)
    return ap.parse_args().preset

if __name__ == "__main__":
    pre = preset_arg()
    tee = tshirt() if L.PRESETS[pre]["tee"] else None
    K = 2.2 * max(1, L.PRESETS[pre]["dpi"] / 300)          # vector: max preset renders the scenes 2x bigger (true 600 dpi)
    arts = [(n, scene(n, K)) for n in STICKERS]
    acr = L.acrylic_kit(acrylic_art(), "Plink", M.FONT, M.c8(M.YELLOW), M.INK8, (255, 236, 160), M.c8(M.PINK)) if pre == "standard" else None
    L.write_all(HERE, tee, M.outline(tee, 34) if tee else None, arts, 9, acr, pre)
    if pre == "standard": L.check_sheet(HERE, os.path.join(HERE, "check_pod.jpg"), f"Plink POD v{L.VERSION} - check")
