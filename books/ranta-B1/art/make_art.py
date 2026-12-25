#!/usr/bin/env python3
"""ranta-B1 "Ranta: Tiny Light Comics" - art source (CONTENT_VERSIONING: rebuild any time).

    python3 books/ranta-B1/art/make_art.py [--preset draft|standard] [strip numbers... | covers]
    -> art/sNN_pK.png (1848x734 standard), cover.png, itch.png, intro.png, book.json

Silent 4-panel comics (canon: Ranta never speaks). Ranta = canon engine; partners = their episodes' own draw code (cast.py).
Only sound words are drawn as text (Comic Relief). Running hook: the studio's folded-paper lantern (canon egg) in every strip.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from cast import *                                  # noqa: F401,F403
from cast import A1, ranta, R, mug, mitten, cookie, bun, teapot, tree, hoshi, spout, bun_top
from ranta_still import Still, eng, GROUND          # noqa: E402
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = os.path.join(HERE, "..", "..", "tools", "fonts", "ComicRelief-Bold.ttf")
PRESET = "standard"
PW, PH = 1848, 734                                  # 1.5x the builder's 1232x489 panel box
ASP = PW / PH
RX, PX = 1180, 1560
CAM = (1370, 850, 1.8)                              # two characters, close
WIDE = (1370, 800, 1.5)
COLD = ((120, 150, 230), 0.10)
WARM = ((255, 170, 110), 0.07)
FLAME = (255, 214, 140)


# ---------------------------------------------------------------- helpers
def tip(st): return eng.flame_tip(st)


def head(st, dy=0): return st["x"], st["y"] - (380 + dy) * st["sc"]


def share(fr, st, to, lift=150):
    tx, ty = tip(st); A1.spark(fr, (tx + 6, ty + 30), to, k=1.0, lift=lift)


def snowflake(fr, x, y, r=30):
    d = ImageDraw.Draw(fr, "RGBA"); eng.add_glow(fr, x, y, r * 3, (210, 230, 255), 0.5)
    for k in range(6):
        a = k * math.pi / 3; ex, ey = x + math.cos(a) * r, y + math.sin(a) * r
        d.line((x, y, ex, ey), fill=(90, 110, 170, 255), width=12); d.line((x, y, ex, ey), fill=(245, 250, 255, 255), width=6)
        for s in (-1, 1):
            b = a + s * 0.7; mx, my = x + math.cos(a) * r * .6, y + math.sin(a) * r * .6
            d.line((mx, my, mx + math.cos(b) * r * .35, my + math.sin(b) * r * .35), fill=(245, 250, 255, 255), width=5)


def snow_cap(fr, cx, top, w, h):
    d = ImageDraw.Draw(fr, "RGBA"); snow, rim = (232, 238, 255, 255), (130, 136, 180, 255)
    parts = [(-0.35, 0.55, 0.45), (0.0, 0.3, 0.55), (0.35, 0.55, 0.45)]
    for col, g in ((rim, 6), (snow, 0)):
        for u, v, r in parts:
            x = cx + u * w; y = top + v * h; rr = r * w
            d.ellipse((x - rr - g, y - rr * h / w - g, x + rr + g, y + rr * h / w + g), fill=col)


def ranta_layer(st, t=1.0):
    lay = Image.new("RGBA", (eng.W, eng.H), (0, 0, 0, 0)); eng.draw_ranta(lay, t, st, shadow=False); return lay


def peek_through(fr, st, t=1.0):
    """after something covers Ranta: let only his eyes and his flame show (strip 6)"""
    lay = ranta_layer(st, t); sc = st["sc"]; X, Y = st["x"], st["y"]
    m = Image.new("L", lay.size, 0); d = ImageDraw.Draw(m)
    d.ellipse((X - 92 * sc, Y - 230 * sc, X + 92 * sc, Y - 142 * sc), fill=255)
    d.ellipse((X - 55 * sc, Y - 560 * sc, X + 55 * sc, Y - 352 * sc), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(6))
    fr.alpha_composite(Image.composite(lay, Image.new("RGBA", lay.size, (0, 0, 0, 0)), m))


def ghost(fr, st, a=0.35, t=1.0):
    lay = ranta_layer(st, t); al = lay.getchannel("A").point(lambda v: int(v * a)); lay.putalpha(al); fr.alpha_composite(lay)


def dizzy(fr, st, t=1.0):
    x, y = head(st, 40)
    for k in range(5):
        a = k / 5 * 2 * math.pi + 0.4
        px, py = x + math.cos(a) * 170, y - 40 + math.sin(a) * 45
        d = ImageDraw.Draw(fr, "RGBA"); d.polygon(eng.star_poly(px, py, 26, a), fill=(255, 230, 120, 255), outline=INK)
    ImageDraw.Draw(fr, "RGBA").arc((x - 170, y - 85, x + 170, y + 5), 0, 360, fill=(255, 240, 200, 120), width=4)


# ---------------------------------------------------------------- sound words (drawn on the finished panel)
def sfx(img, text, fx, fy, size=120, rot=0, fill=(255, 226, 120), ink=(58, 36, 40)):
    s = size * img.width / PW
    f = ImageFont.truetype(FONT, int(s)); sw = max(4, int(s * 0.11))
    tmp = ImageDraw.Draw(img); bb = tmp.textbbox((0, 0), text, font=f, stroke_width=sw)
    lay = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((20 - bb[0], 20 - bb[1]), text, font=f, fill=fill, stroke_width=sw, stroke_fill=ink)
    if rot: lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    x = int(fx * img.width - lay.width / 2); y = int(fy * img.height - lay.height / 2)
    img.paste(lay, (x, y), lay)


# ---------------------------------------------------------------- the 16 strips (script.md)
# a panel: (draw_fn(fr, t), camera, sfx list [(text, fx, fy, size, rot)], alt text, tint)
def P(fn, cam=CAM, fx=(), alt="", tint=None): return dict(fn=fn, cam=cam, sfx=list(fx), alt=alt, tint=tint)


S = {}

# 1. Fsss!
S[1] = ("Fsss!", (1720, GROUND - 2), [
    P(lambda fr, t: ranta(fr, t, x=1370, mouth="smile", lookx=0.0, looky=0.2), alt="Ranta smiles at you."),
    P(lambda fr, t: (ranta(fr, t, x=1370, mouth="o", looky=-1.0), snowflake(fr, 1400, 455, 30)), cam=(1370, 790, 1.8), alt="One snowflake falls on his flame."),
    P(lambda fr, t: (ranta(fr, t, x=1370, mouth="line", flame=0.32, glassb=0.75, looky=-0.6),
                     steam_puffs(fr, 1385, 690, n=3, s=1.2)), cam=(1370, 790, 1.8), fx=[("fsss...", 0.66, 0.30, 110, 8)], alt="Fsss. His flame is very small."),
    P(lambda fr, t: (ranta(fr, t, x=1370, y=GROUND - 70, squash=1.06, mouth="grin", flame=1.6, looky=-0.3),
                     burst(fr, 1370, 420, 100, 170)), cam=(1370, 740, 1.45), fx=[("POP!", 0.73, 0.30, 150, -10)], alt="Pop! His flame is big again."),
])

# 2. Look First
def s2p4(fr, t):
    st = ranta(fr, t, x=RX + 60, mouth="line", lookx=1.0, looky=0.3)
    mug(fr, t, PX, "cold", eyes=1, lx=-1.0, ly=-0.2, steam=0.0)
    snow_hat(fr, st); snow_cap(fr, PX - 10, A1.SIT - 300, 150, 90)
    A1.snow_pile(fr, RX + 60, w=330, h=70, seed=3); A1.snow_pile(fr, PX, w=300, h=60, seed=4)
S[2] = ("Look First", (2010, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX - 60, walking=True, walk=1.2, lean=0.08, mouth="o", lookx=1.0, looky=0.3),
                     mug(fr, t, PX, "cold", lx=-0.6)), alt="Ranta meets a cold little mug.", tint=COLD),
    P(lambda fr, t: (ranta(fr, t, x=RX + 60, mouth="line", lookx=1.0, looky=0.3), mug(fr, t, PX, "cold", lx=-1.0, ly=-0.2),
                     dots(fr, RX + 230, 610)), alt="Ranta looks. He always looks first.", tint=COLD),
    P(lambda fr, t: (ranta(fr, t, x=RX + 60, mouth="line", lookx=1.0, looky=0.3), mug(fr, t, PX, "cold", lx=-1.0, ly=-0.2),
                     dots(fr, RX + 230, 610), dots(fr, PX, 770, 0.8), sweat(fr, PX + 110, 860)), alt="He looks... and looks. The mug looks back.", tint=COLD),
    P(s2p4, fx=[("Much later...", 0.18, 0.13, 80, 0)], alt="Much later. Snow on both. Still looking.", tint=COLD),
])

# 3. Boo?
def s3p2(fr, t):
    ranta(fr, t, x=RX, mouth="o", flame=1.5, lookx=1.0, looky=-0.2)
    cookie(fr, t, PX + 40, "o", lift=120, arms=1.0); A1.snow_pile(fr, PX + 40, w=380, h=110, seed=6)
    bang(fr, RX + 150, 560)
def s3p4(fr, t):
    ranta(fr, t, x=RX - 30, y=GROUND + 30, mouth="line", lookx=1.0, looky=0.0)
    A1.snow_pile(fr, RX - 30, w=420, h=150, seed=8)
    cookie(fr, t, PX + 60, "cold", warm=1.0, shiver=0.0, eyes=0, mouth=-1, arms=0.0, button=True, lx=-0.6)
    sweat(fr, PX + 160, 790)
S[3] = ("Boo?", (900, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX, walking=True, walk=0.4, lean=0.08, mouth="smile", lookx=0.6),
                     A1.snow_pile(fr, PX + 40, w=380, h=110, seed=6)), alt="Ranta walks on the roof. La la la."),
    P(s3p2, alt="A cookie jumps up out of the snow!"),
    P(lambda fr, t: (ranta(fr, t, x=RX - 80, y=GROUND - 200, squash=1.08, mouth="o", flame=1.6, lookx=1.0),
                     motion(fr, RX - 80, GROUND - 60, n=3, L=150, ang=90), cookie(fr, t, PX + 40, "o", lift=40, arms=1.0),
                     A1.snow_pile(fr, PX + 40, w=380, h=110, seed=6)), cam=(1370, 690, 1.42), fx=[("BOING!", 0.20, 0.55, 130, 12)],
      alt="Boing! Ranta jumps very high."),
    P(s3p4, alt="Ranta hides in the snow. The cookie is sorry."),
])

# 4. No Hands (warm)
S[4] = ("No Hands", (1960, GROUND - 2), [
    P(lambda fr, t: mitten(fr, t, 1450, "cold"), cam=(1450, 860, 1.8), alt="A little mitten sits alone in the cold.", tint=COLD),
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="o", lookx=1.0, looky=0.3), mitten(fr, t, PX, "cold", thumb=170.0, mouth=1, lx=-1.0, ly=-0.3),
                     heart(fr, PX - 10, 560, 0.7, (200, 200, 230))), alt="The mitten holds out its thumb. Wear me?", tint=COLD),
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="o", lookx=-1.0, looky=1.0), ask(fr, RX - 160, 560), ask(fr, RX + 170, 600, 0.8),
                     mitten(fr, t, PX, "cold", thumb=170.0, mouth=1, lx=-1.0, ly=-0.3)), alt="Ranta looks at his sides. He has no hands.", tint=COLD),
    P(lambda fr, t: (ranta(fr, t, x=RX + 90, mouth="smile", lean=0.12, lookx=1.0, looky=0.5),
                     mitten(fr, t, RX + 300, "happy", rot=0.14), heart(fr, RX + 260, 600, 1.0)),
      alt="He leans close. The mitten hugs his warm glass.", tint=WARM),
])

# 5. Toasty
def s5p3(fr, t):
    st = ranta(fr, t, x=RX + 40, mouth="o", lookx=0.0, looky=-1.0); x, y = tip(st)
    A1.mallow(fr, x, y + 4, toast=0.8, face=True, s=1.9); mug(fr, t, PX + 40, "o", mal=0.0, lx=-1.0, ly=-1.0)
def s5p4(fr, t):
    st = ranta(fr, t, x=RX + 40, mouth="line", lookx=0.0, looky=-0.2); x, y = tip(st)
    A1.mallow(fr, x, y + 4, toast=1.0, face=False, s=1.9)
    d = ImageDraw.Draw(fr, "RGBA")
    for s_ in (-1, 1): d.arc((x + s_ * 20 - 12, y - 6, x + s_ * 20 + 12, y + 10), 20, 160, fill=INK, width=6)   # sleeping eyes
    mug(fr, t, PX + 40, "happy", mal=0.0)
S[5] = ("Toasty", (2080, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX + 40, mouth="smile", lookx=1.0, looky=0.2), mug(fr, t, PX + 40, "warm", lx=-1.0)),
      alt="Ranta and a happy mug. A marshmallow is in the mug."),
    P(lambda fr, t: (ranta(fr, t, x=RX + 40, mouth="o", lookx=0.5, looky=-0.8), mug(fr, t, PX + 40, "o", mal=0.0, lx=-1.0, ly=-0.8),
                     A1.mallow(fr, 1420, 470, toast=0.0, face=True, rot=20),
                     motion(fr, 1500, 560, n=3, L=80, ang=-150)), cam=(1370, 820, 1.7), alt="The marshmallow jumps onto his flame!"),
    P(s5p3, fx=[("ahh...", 0.66, 0.24, 90, 0)], alt="It gets warm and golden. It smiles.", tint=WARM),
    P(s5p4, fx=[("Zzz", 0.55, 0.16, 100, -8)], alt="It falls asleep on Ranta. It will not go.", tint=WARM),
])

# 6. Too Much Puff
def s6p4(fr, t):
    st = R(x=RX + 30, mouth="line", lookx=0.4, looky=0.0)
    eng.draw_ranta(fr, t, st); bun(fr, t, PX + 60, "happy")
    puff_cloud(fr, RX + 180, 880, w=760, h=380, seed=5); peek_through(fr, st, t)
S[6] = ("Too Much Puff", (870, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX + 30, mouth="line", lookx=1.0, looky=0.4), bun(fr, t, PX + 60, "cold")),
      alt="A little bun is cold. It shivers.", tint=COLD),
    P(lambda fr, t: share(fr, ranta(fr, t, x=RX + 60, mouth="smile", lean=0.22, lookx=1.0, looky=0.5, flame=0.6, glassb=0.85),
                          (PX + 40, GROUND - 210), lift=120) or bun(fr, t, PX + 60, "cold", lx=-0.6, ly=-0.6),
      fx=[("ting!", 0.62, 0.17, 100, 0)], alt="Ranta shares his light. Ting!"),
    P(lambda fr, t: (ranta(fr, t, x=RX + 30, mouth="o", lookx=1.0, looky=-0.4, flame=0.5, glassb=0.8),
                     puff_cloud(fr, PX + 90, 790, w=320, h=210, seed=2, a=230),
                     bun(fr, t, PX + 60, "warm", puff=1.0, cheek=1.0, mouth="line", eyes="happy")),
      fx=[("PUFF!", 0.74, 0.13, 130, 8)], alt="The bun is warm. PUFF!", tint=WARM),
    P(s6p4, alt="Big steam! Only Ranta's eyes and flame are out.", tint=WARM),
])

# 7. Whee!
def rattle(fr, x):
    for s_ in (-1, 1): motion(fr, x + s_ * 200, GROUND - 230, n=3, L=50, ang=90 + s_ * 25, gap=30, w=6)
S[7] = ("Whee!", (2120, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX - 60, mouth="o", lookx=1.0, looky=0.4), teapot(fr, t, PX + 60, "warm", lid=-8.0), rattle(fr, PX + 60)),
      fx=[("rattle rattle", 0.72, 0.20, 80, -5)], alt="The teapot is warm. Rattle, rattle.", tint=WARM),
    P(lambda fr, t: (ranta(fr, t, x=RX + 40, mouth="line", lean=0.3, lookx=1.0, looky=0.6), teapot(fr, t, PX + 60, "warm", lid=-4.0)),
      alt="Ranta leans close to look.", tint=WARM),
    P(lambda fr, t: (ranta(fr, t, x=RX - 60, mouth="o", flame=1.6, lookx=1.0, looky=0.4, squash=0.9),
                     teapot(fr, t, PX + 60, "puff", lid=-40.0), steam_puffs(fr, spout(PX + 60)[0] - 20, spout(PX + 60)[1] - 30, n=5, s=1.4),
                     burst(fr, spout(PX + 60)[0], spout(PX + 60)[1], 60, 130, n=8)),
      fx=[("WHEEE!", 0.50, 0.17, 140, -6)], alt="WHEEE! The teapot sings very loud.", tint=WARM),
    P(lambda fr, t: (ranta(fr, t, x=RX - 80, y=GROUND - 240, squash=1.1, mouth="o", flame=1.6, lookx=1.0, looky=0.6),
                     motion(fr, RX - 80, GROUND - 60, n=3, L=120, ang=90), teapot(fr, t, PX + 60, "happy")),
      cam=(1370, 640, 1.42), alt="Ranta jumps up very high. The teapot laughs.", tint=WARM),
])

# 8. Snow Hat
def s8p3(fr, t):
    ranta(fr, t, x=RX, mouth="o", lookx=0.4, looky=-1.0)
    tree(fr, t, PX + 40, "happy", warm=1.0, rot=-5.0); bang(fr, RX - 160, 590)
    import random
    r = random.Random(3); d = ImageDraw.Draw(fr, "RGBA")
    for _ in range(40):
        x = r.uniform(RX - 120, PX + 200); y = r.uniform(430, 760); s_ = r.uniform(10, 26)
        d.ellipse((x - s_, y - s_, x + s_, y + s_), fill=(236, 242, 255, 240), outline=(130, 136, 180, 255), width=3)
def s8p4(fr, t):
    st = ranta(fr, t, x=RX, mouth="line", lookx=0.3, looky=0.0, flame=0.8); snow_hat(fr, st)
    tx, ty = tip(st); steam_puffs(fr, tx + 40, ty + 30, n=4, s=1.1)
    tree(fr, t, PX + 40, "happy", warm=1.0)
S[8] = ("Snow Hat", (2140, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="smile", lookx=1.0, looky=-0.2), tree(fr, t, PX + 40, "snowy", warm=0.0, shiver=0.0)),
      cam=(1370, 820, 1.6), alt="A little tree with lots of snow. It smiles at Ranta."),
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="o", lookx=1.0, looky=-0.2),
                     tree(fr, t, PX + 40, "snowy", warm=0.0, rot=9.0, face={"eyes": "closed", "mouth": "line"}),
                     motion(fr, PX + 260, GROUND - 300, n=4, L=60, ang=0, gap=50)),
      cam=(1370, 820, 1.6), fx=[("BRRR!", 0.80, 0.18, 120, 10)], alt="Brrr! The tree shakes and shakes."),
    P(s8p3, cam=(1370, 820, 1.6), alt="The snow flies up. Oh no!"),
    P(s8p4, cam=(1370, 820, 1.6), fx=[("SPLAT", 0.20, 0.20, 110, -10), ("fsss...", 0.47, 0.13, 90, 6)],
      alt="Splat! A snow hat for Ranta. Fsss."),
])

# 9. Reach (warm)
SKY = (1320, 715, 1.45)
S[9] = ("Reach", (1830, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=1150, mouth="sad", sad=1.0, flame=0.8, lookx=0.6, looky=-1.0), hoshi(fr, t, 1480, 330, R=85, lit=0.0, eyes=0.0)),
      cam=SKY, alt="Hoshi the star is grey and dim. Ranta looks up."),
    P(lambda fr, t: (ranta(fr, t, x=1150, y=GROUND - 90, mouth="o", lookx=0.6, looky=-1.0), motion(fr, 1150, GROUND + 10, n=3, L=60, ang=90),
                     hoshi(fr, t, 1480, 330, R=85, lit=0.0, eyes=0.0)), cam=SKY, alt="He jumps. Too low."),
    P(lambda fr, t: (ranta(fr, t, x=1150, y=GROUND - 220, squash=1.12, mouth="line", flame=1.5, lookx=0.6, looky=-1.0),
                     motion(fr, 1150, GROUND - 80, n=3, L=120, ang=90), sweat(fr, 1330, 520), hoshi(fr, t, 1480, 330, R=85, lit=0.0, eyes=0.0)),
      cam=SKY, alt="He jumps with all his might. Still too low."),
    P(lambda fr, t: (lambda st: (hoshi(fr, t, tip(st)[0] + 120, tip(st)[1] - 40, R=85, lit=1.0, eyes=1.0, rot=0.2),
                                 eng.add_glow(fr, tip(st)[0] + 40, tip(st)[1], 260, FLAME, 0.7)))(
                     ranta(fr, t, x=1150, mouth="grin", flame=1.35, glassb=1.1, lookx=0.6, looky=-0.8)),
      cam=SKY, fx=[("ting!", 0.70, 0.18, 100, 0)], alt="Hoshi comes down to him. Ting! Both glow.", tint=WARM),
])

# 10. Copy Me
S[10] = ("Copy Me", (2050, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX, y=GROUND - 80, mouth="grin", lookx=1.0), motion(fr, RX, GROUND + 5, n=3, L=50, ang=90),
                     cookie(fr, t, PX + 40, "warm", lift=60, eyes=1, mouth=0)), alt="Ranta hops. The cookie hops too."),
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="o", lean=-0.25, lookx=1.0), cookie(fr, t, PX + 40, "warm", rot=12.0, mouth=1)),
      alt="Ranta leans. The cookie leans too."),
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="o", lookx=1.0, looky=0.0), cookie(fr, t, PX + 40, "happy", arms=1.0),
                     motion(fr, PX - 90, GROUND - 330, n=2, L=40, ang=-130, gap=30), motion(fr, PX + 170, GROUND - 330, n=2, L=40, ang=-50, gap=30)),
      alt="The cookie waves its arms. Ranta has no arms."),
    P(lambda fr, t: (ghost(fr, R(x=RX - 40, lean=-0.4, mouth="grin", lookx=0.5), 0.5), ghost(fr, R(x=RX + 40, lean=0.4, mouth="grin", lookx=0.5), 0.5),
                     ImageDraw.Draw(fr, "RGBA").arc((RX - 330, 380, RX + 330, 900), 200, 340, fill=(255, 244, 220, 190), width=9),
                     ranta(fr, t, x=RX, mouth="grin", lean=0.0, lookx=0.5), cookie(fr, t, PX + 40, "happy", arms=0.6, mouth=1)),
      fx=[("wiggle wiggle", 0.32, 0.12, 80, -6)], alt="Ranta wiggles his whole body. The cookie laughs."),
])

# 11. Hide and Seek
def pile11(fr, h=200): A1.snow_pile(fr, PX + 60, w=440, h=h, seed=11)


def hidden_mitten(fr, t):
    """the mitten hides behind the pile: only its red top shows (nothing below the roof line)"""
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0)); mitten(lay, t, PX + 60, "warm", y=ep_sit() + 40)
    ImageDraw.Draw(lay).rectangle((0, GROUND - 40, lay.width, lay.height), fill=(0, 0, 0, 0)); fr.alpha_composite(lay)
S[11] = ("Hide and Seek", (980, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="smile", blink=1.0, lookx=0.0), pile11(fr)), alt="Ranta closes his eyes and counts."),
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="o", lookx=-1.0, looky=0.0), hidden_mitten(fr, t), pile11(fr)), alt="Where is the mitten? Something red is in the snow."),
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="line", lookx=-0.4, looky=-1.0), hidden_mitten(fr, t), pile11(fr), ask(fr, RX - 170, 560)), alt="He looks up at the sky. Not there!"),
    P(lambda fr, t: (ranta(fr, t, x=RX + 40, mouth="grin", flame=1.3, lookx=1.0, looky=0.2), A1.snow_pile(fr, PX + 60, w=380, h=50, seed=11),
                     mitten(fr, t, PX + 60, "happy"), steam_puffs(fr, PX - 120, GROUND - 120, n=3, s=1.0),
                     steam_puffs(fr, PX + 250, GROUND - 100, n=3, s=1.0)), alt="His warm light melts the snow. Found you!", tint=WARM),
])


def ep_sit():
    import ep42; return ep42.SIT_Y


# 12. Lights On
def s12p4(fr, t):
    st = ranta(fr, t, x=RX, mouth="o", lookx=0.0, looky=0.0, blink=0.0); dizzy(fr, st)
    tree(fr, t, PX + 40, "happy", lights=-1)
    import random
    r = random.Random(12); d = ImageDraw.Draw(fr, "RGBA")
    for _ in range(10):
        x = PX + 40 + r.uniform(-260, 260); y = GROUND - r.uniform(100, 620)
        burst(fr, x, y, 30, 60, n=6, col=(255, 236, 170, 200), w=5)
S[12] = ("Lights On", (1980, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="o", lookx=1.0, looky=-0.2), tree(fr, t, PX + 40, "o", lights=0)),
      cam=(1370, 820, 1.6), alt="The little tree has dark lights."),
    P(lambda fr, t: (share(fr, ranta(fr, t, x=RX + 60, mouth="smile", lean=0.25, lookx=1.0, looky=0.4, flame=0.6, glassb=0.85),
                           (PX - 60, GROUND - 120), lift=110), tree(fr, t, PX + 40, "o", lights=0)),
      cam=(1370, 820, 1.6), fx=[("ting!", 0.60, 0.20, 100, 0)], alt="Ranta shares his light with one bulb. Ting!"),
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="grin", lookx=1.0, looky=-0.3, flame=0.6), tree(fr, t, PX + 40, "happy", lights=7)),
      cam=(1370, 820, 1.6), fx=[("pip pip pip", 0.80, 0.14, 80, 8)], alt="The lights come on. Pip, pip, pip!"),
    P(s12p4, cam=(1370, 820, 1.6), fx=[("blink blink blink", 0.76, 0.12, 74, -6)], alt="They blink so fast. Ranta is dizzy!"),
])

# 13. Warm Seat
S[13] = ("Warm Seat", (2200, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=1280, mouth="smile", lookx=1.0, looky=0.4), bun(fr, t, 1540, "happy")), cam=(1350, 820, 1.6),
      alt="The bun sits next to warm Ranta."),
    P(lambda fr, t: (cookie(fr, t, 960, "warm", lx=0.8), ranta(fr, t, x=1280, mouth="o", lookx=-0.6, looky=0.3), bun(fr, t, 1540, "happy"),
                     mitten(fr, t, 1790, "warm", lx=-0.9)), cam=(1350, 820, 1.6), alt="The cookie and the mitten come close too."),
    P(lambda fr, t: (mug(fr, t, 720, "warm", lx=0.9), teapot(fr, t, 1990, "warm"), cookie(fr, t, 1020, "warm", rot=-6.0, lx=0.8),
                     mitten(fr, t, 1720, "warm", lx=-0.9, rot=-0.1), bun(fr, t, 1500, "warm", sq=0.9),
                     ranta(fr, t, x=1270, mouth="line", squash=0.88, lookx=0.0, looky=0.0), sweat(fr, 1420, 690)),
      cam=(1350, 820, 1.42), alt="The mug and the teapot come too. It is very full!"),
    P(lambda fr, t: (mug(fr, t, 720, "happy", eyes=0, steam=0.4), teapot(fr, t, 1990, "warm", face={"eyes": "closed", "mouth": "smile"}),
                     cookie(fr, t, 1020, "warm", eyes=0, rot=-6.0), mitten(fr, t, 1720, "warm", eyes=0, rot=-0.1),
                     bun(fr, t, 1500, "warm", eyes="closed", sq=0.9), ranta(fr, t, x=1270, mouth="smile", lookx=0.0, looky=0.2)),
      cam=(1350, 820, 1.42), fx=[("Zzz", 0.17, 0.30, 80, -8), ("Zzz", 0.84, 0.30, 80, 8)],
      alt="Everyone sleeps on warm Ranta. He smiles.", tint=WARM),
])

# 14. Light for All (warm)
S[14] = ("Light for All", (2210, GROUND - 2), [
    P(lambda fr, t: (share(fr, ranta(fr, t, x=RX + 40, mouth="smile", lean=0.2, lookx=1.0, looky=0.4, flame=0.8),
                           (PX + 20, GROUND - 230), lift=110), mug(fr, t, PX + 40, "happy")),
      fx=[("ting!", 0.60, 0.17, 100, 0)], alt="Ranta shares his light with the mug. Ting!", tint=WARM),
    P(lambda fr, t: (ranta(fr, t, x=1080, mouth="o", lookx=1.0, looky=0.3, flame=0.7), cookie(fr, t, 1420, "cold", warm=0.0, mouth=0, eyes=1, lx=-0.9, ly=-0.4),
                     mitten(fr, t, 1700, "cold", mouth=1, lx=-0.9, ly=-0.3), bun(fr, t, 1990, "cold", mouth="o")),
      cam=(1500, 840, 1.55), alt="Then the cookie, the mitten and the bun come. Me too, please!", tint=COLD),
    P(lambda fr, t: (ranta(fr, t, x=1080, mouth="line", lookx=1.0, looky=0.3, flame=0.32, glassb=0.72), sweat(fr, 1250, 760),
                     cookie(fr, t, 1420, "happy"), mitten(fr, t, 1700, "happy"), bun(fr, t, 1990, "happy")),
      cam=(1500, 840, 1.55), alt="He shares with everyone. Now his flame is tiny."),
    P(lambda fr, t: (lambda st: [A1.spark(fr, p, (tip(st)[0], tip(st)[1] + 20), k=1.0, lift=120) for p in ((1420, 800), (1700, 830), (1990, 900))])(
                     ranta(fr, t, x=1080, mouth="grin", lookx=0.6, looky=-0.2, flame=1.45, glassb=1.1)) and None or
                     (cookie(fr, t, 1420, "happy"), mitten(fr, t, 1700, "happy"), bun(fr, t, 1990, "happy")),
      cam=(1500, 820, 1.5), alt="They all send light back. His flame is big and bright!", tint=WARM),
])

# 15. Ptoo!
def plug(fr, x):
    sx, sy = spout(x); d = ImageDraw.Draw(fr, "RGBA")
    d.ellipse((sx - 34, sy - 30, sx + 34, sy + 30), fill=(236, 242, 255, 255), outline=(130, 136, 180, 255), width=5)
def s15p4(fr, t):
    st = ranta(fr, t, x=RX + 40, mouth="line", lookx=0.3, looky=0.0, flame=0.5, glassb=0.8)
    tx, ty = tip(st); d = ImageDraw.Draw(fr, "RGBA")
    d.ellipse((tx - 46, ty - 10, tx + 46, ty + 70), fill=(236, 242, 255, 255), outline=(130, 136, 180, 255), width=5)
    steam_puffs(fr, tx - 40, ty - 10, n=5, s=1.4); steam_puffs(fr, tx + 50, ty, n=4, s=1.2)
    teapot(fr, t, PX + 80, "o", warm=0.0)
S[15] = ("Ptoo!", (2150, GROUND - 2), [
    P(lambda fr, t: (ranta(fr, t, x=RX, mouth="o", lookx=1.0, looky=0.4), teapot(fr, t, PX + 80, "puff", warm=0.0), plug(fr, PX + 80)),
      alt="Snow is stuck in the teapot's nose. It puffs and puffs.", tint=COLD),
    P(lambda fr, t: (ranta(fr, t, x=RX + 120, mouth="line", lean=0.3, lookx=1.0, looky=0.7),
                     teapot(fr, t, PX + 80, "puff", warm=0.0), plug(fr, PX + 80)), alt="Ranta leans in to look. He always looks first.", tint=COLD),
    P(lambda fr, t: (ranta(fr, t, x=RX + 40, mouth="o", flame=1.6, lookx=0.6, looky=-0.6), teapot(fr, t, PX + 80, "o", warm=0.0),
                     (lambda s_: (ImageDraw.Draw(fr, "RGBA").ellipse((s_[0] - 160, s_[1] - 220, s_[0] - 92, s_[1] - 152), fill=(236, 242, 255, 255),
                      outline=(130, 136, 180, 255), width=5), motion(fr, s_[0] - 60, s_[1] - 120, n=3, L=60, ang=-135, gap=26)))(spout(PX + 80))),
      fx=[("PTOO!", 0.66, 0.24, 130, -8)], alt="Ptoo! The snowball pops out!"),
    P(s15p4, fx=[("FSSSSS...", 0.30, 0.17, 110, -6)], alt="It lands on Ranta's flame. Fsssss!"),
])

# 16. Glow On
def gang(fr, t, rk):
    mug(fr, t, 620, "happy"); cookie(fr, t, 900, "happy"); bun(fr, t, 1680, "happy"); mitten(fr, t, 1950, "happy", flip=-1)
    teapot(fr, t, 2240, "happy"); hoshi(fr, t, 1000, 530, R=54)
    return ranta(fr, t, x=1280, **rk)
S[16] = ("Glow On", (1500, GROUND - 2), [
    P(lambda fr, t: gang(fr, t, dict(mouth="smile", looky=0.2)), cam=(1420, 800, 1.32), alt="Ranta and all his friends."),
    P(lambda fr, t: gang(fr, t, dict(mouth="line", flame=0.6, lookx=-0.3, looky=1.0)), cam=(1280, 820, 1.8), alt="Ranta is a little shy."),
    P(lambda fr, t: (lambda st: (A1.spark(fr, (tip(st)[0], tip(st)[1] + 30), (1700, 440), k=1.0, lift=180),
                                 eng.add_glow(fr, 1700, 440, 300, FLAME, 0.6)))(gang(fr, t, dict(mouth="smile", lookx=0.0, looky=0.1, flame=0.7))),
      cam=(1280, 820, 1.8), fx=[("ting!", 0.70, 0.18, 100, 0)], alt="He shares a light with you. Ting!"),
    P(lambda fr, t: gang(fr, t, dict(mouth="grin", flame=1.4, glassb=1.1, looky=0.1)), cam=(1420, 800, 1.32),
      fx=[("Glow on.", 0.74, 0.24, 140, -4)], alt="Glow on.", tint=WARM),
])

TITLES = {k: v[0] for k, v in S.items()}


# ---------------------------------------------------------------- render
def render_strip(n, out_w):
    title, egg, panels = S[n]
    s = Still(seed=3, snow=True, egg=egg)
    for k, p in enumerate(panels):
        im = s.render(p["fn"], cam=p["cam"], out_w=out_w, t=1.0 + k * 0.37, tint=p["tint"], flake_seed=n * 10 + k, aspect=ASP)
        for (txt, fx, fy, size, rot) in p["sfx"]: sfx(im, txt, fx, fy, size, rot)
        im.save(os.path.join(HERE, f"s{n:02d}_p{k + 1}.png"))


def cover_art(fr, t):
    mug(fr, t, 840, "happy"); cookie(fr, t, 1060, "happy"); mitten(fr, t, 1530, "happy", flip=-1); bun(fr, t, 1760, "happy")
    st = ranta(fr, t, x=1290, mouth="grin", flame=1.35, glassb=1.08, looky=0.1)
    hoshi(fr, t, 1560, 360, R=58)


def intro_art(fr, t):
    ranta(fr, t, x=1280, mouth="smile", looky=0.2)


def book_json():
    pages = [{"strip": {"title": f"{n}. {S[n][0]}", "bg": "#fff8ec",
                        "panels": [{"image": f"art/s{n:02d}_p{k + 1}.png", "alt": p["alt"]} for k, p in enumerate(S[n][2])]}} for n in sorted(S)]
    book = {
        "id": "ranta-B1", "kind": "comic", "title": "Ranta: Tiny Light Comics", "subtitle": "16 silent four-panel comics",
        "author": "Lanternfold Studio", "lang": "en", "version": "1.1.1",
        "description": "Ranta is a little lantern who never says a word. He is a bit shy, he has no hands, and snow on his flame goes fsss. "
                       "Sixteen short, silent comics about Ranta and his cozy friends on a snowy roof at night.",
        "page": {"w": 1400, "h": 2400}, "spreads": False,
        "cover": {"image": "art/cover_series.jpg", "itch_image": "art/itch_series.jpg", "prebaked": True, "itch_prebaked": True, "art_top": 0.3, "title_color": "#fff3c4"},  # tools/ranta_covers.py
        "pages": [{"image": "art/intro.png", "box": "none",
                   "alt": "This is Ranta. He is a little lantern. He does not talk. He shares his light. Find the little paper lantern in every comic!"}] + pages,
        "back": {"title": "Glow on.", "paras": ["Play with Ranta in the free game Ranta's Lantern House.", "Shared light comes back bigger."],
                 "links": ["ranta46.github.io/paintparade/ranta/?s=book-ranta-B1", "More books: Ranta and the Cold Little Mug, Little Lights", "(c) 2026 Lanternfold Studio"], "bg": "#1d1a33"}}
    json.dump(book, open(os.path.join(ROOT, "book.json"), "w"), indent=1)


def intro_page(s, W=1400, H=2400):
    img = Image.new("RGB", (W, H), (255, 248, 236))
    art = s.render(intro_art, cam=(1280, 820, 1.25), out_w=W - 160, t=0.8, aspect=0.95, flake_seed=3)
    img.paste(art, (80, 560)); d = ImageDraw.Draw(img)
    d.rectangle((80, 560, W - 80, 560 + art.height), outline=(58, 36, 40), width=5)
    f1 = ImageFont.truetype(FONT, 96); f2 = ImageFont.truetype(FONT, 60)
    d.text((W / 2, 190), "This is Ranta.", font=f1, fill=(58, 36, 40), anchor="mm")
    for i, l in enumerate(["He is a little lantern.", "He does not talk.", "He shares his light."]):
        d.text((W / 2, 320 + i * 72), l, font=f2, fill=(58, 36, 40), anchor="mm")
    y = 560 + art.height + 120
    d.text((W / 2, y), "Find the little paper lantern", font=f2, fill=(150, 80, 40), anchor="mm")
    d.text((W / 2, y + 76), "in every comic!", font=f2, fill=(150, 80, 40), anchor="mm")
    # the lantern itself, big, so readers know what to look for
    lay = Image.new("RGBA", (eng.W, eng.H), (0, 0, 0, 0))
    class _E: pass
    e = _E(); e.EP_NO = 0; e.EGG_POS = (200, 260); eng.draw_egg(lay, e)
    egg = lay.crop((160, 180, 240, 270)).resize((240, 270), Image.LANCZOS)
    img.paste(egg, (int(W / 2 - 120), int(y + 140)), egg)
    return img


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--preset" in args: i = args.index("--preset"); PRESET = args[i + 1]; del args[i:i + 2]
    out_w = PW if PRESET == "standard" else PW // 2
    only = [int(a) for a in args if a.isdigit()]
    covers = "covers" in args
    for n in ([] if covers and not only else (only or sorted(S))):
        render_strip(n, out_w); print("strip", n, "done", flush=True)
    if not only:
        s = Still(seed=3, snow=True, egg=(2080, GROUND - 2))
        s.render(cover_art, cam=(1290, 720, 1.0), out_w=1600, t=0.7, tint=WARM, flake_seed=40, aspect=1600 / 1792).save(os.path.join(HERE, "cover.png"))
        s.render(cover_art, cam=(1290, 690, 1.25), out_w=1260, t=0.7, tint=WARM, flake_seed=41, aspect=630 / 500).save(os.path.join(HERE, "itch.png"))
        intro_page(s).save(os.path.join(HERE, "intro.png"))
    book_json(); print("book.json written")
