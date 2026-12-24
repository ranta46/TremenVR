"""Plink printable cards (X24) - Plink drawn ONLY by the canonical cairo geometry in goods/line/plink/make_stickers.py
(= paintparade ip/plink_draw.py = index.html plinkDraw). The card scenes ARE the LINE sticker scenes (same Plink states,
props and backs/fronts) without their words, re-rendered as vectors at u x size, so every preset is a true re-draw.
Background: parade paper (cream, soft paint splats + loose pixels, a parade floor line); light, cheap on home-printer ink.
Words: simple English, Fredoka Bold (the game's font), M.check_english. Never the Grey (PLINK.md: Plink cards are all colour).
Usage: python3 make_cards.py [--preset draft|standard|max]   (or ../build.py)
"""
import os, sys, math, random
import cairocffi as cairo
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "plink"))
import cardlib as C
import make_stickers as M

ID, NAME = "plink", "Plink"
FONT = M.FONT
INK = M.INK8
ACCENT = M.c8(M.PINK)
c8 = M.c8
STYLE = dict(font=FONT, fill=c8(M.ORANGE), stroke=INK, halo=(255, 255, 255), ground=0.88, max_text=0.18, sw=0.075)   # Fredoka: thinner stroke keeps the P/o counters open

def surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); return s, c

def scene(name, k, **over):
    """the LINE sticker scene `name` without words, vector re-render at u = 2 k (k=1 -> Plink ~1800 px tall)"""
    sp = next(s for s in M.SPECS if s["name"] == name)
    u = 2.0 * k
    s, c = surface(int(M.CW * u), int((M.CH + 200) * u)); c.scale(u, u)
    if sp["back"]: sp["back"](c)
    M.plink(c, **{**sp["pl"], **over})
    if sp["front"]: c.set_line_cap(cairo.LINE_CAP_ROUND); sp["front"](c)
    return M.to_pil(s)

CARDS = [
 dict(id="01_thank_you", lines=["Thank", "you!"], style=dict(fill=c8(M.PINK)), inside=["Thank you", "so much!"],
      art=lambda k: scene("thank_you", k)),
 dict(id="02_happy_birthday", lines=["Happy", "Birthday!"], style=dict(fill=c8(M.PINK)), inside=["Have a happy,", "colourful birthday!"],
      art=lambda k: scene("happy_birthday", k)),
 dict(id="03_congrats", lines=["Congrats!"], style=dict(fill=c8(M.ORANGE)), inside=["YES! You did it!", "Pop pop pop!"],
      art=lambda k: scene("congrats", k)),
 dict(id="04_good_luck", lines=["Good", "luck!"], style=dict(fill=c8(M.GREEN)), inside=["You can do it!", "I am cheering", "for you!"],
      art=lambda k: scene("you_can_do_it", k)),
 dict(id="05_take_care", lines=["Take", "care"], style=dict(fill=c8(M.BLUE)), inside=["Take care,", "and rest well."],
      art=lambda k: scene("tea_time", k)),
 dict(id="06_happy_holidays", lines=["Happy", "Holidays!"], style=dict(fill=c8(M.RED)), inside=["Happy holidays!", "Every colour", "gets its turn."],
      art=lambda k: scene("merry_christmas", k)),
 dict(id="07_happy_new_year", lines=["Happy", "New Year!"], style=dict(fill=c8(M.YELLOW)), inside=["Have a bright", "new year!"],
      art=lambda k: scene("happy_new_year", k)),
 dict(id="08_pop_it", lines=["Pop it!"], style=dict(fill=c8(M.RED)), inside=["You are", "the best!", "Pop it!"],
      art=lambda k: scene("pop_it", k)),
]
for c in CARDS:
    for t in c["lines"] + c["inside"]: M.check_english(t)
TAG_ARTS = [c["art"] for c in CARDS]

def icon(k):
    return scene("hi", k * 0.5)

def bg(W, H, bleed, dpi):
    s, c = surface(W, H)
    c.set_source_rgb(1, .975, .935); c.paint()
    sc = min(W, H) / 1000
    rr = random.Random(5)
    cols = [M.PINK, M.BLUE, M.YELLOW, M.GREEN, M.ORANGE, M.VIOLET]
    c.push_group()                                                     # soft corner splats (behind everything)
    for i, (fx, fy) in enumerate([(0.04, 0.08), (0.96, 0.10), (0.02, 0.62), (0.98, 0.58), (0.5, 0.03)]):
        M.splat(c, fx * W, fy * H, rr.uniform(70, 110) * sc, cols[i], i + 1)
    c.pop_group_to_source(); c.paint_with_alpha(0.28)
    c.push_group()
    for _ in range(int(26 * W / max(H, 1)) + 10):                     # loose pixels
        M.pixel(c, rr.uniform(0, W), rr.uniform(0, H * 0.8), rr.uniform(14, 26) * sc, rr.choice(M.RAINBOW), rr.uniform(-.4, .4))
    c.pop_group_to_source(); c.paint_with_alpha(0.36)
    gy = bleed + (H - 2 * bleed) * STYLE["ground"]
    c.set_source_rgb(.95, .92, 1); c.rectangle(0, gy, W, H); c.fill()   # parade floor
    n = int(W / (46 * sc)) + 2                                         # rainbow pixel border on the floor line
    for i in range(n):
        col = M.RAINBOW[i % 6]; c.set_source_rgb(*col)
        c.rectangle(i * 46 * sc, gy + 10 * sc, 30 * sc, 12 * sc); c.fill()
    c.set_source_rgb(*M.INK); c.set_line_width(5 * sc); c.move_to(0, gy); c.line_to(W, gy); c.stroke()
    return M.to_pil(s).convert("RGB")

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=C.PRESETS); a = ap.parse_args()
    C.build_ip(sys.modules[__name__], HERE, a.preset)
