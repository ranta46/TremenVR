"""Episode 44 "Too Cold to Bend"
Beat: frame 0 -> a frosty gray gingerbread cookie is RUNNING toward Ranta's warm light -> it trips, falls flat,
      its red candy button flies off and BONKS Ranta's head (he hops) -> the button rolls away on the roof
      -> the cookie gets up, sees the button is gone ... Ranta walks closer and stares
      -> JOKE: the cookie tries to bend down for its button, but it is frozen stiff ... it tips over slowly like a
         board (thunk!), little legs kicking -> Ranta is sad (blue fire) -> idea
      -> THE SHARE: Ranta leans in, flame to the cookie, a spark jumps (ting-ting) -> it turns warm gingerbread brown,
         springs up (boing!) -> now it CAN bend: picks up the button, pop, back on its tummy
      -> PEAK (new): three jumps, and from its candy buttons three sprinkle FIREWORKS burst in the sky, bigger each time
      -> the sprinkles gather into one light that floats into Ranta's flame -> 1.35
      -> face front, smile, hops -> callback/loop: the cookie's happy jump pops the button off again ... BONK
Changes vs ep41-43: first image (a cookie running in and tripping; not a sneeze roll, not a pop out of snow, not a falling
cloud), partner type (food: gingerbread cookie), title form ("Too X to Y"), peak (three sprinkle fireworks).
Refs: USE NEXT 1 (one tiny joke: stiff as a board + button bonk callback), 2 (loop ending: the bonk again, like frame 0).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 44
EP_TITLE = "Too Cold to Bend"
SYNOPSIS = "A little cookie is so cold that it cannot bend, and it falls over like a board! Ranta shares a spark, the cookie gets warm and soft, and its candy buttons fill the sky with fireworks."
STORY = 24.5
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (4.8, 8.6, "Too cold to bend")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 16.6
EGG_POS = (1760, GROUND - 2)

RX0, RX, RX2 = 1280, 1300, 1370
CX = 1660                       # cookie feet
TRIP, FLAT = 0.45, 0.78
BONK = 1.05
UP0, UP1 = 1.45, 1.95
TRY0, TIP0, THUNK = 4.8, 5.6, 6.5
SHARE = 11.0
WARM0 = 11.3
SPRING0, SPRING1 = 12.0, 12.6
WALK0, WALK1 = 12.65, 13.15
CX2 = 1570
BEND0, BEND1, BEND2 = 13.15, 13.5, 13.8
POP = 13.85
FW = [(14.3, 1470, 560, 190), (15.35, 1560, 430, 270), (16.45, 1500, 330, 430)]   # t, x, y, radius
GATHER0, GATHER1, FLOAT1 = 17.7, 18.4, 19.0
FRONT = 19.6
JOY = (20.2, 21.0)
BIG_HOP = 21.8
BONK2 = 22.45

_r = random.Random(4444)

def stars(): return base_stars(seed=444)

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
HEAD_TOP = GROUND - 470          # top of Ranta's lantern (where the button bonks)

# ---------------------------------------------------------------- the cookie
def ck_state(t):
    c = dict(x=CX, lift=0.0, rot=0.0, warm=0.0, eyes=1, mouth=-1, lx=-0.6, ly=0.0, shiver=1.0, sq=1.0,
             arms=0.0, button=False, legs=0.0, run=0.0)
    if t < TRIP:                                       # running toward Ranta's light
        k = seg(t, 0.0, TRIP)
        c.update(x=lerp(1735, 1690, k), run=t * 22, lift=abs(math.sin(t * 22)) * 14, rot=8, mouth=1, lx=-1.0, arms=0.3, shiver=0.3)
    elif t < UP0:                                      # trips, flat on the roof, slides
        k = seg(t, TRIP, FLAT)
        c.update(x=lerp(1690, CX, ease_out(seg(t, TRIP, 1.0))), rot=lerp(8, 86, ease_in(k)), eyes=0, mouth=1, shiver=0.0, arms=0.6)
        if t > FLAT: c.update(sq=1 - 0.06 * math.sin(seg(t, FLAT, FLAT + 0.2) * math.pi), legs=math.sin(t * 18) if t > 1.0 else 0)
    elif t < UP1:                                      # gets up
        k = seg(t, UP0, UP1)
        c.update(rot=86 * (1 - ease_out(k)) - 6 * math.sin(k * math.pi) * (k > 0.6), eyes=1, mouth=1, lx=0.0)
    elif t < TRY0:                                     # shivers; looks down: the button is gone
        c.update(eyes=1, mouth=-1, lx=-0.4, ly=0.8 if t < 2.9 else 0.2)
        if t >= 3.3: c.update(lx=-1.0, ly=0.9)        # sees the button on the roof
    elif t < THUNK:                                    # tries to bend ... too stiff ... tips over like a board
        if t < TIP0:
            k = seg(t, TRY0, TIP0)
            c.update(rot=4 * math.sin(k * math.pi * 6) * (1 - k) + 6 * ease(k), eyes=0, mouth=1, lx=-1.0, ly=1.0, sq=1 + 0.03 * math.sin(t * 50), shiver=0.4)
        else:
            k = seg(t, TIP0, THUNK)
            c.update(rot=6 + 80 * ease_in(k), eyes=1, mouth=1, lx=-1.0, ly=0.0, shiver=0.0, arms=0.0)
    elif t < 10.6:                                     # lying stiff; little legs kick
        c.update(rot=86, eyes=1, mouth=-1, shiver=0.3, lx=0.0, ly=-1.0)
        k = seg(t, THUNK, THUNK + 0.25); c["sq"] = 1 - 0.07 * math.sin(k * math.pi)
        if 7.0 < t < 8.2: c["legs"] = math.sin(t * 20)
        if t > 8.4: c.update(eyes=0, mouth=-1)
        if t > 10.1: c.update(eyes=1, mouth=0, lx=-1.0, ly=-0.6)
    else:
        c.update(rot=86, eyes=1, mouth=0, lx=-1.0, ly=-0.8, shiver=0.0)
        w = ease(seg(t, WARM0, WARM0 + 0.7)); c["warm"] = w
        if t >= WARM0: c.update(eyes=2, mouth=1)
        if t >= SPRING0:                               # springs up, soft and warm
            k = seg(t, SPRING0, SPRING1)
            c.update(rot=86 * (1 - ease_out(k)) - 10 * math.sin(k * math.pi) * (k > 0.5), sq=1 + 0.12 * math.sin(k * math.pi * 2),
                     lift=math.sin(k * math.pi) * 40, arms=0.8 * math.sin(k * math.pi), eyes=2, mouth=1)
        if t >= WALK0:
            k = seg(t, WALK0, WALK1)
            c.update(x=lerp(CX, CX2, ease(k)), run=t * 18 * (k < 1), lift=abs(math.sin(t * 18)) * 8 * (k < 1), eyes=1, mouth=0, lx=-1.0, ly=0.8)
        if t >= BEND0:                                 # now it CAN bend
            if t < BEND1: k = ease(seg(t, BEND0, BEND1)); c["rot"] = 48 * k
            elif t < BEND2: k = ease(seg(t, BEND1, BEND2)); c["rot"] = 48 * (1 - k)
            else: c["rot"] = 0
            c["sq"] = 1.0
        if t >= POP:
            c.update(button=True, eyes=2, mouth=1, lx=0.0, ly=0.0)
            k = seg(t, POP, POP + 0.3); c["sq"] = 1 + 0.08 * math.sin(k * math.pi * 2) * (k < 1)
        for (f0, fx, fy, R) in FW:                     # three jumps; fireworks from the buttons
            if f0 - 0.15 <= t < f0 + 0.55:
                k = seg(t, f0 - 0.15, f0 + 0.55)
                c.update(lift=math.sin(k * math.pi) * 90, arms=1.0, sq=1 + 0.1 * math.sin(k * math.pi * 2))
        if FW[0][0] - 0.15 <= t < GATHER0: c.update(eyes=2 if t % 1.0 < 0.8 else 1, mouth=1, ly=-1.0, lx=0.0)
        if GATHER0 <= t < FLOAT1 + 0.6:
            c.update(eyes=1, mouth=1, lx=-0.6, ly=-0.8)
        if t >= FRONT: c.update(eyes=2, mouth=0, lx=-0.5, ly=0.0)
        for h0 in JOY:
            if h0 <= t < h0 + 0.7:
                k = seg(t, h0, h0 + 0.7); c.update(lift=math.sin(k * math.pi) * 70, arms=1.0)
        if t >= BIG_HOP:                               # the happy jump is too big ... the button pops off again
            k = seg(t, BIG_HOP, BIG_HOP + 0.8)
            c.update(lift=math.sin(k * math.pi) * 150 * (k < 1), arms=1.0 if k < 1 else 0.2, eyes=2 if t < BIG_HOP + 0.4 else 1)
            if t >= BIG_HOP + 0.35: c["button"] = False
            if t >= BIG_HOP + 0.35: c.update(mouth=1, lx=-1.0, ly=-0.3)
            if t >= BONK2 + 0.6: c.update(mouth=0, eyes=2)
    if c["shiver"] > 0: c["x"] += math.sin(t * 70) * 3 * c["shiver"]
    return c

def button_pos(t):
    """the red candy button when it is off the cookie: (x, y) or None"""
    if 0.6 <= t < 2.0:
        if t < BONK:                                   # pops off, arcs to Ranta's head
            k = seg(t, 0.6, BONK)
            return lerp(CX - 20, RX0 + 10, k), lerp(GROUND - 150, HEAD_TOP, k) - math.sin(k * math.pi) * 260
        k = seg(t, BONK, 1.55)                         # bounces off, rolls onto the roof
        x = lerp(RX0 + 10, 1490, ease_out(k)); y = lerp(HEAD_TOP, GROUND - 14, k * k) - math.sin(k * math.pi) * 120
        if t >= 1.55:
            kk = seg(t, 1.55, 1.85); y = GROUND - 14 - math.sin(kk * math.pi) * 22; x = 1490
        return x, y
    if 2.0 <= t < BEND1 + 0.1:
        return 1490, GROUND - 14
    if BEND1 + 0.1 <= t < POP:                         # lifted to its tummy
        k = ease(seg(t, BEND1 + 0.1, POP))
        return lerp(1490, CX2, k), lerp(GROUND - 14, GROUND - 160, k)
    if t >= BIG_HOP + 0.35:
        t0 = BIG_HOP + 0.35
        if t < BONK2:
            k = seg(t, t0, BONK2); c = ck_state(t0)
            return lerp(CX2, RX + 10, k), lerp(GROUND - 160 - c["lift"], HEAD_TOP, k) - math.sin(k * math.pi) * 200
        k = seg(t, BONK2, BONK2 + 0.55)
        x = lerp(RX + 10, RX + 150, ease_out(k)); y = lerp(HEAD_TOP, GROUND - 14, k * k) - math.sin(k * math.pi) * 90
        if t >= BONK2 + 0.55: x, y = RX + 150, GROUND - 14
        return x, y
    return None

BODY_COLD, BODY_WARM = (150, 160, 190), (206, 128, 70)
SHADE_COLD, SHADE_WARM = (120, 128, 160), (170, 96, 50)
BTN = [(230, 60, 80), (90, 190, 120), (250, 200, 70)]
C_BLINKS = [2.6, 9.3, 15.9, 20.7, 23.7]

def draw_button(d, x, y, col, s=1.0):
    r = 15 * s
    d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=INK)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
    d.ellipse((x - r * 0.5, y - r * 0.7, x - r * 0.05, y - r * 0.25), fill=(255, 255, 255, 200))

def draw_cookie(frame, t, c):
    S = 760; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2 + 200                        # feet anchor
    sq = c["sq"]; sx, sy = 1 / sq ** 0.5, sq
    X = lambda v: ox + v * sx
    Y = lambda v: oy + v * sy
    w = c["warm"]
    body = mix(BODY_COLD, BODY_WARM, w); shade = mix(SHADE_COLD, SHADE_WARM, w)
    # limbs as thick round lines
    run = c["run"]; lg = c["legs"]
    legs = []
    for side in (-1, 1):
        sw = math.sin(run + (0 if side < 0 else math.pi)) * 18 if run else 0
        legs.append(((side * 24, -62), (side * 34 + sw + side * lg * 10, -16 - abs(lg) * 8 * (side > 0))))
    a = c["arms"]
    arms = []
    for side in (-1, 1):
        ang = lerp(0.35, -0.9, a) + (math.sin(t * 9) * 0.15 if a > 0.5 else 0)
        hx = side * (44 + 58 * math.cos(ang)); hy = -138 + 58 * math.sin(ang)
        arms.append(((side * 40, -138), (hx, hy)))
    def limb(p0, p1, wdt, col):
        d.line((X(p0[0]), Y(p0[1]), X(p1[0]), Y(p1[1])), fill=col, width=int(wdt))
        for (px, py) in (p0, p1):
            d.ellipse((X(px) - wdt / 2, Y(py) - wdt / 2, X(px) + wdt / 2, Y(py) + wdt / 2), fill=col)
    for p0, p1 in legs + arms: limb(p0, p1, 54, INK)
    d.rounded_rectangle((X(-58), Y(-178), X(58), Y(-46)), radius=44, fill=INK)
    d.ellipse((X(-58), Y(-278), X(58), Y(-162)), fill=INK)
    for p0, p1 in legs + arms: limb(p0, p1, 42, shade)
    d.rounded_rectangle((X(-52), Y(-172), X(52), Y(-52)), radius=40, fill=shade)
    d.ellipse((X(-52), Y(-272), X(52), Y(-168)), fill=shade)
    for p0, p1 in legs + arms: limb((p0[0], p0[1] - 2), (p1[0], p1[1] - 3), 34, body)
    d.rounded_rectangle((X(-46), Y(-168), X(44), Y(-60)), radius=36, fill=body)
    d.ellipse((X(-47), Y(-268), X(45), Y(-176)), fill=body)
    icing = (255, 250, 245, 255)
    for p0, p1 in legs + arms:                        # icing squiggles at hands and feet
        px, py = lerp(p0[0], p1[0], 0.72), lerp(p0[1], p1[1], 0.72)
        for j in range(3):
            d.arc((X(px - 14 + j * 9) - 5, Y(py) - 6, X(px - 14 + j * 9) + 5, Y(py) + 6), 0, 180, fill=icing, width=4)
    # face
    ex_off, ey_off = c["lx"] * 7, c["ly"] * 6
    bl = blink_at(t, C_BLINKS)
    for side in (-1, 1):
        cx, cy = side * 20, -226
        ex, ey = cx + ex_off, cy + ey_off
        if c["eyes"] == 1 and bl < 0.6:
            eh = 18 * (1 - bl) + 4
            d.ellipse((X(ex) - 8, Y(ey) - eh / 2, X(ex) + 8, Y(ey) + eh / 2), fill=(40, 22, 30, 255))
            d.ellipse((X(ex) - 5, Y(ey) - eh / 2 + 2, X(ex) - 1, Y(ey) - eh / 2 + 7), fill=(255, 255, 255, 255))
        elif c["eyes"] == 2:
            d.arc((X(cx) - 10, Y(cy) - 4, X(cx) + 10, Y(cy) + 10), 200, 340, fill=INK, width=5)
        else:
            d.arc((X(cx) - 10, Y(cy) - 6, X(cx) + 10, Y(cy) + 6), 20, 160, fill=INK, width=5)
        d.ellipse((X(side * 34) - 10, Y(-208) - 5, X(side * 34) + 10, Y(-208) + 5), fill=mix((200, 190, 220), (255, 150, 150), w) + (210,))
    mx = ex_off * 0.5
    if c["mouth"] == 1:
        d.ellipse((X(mx) - 7, Y(-204) - 2, X(mx) + 7, Y(-190)), fill=(120, 40, 50, 255), outline=INK)
    elif c["mouth"] == -1:
        d.arc((X(mx) - 11, Y(-200), X(mx) + 11, Y(-186)), 200, 340, fill=icing, width=5)
    else:
        d.arc((X(mx) - 13, Y(-214), X(mx) + 13, Y(-196)), 20, 160, fill=icing, width=5)
    # candy buttons
    for i, by in enumerate((-148, -116, -84)):
        if i == 0 and not c["button"]:
            d.ellipse((X(-6), Y(by) - 6, X(6), Y(by) + 6), fill=shade + (255,))
            continue
        draw_button(d, X(0), Y(by), BTN[i], 0.8)
    # frost when cold
    if w < 0.9:
        fa = int(230 * (1 - w))
        for (fx, fy) in ((-40, -250), (-20, -270), (30, -262), (44, -238), (-50, -150), (48, -120), (-30, -60), (40, -30)):
            d.ellipse((X(fx) - 5, Y(fy) - 5, X(fx) + 5, Y(fy) + 5), fill=(235, 245, 255, fa))
    if c["rot"]:
        lay = lay.rotate(c["rot"], resample=Image.BICUBIC, center=(ox, oy))
    lift = c["lift"] + 44 * math.sin(math.radians(min(90, abs(c["rot"]))))
    paste(frame, lay, c["x"] - ox, GROUND - lift - oy)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    c = ck_state(t)
    if t < BONK:
        st.update(mouth="o"); look_at(st, c["x"], GROUND - 150)
        if t > 0.6:
            bp = button_pos(t); look_at(st, bp[0], bp[1])
    elif t < 1.75:                                     # BONK -> surprise hop
        k = seg(t, BONK, 1.75)
        st.update(mouth="o", lookx=0.6, looky=0.6, y=GROUND - math.sin(k * math.pi) * 80, blink=1.0 if t < BONK + 0.15 else 0.0,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi), lean=-0.15 * math.sin(k * math.pi))
    elif t < 2.4:
        st.update(mouth="line"); look_at(st, 1490, GROUND - 20)
    elif t < 3.2:
        walk_seg(st, t, 2.4, 3.2, RX0, RX, rate=6, bob=9); st.update(mouth="line", lean=0.08 * st["walking"])
        look_at(st, c["x"], GROUND - 200)
    elif t < 10.1:
        st.update(x=RX, mouth="line"); look_at(st, c["x"], GROUND - 200)
        if TRY0 <= t < THUNK: st["mouth"] = "line" if t < TIP0 + 0.4 else "o"
        if THUNK <= t < THUNK + 0.5:
            k = seg(t, THUNK, THUNK + 0.5); st.update(mouth="o", y=GROUND - math.sin(k * math.pi) * 35, flame=1.0 + 0.3 * math.sin(k * math.pi))
        if THUNK + 0.5 <= t < 7.6: st.update(mouth="o"); look_at(st, c["x"] - 120, GROUND - 60)
        if 7.6 <= t < 9.4:
            k = ease(seg(t, 7.6, 8.1))
            st.update(sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=0.06 * k); look_at(st, c["x"] - 150, GROUND - 60)
        if 9.4 <= t < 10.1:
            k = seg(t, 9.4, 10.05)
            st.update(sad=0.8 * (1 - ease(seg(t, 9.4, 9.55))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                      flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7, lean=0.0)
    else:
        st["x"] = RX2
        if t < 10.7:
            walk_seg(st, t, 10.1, 10.7, RX, RX2, rate=8, bob=8); st.update(mouth="smile"); look_at(st, c["x"] - 150, GROUND - 60)
        if 10.7 <= t < WALK0:                          # THE SHARE: leans in, flame to the cookie
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.26 * ease(seg(t, 10.7, 11.0)) * (1 - ease(seg(t, 11.7, 12.2))), lookx=1.0, looky=0.6, mouth="smile",
                      flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, 11.8))))
            if t > 11.6: st.update(mouth="grin", looky=0.0)
        if WALK0 <= t < GATHER0:                       # watches: bend, pop, fireworks
            st.update(flame=0.32, glassb=0.72, mouth="o" if t < POP else "grin"); look_at(st, c["x"], GROUND - 200)
            for (f0, fx, fy, R) in FW:
                if t >= f0: st.update(mouth="o" if t < f0 + 0.4 else "grin"); look_at(st, fx, fy)
        if GATHER0 <= t < FLOAT1:                      # the light comes to him
            st.update(flame=0.32, glassb=0.72, mouth="o")
            lx, ly = gather_xy(t); look_at(st, lx, ly)
            if t > FLOAT1 - 0.25: st.update(mouth="line", blink=1.0)
        if t >= FLOAT1:                                # FWOOM
            k = seg(t, FLOAT1, FLOAT1 + 0.7)
            st.update(mouth="o", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                      y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
            if t > FLOAT1 + 0.5: st["mouth"] = "grin"
        if t >= FRONT:
            k = ease(seg(t, FRONT, FRONT + 0.6))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.7, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if BIG_HOP + 0.35 <= t < BONK2:
                bp = button_pos(t); look_at(st, bp[0], bp[1]); st["mouth"] = "o"
            if t >= BONK2:                             # BONK again
                k = seg(t, BONK2, BONK2 + 0.6)
                st.update(y=GROUND - math.sin(k * math.pi) * 55 * (k < 1), squash=1 + 0.1 * math.sin(k * math.pi * 2) * (k < 1),
                          flame=1.35 + 0.4 * math.sin(k * math.pi) * (k < 1), mouth="o" if t < BONK2 + 0.7 else "grin",
                          blink=1.0 if t < BONK2 + 0.18 else 0.0, lookx=0.7 if t < BONK2 + 1.1 else 0.0, looky=0.0)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
SPR_COL = [(255, 110, 130), (120, 220, 150), (255, 214, 90), (140, 190, 255), (255, 255, 240), (230, 150, 255)]
FW_P = []
for (f0, fx, fy, R) in FW:
    n = 34 if R < 300 else 62
    FW_P.append([dict(a=i / n * 6.283 + _r.uniform(-0.08, 0.08), v=R * _r.uniform(0.75, 1.05), rot=_r.uniform(0, 6.28),
                      col=_r.choice(SPR_COL)) for i in range(n)])
GATHER_PT = (1480, 360)

def gather_xy(t):
    if t < GATHER1: return GATHER_PT
    k = ease(seg(t, GATHER1, FLOAT1)); fx = RX2
    return lerp(GATHER_PT[0], fx, k), lerp(GATHER_PT[1], flame_y(0.32) + 20, k)

def sprinkle(d, x, y, ang, col, a, L=11):
    dx, dy = math.cos(ang) * L, math.sin(ang) * L
    d.line((x - dx, y - dy, x + dx, y + dy), fill=col + (int(255 * a),), width=9)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    c = ck_state(t)
    if c["warm"] > 0.02:
        add_glow(frame, c["x"], GROUND - 150 - c["lift"], 300, (255, 170, 110), 0.35 * c["warm"])
    hh = clamp(c["lift"] / 200); sw = 80 * (1 - 0.5 * hh) + 60 * math.sin(math.radians(abs(c["rot"])))
    d.ellipse((c["x"] - sw - 60 * math.sin(math.radians(abs(c["rot"]))), GROUND - 10, c["x"] + sw * 0.6, GROUND + 14), fill=(5, 0, 15, int(100 * (1 - 0.6 * hh))))
    draw_cookie(frame, t, c)

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    bp = button_pos(t)
    if bp: draw_button(d, bp[0], bp[1], BTN[0], 1.0)
    for tb in (BONK, BONK2):                            # bonk stars
        if tb <= t < tb + 0.45:
            k = seg(t, tb, tb + 0.45)
            for j in range(4):
                a = -math.pi / 2 + (j - 1.5) * 0.6; r = 40 + 50 * ease_out(k)
                x = (RX0 if tb == BONK else RX) + 10 + math.cos(a) * r; y = HEAD_TOP + math.sin(a) * r * 0.6
                d.polygon(star_poly(x, y, 12 * (1 - k) + 3, t * 4), fill=(255, 236, 160, int(255 * (1 - k))))
    if THUNK <= t < THUNK + 0.5:                        # thunk dust
        k = seg(t, THUNK, THUNK + 0.5)
        for j in range(7):
            x = CX - 260 + j * 50; y = GROUND - 8 - 40 * ease_out(k) * (0.5 + 0.5 * math.sin(j * 1.7)); r = 12 * (1 - k)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 224, 240, int(200 * (1 - k))))
    if SHARE - 0.15 <= t < SHARE + 0.45:               # THE SHARE: flame to the cookie, a spark jumps
        fx, fy = flame_tip(rs); ex, ey = CX - 200, GROUND - 70
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.2, SHARE + 0.45)))
        k = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 60
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if WARM0 <= t < WARM0 + 1.4:                        # warm burst
        kk = seg(t, WARM0, WARM0 + 1.4)
        add_glow(frame, CX - 140, GROUND - 60, 420 * ease_out(kk), (255, 170, 110), 0.5 * (1 - kk))
        for j in range(18):
            a = j / 18 * 6.283; dist = 260 * ease_out(kk)
            x = CX - 140 + math.cos(a) * dist; y = GROUND - 60 + math.sin(a) * dist * 0.5; rr = 7 * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 230, 170, int(255 * (1 - kk))))
    if POP <= t < POP + 0.5:                            # pop!
        k = seg(t, POP, POP + 0.5)
        add_glow(frame, CX2, GROUND - 160, 140 * ease_out(k), (255, 120, 130), 0.6 * (1 - k))
    # fireworks
    for i, (f0, fx, fy, R) in enumerate(FW):
        c0 = ck_state(f0 - 0.05)
        if f0 <= t < f0 + 0.5:                          # rocket trail from its tummy up to the sky
            k = ease_out(seg(t, f0, f0 + 0.5)); sx0, sy0 = c0["x"], GROUND - 150 - c0["lift"]
            for j in range(6):
                kj = max(0, k - j * 0.05)
                x = lerp(sx0, fx, kj); y = lerp(sy0, fy, kj)
                add_glow(frame, x, y, 30, BTN[i], 0.4 * (1 - j / 6)); d.ellipse((x - 7 + j, y - 7 + j, x + 7 - j, y + 7 - j), fill=BTN[i] + (255,))
        b0 = f0 + 0.5
        end = GATHER0 if i < 2 else GATHER1
        if b0 <= t < end:
            k = seg(t, b0, b0 + 1.6)
            add_glow(frame, fx, fy, R * 1.6 * ease_out(seg(t, b0, b0 + 0.4)), BTN[i], 0.55 * (1 - seg(t, b0, b0 + 1.2)))
            ga = 1.0
            if i < 2: ga = 1 - seg(t, b0 + 1.2, b0 + 1.9)
            for p in FW_P[i]:
                dist = p["v"] * ease_out(k)
                x = fx + math.cos(p["a"]) * dist; y = fy + math.sin(p["a"]) * dist + 60 * k * k
                if i == 2 and t >= GATHER0:            # the last one gathers into one light
                    gk = ease(seg(t, GATHER0, GATHER1)); x = lerp(x, GATHER_PT[0], gk); y = lerp(y, GATHER_PT[1], gk)
                a = ga * (0.55 + 0.45 * math.sin(t * 9 + p["rot"] * 3) ** 2)
                if a > 0.02: sprinkle(d, x, y, p["rot"] + t * 2, p["col"], a)
    if GATHER0 + 0.3 <= t < FLOAT1 + 0.02:              # the one light floats to his flame
        x, y = gather_xy(t); g = seg(t, GATHER0 + 0.3, GATHER1)
        add_glow(frame, x, y, 140 + 60 * g, (255, 210, 150), 0.75 * g + 0.2)
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(255, 248, 225, int(255 * max(0.3, g))))
    if FLOAT1 <= t < FLOAT1 + 1.6:                      # FWOOM
        kk = seg(t, FLOAT1, FLOAT1 + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 200, 120), 0.65 * (1 - kk))
        for j, p in enumerate(FW_P[2][:22]):
            dist = p["v"] * 0.5 * ease_out(kk)
            x = fx + math.cos(p["a"]) * dist; y = fy + 60 + math.sin(p["a"]) * dist * 0.7 + 150 * kk * kk
            sprinkle(d, x, y, p["rot"], p["col"], 1 - kk, 8)

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1460, 820, 1.55), (2.0, 1440, 830, 1.6), (4.8, 1440, 840, 1.65), (8.0, 1440, 860, 1.7), (10.6, 1440, 820, 1.6),
        (13.9, 1460, 700, 1.3), (14.3, 1480, 600, 1.12), (17.7, 1470, 600, 1.12), (19.0, 1440, 760, 1.4), (19.6, 1440, 800, 1.5),
        (24.5, 1440, 800, 1.5)])
    for t0 in (THUNK, BONK, BONK2):
        if t0 <= t < t0 + 0.3:
            a = (1 - seg(t, t0, t0 + 0.3)) * 6; cy += math.sin(t * 90) * a
    return cx, cy, z

def camera_v(t):
    Z0 = 1 / 0.85
    cx, cy, z = keyframes(t, [(0.0, 1580, 790, Z0 * 1.03), (2.0, 1570, 800, Z0 * 1.05), (4.8, 1560, 810, Z0 * 1.07),
                              (8.0, 1560, 820, Z0 * 1.08), (10.6, 1560, 800, Z0 * 1.04), (13.9, 1570, 760, Z0),
                              (17.7, 1570, 740, Z0), (19.6, 1560, 790, Z0 * 1.04), (24.5, 1560, 790, Z0 * 1.04)])
    for t0 in (THUNK, BONK, BONK2):
        if t0 <= t < t0 + 0.3:
            a = (1 - seg(t, t0, t0 + 0.3)) * 6; cy += math.sin(t * 90) * a
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.9, [57, 60, 64], 45), (1.9, 3.2, [53, 57, 60], 41), (3.2, 4.8, [55, 59, 62], 43),
        (4.8, 7.6, [57, 60, 64], 45), (7.6, 9.4, [50, 53, 57], 38), (9.4, 10.7, [53, 56, 60], 41),
        (10.7, 12.6, [55, 59, 62, 65], 43), (12.6, 14.3, [60, 64, 67, 72], 48), (14.3, 17.7, [53, 57, 60, 64], 41),
        (17.7, 24.3, [60, 64, 67, 71], 48)])
    # hook: running ... trip ... button flies ... BONK
    for i in range(5): snd.add(snd.tok(1300 + (i % 2) * 200, 0.05), 0.02 + i * 0.09, 0.07, 0.3)
    snd.add(snd.boing(700, 300, 0.3), TRIP, 0.06, 0.3)
    snd.add(snd.tok(160, 0.12), FLAT, 0.12, 0.3); snd.add(snd.noise(0.35, 2200, 500, lambda x: np.exp(-x * 10)), FLAT, 0.1, 0.3)
    snd.add(snd.boing(500, 1300, 0.4), 0.6, 0.05, 0.2)
    snd.add(snd.tok(900, 0.06), BONK, 0.16, -0.2); snd.add(snd.boing(900, 500, 0.25), BONK + 0.03, 0.06, -0.2)
    for j, tt in enumerate((1.55, 1.72, 1.84)): snd.add(snd.tok(1100 - j * 100, 0.04), tt, 0.06 - j * 0.015, 0.0)
    snd.add(snd.boing(400, 800, 0.4), UP0, 0.04, 0.3)
    snd.play(THEME, 1.9, 0.42, 0.10)
    snd.steps(2.45, 3.15, math.pi / 6, 0.08, (700, 850), -0.2)
    # joke: too stiff ... creak ... THUNK
    for j in range(3): snd.add(snd.noise(0.25, 300, 600, lambda x: np.sin(x * math.pi)), TRY0 + 0.1 + j * 0.25, 0.05, 0.3)
    snd.add(snd.boing(900, 250, 0.9), TIP0, 0.05, 0.3)
    snd.add(snd.tok(120, 0.16), THUNK, 0.2, 0.2); snd.add(snd.noise(0.4, 1500, 400, lambda x: np.exp(-x * 9)), THUNK, 0.12, 0.2)
    for j in range(6): snd.add(snd.tok(1500, 0.03), 7.05 + j * 0.18, 0.04, 0.3)
    snd.play([(76, 1), (72, 1), (69, 1.5), (68, 2)], 7.8, 0.42, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), 9.45, 0.06)
    snd.add(snd.musicbox(84), 9.6, 0.11, -0.2); snd.add(snd.musicbox(91), 9.75, 0.12, 0.2)
    snd.steps(10.15, 10.65, math.pi / 6, 0.07, (700, 850), 0.0)
    # THE SHARE (signature ting) ... warm ... spring up ... pop
    snd.share_ting(SHARE)
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), WARM0 + i * 0.05, 0.07, -0.5 + i * 0.16)
    snd.add(snd.boing(300, 1000, 0.45), SPRING0, 0.08, 0.3)
    snd.play(THEME_B, 12.6, 0.34, 0.08, pan=0.3)
    snd.add(snd.tok(1400, 0.05), POP, 0.1, 0.3); snd.add(snd.boing(600, 1200, 0.2), POP + 0.02, 0.06, 0.3)
    # three sprinkle fireworks, bigger each time
    for i, (f0, fx, fy, R) in enumerate(FW):
        snd.add(snd.boing(500, 1500 + i * 200, 0.5), f0, 0.05, 0.1)
        snd.add(snd.noise(0.9 + i * 0.3, 3000, 600, lambda x: np.exp(-x * 5)), f0 + 0.5, 0.08 + i * 0.03, 0.0)
        for j, m in enumerate([72, 76, 79, 84, 88][:3 + i]): snd.add(snd.musicbox(m + i * 2, 2.2, 1.8), f0 + 0.5 + j * 0.05, 0.06, -0.4 + j * 0.2)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), GATHER0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FLOAT1, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FLOAT1 + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # callback: the big happy jump ... BONK again
    snd.add(snd.boing(350, 1200, 0.5), BIG_HOP, 0.07, 0.3)
    snd.add(snd.boing(500, 1300, 0.35), BIG_HOP + 0.35, 0.05, 0.2)
    snd.add(snd.tok(900, 0.06), BONK2, 0.16, -0.2); snd.add(snd.boing(900, 500, 0.25), BONK2 + 0.03, 0.06, -0.2)
    snd.add(snd.tok(1100, 0.04), BONK2 + 0.55, 0.05, 0.0)
    snd.ambience()
    snd.title_music()
