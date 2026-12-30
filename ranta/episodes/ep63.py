"""Episode 63 "The Thermos Up High"  (pays off ep62's loop teaser: the red-cap thermos)
Beat: frame 0 -> a little thermos HANGS by its strap from a frozen antenna arm right next to Ranta, swinging, face visible,
      its strap frozen in a lump of ice; it swings into the pole (CLONK).  On-screen hook: "It cannot get down!"
      Ranta hops back.
      -> Ranta steps close and stares. It swings and kicks again; the face droops. Ranta sad -> idea
      -> THE SHARE: flame up to the ice lump, a spark jumps (ting-ting) -> the ice melts, the thermos turns warm red,
         the strap slips and it drops - TONK - lands on its feet.
      -> JOKE (new): happy, it pops its cap off (the cap is a cup), pours hot cocoa for Ranta... the steam fogs up Ranta's
         glass completely (FWOOF). Blind, he wobbles, steps forward and BONKs into the thermos. The fog clears from the
         top: deadpan blink at us.
      -> PEAK (new): the thermos puffs a long ribbon of steam that draws a big heart in the sky; the heart glows gold and
         pops into little falling heart lights; one floats into Ranta's flame -> 1.35 -> front, hops
      -> LOOP + TEASER: a little blue wool hat drops down on a string from the same arm and dangles, swinging, exactly
         where the thermos hung in frame 0. Ranta hops back. "?"
Changes vs ep60-62: first image (hanging + swinging from a strap; not ice puddle / ice cage / crashing snowball),
title form ("The X Up High"), peak (a steam heart drawn in the sky; not rings / firework / sprinkles),
joke (fogged-up glass, blind bonk; not nori slap / sugar sneeze / landing on his head).
BIG CHANGE (2026-12-30): CLOSE-UP FRAMING - the 9:16 camera sits at zoom ~1.45-1.7 (was 1.05-1.35) so both faces fill the
phone screen; it pulls wide only for the steam heart. Judge on IG skip / avg watch vs ep60-62.
Refs: USE NEXT 1 (tiny joke: foggy glass + blind bonk + deadpan), 2 (frame 0: stuck + swinging, face visible), 3 (loop).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 63
EP_TITLE = "The Thermos Up High"
SYNOPSIS = "A little thermos is stuck up high, hanging by its strap. Ranta shares a spark, and it drops down warm. It pours him hot cocoa, and the steam fogs up his glass!"
STORY = 15.5
DUR = STORY + TITLE_LEN
CAPTION = "It cannot get down!"
END_NOTE = "Who is next? Follow to find out"
MOMENT = (4.3, 7.6, "Foggy!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 6.0
EGG_POS = (1760, GROUND - 2)

def stars(): return base_stars(seed=563)

BX = 1400                          # thermos x
WY = GROUND - 650                  # antenna arm y
POLE_X = 1590
HANG_BOTTOM = GROUND - 250         # thermos bottom while hanging
RX0, RXB, RX1 = 1120, 1050, 1165
CUPX = 1262
HEART_C = (BX - 20, GROUND - 760)

LAND = 0.0
DODGE = (0.2, 0.65)
WALK1 = (0.9, 1.3)
TUG2 = (1.5, 1.95)
SAD0, IDEA0 = 2.05, 2.5
SHARE = 3.0
LIT0 = 3.2
MELT = (3.25, 3.8)
DROP = (3.8, 4.05)                 # falls, lands at 4.05
CAP_POP = (4.45, 4.85)             # cap flies off, lands as a cup
POUR = (4.95, 5.55)
STEAM = (5.2, 5.9)
FOG_IN = (5.55, 5.85)
WOBBLE = (5.85, 6.35)
BONK = 6.35
FOG_OUT = (6.6, 7.0)
DEADBLINK = 7.12
GIGGLE = (7.3, 7.8)
PUFF = (8.0, 9.2)                  # steam ribbon draws the heart
HEART_GLOW = (9.2, 9.6)
BOOM = 9.6
DROP0, FWOOM = 10.55, 11.15
FRONT = 11.5
JOY = (11.8, 12.45)
HAT_IN = (13.3, 13.75)
HAT_HOP = (13.8, 14.25)
QPOP = 14.5

T_COLD, T_WARM = (160, 172, 198), (232, 86, 76)
CAP_C, CAP_W = (170, 160, 178), (250, 210, 120)
BAND = (205, 210, 222)
GOLD = (255, 210, 110)
COCOA = (130, 78, 52)
rng = random.Random(63)
HEARTS = [(rng.uniform(-480, 480), rng.uniform(0, 1), rng.uniform(10, 20), rng.uniform(0, 6.28)) for _ in range(46)]
PUFFS = [(rng.uniform(-1, 1), rng.uniform(0.2, 1), rng.uniform(10, 22)) for _ in range(18)]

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

def hop_k(t, a, b): return seg(t, a, b) if a <= t < b else None
def warm_of(t): return ease(seg(t, LIT0, LIT0 + 0.7)) if t >= SHARE else 0.0

def heart_pt(u, s=14.0):
    x = 16 * math.sin(u) ** 3
    y = 13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)
    return HEART_C[0] + x * s, HEART_C[1] - y * s

def heart_small(cx, cy, s):
    return [(cx + 16 * math.sin(u) ** 3 * s, cy - (13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) * s)
            for u in [i / 24 * 6.283 for i in range(24)]]

# ---------------------------------------------------------------- thermos
def th_state(t):
    f = dict(eyes="open", mouth="o", lx=-0.6, ly=0.0, cheek=0.0)
    k = dict(hang=True, swing=0.0, x=BX, y=GROUND, rot=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), f=f, cap=True, tilt=0.0)
    # swinging on the strap (frame 0: already swinging hard, CLONK into the pole)
    if t < MELT[1]:
        amp = 16 * math.exp(-t * 0.9) + 4
        if TUG2[0] <= t < TUG2[1]: amp += 12 * math.sin(seg(t, *TUG2) * math.pi)
        k["swing"] = amp * math.sin(t * 6.0 + 1.3)
        f.update(eyes="closed" if abs(k["swing"]) > 12 else "open", mouth="line" if abs(k["swing"]) > 12 else "o")
        if TUG2[1] <= t < SHARE: f.update(mouth="sad", ly=0.4, eyes="open")
        if t >= SHARE: f.update(mouth="o", lx=-0.6, ly=0.3, eyes="open")
        if t >= LIT0 + 0.3: f.update(eyes="happy", mouth="grin", cheek=1.0); k["shiver"] = 0.0
    if t >= MELT[1]:
        k["hang"] = False; k["shiver"] = 0.0
        if t < DROP[1]:
            kk = seg(t, *DROP); k["y"] = lerp(HANG_BOTTOM, GROUND, kk * kk); f.update(eyes="open", mouth="o", ly=0.6)
        else:
            k["sq"] = 1 - 0.18 * math.sin(seg(t, DROP[1], DROP[1] + 0.3) * math.pi) * (1 - seg(t, DROP[1], DROP[1] + 0.3))
            f.update(eyes="happy", mouth="grin", cheek=1.0)
    if t >= CAP_POP[0]: k["cap"] = False
    if CAP_POP[0] <= t < CAP_POP[0] + 0.2: k["sq"] = 1 + 0.12 * math.sin(seg(t, CAP_POP[0], CAP_POP[0] + 0.2) * math.pi)
    if POUR[0] - 0.1 <= t < POUR[1] + 0.25:                    # tilt to pour (top toward Ranta = counter-clockwise)
        k["rot"] = 38 * ease(seg(t, POUR[0] - 0.1, POUR[0] + 0.15)) * (1 - ease(seg(t, POUR[1], POUR[1] + 0.25)))
        f.update(eyes="happy", mouth="smile" if False else "grin", lx=-1.0)
    if t >= POUR[1] + 0.25 and t < GIGGLE[0]: f.update(eyes="open", mouth="o", lx=-1.0, cheek=1.0)
    if BONK <= t < BONK + 0.4:
        k["rot"] = -10 * math.sin(seg(t, BONK, BONK + 0.4) * math.pi * 2) * (1 - seg(t, BONK, BONK + 0.4))
        f.update(eyes="closed", mouth="o")
    if GIGGLE[0] <= t < GIGGLE[1]: k["rot"] = math.sin(t * 40) * 4; f.update(eyes="happy", mouth="grin", lx=-0.6)
    if PUFF[0] <= t < BOOM:
        kk = seg(t, PUFF[0], PUFF[0] + 0.3)
        k["sq"] = 1 + 0.10 * math.sin(kk * math.pi) - 0.06 * seg(t, PUFF[0] + 0.3, PUFF[1])
        f.update(eyes="closed", mouth="o", lx=0.0, ly=-0.6, cheek=1.0)
    if BOOM <= t < FRONT: f.update(eyes="happy", mouth="grin", lx=0.0, ly=-0.8)
    kk = hop_k(t, BOOM, BOOM + 0.4)
    if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 50
    for h0 in JOY:
        kk = hop_k(t, h0, h0 + 0.65)
        if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 60
    if t >= FRONT: f.update(ly=0.1, lx=-0.3, eyes="happy", mouth="grin")
    if t >= HAT_IN[0] + 0.2: f.update(eyes="open", mouth="o", lx=0.0, ly=-1.0)
    kk = hop_k(t, HAT_HOP[0], HAT_HOP[1])
    if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 45
    return k

def draw_face(d, cx, cy, f, warm, t, sc=1.0):
    lx, ly = f["lx"] * 7 * sc, f["ly"] * 6 * sc
    bl = blink_at(t, [3.6, 8.4, 12.8])
    for sd in (-1, 1):
        ex = cx + sd * 28 * sc + lx; ey = cy
        e = f["eyes"]
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 11 * sc, ey + ly - 14 * sc, ex + 11 * sc, ey + ly + 14 * sc), fill=(40, 22, 30, 255))
            d.ellipse((ex - 6 * sc, ey + ly - 9 * sc, ex + 1 * sc, ey + ly - 3 * sc), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 12 * sc, ey - 6 * sc, ex + 12 * sc, ey + 14 * sc), 200, 340, fill=INK, width=max(3, int(6 * sc)))
        else:
            d.arc((ex - 12 * sc, ey - 10 * sc, ex + 12 * sc, ey + 6 * sc), 20, 160, fill=INK, width=max(3, int(6 * sc)))
        cr = (11 + 4 * f["cheek"]) * sc
        d.ellipse((cx + sd * 46 * sc - cr, ey + 18 * sc - cr * 0.6, cx + sd * 46 * sc + cr, ey + 18 * sc + cr * 0.6),
                  fill=mix((170, 150, 205), (255, 170, 150), warm) + (220,))
    mx, my = cx + lx * 0.6, cy + 22 * sc
    m = f["mouth"]; w3 = max(2, int(3 * sc)); w5 = max(3, int(5 * sc))
    if m == "grin": d.chord((mx - 14 * sc, my - 6 * sc, mx + 14 * sc, my + 14 * sc), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "o": d.ellipse((mx - 8 * sc, my - 3 * sc, mx + 8 * sc, my + 14 * sc), fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "line": d.line((mx - 10 * sc, my + 4 * sc, mx + 10 * sc, my + 4 * sc), fill=INK, width=w5)
    else: d.arc((mx - 12 * sc, my, mx + 12 * sc, my + 16 * sc), 205, 335, fill=INK, width=w5)

S_L = 900; O_L = S_L // 2; B_L = 760     # layer: bottom center of thermos at (O_L, B_L)
PIV = (O_L, B_L - 400)                   # strap top (hang point) inside the layer

def th_layer(t, k):
    warm = k["warm"]
    lay = Image.new("RGBA", (S_L, S_L), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    O, B = O_L, B_L
    body = mix(T_COLD, T_WARM, warm)
    # strap
    if k["hang"]:
        d.line([(O - 58, B - 200), (O - 20, PIV[1] + 8), (O + 20, PIV[1] + 8), (O + 58, B - 200)], fill=(110, 76, 60, 255), width=12, joint="curve")
    else:
        d.arc((O - 70, B - 260, O + 70, B - 120), 180, 360, fill=(140, 96, 72, 255), width=11)
    # body
    d.rounded_rectangle((O - 72, B - 214, O + 72, B - 4), radius=34, fill=body + (255,), outline=INK, width=8)
    d.rounded_rectangle((O - 72, B - 46, O + 72, B - 4), radius=20, fill=BAND + (255,), outline=INK, width=7)
    d.rounded_rectangle((O - 50, B - 196, O - 34, B - 70), radius=8, fill=(255, 255, 255, int(70 + 80 * warm)))
    # neck
    d.rounded_rectangle((O - 52, B - 244, O + 52, B - 206), radius=10, fill=BAND + (255,), outline=INK, width=7)
    if k["cap"]:
        cap = mix(CAP_C, (226, 62, 62), warm)
        d.rounded_rectangle((O - 58, B - 318, O + 58, B - 236), radius=20, fill=cap + (255,), outline=INK, width=8)
        d.ellipse((O - 40, B - 306, O - 20, B - 290), fill=(255, 220, 220, 200))
    else:
        d.ellipse((O - 38, B - 256, O + 38, B - 236), fill=(60, 36, 34, 255), outline=INK, width=5)
    if warm < 0.95:
        fa = int(230 * (1 - warm))
        for j in range(5):
            x = O - 56 + j * 28; y = B - 48
            d.polygon([(x - 6, y), (x + 6, y), (x, y + 18 + 8 * (j % 2))], fill=(215, 238, 255, fa))
        d.arc((O - 72, B - 214, O + 72, B - 150), 200, 340, fill=(230, 245, 255, fa), width=9)
    draw_face(d, O, B - 128, k["f"], warm, t, sc=0.85)
    return lay

def place_thermos(frame, t, k):
    lay = th_layer(t, k)
    sv = 2.2 * k["shiver"] * math.sin(t * 60)
    if k["hang"]:
        if abs(k["swing"]) > 0.01: lay = lay.rotate(k["swing"], resample=Image.BICUBIC, center=PIV)
        ox, oy = PIV; hx, hy = BX, WY
        if k["warm"] > 0.05: add_glow(frame, BX, HANG_BOTTOM - 140, 240, (255, 200, 160), 0.3 * k["warm"])
        paste(frame, lay, hx - ox + sv, hy - oy)
    else:
        S = S_L; O, B = O_L, B_L; sq = k["sq"]; ox, oy = O, B
        if abs(sq - 1) > 0.005:
            nh = int(S * sq); nw = int(S * (2 - sq) ** 0.5)
            lay = lay.resize((nw, nh), Image.BICUBIC); ox, oy = O * nw / S, B * nh / S
        if abs(k["rot"]) > 0.01: lay = lay.rotate(k["rot"], resample=Image.BICUBIC, center=(ox, oy))
        if k["warm"] > 0.05: add_glow(frame, k["x"], k["y"] - 140, 250, (255, 200, 160), 0.3 * k["warm"])
        paste(frame, lay, k["x"] - ox, k["y"] - oy)

def th_mouth(k):
    """world position of the thermos opening (cap off)"""
    h = 246 * k["sq"]; a = math.radians(k["rot"])
    return k["x"] - math.sin(a) * h, k["y"] - math.cos(a) * h

# ---------------------------------------------------------------- antenna + ice
def draw_antenna(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle((POLE_X - 11, WY - 60, POLE_X + 11, GROUND + 4), fill=(92, 84, 110, 255), outline=INK, width=6)
    d.rectangle((BX - 90, WY - 9, POLE_X + 10, WY + 9), fill=(92, 84, 110, 255), outline=INK, width=6)
    d.ellipse((POLE_X - 20, WY - 80, POLE_X + 20, WY - 40), fill=(200, 80, 80, 255), outline=INK, width=6)
    fa = 1 - ease(seg(t, MELT[0], MELT[1])) if t >= MELT[0] else 1.0
    for j in range(7):                                           # icicles on the arm
        x = BX - 70 + j * 38; L = 26 + (j * 17) % 30
        if abs(x - BX) < 30: continue
        d.polygon([(x - 8, WY + 8), (x + 8, WY + 8), (x, WY + 8 + L)], fill=(215, 238, 255, 230))
    if fa > 0.01:                                                # ice lump around the strap knot
        a = int(235 * fa); r = 40 + 10 * fa
        d.rounded_rectangle((BX - r, WY - r * 0.8, BX + r, WY + r * 0.9), radius=18, fill=(200, 230, 255, int(a * 0.85)), outline=(130, 170, 220, a), width=6)
        d.line((BX - r * 0.5, WY - r * 0.4, BX - r * 0.1, WY - r * 0.6), fill=(255, 255, 255, a), width=5)
    if MELT[0] <= t < MELT[1] + 0.3:
        for j in range(5):
            yy = WY + 30 + ((t * 600 + j * 77) % 260)
            d.ellipse((BX - 40 + j * 20 - 5, yy - 8, BX - 40 + j * 20 + 5, yy + 8), fill=(180, 220, 255, 200))

# ---------------------------------------------------------------- cup + cocoa + steam + fog
def cup_pos(t):
    if t < CAP_POP[0]: return None
    k = seg(t, *CAP_POP)
    x0, y0 = BX, GROUND - 280
    x = lerp(x0, CUPX, ease(k)); y = lerp(y0, GROUND, k) - math.sin(k * math.pi) * 230
    rot = 540 * (1 - k) if k < 1 else 0
    return x, y, rot

def draw_cup(frame, t):
    p = cup_pos(t)
    if p is None: return
    x, y, rot = p
    lay = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    d.rounded_rectangle((42, 100, 158, 182), radius=20, fill=(226, 62, 62, 255), outline=INK, width=8)
    if t >= POUR[0] + 0.2:
        d.ellipse((52, 94, 148, 116), fill=COCOA + (255,), outline=INK, width=5)
    if abs(rot) > 0.01: lay = lay.rotate(rot % 360, resample=Image.BICUBIC, center=(100, 141))
    paste(frame, lay, x - 100, y - 182)

def draw_pour(frame, t, k):
    if not (POUR[0] + 0.1 <= t < POUR[1]): return
    mx, my = th_mouth(k); d = ImageDraw.Draw(frame, "RGBA")
    ex, ey = CUPX + 10, GROUND - 80
    pts = []
    for i in range(12):
        u = i / 11
        pts.append((lerp(mx, ex, u), lerp(my, ey, u * u) - math.sin(u * math.pi) * 30))
    d.line(pts, fill=COCOA + (255,), width=16, joint="curve")

def draw_steam(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    if STEAM[0] <= t < FOG_OUT[1]:                              # steam from the cup up to Ranta's glass
        for j in range(6):
            ph = (t * 1.6 + j / 6) % 1
            if t > FOG_IN[1] + 0.3 and ph < 0.2: continue
            x = lerp(CUPX, rs["x"] + 30, ph) + math.sin(ph * 9 + j) * 22
            y = lerp(GROUND - 90, GROUND - 300, ph)
            r = 16 + 26 * ph
            d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 250, 255, int(150 * math.sin(ph * math.pi))))

def draw_fog(frame, t, rs):
    if not (FOG_IN[0] <= t < FOG_OUT[1]): return
    a_in = ease(seg(t, *FOG_IN))
    clear = ease(seg(t, *FOG_OUT))                              # clears from the top down
    sc = 1.25; sq = rs.get("squash", 1.0)
    x0 = rs["x"] - 100 + rs.get("lean", 0) * 40; x1 = rs["x"] + 100 + rs.get("lean", 0) * 40
    y0 = rs["y"] - 310 * sc * sq; y1 = rs["y"] - 110 * sq
    yt = lerp(y0, y1, clear)
    if yt >= y1 - 4: return
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    d.rounded_rectangle((x0 + 6, y0 + 6, x1 - 6, y1 - 6), radius=50, fill=(244, 246, 252, int(242 * a_in)))
    for j in range(6):
        cx = lerp(x0 + 40, x1 - 40, (j % 3) / 2); cy = lerp(y0 + 60, y1 - 60, j // 3)
        d.ellipse((cx - 30, cy - 22, cx + 30, cy + 22), fill=(255, 255, 255, int(160 * a_in)))
    if clear > 0:
        d.rectangle((0, 0, frame.size[0], yt), fill=(0, 0, 0, 0))
        # wipe the top part away (keeps the bottom fog)
        m = lay.getchannel("A"); md = ImageDraw.Draw(m); md.rectangle((0, 0, frame.size[0], int(yt)), fill=0); lay.putalpha(m)
    frame.alpha_composite(lay)

# ---------------------------------------------------------------- steam heart peak
def draw_peak(frame, t, k):
    d = ImageDraw.Draw(frame, "RGBA")
    if PUFF[0] <= t < BOOM:
        top = (BX, GROUND - 260)
        kk = ease(seg(t, PUFF[0], PUFF[1]))
        # ribbon from the thermos up to the bottom tip of the heart
        tip = heart_pt(math.pi)
        rib = [(lerp(top[0], tip[0], u) + math.sin(u * 7 + t * 4) * 26 * (1 - u), lerp(top[1], tip[1], u)) for u in [i / 14 for i in range(15)]]
        n = max(2, int(15 * min(1, kk * 2.5)))
        d.line(rib[:n], fill=(250, 250, 255, 200), width=22, joint="curve")
        if kk > 0.4:                                            # draw the heart from the tip both ways
            hk = seg(kk, 0.4, 1.0)
            us = [math.pi + s * hk * math.pi * i / 30 for s in (-1, 1) for i in range(31)]
            for s in (-1, 1):
                pts = [heart_pt(math.pi + s * hk * math.pi * i / 30) for i in range(31)]
                d.line(pts, fill=(250, 250, 255, 220), width=24, joint="curve")
        if t >= HEART_GLOW[0]:
            g = ease(seg(t, *HEART_GLOW))
            add_glow(frame, HEART_C[0], HEART_C[1] - 40, 380, GOLD, 0.55 * g); d = ImageDraw.Draw(frame, "RGBA")
            pts = [heart_pt(i / 60 * 6.283) for i in range(60)]
            d.polygon(pts, fill=(255, 200, 120, int(200 * g)), outline=(255, 240, 200, 255))
            d.line(pts + [pts[0]], fill=mix((250, 250, 255), GOLD, g) + (255,), width=22, joint="curve")
    if BOOM <= t < BOOM + 0.5:
        kk = seg(t, BOOM, BOOM + 0.5)
        add_glow(frame, HEART_C[0], HEART_C[1], 460, (255, 235, 200), 0.75 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
    if BOOM <= t < BOOM + 4.6:                                  # little heart lights fall slowly
        fa = min(1, (t - BOOM) * 4) * (1 - ease(seg(t, BOOM + 3.4, BOOM + 4.6)))
        burst = ease_out(seg(t, BOOM, BOOM + 0.6))
        for (u, v, r, ph) in HEARTS:
            px = HEART_C[0] + u * burst + math.sin(t * 1.4 + ph) * 24
            py = HEART_C[1] - 160 + v * 320 * burst + max(0, t - BOOM - 0.4) * 150
            col = mix(GOLD, (255, 150, 160), (ph % 1))
            if r > 16: add_glow(frame, px, py, r * 3.5, col, 0.12 * fa); d = ImageDraw.Draw(frame, "RGBA")
            tw = 0.75 + 0.25 * math.sin(t * 5 + ph)
            d.polygon(heart_small(px, py, r / 16 * tw), fill=col + (int(255 * fa),))

def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX1, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    x0, y0 = HEART_C[0] - 60, HEART_C[1] + 60
    return lerp(x0, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(y0, ey, k)

# ---------------------------------------------------------------- teaser: wool hat on a string
def hat_y(t):
    if t < HAT_IN[0]: return None
    k = seg(t, *HAT_IN)
    end = WY + 250
    if k < 1: return lerp(WY - 500, end, ease_in(k) if k < 0.8 else 1) if k < 0.8 else end + math.sin((k - 0.8) / 0.2 * math.pi) * 30
    return end + math.sin((t - HAT_IN[1]) * 9) * 18 * math.exp(-(t - HAT_IN[1]) * 2.5)

def draw_hat(frame, t):
    y = hat_y(t)
    if y is None: return
    sw = 8 * math.sin(t * 5) * (t > HAT_IN[1])
    x = BX + 120 + sw
    d = ImageDraw.Draw(frame, "RGBA")
    d.line((BX + 120, WY + 6, x, y - 110), fill=(230, 230, 240, 255), width=4)
    d.pieslice((x - 82, y - 120, x + 82, y + 40), 180, 360, fill=(80, 120, 210, 255), outline=INK, width=8)
    d.rounded_rectangle((x - 88, y - 46, x + 88, y + 2), radius=16, fill=(120, 160, 235, 255), outline=INK, width=8)
    for j in range(5): d.line((x - 64 + j * 32, y - 42, x - 64 + j * 32, y - 4), fill=(90, 130, 215, 255), width=5)
    d.ellipse((x - 28, y - 150, x + 28, y - 94), fill=(240, 244, 255, 255), outline=INK, width=7)
    for sd in (-1, 1):                                          # sleepy cold eyes
        d.arc((x + sd * 30 - 12, y - 82, x + sd * 30 + 12, y - 62), 20, 160, fill=INK, width=6)
    for j in range(3):
        xx = x - 50 + j * 50
        d.polygon([(xx - 6, y + 2), (xx + 6, y + 2), (xx, y + 20)], fill=(215, 238, 255, 230))
    if t >= QPOP:
        kk = ease_out(seg(t, QPOP, QPOP + 0.3))
        d.text((x + 95, y - 190), "?", font=font(FONT_BLACK, int(120 * kk) + 4), fill=(255, 214, 140, int(255 * kk)))

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    cy = GROUND - 380
    if t < DODGE[0]:
        st.update(mouth="o", flame=1.0 + 0.5 * math.sin(seg(t, 0, DODGE[0]) * math.pi)); look_at(st, BX, cy)
    elif t < DODGE[1]:
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=-0.5)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, BX, cy)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=8, bob=8); st["mouth"] = "line"; look_at(st, BX, cy)
    elif t < SAD0:
        st.update(x=RX1, mouth="line"); look_at(st, BX, cy)
        if TUG2[0] <= t < TUG2[1]: st["mouth"] = "o"
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.3))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, BX, cy)
    elif t < IDEA0 + 0.4:
        k = seg(t, IDEA0, IDEA0 + 0.4)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX1
        base_fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3)) if t >= SHARE else 1.0
        gb = lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.7)))
        if t < SHARE - 0.2:
            st.update(mouth="smile"); look_at(st, BX, WY)
        elif t < FOG_IN[0]:                                # THE SHARE ... melt ... drop ... cap ... pour
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.2, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.7))),
                      mouth="smile", flame=max(0.32, base_fl), glassb=gb)
            look_at(st, BX, WY + 100 if t < DROP[0] else GROUND - 200)
            if t >= LIT0: st["mouth"] = "grin"
            if DROP[0] <= t < DROP[1] + 0.3: st["mouth"] = "o"
            kk = hop(st, t, DROP[1], 0.35, 45, 0.1)
            if CAP_POP[0] <= t: st["mouth"] = "o"; look_at(st, CUPX, GROUND - 100)
            if t >= POUR[0] + 0.2: st["mouth"] = "grin"
        elif t < FOG_OUT[0]:                               # fogged up: blind wobble -> bonk
            st.update(flame=0.32, glassb=0.72, mouth="o", lookx=0.0, looky=0.0)
            if WOBBLE[0] <= t < BONK:
                k = seg(t, WOBBLE[0], BONK)
                st["lean"] = 0.12 * math.sin(k * math.pi * 3)
                walk_seg(st, t, WOBBLE[0], BONK, RX1, RX1 + 45, rate=10, bob=6); st["lean"] = 0.14 * math.sin(k * math.pi * 3)
            elif t >= BONK:
                k = seg(t, BONK, BONK + 0.25)
                st.update(x=lerp(RX1 + 45, RX1 + 15, ease_out(k)), squash=1 - 0.12 * math.sin(k * math.pi), lean=-0.1 * (1 - k))
        elif t < DROP0:
            st.update(x=RX1 + 15, flame=0.32, glassb=0.72, mouth="line", lookx=0.0, looky=0.15)
            if DEADBLINK <= t < DEADBLINK + 0.15: st["blink"] = 1.0
            if t >= GIGGLE[0]:
                st["mouth"] = "smile"; look_at(st, BX, GROUND - 200)
            if t >= PUFF[0]:
                st["mouth"] = "o"; look_at(st, HEART_C[0], HEART_C[1] + 200)
            if t >= HEART_GLOW[0]: st["mouth"] = "grin"
            kk = hop(st, t, BOOM, 0.35, 40, 0.1)
            if kk is not None: st["flame"] = 0.32 + 0.4 * math.sin(kk * math.pi)
        elif t < FWOOM:
            st.update(x=RX1 + 15, flame=0.32, glassb=0.72, mouth="o")
            lx, ly = drop_xy(t); look_at(st, lx, ly)
            if t > FWOOM - 0.2: st.update(mouth="line", blink=1.0)
        else:
            k = seg(t, FWOOM, FWOOM + 0.6)
            st.update(x=RX1 + 15, mouth="o", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                      y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
            if t > FWOOM + 0.4: st["mouth"] = "grin"
        if t >= FRONT:
            k = ease(seg(t, FRONT, FRONT + 0.3))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1, y=GROUND)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.65, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if t >= HAT_IN[0] + 0.2:
                st.update(mouth="o"); look_at(st, BX + 120, WY + 200)
            kk = hop(st, t, HAT_HOP[0], HAT_HOP[1] - HAT_HOP[0], 80, 0.12)
            if kk is not None: st["flame"] = 1.35 + 0.4 * math.sin(kk * math.pi)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- scene
def draw_scene(frame, t, rs):
    k = th_state(t)
    draw_peak(frame, t, k)
    draw_antenna(frame, t)
    draw_hat(frame, t)
    place_thermos(frame, t, k)
    draw_pour(frame, t, k)
    draw_cup(frame, t)
    draw_puffs(frame, t, BX, DROP[1], 0.7)

def draw_puffs(frame, t, x, t0, R=1.0):
    if not (t0 <= t < t0 + 0.6): return
    k = seg(t, t0, t0 + 0.6); d = ImageDraw.Draw(frame, "RGBA")
    for (u, v, r) in PUFFS:
        px = x + u * (150 + 160 * ease_out(k)) * R; py = GROUND - 20 - v * 110 * ease_out(k) * R
        rr = r * (1 + k) * R
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(240, 246, 255, int(220 * (1 - k))))

def bump_mark(d, x, y, kk, big=1.0):
    for j in range(8):
        a = j / 8 * 6.283; r0, r1 = (60 + 20 * kk) * big, (80 + 50 * kk) * big
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1),
               fill=(225, 230, 248, int(230 * (1 - kk))), width=6)

CLONKS = [0.06, 1.1, TUG2[0] + 0.3]

def draw_front(frame, t, rs):
    draw_steam(frame, t, rs)
    draw_fog(frame, t, rs)
    d = ImageDraw.Draw(frame, "RGBA")
    for c in CLONKS:
        if c <= t < c + 0.35: bump_mark(d, BX + 95, WY + 120, seg(t, c, c + 0.35), 0.7)
    if BONK <= t < BONK + 0.35: bump_mark(d, rs["x"] + 130, GROUND - 230, seg(t, BONK, BONK + 0.35), 0.9)
    if DROP[1] <= t < DROP[1] + 0.35: bump_mark(d, BX, GROUND - 40, seg(t, DROP[1], DROP[1] + 0.35), 1.1)
    if SHARE - 0.15 <= t < SHARE + 0.5:                    # THE SHARE: a spark jumps up to the ice lump
        fx, fy = flame_tip(rs); ex, ey = BX, WY
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.5)))
        kk = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < kk < 1:
            x = lerp(fx, ex, kk); y = lerp(fy, ey, kk) - math.sin(kk * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.3)
        add_glow(frame, x, y, 150, (255, 200, 170), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(heart_small(x, y, 1.6), fill=(255, 190, 170, 255), outline=(255, 240, 225, 255))
    if FWOOM <= t < FWOOM + 1.4:
        kk = seg(t, FWOOM, FWOOM + 1.4); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=mix(GOLD, (255, 255, 255), j / 14) + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- cameras
SHAKES = [LAND, DROP[1], BONK, BOOM]

def _cam(t, ks):
    cx, cy, z = keyframes(t, ks)
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 6
    return cx, cy, z

def camera(t):
    return _cam(t, [(0.0, 1310, 860, 1.4), (4.2, 1310, 900, 1.4), (4.6, 1260, 920, 1.6), (7.4, 1260, 920, 1.6),
                    (8.0, 1320, 760, 1.0), (10.6, 1320, 760, 1.0), (11.4, 1300, 880, 1.25), (13.1, 1300, 880, 1.25),
                    (13.5, 1340, 820, 1.2), (15.5, 1340, 820, 1.2)])

def camera_v(t):   # BIG CHANGE 2026-12-30: close-up framing on the phone (was 1.05-1.35)
    return _cam(t, [(0.0, 1300, 830, 1.28), (3.7, 1290, 840, 1.32), (4.3, 1270, 900, 1.62), (5.4, 1270, 900, 1.62),
                    (5.8, 1235, 910, 1.78), (7.4, 1235, 910, 1.78), (8.1, 1330, 700, 0.88), (10.7, 1330, 700, 0.88),
                    (11.4, 1290, 890, 1.45), (13.0, 1290, 890, 1.45), (13.5, 1320, 790, 1.3), (15.5, 1320, 790, 1.3)])

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.05, [57, 60, 64], 45), (2.05, 2.5, [50, 53, 57], 38), (2.5, 3.0, [53, 56, 60], 41),
        (3.0, 4.45, [55, 59, 62, 65], 43), (4.45, 7.3, [53, 57, 60, 64], 44), (7.3, 13.3, [60, 64, 67, 71], 48),
        (13.3, 15.5, [57, 60, 64, 69], 40)])
    def clonk(t0, g=0.10):
        snd.add(snd.tok(420, 0.08), t0, g, 0.3); snd.add(snd.tok(640, 0.05), t0 + 0.02, g * 0.6, 0.3)
    for c in CLONKS: clonk(c)
    snd.add(snd.noise(0.25, 3000, 1500, lambda x: np.clip(x / 0.005, 0, 1) * np.exp(-x * 20)), 0.0, 0.06, 0.3)  # ice creak
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 0.75, 0.34, 0.10)
    snd.steps(WALK1[0] + 0.03, WALK1[1] - 0.03, math.pi / 6, 0.07, (700, 850), -0.2)
    snd.play([(76, 1), (72, 1), (69, 1.2)], SAD0 + 0.03, 0.22, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.03, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.15, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.28, 0.12, 0.2)
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.musicbox(PENTA[3 + i], 1.0, 3), LIT0 + i * 0.1, 0.05, 0.2)
    snd.add(snd.noise(0.6, 2000, 800, lambda x: np.clip(1 - x / 0.6, 0, 1) * 0.5), MELT[0], 0.05, 0.3)
    snd.add(snd.boing(900, 300, 0.25), DROP[0], 0.06, 0.3)
    snd.add(snd.boing(160, 60, 0.3), DROP[1], 0.14, 0.2); snd.add(snd.tok(500, 0.06), DROP[1], 0.08, 0.2)
    # cap POP -> tink; pour gloop; fog FWOOF; blind steps; BONK; deadpan
    snd.add(snd.boing(300, 1400, 0.15), CAP_POP[0], 0.09, 0.3)
    snd.add(snd.tok(1500, 0.04), CAP_POP[1], 0.07, -0.1)
    for i in range(5): snd.add(snd.boing(260 + 40 * i, 180, 0.12), POUR[0] + 0.15 + i * 0.09, 0.05, 0.0)
    snd.add(snd.noise(0.5, 600, 2500, lambda x: np.clip(x / 0.08, 0, 1) * np.exp(-x * 5)), FOG_IN[0], 0.10, -0.1)
    snd.steps(WOBBLE[0] + 0.02, BONK - 0.02, math.pi / 5, 0.06, (650, 800), -0.1)
    snd.add(snd.boing(220, 90, 0.25), BONK, 0.12, 0.1); snd.add(snd.tok(380, 0.07), BONK, 0.08, 0.1)
    snd.add(snd.noise(0.4, 3000, 6000, lambda x: np.exp(-x * 6) * 0.5), FOG_OUT[0], 0.04, -0.2)
    snd.add(snd.tok(1200, 0.04), DEADBLINK, 0.06, -0.2)
    for i, m in enumerate([84, 88, 84, 88, 91]): snd.add(snd.musicbox(m, 0.3, 8), GIGGLE[0] + 0.1 + i * 0.09, 0.05, 0.3)
    # peak: big breath, long steam ribbon, heart glows, pop
    snd.add(snd.noise(1.2, 1200, 3500, lambda x: np.clip(x / 0.2, 0, 1) * np.clip(1 - x / 1.2, 0, 1) * 0.6), PUFF[0] + 0.1, 0.07, 0.0)
    for i in range(6): snd.add(snd.musicbox(PENTA[3 + i], 1.4, 2), PUFF[0] + 0.3 + i * 0.15, 0.06, -0.3 + i * 0.12)
    for i, m in enumerate([79, 84, 88]): snd.add(snd.musicbox(m, 2.0, 2), HEART_GLOW[0] + i * 0.08, 0.08, 0.0)
    snd.add(snd.boing(200, 70, 0.5), BOOM, 0.10, 0.0)
    snd.add(snd.noise(1.2, 3000, 7000, lambda x: np.exp(-x * 3)), BOOM, 0.06, 0.0)
    for i in range(14): snd.add(snd.musicbox(PENTA[(i * 3) % 8 + 3], 0.8, 4), BOOM + 0.3 + i * 0.16, 0.035, -0.6 + (i % 7) * 0.2)
    snd.play(THEME_B, BOOM + 0.1, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    snd.add(snd.noise(1.0, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.33, 0.05, 0.4)
    # loop + teaser: a hat drops on a string and bounces (same CLONK family as frame 0)
    snd.add(snd.boing(1200, 400, 0.4), HAT_IN[0], 0.06, 0.3)
    snd.add(snd.boing(300, 700, 0.3), HAT_IN[1] - 0.1, 0.09, 0.3); clonk(HAT_IN[1], 0.08)
    snd.add(snd.boing(500, 1100, 0.3), HAT_HOP[0] + 0.03, 0.07, -0.2)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, 0.4); snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.04, 0.4)
    snd.ambience()
    snd.title_music()
