"""Episode 60 "Donut on a Pole"  (pays off ep59's A/B teaser: A = donut)
Beat: frame 0 -> a little frosty donut FROZEN HALFWAY DOWN A ROOF POLE right next to Ranta, face visible,
      tugging up (it stretches and snaps back) - CLINK - Ranta hops back.  On-screen hook: "Can Ranta get it down?"
      -> Ranta comes close and stares. The donut tries again and droops. Ranta sad -> idea
      -> THE SHARE: flame to the donut, a spark jumps (ting-ting) -> warm brown dough, pink icing, sprinkles pop on;
         the ice collar melts
      -> JOKE: SPROING - it pops off the top of the pole, flies ... and lands on Ranta's head, his flame poking up
         through the hole like a birthday candle. Ranta squashes, deadpan blink at us. The donut giggles, hops off.
      -> PEAK (new): the donut wiggles and its sprinkles fly up into the sky and turn into colored twinkling stars;
         one floats down into Ranta's flame -> 1.35 -> face front, grin, both hop
      -> TEASER: two new shadows "A" (duck) and "B" (cupcake) - "Who is next? Comment A or B".
Changes vs ep57-59: first image (stuck HIGH on a pole, not snow lump / ice block / ice puddle), title form (noun + place),
peak (sprinkles become stars; not star on top / mirror ball / steam rings).
BIG CHANGE (2026-12-27): first on-screen text hook question in frame 0 (CAPTION "Can Ranta get it down?").
Refs: USE NEXT 1 (tiny joke: donut hat / birthday candle), 2 (frame 0 readable: stuck, face visible),
4 (series thread: payoff + A/B choice teaser).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 60
EP_TITLE = "Donut on a Pole"
SYNOPSIS = "A little donut is frozen on a pole. Ranta shares a spark, and it pops off and lands right on his head! Then its sprinkles fly up and become stars."
STORY = 18.0
DUR = STORY + TITLE_LEN
CAPTION = "Can Ranta get it down?"
END_NOTE = "Who is next? Comment A or B"
MOMENT = (4.9, 7.4, "Donut hat!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 6.5
EGG_POS = (1760, GROUND - 2)

def stars(): return base_stars(seed=560)

BX = 1500                        # pole x
POLE_TOP = GROUND - 360
DY_STUCK = GROUND - 220          # donut center while stuck
RX0, RXB, RX1 = 1160, 1090, 1220
DX_GROUND = 1630                 # where the donut sits after hopping off
A_POS = (1000, GROUND - 52)      # teaser shadow A (duck)
B_POS = (1500, POLE_TOP - 64)    # teaser shadow B (cupcake) - on top of the empty pole
ORX, ORY, THICK = 125, 66, 34    # donut outer radii + side thickness
HRX, HRY = 42, 19                # hole

TUG = 0.15
DODGE = (0.3, 0.8)
WALK1 = (1.0, 1.4)
TUG2 = (1.85, 2.35)
SAD0, IDEA0 = 2.5, 3.05
SHARE = 3.65
LIT0 = 3.9
MELT = (4.2, 4.9)
POPUP = (5.0, 5.8)
LAND = 5.8
DEAD = 6.35
GIGGLE = (6.6, 7.2)
HOPOFF = (7.4, 8.0)
SPRINK = 8.25
TWINK = 9.45
DROP0, FWOOM = 10.4, 11.0
FRONT = 11.5
JOY = (11.9, 12.6)
HFADE = (13.4, 14.2)
TEASE = 14.2
LOOKA, LOOKB = 14.6, 15.3
QPOP = 14.9

DOUGH_C, DOUGH_W = (150, 150, 170), (214, 150, 88)
DOUGH_DC, DOUGH_DW = (112, 112, 138), (160, 98, 56)
ICE_C, ICE_W = (196, 212, 236), (255, 146, 186)
SPR_COLS = [(255, 90, 90), (255, 210, 70), (110, 200, 255), (130, 230, 140), (255, 255, 255), (200, 140, 255)]
rng = random.Random(60)
SPR = [(rng.uniform(0.15, 0.85), rng.uniform(-1, 1), rng.uniform(0, 3.1), SPR_COLS[i % 6]) for i in range(16)]
SKY = [(lerp(1150, 1640, (i % 8) / 7) + rng.uniform(-30, 30), GROUND - 640 - (i // 8) * 220 - rng.uniform(0, 140)) for i in range(16)]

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

def warm_of(t): return ease(seg(t, LIT0, LIT0 + 1.0)) if t >= SHARE else 0.0
def fade_amt(t, floor=0.0): return floor + (1 - floor) * (1 - ease(seg(t, HFADE[0], HFADE[1])))

def head_y(t):
    """center of the donut when it sits on Ranta's cap (follows his squash)"""
    sq = 1.0
    if LAND <= t < LAND + 0.35: sq = 1 - 0.14 * math.sin(seg(t, LAND, LAND + 0.35) * math.pi)
    return GROUND - 440 * sq - 8

# ---------------------------------------------------------------- donut state
def donut_state(t):
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, cheek=0.0)
    k = dict(x=BX, y=DY_STUCK, rot=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), f=f, mode="pole")
    if t < POPUP[0]:
        tug = 0.0
        if t < 0.3: tug = math.sin(seg(t, 0.0, 0.3) * math.pi / 2)
        elif t < 0.65: tug = math.sin(seg(t, 0.3, 0.65) * math.pi * 3) * 0.35 * (1 - seg(t, 0.3, 0.65))
        if TUG2[0] <= t < TUG2[1]: tug = 0.55 * math.sin(seg(t, TUG2[0], TUG2[1]) * math.pi)
        k["y"] = DY_STUCK - 16 * tug; k["sq"] = 1 + 0.18 * tug
        k["rot"] = math.sin(t * 15) * 3 if t < SHARE else 0
        f.update(eyes="closed" if tug > 0.3 else "open", mouth="line" if tug > 0.3 else "o", lx=-0.8, ly=-0.2)
        if 0.8 <= t < TUG2[0]: f.update(mouth="o", lx=-0.9)
        if t >= TUG2[1]: f.update(mouth="sad", lx=-0.9, ly=0.3)
        if t >= SHARE: f.update(mouth="o", eyes="open", lx=-0.7, ly=-0.2)
        if t >= LIT0 + 0.5: f.update(eyes="happy", mouth="grin", cheek=1.0)
        if t >= MELT[1]: k["sq"] = 1 + 0.08 * math.sin(seg(t, MELT[1], POPUP[0]) * math.pi)   # crouch
    elif t < LAND:                                           # SPROING - up off the pole, arcs onto Ranta's head
        kk = seg(t, POPUP[0], POPUP[1])
        x = lerp(BX, RX1, ease(kk)); y0, y1 = DY_STUCK, head_y(LAND)
        y = lerp(y0, y1, kk) - math.sin(kk * math.pi) * 330
        k.update(x=x, y=y, rot=-360 * ease(kk) * 0 + 18 * math.sin(kk * math.pi), shiver=0.0, mode="fly")
        f.update(eyes="closed", mouth="o", cheek=1.0, lx=-0.4)
    elif t < HOPOFF[0]:                                      # sits on Ranta's head (candle!)
        k.update(x=RX1, y=head_y(t), shiver=0.0, mode="head")
        f.update(eyes="open", mouth="o", cheek=1.0, lx=0.0, ly=0.4)
        if t >= DEAD + 0.25: f.update(eyes="happy", mouth="grin")
        if GIGGLE[0] <= t < GIGGLE[1]: k["rot"] = math.sin(t * 40) * 4; f.update(eyes="happy", mouth="grin")
    elif t < HOPOFF[1]:                                      # hops off to the ground on the right
        kk = seg(t, HOPOFF[0], HOPOFF[1])
        k.update(x=lerp(RX1, DX_GROUND, ease(kk)), y=lerp(head_y(t), GROUND - ORY - 6, kk) - math.sin(kk * math.pi) * 180,
                 shiver=0.0, mode="fly", rot=-14 * math.sin(kk * math.pi))
        f.update(eyes="happy", mouth="grin", cheek=1.0)
    else:
        k.update(x=DX_GROUND, y=GROUND - ORY - 6, shiver=0.0, mode="ground")
        f.update(eyes="happy", mouth="grin", cheek=1.0, lx=-0.3)
        if SPRINK - 0.3 <= t < SPRINK + 0.5:                  # wiggle ... sprinkles fly
            k["rot"] = math.sin(t * 35) * 6; f.update(eyes="closed", mouth="grin")
        if SPRINK + 0.5 <= t < DROP0: f.update(ly=-0.8, lx=-0.2)
        for h0 in JOY:
            if h0 <= t < h0 + 0.7: k["y"] = GROUND - ORY - 6 - math.sin(seg(t, h0, h0 + 0.7) * math.pi) * 60
        if t >= LOOKA - 0.2: f.update(eyes="open", mouth="o", lx=-1.0, ly=0.2)
        if t >= LOOKB - 0.1: f.update(lx=1.0)
    return k

def draw_face(d, cx, cy, f, warm, t, blinks, sc=1.0):
    lx, ly = f["lx"] * 7 * sc, f["ly"] * 6 * sc
    bl = blink_at(t, blinks)
    for sd in (-1, 1):
        ex = cx + sd * 32 * sc + lx; ey = cy
        e = f["eyes"]
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 12 * sc, ey + ly - 15 * sc, ex + 12 * sc, ey + ly + 15 * sc), fill=(40, 22, 30, 255))
            d.ellipse((ex - 6 * sc, ey + ly - 9 * sc, ex + 1 * sc, ey + ly - 3 * sc), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 12 * sc, ey - 6 * sc, ex + 12 * sc, ey + 14 * sc), 200, 340, fill=INK, width=max(3, int(6 * sc)))
        else:
            d.arc((ex - 12 * sc, ey - 10 * sc, ex + 12 * sc, ey + 6 * sc), 20, 160, fill=INK, width=max(3, int(6 * sc)))
        cr = (12 + 4 * f["cheek"]) * sc
        d.ellipse((cx + sd * 54 * sc - cr, ey + 18 * sc - cr * 0.6, cx + sd * 54 * sc + cr, ey + 18 * sc + cr * 0.6),
                  fill=mix((170, 150, 205), (255, 150, 150), warm) + (220,))
    mx, my = cx + lx * 0.6, cy + 22 * sc
    m = f["mouth"]; w3 = max(2, int(3 * sc)); w5 = max(3, int(5 * sc))
    if m == "grin": d.chord((mx - 14 * sc, my - 6 * sc, mx + 14 * sc, my + 14 * sc), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "o": d.ellipse((mx - 8 * sc, my - 3 * sc, mx + 8 * sc, my + 14 * sc), fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "line": d.line((mx - 10 * sc, my + 4 * sc, mx + 10 * sc, my + 4 * sc), fill=INK, width=w5)
    else: d.arc((mx - 12 * sc, my, mx + 12 * sc, my + 16 * sc), 205, 335, fill=INK, width=w5)

def donut_layer(t, k):
    """returns (layer, ox, oy, hole_cy_in_layer): (ox, oy) = layer point that sits on (k.x, k.y)"""
    warm = k["warm"]; f = k["f"]
    S = 420; O = S // 2; C = O - 20                         # top-surface center inside the layer
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    dough = mix(DOUGH_C, DOUGH_W, warm); dd = mix(DOUGH_DC, DOUGH_DW, warm); icing = mix(ICE_C, ICE_W, warm)
    # side (thickness) + top
    d.ellipse((O - ORX, C - ORY + THICK, O + ORX, C + ORY + THICK), fill=dd + (255,), outline=INK, width=8)
    d.rectangle((O - ORX + 4, C, O + ORX - 4, C + THICK), fill=dd + (255,))
    d.line((O - ORX, C, O - ORX, C + THICK), fill=INK, width=8); d.line((O + ORX, C, O + ORX, C + THICK), fill=INK, width=8)
    d.ellipse((O - ORX, C - ORY, O + ORX, C + ORY), fill=dough + (255,), outline=INK, width=8)
    # icing (wavy edge drawn as a slightly smaller ellipse + drips)
    d.ellipse((O - ORX + 14, C - ORY + 8, O + ORX - 14, C + ORY - 10), fill=icing + (255,))
    for j in range(7):
        a = math.pi * (0.12 + 0.76 * j / 6)
        x = O + math.cos(a) * (ORX - 18); y = C + math.sin(a) * (ORY - 14)
        d.ellipse((x - 13, y - 6, x + 13, y + 14 + 6 * (j % 2)), fill=icing + (255,))
    # sprinkles (appear with warmth, leave when they fly)
    sa = warm if t < SPRINK else max(0.0, 1 - seg(t, SPRINK, SPRINK + 0.3))
    if sa > 0.02:
        for (u, v, rot, col) in SPR:
            a = u * 2 * math.pi; rr = 0.55 + 0.33 * (v * 0.5 + 0.5)
            x = O + math.cos(a) * ORX * rr; y = C + math.sin(a) * ORY * rr
            if (x - O) ** 2 / HRX ** 2 + (y - C + 6) ** 2 / HRY ** 2 < 1.8: continue
            dx, dy = math.cos(rot) * 9, math.sin(rot) * 4
            d.line((x - dx, y - dy, x + dx, y + dy), fill=col + (int(255 * sa),), width=6)
    # frost
    if warm < 0.95:
        fa = int(220 * (1 - warm))
        d.arc((O - ORX + 20, C - ORY + 10, O + ORX - 20, C + ORY - 6), 190, 260, fill=(240, 250, 255, fa), width=6)
        for j in range(5):
            x = O - 70 + j * 35; y = C + ORY + THICK - 4
            d.polygon([(x - 6, y), (x + 6, y), (x, y + 22 + 8 * (j % 2))], fill=(215, 238, 255, fa))
    d.ellipse((O + 40, C - ORY + 16, O + 70, C - ORY + 30), fill=(255, 255, 255, int(110 + 80 * warm)))
    # face on the front
    draw_face(d, O, C + 32, f, warm, t, [3.0, 7.9, 12.9, 16.8], sc=0.72)
    # cut the hole (shows whatever is behind: the pole, or Ranta's flame)
    hole = Image.new("L", (S, S), 0); hd = ImageDraw.Draw(hole)
    hd.ellipse((O - HRX, C - 6 - HRY, O + HRX, C - 6 + HRY), fill=255)
    a = np.array(lay); m = np.array(hole) > 0; a[m, 3] = 0; lay = Image.fromarray(a)
    d = ImageDraw.Draw(lay, "RGBA")
    d.arc((O - HRX, C - 6 - HRY, O + HRX, C - 6 + HRY), 180, 360, fill=INK, width=7)   # inner wall line (back)
    d.arc((O - HRX, C - 6 - HRY + 8, O + HRX, C - 6 + HRY + 8), 0, 180, fill=dd + (255,), width=8)
    hole_cy = C - 6
    # squash / rotate
    ox, oy = O, C
    if abs(k["sq"] - 1) > 0.005:
        nh = int(S * k["sq"]); nw = int(S * (2 - k["sq"]) ** 0.5)
        lay = lay.resize((nw, nh), Image.BICUBIC); ox, oy = O * nw / S, C * nh / S; hole_cy = hole_cy * nh / S
    if abs(k["rot"]) > 0.01:
        big = Image.new("RGBA", (lay.width * 2, lay.height * 2), (0, 0, 0, 0))
        big.paste(lay, (int(lay.width - ox), int(lay.height - oy)))
        hole_cy = hole_cy - oy + lay.height
        big = big.rotate(k["rot"], resample=Image.BICUBIC, center=(lay.width, lay.height))
        ox, oy = lay.width, lay.height; lay = big
    return lay, ox, oy, hole_cy

def place_donut(frame, t, k, front_only=False):
    lay, ox, oy, hcy = donut_layer(t, k)
    sv = 2.0 * k["shiver"] * math.sin(t * 60)
    if front_only:
        cut = int(hcy + 2)
        lay = lay.crop((0, cut, lay.width, lay.height)); paste(frame, lay, k["x"] - ox + sv, k["y"] - oy + cut)
        return
    if k["warm"] > 0.05:
        add_glow(frame, k["x"], k["y"], 230, (255, 160, 150), 0.32 * k["warm"] * fade_amt(t, 0.5))
    paste(frame, lay, k["x"] - ox + sv, k["y"] - oy)

# ---------------------------------------------------------------- pole + ice collar
def draw_pole(frame, t, y_from=None, y_to=None):
    d = ImageDraw.Draw(frame, "RGBA")
    y0 = POLE_TOP if y_from is None else y_from; y1 = GROUND if y_to is None else y_to
    d.rounded_rectangle((BX - 16, y0, BX + 16, y1), radius=10, fill=(96, 104, 132, 255), outline=INK, width=7)
    d.line((BX - 5, y0 + 14, BX - 5, y1 - 10), fill=(170, 180, 210, 160), width=5)
    if y_from is None:
        d.ellipse((BX - 30, POLE_TOP - 22, BX + 30, POLE_TOP + 10), fill=(110, 118, 146, 255), outline=INK, width=7)
        d.ellipse((BX - 26, POLE_TOP - 30, BX + 26, POLE_TOP - 8), fill=(240, 248, 255, 255))   # snow cap

def draw_collar(frame, t, k):
    if t >= MELT[1]: return
    m = ease(seg(t, MELT[0], MELT[1])); a = 1 - m
    d = ImageDraw.Draw(frame, "RGBA")
    y = DY_STUCK + ORY + THICK + 14
    for j in range(5):                                       # ice under the donut, gripping the pole
        x = BX - 44 + j * 22; h = (40 + 14 * (j % 2)) * (1 - 0.6 * m)
        d.polygon([(x - 14, y - 10), (x + 14, y - 10), (x + 2, y + h)], fill=(200, 232, 255, int(220 * a)), outline=(110, 165, 230, int(240 * a)))
    d.ellipse((BX - 40, y - 26, BX + 40, y + 6), fill=(190, 225, 255, int(200 * a)), outline=(110, 165, 230, int(240 * a)), width=5)
    if MELT[0] <= t < MELT[1]:
        for j in range(4):
            x = BX - 30 + j * 20; yy = y + ((t * 300 + j * 40) % 160)
            d.ellipse((x - 6, yy - 8, x + 6, yy + 8), fill=(180, 220, 255, int(200 * a)))

# ---------------------------------------------------------------- sprinkles -> stars
def spr_pos(t, i):
    u, v, rot, col = SPR[i]
    sx = DX_GROUND + math.cos(u * 6.283) * 70; sy = GROUND - ORY - 30
    tx, ty = SKY[i]
    kk = ease_out(seg(t, SPRINK + i * 0.03, SPRINK + i * 0.03 + 1.1))
    return lerp(sx, tx, kk) + math.sin(kk * math.pi) * 60 * v, lerp(sy, ty, kk), kk

def draw_sprinkles(frame, t):
    if t < SPRINK: return
    fa = fade_amt(t)
    d = ImageDraw.Draw(frame, "RGBA")
    for i, (u, v, rot, col) in enumerate(SPR):
        x, y, kk = spr_pos(t, i)
        st = ease(seg(t, TWINK + (i % 5) * 0.08, TWINK + (i % 5) * 0.08 + 0.4))
        if i == 3 and t >= DROP0: continue
        if st < 0.05:
            r = rot + t * 8; dx, dy = math.cos(r) * 12, math.sin(r) * 12
            d.line((x - dx, y - dy, x + dx, y + dy), fill=col + (int(255 * fa),), width=8)
        else:
            tw = 0.75 + 0.25 * math.sin(t * 6 + i * 1.7)
            add_glow(frame, x, y, 70, col, 0.45 * st * fa * tw); d = ImageDraw.Draw(frame, "RGBA")
            d.polygon(star_poly(x, y, (10 + 10 * st) * tw, t * 0.6 + i), fill=mix(col, (255, 255, 255), 0.35) + (int(255 * fa),))

# ---------------------------------------------------------------- teaser shadows (A duck, B cupcake)
def draw_teaser(frame, t):
    a = ease(seg(t, TEASE, TEASE + 0.5))
    if a <= 0.01: return
    d = ImageDraw.Draw(frame, "RGBA")
    col = (14, 14, 34, int(255 * a)); edge = (120, 140, 210, int(200 * a))
    x, y = A_POS; sv = 3 * math.sin(t * 55)                  # A: duck
    d.ellipse((x - 60 + sv, y - 30, x + 56 + sv, y + 50), fill=col, outline=edge, width=4)
    d.ellipse((x - 12 + sv, y - 92, x + 48 + sv, y - 32), fill=col, outline=edge, width=4)
    d.polygon([(x + 46 + sv, y - 64), (x + 76 + sv, y - 58), (x + 46 + sv, y - 50)], fill=col, outline=edge)
    x2, y2 = B_POS; sv2 = 3 * math.sin(t * 50 + 1)          # B: cupcake
    d.polygon([(x2 - 50 + sv2, y2 - 10), (x2 + 50 + sv2, y2 - 10), (x2 + 36 + sv2, y2 + 50), (x2 - 36 + sv2, y2 + 50)], fill=col, outline=edge)
    d.chord((x2 - 60 + sv2, y2 - 80, x2 + 60 + sv2, y2 + 10), 180, 360, fill=col, outline=edge, width=4)
    d.ellipse((x2 - 12 + sv2, y2 - 98, x2 + 12 + sv2, y2 - 74), fill=col, outline=edge, width=3)
    for (cx, cy, s, bt) in ((x + 22 + sv, y - 66, 0.8, 16.0), (x2 + sv2, y2 + 18, 0.9, 16.9)):
        bl = 1.0 if t < TEASE + 0.35 or (TEASE + 0.9 <= t < TEASE + 1.05) else blink_at(t, [bt])
        if bl < 0.5:
            for sd in (-1, 1):
                ex = cx + sd * 13 * s
                d.ellipse((ex - 6 * s, cy - 8 * s, ex + 6 * s, cy + 8 * s), fill=(250, 250, 255, int(255 * a)))
    if t >= QPOP:
        kk = ease_out(seg(t, QPOP, QPOP + 0.3)); fnt = font(FONT_BLACK, int(110 * kk) + 4)
        d.text((A_POS[0] - 34, A_POS[1] - 250), "A", font=fnt, fill=(255, 214, 140, int(255 * kk)))
        if t >= QPOP + 0.35:
            k2 = ease_out(seg(t, QPOP + 0.35, QPOP + 0.65)); f2 = font(FONT_BLACK, int(110 * k2) + 4)
            d.text((B_POS[0] - 30, B_POS[1] - 270), "B", font=f2, fill=(255, 214, 140, int(255 * k2)))

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:
        st.update(mouth="o"); look_at(st, BX, DY_STUCK)
    elif t < DODGE[1]:                                     # CLINK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=-0.2)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, BX, DY_STUCK)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, BX, DY_STUCK)
    elif t < SAD0:
        st.update(x=RX1, mouth="line"); look_at(st, BX, DY_STUCK)
        if TUG2[0] <= t < TUG2[1]: st["mouth"] = "o"
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.4))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, BX, DY_STUCK)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX1
        base_fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3)) if t >= SHARE else 1.0
        gb = lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8)))
        if t < SHARE - 0.3:
            st.update(mouth="smile"); look_at(st, BX, DY_STUCK)
        elif t < POPUP[0]:                                 # THE SHARE ... warm ... melt
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))),
                      mouth="smile", flame=max(0.32, base_fl), glassb=gb)
            look_at(st, BX, DY_STUCK)
            if t >= LIT0: st["mouth"] = "grin"
        elif t < LAND:                                     # watches it fly ... at him
            st.update(flame=0.32, glassb=0.72, mouth="o")
            k = donut_state(t); look_at(st, k["x"], k["y"])
        elif t < HOPOFF[0]:                                # DONK - donut hat, flame through the hole
            st.update(flame=0.32, glassb=0.72, mouth="o", lookx=0.0, looky=-0.9)
            if t < LAND + 0.35: st["squash"] = 1 - 0.14 * math.sin(seg(t, LAND, LAND + 0.35) * math.pi)
            if t >= LAND + 0.4: st.update(mouth="line", lookx=0.0, looky=0.1)    # deadpan at us
            if DEAD <= t < DEAD + 0.15: st["blink"] = 1.0
            if GIGGLE[0] <= t: st.update(mouth="line", looky=-0.6)
        elif t < DROP0:
            st.update(flame=0.32, glassb=0.72, mouth="smile")
            k = donut_state(t); look_at(st, k["x"], k["y"])
            if HOPOFF[0] <= t < HOPOFF[0] + 0.3: st["squash"] = 1 + 0.06 * math.sin(seg(t, HOPOFF[0], HOPOFF[0] + 0.3) * math.pi)
            if t >= SPRINK + 0.2: look_at(st, 1400, GROUND - 800); st["mouth"] = "o"
            if t >= TWINK + 0.2: st["mouth"] = "grin"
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
            k = ease(seg(t, FRONT, FRONT + 0.4))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1, y=GROUND)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.7, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if t >= LOOKA:
                st.update(mouth="o"); look_at(st, A_POS[0], A_POS[1] - 60)
                kk = hop(st, t, QPOP, 0.4, 45, 0.1)
                if kk is not None: st["flame"] = 1.35 + 0.3 * math.sin(kk * math.pi)
                if t >= LOOKB: look_at(st, B_POS[0], B_POS[1] - 60)
                if t >= LOOKB + 0.7: st.update(mouth="smile", lookx=0.0, looky=0.1)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX1, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    x0, y0, _ = spr_pos(DROP0, 3)
    return lerp(x0, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(y0, ey, k)

def draw_scene(frame, t, rs):
    k = donut_state(t)
    draw_sprinkles(frame, t)
    draw_pole(frame, t)
    if k["mode"] == "pole":
        place_donut(frame, t, k)
        hy = k["y"] - 6
        draw_pole(frame, t, POLE_TOP - 4, hy)              # pole in front of the back rim
        draw_pole_cap(frame)
        draw_collar(frame, t, k)
    else:
        place_donut(frame, t, k)
    draw_teaser(frame, t)

def draw_pole_cap(frame):
    d = ImageDraw.Draw(frame, "RGBA")
    d.ellipse((BX - 30, POLE_TOP - 22, BX + 30, POLE_TOP + 10), fill=(110, 118, 146, 255), outline=INK, width=7)
    d.ellipse((BX - 26, POLE_TOP - 30, BX + 26, POLE_TOP - 8), fill=(240, 248, 255, 255))

def burst(d, x, y, kk, big=1.0, col=(240, 246, 255)):
    for j in range(9):
        a = j / 9 * 6.283; dist = (30 + 110 * ease_out(kk)) * big
        px = x + math.cos(a) * dist; py = y + math.sin(a) * dist * 0.8 + 90 * kk * kk; r = (11 - 5 * kk) * big ** 0.5
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(240 * (1 - kk)),))

def bump_mark(d, x, y, kk, big=1.0):
    for j in range(8):
        a = j / 8 * 6.283; r0, r1 = (60 + 20 * kk) * big, (80 + 50 * kk) * big
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1),
               fill=(225, 230, 248, int(230 * (1 - kk))), width=6)

def draw_front(frame, t, rs):
    k = donut_state(t)
    if k["mode"] == "head": place_donut(frame, t, k, front_only=True)
    d = ImageDraw.Draw(frame, "RGBA")
    if TUG <= t < TUG + 0.4: bump_mark(d, BX, DY_STUCK + 20, seg(t, TUG, TUG + 0.4), 1.0)
    if POPUP[0] <= t < POPUP[0] + 0.45: burst(d, BX, POLE_TOP, seg(t, POPUP[0], POPUP[0] + 0.45), 1.1, (255, 220, 200))
    if LAND <= t < LAND + 0.45: bump_mark(d, RX1, head_y(LAND) + 10, seg(t, LAND, LAND + 0.45), 1.5)
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the donut
        fx, fy = flame_tip(rs); ex, ey = BX - 70, DY_STUCK - 30
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        kk = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < kk < 1:
            x = lerp(fx, ex, kk); y = lerp(fy, ey, kk) - math.sin(kk * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 140), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, 22, t * 2), fill=(255, 236, 170, 255), outline=(255, 248, 225, 255))
    if FWOOM <= t < FWOOM + 1.6:
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=SPR_COLS[j % 6] + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- cameras
SHAKES = [TUG, POPUP[0], LAND]

def _cam(t, ks):
    cx, cy, z = keyframes(t, ks)
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera(t):
    return _cam(t, [(0.0, 1390, 820, 1.35), (4.9, 1390, 820, 1.35), (5.6, 1330, 780, 1.25), (7.3, 1310, 780, 1.3),
                    (8.4, 1400, 620, 0.9), (10.3, 1400, 620, 0.9), (11.3, 1380, 860, 1.15), (13.8, 1380, 860, 1.15),
                    (14.6, 1410, 880, 1.05), (18.0, 1410, 880, 1.05)])

def camera_v(t):
    return _cam(t, [(0.0, 1360, 800, 1.25), (4.9, 1360, 800, 1.25), (5.6, 1290, 760, 1.2), (7.3, 1280, 760, 1.25),
                    (8.4, 1390, 620, 0.85), (10.3, 1390, 620, 0.85), (11.3, 1380, 860, 1.05), (13.8, 1380, 860, 1.05),
                    (14.6, 1360, 840, 0.88), (18.0, 1360, 840, 0.88)])

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.5, [57, 60, 64], 45), (2.5, 3.05, [50, 53, 57], 38), (3.05, 3.65, [53, 56, 60], 41),
        (3.65, 5.0, [55, 59, 62, 65], 43), (5.0, 8.25, [53, 57, 60, 64], 44), (8.25, 14.2, [60, 64, 67, 71], 48),
        (14.2, 18.0, [57, 60, 64, 69], 40)])
    def clink(t0, g=0.08, p=0.3):
        snd.add(snd.musicbox(100, 0.4, 8), t0, g, p); snd.add(snd.tok(2200, 0.03), t0, g * 0.8, p); snd.add(snd.tok(1800, 0.03), t0 + 0.08, g * 0.5, p)
    for i in range(3): snd.add(snd.tok(1500 + 200 * (i % 2), 0.03), 0.0 + i * 0.06, 0.05, 0.3)
    clink(TUG, 0.10); snd.add(snd.boing(500, 300, 0.25), 0.32, 0.06, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 0.9, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    clink(TUG2[0], 0.06)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.musicbox(PENTA[3 + i], 1.0, 3), LIT0 + i * 0.12, 0.05, 0.2)
    snd.add(snd.noise(0.7, 2000, 800, lambda x: np.clip(1 - x / 0.7, 0, 1) * 0.5), MELT[0], 0.04, 0.3)
    # joke: SPROING ... whoosh ... DONK ... deadpan ... giggle
    snd.add(snd.boing(250, 1400, 0.4), POPUP[0], 0.10, 0.3)
    snd.add(snd.noise(0.7, 600, 2400, lambda x: np.clip(x / 0.3, 0, 1) * np.exp(-x * 2)), POPUP[0] + 0.1, 0.04, 0.0)
    snd.add(snd.boing(300, 160, 0.3), LAND, 0.11, -0.1); snd.add(snd.tok(700, 0.06), LAND, 0.08, -0.1)
    snd.add(snd.tok(1200, 0.04), DEAD, 0.05, -0.2)
    for i, m in enumerate([84, 88, 84, 88, 91]): snd.add(snd.musicbox(m, 0.3, 8), GIGGLE[0] + i * 0.1, 0.05, 0.1)
    snd.add(snd.boing(400, 900, 0.3), HOPOFF[0], 0.06, 0.3); snd.add(snd.tok(1000, 0.05), HOPOFF[1], 0.05, 0.3)
    # sprinkles fly up ... turn into stars
    snd.play(THEME_B, SPRINK, 0.25, 0.07, pan=0.0)
    for i in range(10): snd.add(snd.musicbox(PENTA[min(len(PENTA) - 1, 2 + i)], 0.6, 5), SPRINK + i * 0.06, 0.04, -0.5 + i * 0.1)
    for i in range(6): snd.add(snd.musicbox([84, 88, 91, 96, 91, 100][i], 1.6, 2), TWINK + i * 0.09, 0.06, -0.4 + i * 0.16)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.35, 0.05, 0.4)
    for i in range(5): snd.add(snd.tok(1700 + 120 * (i % 2), 0.03), TEASE + 0.3 + i * 0.07, 0.03, -0.6)
    for i in range(5): snd.add(snd.tok(1500 + 120 * (i % 2), 0.03), TEASE + 0.7 + i * 0.07, 0.03, 0.6)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, -0.4); snd.add(snd.musicbox(91, 1.4, 3), QPOP + 0.35, 0.06, 0.4)
    snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.05, 0.0)
    snd.ambience()
    snd.title_music()
