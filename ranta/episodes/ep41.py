"""Episode 41 "A Song for the Stars"
Beat: frame 0 -> a tiny round winter bird already sits by Ranta, gray-blue and shivering; a snowflake lands on its beak
      -> it breathes in ... ACHOO! the tiny sneeze rolls it over backwards (hook + joke) -> Ranta hops (surprise)
      -> stare -> walks closer
      -> sad: the bird tries to sing twice; only a tiny gray note comes out and falls; it droops, an icy tear
      -> Ranta is sad (blue fire) -> idea
      -> share: one spark from his fire flies into the bird's chest -> it glows warm and POOF, fluffs up big and round
      -> JOKE 2: Ranta does a happy hop; the bird copies him ... but it is so round it rolls forward and bumps into Ranta; it laughs
      -> PEAK (new): the bird sings; glowing notes rise up the sky one by one, and each one lights a new star
      -> the new stars send their light to one point -> one bright light floats down into Ranta's fire (1.35)
      -> Ranta faces front and smiles; they hop together
      -> button: a snowflake lands on the beak again ... tiny achoo ... and this time it stays up (callback)
Changes vs ep38-40: first image (a sneeze rolls it over; not falling, not lights popping, not steam), partner type (animal),
title form ("A ... for the ..."), peak (song notes that light new stars; not a sky of snow, not a heart, not rings/jumps).
Refs: USE NEXT 1 (one tiny joke: sneeze roll + copy-hop roll), 2 (frame 0 shows the problem, read in one second).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 41
EP_TITLE = "A Song for the Stars"
SYNOPSIS = "A tiny bird is so cold that it cannot sing, and one sneeze rolls it right over! Ranta shares a spark, the bird fluffs up warm, and its song lights new stars in the sky."
STORY = 26.0
DUR = STORY + TITLE_LEN
CAPTION = None
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
START_X = 1255
CLOSE_X = 1320
PX = 1600                        # bird x
G = 1.5                          # bird size
SIT_Y = GROUND - 6
POSTER_T = 11.8
EGG_POS = (1105, GROUND - 2)
SNEEZE = 0.85
TRIES = (4.6, 5.5)               # it tries to sing
SPARK0, SPARK1 = 9.7, 10.5
WARM0 = 10.5
R_HOP = 12.5                     # Ranta's happy hop
B_HOP = 13.25                    # the bird copies ...
ROLL0, ROLL1 = 13.75, 14.35      # ... and rolls into Ranta
BUMP = 14.25
SING0 = 16.0
NNOTE = 14
GATHER0 = 19.7
PEAK = 20.3
HC = (1450, 360)
DOWN0, DOWN1 = 20.4, 21.6
FRONT = 22.3
JOY = (23.1, 23.9)
SNEEZE2 = 25.1

_r = random.Random(4141)
NOTE_T = [(1180 + (i * 397) % 600, 170 + (i * 211) % 400) for i in range(NNOTE)]   # where each new star appears

def note_emit(i): return SING0 + 0.2 + i * 0.19
def note_arrive(i): return note_emit(i) + 1.15

def stars():
    s = base_stars(seed=414)
    for i, (x, y) in enumerate(NOTE_T):
        s.append(dict(x=x, y=y, s=6.5, ph=i * 0.7, sp=2.0, on=note_arrive(i)))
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

def hop(st, t, t0, dur, h, sq=0.12):
    if t0 <= t < t0 + dur:
        kk = seg(t, t0, t0 + dur)
        st.update(y=GROUND - math.sin(kk * math.pi) * h, squash=1 + sq * math.sin(kk * math.pi * 2))
        return kk
    return None

def ranta_state(t):
    st = ranta(x=START_X)
    gx, gy = PX, SIT_Y - 80 * G
    if t < SNEEZE:                                    # watches the snowflake land on the beak
        st.update(mouth="o"); look_at(st, PX, SIT_Y - 100 * G - 200 * (1 - seg(t, 0, 0.5)))
    elif t < 1.6:                                     # achoo! -> surprise hop
        k = seg(t, SNEEZE + 0.05, 1.6)
        st.update(mouth="o", lookx=1.0, looky=0.1, y=GROUND - math.sin(k * math.pi) * 75,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi),
                  lean=-0.15 * math.sin(k * math.pi))
    elif t < 3.0:                                     # stare
        st.update(mouth="line"); look_at(st, gx, gy)
    elif t < 4.3:                                     # walk closer
        walk_seg(st, t, 3.0, 4.3, START_X, CLOSE_X, rate=6, bob=9)
        st.update(mouth="line", lean=0.08 * st["walking"]); look_at(st, gx, gy)
    else:
        st.update(x=CLOSE_X, mouth="line"); look_at(st, gx, gy)
    if 6.6 <= t < 8.4:                                # sad
        k = ease(seg(t, 6.6, 7.2))
        st.update(sad=k, mouth="sad", lookx=1.0, looky=0.5, flame=1 - 0.2 * k, lean=0.06 * k)
    if 8.4 <= t < 9.5:                                # idea
        k = seg(t, 8.4, 9.4)
        st.update(sad=0.8 * (1 - ease(seg(t, 8.4, 8.55))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7, lean=0.0)
    if 9.5 <= t < R_HOP:                              # share: one spark into its chest
        fl = 1.0 - 0.68 * ease(seg(t, SPARK0, SPARK0 + 0.3))
        st.update(lean=0.25 * ease(seg(t, 9.5, 9.8)) * (1 - ease(seg(t, 11.0, 11.6))), lookx=1.0, looky=0.3, mouth="smile",
                  flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SPARK0, 10.8))))
        if t > 11.0: st["mouth"] = "grin"
    if R_HOP <= t < SING0:                            # joke 2: he hops, it copies, rolls into him
        st.update(flame=0.32, glassb=0.72, mouth="grin", lookx=1.0, looky=0.2)
        hop(st, t, R_HOP, 0.55, 80, 0.12)
        if B_HOP <= t < BUMP: st.update(mouth="smile", lookx=1.0, looky=0.0)
        if ROLL0 <= t < BUMP: st.update(mouth="o", lookx=1.0, looky=0.4)
        if BUMP <= t < BUMP + 0.6:                    # bump! a wobble
            k = seg(t, BUMP, BUMP + 0.6)
            st.update(mouth="o", lean=-0.18 * math.sin(k * math.pi * 3) * (1 - k), squash=1 - 0.1 * math.sin(k * math.pi),
                      lookx=0.8, looky=0.5)
        if t >= BUMP + 0.6: st.update(mouth="grin"); look_at(st, gx, gy)
    if SING0 <= t < DOWN0:                            # the song rises and lights stars
        k = seg(t, SING0, 18.6)
        st.update(flame=0.32, glassb=0.72, mouth="o" if t < 17.0 else "grin", lookx=lerp(0.6, 0.2, k), looky=lerp(0.0, -1.0, k))
    if t >= DOWN0:                                    # the light floats into his fire
        bx, by = ball_pos(t); look_at(st, bx, by)
        g = ease(seg(t, DOWN1, DOWN1 + 1.0))
        st.update(mouth="o", flame=lerp(0.32, 1.35, g), glassb=lerp(0.72, 1.1, g))
        if t >= DOWN1 + 0.1: st.update(mouth="grin", lookx=0.3, looky=lerp(-1.0, -0.4, ease(seg(t, DOWN1 + 0.1, DOWN1 + 0.8))))
    if t >= FRONT:                                    # face front and smile
        k = ease(seg(t, FRONT, FRONT + 0.6))
        st.update(lookx=lerp(0.3, 0.0, k), looky=lerp(-0.4, 0.1, k), mouth="grin",
                  flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
        for h0 in JOY:
            kk = hop(st, t, h0, 0.7, 100, 0.14)
            if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
        if t >= SNEEZE2 - 0.5: st.update(lookx=0.8, looky=0.2, mouth="smile")
        if t >= SNEEZE2 + 0.05 and t < SNEEZE2 + 0.5: st.update(blink=1.0, mouth="o")
    if "blink" not in st or st.get("blink", 0) < 1.0:
        st["blink"] = blink_at(t, BLINKS)
    return st

# ---------------------------------------------------------------- partner: a tiny round winter bird
B_BLINKS = [2.5, 4.2, 9.1, 15.6, 21.2, 23.6]

def bump(t, t0, dur, h):
    if not (t0 <= t < t0 + dur): return 0.0, 1.0
    k = seg(t, t0, t0 + dur)
    if k < 0.18: return 0.0, 1 - 0.2 * math.sin(k / 0.18 * math.pi)
    kk = (k - 0.18) / 0.82
    lift = math.sin(kk * math.pi) * h
    sq = 1 + 0.1 * math.sin(kk * math.pi) if kk < 0.85 else 1 - 0.18 * math.sin((kk - 0.85) / 0.15 * math.pi)
    return lift, sq

def bird_state(t):
    c = dict(x=PX, y=SIT_Y, sq=1.0, warm=0.0, frost=1.0, puff=1.0, eyes=1, beak=0, lx=-0.4, ly=0.0,
             tear=0.0, rot=0.0, flake=0.0)
    shiver = math.sin(t * 60) * 0.02
    if t < SNEEZE:                                    # shiver; a snowflake lands on its beak; it breathes in
        c.update(rot=shiver, flake=seg(t, 0.0, 0.45), lx=0.0, ly=-0.6)
        if t > 0.45:
            k = seg(t, 0.45, SNEEZE); c.update(eyes=2, sq=1 + 0.10 * k, rot=-0.12 * k, ly=-1.0)
    elif t < 1.9:                                     # ACHOO -> rolls over backwards, and back up
        k = seg(t, SNEEZE, 1.75)
        c.update(eyes=2, beak=1 if t < SNEEZE + 0.2 else 0, flake=0.0)
        c["rot"] = 2 * math.pi * ease_out(k)
        c["x"] = PX + math.sin(k * math.pi) * 70
        c["y"] = SIT_Y - math.sin(k * math.pi) * 40
        if t >= 1.75:
            kk = seg(t, 1.75, 1.9); c.update(sq=1 - 0.12 * math.sin(kk * math.pi), eyes=0)
    elif t < 4.5:                                     # dizzy, then looks at Ranta
        c.update(rot=shiver * 0.6 + math.sin(t * 7) * 0.06 * (1 - seg(t, 1.9, 2.8)), lx=-0.8, ly=0.1,
                 eyes=0 if t < 2.3 else 1)
    elif t < 6.6:                                     # it tries to sing twice
        c.update(ly=-0.5, lx=0.0, rot=shiver * 0.5)
        for i, s0 in enumerate(TRIES):
            if s0 <= t < s0 + 0.6:
                k = seg(t, s0, s0 + 0.6)
                c.update(sq=1 + 0.08 * math.sin(k * math.pi), beak=1, eyes=2)
        if t >= 6.2:
            k = ease(seg(t, 6.2, 6.6)); c.update(sq=1 - 0.08 * k, eyes=0, ly=0.4)
    elif t < 8.6:                                     # droops; icy tear
        c.update(sq=0.92, eyes=0, ly=0.4, tear=seg(t, 6.6, 8.4), rot=shiver * 0.4)
    elif t < SPARK1:                                  # looks up at Ranta, watches the spark
        c.update(sq=0.95, eyes=1, lx=-1.0, ly=-0.2, rot=shiver * 0.4)
        if t > 9.9: c.update(ly=-0.6, lx=-0.6)
    else:
        k = ease(seg(t, WARM0, WARM0 + 0.8))
        c.update(warm=k, frost=1 - k, eyes=1, lx=-1.0, ly=0.0, beak=0)
        p = seg(t, WARM0 + 0.4, WARM0 + 1.1)          # POOF: it fluffs up big and round
        c["puff"] = 1 + 0.22 * ease_out(p) + 0.08 * math.sin(p * math.pi * 3) * (1 - p)
        if t < 11.3: c["sq"] = 1 - 0.1 * math.sin(seg(t, SPARK1, 11.3) * math.pi)
        if 11.2 <= t < 12.4: c.update(eyes=2, beak=1)
        if R_HOP <= t < B_HOP: c.update(lx=-1.0, ly=-0.4)          # watches Ranta hop
        if B_HOP <= t < ROLL0:                                     # copies the hop
            lift, sq = bump(t, B_HOP, ROLL0 - B_HOP, 70); c.update(y=SIT_Y - lift, sq=sq, eyes=1, lx=-1.0)
        if ROLL0 <= t < 15.0:                                      # ... and rolls forward into Ranta
            k = seg(t, ROLL0, ROLL1)
            c["rot"] = -2 * math.pi * ease_in(k) ** 0.7 if t < ROLL1 else 0.0
            c["x"] = PX - 80 * ease(seg(t, ROLL0, BUMP)) + 80 * ease(seg(t, BUMP, 14.9))
            c.update(eyes=2 if t < 14.6 else 1)
            if t >= BUMP: c["sq"] = 1 - 0.14 * math.sin(seg(t, BUMP, BUMP + 0.3) * math.pi)
        if 14.9 <= t < SING0:                                      # it laughs
            c.update(eyes=2, beak=1, rot=math.sin(t * 22) * 0.05, lx=-1.0)
        if SING0 <= t < DOWN0:                                     # it sings
            c.update(ly=-1.0, lx=0.2, eyes=2, beak=1 if (int((t - SING0) * 5.2) % 2 == 0 and t < 19.0) else 0)
            if t < SING0 + 0.2: c["sq"] = 1 + 0.08 * math.sin(seg(t, SING0, SING0 + 0.2) * math.pi)
        elif DOWN0 <= t < FRONT:
            c.update(lx=-0.9, ly=lerp(-1.0, 0.0, ease(seg(t, DOWN0, DOWN1))))
        elif t >= FRONT:
            c.update(lx=-0.5, ly=0.2, eyes=2)
            for h0 in JOY:
                lift, sq = bump(t, h0, 0.7, 90)
                if h0 <= t < h0 + 0.7: c.update(y=SIT_Y - lift, sq=sq)
            if t >= SNEEZE2 - 0.6:                                 # callback: a flake, a tiny achoo ... stays up
                c.update(flake=seg(t, SNEEZE2 - 0.6, SNEEZE2 - 0.2) if t < SNEEZE2 else 0.0, eyes=2, ly=-0.6, lx=0.0)
                if SNEEZE2 - 0.25 <= t < SNEEZE2: c.update(sq=1.06, rot=-0.08)
                if SNEEZE2 <= t < SNEEZE2 + 0.3: c.update(beak=1, rot=0.12 * math.sin(seg(t, SNEEZE2, SNEEZE2 + 0.3) * math.pi))
                if t >= SNEEZE2 + 0.3: c.update(eyes=1, lx=-0.7, ly=0.1, beak=0)
    return c

def draw_bird(frame, t, c):
    S = 900; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2 + 200
    sq = c["sq"]; pf = c["puff"]; sx, sy = pf / sq ** 0.5, pf * sq
    X = lambda v: ox + v * sx * G
    Y = lambda v: oy + v * sy * G
    w = c["warm"]
    back = mix((132, 146, 178), (186, 120, 78), w)
    belly = mix((196, 206, 228), (255, 236, 206), w)
    beakc = mix((176, 168, 170), (255, 170, 60), w)
    leg = mix((150, 140, 150), (236, 140, 60), w)
    # legs
    for side in (-1, 1):
        d.line((X(side * 18), Y(-14), X(side * 18), Y(0)), fill=leg + (255,), width=7)
        d.line((X(side * 18 - 9), Y(0), X(side * 18 + 9), Y(0)), fill=leg + (255,), width=6)
    # tail
    d.polygon([(X(52), Y(-80)), (X(98), Y(-128)), (X(106), Y(-104)), (X(62), Y(-62))], fill=back + (255,), outline=INK)
    # head tuft
    for a in (-0.35, 0.0, 0.35):
        x0, y0 = 0, -130
        x1, y1 = math.sin(a) * 26, -130 - math.cos(a) * 26
        d.line((X(x0), Y(y0), X(x1), Y(y1)), fill=INK, width=9)
        d.line((X(x0), Y(y0), X(x1), Y(y1)), fill=back + (255,), width=4)
    # body (one round ball)
    d.ellipse((X(-74), Y(-140), X(74), Y(-10)), fill=back + (255,), outline=INK, width=8)
    d.ellipse((X(-50), Y(-92), X(50), Y(-14)), fill=belly + (255,))
    # wings
    for side in (-1, 1):
        d.ellipse((X(side * 64 - 16), Y(-94), X(side * 64 + 16), Y(-46)), fill=mix(back, (90, 60, 50), 0.2) + (255,),
                  outline=INK, width=5)
    d.arc((X(-62), Y(-126), X(-10), Y(-70)), 190, 250, fill=(255, 255, 255, 150), width=7)
    # face
    hx, hy = 0, -94
    ex_off, ey_off = c["lx"] * 7, c["ly"] * 6
    bl = blink_at(t, B_BLINKS)
    for side in (-1, 1):
        cx, cy = hx + side * 26, hy
        ex, ey = cx + ex_off, cy + ey_off
        if c["eyes"] == 1 and bl < 0.6:
            eh = 20 * (1 - bl) + 4
            d.ellipse((X(ex - 9), Y(ey - eh / 2), X(ex + 9), Y(ey + eh / 2)), fill=(40, 22, 30, 255))
            d.ellipse((X(ex - 5), Y(ey - eh / 2 + 3), X(ex), Y(ey - eh / 2 + 8)), fill=(255, 255, 255, 255))
        elif c["eyes"] == 2:
            d.arc((X(cx - 11), Y(cy - 4), X(cx + 11), Y(cy + 11)), 200, 340, fill=INK, width=6)
        else:
            d.arc((X(cx - 11), Y(cy - 6), X(cx + 11), Y(cy + 7)), 20, 160, fill=INK, width=6)
        d.ellipse((X(hx + side * 44 - 11), Y(hy + 16), X(hx + side * 44 + 11), Y(hy + 27)),
                  fill=mix((200, 180, 210), (255, 140, 150), w) + (200,))
    bx, by = hx + ex_off * 0.6, hy + 14
    if c["beak"]:
        d.polygon([(X(bx - 11), Y(by)), (X(bx + 11), Y(by)), (X(bx), Y(by - 9))], fill=beakc + (255,), outline=INK)
        d.polygon([(X(bx - 9), Y(by + 5)), (X(bx + 9), Y(by + 5)), (X(bx), Y(by + 16))], fill=beakc + (255,), outline=INK)
    else:
        d.polygon([(X(bx - 11), Y(by)), (X(bx + 11), Y(by)), (X(bx), Y(by + 14))], fill=beakc + (255,), outline=INK)
    if c["flake"] > 0.01 and c["flake"] < 1.01:       # a snowflake falls onto the beak
        k = c["flake"]; fx, fy = bx + 30 * (1 - k), by - 6 - 160 * (1 - k)
        for a in range(3):
            an = a * math.pi / 3 + t
            d.line((X(fx - 9 * math.cos(an)), Y(fy - 9 * math.sin(an)), X(fx + 9 * math.cos(an)), Y(fy + 9 * math.sin(an))),
                   fill=(240, 248, 255, 255), width=3)
    if c["frost"] > 0.05:                             # frost specks on its feathers
        a = int(230 * c["frost"])
        for k in range(10):
            fx, fy = -55 + (k * 37) % 110, -130 + (k * 23) % 50
            d.ellipse((X(fx - 4), Y(fy - 4), X(fx + 4), Y(fy + 4)), fill=(235, 245, 255, a))
    if c["tear"] > 0.05:
        k = c["tear"]; tx, ty = hx - 28, hy + 6 + 34 * k
        d.ellipse((X(tx - 5), Y(ty - 7), X(tx + 5), Y(ty + 7)), fill=(190, 225, 255, int(230 * (1 - 0.5 * k))))
    if abs(c["rot"]) > 0.002:
        lay = lay.rotate(-math.degrees(c["rot"]), resample=Image.BICUBIC, center=(X(0), Y(-75)))
    paste(frame, lay, c["x"] - ox, c["y"] - oy)

def beak_pos(c): return c["x"] - 0.4 * 7 * G, c["y"] - 80 * G * c["puff"]

def draw_partner(frame, t):
    c = bird_state(t)
    cx, cy = c["x"], c["y"] - 75 * G
    d = ImageDraw.Draw(frame, "RGBA")
    if c["warm"] > 0.02:
        add_glow(frame, cx, cy, 380 * (0.5 + 0.5 * c["warm"]), (255, 180, 120), 0.32 * c["warm"])
    if c["frost"] > 0.05:
        add_glow(frame, cx, cy, 260, (160, 190, 255), 0.2 * c["frost"])
    hh = clamp((SIT_Y - c["y"]) / 400)
    sw = 100 * (1 - 0.6 * hh)
    d.ellipse((c["x"] - sw, GROUND - 10, c["x"] + sw, GROUND + 16), fill=(5, 0, 15, int(110 * (1 - 0.7 * hh))))
    draw_bird(frame, t, c)
    bx, by = beak_pos(c)
    for s0 in (SNEEZE, SNEEZE2):                      # achoo puff
        big = 1.0 if s0 == SNEEZE else 0.5
        if s0 <= t < s0 + 0.5:
            k = seg(t, s0, s0 + 0.5)
            for j in range(5):
                a = -2.2 + j * 0.35
                xx = bx + math.cos(a) * 70 * big * ease_out(k); yy = by + 10 + math.sin(a) * -30 * big * ease_out(k)
                rr = (12 - j) * big * (1 - 0.6 * k) + 4
                d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=(240, 244, 255, int(210 * (1 - k))))
    for i, s0 in enumerate(TRIES):                    # a tiny gray note comes out ... and falls
        if s0 + 0.15 <= t < s0 + 1.3:
            k = seg(t, s0 + 0.15, s0 + 1.3)
            x = bx - 20 - 50 * k; y = by - 30 - math.sin(k * math.pi) * (60 - 25 * i) + 80 * k * k
            draw_note(frame, x, y, 0.55, (190, 196, 214), int(220 * (1 - k)), glow=False)

def draw_note(frame, x, y, s, col, a, glow=True):
    if glow: add_glow(frame, x, y, 70 * s, (255, 220, 150), 0.6 * a / 255)
    d = ImageDraw.Draw(frame, "RGBA")
    r = 14 * s
    d.ellipse((x - r * 1.2, y - r, x + r * 1.2, y + r), fill=col + (a,))
    d.line((x + r * 1.05, y, x + r * 1.05, y - 50 * s), fill=col + (a,), width=max(3, int(6 * s)))
    d.line((x + r * 1.05, y - 50 * s, x + r * 1.05 + 22 * s, y - 34 * s), fill=col + (a,), width=max(3, int(6 * s)))

# ---------------------------------------------------------------- the song that lights stars
PCOL = [(255, 214, 140), (255, 170, 190), (190, 220, 255)]
SPARKS = [dict(a=_r.uniform(0, 6.28), v=_r.uniform(250, 560), s=_r.uniform(4, 10)) for _ in range(36)]

def draw_song(frame, t):
    if not (SING0 <= t < PEAK + 0.1): return
    c = bird_state(SING0 + 0.3)
    bx, by = beak_pos(c)
    for i, (tx, ty) in enumerate(NOTE_T):
        e, a = note_emit(i), note_arrive(i)
        if e <= t < a:
            u = seg(t, e, a)
            x = lerp(bx, tx, ease(u)) + math.sin(u * 3 * math.pi + i) * 50 * (1 - u)
            y = lerp(by - 40, ty, ease_out(u) * 0.3 + ease(u) * 0.7)
            draw_note(frame, x, y, 0.9 + 0.3 * u, PCOL[i % 3], 255)
    if 19.0 <= t < GATHER0:                           # every new star shines
        k = seg(t, 19.0, GATHER0)
        for (tx, ty) in NOTE_T: add_glow(frame, tx, ty, 60, (255, 230, 170), 0.6 * math.sin(k * math.pi))
    if t >= GATHER0:                                  # each new star sends its light to one point
        k = ease(seg(t, GATHER0, PEAK))
        d = ImageDraw.Draw(frame, "RGBA")
        for i, (tx, ty) in enumerate(NOTE_T):
            x, y = lerp(tx, HC[0], k), lerp(ty, HC[1], k)
            add_glow(frame, x, y, 50, PCOL[i % 3], 0.6)
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 248, 230, 255))

def ball_size(t): return 18 + 62 * ease(seg(t, PEAK - 0.4, PEAK + 0.3))

def ball_pos(t):
    if t < DOWN0: return HC[0], HC[1] + math.sin(t * 3) * 6
    k = ease(seg(t, DOWN0, DOWN1))
    tip = (CLOSE_X, GROUND - (372 + 110 * 0.32) * 1.25)
    return lerp(HC[0], tip[0], k) + math.sin(k * math.pi * 2) * 50, lerp(HC[1], tip[1] - 30, k)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame)
    draw_song(frame, t)
    draw_partner(frame, t)
    if SPARK0 <= t < SPARK1 + 0.05:                   # one spark into its chest
        sx, sy = flame_tip(ranta_state(SPARK0)); ex, ey = PX, SIT_Y - 60 * G
        for j in range(8):
            kk = ease(seg(t - j * 0.035, SPARK0, SPARK1))
            if kk <= 0 or kk >= 1: continue
            x = lerp(sx, ex, kk); y = lerp(sy, ey, kk) - math.sin(kk * math.pi) * 170
            if j == 0:
                add_glow(frame, x, y, 110, (255, 190, 110), 0.9); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 245, 210, 255))
            else:
                add_glow(frame, x, y, 46, (255, 200, 130), 0.5 * (1 - j / 8))
    if 10.9 <= t < 12.9:                              # warm again: poof burst
        kk = seg(t, 10.9, 12.9); cx_, cy_ = PX, SIT_Y - 80 * G
        add_glow(frame, cx_, cy_, 520 * ease_out(kk), (255, 200, 150), 0.55 * (1 - kk))
        for j, sp in enumerate(SPARKS):
            dist = sp["v"] * ease_out(kk)
            x = cx_ + math.cos(sp["a"]) * dist; y = cy_ + math.sin(sp["a"]) * dist * 0.7 + 200 * kk * kk; rr = sp["s"] * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=PCOL[j % 3] + (int(255 * (1 - kk)),))

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame)
    if BUMP <= t < BUMP + 0.4:                        # bump stars
        k = seg(t, BUMP, BUMP + 0.4)
        for j in range(4):
            a = -1.2 + j * 0.8
            x = (CLOSE_X + 150) + math.cos(a) * 70 * ease_out(k); y = GROUND - 200 + math.sin(a) * 60 * ease_out(k)
            r = 9 * (1 - k)
            d.polygon(star_poly(x, y, r + 4, t * 3), fill=(255, 230, 150))
    if PEAK - 0.4 <= t < DOWN1 + 0.05:
        bx, by = ball_pos(t); r = ball_size(t) * (1 - 0.55 * ease(seg(t, DOWN1 - 0.5, DOWN1 + 0.05)))
        if t >= DOWN0:
            for i in range(1, 14):
                tt = t - i * 0.04
                if tt < DOWN0: break
                x, y = ball_pos(tt); add_glow(frame, x, y, 70 * (1 - i / 16), (255, 210, 160), 0.5 * (1 - i / 14))
        add_glow(frame, bx, by, r * 5, (255, 200, 150), 0.55)
        add_glow(frame, bx, by, r * 2.2, (255, 235, 190), 0.9)
        d.ellipse((bx - r * 0.6, by - r * 0.6, bx + r * 0.6, by + r * 0.6), fill=(255, 246, 215, 255))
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
        (0.0, 1440, 840, 1.8), (2.0, 1440, 850, 1.7), (6.6, 1450, 870, 1.8), (9.5, 1440, 850, 1.7), (12.4, 1430, 840, 1.65),
        (16.0, 1430, 760, 1.4), (18.5, 1440, 600, 1.15), (20.4, 1420, 660, 1.2), (22.2, 1420, 780, 1.45), (26.0, 1420, 780, 1.5)])
    if BUMP <= t < BUMP + 0.3:
        a = (1 - seg(t, BUMP, BUMP + 0.3)) * 5; cx += math.sin(t * 90) * a
    return cx, cy, z

def camera_v(t):
    Z0 = 1 / 0.85
    cx, cy, z = keyframes(t, [(0.0, 1450, 830, Z0 * 1.06), (2.0, 1450, 840, Z0 * 1.04), (9.5, 1450, 830, Z0 * 1.04),
                              (12.4, 1440, 820, Z0 * 1.04), (16.0, 1440, 760, Z0), (18.4, 1440, 680, Z0 * 0.96),
                              (20.4, 1440, 690, Z0 * 0.96), (22.0, 1440, 790, Z0), (26.0, 1440, 790, Z0)])
    if BUMP <= t < BUMP + 0.3:
        a = (1 - seg(t, BUMP, BUMP + 0.3)) * 5; cx += math.sin(t * 90) * a
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.6, [57, 60, 64], 45), (1.6, 3.0, [53, 57, 60], 41), (3.0, 4.6, [55, 59, 62], 43),
        (4.6, 6.6, [50, 53, 57], 38), (6.6, 8.4, [57, 60, 64], 45), (8.4, 9.7, [53, 56, 60], 41),
        (9.7, 11.0, [55, 59, 62, 65], 43), (11.0, 12.5, [60, 64, 67, 72], 48), (12.5, 16.0, [57, 60, 64, 67], 45),
        (16.0, 20.4, [53, 57, 60, 64], 41), (20.4, 25.8, [60, 64, 67, 71], 48)])
    # hook: a snowflake (tink) ... breathe in ... ACHOO, roll
    snd.add(snd.musicbox(96, 0.5, 8), 0.05, 0.05, 0.3); snd.add(snd.musicbox(91, 0.5, 8), 0.4, 0.05, 0.3)
    snd.add(snd.noise(0.4, 900, 2600, lambda x: np.clip(x / 0.4, 0, 1) ** 2), 0.45, 0.05, 0.3)
    snd.add(snd.noise(0.3, 4500, 1200, lambda x: np.exp(-x * 14)), SNEEZE, 0.14, 0.3)
    snd.add(snd.tok(1500, 0.06), SNEEZE, 0.07, 0.3)
    snd.add(snd.boing(700, 250, 0.5), SNEEZE + 0.1, 0.07, 0.4)
    snd.add(snd.boing(500, 900, 0.3), SNEEZE + 0.1, 0.07)
    snd.add(snd.tok(700, 0.08), 1.75, 0.07, 0.4)
    snd.play(THEME, 1.9, 0.42, 0.10)
    snd.steps(3.05, 4.25, math.pi / 6, 0.08, (700, 850), 0.1)
    for i, s0 in enumerate(TRIES):                    # a tiny squeak, and a falling note
        snd.add(snd.musicbox(86 - i * 3, 0.35, 10), s0 + 0.15, 0.05 - i * 0.015, 0.4)
        snd.add(snd.musicbox(74 - i * 3, 0.6, 7), s0 + 0.7, 0.03, 0.4)
    snd.play([(76, 1), (72, 1), (69, 1.5), (68, 2)], 6.7, 0.45, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), 8.45, 0.06)
    snd.add(snd.musicbox(84), 8.6, 0.11, -0.2); snd.add(snd.musicbox(91), 8.75, 0.12, 0.2)
    # spark ... poof
    for j, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 0.8, 4), SPARK0 + j * 0.12, 0.06, -0.4 + j * 0.2)
    snd.add(snd.noise(0.35, 800, 3000, lambda x: np.sin(np.pi * np.clip(x / 0.35, 0, 1))), WARM0 + 0.4, 0.06, 0.4)
    snd.add(snd.boing(300, 700, 0.3), WARM0 + 0.4, 0.07, 0.4)
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), 10.9 + i * 0.05, 0.07, -0.5 + i * 0.16)
    # joke 2: hop ... copy hop ... roll, bump ... laugh
    snd.add(snd.boing(420, 800, 0.3), R_HOP, 0.08)
    snd.add(snd.boing(520, 980, 0.3), B_HOP + 0.1, 0.08, 0.4)
    snd.add(snd.noise(0.5, 600, 1600, lambda x: np.sin(np.pi * np.clip(x / 0.5, 0, 1))), ROLL0, 0.05, 0.2)
    snd.add(snd.tok(600, 0.1), BUMP, 0.1, 0.0); snd.add(snd.boing(600, 300, 0.25), BUMP + 0.02, 0.06)
    for j in range(4): snd.add(snd.musicbox(91 + (j % 2) * 3, 0.3, 10), 14.95 + j * 0.15, 0.05, 0.5)   # it laughs (cheep)
    snd.play(THEME_B, 14.9, 0.38, 0.09, pan=0.3)
    # the song: each note lights a star
    for i in range(NNOTE):
        snd.add(snd.musicbox(PENTA[2 + (i * 3) % 9], 1.0, 5), note_emit(i), 0.05, 0.4)
        snd.add(snd.musicbox(PENTA[min(10, 4 + i // 2)] + 12 if i % 4 == 0 else PENTA[min(10, 4 + i // 2)], 1.6, 3), note_arrive(i), 0.04, -0.4 + (i % 5) * 0.2)
    for i, m in enumerate([79, 84, 88, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), 19.0 + i * 0.07, 0.06, -0.3 + i * 0.2)
    snd.add(snd.noise(0.6, 6000, 1500, lambda x: np.sin(np.pi * np.clip(x / 0.6, 0, 1)) ** 2), GATHER0, 0.035, 0.0)
    for i, m in enumerate([79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), PEAK + i * 0.06, 0.07, -0.3 + i * 0.15)
    for i in range(7): snd.add(snd.musicbox(PENTA[10 - i], 1.2, 4), DOWN0 + i * 0.18, 0.04, 0.2 - i * 0.1)
    for i, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 2.5, 1.5), DOWN1 + i * 0.08, 0.08, -0.3 + i * 0.2)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.05, 0.05, 0.4)
    # callback: tiny achoo
    snd.add(snd.musicbox(96, 0.4, 8), SNEEZE2 - 0.25, 0.04, 0.3)
    snd.add(snd.noise(0.2, 5000, 1500, lambda x: np.exp(-x * 18)), SNEEZE2, 0.07, 0.3)
    snd.ambience()
    snd.title_music()
