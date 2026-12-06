"""Episode 39 "Can a Snowman Glow?"
Beat: frame 0 -> a little snowman already stands on the roof by Ranta; its three button lights go out, pop, pop, pop
      -> Ranta hops (surprise) -> stare -> walks closer
      -> sad: it shakes twice to wake its buttons; they flicker and die; it droops, an icy tear
      -> Ranta is sad (blue fire)
      -> JOKE: Ranta leans in close with his warm fire ... the snowman's head starts to drip, its carrot nose slides down;
         Ranta hops back fast; the snowman pushes its nose back up; they look at each other
      -> idea: share from far away -> three small sparks fly one by one into the three buttons (ping, ping, ping)
      -> the snowman glows, its stick arms lift, it smiles -> two little hops together
      -> PEAK (new): snow begins to fall, and a wave of light from the snowman lights every snowflake in the sky
      -> the glowing snow swirls in to one big light, which floats down, bigger, into Ranta's fire
      -> callback joke: Ranta's fire is big now, a drop runs down the snowman's head, it takes one small step away
      -> Ranta faces front and smiles; they hop together
Changes vs ep36-38: first image (already standing, lights going out, not falling), partner type (season / nature),
title form (a question), peak (sky of glowing snow, not a ring of stars).
Refs: USE NEXT 1 (one tiny joke, the warm hero can melt his friend), 2 (frame 0 shows the problem with no words).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 39
EP_TITLE = "Can a Snowman Glow?"
SYNOPSIS = "A little snowman loses the lights on its buttons. Ranta wants to help, but his fire is too warm, and the snowman starts to melt! So he sends three small sparks, and the whole sky of snow lights up."
STORY = 27.0
DUR = STORY + TITLE_LEN
CAPTION = None
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]   # snapped so every blink lands on a frame
INK = (58, 36, 40, 255)
START_X = 1255
BACK_X = 1225
CLOSE_X = 1305
NEAR_X = 1330                    # too close!
PX = 1560                        # snowman x
G = 1.35                         # snowman size
SIT_Y = GROUND - 10
POSTER_T = 19.3
POPS = (0.25, 0.65, 1.05)        # button lights go out
SHAKES = (4.8, 5.6)
DRIP0, DRIP1 = 8.9, 9.8
HOPBACK = 9.8
SPARK_T = (12.2, 12.8, 13.4)     # each spark flies 0.8 s
GLOW_T = 14.2
LIGHT0 = 17.3                    # the wave of light starts
GATHER0 = 19.9
PEAK = 20.6
WC = (1440, 380)
DOWN0, DOWN1 = 20.7, 22.1
FLAME_TIP = (BACK_X, GROUND - (372 + 110 * 0.32) * 1.25)
STEP0 = 22.6                     # callback: one small step away
FRONT = 23.5
JOY = (24.3, 25.1)

_r = random.Random(3939)

def stars():
    return base_stars(seed=393)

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
    c = snow_state(t); gx, gy = c["x"], c["y"] - 230
    if t < 1.05:                                      # the lights go out, one by one
        st.update(mouth="o"); look_at(st, gx, gy + 60)
    elif t < 1.7:                                     # the last pop -> surprise hop
        k = seg(t, 1.05, 1.7)
        st.update(mouth="o", lookx=1.0, looky=0.3, y=GROUND - math.sin(k * math.pi) * 75,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi),
                  lean=-0.15 * math.sin(k * math.pi))
    elif t < 3.2:                                     # stare
        st.update(mouth="line"); look_at(st, gx, gy)
    elif t < 4.6:                                     # walk closer
        walk_seg(st, t, 3.2, 4.6, START_X, CLOSE_X, rate=6, bob=9)
        st.update(mouth="line", lean=0.08 * st["walking"]); look_at(st, gx, gy)
    else:
        st.update(x=CLOSE_X, mouth="line"); look_at(st, gx, gy)
    if 6.6 <= t < 8.4:                                # sad
        k = ease(seg(t, 6.6, 7.2))
        st.update(sad=k, mouth="sad", lookx=1.0, looky=0.5, flame=1 - 0.2 * k, lean=0.06 * k)
    if 8.4 <= t < HOPBACK:                            # he leans in close with his warm fire ...
        k = seg(t, 8.4, 9.0)
        st["x"] = lerp(CLOSE_X, NEAR_X, ease(k)); st["walking"] = t < 8.95; st["walk"] = t * 8
        st["y"] = GROUND - abs(math.sin(t * 8)) * 7 * st["walking"]
        st.update(sad=0.8 * (1 - ease(seg(t, 8.4, 8.6))), mouth="smile" if t > 8.62 else "sad", lean=0.30 * ease(seg(t, 8.6, 9.1)),
                  lookx=1.0, looky=-0.1, flame=lerp(0.8, 1.15, ease(seg(t, 8.4, 9.0))))
        if t > 9.3: st.update(mouth="o", lookx=1.0, looky=-0.5)        # ... drip, drip! oh no
    if HOPBACK <= t < 10.6:                           # he hops back, fast
        k = seg(t, HOPBACK, 10.5)
        st.update(x=lerp(NEAR_X, BACK_X, ease_out(k)), y=GROUND - math.sin(clamp(k) * math.pi) * 95,
                  squash=1 + 0.14 * math.sin(clamp(k) * math.pi * 2), flame=1.0 + 0.6 * math.sin(clamp(k) * math.pi),
                  lean=-0.2 * math.sin(clamp(k) * math.pi), mouth="o", lookx=1.0, looky=-0.2)
    if 10.6 <= t < 11.2:                              # they look at each other
        st.update(x=BACK_X, mouth="line"); look_at(st, gx, gy)
    if t >= 10.6: st["x"] = BACK_X
    if 11.2 <= t < 12.2:                              # idea
        k = seg(t, 11.2, 12.2)
        st.update(mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7, lean=0.0)
    if 12.2 <= t < 15.4:                              # share: three small sparks, from far away
        n = sum(1 for s in SPARK_T if t >= s + 0.15)
        fl = 1.0 - 0.226 * n
        for s in SPARK_T:
            if s <= t < s + 0.3: fl += 0.226 * (1 - seg(t, s, s + 0.3))       # each spark leaves the fire
        st.update(lean=0.25 * ease(seg(t, 12.2, 12.6)) * (1 - ease(seg(t, 14.4, 15.0))), lookx=1.0, looky=0.2, mouth="smile",
                  flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, 12.2, 14.2))))
        if t > 14.7: st["mouth"] = "grin"
    if 15.4 <= t < LIGHT0:                            # joy together
        st.update(flame=0.32, glassb=0.72, mouth="grin"); look_at(st, gx, gy)
        for h0 in (15.8, 16.4): hop(st, t, h0, 0.5, 70, 0.1)
    if LIGHT0 <= t < DOWN0:                           # the sky of snow lights up
        st.update(flame=0.32, glassb=0.72, mouth="o" if t < 18.6 else "grin", lookx=0.4, looky=-1.0)
        if t > GATHER0: st.update(lookx=lerp(0.4, 0.6, seg(t, GATHER0, PEAK)))
    if t >= DOWN0:                                    # the big light floats into his fire
        bx, by = ball_pos(t); look_at(st, bx, by)
        g = ease(seg(t, DOWN1, DOWN1 + 1.0))
        st.update(mouth="o", flame=lerp(0.32, 1.35, g), glassb=lerp(0.72, 1.1, g))
        if t >= DOWN1 + 0.1: st.update(mouth="grin", lookx=0.2, looky=lerp(-1.0, -0.6, ease(seg(t, DOWN1 + 0.1, DOWN1 + 0.8))))
    if STEP0 <= t < FRONT:                            # the snowman steps away from his big fire: he looks at it
        st.update(mouth="o" if t < STEP0 + 0.6 else "grin", lookx=1.0, looky=0.0)
    if t >= FRONT:                                    # face front and smile
        k = ease(seg(t, FRONT, FRONT + 0.6))
        st.update(lookx=lerp(1.0, 0.0, k), looky=lerp(0.0, 0.1, k), mouth="grin",
                  flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
        for h0 in JOY:
            kk = hop(st, t, h0, 0.7, 100, 0.14)
            if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
    st["blink"] = blink_at(t, BLINKS)
    return st

# ---------------------------------------------------------------- partner: a little snowman
C_BLINKS = [2.6, 4.2, 10.9, 16.9, 21.4, 23.9, 26.2]
BTN_COL = [(255, 206, 100), (255, 140, 170), (140, 205, 255)]

def bump(t, t0, dur, h):
    if not (t0 <= t < t0 + dur): return 0.0, 1.0
    k = seg(t, t0, t0 + dur)
    if k < 0.18: return 0.0, 1 - 0.2 * math.sin(k / 0.18 * math.pi)
    kk = (k - 0.18) / 0.82
    lift = math.sin(kk * math.pi) * h
    sq = 1 + 0.1 * math.sin(kk * math.pi) if kk < 0.85 else 1 - 0.18 * math.sin((kk - 0.85) / 0.15 * math.pi)
    return lift, sq

def snow_state(t):
    # curl 0 = arms up (happy), 1 = arms hang down (sad)
    c = dict(x=PX, y=SIT_Y, sq=1.0, curl=0.3, lit=0.0, btn=[0.0, 0.0, 0.0], eyes=1, mouth=0, lx=0.0, ly=0.0,
             drip=0.0, nose=0.0, rot=0.0, tear=0.0, shake=0.0)
    if t < 1.6:                                       # pop, pop, pop: the button lights go out
        for i, p in enumerate(POPS):
            if t < p: c["btn"][i] = 1.0
            elif t < p + 0.12: c["btn"][i] = 0.6 * (1 - seg(t, p, p + 0.12)) * (0.5 + 0.5 * math.sin(t * 90))
        c["lit"] = 0.5 * sum(c["btn"]) / 3
        c.update(ly=1.0, lx=-0.1, mouth=2, curl=0.3 + 0.15 * sum(1 for p in POPS if t >= p),
                 sq=1 - 0.05 * sum(math.sin(seg(t, p, p + 0.25) * math.pi) for p in POPS))
        if t > 1.2: c.update(mouth=0, ly=0.6, lx=-0.6)
    elif t < 4.6:
        c.update(curl=0.75, lx=-0.8, ly=0.2, mouth=0)
    elif t < 6.6:                                     # it shakes to wake its buttons ... they flicker and die
        c.update(curl=0.7, ly=1.0, mouth=0)
        for i, s0 in enumerate(SHAKES):
            if s0 <= t < s0 + 0.6:
                k = seg(t, s0, s0 + 0.6)
                c.update(rot=math.sin(k * math.pi * 6) * 0.09 * math.sin(k * math.pi), curl=0.2 + 0.2 * i, eyes=2)
                fl = (0.5 - 0.25 * i) * math.sin(k * math.pi) * (0.6 + 0.4 * math.sin(t * 60))
                c["btn"] = [max(0, fl)] * 3
        if t >= 6.2:
            k = ease(seg(t, 6.2, 6.6)); c.update(sq=1 - 0.08 * k, curl=0.75 + 0.25 * k, eyes=0, ly=0.4)
    elif t < 8.9:                                     # droops; an icy tear
        c.update(sq=0.92, curl=1.0, eyes=0, ly=0.4, tear=seg(t, 6.6, 8.4))
        if t > 8.5: c.update(eyes=1, lx=-1.0, ly=0.0, tear=0.0)          # he comes close ...
    elif t < HOPBACK:                                 # ... too warm! its head drips, its nose slides down
        k = seg(t, DRIP0, DRIP1)
        c.update(sq=0.92, curl=0.5, eyes=1 if t < 9.25 else 2 if False else 1, lx=-1.0, ly=-0.4 if t > 9.2 else 0.0,
                 mouth=2 if t > 9.2 else 0, drip=k, nose=22 * ease(seg(t, 9.1, 9.7)), shake=0.0)
    elif t < 11.2:                                    # it pushes its nose back up, wiggles; they look at each other
        k = seg(t, HOPBACK, 10.4)
        c.update(curl=lerp(0.3, 0.8, seg(t, 10.4, 10.8)), drip=1.0 - ease(seg(t, HOPBACK, 10.6)), nose=22 * (1 - ease(k)),
                 rot=math.sin(seg(t, 10.0, 10.6) * math.pi * 4) * 0.06, mouth=2 if t < 10.4 else 0, eyes=1, lx=-1.0, ly=0.0)
    elif t < GLOW_T:                                  # waits; the sparks come in one by one
        c.update(curl=0.8, eyes=1, lx=-1.0, ly=0.0, mouth=0)
        for i, s in enumerate(SPARK_T):
            if t >= s + 0.8:
                c["btn"][i] = 1.0
                k = seg(t, s + 0.8, s + 1.1); c["sq"] = min(c["sq"], 1 - 0.07 * math.sin(k * math.pi))
        n = sum(c["btn"]); c["lit"] = 0.25 * n / 3
        if t > 13.0: c.update(ly=0.9, lx=0.0)         # it looks down at its buttons
    else:
        c.update(btn=[1.0, 1.0, 1.0], lit=1.0, eyes=1, mouth=1, lx=-1.0, ly=0.0, curl=0.0)
        if t < 15.4:                                  # it glows: arms lift, it smiles
            k = ease(seg(t, GLOW_T, 14.8))
            c.update(lit=0.25 + 0.75 * k, curl=lerp(0.8, 0.0, k), eyes=1 if t > 14.6 else 0, mouth=1 if t > 14.8 else 0)
            if 14.6 <= t < 15.0: c["sq"] = 1 + 0.08 * math.sin(seg(t, 14.6, 15.0) * math.pi)
        elif t < LIGHT0:
            for h0 in (15.8, 16.4):
                lift, sq = bump(t, h0, 0.5, 55)
                if h0 <= t < h0 + 0.5: c.update(y=SIT_Y - lift, sq=sq, eyes=2)
        elif t < DOWN0:                               # it looks up: the snow lights up
            c.update(ly=-1.0, lx=-0.2, eyes=2 if 18.4 < t < 19.6 else 1, mouth=2 if t < 18.0 else 1)
            lift, sq = bump(t, LIGHT0 - 0.1, 0.55, 40)
            if LIGHT0 - 0.1 <= t < LIGHT0 + 0.45: c.update(y=SIT_Y - lift, sq=sq)
        elif t < STEP0:
            c.update(lx=-0.9, ly=lerp(-1.0, 0.0, ease(seg(t, DOWN0, DOWN1))))
        elif t < FRONT:                               # his fire is big now ... drip! one small step away
            k = seg(t, STEP0, STEP0 + 0.5)
            c.update(x=PX + 35 * ease(k), y=SIT_Y - math.sin(k * math.pi) * 18, mouth=2 if t < STEP0 + 0.6 else 1,
                     eyes=1 if t < STEP0 + 0.6 else 2, lx=-1.0, ly=0.0, drip=0.35 * math.sin(seg(t, STEP0 - 0.2, STEP0 + 0.8) * math.pi))
        else:
            c.update(x=PX + 35, lx=-0.5, ly=0.2, eyes=2)
            for h0 in JOY:
                lift, sq = bump(t, h0, 0.7, 100)
                if h0 <= t < h0 + 0.7: c.update(y=SIT_Y - lift, sq=sq, curl=-0.2)
    return c

BASE = (0, -96, 98)
HEAD = (0, -244, 68)

def draw_snowman(frame, t, c):
    S = 1100; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2 + 420
    sq = c["sq"]; sx, sy = 1 / sq ** 0.5, sq
    X = lambda v: ox + v * sx * G
    Y = lambda v: oy + v * sy * G
    lit = c["lit"]
    snow = mix((176, 186, 210), (255, 251, 240), lit)
    shade = mix((140, 150, 182), (236, 222, 214), lit)
    scarf = mix((150, 90, 100), (232, 70, 80), max(lit, 0.35))
    cu = c["curl"]
    # stick arms: up when happy, hanging when sad
    for side in (-1, 1):
        ang = lerp(-0.75, 0.75, cu) + (0.05 * math.sin(t * 5) if lit > 0.5 else 0)
        ax, ay = side * 82, -150
        L = 92
        ex, ey = ax + side * math.cos(ang) * L, ay + math.sin(ang) * L
        d.line((X(ax), Y(ay), X(ex), Y(ey)), fill=(110, 72, 52, 255), width=9)
        mx, my = ax + side * math.cos(ang) * L * 0.62, ay + math.sin(ang) * L * 0.62
        d.line((X(mx), Y(my), X(mx + side * 18), Y(my - 24)), fill=(110, 72, 52, 255), width=7)
    # body: base and head
    for (bx, by, r), drop in ((BASE, 0), (HEAD, c["drip"] * 8)):
        rr = r
        box = (X(bx - rr), Y(by - rr + drop), X(bx + rr), Y(by + rr))
        d.ellipse(box, fill=snow + (255,), outline=INK, width=7)
        d.chord((X(bx - rr + 10), Y(by - rr * 0.1 + drop), X(bx + rr - 10), Y(by + rr - 8)), 20, 160, fill=shade + (255,))
        d.arc((X(bx - rr * 0.75), Y(by - rr * 0.8 + drop), X(bx - rr * 0.05), Y(by + rr * 0.1)), 190, 250,
              fill=(255, 255, 255, 230), width=7)
    # scarf
    d.rounded_rectangle((X(-62), Y(-186), X(62), Y(-160)), radius=12, fill=scarf + (255,), outline=INK, width=6)
    wav = math.sin(t * 6) * 6 * lit
    tail = [(X(30), Y(-170)), (X(56 + wav), Y(-112)), (X(80 + wav), Y(-120)), (X(54), Y(-176))]
    d.polygon(tail, fill=scarf + (255,)); d.line(tail + [tail[0]], fill=INK, width=6, joint="curve")
    # buttons (the lights)
    for i, by in enumerate((-138, -100, -62)):
        b = c["btn"][i]
        col = mix((70, 66, 80), BTN_COL[i], b)
        d.ellipse((X(-12), Y(by - 12), X(12), Y(by + 12)), fill=col + (255,), outline=INK, width=5)
        if b > 0.4: d.ellipse((X(-6), Y(by - 8), X(0), Y(by - 2)), fill=(255, 255, 255, int(230 * b)))
    # face
    hx, hy = HEAD[0], HEAD[1] + c["drip"] * 6
    ex_off, ey_off = c["lx"] * 8, c["ly"] * 6
    bl = blink_at(t, C_BLINKS)
    for side in (-1, 1):
        cx, cy = hx + side * 24, hy - 14
        ex, ey = cx + ex_off, cy + ey_off
        if c["eyes"] == 1 and bl < 0.6:
            eh = 20 * (1 - bl) + 4
            d.ellipse((X(ex - 9), Y(ey - eh / 2), X(ex + 9), Y(ey + eh / 2)), fill=(40, 22, 30, 255))
            d.ellipse((X(ex - 5), Y(ey - eh / 2 + 3), X(ex), Y(ey - eh / 2 + 8)), fill=(255, 255, 255, 255))
        elif c["eyes"] == 2:
            d.arc((X(cx - 11), Y(cy - 5), X(cx + 11), Y(cy + 12)), 200, 340, fill=INK, width=6)
        else:
            d.arc((X(cx - 11), Y(cy - 7), X(cx + 11), Y(cy + 7)), 20, 160, fill=INK, width=6)
        d.ellipse((X(hx + side * 44 - 11), Y(hy + 8), X(hx + side * 44 + 11), Y(hy + 20)), fill=(255, 150, 160, 170))
    # carrot nose (slides down when it melts)
    nx, ny = hx + ex_off * 0.5, hy + 4 + c["nose"]
    dirx = -1 if c["lx"] < -0.2 else 1
    nose = [(X(nx), Y(ny - 8)), (X(nx + dirx * 40), Y(ny + 2 + c["nose"] * 0.4)), (X(nx), Y(ny + 9))]
    d.polygon(nose, fill=mix((170, 120, 90), (255, 140, 50), max(lit, 0.4)) + (255,)); d.line(nose + [nose[0]], fill=INK, width=5)
    m = c["mouth"]; mx, my = hx + ex_off * 0.5, hy + 30 + c["nose"] * 0.3
    if m == 2:
        d.ellipse((X(mx - 7), Y(my - 2), X(mx + 7), Y(my + 12)), fill=(90, 40, 50, 255), outline=INK, width=4)
    elif m == 1:
        d.chord((X(mx - 14), Y(my - 8), X(mx + 14), Y(my + 14)), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=4)
    else:
        d.arc((X(mx - 12), Y(my + 2), X(mx + 12), Y(my + 16)), 205, 335, fill=INK, width=5)
    if c["tear"] > 0.05:                              # an icy tear
        k = c["tear"]; tx, ty = hx - 26, hy - 2 + 40 * k
        d.ellipse((X(tx - 6), Y(ty - 8), X(tx + 6), Y(ty + 8)), fill=(190, 225, 255, int(230 * (1 - 0.5 * k))))
    if abs(c["rot"]) > 0.002:
        lay = lay.rotate(-math.degrees(c["rot"]), resample=Image.BICUBIC, center=(X(0), Y(0)))
    paste(frame, lay, c["x"] - ox, c["y"] - oy)

def draw_partner(frame, t):
    c = snow_state(t)
    cx, cy = c["x"], c["y"] - 160 * G
    d = ImageDraw.Draw(frame, "RGBA")
    if c["lit"] > 0.02:
        add_glow(frame, cx, cy, 420 * (0.5 + 0.5 * c["lit"]), (255, 190, 120), 0.32 * c["lit"])
        add_glow(frame, cx, cy - 40, 240, (255, 240, 210), 0.25 * c["lit"])
    else:
        add_glow(frame, cx, cy, 300, (160, 190, 255), 0.22)
    for i, by in enumerate((-138, -100, -62)):
        if c["btn"][i] > 0.05: add_glow(frame, cx, c["y"] + by * G, 90, BTN_COL[i], 0.6 * c["btn"][i])
    hh = clamp((SIT_Y - c["y"]) / 400)
    sw = 120 * (1 - 0.6 * hh)
    d.ellipse((c["x"] - sw, GROUND - 10, c["x"] + sw, GROUND + 18), fill=(5, 0, 15, int(110 * (1 - 0.7 * hh))))
    draw_snowman(frame, t, c)
    if c["drip"] > 0.05:                              # drip, drip
        for j, (dx, ph) in enumerate(((-58, 0.0), (52, 0.35), (-30, 0.6), (64, 0.15))):
            k = ((t * 1.6 + ph) % 1.0)
            x = c["x"] + dx * G; y = c["y"] + (HEAD[1] + 50) * G + k * 150
            a = int(230 * c["drip"] * (1 - k))
            d.ellipse((x - 7, y - 10, x + 7, y + 8), fill=(170, 215, 255, a), outline=(58, 36, 40, a // 2), width=2)

# ---------------------------------------------------------------- snow and effects
FLAKES = [dict(x=_r.uniform(1060, 1860), y0=_r.uniform(-60, 1100), v=_r.uniform(45, 85), s=_r.uniform(4, 8),
               ph=_r.uniform(0, 6.28), c=i % 3, sw=_r.uniform(10, 26)) for i in range(64)]
FCOL = [(255, 214, 120), (255, 170, 200), (170, 215, 255)]
SPARKS = [dict(a=_r.uniform(0, 6.28), v=_r.uniform(250, 560), s=_r.uniform(4, 10)) for _ in range(36)]

def flake_pos(f, t):
    y = (f["y0"] + f["v"] * t) % 1180 - 60
    return f["x"] + math.sin(t * 0.9 + f["ph"]) * f["sw"], y

def flake_lit(f, t):
    x, y = flake_pos(f, LIGHT0)
    dist = math.hypot(x - PX, y - (SIT_Y - 220))
    return ease(seg(t, LIGHT0 + dist / 650, LIGHT0 + dist / 650 + 0.35))

def wave_r(t): return 900 * 1.05 * ease_out(seg(t, LIGHT0, LIGHT0 + 1.7)) * 1.0

def draw_snow(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    pull = ease(seg(t, GATHER0, PEAK))
    back = ease(seg(t, PEAK + 0.3, PEAK + 2.0))
    for i, f in enumerate(FLAKES):
        x, y = flake_pos(f, min(t, GATHER0) if t > GATHER0 else t)
        L = flake_lit(f, t) if t >= LIGHT0 else 0.0
        if t >= GATHER0:
            if pull >= 1:
                x, y = flake_pos(f, t)                # plain snow comes back, softly
                r = f["s"] * 0.5
                d.ellipse((x - r, y - r, x + r, y + r), fill=(225, 232, 255, int(130 * back)))
                continue
            a = math.atan2(y - WC[1], x - WC[0]) + pull * 2.4
            dist = math.hypot(x - WC[0], y - WC[1]) * (1 - pull)
            x, y = WC[0] + math.cos(a) * dist, WC[1] + math.sin(a) * dist
        if L > 0.02:
            r = f["s"] * (1 + 0.8 * L) * (1 - 0.5 * pull) * (0.9 + 0.1 * math.sin(t * 8 + i))
            add_glow(frame, x, y, r * 5, FCOL[f["c"]], 0.5 * L)
            if L > 0.9 and pull < 0.3 and i % 3 == 0:
                d.polygon(star_poly(x, y, r * 1.7, t * 0.5 + i), fill=(255, 248, 225, 255))
            else:
                d.ellipse((x - r, y - r, x + r, y + r), fill=mix((225, 232, 255), (255, 248, 225), L) + (255,))
        else:
            r = f["s"] * 0.5
            d.ellipse((x - r, y - r, x + r, y + r), fill=(225, 232, 255, 140))
    if LIGHT0 <= t < LIGHT0 + 1.8:                    # the wave of light
        k = seg(t, LIGHT0, LIGHT0 + 1.8); r = wave_r(t)
        cx, cy = PX, SIT_Y - 220
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 226, 170, int(150 * (1 - k))), width=10)

def ball_size(t): return 18 + 62 * ease(seg(t, PEAK - 0.4, PEAK + 0.3))

def ball_pos(t):
    if t < DOWN0: return WC[0], WC[1] + math.sin(t * 3) * 6
    k = ease(seg(t, DOWN0, DOWN1))
    return lerp(WC[0], FLAME_TIP[0], k) + math.sin(k * math.pi * 2) * 50, lerp(WC[1], FLAME_TIP[1] - 30, k)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame)
    draw_snow(frame, t)
    draw_partner(frame, t)
    for i, p in enumerate(POPS):                      # each light goes out with a tiny puff
        if p <= t < p + 0.5:
            k = seg(t, p, p + 0.5); by = (-138, -100, -62)[i]
            x, y = PX, SIT_Y + by * G
            for j in range(6):
                a = j * 1.047 + 0.3
                xx = x + math.cos(a) * 50 * ease_out(k); yy = y + math.sin(a) * 50 * ease_out(k) - 30 * k
                rr = 6 * (1 - k)
                d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=BTN_COL[i] + (int(220 * (1 - k)),))
    for i, s in enumerate(SPARK_T):                   # three small sparks fly one by one into the buttons
        if s <= t < s + 0.85:
            sx, sy = flame_tip(rs); ex, ey = PX, SIT_Y + (-138, -100, -62)[i] * G
            for j in range(7):
                kk = ease(seg(t - j * 0.035, s, s + 0.8))
                if kk <= 0 or kk >= 1: continue
                x = lerp(sx, ex, kk); y = lerp(sy, ey, kk) - math.sin(kk * math.pi) * 150
                if j == 0:
                    add_glow(frame, x, y, 90, BTN_COL[i], 0.9); d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(255, 245, 210, 255))
                else:
                    add_glow(frame, x, y, 40, BTN_COL[i], 0.5 * (1 - j / 7))
        if s + 0.8 <= t < s + 1.3:                    # ping!
            k = seg(t, s + 0.8, s + 1.3); y = SIT_Y + (-138, -100, -62)[i] * G
            add_glow(frame, PX, y, 160 * ease_out(k), BTN_COL[i], 0.7 * (1 - k))
    if GLOW_T <= t < GLOW_T + 2.0:                    # it glows: burst
        kk = seg(t, GLOW_T, GLOW_T + 2.0); cx_, cy_ = PX, SIT_Y - 160 * G
        add_glow(frame, cx_, cy_, 600 * ease_out(kk), (255, 220, 160), 0.6 * (1 - kk))
        for j, sp in enumerate(SPARKS):
            dist = sp["v"] * ease_out(kk)
            x = cx_ + math.cos(sp["a"]) * dist; y = cy_ + math.sin(sp["a"]) * dist * 0.7 + 200 * kk * kk; rr = sp["s"] * (1 - kk)
            col = BTN_COL[j % 3]
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (int(255 * (1 - kk)),))

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame)
    if PEAK - 0.4 <= t < DOWN1 + 0.05:
        bx, by = ball_pos(t); r = ball_size(t) * (1 - 0.55 * ease(seg(t, DOWN1 - 0.5, DOWN1 + 0.05)))
        if t >= DOWN0:
            for i in range(1, 14):
                tt = t - i * 0.04
                if tt < DOWN0: break
                x, y = ball_pos(tt); add_glow(frame, x, y, 70 * (1 - i / 16), (255, 200, 140), 0.5 * (1 - i / 14))
        add_glow(frame, bx, by, r * 5, (255, 180, 110), 0.55)
        add_glow(frame, bx, by, r * 2.2, (255, 230, 180), 0.9)
        d.ellipse((bx - r * 0.6, by - r * 0.6, bx + r * 0.6, by + r * 0.6), fill=(255, 246, 210, 255))
    fx_, fy_ = flame_tip(rs)
    if DOWN1 <= t < DOWN1 + 1.6:
        kk = seg(t, DOWN1, DOWN1 + 1.6)
        add_glow(frame, fx_, fy_ + 60, 440 * ease_out(kk), (255, 200, 120), 0.65 * (1 - kk))
        for sp in SPARKS[:20]:
            dist = sp["v"] * 0.5 * ease_out(kk)
            x = fx_ + math.cos(sp["a"]) * dist; y = fy_ + 60 + math.sin(sp["a"]) * dist * 0.7 + 150 * kk * kk; rr = sp["s"] * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 240, 200, int(255 * (1 - kk))))
    if 9.0 <= t < HOPBACK:                            # a little steam: too warm!
        for j in range(3):
            k = ((t - 9.0) * 1.3 + j * 0.33) % 1.0
            x = PX - 20 + j * 22 + math.sin(t * 5 + j) * 8; y = SIT_Y + HEAD[1] * G - 90 - 60 * k
            r = 8 + 10 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 240, 255, int(140 * (1 - k))))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1400, 860, 1.75), (3.2, 1410, 860, 1.65), (6.6, 1430, 880, 1.8), (8.4, 1440, 860, 1.9), (10.6, 1420, 870, 1.7),
        (15.4, 1400, 840, 1.6), (17.3, 1420, 700, 1.25), (20.6, 1420, 640, 1.15), (22.0, 1400, 760, 1.4), (27.0, 1400, 790, 1.5)])
    if HOPBACK <= t < HOPBACK + 0.3:
        a = (1 - seg(t, HOPBACK, HOPBACK + 0.3)) * 6; cx += math.sin(t * 90) * a
    return cx, cy, z

def camera_v(t):
    Z0 = 1 / 0.85
    cx, cy, z = keyframes(t, [(0.0, 1415, 850, Z0 * 1.04), (3.2, 1420, 850, Z0 * 1.02), (8.4, 1440, 840, Z0 * 1.08),
                              (10.6, 1420, 850, Z0 * 1.02), (16.8, 1420, 830, Z0), (17.6, 1430, 720, Z0 * 0.96),
                              (20.7, 1430, 700, Z0 * 0.96), (22.2, 1420, 780, Z0), (27.0, 1430, 800, Z0)])
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.7, [57, 60, 64], 45), (1.7, 3.2, [53, 57, 60], 41), (3.2, 4.6, [55, 59, 62], 43),
        (4.6, 6.6, [50, 53, 57], 38), (6.6, 8.4, [57, 60, 64], 45), (8.4, 9.8, [53, 57, 60, 64], 41),
        (9.8, 11.2, [55, 59, 62], 43), (11.2, 12.2, [53, 56, 60], 41), (12.2, 14.2, [55, 59, 62, 65], 43),
        (14.2, 17.3, [60, 64, 67, 72], 48), (17.3, 20.7, [53, 57, 60, 64], 41), (20.7, 26.8, [60, 64, 67, 71], 48)])
    # hook: pop, pop, pop (lights go out, falling notes)
    for i, p in enumerate(POPS):
        snd.add(snd.musicbox(88 - i * 5, 0.5, 7), max(0, p - 0.2), 0.08, -0.2 + i * 0.2)
        snd.add(snd.tok(1200 - i * 200, 0.08), p, 0.07, 0.4)
    snd.add(snd.noise(1.2, 1200, 300, lambda x: np.sin(np.pi * np.clip(x / 1.2, 0, 1)) ** 2), 0.0, 0.05, 0.3)
    snd.add(snd.boing(500, 900, 0.3), 1.1, 0.08)
    snd.play(THEME, 1.8, 0.42, 0.10)
    snd.steps(3.25, 4.55, math.pi / 6, 0.08, (700, 850), 0.1)
    for i, s0 in enumerate(SHAKES):                   # it shakes; the lights flicker
        snd.add(snd.noise(0.5, 3000, 1500, lambda x: np.sin(np.pi * np.clip(x / 0.5, 0, 1)) ** 2), s0, 0.04, 0.4)
        snd.add(snd.musicbox(84 - i * 4, 0.4, 8), s0 + 0.25, 0.05 - i * 0.015, 0.4)
    snd.play([(76, 1), (72, 1), (69, 1.5), (68, 2)], 6.7, 0.45, 0.09)
    # the joke: too warm -> drip, drip, sizzle; hop back
    snd.steps(8.45, 8.95, math.pi / 8, 0.06)
    for j in range(5): snd.add(snd.tok(1500 + (j % 2) * 300, 0.06), 9.0 + j * 0.17, 0.06, 0.5)
    snd.add(snd.noise(0.8, 4000, 2500, lambda x: np.sin(np.pi * np.clip(x / 0.8, 0, 1)) ** 2), 9.0, 0.035, 0.4)
    snd.add(snd.boing(600, 1100, 0.3), HOPBACK + 0.02, 0.09)
    snd.add(snd.boing(700, 350, 0.25), 10.05, 0.06, 0.4)  # the nose goes back up
    # idea
    snd.add(snd.boing(400, 800, 0.3), 11.25, 0.06)
    snd.add(snd.musicbox(84), 11.4, 0.11, -0.2); snd.add(snd.musicbox(91), 11.55, 0.12, 0.2)
    # three sparks: ping, ping, ping
    for i, s in enumerate(SPARK_T):
        for j, m in enumerate([72 + i * 2, 76 + i * 2, 79 + i * 2]): snd.add(snd.musicbox(m, 0.8, 4), s + j * 0.12, 0.05, -0.4 + j * 0.2)
        snd.add(snd.musicbox(91 + i * 2, 2.0, 1.5), s + 0.8, 0.10, 0.4)
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), GLOW_T + 0.3 + i * 0.05, 0.07, -0.5 + i * 0.16)
    snd.add(snd.boing(350, 700, 0.3), 14.6, 0.07, 0.4)
    snd.play(THEME_B, 15.0, 0.4, 0.10, pan=0.3)
    for h in (15.8, 16.4): snd.add(snd.boing(420, 760, 0.3), h, 0.06); snd.add(snd.boing(380, 700, 0.3), h + 0.05, 0.05, 0.4)
    # the wave lights every snowflake
    snd.add(snd.noise(1.8, 2000, 7000, lambda x: np.sin(np.pi * np.clip(x / 1.8, 0, 1)) ** 2), LIGHT0, 0.04, 0.4)
    for i in range(16): snd.add(snd.musicbox(PENTA[2 + (i * 3) % 9], 1.2, 4), LIGHT0 + 0.1 + i * 0.11, 0.045, -0.7 + i * 0.09)
    snd.add(snd.noise(0.7, 6000, 1500, lambda x: np.sin(np.pi * np.clip(x / 0.7, 0, 1)) ** 2), GATHER0, 0.035, 0.4)
    for i, m in enumerate([79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), PEAK + i * 0.06, 0.07, -0.3 + i * 0.15)
    for i in range(7): snd.add(snd.musicbox(PENTA[10 - i], 1.2, 4), DOWN0 + i * 0.2, 0.04, 0.4 - i * 0.1)
    for i, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 2.5, 1.5), DOWN1 + i * 0.08, 0.08, -0.3 + i * 0.2)
    snd.add(snd.tok(1600, 0.06), STEP0, 0.06, 0.5); snd.add(snd.boing(500, 700, 0.2), STEP0 + 0.1, 0.05, 0.4)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.05, 0.05, 0.4)
    snd.ambience()
    snd.title_music()
