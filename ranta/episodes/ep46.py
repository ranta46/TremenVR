"""Episode 46 "One Light at a Time"
Beat: frame 0 -> Ranta is already wrapped up in a string of dark Christmas lights; he wiggles (the lead bulb, which has a
      little face, hangs by his side, dark and sad) -> he hops and spins, the string falls off onto the roof (clink)
      -> the lead bulb looks up at him; Ranta stares -> it tries hard to light up: a flicker ... fizz ... dark
      -> JOKE: Ranta leans in for a closer look and the string zips right back around him (sproing!) - stuck again;
         the bulb beside his face smiles (it likes the hug); he wiggles, hops, spins it off, wobbles dizzy -> sad -> idea
      -> THE SHARE: flame to the lead bulb, a spark jumps (ting-ting) -> it lights warm gold
      -> the light runs down the string ONE LIGHT AT A TIME (a rising scale of tings)
      -> PEAK (new): the string flies up and winds itself into a big glowing Christmas tree; the lead bulb is the star on top
      -> one light drops from the top into Ranta's flame -> 1.35 -> face front, smile, hops
      -> loop: the lit string slides down and wraps him up again (like frame 0), now warm and bright; a tiny wiggle
Changes vs ep43-45: first image (Ranta already tangled in the problem; not a falling cloud, a running cookie, eyes in the
dark), partner type (object: a string of lights), title form ("One X at a Time"), peak (the string builds a tree).
Refs: USE NEXT 1 (one tiny joke: zips back - stuck again), 2 (loop: wrapped again like frame 0).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 46
EP_TITLE = "One Light at a Time"
SYNOPSIS = "Ranta is all wrapped up in a string of dark lights. When he tries to help, it jumps right back on him! Ranta shares a spark, the lights come on one at a time, and they make a big glowing tree."
STORY = 22.4
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (3.8, 7.0, "Stuck again!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 15.4
EGG_POS = (1150, GROUND - 2)

def stars(): return base_stars(seed=464)

RX0, RX1, RX2 = 1300, 1360, 1420
HX = 1600                          # lead bulb on the roof
TX, TOPY, BOTY = 1660, GROUND - 820, GROUND - 30
N = 40
HOP1 = (0.55, 1.25)
FLICK = (2.8, 3.35)
LEAN0 = 3.6
ZIP0, ZIP1 = 4.0, 4.45
WIG = (4.6, 5.0, 5.4, 5.8)
HOP2 = (5.8, 6.4)
DIZZY1 = 7.0
SAD0, IDEA0 = 7.0, 8.0
WALK2 = (8.6, 9.0)
SHARE = 9.3
LIT0 = 9.6
CH0, CHD = 10.0, 0.05             # bulb i lights at CH0 + i*CHD
UP0, UP1 = 12.2, 14.6
STAR = 14.6
DROP0, FWOOM = 16.0, 17.2
FRONT = 17.8
JOY = (18.4, 19.2)
WRAP2_0, WRAP2_1 = 20.0, 20.8
WIG2 = (21.1, 21.6)

COLS = [(255, 96, 96), (255, 210, 80), (110, 230, 120), (110, 170, 255), (255, 140, 210)]
DARK = (78, 82, 108)
HEAD_LIT = (255, 214, 110)
WIRE = (34, 82, 58)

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

def spin_hop(st, t, t0, t1, h=110):
    k = seg(t, t0, t1)
    st.update(mouth="o", y=GROUND - math.sin(k * math.pi) * h, lookx=math.cos(k * 4 * math.pi), looky=0.0,
              squash=1 + 0.10 * math.sin(k * math.pi * 2), lean=0.12 * math.sin(k * 4 * math.pi), flame=1.0 + 0.5 * math.sin(k * math.pi))

# ---------------------------------------------------------------- the string: shapes (lists of (x, y, depth))
def wrap_shape(rs):
    rx, ry, ln = rs["x"], rs["y"], rs.get("lean", 0.0)
    sa = math.sin(math.radians(ln * 20))
    pts = []
    def P(x, y, dep):
        h = ry - y; pts.append((x + h * sa, y, dep))
    P(rx + 190, ry - 70, 1.0)                          # lead bulb: socket bottom beside him
    for i in range(1, 31):                             # 1.5 loops around his body (front low, back rising)
        th = (i - 1) / 29 * 3 * math.pi
        k, ph = int(th // (2 * math.pi)), th % (2 * math.pi)
        if k == 0 and ph < math.pi: yb = -110
        elif k == 0: yb = lerp(-110, -362, (ph - math.pi) / math.pi)
        else: yb = -362
        P(rx + 136 * math.cos(ph), ry + yb + 16 * math.sin(ph), math.sin(ph) if abs(math.sin(ph)) > 0.02 else 0.3)
    for i in range(31, N):                             # the tail hangs down his left side to the roof
        s = (i - 30) / (N - 31)
        P(rx - 140 - 90 * s, lerp(ry - 350, GROUND - 8, ease(s)), 0.4)
    return pts

def floor_shape(t):
    pts = [(HX, GROUND, 1.0)]
    for i in range(1, N):
        s = (i - 1) / (N - 2)
        wig = 0.0
        if CH0 <= t < UP0:                             # happy little wave while it lights up
            wig = 10 * math.sin(t * 9 - i * 0.5) * ease(seg(t, CH0, CH0 + 0.5))
        pts.append((HX + 50 + 150 * s + 46 * math.sin(s * 4 * math.pi), GROUND - 8 - abs(math.sin(s * 4 * math.pi)) * 34 - abs(wig), 0.5))
    return pts

def tree_shape(t):
    pts = [(TX, TOPY, 1.0)]
    for i in range(1, N):
        v = (i - 1) / (N - 2)
        r = 26 + 186 * v; ph = v * 2 * math.pi * 3.5 + 0.6
        pts.append((TX + r * math.sin(ph), TOPY + 46 + v * (BOTY - TOPY - 46) + 0.16 * r * math.cos(ph), math.cos(ph)))
    return pts

def morph(A, B, t, t0, t1, stagger=0.45, lift=60, head_first=True):
    out = []
    for i, (a, b) in enumerate(zip(A, B)):
        q = i / (N - 1) if head_first else 1 - i / (N - 1)
        k = ease(seg(t, t0 + q * stagger * (t1 - t0), t0 + (q * stagger + 1 - stagger) * (t1 - t0)))
        x = lerp(a[0], b[0], k); y = lerp(a[1], b[1], k) - math.sin(k * math.pi) * lift
        dep = a[2] if k < 0.5 else b[2]
        out.append((x, y, dep))
    return out

def string_pts(t, rs):
    if t < HOP1[0] + 0.05: return wrap_shape(rs)
    if t < HOP1[1]: return morph(wrap_shape(rs), floor_shape(t), t, HOP1[0] + 0.05, HOP1[1], 0.3, 80, False)
    if t < ZIP0: return floor_shape(t)
    if t < ZIP1: return morph(floor_shape(t), wrap_shape(rs), t, ZIP0, ZIP1, 0.35, 90)
    if t < HOP2[0] + 0.05: return wrap_shape(rs)
    if t < HOP2[1]: return morph(wrap_shape(rs), floor_shape(t), t, HOP2[0] + 0.05, HOP2[1], 0.3, 80, False)
    if t < UP0: return floor_shape(t)
    if t < UP1: return morph(floor_shape(t), tree_shape(t), t, UP0, UP1, 0.55, 160)
    if t < WRAP2_0: return tree_shape(t)
    if t < WRAP2_1: return morph(tree_shape(t), wrap_shape(rs), t, WRAP2_0, WRAP2_1, 0.4, -40)
    return wrap_shape(rs)

def lit_of(t, i):
    if FLICK[0] <= t < FLICK[1]:                       # tries so hard ... flicker ... out
        return 0.45 * (math.sin(t * 61 + i * 0.3) > 0.2) * (1 - seg(t, FLICK[1] - 0.15, FLICK[1]))
    if i == 0: return ease(seg(t, LIT0, LIT0 + 0.25))
    return ease(seg(t, CH0 + i * CHD, CH0 + i * CHD + 0.12))

def twinkle(t, i):
    if STAR <= t < STAR + 1.8:
        return 0.55 + 0.45 * math.sin(t * 9 - i * 0.7)
    return 0.85 + 0.15 * math.sin(t * 3 + i * 1.3)

# ---------------------------------------------------------------- the lead bulb (has a face)
def head_state(t):
    h = dict(eyes="open", mouth="sad", lx=-0.8, ly=-0.3, lift=0.0, sq=1.0, tilt=0.0)
    if t < HOP1[0]: h.update(lx=-1.0, ly=0.0, mouth="sad")
    elif t < 1.6:
        h.update(eyes="closed" if t < 1.35 else "open", mouth="o")
        if HOP1[1] <= t < HOP1[1] + 0.3: h["sq"] = 1 - 0.15 * math.sin(seg(t, HOP1[1], HOP1[1] + 0.3) * math.pi)
    elif t < FLICK[0]: h.update(lx=-1.0, ly=-0.6, mouth="sad")
    elif t < FLICK[1] + 0.4: h.update(eyes="closed", mouth="o", sq=1 + 0.06 * math.sin(t * 40))
    elif t < ZIP0: h.update(lx=-1.0, ly=-0.6, mouth="sad", tilt=-12 * ease(seg(t, FLICK[1] + 0.4, FLICK[1] + 0.8)))
    elif t < HOP2[0]:
        h.update(lx=-1.0, ly=-0.2, mouth="o" if t < 4.9 else "smile", eyes="open" if t < 4.9 else "happy")
    elif t < SAD0: h.update(eyes="closed" if t < HOP2[1] + 0.2 else "open", mouth="o", lx=-1.0, ly=-0.6)
    elif t < SHARE: h.update(mouth="sad", tilt=-14 * ease(seg(t, SAD0, SAD0 + 0.5)), lx=-0.6, ly=0.4)
    else:
        h.update(tilt=-14 * (1 - ease(seg(t, SHARE + 0.2, SHARE + 0.5))), lx=-1.0, ly=-0.4, mouth="o")
        if t >= LIT0: h.update(eyes="happy", mouth="smile")
        if LIT0 + 0.1 <= t < LIT0 + 0.7: h["lift"] = math.sin(seg(t, LIT0 + 0.1, LIT0 + 0.7) * math.pi) * 70
        if CH0 <= t < UP0: h.update(eyes="open", lx=1.0, ly=0.2, mouth="smile")
        if t >= UP0: h.update(eyes="happy", mouth="smile", lx=0, ly=0)
        if DROP0 <= t < FWOOM: h.update(eyes="open", lx=-0.6, ly=1.0)
        if t >= FRONT: h.update(eyes="happy")
        if t >= WRAP2_1: h.update(eyes="open" if t < 21.0 else "happy", lx=-1.0, ly=-0.2)
    return h

def draw_head(frame, t, x, yb, lit, h, scale=1.0):
    S = 320; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S - 20
    sq = h["sq"]; sx, sy = scale / sq ** 0.5, scale * sq
    X = lambda v: ox + v * sx
    Y = lambda v: oy + v * sy
    body = mix(DARK, HEAD_LIT, lit)
    # socket
    d.rounded_rectangle((X(-26), Y(-38), X(26), Y(0)), radius=8, fill=INK)
    d.rounded_rectangle((X(-20), Y(-33), X(20), Y(-5)), radius=6, fill=WIRE + (255,))
    for yy in (-26, -15): d.line((X(-18), Y(yy), X(18), Y(yy)), fill=mix(WIRE, (0, 0, 0), 0.3) + (255,), width=3)
    # bulb (soft teardrop)
    d.ellipse((X(-58), Y(-160), X(58), Y(-34)), fill=INK)
    d.polygon([(X(-30), Y(-44)), (X(30), Y(-44)), (X(22), Y(-30)), (X(-22), Y(-30))], fill=INK)
    d.ellipse((X(-51), Y(-153), X(51), Y(-41)), fill=body + (255,))
    d.polygon([(X(-24), Y(-48)), (X(24), Y(-48)), (X(17), Y(-36)), (X(-17), Y(-36))], fill=body + (255,))
    d.ellipse((X(-34), Y(-140), X(-14), Y(-104)), fill=(255, 255, 240, int(90 + 120 * lit)))
    if lit < 0.6:                                      # frost on the cold glass
        fa = int(200 * (1 - lit / 0.6))
        for (fx, fy) in ((-40, -130), (38, -120), (-44, -70), (42, -66), (8, -150)):
            d.ellipse((X(fx) - 5, Y(fy) - 5, X(fx) + 5, Y(fy) + 5), fill=(230, 242, 255, fa))
    # face
    ey = -96; lx, ly = h["lx"] * 5, h["ly"] * 5
    bl = blink_at(t, [3.9, 8.3, 12.9, 19.7])
    for side in (-1, 1):
        ex = side * 19 + lx
        if h["eyes"] == "open" and bl < 0.5:
            d.ellipse((X(ex - 8), Y(ey + ly - 11), X(ex + 8), Y(ey + ly + 11)), fill=(40, 22, 30, 255))
            d.ellipse((X(ex - 5), Y(ey + ly - 8), X(ex), Y(ey + ly - 3)), fill=(255, 255, 255, 255))
        elif h["eyes"] == "happy":
            d.arc((X(ex - 10), Y(ey - 6), X(ex + 10), Y(ey + 10)), 200, 340, fill=INK, width=5)
        else:
            d.arc((X(ex - 10), Y(ey - 10), X(ex + 10), Y(ey + 4)), 20, 160, fill=INK, width=5)
        d.ellipse((X(side * 34 + lx * 0.5) - 9, Y(-76) - 5, X(side * 34 + lx * 0.5) + 9, Y(-76) + 5),
                  fill=mix((190, 180, 210), (255, 140, 130), lit) + (190,))
    mx, my = lx * 0.8, -74 + ly
    if h["mouth"] == "smile": d.arc((X(mx - 11), Y(my - 10), X(mx + 11), Y(my + 8)), 20, 160, fill=INK, width=4)
    elif h["mouth"] == "o": d.ellipse((X(mx - 6), Y(my - 4), X(mx + 6), Y(my + 10)), fill=(120, 40, 50, 255), outline=INK, width=3)
    else: d.arc((X(mx - 10), Y(my), X(mx + 10), Y(my + 14)), 205, 335, fill=INK, width=4)
    if h["tilt"]: lay = lay.rotate(h["tilt"], resample=Image.BICUBIC, center=(ox, oy))
    if lit > 0.02: add_glow(frame, x, yb - 100 * scale - h["lift"], int(200 * scale), (255, 210, 120), 0.55 * lit)
    paste(frame, lay, x - ox, yb - h["lift"] - oy)

def draw_bulb(d, frame, x, y, col, lit, glow_on=True):
    c = mix(DARK, col, lit)
    if lit > 0.05 and glow_on: add_glow(frame, x, y - 20, 54, col, 0.55 * lit)
    d.rounded_rectangle((x - 9, y - 12, x + 9, y + 4), radius=3, fill=INK)
    d.ellipse((x - 13, y - 42, x + 13, y - 6), fill=INK)
    d.ellipse((x - 9, y - 38, x + 9, y - 9), fill=c + (255,))
    d.ellipse((x - 6, y - 34, x - 1, y - 26), fill=(255, 255, 255, int(80 + 140 * lit)))

def draw_string(frame, t, rs, front):
    pts = string_pts(t, rs)
    d = ImageDraw.Draw(frame, "RGBA")
    up = UP0 + 0.6 <= t < WRAP2_0 + 0.3
    for i in range(N - 1):
        a, b = pts[i], pts[i + 1]
        dep = (a[2] + b[2]) / 2
        if (dep >= 0) != front: continue
        dim = 0.55 if (dep < 0 and up) else 1.0
        d.line((a[0], a[1], b[0], b[1]), fill=INK[:3] + (int(255 * dim),), width=9)
        d.line((a[0], a[1], b[0], b[1]), fill=WIRE + (int(255 * dim),), width=4)
    for i in range(1, N):
        x, y, dep = pts[i]
        if (dep >= 0) != front: continue
        lit = lit_of(t, i)
        if t >= CH0 + 2.2: lit *= twinkle(t, i)
        if dep < 0 and up: lit *= 0.6
        pop = CH0 + i * CHD <= t < CH0 + i * CHD + 0.25
        draw_bulb(d, frame, x, y, COLS[i % 5], lit)
        if pop:
            add_glow(frame, x, y - 22, 90, COLS[i % 5], 0.7 * (1 - seg(t, CH0 + i * CHD, CH0 + i * CHD + 0.25)))
    if front:
        hx, hy, _ = pts[0]
        sc = 1.0 + 0.15 * ease(seg(t, UP1 - 0.4, UP1)) * (t < WRAP2_0) + 0.15 * (UP1 <= t < WRAP2_0) * 0
        draw_head(frame, t, hx, hy, lit_of(t, 0), head_state(t), sc)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < HOP1[0]:                                    # all wrapped up: wiggle
        st.update(mouth="o", lookx=0.3, looky=0.7, lean=0.09 * math.sin(t * 30))
    elif t < HOP1[1]:
        spin_hop(st, t, HOP1[0], HOP1[1])
    elif t < 1.6:
        k = seg(t, HOP1[1], 1.6)
        st.update(mouth="o", squash=1 - 0.08 * math.sin(k * math.pi)); look_at(st, HX, GROUND - 90)
    elif t < 1.9:
        st.update(mouth="line"); look_at(st, HX, GROUND - 90)
    elif t < 2.5:
        walk_seg(st, t, 1.9, 2.5, RX0, RX1, rate=6, bob=8); st.update(mouth="line", lean=0.06 * st["walking"]); look_at(st, HX, GROUND - 90)
    elif t < ZIP0:
        st.update(x=RX1, mouth="line"); look_at(st, HX, GROUND - 90)
        if FLICK[0] <= t < FLICK[1] + 0.3: st["mouth"] = "o"
        if t >= LEAN0: st["lean"] = 0.2 * ease(seg(t, LEAN0, ZIP0))
    elif t < HOP2[0]:                                  # JOKE: zipped right back on - stuck again
        st.update(x=RX1)
        if t < ZIP1 + 0.2:
            k = seg(t, ZIP0, ZIP1 + 0.2)
            st.update(mouth="o", y=GROUND - math.sin(k * math.pi) * 45, flame=1.0 + 0.6 * math.sin(k * math.pi),
                      lean=0.2 * (1 - ease(k)), lookx=0.0, looky=0.7)
        else:
            st.update(mouth="o", lookx=0.2, looky=0.7)
            if WIG[0] <= t < WIG[1] or WIG[2] <= t < WIG[3]: st["lean"] = 0.1 * math.sin(t * 28)
            if WIG[1] <= t < WIG[2]: st.update(mouth="line", lookx=1.0, looky=0.0)
    elif t < HOP2[1]:
        spin_hop(st, t, HOP2[0], HOP2[1]); st["x"] = RX1
    elif t < SAD0:                                     # dizzy wobble
        k = seg(t, HOP2[1], DIZZY1)
        st.update(x=RX1, mouth="o", lean=0.15 * math.sin(t * 13) * (1 - k), lookx=0.5 * math.sin(t * 9), looky=0.3 * math.cos(t * 9))
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.5))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=0.04 * k); look_at(st, HX, GROUND - 60)
    elif t < WALK2[0]:
        k = seg(t, IDEA0, WALK2[0] - 0.05)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX2
        if t < WALK2[1]:
            walk_seg(st, t, WALK2[0], WALK2[1], RX1, RX2, rate=8, bob=8); st.update(mouth="smile"); look_at(st, HX, GROUND - 90)
        if WALK2[1] <= t < UP0:                        # THE SHARE, then the lights run down the string
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.26 * ease(seg(t, WALK2[1], SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))), lookx=1.0, looky=0.5,
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            if t >= CH0:
                i = clamp((t - CH0) / (CHD * N)) * (N - 1); px = HX + 50 + 150 * i / (N - 1)
                st.update(mouth="o" if t < CH0 + 1.2 else "grin"); look_at(st, px, GROUND - 40)
        if UP0 <= t < DROP0:
            st.update(flame=0.32, glassb=0.72, mouth="o" if t < STAR else "grin"); look_at(st, TX, TOPY + 150)
        if DROP0 <= t < FWOOM:
            st.update(flame=0.32, glassb=0.72, mouth="o")
            lx, ly = drop_xy(t); look_at(st, lx, ly)
            if t > FWOOM - 0.25: st.update(mouth="line", blink=1.0)
        if t >= FWOOM:
            k = seg(t, FWOOM, FWOOM + 0.7)
            st.update(mouth="o", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                      y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
            if t > FWOOM + 0.5: st["mouth"] = "grin"
        if t >= FRONT:
            k = ease(seg(t, FRONT, FRONT + 0.6))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.7, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if WRAP2_0 <= t < WRAP2_1 + 0.3: st.update(mouth="o", lookx=0.2, looky=0.7)
            if WIG2[0] <= t < WIG2[1]: st.update(lean=0.08 * math.sin(t * 28), mouth="grin")
            if t >= WIG2[1]: st.update(lookx=1.0, looky=0.1, mouth="smile" if t < 22.0 else "grin")
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    x = lerp(TX, RX2, k) + math.sin(k * math.pi * 2) * 50
    return x, lerp(TOPY - 100, GROUND - (372 + 110 * 0.32) * 1.25 + 20, k)

def draw_scene(frame, t, rs):
    if UP1 - 0.3 <= t < WRAP2_0:                       # the tree's warm light on the roofs
        a = ease(seg(t, UP1 - 0.3, UP1 + 0.5)) * (1 - ease(seg(t, WRAP2_0 - 0.4, WRAP2_0)))
        add_glow(frame, TX, GROUND - 380, 760, (255, 180, 120), 0.30 * a)
    if t >= CH0 and t < UP0:
        add_glow(frame, HX + 140, GROUND - 30, 420, (255, 200, 140), 0.25 * ease(seg(t, CH0, CH0 + 2.0)))
    if UP1 - 0.6 <= t < WRAP2_0 + 0.2:                 # a soft tree shape behind the lights
        a = ease(seg(t, UP1 - 0.6, UP1 + 0.4)) * (1 - ease(seg(t, WRAP2_0 - 0.2, WRAP2_0 + 0.2)))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for j, (w0, y0, y1) in enumerate(((120, TOPY + 20, TOPY + 300), (175, TOPY + 180, TOPY + 540), (225, TOPY + 400, BOTY))):
            ld.polygon([(TX, y0), (TX + w0, y1), (TX - w0, y1)], fill=(40, 110, 70, int(120 * a)))
        ld.rectangle((TX - 22, BOTY, TX + 22, GROUND), fill=(90, 60, 50, int(150 * a)))
        frame.alpha_composite(lay)
    draw_string(frame, t, rs, front=False)

def draw_front(frame, t, rs):
    draw_string(frame, t, rs, front=True)
    d = ImageDraw.Draw(frame, "RGBA")
    for (t0, x0) in ((HOP1[1], HX), (HOP2[1], HX)):    # clink dust where it lands
        if t0 - 0.1 <= t < t0 + 0.4:
            k = seg(t, t0 - 0.1, t0 + 0.4)
            for j in range(5):
                x = x0 - 40 + j * 70; y = GROUND - 8 - 30 * ease_out(k) * (0.5 + 0.5 * math.sin(j * 1.7)); r = 9 * (1 - k)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 224, 240, int(200 * (1 - k))))
    if FLICK[1] - 0.05 <= t < FLICK[1] + 0.6:          # fizz: a tiny gray puff
        k = seg(t, FLICK[1] - 0.05, FLICK[1] + 0.6)
        for j in range(3):
            x = HX + (j - 1) * 22; y = GROUND - 170 - 70 * ease_out(k) - j * 10; r = 10 + 10 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(170, 170, 190, int(150 * (1 - k))))
    if HOP2[1] <= t < DIZZY1:                          # dizzy stars
        for j in range(3):
            a = t * 5 + j * 2.09; x = RX1 + math.cos(a) * 70; y = GROUND - 500 + math.sin(a) * 18
            d.polygon(star_poly(x, y, 13, t * 3), fill=(255, 236, 160, int(230 * (1 - seg(t, DIZZY1 - 0.3, DIZZY1)))))
    if SHARE - 0.15 <= t < SHARE + 0.45:               # THE SHARE: a spark jumps to the lead bulb
        fx, fy = flame_tip(rs); ex, ey = HX, GROUND - 100
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.2, SHARE + 0.45)))
        k = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 60
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if LIT0 <= t < LIT0 + 1.2:                          # warm burst
        kk = seg(t, LIT0, LIT0 + 1.2)
        add_glow(frame, HX, GROUND - 100, 340 * ease_out(kk), (255, 200, 110), 0.5 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 190 * ease_out(kk)
            x = HX + math.cos(a) * dist; y = GROUND - 100 + math.sin(a) * dist * 0.6; rr = 7 * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 230, 170, int(255 * (1 - kk))))
    if STAR - 0.1 <= t < STAR + 1.4:                   # the star on top shines
        kk = seg(t, STAR - 0.1, STAR + 1.4); sx, sy = TX, TOPY - 90
        add_glow(frame, sx, sy, int(260 + 520 * ease_out(kk)), (255, 236, 170), 0.75 * (1 - kk))
        for j in range(12):
            a = j / 12 * 6.283 + 0.2; dist = 60 + 240 * ease_out(kk)
            x = sx + math.cos(a) * dist; y = sy + math.sin(a) * dist
            d.polygon(star_poly(x, y, 12 * (1 - kk) + 2, t * 3 + j), fill=COLS[j % 5] + (int(255 * (1 - kk)),))
    if DROP0 <= t < FWOOM + 0.02:                       # one light floats down to his flame
        x, y = drop_xy(t); g = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 225, 160), 0.75 * g + 0.15)
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(255, 250, 225, int(255 * max(0.3, g))))
    if FWOOM <= t < FWOOM + 1.6:                        # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=COLS[j % 5] + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1380, 840, 1.55), (1.4, 1440, 860, 1.5), (4.0, 1440, 820, 1.5), (7.0, 1440, 820, 1.45), (9.2, 1500, 860, 1.5),
        (12.0, 1520, 820, 1.35), (13.2, 1560, 680, 1.0), (16.6, 1560, 680, 1.0), (17.6, 1520, 800, 1.35), (20.0, 1500, 820, 1.4),
        (22.4, 1480, 840, 1.5)])
    for t0 in (HOP1[1], HOP2[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1400, 820, 1.32), (1.4, 1450, 820, 1.3), (7.0, 1450, 800, 1.3), (9.2, 1560, 800, 1.3),
                              (12.0, 1560, 780, 1.24), (13.2, 1560, 720, 1.1), (16.4, 1560, 720, 1.1), (17.6, 1520, 780, 1.28),
                              (22.4, 1500, 800, 1.32)])
    for t0 in (HOP1[1], HOP2[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.6, [57, 60, 64], 45), (1.6, 2.8, [53, 57, 60], 41), (2.8, 4.0, [55, 59, 62], 43),
        (4.0, 7.0, [57, 60, 64], 45), (7.0, 8.0, [50, 53, 57], 38), (8.0, 9.3, [53, 56, 60], 41),
        (9.3, 12.2, [55, 59, 62, 65], 43), (12.2, 14.6, [53, 57, 60, 64], 41), (14.6, 22.2, [60, 64, 67, 71], 48)])
    # hook: wiggling inside the lights (clinks) ... hop, spin, the string falls off (clink-clink)
    snd.add(snd.musicbox(64, 2.0, 2.0), 0.0, 0.05, -0.3)
    for j in range(5): snd.add(snd.tok(1700 + 200 * (j % 2), 0.03), 0.05 + j * 0.1, 0.10, 0.2 * (-1) ** j)
    snd.add(snd.boing(500, 1100, 0.3), HOP1[0], 0.08, -0.2)
    for j in range(6): snd.add(snd.tok(1900 - j * 90, 0.03), HOP1[1] - 0.2 + j * 0.05, 0.10, 0.3)
    snd.add(snd.tok(260, 0.08), HOP1[1], 0.12, 0.3)
    snd.play(THEME, 1.6, 0.40, 0.10)
    snd.steps(1.95, 2.45, math.pi / 6, 0.07, (700, 850), -0.2)
    # tries to light: flicker buzz ... fizz
    for j in range(7): snd.add(snd.tok(2400, 0.02), FLICK[0] + j * 0.07, 0.07, 0.3)
    snd.add(snd.noise(0.5, 1500, 4000, lambda x: np.exp(-x * 4)), FLICK[1] - 0.05, 0.05, 0.3)
    snd.add(snd.boing(500, 250, 0.4), FLICK[1] + 0.1, 0.05, 0.3)
    # joke: SPROING - zips right back on ... wiggle wiggle ... spin it off ... dizzy
    snd.add(snd.boing(250, 1400, 0.35), ZIP0, 0.09, 0.2)
    for j in range(5): snd.add(snd.tok(1800 + 150 * (j % 2), 0.03), ZIP0 + 0.1 + j * 0.06, 0.09, -0.1)
    for w0 in (WIG[0], WIG[2]):
        for j in range(4): snd.add(snd.tok(1600 + 300 * (j % 2), 0.03), w0 + j * 0.1, 0.08, 0.2 * (-1) ** j)
    snd.add(snd.musicbox(88, 1.0, 3.0), 4.95, 0.06, 0.3)
    snd.add(snd.boing(350, 1000, 0.3), HOP2[0], 0.07, -0.2); snd.add(snd.boing(1000, 350, 0.3), HOP2[0] + 0.3, 0.06, -0.2)
    for j in range(6): snd.add(snd.tok(1900 - j * 90, 0.03), HOP2[1] - 0.2 + j * 0.05, 0.10, 0.3)
    for j in range(3): snd.add(snd.boing(600 - j * 60, 500 - j * 60, 0.18), HOP2[1] + 0.05 + j * 0.2, 0.05, -0.3 + j * 0.2)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.1, 0.34, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    snd.steps(WALK2[0] + 0.05, WALK2[1] - 0.05, math.pi / 6, 0.07, (700, 850), 0.0)
    # THE SHARE ... the lead bulb lights ... then one light at a time down the string
    snd.share_ting(SHARE)
    snd.add(snd.boing(300, 1000, 0.45), LIT0 + 0.1, 0.07, 0.3)
    for i in range(1, N, 3):
        snd.add(snd.musicbox(PENTA[min(10, i // 4)], 1.2, 3.0), CH0 + i * CHD, 0.07, -0.4 + i / N * 0.8)
    # PEAK: it flies up and becomes a tree ... the star on top
    for j in range(14): snd.add(snd.noise(0.08, 2000, 3000, lambda x: np.sin(x * math.pi)), UP0 + j * 0.16, 0.03, 0.2)
    snd.play(THEME_B, UP0 + 0.2, 0.25, 0.08, pan=0.2)
    snd.add(snd.noise(1.6, 800, 6000, lambda x: np.exp(-x * 2.5)), STAR, 0.08, 0.0)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), STAR + i * 0.07, 0.08, -0.4 + i * 0.16)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # loop: the bright string slides down and hugs him again (like frame 0)
    for j in range(8): snd.add(snd.tok(1700 + 200 * (j % 2), 0.03), WRAP2_0 + j * 0.09, 0.08, 0.2 * (-1) ** j)
    for j in range(4): snd.add(snd.tok(1600 + 300 * (j % 2), 0.03), WIG2[0] + j * 0.1, 0.08, 0.2 * (-1) ** j)
    snd.add(snd.musicbox(88, 1.4, 2.5), 21.7, 0.07, 0.3)
    snd.ambience()
    snd.title_music()
