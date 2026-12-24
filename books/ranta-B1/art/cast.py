"""ranta-B1 cast: Ranta's canon partners, drawn ONLY by their episode code (never redrawn here).

mug (ep40), mitten (ep42), cookie (ep44), bun (ep48), teapot (ep55), little tree (ep57), Hoshi + Ranta (engine).
Each helper builds the episode's own state dict (same keys as the episode's *_state(t)) with a position and a mood,
then calls the episode's draw function. Partner faces use the episode's own expression codes.
Mood shorthand: "cold" (frosty, sad), "o" (surprised), "happy" (warm, happy eyes), "warm" (warm, open eyes, smile).
"""
import importlib.util, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from ranta_still import eng, GROUND          # noqa: E402
import ep42, ep44, ep48, ep55, ep57           # noqa: E402  canon partners
from PIL import Image, ImageDraw              # noqa: E402

_spec = importlib.util.spec_from_file_location("a1art", os.path.join(HERE, "..", "..", "ranta-A1", "art", "make_art.py"))
A1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(A1)   # mug wrapper, spark, mallow, snow pile (ranta-A1)

INK = (58, 36, 40, 255)
PT = 1.0          # partner clock: far from every episode's fixed blink times


def R(x=1250, **kw):
    st = eng.ranta(x=x); st.update(kw); return st


def ranta(fr, t, **kw):
    st = R(**kw); eng.draw_ranta(fr, t, st); return st


def shadow(fr, x, w=130, a=100):
    ImageDraw.Draw(fr, "RGBA").ellipse((x - w, GROUND - 10, x + w, GROUND + 14), fill=(5, 0, 15, a))


# ---------------------------------------------------------------- mug (ep40 via ranta-A1 wrapper)
def mug(fr, t, x, mood="warm", **kw):
    base = {"cold": dict(warm=0.0, frost=1.0, eyes=1, mouth=0, steam=0.0),
            "o": dict(warm=1.0, frost=0.0, eyes=1, mouth=1, steam=0.6),
            "happy": dict(warm=1.0, frost=0.0, eyes=2, mouth=1, steam=1.0),
            "warm": dict(warm=1.0, frost=0.0, eyes=1, mouth=2, steam=1.0)}[mood]
    base.update(x=x, y=A1.SIT); base.update(kw)
    c = A1.mug_st(**base); A1.draw_mug(fr, t, c); return c


# ---------------------------------------------------------------- mitten (ep42)
def mitten(fr, t, x, mood="warm", y=None, flip=1, **kw):
    c = dict(x=x, y=y or ep42.SIT_Y, sq=1.0, warm=1.0, frost=0.0, eyes=1, mouth=0, lx=-0.4, ly=0.0, tear=0.0, rot=0.0,
             thumb=200.0, scale=1.0, vis=1.0, heart=1.0)
    c.update({"cold": dict(warm=0.0, frost=1.0, eyes=1, mouth=0, heart=0.0, lx=-0.6, ly=0.3),
              "o": dict(eyes=1, mouth=1), "happy": dict(eyes=2, mouth=1), "warm": dict(eyes=1, mouth=1)}[mood])
    c.update(kw)
    cx, cy = c["x"], c["y"] - 95 * ep42.M * c["scale"]
    if c["warm"] > 0.02: eng.add_glow(fr, cx, cy, 360 * c["scale"] * (0.5 + 0.5 * c["warm"]), (255, 150, 130), 0.32 * c["warm"])
    if c["frost"] > 0.05: eng.add_glow(fr, cx, cy, 240, (160, 190, 255), 0.2 * c["frost"])
    if c["y"] > GROUND - 60: shadow(fr, c["x"], 90, 110)
    ep42.draw_mitten(fr, PT, c, flip=flip, blinks=[]); return c


# ---------------------------------------------------------------- cookie (ep44)
def cookie(fr, t, x, mood="warm", **kw):
    c = dict(x=x, lift=0.0, rot=0.0, warm=1.0, eyes=1, mouth=0, lx=-0.6, ly=0.0, shiver=0.0, sq=1.0,
             arms=0.0, button=True, legs=0.0, run=0.0)
    c.update({"cold": dict(warm=0.0, eyes=1, mouth=-1, shiver=1.0, button=False), "o": dict(eyes=1, mouth=1),
              "happy": dict(eyes=2, mouth=0, arms=1.0), "warm": dict(eyes=1, mouth=0)}[mood])
    c.update(kw)
    if c["warm"] > 0.02: eng.add_glow(fr, c["x"], GROUND - 150 - c["lift"], 300, (255, 170, 110), 0.35 * c["warm"])
    if c["lift"] < 120: shadow(fr, c["x"], 80, int(100 * (1 - c["lift"] / 200)))
    ep44.draw_cookie(fr, PT + t * 0.001, c); return c


# ---------------------------------------------------------------- bun (ep48)
def bun(fr, t, x, mood="warm", **kw):
    b = dict(x=x, y=GROUND, sq=1.0, lit=1.0, puff=0.0, eyes="open", mouth="smile", lx=-0.8, ly=-0.2, shiver=0.0, cheek=0.0)
    b.update({"cold": dict(lit=0.0, sq=0.86, mouth="sad", shiver=1.0, lx=-0.8, ly=-0.4), "o": dict(mouth="o"),
              "happy": dict(eyes="happy", mouth="smile", cheek=1.0), "warm": dict()}[mood])
    b.update(kw)
    shadow(fr, b["x"], 140, 90)
    ep48.draw_bun(fr, PT, b); return b


def bun_top(b): return ep48.bun_top(b)


# ---------------------------------------------------------------- teapot (ep55; its position is a module global)
def teapot(fr, t, x, mood="warm", **kw):
    ep55.TX = x
    f = dict(eyes="open", mouth="smile", lx=-0.6, ly=0.0, shiver=0.0, cheek=0.0)
    c = dict(warm=1.0, puff=0.0, lid=0.0, dy=0.0, rot=0.0, sqy=1.0, f=f)
    m = {"cold": (dict(warm=0.0), dict(mouth="sad", shiver=1.0)), "o": ({}, dict(mouth="o")),
         "happy": ({}, dict(eyes="happy", mouth="grin", cheek=1.0)), "warm": ({}, {}),
         "puff": (dict(puff=1.2), dict(eyes="closed", mouth="line", cheek=1.0))}[mood]
    c.update(m[0]); f.update(m[1])
    f.update(kw.pop("face", {})); c.update(kw)
    shadow(fr, x, 150, 90)
    ep55.draw_teapot(fr, PT, c); return c


def spout(x): return (x - 212 * ep55.TS, ep55.TY - 78 * ep55.TS)


# ---------------------------------------------------------------- little tree (ep57; position is a module global)
def tree(fr, t, x, mood="warm", lights=0, **kw):
    """lights: 0 = dark bulbs, n = first n bulbs on, -1 = all on (uses the episode's own light timing)"""
    ep57.TX = x
    f = dict(eyes="open", mouth="smile", lx=-0.6, ly=0.0, cheek=0.0)
    c = dict(rot=0.0, sqy=1.0, dy=0.0, shiver=0.0, warm=1.0, f=f)
    m = {"cold": (dict(warm=0.0, shiver=1.0), dict(mouth="sad")), "o": ({}, dict(mouth="o")),
         "happy": ({}, dict(eyes="happy", mouth="grin", cheek=1.0)), "warm": ({}, {}),
         "snowy": (dict(warm=0.3), dict(mouth="smile"))}[mood]
    c.update(m[0]); f.update(m[1])
    f.update(kw.pop("face", {})); c.update(kw)
    shadow(fr, x, 170, 90)
    tt = PT
    if lights:
        n = len(ep57.LIGHTS) if lights < 0 else lights
        tt = ep57.LIT0 + (n - 1) * ep57.LIGHT_DT + 0.09
        for b0 in (3.5, 7.2, 13.2, 16.3):            # never land on one of the tree's blinks
            if b0 - 0.05 <= tt < b0 + 0.2: tt = b0 + 0.2
    ep57.draw_tree(fr, tt, c); return c


def hoshi(fr, t, x, y, R=60, lit=1.0, eyes=1.0, rot=0.1):
    eng.draw_hoshi(fr, t, dict(x=x, y=y, R=R, lit=lit, eyes=eyes, rot=rot))


# ---------------------------------------------------------------- comic marks (Ranta style, drawn in canvas space)
def bang(fr, x, y, s=1.0, col=(255, 236, 170, 255)):
    """! mark"""
    d = ImageDraw.Draw(fr, "RGBA")
    d.rounded_rectangle((x - 14 * s, y - 70 * s, x + 14 * s, y + 10 * s), radius=int(12 * s), fill=col, outline=INK, width=int(6 * s))
    d.ellipse((x - 15 * s, y + 24 * s, x + 15 * s, y + 54 * s), fill=col, outline=INK, width=int(6 * s))


def ask(fr, x, y, s=1.0, col=(255, 236, 170, 255)):
    """? mark (drawn as a thick hook + dot)"""
    d = ImageDraw.Draw(fr, "RGBA")
    for w, c in ((34 * s, INK), (20 * s, col)):
        d.arc((x - 34 * s, y - 80 * s, x + 34 * s, y - 12 * s), 180, 400, fill=c, width=int(w))
        d.line((x + 4 * s, y - 20 * s, x, y + 8 * s), fill=c, width=int(w))
    d.ellipse((x - 15 * s, y + 24 * s, x + 15 * s, y + 54 * s), fill=col, outline=INK, width=int(6 * s))


def dots(fr, x, y, s=1.0, col=(255, 244, 220, 255)):
    """... (silent stare)"""
    d = ImageDraw.Draw(fr, "RGBA")
    for k in range(3):
        cx = x + (k - 1) * 46 * s
        d.ellipse((cx - 13 * s, y - 13 * s, cx + 13 * s, y + 13 * s), fill=col, outline=INK, width=int(5 * s))


def sweat(fr, x, y, s=1.0):
    d = ImageDraw.Draw(fr, "RGBA")
    d.polygon([(x, y - 34 * s), (x - 16 * s, y), (x + 16 * s, y)], fill=(190, 226, 255, 255))
    d.ellipse((x - 17 * s, y - 14 * s, x + 17 * s, y + 20 * s), fill=(190, 226, 255, 255), outline=(70, 110, 170, 255), width=int(4 * s))
    d.line((x - 1, y - 34 * s, x - 16 * s, y - 2 * s), fill=(70, 110, 170, 255), width=int(4 * s))
    d.line((x + 1, y - 34 * s, x + 16 * s, y - 2 * s), fill=(70, 110, 170, 255), width=int(4 * s))
    d.ellipse((x - 8 * s, y - 6 * s, x - 1 * s, y + 2 * s), fill=(255, 255, 255, 255))


def heart(fr, x, y, s=1.0, col=(255, 120, 140)):
    eng.add_glow(fr, x, y, 90 * s, col, 0.5)
    d = ImageDraw.Draw(fr, "RGBA"); pts = []
    for i in range(40):
        th = i / 40 * 2 * math.pi
        hx = 16 * math.sin(th) ** 3; hy = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th))
        pts.append((x + hx * 2.6 * s, y + hy * 2.6 * s))
    d.polygon(pts, fill=col + (255,), outline=INK); d.line(pts + [pts[0]], fill=INK, width=int(5 * s))


def motion(fr, x, y, n=3, L=90, ang=-90, gap=40, col=(255, 244, 220, 170), w=7):
    """speed / jump lines"""
    d = ImageDraw.Draw(fr, "RGBA"); a = math.radians(ang); px, py = -math.sin(a), math.cos(a)
    for k in range(n):
        o = (k - (n - 1) / 2) * gap; sx, sy = x + px * o, y + py * o
        d.line((sx, sy, sx + math.cos(a) * L, sy + math.sin(a) * L), fill=col, width=w)


def burst(fr, x, y, r0=110, r1=180, n=10, col=(255, 236, 170, 220), w=8):
    """surprise lines around a point"""
    d = ImageDraw.Draw(fr, "RGBA")
    for k in range(n):
        a = k / n * 2 * math.pi + 0.3
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1), fill=col, width=w)


def puff_cloud(fr, x, y, w=520, h=340, seed=3, a=245):
    """a big round steam cloud (white, soft ink rim)"""
    import random
    r = random.Random(seed); d = ImageDraw.Draw(fr, "RGBA")
    blobs = [(x + r.uniform(-0.5, 0.5) * w, y + r.uniform(-0.45, 0.45) * h, r.uniform(0.28, 0.4) * min(w, h * 1.4)) for _ in range(14)]
    for bx, by, br in blobs: d.ellipse((bx - br - 6, by - br - 6, bx + br + 6, by + br + 6), fill=(170, 160, 190, a))
    for bx, by, br in blobs: d.ellipse((bx - br, by - br, bx + br, by + br), fill=(250, 248, 255, a))
    for bx, by, br in blobs[:5]: d.arc((bx - br * 0.7, by - br * 0.7, bx + br * 0.5, by + br * 0.5), 200, 250, fill=(255, 255, 255, 255), width=8)


def snow_hat(fr, st, k=1.0, melt=0.0):
    """a lump of snow sitting on Ranta's head down to his eyes, the flame poking out (canon ep57 joke)"""
    d = ImageDraw.Draw(fr, "RGBA"); sc = st["sc"]; X, Y = st["x"], st["y"]
    top = Y - 390 * sc; bot = Y - 244 * sc + 30 * melt * sc
    snow, rim = (232, 238, 255, 255), (130, 136, 180, 255)
    for (u, v, r) in ((-0.9, 0.55, 0.55), (-0.35, 0.2, 0.62), (0.3, 0.25, 0.6), (0.85, 0.6, 0.5), (0.0, 0.75, 0.75)):
        cx = X + u * 120 * sc; cy = eng.lerp(top, bot, v); rr = r * 110 * sc * k
        d.ellipse((cx - rr - 6, cy - rr * 0.8 - 6, cx + rr + 6, cy + rr * 0.8 + 6), fill=rim)
    for (u, v, r) in ((-0.9, 0.55, 0.55), (-0.35, 0.2, 0.62), (0.3, 0.25, 0.6), (0.85, 0.6, 0.5), (0.0, 0.75, 0.75)):
        cx = X + u * 120 * sc; cy = eng.lerp(top, bot, v); rr = r * 110 * sc * k
        d.ellipse((cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8), fill=snow)
    for i in range(3):                     # drips
        dx = X + (-125 + i * 125) * sc + (0 if i != 1 else 400); dy = bot + 10 * sc
        if i == 1: continue
        d.ellipse((dx - 10, dy - 6, dx + 10, dy + 22), fill=(200, 226, 255, 230), outline=rim, width=3)


def steam_puffs(fr, x, y, n=4, s=1.0, a=200):
    d = ImageDraw.Draw(fr, "RGBA")
    for k in range(n):
        r = (18 + 8 * k) * s; cx = x + math.sin(k * 1.7) * 30 * s; cy = y - k * 60 * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 240, 252, int(a * (1 - k / (n + 1)))))
