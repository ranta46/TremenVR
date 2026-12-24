"""Ranta printable cards (X24) - Ranta drawn ONLY by the canonical ranta_engine.draw_ranta / draw_hoshi
(through goods/pod/ranta/make_pod.py, which only enlarges the engine's working layer for print sizes; geometry untouched).
Props (cake, mug, gift, hearts, THE SHARE spark, the studio paper lantern) = goods/line/ranta/make_stickers.py drawing code.
Scenes are written in the LINE sticker coordinate space (Ranta feet at FX, FY; sc 1.25) and drawn at u x that size,
so every preset re-draws the vectors (no upscaling). Background: Ranta's night rooftop (CANON: stories happen at night on a roof).
Words: simple English (E.check_english). Ranta never speaks, so the words are the card's greeting, not his line.
Usage: python3 make_cards.py [--preset draft|standard|max]   (or ../build.py)
"""
import os, sys, math, random
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pod", "ranta"))
import cardlib as C
import make_pod as POD                     # patched engine (bigger working layer) + sticker props module
E, M = POD.E, POD.M
INK, ORANGE, GOLD, PINK, BLUE, GREEN = M.INK, M.ORANGE, M.GOLD, M.PINK, M.BLUE, M.GREEN
FX, FY = M.FX, M.FY

ID, NAME = "ranta", "Ranta"
FONT = M.FB
ACCENT = (232, 120, 40)
STYLE = dict(font=FONT, fill=GOLD, stroke=INK, halo=(255, 243, 224), ground=0.86, max_text=0.17)

# ------------------------------------------------------------------ scene in sticker space
X0, Y0, X1, Y1 = 230, 330, 1470, FY + 4          # region of the sticker canvas that holds Ranta + props
def scene(k, st, front=None, back=None):
    u = 3.0 * k                                    # k=1 -> Ranta ~1840 px tall
    W, H = int((X1 - X0) * u), int((Y1 - Y0) * u)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    T = lambda x, y: ((x - X0) * u, (y - Y0) * u)
    if back: back(img, T, u)
    kw = dict(st); x, y = T(kw.pop("x", FX), kw.pop("y", FY))
    E.draw_ranta(img, 0.35, E.ranta(x=x, y=y, sc=1.25 * u, **kw), shadow=False)
    if front: front(ImageDraw.Draw(img), img, T, u)
    return warm_glass(img)

def warm_glass(img):
    """Ranta's see-through glass (enclosed soft alpha) -> lit warm glass, so he reads as a glowing lantern on the
    night background and on paper (same rule as POD print_safe step 1, warmer tone). Engine geometry untouched."""
    import numpy as np
    from scipy import ndimage
    img = C.trim(img)                                  # memory: work on the art bbox only (max preset ~40 MP)
    a8 = np.array(img.getchannel("A"))
    solid = ndimage.binary_fill_holes(ndimage.binary_closing(a8 > 127, iterations=6))
    enc = ndimage.binary_erosion(solid, iterations=3) & (a8 < 245)
    if not enc.any(): return img
    rgba = np.array(img)
    al = a8[enc].astype(np.float32)[:, None] / 255
    rgba[enc, :3] = np.clip(rgba[enc, :3] * al + np.array(GLASS, np.float32) * (1 - al), 0, 255).astype(np.uint8)
    rgba[enc, 3] = 255
    return Image.fromarray(rgba, "RGBA")
GLASS = (255, 236, 196)
PULL = 0.78                                        # props pulled toward Ranta (x) so he is bigger on narrow cards
def px_(x): return FX + (x - FX) * PULL

def hoshi(img, T, u, x, y, R, eyes=1.0, rot=-0.15):
    X, Y = T(px_(x), y); E.draw_hoshi(img, 0, dict(x=X, y=Y, R=R * u, lit=1.0, eyes=eyes, rot=rot))

def confetti(d, T, u, cx, cy, r, n=26, seed=3, avoid=(620, 1080)):
    rr = random.Random(seed)
    for _ in range(n):
        a = rr.uniform(0, 2 * math.pi); dist = rr.uniform(.45, 1) * r
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a) * .7
        if avoid[0] < x < avoid[1] and y > FY - 780: continue
        c = rr.choice([PINK, GOLD, BLUE, GREEN, ORANGE]); s = rr.uniform(14, 24) * u; rot = rr.uniform(0, math.pi)
        X, Y = T(px_(x), y)
        pts = [(X + s * math.cos(rot + q * math.pi / 2) * (1 if q % 2 == 0 else .45), Y + s * math.sin(rot + q * math.pi / 2) * (1 if q % 2 == 0 else .45)) for q in range(4)]
        d.polygon(pts, fill=c + (255,), outline=INK + (255,))

def P(fn, *a, **kw):
    """call a sticker prop with (x, y, size) in sticker space"""
    def f(d, img, T, u):
        x, y = T(px_(a[0]), a[1]); fn(d, x, y, a[2] * u, *a[3:], **kw)
    return f

def seq(*fs):
    def f(d, img, T, u):
        for g in fs: g(d, img, T, u)
    return f

def burst(cx, cy, r0, r1, n, a0, a1, w=16):
    def f(d, img, T, u):
        X, Y = T(cx, cy); M.lines_burst(d, X, Y, r0 * u, r1 * u, n=n, a0=a0, a1=a1, w=int(w * u))
    return f

def lantern(x, s):
    def f(d, img, T, u):
        X, Y = T(px_(x), FY); M.paper_lantern(d, X, Y, s * u)
    return f

# ------------------------------------------------------------------ the 8 cards
CARDS = [
 dict(id="01_thank_you", lines=["Thank", "you!"], style=dict(fill=PINK), inside=["Thank you", "so much!"],
      art=lambda k: scene(k, dict(mouth="smile", blink=1.0, squash=0.92, lean=0.15),
          front=seq(P(M.heart, 1180, 640, 75, PINK, .3), P(M.heart, 1290, 820, 50, PINK, .5), P(M.heart, 470, 700, 55, PINK, -.3)))),
 dict(id="02_happy_birthday", lines=["Happy", "Birthday!"], inside=["Have a very", "happy birthday!"],
      art=lambda k: scene(k, dict(mouth="grin", flame=1.3, lookx=0.6, looky=0.1, x=FX - 170),
          front=seq(P(M.cake, 1190, FY, 190), lambda d, img, T, u: confetti(d, T, u, 900, 640, 430, avoid=(450, 900))))),
 dict(id="03_congrats", lines=["Congrats!"], style=dict(fill=ORANGE), inside=["Well done!", "I am so happy", "for you."],
      art=lambda k: scene(k, dict(mouth="grin", flame=1.65, squash=1.1, y=FY - 80, blink=1.0),
          front=seq(burst(FX, FY - 520, 430, 540, 9, 195, 345), lambda d, img, T, u: confetti(d, T, u, FX, FY - 600, 380, n=30)))),
 dict(id="04_good_luck", lines=["Good", "luck!"], style=dict(fill=GREEN), inside=["You can do it!"],
      art=lambda k: scene(k, dict(mouth="grin", flame=1.2, looky=-0.35, lookx=0.35, lean=0.08),
          back=lambda img, T, u: hoshi(img, T, u, 1250, 560, 130),
          front=seq(P(M.sparkle, 470, 620, 60), P(M.sparkle, 1330, 840, 40), P(M.sparkle, 560, 450, 32)))),
 dict(id="05_take_care", lines=["Take", "care"], style=dict(fill=PINK), inside=["Take care,", "and rest well."],
      art=lambda k: scene(k, dict(mouth="smile", blink=1.0, flame=0.95, x=FX - 220),
          front=seq(P(M.mug, 1250, FY, 230), P(M.heart, 1010, 640, 55, PINK, .3)))),
 dict(id="06_happy_holidays", lines=["Happy", "Holidays!"], style=dict(fill=(150, 200, 255)), inside=["Happy holidays!", "Stay warm."],
      art=lambda k: scene(k, dict(mouth="grin", flame=1.25, lookx=0.55, looky=0.15, x=FX - 200),
          front=seq(P(M.gift, 1230, FY, 150), P(M.snowflake, 430, 600, 55), P(M.snowflake, 1290, 560, 45), P(M.snowflake, 1000, 470, 32)))),
 dict(id="07_happy_new_year", lines=["Happy", "New Year!"], inside=["Have a bright", "new year!"],
      art=lambda k: scene(k, dict(mouth="grin", flame=1.4, looky=-0.45, lookx=-0.3),
          back=lambda img, T, u: hoshi(img, T, u, 430, 540, 120, rot=0.15),
          front=seq(P(M.sparkle, 1230, 520, 70), P(M.sparkle, 1330, 780, 40), P(M.sparkle, 1050, 400, 34), P(M.sparkle, 300, 880, 30)))),
 dict(id="08_glow_on", lines=["Glow on."], inside=["Thinking of you.", "Glow on!"],
      art=lambda k: scene(k, dict(mouth="grin", flame=1.4, glassb=1.05),
          front=seq(P(M.sparkle, 480, 640, 55), P(M.sparkle, 1230, 600, 45), P(M.spark, 1110, 840, 60), lantern(1220, 4.2)))),
]
for c in CARDS:
    for t in c["lines"] + c["inside"]: E.check_english(t)
TAG_ARTS = [c["art"] for c in CARDS]
INK = INK

def icon(k):
    return scene(k * 0.5, dict(mouth="smile", flame=1.1, looky=-0.1), front=lantern(1180, 4.2))

# ------------------------------------------------------------------ background: night rooftop
def bg(W, H, bleed, dpi):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    top, bot = (30, 36, 86), (86, 64, 128)
    for y in range(H):
        t = y / max(1, H - 1); d.line((0, y, W, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)))
    s = min(W, H) / 1000
    rr = random.Random(11)
    for _ in range(int(70 * W * H / 1.6e6 / max(1, s * s)) + 25):           # stars: dots + a few sparkles
        x, y = rr.uniform(0, W), rr.uniform(0, H * 0.7); r = rr.uniform(1.2, 3.2) * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 200))
    for _ in range(7):
        x, y = rr.uniform(0.05, 0.95) * W, rr.uniform(0.05, 0.55) * H
        M.sparkle(d, x, y, rr.uniform(10, 18) * s, (255, 226, 150))
    gy = int(bleed + (H - 2 * bleed) * STYLE["ground"])
    # far rooftops (silhouettes) + one lit window each
    x = -rr.uniform(0, 80) * s
    while x < W:
        w = rr.uniform(110, 220) * s; h = rr.uniform(50, 150) * s
        d.rectangle((x, gy - h, x + w, gy), fill=(44, 40, 88))
        if rr.random() < 0.7:
            wx, wy = x + w * rr.uniform(.2, .7), gy - h * rr.uniform(.4, .75)
            d.rectangle((wx, wy, wx + 14 * s, wy + 18 * s), fill=(255, 200, 110))
        x += w + rr.uniform(10, 60) * s
    # Ranta's roof: plum tiles with an ink edge
    d.rectangle((0, gy, W, H), fill=(92, 58, 86))
    d.rectangle((0, gy - 3 * s, W, gy + 7 * s), fill=INK)
    for row in range(1, 6):
        y = gy + row * 26 * s
        off = (row % 2) * 30 * s
        for xx in range(-1, int(W / (60 * s)) + 2):
            cx = xx * 60 * s + off
            d.arc((cx - 30 * s, y - 26 * s, cx + 30 * s, y + 6 * s), 20, 160, fill=(70, 42, 66), width=max(1, int(3 * s)))
    return img

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=C.PRESETS); a = ap.parse_args()
    C.build_ip(sys.modules[__name__], HERE, a.preset)
