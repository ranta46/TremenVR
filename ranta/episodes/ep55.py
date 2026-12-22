"""Episode 55 "Who Plugged the Teapot?"
Beat: frame 0 -> a little frosty teapot right next to Ranta, a SNOWBALL stuck in its spout. It puffs and puffs
      (pff pff), cheeks round, the lid rattling. POK - the lid jumps, Ranta hops back.
      -> Ranta comes close and stares. The teapot deflates, sad.
      -> JOKE: Ranta leans in to peek at the spout. The teapot puffs with all its might - POP! the snowball shoots
         straight up ... both look up ... up ... and it falls right back into the spout. PLOP. Deadpan blink.
      -> the teapot tries again: only a tiny cold pff. Shivers -> sad (blue flame) -> idea
      -> THE SHARE: flame to the lid knob, a spark jumps (ting-ting) -> warm red with little white flowers
      -> the lid rattles, cheeks fill, the plug melts - WHEEEE: the teapot whistles a song
      -> PEAK (new): the steam rises and BLOOMS into one big glowing flower in the sky, petal by petal
      -> one petal floats down into Ranta's flame -> 1.35 -> face front, grin, both hop
      -> loop: a snowball drops from the sky - PLOP - into the spout; cheeks puff like frame 0 (now warm, giggling)
Changes vs ep52-54: first image (spout plugged, puffing; not lying on its side / bouncing in / stuck in a pile),
partner type (kitchen thing; ep52 decoration, ep53 food, ep54 toy vehicle), title form (question "Who ...?"),
peak (a steam flower blooms petal by petal; not rows of stars / becoming the moon / a heart trail).
Refs: USE NEXT 1 (one tiny joke: the snowball pops out and falls right back in), 2 (frame 0 reads in one second:
plugged spout, puffing cheeks), 3 (loop: plugged again like frame 0).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 55
EP_TITLE = "Who Plugged the Teapot?"
SYNOPSIS = "A little teapot has a snowball stuck in its spout. It pops out, and falls right back in! Then Ranta shares a spark, and the teapot's warm steam blooms into a big flower in the sky."
STORY = 19.0
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (2.3, 5.0, "Right back in!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 11.9
EGG_POS = (1190, GROUND - 2)

def stars(): return base_stars(seed=555)

TS = 1.0                                     # teapot scale
TX = 1690
TY = GROUND - 100 * TS                       # body center
TIP = (TX - 212 * TS, TY - 78 * TS)          # spout tip
KNOB = (TX, TY - 152 * TS)
FLOWER = (1500, GROUND - 780)
RX0, RXB, RX1 = 1300, 1260, 1335

BIGPUFF = 0.45
DODGE = (0.45, 0.95)
WALK1 = (1.15, 1.55)
DEFL = 2.0
PEEK = (2.3, 2.7)
MEGA = (2.7, 3.0)
POP = 3.0
FALL = 4.2                                   # snowball lands back: PLOP
DEAD = 4.55                                  # deadpan blink
TRY = (4.9, 5.6)
SAD0, IDEA0 = 5.75, 6.3
SHARE = 6.9
LIT0 = 7.2
RATTLE = (8.0, 9.0)
WHEE = 9.0
STEAM = (9.0, 10.0)
BLOOM0, PETAL_DT = 10.0, 0.33
BLOOM1 = BLOOM0 + 6 * PETAL_DT + 0.3
DROP0, FWOOM = 12.5, 13.2
FRONT = 13.7
JOY = (14.2, 14.9)
HFADE = (15.2, 16.2)
LOOPF = (16.2, 16.8)

BODY_C, BODY_W = (124, 144, 196), (214, 82, 70)
LID_C, LID_W = (108, 124, 172), (190, 64, 60)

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

def hop(st, t, t0, dur, h, sq=0.12, base=GROUND):
    if t0 <= t < t0 + dur:
        kk = seg(t, t0, t0 + dur)
        st.update(y=base - math.sin(kk * math.pi) * h, squash=1 + sq * math.sin(kk * math.pi * 2))
        return kk
    return None

def warm_of(t): return ease(seg(t, LIT0, LIT0 + 0.9)) if t >= SHARE else 0.0

def ball_xy(t):
    """the snowball plug (None when there is no plug)"""
    if t < POP: return TIP
    if t < FALL:
        k = seg(t, POP, FALL)
        return TIP[0] + 30 * math.sin(k * math.pi), TIP[1] - 4 * 620 * k * (1 - k)
    if t < WHEE: return TIP
    if t < LOOPF[0]: return None
    if t < LOOPF[1]:
        k = ease_in(seg(t, LOOPF[0], LOOPF[1]))
        return TIP[0], lerp(TIP[1] - 1150, TIP[1], k)
    return TIP

# ---------------------------------------------------------------- teapot state
def tea_state(t):
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, shiver=1.0, cheek=0.0)
    c = dict(warm=warm_of(t), puff=0.0, lid=0.0, dy=0.0, rot=0.0, sqy=1.0, f=f)
    if t < DEFL:                                                   # frame 0: puffing hard at the plug
        p = 0.55 + 0.45 * math.sin(t * 11)
        if t >= BIGPUFF + 0.35: p = 0.35 + 0.35 * math.sin(t * 7)
        if BIGPUFF <= t < BIGPUFF + 0.35:
            k = seg(t, BIGPUFF, BIGPUFF + 0.35); p = 1.15; c["lid"] = -38 * math.sin(k * math.pi)
        else:
            c["lid"] = -abs(math.sin(t * 30)) * 6
        c["puff"] = p
        f.update(eyes="closed", mouth="line", lx=-0.4)
    elif t < PEEK[0]:
        k = seg(t, DEFL, DEFL + 0.25); c["puff"] = 0.35 * (1 - k); c["sqy"] = 1 - 0.05 * math.sin(k * math.pi)
        f.update(eyes="open", mouth="sad", lx=-0.7, ly=0.2)
    elif t < MEGA[0]:
        f.update(eyes="open", mouth="o", lx=-0.8, ly=-0.2)
    elif t < POP:                                                  # all its might
        k = seg(t, MEGA[0], POP); c["puff"] = 1.35 * ease(k); c["lid"] = -abs(math.sin(t * 40)) * 10
        f.update(eyes="closed", mouth="line")
    elif t < FALL:                                                 # POP - follow the ball up ... and down
        k = seg(t, POP, POP + 0.15); c["puff"] = 1.35 * (1 - k); c["sqy"] = 1 - 0.1 * math.sin(k * math.pi)
        bx, by = ball_xy(t)
        f.update(eyes="open", mouth="o", lx=-0.5, ly=clamp((by - TY) / 300, -1, 1), cheek=0.5)
    elif t < TRY[0]:                                               # PLOP. stares
        k = seg(t, FALL, FALL + 0.15); c["sqy"] = 1 - 0.08 * math.sin(k * math.pi)
        f.update(eyes="closed" if t < FALL + 0.2 else "open", mouth="line", lx=-0.7, ly=-0.1)
    elif t < SHARE:                                                # tries again: tiny cold pff ... sad, shivers
        if t < TRY[1]:
            k = seg(t, TRY[0], TRY[1]); c["puff"] = 0.5 * abs(math.sin(k * math.pi * 2))
            f.update(eyes="closed", mouth="line")
        else:
            f.update(eyes="open", mouth="sad", lx=-0.7, ly=0.3)
    else:
        w = c["warm"]
        f.update(shiver=max(0.0, 1 - 2 * w), mouth="o", eyes="open", lx=-0.7, ly=-0.4)
        if t >= LIT0 + 0.4: f.update(eyes="happy", mouth="grin", cheek=1.0)
        if RATTLE[0] <= t < WHEE:                                  # it fills up ...
            k = seg(t, RATTLE[0], WHEE); c["puff"] = 1.1 * ease(k); c["lid"] = -abs(math.sin(t * 34)) * (4 + 10 * k)
            f.update(eyes="happy", mouth="line")
        elif WHEE <= t < BLOOM1:                                   # ... and whistles
            k = seg(t, WHEE, WHEE + 0.2); c["puff"] = lerp(1.1, 0.25, k) + 0.08 * math.sin(t * 9)
            c["lid"] = -abs(math.sin(t * 22)) * 5
            f.update(eyes="happy", mouth="o", cheek=1.0, lx=-0.3, ly=-1.0)
        elif t < LOOPF[1]:
            f.update(eyes="happy", mouth="grin", cheek=1.0, lx=-0.5, ly=-0.6 if t < FRONT else 0.0)
            for h0 in JOY:
                if h0 <= t < h0 + 0.7:
                    k = seg(t, h0, h0 + 0.7); c["dy"] = -math.sin(k * math.pi) * 70; c["lid"] = -math.sin(k * math.pi) * 18
            if LOOPF[0] <= t: f.update(eyes="open", mouth="o", lx=-0.3, ly=-1.0)
        else:                                                      # loop: plugged again, puffing, giggling
            k = seg(t, LOOPF[1], LOOPF[1] + 0.15); c["sqy"] = 1 - 0.08 * math.sin(k * math.pi)
            c["puff"] = (0.55 + 0.45 * math.sin(t * 11)) * seg(t, LOOPF[1] + 0.3, LOOPF[1] + 0.6)
            c["lid"] = -abs(math.sin(t * 30)) * 6 * (t > LOOPF[1] + 0.3)
            f.update(eyes="happy", mouth="line" if t > LOOPF[1] + 0.3 else "o", cheek=1.0, lx=-0.5)
    return c

# ---------------------------------------------------------------- teapot drawing
LW, LH, OX, OY = 640, 560, 320, 300

def draw_teapot(frame, t, c):
    warm, f = c["warm"], c["f"]
    cx, cy = TX, TY + c["dy"]
    if warm > 0.02:
        add_glow(frame, cx, cy, int(220 + 60 * warm), (255, 190, 140), 0.4 * warm)
    lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    pf = c["puff"]; sx = TS * (1 + 0.10 * pf); sy = TS * (1 - 0.04 * pf) * c["sqy"]
    X = lambda v: OX + v * sx
    Y = lambda v: OY + 100 * TS - (100 - v) * sy                    # keep the foot on the ground
    body = mix(BODY_C, BODY_W, warm); lidc = mix(LID_C, LID_W, warm)
    # handle
    d.arc((X(92), Y(-70), X(196), Y(56)), 270, 90, fill=INK, width=int(24 * TS))
    d.arc((X(98), Y(-64), X(190), Y(50)), 270, 90, fill=body + (255,), width=int(12 * TS))
    # spout
    sp = [(X(-100), Y(40)), (X(-150), Y(24)), (X(-185), Y(-12)), (X(-205), Y(-60))]
    d.line(sp, fill=INK, width=int(46 * TS), joint="curve")
    d.line(sp, fill=body + (255,), width=int(32 * TS), joint="curve")
    d.ellipse((X(-224), Y(-86), X(-192), Y(-62)), fill=INK)
    # foot + body
    d.ellipse((X(-82), Y(78), X(82), Y(104)), fill=mix((90, 100, 140), (150, 50, 50), warm) + (255,), outline=INK, width=int(6 * TS))
    d.ellipse((X(-132), Y(-98), X(132), Y(96)), fill=body + (255,), outline=INK, width=int(8 * TS))
    d.arc((X(-104), Y(-76), X(-30), Y(-10)), 190, 260, fill=(255, 255, 255, 110), width=int(8 * TS))
    if warm > 0.05:                                               # little white flowers appear
        for fx, fy in ((70, -40), (88, 30), (-95, 40), (40, 66), (-60, -66)):
            for j in range(5):
                a = j / 5 * 6.283 + t * 0.3
                px, py = X(fx) + math.cos(a) * 9 * TS, Y(fy) + math.sin(a) * 9 * TS
                d.ellipse((px - 6 * TS, py - 6 * TS, px + 6 * TS, py + 6 * TS), fill=(255, 245, 230, int(220 * warm)))
            d.ellipse((X(fx) - 5 * TS, Y(fy) - 5 * TS, X(fx) + 5 * TS, Y(fy) + 5 * TS), fill=(255, 206, 110, int(255 * warm)))
    # lid (it can jump)
    ld = c["lid"] * TS
    d.chord((X(-78), Y(-142) + ld, X(78), Y(-64) + ld), 180, 360, fill=lidc + (255,), outline=INK, width=int(7 * TS))
    d.rounded_rectangle((X(-90), Y(-108) + ld, X(90), Y(-92) + ld), radius=int(8 * TS), fill=lidc + (255,), outline=INK, width=int(6 * TS))
    d.ellipse((X(-17), Y(-168) + ld, X(17), Y(-134) + ld), fill=mix((150, 160, 200), (255, 196, 92), warm) + (255,), outline=INK, width=int(6 * TS))
    # face
    fs = TS * (1 + 0.05 * pf)
    fx0 = X(-14); lx, ly = f["lx"] * 6 * fs, f["ly"] * 5 * fs
    bl = blink_at(t, [3.0, 7.0, 11.2, 15.1, 18.4])
    ey = Y(-14)
    for sd in (-1, 1):
        ex = fx0 + sd * 34 * fs + lx
        e = f["eyes"]
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 9 * fs, ey + ly - 12 * fs, ex + 9 * fs, ey + ly + 12 * fs), fill=(40, 22, 30, 255))
            d.ellipse((ex - 5 * fs, ey + ly - 9 * fs, ex + 1, ey + ly - 3 * fs), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 11 * fs, ey - 5 * fs, ex + 11 * fs, ey + 14 * fs), 200, 340, fill=INK, width=int(6 * fs))
        else:
            d.arc((ex - 11 * fs, ey - 11 * fs, ex + 11 * fs, ey + 5 * fs), 20, 160, fill=INK, width=int(6 * fs))
        cr = (12 + 4 * f["cheek"] + 10 * pf) * fs                  # puffed cheeks
        cxk, cyk = fx0 + sd * (60 + 8 * pf) * fs, Y(14)
        d.ellipse((cxk - cr, cyk - cr * 0.62, cxk + cr, cyk + cr * 0.62), fill=mix((180, 150, 205), (255, 170, 150), max(warm, 0.4 * pf)) + (220,))
    mx, my = fx0 + lx * 0.6, Y(16)
    m = f["mouth"]
    if m == "grin": d.chord((mx - 13 * fs, my - 6 * fs, mx + 13 * fs, my + 12 * fs), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "o": d.ellipse((mx - 7 * fs, my - 3 * fs, mx + 7 * fs, my + 12 * fs), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "line": d.line((mx - 8 * fs, my + 3, mx + 8 * fs, my + 3), fill=INK, width=5)
    else: d.arc((mx - 10 * fs, my, mx + 10 * fs, my + 14 * fs), 205, 335, fill=INK, width=5)
    if warm < 0.5:                                                 # frost + an icicle under the spout
        fa = int(235 * (1 - warm / 0.5))
        for fx, fy, rr in ((-100, -40, 7), (96, -30, 6), (60, 70, 6), (-60, 76, 5), (20, -84, 6), (-40, -122, 5)):
            d.ellipse((X(fx) - rr, Y(fy) - rr, X(fx) + rr, Y(fy) + rr), fill=(236, 246, 255, fa))
        d.polygon([(X(-160), Y(30)), (X(-146), Y(34)), (X(-156), Y(62))], fill=(226, 240, 255, fa))
    sv = 2.0 * f["shiver"] * math.sin(t * 60)
    paste(frame, lay, cx - OX + sv, cy - OY)

def draw_ball(frame, t):
    p = ball_xy(t)
    if p is None: return
    x, y = p
    melt = seg(t, RATTLE[0], WHEE) if t < WHEE else 0.0
    r = 34 * (1 - 0.35 * melt)
    col = (255, 250, 238) if t >= LOOPF[0] else (238, 244, 255)
    d = ImageDraw.Draw(frame, "RGBA")
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,), outline=INK, width=5)
    d.ellipse((x - r * 0.55, y - r * 0.6, x - r * 0.1, y - r * 0.2), fill=(255, 255, 255, 230))
    if POP <= t < FALL:                                            # spinning speed marks
        k = seg(t, POP, FALL); vy = -1 if k < 0.5 else 1
        for j in range(3):
            yy = y - vy * (40 + j * 22); a = int(160 * (1 - abs(k - 0.5) * 1.6))
            if a > 0: d.line((x - 10 + j * 10, yy, x - 10 + j * 10, yy - vy * 26), fill=(240, 246, 255, a), width=5)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:
        st.update(mouth="o"); look_at(st, TIP[0], TIP[1])
    elif t < DODGE[1]:                                     # POK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.0)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, TX, TY)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, TX, TY)
    elif t < PEEK[0]:                                      # stares
        st.update(x=RX1, mouth="line"); look_at(st, TX - 40, TY - 20)
    elif t < POP:                                          # leans in to peek at the spout
        k = ease(seg(t, PEEK[0], PEEK[1]))
        st.update(x=RX1 + 15 * k, lean=0.28 * k, mouth="line", lookx=0.9, looky=0.1)
        if t >= MEGA[0]: st["mouth"] = "o"
    elif t < FALL:                                         # POP! hop back, eyes follow the ball up ... and down
        bx, by = ball_xy(t)
        kk = hop(st, t, POP, 0.5, 120, 0.12)
        st.update(x=lerp(RX1 + 15, RX1 - 10, ease(seg(t, POP, POP + 0.5))), lean=0.28 * (1 - ease(seg(t, POP, POP + 0.25))), mouth="o")
        if kk is not None: st["flame"] = 1.0 + 0.6 * math.sin(kk * math.pi)
        look_at(st, bx, by)
    elif t < TRY[0]:                                       # PLOP. deadpan
        st.update(x=RX1 - 10, mouth="line"); look_at(st, TIP[0], TIP[1])
        if t < FALL + 0.12: st["squash"] = 1 - 0.06 * math.sin(seg(t, FALL, FALL + 0.12) * math.pi)
        if DEAD <= t < DEAD + 0.35: st["blink"] = 1.0
        if t >= DEAD + 0.35: st.update(lookx=0.0, looky=0.1)        # a look to us
        if t >= DEAD + 0.75: look_at(st, TX, TY)
    elif t < SAD0:
        st.update(x=RX1 - 10, mouth="line"); look_at(st, TX, TY)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.4))
        st.update(x=RX1 - 10, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, TX, TY)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RX1 - 10, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX1 - 10
        if t < SHARE - 0.3:
            st.update(mouth="smile"); look_at(st, KNOB[0], KNOB[1])
        elif t < DROP0:                                    # THE SHARE ... rattle ... whistle ... flower
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.28 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))),
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            look_at(st, KNOB[0], KNOB[1])
            if t >= LIT0: st["mouth"] = "grin"
            if RATTLE[0] <= t < WHEE: st["mouth"] = "o"; look_at(st, TX, TY - 40)
            kk = hop(st, t, WHEE, 0.4, 50, 0.1)
            if kk is not None: st.update(mouth="o", flame=0.32 + 0.3 * math.sin(kk * math.pi))
            if t >= WHEE:
                if t < BLOOM0: look_at(st, lerp(TIP[0], FLOWER[0], seg(t, WHEE, BLOOM0)), lerp(TIP[1], FLOWER[1], seg(t, WHEE, BLOOM0)))
                else: look_at(st, FLOWER[0], FLOWER[1])
                if t >= WHEE + 0.5: st["mouth"] = "o" if t < BLOOM0 + 0.6 else "grin"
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
            if t >= LOOPF[0]:                              # a snowball from the sky ... PLOP
                p = ball_xy(t)
                if t < LOOPF[1] + 0.2: look_at(st, p[0], p[1]); st["mouth"] = "o"
                kk = hop(st, t, LOOPF[1], 0.4, 60, 0.1)
                if kk is not None: st["flame"] = 1.35 + 0.3 * math.sin(kk * math.pi)
                if t >= LOOPF[1] + 0.4: look_at(st, TX, TY); st["mouth"] = "grin"
                if t >= LOOPF[1] + 1.3: st.update(lookx=0.0, looky=0.1)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX1 - 10, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(FLOWER[0] + 120, ex, k) + math.sin(k * math.pi * 2) * 60, lerp(FLOWER[1] + 60, ey, k)

def fade_amt(t): return 1 - ease(seg(t, HFADE[0], HFADE[1]))

def petal_poly(cx, cy, a, L, Wd, off):
    pts = []
    for i in range(24):
        s = i / 24 * 2 * math.pi
        px, py = off + L / 2 + math.cos(s) * L / 2, math.sin(s) * Wd / 2
        pts.append((cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a)))
    return pts

PCOL = [(255, 186, 160), (255, 214, 140), (255, 196, 200), (255, 224, 160), (255, 180, 150), (255, 206, 180)]
SPARK = []
_r = random.Random(55)
for j in range(22):
    a = _r.uniform(0, 6.28); rr = _r.uniform(120, 330)
    SPARK.append((FLOWER[0] + math.cos(a) * rr, FLOWER[1] + math.sin(a) * rr * 0.9, _r.uniform(0, 6.28), _r.uniform(0.8, 1.3)))

def steam_path(k):
    """point along the steam column from the spout to the flower (k 0..1)"""
    p0, p2 = TIP, FLOWER; p1 = (TIP[0] - 160, TIP[1] - 300)
    return ((1 - k) ** 2 * p0[0] + 2 * (1 - k) * k * p1[0] + k * k * p2[0],
            (1 - k) ** 2 * p0[1] + 2 * (1 - k) * k * p1[1] + k * k * p2[1])

def draw_scene(frame, t, rs):
    a = fade_amt(t)
    if t >= WHEE and a > 0.01:                             # warm steam column (sways)
        reach = ease_out(seg(t, STEAM[0], STEAM[1]))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        n = 26
        for i in range(n):
            k = i / n * reach
            x, y = steam_path(k); x += math.sin(t * 3 + k * 9) * 20 * k
            r = 22 + 40 * k
            ld.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 226, int(120 * a * (1 - 0.4 * k))))
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))
    if t >= BLOOM0 and a > 0.01:                           # the flower blooms, petal by petal
        spin = (t - BLOOM0) * 0.12
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        crisp = []
        for i in range(6):
            g = ease_out(seg(t, BLOOM0 + i * PETAL_DT, BLOOM0 + i * PETAL_DT + 0.45))
            if g <= 0: continue
            ang = -math.pi / 2 + i / 6 * 2 * math.pi + spin
            poly = petal_poly(FLOWER[0], FLOWER[1], ang, 230 * g, 130 * g, 40 * g)
            ld.polygon(poly, fill=PCOL[i] + (int(150 * a),)); crisp.append((poly, PCOL[i]))
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))
        d = ImageDraw.Draw(frame, "RGBA")
        for poly, col in crisp:
            d.polygon(poly, fill=col + (int(170 * a),), outline=(255, 244, 220, int(255 * a)), width=6)
        cg = ease_out(seg(t, BLOOM1 - 0.3, BLOOM1 + 0.2))
        if cg > 0:
            add_glow(frame, FLOWER[0], FLOWER[1], int(560 * cg), (255, 200, 150), 0.32 * a * cg)
            d = ImageDraw.Draw(frame, "RGBA"); r = 54 * cg
            d.ellipse((FLOWER[0] - r, FLOWER[1] - r, FLOWER[0] + r, FLOWER[1] + r), fill=(255, 226, 130, int(255 * a)), outline=(255, 248, 225, int(255 * a)), width=6)
            for (x, y, ph, sp) in SPARK:
                tw = 0.6 + 0.4 * math.sin(t * 4 * sp + ph)
                d.polygon(star_poly(x, y, (6 + 4 * sp) * tw * cg, t * 0.7 + ph), fill=(255, 236, 170, int(230 * a)))
    if BLOOM1 <= t < BLOOM1 + 1.2:                         # a soft ring when it opens
        k = seg(t, BLOOM1, BLOOM1 + 1.2); r = lerp(200, 700, ease_out(k))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((FLOWER[0] - r, FLOWER[1] - r, FLOWER[0] + r, FLOWER[1] + r), outline=(255, 220, 180, int(150 * (1 - k))), width=18)
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    c = tea_state(t)
    draw_teapot(frame, t, c)
    draw_ball(frame, t)
    d = ImageDraw.Draw(frame, "RGBA")
    # puff marks at the plug while it pushes
    pushing = (t < DEFL) or (MEGA[0] <= t < POP) or (TRY[0] <= t < TRY[1]) or (RATTLE[0] <= t < WHEE) or (t >= LOOPF[1] + 0.3)
    if pushing:
        k = (t * 3.3) % 1.0
        for j in (-1, 0, 1):
            ang = -math.pi * 0.75 + j * 0.5
            r0, r1 = 34 + 10 * k, 34 + 30 * k
            d.line((TIP[0] + math.cos(ang) * r0, TIP[1] + math.sin(ang) * r0, TIP[0] + math.cos(ang) * r1, TIP[1] + math.sin(ang) * r1),
                   fill=(225, 232, 250, int(220 * (1 - k))), width=6)
    if TRY[0] <= t < TRY[1] + 0.4:                          # tiny cold pff from under the lid
        k = seg(t, TRY[0] + 0.25, TRY[1] + 0.4)
        if 0 < k < 1:
            x, y = TX + 50, TY - 140 * TS - 60 * k; r = 10 + 8 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 230, 250, int(180 * (1 - k))))
    if RATTLE[0] <= t < WHEE:                               # warm wisps under the lid
        for j in range(3):
            ph = (t * 1.8 + j * 0.33) % 1.0
            x = TX - 60 + j * 60 + math.sin(t * 5 + j) * 8; y = TY - 110 * TS - 90 * ph
            d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(255, 240, 226, int(170 * (1 - ph))))

def burst(d, x, y, k, big=1.0, col=(240, 246, 255)):
    for j in range(9):
        a = j / 9 * 6.283; dist = (30 + 110 * ease_out(k)) * big
        px = x + math.cos(a) * dist; py = y + math.sin(a) * dist * 0.8 + 90 * k * k; r = (11 - 5 * k) * big ** 0.5
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(240 * (1 - k)),))

def bump_mark(d, x, y, k, big=1.0):
    for j in range(8):
        a = j / 8 * 6.283; r0, r1 = (60 + 20 * k) * big, (80 + 50 * k) * big
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1),
               fill=(225, 230, 248, int(230 * (1 - k))), width=6)

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    if BIGPUFF <= t < BIGPUFF + 0.4: bump_mark(d, KNOB[0], KNOB[1] - 40, seg(t, BIGPUFF, BIGPUFF + 0.4), 0.6)
    if POP <= t < POP + 0.4: bump_mark(d, TIP[0], TIP[1], seg(t, POP, POP + 0.4), 0.9)
    if FALL <= t < FALL + 0.4: burst(d, TIP[0], TIP[1] - 10, seg(t, FALL, FALL + 0.4), 0.7)
    if LOOPF[1] <= t < LOOPF[1] + 0.4: burst(d, TIP[0], TIP[1] - 10, seg(t, LOOPF[1], LOOPF[1] + 0.4), 0.7, (255, 244, 225))
    if WHEE <= t < WHEE + 0.5:                              # the plug melts into warm drops
        burst(d, TIP[0], TIP[1], seg(t, WHEE, WHEE + 0.5), 1.0, (200, 226, 255)); bump_mark(d, TIP[0], TIP[1], seg(t, WHEE, WHEE + 0.4), 0.8)
    if WHEE <= t < BLOOM1:                                  # music notes of the whistle
        d = ImageDraw.Draw(frame, "RGBA")
        for j in range(3):
            ph = ((t - WHEE) * 0.9 + j * 0.33) % 1.0
            x = TIP[0] - 60 - 90 * ph + math.sin(ph * 9 + j) * 20; y = TIP[1] - 30 - 260 * ph
            al = int(230 * math.sin(ph * math.pi))
            d.ellipse((x - 11, y - 8, x + 11, y + 8), fill=(255, 236, 190, al))
            d.line((x + 9, y, x + 9, y - 40), fill=(255, 236, 190, al), width=5)
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the lid knob
        fx, fy = flame_tip(rs); ex, ey = KNOB
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        k = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:                          # one petal floats down into his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 200, 150), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(petal_poly(x - 25, y, math.sin(t * 4) * 0.6, 50, 28, 0), fill=(255, 196, 170, 255), outline=(255, 245, 225, 255))
    if FWOOM <= t < FWOOM + 1.6:                           # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=(255, 220, 130, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
SHAKES = [BIGPUFF, POP, FALL, WHEE, LOOPF[1]]

def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1500, 900, 1.5), (2.3, 1480, 900, 1.45), (3.0, 1480, 800, 1.2), (4.2, 1480, 880, 1.4), (8.8, 1480, 880, 1.35),
        (9.8, 1480, 700, 1.0), (13.0, 1480, 700, 1.0), (13.8, 1460, 860, 1.35), (16.0, 1470, 860, 1.35), (16.4, 1480, 760, 1.15),
        (17.2, 1490, 870, 1.4), (19.0, 1500, 880, 1.45)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1500, 860, 1.2), (4.2, 1500, 860, 1.2), (8.8, 1500, 850, 1.15), (9.8, 1500, 720, 1.0), (13.0, 1500, 720, 1.0),
        (13.8, 1500, 850, 1.12), (19.0, 1500, 860, 1.2)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.3, [57, 60, 64], 45), (2.3, 4.2, [55, 59, 62], 43), (4.2, 5.75, [53, 57, 60], 41),
        (5.75, 6.3, [50, 53, 57], 38), (6.3, 6.9, [53, 56, 60], 41), (6.9, 9.0, [55, 59, 62, 65], 43),
        (9.0, 10.0, [53, 57, 60, 64], 41), (10.0, 18.8, [60, 64, 67, 71], 48)])
    def pff(t0, g=0.05, p=0.4):
        snd.add(snd.noise(0.10, 900, 2600, lambda x: np.sin(np.clip(x / 0.10, 0, 1) * math.pi) * 0.5), t0, g, p)
    def rattle(t0, dur, g=0.03, p=0.4):
        n = int(dur / 0.07)
        for i in range(n): snd.add(snd.tok(1300 + 150 * (i % 2), 0.03), t0 + i * 0.07, g, p)
    def plop(t0, g=0.09, p=0.3):
        snd.add(snd.boing(620, 240, 0.22), t0, g, p); snd.add(snd.tok(500, 0.05), t0, g * 0.6, p)
    # hook: puffing at the plug, the lid rattles, POK
    for i in range(4): pff(0.0 + i * 0.11, 0.06)
    rattle(0.0, 0.45, 0.025)
    snd.add(snd.tok(700, 0.06), BIGPUFF, 0.12, 0.4); snd.add(snd.tok(1050, 0.05), BIGPUFF + 0.3, 0.08, 0.4)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    for i in range(6): pff(0.9 + i * 0.18, 0.04)
    snd.play(THEME, 1.1, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    snd.add(snd.noise(0.4, 600, 300, lambda x: np.clip(1 - x / 0.4, 0, 1) * 0.4), DEFL, 0.04, 0.3)   # deflate
    # joke: peek ... mega puff ... POP ... whee up ... down ... PLOP
    snd.add(snd.noise(0.3, 500, 2500, lambda x: np.clip(x / 0.3, 0, 1) * 0.5), MEGA[0], 0.05, 0.3); rattle(MEGA[0], 0.3, 0.035)
    snd.add(snd.boing(200, 900, 0.25), POP, 0.12, 0.3); snd.add(snd.thump(), POP, 0.06, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), POP + 0.03, 0.07, -0.1)
    snd.add(snd.boing(500, 1500, 0.55), POP + 0.1, 0.04, 0.2)                    # up ...
    snd.add(snd.boing(1500, 500, 0.6), POP + 0.6, 0.04, 0.2)                     # ... and down
    plop(FALL, 0.11)
    snd.add(snd.tok(1200, 0.04), DEAD, 0.04, -0.2)                               # blink
    for i in range(2): pff(TRY[0] + 0.2 + i * 0.35, 0.025)
    for i in range(4): snd.add(snd.tok(1600 + 150 * (i % 2), 0.03), TRY[1] + i * 0.08, 0.025, 0.3)   # shiver
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... warm ... rattle ... WHEEE
    snd.share_ting(SHARE)
    for i, m in enumerate([72, 76, 79]): snd.add(snd.musicbox(m, 2.0, 2.0), LIT0 + 0.1 + i * 0.12, 0.06, 0.2)
    rattle(RATTLE[0], 1.0, 0.03)
    snd.add(snd.noise(1.0, 400, 2000, lambda x: np.clip(x / 1.0, 0, 1) * 0.4), RATTLE[0], 0.04, 0.3)
    snd.add(snd.boing(300, 1200, 0.2), WHEE, 0.09, 0.3)
    for i, m in enumerate([84, 86, 88, 91, 93, 96]): snd.add(snd.musicbox(m, 0.8, 4), WHEE + 0.05 + i * 0.12, 0.06, 0.3)   # the whistle song
    snd.add(snd.noise(1.0, 3000, 5000, lambda x: np.sin(np.clip(x / 1.0, 0, 1) * math.pi) * 0.3), WHEE, 0.03, 0.2)
    # PEAK: the flower blooms, a note per petal
    snd.play(THEME_B, BLOOM0 - 0.1, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 76, 79, 84, 88, 91]): snd.add(snd.musicbox(m, 2.0, 2.0), BLOOM0 + i * PETAL_DT, 0.06, -0.5 + i * 0.2)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), BLOOM1 + i * 0.07, 0.07, -0.4 + i * 0.16)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.12, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.35, 0.05, 0.4)
    # loop: a snowball from the sky - PLOP - puffing like frame 0, giggling
    snd.add(snd.boing(1400, 500, 0.55), LOOPF[0], 0.04, 0.2)
    plop(LOOPF[1], 0.11)
    for i in range(5): pff(LOOPF[1] + 0.35 + i * 0.12, 0.04)
    for i in range(4): snd.add(snd.tok(1500 + 200 * (i % 2), 0.03), LOOPF[1] + 0.5 + i * 0.09, 0.035, 0.3)   # giggle
    for i, m in enumerate([84, 88, 91]): snd.add(snd.musicbox(m, 1.6, 2.4), LOOPF[1] + 0.9 + i * 0.1, 0.05, 0.2)
    snd.ambience()
    snd.title_music()
