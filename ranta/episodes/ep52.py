"""Episode 52 "Ring, Little Bell!"
Beat: frame 0 -> a little Christmas bell, gray and frosty with an icicle on its clapper, is LYING ON ITS SIDE right by
      Ranta, rocking; it rolls itself upright - and lands with a dull CLUNK (no ding). Ranta hops back.
      -> Ranta comes close and stares. The bell swings itself: clunk ... clunk. Ranta tilts his head.
      -> JOKE: Ranta shows it a little hop ("like this!"). The bell copies with a HUGE spinning hop and lands on Ranta's
         head like a hat - CLONK - only his flame pokes out of the top loop; his eyes look up. He wiggles, it rocks
         (clunk clunk), he hops and it flips off.
      -> the bell shivers, frost grows -> sad (blue flame) -> idea
      -> THE SHARE: flame to the bell's top loop, a spark jumps (ting-ting) -> it turns warm gold, the bow red, the icicle
         drips away -> first clear DING
      -> PEAK (new): three DINGs, each bigger; each ding sends a ring of light up into the sky and lights one more row of
         stars, low -> high, like stairs, until the whole sky twinkles gold
      -> one gold star floats down into Ranta's flame -> 1.35 -> face front, grin, hops together (ding ding)
      -> loop: the bell hops onto his head again - DING (it rings this time!) - then slides off and lands on its side,
         rocking, like frame 0
Changes vs ep49-51: first image (already lying on its side and rocking; not falling, stuck on a pole, frozen in a block),
partner type (Christmas decoration that makes sound; ep49 gift, ep50 clothing, ep51 toy), title form (a command
"Ring, Little X!"), peak (rows of stars lit like stairs by three rising dings; not windows, a ribbon, a ring of gold snow).
Refs: USE NEXT 1 (one tiny joke: bell hat + callback), 3 (frame 0 reads in one second: a frosty bell that only clunks),
2 (loop: lands on its side rocking like frame 0).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 52
EP_TITLE = "Ring, Little Bell!"
SYNOPSIS = "A little bell is too cold to ring. It only goes clunk, and it even lands on Ranta's head! Ranta shares a spark, and every ding lights up more stars in the sky."
STORY = 19.8
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (2.6, 5.6, "Bell hat!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 11.9
EGG_POS = (1110, GROUND - 2)

def stars(): return base_stars(seed=525)

RX0, RXB, RX1, RX2 = 1290, 1245, 1340, 1350
IX, IX2, IX3 = 1555, 1555, 1505
IXS = 1500

STAND0, CLUNK1 = 0.30, 0.62
DODGE = (0.62, 1.1)
WALK1 = (1.2, 1.65)
SWING = (1.9, 2.45); CLUNKS2 = (2.08, 2.34)
SHOW = (2.6, 3.15)
COPY = (3.25, 3.95); HAT = 3.95
WOB = (4.15, 5.0); CLUNKS3 = (4.38, 4.78)
FLIP = (5.05, 5.6)
SAD0, IDEA0 = 5.9, 6.6
SHARE = 7.3
LIT0 = 7.6
MELT = (7.7, 8.3)
DING0 = 8.5
DINGS = [9.3, 10.4, 11.5]
DROP0, FWOOM = 12.7, 13.7
FRONT = 14.2
JOY = (14.7, 15.4)
LOOPHOP = (16.0, 16.65); HAT2 = 16.65
SLIDE = (17.6, 18.2)
DING_END = 18.9

BODY_C, BODY_W = (172, 184, 216), (246, 196, 82)
SHADE_C, SHADE_W = (118, 128, 166), (206, 146, 50)
BOW_C, BOW_W = (150, 140, 182), (222, 64, 74)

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
UP_Y = GROUND - 34          # bell origin (mouth centre) when standing
SIDE_Y = GROUND - 108       # bell origin when lying on its side

def head_anchor(rs):
    """bell origin + rotation when it sits on Ranta's head"""
    h = 403 * rs.get("squash", 1.0)
    ang = math.radians(rs.get("lean", 0.0) * 20)
    return rs["x"] + h * math.sin(ang), rs["y"] - h * math.cos(ang), -rs.get("lean", 0.0) * 20

# ---------------------------------------------------------------- bell state
def bell_state(t, rs):
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, shiver=1.0, cheek=0.0)
    b = dict(x=IX, y=UP_Y, rot=0.0, warm=warm_of(t), melt=ease(seg(t, MELT[0], MELT[1])), f=f, head=False, sq=1.0)
    if t < STAND0:                                         # lying on its side, rocking
        b.update(x=IXS, y=SIDE_Y, rot=-78 + 9 * math.sin(t * 18)); f.update(mouth="o", lx=-1.0)
    elif t < CLUNK1:                                       # rolls itself upright
        k = ease(seg(t, STAND0, CLUNK1))
        b.update(x=lerp(IXS, IX, k), rot=lerp(-78, 0, k), y=lerp(SIDE_Y, UP_Y, k) - math.sin(k * math.pi) * 40); f.update(mouth="o", lx=-1.0)
    elif t < SWING[0]:
        kk = seg(t, CLUNK1, CLUNK1 + 0.25); b["sq"] = 1 - 0.12 * math.sin(kk * math.pi)
        f.update(mouth="sad", lx=-1.0, ly=0.4)
    elif t < SHOW[0]:                                      # swings itself: clunk ... clunk
        k = seg(t, SWING[0], SWING[1])
        b["rot"] = 14 * math.sin(k * math.pi * 2) * (1 - k * 0.3); f.update(mouth="line", lx=-0.7, ly=-0.3)
    elif t < COPY[0]:                                      # watches Ranta hop
        f.update(mouth="o", lx=-1.0, ly=-0.6 if SHOW[0] + 0.1 < t < SHOW[1] - 0.1 else -0.2)
    elif t < HAT:                                          # copies: a huge spinning hop ... onto his head
        k = seg(t, COPY[0], HAT)
        hx, hy, _ = head_anchor(rs)
        b.update(x=lerp(IX, hx, ease(k)), y=lerp(UP_Y, hy, k) - math.sin(k * math.pi) * 380, rot=360 * ease(k))
        f.update(eyes="happy", mouth="smile", cheek=1.0, shiver=0.0)
    elif t < FLIP[0] + 0.12:                               # BELL HAT
        hx, hy, hr = head_anchor(rs)
        rr = 0.0
        if WOB[0] <= t < WOB[1]: rr = 10 * math.sin(seg(t, WOB[0], WOB[1]) * math.pi * 4)
        b.update(x=hx, y=hy, rot=hr + rr, head=True)
        f.update(eyes="open", mouth="o", lx=0.0, ly=1.0, shiver=0.0)
        if t >= WOB[0]: f.update(mouth="line")
    elif t < FLIP[1]:                                      # flips off
        k = seg(t, FLIP[0] + 0.12, FLIP[1])
        hx, hy, _ = head_anchor(rs)
        b.update(x=lerp(hx, IX2, ease(k)), y=lerp(hy, UP_Y, k) - math.sin(k * math.pi) * 200, rot=-360 * ease(k))
        f.update(eyes="closed", mouth="o")
    elif t < SHARE:
        b["x"] = IX2
        kk = seg(t, FLIP[1], FLIP[1] + 0.25); b["sq"] = 1 - 0.12 * math.sin(kk * math.pi)
        f.update(eyes="closed" if t < IDEA0 + 0.3 else "open", mouth="sad", lx=-0.5, ly=0.8 if t < IDEA0 + 0.3 else -0.3)
    elif t < LOOPHOP[0]:
        b["x"] = IX2; w = b["warm"]
        f.update(shiver=0.0, mouth="o", lx=-0.6, ly=-0.6)
        if t >= LIT0 + 0.4: f.update(eyes="happy", mouth="smile", cheek=1.0)
        for d0 in [DING0] + DINGS:                          # each DING: hop + swing
            if d0 - 0.15 <= t < d0 + 0.9:
                k = seg(t, d0 - 0.15, d0 + 0.9)
                b["rot"] = (16 + 6 * DINGS.count(d0)) * math.sin(k * math.pi * 3) * (1 - k)
                if t < d0 + 0.2: b["y"] = UP_Y - math.sin(seg(t, d0 - 0.15, d0 + 0.2) * math.pi) * 40
                f.update(eyes="happy", mouth="o" if t < d0 + 0.3 else "smile")
        if DINGS[0] <= t < FRONT: f.update(ly=-1.0, lx=-0.2)
        if t >= FRONT: f.update(lx=0.0, ly=0.0, mouth="smile", eyes="happy")
        for h0 in JOY:
            if h0 <= t < h0 + 0.62:
                kk = seg(t, h0 + 0.05, h0 + 0.62); b["y"] = UP_Y - math.sin(kk * math.pi) * 90
    elif t < HAT2:                                         # loop: hops onto his head again
        k = seg(t, LOOPHOP[0], HAT2)
        hx, hy, _ = head_anchor(rs)
        b.update(x=lerp(IX2, hx, ease(k)), y=lerp(UP_Y, hy, k) - math.sin(k * math.pi) * 330, rot=360 * ease(k))
        f.update(shiver=0.0, eyes="happy", mouth="smile", cheek=1.0)
    elif t < SLIDE[0]:
        hx, hy, hr = head_anchor(rs)
        rr = 12 * math.sin(seg(t, HAT2, HAT2 + 0.8) * math.pi * 3) * (1 - seg(t, HAT2, HAT2 + 0.8))
        b.update(x=hx, y=hy, rot=hr + rr, head=True); f.update(shiver=0.0, eyes="happy", mouth="smile", cheek=1.0, ly=1.0)
    else:                                                  # slides off and lands on its side, rocking (like frame 0)
        k = seg(t, SLIDE[0], SLIDE[1])
        hx, hy, _ = head_anchor(rs)
        if k < 1:
            b.update(x=lerp(hx, IX3, ease(k)), y=lerp(hy, SIDE_Y, k * k) - math.sin(k * math.pi) * 120, rot=-78 * ease(k))
        else:
            b.update(x=IX3, y=SIDE_Y, rot=-78 + 9 * math.sin((t - SLIDE[1]) * 14) * (1 - 0.5 * seg(t, SLIDE[1], STORY)))
        f.update(shiver=0.0, eyes="open", mouth="o", lx=-1.0, cheek=1.0)
        if t >= DING_END: f.update(eyes="happy", mouth="smile")
    return b

# ---------------------------------------------------------------- bell drawing
PROF = [(108, 0), (101, -22), (86, -62), (70, -102), (63, -130), (58, -150), (46, -172), (26, -185), (0, -189)]
LW, LH, OX, OY = 640, 640, 320, 400

def draw_bell(frame, t, b):
    lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    _bell_local(lay, t, b)
    if abs(b["rot"]) > 0.3: lay = lay.rotate(b["rot"], resample=Image.BICUBIC, center=(OX, OY))
    sv = 2.4 * b["f"]["shiver"] * math.sin(t * 60)
    paste(frame, lay, b["x"] - OX + sv, b["y"] - OY)

def _bell_local(lay, t, b):
    warm, f, sq = b["warm"], b["f"], b["sq"]
    body = mix(BODY_C, BODY_W, warm); shade = mix(SHADE_C, SHADE_W, warm); bow = mix(BOW_C, BOW_W, warm)
    if warm > 0.02: add_glow(lay, OX, OY - 100, int(150 + 70 * warm), (255, 200, 110), 0.45 * warm)
    d = ImageDraw.Draw(lay, "RGBA")
    X = lambda v: OX + v
    Y = lambda v: OY + v * sq
    # clapper (+ icicle while frozen)
    if not b["head"]:
        cx_ = X(math.sin(t * 9) * 3 * (warm > 0.5))
        d.ellipse((cx_ - 20, Y(0) - 2, cx_ + 20, Y(0) + 36), fill=INK)
        d.ellipse((cx_ - 15, Y(0) + 3, cx_ + 15, Y(0) + 31), fill=shade + (255,))
    # top loop
    d.ellipse((X(-22), Y(-232), X(22), Y(-184)), outline=INK, width=12)
    d.ellipse((X(-18), Y(-228), X(18), Y(-188)), outline=shade + (255,), width=5)
    # body
    pts = [(X(w), Y(y)) for w, y in PROF] + [(X(-w), Y(y)) for w, y in reversed(PROF)]
    d.polygon(pts, fill=body + (255,), outline=INK, width=7)
    d.rounded_rectangle((X(-60), Y(-178), X(-48), Y(-150)), radius=5, fill=(255, 255, 255, 80))
    d.polygon([(X(-70), Y(-120)), (X(-58), Y(-120)), (X(-80), Y(-20)), (X(-94), Y(-20))], fill=(255, 255, 255, 95))   # shine
    # lip band
    d.rounded_rectangle((X(-118), Y(-22), X(118), Y(4)), radius=12, fill=shade + (255,), outline=INK, width=6)
    # bow at the neck
    for s in (-1, 1):
        d.polygon([(X(s * 6), Y(-150)), (X(s * 30), Y(-108)), (X(s * 18), Y(-112)), (X(s * 22), Y(-104)), (X(s * 4), Y(-142))], fill=bow + (255,), outline=INK)
        d.ellipse((X(s * 28 - 24), Y(-166), X(s * 28 + 24), Y(-138)), fill=bow + (255,), outline=INK, width=5)
        d.ellipse((X(s * 28 - 10), Y(-157), X(s * 28 + 4 * s), Y(-147)), fill=mix((120, 110, 150), (150, 30, 40), warm) + (255,))
    d.ellipse((X(-11), Y(-163), X(11), Y(-141)), fill=bow + (255,), outline=INK, width=4)
    # face
    lx, ly = f["lx"] * 6, f["ly"] * 5
    bl = blink_at(t, [2.3, 6.3, 10.0, 15.9, 19.2])
    ey = Y(-86)
    for s in (-1, 1):
        ex = X(s * 28 + lx)
        if f["eyes"] == "open" and bl < 0.5:
            d.ellipse((ex - 8, ey + ly - 11, ex + 8, ey + ly + 11), fill=(40, 22, 30, 255))
            d.ellipse((ex - 5, ey + ly - 8, ex, ey + ly - 3), fill=(255, 255, 255, 255))
        elif f["eyes"] == "happy":
            d.arc((ex - 10, ey - 6, ex + 10, ey + 12), 200, 340, fill=INK, width=5)
        else:
            d.arc((ex - 10, ey - 10, ex + 10, ey + 4), 20, 160, fill=INK, width=5)
        cr = 9 + 3 * f["cheek"]
        d.ellipse((X(s * 50) - cr, Y(-62) - cr * 0.6, X(s * 50) + cr, Y(-62) + cr * 0.6), fill=mix((190, 150, 190), (255, 140, 120), warm) + (200,))
    mx, my = X(lx * 0.6), Y(-56)
    m = f["mouth"]
    if m == "smile": d.arc((mx - 11, my - 8, mx + 11, my + 8), 20, 160, fill=INK, width=4)
    elif m == "o": d.ellipse((mx - 6, my - 2, mx + 6, my + 11), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "line": d.line((mx - 8, my + 3, mx + 8, my + 3), fill=INK, width=4)
    else: d.arc((mx - 9, my + 1, mx + 9, my + 13), 205, 335, fill=INK, width=4)
    if warm < 0.4:                                          # frost
        fa = int(220 * (1 - warm / 0.4)) if t < SAD0 else int(240 * (1 - warm / 0.4))
        for fx, fy, r in ((-40, -150, 7), (34, -128, 6), (60, -40, 7), (-66, -60, 6), (8, -176, 5), (-90, -8, 6), (84, -12, 5)):
            d.ellipse((X(fx) - r, Y(fy) - r, X(fx) + r, Y(fy) + r), fill=(236, 246, 255, fa))
    m = 1 - b["melt"]
    if m > 0.02:                                            # snow cap + little icicles on the bow tails while frozen
        al = int(240 * min(1, m * 2))
        d.ellipse((X(-34), Y(-200), X(34), Y(-176)), fill=(244, 250, 255, al))
        for s_, L in ((-1, 30), (1, 24)):
            x0 = X(s_ * 26)
            d.polygon([(x0 - 7, Y(-108)), (x0 + 7, Y(-108)), (x0, Y(-108) + L * m)], fill=(214, 236, 255, al), outline=(250, 255, 255, al))

def draw_head_flame(frame, t, b, rs):
    """while the bell sits on his head, his own flame pokes out of the top loop"""
    fl = rs.get("flame", 1.0); ang = math.radians(-b["rot"])
    bx, by = b["x"] + 206 * math.sin(ang), b["y"] - 206 * math.cos(ang)
    sway = math.sin(t * 7.3) * 0.25 + math.sin(t * 13.1) * 0.12 + math.sin(ang) * 1.5
    fh = (110 + 15 * math.sin(t * 11)) * fl; fr = 26 * fl ** 0.7
    add_glow(frame, bx, by - fh * 0.5, 150 * fl, (255, 200, 120), 0.6)
    d = ImageDraw.Draw(frame, "RGBA")
    d.polygon(flame_poly(bx, by, fr, fh, sway), fill=(255, 128, 48, 255))
    d.polygon(flame_poly(bx, by + 3, fr * .6, fh * .62, sway * 1.1), fill=(255, 224, 120, 255))
    d.ellipse((bx - 7, by - 4, bx + 7, by + 8), fill=(255, 255, 240, 255))

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:
        st.update(mouth="o" if t > 0.15 else "line"); look_at(st, IX, GROUND - 90); st["lean"] = 0.02
    elif t < DODGE[1]:                                    # CLUNK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.2)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, IX, GROUND - 100)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, IX, GROUND - 100)
    elif t < SHOW[0]:                                     # stares; tilts his head at the clunks
        st.update(x=RX1, mouth="line"); look_at(st, IX, GROUND - 110)
        if t > CLUNKS2[1]: st["lean"] = 0.12 * ease(seg(t, CLUNKS2[1], CLUNKS2[1] + 0.2))
    elif t < SHOW[1]:                                     # shows it a little hop: "like this!"
        st.update(x=RX1, mouth="smile", lookx=0.9, looky=0.1)
        kk = hop(st, t, SHOW[0], SHOW[1] - SHOW[0], 70, 0.12)
        if kk is not None: st["flame"] = 1.0 + 0.25 * math.sin(kk * math.pi)
    elif t < HAT:                                         # watches the bell fly up ... and come down on him
        k = seg(t, COPY[0], HAT)
        st.update(x=RX1, mouth="o" if k > 0.3 else "smile", lookx=lerp(0.9, 0.0, ease(k)), looky=lerp(0.0, -1.0, ease(k)))
    elif t < FLIP[0]:                                     # BELL HAT
        kk = seg(t, HAT, HAT + 0.3)
        st.update(x=RX1, mouth="o", lookx=0.0, looky=-1.0, squash=1 - 0.14 * math.sin(kk * math.pi))
        if t >= HAT + 0.35: st["mouth"] = "line"
        if WOB[0] <= t < WOB[1]:
            st["lean"] = 0.18 * math.sin(seg(t, WOB[0], WOB[1]) * math.pi * 4)
    elif t < FLIP[1] + 0.25:                              # hops - it flips off
        st.update(x=RX1, mouth="o", lookx=0.6, looky=-0.6)
        kk = hop(st, t, FLIP[0], FLIP[1] - FLIP[0], 60, 0.14)
        if t >= FLIP[1]:
            kk2 = seg(t, FLIP[1], FLIP[1] + 0.25); st.update(squash=1 - 0.1 * math.sin(kk2 * math.pi), lookx=0.9, looky=0.1)
    elif t < SAD0:
        st.update(x=RX1, mouth="line"); look_at(st, IX2, GROUND - 100)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.5))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=0.04 * k); look_at(st, IX2, GROUND - 90)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX2
        if t < SHARE - 0.3:
            walk_seg(st, t, IDEA0 + 0.45, SHARE - 0.3, RX1, RX2, rate=8, bob=4); st["mouth"] = "smile"
        elif t < DROP0:                                   # THE SHARE ... then the dings
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.26 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))), lookx=0.9, looky=0.1,
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            if t >= LIT0: st["mouth"] = "o" if t < DING0 + 0.3 else "grin"
            if DING0 <= t < DING0 + 0.4:
                k = seg(t, DING0, DING0 + 0.4); st.update(y=GROUND - math.sin(k * math.pi) * 30, mouth="o")
            if t >= DINGS[0] - 0.2:
                st.update(lookx=0.2, looky=-1.0, mouth="o" if t < DINGS[2] + 0.4 else "grin")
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
            k = ease(seg(t, FRONT, FRONT + 0.5))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1, y=GROUND)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.7, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if LOOPHOP[0] <= t < HAT2:
                k = seg(t, LOOPHOP[0], HAT2); st.update(mouth="o" if k > 0.4 else "grin", lookx=lerp(0.8, 0.0, k), looky=lerp(0.0, -1.0, k))
            if HAT2 <= t < SLIDE[1]:                      # bell hat again - this time it rings
                kk = seg(t, HAT2, HAT2 + 0.3)
                st.update(squash=1 - 0.14 * math.sin(kk * math.pi), lookx=0.0, looky=-1.0, mouth="grin" if t > HAT2 + 0.3 else "o")
                if SLIDE[0] <= t: st.update(lean=0.14 * math.sin(seg(t, SLIDE[0], SLIDE[1]) * math.pi), lookx=0.7, looky=-0.3)
            if t >= SLIDE[1]:
                st.update(lookx=0.9 if t < DING_END + 0.3 else 0.0, looky=0.2 if t < DING_END + 0.3 else 0.1, mouth="grin")
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
BC = (IX2, GROUND - 120)
BANDS = [(GROUND - 520, GROUND - 400), (GROUND - 720, GROUND - 560), (GROUND - 1000, GROUND - 770)]
RING_R = [430, 640, 900]
SKY = []
for bi, (y0, y1) in enumerate(BANDS):
    r_ = random.Random(600 + bi)
    for j in range(10 + 4 * bi):
        SKY.append((r_.uniform(1040, 1880), r_.uniform(y0, y1), bi, r_.uniform(0, 6.28), r_.uniform(0.8, 1.3)))
DROP_FROM = (1470, GROUND - 900)

def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX2, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(DROP_FROM[0], ex, k) + math.sin(k * math.pi * 2) * 70, lerp(DROP_FROM[1], ey, k)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    for (x, y, bi, ph, sp) in SKY:                         # the rows of stars light up, low -> high
        t0 = DINGS[bi] + 0.45
        if t < t0: continue
        a = ease(seg(t, t0, t0 + 0.4 + 0.15 * sp)) * (1 - 0.35 * seg(t, LOOPHOP[0], STORY))
        tw = 0.65 + 0.35 * math.sin(t * 4 * sp + ph)
        add_glow(frame, x, y, 40, (255, 205, 110), 0.35 * a * tw)
        d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, (8 + 4 * sp) * (0.75 + 0.25 * tw), t * 0.8 + ph), fill=(255, 224, 130, int(245 * a)))
    if t >= DINGS[2] + 0.5:                                # the whole city glows warm
        a = ease(seg(t, DINGS[2] + 0.5, DINGS[2] + 1.6)) * (1 - 0.3 * seg(t, LOOPHOP[0], STORY))
        add_glow(frame, 1460, GROUND - 360, 1050, (255, 196, 120), 0.16 * a)
    # rings of light rising from each DING
    for i, d0 in enumerate(DINGS):
        if d0 <= t < d0 + 1.0:
            k = seg(t, d0, d0 + 1.0); r = lerp(60, RING_R[i], ease_out(k))
            lay = Image.new("RGBA", frame.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for w, al in ((36, 80), (14, 170)):
                ld.arc((BC[0] - r, BC[1] - r * 1.1, BC[0] + r, BC[1] + r * 1.1), 200, 340, fill=(255, 214, 130, int(al * (1 - k))), width=w)
            frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))

def puff(d, x, y, k, spread=110, n=6):
    for j in range(n):
        a = -math.pi * (0.05 + 0.9 * j / (n - 1)); dist = spread + 60 * ease_out(k)
        px = x + math.cos(a) * dist; py = y - 10 + math.sin(a) * 30 * ease_out(k); r = 8 * (1 - k)
        d.ellipse((px - r, py - r, px + r, py + r), fill=(240, 246, 255, int(220 * (1 - k))))

def clunk_mark(d, x, y, k):
    """dull clunk: short gray lines"""
    for j in range(4):
        a = -math.pi / 2 + (j - 1.5) * 0.45
        d.line((x + math.cos(a) * 30, y + math.sin(a) * 30, x + math.cos(a) * (30 + 18 * k), y + math.sin(a) * (30 + 18 * k)),
               fill=(170, 176, 200, int(220 * (1 - k))), width=6)

def ding_mark(frame, x, y, k, big=1.0):
    """bright ding: curved sound lines both sides + sparkle"""
    d = ImageDraw.Draw(frame, "RGBA")
    for s in (-1, 1):
        for j in range(3):
            r = (60 + j * 26 + 40 * k) * big
            d.arc((x - r, y - r, x + r, y + r), (-40 if s > 0 else 180 - 40) + 0, (40 if s > 0 else 180 + 40),
                  fill=(255, 236, 170, int(240 * (1 - k))), width=6)
    add_glow(frame, x, y, int(160 * big), (255, 220, 140), 0.5 * (1 - k))

def draw_front(frame, t, rs):
    b = bell_state(t, rs)
    draw_bell(frame, t, b)
    if b["head"]: draw_head_flame(frame, t, b, rs)
    d = ImageDraw.Draw(frame, "RGBA")
    if CLUNK1 - 0.02 <= t < CLUNK1 + 0.4:
        k = seg(t, CLUNK1 - 0.02, CLUNK1 + 0.4); puff(d, IX, GROUND, k); clunk_mark(d, IX, GROUND - 250, k)
    for c0 in CLUNKS2 + CLUNKS3:
        if c0 <= t < c0 + 0.35:
            k = seg(t, c0, c0 + 0.35)
            cx, cy = (IX, GROUND - 250) if c0 in CLUNKS2 else (rs["x"], GROUND - 680)
            clunk_mark(d, cx, cy, k)
    if HAT <= t < HAT + 0.35:                              # CLONK on his head
        k = seg(t, HAT, HAT + 0.35); cx, cy = rs["x"], GROUND - 520
        for j in range(8):
            a = j / 8 * 6.283; r0, r1 = 130 + 30 * k, 150 + 60 * k
            d.line((cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 0.6, cx + math.cos(a) * r1, cy + math.sin(a) * r1 * 0.6),
                   fill=(220, 226, 245, int(230 * (1 - k))), width=5)
    if FLIP[1] - 0.02 <= t < FLIP[1] + 0.4:
        puff(d, IX2, GROUND, seg(t, FLIP[1] - 0.02, FLIP[1] + 0.4))
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the bell's top loop
        fx, fy = flame_tip(rs); ex, ey = IX2, UP_Y - 208
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        k = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if MELT[0] <= t < MELT[1] + 0.5:                       # icicle drips
        for j in range(3):
            tt = t - MELT[0] - j * 0.22
            if 0 <= tt < 0.5:
                y = UP_Y - 80 + tt * tt * 900; xx = IX2 + (26 if j % 2 else -26)
                if y < GROUND - 30: d.ellipse((xx - 5, y - 8, xx + 5, y + 8), fill=(200, 230, 255, 230))
    for d0, big in [(DING0, 0.8)] + [(x, 1.0 + 0.3 * i) for i, x in enumerate(DINGS)]:
        if d0 <= t < d0 + 0.6: ding_mark(frame, IX2, UP_Y - 100, seg(t, d0, d0 + 0.6), big)
    if HAT2 <= t < HAT2 + 0.6: ding_mark(frame, rs["x"], GROUND - 600, seg(t, HAT2, HAT2 + 0.6), 1.0)
    if DING_END <= t < DING_END + 0.6: ding_mark(frame, IX3, SIDE_Y, seg(t, DING_END, DING_END + 0.6), 0.6)
    if SLIDE[1] - 0.02 <= t < SLIDE[1] + 0.4:
        puff(ImageDraw.Draw(frame, "RGBA"), IX3, GROUND, seg(t, SLIDE[1] - 0.02, SLIDE[1] + 0.4))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:                          # one gold star floats down into his flame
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
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1440, 880, 1.5), (3.0, 1420, 820, 1.45), (5.6, 1420, 860, 1.5), (8.8, 1440, 860, 1.5),
        (10.0, 1450, 680, 1.05), (12.6, 1450, 680, 1.0), (14.4, 1430, 860, 1.4), (19.8, 1420, 860, 1.45)])
    for t0 in (CLUNK1, HAT, FLIP[1], HAT2, SLIDE[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1440, 860, 1.32), (3.0, 1430, 800, 1.28), (5.6, 1440, 850, 1.32), (8.8, 1440, 850, 1.32),
                              (10.0, 1450, 680, 1.0), (12.6, 1450, 690, 1.0), (14.4, 1440, 840, 1.28), (16.0, 1430, 800, 1.26),
                              (19.8, 1440, 850, 1.32)])
    for t0 in (CLUNK1, HAT, FLIP[1], HAT2, SLIDE[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.2, [57, 60, 64], 45), (1.2, 2.6, [53, 57, 60], 41), (2.6, 3.95, [55, 59, 62], 43),
        (3.95, 5.9, [57, 60, 64], 45), (5.9, 6.6, [50, 53, 57], 38), (6.6, 7.3, [53, 56, 60], 41),
        (7.3, 8.5, [55, 59, 62, 65], 43), (8.5, 9.3, [53, 57, 60, 64], 41), (9.3, 19.6, [60, 64, 67, 71], 48)])
    def clunk(t0, g=0.16, p=0.2):
        snd.add(snd.tok(360, 0.09), t0, g, p); snd.add(snd.thump(), t0, g * 0.35, p)
    def ding(t0, g=0.12, base=91, p=0.2):
        snd.add(snd.musicbox(base, 3.2, 1.0), t0, g, p); snd.add(snd.musicbox(base + 12, 2.2, 1.6), t0 + 0.005, g * 0.5, p)
        snd.add(snd.musicbox(base + 19, 1.6, 2.4), t0 + 0.01, g * 0.25, -p)
    # hook: rocking on its side ... rolls up ... CLUNK, Ranta hops
    for i in range(3): snd.add(snd.tok(520 + 40 * i, 0.04), 0.02 + i * 0.12, 0.07, 0.3)
    snd.add(snd.noise(0.3, 300, 900, lambda x: np.sin(np.clip(x / 0.3, 0, 1) * math.pi) * 0.5), STAND0, 0.05, 0.3)
    clunk(CLUNK1, 0.2, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 1.1, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    for c0 in CLUNKS2: clunk(c0, 0.14, 0.3)
    # joke: Ranta's little hop ... the bell's HUGE hop ... CLONK on his head ... clunk clunk ... flip
    snd.add(snd.boing(380, 800, 0.35), SHOW[0], 0.07, -0.2)
    snd.add(snd.boing(300, 1500, 0.6), COPY[0] + 0.02, 0.08, 0.2)
    snd.add(snd.noise(0.6, 1500, 5000, lambda x: np.sin(np.clip(x / 0.6, 0, 1) * math.pi) * 0.4), COPY[0] + 0.05, 0.03, 0.0)
    clunk(HAT, 0.22, 0.0); snd.add(snd.boing(600, 300, 0.3), HAT + 0.03, 0.06, 0.0)
    for c0 in CLUNKS3: clunk(c0, 0.13, 0.0)
    snd.add(snd.boing(400, 900, 0.3), FLIP[0], 0.07, 0.0); snd.add(snd.boing(900, 400, 0.4), FLIP[0] + 0.15, 0.05, 0.2)
    clunk(FLIP[1], 0.14, 0.2)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... drip drip ... first DING
    snd.share_ting(SHARE)
    for j in range(3): snd.add(snd.tok(1900 - 120 * j, 0.03), MELT[0] + j * 0.22 + 0.3, 0.06, 0.2)
    ding(DING0, 0.13, 88)
    # PEAK: three dings, each bigger, each row of stars lights up
    snd.play(THEME_B, DINGS[0] - 0.2, 0.25, 0.07, pan=0.2)
    for i, d0 in enumerate(DINGS):
        ding(d0, 0.13 + 0.03 * i, [91, 93, 96][i])
        snd.add(snd.noise(1.0, 400, 2500, lambda x: np.sin(np.clip(x / 1.0, 0, 1) * math.pi) * 0.5), d0, 0.035, 0.0)
        for j in range(6 + 2 * i): snd.add(snd.musicbox(PENTA[(j + 3 * i) % len(PENTA)] + 12, 1.2, 3.5), d0 + 0.5 + j * 0.07, 0.03, -0.6 + (j % 7) * 0.2)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), DINGS[2] + 0.9 + i * 0.07, 0.06, -0.4 + i * 0.16)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); ding(h + 0.3, 0.06, 96)
    # loop: hop ... DING on his head ... slide ... lands on its side, rocking, ding
    snd.add(snd.boing(300, 1400, 0.55), LOOPHOP[0] + 0.02, 0.07, 0.2)
    ding(HAT2, 0.15, 91, 0.0); snd.add(snd.boing(600, 300, 0.3), HAT2 + 0.03, 0.05, 0.0)
    snd.add(snd.noise(0.5, 800, 2500, lambda x: np.clip(x / 0.5, 0, 1) * 0.4), SLIDE[0], 0.04, 0.2)
    snd.add(snd.thump(), SLIDE[1], 0.06, 0.3)
    for i in range(3): snd.add(snd.tok(560 + 40 * i, 0.04), SLIDE[1] + 0.15 + i * 0.2, 0.06, 0.3)
    ding(DING_END, 0.10, 96, 0.3)
    snd.ambience()
    snd.title_music()
