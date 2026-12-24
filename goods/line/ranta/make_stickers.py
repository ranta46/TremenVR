"""Ranta LINE sticker set (X1) - built ONLY from the canonical ranta_engine.draw_ranta / draw_hoshi.
Character geometry is never redrawn here: we call the engine with canon states (mouth x look x blink x flame x sad x lean x squash)
and add props / simple English words around him in the same art style (round shapes, ink (58,36,40), dot eyes + highlight).
Output: stickers/01.png .. 40.png (370x320, transparent, 10px margin), main.png 240x240, tab.png 96x74, contact_sheet.png.
Usage: python3 make_stickers.py [ids...]
"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "ranta"))
import ranta_engine as E

E.add_glow = lambda *a, **k: None      # soft glows look muddy on chat backgrounds; geometry stays canon
INK = (58, 36, 40); WHITE = (255, 255, 255)
ORANGE = (255, 150, 60); GOLD = (255, 196, 90); PINK = (255, 110, 130); BLUE = (110, 170, 245); GREEN = (110, 200, 120)
CW, CH = 2400, 1800; FX, FY = 850, 1300      # working canvas, Ranta feet
OUT = os.path.join(HERE, "stickers")
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
def fnt(s): return ImageFont.truetype(FB, s, index=0)

# ------------------------------------------------------------------ props (same style as the episodes' partners)
def heart(d, x, y, s, col=PINK, rot=0):
    pts = []
    for i in range(60):
        a = 2 * math.pi * i / 60
        hx = 16 * math.sin(a) ** 3; hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        c, s_ = math.cos(rot), math.sin(rot)
        pts.append((x + (hx * c - hy * s_) * s / 16, y + (hx * s_ + hy * c) * s / 16))
    d.polygon(pts, fill=col + (255,), outline=INK + (255,))
    d.line(pts + [pts[0]], fill=INK + (255,), width=max(4, int(s / 7)), joint="curve")
    d.ellipse((x - s * .55, y - s * .55, x - s * .25, y - s * .25), fill=(255, 230, 235, 255))

def sparkle(d, x, y, s, col=GOLD):
    pts = []
    for i in range(8):
        a = math.pi * i / 4 - math.pi / 2; r = s if i % 2 == 0 else s * 0.3
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    d.polygon(pts, fill=col + (255,)); d.line(pts + [pts[0]], fill=INK + (255,), width=max(4, int(s / 8)), joint="curve")

def drop(d, x, y, s, col=BLUE):
    pts = [(x, y - s)] + [(x + s * .62 * math.cos(math.radians(a)), y + s * .3 + s * .62 * math.sin(math.radians(a))) for a in range(-20, 201, 10)]
    d.polygon(pts, fill=col + (255,)); d.line(pts + [pts[0]], fill=INK + (255,), width=max(4, int(s / 6)), joint="curve")
    d.ellipse((x - s * .3, y + s * .05, x - s * .05, y + s * .35), fill=(235, 245, 255, 255))

def lines_burst(d, cx, cy, r0, r1, n=8, a0=0, a1=360, w=12, col=INK):
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + .5) / n)
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=col + (255,), width=w)
    return d

def face(d, cx, cy, s, mouth="smile", blink=False):
    """partner face (canon partner style): dot eyes + white highlight, pale cheeks"""
    for side in (-1, 1):
        ex = cx + side * s * .32
        if blink: d.arc((ex - s * .14, cy - s * .1, ex + s * .14, cy + s * .12), 200, 340, fill=INK + (255,), width=max(4, int(s * .07)))
        else:
            d.ellipse((ex - s * .1, cy - s * .14, ex + s * .1, cy + s * .14), fill=(40, 22, 30, 255))
            d.ellipse((ex - s * .06, cy - s * .11, ex, cy - s * .04), fill=(255, 255, 255, 255))
        d.ellipse((cx + side * s * .55 - s * .1, cy + s * .14, cx + side * s * .55 + s * .1, cy + s * .24), fill=(255, 140, 130, 255))
    if mouth == "smile": d.arc((cx - s * .14, cy + s * .02, cx + s * .14, cy + s * .26), 20, 160, fill=INK + (255,), width=max(4, int(s * .07)))
    elif mouth == "o": d.ellipse((cx - s * .07, cy + s * .1, cx + s * .07, cy + s * .28), fill=(120, 40, 50, 255), outline=INK + (255,), width=max(3, int(s * .05)))
    elif mouth == "sad": d.arc((cx - s * .12, cy + s * .14, cx + s * .12, cy + s * .32), 205, 335, fill=INK + (255,), width=max(4, int(s * .07)))

def mug(d, x, yb, s, steam=True, mouth="smile"):
    w, h = s, s * 1.05
    d.rounded_rectangle((x + w * .38, yb - h * .78, x + w * .78, yb - h * .3), radius=int(s * .18), outline=INK + (255,), width=int(s * .1))
    d.rounded_rectangle((x - w * .5, yb - h, x + w * .5, yb), radius=int(s * .16), fill=(250, 120, 110, 255), outline=INK + (255,), width=int(s * .08))
    d.rectangle((x - w * .44, yb - h * .9, x + w * .44, yb - h * .78), fill=(255, 210, 200, 255))
    face(d, x, yb - h * .45, s * .7, mouth)
    if steam:
        for k in (-1, 0, 1):
            sx = x + k * w * .25
            d.arc((sx - s * .12, yb - h - s * .55, sx + s * .12, yb - h - s * .25), 90, 270, fill=(255, 255, 255, 255), width=int(s * .07))
            d.arc((sx - s * .12, yb - h - s * .3, sx + s * .12, yb - h - s * .05), 270, 90, fill=(255, 255, 255, 255), width=int(s * .07))

def cookie(d, x, y, s, mouth="smile"):
    d.ellipse((x - s, y - s, x + s, y + s), fill=(222, 160, 90, 255), outline=INK + (255,), width=int(s * .09))
    for a, r in ((0.6, .6), (2.3, .65), (3.9, .55), (5.2, .62)):
        cx, cy = x + r * s * math.cos(a), y + r * s * math.sin(a)
        d.ellipse((cx - s * .1, cy - s * .08, cx + s * .1, cy + s * .08), fill=(110, 62, 40, 255))
    face(d, x, y - s * .1, s * .8, mouth)

def gift(d, x, yb, s):
    d.rounded_rectangle((x - s, yb - s * 1.5, x + s, yb), radius=int(s * .12), fill=(235, 80, 90, 255), outline=INK + (255,), width=int(s * .09))
    d.rectangle((x - s * .17, yb - s * 1.5, x + s * .17, yb), fill=GOLD + (255,))
    d.rounded_rectangle((x - s * 1.1, yb - s * 1.8, x + s * 1.1, yb - s * 1.35), radius=int(s * .1), fill=(235, 80, 90, 255), outline=INK + (255,), width=int(s * .09))
    d.rectangle((x - s * .17, yb - s * 1.8, x + s * .17, yb - s * 1.35), fill=GOLD + (255,))
    for side in (-1, 1):
        d.ellipse((x + side * s * .55 - s * .38, yb - s * 2.3, x + side * s * .55 + s * .38, yb - s * 1.8), fill=GOLD + (255,), outline=INK + (255,), width=int(s * .08))

def cake(d, x, yb, s, lit=True):
    d.rounded_rectangle((x - s, yb - s * .9, x + s, yb), radius=int(s * .15), fill=(255, 225, 200, 255), outline=INK + (255,), width=int(s * .08))
    d.chord((x - s, yb - s * 1.15, x + s, yb - s * .6), 180, 360, fill=(255, 140, 170, 255))
    d.rounded_rectangle((x - s, yb - s * .95, x + s, yb - s * .75), radius=int(s * .08), fill=(255, 140, 170, 255))
    face(d, x, yb - s * .45, s * .6, "smile")
    d.rounded_rectangle((x - s * .08, yb - s * 1.55, x + s * .08, yb - s * .95), radius=int(s * .05), fill=(130, 200, 255, 255), outline=INK + (255,), width=int(s * .05))
    if lit:
        d.polygon(E.flame_poly(x, yb - s * 1.6, s * .13, s * .45, 0), fill=(255, 128, 48, 255))
        d.polygon(E.flame_poly(x, yb - s * 1.58, s * .08, s * .28, 0), fill=(255, 224, 120, 255))

def snowflake(d, x, y, s, col=(200, 225, 255)):
    for k in range(3):
        a = math.pi * k / 3
        d.line((x - s * math.cos(a), y - s * math.sin(a), x + s * math.cos(a), y + s * math.sin(a)), fill=INK + (255,), width=int(s * .32))
    for k in range(3):
        a = math.pi * k / 3
        d.line((x - s * math.cos(a), y - s * math.sin(a), x + s * math.cos(a), y + s * math.sin(a)), fill=col + (255,), width=int(s * .16))

def paper_lantern(d, x, yb, s):
    """LANTERNFOLD studio easter egg (CANON 2026-12-07), same shape as engine draw_egg"""
    q = lambda pts: [(x + a * s, yb - b * s) for a, b in pts]
    lit, shade, cap = (255, 190, 90), (205, 120, 45), (60, 48, 70)
    d.rectangle((x - 6 * s, yb - 3 * s, x + 6 * s, yb), fill=cap)
    for i, c in enumerate((shade, lit, shade, lit)):
        a0, a1 = -6 + i * 3, -6 + (i + 1) * 3; m0, m1 = -9 + i * 4.5, -9 + (i + 1) * 4.5
        d.polygon(q([(a0, 3), (a1, 3), (m1, 15), (m0, 15)]), fill=c)
        d.polygon(q([(m0, 15), (m1, 15), (a1, 27), (a0, 27)]), fill=(lit if c == shade else shade))
    d.rectangle((x - 6 * s, yb - 30 * s, x + 6 * s, yb - 27 * s), fill=cap)
    d.arc((x - 5 * s, yb - 37 * s, x + 5 * s, yb - 27 * s), 180, 360, fill=(240, 228, 200), width=max(2, int(s * .8)))

def spark(d, x, y, s):
    """THE SHARE spark (signature): small flame drop that jumps flame-to-flame"""
    d.polygon(E.flame_poly(x, y, s * .45, s * 1.3, 0.1), fill=(255, 128, 48, 255))
    d.polygon(E.flame_poly(x, y + 2, s * .27, s * .8, 0.1), fill=(255, 224, 120, 255))

def zzz(d, x, y, s):
    for i, k in enumerate((1.0, .75, .55)):
        f = fnt(int(s * k)); d.text((x + i * s * .7, y - i * s * .75), "Z", font=f, fill=BLUE + (255,), stroke_width=int(s * k * .09), stroke_fill=INK + (255,))

def check(d, x, y, s, col=GREEN):
    pts = [(x - s, y), (x - s * .3, y + s * .7), (x + s, y - s * .7)]
    d.line(pts, fill=INK + (255,), width=int(s * .5), joint="curve"); d.line(pts, fill=col + (255,), width=int(s * .3), joint="curve")

def cross(d, x, y, s, col=(240, 90, 90)):
    for p in (((x - s, y - s), (x + s, y + s)), ((x - s, y + s), (x + s, y - s))):
        d.line(p, fill=INK + (255,), width=int(s * .5)); d.line(p, fill=col + (255,), width=int(s * .3))

def confetti(d, cx, cy, r, n=22, seed=3):
    rr = random.Random(seed)
    for _ in range(n):
        a = rr.uniform(0, 2 * math.pi); dist = rr.uniform(.45, 1) * r
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a) * .7
        if abs(x - FX) < 200 and y > FY - 760: continue      # never over Ranta's face/body
        c = rr.choice([PINK, GOLD, BLUE, GREEN, ORANGE]); s = rr.uniform(14, 24); rot = rr.uniform(0, math.pi)
        pts = [(x + s * math.cos(rot + k * math.pi / 2) * (1 if k % 2 == 0 else .45), y + s * math.sin(rot + k * math.pi / 2) * (1 if k % 2 == 0 else .45)) for k in range(4)]
        d.polygon(pts, fill=c + (255,), outline=INK + (255,))

def speed_lines(d, x0, x1, ys, w=12):
    for y in ys: d.line((x0, y, x1, y), fill=INK + (255,), width=w)

def text(img, s, x, y, size, col=ORANGE, rot=0, anchor="mm"):
    E.check_english(s)
    f = fnt(size); sw = max(6, size // 9)
    tmp = Image.new("RGBA", (int(size * len(s) * 1.0 + 200), int(size * 2.2)), (0, 0, 0, 0)); td = ImageDraw.Draw(tmp)
    td.text((tmp.width / 2, tmp.height / 2), s, font=f, fill=col + (255,), anchor="mm", stroke_width=sw, stroke_fill=INK + (255,), align="center")
    if rot: tmp = tmp.rotate(rot, resample=Image.BICUBIC, expand=True)
    bb = tmp.getbbox()
    if x >= 1200: px = 1035 - bb[0]                    # side words never touch Ranta (body edge ~ FX+135)
    elif x <= 500: px = 675 - bb[2]
    else: px = x - (bb[0] + bb[2]) / 2
    E.paste(img, tmp, px, y - (bb[1] + bb[3]) / 2)

# ------------------------------------------------------------------ sticker specs
R = lambda **kw: E.ranta(**{"x": FX, "y": FY, **kw})
def S(name, st, front=None, back=None, words=None, t=0.35, crop_bottom=None):
    return dict(name=name, st=st, front=front, back=back, words=words or [], t=t, crop_bottom=crop_bottom)

def W(s, x, y, size=210, col=ORANGE, rot=0): return (s, x, y, size, col, rot)

SPECS = [
 S("hi", R(mouth="grin", lean=-0.35, looky=-0.1), front=lambda d, i: lines_burst(d, FX - 300, FY - 760, 70, 150, n=3, a0=190, a1=260, w=16),
   words=[W("Hi!", 1330, 780, 280, ORANGE, 8)]),
 S("good_morning", R(mouth="grin", flame=1.3, looky=-0.2), front=lambda d, i: (sparkle(d, 470, 620, 60), sparkle(d, 1240, 560, 45)),
   words=[W("Good", 1330, 820, 190, GOLD, 6), W("morning!", 1330, 1010, 170, GOLD, 6)]),
 S("good_night", R(mouth="smile", blink=1.0, flame=0.55), front=lambda d, i: (zzz(d, 1100, 640, 130)),
   back=lambda img, d: E.draw_hoshi(img, 0, dict(x=430, y=520, R=110, lit=0.8, eyes=0.0, rot=0.15)),
   words=[W("Good night", 850, 1420, 150, BLUE, 0)]),
 S("thank_you", R(mouth="smile", blink=1.0, squash=0.92, lean=0.15), front=lambda d, i: (heart(d, 1180, 640, 75, PINK, .3), heart(d, 1290, 820, 50, PINK, .5), heart(d, 470, 700, 55, PINK, -.3)),
   words=[W("Thank you!", 850, 1440, 170, PINK, 0)]),
 S("ok", R(mouth="grin", flame=1.2, looky=-0.1), front=lambda d, i: (sparkle(d, 520, 640, 55)),
   words=[W("OK!", 1330, 860, 330, GREEN, -6)]),
 S("yay", R(mouth="grin", flame=1.65, squash=1.1, y=FY - 80, blink=1.0), front=lambda d, i: (lines_burst(d, FX, FY - 520, 430, 540, n=9, a0=195, a1=345, w=16), confetti(d, FX, FY - 560, 440, 30)),
   words=[W("Yay!", 850, 1440, 220, ORANGE, 0)]),
 S("love_it", R(mouth="smile", flame=1.15, looky=-0.2), front=lambda d, i: (heart(d, 520, 620, 95, PINK, -.25), heart(d, 1180, 560, 120, PINK, .2), heart(d, 1270, 860, 60, PINK, .4)),
   words=[W("Love it!", 850, 1440, 180, PINK, 0)]),
 S("sorry", R(mouth="sad", sad=1.0, flame=0.8, looky=0.4, lean=0.1), front=lambda d, i: drop(d, 1060, 900, 55),
   words=[W("Sorry...", 1330, 760, 170, BLUE, 5)]),
 S("oh_no", R(mouth="o", flame=1.7, squash=0.9, lean=-0.15), front=lambda d, i: (drop(d, 640, 860, 50), drop(d, 1080, 830, 40), lines_burst(d, FX, FY - 450, 380, 470, n=6, a0=205, a1=335, w=14)),
   words=[W("Oh no!", 1340, 1080, 180, ORANGE, -6)]),
 S("wow", R(mouth="o", flame=1.8, looky=-0.3), front=lambda d, i: (sparkle(d, 480, 560, 70), sparkle(d, 1220, 500, 55), sparkle(d, 1230, 760, 35)),
   words=[W("Wow!", 1350, 1020, 260, GOLD, 8)]),
 S("question", R(mouth="line", lookx=0.3, looky=-0.5, lean=0.12), words=[W("?", 1220, 720, 380, BLUE, 12)]),
 S("dots", R(mouth="line", lookx=-0.2), front=lambda d, i: [d.ellipse((x - 40, 560, x + 40, 640), fill=(200, 190, 230, 255), outline=INK + (255,), width=14) for x in (650, 850, 1050)]),
 S("hmm", R(mouth="line", lookx=-0.8, looky=-0.4, lean=-0.1), front=lambda d, i: (d.ellipse((430, 700, 470, 740), fill=(255, 255, 255, 255), outline=INK + (255,), width=8), d.ellipse((350, 590, 420, 660), fill=(255, 255, 255, 255), outline=INK + (255,), width=10)),
   words=[W("Hmm", 1330, 820, 210, (170, 140, 220), 0)]),
 S("cry", R(mouth="sad", sad=1.0, flame=0.6, blink=1.0), front=lambda d, i: (drop(d, 720, 1130, 48), drop(d, 980, 1130, 48), drop(d, 650, 1260, 38), drop(d, 1050, 1260, 38)),
   words=[W("Sad...", 1360, 820, 170, BLUE, 5)]),
 S("shy", R(mouth="smile", looky=0.6, lookx=-0.4, flame=0.75, lean=-0.08), front=lambda d, i: (heart(d, 1150, 700, 50, PINK, .2), lines_burst(d, FX, FY - 230, 230, 270, n=3, a0=-30, a1=30, w=10, col=PINK)),
   words=[W("Hehe", 1350, 980, 170, PINK, 6)]),
 S("for_you", R(mouth="smile", lean=0.4, lookx=0.7, flame=0.8), front=lambda d, i: (spark(d, 1180, 800, 70), heart(d, 1210, 1120, 95, PINK, 0)),
   words=[W("For you", 700, 470, 180, ORANGE, 0)]),
 S("glow_on", R(mouth="grin", flame=1.4, glassb=1.05), front=lambda d, i: (sparkle(d, 480, 640, 55), sparkle(d, 1230, 600, 45), paper_lantern(d, 1180, FY, 4.2)),
   words=[W("Glow on.", 850, 1440, 190, GOLD, 0)]),
 S("see_you", R(mouth="grin", lean=0.25, lookx=0.5),
   back=lambda img, d: E.draw_hoshi(img, 0, dict(x=1260, y=600, R=130, lit=1.0, eyes=1.0, rot=-0.15)),
   words=[W("See you!", 850, 1440, 190, GOLD, 0)]),
 S("lets_go", R(mouth="grin", walking=True, walk=1.2, lean=0.3, flame=1.3), front=lambda d, i: speed_lines(d, 330, 560, [930, 1040, 1150], 16),
   words=[W("Let's go!", 850, 470, 190, ORANGE, -4)]),
 S("on_my_way", R(mouth="o", walking=True, walk=2.6, lean=0.35, flame=1.1), front=lambda d, i: (speed_lines(d, 300, 540, [960, 1080, 1200], 16), drop(d, 640, 820, 42)),
   words=[W("On my way!", 850, 470, 170, BLUE, 0)]),
 S("tired", R(mouth="line", blink=0.6, flame=0.32, squash=0.93), front=lambda d, i: (drop(d, 1060, 900, 40)),
   words=[W("So tired", 850, 1440, 180, BLUE, 0)]),
 S("snack_time", R(mouth="grin", lookx=0.7, looky=0.3, x=FX - 220), front=lambda d, i: cookie(d, 1250, 1170, 130, "smile"),
   words=[W("Snack time!", 850, 470, 170, ORANGE, 0)]),
 S("tea_time", R(mouth="smile", blink=1.0, x=FX - 220, flame=0.95), front=lambda d, i: mug(d, 1250, FY, 230),
   words=[W("Tea time", 850, 470, 180, PINK, 0)]),
 S("cold", R(mouth="o", flame=0.7, squash=0.95), front=lambda d, i: (snowflake(d, 470, 620, 55), snowflake(d, 1230, 560, 45), snowflake(d, 1260, 880, 35), lines_burst(d, FX, FY - 250, 230, 280, n=4, a0=150, a1=210, w=10), lines_burst(d, FX, FY - 250, 230, 280, n=4, a0=-30, a1=30, w=10)),
   words=[W("So cold!", 850, 1440, 180, BLUE, 0)]),
 S("merry_christmas", R(mouth="grin", x=FX - 220, lookx=0.5), front=lambda d, i: (gift(d, 1250, FY, 130), snowflake(d, 430, 560, 40), snowflake(d, 1350, 640, 34)),
   words=[W("Merry", 850, 360, 170, (235, 80, 90), 0), W("Christmas!", 850, 530, 170, GREEN, 0)]),
 S("happy_new_year", R(mouth="grin", flame=1.4, blink=1.0), front=lambda d, i: (confetti(d, FX, FY - 560, 470, 22, 9), sparkle(d, 480, 600, 60)),
   words=[W("Happy", 850, 1330, 160, GOLD, 0), W("New Year!", 850, 1490, 160, GOLD, 0)]),
 S("happy_birthday", R(mouth="grin", x=FX - 230, lean=0.25, lookx=0.6), front=lambda d, i: (cake(d, 1250, FY, 170), confetti(d, 1250, 700, 300, 12, 5)),
   words=[W("Happy", 850, 330, 160, PINK, 0), W("Birthday!", 850, 490, 160, PINK, 0)]),
 S("congrats", R(mouth="grin", flame=1.5, squash=1.08, y=FY - 50), front=lambda d, i: confetti(d, FX, FY - 540, 480, 24, 12),
   words=[W("Congrats!", 850, 1440, 190, ORANGE, 0)]),
 S("you_can_do_it", R(mouth="grin", flame=1.6, looky=-0.1, lean=-0.05), front=lambda d, i: (sparkle(d, 470, 560, 60), lines_burst(d, FX, FY - 600, 330, 420, n=7, a0=200, a1=340, w=14, col=ORANGE)),
   words=[W("You can", 850, 1330, 170, ORANGE, 0), W("do it!", 850, 1490, 170, ORANGE, 0)]),
 S("hugs", R(mouth="smile", blink=1.0, lean=-0.2, squash=1.03), front=lambda d, i: (heart(d, 500, 760, 70, PINK, -.3), heart(d, 1200, 700, 90, PINK, .3), heart(d, 1240, 940, 50, PINK, .4)),
   words=[W("Hugs!", 850, 1440, 200, PINK, 0)]),
 S("peek", R(mouth="smile", lookx=0.6, looky=0.1, lean=0.25), crop_bottom=1190, words=[]),
 S("waiting", R(mouth="line", lookx=-0.6, looky=-0.3), front=lambda d, i: (sparkle(d, 1220, 600, 30, (200, 210, 230))),
   words=[W("Waiting...", 850, 1440, 170, BLUE, 0)]),
 S("got_it", R(mouth="grin", flame=1.25, looky=-0.1), front=lambda d, i: check(d, 1320, 820, 140),
   words=[W("Got it!", 850, 1440, 190, GREEN, 0)]),
 S("no", R(mouth="line", lookx=0.0, flame=0.9, lean=-0.06), front=lambda d, i: cross(d, 1330, 860, 120),
   words=[W("No...", 470, 760, 170, (240, 90, 90), -6)]),
 S("haha", R(mouth="grin", blink=1.0, flame=1.3, lean=0.12, squash=0.96), front=lambda d, i: (drop(d, 1060, 880, 40), lines_burst(d, FX, FY - 430, 380, 460, n=5, a0=210, a1=330, w=14)),
   words=[W("Haha!", 1360, 1050, 210, ORANGE, -8)]),
 S("miss_you", R(mouth="sad", lookx=-0.5, looky=-0.5, flame=0.85),
   back=lambda img, d: E.draw_hoshi(img, 0, dict(x=410, y=560, R=90, lit=0.6, eyes=0.0, rot=0.2)),
   front=lambda d, i: heart(d, 1200, 700, 75, PINK, .25),
   words=[W("Miss you", 850, 1440, 180, PINK, 0)]),
 S("sleepy", R(mouth="o", blink=0.85, flame=0.45, squash=0.96, lean=-0.1), front=lambda d, i: zzz(d, 1120, 760, 120), words=[]),
 S("shocked", R(mouth="o", flame=1.8, squash=0.84, lean=-0.25, y=FY - 60), front=lambda d, i: (lines_burst(d, FX - 40, FY - 470, 400, 500, n=8, a0=190, a1=350, w=16), drop(d, 1100, 860, 50)),
   words=[W("!!", 1340, 820, 300, (240, 90, 90), 10)]),
 S("cozy", R(mouth="smile", blink=1.0, flame=1.0, x=FX - 220), front=lambda d, i: (mug(d, 1250, FY, 210, True, "smile"), heart(d, 1300, 620, 50, PINK, .2)), words=[]),
 S("bye", R(mouth="grin", lean=0.35, lookx=0.4, blink=0.0), front=lambda d, i: (lines_burst(d, FX + 320, FY - 760, 70, 150, n=3, a0=280, a1=350, w=16), sparkle(d, 470, 660, 45)),
   words=[W("Bye!", 470, 900, 260, ORANGE, -8)]),
]

def outline(img, rad=16):
    a = np.array(img.getchannel("A")).astype(np.float32) / 255
    dist = ndimage.distance_transform_edt(a < 0.5)
    o = np.clip(rad + 1 - dist, 0, 1)
    base = Image.new("RGBA", img.size, WHITE + (0,)); base.putalpha(Image.fromarray((np.maximum(o, a) * 255).astype(np.uint8)))
    base.alpha_composite(img)
    return base

def fit(img, w, h, margin):
    bb = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(); img = img.crop(bb)
    k = min((w - 2 * margin) / img.width, (h - 2 * margin) / img.height)
    im = img.convert("RGBa").resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS).convert("RGBA")
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
    return out

def render(sp):
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if sp["back"]: sp["back"](img, d)
    E.draw_ranta(img, sp["t"], sp["st"], shadow=False)
    d = ImageDraw.Draw(img)
    if sp["front"]: sp["front"](d, img)
    for w in sp["words"]: text(img, *w)
    if sp.get("crop_bottom"):
        img = img.crop((0, 0, CW, sp["crop_bottom"]))
        a = np.array(img.getchannel("A"))
        # peek: flat "edge" line where he pops up from below
        dd = ImageDraw.Draw(img); bb = img.getbbox()
        ext = sp.get("bar", 160)
        dd.rounded_rectangle((bb[0] - ext, img.height - 34, bb[2] + ext, img.height - 2), radius=14, fill=(120, 78, 58, 255), outline=INK + (255,), width=8)
    return outline(img)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ids = [int(a) for a in sys.argv[1:]] or list(range(1, len(SPECS) + 1))
    for i in ids:
        sp = SPECS[i - 1]; big = render(sp)
        fit(big, 370, 320, 10).save(os.path.join(OUT, f"{i:02d}.png"), optimize=True)
        print(i, sp["name"])
    if not sys.argv[1:]:
        main = S("main", R(mouth="grin", flame=1.3, glassb=1.05), front=lambda d, i: (sparkle(d, 640, 720, 55), sparkle(d, 1070, 650, 42)))
        fit(render(main), 240, 240, 8).save(os.path.join(HERE, "main.png"), optimize=True)
        tab = S("tab", R(mouth="smile", flame=1.1), crop_bottom=1190); tab["bar"] = 10
        fit(render(tab), 96, 74, 2).save(os.path.join(HERE, "tab.png"), optimize=True)
        print("main.png tab.png")
