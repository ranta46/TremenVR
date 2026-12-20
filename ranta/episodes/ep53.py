"""Episode 53 "Puff, Puff, Moon!"
Beat: frame 0 -> a little rice cake (mochi), gray-blue, frosty and cracked, BOUNCES IN like a stone - TONK, TONK, TONK -
      and stops right by Ranta. Ranta hops back.
      -> Ranta comes close and stares. A new crack: tik. It shivers.
      -> JOKE: Ranta leans in to give it a soft nudge - TONK - it is hard as a rock, he bounces back and wobbles.
         He tries again, harder - TONK! - he flies back and lands squashed, eyes shut. The rice cake giggles.
      -> the rice cake shivers, frost grows -> sad (blue flame) -> idea
      -> THE SHARE: flame to the top of the rice cake, a spark jumps (ting-ting) -> it turns soft and warm cream,
         toasty spots, the cracks heal -> a little bubble pops up on top (POF), Ranta hops in surprise
      -> PEAK (new): puff ... puff ... PUFF - three puffs, each bigger and rounder (the last one bumps Ranta back a step),
         then it floats up into the sky and becomes the full moon; a soft beam of moonlight falls on the roof
      -> the moon winks; one gold star floats down into Ranta's flame -> 1.35 -> face front, grin, hops
      -> loop: the moon drops back down as the little rice cake - POF, POF - and bounces in beside him like frame 0
Changes vs ep50-52: first image (a hard thing bouncing in like a stone; not stuck on a pole / frozen in a block / lying
on its side), partner type (food; ep50 clothing, ep51 toy, ep52 decoration), title form (sound words + noun "Puff, Puff,
Moon!"), peak (the partner itself grows round and becomes the moon; not a ribbon, a gold ring, rows of stars).
Refs: USE NEXT 1 (one tiny joke: hard as a rock, twice), 2 (frame 0 reads in one second: a cold, cracked rice cake
bouncing like a stone), 3 (loop: bounces in again like frame 0).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 53
EP_TITLE = "Puff, Puff, Moon!"
SYNOPSIS = "A little rice cake is so cold, it is hard as a rock. Ranta bounces right off it! Then Ranta shares a spark, and the rice cake puffs up, up, up, all the way to the sky."
STORY = 19.4
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (2.3, 5.0, "Hard as a rock!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 13.0
EGG_POS = (1770, GROUND - 2)

def stars(): return base_stars(seed=535)

RX0, RXB, RX1, RXP, RXF, RX2 = 1290, 1250, 1330, 1372, 1268, 1355
IX = 1545
MOON = (1460, GROUND - 880)

BOUNCES = [(0.0, 1680, GROUND - 300), (0.24, 1650, GROUND), (0.56, 1600, GROUND), (0.80, IX, GROUND)]
DODGE = (0.56, 1.05)
WALK1 = (1.2, 1.65)
CRACK = 2.0
P1 = (2.4, 2.62, 3.1)          # lean in, contact, settle
P2 = (3.2, 3.42, 3.56, 4.0, 4.35)   # wind up, lunge, contact, land, settle
SAD0, IDEA0 = 4.65, 5.25
WALK2 = (5.7, 6.2)
SHARE = 6.5
LIT0 = 6.8
POP = 7.9
PUFFS = [8.7, 9.5, 10.3]
RISE = (10.95, 12.5)
WINK = 13.0
DROP0, FWOOM = 13.4, 14.2
FRONT = 14.7
JOY = (15.2, 15.9)
DESC = (16.5, 17.3)
LOOPB = [(17.3, 1640), (17.62, 1585), (17.86, IX)]

BODY_C, BODY_W = (190, 198, 224), (255, 247, 230)
SHADE_C, SHADE_W = (140, 148, 182), (238, 214, 180)

# ---------------------------------------------------------------- helpers
def walk_seg(st, t, t0, t1, x0, x1, rate=9, bob=12):
    k = seg(t, t0, t1)
    st["x"] = lerp(x0, x1, ease(k) * 0.4 + k * 0.6)
    st["walking"] = t0 < t < t1 - 0.05; st["walk"] = t * rate
    st["y"] = GROUND - abs(math.sin(t * rate)) * bob * st["walking"]
    st["lean"] = 0.10 if st["walking"] else 0.0

def look_at(st, x, y):
    st["lookx"] = clamp((x - st["x"]) / 300, -1, 1)
    st["looky"] = clamp((y - (GROUND - 250)) / 300, -1, 1)

def hop(st, t, t0, dur, h, sq=0.12):
    if t0 <= t < t0 + dur:
        kk = seg(t, t0, t0 + dur)
        st.update(y=GROUND - math.sin(kk * math.pi) * h, squash=1 + sq * math.sin(kk * math.pi * 2))
        return kk
    return None

def warm_of(t): return ease(seg(t, LIT0, LIT0 + 0.9)) if t >= SHARE else 0.0

def bounce_path(t, keys, h0=150):
    """keys: [(t, x, y_bottom)...]; arcs between ground contacts"""
    for (ta, xa, ya), (tb, xb, yb) in zip(keys, keys[1:]):
        if ta <= t < tb:
            k = seg(t, ta, tb)
            hh = h0 * (tb - ta) / 0.32
            if ya < GROUND:                                  # first segment: falling in
                return lerp(xa, xb, k), lerp(ya, yb, k * k), (tb - t) * 400
            return lerp(xa, xb, k), GROUND - math.sin(k * math.pi) * hh, (tb - t) * 300
    return keys[-1][1], keys[-1][2], 0.0

# ---------------------------------------------------------------- rice cake state
def cake_state(t, rs):
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, shiver=1.0, cheek=0.0)
    c = dict(x=IX, y=GROUND, rot=0.0, s=1.0, r=0.35, sqy=1.0, bub=0.0, crack=0.0, warm=warm_of(t), f=f, moon=0.0)
    c["crack"] = 0.55 + 0.45 * ease(seg(t, CRACK, CRACK + 0.15))
    if t >= SHARE: c["crack"] *= 1 - ease(seg(t, LIT0, LIT0 + 0.8))
    if t < BOUNCES[-1][0] + 0.25:                              # bounces in like a stone
        x, y, rot = bounce_path(t, BOUNCES)
        c.update(x=x, y=y, rot=-rot * 0.6); f.update(mouth="o", lx=-1.0)
        for tb, _, _ in BOUNCES[1:]:
            if tb <= t < tb + 0.08: c["sqy"] = 0.9
    elif t < P1[0]:
        f.update(mouth="sad", lx=-1.0, ly=0.3)
        if CRACK <= t < CRACK + 0.4: f.update(mouth="o", eyes="closed")
    elif t < SAD0:                                             # Ranta bounces off it (twice); it does not move
        f.update(mouth="line", lx=-1.0)
        for tc in (P1[1], P2[2]):
            if tc <= t < tc + 0.25:
                c["rot"] = 3 * math.sin(seg(t, tc, tc + 0.25) * math.pi * 3); f["eyes"] = "closed"
        if P2[2] + 0.25 <= t < P2[4] + 0.1:                     # giggles
            f.update(eyes="happy", mouth="smile", shiver=0.3, cheek=0.6)
            c["rot"] = 2.5 * math.sin(t * 30)
    elif t < SHARE:
        f.update(eyes="closed" if t < IDEA0 + 0.3 else "open", mouth="sad", lx=-0.5, ly=0.8 if t < IDEA0 + 0.3 else -0.4)
    elif t < RISE[0]:
        w = c["warm"]
        f.update(shiver=max(0.0, 1 - w * 2), mouth="o", lx=-0.6, ly=-0.6)
        if t >= LIT0 + 0.4: f.update(eyes="happy", mouth="smile", cheek=1.0)
        c["bub"] = ease_out(seg(t, POP, POP + 0.2)) * (1 - ease(seg(t, PUFFS[0], PUFFS[0] + 0.3)))
        if POP <= t < POP + 0.3: c["sqy"] = 1 + 0.15 * math.sin(seg(t, POP, POP + 0.3) * math.pi)
        s, r = 1.0, 0.35
        for i, p0 in enumerate(PUFFS):                          # puff ... puff ... PUFF
            k = ease_out(seg(t, p0, p0 + 0.35))
            s = lerp(s, [1.25, 1.5, 1.8][i], k); r = lerp(r, [0.6, 0.82, 1.0][i], k)
            if p0 <= t < p0 + 0.45:
                kk = seg(t, p0, p0 + 0.45); c["sqy"] = 1 + 0.12 * math.sin(kk * math.pi * 2) * (1 - kk)
                f.update(mouth="o", eyes="open", ly=-0.4)
        c.update(s=s, r=r, x=IX + (s - 1) * 20)
        if t >= PUFFS[0]: f.update(lx=-0.3, ly=-0.6)
    elif t < DESC[0]:                                          # floats up and becomes the moon
        k = ease(seg(t, RISE[0], RISE[1]))
        x0, y0 = IX + 0.8 * 20, GROUND
        s = lerp(1.8, 1.12, k)
        cx = lerp(x0, MOON[0], k) + math.sin(k * math.pi * 2) * 40
        cy = lerp(y0 - 132 * 1.8, MOON[1], k)
        c.update(s=s, r=1.0, x=cx, y=cy + 132 * s, moon=k, rot=math.sin(t * 2) * 3)
        f.update(shiver=0.0, eyes="happy", mouth="smile", cheek=1.0, lx=-0.4, ly=0.5)
        if t >= RISE[1]: f.update(eyes="open", lx=-0.5, ly=0.8)
        if WINK <= t < WINK + 0.45: f["eyes"] = "wink"
        if t >= FRONT: f.update(eyes="happy", mouth="smile")
    else:                                                      # loop: drops back down and bounces in again (POF)
        if t < DESC[1]:
            k = seg(t, DESC[0], DESC[1])
            s = lerp(1.12, 1.0, ease(k)); r = lerp(1.0, 0.35, ease(k))
            cx = lerp(MOON[0], 1720, ease(k)); cy = lerp(MOON[1], GROUND - 71, k * k)
            c.update(s=s, r=r, x=cx, y=cy + lerp(132, 71, ease(k)) * s, rot=-200 * k)
        else:
            x, y, rot = bounce_path(t, [(DESC[1], 1720, GROUND)] + [(a, b, GROUND) for a, b in LOOPB], 110)
            c.update(x=x, y=y, rot=-rot * 0.4)
            for tb, _ in LOOPB:
                if tb <= t < tb + 0.12: c["sqy"] = 0.82 + 0.18 * seg(t, tb, tb + 0.12)
        f.update(shiver=0.0, eyes="happy", mouth="smile", cheek=1.0, lx=-1.0)
        if t >= LOOPB[-1][0] + 0.2: f.update(eyes="open", mouth="smile", lx=-1.0, ly=-0.3)
    return c

# ---------------------------------------------------------------- rice cake drawing
LW, LH, OX, OY = 760, 760, 380, 640

def cake_poly(w, h, sqy):
    pts = []
    for i in range(48):
        a = i / 48 * 2 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        n = 2.3 if sa < 0 else 4.0                              # flatter bottom
        x = w * math.copysign(abs(ca) ** (2 / n), ca)
        y = -h * sqy + h * sqy * math.copysign(abs(sa) ** (2 / n), sa)
        pts.append((OX + x, OY + y))
    return pts

def draw_cake(frame, t, c):
    s, r, warm, f = c["s"], c["r"], c["warm"], c["f"]
    w = 132 * s; h = lerp(71, 132, r) * s; sqy = c["sqy"]
    cy_world = c["y"] - h * sqy
    if warm > 0.02:
        add_glow(frame, c["x"], cy_world, int((170 + 80 * warm) * s ** 0.8), (255, 220, 150), 0.42 * warm * (1 - 0.5 * c["moon"]))
    if c["moon"] > 0.02:
        add_glow(frame, c["x"], cy_world, int(420 + 300 * c["moon"]), (255, 236, 180), 0.5 * c["moon"])
    lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    body = mix(BODY_C, BODY_W, warm); shade = mix(SHADE_C, SHADE_W, warm)
    if c["moon"] > 0: body = mix(body, (255, 246, 214), c["moon"]); shade = mix(shade, (246, 222, 160), c["moon"])
    X = lambda v: OX + v
    Y = lambda v: OY + v * sqy
    if c["bub"] > 0.01:                                         # the toasty bubble on top
        br = 36 * c["bub"]
        d.ellipse((X(18) - br, Y(-2 * h) - br * 1.4 + 6, X(18) + br, Y(-2 * h) + br * 0.6 + 6), fill=body + (255,), outline=INK, width=6)
    d.polygon(cake_poly(w, h, sqy), fill=body + (255,), outline=INK, width=int(7 * min(1.4, s ** 0.5)))
    # under-shade
    d.chord((X(-w * 0.92), Y(-h * 0.9), X(w * 0.92), Y(-2)), 15, 165, fill=shade + (150,))
    d.ellipse((X(-w * 0.62), Y(-h * 1.72), X(-w * 0.30), Y(-h * 1.5)), fill=(255, 255, 255, 120))
    if warm > 0.05 and c["moon"] < 0.9:                         # toasty spots
        a = int(200 * warm * (1 - c["moon"]))
        for px, py, pr in ((-0.55, -1.25, 0.10), (0.6, -1.4, 0.08), (0.35, -0.55, 0.07)):
            d.ellipse((X(px * w) - pr * w, Y(py * h) - pr * w * 0.6, X(px * w) + pr * w, Y(py * h) + pr * w * 0.6), fill=(226, 172, 96, a))
    # cracks while cold
    ck = c["crack"]
    if ck > 0.02:
        a = int(255 * min(1, ck * 1.4))
        col = (100, 104, 140, a)
        d.line([(X(-0.5 * w), Y(-1.78 * h)), (X(-0.38 * w), Y(-1.5 * h)), (X(-0.46 * w), Y(-1.3 * h)), (X(-0.32 * w), Y(-1.12 * h))], fill=col, width=5)
        if ck > 0.6:
            d.line([(X(0.42 * w), Y(-1.86 * h)), (X(0.5 * w), Y(-1.58 * h)), (X(0.62 * w), Y(-1.46 * h))], fill=col, width=5)
    # face
    fs = 1.15 * s ** 0.6
    lx, ly = f["lx"] * 6 * fs, f["ly"] * 5 * fs
    bl = blink_at(t, [1.9, 5.9, 9.9, 15.6, 18.7])
    ey = Y(-h * 1.08)
    for sd in (-1, 1):
        ex = X(sd * 30 * fs + lx)
        e = f["eyes"]
        if e == "wink" and sd > 0: e = "closed"
        elif e == "wink": e = "open"
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 8 * fs, ey + ly - 11 * fs, ex + 8 * fs, ey + ly + 11 * fs), fill=(40, 22, 30, 255))
            d.ellipse((ex - 5 * fs, ey + ly - 8 * fs, ex, ey + ly - 3 * fs), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 10 * fs, ey - 6 * fs, ex + 10 * fs, ey + 12 * fs), 200, 340, fill=INK, width=int(5 * fs))
        else:
            d.arc((ex - 10 * fs, ey - 10 * fs, ex + 10 * fs, ey + 4 * fs), 20, 160, fill=INK, width=int(5 * fs))
        cr = (10 + 3 * f["cheek"]) * fs
        cxk, cyk = X(sd * 56 * fs), Y(-h * 0.86)
        d.ellipse((cxk - cr, cyk - cr * 0.6, cxk + cr, cyk + cr * 0.6), fill=mix((180, 150, 200), (255, 150, 140), warm) + (200,))
    mx, my = X(lx * 0.6), Y(-h * 0.84)
    m = f["mouth"]
    if m == "smile": d.arc((mx - 11 * fs, my - 8 * fs, mx + 11 * fs, my + 8 * fs), 20, 160, fill=INK, width=int(4 * fs))
    elif m == "o": d.ellipse((mx - 6 * fs, my - 2 * fs, mx + 6 * fs, my + 11 * fs), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "line": d.line((mx - 8 * fs, my + 3, mx + 8 * fs, my + 3), fill=INK, width=4)
    else: d.arc((mx - 9 * fs, my + 1, mx + 9 * fs, my + 13 * fs), 205, 335, fill=INK, width=4)
    if warm < 0.4:                                              # frost
        fa = int(230 * (1 - warm / 0.4))
        for fx, fy, rr in ((-0.7, -1.2, 7), (0.75, -1.0, 6), (0.2, -1.9, 6), (-0.2, -0.4, 5), (0.55, -0.35, 6)):
            d.ellipse((X(fx * w) - rr, Y(fy * h) - rr, X(fx * w) + rr, Y(fy * h) + rr), fill=(236, 246, 255, fa))
    if abs(c["rot"]) > 0.3:
        lay = lay.rotate(c["rot"], resample=Image.BICUBIC, center=(OX, OY - h * sqy))
    sv = 2.4 * f["shiver"] * math.sin(t * 60)
    paste(frame, lay, c["x"] - OX + sv, c["y"] - OY)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    tl = BOUNCES[1][0]
    if t < DODGE[0]:
        x, y, _ = bounce_path(t, BOUNCES)
        st.update(mouth="o" if t > 0.12 else "line"); look_at(st, x, y - 60); st["lean"] = 0.02
    elif t < DODGE[1]:                                    # TONK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.2)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, IX, GROUND - 80)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, IX, GROUND - 80)
    elif t < P1[0]:                                       # stares; tilts at the crack
        st.update(x=RX1, mouth="line"); look_at(st, IX, GROUND - 90)
        if t > CRACK: st["lean"] = 0.10 * ease(seg(t, CRACK, CRACK + 0.2))
    elif t < P1[2]:                                       # nudge 1: TONK, bounce back
        if t < P1[1]:
            k = ease(seg(t, P1[0], P1[1])); st.update(x=lerp(RX1, RXP, k), lean=0.28 * k, mouth="smile", lookx=0.9, looky=0.2)
        else:
            k = seg(t, P1[1], P1[2])
            st.update(x=lerp(RXP, RX1, ease_out(seg(t, P1[1], P1[1] + 0.25))), mouth="o", lookx=0.6, looky=0.1,
                      lean=-0.16 * math.sin(k * math.pi * 3) * (1 - k), squash=1 - 0.1 * math.sin(seg(t, P1[1], P1[1] + 0.2) * math.pi),
                      flame=1.0 + 0.3 * math.sin(k * math.pi))
    elif t < P2[4]:                                       # nudge 2, harder: TONK! flies back, lands squashed
        if t < P2[1]:
            k = ease(seg(t, P1[2] + 0.1, P2[1])); st.update(x=lerp(RX1, RX1 - 25, k), lean=-0.12 * k, mouth="line", lookx=0.9, looky=0.2)
        elif t < P2[2]:
            k = ease_in(seg(t, P2[1], P2[2])); st.update(x=lerp(RX1 - 25, RXP + 5, k), lean=lerp(-0.12, 0.34, k), mouth="line", lookx=0.9, looky=0.2)
        elif t < P2[3]:
            k = seg(t, P2[2], P2[3])
            st.update(x=lerp(RXP + 5, RXF, ease_out(k)), y=GROUND - math.sin(k * math.pi) * 110, lean=-0.25 * (1 - k), mouth="o",
                      flame=1.0 + 0.6 * math.sin(k * math.pi), lookx=0.3, looky=-0.2, blink=1.0)
        else:
            k = seg(t, P2[3], P2[4])
            st.update(x=RXF, squash=1 - 0.22 * math.sin(min(1, k * 2) * math.pi) * (1 - 0.5 * k), mouth="line",
                      lean=0.08 * math.sin(k * math.pi * 3) * (1 - k), blink=1.0 if k < 0.6 else 0.0, lookx=0.8, looky=0.2,
                      flame=1.0 - 0.1 * math.sin(k * math.pi * 4))
    elif t < SAD0:
        st.update(x=RXF, mouth="line"); look_at(st, IX, GROUND - 90)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.5))
        st.update(x=RXF, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=0.04 * k); look_at(st, IX, GROUND - 80)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RXF, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX2
        if t < WALK2[1]:
            if t < WALK2[0]: st.update(x=RXF, mouth="smile", lookx=0.8)
            else: walk_seg(st, t, WALK2[0], WALK2[1], RXF, RX2, rate=8, bob=5); st["mouth"] = "smile"
        elif t < DROP0:                                   # THE SHARE ... pop ... puffs ... rise
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.26 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))), lookx=0.9, looky=0.1,
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            if t >= LIT0: st["mouth"] = "grin"
            if POP <= t < POP + 0.5:                      # surprise hop at the bubble
                k = seg(t, POP, POP + 0.5); st.update(y=GROUND - math.sin(k * math.pi) * 70, mouth="o", flame=0.32 + 0.4 * math.sin(k * math.pi))
            for i, p0 in enumerate(PUFFS):
                if p0 <= t < p0 + 0.4: st["mouth"] = "o"
            if t >= PUFFS[2]:                             # the big PUFF bumps him back a step
                k = seg(t, PUFFS[2], PUFFS[2] + 0.45)
                st.update(x=lerp(RX2, RX2 - 45, ease_out(k)), y=GROUND - math.sin(k * math.pi) * 50 * (k < 1),
                          lean=-0.14 * math.sin(k * math.pi), mouth="o" if t < RISE[0] + 0.2 else "grin")
            if t >= RISE[0]:
                c = cake_state(t, st); look_at(st, c["x"], c["y"] - 200)
                st["mouth"] = "o" if t < RISE[1] - 0.2 else "grin"
        elif t < FWOOM:
            st.update(x=RX2 - 45, flame=0.32, glassb=0.72, mouth="o")
            lx, ly = drop_xy(t); look_at(st, lx, ly)
            if t > FWOOM - 0.25: st.update(mouth="line", blink=1.0)
        else:
            k = seg(t, FWOOM, FWOOM + 0.7)
            st.update(x=RX2 - 45, mouth="o", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                      y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
            if t > FWOOM + 0.5: st["mouth"] = "grin"
        if t >= FRONT:
            k = ease(seg(t, FRONT, FRONT + 0.5))
            st.update(x=RX2 - 45, lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1, y=GROUND)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.7, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if t >= DESC[0]:                              # watches it come back down
                c = cake_state(t, st)
                if t < LOOPB[-1][0] + 0.2:
                    look_at(st, c["x"], c["y"] - 100); st["mouth"] = "o" if t < DESC[0] + 0.5 else "grin"
                else:
                    st.update(lookx=0.7 if t < LOOPB[-1][0] + 0.8 else 0.0, looky=0.15, mouth="grin")
                for tb, _ in LOOPB[:1]:
                    kk = hop(st, t, tb, 0.45, 45, 0.1)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
SPARKS = []
_r = random.Random(53)
for j in range(26):
    a = _r.uniform(0, 6.283); dd = _r.uniform(170, 520)
    SPARKS.append((MOON[0] + math.cos(a) * dd, MOON[1] + math.sin(a) * dd * 0.75, _r.uniform(0, 6.28), _r.uniform(0.8, 1.3), dd))

def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX2 - 45, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(MOON[0], ex, k) + math.sin(k * math.pi * 2) * 60, lerp(MOON[1] + 120, ey, k)

def moon_amt(t):
    return ease(seg(t, RISE[1] - 0.3, RISE[1] + 0.4)) * (1 - ease(seg(t, DESC[0], DESC[0] + 0.4)))

def draw_scene(frame, t, rs):
    ma = moon_amt(t)
    if ma > 0.01:
        # soft beam of moonlight onto the roof
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.polygon([(MOON[0] - 90, MOON[1] + 60), (MOON[0] + 90, MOON[1] + 60), (MOON[0] + 330, GROUND + 30), (MOON[0] - 420, GROUND + 30)],
                   fill=(255, 236, 180, int(46 * ma)))
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(28)))
        add_glow(frame, 1440, GROUND - 300, 1000, (255, 214, 150), 0.14 * ma)
        d = ImageDraw.Draw(frame, "RGBA")
        for (x, y, ph, sp, dd) in SPARKS:                  # stars twinkle out around the new moon
            a = ease(seg(t, RISE[1] + dd / 900, RISE[1] + dd / 900 + 0.4)) * ma
            if a <= 0: continue
            tw = 0.6 + 0.4 * math.sin(t * 4 * sp + ph)
            add_glow(frame, x, y, 36, (255, 230, 160), 0.3 * a * tw)
            d = ImageDraw.Draw(frame, "RGBA")
            d.polygon(star_poly(x, y, (7 + 4 * sp) * (0.75 + 0.25 * tw), t * 0.7 + ph), fill=(255, 236, 160, int(240 * a)))
    if RISE[1] <= t < RISE[1] + 1.2:                       # the moment it becomes the moon: a soft ring
        k = seg(t, RISE[1], RISE[1] + 1.2); r = lerp(140, 560, ease_out(k))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((MOON[0] - r, MOON[1] - r, MOON[0] + r, MOON[1] + r), outline=(255, 236, 180, int(150 * (1 - k))), width=18)
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    c = cake_state(t, rs)
    draw_cake(frame, t, c)
    d = ImageDraw.Draw(frame, "RGBA")
    for tb, x, _ in BOUNCES[1:]:                           # TONK marks
        if tb <= t < tb + 0.35: tonk_mark(d, x, GROUND - 40, seg(t, tb, tb + 0.35)); puff(d, x, GROUND, seg(t, tb, tb + 0.35), 90, 5)
    if CRACK <= t < CRACK + 0.3: tonk_mark(d, IX, GROUND - 200, seg(t, CRACK, CRACK + 0.3), 0.6)
    for tb, x in LOOPB:
        if tb <= t < tb + 0.4: puff(d, x, GROUND, seg(t, tb, tb + 0.4), 100, 6, warm=True)

def puff(d, x, y, k, spread=110, n=6, warm=False):
    col = (255, 236, 200) if warm else (240, 246, 255)
    for j in range(n):
        a = -math.pi * (0.05 + 0.9 * j / (n - 1)); dist = spread + 60 * ease_out(k)
        px = x + math.cos(a) * dist; py = y - 10 + math.sin(a) * 30 * ease_out(k); r = 8 * (1 - k)
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(220 * (1 - k)),))

def tonk_mark(d, x, y, k, big=1.0):
    """hard TONK: short sharp gray lines above"""
    for j in range(5):
        a = -math.pi / 2 + (j - 2) * 0.42
        r0 = (40 + 10 * k) * big; r1 = (40 + 30 * k) * big
        d.line((x + math.cos(a) * r0, y - 60 * big + math.sin(a) * r0, x + math.cos(a) * r1, y - 60 * big + math.sin(a) * r1),
               fill=(176, 184, 210, int(230 * (1 - k))), width=6)

def bump_mark(d, x, y, k, big=1.0):
    for j in range(8):
        a = j / 8 * 6.283; r0, r1 = (60 + 20 * k) * big, (80 + 50 * k) * big
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1),
               fill=(225, 230, 248, int(230 * (1 - k))), width=6)

def puff_ring(frame, x, y, k, r1):
    d = ImageDraw.Draw(frame, "RGBA"); r = lerp(r1 * 0.6, r1, ease_out(k))
    d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), outline=(255, 240, 200, int(200 * (1 - k))), width=8)

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    if P1[1] <= t < P1[1] + 0.35: bump_mark(d, IX - 120, GROUND - 120, seg(t, P1[1], P1[1] + 0.35), 0.8)
    if P2[2] <= t < P2[2] + 0.4: bump_mark(d, IX - 120, GROUND - 120, seg(t, P2[2], P2[2] + 0.4), 1.3)
    if P2[3] <= t < P2[3] + 0.4: puff(d, RXF, GROUND, seg(t, P2[3], P2[3] + 0.4), 120, 6)
    if P2[3] + 0.1 <= t < P2[4] + 0.2:                     # little dizzy stars over Ranta
        k = seg(t, P2[3] + 0.1, P2[4] + 0.2)
        for j in range(3):
            a = t * 6 + j * 2.09
            x = RXF + math.cos(a) * 90; y = GROUND - 560 + math.sin(a) * 22
            d.polygon(star_poly(x, y, 13, t * 3), fill=(255, 236, 150, int(255 * (1 - k))))
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the top of the rice cake
        fx, fy = flame_tip(rs); ex, ey = IX, GROUND - 130
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        k = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if POP <= t < POP + 0.35:
        k = seg(t, POP, POP + 0.35); bump_mark(ImageDraw.Draw(frame, "RGBA"), IX + 18, GROUND - 160, k, 0.6)
    for i, p0 in enumerate(PUFFS):
        if p0 <= t < p0 + 0.5:
            s = [1.25, 1.5, 1.8][i]; c = cake_state(t, rs)
            puff_ring(frame, c["x"], GROUND - 115 * s * 0.8, seg(t, p0, p0 + 0.5), 160 * s)
            add_glow(frame, c["x"], GROUND - 115 * s, int(200 * s), (255, 226, 160), 0.35 * (1 - seg(t, p0, p0 + 0.5)))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:                          # one gold star floats down from the moon into his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 140), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, 16, t * 2), fill=(255, 230, 150, 255)); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 252, 235, 255))
    if FWOOM <= t < FWOOM + 1.6:                           # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=(255, 220, 130, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
SHAKES = [b[0] for b in BOUNCES[1:]] + [P1[1], P2[2], P2[3], PUFFS[2]] + [b[0] for b in LOOPB[:1]]

def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1460, 860, 1.45), (3.0, 1420, 860, 1.5), (6.4, 1430, 860, 1.5), (9.0, 1450, 820, 1.35),
        (10.9, 1450, 720, 1.05), (12.8, 1450, 680, 1.0), (14.6, 1430, 860, 1.4), (16.4, 1440, 760, 1.15),
        (17.4, 1440, 860, 1.4), (19.4, 1430, 860, 1.45)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1470, 840, 1.30), (1.2, 1440, 850, 1.32), (6.4, 1440, 850, 1.32), (9.0, 1460, 800, 1.2),
                              (10.9, 1460, 700, 1.0), (12.8, 1460, 690, 1.0), (14.6, 1440, 840, 1.28), (16.4, 1450, 740, 1.08),
                              (17.4, 1450, 840, 1.28), (19.4, 1440, 850, 1.32)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.2, [57, 60, 64], 45), (1.2, 2.4, [53, 57, 60], 41), (2.4, 4.65, [55, 59, 62], 43),
        (4.65, 5.25, [50, 53, 57], 38), (5.25, 6.5, [53, 56, 60], 41),
        (6.5, 8.7, [55, 59, 62, 65], 43), (8.7, 10.9, [53, 57, 60, 64], 41), (10.9, 19.2, [60, 64, 67, 71], 48)])
    def tonk(t0, g=0.18, p=0.2):
        snd.add(snd.tok(300, 0.1), t0, g, p); snd.add(snd.tok(620, 0.05), t0 + 0.005, g * 0.5, p); snd.add(snd.thump(), t0, g * 0.4, p)
    def pof(t0, g=0.08, p=0.2):
        snd.add(snd.boing(260, 180, 0.25), t0, g, p)
        snd.add(snd.noise(0.25, 300, 700, lambda x: np.exp(-x * 14)), t0, g * 0.6, p)
    # hook: TONK TONK TONK, Ranta hops
    for i, (tb, _, _) in enumerate(BOUNCES[1:]): tonk(tb, [0.2, 0.18, 0.13][i], 0.35 - 0.1 * i)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 1.1, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    snd.add(snd.tok(2400, 0.03), CRACK, 0.08, 0.3); snd.add(snd.tok(2000, 0.03), CRACK + 0.06, 0.05, 0.3)
    # joke: nudge - TONK - boing back ... harder - TONK! - flies back, flump, dizzy
    tonk(P1[1], 0.16, 0.1); snd.add(snd.boing(700, 350, 0.3), P1[1] + 0.02, 0.07, -0.1)
    snd.add(snd.noise(0.15, 1500, 4000, lambda x: np.sin(np.clip(x / 0.15, 0, 1) * math.pi) * 0.4), P2[1], 0.04, 0.0)
    tonk(P2[2], 0.24, 0.1); snd.add(snd.boing(900, 250, 0.5), P2[2] + 0.02, 0.09, -0.2)
    snd.add(snd.thump(), P2[3], 0.12, -0.2)
    for i in range(3): snd.add(snd.musicbox(96 + (i % 2) * 3, 0.6, 6), P2[3] + 0.1 + i * 0.12, 0.03, -0.3 + i * 0.3)
    for i in range(4): snd.add(snd.tok(1500 + 200 * (i % 2), 0.03), P2[2] + 0.35 + i * 0.09, 0.04, 0.3)   # giggle
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    snd.steps(WALK2[0] + 0.05, WALK2[1] - 0.05, math.pi / 7, 0.06, (750, 900), -0.1)
    # THE SHARE ... warm ... POF bubble
    snd.share_ting(SHARE)
    for i, m in enumerate([72, 76, 79]): snd.add(snd.musicbox(m, 2.0, 2.0), LIT0 + 0.1 + i * 0.12, 0.06, 0.2)
    pof(POP, 0.1, 0.2); snd.add(snd.boing(500, 1100, 0.3), POP + 0.03, 0.05, -0.2)
    # PEAK: puff ... puff ... PUFF ... floats up ... the moon
    snd.play(THEME_B, PUFFS[0] - 0.3, 0.25, 0.07, pan=0.2)
    for i, p0 in enumerate(PUFFS):
        snd.add(snd.boing(200 + 60 * i, 500 + 200 * i, 0.4 + 0.1 * i), p0, 0.08 + 0.02 * i, 0.15)
        snd.add(snd.noise(0.4, 300, 1200, lambda x: np.sin(np.clip(x / 0.4, 0, 1) * math.pi) * 0.5), p0, 0.04 + 0.01 * i, 0.15)
        snd.add(snd.musicbox([79, 83, 86][i], 1.6, 2.0), p0 + 0.05, 0.08, 0.2)
    snd.add(snd.boing(700, 350, 0.3), PUFFS[2] + 0.05, 0.05, -0.2)
    snd.add(snd.noise(1.5, 300, 2500, lambda x: np.sin(np.clip(x / 1.5, 0, 1) * math.pi) * 0.5), RISE[0], 0.04, 0.0)
    for j in range(8): snd.add(snd.musicbox(PENTA[(j + 2) % len(PENTA)] + 12, 1.2, 3.5), RISE[0] + j * 0.18, 0.035, -0.5 + j * 0.14)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), RISE[1] + i * 0.07, 0.07, -0.4 + i * 0.16)
    snd.add(snd.musicbox(100, 0.8, 4), WINK, 0.06, 0.3)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08)
    # loop: it drops back down - POF, POF - like frame 0 (soft now)
    snd.add(snd.noise(0.8, 2500, 600, lambda x: np.clip(x / 0.8, 0, 1) * 0.4), DESC[0], 0.04, 0.2)
    for i, (tb, _) in enumerate(LOOPB): pof(tb, [0.11, 0.09, 0.07][i], 0.3 - 0.1 * i)
    for i, m in enumerate([84, 88, 91]): snd.add(snd.musicbox(m, 1.6, 2.4), LOOPB[-1][0] + 0.3 + i * 0.1, 0.05, 0.2)
    snd.ambience()
    snd.title_music()
