"""Episode 38 "The Little Broom"
Beat: meet (a little witch broom falls out of the night sky; at frame 0 it is in the air, its warm glow fading,
      and it falls right by Ranta; flop!)
      -> flop! Ranta hops, steps back -> stare
      -> sad (it tries to fly back up three times, lower each time; its handle bends over, its straw hangs down, gray and cold)
      -> idea -> share the light -> the broom glows gold, its purple band lights up, it stands tall and smiles
      -> joy together (two little hops)
      -> one big flight, high into the stars; at the top it spins, and a ring of gold, purple and orange lights comes out
      -> the ring pulls in to one big warm light; the broom floats back down, soft and slow
      -> the big light floats down, bigger, into Ranta's fire
      -> Ranta faces front and smiles; the broom hops with him
Vertical-first: everything stays within x = 1100..1720; the big motion is up and down.
Experiment H1: treated (EP_NO 38 is even) -> a Halloween partner (a little witch broom).
Experiment H2: control ((38 // 2) % 2 == 1) -> no END_NOTE, no follow line in the post.
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 38
EP_TITLE = "The Little Broom"
SYNOPSIS = "A little witch broom falls on the roof, and its warm glow goes out. Ranta shares his fire, and the broom glows gold again. It flies up into the stars, and a big light comes back to make Ranta's fire bigger."
STORY = 26.0
DUR = STORY + TITLE_LEN
CAPTION = None                   # the broom falling is the hook
BLINKS = auto_blinks(DUR - 3.5, seed=EP_NO)
INK = (58, 36, 40, 255)
START_X = 1280
BACK_X = 1215
CLOSE_X = 1300
PX = 1515                        # broom x
SIT_Y = GROUND - 14              # broom feet on the roof
CY = -120                        # body center above the feet
RB = 90                          # body radius
POSTER_T = 23.0
DROP1 = 0.9                      # it lands (flop!)
FALL_H = 470                     # it starts this high above the roof at t=0
GLOW_T = 12.9
TRIES = (5.2, 5.9, 6.6)
FLY0 = 15.9                      # the big jump
TOP_T = 17.4                     # at the top, in the stars
WC = (PX, 300)                   # where the new stars ring is
SPIN0, SPIN1 = 17.4, 18.0        # it spins at the top
PEAK = 18.9                      # the lights pull in to one big light
SLIDE0, LAND_T = 19.0, 20.2      # it floats back down
BALL = WC
DOWN0, DOWN1 = 19.6, 21.0        # the big light floats down into the fire
FLAME_TIP = (CLOSE_X, GROUND - (372 + 110 * 0.32) * 1.25)
FRONT = 22.3
JOY = (23.2, 24.0)

_r = random.Random(3838)

def stars():
    s = base_stars(seed=383)
    for i in range(12):                               # the big light wakes a few new stars
        s.append(dict(x=_r.uniform(1150, 1850), y=_r.uniform(80, 520), s=_r.uniform(4, 7), ph=_r.uniform(0, 6), sp=2.0,
                      on=PEAK + 0.5 + i * 0.07))
    return s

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

def ranta_state(t):
    st = ranta(x=START_X)
    b = broom_state(t); gx, gy = b["x"], b["y"] + CY
    if t < DROP1:                                     # a little broom falls from high above, losing its glow; he watches it fall
        st.update(mouth="o"); look_at(st, gx, gy)
    elif t < 1.6:                                     # flop -> surprise hop
        k = seg(t, DROP1, 1.6)
        st.update(mouth="o", lookx=1.0, looky=0.2, y=GROUND - math.sin(k * math.pi) * 85,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi),
                  lean=-0.15 * math.sin(k * math.pi))
    elif t < 2.3:                                     # one step back
        k = seg(t, 1.6, 2.3)
        st["x"] = lerp(START_X, BACK_X, ease(k)); st["walking"] = 1.6 < t < 2.25; st["walk"] = t * 10
        st["y"] = GROUND - abs(math.sin(t * 10)) * 8 * st["walking"]; st["lean"] = -0.06 * st["walking"]
        st.update(mouth="o", lookx=1.0, looky=0.3)
    elif t < 3.4:                                     # stare
        st.update(x=BACK_X, mouth="line"); look_at(st, gx, gy)
    elif t < 5.0:                                     # walk closer, still staring
        walk_seg(st, t, 3.4, 5.0, BACK_X, CLOSE_X, rate=6, bob=9)
        st.update(mouth="line", lean=0.08 * st["walking"]); look_at(st, gx, gy)
    else:
        st.update(x=CLOSE_X, mouth="line"); look_at(st, gx, gy)
    if 7.4 <= t < 9.4:                                # sad
        k = ease(seg(t, 7.4, 8.1))
        st.update(sad=k, mouth="sad", lookx=1.0, looky=0.6, flame=1 - 0.2 * k, lean=0.08 * k)
    if 9.4 <= t < 10.5:                               # idea
        k = seg(t, 9.4, 10.5)
        st.update(sad=0.6 * (1 - ease(k * 3)), mouth="o" if k > 0.2 else "sad", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.8 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.6, lean=0.0)
    if 10.5 <= t < 14.0:                              # share the light
        st.update(lean=0.42 * ease(seg(t, 10.5, 11.2)) * (1 - ease(seg(t, 12.9, 13.6))), lookx=1.0, looky=0.5, mouth="smile",
                  flame=lerp(1.0, 0.32, ease(seg(t, 11.0, 12.9))), glassb=lerp(1.0, 0.72, ease(seg(t, 11.0, 12.9))))
        if t > 13.6: st["mouth"] = "grin"
    if 14.0 <= t < FLY0:                              # joy together
        st.update(flame=0.32, glassb=0.72, mouth="grin"); look_at(st, gx, gy)
        for h0 in (14.6, 15.2):
            if h0 <= t < h0 + 0.5:
                kk = seg(t, h0, h0 + 0.5)
                st.update(y=GROUND - math.sin(kk * math.pi) * 70, squash=1 + 0.1 * math.sin(kk * math.pi * 2))
    if FLY0 <= t < DOWN0:                             # it jumps up to the stars: he looks up, amazed
        st.update(flame=0.32, glassb=0.72, mouth="o" if t < 18.4 else "grin"); look_at(st, gx, gy - 100)
        if t > PEAK - 0.4: st.update(looky=-1.0, lookx=0.6)
    if t >= DOWN0:                                    # the big light floats, bigger, into Ranta's fire
        bx, by = ball_pos(t); look_at(st, bx, by)
        g = ease(seg(t, DOWN1, DOWN1 + 1.0))
        st.update(mouth="o", flame=lerp(0.32, 1.35, g), glassb=lerp(0.72, 1.1, g))
        if t >= DOWN1 + 0.1: st.update(mouth="grin", lookx=0.2, looky=lerp(-1.0, -0.6, ease(seg(t, DOWN1 + 0.1, DOWN1 + 0.8))))
    if t >= FRONT:                                    # face front and smile
        k = ease(seg(t, FRONT, FRONT + 0.6))
        st.update(lookx=lerp(0.2, 0.0, k), looky=lerp(-0.6, 0.1, k), mouth="grin",
                  flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
        for h0 in JOY:
            if h0 <= t < h0 + 0.7:
                kk = seg(t, h0, h0 + 0.7)
                st.update(y=GROUND - math.sin(kk * math.pi) * 100, squash=1 + 0.14 * math.sin(kk * math.pi * 2),
                          flame=st["flame"] + 0.3 * math.sin(kk * math.pi))
    st["blink"] = blink_at(t, BLINKS)
    return st

# ---------------------------------------------------------------- partner: a little witch broom
C_BLINKS = [3.1, 5.6, 14.3, 20.8, 22.0, 24.9]

def bump(t, t0, dur, h):
    """returns (lift, squash) for one jump"""
    if not (t0 <= t < t0 + dur): return 0.0, 1.0
    k = seg(t, t0, t0 + dur)
    if k < 0.18: return 0.0, 1 - 0.2 * math.sin(k / 0.18 * math.pi)
    kk = (k - 0.18) / 0.82
    lift = math.sin(kk * math.pi) * h
    sq = 1 + 0.1 * math.sin(kk * math.pi) if kk < 0.85 else 1 - 0.18 * math.sin((kk - 0.85) / 0.15 * math.pi)
    return lift, sq

TOP_Y = WC[1] - CY               # feet y when the body is at the ring center

def broom_state(t):
    # curl: 0 = ears up, standing tall (happy), 1 = ears hang, sitting low (sad); flap = ear and tail wave
    c = dict(x=PX, y=SIT_Y, rot=0.0, sq=1.0, curl=0.6, flap=0.0, lit=0.0, frost=1.0,
             eyes=1, mouth=0, shake=0.0, lx=0.0, ly=0.0, fade=0.0)
    if t < DROP1:                                     # it falls out of the stars; its glow fades
        k = seg(t, 0.0, DROP1)
        c.update(y=SIT_Y - FALL_H * (1 - k * k), rot=0.35 * (1 - k) - 0.1, curl=0.15 + 0.4 * k, flap=math.sin(t * 22),
                 mouth=2, eyes=1, lx=-0.3, ly=-0.6, fade=1 - k, shake=0.2)
    elif t < 1.6:                                     # flop: it lands, bounces once
        k = seg(t, DROP1, 1.6)
        lift = math.sin(clamp((k - 0.15) / 0.5) * math.pi) * 60 if k > 0.15 else 0
        c.update(y=SIT_Y - lift, mouth=2 if k < 0.5 else 0, eyes=0 if k < 0.45 else 1,
                 sq=1 - 0.25 * math.sin(clamp(k * 6) * math.pi), curl=0.55 + 0.2 * k, flap=0.6 * math.sin(clamp(k * 2) * math.pi * 2),
                 rot=-0.1 * (1 - ease(k)))
    elif t < 5.2:
        c.update(shake=0.7, lx=-1.0, ly=0.1, curl=0.75)
    elif t < 7.4:                                     # it tries to jump back up to the stars ... lower each time
        c.update(shake=0.4, lx=0.0, ly=-1.0, curl=0.7)
        for i, t0 in enumerate(TRIES):
            if t0 <= t < t0 + 0.6:
                lift, sq = bump(t, t0, 0.6, 200 - i * 60)
                kk = seg(t, t0, t0 + 0.6)
                c.update(y=SIT_Y - lift, sq=sq, curl=0.2 + i * 0.2, flap=math.sin(kk * math.pi * 4) * 0.6, eyes=1, ly=-1.0,
                         rot=math.sin(kk * math.pi) * 0.1 * (1 if i % 2 else -1))
        if t >= 7.0:
            k = ease(seg(t, 7.0, 7.4)); c.update(sq=1 - 0.12 * k, curl=0.7 + 0.3 * k, eyes=0, ly=0.4)   # it droops
    elif t < GLOW_T:                                  # dark, cold and gray; ears hang down
        c.update(sq=0.88, curl=1.0, eyes=0, shake=0.8, ly=0.4)
    elif t < 14.0:                                    # the light comes in: it glows, its ears lift
        k = ease(seg(t, GLOW_T, 13.6)); u = ease(seg(t, 13.2, 13.7))
        c.update(lit=k, frost=1 - k, shake=0.8 * (1 - k), sq=lerp(0.88, 1.0, u), curl=lerp(1.0, 0.0, u),
                 flap=0.5 * math.sin(seg(t, 13.2, 14.0) * math.pi * 3), eyes=1 if t > 13.6 else 0, mouth=1 if t > 13.7 else 0,
                 lx=-1.0, ly=0.0)
        if 13.6 <= t < 14.0: c["sq"] = 1 + 0.1 * math.sin(seg(t, 13.6, 14.0) * math.pi)
    else:
        c.update(lit=1.0, frost=0.0, eyes=1, mouth=1, lx=-1.0, ly=0.0, curl=0.0, flap=math.sin(t * 5) * 0.1)
        if t < FLY0:
            for h0 in (14.6, 15.2):
                lift, sq = bump(t, h0, 0.5, 60)
                if h0 <= t < h0 + 0.5: c.update(y=SIT_Y - lift, sq=sq, eyes=2, flap=math.sin(seg(t, h0, h0 + 0.5) * math.pi) * -0.5)
        elif t < TOP_T:                               # one big jump, high into the stars
            k = seg(t, FLY0, TOP_T)
            if k < 0.2:
                c.update(sq=1 - 0.22 * math.sin(k / 0.2 * math.pi), ly=-1.0, lx=0.0)
            else:
                kk = ease_out((k - 0.2) / 0.8)
                c.update(y=lerp(SIT_Y, TOP_Y, kk), sq=1.1 - 0.1 * kk, curl=0.2, flap=math.sin(t * 20) * 0.6, eyes=2, ly=-1.0, lx=0.0)
        elif t < SLIDE0:                              # at the top it spins, and a ring of light comes out
            k = seg(t, SPIN0, SPIN1)
            c.update(y=TOP_Y + math.sin(t * 6) * 6, flap=math.sin(t * 14) * 0.6, eyes=2 if t < SPIN1 else 1,
                     mouth=2 if 18.2 < t < 18.8 else 1, ly=0.0, lx=0.0, rot=ease(k) * math.pi * 2)
        elif t < LAND_T:                              # it floats back down, soft like a cloud
            k = seg(t, SLIDE0, LAND_T)
            c.update(y=lerp(TOP_Y, SIT_Y, ease(k)), eyes=2, ly=0.5, lx=-0.4, curl=0.1, rot=math.sin(k * math.pi * 3) * 0.12)
        elif t < DOWN1 + 0.3:                         # it sits and looks up at the big light
            k = seg(t, LAND_T, LAND_T + 0.3)
            c.update(ly=-1.0, lx=-0.3, sq=1 - 0.12 * math.sin(k * math.pi))
            if t > DOWN0: c.update(lx=-0.9, ly=lerp(-1.0, 0.0, ease(seg(t, DOWN0, DOWN1))))
        else:                                         # it stands by him, warm and happy
            c.update(lx=-0.6, ly=0.2)
            if t >= FRONT:
                c["eyes"] = 2
                for h0 in JOY:
                    lift, sq = bump(t, h0, 0.7, 110)
                    if h0 <= t < h0 + 0.7: c.update(y=SIT_Y - lift, sq=sq, flap=-0.5 * math.sin(seg(t, h0, h0 + 0.7) * math.pi))
    return c

def _unused_flipper_poly(X, Y, ax, ay, side, ang, L=74, W=26):
    """a soft leaf: ang 0 = hangs down, bigger = lifts out to the side"""
    dx, dy = side * math.sin(ang), math.cos(ang)
    nx, ny = -dy * side, dx * side
    pts_l, pts_r = [], []
    for i in range(9):
        s = i / 8
        w = W / 2 * math.sin(math.pi * (0.12 + 0.88 * s)) if s < 1 else 0
        cx, cy = ax + dx * L * s, ay + dy * L * s
        pts_l.append((X(cx + nx * w), Y(cy + ny * w))); pts_r.append((X(cx - nx * w), Y(cy - ny * w)))
    return pts_l + pts_r[::-1], (X(ax), Y(ay)), (X(ax + dx * L * 0.85), Y(ay + dy * L * 0.85))

def draw_broom(frame, t, c):
    S = 820; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2 + 230
    sq = c["sq"]; sx, sy = 1 / sq ** 0.5, sq
    X = lambda v: ox + v * sx
    Y = lambda v: oy + v * sy
    lit = max(c["lit"], 0.75 * c["fade"])
    straw = mix((158, 150, 154), (240, 184, 84), lit)       # warm gold straw
    straw2 = mix((128, 120, 126), (204, 130, 50), lit)      # straw lines
    band = mix((120, 112, 130), (150, 90, 210), lit)        # purple band
    wood = mix((118, 110, 116), (156, 98, 58), lit)         # brown handle
    cu = c["curl"]
    # handle: stands tall when happy, bends over to the side when sad
    ang = lerp(-0.08, 0.75, cu) + c["flap"] * 0.12
    bx, by = 0, -160
    L = 190; hx, hy = bx + math.sin(ang) * L, by - math.cos(ang) * L
    nx, ny = math.cos(ang) * 11, math.sin(ang) * 11
    hp = [(X(bx - nx), Y(by - ny)), (X(hx - nx), Y(hy - ny)), (X(hx + nx), Y(hy + ny)), (X(bx + nx), Y(by + ny))]
    d.polygon(hp, fill=wood + (255,)); d.line(hp + [hp[0]], fill=INK, width=6, joint="curve")
    d.ellipse((X(hx - 15), Y(hy - 15), X(hx + 15), Y(hy + 15)), fill=wood + (255,), outline=INK, width=6)
    # straw bundle: narrow at the top, wide at the bottom, with a wavy edge
    wig = c["flap"] * 10
    pts = []
    for i in range(13):
        k = i / 12; yy = -150 + 140 * k
        pts.append((X(-(40 + 46 * k ** 0.8)), Y(yy)))
    for i in range(11):
        k = i / 10; xx = lerp(-86, 86, k)
        pts.append((X(xx + wig * math.sin(k * 6)), Y(-10 + (8 if i % 2 else -2) + 4 * cu)))
    for i in range(13):
        k = 1 - i / 12; yy = -150 + 140 * k
        pts.append((X(40 + 46 * k ** 0.8), Y(yy)))
    d.polygon(pts, fill=straw + (255,)); d.line(pts + [pts[0]], fill=INK, width=7, joint="curve")
    for xx in (-56, 56):
        d.line((X(xx * 0.55), Y(-128), X(xx + wig * 0.5), Y(-18)), fill=straw2 + (255,), width=5)
    # purple band at the top of the straw
    d.rounded_rectangle((X(-50), Y(-168), X(50), Y(-136)), radius=12, fill=band + (255,), outline=INK, width=6)
    if lit > 0.3: d.ellipse((X(-36), Y(-162), X(-24), Y(-152)), fill=(255, 255, 255, int(200 * lit)))
    # shine
    d.arc((X(-70), Y(-130), X(-20), Y(-30)), 160, 230, fill=(255, 255, 255, int(80 + 120 * lit)), width=7)
    # face on the straw
    fx, fy = 0, -92 + 8 * cu
    ex_off, ey_off = c["lx"] * 8, c["ly"] * 5
    bl = blink_at(t, C_BLINKS)
    for side in (-1, 1):
        cx, cy = fx + side * 26, fy
        ex, ey = cx + ex_off, cy + ey_off
        if c["eyes"] == 1 and bl < 0.6:
            eh = 22 * (1 - bl) + 4
            d.ellipse((X(ex - 9), Y(ey - eh / 2), X(ex + 9), Y(ey + eh / 2)), fill=(40, 22, 30, 255))
            d.ellipse((X(ex - 5), Y(ey - eh / 2 + 3), X(ex), Y(ey - eh / 2 + 9)), fill=(255, 255, 255, 255))
        elif c["eyes"] == 2:
            d.arc((X(cx - 11), Y(cy - 5), X(cx + 11), Y(cy + 12)), 200, 340, fill=INK, width=6)
        else:
            d.arc((X(cx - 11), Y(cy - 7), X(cx + 11), Y(cy + 7)), 20, 160, fill=INK, width=6)
        d.ellipse((X(fx + side * 50 - 12), Y(fy + 14), X(fx + side * 50 + 12), Y(fy + 27)), fill=(255, 150, 160, 170))
    m = c["mouth"]; mx, my = fx + ex_off * 0.6, fy + 24 + ey_off * 0.6
    if m == 2:
        d.ellipse((X(mx - 8), Y(my - 1), X(mx + 8), Y(my + 15)), fill=(90, 40, 50, 255), outline=INK, width=4)
    elif m == 1:
        d.chord((X(mx - 14), Y(my - 8), X(mx + 14), Y(my + 16)), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=4)
        d.ellipse((X(mx - 6), Y(my + 6), X(mx + 6), Y(my + 13)), fill=(240, 120, 130, 255))
    else:
        d.arc((X(mx - 12), Y(my + 3), X(mx + 12), Y(my + 17)), 205, 335, fill=INK, width=5)
    if abs(c["rot"]) > 0.002:
        lay = lay.rotate(-math.degrees(c["rot"]), resample=Image.BICUBIC, center=(X(0), Y(-120)))
    shake = c["shake"] * c["frost"] * math.sin(t * 47) * 3
    paste(frame, lay, c["x"] - ox + shake, c["y"] - oy)

def draw_partner(frame, t):
    c = broom_state(t)
    cx, cy = c["x"], c["y"] + CY
    d = ImageDraw.Draw(frame, "RGBA")
    if c["lit"] > 0.02:
        add_glow(frame, cx, cy, 420 * (0.5 + 0.5 * c["lit"]), (255, 170, 90), 0.38 * c["lit"])
        add_glow(frame, cx, cy, 240, (255, 236, 190), 0.30 * c["lit"])
    if c["fade"] > 0.02: add_glow(frame, cx, cy, 300, (255, 170, 90), 0.35 * c["fade"])
    if c["frost"] > 0.02 and c["fade"] < 0.5: add_glow(frame, cx, cy, 300, (170, 200, 255), 0.30 * c["frost"] * (1 - c["fade"]))
    hh = clamp((SIT_Y - c["y"]) / 400)
    sw = 130 * (1 - 0.6 * hh)
    d.ellipse((c["x"] - sw, GROUND - 10, c["x"] + sw, GROUND + 18), fill=(5, 0, 15, int(110 * (1 - 0.7 * hh))))
    draw_broom(frame, t, c)
    if c["frost"] > 0.5 and c["shake"] > 0.3:            # shiver marks
        j = math.sin(t * 40) * 4
        for side in (-1, 1):
            for k in (-1, 0, 1):
                x0 = c["x"] + side * 160 + j; y0 = cy - 10 + k * 36
                d.line((x0, y0 - 12, x0 + side * 10, y0 + 12), fill=(200, 220, 255, 220), width=6)

# ---------------------------------------------------------------- effects
SPARKS = [dict(a=_r.uniform(0, 6.28), v=_r.uniform(250, 560), s=_r.uniform(4, 10)) for _ in range(36)]
FROST = [dict(x=_r.uniform(-190, 190), y=_r.uniform(-240, -10), s=_r.uniform(4, 8), ph=_r.uniform(0, 6)) for _ in range(14)]
PUFF = [dict(a=_r.uniform(-2.9, -0.25), v=_r.uniform(80, 220), s=_r.uniform(10, 18)) for _ in range(8)]
FALLCOL = [dict(dx=_r.uniform(-90, 90), dy=_r.uniform(-60, 60), s=_r.uniform(8, 15), c=i % 2, ph=_r.uniform(0, 6)) for i in range(16)]
RING = [(-math.pi / 2 + i * 2 * math.pi / 14, 230 + (i % 3) * 22, i % 3) for i in range(14)]
RCOL = [(200, 150, 255), (255, 214, 120), (255, 170, 90)]

def ball_size(t): return 18 + 62 * ease(seg(t, PEAK, PEAK + 0.6))

def ball_pos(t):
    """the gathered light: high in the sky, then floats down into Ranta's fire"""
    if t < DOWN0: return BALL[0], BALL[1] + math.sin(t * 3) * 6
    k = ease(seg(t, DOWN0, DOWN1))
    return lerp(BALL[0], FLAME_TIP[0], k) + math.sin(k * math.pi * 2) * 50, lerp(BALL[1], FLAME_TIP[1] - 30, k)

def ring_pt(i, t):
    a, L, _ = RING[i]
    out = ease_out(seg(t, SPIN0 + 0.15 + i * 0.03, SPIN0 + 0.75 + i * 0.03))
    pull = ease(seg(t, PEAK, PEAK + 0.6))
    r = L * out * (1 - pull)
    return WC[0] + math.cos(a + 0.4 * out) * r, WC[1] + math.sin(a + 0.4 * out) * r * 0.9, out

def draw_ring(frame, t):
    """a ring of light and new stars comes out, then pulls in to one big light"""
    d = ImageDraw.Draw(frame, "RGBA")
    pull = ease(seg(t, PEAK, PEAK + 0.6))
    pts = [ring_pt(i, t) for i in range(len(RING))]
    shown = [(x, y) for x, y, o in pts if o > 0.05]
    if len(shown) > 1 and pull < 0.9:                  # the ring of light
        a_ = int(200 * (1 - pull))
        line = shown + ([shown[0]] if len(shown) == len(RING) else [])
        for x, y in shown[::2]: add_glow(frame, x, y, 70, (255, 170, 80), 0.35 * (1 - pull))
        d.line(line, fill=(255, 170, 120, a_), width=18, joint="curve")
        d.line(line, fill=(255, 240, 210, a_), width=7, joint="curve")
    for i in range(len(RING)):
        x, y, out = pts[i]
        if out <= 0.01: continue
        col = RCOL[RING[i][2]]
        r = (7 + 5 * out) * (1 - 0.5 * pull) * (0.85 + 0.15 * math.sin(t * 9 + i))
        add_glow(frame, x, y, r * 5, col, 0.55)
        if out > 0.9 and pull < 0.1:
            d.polygon(star_poly(x, y, r * 1.8, t * 0.6 + i), fill=(255, 246, 214, 255))
        else:
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 246, 214, 255))


def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame)
    c = broom_state(t)
    if t < DROP1 + 0.6:                               # falling: its glow falls off it as dots that fade away
        for i, p in enumerate(FALLCOL):
            t0 = i * 0.05
            if t < t0: continue
            k = seg(t, t0, t0 + 0.9)
            if k >= 1: continue
            src = broom_state(t0)
            x = src["x"] + p["dx"] + math.sin(t * 3 + p["ph"]) * 10; y = src["y"] + CY + p["dy"] - 80 * k
            col = (200, 150, 255) if p["c"] == 0 else (255, 210, 110)
            r = p["s"] * (1 - k)
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(220 * (1 - k)),))
    if c["frost"] > 0.05 and t > DROP1:               # cold: frost bits sparkle around it
        for p in FROST:
            a = int(160 * c["frost"] * (0.5 + 0.5 * math.sin(t * 4 + p["ph"])))
            x, y = c["x"] + p["x"], c["y"] + p["y"]
            d.ellipse((x - p["s"] / 2, y - p["s"] / 2, x + p["s"] / 2, y + p["s"] / 2), fill=(210, 225, 255, a))
    if FLY0 + 0.3 <= t < TOP_T:                       # a soft trail of light behind the big jump
        for i in range(1, 10):
            tt = t - i * 0.05
            if tt < FLY0 + 0.3: break
            cc = broom_state(tt); add_glow(frame, cc["x"], cc["y"] + CY, 80 * (1 - i / 11), (255, 220, 150), 0.4 * (1 - i / 10))
    if SPIN0 <= t < PEAK + 0.65: draw_ring(frame, t)
    draw_partner(frame, t)
    if DROP1 <= t < DROP1 + 0.9:                      # flop: a puff of dust as it lands
        kk = seg(t, DROP1, DROP1 + 0.9)
        for p in PUFF:
            x = PX + math.cos(p["a"]) * p["v"] * 1.2 * ease_out(kk); y = GROUND - 20 + math.sin(p["a"]) * p["v"] * 0.5 * ease_out(kk)
            r = p["s"] * (0.6 + 0.6 * kk)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 140, 160, int(170 * (1 - kk))))
    if 11.0 <= t < 13.1:                              # the shared light travels from Ranta's flame into the broom
        sx, sy = flame_tip(rs); ex, ey = PX, SIT_Y + CY
        for i in range(10):
            kk = ease(seg(t - i * 0.04, 11.0, 12.9)); x = lerp(sx, ex, kk); y = lerp(sy, ey, kk) - math.sin(kk * math.pi) * 170
            if kk <= 0 or kk >= 1: continue
            if i == 0:
                add_glow(frame, x, y, 120, (255, 190, 100), 0.9); d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(255, 245, 200, 255))
            else:
                add_glow(frame, x, y, 50, (255, 170, 80), 0.5 * (1 - i / 10))
    if GLOW_T <= t < GLOW_T + 2.0:                    # it glows: burst
        kk = seg(t, GLOW_T, GLOW_T + 2.0); cx_, cy_ = PX, SIT_Y + CY
        add_glow(frame, cx_, cy_, 600 * ease_out(kk), (255, 210, 140), 0.7 * (1 - kk))
        for j, sp in enumerate(SPARKS):
            dist = sp["v"] * ease_out(kk)
            x = cx_ + math.cos(sp["a"]) * dist; y = cy_ + math.sin(sp["a"]) * dist * 0.7 + 200 * kk * kk; rr = sp["s"] * (1 - kk)
            col = (255, 200, 130) if j % 2 else (255, 246, 214)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col + (int(255 * (1 - kk)),))
    if LAND_T <= t < LAND_T + 0.6:                    # a soft ring of light where it lands
        k = seg(t, LAND_T, LAND_T + 0.6); r = 80 + 200 * ease_out(k)
        d.ellipse((PX - r, GROUND - r * 0.18, PX + r, GROUND + r * 0.18), outline=(255, 220, 160, int(200 * (1 - k))), width=6)

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame)
    if PEAK <= t < DOWN1 + 0.05:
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

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1450, 760, 1.4), (1.0, 1440, 870, 1.75), (3.4, 1470, 860, 1.65), (7.4, 1470, 880, 1.8), (10.0, 1470, 880, 1.8),
        (14.0, 1470, 850, 1.6), (15.9, 1470, 760, 1.3), (17.0, 1470, 600, 1.12), (19.0, 1470, 600, 1.12),
        (20.0, 1460, 700, 1.25), (21.4, 1460, 760, 1.4), (26.0, 1460, 790, 1.5)])
    if DROP1 <= t < DROP1 + 0.4:
        a = (1 - seg(t, DROP1, DROP1 + 0.4)) * 10; cx += math.sin(t * 90) * a; cy += math.cos(t * 77) * a
    return cx, cy, z

def camera_v(t):
    Z0 = 1 / 0.85
    cx, cy, z = keyframes(t, [(0.0, 1450, 780, Z0 * 1.08), (1.0, 1440, 850, Z0 * 1.1), (14.6, 1440, 850, Z0 * 1.08),
                              (15.9, 1450, 760, Z0), (17.2, 1450, 680, Z0), (19.6, 1450, 680, Z0), (21.4, 1450, 720, Z0),
                              (22.8, 1440, 800, Z0 * 1.04), (26.0, 1440, 800, Z0 * 1.04)])
    if DROP1 <= t < DROP1 + 0.4:
        a = (1 - seg(t, DROP1, DROP1 + 0.4)) * 10; cx += math.sin(t * 90) * a; cy += math.cos(t * 77) * a
    return cx, cy, z


# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.0, [57, 60, 64], 45), (1.0, 3.4, [53, 57, 60], 41), (3.4, 5.0, [55, 59, 62], 43),
        (5.0, 7.4, [50, 53, 57], 38), (7.4, 9.4, [57, 60, 64], 45), (9.4, 10.5, [53, 56, 60], 41),
        (10.5, 12.9, [55, 59, 62, 65], 43), (12.9, 14.0, [57, 60, 64, 67], 45), (14.0, 15.9, [60, 64, 67, 72], 48),
        (15.9, 17.4, [53, 57, 60, 64], 41), (17.4, 19.6, [55, 59, 62, 67], 43), (19.6, 25.8, [60, 64, 67, 71], 48)])
    # hook: it falls out of the stars from frame 0, its glow fading (falling notes)
    snd.add(snd.noise(1.0, 1500, 400, lambda x: np.sin(np.pi * np.clip(x / 1.0, 0, 1)) ** 2), 0.0, 0.06, 0.3)
    for i, m in enumerate([93, 88, 84, 81, 76]):
        snd.add(snd.musicbox(m, 0.5, 7), 0.02 + i * 0.16, 0.06 - i * 0.008, 0.4)
    # flop!
    snd.add(snd.thump(), DROP1, 0.16, 0.4)
    snd.add(snd.tok(700, 0.1), DROP1, 0.08, 0.4)
    snd.add(snd.tok(600, 0.08), DROP1 + 0.4, 0.05, 0.4)
    snd.add(snd.noise(0.25, 900, 300, lambda x: np.exp(-x * 14)), DROP1, 0.06, 0.4)
    # surprise
    snd.add(snd.boing(500, 900, 0.3), DROP1 + 0.08, 0.08)
    snd.steps(1.65, 2.25, math.pi / 10, 0.07)
    # stare: the theme, once
    snd.play(THEME, 2.3, 0.42, 0.10)
    snd.steps(3.45, 4.95, math.pi / 6, 0.08, (700, 850), 0.1)
    # it tries to jump back up ... lower each time
    for i, t0 in enumerate(TRIES):
        snd.add(snd.boing(260 - i * 40, 420 - i * 80, 0.3), t0 + 0.1, 0.06 - i * 0.015, 0.4)
        snd.add(snd.tok(1100 - i * 150), t0 + 0.55, 0.05 - i * 0.012, 0.4)
    snd.add(snd.noise(0.7, 1800, 600, lambda x: np.exp(-x * 4)), 7.0, 0.04, 0.4)
    # sad
    snd.play([(76, 1), (72, 1), (69, 1.5), (68, 2)], 7.5, 0.45, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), 9.45, 0.06)
    snd.add(snd.musicbox(84), 9.6, 0.11, -0.2); snd.add(snd.musicbox(91), 9.75, 0.12, 0.2)
    # share the light
    for i, m in enumerate([67, 71, 74, 77, 79, 83, 86, 89, 91]): snd.add(snd.musicbox(m, 1.5, 3.5), 11.0 + i * 0.21, 0.08, -0.6 + i * 0.15)
    snd.add(snd.noise(1.5, 800, 5000, lambda x: np.sin(np.pi * x / 1.5) ** 2), 11.2, 0.05, 0.3)
    # it glows
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), GLOW_T + i * 0.05, 0.08, -0.5 + i * 0.16)
    snd.add(snd.boing(350, 700, 0.3), 13.6, 0.07, 0.4)
    snd.play(THEME_B, 14.1, 0.4, 0.10, pan=0.3)
    for h in (14.6, 15.2): snd.add(snd.boing(420, 760, 0.3), h, 0.06); snd.add(snd.boing(380, 700, 0.3), h + 0.05, 0.05, 0.4)
    # one big jump up into the stars (rising notes)
    snd.add(snd.boing(300, 1100, 0.6), FLY0 + 0.25, 0.09, 0.4)
    for i in range(9):
        snd.add(snd.musicbox(PENTA[i], 0.8, 5), FLY0 + 0.3 + i * 0.12, 0.05, 0.4 - i * 0.08)
    # it spins, and little lights fly out and make a ring of new stars
    snd.add(snd.noise(0.6, 2000, 6000, lambda x: np.sin(np.pi * np.clip(x / 0.6, 0, 1)) ** 2), SPIN0, 0.04, 0.4)
    for i in range(14): snd.add(snd.musicbox(PENTA[3 + (i * 3) % 8], 1.0, 4), SPIN0 + 0.15 + i * 0.03, 0.04, -0.6 + i * 0.09)
    for i, m in enumerate([79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), PEAK + 0.4 + i * 0.06, 0.07, -0.3 + i * 0.15)
    # it floats back down, soft like a cloud
    snd.add(snd.noise(1.2, 2500, 700, lambda x: np.sin(np.pi * np.clip(x / 1.2, 0, 1)) ** 2), SLIDE0, 0.03, 0.4)
    snd.add(snd.tok(1300, 0.08), LAND_T, 0.06, 0.4)
    # the big light floats down into Ranta's fire
    for i in range(7):
        snd.add(snd.musicbox(PENTA[10 - i], 1.2, 4), DOWN0 + i * 0.2, 0.04, 0.4 - i * 0.1)
    for i, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 2.5, 1.5), DOWN1 + i * 0.08, 0.08, -0.3 + i * 0.2)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.05, 0.05, 0.4)
    snd.ambience()
    snd.title_music()
