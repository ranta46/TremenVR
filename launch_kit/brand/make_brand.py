"""Lanternfold Studio brand kit (PLAN X5). Rebuild: python3 launch_kit/brand/make_brand.py [--preset draft|standard|max]
The studio mark is the canon folded-paper lantern (goods/digital/digilib.py paper_lantern, canon 2026-12-07),
redrawn here as vectors (cairo) with the SAME geometry, so it scales to any size and exports to SVG.
Characters on the banner come from each IP's own drawing code (Ranta: ranta_engine, Plink: plinkDraw port,
Rook: gloamrun_engine) - never redrawn by hand. Needs TheHush cloned next to TremenVR.
"""
import os, sys, math, random, importlib.util
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DIG = os.path.join(ROOT, "goods", "digital")
sys.path.insert(0, DIG)
import digilib as D

def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m

# ------------------------------------------------------------------ palette (BRAND.md)
PLUM = (60, 48, 70)          # caps, text on light
AMBER = (255, 190, 90)       # lit paper
EMBER = (205, 120, 45)       # shaded paper
CREAM = (240, 228, 200)      # handle, text on dark
NIGHT = (14, 16, 44)         # background top
DUSK = (70, 52, 96)          # background low
FONT = os.path.join(HERE, "fonts", "Fredoka-700.ttf")
FONT_SEMI = os.path.join(HERE, "fonts", "Fredoka-600.ttf")
f = lambda c: tuple(v / 255 for v in c)

# ------------------------------------------------------------------ the mark (canon geometry, unit = s px, y up from base)
def lantern_path(c, x, yb, s, flat=False, handle=CREAM):
    """draw the folded paper lantern with its base centre at (x, yb). Height 37 s (handle top), width 18 s."""
    P = lambda a, b: (x + a * s, yb - b * s)
    def poly(pts, col):
        c.move_to(*P(*pts[0]))
        for p in pts[1:]: c.line_to(*P(*p))
        c.close_path(); c.set_source_rgb(*f(col)); c.fill_preserve(); c.set_line_width(s * .08); c.stroke()
    def rrect(x0, y0, x1, y1, r, col):
        (ax, ay), (bx, by) = P(x0, y1), P(x1, y0); r *= s
        c.new_sub_path(); c.arc(bx - r, ay + r, r, -math.pi / 2, 0); c.arc(bx - r, by - r, r, 0, math.pi / 2)
        c.arc(ax + r, by - r, r, math.pi / 2, math.pi); c.arc(ax + r, ay + r, r, math.pi, 1.5 * math.pi); c.close_path()
        c.set_source_rgb(*f(col)); c.fill()
    # handle
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(s * 1.0); c.set_source_rgb(*f(handle))
    c.save(); c.translate(*P(0, 32)); c.scale(5 * s, 5 * s); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.stroke()
    # pleats: 4 columns, upper and lower halves swap light/shade = the "fold"
    for i, col in enumerate((EMBER, AMBER, EMBER, AMBER)):
        a0, a1 = -6 + i * 3, -6 + (i + 1) * 3; m0, m1 = -9 + i * 4.5, -9 + (i + 1) * 4.5
        other = AMBER if col == EMBER else EMBER
        poly([(a0, 3), (a1, 3), (m1, 15), (m0, 15)], col)
        poly([(m0, 15), (m1, 15), (a1, 27), (a0, 27)], other)
    if not flat:   # soft inner light across the middle fold (keeps the flat 2-tone read at small sizes)
        g = cairo.RadialGradient(*P(0, 15), 0, *P(0, 15), 9 * s)
        g.add_color_stop_rgba(0, 1, .93, .7, .45); g.add_color_stop_rgba(1, 1, .9, .6, 0)
        c.move_to(*P(-6, 3)); c.line_to(*P(6, 3)); c.line_to(*P(9, 15)); c.line_to(*P(6, 27)); c.line_to(*P(-6, 27)); c.line_to(*P(-9, 15)); c.close_path()
        c.set_source(g); c.fill()
    rrect(-6.6, 0, 6.6, 3, .9, PLUM)      # bottom cap
    rrect(-6.6, 27, 6.6, 30, .9, PLUM)    # top cap
    # tassel
    c.set_line_width(s * .7); c.set_source_rgb(*f(EMBER)); c.move_to(*P(0, 0)); c.line_to(*P(0, -3.2)); c.stroke()
    c.arc(*P(0, -3.6), s * .9, 0, 2 * math.pi); c.set_source_rgb(*f(PLUM)); c.fill()

def mark_png(N, bg=False, glow=True, handle=CREAM):
    """square mark. bg=True: full-bleed night icon (no transparency)."""
    if bg:
        img = D.vgrad(N, N, [(0, NIGHT), (0.7, (34, 30, 76)), (1, DUSK)])
        D.stars(img, 22, N * .04, N * .62, seed=7, smin=N / 520, smax=N / 210, col=(230, 226, 255))
    else:
        img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    s = N / 56 if bg else N / 48                       # transparent: ~7 % margin top and bottom
    yb = N * .5 + 16.25 * s                            # centre of handle top (37 s) .. tassel bottom (-4.5 s)
    if glow: D.add_glow(img, N / 2, yb - 15 * s, min(34 * s, N * .47), (255, 180, 90), 0.42 if bg else 0.3)
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, N, N); c = cairo.Context(sf)
    c.set_line_join(cairo.LINE_JOIN_ROUND); lantern_path(c, N / 2, yb, s, handle=handle)
    img.alpha_composite(_to_pil(sf))
    return img

def mark_svg(path, N=512):
    s = N / 48; sf = cairo.SVGSurface(path, N, N); c = cairo.Context(sf)
    c.set_line_join(cairo.LINE_JOIN_ROUND); lantern_path(c, N / 2, N * .5 + 16.25 * s, s, flat=True); sf.finish()

def _to_pil(s):
    import numpy as np
    a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4)[:, :s.get_width()].astype(np.float32)
    al = a[..., 3:4]; rgb = np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1), 0)
    return Image.fromarray(np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], al[..., 0]]).clip(0, 255).astype(np.uint8), "RGBA")

# ------------------------------------------------------------------ wordmark
def text(img, xy, s, size, col, font=FONT, anchor="ls", spacing=0):
    d = ImageDraw.Draw(img); ft = ImageFont.truetype(font, size)
    if not spacing: d.text(xy, s, font=ft, fill=col, anchor=anchor); return d.textlength(s, font=ft)
    x, y = xy; w = sum(d.textlength(ch, font=ft) for ch in s) + spacing * (len(s) - 1)
    if anchor[0] == "m": x -= w / 2
    for ch in s:
        d.text((x, y), ch, font=ft, fill=col, anchor="l" + anchor[1]); x += d.textlength(ch, font=ft) + spacing
    return w

def logo_horizontal(H, dark_bg=True):
    """transparent lockup: mark + LANTERNFOLD / STUDIO. Width = 3.9 H."""
    W = int(H * 3.9); img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    m = mark_png(H, bg=False, glow=False, handle=CREAM if dark_bg else PLUM); img.alpha_composite(m, (0, 0))
    col = CREAM if dark_bg else PLUM; sub = AMBER if dark_bg else EMBER
    text(img, (H * .84, H * .60), "LANTERNFOLD", int(H * .36), col + (255,), spacing=int(H * .012))
    text(img, (H * .86, H * .84), "STUDIO", int(H * .19), sub + (255,), font=FONT_SEMI, spacing=int(H * .09))
    return D.trim(img)

# ------------------------------------------------------------------ banner with the three IPs
def banner(W, H):
    k = H / 480
    img = D.vgrad(W, H, [(0, NIGHT), (0.62, (30, 28, 72)), (1, DUSK)])
    lx, ly = W * .5 - 700 * k, H * .5      # lockup anchor
    D.stars(img, int(80 * W / 1920), 0, H * .7, seed=21, smin=1.4 * k, smax=3.6 * k, col=(230, 226, 255),
            avoid=(lx - 30 * k, ly - 160 * k, lx + 800 * k, ly + 140 * k))
    # soft hill the characters stand on
    hill = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(hill)
    gy = H * .9
    d.ellipse((W * .43, gy - 40 * k, W * 1.05, gy + 260 * k), fill=(40, 32, 66, 255))
    d.ellipse((W * .40, gy - 6 * k, W * 1.10, gy + 300 * k), fill=(30, 24, 52, 255))
    img.alpha_composite(hill)
    # lockup (left half, inside the 1546-wide centre safe area of common header crops)
    lock = logo_horizontal(int(210 * k), dark_bg=True)
    D.add_glow(img, lx + lock.height * .5, ly - lock.height * .62 + lock.height * .5, 190 * k, (255, 180, 90), 0.4)
    img.alpha_composite(lock, (int(lx), int(ly - lock.height * .62)))
    text(img, (int(W * .5 - 700 * k + 2 * k), int(H * .5 + lock.height * .5 + 18 * k)), "Small lights. Big adventures.",
         int(30 * k), CREAM + (215,), font=FONT_SEMI)
    # characters, each by its own pipeline
    R = _load("rd", os.path.join(DIG, "ranta", "make_digital.py"))
    sys.modules.pop("make_stickers", None)
    P = _load("pd", os.path.join(DIG, "plink", "make_digital.py"))
    G = _load("gd", os.path.join(DIG, "gloamrun", "make_digital.py"))
    cx = W * .5
    # Rook (left of the trio), Ranta (centre, warm light), Plink (right)
    G.rook(img, x=cx + 255 * k, y=gy - 4 * k, sc=0.78 * k, face=1, pose="wave", look=0.2, eye=1.25, beak=0.35)
    R.ranta(img, cx + 470 * k, gy - 22 * k, 0.62 * k, mouth="grin", lookx=-0.2, looky=-0.2, flame=1.1)
    sf, c = P.surface(W, H)
    P.plink_at(c, cx + 650 * k, gy - 30 * k - 64 * k, 64 * k, mouth="open", left="wave", baton="up", lx=-.08)
    img.alpha_composite(P.done(sf))
    return img

if __name__ == "__main__":
    preset = "standard"
    if "--preset" in sys.argv: preset = sys.argv[sys.argv.index("--preset") + 1]
    mul = {"draft": .5, "standard": 1, "max": 2}[preset]
    out = lambda n: os.path.join(HERE, n)
    N = int(1024 * mul)
    D.save_rgb(mark_png(N, bg=True), out(f"lanternfold_icon_{N}.png"))
    mark_png(N, bg=False).save(out(f"lanternfold_mark_transparent_{N}.png"))
    mark_png(N, bg=False, glow=False, handle=PLUM).save(out(f"lanternfold_mark_flat_{N}.png"))
    mark_svg(out("lanternfold_mark.svg"))
    for dark in (True, False):
        logo_horizontal(int(600 * mul), dark).save(out(f"lanternfold_logo_{'on_dark' if dark else 'on_light'}.png"))
    D.save_rgb(banner(int(1920 * mul), int(480 * mul)), out(f"lanternfold_banner_{int(1920*mul)}x{int(480*mul)}.png"))
    print("ok", preset)
