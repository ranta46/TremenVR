"""Episode 66 "Ranta Is in a Jar!"  (pays off ep65's loop teaser: the frozen jam jar)
Beat: frame 0 -> a big, frosty, empty jam jar is ALREADY coming down over Ranta and THUDs onto the roof at 0.10 s,
      an ice ring freezes its rim to the roof. Ranta is INSIDE (RUNBOOK R5: the cold thing is ON Ranta / Ranta in it).
      -> JOKE 1: Ranta jumps in surprise and bonks his flame on the glass ceiling - the flame goes flat, deadpan blink.
      -> He looks up at the jar's face. The jar tries to lift itself (two tugs, crack, stuck). Sad. Ranta sad -> idea
      -> THE SHARE: Ranta leans on the glass, a spark jumps up to the jar's face (ting-ting) -> warm gold light fills the
         jar from the bottom up like honey, the frost melts, the ice ring drips away.
      -> The jar lifts off, flips in the air and lands upright beside him (TONK).
      -> PEAK = R4: the warm jar glows like a big lantern - three warm pulses, each ring lights the string lights and the
         windows of the city; roof + sky turn amber. One warm spark floats back into Ranta -> 1.35. Front, joy hops.
      -> LOOP + JOKE 2: the happy jar hops over and claps down over Ranta again (THUD like frame 0) - a warm hug.
         Ranta, inside again, deadpan blink. "Who is next?"
Changes vs ep63-65: first image (Ranta trapped INSIDE the partner; not fogged glass / hat on flame / boot beside him),
title form (statement with the hero's name: "Ranta Is in a Jar!"), peak (the partner itself becomes a lantern that
pulses the city warm; not fireworks / stomps), joke (flame bonks the ceiling; not smell cloud / wet shake).
Refs: USE NEXT 1 (loop: ends on frame 0's THUD), 6 (world warms), 2 (tiny joke), 3 (frame 0 read at once); RUNBOOK R5.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 66
EP_TITLE = "Ranta Is in a Jar!"
SYNOPSIS = "A frozen jam jar falls over Ranta, and he is stuck inside. Ranta shares a spark, and the jar fills with warm light. It glows like a lantern, and the whole city lights up!"
STORY = 15.0
END_CARD = False                      # RUNBOOK R1
DUR = STORY
CAPTION = None
END_TEXT = ("Who is next?",)
MOMENT = (12.4, 15.0, "Hug!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 0.6
EGG_POS = (990, GROUND - 146)

def stars(): return base_stars(seed=566)

RX = 1200                             # Ranta (never walks)
JX = 1490                             # jar x when upright beside him
CEIL = 650                            # inner ceiling height of the upside-down jar (px above ground)

THUD = 0.10
HOPB = (0.16, 0.56); BONKF = 0.34     # flame bonks the glass ceiling
DEAD1 = 1.0
LOOKUP = 1.2
TUGS = [1.55, 2.0]
SAD0, IDEA0 = 2.5, 2.95
SHARE = 3.4
LIT0 = 3.6
FILL = (3.6, 4.4)
MELT = (3.95, 4.55)
LIFT = (4.7, 5.05)
FLIP = (5.05, 5.6)
PULSES = [6.2, 6.8, 7.4]
FWOOM0, FWOOM = 8.25, 8.8
FRONT = 9.3
JOY = (9.7, 10.4)
LEAN = (11.0, 11.8)
JUMP = (12.5, 13.05)                  # the jar hops back over Ranta
THUD2 = 13.05
DEAD2 = 13.75

C_COLD = (200, 225, 255)
GOLD = (255, 210, 110)
WARMW = (255, 205, 130)
rng = random.Random(66)
FROST = [((1 if i % 2 else -1) * rng.uniform(150, 195), rng.uniform(-600, -70), rng.uniform(10, 22)) for i in range(16)]
PUFFS = [(rng.uniform(-1, 1), rng.uniform(0.2, 1), rng.uniform(10, 22)) for _ in range(18)]
DRIPS = [(rng.uniform(-220, 220), rng.uniform(0, 1)) for _ in range(8)]

def warm_of(t): return ease(seg(t, *FILL))

# ---------------------------------------------------------------- the world warms (R4)
def _city_slots(seed=3):
    """replays build_background's random stream to find the dark windows of the near city row"""
    r = random.Random(seed); x = -20
    while x < W:
        w = r.randint(90, 200); r.randint(120, 330); x += w + r.randint(0, 20)
    x = -40; slots = []
    while x < W:
        w = r.randint(140, 260); h = r.randint(60, 240); top_y = GROUND - 20 - h
        for wy in range(top_y + 24, GROUND - 30, 44):
            for wx in range(x + 18, x + w - 30, 40):
                if r.random() < 0.22: r.choice([0, 1, 2])
                elif wy < GROUND - 170: slots.append((wx, wy))
        x += w + r.randint(10, 40)
    return slots

_r2 = random.Random(660)
WINDOWS = [(wx, wy, _r2.uniform(0, 0.25)) for (wx, wy) in _city_slots() if _r2.random() < 0.62]
BULBS = [(x, GROUND - 160 + 18 * math.sin((x % 220) / 220 * math.pi)) for x in range(25, W, 55)]
BULB_COL = [(255, 196, 110), (255, 150, 130), (255, 225, 150), (170, 210, 255)]

def ring_r(t, t0): return (t - t0) * 1700 if t >= t0 else -1
def lit_at(t, x, y=GROUND):
    d = math.hypot(x - JX, (y - GROUND) * 0.6)
    best = 0.0
    for i, t0 in enumerate(PULSES):
        reach = [700, 1300, 3000][i]
        if d > reach: continue
        r = ring_r(t, t0)
        if r >= d: best = max(best, ease(clamp((r - d) / 260)))
    return best

def world_warm(t): return ease(seg(t, PULSES[0], PULSES[2] + 0.9))

def draw_world(frame, t):
    ww = world_warm(t)
    d = ImageDraw.Draw(frame, "RGBA")
    if ww > 0:
        add_glow(frame, JX, GROUND - 120, 1500, (255, 160, 90), 0.38 * ww)
        d = ImageDraw.Draw(frame, "RGBA")
        d.rectangle((0, GROUND, W, H), fill=(255, 160, 90, int(48 * ww)))
        d.rectangle((0, GROUND, W, GROUND + 14), fill=(255, 200, 130, int(150 * ww)))
    for (wx, wy, dl) in WINDOWS:
        k = lit_at(t - dl, wx, wy)
        if k <= 0: continue
        d.rectangle((wx, wy, wx + 16, wy + 22), fill=WARMW + (int(225 * k),))
    d.line(BULBS, fill=(30, 26, 40, 255), width=4)
    for i, (x, y) in enumerate(BULBS):
        k = lit_at(t, x, y); col = BULB_COL[i % 4]
        base = mix((70, 76, 96), col, k)
        if k > 0.05:
            add_glow(frame, x, y + 14, 46, col, 0.55 * k); d = ImageDraw.Draw(frame, "RGBA")
        d.rectangle((x - 5, y, x + 5, y + 6), fill=(40, 36, 50, 255))
        d.ellipse((x - 9, y + 5, x + 9, y + 27), fill=base + (255,), outline=(40, 34, 48, 255), width=2)
        if k < 0.6: d.ellipse((x - 5, y + 8, x + 1, y + 13), fill=(225, 240, 255, int(200 * (1 - k))))
    for t0 in PULSES:
        if not (t0 <= t < t0 + 0.9): continue
        kk = seg(t, t0, t0 + 0.9); r = ring_r(t, t0)
        d.ellipse((JX - r, GROUND - r * 0.22, JX + r, GROUND + r * 0.22), outline=(255, 214, 140, int(230 * (1 - kk))), width=int(10 - 6 * kk))

# ---------------------------------------------------------------- face
def draw_face(d, cx, cy, f, warm, t, sc=1.0):
    lx, ly = f["lx"] * 7 * sc, f["ly"] * 6 * sc
    bl = blink_at(t, [2.2, 7.9, 11.9])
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
        cr = (11 + 5 * f["cheek"]) * sc
        cc = mix((170, 150, 205), (255, 170, 150), warm)
        if f["cheek"] > 1.05: cc = (255, 110, 110)
        d.ellipse((cx + sd * 46 * sc - cr, ey + 18 * sc - cr * 0.6, cx + sd * 46 * sc + cr, ey + 18 * sc + cr * 0.6), fill=cc + (225,))
    mx, my = cx + lx * 0.6, cy + 22 * sc
    m = f["mouth"]; w3 = max(2, int(3 * sc)); w5 = max(3, int(5 * sc))
    if m == "grin": d.chord((mx - 14 * sc, my - 6 * sc, mx + 14 * sc, my + 14 * sc), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "o": d.ellipse((mx - 8 * sc, my - 3 * sc, mx + 8 * sc, my + 14 * sc), fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "line": d.line((mx - 10 * sc, my + 4 * sc, mx + 10 * sc, my + 4 * sc), fill=INK, width=w5)
    elif m == "smile": d.arc((mx - 12 * sc, my - 10 * sc, mx + 12 * sc, my + 8 * sc), 20, 160, fill=INK, width=w5)
    elif m == "wobble":
        pts = [(mx - 14 * sc + i * 4 * sc, my + 4 * sc + (3 * sc if i % 2 else -3 * sc)) for i in range(8)]
        d.line(pts, fill=INK, width=w3)
    else: d.arc((mx - 12 * sc, my, mx + 12 * sc, my + 16 * sc), 205, 335, fill=INK, width=w5)

# ---------------------------------------------------------------- the jam jar
def hop_k(t, a, b): return seg(t, a, b) if a <= t < b else None

def jar_state(t):
    """x, y (rim/base on ground), ang (0 = upside down over Ranta, 180 = upright), sq, shiver, warm, face"""
    f = dict(eyes="open", mouth="o", lx=0.0, ly=0.7, cheek=0.0)
    k = dict(x=RX, y=GROUND, ang=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), f=f, pulse=0.0)
    if t < THUD:                                       # frame 0: already coming down over Ranta
        k["y"] = GROUND - 90 * (1 - seg(t, 0, THUD)) ** 2
        f.update(eyes="closed", mouth="o")
    elif t < THUD + 0.3:
        k["sq"] = 1 - 0.08 * math.sin(seg(t, THUD, THUD + 0.3) * math.pi)
        f.update(eyes="closed", mouth="wobble")
    elif t < LOOKUP:
        f.update(eyes="open", mouth="o", ly=0.9)
    elif t < TUGS[0] - 0.1:
        f.update(eyes="open", mouth="line", ly=0.9)
    elif t < SAD0:
        for t0 in TUGS:                                # tries to lift: rises a bit, the ice holds, drops back
            if t0 - 0.1 <= t < t0 + 0.3:
                kk = seg(t, t0 - 0.1, t0 + 0.3); k["y"] = GROUND - 10 * math.sin(kk * math.pi); k["sq"] = 1 + 0.04 * math.sin(kk * math.pi)
        f.update(eyes="closed", mouth="wobble", ly=0.0)
        if t >= TUGS[1] + 0.3: f.update(eyes="open", mouth="sad", ly=0.9)
    elif t < SHARE:
        f.update(eyes="open", mouth="sad", ly=0.9); k["sq"] = 0.98
    else:
        f.update(eyes="open", mouth="o", ly=0.9)
    if t >= LIT0 + 0.3: k["shiver"] = 0.0; f.update(eyes="happy", mouth="grin", cheek=1.0, ly=0.0)
    if MELT[0] <= t < LIFT[0]: f.update(eyes="open", mouth="o", ly=0.6, lx=0.0)
    if LIFT[0] <= t < FLIP[0]:                         # free: lifts off
        kk = ease_out(seg(t, *LIFT)); k["y"] = GROUND - 300 * kk; f.update(eyes="happy", mouth="grin")
    if FLIP[0] <= t < FLIP[1]:                         # flips in the air and moves beside Ranta
        kk = seg(t, *FLIP)
        k["x"] = lerp(RX, JX, ease(kk)); k["y"] = GROUND - 300 * (1 - kk ** 2); k["ang"] = 180 * ease(kk)
        f.update(eyes="happy", mouth="grin")
    if t >= FLIP[1]:
        k["x"] = JX; k["ang"] = 180
        if t < FLIP[1] + 0.3: k["sq"] = 1 - 0.14 * math.sin(seg(t, FLIP[1], FLIP[1] + 0.3) * math.pi)
        f.update(eyes="happy", mouth="grin", lx=-0.6, ly=0.0, cheek=1.0)
    for t0 in PULSES:                                  # glows like a lantern: breathe in, pulse
        if t0 - 0.25 <= t < t0 + 0.35:
            kk = seg(t, t0 - 0.25, t0 + 0.35)
            k["sq"] = 1 + 0.08 * math.sin(kk * math.pi); k["pulse"] = math.sin(kk * math.pi)
            f.update(eyes="closed" if kk < 0.4 else "happy", mouth="grin", ly=-0.4)
    for h0 in JOY:
        kk = hop_k(t, h0 + 0.1, h0 + 0.75)
        if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 70
    if t >= FRONT and t < JUMP[0]: f.update(lx=-0.3, ly=0.1)
    if LEAN[0] <= t < LEAN[1]:
        k["lean"] = 8 * math.sin(seg(t, *LEAN) * math.pi); f.update(eyes="happy", mouth="grin", cheek=1.6, lx=-0.8)
    if JUMP[0] <= t < JUMP[1]:                         # hops back over Ranta, flipping down
        kk = seg(t, *JUMP)
        k["x"] = lerp(JX, RX, ease(kk)); k["y"] = GROUND - 340 * math.sin(kk * math.pi)
        k["ang"] = 180 * (1 - ease(kk)); f.update(eyes="happy", mouth="grin", lx=0.0)
    if t >= JUMP[1]:
        k.update(x=RX, y=GROUND, ang=0.0)
        if t < THUD2 + 0.3: k["sq"] = 1 - 0.08 * math.sin(seg(t, THUD2, THUD2 + 0.3) * math.pi)
        f.update(eyes="happy", mouth="grin", cheek=1.6, ly=0.3)
    return k

LW, LH = 800, 1200
OX, OY = 400, 1050                     # layer anchor: rim (down) / base (up) center on the ground

def jar_layer(t, k, mode):
    """mode 'down' = mouth on the ground over Ranta, label on top; 'up' = upright, label low"""
    warm = k["warm"]
    lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    O, B = OX, OY
    top, bot = B - 770, B
    glass = mix(C_COLD, (255, 214, 150), warm)
    # glass body
    d.rounded_rectangle((O - 220, top + 40, O + 220, bot), radius=70, fill=glass + (int(60 + 30 * warm),), outline=INK, width=9)
    # warm honey light filling up
    if warm > 0:
        if mode == "down": y0 = lerp(bot - 10, top + 50, warm); d.rounded_rectangle((O - 210, y0, O + 210, bot - 10), radius=40, fill=GOLD + (int(120 + 70 * k["pulse"]),))
        else: y0 = lerp(bot - 130, top + 130, warm); d.rounded_rectangle((O - 210, y0, O + 210, bot - 130), radius=40, fill=GOLD + (int(120 + 70 * k["pulse"]),))
    if mode == "down":
        d.rounded_rectangle((O - 232, bot - 44, O + 232, bot), radius=10, fill=glass + (150,), outline=INK, width=7)       # rim threads
        for j in range(3): d.line((O - 226, bot - 36 + j * 12, O + 226, bot - 40 + j * 12), fill=INK[:3] + (120,), width=3)
        d.rounded_rectangle((O - 214, top, O + 214, top + 130), radius=60, fill=glass + (150,), outline=INK, width=9)    # thick glass bottom
        lab = (O - 165, top + 20, O + 165, top + 200); fy = top + 122
    else:
        d.rounded_rectangle((O - 232, top + 30, O + 232, top + 74), radius=10, fill=glass + (150,), outline=INK, width=7)  # rim up
        for j in range(3): d.line((O - 226, top + 40 + j * 12, O + 226, top + 36 + j * 12), fill=INK[:3] + (120,), width=3)
        d.rounded_rectangle((O - 214, bot - 130, O + 214, bot), radius=60, fill=glass + (150,), outline=INK, width=9)
        lab = (O - 165, bot - 250, O + 165, bot - 70); fy = bot - 148
    # label with a face
    d.rounded_rectangle(lab, radius=26, fill=mix((226, 228, 236), (255, 246, 228), warm) + (255,), outline=INK, width=7)
    d.rectangle((lab[0] + 8, lab[1] + 8, lab[2] - 8, lab[1] + 36), fill=mix((170, 110, 130), (230, 70, 80), warm) + (255,))
    for j in range(6): d.ellipse((lab[0] + 22 + j * 52, lab[1] + 14, lab[0] + 36 + j * 52, lab[1] + 28), fill=(255, 250, 245, 255))
    draw_face(d, O, fy, k["f"], warm, t, sc=1.0)
    # shine
    d.rounded_rectangle((O - 180, top + 230 if mode == "down" else top + 110, O - 158, bot - 90 if mode == "down" else bot - 280), radius=10, fill=(255, 255, 255, 110))
    d.rounded_rectangle((O - 140, top + 260 if mode == "down" else top + 140, O - 130, top + 420 if mode == "down" else top + 300), radius=5, fill=(255, 255, 255, 90))
    # frost (melts with the warm light)
    if warm < 0.35:
        for (fx, fyy, r) in FROST:
            yy = B + fyy if mode == "down" else B - 770 - fyy + 40
            if lab[1] - 10 < yy < lab[3] + 10 and abs(fx) < 175: continue
            a = int(200 * (1 - warm / 0.35))
            for aa in (0, 60, 120):                        # little frost stars on the glass
                ca, sa = math.cos(math.radians(aa)) * r, math.sin(math.radians(aa)) * r
                d.line((O + fx - ca, yy - sa, O + fx + ca, yy + sa), fill=(240, 250, 255, a), width=4)
    return lay

def place_jar(frame, t, k):
    ang = k["ang"]
    mode = "down" if ang < 90 else "up"
    lay = jar_layer(t, k, mode)
    rot = ang if mode == "down" else ang - 180
    sq = k["sq"]; ox, oy = OX, OY
    if abs(sq - 1) > 0.005:
        nh = int(LH * sq); nw = int(LW * (2 - sq) ** 0.5)
        lay = lay.resize((nw, nh), Image.BICUBIC); ox, oy = OX * nw / LW, OY * nh / LH
    rot += k.get("lean", 0)
    if abs(rot) > 0.01: lay = lay.rotate(rot, resample=Image.BICUBIC, center=(ox, oy - 385 * sq))
    sv = 2.0 * k["shiver"] * math.sin(t * 60)
    if k["warm"] > 0.05: add_glow(frame, k["x"], k["y"] - 380, 420 + 160 * k["pulse"], (255, 196, 120), 0.5 * k["warm"] + 0.35 * k["pulse"])
    paste(frame, lay, k["x"] - ox + sv, k["y"] - oy)

def draw_ice_ring(frame, t):
    melt = ease(seg(t, MELT[0] + 0.1, MELT[1]))
    if t < THUD or melt >= 1 or t >= LIFT[0]: return
    d = ImageDraw.Draw(frame, "RGBA"); a = 1 - melt
    grow = ease_out(seg(t, THUD, THUD + 0.25))
    hh = (34 * grow) * (1 - 0.7 * melt)
    d.rounded_rectangle((RX - 250, GROUND - hh, RX + 250, GROUND + 8), radius=10, fill=(205, 232, 255, int(235 * a)), outline=(140, 185, 230, int(255 * a)), width=4)
    for j in range(9):
        x = RX - 230 + j * 57
        d.polygon([(x - 12, GROUND - hh + 2), (x + 12, GROUND - hh + 2), (x + 2, GROUND - hh - (16 + 10 * (j % 3)) * grow * (1 - melt))], fill=(225, 242, 255, int(235 * a)))
    if MELT[0] <= t < MELT[1] + 0.3:
        for (dx, ph) in DRIPS:
            kk = ((t - MELT[0]) * 1.8 + ph) % 1.0
            d.ellipse((RX + dx - 6, GROUND - 60 + kk * 60 - 8, RX + dx + 6, GROUND - 60 + kk * 60 + 8), fill=(170, 220, 255, 220), outline=(90, 140, 210, 255), width=2)

# ---------------------------------------------------------------- ranta
def look_at(st, x, y):
    st["lookx"] = clamp((x - st["x"]) / 300, -1, 1)
    st["looky"] = clamp((y - (GROUND - 250)) / 300, -1, 1)

def hop(st, t, t0, dur, h, sq=0.12):
    if t0 <= t < t0 + dur:
        kk = seg(t, t0, t0 + dur)
        st.update(y=GROUND - math.sin(kk * math.pi) * h, squash=1 + sq * math.sin(kk * math.pi * 2))
        return kk
    return None

def fwoom_xy(t):
    k = ease(seg(t, FWOOM0, FWOOM))
    x0, y0 = JX, GROUND - 560
    ex, ey = RX, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(x0, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(y0, ey, k) - math.sin(k * math.pi) * 120

COLD_FL = 0.7                          # Ranta's flame in the cold jar

def ranta_state(t):
    st = ranta(x=RX)
    face_y = GROUND - 650 - 122 + 40   # jar face (down mode)
    if t < HOPB[0]:
        st.update(mouth="o", flame=COLD_FL); look_at(st, RX, GROUND - 700)
    elif t < 0.95:                                     # surprise hop: the flame bonks the glass ceiling
        kk = hop(st, t, HOPB[0], HOPB[1] - HOPB[0], 70, 0.12)
        st["mouth"] = "o"; look_at(st, RX, GROUND - 700)
        if t < BONKF: st["flame"] = COLD_FL + 0.5 * seg(t, HOPB[0], BONKF)
        else: st.update(flame=lerp(0.32, COLD_FL, ease(seg(t, BONKF + 0.3, 0.95))), blink=1.0 if t < BONKF + 0.2 else 0.0, mouth="line")
    elif t < LOOKUP:                                   # deadpan at us
        st.update(flame=COLD_FL, mouth="line", lookx=0.0, looky=0.15)
        if DEAD1 <= t < DEAD1 + 0.15: st["blink"] = 1.0
    elif t < SAD0:                                     # looks up at the jar's face, stares
        st.update(flame=COLD_FL, mouth="line" if t > 1.5 else "o", lookx=0.0, looky=-1.0)
        for t0 in TUGS:
            if t0 - 0.1 <= t < t0 + 0.3: st["mouth"] = "o"
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.25))
        st.update(sad=k, mouth="sad", flame=COLD_FL - 0.1 * k, lean=-0.04 * k, lookx=0.0, looky=-0.8)
    elif t < IDEA0 + 0.4:
        k = seg(t, IDEA0, IDEA0 + 0.4)
        st.update(sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 30,
                  flame=COLD_FL + 0.3 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    elif t < LIFT[0]:                                  # THE SHARE through the glass
        base_fl = COLD_FL - (COLD_FL - 0.32) * ease(seg(t, SHARE, SHARE + 0.3)) if t >= SHARE else COLD_FL
        gb = lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.7)))
        st.update(lean=0.3 * ease(seg(t, SHARE - 0.25, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.7))),
                  mouth="smile", flame=max(0.32, base_fl), glassb=gb, lookx=0.2, looky=-1.0)
        if t >= LIT0: st["mouth"] = "grin"
        if MELT[0] <= t: st.update(lookx=0.6, looky=0.6)
    elif t < FLIP[1] + 0.1:
        st.update(flame=0.32, glassb=0.72, mouth="o"); k = jar_state(t); look_at(st, k["x"], k["y"] - 300)
    elif t < FWOOM0:                                   # happy hop, pulses light the city
        st.update(flame=0.32, glassb=0.72, mouth="grin"); look_at(st, JX, GROUND - 350)
        hop(st, t, FLIP[1] + 0.15, 0.4, 45, 0.1)
        if t >= PULSES[0]: st.update(lookx=0.3, looky=-0.4)
        for t0 in PULSES:
            kk = hop(st, t, t0 + 0.03, 0.3, 30, 0.1)
            if kk is not None: st["flame"] = 0.32 + 0.3 * math.sin(kk * math.pi)
    elif t < FWOOM:
        st.update(flame=0.32, glassb=0.72, mouth="o")
        lx, ly = fwoom_xy(t); look_at(st, lx, ly + 200)
        if t > FWOOM - 0.2: st.update(mouth="line", blink=1.0)
    elif t < FRONT:
        k = seg(t, FWOOM, FWOOM + 0.5)
        st.update(mouth="o" if t < FWOOM + 0.3 else "grin", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                  y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
    elif t < JUMP[0]:
        k = ease(seg(t, FRONT, FRONT + 0.3))
        st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
        for h0 in JOY:
            kk = hop(st, t, h0, 0.65, 100, 0.14)
            if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
        if LEAN[0] <= t < LEAN[1]: st.update(mouth="smile", lookx=0.7, looky=-0.2)
    elif t < THUD2:                                    # sees the jar coming
        st.update(mouth="o", flame=1.35, glassb=1.1); k = jar_state(t); look_at(st, k["x"], k["y"] - 500)
    else:                                              # inside again: flame ducks, deadpan, then a small smile
        k = seg(t, THUD2, THUD2 + 0.5)
        st.update(glassb=1.1, mouth="o", flame=lerp(0.45, 1.0, ease(k)), lookx=0.0, looky=-0.6, squash=1 - 0.06 * math.sin(k * math.pi) * (k < 1))
        if t >= THUD2 + 0.5: st.update(mouth="line", lookx=0.0, looky=0.15)
        if DEAD2 <= t < DEAD2 + 0.15: st["blink"] = 1.0
        if t >= DEAD2 + 0.6: st["mouth"] = "smile"
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- scene
def draw_puffs(frame, t, x, t0, R=1.0):
    if not (t0 <= t < t0 + 0.6): return
    k = seg(t, t0, t0 + 0.6); d = ImageDraw.Draw(frame, "RGBA")
    for (u, v, r) in PUFFS:
        px = x + u * (200 + 200 * ease_out(k)) * R; py = GROUND - 20 - v * 110 * ease_out(k) * R
        rr = r * (1 + k) * R
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(240, 246, 255, int(220 * (1 - k))))

def bump_mark(d, x, y, kk, big=1.0):
    for j in range(8):
        a = j / 8 * 6.283; r0, r1 = (60 + 20 * kk) * big, (80 + 50 * kk) * big
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1),
               fill=(225, 230, 248, int(230 * (1 - kk))), width=6)

def jar_in_front(t):
    return t < FLIP[0] + 0.25 or t >= JUMP[0] + 0.25

def draw_scene(frame, t, rs):
    draw_world(frame, t)
    if not jar_in_front(t): place_jar(frame, t, jar_state(t))
    draw_puffs(frame, t, JX, FLIP[1], 0.5)

def draw_front(frame, t, rs):
    if jar_in_front(t):
        place_jar(frame, t, jar_state(t))
        draw_ice_ring(frame, t)
    d = ImageDraw.Draw(frame, "RGBA")
    draw_puffs(frame, t, RX, THUD, 0.8); draw_puffs(frame, t, RX, THUD2, 0.6)
    if BONKF - 0.03 <= t < BONKF + 0.35:               # flame hits the glass ceiling
        bump_mark(d, RX, GROUND - CEIL + 10, seg(t, BONKF - 0.03, BONKF + 0.35), 0.6)
    for t0 in TUGS:
        if t0 <= t < t0 + 0.3:
            kk = seg(t, t0, t0 + 0.3)
            for sd in (-1, 1): d.line((RX + sd * 250, GROUND - 20, RX + sd * (270 + 30 * kk), GROUND - 50 - 20 * kk), fill=(225, 240, 255, int(230 * (1 - kk))), width=6)
    if SHARE - 0.15 <= t < SHARE + 0.5:                # THE SHARE: a spark jumps through the glass to the jar's face
        fx, fy = flame_tip(rs); ex, ey = RX, GROUND - 770 + 122
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.5)))
        kk = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < kk < 1:
            x = lerp(fx, ex, kk) + math.sin(kk * math.pi) * 90; y = lerp(fy, ey, kk)
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if FWOOM0 <= t < FWOOM + 0.02:
        x, y = fwoom_xy(t); gg = seg(t, FWOOM0, FWOOM0 + 0.3)
        add_glow(frame, x, y, 150, (255, 210, 150), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, 22, t * 3), fill=(255, 230, 160, 255), outline=(255, 250, 230, 255))
    if FWOOM <= t < FWOOM + 1.4:
        kk = seg(t, FWOOM, FWOOM + 1.4); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=mix(GOLD, (255, 255, 255), j / 14) + (int(255 * (1 - kk)),))
    if LEAN[0] + 0.2 <= t < LEAN[1] + 0.4:             # a little heart over the jar
        kk = seg(t, LEAN[0] + 0.2, LEAN[1] + 0.4); x, y = JX - 120, GROUND - 820 - 60 * kk
        a = int(255 * (1 - kk)); s = 22
        d.ellipse((x - s, y - s, x, y), fill=(255, 120, 130, a)); d.ellipse((x, y - s, x + s, y), fill=(255, 120, 130, a))
        d.polygon([(x - s, y - s * 0.4), (x + s, y - s * 0.4), (x, y + s)], fill=(255, 120, 130, a))

# ---------------------------------------------------------------- cameras
SHAKES = [THUD, THUD2, FLIP[1]] + PULSES

def _cam(t, ks):
    cx, cy, z = keyframes(t, ks)
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 7
    return cx, cy, z

def camera(t):
    return _cam(t, [(0.0, 1250, 760, 1.55), (4.6, 1250, 760, 1.55), (5.0, 1320, 700, 1.35), (5.8, 1370, 720, 1.3),
                    (9.0, 1370, 720, 1.3), (9.4, 1360, 740, 1.4), (12.3, 1360, 740, 1.4), (12.7, 1260, 760, 1.5), (15.0, 1260, 760, 1.5)])

def camera_v(t):
    return _cam(t, [(0.0, 1200, 780, 1.35), (2.9, 1200, 780, 1.35), (3.3, 1215, 760, 1.35), (4.6, 1215, 760, 1.35),
                    (4.9, 1290, 700, 1.15), (5.8, 1345, 740, 1.0), (9.0, 1345, 740, 1.0), (9.4, 1340, 760, 1.05),
                    (12.3, 1340, 760, 1.05), (12.7, 1230, 770, 1.25), (15.0, 1230, 770, 1.25)])

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.5, [57, 60, 64], 45), (2.5, 2.95, [50, 53, 57], 38), (2.95, 3.4, [53, 56, 60], 41),
        (3.4, 5.1, [55, 59, 62, 65], 43), (5.1, 6.1, [53, 57, 60, 64], 44), (6.1, 15.0, [60, 64, 67, 71], 48)])
    # frame 0: glassy whoosh -> THUD + ice crackle (R2: loud from 0.0 s)
    snd.add(snd.boing(1300, 500, 0.1), 0.0, 0.10, 0.0)
    snd.add(snd.boing(160, 55, 0.35), THUD, 0.18, 0.0); snd.add(snd.tok(380, 0.07), THUD, 0.13, 0.0)
    snd.add(snd.noise(0.35, 5000, 2500, lambda x: np.exp(-x * 9)), THUD + 0.05, 0.06, 0.2)
    for i in range(4): snd.add(snd.musicbox(100 - i, 0.25, 12), THUD + 0.1 + i * 0.05, 0.04, -0.3 + i * 0.2)   # ice ring freezes
    snd.add(snd.boing(500, 1100, 0.3), HOPB[0] + 0.02, 0.08, -0.2)
    snd.add(snd.tok(1500, 0.05), BONKF, 0.12, 0.0); snd.add(snd.boing(900, 280, 0.25), BONKF, 0.08, 0.0)       # BONK on the ceiling
    snd.add(snd.tok(1200, 0.04), DEAD1, 0.07, -0.2)
    snd.play(THEME, 1.15, 0.30, 0.10)
    for t0 in TUGS:
        snd.add(snd.boing(200, 280, 0.35), t0 - 0.1, 0.06, 0.2)
        snd.add(snd.noise(0.2, 4000, 1500, lambda x: np.exp(-x * 14)), t0 + 0.1, 0.07, 0.3)                  # crack
    snd.play([(76, 1), (72, 1), (69, 1.2)], SAD0 + 0.03, 0.22, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.03, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.15, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.28, 0.12, 0.2)
    snd.share_ting(SHARE)
    for i in range(6): snd.add(snd.musicbox(PENTA[2 + i], 1.0, 3), LIT0 + i * 0.12, 0.05, -0.3 + i * 0.12)    # honey light rises
    for i in range(4): snd.add(snd.musicbox(96 - (i % 2) * 3, 0.3, 10), MELT[0] + 0.2 + i * 0.12, 0.04, 0.4)  # drips
    snd.add(snd.boing(300, 900, 0.35), LIFT[0], 0.09, 0.0)                                                    # pop, lifts off
    snd.add(snd.noise(0.5, 900, 3000, lambda x: np.clip(x / 0.1, 0, 1) * np.exp(-x * 5)), FLIP[0], 0.05, 0.3)  # flip whoosh
    snd.add(snd.boing(170, 70, 0.3), FLIP[1], 0.14, 0.3); snd.add(snd.tok(500, 0.06), FLIP[1], 0.1, 0.3)    # TONK
    snd.add(snd.boing(380, 900, 0.4), FLIP[1] + 0.15, 0.07, -0.2)
    # peak: three lantern pulses, the city lights up
    for i, t0 in enumerate(PULSES):
        snd.add(snd.boing(120, 240, 0.4), t0 - 0.2, 0.08, 0.3)
        for j in range(5 + i * 2): snd.add(snd.musicbox(PENTA[(j * 2 + i) % 8 + 3], 0.9, 4), t0 + 0.05 + j * 0.07, 0.035, -0.6 + j * 0.15)
    snd.play(THEME_B, PULSES[2] + 0.3, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    snd.add(snd.noise(1.0, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.33, 0.05, 0.4)
    snd.add(snd.boing(900, 1500, 0.15), LEAN[0] + 0.2, 0.05, 0.3); snd.add(snd.boing(1000, 1600, 0.12), LEAN[0] + 0.4, 0.04, 0.3)
    # loop: the jar hops back over Ranta - THUD like frame 0
    snd.add(snd.boing(400, 1000, 0.3), JUMP[0], 0.07, 0.3)
    snd.add(snd.boing(1300, 500, 0.1), THUD2 - 0.1, 0.08, 0.0)
    snd.add(snd.boing(160, 55, 0.35), THUD2, 0.17, 0.0); snd.add(snd.tok(380, 0.07), THUD2, 0.12, 0.0)
    snd.add(snd.tok(1200, 0.04), DEAD2, 0.07, -0.2)
    snd.ambience()
    snd.title_music()
