"""Episode 40 "Warm Up, Little Mug!"
Beat: frame 0 -> a little cocoa mug already sits by Ranta; its last curl of steam floats up ... and pops; the cocoa goes cold,
      frost creeps over the rim -> Ranta hops (surprise) -> stare -> walks closer
      -> sad: the mug puffs twice to make steam; only a tiny weak puff comes, and falls; it droops, an icy tear
      -> Ranta is sad (blue fire) -> idea
      -> share: one big spark from his fire dives into the cocoa (plop, a ripple) -> the frost melts, steam comes back, the mug smiles
      -> JOKE: bloop! a marshmallow jumps out of the cup and lands right on top of Ranta's little flame;
         he looks up at it (eyes up), it toasts golden and puffs up; the mug laughs;
         Ranta hops and the toasty marshmallow flies back into the cup, plop
      -> two little hops together
      -> PEAK (new): the mug's steam rises in a tall glowing spiral up the sky and draws a big warm heart
      -> the heart pulls in to one bright light, which floats down into Ranta's fire (1.35)
      -> Ranta faces front and smiles; they hop together
      -> LOOP: one new curl of steam floats up from the cup, the same picture as frame 0 (but warm), so the short replays
Changes vs ep37-39: first image (the last steam curl pops, frost; not falling, not button lights), partner type (food / drink),
title form (a call: "Warm Up, ...!"), peak (a steam spiral that draws a heart; not a sky of snow, not jumps or rings).
Refs: USE NEXT 1 (one tiny joke: toasted marshmallow on his flame), 4 (loop ending: last image = first image).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 40
EP_TITLE = "Warm Up, Little Mug!"
SYNOPSIS = "A little cup of cocoa goes cold on a winter night. Ranta shares a spark, the steam comes back, and a marshmallow jumps right onto his flame! Then the warm steam draws a big heart in the sky."
STORY = 26.5
DUR = STORY + TITLE_LEN
CAPTION = None
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
START_X = 1255
CLOSE_X = 1320
PX = 1585                        # mug x
G = 1.35                         # mug size
SIT_Y = GROUND - 8
POSTER_T = 13.4
POP = 0.8                        # the last steam curl pops
PUFFS = (4.8, 5.6)               # it tries to make steam
SPARK0, SPARK1 = 9.7, 10.5       # one big spark into the cocoa
WARM0 = 10.5
MAL_UP = 11.9                    # bloop: the marshmallow jumps out
MAL_LAND = 12.7                  # ... onto his flame
TOSS = 14.3                      # Ranta hops; it flies back
MAL_HOME = 15.0
STEAM0 = 16.6                    # the steam spiral rises
GATHER0 = 19.8
PEAK = 20.3
HC = (1450, 430)                 # heart center
DOWN0, DOWN1 = 20.4, 21.6
FRONT = 22.4
JOY = (23.2, 24.0)
LOOP0 = 25.2                     # one new steam curl (loop to frame 0)
CUP_TOP = SIT_Y - 176 * G

_r = random.Random(4040)

def stars():
    return base_stars(seed=404)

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
    gx, gy = PX, SIT_Y - 120 * G
    if t < POP:                                       # the last steam curl floats up
        st.update(mouth="o"); look_at(st, PX, CUP_TOP - 80 - 70 * t)
    elif t < 1.5:                                     # pop! -> surprise hop
        k = seg(t, POP + 0.05, 1.5)
        st.update(mouth="o", lookx=1.0, looky=-0.2, y=GROUND - math.sin(k * math.pi) * 75,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi),
                  lean=-0.15 * math.sin(k * math.pi))
    elif t < 3.0:                                     # stare
        st.update(mouth="line"); look_at(st, gx, gy)
    elif t < 4.4:                                     # walk closer
        walk_seg(st, t, 3.0, 4.4, START_X, CLOSE_X, rate=6, bob=9)
        st.update(mouth="line", lean=0.08 * st["walking"]); look_at(st, gx, gy)
    else:
        st.update(x=CLOSE_X, mouth="line"); look_at(st, gx, gy)
    if 6.6 <= t < 8.4:                                # sad
        k = ease(seg(t, 6.6, 7.2))
        st.update(sad=k, mouth="sad", lookx=1.0, looky=0.5, flame=1 - 0.2 * k, lean=0.06 * k)
    if 8.4 <= t < 9.5:                                # idea
        k = seg(t, 8.4, 9.4)
        st.update(sad=0.8 * (1 - ease(seg(t, 8.4, 8.55))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7, lean=0.0)
    if 9.5 <= t < MAL_UP:                             # share: one big spark into the cocoa
        fl = 1.0 - 0.68 * ease(seg(t, SPARK0, SPARK0 + 0.3))
        st.update(lean=0.25 * ease(seg(t, 9.5, 9.8)) * (1 - ease(seg(t, 11.0, 11.6))), lookx=1.0, looky=0.4, mouth="smile",
                  flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SPARK0, 10.8))))
        if t > 11.0: st["mouth"] = "grin"
    if MAL_UP <= t < 15.2:                            # the joke: a marshmallow on his flame
        st.update(flame=0.32, glassb=0.72, mouth="grin", lookx=1.0, looky=0.0)
        if t >= MAL_UP + 0.15: st.update(mouth="o", lookx=0.6, looky=-0.8)
        if t >= MAL_LAND:                             # it lands: bump, eyes up at it
            k = seg(t, MAL_LAND, MAL_LAND + 0.35)
            st.update(mouth="o", lookx=0.0, looky=-1.0, squash=1 - 0.08 * math.sin(k * math.pi),
                      flame=0.32 + 0.25 * math.sin(k * math.pi))
        if t >= 13.9: st.update(mouth="grin", lookx=0.5, looky=-0.6)
        kk = hop(st, t, TOSS, 0.55, 70, 0.12)          # hop: it flies back to the cup
        if kk is not None: st.update(flame=0.32 + 0.2 * math.sin(kk * math.pi))
        if t >= TOSS + 0.3: st.update(lookx=1.0, looky=0.1)
    if 15.2 <= t < STEAM0:                            # joy together
        st.update(flame=0.32, glassb=0.72, mouth="grin"); look_at(st, gx, gy)
        for h0 in (15.3, 15.9): hop(st, t, h0, 0.5, 70, 0.1)
    if STEAM0 <= t < DOWN0:                           # the steam rises and draws a heart
        k = seg(t, STEAM0, 18.6)
        st.update(flame=0.32, glassb=0.72, mouth="o" if t < 18.9 else "grin", lookx=lerp(0.8, 0.4, k), looky=lerp(0.0, -1.0, k))
    if t >= DOWN0:                                    # the light floats into his fire
        bx, by = ball_pos(t); look_at(st, bx, by)
        g = ease(seg(t, DOWN1, DOWN1 + 1.0))
        st.update(mouth="o", flame=lerp(0.32, 1.35, g), glassb=lerp(0.72, 1.1, g))
        if t >= DOWN1 + 0.1: st.update(mouth="grin", lookx=0.3, looky=lerp(-1.0, -0.4, ease(seg(t, DOWN1 + 0.1, DOWN1 + 0.8))))
    if t >= FRONT:                                    # face front and smile
        k = ease(seg(t, FRONT, FRONT + 0.6))
        st.update(lookx=lerp(0.3, 0.0, k), looky=lerp(-0.4, 0.1, k), mouth="grin",
                  flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
        for h0 in JOY:
            kk = hop(st, t, h0, 0.7, 100, 0.14)
            if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
        if t >= LOOP0: st.update(lookx=0.6, looky=-0.6, mouth="smile")
    st["blink"] = blink_at(t, BLINKS)
    return st

# ---------------------------------------------------------------- partner: a little cocoa mug
C_BLINKS = [2.4, 4.3, 9.0, 16.2, 21.0, 23.7, 25.9]

def bump(t, t0, dur, h):
    if not (t0 <= t < t0 + dur): return 0.0, 1.0
    k = seg(t, t0, t0 + dur)
    if k < 0.18: return 0.0, 1 - 0.2 * math.sin(k / 0.18 * math.pi)
    kk = (k - 0.18) / 0.82
    lift = math.sin(kk * math.pi) * h
    sq = 1 + 0.1 * math.sin(kk * math.pi) if kk < 0.85 else 1 - 0.18 * math.sin((kk - 0.85) / 0.15 * math.pi)
    return lift, sq

def mug_state(t):
    c = dict(x=PX, y=SIT_Y, sq=1.0, warm=0.0, steam=0.0, frost=0.0, eyes=1, mouth=0, lx=-0.3, ly=0.0,
             tear=0.0, rot=0.0, mal=1.0)
    if t < 1.6:                                       # the last curl pops; it goes cold
        c.update(warm=0.45 * (1 - ease(seg(t, 0.3, 1.3))), frost=ease(seg(t, 1.0, 1.5)), ly=-1.0, lx=0.0, mouth=0)
        if t > POP: c.update(mouth=2, ly=-0.6)
        if t > 1.2: c.update(rot=math.sin(t * 70) * 0.025, mouth=0, ly=0.3, lx=-0.7)
    elif t < 4.6:
        c.update(frost=1.0, lx=-0.8, ly=0.2, rot=math.sin(t * 60) * 0.012 * (t < 2.4))
    elif t < 6.6:                                     # it puffs twice to make steam
        c.update(frost=1.0, ly=-0.6, lx=0.0)
        for i, s0 in enumerate(PUFFS):
            if s0 <= t < s0 + 0.6:
                k = seg(t, s0, s0 + 0.6)
                c.update(sq=1 - 0.12 * math.sin(clamp(k * 1.6) * math.pi), eyes=2, warm=0.15 * math.sin(k * math.pi) * (1 - 0.5 * i))
        if t >= 6.2:
            k = ease(seg(t, 6.2, 6.6)); c.update(sq=1 - 0.07 * k, eyes=0, ly=0.4)
    elif t < 8.6:                                     # droops; an icy tear
        c.update(frost=1.0, sq=0.93, eyes=0, ly=0.4, tear=seg(t, 6.6, 8.4))
    elif t < SPARK1:                                  # it looks up at Ranta
        c.update(frost=1.0, sq=0.95, eyes=1, lx=-1.0, ly=-0.2)
        if t > 9.9: c.update(ly=-0.8, lx=-0.5)        # watches the spark come
    else:
        k = ease(seg(t, WARM0, WARM0 + 1.0))
        c.update(warm=k, frost=1 - k, steam=ease(seg(t, WARM0 + 0.3, WARM0 + 1.4)), eyes=1, lx=-1.0, ly=0.0, mouth=1 if t > 11.0 else 2)
        if t < 10.9: c["sq"] = 1 - 0.1 * math.sin(seg(t, SPARK1, 10.9) * math.pi)
        elif t < 11.3: c["sq"] = 1 + 0.08 * math.sin(seg(t, 10.9, 11.3) * math.pi)
        if MAL_UP <= t < MAL_HOME:                    # the joke
            c["mal"] = 0.0
            if t < MAL_UP + 0.25:
                c.update(sq=1 - 0.12 * math.sin(seg(t, MAL_UP, MAL_UP + 0.25) * math.pi), mouth=2, eyes=2)
            elif t < 13.2: c.update(mouth=2, lx=-1.0, ly=-1.0)
            elif t < TOSS:                            # it laughs
                c.update(mouth=1, eyes=2, rot=math.sin(t * 22) * 0.05, lx=-1.0)
            else: c.update(mouth=2, lx=-1.0, ly=-0.8)
        if MAL_HOME <= t < 15.4:                      # plop, home again
            c.update(sq=1 - 0.1 * math.sin(seg(t, MAL_HOME, 15.4) * math.pi), eyes=2, mouth=1)
        if 15.2 <= t < STEAM0:
            for h0 in (15.3, 15.9):
                lift, sq = bump(t, h0, 0.5, 50)
                if h0 <= t < h0 + 0.5: c.update(y=SIT_Y - lift, sq=sq, eyes=2)
        elif STEAM0 <= t < DOWN0:                     # it looks up at its steam
            c.update(ly=-1.0, lx=-0.2, eyes=2 if 18.6 < t < 19.6 else 1, mouth=1, steam=1.0)
        elif DOWN0 <= t < FRONT:
            c.update(lx=-0.9, ly=lerp(-1.0, 0.0, ease(seg(t, DOWN0, DOWN1))))
        elif t >= FRONT:
            c.update(lx=-0.5, ly=0.2, eyes=2)
            for h0 in JOY:
                lift, sq = bump(t, h0, 0.7, 90)
                if h0 <= t < h0 + 0.7: c.update(y=SIT_Y - lift, sq=sq)
            if t >= LOOP0: c.update(eyes=1, ly=-1.0, lx=0.0)
    return c

def draw_mug(frame, t, c):
    S = 900; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2 + 300
    sq = c["sq"]; sx, sy = 1 / sq ** 0.5, sq
    X = lambda v: ox + v * sx * G
    Y = lambda v: oy + v * sy * G
    w = c["warm"]
    body = mix((150, 160, 192), (236, 98, 112), w)
    band = mix((192, 198, 218), (255, 236, 214), w)
    rim = mix((176, 184, 208), (255, 170, 176), w)
    cocoa = mix((92, 86, 104), (146, 84, 58), w)
    # handle (right side)
    d.arc((X(52), Y(-142), X(132), Y(-44)), -90, 90, fill=INK, width=int(26 * G))
    d.arc((X(60), Y(-134), X(124), Y(-52)), -90, 90, fill=body + (255,), width=int(12 * G))
    # body
    d.rounded_rectangle((X(-82), Y(-172), X(82), Y(0)), radius=int(36 * G), fill=body + (255,), outline=INK, width=8)
    d.rectangle((X(-78), Y(-150), X(78), Y(-134)), fill=band + (255,))
    for k in range(5):                                # little dots on the band
        d.ellipse((X(-60 + k * 30 - 4), Y(-146), X(-60 + k * 30 + 4), Y(-138)), fill=body + (255,))
    d.arc((X(-70), Y(-130), X(-20), Y(-20)), 160, 220, fill=(255, 255, 255, 140), width=8)
    # rim and cocoa
    d.ellipse((X(-82), Y(-186), X(82), Y(-158)), fill=rim + (255,), outline=INK, width=7)
    d.ellipse((X(-66), Y(-181), X(66), Y(-163)), fill=cocoa + (255,))
    if c["mal"] > 0.5:                                # the marshmallow floats in the cocoa
        d.rounded_rectangle((X(10), Y(-186), X(40), Y(-168)), radius=6, fill=mal_col(t) + (255,), outline=INK, width=4)
    if c["frost"] > 0.05:                             # frost on the rim
        a = int(255 * c["frost"])
        for k in range(9):
            ang = math.pi * (0.1 + 0.8 * k / 8)
            fx, fy = -78 * math.cos(ang), -172 + 12 * math.sin(ang) * (1 if k % 2 else -1)
            d.ellipse((X(fx - 5), Y(fy - 5), X(fx + 5), Y(fy + 5)), fill=(235, 245, 255, a))
        d.line((X(-76), Y(-160), X(-70), Y(-140)), fill=(235, 245, 255, a), width=5)
        d.line((X(70), Y(-160), X(76), Y(-142)), fill=(235, 245, 255, a), width=5)
    # face
    hx, hy = 0, -88
    ex_off, ey_off = c["lx"] * 8, c["ly"] * 6
    bl = blink_at(t, C_BLINKS)
    for side in (-1, 1):
        cx, cy = hx + side * 28, hy
        ex, ey = cx + ex_off, cy + ey_off
        if c["eyes"] == 1 and bl < 0.6:
            eh = 22 * (1 - bl) + 4
            d.ellipse((X(ex - 10), Y(ey - eh / 2), X(ex + 10), Y(ey + eh / 2)), fill=(40, 22, 30, 255))
            d.ellipse((X(ex - 6), Y(ey - eh / 2 + 3), X(ex), Y(ey - eh / 2 + 9)), fill=(255, 255, 255, 255))
        elif c["eyes"] == 2:
            d.arc((X(cx - 12), Y(cy - 5), X(cx + 12), Y(cy + 12)), 200, 340, fill=INK, width=6)
        else:
            d.arc((X(cx - 12), Y(cy - 7), X(cx + 12), Y(cy + 7)), 20, 160, fill=INK, width=6)
        d.ellipse((X(hx + side * 52 - 12), Y(hy + 16), X(hx + side * 52 + 12), Y(hy + 28)), fill=(255, 150, 160, 190))
    m = c["mouth"]; mx, my = hx + ex_off * 0.5, hy + 30
    if m == 2:
        d.ellipse((X(mx - 8), Y(my - 2), X(mx + 8), Y(my + 14)), fill=(90, 40, 50, 255), outline=INK, width=4)
    elif m == 1:
        d.chord((X(mx - 15), Y(my - 8), X(mx + 15), Y(my + 15)), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=4)
    else:
        d.arc((X(mx - 12), Y(my + 2), X(mx + 12), Y(my + 16)), 205, 335, fill=INK, width=5)
    if c["tear"] > 0.05:
        k = c["tear"]; tx, ty = hx - 30, hy + 6 + 40 * k
        d.ellipse((X(tx - 6), Y(ty - 8), X(tx + 6), Y(ty + 8)), fill=(190, 225, 255, int(230 * (1 - 0.5 * k))))
    if abs(c["rot"]) > 0.002:
        lay = lay.rotate(-math.degrees(c["rot"]), resample=Image.BICUBIC, center=(X(0), Y(0)))
    paste(frame, lay, c["x"] - ox, c["y"] - oy)

def steam_curl(d, frame, x0, y0, t, ph, strength, h=150, rise=0.0):
    """a soft wavy curl of steam going up from (x0, y0)"""
    if strength <= 0.02: return
    pts = []
    for i in range(12):
        u = i / 11
        pts.append((x0 + math.sin(u * 5 + t * 3 + ph) * 16 * (0.4 + u), y0 - rise - u * h))
    for i in range(len(pts) - 1):
        u = i / 11
        a = int(200 * strength * (1 - u) ** 0.8)
        d.line((pts[i], pts[i + 1]), fill=(255, 246, 238, a), width=max(3, int(14 * (1 - u * 0.6))))

def draw_partner(frame, t):
    c = mug_state(t)
    cx, cy = c["x"], c["y"] - 90 * G
    d = ImageDraw.Draw(frame, "RGBA")
    if c["warm"] > 0.02:
        add_glow(frame, cx, cy, 420 * (0.5 + 0.5 * c["warm"]), (255, 170, 120), 0.32 * c["warm"])
    if c["frost"] > 0.05:
        add_glow(frame, cx, cy, 300, (160, 190, 255), 0.22 * c["frost"])
    hh = clamp((SIT_Y - c["y"]) / 400)
    sw = 125 * (1 - 0.6 * hh)
    d.ellipse((c["x"] - sw, GROUND - 10, c["x"] + sw, GROUND + 18), fill=(5, 0, 15, int(110 * (1 - 0.7 * hh))))
    draw_mug(frame, t, c)
    top = c["y"] - 176 * G * c["sq"]
    if t < POP + 0.05:                                # the last curl floats up and thins
        steam_curl(d, frame, c["x"] - 10, top - 10, t, 0.0, 1 - 0.7 * seg(t, 0.0, POP), h=120, rise=80 * t)
    if POP <= t < POP + 0.45:                         # pop
        k = seg(t, POP, POP + 0.45); y = top - 10 - 80 * POP - 120
        for j in range(6):
            a = j * 1.047
            xx = c["x"] - 10 + math.cos(a) * 40 * ease_out(k); yy = y + math.sin(a) * 40 * ease_out(k)
            rr = 7 * (1 - k)
            d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=(255, 246, 238, int(220 * (1 - k))))
    for i, s0 in enumerate(PUFFS):                    # tiny weak puffs that fall
        if s0 + 0.2 <= t < s0 + 1.2:
            k = seg(t, s0 + 0.2, s0 + 1.2)
            y = top - 20 - math.sin(k * math.pi) * (50 - 20 * i); x = c["x"] + 10 + 30 * k
            rr = 10 * (1 - 0.5 * k)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(225, 230, 245, int(170 * (1 - k))))
    if c["steam"] > 0.02 and t < LOOP0:               # warm steam
        for j, ph in enumerate((0.0, 2.1, 4.2)):
            steam_curl(d, frame, c["x"] - 30 + j * 30, top - 8, t, ph, c["steam"] * (0.7 if STEAM0 <= t < DOWN0 else 1.0), h=130 + 20 * j)
    if t >= LOOP0:                                    # loop: one curl floats up, like frame 0
        k = t - LOOP0
        steam_curl(d, frame, c["x"] - 10, top - 10, t, 0.0, 1.0 * ease(seg(t, LOOP0, LOOP0 + 0.4)), h=120, rise=60 * k)

# ---------------------------------------------------------------- marshmallow
def mal_col(t):
    k = ease(seg(t, 13.0, 13.9))
    return mix((255, 252, 246), (236, 176, 96), k)

def mal_pos(t):
    """world position and size of the flying / toasting marshmallow (None when in the cup)"""
    if not (MAL_UP <= t < MAL_HOME): return None
    cup = (PX + 25 * G, CUP_TOP - 6)
    if t < MAL_LAND:
        k = seg(t, MAL_UP, MAL_LAND)
        tx, ty = flame_tip(ranta_state(MAL_LAND))
        return lerp(cup[0], tx, k), lerp(cup[1], ty - 8, k) - math.sin(k * math.pi) * 230, 1.0, k * 9
    if t < TOSS + 0.1:
        tx, ty = flame_tip(ranta_state(t))
        puff = 1 + 0.3 * ease(seg(t, 13.0, 13.9))
        return tx, ty - 8 - 6 * puff, puff, 0.0
    k = seg(t, TOSS + 0.1, MAL_HOME)
    tx, ty = flame_tip(ranta_state(TOSS + 0.1))
    return lerp(tx, cup[0], k), lerp(ty - 16, cup[1], k) - math.sin(k * math.pi) * 200, 1.3 - 0.3 * k, -k * 9

def draw_mallow(frame, t):
    p = mal_pos(t)
    if p is None: return
    x, y, s, rot = p
    w, h = 34 * s, 26 * s
    lay = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    col = mal_col(t)
    d.rounded_rectangle((60 - w, 60 - h, 60 + w, 60 + h), radius=int(12 * s), fill=col + (255,), outline=INK, width=5)
    d.arc((60 - w + 8, 60 - h + 6, 60 + w - 10, 60 + h - 4), 190, 250, fill=(255, 255, 255, 200), width=4)
    if MAL_LAND <= t < TOSS + 0.1 and t > 13.3:     # it is happy and toasty too
        for side in (-1, 1):
            d.ellipse((60 + side * 10 - 3, 56 - 3, 60 + side * 10 + 3, 56 + 3), fill=(40, 22, 30, 255))
        d.arc((60 - 6, 58, 60 + 6, 68), 20, 160, fill=INK, width=3)
    if abs(rot) > 0.01: lay = lay.rotate(rot * 40, resample=Image.BICUBIC)
    if MAL_LAND <= t < TOSS + 0.1:
        add_glow(frame, x, y, 90, (255, 190, 110), 0.4 * ease(seg(t, 13.0, 13.9)))
    paste(frame, lay, x - 60, y - 60)
    if 13.0 <= t < 13.9:                              # a little toasty shimmer
        d2 = ImageDraw.Draw(frame, "RGBA")
        for j in range(3):
            k = ((t - 13.0) * 1.5 + j * 0.33) % 1.0
            xx = x - 14 + j * 14; yy = y - h - 10 - 40 * k
            d2.ellipse((xx - 5, yy - 5, xx + 5, yy + 5), fill=(255, 240, 220, int(150 * (1 - k))))

# ---------------------------------------------------------------- the steam heart
N = 60
HEART = []
for i in range(N):
    th = i / N * 2 * math.pi
    hx_ = 16 * math.sin(th) ** 3
    hy_ = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th))
    HEART.append((HC[0] + hx_ * 13, HC[1] + hy_ * 13))
PCOL = [(255, 200, 150), (255, 160, 180), (255, 226, 160)]
SPARKS = [dict(a=_r.uniform(0, 6.28), v=_r.uniform(250, 560), s=_r.uniform(4, 10)) for _ in range(36)]
COL_TOP = (HC[0], HC[1] + 210)

def puff_pos(i, t):
    e = STEAM0 + i * 0.022
    if t < e: return None
    u = seg(t, e, e + 1.0)
    x0, y0 = PX, CUP_TOP - 20
    x = lerp(x0, COL_TOP[0], u) + math.sin(u * 4 * math.pi + i * 0.3) * 70 * (1 - u)
    y = lerp(y0, COL_TOP[1], u)
    if u >= 1:
        k = ease(seg(t, e + 1.0, e + 1.45))
        hx, hy = HEART[(i * 7) % N]
        x, y = lerp(x, hx, k), lerp(y, hy, k)
    if t >= GATHER0:
        k = ease(seg(t, GATHER0, PEAK))
        a = math.atan2(y - HC[1], x - HC[0]) + k * 2.4
        dist = math.hypot(x - HC[0], y - HC[1]) * (1 - k)
        x, y = HC[0] + math.cos(a) * dist, HC[1] + math.sin(a) * dist
    return x, y, u

def draw_heart_steam(frame, t):
    if not (STEAM0 <= t < PEAK + 0.1): return
    d = ImageDraw.Draw(frame, "RGBA")
    for i in range(N):
        p = puff_pos(i, t)
        if p is None: continue
        x, y, u = p
        r = (9 + 5 * u) * (0.9 + 0.1 * math.sin(t * 8 + i)) * (1 - 0.5 * seg(t, GATHER0, PEAK))
        add_glow(frame, x, y, r * 5, PCOL[i % 3], 0.5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 248, 232, 255))
    if 19.2 <= t < GATHER0:                           # the whole heart glows
        k = seg(t, 19.2, GATHER0)
        add_glow(frame, HC[0], HC[1], 420, (255, 170, 170), 0.35 * math.sin(k * math.pi))

def ball_size(t): return 18 + 62 * ease(seg(t, PEAK - 0.4, PEAK + 0.3))

def ball_pos(t):
    if t < DOWN0: return HC[0], HC[1] + math.sin(t * 3) * 6
    k = ease(seg(t, DOWN0, DOWN1))
    tip = (CLOSE_X, GROUND - (372 + 110 * 0.32) * 1.25)
    return lerp(HC[0], tip[0], k) + math.sin(k * math.pi * 2) * 50, lerp(HC[1], tip[1] - 30, k)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame)
    draw_heart_steam(frame, t)
    draw_partner(frame, t)
    if SPARK0 <= t < SPARK1 + 0.05:                   # one big spark into the cocoa
        sx, sy = flame_tip(ranta_state(SPARK0)); ex, ey = PX, CUP_TOP
        for j in range(8):
            kk = ease(seg(t - j * 0.035, SPARK0, SPARK1))
            if kk <= 0 or kk >= 1: continue
            x = lerp(sx, ex, kk); y = lerp(sy, ey, kk) - math.sin(kk * math.pi) * 170
            if j == 0:
                add_glow(frame, x, y, 110, (255, 190, 110), 0.9); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 245, 210, 255))
            else:
                add_glow(frame, x, y, 46, (255, 200, 130), 0.5 * (1 - j / 8))
    if SPARK1 <= t < SPARK1 + 0.7:                    # plop: a ripple of light on the cocoa
        k = seg(t, SPARK1, SPARK1 + 0.7)
        dd = ImageDraw.Draw(frame, "RGBA")
        rx, ry = 20 + 70 * ease_out(k), 6 + 10 * ease_out(k)
        dd.ellipse((PX - rx, CUP_TOP - ry, PX + rx, CUP_TOP + ry), outline=(255, 226, 170, int(220 * (1 - k))), width=5)
        add_glow(frame, PX, CUP_TOP, 200 * ease_out(k), (255, 200, 130), 0.7 * (1 - k))
    if 11.0 <= t < 13.0:                              # it is warm again: burst
        kk = seg(t, 11.0, 13.0); cx_, cy_ = PX, SIT_Y - 100 * G
        add_glow(frame, cx_, cy_, 560 * ease_out(kk), (255, 200, 150), 0.55 * (1 - kk))
        for j, sp in enumerate(SPARKS):
            dist = sp["v"] * ease_out(kk)
            x = cx_ + math.cos(sp["a"]) * dist; y = cy_ + math.sin(sp["a"]) * dist * 0.7 + 200 * kk * kk; rr = sp["s"] * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=PCOL[j % 3] + (int(255 * (1 - kk)),))

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame)
    draw_mallow(frame, t)
    if PEAK - 0.4 <= t < DOWN1 + 0.05:
        bx, by = ball_pos(t); r = ball_size(t) * (1 - 0.55 * ease(seg(t, DOWN1 - 0.5, DOWN1 + 0.05)))
        if t >= DOWN0:
            for i in range(1, 14):
                tt = t - i * 0.04
                if tt < DOWN0: break
                x, y = ball_pos(tt); add_glow(frame, x, y, 70 * (1 - i / 16), (255, 190, 160), 0.5 * (1 - i / 14))
        add_glow(frame, bx, by, r * 5, (255, 170, 150), 0.55)
        add_glow(frame, bx, by, r * 2.2, (255, 230, 190), 0.9)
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
        (0.0, 1420, 820, 1.75), (3.0, 1430, 850, 1.65), (6.6, 1450, 870, 1.8), (9.5, 1440, 850, 1.7), (11.9, 1420, 800, 1.7),
        (15.2, 1420, 830, 1.6), (16.6, 1430, 760, 1.4), (19.0, 1440, 640, 1.2), (20.4, 1420, 680, 1.25), (22.2, 1420, 780, 1.45),
        (26.5, 1420, 780, 1.5)])
    if MAL_LAND <= t < MAL_LAND + 0.3:
        a = (1 - seg(t, MAL_LAND, MAL_LAND + 0.3)) * 5; cx += math.sin(t * 90) * a
    return cx, cy, z

def camera_v(t):
    Z0 = 1 / 0.85
    cx, cy, z = keyframes(t, [(0.0, 1440, 800, Z0 * 1.04), (3.0, 1445, 840, Z0 * 1.02), (9.5, 1450, 830, Z0 * 1.04),
                              (11.9, 1440, 800, Z0 * 1.04), (15.2, 1440, 820, Z0 * 1.02), (16.6, 1440, 760, Z0),
                              (18.6, 1440, 680, Z0 * 0.96), (20.4, 1440, 690, Z0 * 0.96), (22.0, 1440, 790, Z0),
                              (26.5, 1440, 790, Z0)])
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.5, [57, 60, 64], 45), (1.5, 3.0, [53, 57, 60], 41), (3.0, 4.6, [55, 59, 62], 43),
        (4.6, 6.6, [50, 53, 57], 38), (6.6, 8.4, [57, 60, 64], 45), (8.4, 9.7, [53, 56, 60], 41),
        (9.7, 11.0, [55, 59, 62, 65], 43), (11.0, 15.2, [60, 64, 67, 72], 48), (15.2, 16.6, [57, 60, 64, 67], 45),
        (16.6, 20.4, [53, 57, 60, 64], 41), (20.4, 26.3, [60, 64, 67, 71], 48)])
    # hook: the last steam curl rises ... pop; frost (tink tink)
    snd.add(snd.noise(0.9, 1500, 3500, lambda x: np.sin(np.pi * np.clip(x / 0.9, 0, 1)) ** 2), 0.0, 0.04, 0.3)
    snd.add(snd.musicbox(84, 0.6, 6), 0.05, 0.07, 0.3)
    snd.add(snd.tok(1400, 0.07), POP, 0.08, 0.4)
    for i in range(4): snd.add(snd.musicbox(96 - i * 2, 0.4, 9), 1.0 + i * 0.1, 0.04, 0.3 + i * 0.1)
    snd.add(snd.boing(500, 900, 0.3), POP + 0.08, 0.08)
    snd.play(THEME, 1.6, 0.42, 0.10)
    snd.steps(3.05, 4.35, math.pi / 6, 0.08, (700, 850), 0.1)
    for i, s0 in enumerate(PUFFS):                    # puff ... tiny weak steam
        snd.add(snd.noise(0.35, 2500, 900, lambda x: np.sin(np.pi * np.clip(x / 0.35, 0, 1)) ** 2), s0 + 0.15, 0.05, 0.4)
        snd.add(snd.musicbox(79 - i * 4, 0.5, 8), s0 + 0.3, 0.05 - i * 0.015, 0.4)
    snd.play([(76, 1), (72, 1), (69, 1.5), (68, 2)], 6.7, 0.45, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), 8.45, 0.06)
    snd.add(snd.musicbox(84), 8.6, 0.11, -0.2); snd.add(snd.musicbox(91), 8.75, 0.12, 0.2)
    # one big spark: whoosh ... plop
    for j, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 0.8, 4), SPARK0 + j * 0.12, 0.06, -0.4 + j * 0.2)
    snd.add(snd.boing(700, 300, 0.2), SPARK1, 0.08, 0.4)
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), 11.0 + i * 0.05, 0.07, -0.5 + i * 0.16)
    # the joke: bloop! ... lands (tok) ... toasty sizzle ... hop, plop
    snd.add(snd.boing(300, 1000, 0.25), MAL_UP, 0.09, 0.4)
    snd.add(snd.tok(900, 0.08), MAL_LAND, 0.08, -0.1)
    snd.add(snd.boing(500, 380, 0.2), MAL_LAND + 0.02, 0.05)
    snd.add(snd.noise(0.9, 4000, 2500, lambda x: np.sin(np.pi * np.clip(x / 0.9, 0, 1)) ** 2), 13.0, 0.03, -0.1)
    for j in range(4): snd.add(snd.tok(1700 + (j % 2) * 250, 0.05), 13.4 + j * 0.16, 0.05, 0.5)   # the mug laughs
    snd.add(snd.boing(420, 800, 0.3), TOSS, 0.08)
    snd.add(snd.boing(700, 300, 0.2), MAL_HOME, 0.08, 0.4)
    snd.play(THEME_B, 15.0, 0.4, 0.10, pan=0.3)
    for h in (15.3, 15.9): snd.add(snd.boing(420, 760, 0.3), h, 0.06); snd.add(snd.boing(380, 700, 0.3), h + 0.05, 0.05, 0.4)
    # the steam rises and draws a heart
    snd.add(snd.noise(2.0, 1500, 6000, lambda x: np.sin(np.pi * np.clip(x / 2.0, 0, 1)) ** 2), STEAM0, 0.035, 0.4)
    for i in range(18): snd.add(snd.musicbox(PENTA[1 + (i * 2) % 10], 1.2, 4), STEAM0 + 0.1 + i * 0.13, 0.045, 0.4 - i * 0.05)
    for i, m in enumerate([79, 84, 88, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), 19.2 + i * 0.07, 0.06, -0.3 + i * 0.2)
    snd.add(snd.noise(0.6, 6000, 1500, lambda x: np.sin(np.pi * np.clip(x / 0.6, 0, 1)) ** 2), GATHER0, 0.035, 0.0)
    for i, m in enumerate([79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), PEAK + i * 0.06, 0.07, -0.3 + i * 0.15)
    for i in range(7): snd.add(snd.musicbox(PENTA[10 - i], 1.2, 4), DOWN0 + i * 0.18, 0.04, 0.2 - i * 0.1)
    for i, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 2.5, 1.5), DOWN1 + i * 0.08, 0.08, -0.3 + i * 0.2)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.05, 0.05, 0.4)
    snd.add(snd.musicbox(84, 0.8, 5), LOOP0, 0.05, 0.4)
    snd.ambience()
    snd.title_music()
