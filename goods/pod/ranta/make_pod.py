"""Ranta POD designs (X3) - Ranta drawn ONLY by the canonical ranta_engine.draw_ranta / draw_hoshi (geometry unchanged;
the only patch is a bigger working layer so sc can go above 1.6 for print sizes). Props and sticker scenes come from
goods/line/ranta/make_stickers.py (same art style). Text: simple English only (check_english).
Outputs (300 dpi unless noted):
  tshirt_4500x5400.png            transparent, for light shirts
  tshirt_dark_4500x5400.png       same art with a white keyline, for dark shirts
  sticker_sheet_A5.png + _cut.png  148x210 mm kiss-cut sheet (art with white borders) + magenta cut lines
  stickers/die_<name>.png + _cut   single die-cut stickers (~60 mm), e.g. SUZURI sticker / BOOTH
  acrylic_stand_art.png / _white.png / _cut.png / acrylic_base.png / _base_cut.png  (600 dpi, ~110 mm tall)
  check_*.jpg                     visual checks
Usage: python3 make_pod.py [--preset draft|standard|max]   (or ../build.py for all IPs + qa)
"""
import os, sys, math, inspect
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "ranta"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "ranta"))
import podlib as L
import ranta_engine as E
import make_stickers as M

# bigger working layer for print sizes (geometry untouched)
_src = inspect.getsource(E.draw_ranta).replace("S = 900", "S = int(900 * max(1.0, sc / 1.25))")
exec(compile(_src, "draw_ranta_big", "exec"), E.__dict__)
E.add_glow = lambda *a, **k: None
INK, ORANGE, GOLD, PINK, BLUE = M.INK, M.ORANGE, M.GOLD, M.PINK, M.BLUE

def words(img, s, cx, cy, size, col, sw=None):
    E.check_english(s)
    f = ImageFont.truetype(M.FB, size, index=0); sw = sw or max(6, size // 9)
    d = ImageDraw.Draw(img)
    d.text((cx, cy), s, font=f, fill=col + (255,), anchor="mm", stroke_width=sw, stroke_fill=INK + (255,))

def ranta_big(sc, **kw):
    """Ranta alone on a transparent layer, feet at bottom centre"""
    Wd, Hd = int(900 * sc / 1.25) + 200, int(900 * sc / 1.25) + 200
    img = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    E.draw_ranta(img, 0.35, E.ranta(x=Wd / 2, y=Hd - 100, sc=sc, **kw), shadow=False)
    return img

# ------------------------------------------------------------------ T-shirt
def tshirt():
    W, H = 4500, 5400
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    sc = 5.6; FXb, FYb = W / 2, 4180
    # back: Hoshi upper right, sparkles, the share spark
    E.draw_hoshi(img, 0, dict(x=3500, y=1130, R=420, lit=1.0, eyes=1.0, rot=-0.12))
    d = ImageDraw.Draw(img)
    M.sparkle(d, 950, 1250, 190); M.sparkle(d, 1350, 700, 110); M.sparkle(d, 3750, 2250, 120); M.sparkle(d, 700, 2500, 90)
    E.draw_ranta(img, 0.35, E.ranta(x=FXb, y=FYb, sc=sc, mouth="grin", flame=1.35, looky=-0.15, lookx=0.25, glassb=1.05), shadow=False)
    d = ImageDraw.Draw(img)
    M.paper_lantern(d, 3620, FYb, 13)          # studio easter egg (canon) next to his feet
    M.heart(d, 980, 3300, 170, PINK, -.3)
    words(img, "Glow on.", W / 2, 4800, 640, GOLD, sw=64)
    return img

# ------------------------------------------------------------------ sticker scenes (from the LINE set, no outline -> die cut)
STICKERS = ["hi", "thank_you", "ok", "yay", "love_it", "good_night", "glow_on", "snack_time", "tea_time", "hugs", "you_can_do_it", "take_care"]   # v1.1.0: "cozy" left the LINE set (v1.1.0) -> "Take care"
def scene(name):
    sp = next(s for s in M.SPECS if s["name"] == name)
    keep = M.outline; M.outline = lambda im, rad=16: im
    try: im = M.render(sp)
    finally: M.outline = keep
    return L.trim(im)

# ------------------------------------------------------------------ acrylic stand (600 dpi)
def acrylic():
    dpi = 600; MM6 = dpi / 25.4
    art = Image.new("RGBA", (2600, 3200), (0, 0, 0, 0))
    E.draw_ranta(art, 0.35, E.ranta(x=1150, y=2900, sc=3.2, mouth="smile", flame=1.2, lookx=0.45, looky=-0.35, lean=0.06), shadow=False)
    # Hoshi rests on the right edge of his roof, in front (one compact piece for the acrylic cut)
    E.draw_hoshi(art, 0, dict(x=1560, y=1540, R=190, lit=1.0, eyes=1.0, rot=-0.15))
    return L.acrylic_kit(art, "Ranta", M.FB, ORANGE, INK, (255, 214, 140), (255, 170, 80))

def preset_arg():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=L.PRESETS)
    return ap.parse_args().preset

if __name__ == "__main__":
    pre = preset_arg()
    t = tshirt() if L.PRESETS[pre]["tee"] else None
    L.write_all(HERE, t, M.outline(t, 34) if t else None, [(n, scene(n)) for n in STICKERS], 9, acrylic() if pre == "standard" else None, pre)
    if pre == "standard": L.check_sheet(HERE, os.path.join(HERE, "check_pod.jpg"), f"Ranta POD v{L.VERSION} - check")
