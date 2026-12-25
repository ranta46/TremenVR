"""plink-A1 "Plink and the Quiet Drum" - picture-book art (script: ../script.md).
Plink = canonical cairo geometry (goods/line/plink/make_stickers.py plink()); residents = plink-B1 mem() (game drawMember look);
the Grey = back view only (plink-G1 grey_back shape: Plink-like grey body, grey hat, grey drum) - canon: never its face.
Running hook: one small grey footprint hides on every page (FOOT list below = where, for the answer check).
Usage: python3 books/plink-A1/art/make_art.py [--preset draft|standard] [page numbers...] -> art/pNN.png, cover*, itch, book.json
"""
import os, sys, math, json, random, inspect
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "..", "plink-B1", "art"))
import make_art as b1                      # plink-B1 helpers (mem, blob, footprint, town, sparkle ...)
ms = b1.ms
from make_stickers import (splat, sparkle, heart, note, trail, star_path, fill_ink, rr, to_pil, INK, INK8, RAINBOW,
                           PINK, RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET)

FONT = b1.FONT
PRESET = "standard"
CW, CH = 2048, 1168          # art area of a 2048x1536 page with a 24% text band
GY = 1085
GREYC = (.62, .62, .66)

# ---- Plink with the baton put down (canon geometry; only the baton is left out, arm rests like the left one)
_src = inspect.getsource(ms.plink)
_a = _src.index("    # ---- baton arm (right)"); _b = _src.index("    # ---- left arm")
_seg = "".join("    " + l if l.strip() else l for l in _src[_a:_b].splitlines(True))
_src = (_src[:_a] + "    if baton != 'none':\n" + _seg +
        "    else:\n        c.set_source_rgb(*INK); c.set_line_width(lw); c.move_to(R * .92, R * .15); c.line_to(R * 1.2, R * .45); c.stroke()\n" + _src[_b:])
_ns = dict(ms.__dict__); exec(_src, _ns); plink_raw = _ns["plink"]


def set_canvas(w, h, gy):
    global CW, CH, GY
    CW, CH, GY = w, h, gy; b1.CW, b1.CH, b1.GY = w, h, gy


def pl(c, x, R=200, gy=None, **kw):
    gy = GY if gy is None else gy; cy = gy - R * 1.05; plink_raw(c, x, cy, R, **kw); return (x, cy - R * .2)


def mem(c, name, x, r=110, mood="smile", gy=None, **kw):
    return b1.mem(c, name, x, r, mood, gy=GY if gy is None else gy, **kw)


def foot(c, x, y, s=20, rot=.3): b1.footprint(c, x, y, s, rot)


def drum(c, x, yb, s, col=RED, sticks=True):
    h = s; top = yb - h
    c.new_path(); c.move_to(x - s, top); c.line_to(x - s, yb - s * .1); c.curve_to(x - s, yb + s * .25, x + s, yb + s * .25, x + s, yb - s * .1)
    c.line_to(x + s, top); c.close_path(); fill_ink(c, col, s * .07)
    c.set_source_rgb(*INK); c.set_line_width(s * .05)
    for k in range(4):
        x0 = x - s + k * s * .5; c.move_to(x0, top + s * .12); c.line_to(x0 + s * .5, yb - s * .05); c.stroke()
    c.save(); c.translate(x, top); c.scale(1, .32); c.arc(0, 0, s, 0, 7); c.restore()
    fill_ink(c, (.98, .95, .88) if col != GREYC else (.8, .8, .82), s * .07)


def grey_back(c, x, gy, R, curl=1.0, drum_side=1, play=False):
    """the Grey from behind (canon look; never the face). curl < 1 = curled up small. A grey drum in front of it."""
    if drum_side:
        drum(c, x + drum_side * R * .75, gy - R * .1, R * .55, GREYC)
    cy = gy - R * 1.05
    c.save(); c.translate(x, gy); c.scale(1 / math.sqrt(curl), curl); c.translate(0, -R * 1.05)
    ms.body_path(c, R); fill_ink(c, GREYC, R * .06)
    c.save(); c.translate(-R * .1, -R * .78 + (1 - curl) * R * .5); c.rotate(-.12)
    c.set_source_rgb(.5, .5, .54); rr(c, -R * .32, -R * .55, R * .64, R * .6, R * .08); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(R * .04); c.stroke()
    c.set_source_rgb(.72, .72, .74); c.rectangle(-R * .32, -R * .05, R * .64, R * .1); c.fill(); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(R * .07); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if play:   # baton arm reaches over to the drum
        c.move_to(R * .92, -R * .1); c.line_to(R * 1.2, -R * .35); c.stroke()
        c.set_source_rgb(.55, .55, .58); c.set_line_width(R * .08); c.move_to(R * 1.2, -R * .35); c.line_to(R * 1.45, R * .05); c.stroke()
    elif curl >= .9:
        c.move_to(R * .92, R * .2); c.line_to(R * 1.15, R * .55); c.stroke()
        c.set_source_rgb(.55, .55, .58); c.set_line_width(R * .08); c.move_to(R * 1.15, R * .55); c.line_to(R * 1.5, R * .75); c.stroke()
    c.restore()


def stage(c, x0, w, lamp=None, night=True):
    """old drum stage: platform + two steps on the left, posts with grey bunting, lamp post. Returns (top_y, step tops)."""
    top = GY - 270; s1, s2 = GY - 90, GY - 180
    wood = (.55, .45, .42) if night else (.72, .56, .42); dark = (wood[0] * .8, wood[1] * .8, wood[2] * .8)
    for px in (x0 + 40, x0 + w - 40):
        c.set_source_rgb(*INK); c.set_line_width(26); c.move_to(px, top); c.line_to(px, top - 520); c.stroke()
        c.set_source_rgb(*dark); c.set_line_width(16); c.move_to(px, top); c.line_to(px, top - 520); c.stroke()
    c.set_source_rgb(*INK); c.set_line_width(6); c.new_path(); c.move_to(x0 + 40, top - 500)
    c.curve_to(x0 + w * .35, top - 400, x0 + w * .65, top - 400, x0 + w - 40, top - 500); c.stroke()
    n = 9
    for i in range(1, n):
        t = i / n; bx = x0 + 40 + (w - 80) * t; by = top - 500 + 100 * 4 * t * (1 - t) * .75 + 3
        c.move_to(bx - 26, by); c.line_to(bx + 26, by); c.line_to(bx, by + 52); c.close_path(); fill_ink(c, (.7, .7, .73), 4)
    rr(c, x0, top, w, GY - top + 20, 12); fill_ink(c, wood, 7)
    c.set_source_rgb(*dark); c.set_line_width(4)
    for yy in range(top + 60, GY, 60): c.move_to(x0 + 10, yy); c.line_to(x0 + w - 10, yy); c.stroke()
    rr(c, x0 - 150, s2, 160, GY - s2 + 20, 8); fill_ink(c, wood, 6)
    rr(c, x0 - 300, s1, 160, GY - s1 + 20, 8); fill_ink(c, wood, 6)
    if lamp is not None:
        lx = x0 + w - 110
        c.set_source_rgb(*INK); c.set_line_width(14); c.move_to(lx, top); c.line_to(lx, top - 330); c.stroke()
        if lamp:
            g = cairo.RadialGradient(lx, top - 360, 10, lx, top - 360, 330)
            g.add_color_stop_rgba(0, 1, .9, .55, .55); g.add_color_stop_rgba(1, 1, .9, .55, 0)
            c.arc(lx, top - 360, 330, 0, 7); c.set_source(g); c.fill()
        rr(c, lx - 40, top - 410, 80, 90, 14); fill_ink(c, (1, .88, .5) if lamp else (.55, .55, .6), 7)
    return top, s1, s2


def sky_stars(c, n, seed, y1=600, col=(.7, .7, .76), avoid=()):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(40, CW - 40), rnd.uniform(30, y1)
        if any(abs(x - ax) < 140 and abs(y - ay) < 140 for ax, ay in avoid): continue
        sparkle(c, x, y, rnd.uniform(9, 16), col)


def gold_star(c, x, y, s):
    g = cairo.RadialGradient(x, y, 5, x, y, s * 3.2); g.add_color_stop_rgba(0, 1, .9, .4, .7); g.add_color_stop_rgba(1, 1, .9, .4, 0)
    c.arc(x, y, s * 3.2, 0, 7); c.set_source(g); c.fill()
    star_path(c, x, y, s); fill_ink(c, YELLOW, max(4, s * .1))


def moon_c(c, x, y, r):
    c.arc(x, y, r, 0, 7); fill_ink(c, (.98, .95, .82), 6)
    c.set_source_rgba(.85, .8, .65, .5)
    for dx, dy, rr_ in ((-.3, -.2, .18), (.25, .2, .12), (.1, -.4, .08)): c.arc(x + dx * r, y + dy * r, r * rr_, 0, 7); c.fill()


def fog(c, seed=3, a=.55):
    rnd = random.Random(seed)
    for _ in range(14):
        x, y, r = rnd.uniform(0, CW), rnd.uniform(GY - 420, GY - 40), rnd.uniform(120, 260)
        c.save(); c.translate(x, y); c.scale(1.8, .55); c.arc(0, 0, r, 0, 7); c.restore(); c.set_source_rgba(.88, .88, .9, a * .5); c.fill()


def mnote(c, x, y, s, col=(.75, .75, .8)): note(c, x, y, s, col)


def house_door(c, x, night=True):
    """Plink's little house: front wall, round window lit, door."""
    w, h = 520, 560
    rr(c, x - w / 2, GY - h, w, h + 10, 16); fill_ink(c, (.42, .4, .58) if night else (1, .85, .7), 7)
    c.move_to(x - w / 2 - 30, GY - h + 6); c.line_to(x, GY - h - 170); c.line_to(x + w / 2 + 30, GY - h + 6); c.close_path(); fill_ink(c, (.33, .3, .48), 7)
    c.arc(x - 130, GY - h + 170, 70, 0, 7); fill_ink(c, (1, .85, .45), 7)
    c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(x - 200, GY - h + 170); c.line_to(x - 60, GY - h + 170); c.stroke(); c.move_to(x - 130, GY - h + 100); c.line_to(x - 130, GY - h + 240); c.stroke()
    rr(c, x + 40, GY - 330, 170, 330, 60); fill_ink(c, (1, .82, .45), 7)


# ------------------------------------------------------------------ pages (return list of (text, x, y, size, rgb, rot) words drawn in the art)
R = 200
W_BOOM = (255, 82, 94)

def P1(c):
    b1.bg_hue(c, 11); splat(c, 260, 260, 60, PINK, 1); splat(c, 1760, 200, 55, BLUE, 2); splat(c, 1180, 140, 40, YELLOW, 3)
    trail(c, -40, 760, GY - 50, 15); pl(c, 900, R=230, eyes="happy", mouth="grin", baton="up", left="up", rot=-.05)
    sparkle(c, 1260, 380, 30); sparkle(c, 580, 330, 24, PINK); foot(c, 1905, 1150, 18)
    return [("Pop it!", 1420, 300, 120, INK8, -6)]

def P2(c):
    b1.bg_day(c, 12)
    for i, (nm, mood) in enumerate([("Bun", "happy"), ("Petal", "smile"), ("Scoop", "happy"), ("Finn", "smile")]):
        mem(c, nm, 1050 + i * 250, 105, mood, look=-.05)
    pl(c, 600, R=220, eyes="flat", mouth="smirk", baton="up", left="front")
    foot(c, 140, 1140, 18, -.2); return []

def P3(c):
    b1.bg_grey(c, 13); fog(c, 3, .8)
    mem(c, "Bun", 1300, 95, "sad", look=-.05); mem(c, "Scoop", 1540, 95, "sad"); mem(c, "Petal", 1780, 95, "sad")
    pl(c, 760, R=170, eyes="teary", mouth="sad", baton="down", left="down")
    foot(c, 260, 1135, 20, .1); return []

def P4(c):
    b1.bg_grey(c, 14)
    mem(c, "Bun", 1620, 95, "shock"); mem(c, "Finn", 1860, 95, "shock")
    pl(c, 560, R=240, eyes="determined", mouth="grin", baton="up", left="up")
    drum(c, 560 + 240 * 1.85, GY, 200); sparkle(c, 1180, 350, 34, RED)
    foot(c, 1500, 1150, 20, .4); return []

def P5(c):
    b1.bg_grey(c, 15)
    for i, nm in enumerate(["Bun", "Petal", "Scoop", "Finn"]): mem(c, nm, 1350 + i * 200, 90, "closed", tilt=(-.12 if i % 2 else .12))
    pl(c, 430, R=210, eyes="determined", mouth="laugh", baton="down", left="up")
    drum(c, 430 + 210 * 1.75, GY, 160)
    ms.burst(c, 430 + 210 * 1.75, GY - 175, 110, 230, 9, 200, 340, 13)
    foot(c, 1940, 1150, 18); return [("BOOM!", 520, 210, 150, W_BOOM, -8), ("BOOM!", 1130, 330, 130, W_BOOM, 6), ("BOOM!", 1640, 150, 110, W_BOOM, -4)]

def P6(c):
    b1.bg_night(c, 16); moon_c(c, 1750, 200, 90)
    house_door(c, 520); pl(c, 1000, R=180, eyes="open", mouth="small_o", lx=.12, baton="down", left="down")
    for i, (x, y) in enumerate([(1500, 640), (1680, 560), (1860, 500)]): mnote(c, x, y, 34 - i * 5)
    foot(c, 1280, 1150, 18, .5); return [("tum...", 1560, 470, 64, (200, 200, 215), -4), ("tum...", 1830, 380, 52, (200, 200, 215), 3)]

def P7(c):
    b1.bg_night(c, 17); moon_c(c, 300, 180, 80)
    pts = [(760 + i * 160, GY + 35 - i * 8) for i in range(8)]
    for i, (x, y) in enumerate(pts): foot(c, x, y, 40 - i * 3, 1.45)
    pl(c, 450, R=200, eyes="open", mouth="small_o", lx=.12, ly=.1, baton="down", left="down")
    mnote(c, 1880, 560, 26); return []

def P8(c):
    b1.bg_night(c, 18); moon_c(c, 1500, 150, 80)
    top, s1, s2 = stage(c, 1100, 860, lamp=False)
    grey_back(c, 1540, top + 15, 150)
    for i, (x, y) in enumerate([(1700, 420), (1820, 360)]): mnote(c, x, y, 26 - i * 4)
    # Plink peeks from behind a grey bush on the left
    for bx, by, br in ((300, GY - 120, 170), (470, GY - 90, 140), (150, GY - 80, 120)):
        c.arc(bx, by, br, 0, 7); fill_ink(c, (.45, .47, .5), 7)
    pl(c, 430, R=150, gy=GY - 120, eyes="open", mouth="small_o", lx=.14, baton="down", left="down")
    for bx, by, br in ((330, GY - 40, 150), (520, GY - 30, 110)): c.arc(bx, by, br, 0, 7); fill_ink(c, (.42, .44, .48), 7)
    foot(c, 760, 1150, 18, 1.3); return []

def P9(c):
    b1.bg_night(c, 19); moon_c(c, 1500, 150, 80)
    top, s1, s2 = stage(c, 1100, 860, lamp=False)
    grey_back(c, 1540, top + 15, 150)
    c.set_source_rgb(.95, .95, 1); c.set_line_width(9)
    for sx in (-1, 1):
        for k in range(3): c.move_to(1540 + sx * 200, top - 190 + k * 55); c.line_to(1540 + sx * 255, top - 210 + k * 55); c.stroke()
    pl(c, 300, R=200, eyes="determined", mouth="o", baton="down", left="up")
    drum(c, 300 + 200 * 1.75, GY, 150)
    foot(c, 1950, 1150, 18); return [("BOOM!", 500, 200, 140, W_BOOM, -8), ("BOOM!", 1020, 300, 110, W_BOOM, 6)]

def P10(c):
    b1.bg_night(c, 20); moon_c(c, 1500, 150, 80)
    top, s1, s2 = stage(c, 1100, 860, lamp=False)
    grey_back(c, 1540, top + 15, 120, curl=.72)
    pl(c, 300, R=200, eyes="open", mouth="small_o", lx=.14, baton="down", left="down")
    drum(c, 300 + 200 * 1.75, GY, 150)
    foot(c, 1930, 1150, 18, .8); return []

def P11(c):
    g = cairo.LinearGradient(0, 0, 0, CH); g.add_color_stop_rgb(0, .14, .14, .32); g.add_color_stop_rgb(1, .3, .28, .52)
    c.rectangle(0, 0, CW, CH); c.set_source(g); c.fill()
    sky_stars(c, 22, 21, 1000)
    pl(c, 1024, R=420, gy=CH + 120, eyes="teary", mouth="sad", baton="down", left="down", ly=.05)
    foot(c, 140, 1120, 20, .3); return []

def P12(c):
    b1.bg_night(c, 22); moon_c(c, 1500, 150, 80)
    top, s1, s2 = stage(c, 1100, 860, lamp=False)
    grey_back(c, 1540, top + 15, 120, curl=.72)
    # Plink sits on the top step, baton put down on the ground in front of him
    pl(c, 1100 - 70, R=150, gy=s2 + 8, eyes="open", mouth="flat", lx=.12, baton="none", left="down")
    c.set_source_rgb(*INK); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(520, GY + 40); c.line_to(760, GY + 30); c.stroke()
    c.set_source_rgb(.55, .36, .2); c.set_line_width(9); c.move_to(520, GY + 40); c.line_to(760, GY + 30); c.stroke()
    c.arc(775, GY + 29, 15, 0, 7); c.set_source_rgb(1, .3, .37); c.fill()
    drum(c, 330, GY, 150)
    foot(c, 120, 1150, 18, .2); return []

def P13(c):
    b1.bg_night(c, 23); moon_c(c, 1500, 150, 80)
    top, s1, s2 = stage(c, 1100, 860, lamp=False)
    grey_back(c, 1540, top + 15, 150, play=True)
    pl(c, 330, R=180, eyes="closed", mouth="smile", baton="down", left="down")
    drum(c, 330 + 180 * 1.75, GY, 135)
    for i, (x, y) in enumerate([(820, 620), (1000, 520), (1210, 470), (1700, 430), (1880, 380)]): mnote(c, x, y, 30, (1, .9, .6) if i < 3 else (.8, .8, .85))
    foot(c, 1950, 1150, 18, .6); return [("tum...", 1020, 420, 62, (255, 230, 160), -5), ("tum...", 1760, 300, 56, (215, 215, 225), 4)]

def P14(c):
    g = cairo.LinearGradient(0, 0, 0, GY); g.add_color_stop_rgb(0, .07, .07, .22); g.add_color_stop_rgb(1, .25, .23, .46)
    c.rectangle(0, 0, CW, GY); c.set_source(g); c.fill(); c.rectangle(0, GY, CW, CH - GY); c.set_source_rgb(.3, .28, .46); c.fill()
    moon_c(c, 330, 200, 110); sky_stars(c, 46, 24, 760, avoid=[(1350, 300), (330, 200)])
    gold_star(c, 1350, 300, 70)
    # tiny stage far below: two silhouettes side by side
    old = GY; set_canvas(CW, CH, GY)
    rr(c, 1150, GY - 120, 520, 140, 10); fill_ink(c, (.45, .38, .4), 6)
    pl(c, 1300, R=55, gy=GY - 120, eyes="happy", mouth="smile", baton="down", left="down")
    grey_back(c, 1470, GY - 120, 55, drum_side=0)
    foot(c, 700, 1150, 18, .3); return []

def P15(c):
    b1.sky(c, (1, .85, .7), (1, .95, .85), (.88, .82, .76)); b1.town(c, 25, grey=True, alpha=.5)
    top, s1, s2 = stage(c, 1020, 900, lamp=False, night=False)
    # star drawn in the dust on the stage floor (seen from the front: flat ellipse)
    c.save(); c.translate(1470, top + 6); c.scale(1, .3); star_path(c, 0, 0, 80); c.restore()
    c.set_source_rgb(.98, .93, .8); c.set_line_width(9); c.stroke()
    pl(c, 520, R=210, eyes="shock", mouth="small_o", baton="front", left="down", lx=.05, ly=.1)
    # zoom circle: Plink's baton tip with the same tiny star
    zx, zy, zr = 560, 280, 165
    c.set_source_rgb(*INK); c.set_line_width(5); c.set_dash([16, 12]); c.move_to(520 + 210 * 1.2, GY - 210 * 1.05 - 40); c.line_to(zx + zr * .5, zy + zr * .85); c.stroke(); c.set_dash([])
    c.arc(zx, zy, zr, 0, 7); fill_ink(c, (1, .98, .93), 8)
    c.save(); c.arc(zx, zy, zr - 6, 0, 7); c.clip()
    c.set_source_rgb(*INK); c.set_line_width(70); c.move_to(zx - 260, zy + 150); c.line_to(zx + 60, zy - 60); c.stroke()
    c.set_source_rgb(.55, .36, .2); c.set_line_width(58); c.move_to(zx - 260, zy + 150); c.line_to(zx + 60, zy - 60); c.stroke()
    c.arc(zx + 85, zy - 78, 62, 0, 7); fill_ink(c, (1, .3, .37), 8)
    c.save(); c.translate(zx - 70, zy + 45); c.rotate(-.58); star_path(c, 0, 0, 34); c.restore()
    c.set_source_rgb(1, .9, .6); c.set_line_width(7); c.stroke()
    c.restore()
    foot(c, 1950, 1150, 18, .4); return []

def P16(c):
    g = cairo.LinearGradient(0, 0, 0, GY); g.add_color_stop_rgb(0, .2, .2, .42); g.add_color_stop_rgb(1, .98, .7, .55)
    c.rectangle(0, 0, CW, GY); c.set_source(g); c.fill(); c.rectangle(0, GY, CW, CH - GY); c.set_source_rgb(.55, .45, .5); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(5); c.move_to(0, GY); c.line_to(CW, GY); c.stroke()
    b1.town(c, 26, alpha=.35)
    gold_star(c, 1650, 150, 46); sky_stars(c, 10, 26, 330, avoid=[(1650, 150)])
    top, s1, s2 = stage(c, 1180, 780, lamp=True)
    trail(c, 160, 720, GY - 40, 10)
    for i, nm in enumerate(["Finn", "Scoop", "Petal", "Bun"]): mem(c, nm, 90 + i * 175, 80, "happy", look=-.05)
    pl(c, 860, R=175, eyes="open", mouth="smile", lx=.12, baton="side", left="wave")
    foot(c, 1100, 1150, 18, .3); return []

PAGES = [P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11, P12, P13, P14, P15, P16]
TEXT = [
    'This is Plink. He leads the Paint Parade in Hue Town. Plink is loud. Plink is proud. "Pop it!"',
    'His friends march with him: Bun, Petal, Scoop and Finn. "Every colour gets its turn!" says Plink. "But I go first."',
    'Then one day, the Grey came. Hue Town went grey. Every colour was gone.',
    '"I will bring the colour back!" said Plink. "With the LOUDEST parade EVER!"',
    'BOOM! BOOM! BOOM! His friends shut their eyes tight. But not one colour came back. Not even a little bit.',
    'That night, Plink could not sleep. Then he heard it. Tum... tum... tum... A small, slow drum, far away.',
    'Plink followed the sound. On the road were little grey footprints. They looked just like his.',
    'The footprints went to the old drum stage. Someone was sitting there, all alone. Someone grey.',
    '"Hey! That is MY song!" shouted Plink. He hit his big drum. BOOM! BOOM!',
    'The small drum stopped. The grey one curled up, very, very small.',
    'Plink looked at his big drum. He looked at the grey one. "...Oh," said Plink, very quietly.',
    'Plink put his baton down. He sat on the step. He did not say a thing. (That was very hard for Plink.)',
    'Then... tum. Tum. The grey drum began again, slow and soft. Plink tapped his drum with it. Tum... tum...',
    'They played together until the moon was high. And up in the sky, one grey star turned gold.',
    'In the morning, the stage was empty. Someone had drawn a tiny star in the dust. Plink looked at his baton. It had the very same star.',
    '"Every colour gets its turn," said Plink. "Even grey." That night, he left the stage light on. Just in case.',
]
BG = ["#3a2a4a", "#3a2a4a", "#3b3b42", "#3b3b42", "#3b3b42", "#1c1b3a", "#1c1b3a", "#1c1b3a", "#1c1b3a", "#1c1b3a",
      "#1c1b3a", "#1c1b3a", "#1c1b3a", "#12122c", "#4a3a3a", "#2a2244"]


def words(img, items):
    d = ImageDraw.Draw(img)
    for t, x, y, size, col, rot in items:
        ms.check_english(t)
        f = ImageFont.truetype(FONT, size); w = int(d.textlength(t, font=f)) + size; h = int(size * 1.6)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.text((w / 2, h / 2), t, font=f, fill=col + (255,), anchor="mm", stroke_width=max(4, size // 14), stroke_fill=INK8 + (255,))
        layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
        img.paste(layer, (int(x - layer.width / 2), int(y - layer.height / 2)), layer)


def render(fn, w=CW, h=CH, gy=None, scale=1.0):
    set_canvas(w, h, GY if gy is None else gy)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w * scale), int(h * scale)); c = cairo.Context(s); c.scale(scale, scale)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    items = fn(c) or []
    img = to_pil(s).convert("RGB"); words(img, items)
    return img


# ------------------------------------------------------------------ covers
def cover_scene(c, rp=.13, rg=.075, px=.27):
    """night: the stage with the Grey (back view) playing, Plink in front with his drum, one gold star."""
    b1.bg_night(c, 30); gold_star(c, CW * .78, CH * .12, 50)
    x0 = CW * .42; top, s1, s2 = stage(c, x0, CW - x0 + 60, lamp=True)
    grey_back(c, CW * .72, top + 15, CW * rg, play=True)
    Rp = CW * rp
    pl(c, CW * px, R=Rp, eyes="happy", mouth="smile", baton="down", left="down")
    drum(c, CW * px + Rp * 1.75, GY, Rp * .72)
    mnote(c, CW * .55, top - CW * .1, CW * .02, (1, .9, .6)); mnote(c, CW * .63, top - CW * .17, CW * .016, (.85, .85, .9))
    foot(c, CW * .9, GY + (CH - GY) * .55, CW * .012, .3)

def cover():   return render(lambda c: cover_scene(c, .2, .1), 1000, 1120, 1030, scale=1.6)
def cover_wide(): return render(lambda c: cover_scene(c, .11, .075, .15), 2048, 1075, 980)
def itch():    return render(lambda c: cover_scene(c, .11, .065), 1260, 1000, 960)


# ------------------------------------------------------------------ book.json
FOOT = "every page: a small grey footprint (p1 bottom right, p2 bottom left, p7 = the trail itself, ...)"
def write_book():
    pages = [{"image": f"art/p{i:02d}.png", "text": TEXT[i - 1], "box": "bottom", "band": 0.24, "bg": BG[i - 1]} for i in range(1, 17)]
    book = {
        "id": "plink-A1", "kind": "picture", "title": "Plink and the Quiet Drum", "subtitle": "A Paint Parade picture book",
        "author": "Lanternfold Studio", "lang": "en", "version": "1.1.1",
        "description": "Plink is loud. Plink is proud. When Hue Town goes grey, he plays the loudest parade ever - and nothing comes back. Then, one night, he hears a small, slow drum far away...",
        "page": {"w": 2048, "h": 1536}, "spreads": True,
        "cover": {"image": "art/cover_series.jpg", "itch_image": "art/itch_series.jpg", "prebaked": True, "itch_prebaked": True, "wide_image": "art/cover_wide.png", "art_top": 0.3, "itch_art_top": 0,
                  "title_color": "#ffe9a8"},
        "pages": pages,
        "back": {"title": "Pop it... softly.", "paras": ["Thank you for reading!", "Did you find the Grey's footprint on every page?",
                                                         "Who IS the Grey? Nobody knows... yet.", "Play with Plink in the free game Plink! Paint Parade:"],
                 "links": ["ranta46.github.io/paintparade/?s=book-plink-A1", "(c) 2026 Lanternfold Studio"], "bg": "#2a1d3a"}}
    json.dump(book, open(os.path.join(ROOT, "book.json"), "w"), indent=1)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--preset" in args: i = args.index("--preset"); PRESET = args[i + 1]; del args[i:i + 2]
    only = [int(a) for a in args] or list(range(1, 17))
    for i in only:
        img = render(PAGES[i - 1], 2048, 1168, 1085)
        if PRESET == "draft": img = img.resize((1024, 584))
        img.save(os.path.join(HERE, f"p{i:02d}.png")); print("page", i)
    if not args:
        cover().save(os.path.join(HERE, "cover.png")); cover_wide().save(os.path.join(HERE, "cover_wide.png")); itch().save(os.path.join(HERE, "itch.png"))
    write_book(); print("book.json written")
