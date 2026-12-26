"""Episode 59 "The Kettle Who Could Not Whistle"  (pays off ep58's kettle teaser)
Beat: frame 0 -> a little frosty kettle with its bottom FROZEN INTO AN ICE PUDDLE right next to Ranta, face visible,
      tugging up (it stretches tall and snaps back) - CREAK - Ranta hops back.
      -> Ranta comes close and stares. The kettle tries again, weakly, and droops. Ranta sad -> idea
      -> THE SHARE: flame to its lid knob, a spark jumps (ting-ting) -> it turns warm red-orange from the lid down;
         the ice puddle melts and it hops free
      -> JOKE: its lid rattles ... it WHISTLES for the first time - the steam jet hits Ranta and he slides back on the
         ice like a little sled, still standing. Deadpan blink at us. The kettle goes "oops" and points its spout up.
      -> PEAK (new): three steam rings go up, each higher and bigger, each lights up; the top ring pops into warm
         falling lights; one floats into Ranta's flame -> 1.35 -> face front, grin, both hop
      -> BIG CHANGE (teaser): TWO shadows, "A" and "B" (a donut and a duck) - viewers choose who Ranta helps next
         ("Who is next? Comment A or B"), linked to the game vote.
Changes vs ep56-58: first image (stuck to the ground in an ice puddle, tugging; not chimney / snow lump / ice block),
title form ("The X Who Could Not Y"), peak (three rising rings of steam light; not star on top / snowflake / mirror ball).
Refs: USE NEXT 1 (tiny joke: whistle jet slides Ranta back), 2 (frame 0 readable: stuck, face visible),
4 (series thread: payoff + A/B choice teaser).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 59
EP_TITLE = "The Kettle Who Could Not Whistle"
SYNOPSIS = "A little kettle is stuck in the ice and too cold to whistle. Ranta shares a spark, and it whistles so hard that Ranta slides away! Then its warm steam rings light up the night."
STORY = 18.0
DUR = STORY + TITLE_LEN
CAPTION = None
END_NOTE = "Who is next? Comment A or B"
MOMENT = (5.9, 8.4, "Wheee!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 9.6
EGG_POS = (1930, GROUND - 2)

def stars(): return base_stars(seed=559)

BX = 1500                       # kettle x
R = 100                         # kettle body radius
RX0, RXB, RX1 = 1160, 1090, 1220
RXS = 990                      # where the steam jet slides Ranta to
A_POS = (1072, GROUND - 52)     # teaser shadow A (donut)
B_POS = (1672, GROUND - 52)     # teaser shadow B (duck)

TUG = 0.15
DODGE = (0.3, 0.8)
WALK1 = (1.0, 1.4)
TUG2 = (1.85, 2.35)
SAD0, IDEA0 = 2.5, 3.05
SHARE = 3.65
LIT0 = 3.9
MELT = (4.2, 4.9)
FREE = (4.95, 5.4)
RATTLE = 5.5
WHEE = (5.95, 6.9)
SLIDE = (6.0, 6.55)
DEAD = 7.0
TILT = (7.25, 7.6)
WALKB = (7.6, 8.3)
RINGS = (7.75, 8.55, 9.35)
POP = 10.1
DROP0, FWOOM = 10.35, 11.0
FRONT = 11.5
JOY = (11.9, 12.6)
HFADE = (13.4, 14.2)
TEASE = 14.2
LOOKA, LOOKB = 14.6, 15.3
QPOP = 14.9

COLD, WARM = (120, 136, 170), (226, 92, 60)
COLD_D, WARM_D = (90, 104, 140), (168, 52, 40)
GOLD, GRAY = (255, 200, 80), (150, 156, 176)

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

def ranta_x(t):
    if t < SLIDE[0]: return RX1
    if t < WALKB[0]: return lerp(RX1, RXS, ease_out(seg(t, SLIDE[0], SLIDE[1])))
    return lerp(RXS, RX1, ease(seg(t, WALKB[0], WALKB[1])))

# ---------------------------------------------------------------- kettle state
def kettle_state(t):
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, cheek=0.0)
    k = dict(x=BX, y=GROUND, rot=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), lid=0.0, f=f)
    if t < FREE[0]:
        tug = 0.0
        if t < 0.65:                                       # big tug at frame 0
            tug = math.sin(seg(t, 0.0, 0.65) * math.pi) * (1 if t < 0.3 else 1 - seg(t, 0.3, 0.65))
            if t >= 0.3: tug = math.sin(seg(t, 0.3, 0.65) * math.pi * 3) * 0.35 * (1 - seg(t, 0.3, 0.65))
            else: tug = math.sin(seg(t, 0.0, 0.3) * math.pi / 2)
        if TUG2[0] <= t < TUG2[1]: tug = 0.55 * math.sin(seg(t, TUG2[0], TUG2[1]) * math.pi)
        k["sq"] = 1 + 0.22 * tug
        k["rot"] = math.sin(t * 15) * 3 if t < SHARE else 0
        f.update(eyes="closed" if tug > 0.3 else "open", mouth="line" if tug > 0.3 else "o", lx=-0.8, ly=-0.2)
        if 0.8 <= t < TUG2[0]: f.update(mouth="o", lx=-0.9)
        if t >= TUG2[1]: f.update(mouth="sad", lx=-0.9, ly=0.3)
        if t >= SHARE: f.update(mouth="o", eyes="open", lx=-0.7, ly=-0.2)
        if t >= LIT0 + 0.5: f.update(eyes="happy", mouth="grin", cheek=1.0)
    elif t < FREE[1]:                                      # hops free
        kk = seg(t, FREE[0], FREE[1])
        k["y"] = GROUND - math.sin(kk * math.pi) * 110
        k["sq"] = 1 + 0.12 * math.sin(kk * math.pi * 2)
        f.update(eyes="happy", mouth="grin", cheek=1.0, lx=0, ly=-0.3)
    else:
        k["shiver"] = 0.0
        f.update(eyes="happy", mouth="grin", cheek=1.0, lx=-0.5)
        if RATTLE <= t < WHEE[0]:                          # lid rattles, cheeks puff
            k["lid"] = abs(math.sin(t * 40)) * 10; f.update(eyes="closed", mouth="line", cheek=1.0)
            k["sq"] = 1 + 0.05 * math.sin(t * 40)
        elif WHEE[0] <= t < WHEE[1]:                       # WHEEE - first whistle
            k["lid"] = 14 + abs(math.sin(t * 50)) * 8; f.update(eyes="closed", mouth="o", cheek=1.0)
            k["sq"] = 1.04
        elif WHEE[1] <= t < TILT[0]:                       # oops
            f.update(eyes="open", mouth="o", lx=-1.0, ly=0.0, cheek=1.0)
        if t >= TILT[0]:                                   # points its spout up (tilts back)
            up = ease(seg(t, TILT[0], TILT[1])) * (1 - ease(seg(t, POP + 0.2, POP + 0.7)))
            k["rot"] = -38 * up
            f.update(eyes="happy", mouth="grin", lx=0.0, ly=-0.6 * up)
            for r0 in RINGS:
                if r0 <= t < r0 + 0.25: k["lid"] = 12; k["sq"] = 1 + 0.06 * math.sin(seg(t, r0, r0 + 0.25) * math.pi)
        for h0 in JOY:
            if h0 <= t < h0 + 0.7: k["y"] = GROUND - math.sin(seg(t, h0, h0 + 0.7) * math.pi) * 60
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
        d.ellipse((cx + sd * 50 * sc - cr, ey + 26 * sc - cr * 0.6, cx + sd * 50 * sc + cr, ey + 26 * sc + cr * 0.6),
                  fill=mix((170, 150, 205), (255, 170, 160), warm) + (220,))
    mx, my = cx + lx * 0.6, cy + 28 * sc
    m = f["mouth"]; w3 = max(2, int(3 * sc)); w5 = max(3, int(5 * sc))
    if m == "grin": d.chord((mx - 14 * sc, my - 6 * sc, mx + 14 * sc, my + 14 * sc), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "o": d.ellipse((mx - 8 * sc, my - 3 * sc, mx + 8 * sc, my + 14 * sc), fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "line": d.line((mx - 10 * sc, my + 4 * sc, mx + 10 * sc, my + 4 * sc), fill=INK, width=w5)
    else: d.arc((mx - 12 * sc, my, mx + 12 * sc, my + 16 * sc), 205, 335, fill=INK, width=w5)

SPOUT_TIP = (-R - 78, -R - 62)   # relative to the kettle's bottom-center (before rotation)

def draw_kettle(frame, t, k):
    warm = k["warm"]; f = k["f"]
    S = 480; O = S // 2; BY = O + 150                  # bottom-center inside the layer
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    body = mix(COLD, WARM, warm); dark = mix(COLD_D, WARM_D, warm); trim = mix(GRAY, GOLD, warm)
    cy = BY - R
    # handle (arc over the top)
    d.arc((O - 78, cy - R - 70, O + 78, cy - R + 70), 200, 340, fill=INK, width=20)
    d.arc((O - 78, cy - R - 70, O + 78, cy - R + 70), 200, 340, fill=trim + (255,), width=10)
    # spout (to the left, up)
    sp = [(O - R + 20, cy + 10), (O - R + 30, cy - 30), (O - R - 70, cy - R + 30), (O - R - 84, cy - R + 18), (O - R - 62, cy - R + 8)]
    d.polygon([(O - R + 22, cy + 30), (O - R + 22, cy - 36), (O - R - 66, cy - R + 4), (O - R - 82, cy - R + 26)], fill=body + (255,), outline=INK, width=7)
    # body
    d.chord((O - R - 8, cy - R, O + R + 8, BY + 30), 180, 360, fill=body + (255,))
    d.rounded_rectangle((O - R - 8, cy - 10, O + R + 8, BY), radius=34, fill=body + (255,))
    d.chord((O - R - 8, cy - 10, O + R + 8, BY), 30, 150, fill=dark + (130,))
    d.chord((O - R - 8, cy - R, O + R + 8, BY + 30), 180, 360, outline=INK, width=8)
    d.rounded_rectangle((O - R - 8, cy - 10, O + R + 8, BY), radius=34, outline=INK, width=8)
    d.rectangle((O - R + 2, cy - 6, O + R - 2, cy + 6), fill=body + (255,))
    # lid + knob (lifts when it rattles)
    ly = -k["lid"]
    d.chord((O - 56, cy - R - 26 + ly, O + 56, cy - R + 30 + ly), 180, 360, fill=trim + (255,), outline=INK, width=7)
    d.ellipse((O - 14, cy - R - 26 + ly, O + 14, cy - R + 0 + ly), fill=trim + (255,), outline=INK, width=6)
    # shine + frost
    d.ellipse((O + 30, cy - 70, O + 66, cy - 30), fill=(255, 255, 255, int(120 + 80 * warm)))
    if warm < 0.95:
        fa = int(220 * (1 - warm))
        d.line((O - R + 10, cy - 50, O - R + 40, cy - 80), fill=(235, 248, 255, fa), width=6)
        for j in range(4):                                  # icicles under the spout
            x = O - R - 60 + j * 14
            d.polygon([(x - 5, cy - R + 24 + j * 6), (x + 5, cy - R + 24 + j * 6), (x, cy - R + 50 + j * 9)], fill=(215, 238, 255, fa))
    draw_face(d, O + 8, cy - 8, f, warm, t, [3.0, 7.5, 12.9, 16.8])
    if abs(k["sq"] - 1) > 0.005:                            # stretch/squash from the bottom
        nh = int(S * k["sq"]); lay = lay.resize((int(S * (2 - k["sq"]) ** 0.5), nh), Image.BICUBIC)
    ox = lay.width / 2; oy = BY * lay.height / S
    if abs(k["rot"]) > 0.01:
        big = Image.new("RGBA", (lay.width * 2, lay.height * 2), (0, 0, 0, 0))
        big.paste(lay, (int(lay.width - ox), int(lay.height - oy)))
        big = big.rotate(k["rot"], resample=Image.BICUBIC, center=(lay.width, lay.height))
        lay = big; ox, oy = lay.width / 2, lay.height / 2
    sv = 2.0 * k["shiver"] * math.sin(t * 60)
    if warm > 0.05:
        add_glow(frame, k["x"], k["y"] - R, 240, (255, 150, 110), 0.35 * warm * fade_amt(t, 0.5))
    paste(frame, lay, k["x"] - ox + sv, k["y"] - oy)

def spout_xy(k):
    """spout tip in world coords (rotation about the bottom-center)"""
    dx, dy = SPOUT_TIP; a = math.radians(-k["rot"])
    return k["x"] + dx * math.cos(a) - dy * math.sin(a), k["y"] + dx * math.sin(a) + dy * math.cos(a)

# ---------------------------------------------------------------- ice puddle
def draw_puddle(frame, t):
    if t >= MELT[1]: return
    m = ease(seg(t, MELT[0], MELT[1]))
    a = 1 - m
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    rw = 200 * (1 - 0.3 * m)
    ld.ellipse((BX - rw, GROUND - 26, BX + rw, GROUND + 26), fill=(170, 215, 255, int(150 * a)), outline=(110, 165, 230, int(255 * a)), width=6)
    # ice climbing up the kettle's bottom (spikes)
    for j in range(7):
        x = BX - 120 + j * 40; h = (22 + 10 * ((j * 37) % 3)) * (1 - m)
        ld.polygon([(x - 18, GROUND + 4), (x + 18, GROUND + 4), (x + 4, GROUND - h)], fill=(200, 232, 255, int(220 * a)), outline=(110, 165, 230, int(240 * a)))
    ld.line((BX - 150, GROUND - 6, BX - 90, GROUND - 14), fill=(255, 255, 255, int(200 * a)), width=5)
    frame.alpha_composite(lay)
    if MELT[0] <= t < MELT[1]:                              # little melt drips/steam
        d = ImageDraw.Draw(frame, "RGBA")
        for j in range(5):
            x = BX - 150 + j * 75; y = GROUND - 20 - ((t * 120 + j * 37) % 90)
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(235, 245, 255, int(160 * a)))

# ---------------------------------------------------------------- steam
def draw_jet(frame, t, k):
    if not (WHEE[0] <= t < WHEE[1] + 0.3): return
    a = 1 - seg(t, WHEE[1], WHEE[1] + 0.3)
    sx, sy = spout_xy(k)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for j in range(16):
        u = ((t * 2.6 + j / 16) % 1.0)
        x = sx - u * 420; y = sy + 30 * u + math.sin(j * 2.3 + t * 9) * 26 * u
        r = 16 + 46 * u
        ld.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(245, 248, 255, int(200 * a * (1 - u * 0.6))))
    frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(frame, "RGBA")
    for j in range(4):                                     # speed lines
        y = sy + 10 + j * 30
        x0 = sx - 60 - ((t * 900 + j * 140) % 380)
        d.line((x0, y, x0 - 90, y + 8), fill=(255, 255, 255, int(220 * a)), width=5)

RING_COLS = [(255, 214, 150), (255, 180, 160), (190, 225, 255)]

def ring_pos(t, i, k):
    r0 = RINGS[i]; kk = ease_out(seg(t, r0, r0 + 1.4))
    top = [GROUND - 520, GROUND - 760, GROUND - 1000][i]
    sx, sy = BX - 60, GROUND - 2 * R - 40
    return sx + 30 * kk, lerp(sy, top, kk), lerp(30, 120 + 70 * i, kk), kk

def draw_rings(frame, t, k):
    if t < RINGS[0]: return
    fa = fade_amt(t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i, r0 in enumerate(RINGS):
        if t < r0: continue
        x, y, r, kk = ring_pos(t, i, k)
        if i == 2 and t >= POP: continue
        lit = ease(seg(t, r0 + 0.7, r0 + 1.0))
        col = mix((240, 244, 252), RING_COLS[i], lit)
        wob = 1 + 0.04 * math.sin(t * 5 + i)
        ld.ellipse((x - r * wob, y - r * 0.42, x + r * wob, y + r * 0.42), outline=col + (int(255 * fa),), width=int(16 + 6 * i))
        if lit > 0.05:
            add_glow(frame, x, y, int(r * 1.6), RING_COLS[i], 0.35 * lit * fa)
    frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    frame.alpha_composite(lay)
    if POP <= t < POP + 1.6:                               # top ring pops into falling lights
        x, y, r, _ = ring_pos(POP, 2, k); kk = seg(t, POP, POP + 1.6)
        d = ImageDraw.Draw(frame, "RGBA")
        for j in range(26):
            a = j / 26 * 6.283; dist = r * 1.6 * ease_out(kk)
            px = x + math.cos(a) * dist; py = y + math.sin(a) * dist * 0.6 + 260 * kk * kk
            d.polygon(star_poly(px, py, 12 * (1 - kk) + 4, t * 3 + j), fill=RING_COLS[j % 3] + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- teaser shadows (A donut, B duck)
def draw_teaser(frame, t):
    a = ease(seg(t, TEASE, TEASE + 0.5))
    if a <= 0.01: return
    d = ImageDraw.Draw(frame, "RGBA")
    col = (14, 14, 34, int(255 * a)); edge = (120, 140, 210, int(200 * a))
    # A: donut
    x, y = A_POS; sv = 3 * math.sin(t * 55)
    d.ellipse((x - 62 + sv, y - 50, x + 62 + sv, y + 50), fill=col, outline=edge, width=4)
    d.ellipse((x - 16 + sv, y - 12, x + 16 + sv, y + 12), fill=(30, 34, 60, int(255 * a)), outline=edge, width=3)
    # B: duck
    x2, y2 = B_POS; sv2 = 3 * math.sin(t * 50 + 1)
    d.ellipse((x2 - 60 + sv2, y2 - 30, x2 + 56 + sv2, y2 + 50), fill=col, outline=edge, width=4)
    d.ellipse((x2 - 12 + sv2, y2 - 92, x2 + 48 + sv2, y2 - 32), fill=col, outline=edge, width=4)
    d.polygon([(x2 + 46 + sv2, y2 - 64), (x2 + 76 + sv2, y2 - 58), (x2 + 46 + sv2, y2 - 50)], fill=col, outline=edge)
    for (cx, cy, s, bt) in ((x + sv - 0, y - 30, 1, 16.0), (x2 + 22 + sv2, y2 - 66, 0.8, 16.9)):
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
        st.update(mouth="o"); look_at(st, BX, GROUND - 120)
    elif t < DODGE[1]:                                     # CREAK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.2)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, BX, GROUND - 100)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, BX, GROUND - 100)
    elif t < SAD0:                                         # stares (the kettle tries again)
        st.update(x=RX1, mouth="line"); look_at(st, BX, GROUND - 120)
        if TUG2[0] <= t < TUG2[1]: st["mouth"] = "o"
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.4))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, BX, GROUND - 100)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = ranta_x(t)
        base_fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3)) if t >= SHARE else 1.0
        gb = lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8)))
        if t < SHARE - 0.3:
            st.update(mouth="smile"); look_at(st, BX, GROUND - 250)
        elif t < SLIDE[0]:                                 # THE SHARE ... warm ... free ... rattle
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))),
                      mouth="smile", flame=max(0.32, base_fl), glassb=gb)
            look_at(st, BX, GROUND - 160)
            if t >= LIT0: st["mouth"] = "grin"
            if t >= RATTLE: st["mouth"] = "o"
        elif t < DEAD + 0.2:                               # WHEEE - slides back like a sled, still standing
            k = seg(t, SLIDE[0], SLIDE[1])
            st.update(mouth="o", flame=0.32, glassb=0.72, lean=-0.22 * (1 - ease(seg(t, SLIDE[1], SLIDE[1] + 0.3))), lookx=0.9, looky=0.0,
                      squash=1 - 0.06 * math.sin(k * math.pi))
            if t < SLIDE[0] + 0.12: st["blink"] = 1.0
            if t >= SLIDE[1] + 0.25: st.update(mouth="line", lookx=0.0, looky=0.1)
            if DEAD <= t < DEAD + 0.15: st["blink"] = 1.0
        elif t < DROP0:                                    # walks back, watches the rings
            st.update(flame=0.32, glassb=0.72, mouth="smile")
            if WALKB[0] <= t < WALKB[1]:
                walk_seg(st, t, WALKB[0], WALKB[1], RXS, RX1, rate=8, bob=8); st.update(flame=0.32, glassb=0.72, mouth="line")
            look_at(st, BX - 40, GROUND - 700)
            if t >= RINGS[0] + 0.7: st["mouth"] = "grin"
            if POP <= t < POP + 0.3: st["mouth"] = "o"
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
            if t >= LOOKA:                                 # A ... then B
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
    x0, y0, _, _ = ring_pos(POP, 2, None)
    return lerp(x0, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(y0, ey, k)

def draw_scene(frame, t, rs):
    k = kettle_state(t)
    draw_teaser(frame, t)
    draw_rings(frame, t, k)
    draw_kettle(frame, t, k)
    draw_puddle(frame, t)
    draw_jet(frame, t, k)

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
    d = ImageDraw.Draw(frame, "RGBA")
    if TUG <= t < TUG + 0.4:
        bump_mark(d, BX, GROUND - 10, seg(t, TUG, TUG + 0.4), 0.9)
    if FREE[0] <= t < FREE[0] + 0.45:
        burst(d, BX, GROUND - 10, seg(t, FREE[0], FREE[0] + 0.45), 1.1, (200, 232, 255))
    if SLIDE[0] <= t < SLIDE[1] + 0.1:                     # skid sparks under his feet
        kk = seg(t, SLIDE[0], SLIDE[1] + 0.1); x = ranta_x(t)
        for j in range(5):
            px = x + 40 + j * 22 + kk * 30; py = GROUND - 4 - (j % 2) * 10
            d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(230, 240, 255, int(220 * (1 - kk))))
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the lid knob
        fx, fy = flame_tip(rs); ex, ey = BX, GROUND - 2 * R - 22
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        kk = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < kk < 1:
            x = lerp(fx, ex, kk); y = lerp(fy, ey, kk) - math.sin(kk * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:                          # one light floats down into his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 140), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.ellipse((x - 20, y - 16, x + 20, y + 16), fill=(255, 236, 170, 255), outline=(255, 248, 225, 255))
    if FWOOM <= t < FWOOM + 1.6:
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=(255, 220, 130, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
SHAKES = [TUG, FREE[0], WHEE[0], POP]

def _cam(t, ks):
    cx, cy, z = keyframes(t, ks)
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera(t):
    return _cam(t, [(0.0, 1390, 860, 1.4), (5.8, 1390, 860, 1.4), (6.6, 1300, 860, 1.25), (7.4, 1320, 840, 1.2),
                    (8.4, 1400, 640, 0.9), (10.2, 1400, 640, 0.9), (11.3, 1380, 860, 1.15), (13.8, 1380, 860, 1.15),
                    (14.6, 1410, 880, 1.05), (18.0, 1410, 880, 1.05)])

def camera_v(t):
    return _cam(t, [(0.0, 1370, 860, 1.3), (5.8, 1370, 860, 1.3), (6.6, 1290, 860, 1.12), (7.4, 1320, 830, 1.08),
                    (8.4, 1390, 620, 0.85), (10.2, 1390, 620, 0.85), (11.3, 1380, 860, 1.05), (13.8, 1380, 860, 1.05),
                    (14.6, 1375, 860, 0.95), (18.0, 1375, 860, 0.95)])

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.5, [57, 60, 64], 45), (2.5, 3.05, [50, 53, 57], 38), (3.05, 3.65, [53, 56, 60], 41),
        (3.65, 5.5, [55, 59, 62, 65], 43), (5.5, 7.75, [53, 57, 60, 64], 44), (7.75, 14.2, [60, 64, 67, 71], 48),
        (14.2, 18.0, [57, 60, 64, 69], 40)])
    def creak(t0, g=0.08, p=0.3):
        snd.add(snd.noise(0.3, 500, 1400, lambda x: np.clip(x / 0.3, 0, 1) * np.exp(-x * 4)), t0, g, p); snd.add(snd.tok(900, 0.05), t0 + 0.2, g * 0.6, p)
    # hook: stuck kettle tugs - CREAK
    for i in range(3): snd.add(snd.tok(1500 + 200 * (i % 2), 0.03), 0.0 + i * 0.06, 0.05, 0.3)
    creak(TUG, 0.11); snd.add(snd.boing(500, 300, 0.25), 0.32, 0.06, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 0.9, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    creak(TUG2[0], 0.06)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... warm ... ice melts ... hops free
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.musicbox(PENTA[3 + i], 1.0, 3), LIT0 + i * 0.12, 0.05, 0.2)
    snd.add(snd.noise(0.7, 2000, 800, lambda x: np.clip(1 - x / 0.7, 0, 1) * 0.5), MELT[0], 0.04, 0.3)
    snd.add(snd.boing(300, 900, 0.3), FREE[0], 0.09, 0.3); snd.add(snd.tok(1200, 0.05), FREE[1], 0.06, 0.3)
    # joke: rattle ... WHEEE (rising whistle made of quick music-box notes + air) ... skid ... deadpan
    for i in range(8): snd.add(snd.tok(1600 + 150 * (i % 2), 0.025), RATTLE + i * 0.055, 0.05, 0.3)
    snd.add(snd.noise(0.95, 3000, 6000, lambda x: np.clip(x / 0.1, 0, 1) * np.clip((0.95 - x) / 0.2, 0, 1)), WHEE[0], 0.07, 0.2)
    for i, m in enumerate([88, 91, 93, 96, 98, 100, 100, 100]): snd.add(snd.musicbox(m, 0.4, 6), WHEE[0] + i * 0.11, 0.06, 0.3)
    snd.add(snd.noise(0.5, 1200, 400, lambda x: np.exp(-x * 5)), SLIDE[0], 0.06, -0.3)
    snd.add(snd.tok(1200, 0.04), DEAD, 0.05, -0.2)
    snd.add(snd.boing(600, 350, 0.3), TILT[0], 0.04, 0.3)
    snd.steps(WALKB[0] + 0.05, WALKB[1] - 0.05, math.pi / 7, 0.05, (700, 850), -0.2)
    # three rings rise and light up ... the top one pops
    snd.play(THEME_B, RINGS[0], 0.25, 0.07, pan=0.0)
    for i, r0 in enumerate(RINGS):
        snd.add(snd.noise(0.4, 800, 2400, lambda x: np.exp(-x * 6)), r0, 0.035, 0.2)
        for j, m in enumerate([72 + 5 * i, 79 + 5 * i, 84 + 5 * i]): snd.add(snd.musicbox(m, 1.6, 2), r0 + 0.75 + j * 0.07, 0.07, -0.3 + i * 0.3)
    snd.add(snd.boing(300, 1200, 0.3), POP, 0.06, 0.1)
    for i in range(8): snd.add(snd.musicbox(PENTA[min(len(PENTA) - 1, 10) - i], 0.9, 4), POP + i * 0.08, 0.04, -0.6 + i * 0.15)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.35, 0.05, 0.4)
    # teaser: two tiny shivers ... "A" ... "B"
    for i in range(5): snd.add(snd.tok(1700 + 120 * (i % 2), 0.03), TEASE + 0.3 + i * 0.07, 0.03, -0.6)
    for i in range(5): snd.add(snd.tok(1500 + 120 * (i % 2), 0.03), TEASE + 0.7 + i * 0.07, 0.03, 0.6)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, -0.4); snd.add(snd.musicbox(91, 1.4, 3), QPOP + 0.35, 0.06, 0.4)
    snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.05, 0.0)
    snd.ambience()
    snd.title_music()
