"""Episode 61 "The Cupcake Sneeze"  (pays off ep60's A/B teaser: B = cupcake)
Beat: frame 0 -> a little frosty cupcake TRAPPED IN A CAGE OF ICE BARS right next to Ranta, face visible,
      pushing at the bars - CLINK - Ranta hops back.  On-screen hook: "Can Ranta get it out?"
      -> Ranta steps close and stares. The cupcake pushes again and droops. Ranta sad -> idea
      -> THE SHARE: flame to the cage, a spark jumps (ting-ting) -> the bars melt, warm pink frosting, red cherry
      -> JOKE (new): the cupcake sniffles ... ACHOO! a puff of sugar covers Ranta in white dots. Deadpan blink at us.
         He shakes it off like a wet puppy. The cupcake giggles.
      -> PEAK (new): its cherry glows and shoots up like a little rocket -> a big pink-and-gold FIREWORK flower
         (New Year week), then two small ones; one spark floats down into Ranta's flame -> 1.35 -> face front, hops
      -> TEASER: two new shadows "A" (thermos) and "B" (rice ball) - "Who is next? Comment A or B".
Changes vs ep58-60: first image (ice-bar cage, not ice block / ice puddle / pole), title form ("The X Sneeze"),
peak (firework flower; not mirror ball / steam rings / sprinkle stars), joke (sugar sneeze; not landing on him).
BIG CHANGE (2026-12-28): SHORTER + FASTER - story 13 s instead of 18 s (judge by IG skip / avg watch % and TikTok views).
Refs: USE NEXT 1 (tiny joke: sugar sneeze + deadpan + shake-off), 2 (frame 0: trapped, face visible),
3 (A/B choice: payoff + new A/B teaser).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 61
EP_TITLE = "The Cupcake Sneeze"
SYNOPSIS = "A little cupcake is stuck in a cage of ice. Ranta shares a spark, the ice melts, and ACHOO! Then its cherry flies up and becomes a big firework."
STORY = 13.0
DUR = STORY + TITLE_LEN
CAPTION = "Can Ranta get it out?"
END_NOTE = "Who is next? Comment A or B"
MOMENT = (4.4, 6.9, "Sugar sneeze!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 5.3
EGG_POS = (1720, GROUND - 2)

def stars(): return base_stars(seed=561)

BX = 1430                         # cupcake / cage x
RX0, RXB, RX1 = 1170, 1100, 1225
A_POS = (1000, GROUND - 60)       # teaser A (thermos)
B_POS = (1640, GROUND - 50)       # teaser B (rice ball)
FW = (1380, GROUND - 900)         # firework center

TUG = 0.12
DODGE = (0.25, 0.7)
WALK1 = (0.8, 1.1)
TUG2 = (1.25, 1.65)
SAD0, IDEA0 = 1.75, 2.15
SHARE = 2.6
LIT0 = 2.8
MELT = (2.95, 3.6)
HOPOUT = (3.65, 4.05)
SNIFF = (4.35, 4.85)
ACHOO = 4.95
DEAD = 5.55
SHAKE = (5.9, 6.4)
GIGGLE = (6.0, 6.6)
CHERRY_GLOW = 6.75
LAUNCH = (7.0, 7.65)
BOOM = 7.65
BOOM2, BOOM3 = 8.15, 8.4
DROP0, FWOOM = 8.7, 9.3
FRONT = 9.6
JOY = (9.9, 10.55)
TEASE = 11.2
LOOKA, LOOKB = 11.5, 12.0
QPOP = 11.7

CUP_C, CUP_W = (120, 140, 200), (120, 196, 230)
FROST_C, FROST_W = (200, 210, 232), (255, 168, 200)
CHERRY_C, CHERRY_W = (150, 140, 170), (235, 50, 70)
FW_COLS = [(255, 120, 170), (255, 210, 90), (255, 160, 200), (255, 230, 150), (255, 255, 255)]
rng = random.Random(61)
SUGAR = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(5, 11)) for _ in range(46)]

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

def warm_of(t): return ease(seg(t, LIT0, LIT0 + 0.8)) if t >= SHARE else 0.0

# ---------------------------------------------------------------- cupcake
def cup_state(t):
    f = dict(eyes="open", mouth="o", lx=-0.7, ly=0.0, cheek=0.0)
    k = dict(x=BX, y=GROUND, rot=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), f=f, cherry=1.0)
    push = 0.0
    if t < 0.3: push = math.sin(seg(t, 0, 0.3) * math.pi)
    if TUG2[0] <= t < TUG2[1]: push = 0.7 * math.sin(seg(t, *TUG2) * math.pi)
    k["x"] = BX - 18 * push; k["rot"] = 6 * push
    f.update(eyes="closed" if push > 0.3 else "open", mouth="line" if push > 0.3 else "o")
    if TUG2[1] <= t < SHARE: f.update(mouth="sad", ly=0.4)
    if t >= SHARE: f.update(mouth="o", lx=-0.6, ly=-0.2)
    if t >= LIT0 + 0.3: f.update(eyes="happy", mouth="grin", cheek=1.0); k["shiver"] = 0.0
    if t >= MELT[0] and t < HOPOUT[0]: k["shiver"] = 0.0
    kk = hop_k(t, HOPOUT[0], HOPOUT[1])
    if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 90; k["sq"] = 1 + 0.1 * math.sin(kk * math.pi * 2)
    if SNIFF[0] <= t < ACHOO:                                # sniffle ... wind up
        w = seg(t, SNIFF[0], ACHOO)
        k["sq"] = 1 + 0.06 * math.sin(w * math.pi * 3) + 0.08 * w; k["rot"] = 8 * w
        f.update(eyes="closed", mouth="o", cheek=1.0)
    if ACHOO <= t < ACHOO + 0.35:                            # ACHOO - snaps forward toward Ranta
        w = seg(t, ACHOO, ACHOO + 0.35)
        k["sq"] = 1 - 0.12 * math.sin(w * math.pi); k["rot"] = -14 * math.sin(w * math.pi)
        f.update(eyes="closed", mouth="grin", cheek=1.0)
    if ACHOO + 0.35 <= t < GIGGLE[0]: f.update(eyes="open", mouth="o", lx=-0.9)
    if GIGGLE[0] <= t < GIGGLE[1]: k["rot"] = math.sin(t * 40) * 4; f.update(eyes="happy", mouth="grin", lx=-0.6)
    if t >= CHERRY_GLOW - 0.1: f.update(eyes="open", mouth="o", lx=0.0, ly=-1.0)
    if t >= LAUNCH[0]: k["cherry"] = 0.0
    if t >= BOOM: f.update(eyes="happy", mouth="grin", lx=0.0, ly=-0.8)
    for h0 in JOY:
        kk = hop_k(t, h0, h0 + 0.65)
        if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 60
    if t >= FRONT: f.update(ly=0.1, lx=-0.3)
    if t >= LOOKA - 0.2: f.update(eyes="open", mouth="o", lx=-1.0, ly=0.2)
    if t >= LOOKB - 0.1: f.update(lx=1.0)
    return k

def hop_k(t, a, b):
    return seg(t, a, b) if a <= t < b else None

def draw_face(d, cx, cy, f, warm, t, sc=1.0):
    lx, ly = f["lx"] * 7 * sc, f["ly"] * 6 * sc
    bl = blink_at(t, [3.3, 8.0, 12.4])
    for sd in (-1, 1):
        ex = cx + sd * 30 * sc + lx; ey = cy
        e = f["eyes"]
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 11 * sc, ey + ly - 14 * sc, ex + 11 * sc, ey + ly + 14 * sc), fill=(40, 22, 30, 255))
            d.ellipse((ex - 6 * sc, ey + ly - 9 * sc, ex + 1 * sc, ey + ly - 3 * sc), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 12 * sc, ey - 6 * sc, ex + 12 * sc, ey + 14 * sc), 200, 340, fill=INK, width=max(3, int(6 * sc)))
        else:
            d.arc((ex - 12 * sc, ey - 10 * sc, ex + 12 * sc, ey + 6 * sc), 20, 160, fill=INK, width=max(3, int(6 * sc)))
        cr = (11 + 4 * f["cheek"]) * sc
        d.ellipse((cx + sd * 50 * sc - cr, ey + 18 * sc - cr * 0.6, cx + sd * 50 * sc + cr, ey + 18 * sc + cr * 0.6),
                  fill=mix((170, 150, 205), (255, 150, 150), warm) + (220,))
    mx, my = cx + lx * 0.6, cy + 22 * sc
    m = f["mouth"]; w3 = max(2, int(3 * sc)); w5 = max(3, int(5 * sc))
    if m == "grin": d.chord((mx - 14 * sc, my - 6 * sc, mx + 14 * sc, my + 14 * sc), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "o": d.ellipse((mx - 8 * sc, my - 3 * sc, mx + 8 * sc, my + 14 * sc), fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "line": d.line((mx - 10 * sc, my + 4 * sc, mx + 10 * sc, my + 4 * sc), fill=INK, width=w5)
    else: d.arc((mx - 12 * sc, my, mx + 12 * sc, my + 16 * sc), 205, 335, fill=INK, width=w5)

def cupcake_layer(t, k):
    """layer with the cupcake; anchor = bottom center"""
    warm = k["warm"]
    S = 400; O = S // 2; B = S - 20
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    cup = mix(CUP_C, CUP_W, warm); frost = mix(FROST_C, FROST_W, warm)
    cupd = tuple(int(c * 0.78) for c in cup)
    # paper cup (trapezoid with ridges)
    top, bot = B - 130, B
    d.polygon([(O - 92, top), (O + 92, top), (O + 66, bot), (O - 66, bot)], fill=cup + (255,), outline=INK)
    for j in range(1, 8):
        xt = O - 92 + j * 184 / 8; xb = O - 66 + j * 132 / 8
        d.line((xt, top + 4, xb, bot - 4), fill=cupd + (255,), width=5)
    d.line([(O - 92, top), (O - 66, bot), (O + 66, bot), (O + 92, top)], fill=INK, width=8)
    # frosting swirl (three stacked puffs)
    d.ellipse((O - 112, top - 70, O + 112, top + 26), fill=frost + (255,), outline=INK, width=8)
    d.ellipse((O - 82, top - 118, O + 82, top - 30), fill=frost + (255,), outline=INK, width=8)
    d.ellipse((O - 48, top - 156, O + 48, top - 86), fill=frost + (255,), outline=INK, width=8)
    d.ellipse((O + 20, top - 140, O + 40, top - 128), fill=(255, 255, 255, int(120 + 100 * warm)))
    d.ellipse((O + 40, top - 92, O + 66, top - 78), fill=(255, 255, 255, int(120 + 100 * warm)))
    # cherry (leaves when it launches)
    if k["cherry"] > 0.5:
        cc = mix(CHERRY_C, CHERRY_W, warm)
        glow = ease(seg(t, CHERRY_GLOW, LAUNCH[0]))
        cc = mix(cc, (255, 200, 150), 0.5 * glow)
        d.line((O + 4, top - 176, O + 16, top - 204), fill=INK, width=6)
        d.ellipse((O - 24, top - 196, O + 24, top - 148), fill=cc + (255,), outline=INK, width=7)
        d.ellipse((O - 12, top - 186, O - 2, top - 176), fill=(255, 255, 255, 220))
    # frost on top
    if warm < 0.95:
        fa = int(220 * (1 - warm))
        d.arc((O - 100, top - 62, O + 100, top + 18), 200, 300, fill=(240, 250, 255, fa), width=6)
        for j in range(5):
            x = O - 60 + j * 30; y = top + 20
            d.polygon([(x - 6, y), (x + 6, y), (x, y + 18 + 8 * (j % 2))], fill=(215, 238, 255, fa))
    draw_face(d, O, top + 48, k["f"], warm, t, sc=0.8)
    ox, oy = O, B
    if abs(k["sq"] - 1) > 0.005:
        nh = int(S * k["sq"]); nw = int(S * (2 - k["sq"]) ** 0.5)
        lay = lay.resize((nw, nh), Image.BICUBIC); ox, oy = O * nw / S, B * nh / S
    if abs(k["rot"]) > 0.01:
        big = Image.new("RGBA", (lay.width * 2, lay.height * 2), (0, 0, 0, 0))
        big.paste(lay, (int(lay.width - ox), int(lay.height - oy)))
        big = big.rotate(k["rot"], resample=Image.BICUBIC, center=(lay.width, lay.height))
        ox, oy = lay.width, lay.height; lay = big
    return lay, ox, oy

def place_cup(frame, t, k):
    lay, ox, oy = cupcake_layer(t, k)
    sv = 2.0 * k["shiver"] * math.sin(t * 60)
    if k["warm"] > 0.05:
        add_glow(frame, k["x"], k["y"] - 160, 240, (255, 170, 190), 0.30 * k["warm"])
    paste(frame, lay, k["x"] - ox + sv, k["y"] - oy)

def cherry_top(k):
    return k["x"], k["y"] - 20 - 130 - 172

# ---------------------------------------------------------------- ice cage
def draw_cage(frame, t, part):
    """part 'back' = back bars + floor ring, 'front' = front bars + dome"""
    if t >= MELT[1]: return
    m = ease(seg(t, MELT[0], MELT[1])); a = 1 - m
    d = ImageDraw.Draw(frame, "RGBA")
    fill = (200, 232, 255, int(95 * a)); edge = (110, 165, 230, int(240 * a)); hi = (245, 252, 255, int(200 * a))
    top = GROUND - 360 + 200 * m
    xs = [-160, -100, 100, 160] if part == "front" else [-130, -50, 50, 130]
    for j, dx in enumerate(xs):
        x = BX + dx; w = 15 if part == "front" else 11
        d.rounded_rectangle((x - w, top + 30, x + w, GROUND + 6), radius=w, fill=fill, outline=edge, width=5)
        d.line((x - w / 3, top + 44, x - w / 3, GROUND - 10), fill=hi, width=4)
    if part == "front":
        d.chord((BX - 172, top - 40, BX + 172, top + 90), 180, 360, fill=(200, 232, 255, int(190 * a)), outline=edge, width=6)
        d.arc((BX - 130, top - 20, BX + 40, top + 60), 200, 260, fill=hi, width=5)
        d.rounded_rectangle((BX - 176, GROUND - 14, BX + 176, GROUND + 12), radius=12, fill=(200, 232, 255, int(200 * a)), outline=edge, width=5)
        if MELT[0] <= t < MELT[1]:
            for j in range(6):
                x = BX - 150 + j * 60; yy = top + 60 + ((t * 420 + j * 50) % 220)
                d.ellipse((x - 6, yy - 9, x + 6, yy + 9), fill=(180, 220, 255, int(220 * a)))

# ---------------------------------------------------------------- sugar on Ranta
def sugar_amt(t):
    if t < ACHOO + 0.08: return 0.0
    if t < SHAKE[0]: return 1.0
    return 1 - ease(seg(t, SHAKE[0], SHAKE[1]))

def draw_sugar(frame, t, rs):
    a = sugar_amt(t)
    d = ImageDraw.Draw(frame, "RGBA")
    if ACHOO <= t < ACHOO + 0.3:                             # the sugar puff flying at Ranta
        kk = seg(t, ACHOO, ACHOO + 0.3)
        for (u, v, r) in SUGAR[:30]:
            x = lerp(BX - 60, rs["x"] + 60 * u, kk) ; y = lerp(GROUND - 230, GROUND - 230 + 170 * v, kk) + 40 * v * math.sin(kk * 3)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 235))
        add_glow(frame, lerp(BX - 60, rs["x"], kk), GROUND - 230, 200, (255, 255, 255), 0.35 * (1 - kk))
    if a <= 0.01: return
    d = ImageDraw.Draw(frame, "RGBA")
    shake = math.sin(t * 50) * 14 if SHAKE[0] <= t < SHAKE[1] else 0
    fly = seg(t, SHAKE[0], SHAKE[1])
    for (u, v, r) in SUGAR:
        x = rs["x"] + shake + u * 92 * (1 + 2.2 * fly); y = GROUND - 215 + v * 175 * (1 + 0.4 * fly) - 60 * fly * (1 - abs(u))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(235 * a)))

# ---------------------------------------------------------------- cherry rocket + firework
def cherry_xy(t, k):
    x0, y0 = cherry_top(cup_state(LAUNCH[0] - 0.01))
    kk = ease_out(seg(t, LAUNCH[0], LAUNCH[1]))
    return lerp(x0, FW[0], kk) + math.sin(kk * math.pi * 3) * 14, lerp(y0, FW[1], kk)

def draw_firework(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    if LAUNCH[0] <= t < BOOM:
        x, y = cherry_xy(t, None)
        for j in range(8):                                   # trail
            tt = t - j * 0.03
            if tt < LAUNCH[0]: break
            tx, ty = cherry_xy(tt, None)
            d.ellipse((tx - 9 + j, ty - 9 + j, tx + 9 - j, ty + 9 - j), fill=(255, 210, 160, int(200 - j * 24)))
        add_glow(frame, x, y, 110, (255, 120, 120), 0.7); d = ImageDraw.Draw(frame, "RGBA")
        d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(240, 60, 80, 255), outline=INK, width=6)
    for (t0, cx, cy, R, n, rot) in ((BOOM, FW[0], FW[1], 330, 22, 0.0), (BOOM2, FW[0] - 230, FW[1] + 170, 150, 12, 0.3),
                                    (BOOM3, FW[0] + 220, FW[1] + 120, 160, 12, 0.1)):
        if not (t0 <= t < t0 + 1.6): continue
        kk = seg(t, t0, t0 + 1.6); r = R * ease_out(min(1, kk * 1.6)); fa = 1 - ease(seg(t, t0 + 0.7, t0 + 1.6))
        if kk < 0.25: add_glow(frame, cx, cy, R * 1.2, (255, 220, 200), 0.6 * (1 - kk * 4)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(n):
            a = j / n * 6.283 + rot; col = FW_COLS[j % len(FW_COLS)]
            px = cx + math.cos(a) * r; py = cy + math.sin(a) * r + 60 * kk * kk
            qx = cx + math.cos(a) * r * 0.55; qy = cy + math.sin(a) * r * 0.55 + 50 * kk * kk
            d.line((qx, qy, px, py), fill=col + (int(220 * fa),), width=6)
            tw = 0.7 + 0.3 * math.sin(t * 20 + j)
            d.polygon(star_poly(px, py, 13 * tw * (1 - 0.4 * kk), t * 2 + j), fill=col + (int(255 * fa),))
        if t0 == BOOM and kk > 0.05:                          # inner heart-pink ring
            for j in range(12):
                a = j / 12 * 6.283 + 0.26; px = cx + math.cos(a) * r * 0.4; py = cy + math.sin(a) * r * 0.4 + 40 * kk * kk
                d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(255, 245, 230, int(255 * fa)))

def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX1, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    x0, y0 = FW[0] - 120, FW[1] + 200
    return lerp(x0, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(y0, ey, k)

# ---------------------------------------------------------------- teaser shadows (A thermos, B rice ball)
def draw_teaser(frame, t):
    a = ease(seg(t, TEASE, TEASE + 0.4))
    if a <= 0.01: return
    d = ImageDraw.Draw(frame, "RGBA")
    col = (14, 14, 34, int(255 * a)); edge = (120, 140, 210, int(200 * a))
    x, y = A_POS; sv = 3 * math.sin(t * 55)                  # A: thermos
    d.rounded_rectangle((x - 46 + sv, y - 150, x + 46 + sv, y + 60), radius=30, fill=col, outline=edge, width=4)
    d.rounded_rectangle((x - 34 + sv, y - 190, x + 34 + sv, y - 140), radius=12, fill=col, outline=edge, width=4)
    x2, y2 = B_POS; sv2 = 3 * math.sin(t * 50 + 1)          # B: rice ball
    d.polygon([(x2 + sv2, y2 - 130), (x2 + 82 + sv2, y2 + 50), (x2 - 82 + sv2, y2 + 50)], fill=col, outline=edge)
    d.rounded_rectangle((x2 - 50 + sv2, y2 + 4, x2 + 50 + sv2, y2 + 52), radius=6, fill=col, outline=edge, width=3)
    for (cx, cy, s) in ((x + sv, y - 80, 0.8), (x2 + sv2, y2 - 20, 0.85)):
        if not (TEASE + 0.7 <= t < TEASE + 0.85):
            for sd in (-1, 1):
                ex = cx + sd * 13 * s
                d.ellipse((ex - 6 * s, cy - 8 * s, ex + 6 * s, cy + 8 * s), fill=(250, 250, 255, int(255 * a)))
    if t >= QPOP:
        kk = ease_out(seg(t, QPOP, QPOP + 0.3)); fnt = font(FONT_BLACK, int(110 * kk) + 4)
        d.text((A_POS[0] - 34, A_POS[1] - 330), "A", font=fnt, fill=(255, 214, 140, int(255 * kk)))
        if t >= QPOP + 0.3:
            k2 = ease_out(seg(t, QPOP + 0.3, QPOP + 0.6)); f2 = font(FONT_BLACK, int(110 * k2) + 4)
            d.text((B_POS[0] - 30, B_POS[1] - 290), "B", font=f2, fill=(255, 214, 140, int(255 * k2)))

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    cy = GROUND - 200
    if t < DODGE[0]:
        st.update(mouth="o"); look_at(st, BX, cy)
    elif t < DODGE[1]:                                     # CLINK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=-0.1)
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
            st.update(mouth="smile"); look_at(st, BX, cy)
        elif t < SNIFF[0]:                                 # THE SHARE ... melt ... it hops out
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.2, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.7))),
                      mouth="smile", flame=max(0.32, base_fl), glassb=gb)
            look_at(st, BX, cy)
            if t >= LIT0: st["mouth"] = "grin"
        elif t < ACHOO:                                    # uh oh ...
            st.update(flame=0.32, glassb=0.72, mouth="o"); look_at(st, BX, cy)
        elif t < SHAKE[0]:                                 # sugar-coated, deadpan at us
            st.update(flame=0.32, glassb=0.72, mouth="o", lookx=0.0, looky=0.1)
            if t < ACHOO + 0.3: st["squash"] = 1 - 0.1 * math.sin(seg(t, ACHOO, ACHOO + 0.3) * math.pi); st["lean"] = -0.08
            if t >= ACHOO + 0.35: st["mouth"] = "line"
            if DEAD <= t < DEAD + 0.15: st["blink"] = 1.0
        elif t < SHAKE[1]:                                 # shake it off
            k = seg(t, SHAKE[0], SHAKE[1])
            st.update(flame=0.32 + 0.2 * math.sin(k * math.pi), glassb=0.72, mouth="line", lean=0.12 * math.sin(t * 50),
                      squash=1 + 0.05 * math.sin(t * 50), blink=1.0, lookx=0.0)
        elif t < DROP0:
            st.update(flame=0.32, glassb=0.72, mouth="smile"); look_at(st, BX, cy)
            if t >= CHERRY_GLOW: look_at(st, BX, GROUND - 500); st["mouth"] = "o"
            if t >= LAUNCH[0]: look_at(st, FW[0], FW[1]); st["mouth"] = "o"
            if t >= BOOM + 0.1: st["mouth"] = "grin"
            kk = hop(st, t, BOOM, 0.35, 40, 0.1)
            if kk is not None: st["flame"] = 0.32 + 0.4 * math.sin(kk * math.pi)
        elif t < FWOOM:
            st.update(flame=0.32, glassb=0.72, mouth="o")
            lx, ly = drop_xy(t); look_at(st, lx, ly)
            if t > FWOOM - 0.2: st.update(mouth="line", blink=1.0)
        else:
            k = seg(t, FWOOM, FWOOM + 0.6)
            st.update(mouth="o", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                      y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
            if t > FWOOM + 0.4: st["mouth"] = "grin"
        if t >= FRONT:
            k = ease(seg(t, FRONT, FRONT + 0.3))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1, y=GROUND)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.65, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if t >= LOOKA:
                st.update(mouth="o"); look_at(st, A_POS[0], A_POS[1] - 80)
                kk = hop(st, t, QPOP, 0.4, 45, 0.1)
                if kk is not None: st["flame"] = 1.35 + 0.3 * math.sin(kk * math.pi)
                if t >= LOOKB: look_at(st, B_POS[0], B_POS[1] - 60)
                if t >= LOOKB + 0.6: st.update(mouth="smile", lookx=0.0, looky=0.1)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- scene
def draw_scene(frame, t, rs):
    k = cup_state(t)
    draw_firework(frame, t)
    draw_cage(frame, t, "back")
    place_cup(frame, t, k)
    draw_cage(frame, t, "front")
    draw_teaser(frame, t)

def bump_mark(d, x, y, kk, big=1.0):
    for j in range(8):
        a = j / 8 * 6.283; r0, r1 = (60 + 20 * kk) * big, (80 + 50 * kk) * big
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1),
               fill=(225, 230, 248, int(230 * (1 - kk))), width=6)

def draw_front(frame, t, rs):
    draw_sugar(frame, t, rs)
    d = ImageDraw.Draw(frame, "RGBA")
    if TUG <= t < TUG + 0.4: bump_mark(d, BX - 150, GROUND - 200, seg(t, TUG, TUG + 0.4), 0.9)
    if TUG2[0] + 0.15 <= t < TUG2[0] + 0.5: bump_mark(d, BX - 150, GROUND - 200, seg(t, TUG2[0] + 0.15, TUG2[0] + 0.5), 0.6)
    if SHARE - 0.15 <= t < SHARE + 0.5:                    # THE SHARE: a spark jumps to the cage / cupcake
        fx, fy = flame_tip(rs); ex, ey = BX - 40, GROUND - 330
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.5)))
        kk = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < kk < 1:
            x = lerp(fx, ex, kk); y = lerp(fy, ey, kk) - math.sin(kk * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.3)
        add_glow(frame, x, y, 150, (255, 200, 170), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, 22, t * 2), fill=(255, 220, 200, 255), outline=(255, 248, 225, 255))
    if FWOOM <= t < FWOOM + 1.4:
        kk = seg(t, FWOOM, FWOOM + 1.4); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=FW_COLS[j % 5] + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- cameras
SHAKES = [TUG, ACHOO, BOOM]

def _cam(t, ks):
    cx, cy, z = keyframes(t, ks)
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera(t):
    return _cam(t, [(0.0, 1330, 900, 1.4), (4.6, 1330, 900, 1.4), (5.0, 1290, 900, 1.55), (6.5, 1290, 900, 1.55),
                    (7.2, 1360, 640, 0.9), (8.6, 1360, 640, 0.9), (9.6, 1340, 880, 1.15), (11.0, 1340, 880, 1.15),
                    (11.5, 1330, 880, 1.05), (13.0, 1330, 880, 1.05)])

def camera_v(t):
    return _cam(t, [(0.0, 1325, 900, 1.15), (4.6, 1325, 900, 1.15), (5.0, 1310, 890, 1.25), (6.5, 1310, 890, 1.25),
                    (7.2, 1360, 640, 0.85), (8.6, 1360, 640, 0.85), (9.6, 1340, 870, 1.05), (11.0, 1340, 870, 1.05),
                    (11.5, 1320, 860, 0.9), (13.0, 1320, 860, 0.9)])

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.75, [57, 60, 64], 45), (1.75, 2.15, [50, 53, 57], 38), (2.15, 2.6, [53, 56, 60], 41),
        (2.6, 4.35, [55, 59, 62, 65], 43), (4.35, 6.75, [53, 57, 60, 64], 44), (6.75, 11.2, [60, 64, 67, 71], 48),
        (11.2, 13.0, [57, 60, 64, 69], 40)])
    def clink(t0, g=0.08, p=0.3):
        snd.add(snd.musicbox(100, 0.4, 8), t0, g, p); snd.add(snd.tok(2400, 0.03), t0, g * 0.8, p); snd.add(snd.tok(1900, 0.03), t0 + 0.07, g * 0.5, p)
    for i in range(3): snd.add(snd.tok(1600 + 200 * (i % 2), 0.03), 0.0 + i * 0.05, 0.05, 0.3)
    clink(TUG, 0.10)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 0.7, 0.34, 0.10)
    snd.steps(WALK1[0] + 0.03, WALK1[1] - 0.03, math.pi / 6, 0.07, (700, 850), -0.2)
    clink(TUG2[0] + 0.15, 0.06)
    snd.play([(76, 1), (72, 1), (69, 1.2)], SAD0 + 0.03, 0.22, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.03, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.15, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.28, 0.12, 0.2)
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.musicbox(PENTA[3 + i], 1.0, 3), LIT0 + i * 0.1, 0.05, 0.2)
    snd.add(snd.noise(0.6, 2000, 800, lambda x: np.clip(1 - x / 0.6, 0, 1) * 0.5), MELT[0], 0.04, 0.3)
    snd.add(snd.boing(400, 900, 0.3), HOPOUT[0], 0.06, 0.3); snd.add(snd.tok(1000, 0.05), HOPOUT[1], 0.05, 0.3)
    # joke: sniff sniff ... ACHOO ... deadpan ... shake ... giggle
    for i in range(3): snd.add(snd.noise(0.09, 1800, 2600, lambda x: np.clip(x / 0.03, 0, 1) * np.exp(-x * 30)), SNIFF[0] + i * 0.17, 0.05, 0.3)
    snd.add(snd.boing(300, 700, 0.15), ACHOO - 0.12, 0.05, 0.3)
    snd.add(snd.noise(0.45, 900, 3500, lambda x: np.clip(x / 0.02, 0, 1) * np.exp(-x * 7)), ACHOO, 0.16, 0.1)
    snd.add(snd.boing(600, 200, 0.25), ACHOO + 0.02, 0.08, 0.1)
    snd.add(snd.tok(1200, 0.04), DEAD, 0.05, -0.2)
    for i in range(6): snd.add(snd.tok(900 + 200 * (i % 2), 0.03), SHAKE[0] + i * 0.08, 0.05, -0.2)
    for i, m in enumerate([84, 88, 84, 88, 91]): snd.add(snd.musicbox(m, 0.3, 8), GIGGLE[0] + 0.1 + i * 0.09, 0.05, 0.3)
    # cherry rocket ... BOOM
    for i in range(4): snd.add(snd.musicbox(PENTA[4 + i], 0.5, 5), CHERRY_GLOW + i * 0.06, 0.04, 0.2)
    snd.add(snd.noise(0.7, 500, 3000, lambda x: np.clip(x / 0.6, 0, 1) * np.exp(-x * 1.5)), LAUNCH[0], 0.07, 0.0)
    snd.add(snd.boing(200, 60, 0.5), BOOM, 0.14, 0.0)
    snd.add(snd.noise(1.4, 400, 6000, lambda x: np.exp(-x * 3)), BOOM, 0.09, 0.0)
    for i in range(12): snd.add(snd.tok(2600 + 300 * (i % 3), 0.02), BOOM + 0.25 + i * 0.07, 0.035, -0.6 + i * 0.1)
    snd.add(snd.boing(240, 90, 0.3), BOOM2, 0.07, -0.4); snd.add(snd.boing(260, 90, 0.3), BOOM3, 0.07, 0.4)
    snd.play(THEME_B, BOOM + 0.1, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    snd.add(snd.noise(1.0, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.33, 0.05, 0.4)
    for i in range(5): snd.add(snd.tok(1700 + 120 * (i % 2), 0.03), TEASE + 0.2 + i * 0.07, 0.03, -0.6)
    for i in range(5): snd.add(snd.tok(1500 + 120 * (i % 2), 0.03), TEASE + 0.5 + i * 0.07, 0.03, 0.6)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, -0.4); snd.add(snd.musicbox(91, 1.4, 3), QPOP + 0.3, 0.06, 0.4)
    snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.05, 0.0)
    snd.ambience()
    snd.title_music()
