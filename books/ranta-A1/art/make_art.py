#!/usr/bin/env python3
"""ranta-A1 "Ranta and the Cold Little Mug" - art source (CONTENT_VERSIONING: rebuild any time).

    python3 books/ranta-A1/art/make_art.py [--preset draft|standard|max] [pages...]

Ranta = canon engine (draw_ranta). The mug = the canon partner of episode 40 "Warm Up, Little Mug!" (ep40.draw_mug),
so book readers meet the same mug the shorts audience loved (Instagram 1,225 views, our best cozy-object episode).
Only props (snow pile, spark, marshmallow, steam heart) are drawn here, in the Ranta style (ink 58,36,40).
"""
import math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from ranta_still import Still, eng, PRESETS, GROUND   # noqa: E402
import ep40                                          # noqa: E402  canon mug
from PIL import Image, ImageDraw                     # noqa: E402

INK = (58, 36, 40, 255)
RX = 1300                    # Ranta's usual spot
MX = 1585                    # the mug's spot
SIT = GROUND - 8
G = ep40.G
EGG = (2160, GROUND - 2)     # the hidden folded-paper lantern (canon easter egg), same spot on every page
COLD = ((120, 150, 230), 0.10)
WARM = ((255, 170, 110), 0.07)


def R(**kw):
    st = eng.ranta(x=RX); st.update(kw); return st


def mug_st(**kw):
    c = dict(x=MX, y=SIT, sq=1.0, warm=0.0, steam=0.0, frost=1.0, eyes=0, mouth=0, lx=-0.6, ly=0.2, tear=0.0, rot=0.0, mal=1.0)
    c.update(kw); return c


def draw_mug(fr, t, c, shadow=True, steam_h=None):
    cx, cy = c["x"], c["y"] - 90 * G
    if c["warm"] > 0.02: eng.add_glow(fr, cx, cy, 420 * (0.5 + 0.5 * c["warm"]), (255, 170, 120), 0.32 * c["warm"])
    if c["frost"] > 0.05: eng.add_glow(fr, cx, cy, 300, (160, 190, 255), 0.22 * c["frost"])
    d = ImageDraw.Draw(fr, "RGBA")
    if shadow:
        d.ellipse((c["x"] - 125, GROUND - 10, c["x"] + 125, GROUND + 18), fill=(5, 0, 15, 110))
    ep40.draw_mug(fr, t, c)
    top = c["y"] - 176 * G * c["sq"]
    if c["steam"] > 0.02:
        for j, ph in enumerate((0.0, 2.1, 4.2)):
            ep40.steam_curl(d, fr, c["x"] - 30 + j * 30, top - 8, t, ph, c["steam"], h=(steam_h or 130) + 20 * j)


def snow_pile(fr, x, w=360, h=105, burst=0.0, seed=2):
    """a soft snow pile in front of the mug's feet (the mug looks stuck in it)"""
    d = ImageDraw.Draw(fr, "RGBA")
    snow, shade, line = (214, 222, 246, 255), (168, 176, 220, 255), (120, 124, 170, 255)
    y = GROUND + 12
    r0 = random.Random(seed * 7 + int(x))
    lumps = [(-0.40, 0.55, 0.30), (-0.18, 0.85, 0.34), (0.08, 1.0, 0.36), (0.30, 0.78, 0.30), (0.46, 0.45, 0.22)]
    for (u, hh, rr) in lumps:                         # dark rim first, then snow: one soft drift, no "ears"
        bx = x + u * w; rw = rr * w; top = y - h * hh
        d.ellipse((bx - rw - 5, top - 5, bx + rw + 5, y + 20), fill=line)
    for (u, hh, rr) in lumps:
        bx = x + u * w; rw = rr * w; top = y - h * hh
        d.ellipse((bx - rw, top, bx + rw, y + 16), fill=shade)
        d.ellipse((bx - rw * 0.92, top + 2, bx + rw * 0.7, y - h * hh * 0.25), fill=snow)
    for _ in range(6):                                # a few sparkles of frost
        sx = x + r0.uniform(-0.4, 0.4) * w; sy = y - r0.uniform(0.2, 0.7) * h
        d.ellipse((sx - 4, sy - 4, sx + 4, sy + 4), fill=(255, 255, 255, 230))
    if burst > 0:                                     # FWUMP: snow flying up
        r = random.Random(seed)
        for _ in range(46):
            a = r.uniform(math.pi * 1.05, math.pi * 1.95); dist = r.uniform(60, 330) * burst; s = r.uniform(6, 18)
            px, py = x + math.cos(a) * dist * 1.3, y - h * 0.8 + math.sin(a) * dist
            d.ellipse((px - s, py - s, px + s, py + s), fill=(232, 238, 255, int(r.uniform(150, 240))))


def spark(fr, p0, p1, k=1.0, lift=230):
    """THE SHARE (canon 2026-12-10): a spark jumps from Ranta's flame along a little arc"""
    d = ImageDraw.Draw(fr, "RGBA")
    pts = []
    for i in range(41):
        u = i / 40 * k
        pts.append((eng.lerp(p0[0], p1[0], u), eng.lerp(p0[1], p1[1], u) - math.sin(u * math.pi) * lift))
    for i in range(len(pts) - 1):
        a = int(220 * (i / len(pts)) ** 0.8)
        d.line((pts[i], pts[i + 1]), fill=(255, 214, 140, a), width=8)
    x, y = pts[-1]
    eng.add_glow(fr, x, y, 150, (255, 200, 120), 0.9)
    lay = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon(eng.star_poly(60, 60, 34, 0.2), fill=(255, 244, 200, 255))
    eng.paste(fr, lay, x - 60, y - 60)


def mallow(fr, x, y, toast=0.0, face=False, s=1.0, rot=0.0):
    col = eng.mix((255, 252, 246), (236, 176, 96), toast)
    w, h = 34 * s * 1.25, 26 * s * 1.25
    lay = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((80 - w, 80 - h, 80 + w, 80 + h), radius=int(14 * s), fill=col + (255,), outline=INK, width=6)
    d.arc((80 - w + 9, 80 - h + 7, 80 + w - 12, 80 + h - 5), 190, 250, fill=(255, 255, 255, 200), width=5)
    if face:
        for side in (-1, 1):
            d.ellipse((80 + side * 13 - 4, 74 - 4, 80 + side * 13 + 4, 74 + 4), fill=(40, 22, 30, 255))
        d.arc((80 - 8, 77, 80 + 8, 90), 20, 160, fill=INK, width=4)
    if abs(rot) > 0.01: lay = lay.rotate(rot, resample=Image.BICUBIC)
    if toast > 0.1: eng.add_glow(fr, x, y, 110, (255, 190, 110), 0.45 * toast)
    eng.paste(fr, lay, x - 80, y - 80)


def steam_heart(fr, t, center=(1450, 430), k=1.0, scale=13):
    """the mug's steam draws a big glowing heart (same heart curve as ep40)"""
    d = ImageDraw.Draw(fr, "RGBA")
    N = 60; cols = [(255, 200, 150), (255, 160, 180), (255, 226, 160)]
    eng.add_glow(fr, center[0], center[1], 520, (255, 170, 150), 0.25 * k)
    for i in range(int(N * k)):
        th = i / N * 2 * math.pi
        hx = 16 * math.sin(th) ** 3; hy = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th))
        x, y = center[0] + hx * scale, center[1] + hy * scale
        r = 11 + 3 * math.sin(i * 1.7)
        eng.add_glow(fr, x, y, r * 5, cols[i % 3], 0.5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 246, 236, 235))


def steam_column(fr, t, x0, y0, x1, y1, n=26):
    d = ImageDraw.Draw(fr, "RGBA")
    for i in range(n):
        u = i / (n - 1)
        x = eng.lerp(x0, x1, u) + math.sin(u * 4 * math.pi + 0.6) * 60 * (1 - u)
        y = eng.lerp(y0, y1, u); r = 10 + 8 * u
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 232, int(150 * (1 - 0.4 * u))))


def wind(fr, x0, y0, n=5, seed=4):
    d = ImageDraw.Draw(fr, "RGBA"); r = random.Random(seed)
    for k in range(n):
        y = y0 + k * 70 + r.uniform(-20, 20); x = x0 + r.uniform(-80, 80); L = r.uniform(220, 380)
        pts = [(x + u * L, y + math.sin(u * 6 + k) * 14) for u in [i / 20 for i in range(21)]]
        d.line(pts, fill=(210, 222, 255, 120), width=6)


# ---------------------------------------------------------------- pages: (draw_fn, camera, t, tint, flake seed)
def p01(fr, t):
    eng.draw_ranta(fr, t, R(x=1150, mouth="smile", lookx=-0.3, looky=-0.5))
def p02(fr, t):
    eng.draw_ranta(fr, t, R(x=1500, mouth="smile", lookx=-1.0, looky=0.35, lean=-0.05))
def p03(fr, t):
    eng.draw_ranta(fr, t, R(x=1170, y=GROUND - 80, squash=1.1, mouth="o", flame=1.6, lean=-0.15, lookx=1.0, looky=0.2))
    draw_mug(fr, t, mug_st(x=MX + 20, y=SIT - 10, rot=0.45, eyes=0, ly=0.0), shadow=False)
def p03f(fr, t): snow_pile(fr, MX + 10, burst=1.0)
def p04(fr, t):
    eng.draw_ranta(fr, t, R(x=1170, mouth="line", lookx=1.0, looky=0.4))
    draw_mug(fr, t, mug_st(x=MX + 20, y=SIT - 10, rot=0.45, eyes=0), shadow=False)
def p04f(fr, t): snow_pile(fr, MX + 10)
def p05(fr, t):
    eng.draw_ranta(fr, t, R(x=1290, y=GROUND - 10, walking=True, walk=1.2, lean=0.1, mouth="line", lookx=1.0, looky=0.4))
    draw_mug(fr, t, mug_st(x=MX + 20, y=SIT - 10, rot=0.45, eyes=0), shadow=False)
def p06(fr, t):
    eng.draw_ranta(fr, t, R(x=1300, mouth="o", lookx=1.0, looky=0.2))
    c = mug_st(x=MX + 20, y=SIT - 30, rot=0.22, eyes=2, sq=0.9, ly=-0.6, lx=0.0)
    draw_mug(fr, t, c, shadow=False)
    d = ImageDraw.Draw(fr, "RGBA")                    # one tiny, weak, cold puff
    for (dx, dy, r, a) in ((10, -300, 16, 170), (34, -330, 11, 120), (52, -352, 7, 80)):
        d.ellipse((MX + dx - r, SIT + dy - r, MX + dx + r, SIT + dy + r), fill=(225, 230, 245, a))
def p07(fr, t):
    eng.draw_ranta(fr, t, R(x=1300, mouth="sad", sad=1.0, flame=0.8, lookx=1.0, looky=0.5, lean=0.06))
    c = mug_st(x=MX + 20, y=SIT - 30, rot=0.22, eyes=0, sq=0.93, tear=0.0)
    draw_mug(fr, t, c, shadow=False); tear(fr, c)
def tear(fr, c, k=0.55):
    """a clear icy tear on the mug's cheek (on top of ep40's pale tear, so it reads on the page)"""
    sx, sy = 1 / c["sq"] ** 0.5, c["sq"]
    dx, dy = -30 * G * sx, (-88 + 6 + 40 * k) * G * sy
    th = c["rot"]; x = c["x"] + dx * math.cos(th) - dy * math.sin(th); y = c["y"] + dx * math.sin(th) + dy * math.cos(th)
    d = ImageDraw.Draw(fr, "RGBA")
    d.polygon([(x, y - 26), (x - 12, y - 2), (x + 12, y - 2)], fill=(200, 232, 255, 255), outline=(80, 120, 190, 255))
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(200, 232, 255, 255), outline=(80, 120, 190, 255), width=4)
    d.line((x - 10, y - 1, x + 10, y - 1), fill=(200, 232, 255, 255), width=5)
    d.ellipse((x - 6, y - 8, x, y - 2), fill=(255, 255, 255, 255))
    eng.add_glow(fr, x, y, 60, (190, 220, 255), 0.5)
def p08(fr, t):
    eng.draw_ranta(fr, t, R(x=1420, mouth="line", lean=0.32, lookx=1.0, looky=0.3, squash=0.94, walking=True, walk=0.4))
    draw_mug(fr, t, mug_st(x=MX + 60, y=SIT, rot=0.12, eyes=1, mouth=2, lx=-1.0, ly=-0.3))
    snow_pile(fr, MX + 290, w=300, h=90, burst=0.35, seed=5)
def p09(fr, t):
    eng.draw_ranta(fr, t, R(x=1300, y=GROUND - 40, mouth="o", flame=1.45, lookx=0.0, looky=-0.8))
    draw_mug(fr, t, mug_st(eyes=1, mouth=0, lx=-1.0, ly=-0.4))
    snow_pile(fr, MX + 330, w=300, h=80)
def p10(fr, t):
    st = R(x=1300, mouth="smile", lean=0.25, lookx=1.0, looky=0.4, flame=0.55, glassb=0.85)
    eng.draw_ranta(fr, t, st)
    draw_mug(fr, t, mug_st(eyes=1, mouth=2, lx=-0.9, ly=-0.8, warm=0.1, frost=0.9))
    tip = eng.flame_tip(st)
    spark(fr, (tip[0] + 10, tip[1] + 30), (MX - 5, SIT - 176 * G - 30), k=1.0, lift=180)
    snow_pile(fr, MX + 330, w=300, h=80)
def p11(fr, t):
    eng.draw_ranta(fr, t, R(x=1300, mouth="smile", flame=0.32, glassb=0.72, lookx=1.0, looky=0.3))
    draw_mug(fr, t, mug_st(eyes=1, mouth=2, lx=-1.0, ly=0.0, warm=0.55, frost=0.45, steam=0.3))
    wind(fr, 820, 640, n=5)
    snow_pile(fr, MX + 330, w=300, h=80)
def p12(fr, t):
    st = R(x=1300, mouth="o", flame=0.32, glassb=0.72, lookx=0.0, looky=-1.0, squash=0.95)
    eng.draw_ranta(fr, t, st)
    tx, ty = eng.flame_tip(st)
    mallow(fr, tx, ty - 6, toast=0.15, rot=8)
    draw_mug(fr, t, mug_st(warm=1.0, frost=0.0, steam=1.0, eyes=1, mouth=2, mal=0.0, lx=-1.0, ly=-1.0))
    snow_pile(fr, MX + 330, w=300, h=80)
    d = ImageDraw.Draw(fr, "RGBA")                    # the jump: three little motion arcs
    for k in range(3):
        d.arc((tx - 60 + k * 70, ty - 150 - k * 20, tx + 260 + k * 40, ty + 120), 200, 250, fill=(255, 240, 220, 120), width=5)
def p13(fr, t):
    st = R(x=1300, y=GROUND - 50, squash=1.06, mouth="grin", flame=0.45, glassb=0.8, lookx=0.6, looky=-0.5)
    eng.draw_ranta(fr, t, st)
    tx, ty = eng.flame_tip(st)
    mallow(fr, tx, ty - 10, toast=1.0, face=True, s=1.25)
    draw_mug(fr, t, mug_st(warm=1.0, frost=0.0, steam=1.0, eyes=2, mouth=1, rot=0.05, mal=0.0, y=SIT - 20))
    snow_pile(fr, MX + 330, w=300, h=80)
def p14(fr, t):
    eng.draw_ranta(fr, t, R(x=1300, mouth="o", flame=0.32, glassb=0.72, lookx=0.3, looky=-1.0))
    draw_mug(fr, t, mug_st(warm=1.0, frost=0.0, steam=0.6, eyes=1, mouth=1, lx=-0.2, ly=-1.0))
    steam_column(fr, t, MX, SIT - 176 * G - 20, 1450, 660)
    steam_heart(fr, t)
    snow_pile(fr, MX + 330, w=300, h=80)
def p15(fr, t):
    st = R(x=1300, mouth="grin", flame=1.35, glassb=1.1, lookx=0.3, looky=-0.6)
    eng.draw_ranta(fr, t, st)
    tx, ty = eng.flame_tip(st)
    eng.add_glow(fr, tx + 30, ty - 120, 260, (255, 210, 140), 0.8)
    d = ImageDraw.Draw(fr, "RGBA")
    for k in range(10):                               # the light's little trail from the sky
        y = ty - 160 - k * 55; x = tx + 40 + k * 18; r = 18 - k * 1.4
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 236, 190, int(230 - k * 20)))
    draw_mug(fr, t, mug_st(warm=1.0, frost=0.0, steam=1.0, eyes=2, mouth=1, lx=-0.9))
    snow_pile(fr, MX + 330, w=300, h=80)
def p16(fr, t):
    eng.draw_hoshi(fr, t, dict(x=760, y=300, R=70, lit=1.0, eyes=1.0, rot=0.1))
    eng.draw_ranta(fr, t, R(x=1300, mouth="grin", flame=1.4, glassb=1.1, lookx=0.0, looky=0.1))
    draw_mug(fr, t, mug_st(warm=1.0, frost=0.0, steam=1.0, eyes=1, mouth=1, lx=-0.3, ly=0.2))
    snow_pile(fr, MX + 330, w=300, h=80)
def cover(fr, t):
    eng.draw_hoshi(fr, t, dict(x=1060, y=330, R=56, lit=1.0, eyes=1.0, rot=0.1))
    eng.draw_ranta(fr, t, R(x=1330, mouth="grin", flame=1.35, glassb=1.08, lookx=0.25, looky=0.1))
    draw_mug(fr, t, mug_st(x=1600, warm=1.0, frost=0.0, steam=1.0, eyes=1, mouth=1, lx=-0.7, ly=-0.2))

def cover_itch(fr, t):          # no Hoshi: the itch thumbnail title sits on that sky
    eng.draw_ranta(fr, t, R(x=1330, mouth="grin", flame=1.35, glassb=1.08, lookx=0.25, looky=0.1))
    draw_mug(fr, t, mug_st(x=1600, warm=1.0, frost=0.0, steam=1.0, eyes=1, mouth=1, lx=-0.7, ly=-0.2))

TWO = (1440, 800, 1.3)        # Ranta + mug, close
PAGES = {
    "p01": (p01, (1280, 720, 1.0), 0.3, COLD, 1, None),
    "p02": (p02, (1150, 760, 1.15), 1.1, None, 2, None),
    "p03": (p03, (1400, 790, 1.3), 2.0, COLD, 3, p03f),
    "p04": (p04, (1420, 820, 1.45), 2.6, COLD, 4, p04f),
    "p05": (p05, (1440, 820, 1.45), 3.3, COLD, 5, p04f),
    "p06": (p06, (1450, 820, 1.45), 4.1, COLD, 6, p04f),
    "p07": (p07, (1450, 820, 1.45), 5.2, COLD, 7, p04f),
    "p08": (p08, (1560, 800, 1.3), 6.0, COLD, 8, None),
    "p09": (p09, TWO, 6.8, None, 9, None),
    "p10": (p10, (1450, 740, 1.3), 7.7, None, 10, None),
    "p11": (p11, (1330, 760, 1.3), 8.5, COLD, 11, None),
    "p12": (p12, (1440, 770, 1.42), 9.4, WARM, 12, None),
    "p13": (p13, (1440, 770, 1.42), 10.3, WARM, 13, None),
    "p14": (p14, (1450, 700, 1.0), 11.1, WARM, 14, None),
    "p15": (p15, (1440, 720, 1.25), 12.0, WARM, 15, None),
    "p16": (p16, (1280, 720, 1.05), 13.2, WARM, 16, None),
}


def main():
    args = sys.argv[1:]; preset = "standard"
    if "--preset" in args:
        i = args.index("--preset"); preset = args[i + 1]; del args[i:i + 2]
    out_w = PRESETS[preset]
    s = Still(seed=3, snow=True, egg=EGG)
    todo = args or list(PAGES) + ["cover", "cover_wide", "itch"]
    for name in todo:
        if name == "cover":            # portrait cover art (1600x1792 lower part of a 1600x2560 cover)
            im = s.render(cover, cam=(1450, 720, 1.0), out_w=min(out_w, 1600) if preset != "max" else 1600, t=0.7,
                          tint=WARM, flake_seed=40, aspect=1600 / 1792)
        elif name == "cover_wide":     # landscape cover for the fixed-layout book (2048x1536, art below a 30% title band)
            im = s.render(cover, cam=(1450, 760, 1.12), out_w=out_w, t=0.7, tint=WARM, flake_seed=42, aspect=2048 / 1075)
        elif name == "itch":
            im = s.render(cover_itch, cam=(1450, 590, 1.25), out_w=1260, t=0.7, tint=WARM, flake_seed=41, aspect=630 / 500)
        else:
            fn, cam, t, tint, fs, front = PAGES[name]
            im = s.render(fn, cam=cam, out_w=out_w, t=t, tint=tint, flake_seed=fs, front=front)
        im.save(os.path.join(HERE, f"{name}.png")); print("wrote", name, im.size)


if __name__ == "__main__":
    main()
