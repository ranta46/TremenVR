"""Episode 54 "Upside Down in the Snow"
Beat: frame 0 -> a little wooden sled is stuck NOSE-FIRST in a snow pile next to Ranta, tail up, wiggling and kicking
      snow (fwff fwff). FWUMP - a big wiggle, snow flies, Ranta hops back.
      -> Ranta comes close and stares. The sled gives a small sad wiggle.
      -> JOKE: Ranta nudges it - rattle, nothing. Nudges harder - POP! the sled shoots out backwards, flips in the air,
         and lands right under Ranta, who is in mid-hop: suddenly he is SITTING ON THE SLED. It slides away with him -
         sshhh - and stops (creak). Both shiver; Ranta jiggles on top. He hops off.
      -> the sled tries to slide: creak, creak - the runners are frozen -> sad (blue flame) -> idea
      -> THE SHARE: flame to the sled's front curl, a spark jumps (ting-ting) -> warm red wood, gold runners, icicles drip
      -> PEAK (new): the sled zooms across the roof (Ranta hops as it passes under him), uses the snow pile as a ramp,
         and flies up into the sky, drawing ONE BIG GLOWING HEART with its trail
      -> a little heart floats down into Ranta's flame -> 1.35 -> sled lands beside him -> face front, grin, both hop
      -> loop: the sled zooms again (hop!), and dives nose-first into the snow pile - FWUMP - tail wiggling like frame 0
Changes vs ep51-53: first image (stuck upside down in snow, kicking; not frozen in ice / lying on its side / bouncing
in), partner type (winter toy-vehicle; ep51 toy, ep52 decoration, ep53 food), title form (place phrase "Upside Down in
the Snow"), peak (the partner's trail draws one big heart; not a gold ring, rows of stars, becoming the moon).
Refs: USE NEXT 1 (one tiny joke: surprise sled ride), 2 (frame 0 reads in one second: stuck nose-first, kicking),
3 (loop: dives back into the pile like frame 0).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 54
EP_TITLE = "Upside Down in the Snow"
SYNOPSIS = "A little sled is stuck upside down in the snow. Ranta tries to help, and gets a surprise ride! Then Ranta shares a spark, and the sled flies up and draws a big heart in the sky."
STORY = 19.6
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (3.3, 6.2, "Surprise ride!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 12.7
EGG_POS = (1830, GROUND - 2)

def stars(): return base_stars(seed=545)

SS = 1.6                                    # sled scale
GY = GROUND - 52 * SS                       # sled center y when on the ground
SEAT = GROUND - 34 * SS - 52 * SS + 4       # Ranta's feet when sitting on the plank
PX = 1720                                   # snow pile
BC = (1630, GROUND - 215); BROT = -60       # buried pose (nose in the pile)
RX0, RXB, RX1, RXP, RXR = 1310, 1270, 1350, 1390, 1600
SX = 1260                                   # sled rest x
HEART = (1440, GROUND - 880); HS = 17

WIG_BIG = 0.5
DODGE = (0.5, 1.0)
WALK1 = (1.2, 1.6)
SADWIG = (2.05, 2.35)
P1 = (2.4, 2.6, 3.0)
P2 = (3.05, 3.28, 3.38)                      # wind up, lunge, contact
POP = 3.4
LANDA = 3.95
STOP = 4.6
HOPOFF = (5.1, 5.55)
TRY = (5.75, 6.35)
SAD0, IDEA0 = 6.5, 7.05
SHARE = 7.6
LIT0 = 7.9
HAPPY = (8.6, 9.0)
ZOOM = (9.3, 9.75)
LAUNCH = (9.75, 10.25)
TRACE = (10.25, 12.6)
LAND = (12.65, 13.4)
DROP0, FWOOM = 13.35, 14.1
FRONT = 14.6
JOY = (15.1, 15.8)
HFADE = (16.0, 17.0)
DESC = (16.5, 16.9, 17.25)                   # zoom, dive, FWUMP
HOPZ1 = (9.52, 9.98)
HOPZ2 = (16.66, 17.06)

BODY_C, BODY_W = (128, 146, 196), (214, 74, 62)
RUN_C, RUN_W = (104, 116, 160), (246, 196, 92)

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

def bez(p0, p1, p2, k):
    return ((1 - k) ** 2 * p0[0] + 2 * (1 - k) * k * p1[0] + k * k * p2[0],
            (1 - k) ** 2 * p0[1] + 2 * (1 - k) * k * p1[1] + k * k * p2[1])

def heart_xy(u):
    x = 16 * math.sin(u) ** 3
    y = 13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)
    return HEART[0] + x * HS, HEART[1] - y * HS

TIP = heart_xy(math.pi)
def heart_u(t): return math.pi + 2 * math.pi * ease(seg(t, TRACE[0], TRACE[1]))

def pile_h(x):
    q = (x - PX) / 150
    return 120 * math.sqrt(max(0.0, 1 - q * q))

# ---------------------------------------------------------------- sled path
def sled_pos(t):
    """center (x, y) and a 'free' flag (rotation follows velocity)"""
    if t < POP: return BC[0], BC[1], False
    if t < LANDA:
        k = seg(t, POP, LANDA)
        return lerp(BC[0], RXP - 10, k), lerp(BC[1], GY, k) - math.sin(k * math.pi) * 260, False
    if t < STOP: return lerp(RXP - 10, SX, ease_out(seg(t, LANDA, STOP))), GY, False
    if t < ZOOM[0]: return SX, GY, False
    if t < ZOOM[1]:
        x = lerp(SX, PX - 80, ease_in(seg(t, ZOOM[0], ZOOM[1])))
        return x, GY - 0.85 * pile_h(x + 60), True
    if t < LAUNCH[1]:
        x0 = PX - 80; p0 = (x0, GY - 0.85 * pile_h(x0 + 60))
        x, y = bez(p0, (1900, GROUND - 640), TIP, ease_out(seg(t, LAUNCH[0], LAUNCH[1])) * 0.6 + seg(t, LAUNCH[0], LAUNCH[1]) * 0.4)
        return x, y, True
    if t < TRACE[1]:
        x, y = heart_xy(heart_u(t)); return x, y, True
    if t < LAND[1]:
        x, y = bez(TIP, (1050, GROUND - 520), (SX, GY), ease(seg(t, LAND[0], LAND[1]))); return x, y, True
    if t < DESC[0]: return SX, GY, False
    if t < DESC[1]:
        x = lerp(SX, PX - 140, ease_in(seg(t, DESC[0], DESC[1]))); return x, GY - 0.5 * pile_h(x + 100), True
    if t < DESC[2]:
        k = seg(t, DESC[1], DESC[2])
        x0 = PX - 140; y0 = GY - 0.5 * pile_h(x0 + 100)
        return lerp(x0, BC[0], k), lerp(y0, BC[1], k) - math.sin(k * math.pi) * 150, False
    return BC[0], BC[1], False

def sled_state(t):
    f = dict(eyes="closed", mouth="sad", lx=0.0, ly=0.0, shiver=1.0, cheek=0.0)
    x, y, free = sled_pos(t)
    c = dict(x=x, y=y, rot=0.0, flip=False, warm=warm_of(t), f=f, buried=False, sqy=1.0)
    if free:                                                       # face along the motion
        x2, y2, _ = sled_pos(t + 0.02); dx, dy = x2 - x, y2 - y
        if abs(dx) + abs(dy) > 0.5:
            if dx >= 0: c["rot"] = math.degrees(math.atan2(-dy, dx))
            else: c.update(flip=True, rot=-math.degrees(math.atan2(-dy, -dx)))
        f.update(eyes="happy", mouth="grin" if t >= SHARE else "o", shiver=0.0, cheek=1.0)
    if t < POP:                                                    # stuck nose-first, kicking
        c["buried"] = True
        w = 0.0
        if t < 1.8: w = 7 * math.sin(t * 24) * (0.5 + 0.5 * abs(math.sin(t * 3.2)))
        if WIG_BIG <= t < WIG_BIG + 0.35: w = 14 * math.sin(seg(t, WIG_BIG, WIG_BIG + 0.35) * math.pi * 5)
        if SADWIG[0] <= t < SADWIG[1]: w = 3 * math.sin(t * 30)
        if P1[1] <= t < P1[2]: w = 9 * math.sin(t * 40) * (1 - seg(t, P1[1], P1[2]))
        if P2[2] <= t: w = 10 * math.sin(t * 50)
        c["rot"] = BROT + w
        f.update(eyes="closed" if t < 1.8 else "open", mouth="o" if t < 1.8 else "sad", lx=-0.6, ly=0.4)
        if P1[1] <= t < P1[2]: f.update(eyes="closed", mouth="o")
    elif t < LANDA:                                                # POP: flips out backwards
        k = seg(t, POP, LANDA)
        c["rot"] = lerp(BROT, 360, ease_out(k)); f.update(eyes="open", mouth="o")
    elif t < ZOOM[0]:
        f.update(eyes="open", mouth="o", lx=0.4, ly=-0.9)          # looks up at Ranta on top
        if LANDA <= t < LANDA + 0.12: c["sqy"] = 0.88
        if t >= STOP: f.update(mouth="sad", lx=0.4, ly=-0.6)
        if t >= HOPOFF[1]: f.update(lx=0.8, ly=-0.3)
        if TRY[0] <= t < TRY[1]:                                   # tries to slide: rocks, does not move
            k = seg(t, TRY[0], TRY[1]); c["rot"] = 4 * math.sin(k * math.pi * 4); c["x"] += 8 * math.sin(k * math.pi * 4)
            f.update(eyes="closed", mouth="line")
        if t >= TRY[1]: f.update(eyes="open", mouth="sad", lx=0.6, ly=0.3)
        if t >= SHARE:
            w = c["warm"]; f.update(shiver=max(0.0, 1 - 2 * w), mouth="o", eyes="open", lx=0.8, ly=-0.6)
            if t >= LIT0 + 0.4: f.update(eyes="happy", mouth="grin", cheek=1.0)
            if HAPPY[0] <= t < HAPPY[1]:
                k = seg(t, HAPPY[0], HAPPY[1]); c["y"] -= math.sin(k * math.pi) * 60; c["rot"] = 8 * math.sin(k * math.pi)
    elif t < LAND[1]:
        pass
    elif t < DESC[0]:
        f.update(eyes="happy", mouth="grin", shiver=0.0, cheek=1.0)
        if LAND[1] <= t < LAND[1] + 0.12: c["sqy"] = 0.86
        for h0 in JOY:
            if h0 <= t < h0 + 0.7:
                k = seg(t, h0, h0 + 0.7); c["y"] -= math.sin(k * math.pi) * 80; c["rot"] = 6 * math.sin(k * math.pi * 2)
        if t >= JOY[1] + 0.7: f.update(eyes="open", lx=0.8, ly=-0.3)
    elif t < DESC[2]:
        k = seg(t, DESC[1], DESC[2])
        if t >= DESC[1]: c["rot"] = lerp(0, BROT, ease(k))
        f.update(eyes="happy", mouth="grin", shiver=0.0, cheek=1.0)
    else:                                                          # loop: stuck again, giggling, kicking
        c["buried"] = True
        k = seg(t, DESC[2], DESC[2] + 0.4)
        c["rot"] = BROT + 9 * math.sin(t * 22) * (0.4 + 0.6 * abs(math.sin(t * 2.6))) + 10 * math.sin(k * math.pi * 3) * (1 - k)
        f.update(eyes="happy", mouth="grin", shiver=0.0, cheek=1.0, lx=-0.6, ly=0.4)
    return c

# ---------------------------------------------------------------- sled drawing
LW, LH, OX, OY = 640, 640, 320, 320

def draw_sled(frame, t, c):
    warm, f = c["warm"], c["f"]
    if warm > 0.02:
        add_glow(frame, c["x"], c["y"], int(210 + 60 * warm), (255, 200, 140), 0.4 * warm)
    lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    s, sqy = SS, c["sqy"]
    X = lambda v: OX + v * s
    Y = lambda v: OY + v * s * sqy
    body = mix(BODY_C, BODY_W, warm); run = mix(RUN_C, RUN_W, warm)
    # struts + runner with a front curl
    def runner(dx, dy, col):
        pts = [(X(-138 + dx), Y(48 + dy)), (X(104 + dx), Y(48 + dy))]
        for j in range(15):
            a = math.pi / 2 - j / 14 * math.pi * 1.3
            pts.append((X(104 + dx + 40 * math.cos(a)), Y(8 + dy + 40 * math.sin(a))))
        d.line(pts, fill=INK, width=int(17 * s), joint="curve")
        d.line(pts, fill=col + (255,), width=int(9 * s), joint="curve")
        d.ellipse((X(-146 + dx), Y(41 + dy), X(-132 + dx), Y(55 + dy)), fill=INK)
    runner(14, -8, mix(run, (40, 30, 50), 0.35))                  # back runner
    for sx in (-88, 62):
        d.line((X(sx), Y(10), X(sx), Y(46)), fill=INK, width=int(9 * s))
    runner(0, 0, run)
    # plank
    d.rounded_rectangle((X(-140), Y(-34), X(108), Y(16)), radius=int(16 * s), fill=body + (255,), outline=INK, width=int(7 * s))
    d.line((X(-118), Y(-22), X(-70), Y(-22)), fill=(255, 255, 255, 90), width=int(5 * s))
    d.line((X(30), Y(6), X(90), Y(6)), fill=mix((120, 130, 170), (160, 40, 40), warm) + (140,), width=int(4 * s))
    # face
    fs = 1.0 * s
    lx, ly = f["lx"] * 5 * fs, f["ly"] * 4 * fs
    bl = blink_at(t, [2.9, 6.9, 11.0, 14.9, 18.6])
    ey = Y(-12)
    for sd in (-1, 1):
        ex = X(-30) + sd * 24 * fs + lx
        e = f["eyes"]
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 7 * fs, ey + ly - 10 * fs, ex + 7 * fs, ey + ly + 10 * fs), fill=(40, 22, 30, 255))
            d.ellipse((ex - 4 * fs, ey + ly - 7 * fs, ex + 1, ey + ly - 2 * fs), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 9 * fs, ey - 4 * fs, ex + 9 * fs, ey + 12 * fs), 200, 340, fill=INK, width=int(5 * fs))
        else:
            d.arc((ex - 9 * fs, ey - 9 * fs, ex + 9 * fs, ey + 4 * fs), 20, 160, fill=INK, width=int(5 * fs))
        cr = (9 + 3 * f["cheek"]) * fs
        cxk, cyk = X(-30) + sd * 44 * fs, Y(2)
        d.ellipse((cxk - cr, cyk - cr * 0.55, cxk + cr, cyk + cr * 0.55), fill=mix((180, 150, 200), (255, 170, 150), warm) + (210,))
    mx, my = X(-30) + lx * 0.6, Y(3)
    m = f["mouth"]
    if m == "smile": d.arc((mx - 9 * fs, my - 6 * fs, mx + 9 * fs, my + 6 * fs), 20, 160, fill=INK, width=int(4 * fs))
    elif m == "grin": d.chord((mx - 10 * fs, my - 5 * fs, mx + 10 * fs, my + 9 * fs), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "o": d.ellipse((mx - 5 * fs, my - 2 * fs, mx + 5 * fs, my + 9 * fs), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "line": d.line((mx - 7 * fs, my + 2, mx + 7 * fs, my + 2), fill=INK, width=4)
    else: d.arc((mx - 8 * fs, my, mx + 8 * fs, my + 11 * fs), 205, 335, fill=INK, width=4)
    if warm < 0.5:                                                  # frost + icicles on the runner
        fa = int(235 * (1 - warm / 0.5))
        for fx, fy, rr in ((-110, -16, 6), (70, -14, 5), (95, 8, 6), (-60, 10, 5), (20, -18, 5)):
            d.ellipse((X(fx) - rr, Y(fy) - rr, X(fx) + rr, Y(fy) + rr), fill=(236, 246, 255, fa))
        for ix in (-110, -40, 30, 90):
            d.polygon([(X(ix - 7), Y(52)), (X(ix + 7), Y(52)), (X(ix), Y(68))], fill=(226, 240, 255, fa))
    if c["flip"]: lay = ImageOps.mirror(lay)
    if abs(c["rot"]) > 0.3:
        lay = lay.rotate(c["rot"], resample=Image.BICUBIC, center=(OX, OY))
    sv = 2.2 * f["shiver"] * math.sin(t * 60)
    paste(frame, lay, c["x"] - OX + sv, c["y"] - OY)

def draw_pile(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    d.chord((PX - 150, GROUND - 120, PX + 150, GROUND + 120), 180, 360, fill=(232, 240, 255, 255), outline=INK, width=6)
    d.chord((PX - 130, GROUND - 50, PX + 140, GROUND + 50), 180, 360, fill=(200, 212, 240, 160))
    d.ellipse((PX - 95, GROUND - 95, PX - 50, GROUND - 78), fill=(255, 255, 255, 200))

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:
        st.update(mouth="line" if t < 0.2 else "o"); look_at(st, BC[0] - 40, BC[1] - 80)
    elif t < DODGE[1]:                                     # FWUMP - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.2)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, BC[0], BC[1])
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, BC[0], BC[1])
    elif t < P1[0]:                                        # stares
        st.update(x=RX1, mouth="line"); look_at(st, BC[0] - 30, BC[1] - 40)
        if t > SADWIG[0]: st["lean"] = 0.08 * ease(seg(t, SADWIG[0], SADWIG[0] + 0.2))
    elif t < P2[0]:                                        # nudge 1: rattle, nothing
        if t < P1[1]:
            k = ease(seg(t, P1[0], P1[1])); st.update(x=lerp(RX1, RX1 + 20, k), lean=0.26 * k, mouth="smile", lookx=0.9, looky=0.1)
        else:
            k = seg(t, P1[1], P1[2])
            st.update(x=lerp(RX1 + 20, RX1, ease(k)), lean=0.26 * (1 - ease(k)), mouth="o", lookx=0.9, looky=0.0)
            if t >= P1[2]: st.update(mouth="line", lean=0.0, x=RX1)
    elif t < POP:                                          # nudge 2, harder
        if t < P2[1]:
            k = ease(seg(t, P2[0], P2[1])); st.update(x=lerp(RX1, RX1 - 25, k), lean=-0.12 * k, mouth="line", lookx=0.9, looky=0.1)
        else:
            k = ease_in(seg(t, P2[1], P2[2])); st.update(x=lerp(RX1 - 25, RXP, k), lean=lerp(-0.12, 0.34, k), mouth="line", lookx=0.9, looky=0.1)
    elif t < LANDA:                                        # POP! surprise hop ... lands ON the sled
        k = seg(t, POP, LANDA)
        st.update(x=RXP, y=lerp(GROUND, SEAT, k) - math.sin(k * math.pi) * 170, mouth="o", lean=0.3 * (1 - ease(seg(t, POP, POP + 0.25))),
                  flame=1.0 + 0.6 * math.sin(k * math.pi), squash=1 + 0.1 * math.sin(k * math.pi * 2))
        c = sled_state(t); look_at(st, c["x"], c["y"] + 200)
    elif t < HOPOFF[0]:                                    # riding: slides away, stops, shivers
        c = sled_state(t)
        st.update(x=c["x"] + 10, y=SEAT, mouth="o", lookx=0.0, looky=-0.3)
        if t < LANDA + 0.2: st["squash"] = 1 - 0.14 * math.sin(seg(t, LANDA, LANDA + 0.2) * math.pi)
        if t < STOP: st["lean"] = -0.12 * math.sin(seg(t, LANDA, STOP) * math.pi)       # pushed back by the ride
        else:
            k = seg(t, STOP, STOP + 0.25); st["lean"] = 0.10 * math.sin(k * math.pi)       # stop: tips forward
            st.update(lookx=0.0, looky=0.9, mouth="o")                                     # looks down at the sled
            st["x"] += 3 * math.sin(t * 60) * (t > STOP + 0.15)                            # jiggles with its shiver
            if t > STOP + 0.25: st.update(blink=0.0)
    elif t < HOPOFF[1]:
        k = seg(t, HOPOFF[0], HOPOFF[1])
        st.update(x=lerp(SX + 10, RXR, ease(k)), y=lerp(SEAT, GROUND, k) - math.sin(k * math.pi) * 110, mouth="o",
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=-0.6, looky=0.3)
    elif t < SAD0:
        st.update(x=RXR, mouth="line"); look_at(st, SX, GY)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.5))
        st.update(x=RXR, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, SX, GY)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RXR, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RXR
        if t < SHARE - 0.3:
            st.update(mouth="smile", lookx=-0.8, looky=0.2)
        elif t < DROP0:                                    # THE SHARE ... warm ... zoom ... heart
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=-0.28 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))), lookx=-0.9, looky=0.2,
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            if t >= LIT0: st["mouth"] = "grin"
            if t >= ZOOM[0]:
                c = sled_state(t); look_at(st, c["x"], c["y"] - 60)
                st["mouth"] = "o" if t < TRACE[0] + 0.4 else "grin"
            kk = hop(st, t, HOPZ1[0], HOPZ1[1] - HOPZ1[0], 210, 0.12)
            if kk is not None: st.update(mouth="o", flame=0.32 + 0.4 * math.sin(kk * math.pi))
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
            if t >= DESC[0]:                               # it zooms again - hop! - and dives into the pile
                c = sled_state(t)
                if t < DESC[2] + 0.3: look_at(st, c["x"], c["y"] - 60); st["mouth"] = "o"
                else: st.update(lookx=0.8 if t < DESC[2] + 1.2 else 0.0, looky=0.15, mouth="grin")
                kk = hop(st, t, HOPZ2[0], HOPZ2[1] - HOPZ2[0], 210, 0.12)
                if kk is not None: st.update(mouth="o", x=lerp(RXR, 1330, ease(kk)))
                elif t >= HOPZ2[1]: st["x"] = 1330
                if t >= DESC[2] + 0.3: look_at(st, BC[0], BC[1]); st["mouth"] = "grin"
                if t >= DESC[2] + 1.3: st.update(lookx=0.0, looky=0.1)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
HEART_PTS = [heart_xy(math.pi + 2 * math.pi * i / 240) for i in range(241)]
SPARKS = []
_r = random.Random(54)
for j in range(24):
    i = _r.randrange(240); hx, hy = HEART_PTS[i]
    SPARKS.append((hx + _r.uniform(-40, 40), hy + _r.uniform(-40, 40), _r.uniform(0, 6.28), _r.uniform(0.8, 1.3), i / 240))

def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RXR, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(HEART[0], ex, k) + math.sin(k * math.pi * 2) * 60, lerp(HEART[1] - 40, ey, k)

def heart_amt(t):
    return 1 - ease(seg(t, HFADE[0], HFADE[1]))

def small_heart(cx, cy, r):
    return [(cx + 16 * math.sin(u) ** 3 * r / 16, cy - (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) * r / 16)
            for u in [i / 30 * 2 * math.pi for i in range(30)]]

def draw_scene(frame, t, rs):
    # heart trail in the sky
    if t >= TRACE[0] and heart_amt(t) > 0.01:
        a = heart_amt(t)
        n = int(240 * ease(seg(t, TRACE[0], TRACE[1]))) + 1
        pts = HEART_PTS[:max(2, n)]
        full = t >= TRACE[1]
        pulse = 0.5 + 0.5 * math.sin((t - TRACE[1]) * 5) if full else 0.0
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        if full:
            ld.polygon(HEART_PTS, fill=(255, 190, 150, int((40 + 20 * pulse) * a)))
        ld.line(pts, fill=(255, 200, 120, int(200 * a)), width=34, joint="curve")
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(frame, "RGBA")
        d.line(pts, fill=(255, 238, 190, int(255 * a)), width=10, joint="curve")
        if full:
            add_glow(frame, HEART[0], HEART[1] - 60, 520, (255, 190, 150), (0.25 + 0.1 * pulse) * a)
            d = ImageDraw.Draw(frame, "RGBA")
            for (x, y, ph, sp, pos) in SPARKS:
                tw = 0.6 + 0.4 * math.sin(t * 4 * sp + ph)
                d.polygon(star_poly(x, y, (6 + 4 * sp) * tw, t * 0.7 + ph), fill=(255, 236, 170, int(230 * a)))
    if TRACE[1] <= t < TRACE[1] + 1.2:                     # the heart closes: a soft ring
        k = seg(t, TRACE[1], TRACE[1] + 1.2); r = lerp(200, 640, ease_out(k))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((HEART[0] - r, HEART[1] - 60 - r, HEART[0] + r, HEART[1] - 60 + r), outline=(255, 220, 180, int(150 * (1 - k))), width=18)
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    c = sled_state(t)
    if c["buried"]:
        draw_sled(frame, t, c); draw_pile(frame, t)
    else:
        draw_pile(frame, t); draw_sled(frame, t, c)
    d = ImageDraw.Draw(frame, "RGBA")
    if t < POP and (t < 1.8 or WIG_BIG <= t < WIG_BIG + 0.5):     # kicked snow
        for j in range(4):
            ph = (t * 2.2 + j * 0.25) % 1.0
            x = BC[0] - 60 - 40 * j + 30 * ph; y = BC[1] - 40 - 120 * ph + 160 * ph * ph
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(240, 246, 255, int(230 * (1 - ph))))
    if t >= DESC[2]:                                          # giggly kicked snow in the loop
        for j in range(3):
            ph = (t * 2.0 + j * 0.33) % 1.0
            x = BC[0] - 70 - 40 * j + 30 * ph; y = BC[1] - 40 - 110 * ph + 150 * ph * ph
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(255, 244, 225, int(220 * (1 - ph))))
    if WIG_BIG <= t < WIG_BIG + 0.45: snow_burst(d, PX - 40, GROUND - 140, seg(t, WIG_BIG, WIG_BIG + 0.45))
    if POP <= t < POP + 0.5: snow_burst(d, PX - 50, GROUND - 130, seg(t, POP, POP + 0.5), 1.4)
    if DESC[2] <= t < DESC[2] + 0.5: snow_burst(d, PX - 30, GROUND - 140, seg(t, DESC[2], DESC[2] + 0.5), 1.3, warm=True)
    for tl in (LANDA, LAND[1]):
        if tl <= t < tl + 0.4: puff(d, sled_state(tl)["x"], GROUND, seg(t, tl, tl + 0.4), 150, 6)
    if LANDA <= t < STOP:                                     # sliding streaks
        k = seg(t, LANDA, STOP)
        for j in range(3):
            y = GROUND - 10 - j * 22; x = c["x"] + 180 + j * 20
            d.line((x, y, x + 90 * (1 - k), y), fill=(240, 246, 255, int(200 * (1 - k))), width=5)
    if TRY[0] <= t < TRY[1]:                                  # creak marks
        k = (t - TRY[0]) % 0.3 / 0.3
        tonk_mark(d, SX - 40, GROUND - 60, k, 0.6)

def snow_burst(d, x, y, k, big=1.0, warm=False):
    col = (255, 240, 220) if warm else (240, 246, 255)
    for j in range(9):
        a = -math.pi * (0.1 + 0.8 * j / 8); dist = (60 + 160 * ease_out(k)) * big
        px = x + math.cos(a) * dist; py = y + math.sin(a) * dist * 0.8 + 120 * k * k; r = (14 - 6 * k) * big ** 0.5
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(240 * (1 - k)),))

def puff(d, x, y, k, spread=110, n=6, warm=False):
    col = (255, 236, 200) if warm else (240, 246, 255)
    for j in range(n):
        a = -math.pi * (0.05 + 0.9 * j / (n - 1)); dist = spread + 60 * ease_out(k)
        px = x + math.cos(a) * dist; py = y - 10 + math.sin(a) * 30 * ease_out(k); r = 8 * (1 - k)
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(220 * (1 - k)),))

def tonk_mark(d, x, y, k, big=1.0):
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

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    if P1[1] <= t < P1[1] + 0.35: bump_mark(d, 1520, GROUND - 220, seg(t, P1[1], P1[1] + 0.35), 0.6)
    if POP <= t < POP + 0.4: bump_mark(d, BC[0] - 60, BC[1] - 40, seg(t, POP, POP + 0.4), 1.4)
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the sled's front curl
        fx, fy = flame_tip(rs); ex, ey = SX + 140 * SS, GY - 20
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        k = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if LIT0 <= t < LIT0 + 1.0:                             # icicles drip away
        k = seg(t, LIT0, LIT0 + 1.0); d = ImageDraw.Draw(frame, "RGBA")
        for ix in (-110, -40, 30, 90):
            x = SX + ix * SS; y = GY + 70 * SS + 90 * k * k
            d.ellipse((x - 5, y - 7, x + 5, y + 7), fill=(200, 226, 255, int(220 * (1 - k))))
    if ZOOM[0] <= t < TRACE[1] or LAND[0] <= t < LAND[1] or DESC[0] <= t < DESC[2]:   # speed sparkle behind the sled
        d = ImageDraw.Draw(frame, "RGBA")
        for j in range(1, 6):
            c0 = sled_state(t - j * 0.035)
            add_glow(frame, c0["x"], c0["y"] + 30, 60, (255, 210, 140), 0.18 * (6 - j) / 5 * (1 if t >= SHARE else 0.5))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:                          # one little heart floats down into his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 200, 150), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(small_heart(x, y, 22), fill=(255, 200, 160, 255), outline=(255, 245, 225, 255))
    if FWOOM <= t < FWOOM + 1.6:                           # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=(255, 220, 130, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
SHAKES = [WIG_BIG, POP, LANDA, LAND[1], DESC[2]]

def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1500, 860, 1.45), (1.2, 1460, 860, 1.42), (3.3, 1450, 860, 1.38), (4.6, 1400, 860, 1.3), (9.2, 1400, 860, 1.3),
        (10.0, 1460, 760, 1.05), (10.3, 1450, 700, 1.0), (12.8, 1450, 700, 1.0), (13.6, 1410, 800, 1.15), (14.5, 1400, 860, 1.35),
        (16.4, 1410, 860, 1.35), (17.1, 1480, 860, 1.35), (19.6, 1490, 860, 1.4)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1500, 850, 1.2), (1.2, 1480, 850, 1.2), (3.3, 1450, 850, 1.15), (4.6, 1370, 840, 1.05), (9.2, 1380, 840, 1.05),
        (10.0, 1450, 760, 1.0), (10.3, 1450, 710, 1.0), (12.8, 1450, 710, 1.0), (13.6, 1400, 800, 1.05), (14.5, 1400, 850, 1.08),
        (16.4, 1400, 850, 1.08), (17.1, 1480, 850, 1.15), (19.6, 1495, 850, 1.2)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.2, [57, 60, 64], 45), (1.2, 2.4, [53, 57, 60], 41), (2.4, 4.6, [55, 59, 62], 43),
        (4.6, 6.5, [53, 57, 60], 41), (6.5, 7.05, [50, 53, 57], 38), (7.05, 7.6, [53, 56, 60], 41),
        (7.6, 9.3, [55, 59, 62, 65], 43), (9.3, 10.25, [53, 57, 60, 64], 41), (10.25, 19.4, [60, 64, 67, 71], 48)])
    def fwff(t0, g=0.05, p=0.3):
        snd.add(snd.noise(0.12, 800, 2500, lambda x: np.sin(np.clip(x / 0.12, 0, 1) * math.pi) * 0.5), t0, g, p)
    def fwump(t0, g=0.14, p=0.3):
        snd.add(snd.thump(), t0, g, p); snd.add(snd.noise(0.45, 400, 1500, lambda x: np.exp(-x * 9)), t0, g * 0.7, p)
    def creak(t0, g=0.06, p=-0.2):
        snd.add(snd.boing(240, 190, 0.18), t0, g, p); snd.add(snd.tok(520, 0.05), t0 + 0.02, g * 0.5, p)
    def whoosh(t0, dur, g=0.05, p=0.0):
        snd.add(snd.noise(dur, 400, 3000, lambda x: np.sin(np.clip(x / dur, 0, 1) * math.pi) * 0.5), t0, g, p)
    # hook: kicking in the snow, FWUMP, Ranta hops
    for i in range(7): fwff(0.0 + i * 0.13 + (0.3 if i > 3 else 0), 0.05, 0.35)
    fwump(WIG_BIG, 0.16, 0.35)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 1.1, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    snd.add(snd.tok(1200, 0.04), SADWIG[0], 0.04, 0.3)
    # joke: nudge - rattle ... harder - POP! - boing - lands on the sled - sshhh - creak
    for i in range(5): snd.add(snd.tok(900 + 100 * (i % 2), 0.04), P1[1] + i * 0.06, 0.05, 0.3)
    snd.add(snd.noise(0.15, 1500, 4000, lambda x: np.sin(np.clip(x / 0.15, 0, 1) * math.pi) * 0.4), P2[1], 0.04, 0.0)
    snd.add(snd.boing(200, 900, 0.25), POP, 0.12, 0.3); fwump(POP, 0.12, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), POP + 0.03, 0.07, -0.1)
    whoosh(POP + 0.05, 0.5, 0.04, 0.0)
    snd.add(snd.thump(), LANDA, 0.12, -0.1); snd.add(snd.boing(600, 300, 0.25), LANDA + 0.02, 0.06, -0.1)
    snd.add(snd.noise(0.65, 2500, 1200, lambda x: np.clip(1 - x / 0.65, 0, 1) * 0.4), LANDA, 0.05, -0.2)   # sshhh
    creak(STOP, 0.07)
    for i in range(4): snd.add(snd.tok(1600 + 150 * (i % 2), 0.03), STOP + 0.3 + i * 0.08, 0.025, -0.2)  # chattering shiver
    snd.add(snd.boing(400, 800, 0.3), HOPOFF[0] + 0.03, 0.06, 0.1)
    for i in range(4): creak(TRY[0] + i * 0.15, 0.06, -0.25)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... warm ... drips ... happy hop
    snd.share_ting(SHARE)
    for i, m in enumerate([72, 76, 79]): snd.add(snd.musicbox(m, 2.0, 2.0), LIT0 + 0.1 + i * 0.12, 0.06, -0.2)
    for i in range(4): snd.add(snd.musicbox(96 + (i % 2) * 2, 0.5, 6), LIT0 + 0.3 + i * 0.18, 0.025, -0.2)
    snd.add(snd.boing(380, 900, 0.4), HAPPY[0], 0.07, -0.2)
    # PEAK: zoom - hop - ramp - the heart
    whoosh(ZOOM[0], 0.5, 0.06, 0.1); snd.add(snd.boing(500, 1100, 0.3), HOPZ1[0], 0.06, 0.2)
    snd.add(snd.boing(250, 900, 0.4), LAUNCH[0], 0.07, 0.3)
    snd.play(THEME_B, TRACE[0] - 0.1, 0.25, 0.07, pan=0.2)
    snd.add(snd.noise(2.3, 500, 2500, lambda x: np.sin(np.clip(x / 2.3, 0, 1) * math.pi) * 0.4), TRACE[0], 0.03, 0.0)
    for j in range(12): snd.add(snd.musicbox(PENTA[(j + 2) % len(PENTA)] + 12, 1.2, 3.5), TRACE[0] + j * 0.19, 0.03, -0.6 + j * 0.1)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), TRACE[1] + i * 0.07, 0.07, -0.4 + i * 0.16)
    whoosh(LAND[0], 0.75, 0.04, -0.2); snd.add(snd.thump(), LAND[1], 0.08, -0.2)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08)
    # loop: zoom - hop - FWUMP into the pile, kicking like frame 0
    whoosh(DESC[0], 0.45, 0.05, 0.1); snd.add(snd.boing(500, 1100, 0.3), HOPZ2[0], 0.06, 0.2)
    fwump(DESC[2], 0.13, 0.35)
    for i in range(6): fwff(DESC[2] + 0.4 + i * 0.14 + (0.3 if i > 2 else 0), 0.04, 0.35)
    for i in range(4): snd.add(snd.tok(1500 + 200 * (i % 2), 0.03), DESC[2] + 0.5 + i * 0.09, 0.035, 0.3)   # giggle
    for i, m in enumerate([84, 88, 91]): snd.add(snd.musicbox(m, 1.6, 2.4), DESC[2] + 0.9 + i * 0.1, 0.05, 0.2)
    snd.ambience()
    snd.title_music()
