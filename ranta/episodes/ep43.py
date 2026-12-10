"""Episode 43 "The Little Cloud Who Fell"
Beat: frame 0 -> a little gray cloud is FALLING from the sky right beside Ranta -> THUD, it lands flat as a pancake
      -> Ranta hops (surprise) -> the cloud puffs back up, tries to float home to the sky ... and sinks (too cold, too gray)
      -> Ranta walks closer and stares -> the cloud floats over to look at his warm flame, sniffles ...
      -> JOKE: it rains right on Ranta's flame (tss!) -> he steps aside -> it follows him -> tss! again -> oops, it zips back
      -> sad: the cloud sinks and cries -> Ranta is sad (blue fire) -> idea
      -> THE SHARE: Ranta leans in, flame touches the cloud, a spark jumps (ting-ting) -> the cloud glows warm, poof!
      -> PEAK (new): it rises home in three hops, each higher, a ring of light each time -> it puffs big and
         RAINS LIGHT over the whole city (little lights land on every roof)
      -> one big drop falls slowly ... onto Ranta's flame again (he squeezes his eyes shut, callback) -> FWOOM, 1.35
      -> face front, smile, hops -> the cloud zooms up ... and falls down again beside him (loop back to frame 0)
Changes vs ep40-42: first image (a cloud falling from the sky; not steam popping, not a sneeze roll, not a pop out of snow),
partner type (nature/weather: a cloud), title form ("The X Who Y"), peak (three rising hops + a rain of light over the city;
not a heart, not notes lighting stars, not a line across the sky).
Refs: USE NEXT 1 (one tiny joke: rain on his flame, twice, + callback with the big drop), 2 (loop ending: falls again).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 43
EP_TITLE = "The Little Cloud Who Fell"
SYNOPSIS = "A little gray cloud falls from the sky and cannot go home. It even rains on Ranta's flame, two times! Ranta shares a spark, and the warm cloud rains light over the whole city."
STORY = 26.0
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (10.9, 14.9, "Pass the glow")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 17.4
EGG_POS = (1810, GROUND - 2)

RX0, RX, ASIDE = 1265, 1370, 1290
CX = 1600
HOV = GROUND - 330
LAND = 0.6
RAIN1, RAIN2 = (5.75, 6.3), (6.95, 7.4)
DOUSE1, DOUSE2 = 6.0, 7.15
SHARE = 11.4
WARM0 = 11.65
HOPS = [(12.6, 13.5, 1530, 420), (13.8, 14.7, 1500, 315), (15.0, 15.9, 1480, 225)]
PUFF = 16.0
LRAIN = (16.5, 19.0)
BIG0, BIG1 = 18.5, 19.8
FRONT = 20.6
JOY = (21.2, 22.0)
ZOOM0, ZOOM1 = 22.6, 23.3
FALL0, LAND2 = 24.6, 25.15

_r = random.Random(4343)

def stars(): return base_stars(seed=434)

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

def flame_y(fl): return GROUND - (372 + 110 * fl) * 1.25

# ---------------------------------------------------------------- the cloud
def cl_state(t):
    c = dict(x=CX, y=HOV, s=1.0, sq=1.0, warm=0.0, eyes=1, mouth=0, lx=-0.6, ly=0.0, tear=0.0, vis=1.0)
    bob = math.sin(t * 2.4) * 8
    def rest_y(s, sq): return GROUND - 92 * s * sq
    if t < LAND:                                       # falling from the sky
        k = seg(t, 0.0, LAND)
        c.update(y=lerp(130, rest_y(1, 1), k * k), eyes=1, mouth=1, lx=-0.3, ly=-1.0, sq=1.08)
    elif t < 1.25:                                     # THUD: flat as a pancake, then puffs back
        k = seg(t, LAND, 1.25)
        sq = 0.5 + 0.5 * ease_out(k) + 0.08 * math.sin(k * math.pi * 3) * (1 - k)
        c.update(sq=sq, y=rest_y(1, sq), eyes=0, mouth=1)
    elif t < 2.0:                                      # floats up a little
        k = ease(seg(t, 1.25, 2.0))
        c.update(y=lerp(rest_y(1, 1), HOV, k), eyes=1, lx=-1.0, ly=0.2)
    elif t < 2.6:                                      # tries to go home ... strain
        k = ease(seg(t, 2.0, 2.6))
        c.update(y=HOV - 160 * k, sq=1 + 0.06 * math.sin(t * 40), eyes=0, mouth=0, ly=-1.0, lx=0.0)
    elif t < 3.1:                                      # ... and sinks back
        k = ease(seg(t, 2.6, 3.1))
        c.update(y=HOV - 160 + 180 * k, eyes=0, mouth=-1, ly=0.5)
    elif t < 5.0:                                      # watches Ranta come; looks at his warm flame
        c.update(y=HOV + 20 + bob, eyes=1, mouth=-1, lx=-1.0, ly=0.2)
        if t > 4.0: c.update(ly=-0.8, mouth=0)
    elif t < 7.5:                                      # floats over him ... sniffles ... rain (twice)
        if t < 5.6:
            k = ease(seg(t, 5.0, 5.6)); c.update(x=lerp(CX, RX + 15, k), y=lerp(HOV + 20, GROUND - 830, k), eyes=1, mouth=0, lx=-1.0, ly=0.6)
        elif t < 6.6:
            c.update(x=RX + 15, y=GROUND - 830 + bob * 0.5, eyes=0, mouth=-1, ly=0.6)
            if 5.6 <= t < 5.8: c["sq"] = 1 - 0.12 * math.sin(seg(t, 5.6, 5.8) * math.pi)
        else:
            k = ease(seg(t, 6.6, 6.95)); c.update(x=lerp(RX + 15, ASIDE + 15, k), y=GROUND - 830 + bob * 0.5, eyes=0 if t > 6.9 else 1, mouth=-1, ly=0.8)
            if 6.85 <= t < 7.0: c["sq"] = 1 - 0.12 * math.sin(seg(t, 6.85, 7.0) * math.pi)
    elif t < 8.1:                                      # oops! zips back, embarrassed
        if t < 7.65: c.update(x=ASIDE + 15, y=GROUND - 830, eyes=1, mouth=1, ly=1.0, lx=0.0)
        else:
            k = ease(seg(t, 7.65, 8.1)); c.update(x=lerp(ASIDE + 15, CX, k), y=lerp(GROUND - 830, HOV, k), eyes=1, mouth=1, lx=-1.0, sq=1 - 0.1 * math.sin(k * math.pi))
    elif t < 10.8:                                     # sinks low, cries
        k = ease(seg(t, 8.1, 8.6))
        c.update(y=lerp(HOV, GROUND - 230, k) + bob * 0.4, eyes=0, mouth=-1, tear=seg(t, 8.3, 9.6), ly=0.6)
        if t >= 9.6: c.update(eyes=1, lx=-1.0, ly=-0.2, tear=0.0)
    elif t < WARM0:                                    # floats to Ranta's flame
        k = ease(seg(t, 10.8, 11.3)); c.update(x=lerp(CX, RX + 205, k), y=lerp(GROUND - 230, GROUND - 650, k), eyes=1, mouth=0, lx=-1.0, ly=0.3)
    else:
        w = ease(seg(t, WARM0, WARM0 + 0.7))
        c.update(warm=w, x=RX + 205, y=GROUND - 650, eyes=2, mouth=1, lx=-1.0)
        if t < 12.3:                                   # POOF
            k = seg(t, WARM0, 12.3); c.update(s=1.0 + 0.2 * ease_out(k), sq=1 + 0.1 * math.sin(k * math.pi * 2))
        else: c["s"] = 1.2
        px, py = RX + 205, GROUND - 650
        for (h0, h1, hx, hy) in HOPS:                  # three rising hops home
            if t >= h0:
                k = seg(t, h0, h1); e = ease_out(k)
                c.update(x=lerp(px, hx, e), y=lerp(py, hy, e) + 25 * math.sin(k * math.pi) * (k > 0.7), sq=1 + 0.12 * math.sin(k * math.pi))
            px, py = hx, hy
        if t >= HOPS[-1][1]:
            c.update(x=px, y=py + bob * 0.4, eyes=2, mouth=0, ly=1.0, lx=0.0)
        if t >= PUFF:
            k = seg(t, PUFF, PUFF + 0.5); c["s"] = 1.2 + 0.45 * ease_out(k)
            if t < PUFF + 0.5: c["sq"] = 1 + 0.1 * math.sin(k * math.pi * 2)
        if BIG0 - 0.3 <= t < BIG0 + 0.2: c["sq"] = 1 - 0.1 * math.sin(seg(t, BIG0 - 0.3, BIG0 + 0.2) * math.pi)
        if LRAIN[1] <= t: c.update(s=lerp(1.65, 1.35, ease(seg(t, LRAIN[1], LRAIN[1] + 1.0))), eyes=2, mouth=1, lx=-0.4, ly=1.0)
        if t >= ZOOM0:                                 # zooms up out of the sky ...
            k = ease_in(seg(t, ZOOM0, ZOOM1)); c.update(y=lerp(py, -450, k), s=1.35, eyes=2, mouth=1)
        if t >= FALL0:                                 # ... and falls down again beside him (loop)
            k = seg(t, FALL0, LAND2)
            c.update(x=CX, s=1.0, warm=1.0, y=lerp(130, rest_y(1, 1), k * k), eyes=1, mouth=1, ly=-1.0, lx=-0.3, sq=1.08)
            if t >= LAND2:
                kk = seg(t, LAND2, LAND2 + 0.6)
                sq = 0.5 + 0.5 * ease_out(kk) + 0.08 * math.sin(kk * math.pi * 3) * (1 - kk)
                c.update(sq=sq, y=rest_y(1, sq), eyes=2, mouth=1, lx=-1.0, ly=0.0)
    return c

CIRC = [(-78, 14, 60), (-34, -26, 66), (22, -44, 74), (74, -6, 62), (88, 30, 46), (-96, 40, 42), (0, 26, 82)]
C_BLINKS = [3.4, 9.9, 13.3, 20.0, 24.0]

def draw_cloud(frame, t, c):
    if c["y"] < -350: return
    S = 900; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2
    s = c["s"]; sq = c["sq"]; sx, sy = s / sq ** 0.5, s * sq
    X = lambda v: ox + v * sx
    Y = lambda v: oy + v * sy
    w = c["warm"]
    body = mix((150, 158, 184), (255, 222, 196), w)
    shade = mix((122, 128, 156), (250, 176, 160), w)
    lw = max(4, int(7 * s))
    for (x, y, r) in CIRC:
        d.ellipse((X(x - r) - lw, Y(y - r) - lw, X(x + r) + lw, Y(y + r) + lw), fill=INK)
    for (x, y, r) in CIRC:
        d.ellipse((X(x - r), Y(y - r), X(x + r), Y(y + r)), fill=shade + (255,))
    for (x, y, r) in CIRC:
        d.ellipse((X(x - r * 0.92), Y(y - r * 0.98), X(x + r * 0.86), Y(y + r * 0.72)), fill=body + (255,))
    d.ellipse((X(-10), Y(-58), X(40), Y(-36)), fill=(255, 255, 255, 150))
    # face
    ex_off, ey_off = c["lx"] * 7, c["ly"] * 6
    bl = blink_at(t, C_BLINKS)
    for side in (-1, 1):
        cx, cy = side * 30, 8
        ex, ey = cx + ex_off, cy + ey_off
        if c["eyes"] == 1 and bl < 0.6:
            eh = 22 * (1 - bl) + 4
            d.ellipse((X(ex) - 10 * sx, Y(ey - eh / 2), X(ex) + 10 * sx, Y(ey + eh / 2)), fill=(40, 22, 30, 255))
            d.ellipse((X(ex) - 6 * sx, Y(ey - eh / 2 + 3), X(ex), Y(ey - eh / 2 + 9)), fill=(255, 255, 255, 255))
        elif c["eyes"] == 2:
            d.arc((X(cx) - 12 * sx, Y(cy - 4), X(cx) + 12 * sx, Y(cy + 12)), 200, 340, fill=INK, width=max(3, int(6 * s)))
        else:
            d.arc((X(cx) - 12 * sx, Y(cy - 6), X(cx) + 12 * sx, Y(cy + 8)), 20, 160, fill=INK, width=max(3, int(6 * s)))
        d.ellipse((X(side * 54) - 12 * sx, Y(24), X(side * 54) + 12 * sx, Y(36)), fill=mix((196, 186, 214), (255, 150, 160), w) + (210,))
    mx = ex_off * 0.5
    if c["mouth"] == 1:
        d.ellipse((X(mx) - 9 * sx, Y(28), X(mx) + 9 * sx, Y(46)), fill=(120, 40, 50, 255), outline=INK)
    elif c["mouth"] == -1:
        d.arc((X(mx) - 11 * sx, Y(34), X(mx) + 11 * sx, Y(50)), 200, 340, fill=INK, width=max(3, int(5 * s)))
    else:
        d.arc((X(mx) - 11 * sx, Y(24), X(mx) + 11 * sx, Y(40)), 20, 160, fill=INK, width=max(3, int(5 * s)))
    if c["tear"] > 0.05:
        k = c["tear"]; tx, ty = -36, 20 + 40 * k
        d.ellipse((X(tx) - 6 * sx, Y(ty - 8), X(tx) + 6 * sx, Y(ty + 8)), fill=(190, 225, 255, int(230 * (1 - 0.5 * k))))
    paste(frame, lay, c["x"] - ox, c["y"] - oy)

def cloud_bottom(c): return c["x"], c["y"] + 70 * c["s"] * c["sq"]

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    c = cl_state(t)
    if t < LAND:
        st.update(mouth="o"); look_at(st, c["x"], c["y"])
    elif t < 1.3:                                      # THUD -> surprise hop
        k = seg(t, LAND, 1.3)
        st.update(mouth="o", lookx=1.0, looky=0.4, y=GROUND - math.sin(k * math.pi) * 75,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi), lean=-0.15 * math.sin(k * math.pi))
    elif t < 3.0:
        st.update(mouth="line"); look_at(st, c["x"], c["y"])
    elif t < 4.0:
        walk_seg(st, t, 3.0, 4.0, RX0, RX, rate=6, bob=9)
        st.update(mouth="line", lean=0.08 * st["walking"]); look_at(st, c["x"], c["y"])
    elif t < 10.2:
        st.update(x=RX, mouth="line"); look_at(st, c["x"], c["y"])
        if t >= 5.0: st.update(mouth="o" if t < 5.9 else "line")
        if t >= DOUSE1:                                # tss! the flame goes small
            k = seg(t, DOUSE1, DOUSE1 + 0.25)
            st.update(flame=lerp(1.0, 0.55, ease(k)), lookx=0.1, looky=-1.0)
            if t < DOUSE1 + 0.3: st.update(squash=1 - 0.08 * math.sin(k * math.pi), blink=1.0)
        if 6.4 <= t < 6.95:                            # steps aside
            walk_seg(st, t, 6.4, 6.95, RX, ASIDE, rate=10, bob=8); st.update(mouth="line", lookx=-0.3, looky=-0.6, flame=0.55)
        elif t >= 6.95: st["x"] = ASIDE
        if t >= 6.95: st.update(lookx=0.1, looky=-1.0, flame=0.55)
        if t >= DOUSE2:                                # tss! again
            k = seg(t, DOUSE2, DOUSE2 + 0.25)
            st.update(flame=lerp(0.55, 0.42, ease(k)), mouth="o")
            if t < DOUSE2 + 0.5: st.update(y=GROUND - math.sin(seg(t, DOUSE2, DOUSE2 + 0.5) * math.pi) * 30)
        if t >= 7.6:                                   # watches it zip away; flame comes back
            st.update(flame=lerp(0.42, 0.9, ease(seg(t, 7.6, 8.2))), mouth="line"); look_at(st, c["x"], c["y"])
        if 8.2 <= t < 9.5:                             # sad
            k = ease(seg(t, 8.2, 8.7))
            st.update(sad=k, mouth="sad", flame=0.9 - 0.1 * k, lean=0.06 * k); look_at(st, c["x"], c["y"])
        if 9.5 <= t < 10.2:                            # idea
            k = seg(t, 9.5, 10.15)
            st.update(sad=0.8 * (1 - ease(seg(t, 9.5, 9.65))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                      flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7, lean=0.0)
    else:
        st["x"] = RX
        if t < 10.8:
            walk_seg(st, t, 10.2, 10.8, ASIDE, RX, rate=8, bob=8); st.update(mouth="smile"); look_at(st, c["x"], c["y"])
        if 10.8 <= t < 12.6:                           # THE SHARE: flame touches the cloud
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.24 * ease(seg(t, 10.9, 11.3)) * (1 - ease(seg(t, 12.0, 12.5))), lookx=1.0, looky=-0.6, mouth="smile",
                      flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, 12.2))))
            if t > 11.9: st["mouth"] = "grin"
        if 12.6 <= t < BIG0:                           # watches it rise ... the rain of light
            st.update(flame=0.32, glassb=0.72, mouth="o" if t < 15.9 else "grin"); look_at(st, c["x"], c["y"])
        if BIG0 <= t < BIG1:                           # the big drop comes ... he squeezes his eyes shut
            st.update(flame=0.32, glassb=0.72, mouth="o")
            k = ease_in(seg(t, BIG0, BIG1)); dy = lerp(cloud_bottom(cl_state(BIG0))[1], flame_y(0.32) + 20, k)
            look_at(st, st["x"], dy)
            if t >= 19.1:
                st.update(mouth="line", blink=1.0, squash=1 - 0.08 * ease(seg(t, 19.1, 19.4)), looky=-0.6)
        if t >= BIG1:                                  # FWOOM: the light comes back, big
            k = seg(t, BIG1, BIG1 + 0.7)
            st.update(mouth="o", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                      y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
            if t > BIG1 + 0.5: st["mouth"] = "grin"
        if t >= FRONT:
            k = ease(seg(t, FRONT, FRONT + 0.6))
            st.update(lookx=lerp(0.0, 0.0, k), looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.7, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if ZOOM0 <= t < 23.5: st.update(mouth="o", lookx=0.3, looky=-1.0)
            if FALL0 <= t < LAND2: st.update(mouth="o"); look_at(st, c["x"], c["y"])
            if t >= LAND2:
                k = seg(t, LAND2, LAND2 + 0.6)
                st.update(y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=1.0, looky=0.3, mouth="o" if t < LAND2 + 0.45 else "grin")
    if st.get("blink", 0) < 1.0:
        st["blink"] = blink_at(t, BLINKS)
    return st

# ---------------------------------------------------------------- effects
DROPS = []
for i in range(48):
    t0 = LRAIN[0] + (LRAIN[1] - LRAIN[0]) * i / 48 + _r.uniform(0, 0.05)
    DROPS.append(dict(t0=t0, ox=_r.uniform(-1, 1), land=_r.uniform(560, GROUND - 20), col=_r.choice([(255, 214, 140), (255, 190, 200), (255, 238, 190)])))
SPARKS = [dict(a=_r.uniform(0, 6.28), v=_r.uniform(250, 560), s=_r.uniform(4, 10)) for _ in range(36)]
PCOL = [(255, 214, 140), (255, 170, 190), (255, 238, 190)]

def drop_shape(d, x, y, r, col):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    d.polygon([(x - r * 0.8, y - r * 0.4), (x + r * 0.8, y - r * 0.4), (x, y - r * 2.4)], fill=col)

def drop_xy(dr, t):
    """a drop of light falls from the cloud at t0; returns (x, y, landed_k) or None"""
    if t < dr["t0"]: return None
    c = cl_state(dr["t0"]); bx, by = cloud_bottom(c)
    x = bx + dr["ox"] * 330
    fall = (t - dr["t0"]) * 900
    y = by - 20 + fall
    if y >= dr["land"]: return x, dr["land"], (t - dr["t0"]) - (dr["land"] - by + 20) / 900
    return x, y, None

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    # little lights that landed on the roofs stay on
    for dr in DROPS:
        p = drop_xy(dr, t)
        if p and p[2] is not None:
            x, y, lk = p
            a = 0.35 + 0.65 * max(0, 1 - lk / 0.5)
            add_glow(frame, x, y, 70 + 80 * max(0, 1 - lk / 0.5), dr["col"], 0.5 * a)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 248, 225, int(255 * min(1, a + 0.2))))
            if lk < 0.4:
                d.polygon(star_poly(x, y - 10, 18 * (1 - lk / 0.4) + 4, t * 3), fill=(255, 240, 190, 230))
    c = cl_state(t)
    if c["warm"] > 0.02 and c["y"] > -300:
        add_glow(frame, c["x"], c["y"], 330 * c["s"], (255, 190, 150), 0.38 * c["warm"])
    if c["y"] > GROUND - 400:                          # shadow on the roof
        hh = clamp((GROUND - 92 - c["y"]) / 300); sw = 120 * (1 - 0.6 * hh)
        d.ellipse((c["x"] - sw, GROUND - 10, c["x"] + sw, GROUND + 14), fill=(5, 0, 15, int(110 * (1 - 0.7 * hh))))

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    c = cl_state(t)
    # rings of light at each hop home
    for (h0, h1, hx, hy) in HOPS:
        if h1 - 0.2 <= t < h1 + 1.0:
            k = seg(t, h1 - 0.2, h1 + 1.0); r = 60 + 260 * ease_out(k)
            d.ellipse((hx - r, hy + 40 - r * 0.35, hx + r, hy + 40 + r * 0.35), outline=(255, 226, 170, int(230 * (1 - k))), width=8)
            add_glow(frame, hx, hy + 40, r * 1.2, (255, 200, 150), 0.25 * (1 - k))
    draw_cloud(frame, t, c)
    # sad rain (the joke): falls right on Ranta's flame
    for (r0, r1) in (RAIN1, RAIN2):
        if r0 <= t < r1 + 0.4:
            cc = cl_state(r0 + 0.05); bx, by = cloud_bottom(cc)
            for j in range(10):
                tt = t - r0 - j * 0.05
                if tt < 0 or r0 + j * 0.05 > r1: continue
                y = by + tt * 1100; x = bx + ((j * 37) % 60 - 30)
                if y > flame_y(1.0) + 60: continue
                drop_shape(d, x, y, 7, (170, 205, 245, 230))
    for t0 in (DOUSE1, DOUSE2):                       # tss: little puffs of steam
        if t0 <= t < t0 + 0.9:
            k = seg(t, t0, t0 + 0.9); fx, fy = flame_tip(rs)
            for j in range(5):
                x = fx + (j - 2) * 18 + math.sin(t * 6 + j) * 6; y = fy - 10 - 120 * ease_out(k) - j * 8
                r = 12 + 16 * k
                d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 205, 225, int(170 * (1 - k))))
    if SHARE - 0.15 <= t < SHARE + 0.45:              # THE SHARE: flame touches the cloud, a spark jumps
        fx, fy = flame_tip(rs); ex, ey = cl_state(SHARE + 0.3)["x"] - 40, cl_state(SHARE + 0.3)["y"] + 30
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.2, SHARE + 0.45)))
        k = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 60
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    for (t0, big) in ((WARM0, 1.0), (PUFF, 1.3)):     # warm bursts
        if t0 <= t < t0 + 1.6:
            kk = seg(t, t0, t0 + 1.6); cx_, cy_ = cl_state(t0 + 0.05)["x"], cl_state(t0 + 0.05)["y"]
            add_glow(frame, cx_, cy_, 520 * big * ease_out(kk), (255, 170, 150), 0.5 * (1 - kk))
            for j, sp in enumerate(SPARKS):
                dist = sp["v"] * big * ease_out(kk)
                x = cx_ + math.cos(sp["a"]) * dist; y = cy_ + math.sin(sp["a"]) * dist * 0.7 + 200 * kk * kk; rr = sp["s"] * (1 - kk)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=PCOL[j % 3] + (int(255 * (1 - kk)),))
    for dr in DROPS:                                   # the rain of light (falling part)
        p = drop_xy(dr, t)
        if p and p[2] is None:
            x, y, _ = p
            add_glow(frame, x, y, 40, dr["col"], 0.5); drop_shape(d, x, y, 8, dr["col"] + (255,))
    if BIG0 <= t < BIG1 + 0.02:                        # the one big drop, slow, onto his flame
        bx, by = cloud_bottom(cl_state(BIG0))
        k = ease_in(seg(t, BIG0, BIG1)); fx = rs["x"]
        x = lerp(bx, fx, ease(seg(t, BIG0, BIG0 + 0.5))); y = lerp(by, flame_y(0.32) + 20, k)
        add_glow(frame, x, y, 150, (255, 200, 150), 0.7); drop_shape(d, x, y, 20, (255, 236, 200, 255))
    if BIG1 <= t < BIG1 + 1.6:                         # FWOOM
        kk = seg(t, BIG1, BIG1 + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 200, 120), 0.65 * (1 - kk))
        for sp in SPARKS[:22]:
            dist = sp["v"] * 0.55 * ease_out(kk)
            x = fx + math.cos(sp["a"]) * dist; y = fy + 60 + math.sin(sp["a"]) * dist * 0.7 + 150 * kk * kk; rr = sp["s"] * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 240, 200, int(255 * (1 - kk))))
    for t0 in (LAND, LAND2):                           # thud dust
        if t0 <= t < t0 + 0.6:
            k = seg(t, t0, t0 + 0.6)
            for j in range(8):
                a = math.pi * (j / 7); x = CX + math.cos(a) * (120 + 140 * ease_out(k)); y = GROUND - 10 - math.sin(a) * 40 * ease_out(k)
                r = 14 * (1 - k)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 224, 240, int(200 * (1 - k))))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1460, 760, 1.5), (2.0, 1460, 800, 1.6), (4.8, 1440, 760, 1.5), (8.2, 1460, 820, 1.65), (10.8, 1450, 760, 1.55),
        (12.6, 1460, 620, 1.2), (16.0, 1480, 560, 1.1), (19.6, 1440, 700, 1.25), (20.6, 1450, 790, 1.5), (26.0, 1460, 790, 1.5)])
    for t0 in (LAND, LAND2):
        if t0 <= t < t0 + 0.3:
            a = (1 - seg(t, t0, t0 + 0.3)) * 6; cy += math.sin(t * 90) * a
    return cx, cy, z

def camera_v(t):
    Z0 = 1 / 0.85
    cx, cy, z = keyframes(t, [(0.0, 1490, 780, Z0), (2.0, 1490, 800, Z0 * 1.04), (4.8, 1480, 770, Z0 * 1.02),
                              (8.2, 1490, 800, Z0 * 1.04), (10.8, 1490, 790, Z0 * 1.03), (12.6, 1490, 740, Z0),
                              (19.6, 1480, 740, Z0), (20.6, 1490, 790, Z0 * 1.04), (26.0, 1490, 780, Z0)])
    for t0 in (LAND, LAND2):
        if t0 <= t < t0 + 0.3:
            a = (1 - seg(t, t0, t0 + 0.3)) * 6; cy += math.sin(t * 90) * a
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.3, [57, 60, 64], 45), (1.3, 3.1, [53, 57, 60], 41), (3.1, 5.0, [55, 59, 62], 43),
        (5.0, 7.6, [57, 60, 64], 45), (7.6, 9.5, [50, 53, 57], 38), (9.5, 10.8, [53, 56, 60], 41),
        (10.8, 12.6, [55, 59, 62, 65], 43), (12.6, 16.0, [60, 64, 67, 72], 48), (16.0, 19.8, [53, 57, 60, 64], 41),
        (19.8, 25.8, [60, 64, 67, 71], 48)])
    # hook: falling ... THUD
    snd.add(snd.boing(1300, 420, 0.6), 0.0, 0.07, 0.3)
    snd.add(snd.tok(180, 0.12), LAND, 0.12, 0.3); snd.add(snd.noise(0.4, 2000, 500, lambda x: np.exp(-x * 10)), LAND, 0.12, 0.3)
    snd.add(snd.boing(300, 700, 0.35), LAND + 0.08, 0.06, 0.3)
    snd.play(THEME, 1.4, 0.42, 0.10)
    snd.add(snd.boing(500, 900, 0.5), 2.0, 0.04, 0.3); snd.add(snd.boing(800, 400, 0.45), 2.65, 0.04, 0.3)
    snd.steps(3.05, 3.95, math.pi / 6, 0.08, (700, 850), 0.1)
    # joke: tss! ... tss!
    for (r0, r1) in (RAIN1, RAIN2):
        for j in range(6): snd.add(snd.musicbox(96 + (j % 3) * 2, 0.2, 14), r0 + j * 0.07, 0.035, -0.1)
    for t0 in (DOUSE1, DOUSE2):
        snd.add(snd.noise(0.5, 7000, 2500, lambda x: np.exp(-x * 6)), t0, 0.09, -0.1)
    snd.steps(6.42, 6.9, math.pi / 6, 0.07, (750, 900), 0.1)
    snd.add(snd.boing(500, 1100, 0.3), 7.65, 0.06, 0.3)
    snd.play([(76, 1), (72, 1), (69, 1.5), (68, 2)], 8.3, 0.45, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), 9.55, 0.06)
    snd.add(snd.musicbox(84), 9.7, 0.11, -0.2); snd.add(snd.musicbox(91), 9.85, 0.12, 0.2)
    snd.steps(10.25, 10.75, math.pi / 6, 0.07, (700, 850), 0.1)
    # THE SHARE (signature ting) ... warm, poof
    snd.share_ting(SHARE)
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), WARM0 + i * 0.05, 0.07, -0.5 + i * 0.16)
    snd.play(THEME_B, 12.2, 0.36, 0.08, pan=0.3)
    for i, (h0, h1, hx, hy) in enumerate(HOPS):
        snd.add(snd.boing(400 + i * 120, 900 + i * 200, 0.4), h0, 0.06, 0.2)
        for j, m in enumerate([79, 84, 88]): snd.add(snd.musicbox(m + i * 2, 1.6, 2.5), h1 - 0.15 + j * 0.05, 0.05, 0.2)
    for i, m in enumerate([72, 76, 79, 84, 88]): snd.add(snd.musicbox(m, 3.0, 1.4), PUFF + i * 0.06, 0.07, -0.3 + i * 0.15)
    for dr in DROPS[::2]: snd.add(snd.musicbox(PENTA[int((dr["ox"] + 1) * 5) % 11] + 12, 0.8, 6), dr["t0"] + 0.45, 0.03, dr["ox"] * 0.6)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), BIG0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), BIG1, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), BIG1 + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    snd.add(snd.boing(500, 1400, 0.5), ZOOM0, 0.05, 0.2)
    snd.add(snd.boing(1300, 420, 0.55), FALL0, 0.06, 0.3)
    snd.add(snd.tok(200, 0.1), LAND2, 0.1, 0.3); snd.add(snd.boing(300, 700, 0.35), LAND2 + 0.08, 0.06, 0.3)
    snd.ambience()
    snd.title_music()
