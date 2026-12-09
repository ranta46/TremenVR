"""Episode 42 "Two Mittens, One Light"
Beat: frame 0 -> a snow pile right by Ranta wobbles ... POP! a little red mitten bursts out of the snow (hook: something hiding)
      -> Ranta hops (surprise) -> the mitten looks left, right: it is alone (one mitten, no pair)
      -> Ranta walks closer, leans in to look ... BOOP! the mitten's thumb springs up and boops his glass (joke) -> he hops back
      -> sad: it droops, cold and gray, an icy tear -> Ranta is sad (blue fire) -> idea
      -> share: one spark into the mitten -> it glows warm red, the heart on it lights up
      -> PEAK (new): its loose yarn end glows and draws a line of light up across the sky, to a far roof
         -> at the end of the line, a tiny dark mitten lights up: the other one! -> it slides down the glowing yarn to its pair
      -> the two mittens hug; the glowing yarn becomes one light -> it floats into Ranta's fire (1.35)
      -> Ranta faces front and smiles; all three hop -> button: both thumbs wave; a soft second boop (callback)
Changes vs ep39-41: first image (hiding in snow and popping out; not lights popping, not steam, not a sneeze),
partner type (object: a knitted mitten), title form ("Two X, One Y"), peak (a line of light drawn across the sky that
finds someone far away; not a sky of snow, not a heart, not notes that light stars).
Refs: USE NEXT 1 (one tiny joke: thumb boop + soft callback), 2 (frame 0 shows the problem, read in one second).
The other mitten is already on the far roof (dark and tiny) from frame 0, for rewatchers.
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 42
EP_TITLE = "Two Mittens, One Light"
SYNOPSIS = "A little mitten pops out of the snow, all alone and cold. Ranta shares a spark, and a line of light flies across the sky to find the other mitten!"
STORY = 26.0
DUR = STORY + TITLE_LEN
CAPTION = None
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
START_X = 1255
CLOSE_X = 1330
PX = 1580                        # mitten 1
PX2 = 1770                       # where mitten 2 lands
M = 1.55                         # mitten size
SIT_Y = GROUND - 4
POSTER_T = 16.6
EGG_POS = (1128, GROUND - 2)
POP = 0.45
LAND = 1.15
LEAN0, BOOP = 5.0, 5.6
SPARK0, SPARK1 = 9.8, 10.6
WARM0 = 10.6
YARN0, YARN1 = 12.4, 14.9        # the line of light is drawn
FAR_LIT = 15.0
SLIDE0, SLIDE1 = 15.9, 17.3
HUG = 17.5
GATHER0 = 18.3
PEAK = 19.0
HC = (1500, 330)
DOWN0, DOWN1 = 19.1, 20.3
FRONT = 21.0
JOY = (21.8, 22.6)
WAVE0 = 23.6
BOOP2 = 25.0
FAR = (1790, 452)                # the far roof (where mitten 2 waits)
FAR_ROOF_Y = 470

_r = random.Random(4242)

def bez(u):
    a = (PX + 40, SIT_Y - 30); c = (1380, 60); b = (FAR[0] - 10, FAR[1] - 20)
    x = (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0]
    y = (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1]
    return x, y

def stars(): return base_stars(seed=424)

# ---------------------------------------------------------------- ranta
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

def ranta_state(t):
    st = ranta(x=START_X)
    mx, my = PX, SIT_Y - 90 * M
    if t < POP:                                       # the snow pile wobbles
        st.update(mouth="o"); look_at(st, PX, SIT_Y - 40)
    elif t < 1.2:                                     # POP -> surprise hop
        k = seg(t, POP, 1.2)
        st.update(mouth="o", lookx=1.0, looky=-0.3 + 0.4 * k, y=GROUND - math.sin(k * math.pi) * 75,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi),
                  lean=-0.15 * math.sin(k * math.pi))
    elif t < 2.8:                                     # stare
        st.update(mouth="line"); look_at(st, mx, my)
    elif t < 4.0:                                     # walk closer
        walk_seg(st, t, 2.8, 4.0, START_X, CLOSE_X, rate=6, bob=9)
        st.update(mouth="line", lean=0.08 * st["walking"]); look_at(st, mx, my)
    else:
        st.update(x=CLOSE_X, mouth="line"); look_at(st, mx, my)
    if LEAN0 <= t < BOOP:                             # leans in close to look ...
        k = ease(seg(t, LEAN0, BOOP - 0.1))
        st.update(lean=0.30 * k, mouth="line", lookx=1.0, looky=0.35)
    if BOOP <= t < BOOP + 0.75:                       # ... BOOP! hops back
        k = seg(t, BOOP, BOOP + 0.75)
        st.update(mouth="o", lookx=1.0, looky=0.2, y=GROUND - math.sin(k * math.pi) * 70,
                  x=CLOSE_X - 30 * math.sin(k * math.pi), lean=lerp(0.3, 0, ease(seg(t, BOOP, BOOP + 0.2))) - 0.18 * math.sin(k * math.pi),
                  flame=1.0 + 0.6 * math.sin(k * math.pi), squash=1 + 0.1 * math.sin(k * math.pi * 2))
    if BOOP + 0.75 <= t < 7.0:
        st.update(mouth="o" if t < 6.6 else "line", lookx=1.0, looky=0.4)
    if 7.0 <= t < 8.6:                                # sad
        k = ease(seg(t, 7.0, 7.5))
        st.update(sad=k, mouth="sad", lookx=1.0, looky=0.5, flame=1 - 0.2 * k, lean=0.06 * k)
    if 8.6 <= t < 9.6:                                # idea
        k = seg(t, 8.6, 9.5)
        st.update(sad=0.8 * (1 - ease(seg(t, 8.6, 8.75))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7, lean=0.0)
    if 9.6 <= t < YARN0:                              # share: one spark
        fl = 1.0 - 0.68 * ease(seg(t, SPARK0, SPARK0 + 0.3))
        st.update(lean=0.25 * ease(seg(t, 9.6, 9.9)) * (1 - ease(seg(t, 11.0, 11.6))), lookx=1.0, looky=0.3, mouth="smile",
                  flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SPARK0, 10.9))))
        if t > 11.1: st["mouth"] = "grin"
    if YARN0 <= t < DOWN0:                            # follows the line of light, sees the far mitten, the slide, the hug
        st.update(flame=0.32, glassb=0.72, mouth="o")
        if t < YARN1:
            x, y = bez(ease(seg(t, YARN0, YARN1))); look_at(st, x, y)
        elif t < SLIDE0:
            look_at(st, *FAR)
            if t > FAR_LIT + 0.2: st["mouth"] = "grin"
        elif t < SLIDE1:
            x, y = m2_pos(t); look_at(st, x, y); st["mouth"] = "o"
        else:
            look_at(st, (PX + PX2) / 2, SIT_Y - 100); st["mouth"] = "grin"
            if HUG <= t < GATHER0: st["mouth"] = "smile"
            if t >= GATHER0: look_at(st, *HC); st["mouth"] = "o"
    if t >= DOWN0:                                    # the light floats into his fire
        bx, by = ball_pos(t); look_at(st, bx, by)
        g = ease(seg(t, DOWN1, DOWN1 + 1.0))
        st.update(mouth="o", flame=lerp(0.32, 1.35, g), glassb=lerp(0.72, 1.1, g))
        if t >= DOWN1 + 0.1: st.update(mouth="grin", lookx=0.3, looky=lerp(-1.0, -0.4, ease(seg(t, DOWN1 + 0.1, DOWN1 + 0.7))))
    if t >= FRONT:                                    # face front and smile
        k = ease(seg(t, FRONT, FRONT + 0.6))
        st.update(lookx=lerp(0.3, 0.0, k), looky=lerp(-0.4, 0.1, k), mouth="grin",
                  flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
        for h0 in JOY:
            kk = hop(st, t, h0, 0.7, 100, 0.14)
            if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
        if WAVE0 <= t < BOOP2 - 0.6:                  # waves back: a happy side-to-side sway
            st.update(lean=0.10 * math.sin((t - WAVE0) * 9), lookx=0.6, looky=0.2)
        if BOOP2 - 0.6 <= t < BOOP2:                  # leans in again ...
            st.update(lean=0.22 * ease(seg(t, BOOP2 - 0.6, BOOP2 - 0.1)), lookx=1.0, looky=0.3, mouth="smile")
        if BOOP2 <= t:                                # ... a soft boop: tiny hop, big grin
            k = seg(t, BOOP2, BOOP2 + 0.5)
            st.update(lean=0.22 * (1 - ease(k)), y=GROUND - math.sin(k * math.pi) * 35, mouth="grin",
                      lookx=lerp(1.0, 0.0, ease(seg(t, BOOP2 + 0.4, BOOP2 + 0.9))), looky=0.1)
    if st.get("blink", 0) < 1.0:
        st["blink"] = blink_at(t, BLINKS)
    return st

# ---------------------------------------------------------------- partner: a little knitted mitten
M_BLINKS = [2.4, 4.3, 9.2, 13.6, 20.4, 23.0]

def bump(t, t0, dur, h):
    if not (t0 <= t < t0 + dur): return 0.0, 1.0
    k = seg(t, t0, t0 + dur)
    if k < 0.18: return 0.0, 1 - 0.2 * math.sin(k / 0.18 * math.pi)
    kk = (k - 0.18) / 0.82
    lift = math.sin(kk * math.pi) * h
    sq = 1 + 0.1 * math.sin(kk * math.pi) if kk < 0.85 else 1 - 0.18 * math.sin((kk - 0.85) / 0.15 * math.pi)
    return lift, sq

def m1_state(t):
    c = dict(x=PX, y=SIT_Y, sq=1.0, warm=0.0, frost=1.0, eyes=1, mouth=0, lx=-0.4, ly=0.0, tear=0.0, rot=0.0,
             thumb=200.0, scale=1.0, vis=1.0, heart=0.0)
    shiver = math.sin(t * 60) * 0.02
    if t < POP:                                       # hidden in the snow pile
        c["vis"] = 0.0
    elif t < LAND + 0.25:                             # POP: bursts up and out, lands with a squash
        k = seg(t, POP, LAND)
        c.update(y=SIT_Y - math.sin(k * math.pi) * 170, eyes=2, thumb=250, rot=0.25 * math.sin(k * math.pi * 2))
        if t >= LAND:
            kk = seg(t, LAND, LAND + 0.25); c.update(sq=1 - 0.18 * math.sin(kk * math.pi), eyes=1, rot=0.0)
    elif t < 2.8:                                     # looks right ... looks left ... alone
        k = seg(t, 1.4, 2.6)
        c.update(lx=1.0 if k < 0.45 else -1.0, ly=0.0, rot=0.08 * math.sin(k * math.pi * 2) + shiver, thumb=205)
        if t > 2.5: c.update(thumb=lerp(205, 170, seg(t, 2.5, 2.8)), ly=0.3)
    elif t < BOOP:                                    # it hops twice, calling; then looks at Ranta
        c.update(lx=-0.6, ly=0.1, rot=shiver, thumb=175)
        for h0 in (3.6, 4.3):
            if h0 <= t < h0 + 0.55:
                lift, sq = bump(t, h0, 0.55, 40); c.update(y=SIT_Y - lift, sq=sq, ly=-0.8, lx=0.6 if h0 > 4 else -0.2, mouth=1)
        if t >= LEAN0: c.update(lx=-1.0, ly=-0.1, eyes=1)
    elif t < 7.0:                                     # BOOP: the thumb springs up ... oops
        k = seg(t, BOOP - 0.08, BOOP + 0.12)
        c.update(thumb=lerp(175, 228, ease_out(k)), lx=-1.0, ly=0.0, rot=shiver)
        if t >= BOOP + 0.12: c.update(eyes=2, mouth=1)
        if t >= BOOP + 0.8: c.update(eyes=1, mouth=1, thumb=lerp(228, 262, ease(seg(t, BOOP + 0.8, BOOP + 1.1))),
                                       lx=-0.6, ly=0.3)          # oops: thumb over its mouth
    elif t < 8.8:                                     # droops; icy tear
        c.update(sq=0.92, eyes=0, ly=0.4, tear=seg(t, 7.0, 8.6), rot=shiver * 0.5, thumb=lerp(262, 160, ease(seg(t, 7.0, 7.4))))
    elif t < SPARK1:                                  # looks up at Ranta, watches the spark
        c.update(sq=0.95, eyes=1, lx=-1.0, ly=-0.2, rot=shiver * 0.5, thumb=165)
        if t > 10.0: c.update(ly=-0.6, lx=-0.6)
    else:
        k = ease(seg(t, WARM0, WARM0 + 0.8))
        c.update(warm=k, frost=1 - k, eyes=1, lx=-1.0, ly=0.0, thumb=lerp(165, 215, k), heart=k)
        if t < 11.3: c["sq"] = 1 - 0.1 * math.sin(seg(t, SPARK1, 11.3) * math.pi)
        if 11.3 <= t < YARN0:                         # happy wiggle
            c.update(eyes=2, mouth=1, rot=0.07 * math.sin((t - 11.3) * 14))
        if YARN0 <= t < SLIDE1:                       # watches the line of light
            if t < YARN1:
                x, y = bez(ease(seg(t, YARN0, YARN1))); c.update(lx=clamp((x - PX) / 200, -1, 1), ly=-1.0, mouth=1)
            else:
                c.update(lx=1.0, ly=-1.0, mouth=1, eyes=1)
                if t > FAR_LIT + 0.2: c.update(eyes=2, thumb=240 + 20 * math.sin(t * 12))
            if SLIDE0 <= t: c.update(eyes=1, mouth=1, lx=1.0, ly=lerp(-1.0, 0.0, seg(t, SLIDE0, SLIDE1)))
        if SLIDE1 <= t < DOWN0:                       # the hug
            k = ease(seg(t, HUG - 0.2, HUG + 0.2)) * (1 - ease(seg(t, GATHER0, GATHER0 + 0.4)))
            c.update(rot=-0.16 * k, x=PX + 22 * k, eyes=2, mouth=0, lx=1.0)
            if t >= GATHER0: c.update(eyes=1, ly=-1.0, lx=-0.3, mouth=1)
        if DOWN0 <= t < FRONT:
            c.update(lx=-0.9, ly=lerp(-1.0, 0.0, ease(seg(t, DOWN0, DOWN1))), mouth=1)
        elif t >= FRONT:
            c.update(lx=-0.5, ly=0.2, eyes=2, mouth=1)
            for h0 in JOY:
                lift, sq = bump(t, h0, 0.7, 80)
                if h0 <= t < h0 + 0.7: c.update(y=SIT_Y - lift, sq=sq)
            if WAVE0 <= t < BOOP2 - 0.3: c["thumb"] = 235 + 25 * math.sin((t - WAVE0) * 10)
            if BOOP2 - 0.3 <= t:
                k = seg(t, BOOP2 - 0.12, BOOP2 + 0.1)
                c.update(thumb=lerp(215, 232, math.sin(k * math.pi)), lx=-1.0, ly=0.0, eyes=2 if t > BOOP2 + 0.2 else 1)
    return c

def m2_pos(t):
    """mitten 2 slides down the glowing yarn, then hops to its place"""
    if t < SLIDE0: return FAR
    k = seg(t, SLIDE0, SLIDE1)
    if k < 0.75:
        u = 1 - ease_in(k / 0.75) ** 0.6 * 0.80
        x, y = bez(u); return x + 8, y + 30
    x0, y0 = bez(0.2); x0 += 8; y0 += 30
    kk = (k - 0.75) / 0.25
    return lerp(x0, PX2, kk), lerp(y0, SIT_Y, kk) - math.sin(kk * math.pi) * 60

def m2_state(t):
    c = dict(x=FAR[0], y=FAR[1], sq=1.0, warm=0.0, frost=0.0, eyes=0, mouth=0, lx=-0.5, ly=0.2, tear=0.0, rot=0.0,
             thumb=200.0, scale=0.36, vis=1.0, heart=0.0, dark=1.0)
    if t >= FAR_LIT:
        k = ease(seg(t, FAR_LIT, FAR_LIT + 0.5))
        c.update(warm=k, heart=k, dark=1 - k, eyes=1 if t > FAR_LIT + 0.15 else 0, lx=-1.0, ly=0.4)
        if FAR_LIT + 0.3 <= t < SLIDE0:               # jumps up and down, so happy
            lift, sq = bump(t, FAR_LIT + 0.3, 0.5, 30); lift2, sq2 = bump(t, FAR_LIT + 0.8, 0.5, 30)
            c.update(y=FAR[1] - lift - lift2, sq=sq * sq2, eyes=2, mouth=1, thumb=245)
    if t >= SLIDE0:
        x, y = m2_pos(t); k = seg(t, SLIDE0, SLIDE1)
        c.update(x=x, y=y, scale=lerp(0.36, 1.0, ease(k)), eyes=2, mouth=1, thumb=250, rot=-0.25 * math.sin(k * math.pi))
        if t >= SLIDE1:
            kk = seg(t, SLIDE1, SLIDE1 + 0.25); c.update(sq=1 - 0.16 * math.sin(kk * math.pi), rot=0.0, eyes=1, lx=-1.0, ly=0.0)
            k = ease(seg(t, HUG - 0.2, HUG + 0.2)) * (1 - ease(seg(t, GATHER0, GATHER0 + 0.4)))
            c.update(rot=0.16 * k, x=PX2 - 22 * k, thumb=215)
            if HUG - 0.2 <= t < GATHER0: c.update(eyes=2, mouth=0)
            if t >= GATHER0: c.update(eyes=1, ly=-1.0, lx=-0.6, mouth=1)
            if t >= DOWN0: c.update(lx=-1.0, ly=lerp(-1.0, 0.0, ease(seg(t, DOWN0, DOWN1))))
            if t >= FRONT:
                c.update(lx=-0.7, ly=0.2, eyes=2, mouth=1)
                for h0 in JOY:
                    lift, sq = bump(t, h0 + 0.08, 0.7, 80)
                    if h0 + 0.08 <= t < h0 + 0.78: c.update(y=SIT_Y - lift, sq=sq)
                if WAVE0 <= t: c["thumb"] = 235 + 25 * math.sin((t - WAVE0) * 10 + 1.5)
    return c

def draw_mitten(frame, t, c, flip=1, blinks=M_BLINKS):
    if c["vis"] <= 0: return
    S = 760; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2 + 230
    sc = c["scale"] * M; sq = c["sq"]; sx, sy = sc / sq ** 0.5, sc * sq
    X = lambda v: ox + v * flip * sx
    Y = lambda v: oy + v * sy
    w = c["warm"]; dk = c.get("dark", 0.0)
    body = mix((150, 156, 188), (222, 70, 76), w)
    knit = mix((128, 134, 168), (184, 46, 56), w)
    cuff = mix((196, 204, 226), (255, 240, 226), w)
    if dk > 0:
        body = mix(body, (58, 52, 76), dk); knit = mix(knit, (50, 44, 66), dk); cuff = mix(cuff, (70, 64, 88), dk)
    lw = max(3, int(7 * sc / M))
    # thumb (behind the body)
    ang = math.radians(c["thumb"])
    bx, by = -46, -92
    pts = []
    for i in range(24):
        a = i / 24 * 2 * math.pi
        lx_, ly_ = 30 + math.cos(a) * 34, math.sin(a) * 21
        px_ = bx + lx_ * math.cos(ang) - ly_ * math.sin(ang)
        py_ = by + lx_ * math.sin(ang) + ly_ * math.cos(ang)
        pts.append((X(px_), Y(py_)))
    d.polygon(pts, fill=body + (255,), outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=lw)
    # palm
    x0, x1 = sorted((X(-56), X(56)))
    d.rounded_rectangle((x0, Y(-178), x1, Y(-28)), radius=int(52 * sx), fill=body + (255,), outline=INK, width=lw)
    for row in range(3):                              # knit stitches
        yy = -70 + row * 16
        for col in range(5):
            xx = -36 + col * 18
            d.line((X(xx - 6), Y(yy - 6), X(xx), Y(yy + 2), X(xx + 6), Y(yy - 6)), fill=knit + (255,), width=max(2, int(3 * sc / M)))
    # cuff with stripes
    x0, x1 = sorted((X(-60), X(60)))
    d.rounded_rectangle((x0, Y(-42), x1, Y(0)), radius=int(12 * sx), fill=cuff + (255,), outline=INK, width=lw)
    d.rectangle((x0 + lw, Y(-29), x1 - lw, Y(-21)), fill=knit + (255,))
    # heart
    hc = mix((170, 160, 190), (255, 200, 120), c["heart"])
    if dk > 0: hc = mix(hc, (70, 64, 88), dk)
    hx, hy = 0, -112 + 40
    hx_, hy_ = 0, -112
    # face
    ex_off, ey_off = c["lx"] * 7 * flip, c["ly"] * 6
    bl = blink_at(t, blinks)
    for side in (-1, 1):
        cx, cy = hx_ + side * 22, hy_ - 14
        ex, ey = cx + ex_off, cy + ey_off
        if c["eyes"] == 1 and bl < 0.6:
            eh = 20 * (1 - bl) + 4
            d.ellipse((X(ex) - 9 * sx, Y(ey - eh / 2), X(ex) + 9 * sx, Y(ey + eh / 2)), fill=(40, 22, 30, 255))
            d.ellipse((X(ex) - 5 * sx, Y(ey - eh / 2 + 3), X(ex), Y(ey - eh / 2 + 8)), fill=(255, 255, 255, 255))
        elif c["eyes"] == 2:
            d.arc((X(cx) - 11 * sx, Y(cy - 4), X(cx) + 11 * sx, Y(cy + 11)), 200, 340, fill=INK, width=max(3, int(6 * sc / M)))
        else:
            d.arc((X(cx) - 11 * sx, Y(cy - 6), X(cx) + 11 * sx, Y(cy + 7)), 20, 160, fill=INK, width=max(3, int(6 * sc / M)))
        d.ellipse((X(hx_ + side * 38) - 10 * sx, Y(hy_ + 2), X(hx_ + side * 38) + 10 * sx, Y(hy_ + 12)),
                  fill=mix((200, 180, 210), (255, 150, 160), w) + (int(200 * (1 - dk)),))
    mx_ = hx_ + ex_off * 0.5
    if c["mouth"]:
        d.ellipse((X(mx_) - 8 * sx, Y(hy_ + 4), X(mx_) + 8 * sx, Y(hy_ + 18)), fill=(120, 40, 50, 255), outline=INK)
    else:
        d.arc((X(mx_) - 10 * sx, Y(hy_ - 2), X(mx_) + 10 * sx, Y(hy_ + 12)), 20, 160, fill=INK, width=max(3, int(5 * sc / M)))
    # heart on the palm
    r = 9
    d.ellipse((X(hx - r) - r * sx, Y(hy - r) - 0, X(hx - r) + r * sx, Y(hy + r) - 0), fill=hc + (255,))
    d.ellipse((X(hx + r) - r * sx, Y(hy - r), X(hx + r) + r * sx, Y(hy + r)), fill=hc + (255,))
    d.polygon([(X(hx) - 2 * r * sx, Y(hy + 2)), (X(hx) + 2 * r * sx, Y(hy + 2)), (X(hx), Y(hy + 2.4 * r))], fill=hc + (255,))
    if c["frost"] > 0.05:                             # frost specks
        a = int(230 * c["frost"])
        for k in range(10):
            fx, fy = -48 + (k * 37) % 96, -172 + (k * 23) % 50
            d.ellipse((X(fx) - 4 * sx, Y(fy - 4), X(fx) + 4 * sx, Y(fy + 4)), fill=(235, 245, 255, a))
    if c["tear"] > 0.05:
        k = c["tear"]; tx, ty = hx_ - 24, hy_ - 6 + 34 * k
        d.ellipse((X(tx) - 5 * sx, Y(ty - 7), X(tx) + 5 * sx, Y(ty + 7)), fill=(190, 225, 255, int(230 * (1 - 0.5 * k))))
    if abs(c["rot"]) > 0.002:
        lay = lay.rotate(-math.degrees(c["rot"]) * flip, resample=Image.BICUBIC, center=(ox, oy))
    paste(frame, lay, c["x"] - ox, c["y"] - oy)

def cuff_pt(c, flip=1):
    return c["x"] + 50 * flip * c["scale"] * M, c["y"] - 22 * c["scale"] * M

# ---------------------------------------------------------------- far roof, snow pile, yarn
SNOW = [(_r.uniform(-1, 1), _r.uniform(0.3, 1), _r.uniform(6, 13)) for _ in range(26)]
SPARKS = [dict(a=_r.uniform(0, 6.28), v=_r.uniform(250, 560), s=_r.uniform(4, 10)) for _ in range(36)]
PCOL = [(255, 214, 140), (255, 170, 190), (255, 120, 120)]

def draw_far_roof(frame):
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle((1690, FAR_ROOF_Y, 1940, GROUND - 168), fill=(30, 25, 46, 255))
    d.rectangle((1680, FAR_ROOF_Y - 10, 1950, FAR_ROOF_Y + 6), fill=(44, 38, 62, 255))
    d.rectangle((1680, FAR_ROOF_Y - 14, 1950, FAR_ROOF_Y - 8), fill=(220, 228, 245, 255))   # snow on the edge
    for i, (wx, wy) in enumerate([(1720, 540), (1800, 540), (1880, 600), (1720, 680), (1840, 760), (1760, 840)]):
        on = i % 3 != 1
        d.rectangle((wx, wy, wx + 34, wy + 44), fill=(255, 200, 120, 150) if on else (50, 44, 70, 255))

def draw_snow_pile(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    if t < POP:                                       # it wobbles
        wob = math.sin(t * 40) * 6 * seg(t, 0.0, 0.3)
        d.ellipse((PX - 135 + wob, SIT_Y - 215, PX + 135 + wob, SIT_Y + 40), fill=(226, 234, 250, 255), outline=INK, width=6)
        d.ellipse((PX - 80 + wob, SIT_Y - 195, PX - 20 + wob, SIT_Y - 165), fill=(255, 255, 255, 200))
        d.rectangle((PX - 140, SIT_Y + 4, PX + 140, SIT_Y + 50), fill=(26, 22, 36, 255))
    elif t < POP + 1.0:                               # snow bursts out
        k = seg(t, POP, POP + 1.0)
        for (ax, ay, s) in SNOW:
            x = PX + ax * 260 * ease_out(k); y = SIT_Y - 70 - ay * 260 * math.sin(min(1, k * 1.4) * math.pi * 0.6) + 300 * k * k
            if y > SIT_Y: continue
            r = s * (1 - 0.4 * k)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 246, 255, int(255 * (1 - k * 0.7))))
    if t >= POP:                                      # a little snow left on the roof
        d.ellipse((PX - 130, SIT_Y - 10, PX + 130, SIT_Y + 12), fill=(210, 220, 242, 255))

def draw_yarn(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    c1 = m1_state(t)
    if YARN0 - 0.4 <= t < SLIDE1:                     # the glowing line across the sky
        u_end = ease(seg(t, YARN0, YARN1))
        fade = 1 - seg(t, SLIDE1 - 0.4, SLIDE1)
        if t < YARN0:                                 # the loose yarn end lifts and starts to glow
            k = seg(t, YARN0 - 0.4, YARN0); x, y = bez(0.0)
            add_glow(frame, x, y, 60, (255, 120, 110), 0.7 * k)
        n = max(2, int(60 * u_end))
        pts = [bez(i / 60) for i in range(n + 1)]
        if len(pts) >= 2:
            d.line(pts, fill=(255, 150, 140, int(200 * fade)), width=12)
            d.line(pts, fill=(255, 236, 220, int(255 * fade)), width=5)
            hx, hy = pts[-1]
            if t < YARN1 + 0.2:
                add_glow(frame, hx, hy, 120, (255, 190, 150), 0.9 * fade)
                d.ellipse((hx - 12, hy - 12, hx + 12, hy + 12), fill=(255, 248, 230, 255))
            for j in range(0, len(pts), 6):           # twinkles along the yarn
                x, y = pts[j]; a = 0.5 + 0.5 * math.sin(t * 8 + j)
                add_glow(frame, x, y, 34, (255, 200, 170), 0.35 * a * fade)
    if t >= SLIDE1:                                   # a little mitten string now joins the pair
        c2 = m2_state(t)
        a = cuff_pt(c1, 1); b = cuff_pt(c2, -1)
        if t >= DOWN0: return
        sag = 50 + 10 * math.sin(t * 3)
        pts = [(lerp(a[0], b[0], i / 20), lerp(a[1], b[1], i / 20) + math.sin(i / 20 * math.pi) * sag) for i in range(21)]
        g = 1 - seg(t, GATHER0, PEAK)
        d.line(pts, fill=(200, 60, 70, 255), width=7)
        d.line(pts, fill=(255, 220, 200, int(200 * g)), width=3)

def draw_partners(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    c1, c2 = m1_state(t), m2_state(t)
    for c in (c1, c2):
        if c["vis"] <= 0: continue
        cx, cy = c["x"], c["y"] - 95 * M * c["scale"]
        if c["warm"] > 0.02: add_glow(frame, cx, cy, 360 * c["scale"] * (0.5 + 0.5 * c["warm"]), (255, 150, 130), 0.32 * c["warm"])
        if c["frost"] > 0.05: add_glow(frame, cx, cy, 240, (160, 190, 255), 0.2 * c["frost"])
        if c["scale"] > 0.9 and abs(c["y"] - SIT_Y) < 300:
            hh = clamp((SIT_Y - c["y"]) / 300); sw = 90 * (1 - 0.6 * hh)
            d.ellipse((c["x"] - sw, GROUND - 10, c["x"] + sw, GROUND + 14), fill=(5, 0, 15, int(110 * (1 - 0.7 * hh))))
    draw_mitten(frame, t, c2, flip=-1, blinks=[b + 0.7 for b in M_BLINKS])
    draw_mitten(frame, t, c1, flip=1)

def ball_size(t): return 18 + 62 * ease(seg(t, PEAK - 0.5, PEAK + 0.2))

def ball_pos(t):
    if t < DOWN0: return HC[0], HC[1] + math.sin(t * 3) * 6
    k = ease(seg(t, DOWN0, DOWN1))
    tip = (CLOSE_X, GROUND - (372 + 110 * 0.32) * 1.25)
    return lerp(HC[0], tip[0], k) + math.sin(k * math.pi * 2) * 50, lerp(HC[1], tip[1] - 30, k)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    draw_far_roof(frame)
    draw_snow_pile(frame, t)
    draw_yarn(frame, t)
    draw_partners(frame, t)
    if SPARK0 <= t < SPARK1 + 0.05:                   # one spark into the mitten
        sx, sy = flame_tip(ranta_state(SPARK0)); ex, ey = PX, SIT_Y - 80 * M
        for j in range(8):
            kk = ease(seg(t - j * 0.035, SPARK0, SPARK1))
            if kk <= 0 or kk >= 1: continue
            x = lerp(sx, ex, kk); y = lerp(sy, ey, kk) - math.sin(kk * math.pi) * 170
            if j == 0:
                add_glow(frame, x, y, 110, (255, 190, 110), 0.9); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 245, 210, 255))
            else:
                add_glow(frame, x, y, 46, (255, 200, 130), 0.5 * (1 - j / 8))
    for (t0, cx_, cy_, big) in ((10.9, PX, SIT_Y - 90 * M, 1.0), (FAR_LIT, FAR[0], FAR[1] - 40, 0.55), (HUG, (PX + PX2) / 2, SIT_Y - 110, 1.1)):
        if t0 <= t < t0 + 1.8:                        # warm bursts
            kk = seg(t, t0, t0 + 1.8)
            add_glow(frame, cx_, cy_, 520 * big * ease_out(kk), (255, 170, 150), 0.55 * (1 - kk))
            for j, sp in enumerate(SPARKS):
                dist = sp["v"] * big * ease_out(kk)
                x = cx_ + math.cos(sp["a"]) * dist; y = cy_ + math.sin(sp["a"]) * dist * 0.7 + 200 * kk * kk; rr = sp["s"] * (1 - kk)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=PCOL[j % 3] + (int(255 * (1 - kk)),))
    if GATHER0 <= t < PEAK + 0.1:                     # the yarn string gives its light to one point
        k = ease(seg(t, GATHER0, PEAK))
        for i in range(16):
            sx_, sy_ = lerp(PX + 60, PX2 - 60, i / 15), SIT_Y - 30 + math.sin(i / 15 * math.pi) * 50
            x, y = lerp(sx_, HC[0], k) + math.sin(i + t * 4) * 30 * (1 - k), lerp(sy_, HC[1], k)
            add_glow(frame, x, y, 46, PCOL[i % 3], 0.6)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 248, 230, 255))

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame)
    for b0, big in ((BOOP, 1.0), (BOOP2, 0.6)):       # boop stars
        if b0 <= t < b0 + 0.45:
            k = seg(t, b0, b0 + 0.45)
            for j in range(4):
                a = -2.0 + j * 0.6
                x = (CLOSE_X + 120) + math.cos(a) * 80 * big * ease_out(k); y = GROUND - 260 + math.sin(a) * 60 * big * ease_out(k)
                r = 9 * big * (1 - k)
                d.polygon(star_poly(x, y, r + 4, t * 3), fill=(255, 230, 150))
    if PEAK - 0.5 <= t < DOWN1 + 0.05:
        bx, by = ball_pos(t); r = ball_size(t) * (1 - 0.55 * ease(seg(t, DOWN1 - 0.5, DOWN1 + 0.05)))
        if t >= DOWN0:
            for i in range(1, 14):
                tt = t - i * 0.04
                if tt < DOWN0: break
                x, y = ball_pos(tt); add_glow(frame, x, y, 70 * (1 - i / 16), (255, 200, 160), 0.5 * (1 - i / 14))
        add_glow(frame, bx, by, r * 5, (255, 180, 150), 0.55)
        add_glow(frame, bx, by, r * 2.2, (255, 235, 190), 0.9)
        d.ellipse((bx - r * 0.6, by - r * 0.6, bx + r * 0.6, by + r * 0.6), fill=(255, 246, 215, 255))
    fx_, fy_ = flame_tip(rs)
    if DOWN1 <= t < DOWN1 + 1.6:
        kk = seg(t, DOWN1, DOWN1 + 1.6)
        add_glow(frame, fx_, fy_ + 60, 440 * ease_out(kk), (255, 200, 120), 0.65 * (1 - kk))
        for sp in SPARKS[:20]:
            dist = sp["v"] * 0.5 * ease_out(kk)
            x = fx_ + math.cos(sp["a"]) * dist; y = fy_ + 60 + math.sin(sp["a"]) * dist * 0.7 + 150 * kk * kk; rr = sp["s"] * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 240, 200, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1460, 840, 1.75), (2.0, 1460, 850, 1.7), (7.0, 1460, 870, 1.8), (9.6, 1450, 850, 1.7), (12.2, 1450, 840, 1.65),
        (14.6, 1520, 620, 1.15), (17.3, 1520, 680, 1.2), (19.0, 1480, 660, 1.2), (21.0, 1470, 790, 1.5), (26.0, 1470, 790, 1.55)])
    if BOOP <= t < BOOP + 0.3:
        a = (1 - seg(t, BOOP, BOOP + 0.3)) * 5; cx += math.sin(t * 90) * a
    return cx, cy, z

def camera_v(t):
    Z0 = 1 / 0.85
    cx, cy, z = keyframes(t, [(0.0, 1480, 830, Z0 * 1.06), (2.0, 1480, 840, Z0 * 1.04), (9.6, 1480, 830, Z0 * 1.04),
                              (12.2, 1480, 820, Z0 * 1.04), (14.4, 1520, 700, Z0 * 0.96), (17.3, 1520, 720, Z0 * 0.96),
                              (19.0, 1500, 690, Z0 * 0.96), (21.0, 1515, 790, Z0), (26.0, 1515, 790, Z0)])
    if BOOP <= t < BOOP + 0.3:
        a = (1 - seg(t, BOOP, BOOP + 0.3)) * 5; cx += math.sin(t * 90) * a
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.4, [57, 60, 64], 45), (1.4, 2.8, [53, 57, 60], 41), (2.8, 5.0, [55, 59, 62], 43),
        (5.0, 7.0, [57, 60, 64], 45), (7.0, 8.6, [50, 53, 57], 38), (8.6, 9.8, [53, 56, 60], 41),
        (9.8, 11.0, [55, 59, 62, 65], 43), (11.0, 12.4, [60, 64, 67, 72], 48), (12.4, 15.0, [53, 57, 60, 64], 41),
        (15.0, 19.1, [57, 60, 64, 67], 45), (19.1, 25.8, [60, 64, 67, 71], 48)])
    # hook: wobble ... POP out of the snow
    for j in range(4): snd.add(snd.tok(500 + j * 60, 0.05), 0.05 + j * 0.1, 0.05, 0.3)
    snd.add(snd.noise(0.5, 3000, 900, lambda x: np.exp(-x * 9)), POP, 0.12, 0.3)
    snd.add(snd.boing(350, 950, 0.35), POP, 0.08, 0.3)
    snd.add(snd.boing(500, 900, 0.3), POP + 0.05, 0.07)
    snd.add(snd.tok(700, 0.08), LAND, 0.07, 0.4)
    snd.play(THEME, 1.6, 0.42, 0.10)
    snd.steps(2.85, 3.95, math.pi / 6, 0.08, (700, 850), 0.1)
    for h0 in (3.6, 4.3): snd.add(snd.musicbox(84, 0.4, 9), h0 + 0.1, 0.04, 0.4)
    # joke: boop!
    snd.add(snd.musicbox(96, 0.3, 12), BOOP, 0.10, 0.2); snd.add(snd.tok(1400, 0.05), BOOP, 0.08, 0.2)
    snd.add(snd.boing(600, 1200, 0.3), BOOP + 0.05, 0.08)
    snd.add(snd.musicbox(79, 0.4, 8), BOOP + 0.85, 0.05, 0.4)
    snd.play([(76, 1), (72, 1), (69, 1.5), (68, 2)], 7.1, 0.45, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), 8.65, 0.06)
    snd.add(snd.musicbox(84), 8.8, 0.11, -0.2); snd.add(snd.musicbox(91), 8.95, 0.12, 0.2)
    # spark ... warm
    for j, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 0.8, 4), SPARK0 + j * 0.12, 0.06, -0.4 + j * 0.2)
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), 10.9 + i * 0.05, 0.07, -0.5 + i * 0.16)
    snd.play(THEME_B, 11.3, 0.36, 0.08, pan=0.3)
    # the line of light
    snd.add(snd.noise(2.5, 1500, 7000, lambda x: np.sin(np.pi * np.clip(x / 2.5, 0, 1)) ** 2), YARN0, 0.03, 0.2)
    for i in range(12): snd.add(snd.musicbox(PENTA[min(10, 2 + i)], 1.0, 5), YARN0 + i * 0.2, 0.045, -0.5 + i * 0.09)
    for i, m in enumerate([84, 88, 91, 96]): snd.add(snd.musicbox(m, 2.0, 2), FAR_LIT + i * 0.05, 0.07, 0.5)
    snd.add(snd.boing(500, 1000, 0.25), FAR_LIT + 0.35, 0.05, 0.5); snd.add(snd.boing(500, 1000, 0.25), FAR_LIT + 0.85, 0.05, 0.5)
    snd.add(snd.noise(1.2, 900, 4000, lambda x: np.sin(np.pi * np.clip(x / 1.2, 0, 1))), SLIDE0, 0.05, 0.4)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 0.8, 5), SLIDE0 + i * 0.18, 0.04, 0.4 - i * 0.1)
    snd.add(snd.tok(650, 0.08), SLIDE1, 0.07, 0.3)
    for i, m in enumerate([72, 76, 79, 84, 88]): snd.add(snd.musicbox(m, 3.0, 1.4), HUG + i * 0.06, 0.07, -0.3 + i * 0.15)
    snd.add(snd.noise(0.6, 6000, 1500, lambda x: np.sin(np.pi * np.clip(x / 0.6, 0, 1)) ** 2), GATHER0, 0.035, 0.0)
    for i, m in enumerate([79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), PEAK + i * 0.06, 0.07, -0.3 + i * 0.15)
    for i in range(7): snd.add(snd.musicbox(PENTA[10 - i], 1.2, 4), DOWN0 + i * 0.17, 0.04, 0.2 - i * 0.1)
    for i, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 2.5, 1.5), DOWN1 + i * 0.08, 0.08, -0.3 + i * 0.2)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # button: waves ... a soft boop
    for j in range(4): snd.add(snd.musicbox(88 + (j % 2) * 3, 0.3, 10), WAVE0 + j * 0.3, 0.035, 0.4)
    snd.add(snd.musicbox(96, 0.3, 12), BOOP2, 0.06, 0.2); snd.add(snd.boing(600, 1100, 0.25), BOOP2 + 0.05, 0.05)
    snd.ambience()
    snd.title_music()
