"""Episode 45 "Who Turned Off the Moon?"
Beat: frame 0 -> dark night, the moon in the sky is OUT (a dark gray circle); Ranta looks up at it ... beside him, in the
      dark, two big round eyes POP open (blink) -> Ranta surprise-hops back -> his light shows a tiny frosty gray owl
      -> Ranta walks closer and stares -> the owl looks up at the dark moon, flaps, hops ... flops down: no light, no way home
      -> JOKE: the owl looks for the moon by turning its head ALL the way around; Ranta tries to copy, spins his whole
         body, and wobbles, dizzy -> sad (blue fire) -> idea
      -> THE SHARE: flame to the owl, a spark jumps (ting-ting) -> the owl turns warm brown, its eyes shine gold, poof!
      -> PEAK (new): the owl flies up and draws one big ring of light around the dark moon; the ring closes in and the
         moon turns ON -> moonlight on every roof
      -> the moon sends one drop of light down into Ranta's flame -> 1.35 -> face front, smile, hops
      -> callback: the owl head-spins again, Ranta copies (quick, a little wobble) -> the owl blinks its big eyes (loop to frame 0)
Changes vs ep42-44: first image (eyes blink open in the dark; not a pop out of snow, a falling cloud, or a cookie running),
partner type (animal: owl), title form (a question), peak (one ring around the moon turns it on).
Refs: USE NEXT 1 (one tiny joke: owl head spin + Ranta copies), 2 (loop ending: the eyes blink again like frame 0).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 45
EP_TITLE = "Who Turned Off the Moon?"
SYNOPSIS = "The moon is dark, and a tiny owl cannot find its way home. It even turns its head all the way around! Ranta shares a spark, and the warm owl draws a ring of light that turns the moon back on."
STORY = 23.6
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (5.0, 8.6, "Do the owl spin")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 15.6
EGG_POS = (1880, GROUND - 2)

RX0, RXB, RX, RX2 = 1330, 1280, 1420, 1480
OX = 1720                          # owl feet on the roof
OX2 = 1700
MOON = (1560, 430); MR = 105
EYES = 0.35
SURP = (0.55, 1.25)
TRYF0, FLOP = 3.6, 4.45
SPIN0, SPIN1 = 5.0, 6.4
COPY0, COPY1, DIZZY1 = 6.4, 7.6, 8.5
SAD0, IDEA0 = 8.6, 9.6
SHARE = 11.0
WARM0 = 11.3
POOF = 12.0
FLY0, RING0, RING1, CLOSE1 = 12.6, 13.4, 14.9, 15.3
DROP0, FWOOM = 16.2, 17.4
LAND0, LAND1 = 16.4, 17.8
FRONT = 18.2
JOY = (18.8, 19.6)
SPIN2_0, SPIN2_1 = 20.5, 21.3
COPY2_0, COPY2_1 = 21.3, 22.0
LOOP_BL = (22.6, 23.0)
RING_R = 180

_r = random.Random(4545)

# ---------------------------------------------------------------- sky: the built-in moon is replaced by OUR moon
_SKY = None
def sky_patch():
    global _SKY
    if _SKY is None:
        hh = 600
        yy = np.linspace(0, 1, H)[:hh, None]
        top = np.array([8, 10, 34]); mid = np.array([22, 26, 70]); bot = np.array([70, 52, 96])
        t1 = np.clip(yy / 0.62, 0, 1); t2 = np.clip((yy - 0.62) / 0.2, 0, 1)
        col = top + (mid - top) * t1 + (bot - mid) * t2
        _SKY = Image.fromarray(np.repeat(col[:, None, :], W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    return _SKY

STARS = base_stars(seed=454)
def stars(): return []             # drawn in draw_scene after the sky patch

def moon_on(t): return ease(seg(t, CLOSE1 - 0.1, CLOSE1 + 0.3))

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

# ---------------------------------------------------------------- the owl
def ring_xy(a):                    # a: 0 at the right of the moon, going up (counter-clockwise on screen)
    return MOON[0] + math.cos(a) * RING_R, MOON[1] - math.sin(a) * RING_R

def ow_state(t):
    o = dict(x=OX, lift=0.0, warm=0.0, dark=0.0, eyes=1, lx=-0.5, ly=0.0, shiver=1.0, sq=1.0, flap=0.0, turn=0.0,
             tilt=0.0, fly=False, mouth=0, droop=0.0)
    if t < EYES:
        o.update(dark=1.0, eyes=0)
    elif t < 1.25:
        o.update(dark=1.0, eyes=1, lx=-1.0)
    elif t < 2.2:
        o.update(dark=1.0 - ease(seg(t, 1.25, 2.1)), lx=-1.0)
    if 2.2 <= t < TRYF0:
        o.update(lx=-1.0 if t < 3.1 else -0.6, ly=0.0)
    if TRYF0 <= t < SPIN0:                             # looks at the dark moon, flaps, hops ... flops
        o.update(lx=-0.6, ly=-1.0, flap=1.0 if t < FLOP else 0.0)
        if 3.9 <= t < FLOP:
            k = seg(t, 3.9, FLOP); o["lift"] = math.sin(k * math.pi) * 60
        if t >= FLOP:
            k = seg(t, FLOP, FLOP + 0.3); o.update(sq=1 - 0.12 * math.sin(k * math.pi), droop=ease(seg(t, FLOP, FLOP + 0.4)), ly=0.6, eyes=1)
    if SPIN0 <= t < COPY0:                             # turns its head ALL the way around
        k = ease(seg(t, SPIN0 + 0.1, SPIN1 - 0.1)); o.update(turn=k * 2 * math.pi, droop=0.0, ly=-0.6, lx=0.0)
    if COPY0 <= t < SAD0:                              # watches Ranta copy it
        o.update(lx=-1.0, ly=0.0, tilt=10 * ease(seg(t, COPY1, COPY1 + 0.3)))
    if SAD0 <= t < SHARE:
        o.update(lx=-0.5, ly=-0.8 if t < IDEA0 else 0.0, droop=ease(seg(t, SAD0, SAD0 + 0.4)) * (t < IDEA0))
        if t >= 10.2: o.update(lx=-1.0, ly=0.0)
    if t >= SHARE:
        o.update(shiver=0.0, lx=-1.0)
        w = ease(seg(t, WARM0, WARM0 + 0.7)); o["warm"] = w
        if t >= WARM0: o.update(eyes=2 if t < POOF + 0.3 else 1, mouth=1, lx=0.0)
        if t >= POOF:
            k = seg(t, POOF, POOF + 0.5); o.update(sq=1 + 0.14 * math.sin(k * math.pi) * (k < 1), flap=1.0, lift=30 * math.sin(k * math.pi))
        if t >= FLY0:
            o.update(fly=True, flap=1.0, eyes=1, mouth=1)
            if t < RING0:
                k = ease(seg(t, FLY0, RING0)); x1, y1 = ring_xy(0)
                o["x"] = lerp(OX, x1, k); o["lift"] = GROUND - lerp(GROUND - 30, y1 + 110, k)
                o.update(lx=-0.5, ly=-1.0)
            elif t < CLOSE1 + 0.9:
                a = 2 * math.pi * ease(seg(t, RING0, RING1)) * 1.0
                if t >= RING1:                         # keeps circling, closer and closer
                    a = 2 * math.pi + 2 * math.pi * (t - RING1) * 0.6
                rr = RING_R if t < RING1 else lerp(RING_R, MR + 70, ease(seg(t, RING1, CLOSE1)))
                x = MOON[0] + math.cos(a) * rr; y = MOON[1] - math.sin(a) * rr
                o["x"] = x; o["lift"] = GROUND - (y + 110); o.update(lx=-math.sin(a), ly=-math.cos(a) * 0.5)
                if t >= CLOSE1: o.update(eyes=2, lx=0, ly=0)
            elif t < LAND1:                            # glides down beside Ranta
                t0 = CLOSE1 + 0.9; a = 2 * math.pi + 2 * math.pi * (t0 - RING1) * 0.6; rr = MR + 70
                x0, y0 = MOON[0] + math.cos(a) * rr, MOON[1] - math.sin(a) * rr
                k = ease(seg(t, t0, LAND1))
                o["x"] = lerp(x0, OX2, k); o["lift"] = (GROUND - (y0 + 110)) * (1 - k) + 20 * math.sin(k * math.pi)
                o.update(eyes=1, lx=-0.4, ly=0.4)
            else:
                o.update(fly=False, flap=0.0, x=OX2, lift=0.0)
                k = seg(t, LAND1, LAND1 + 0.3); o["sq"] = 1 - 0.1 * math.sin(k * math.pi)
                o.update(lx=-1.0, ly=0.0)
        if t >= FRONT:
            o.update(eyes=2, lx=-0.3, ly=0.0)
            for h0 in JOY:
                if h0 + 0.05 <= t < h0 + 0.75:
                    k = seg(t, h0 + 0.05, h0 + 0.75); o.update(lift=math.sin(k * math.pi) * 60, flap=1.0)
            if t >= JOY[1] + 0.8: o["eyes"] = 1
            if SPIN2_0 <= t < SPIN2_1:
                k = ease(seg(t, SPIN2_0, SPIN2_1)); o.update(turn=k * 2 * math.pi, eyes=1, lx=0, ly=0)
            if SPIN2_1 <= t < LOOP_BL[0]: o.update(lx=-1.0, eyes=1)
            if t >= LOOP_BL[0]: o.update(lx=0.0, ly=0.1, eyes=1)
    if o["shiver"] > 0 and not o["fly"]: o["x"] += math.sin(t * 70) * 3 * o["shiver"]
    return o

BODY_COLD, BODY_WARM = (128, 136, 168), (160, 108, 72)
BELLY_COLD, BELLY_WARM = (176, 184, 210), (246, 222, 180)
NIGHT = (22, 22, 50)
OS = 1.25                          # owl size
O_BLINKS = [2.8, 9.9, 16.9, 20.1]

def owl_blink(t):
    b = blink_at(t, O_BLINKS)
    for tb in LOOP_BL: b = max(b, blink_at(t, [tb], 0.22))
    return b

def draw_owl(frame, t, o):
    S = 720; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2 + 200
    sq = o["sq"]; sx, sy = OS / sq ** 0.5, OS * sq
    X = lambda v: ox + v * sx
    Y = lambda v: oy + v * sy
    w = o["warm"]; dk = o["dark"] * 0.8
    body = mix(mix(BODY_COLD, BODY_WARM, w), NIGHT, dk); belly = mix(mix(BELLY_COLD, BELLY_WARM, w), NIGHT, dk)
    ink = mix(INK[:3], NIGHT, dk * 0.6) + (255,)
    dr = o["droop"] * 10
    # feet
    feet = mix((240, 150, 60), NIGHT, dk)
    if not o["fly"]:
        for side in (-1, 1):
            for j in (-1, 0, 1):
                fx = side * 26 + j * 9
                d.ellipse((X(fx) - 8, Y(-6) - 6, X(fx) + 8, Y(4)), fill=ink); d.ellipse((X(fx) - 5, Y(-4) - 4, X(fx) + 5, Y(2)), fill=feet + (255,))
    # wings (behind body edge)
    fl = o["flap"]
    for side in (-1, 1):
        ang = (math.sin(t * 26) * 0.9 + 0.3) * fl
        wx, wy = side * 66, -96 + dr
        tipx = wx + side * (34 + 40 * fl * abs(math.sin(t * 26))); tipy = wy - 52 * math.sin(ang) + 40 * (1 - fl)
        pts = [(X(wx), Y(wy - 34)), (X(tipx), Y(tipy)), (X(wx + side * 6), Y(wy + 40))]
        d.polygon(pts, fill=ink)
        pts2 = [(X(wx - side * 2), Y(wy - 26)), (X(tipx - side * 8), Y(tipy + 4)), (X(wx + side * 2), Y(wy + 32))]
        d.polygon(pts2, fill=mix(body, (0, 0, 0), 0.12) + (255,))
    # body: egg shape
    d.ellipse((X(-74), Y(-196 + dr), X(74), Y(4)), fill=ink)
    d.ellipse((X(-67), Y(-189 + dr), X(67), Y(-3)), fill=body + (255,))
    d.ellipse((X(-46), Y(-120 + dr), X(46), Y(-10)), fill=belly + (255,))
    for (cx, cy) in ((-18, -96), (18, -96), (0, -76), (-24, -60), (24, -60), (0, -44)):   # little feather chevrons
        d.arc((X(cx) - 9, Y(cy + dr) - 6, X(cx) + 9, Y(cy + dr) + 6), 20, 160, fill=mix(body, belly, 0.3) + (255,), width=4)
    # head (turns): face offset by sin(turn), hidden when facing away
    a = o["turn"]; fx0 = math.sin(a) * 34; vis = math.cos(a); hy = -152 + dr * 1.4
    tilt = o["tilt"]
    for side in (-1, 1):                               # ear tufts
        ex = side * 40 + fx0 * 0.4
        d.polygon([(X(ex - 16), Y(hy - 26)), (X(ex + side * 14), Y(hy - 70 + (6 if side > 0 else 0) * tilt / 10)), (X(ex + 14), Y(hy - 22))], fill=ink)
        d.polygon([(X(ex - 10), Y(hy - 28)), (X(ex + side * 10), Y(hy - 60 + (6 if side > 0 else 0) * tilt / 10)), (X(ex + 9), Y(hy - 24))], fill=body + (255,))
    if vis > 0.05:
        vx = max(0.15, vis)
        bl = owl_blink(t)
        disc = mix((236, 226, 200), NIGHT, dk * 0.7)
        for side in (-1, 1):
            cx = fx0 + side * 26 * vx; cy = hy - 6 + (side * tilt * 0.6)
            r = 25
            d.ellipse((X(cx) - r * vx - 3, Y(cy) - r - 3, X(cx) + r * vx + 3, Y(cy) + r + 3), fill=ink)
            d.ellipse((X(cx) - r * vx, Y(cy) - r, X(cx) + r * vx, Y(cy) + r), fill=disc + (255,))
            if o["eyes"] == 1 and bl < 0.6:
                er = 14; eh = er * (1 - bl) + 2
                iris = (255, 196, 60) if w > 0.5 else (250, 214, 110)
                px, py = cx + o["lx"] * 6 * vx, cy + o["ly"] * 6
                d.ellipse((X(px) - er * vx, Y(py) - eh, X(px) + er * vx, Y(py) + eh), fill=iris + (255,))
                d.ellipse((X(px) - 8 * vx, Y(py) - eh * 0.6, X(px) + 8 * vx, Y(py) + eh * 0.6), fill=(30, 18, 26, 255))
                d.ellipse((X(px) - 6 * vx, Y(py) - eh * 0.6, X(px) - 1 * vx, Y(py) - eh * 0.6 + 5), fill=(255, 255, 255, 255))
            elif o["eyes"] == 2:
                d.arc((X(cx) - 13 * vx, Y(cy) - 4, X(cx) + 13 * vx, Y(cy) + 12), 200, 340, fill=INK, width=5)
            else:
                d.arc((X(cx) - 13 * vx, Y(cy) - 8, X(cx) + 13 * vx, Y(cy) + 6), 20, 160, fill=INK, width=5)
        bx = fx0; by = hy + 18
        beak = mix((240, 150, 60), NIGHT, dk)
        d.polygon([(X(bx - 9 * vx), Y(by - 4)), (X(bx + 9 * vx), Y(by - 4)), (X(bx), Y(by + 14 if o["mouth"] == 0 else by + 10))], fill=beak + (255,), outline=ink)
        if o["mouth"] == 1:
            d.arc((X(bx) - 10 * vx, Y(by + 6), X(bx) + 10 * vx, Y(by + 20)), 20, 160, fill=INK, width=3)
        for side in (-1, 1):
            d.ellipse((X(fx0 + side * 52 * vx) - 9, Y(hy + 16) - 5, X(fx0 + side * 52 * vx) + 9, Y(hy + 16) + 5),
                      fill=mix((200, 190, 220), (255, 150, 150), w) + (int(200 * (1 - dk)),))
    else:                                              # back of the head
        for j in range(3):
            d.arc((X(-20 + j * 20) - 10, Y(hy - 10) - 6, X(-20 + j * 20) + 10, Y(hy - 10) + 6), 20, 160, fill=mix(body, belly, 0.3) + (255,), width=4)
    if w < 0.9 and dk < 0.9:                           # frost
        fa = int(220 * (1 - w) * (1 - dk))
        for (fx, fy) in ((-50, -170), (44, -160), (-60, -80), (58, -60), (-20, -186), (30, -20)):
            d.ellipse((X(fx) - 5, Y(fy) - 5, X(fx) + 5, Y(fy) + 5), fill=(235, 245, 255, fa))
    if o["tilt"]:
        lay = lay.rotate(-o["tilt"] * 0.4, resample=Image.BICUBIC, center=(ox, oy))
    paste(frame, lay, o["x"] - ox, GROUND - o["lift"] - oy)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    o = ow_state(t)
    if t < SURP[0]:
        st.update(mouth="line", lookx=0.4, looky=-1.0)
        if t > EYES + 0.05: st.update(mouth="o", lookx=1.0, looky=0.1)
    elif t < SURP[1]:                                  # eyes in the dark! hop back
        k = seg(t, SURP[0], SURP[1])
        st.update(mouth="o", lookx=1.0, looky=0.1, x=lerp(RX0, RXB, ease(k)), y=GROUND - math.sin(k * math.pi) * 85,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi), lean=-0.15 * math.sin(k * math.pi))
    elif t < 2.2:                                      # his light shows who it is
        k = seg(t, SURP[1], 2.1)
        st.update(x=RXB, mouth="o" if t < 1.7 else "line", flame=1.0 + 0.2 * math.sin(k * math.pi), lean=0.08 * math.sin(k * math.pi)); look_at(st, o["x"], GROUND - 130)
    elif t < 3.0:
        walk_seg(st, t, 2.2, 3.0, RXB, RX, rate=6, bob=9); st.update(mouth="line", lean=0.08 * st["walking"]); look_at(st, o["x"], GROUND - 130)
    elif t < COPY0:
        st.update(x=RX, mouth="line"); look_at(st, o["x"], GROUND - 130 - o["lift"])
        if TRYF0 + 0.3 <= t < FLOP: look_at(st, MOON[0], MOON[1])
        if FLOP <= t < FLOP + 0.5: st["mouth"] = "o"
        if SPIN0 <= t < COPY0:
            st.update(mouth="o"); look_at(st, o["x"], GROUND - 200)
    elif t < SAD0:                                     # tries to copy: spins his whole body ... dizzy
        st.update(x=RX)
        if t < COPY1:
            k = seg(t, COPY0, COPY1)
            st.update(mouth="line", y=GROUND - math.sin(k * math.pi) * 70, lookx=math.cos(k * 2 * math.pi * 2), looky=0.0,
                      squash=1 + 0.08 * math.sin(k * math.pi * 4), lean=0.10 * math.sin(k * 2 * math.pi * 2))
        else:
            k = seg(t, COPY1, DIZZY1)
            st.update(mouth="o", lean=0.16 * math.sin(t * 13) * (1 - k * 0.7), lookx=0.5 * math.sin(t * 9), looky=0.3 * math.cos(t * 9),
                      flame=1.0 + 0.1 * math.sin(t * 13))
            if t >= DIZZY1: st.update(mouth="line", lean=0.0, lookx=1.0, looky=0.0)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.5))
        st.update(x=RX, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=0.04 * k); look_at(st, MOON[0], MOON[1])
    elif t < 10.2:
        k = seg(t, IDEA0, 10.15)
        st.update(x=RX, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX2
        if t < 10.7:
            walk_seg(st, t, 10.2, 10.7, RX, RX2, rate=8, bob=8); st.update(mouth="smile"); look_at(st, o["x"], GROUND - 130)
        if 10.7 <= t < FLY0:                           # THE SHARE
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.26 * ease(seg(t, 10.7, 11.0)) * (1 - ease(seg(t, 11.7, 12.2))), lookx=1.0, looky=0.4, mouth="smile",
                      flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, 11.8))))
            if t > 11.6: st.update(mouth="grin", looky=0.0)
        if FLY0 <= t < DROP0:                          # watches: the ring, the moon
            st.update(flame=0.32, glassb=0.72, mouth="o" if t < CLOSE1 else "grin"); look_at(st, o["x"], GROUND - o["lift"] - 100)
            if t >= CLOSE1: look_at(st, MOON[0], MOON[1])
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
            if SPIN2_0 <= t < COPY2_0: st.update(mouth="o", lookx=1.0, looky=-0.2)
            if COPY2_0 <= t < COPY2_1:                 # quick copy spin, small wobble, grin
                kk = seg(t, COPY2_0, COPY2_1)
                st.update(mouth="grin", y=GROUND - math.sin(kk * math.pi) * 50, lookx=math.cos(kk * 2 * math.pi * 2), lean=0.08 * math.sin(kk * 2 * math.pi * 2))
            if COPY2_1 <= t < LOOP_BL[0]:
                st.update(lean=0.1 * math.sin(t * 13) * (1 - seg(t, COPY2_1, LOOP_BL[0])), mouth="grin", lookx=0.4)
            if t >= LOOP_BL[0]: st.update(lookx=0.8, looky=0.0, mouth="smile")
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    x = lerp(MOON[0], RX2, k) + math.sin(k * math.pi * 2) * 40
    return x, lerp(MOON[1] + MR, flame_y(0.32) + 20, k)

def draw_moon(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    m = moon_on(t); x, y = MOON
    if m > 0.01:
        add_glow(frame, x, y, int(380 + 120 * m), (190, 200, 255), 0.42 * m)
    dark, lit = (44, 48, 86), (252, 244, 214)
    d.ellipse((x - MR - 4, y - MR - 4, x + MR + 4, y + MR + 4), fill=mix((70, 74, 112), (255, 250, 230), m) + (255,))
    d.ellipse((x - MR, y - MR, x + MR, y + MR), fill=mix(dark, lit, m) + (255,))
    for (cx, cy, r) in ((-36, -24, 22), (30, 20, 16), (-10, 46, 12), (44, -40, 10)):
        d.ellipse((x + cx - r, y + cy - r, x + cx + r, y + cy + r), fill=mix((38, 42, 78), (232, 222, 192), m) + (255,))
    if CLOSE1 - 0.05 <= t < CLOSE1 + 1.2:              # flash when it turns on
        k = seg(t, CLOSE1 - 0.05, CLOSE1 + 1.2)
        add_glow(frame, x, y, int(260 + 600 * ease_out(k)), (255, 245, 210), 0.8 * (1 - k))

def draw_scene(frame, t, rs):
    frame.alpha_composite(sky_patch(), (0, 0))
    m = moon_on(t)
    for s in STARS:                                    # stars shine brighter when the moon is back
        s["s0"] = s.get("s0", s["s"]); s["s"] = s["s0"] * (1 + 0.35 * m)
    draw_stars(frame, t, STARS)
    draw_moon(frame, t)
    d = ImageDraw.Draw(frame, "RGBA")
    if m > 0.01:                                       # moonlight on the roof
        add_glow(frame, 1500, GROUND - 40, 700, (170, 190, 255), 0.22 * m)
    o = ow_state(t)
    # ring of light drawn by the owl
    if RING0 <= t < CLOSE1 + 0.3:
        if t < RING1:
            a1 = 2 * math.pi * ease(seg(t, RING0, RING1)); rr = RING_R; al = 1.0
        else:
            a1 = 2 * math.pi; rr = lerp(RING_R, MR, ease(seg(t, RING1, CLOSE1))); al = 1 - seg(t, CLOSE1, CLOSE1 + 0.3)
        n = max(2, int(60 * a1 / (2 * math.pi)))
        pts = [(MOON[0] + math.cos(a1 * i / n) * rr, MOON[1] - math.sin(a1 * i / n) * rr) for i in range(n + 1)]
        add_glow(frame, MOON[0], MOON[1], int(rr * 1.5), (255, 200, 110), 0.25 * al * (a1 / (2 * math.pi)))
        if al > 0.04:
            d.line(pts, fill=(255, 196, 100, int(150 * al)), width=22)
            d.line(pts, fill=(255, 244, 200, int(255 * al)), width=9)
        if t < RING1:
            hx, hy = pts[-1]; add_glow(frame, hx, hy, 70, (255, 210, 130), 0.8)
    if o["warm"] > 0.02:
        add_glow(frame, o["x"], GROUND - 120 - o["lift"], 260, (255, 190, 110), 0.35 * o["warm"])
        if o["fly"]:
            for j in range(6):                         # little sparkle trail
                tt = t - j * 0.06; oo = ow_state(tt)
                d.ellipse((oo["x"] - 6 + j, GROUND - oo["lift"] - 110 - 6 + j, oo["x"] + 6 - j, GROUND - oo["lift"] - 110 + 6 - j),
                          fill=(255, 230, 160, int(200 * (1 - j / 6))))
    if o["lift"] < 200:
        hh = clamp(o["lift"] / 200); sw = 70 * (1 - 0.5 * hh)
        d.ellipse((o["x"] - sw, GROUND - 10, o["x"] + sw, GROUND + 12), fill=(5, 0, 15, int(100 * (1 - hh))))
    if o["eyes"] == 1 and o["dark"] > 0.5 and EYES <= t < EYES + 0.4:      # the eyes pop open
        k = seg(t, EYES, EYES + 0.4)
        add_glow(frame, o["x"], GROUND - 200, 140, (250, 220, 120), 0.5 * (1 - k))
    draw_owl(frame, t, o)

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    o = ow_state(t)
    if FLOP <= t < FLOP + 0.5:                          # flop dust
        k = seg(t, FLOP, FLOP + 0.5)
        for j in range(5):
            x = OX - 100 + j * 50; y = GROUND - 8 - 30 * ease_out(k) * (0.5 + 0.5 * math.sin(j * 1.7)); r = 10 * (1 - k)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 224, 240, int(200 * (1 - k))))
    if COPY1 <= t < DIZZY1:                             # dizzy stars over Ranta
        for j in range(3):
            a = t * 5 + j * 2.09; x = RX + math.cos(a) * 70; y = GROUND - 500 + math.sin(a) * 18
            d.polygon(star_poly(x, y, 13, t * 3), fill=(255, 236, 160, int(230 * (1 - seg(t, DIZZY1 - 0.3, DIZZY1)))))
    if SHARE - 0.15 <= t < SHARE + 0.45:               # THE SHARE: flame to the owl, a spark jumps
        fx, fy = flame_tip(rs); ex, ey = OX - 40, GROUND - 140
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.2, SHARE + 0.45)))
        k = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 60
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if WARM0 <= t < WARM0 + 1.4:                        # warm burst
        kk = seg(t, WARM0, WARM0 + 1.4)
        add_glow(frame, OX, GROUND - 100, 380 * ease_out(kk), (255, 180, 110), 0.5 * (1 - kk))
        for j in range(16):
            a = j / 16 * 6.283; dist = 220 * ease_out(kk)
            x = OX + math.cos(a) * dist; y = GROUND - 100 + math.sin(a) * dist * 0.6; rr = 7 * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 230, 170, int(255 * (1 - kk))))
    if POOF <= t < POOF + 0.6:                          # poof feathers
        kk = seg(t, POOF, POOF + 0.6)
        for j in range(8):
            a = j / 8 * 6.283 + 0.3; dist = 120 * ease_out(kk)
            x = OX + math.cos(a) * dist; y = GROUND - 110 + math.sin(a) * dist
            d.ellipse((x - 9, y - 5, x + 9, y + 5), fill=(250, 226, 186, int(230 * (1 - kk))))
    if DROP0 <= t < FWOOM + 0.02:                       # one drop of moonlight floats to his flame
        x, y = drop_xy(t); g = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (220, 225, 255), 0.75 * g + 0.15)
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(250, 250, 255, int(255 * max(0.3, g))))
    if FWOOM <= t < FWOOM + 1.6:                        # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=(240, 240, 255, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1500, 760, 1.4), (2.0, 1520, 800, 1.5), (5.0, 1540, 820, 1.55), (8.6, 1520, 760, 1.4), (10.7, 1560, 800, 1.5),
        (12.4, 1560, 700, 1.15), (13.0, 1560, 560, 1.0), (16.0, 1560, 620, 1.0), (17.6, 1560, 760, 1.35), (18.2, 1560, 800, 1.45),
        (23.6, 1560, 800, 1.45)])
    if FLOP <= t < FLOP + 0.3:
        a = (1 - seg(t, FLOP, FLOP + 0.3)) * 5; cy += math.sin(t * 90) * a
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1540, 740, 1.24), (2.2, 1560, 760, 1.28), (5.0, 1570, 780, 1.32), (8.6, 1560, 760, 1.26),
                              (10.7, 1570, 760, 1.28), (12.4, 1560, 720, 1.18), (13.0, 1560, 720, 1.18), (17.6, 1560, 720, 1.18),
                              (18.4, 1570, 760, 1.26), (23.6, 1570, 760, 1.26)])
    if FLOP <= t < FLOP + 0.3:
        a = (1 - seg(t, FLOP, FLOP + 0.3)) * 5; cy += math.sin(t * 90) * a
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.2, [57, 60, 64], 45), (2.2, 3.6, [53, 57, 60], 41), (3.6, 5.0, [55, 59, 62], 43),
        (5.0, 8.6, [57, 60, 64], 45), (8.6, 9.6, [50, 53, 57], 38), (9.6, 10.7, [53, 56, 60], 41),
        (10.7, 12.6, [55, 59, 62, 65], 43), (12.6, 15.3, [53, 57, 60, 64], 41), (15.3, 23.4, [60, 64, 67, 71], 48)])
    # hook: quiet dark ... two eyes POP open ... Ranta jumps
    snd.add(snd.musicbox(64, 2.0, 2.0), 0.0, 0.05, -0.3)
    snd.add(snd.tok(1500, 0.04), EYES, 0.14, 0.3); snd.add(snd.tok(1800, 0.04), EYES + 0.06, 0.12, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), SURP[0], 0.08, -0.2)
    snd.add(snd.boing(420, 360, 0.25), 1.6, 0.06, 0.3); snd.add(snd.boing(400, 340, 0.3), 1.9, 0.06, 0.3)    # tiny hoo-hoo
    snd.play(THEME, 2.2, 0.42, 0.10)
    snd.steps(2.25, 2.95, math.pi / 6, 0.08, (700, 850), -0.2)
    # tries to fly ... flop
    for j in range(5): snd.add(snd.noise(0.08, 2000, 3000, lambda x: np.sin(x * math.pi)), 3.7 + j * 0.14, 0.04, 0.3)
    snd.add(snd.boing(800, 300, 0.4), 4.05, 0.05, 0.3)
    snd.add(snd.tok(200, 0.1), FLOP, 0.14, 0.3)
    # joke: the head spin (rising wheee) ... Ranta copies ... dizzy wobble
    snd.add(snd.boing(300, 1200, 1.2), SPIN0 + 0.1, 0.06, 0.3)
    snd.add(snd.tok(1400, 0.04), SPIN1 - 0.05, 0.1, 0.3)
    snd.add(snd.boing(350, 1000, 0.6), COPY0, 0.07, -0.2); snd.add(snd.boing(1000, 350, 0.6), COPY0 + 0.6, 0.06, -0.2)
    for j in range(4): snd.add(snd.boing(600 - j * 60, 500 - j * 60, 0.18), COPY1 + j * 0.22, 0.05, -0.3 + j * 0.2)
    snd.add(snd.boing(420, 360, 0.25), DIZZY1 - 0.2, 0.05, 0.3)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.1, 0.36, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    snd.steps(10.25, 10.65, math.pi / 6, 0.07, (700, 850), 0.0)
    # THE SHARE ... warm ... poof
    snd.share_ting(SHARE)
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), WARM0 + i * 0.05, 0.07, -0.5 + i * 0.16)
    snd.add(snd.boing(300, 1000, 0.45), POOF, 0.08, 0.3)
    # the ring around the moon
    for j in range(12): snd.add(snd.noise(0.08, 2000, 3000, lambda x: np.sin(x * math.pi)), FLY0 + j * 0.12, 0.03, 0.3)
    snd.play(THEME_B, RING0, 0.25, 0.08, pan=0.2)
    for i, m in enumerate([67, 72, 76, 79, 84, 88]): snd.add(snd.musicbox(m, 2.0, 2.0), CLOSE1 - 0.3 + i * 0.05, 0.05, -0.4 + i * 0.16)
    snd.add(snd.noise(1.6, 800, 6000, lambda x: np.exp(-x * 2.5)), CLOSE1, 0.08, 0.0)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), CLOSE1 + i * 0.07, 0.08, -0.4 + i * 0.16)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    snd.add(snd.tok(300, 0.06), LAND1, 0.06, 0.3)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # callback: spin again, copy, the eyes blink (like frame 0)
    snd.add(snd.boing(300, 1200, 0.8), SPIN2_0, 0.06, 0.3)
    snd.add(snd.boing(350, 1000, 0.35), COPY2_0, 0.06, -0.2); snd.add(snd.boing(1000, 350, 0.35), COPY2_0 + 0.35, 0.05, -0.2)
    for tb in LOOP_BL: snd.add(snd.tok(1500, 0.04), tb + 0.11, 0.12, 0.3)
    snd.ambience()
    snd.title_music()
