"""Episode 50 "The Scarf in the Wind"
Beat: frame 0 -> a cold little striped scarf (pompom end with a face) is STUCK on a roof pole, flapping in the icy wind
      right above Ranta; it slips off, flutters down and lands in a heap at his feet; he hops back.
      -> Ranta comes close and stares -> the scarf tries to fly back up on the wind ... a weak flap, it flops. sad.
      -> JOKE: it tries to wrap itself up to get warm ... spins round and round and ties ITSELF in a tight knot, only its
         squished face peeking out. Ranta tilts, leans in and nudges - it unspools in a whirl (boing) and flops flat.
      -> still cold -> sad (blue flame) -> idea
      -> THE SHARE: flame to the pompom, a spark jumps (ting-ting) -> warm color runs down the stripes, the fringe fluffs up
      -> PEAK (new): the scarf flies up into the sky in big waves and leaves a wide glowing ribbon of its colors behind -
         a scarf of light across the whole night sky over the city
      -> one little curl of light floats down from the sky ribbon into Ranta's flame -> 1.35 -> face front, grin, hops
      -> loop: a gust - WHOOSH - lifts the scarf back up onto the pole like frame 0, but now warm and waving; Ranta hops in
         surprise again like frame 0, then grins
Changes vs ep47-49: first image (stuck on a pole, flapping high in the wind; not sliding in, hiding under a lid, falling
from the sky), partner type (winter clothing; ep47 toy, ep48 food, ep49 gift box), title form ("The X in the Y"),
peak (a ribbon of light across the sky; not a snowfall, a heart, windows lighting up).
Refs: USE NEXT 1 (one tiny joke: ties itself in a knot), 2 (loop: blown back onto the pole like frame 0),
3 (frame 0 reads in one second: a cold scarf stuck in the wind).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 50
EP_TITLE = "The Scarf in the Wind"
SYNOPSIS = "A little scarf is stuck in the cold wind. It tries to wrap itself up and ties itself in a knot! Ranta shares a spark, and the scarf paints a ribbon of light across the sky."
STORY = 21.8
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (3.9, 7.3, "Oops, a knot!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 13.6
EGG_POS = (1095, GROUND - 2)

def stars(): return base_stars(seed=505)

RX0, RXB, RX1, RX2 = 1280, 1235, 1320, 1350
HX = 1515                            # pompom (head) on the ground
PX, PY = 1720, GROUND - 640          # the roof pole
N = 20                               # scarf points (head first)
SEGL = 17
SW = 46                              # scarf width
POMR = 60
F = POMR / 40

HANG1 = 0.9                          # slips off
FALL1 = 1.5                          # lands
DODGE = (1.5, 2.0)
WALK1 = (2.15, 2.7)
TRY = (2.9, 3.8)
WRAP0, WRAP1 = 4.1, 5.0              # spins into its own knot
TIGHT = 5.0
NUDGE = 5.95
UNW0, UNW1 = 6.4, 7.0
SAD0, IDEA0 = 7.3, 8.0
WALK2 = (8.5, 8.75)
SHARE = 8.95
LIT0 = 9.25
FLY0, LAND2 = 10.1, 15.3
AUR0, AUR1 = 11.0, 14.3
DROP0, FWOOM = 14.9, 16.2
FRONT = 16.8
JOY = (17.3, 18.1)
GUST = 19.0
BLOW1 = 19.7
HOP3 = (19.35, 19.95)

COLD = [(150, 160, 194), (200, 204, 222), (128, 138, 176)]
WARM = [(228, 72, 84), (252, 238, 214), (250, 196, 80)]
POM_C, POM_W = (176, 184, 212), (236, 86, 96)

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

def blend(a, b, k):
    return [(lerp(p[0], q[0], k), lerp(p[1], q[1], k)) for p, q in zip(a, b)]

# ---------------------------------------------------------------- scarf shapes (world points, head first)
def shape_hang(t, amp=1.0):
    pts = []
    for d in range(N - 1):                                 # from the knot on the pole down to the head
        pts.append((PX - d * 3.0 + math.sin(t * 10 - d * 0.45) * d * 1.1 * amp, PY + 16 + d * SEGL))
    pts.reverse()
    hx, hy = pts[0]
    return [(hx - 4, hy + POMR - 6)] + pts

def shape_heap(t, hx=HX, shiver=0.0, lift=0.0):
    sv = shiver * 2.0 * math.sin(t * 60)
    pts = [(hx + sv, GROUND - POMR - lift)]
    for j in range(1, N):
        pts.append((hx + 40 + j * SEGL * 0.82 + sv * 0.5, GROUND - 22 - 10 * abs(math.sin(j * 0.55)) - lift * max(0, 1 - j / 7)))
    return pts

def shape_wrap(t, tight):
    cx, cy = HX, GROUND - POMR - 6
    pts = [(cx, cy)]
    r = 92 - 18 * tight
    for j in range(1, N):
        u = j / (N - 1)
        if u < 0.8:
            a = -math.pi / 2 + (u / 0.8) * 2 * math.pi * 1.6
            rr = r + 6 * math.sin(u * 9)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.85))
        else:                                              # the end sticks out of the knot
            kk = (u - 0.8) / 0.2
            pts.append((cx + r * 0.9 + kk * 90, cy + 40 + kk * 18 + math.sin(t * 14) * 6 * kk))
    return pts

FLYK = [(FLY0, HX, GROUND - POMR), (10.8, 1580, 900), (11.6, 1760, 620), (12.4, 1470, 420), (13.2, 1160, 330),
        (14.0, 1480, 210), (14.6, 1760, 430), (LAND2 - 0.3, 1600, 900), (LAND2, HX, GROUND - POMR)]
def fly_head(t):
    K = FLYK
    if t <= K[0][0]: return K[0][1], K[0][2]
    if t >= K[-1][0]: return K[-1][1], K[-1][2]
    for i in range(len(K) - 1):
        if K[i][0] <= t <= K[i + 1][0]: break
    u = (t - K[i][0]) / (K[i + 1][0] - K[i][0])
    p0 = K[max(0, i - 1)]; p1 = K[i]; p2 = K[i + 1]; p3 = K[min(len(K) - 1, i + 2)]
    def cr(a, b, c, d): return 0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)
    return cr(p0[1], p1[1], p2[1], p3[1]), cr(p0[2], p1[2], p2[2], p3[2])

def shape_fly(t):
    pts = []
    for j in range(N):
        tt = max(FLY0, t - j * 0.03)
        x, y = fly_head(tt)
        if t - j * 0.03 < FLY0:                            # not yet unrolled: still lying on the roof
            x, y = shape_heap(t)[j]
        pts.append((x, y))
    return pts

def blow_head(t):
    return keyframes(t, [(GUST, HX, GROUND - POMR), (19.35, 1560, 980), (BLOW1, PX - 60, PY + 16 + (N - 2) * SEGL + POMR - 6)])

def scarf_state(t):
    """returns pts, lit progress, face dict, pom squash"""
    f = dict(eyes="open", mouth="sad", lx=0.0, ly=-0.6, cheek=0.0, shiver=1.0)
    lit = 0.0; sq = 1.0
    if t < HANG1:
        pts = shape_hang(t); f.update(lx=-0.5, ly=0.2)
    elif t < FALL1:
        k = seg(t, HANG1, FALL1)
        hang = shape_hang(HANG1)
        hx = lerp(hang[0][0], HX, ease(k)) + math.sin(k * math.pi * 2) * 70
        hy = lerp(hang[0][1], GROUND - POMR, k * k)
        flut = [(hx, hy)] + [(hx + 20 + math.sin(t * 13 - j * 0.6) * j * 1.6 + j * 4, hy - 20 - j * 10 * (1 - k)) for j in range(1, N)]
        pts = blend(hang, flut, ease(seg(t, HANG1, HANG1 + 0.2)))
        pts = blend(pts, shape_heap(t), ease(seg(t, FALL1 - 0.25, FALL1)))
        f.update(eyes="closed", mouth="o")
    elif t < WRAP0:
        pts = shape_heap(t, shiver=1.0)
        if t < FALL1 + 0.3: sq = 1 - 0.2 * math.sin(seg(t, FALL1, FALL1 + 0.3) * math.pi)
        f.update(eyes="closed" if t < 1.9 else "open", mouth="o" if t < 2.4 else "sad", lx=-0.7, ly=-0.2)
        if TRY[0] <= t < TRY[1]:                          # tries to fly back up ... weak flap ... flop
            k = seg(t, TRY[0], TRY[1])
            lift = math.sin(clamp(k / 0.7) * math.pi) * 150 * (k < 0.7)
            pts = shape_heap(t, shiver=0.5, lift=lift)
            for j in range(1, 8): pts[j] = (pts[j][0], pts[j][1] + math.sin(t * 22 - j) * 6 * (k < 0.7))
            f.update(lx=0.4, ly=-1.0, mouth="o" if k < 0.7 else "sad")
        if t >= TRY[1]: f.update(lx=0.0, ly=1.0, mouth="sad")
    elif t < UNW0:                                         # JOKE: wraps itself up ... a tight knot
        k = ease(seg(t, WRAP0, WRAP1))
        tight = ease(seg(t, TIGHT, TIGHT + 0.25))
        pts = blend(shape_heap(t), shape_wrap(t, tight), k)
        f.update(eyes="closed" if t < WRAP1 else "open", mouth="line" if t < WRAP1 else "o", lx=0.0, ly=0.0, cheek=1.0, shiver=0.0)
        if t >= TIGHT: sq = 1 - 0.18 * tight + 0.03 * math.sin(t * 30) * (t < NUDGE + 0.4)
        if t >= NUDGE + 0.1: f.update(lx=-1.0, ly=-0.3)
    elif t < SHARE:                                        # nudged: unspools in a whirl, flops flat
        k = ease(seg(t, UNW0, UNW1))
        wr = shape_wrap(t, 1.0); hp = shape_heap(t)
        pts = [(lerp(a[0], b[0], k) + math.sin(k * math.pi) * 40 * math.sin(j * 0.9 + t * 25), lerp(a[1], b[1], k) - math.sin(k * math.pi) * 60 * (j / N))
               for j, (a, b) in enumerate(zip(wr, hp))]
        if t >= UNW1: pts = shape_heap(t, shiver=1.0)
        f.update(eyes="closed" if t < UNW1 + 0.3 else "open", mouth="o" if t < SAD0 else "sad", lx=-0.6 if t < SAD0 else 0.0,
                 ly=-0.3 if t < SAD0 else 1.0)
        if t < UNW1 + 0.3: sq = 1 - 0.15 * math.sin(seg(t, UNW1, UNW1 + 0.3) * math.pi)
    else:
        f.update(shiver=0.0, mouth="o", lx=-1.0, ly=-0.6)
        lit = seg(t, LIT0, LIT0 + 0.9)
        if t >= LIT0: f.update(eyes="happy", mouth="smile")
        if t < FLY0:
            k = seg(t, LIT0 + 0.3, FLY0)
            pts = shape_heap(t, lift=math.sin(k * math.pi * 2) ** 2 * 30)
            for j in range(1, N): pts[j] = (pts[j][0], pts[j][1] - math.sin(t * 9 - j * 0.6) * 10 * ease(k))
        elif t < LAND2:
            pts = shape_fly(t); f.update(eyes="open" if t < 11.6 else "happy", mouth="smile", lx=0.0, ly=-0.6)
            pts = blend(pts, shape_heap(t), ease(seg(t, LAND2 - 0.25, LAND2)))
        elif t < GUST:
            pts = shape_heap(t)
            for j in range(1, N): pts[j] = (pts[j][0], pts[j][1] - math.sin(t * 5 - j * 0.5) * 6)
            f.update(eyes="happy", mouth="smile", lx=-1.0, ly=-0.5)
            if DROP0 <= t < FWOOM: f.update(eyes="open", lx=-0.8, ly=-0.8)
            if t >= FRONT: f.update(lx=0.0, ly=0.0)
            for h0 in JOY:
                if h0 <= t < h0 + 0.55:
                    kk = seg(t, h0, h0 + 0.55)
                    pts = shape_heap(t, lift=math.sin(kk * math.pi) * 60)
        else:                                              # loop: a gust blows it back onto the pole (warm now)
            hx, hy = blow_head(t)
            k = seg(t, GUST, BLOW1)
            fl = [(hx, hy)] + [(hx + j * (PX - hx) / (N - 1) + math.sin(t * 14 - j * 0.7) * 10, hy - j * (hy - PY - 16) / (N - 1) + math.sin(k * math.pi) * 60 * math.sin(j / N * math.pi)) for j in range(1, N)]
            pts = blend(shape_heap(t), fl, ease(seg(t, GUST, GUST + 0.25)))
            pts = blend(pts, shape_hang(t, 0.7), ease(seg(t, BLOW1 - 0.15, BLOW1 + 0.1)))
            f.update(eyes="open" if t < BLOW1 + 0.3 else "happy", mouth="o" if t < BLOW1 + 0.3 else "smile", lx=0.0, ly=-0.5)
    return pts, lit, f, sq

def draw_scarf(frame, t, pts, lit, f, sq=1.0):
    d = ImageDraw.Draw(frame, "RGBA")
    def col(j):
        lj = clamp((lit * (N + 5) - j) / 5)
        s = (j // 3) % 3
        return mix(COLD[s], WARM[s], lj), lj
    # tail fringe
    tx, ty = pts[-1]; px_, py_ = pts[-2]
    dx, dy = tx - px_, ty - py_; L = math.hypot(dx, dy) or 1; dx, dy = dx / L, dy / L
    nx, ny = -dy, dx
    c, lj = col(N - 1)
    fl = 16 + 6 * lj
    for i in range(-2, 3):
        x0, y0 = tx + nx * i * 6, ty + ny * i * 6
        d.line((x0, y0, x0 + dx * fl + math.sin(t * 8 + i) * 3, y0 + dy * fl), fill=INK, width=7)
        d.line((x0, y0, x0 + dx * (fl - 2) + math.sin(t * 8 + i) * 3, y0 + dy * (fl - 2)), fill=c + (255,), width=3)
    # outline, then colored stripes
    d.line([(int(x), int(y)) for x, y in pts], fill=INK, width=SW + 10, joint="curve")
    for j in range(N - 1):
        c, lj = col(j)
        (x0, y0), (x1, y1) = pts[j], pts[j + 1]
        d.line((x0, y0, x1, y1), fill=c + (255,), width=SW)
        r = SW / 2 - 1
        d.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=col(j + 1)[0] + (255,))
        if j % 3 == 1:                                     # knit stitches
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            d.arc((mx - 6, my - 4, mx + 6, my + 6), 200, 340, fill=mix(c, INK[:3], 0.3) + (160,), width=2)
        if lj < 0.6 and j % 4 == 2:                        # frost
            fa = int(200 * (1 - lj / 0.6))
            d.ellipse((x0 - 5, y0 - 5, x0 + 5, y0 + 5), fill=(232, 244, 255, fa))
    # pompom head with the face
    hx, hy = pts[0]
    pl = clamp(lit * 3)
    pc = mix(POM_C, POM_W, pl)
    rx, ry = POMR * (1 + (1 - sq) * 0.6), POMR * sq
    sv = 2.0 * f["shiver"] * math.sin(t * 60)
    hx += sv
    if lit > 0.02: add_glow(frame, hx, hy, int(200 + 60 * lit), (255, 190, 140), 0.45 * lit)
    d = ImageDraw.Draw(frame, "RGBA")
    for a in range(0, 360, 30):                            # fluffy edge
        ex, ey = hx + math.cos(math.radians(a)) * rx, hy + math.sin(math.radians(a)) * ry
        d.ellipse((ex - 16, ey - 16, ex + 16, ey + 16), fill=INK)
    d.ellipse((hx - rx - 4, hy - ry - 4, hx + rx + 4, hy + ry + 4), fill=INK)
    for a in range(0, 360, 30):
        ex, ey = hx + math.cos(math.radians(a)) * rx, hy + math.sin(math.radians(a)) * ry
        d.ellipse((ex - 12, ey - 12, ex + 12, ey + 12), fill=pc + (255,))
    d.ellipse((hx - rx, hy - ry, hx + rx, hy + ry), fill=pc + (255,))
    lx, ly = f["lx"] * 5 * F, f["ly"] * 4 * F
    bl = blink_at(t, [3.3, 8.2, 12.9, 18.4])
    ey = hy - 6 * F * sq
    for side in (-1, 1):
        ex = hx + side * 15 * F + lx
        if f["eyes"] == "open" and bl < 0.5:
            d.ellipse((ex - 6 * F, ey + ly - 8 * F * sq, ex + 6 * F, ey + ly + 8 * F * sq), fill=(40, 22, 30, 255))
            d.ellipse((ex - 4 * F, ey + ly - 6 * F * sq, ex, ey + ly - 2 * F * sq), fill=(255, 255, 255, 255))
        elif f["eyes"] == "happy":
            d.arc((ex - 8 * F, ey - 5 * F, ex + 8 * F, ey + 9 * F), 200, 340, fill=INK, width=5)
        else:
            d.arc((ex - 8 * F, ey - 8 * F, ex + 8 * F, ey + 3 * F), 20, 160, fill=INK, width=5)
        cr = (7 + 3 * f["cheek"]) * F
        ccx, ccy = hx + side * 26 * F + lx * 0.5, hy + 8 * F
        d.ellipse((ccx - cr, ccy - cr * 0.6, ccx + cr, ccy + cr * 0.6), fill=mix((190, 140, 170), (255, 160, 160), pl) + (210,))
    mx, my = hx + lx * 0.8, hy + 12 * F + ly * 0.5
    m = f["mouth"]
    if m == "smile": d.arc((mx - 9 * F, my - 8 * F, mx + 9 * F, my + 6 * F), 20, 160, fill=INK, width=4)
    elif m == "o": d.ellipse((mx - 5 * F, my - 4 * F, mx + 5 * F, my + 7 * F), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "line": d.line((mx - 7 * F, my + 2 * F, mx + 7 * F, my + 2 * F), fill=INK, width=4)
    else: d.arc((mx - 8 * F, my, mx + 8 * F, my + 11 * F), 205, 335, fill=INK, width=4)
    if lit < 0.4:
        fa = int(210 * (1 - lit / 0.4))
        for fx, fy in ((-33, -36), (30, -42), (45, 15)):
            d.ellipse((hx + fx - 5, hy + fy - 5, hx + fx + 5, hy + fy + 5), fill=(232, 244, 255, fa))

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    pts, _, _, _ = scarf_state(t)
    hx, hy = pts[0]
    if t < FALL1:                                         # looks up at the scarf in the wind
        st.update(mouth="o" if t < 0.6 or t > HANG1 else "line"); look_at(st, hx, hy - 80)
        st["lean"] = -0.03
    elif t < DODGE[1]:                                    # it lands at his feet - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.3)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, hx, hy)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st.update(mouth="line", lean=0.06 * st["walking"]); look_at(st, hx, hy)
    elif t < WRAP0:
        st.update(x=RX1, mouth="line", lean=0.08 * ease(seg(t, WALK1[1], TRY[0]))); look_at(st, hx, hy)
        if TRY[0] <= t < TRY[1]: st["mouth"] = "o"
    elif t < NUDGE:                                       # JOKE: it ties itself up ... head tilt
        st.update(x=RX1, mouth="o"); look_at(st, hx, hy)
        if t >= TIGHT: st.update(lookx=0.5 + 0.3 * math.sin(t * 8), looky=0.4, lean=-0.04 * math.sin(seg(t, TIGHT, NUDGE) * math.pi))
        if TIGHT <= t < TIGHT + 0.4:
            k = seg(t, TIGHT, TIGHT + 0.4); st.update(y=GROUND - math.sin(k * math.pi) * 35, flame=1.0 + 0.4 * math.sin(k * math.pi))
    elif t < UNW1 + 0.2:                                  # leans in and nudges the knot
        st.update(x=RX1, mouth="line", lean=0.26 * math.sin(clamp((t - NUDGE) / 0.65) * math.pi)); look_at(st, HX, GROUND - 60)
        if t > UNW0: st["mouth"] = "o"
    elif t < SAD0:
        st.update(x=RX1, mouth="smile"); look_at(st, HX, GROUND - 60)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.5))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=0.04 * k); look_at(st, HX, GROUND - 60)
    elif t < WALK2[0]:
        k = seg(t, IDEA0, WALK2[0] - 0.05)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX2
        if t < WALK2[1]: walk_seg(st, t, WALK2[0], WALK2[1], RX1, RX2, rate=8, bob=6); st["mouth"] = "smile"
        elif t < FLY0:                                    # THE SHARE
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.30 * ease(seg(t, WALK2[0], SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))), lookx=0.9, looky=0.3,
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            if t >= LIT0: st.update(mouth="o" if t < LIT0 + 0.6 else "grin")
        elif t < DROP0:
            st.update(flame=0.32, glassb=0.72, mouth="o" if t < 12.4 else "grin"); look_at(st, hx, hy)
        elif t < FWOOM:
            st.update(flame=0.32, glassb=0.72, mouth="o")
            lx, ly = drop_xy(t); look_at(st, lx, ly)
            if t > FWOOM - 0.25: st.update(mouth="line", blink=1.0)
        else:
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
            if GUST <= t < HOP3[0]: st.update(mouth="o", lookx=0.6, looky=-0.2)
            if HOP3[0] <= t < HOP3[1]:
                k = seg(t, HOP3[0], HOP3[1])
                st.update(mouth="o", y=GROUND - math.sin(k * math.pi) * 85, flame=1.35 + 0.4 * math.sin(k * math.pi), lookx=0.8, looky=-0.8)
            if t >= HOP3[1]: st.update(mouth="grin", lookx=0.7, looky=-0.9)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
CURL0 = (1500, 420)
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX2, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(CURL0[0], ex, k) + math.sin(k * math.pi * 2) * 60, lerp(CURL0[1], ey, k)

SNOW = [(random.Random(800 + i).uniform(900, 2000), random.Random(900 + i).uniform(0, 1100), random.Random(1000 + i).uniform(0.7, 1.3)) for i in range(70)]
SPARK = [(random.Random(500 + i).uniform(0, 6.28), random.Random(600 + i).uniform(0.6, 1.4)) for i in range(30)]

def aurora_pts(t, a0, a1, step=0.025):
    out = []; tau = a0
    while tau <= a1:
        x, y = fly_head(tau)
        out.append((x + math.sin(t * 1.2 + tau * 3) * 8, y + 46 + math.sin(t * 1.7 + tau * 4) * 10))
        tau += step
    return out

def draw_aurora(frame, t):
    if t < AUR0: return
    a1 = min(t, AUR1)
    if a1 - AUR0 < 0.05: return
    pts = aurora_pts(t, AUR0, a1)
    fade = 1.0 - 0.35 * seg(t, GUST, STORY)
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, (c, off, w, a) in enumerate(((WARM[0], -34, 30, 120), (WARM[1], 0, 30, 110), (WARM[2], 34, 30, 120), ((150, 230, 200), 62, 22, 70))):
        d.line([(int(x), int(y + off)) for x, y in pts], fill=c + (int(a * fade),), width=w, joint="curve")
    from PIL import ImageFilter
    soft = lay.filter(ImageFilter.GaussianBlur(10))
    frame.alpha_composite(soft)
    for i in range(0, len(pts), 6):                       # glow along the ribbon
        add_glow(frame, pts[i][0], pts[i][1], 130, (255, 200, 150), 0.12 * fade)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    if t < 8.95:                                          # icy wind: snow streaks blowing sideways
        w = 1.0 - 0.6 * seg(t, 2.5, 4.0)
        for (x0, y0, sp) in SNOW:
            x = (x0 - t * 700 * sp) % 1200 + 900; y = (y0 + t * 90 * sp) % 1100
            d.line((x, y, x + 26 * sp, y - 4), fill=(230, 240, 255, int(150 * w)), width=3)
    if t >= GUST - 0.1 and t < GUST + 1.2:
        k = seg(t, GUST - 0.1, GUST + 1.2)
        for (x0, y0, sp) in SNOW[:40]:
            x = (x0 - t * 900 * sp) % 1200 + 900; y = (y0 + t * 60 * sp) % 1100
            d.line((x, y, x + 34 * sp, y - 6), fill=(255, 240, 220, int(160 * math.sin(k * math.pi))), width=3)
    draw_aurora(frame, t)
    if t >= AUR1 - 0.5:                                    # the whole city glows warm under the ribbon
        a = ease(seg(t, AUR1 - 0.5, AUR1 + 1.5))
        add_glow(frame, 1480, GROUND - 300, 1000, (255, 190, 140), 0.18 * a)
    d = ImageDraw.Draw(frame, "RGBA")
    # the roof pole (an old antenna)
    d.rectangle((PX - 9, PY - 6, PX + 9, GROUND + 4), fill=INK)
    d.rectangle((PX - 5, PY - 2, PX + 5, GROUND), fill=(120, 116, 150, 255))
    for yy, hw in ((PY + 30, 70), (PY + 80, 50)):
        d.rectangle((PX - hw - 4, yy - 6, PX + hw + 4, yy + 6), fill=INK)
        d.rectangle((PX - hw, yy - 3, PX + hw, yy + 3), fill=(120, 116, 150, 255))
    d.ellipse((PX - 12, PY - 18, PX + 12, PY + 6), fill=INK); d.ellipse((PX - 8, PY - 14, PX + 8, PY + 2), fill=(150, 146, 180, 255))
    pts, lit, f, sq = scarf_state(t)
    if pts[0][1] > GROUND - 300:
        sh = 1 - (GROUND - pts[0][1]) / 300
        d.ellipse((pts[0][0] - 70 * sh, GROUND - 8, pts[0][0] + 330 * sh, GROUND + 12), fill=(10, 8, 20, int(70 * sh)))
    draw_scarf(frame, t, pts, lit, f, sq)

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    pts, lit, f, sq = scarf_state(t)
    if HANG1 - 0.02 <= t < HANG1 + 0.3:                    # pop! it slips off the pole
        k = seg(t, HANG1 - 0.02, HANG1 + 0.3)
        for j in range(6):
            a = j / 6 * 6.283; r = 30 + 40 * k
            d.line((PX + math.cos(a) * r * 0.6, PY + 16 + math.sin(a) * r * 0.6, PX + math.cos(a) * r, PY + 16 + math.sin(a) * r), fill=(240, 240, 255, int(220 * (1 - k))), width=4)
    for t0, x0 in ((FALL1, HX), (UNW1, HX)):              # fwump puffs
        if t0 - 0.03 <= t < t0 + 0.4:
            k = seg(t, t0 - 0.03, t0 + 0.4)
            for j in range(6):
                a = -math.pi * (0.1 + 0.8 * j / 5); dist = 90 + 60 * ease_out(k)
                x = x0 + 100 + math.cos(a) * dist * 1.6; y = GROUND - 16 + math.sin(a) * 40 * ease_out(k); r = 8 * (1 - k)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 236, 220, int(220 * (1 - k))))
    if WRAP0 <= t < WRAP1:                                 # whirl lines while it wraps itself
        k = seg(t, WRAP0, WRAP1)
        for s in (-1, 1):
            for j in range(2):
                yy = GROUND - 60 - j * 50; x = HX + s * (110 + 10 * math.sin(t * 30 + j))
                d.arc((x - 26, yy - 14, x + 26, yy + 14), 200 if s < 0 else -20, 340 if s < 0 else 120, fill=(230, 236, 255, int(200 * (1 - k * 0.5))), width=4)
    if TIGHT <= t < NUDGE + 0.4:                           # squeeze! little stress marks
        k = seg(t, TIGHT, TIGHT + 0.3)
        for j in range(3):
            a = -math.pi / 2 + (j - 1) * 0.6
            x0, y0 = HX + math.cos(a) * 80, GROUND - 50 + math.sin(a) * 80
            d.line((x0, y0, x0 + math.cos(a) * 22 * k, y0 + math.sin(a) * 22 * k), fill=(255, 250, 240, 230), width=5)
    if SHARE - 0.15 <= t < SHARE + 0.45:                   # THE SHARE: a spark jumps to the pompom
        fx, fy = flame_tip(rs); ex, ey = pts[0][0], pts[0][1] - POMR
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.2, SHARE + 0.45)))
        k = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 50
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if LIT0 <= t < LIT0 + 1.2:                             # warm burst
        kk = seg(t, LIT0, LIT0 + 1.2); cx, cy = HX + 120, GROUND - 60
        add_glow(frame, cx, cy, 380 * ease_out(kk), (255, 200, 110), 0.5 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 220 * ease_out(kk)
            x = cx + math.cos(a) * dist; y = cy + math.sin(a) * dist * 0.6; rr = 7 * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 230, 170, int(255 * (1 - kk))))
    if FLY0 <= t < LAND2:                                  # sparkles off the flying scarf
        for q in range(6):
            tt = t - q * 0.08
            if tt < FLY0: break
            x, y = fly_head(tt)
            d.polygon(star_poly(x + 30 * math.sin(q * 2.1), y + 40 + 10 * q, 9 - q, t * 3 + q), fill=WARM[q % 3] + (int(230 - 30 * q),))
    if t >= AUR1:                                          # twinkles over the warm city
        a = ease(seg(t, AUR1, AUR1 + 1.0)) * (1 - 0.5 * seg(t, FRONT + 2.0, FRONT + 3.0))
        for i, (ph, sp) in enumerate(SPARK):
            x = 1120 + (ph / 6.28) * 760; y = GROUND - 420 - 300 * ((i * 37 % 100) / 100) + 20 * math.sin(t * sp + i)
            tw = 0.5 + 0.5 * math.sin(t * 4 * sp + i)
            d.ellipse((x - 3 - 2 * tw, y - 3 - 2 * tw, x + 3 + 2 * tw, y + 3 + 2 * tw), fill=WARM[i % 3] + (int(200 * a * tw),))
    if DROP0 <= t < FWOOM + 0.02:                          # one little curl of light floats down into his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 150), 0.75 * gg + 0.15)
        d.arc((x - 16, y - 16, x + 16, y + 16), int(t * 300) % 360, int(t * 300) % 360 + 270, fill=(255, 236, 190, int(255 * max(0.3, gg))), width=7)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 250, 230, 255))
    if FWOOM <= t < FWOOM + 1.6:                           # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=WARM[j % 3] + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1480, 760, 1.35), (1.6, 1440, 860, 1.5), (7.0, 1430, 860, 1.5), (9.0, 1450, 860, 1.5),
        (10.6, 1450, 800, 1.3), (11.6, 1460, 640, 1.0), (14.6, 1460, 680, 1.0), (16.4, 1430, 820, 1.35), (19.0, 1450, 800, 1.35),
        (21.8, 1470, 760, 1.35)])
    for t0 in (FALL1, TIGHT, UNW1):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1480, 780, 1.3), (1.6, 1470, 840, 1.32), (7.0, 1460, 840, 1.32), (9.0, 1470, 830, 1.3),
                              (10.6, 1470, 800, 1.24), (11.6, 1470, 700, 1.0), (14.6, 1470, 720, 1.0), (16.4, 1460, 800, 1.28),
                              (19.0, 1470, 790, 1.28), (21.8, 1480, 780, 1.3)])
    for t0 in (FALL1, TIGHT, UNW1):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def wind(snd, t0, dur, gain):
    snd.add(snd.noise(dur, 400, 1400, lambda x: np.sin(np.clip(x / dur, 0, 1) * math.pi) * (0.6 + 0.4 * np.sin(x * 7))), t0, gain, 0.3)

def score(snd):
    snd.chords([
        (0.0, 1.5, [57, 60, 64], 45), (1.5, 2.9, [53, 57, 60], 41), (2.9, 4.1, [55, 59, 62], 43),
        (4.1, 7.3, [57, 60, 64], 45), (7.3, 8.0, [50, 53, 57], 38), (8.0, 8.95, [53, 56, 60], 41),
        (8.95, 11.0, [55, 59, 62, 65], 43), (11.0, 14.3, [53, 57, 60, 64], 41), (14.3, 21.6, [60, 64, 67, 71], 48)])
    # hook: icy wind, flapping ... pop, it flutters down, fwump
    wind(snd, 0.0, 1.8, 0.10)
    for i in range(6): snd.add(snd.tok(1100 + 120 * (i % 2), 0.03), 0.08 + i * 0.13, 0.05, 0.4)   # flap flap
    snd.add(snd.tok(1400, 0.05), HANG1, 0.10, 0.4); snd.add(snd.boing(900, 1500, 0.15), HANG1, 0.05, 0.4)
    snd.add(snd.boing(1300, 500, 0.6), HANG1 + 0.02, 0.05, 0.3)
    snd.add(snd.noise(0.25, 300, 900, lambda x: np.exp(-x * 14)), FALL1, 0.10, 0.2); snd.add(snd.thump(), FALL1, 0.04, 0.2)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 1.6, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    # tries to fly back up ... flop
    for i in range(4): snd.add(snd.tok(900, 0.03), TRY[0] + 0.1 + i * 0.12, 0.04, 0.3)
    snd.add(snd.boing(500, 250, 0.4), TRY[0] + 0.7 * (TRY[1] - TRY[0]), 0.05, 0.3)
    # joke: spin spin spin ... squeak, knot! ... nudge, whirl, flop
    tt = WRAP0; per = 0.11
    while tt < WRAP1:
        snd.add(snd.noise(0.09, 1500, 3000, lambda x: np.sin(x / 0.09 * math.pi)), tt, 0.04, 0.3); tt += per; per *= 0.93
    snd.add(snd.boing(900, 1800, 0.18), TIGHT, 0.07, 0.3); snd.add(snd.boing(1000, 1900, 0.12), TIGHT + 0.2, 0.05, 0.3)
    snd.add(snd.tok(800, 0.05), NUDGE + 0.3, 0.07, 0.2)
    snd.add(snd.noise(0.6, 800, 4000, lambda x: np.sin(x / 0.6 * math.pi) * 0.7), UNW0, 0.05, 0.3)
    snd.add(snd.boing(300, 1000, 0.45), UNW0 + 0.1, 0.07, 0.3)
    snd.add(snd.noise(0.25, 300, 900, lambda x: np.exp(-x * 14)), UNW1, 0.09, 0.3)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... warm color runs down the stripes
    snd.share_ting(SHARE)
    for i, m in enumerate([72, 74, 76, 79, 81, 84, 86, 88]): snd.add(snd.musicbox(m, 1.2, 2.8), LIT0 + 0.1 + i * 0.1, 0.06, -0.3 + i * 0.08)
    # PEAK: it flies up and paints a ribbon of light across the sky
    snd.add(snd.noise(1.0, 600, 3000, lambda x: np.sin(x * math.pi) * 0.6), FLY0, 0.05, 0.2)
    snd.play(THEME_B, AUR0, 0.25, 0.08, pan=0.2)
    for i in range(14): snd.add(snd.musicbox(PENTA[i % len(PENTA)] + 12, 1.2, 3.5), AUR0 + i * 0.23, 0.03, -0.6 + (i % 7) * 0.2)
    snd.add(snd.noise(1.6, 800, 6000, lambda x: np.exp(-x * 2.5)), AUR1, 0.06, 0.0)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), AUR1 + i * 0.07, 0.08, -0.4 + i * 0.16)
    snd.add(snd.noise(0.25, 300, 900, lambda x: np.exp(-x * 14)), LAND2, 0.06, 0.2)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # loop: WHOOSH, a gust blows it back up onto the pole; he hops
    wind(snd, GUST - 0.1, 1.2, 0.10)
    snd.add(snd.boing(500, 1100, 0.3), HOP3[0] + 0.03, 0.08, -0.2)
    snd.add(snd.tok(1300, 0.05), BLOW1, 0.08, 0.4)
    for i in range(5): snd.add(snd.tok(1100 + 120 * (i % 2), 0.03), BLOW1 + 0.15 + i * 0.13, 0.04, 0.4)
    snd.add(snd.musicbox(88, 1.4, 2.5), 20.5, 0.07, 0.3); snd.add(snd.musicbox(91, 1.4, 2.5), 20.65, 0.06, -0.3)
    snd.ambience()
    snd.title_music()
