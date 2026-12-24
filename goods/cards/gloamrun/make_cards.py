"""Gloamrun printable cards (X24) - Rook and the Hush drawn ONLY by the canonical film engine
TheHush/film_kit/gloamrun_engine.py (draw_rook / draw_hush, the same calls the films use; 12 canon poses, geometry untouched),
through the LINE sticker pipeline goods/line/gloamrun/make_stickers.py (Stage + prop library), so cards, stickers and emoji share one look.
Each card is a Stage at sc = 6 k (Rook ~1800 px tall at standard), so presets re-draw instead of upscaling.
Background: the last train's night - deep blue sky, stars, moon, a station platform with a brass edge and the rail.
Words: simple English (G.check_english); the greeting is the card's, the inside lines are in Rook's voice (CANON lines:
"All aboard!", "We made it!", "Lights on.", "This way!"). The Hush never speaks (no words near it).
Needs the TheHush repo cloned next to TremenVR.  Usage: python3 make_cards.py [--preset draft|standard|max]   (or ../build.py)
"""
import os, sys, math, random
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "gloamrun"))
import cardlib as C
import make_stickers as M
G = M.G
G.add_glow = lambda *a, **k: None
INK, BRASS, PALE, SIGNAL, TIE = M.INK, M.BRASS, M.PALE, M.SIGNAL, M.TIE

ID, NAME = "gloamrun", "Rook & the Hush"
FONT = G.FONT_BLACK
ACCENT = (52, 58, 110)
STYLE = dict(font=FONT, fill=BRASS, stroke=INK, halo=(236, 232, 220), ground=0.87, max_text=0.17)

def scene(k, props=None, behind=None, **rook):
    sc = 6.0 * k
    w, h = int(1000 * sc), int(640 * sc)
    st = M.Stage(sc=sc, w=w, h=h, fx=w // 2, fy=h - int(8 * sc))
    if behind: behind(st)
    st.rook(**rook)
    if props: props(st)
    return st.img

def seq(*fs):
    return lambda st: [f(st) for f in fs]

def hush_behind(st):
    """the Hush peeks over Rook's shoulder from behind (protective, silent; never attacked, never speaks)"""
    hh = M.hush_img(hand="shh", eye=1.0, fade=0.12, sc=st.sc * 0.5)
    x, y = st.P(-175, -470)
    st.img.alpha_composite(hh, (int(x - hh.width / 2), int(y)))

CARDS = [
 dict(id="01_thank_you", lines=["Thank", "you!"], style=dict(fill=TIE), inside=["Thank you.", "I mean it."],
      art=lambda k: scene(k, pose="down", look=0.4, blink=1.0,
          props=seq(lambda s: M.heart(s, 135, -310, 38), lambda s: M.heart(s, -150, -250, 26), lambda s: M.heart(s, 190, -180, 20)))),
 dict(id="02_happy_birthday", lines=["Happy", "Birthday!"], inside=["Happy birthday!", "Full steam ahead!"],
      art=lambda k: scene(k, pose="celebrate", look=0.3, beak=0.8,
          props=seq(lambda s: M.cake(s, 190, 0, 1.4), lambda s: M.sparkle(s, -170, -300, 26), lambda s: M.star(s, 160, -330, 22, PALE)))),
 dict(id="03_congrats", lines=["Congrats!"], style=dict(fill=(255, 170, 60)), inside=["You made it!", "I knew you would."],
      art=lambda k: scene(k, pose="spread", look=0.1, beak=0.8, eye=1.6,
          props=seq(lambda s: M.lines_burst(s, 0, -200, 190, 250, n=9, a0=-170, a1=-10, col=BRASS, w=7),
                    lambda s: M.star(s, -200, -320, 26), lambda s: M.star(s, 210, -300, 22, PALE)))),
 dict(id="04_good_luck", lines=["Good", "luck!"], style=dict(fill=(120, 220, 160)), inside=["This way!", "You can do it."],
      art=lambda k: scene(k, pose="point", look=0.5, beak=0.5,
          props=seq(lambda s: M.star(s, 230, -300, 30), lambda s: M.sparkle(s, 170, -210, 18)))),
 dict(id="05_take_care", lines=["Take", "care"], style=dict(fill=(157, 190, 255)), inside=["Rest well.", "We keep watch."],
      art=lambda k: scene(k, behind=hush_behind, pose="shh", look=0.2, eye=1.0,
          props=seq(lambda s: M.sparkle(s, 200, -300, 22, PALE), lambda s: M.sparkle(s, 250, -200, 14, PALE)))),
 dict(id="06_happy_holidays", lines=["Happy", "Holidays!"], style=dict(fill=TIE), inside=["Happy holidays!", "Lights on."],
      art=lambda k: scene(k, pose="celebrate", look=0.2, beak=0.7,
          props=seq(lambda s: M.star(s, -160, -330, 34), lambda s: M.star(s, 170, -300, 26, PALE), lambda s: M.sparkle(s, 230, -190, 16)))),
 dict(id="07_happy_new_year", lines=["Happy", "New Year!"], style=dict(fill=(255, 170, 60)), inside=["A new sun.", "A new year."],
      art=lambda k: scene(k, pose="wave", look=0.2, beak=0.6, behind=lambda s: M.sun(s, 0, 4, 150))),
 dict(id="08_all_aboard", lines=["All", "aboard!"], inside=["See you on", "the last train!"],
      art=lambda k: scene(k, pose="wave", look=0.3, beak=0.6,
          props=seq(lambda s: M.ticket(s, 175, -120, 1.3, -0.25), lambda s: M.sparkle(s, -160, -300, 20)))),
]
for c in CARDS:
    for t in c["lines"] + c["inside"]: G.check_english(t)
TAG_ARTS = [c["art"] for c in CARDS]

def icon(k):
    return scene(k * 0.5, pose="wave", look=0.25, beak=0.4)

def bg(W, H, bleed, dpi):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    top, bot = (14, 18, 44), (48, 54, 104)
    for y in range(H):
        t = y / max(1, H - 1); d.line((0, y, W, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)))
    s = min(W, H) / 1000
    rr = random.Random(21)
    for _ in range(int(90 * W * H / 1.6e6 / max(1, s * s)) + 30):
        x, y = rr.uniform(0, W), rr.uniform(0, H * 0.75); r = rr.uniform(1.0, 2.8) * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 226, 255))
    # moon, upper left (pale, ink rim)
    mx, my, mr = (W * 0.08 + 40 * s, H * 0.14 + 30 * s, 46 * s) if W > H else (W * 0.86, H * 0.36, 40 * s)
    d.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(236, 232, 210), outline=INK, width=max(1, int(4 * s)))
    d.ellipse((mx - mr * .2, my - mr * .9, mx + mr * 1.1, my + mr * .5), fill=top)
    gy = int(bleed + (H - 2 * bleed) * STYLE["ground"])
    # far hills + a lit signal post silhouette line
    pts = [(0, gy)]
    for i in range(0, 41):
        x = W * i / 40; pts.append((x, gy - (40 + 30 * math.sin(i * 0.7) + 18 * math.sin(i * 1.9)) * s))
    pts.append((W, gy)); d.polygon(pts, fill=(30, 34, 70))
    # platform: slate with brass edge, rail below
    d.rectangle((0, gy, W, H), fill=(40, 42, 62))
    d.rectangle((0, gy - 3 * s, W, gy + 9 * s), fill=INK)
    d.rectangle((0, gy + 2 * s, W, gy + 7 * s), fill=BRASS)
    for xx in range(0, int(W / (90 * s)) + 2):
        x = xx * 90 * s; d.line((x, gy + 9 * s, x - 20 * s, H), fill=(34, 36, 54), width=max(1, int(3 * s)))
    return img

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=C.PRESETS); a = ap.parse_args()
    C.build_ip(sys.modules[__name__], HERE, a.preset)
