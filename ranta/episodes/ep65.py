"""Episode 65 "Pull, Little Boot!"  (pays off ep64's loop teaser: the little snow boot)
Beat: frame 0 -> the snow boot is ALREADY straining away from Ranta's roof rail: its frozen lace is tied to a rail
      post, pulled tight and humming. At 0.28 s the lace TWANGs and yanks the boot back - BONK into the post.
      -> Ranta hops back, then comes close and stares. The boot tries again, slips, gives up. Sad face. Ranta sad -> idea
      -> THE SHARE: flame to the boot, a spark jumps (ting-ting) -> the boot warms, the warmth runs down the lace,
         the ice knot on the post melts (drip, drip) and the lace falls loose.
      -> JOKE (new): free and happy, the boot lets out a big happy sigh... a green, wobbly boot-smell cloud floats
         right into Ranta. His flame ducks, eyes shut, he leans back; deadpan blink at us. The boot blushes.
      -> PEAK = RUNBOOK R4 (today's BIG CHANGE): THE WORLD LIGHTS UP, NOT ONLY RANTA. The boot stomps 3 times; each
         stomp sends a warm ring across the roof - the string lights on the rail and the windows of the whole city
         light up in a wave, the roof and the sky turn amber. One warm spark floats back into Ranta -> 1.35.
         The warm city is held for ~4 s (front, smiles, joy hops).
      -> LOOP + TEASER: a frozen little jam jar THUDs down between them (like frame 0's BONK). "?"
Changes vs ep62-64: first image (partner tied + yanked back, not crashing in a snowball / hanging / falling on Ranta),
title form (a call: "Pull, Little Boot!"), peak (stomps light the whole city; not fireworks / steam heart / grain
snowfall), joke (boot smell cloud; not wet shake / foggy glass / nori slap).
Refs: USE NEXT 1 (loop), 2 (tiny joke), 3 (frame 0 readable at once); RUNBOOK R4 (cold world -> warm world).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 65
EP_TITLE = "Pull, Little Boot!"
SYNOPSIS = "A little snow boot is stuck on a frozen lace. Ranta shares a spark, the ice melts, and the boot is free. It stomps with joy, and the whole city lights up!"
STORY = 15.5
END_CARD = False                      # RUNBOOK R1
DUR = STORY
CAPTION = None
END_TEXT = ("Who is next?",)
MOMENT = (7.0, 9.6, "Stomp, stomp!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 11.0
EGG_POS = (1005, GROUND - 146)

def stars(): return base_stars(seed=565)

RX0, RXB, RX1 = 1060, 1020, 1095      # Ranta x: start, step back, close
HX = 1345                             # boot x (shaft center)
BS = 0.9                             # boot scale
POST = (1475, GROUND - 150)           # rail post top (a real post of the background rail: 40 + 110 * 13)
KNOT = (1478, GROUND - 128)

TWANG = 0.28                          # lace snaps the boot back
BONK = 0.40
HOPB = (0.40, 0.75)                   # Ranta's surprise hop
TRY2 = (1.05, 1.65)                   # second pull, slips
WALK1 = (1.75, 2.15)
SAD0, IDEA0 = 2.7, 3.05
SHARE = 3.5
LIT0 = 3.7
MELT = (3.9, 4.5)                     # warmth runs down the lace, knot melts
SLACK = 4.45
FREEHOP = (4.55, 5.0)
SIGH = (5.15, 5.45)
CLOUD = (5.2, 6.0)                    # smell cloud travels to Ranta
HIT = 5.85
DEADBLINK = 6.5
BLUSH = (6.2, 7.0)
STOMPS = [7.3, 7.95, 8.6]
FWOOM0, FWOOM = 9.2, 9.75
FRONT = 10.3
JOY = (10.7, 11.45)
JAR_IN = (13.55, 13.8)
QPOP = 14.35
JX = HX + 8

B_COLD, B_WARM = (150, 128, 118), (196, 118, 70)
GOLD = (255, 210, 110)
WARMW = (255, 205, 130)
rng = random.Random(65)
PUFFS = [(rng.uniform(-1, 1), rng.uniform(0.2, 1), rng.uniform(10, 22)) for _ in range(18)]
CLOUDB = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(22, 40), rng.uniform(0, 6.28)) for _ in range(9)]
DRIPS = [(rng.uniform(-14, 14), rng.uniform(0, 1)) for _ in range(6)]

def warm_of(t): return ease(seg(t, LIT0, LIT0 + 0.7)) if t >= SHARE else 0.0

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
                elif wy < GROUND - 170: slots.append((wx, wy))      # above the rail (visible)
        x += w + r.randint(10, 40)
    return slots

_r2 = random.Random(650)
WINDOWS = [(wx, wy, _r2.uniform(0, 0.25)) for (wx, wy) in _city_slots() if _r2.random() < 0.62]
BULBS = [(x, GROUND - 160 + 18 * math.sin((x % 220) / 220 * math.pi)) for x in range(25, W, 55)]
BULB_COL = [(255, 196, 110), (255, 150, 130), (255, 225, 150), (170, 210, 255)]

def ring_r(t, t0): return (t - t0) * 1700 if t >= t0 else -1
def lit_at(t, x, y=GROUND):
    """0..1 how lit a point is after the stomp rings have passed it"""
    d = math.hypot(x - HX, (y - GROUND) * 0.6)
    best = 0.0
    for i, t0 in enumerate(STOMPS):
        reach = [700, 1300, 3000][i]
        if d > reach: continue
        r = ring_r(t, t0)
        if r >= d: best = max(best, ease(clamp((r - d) / 260)))
    return best

def world_warm(t): return ease(seg(t, STOMPS[0], STOMPS[2] + 0.9))

def draw_world(frame, t):
    ww = world_warm(t)
    d = ImageDraw.Draw(frame, "RGBA")
    if ww > 0:
        # warm sky near the horizon + amber roof
        add_glow(frame, HX, GROUND - 120, 1500, (255, 160, 90), 0.38 * ww)
        d = ImageDraw.Draw(frame, "RGBA")
        d.rectangle((0, GROUND, W, H), fill=(255, 160, 90, int(48 * ww)))
        d.rectangle((0, GROUND, W, GROUND + 14), fill=(255, 200, 130, int(150 * ww)))
    for (wx, wy, dl) in WINDOWS:
        k = lit_at(t - dl, wx, wy)
        if k <= 0: continue
        d.rectangle((wx, wy, wx + 16, wy + 22), fill=WARMW + (int(225 * k),))
    # string lights on the rail: dark and frosty -> warm, in the same wave
    pts = [(x, y) for (x, y) in BULBS]
    d.line(pts, fill=(30, 26, 40, 255), width=4)
    for i, (x, y) in enumerate(BULBS):
        k = lit_at(t, x, y)
        col = BULB_COL[i % 4]
        base = mix((70, 76, 96), col, k)
        if k > 0.05:
            add_glow(frame, x, y + 14, 46, col, 0.55 * k); d = ImageDraw.Draw(frame, "RGBA")
        d.rectangle((x - 5, y, x + 5, y + 6), fill=(40, 36, 50, 255))
        d.ellipse((x - 9, y + 5, x + 9, y + 27), fill=base + (255,), outline=(40, 34, 48, 255), width=2)
        if k < 0.6: d.ellipse((x - 5, y + 8, x + 1, y + 13), fill=(225, 240, 255, int(200 * (1 - k))))
    # the stomp rings
    for i, t0 in enumerate(STOMPS):
        if not (t0 <= t < t0 + 0.9): continue
        kk = seg(t, t0, t0 + 0.9); r = ring_r(t, t0)
        add_glow(frame, HX, GROUND, 200 * (1 - kk) + 60, (255, 200, 120), 0.6 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        d.ellipse((HX - r, GROUND - r * 0.22, HX + r, GROUND + r * 0.22), outline=(255, 214, 140, int(230 * (1 - kk))), width=int(10 - 6 * kk))

# ---------------------------------------------------------------- face
def draw_face(d, cx, cy, f, warm, t, sc=1.0):
    lx, ly = f["lx"] * 7 * sc, f["ly"] * 6 * sc
    bl = blink_at(t, [2.3, 8.2, 12.4])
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

# ---------------------------------------------------------------- the snow boot
def boot_state(t):
    f = dict(eyes="open", mouth="o", lx=-1.0, ly=0.0, cheek=0.0)
    k = dict(x=HX, y=GROUND, rot=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), f=f)
    if t < TWANG:                                      # frame 0: straining away (toward Ranta)
        kk = seg(t, 0, TWANG)
        k["rot"] = 14 + 3 * math.sin(t * 50); k["x"] = HX - 18 - 8 * kk
        f.update(eyes="closed", mouth="wobble", lx=-0.6)
    elif t < BONK:                                     # yanked back into the post
        kk = ease_in(seg(t, TWANG, BONK))
        k["rot"] = lerp(14, -16, kk); k["x"] = lerp(HX - 26, HX + 60, kk)
        f.update(eyes="open", mouth="o")
    elif t < BONK + 0.7:                               # bonk wobble, back to place
        kk = seg(t, BONK, BONK + 0.7)
        k["x"] = lerp(HX + 60, HX, ease(kk)); k["rot"] = -16 * math.cos(kk * math.pi * 3) * (1 - kk)
        f.update(eyes="closed", mouth="o", lx=0.0)
    elif t < TRY2[0]:
        f.update(eyes="open", mouth="line", lx=-1.0)
    elif t < TRY2[1]:                                  # tries again, slides, gives up
        kk = seg(t, *TRY2)
        k["rot"] = 12 * math.sin(kk * math.pi) + 2 * math.sin(t * 50) * (kk < 0.7); k["x"] = HX - 16 * math.sin(kk * math.pi)
        f.update(eyes="closed", mouth="wobble", lx=-0.6)
    elif t < SHARE:
        f.update(eyes="open", mouth="sad", ly=0.6, lx=-0.8)
        k["sq"] = 0.97
    if SHARE <= t: f.update(eyes="open", mouth="o", ly=0.0, lx=-0.8)
    if t >= LIT0 + 0.3: k["shiver"] = 0.0; f.update(eyes="happy", mouth="grin", cheek=1.0)
    if MELT[0] <= t < SLACK: f.update(eyes="open", mouth="o", lx=1.0, ly=0.3)      # looks at its melting knot
    if t >= SLACK: f.update(eyes="happy", mouth="grin", lx=-0.6)
    kk = hop_k(t, *FREEHOP)
    if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 80; k["sq"] = 1 + 0.1 * math.sin(kk * math.pi * 2)
    if SIGH[0] <= t < SIGH[1]:                         # big happy breath out
        kk = seg(t, *SIGH); k["sq"] = 1 + 0.1 * math.sin(kk * math.pi); f.update(eyes="happy", mouth="o")
    if SIGH[1] <= t < BLUSH[0]: f.update(eyes="happy", mouth="grin", lx=-0.9)
    if BLUSH[0] <= t < BLUSH[1]:
        k["rot"] = math.sin(t * 30) * 3; f.update(eyes="closed", mouth="wobble", lx=-0.4, cheek=1.6)
    if BLUSH[1] <= t < STOMPS[0] - 0.2: f.update(eyes="open", mouth="smile", lx=-0.3, cheek=1.0)
    for t0 in STOMPS:                                  # stomp: lift, then SLAM
        if t0 - 0.28 <= t < t0:
            kk = seg(t, t0 - 0.28, t0); k["y"] = GROUND - math.sin(kk * math.pi * 0.5) * 70; k["rot"] = 6 * kk
            f.update(eyes="closed", mouth="grin")
        elif t0 <= t < t0 + 0.2:
            kk = seg(t, t0, t0 + 0.2); k["sq"] = 1 - 0.18 * math.sin(kk * math.pi); f.update(eyes="happy", mouth="grin")
    if STOMPS[0] - 0.3 <= t < FRONT and not any(t0 - 0.28 <= t < t0 + 0.2 for t0 in STOMPS):
        f.update(eyes="happy", mouth="grin", lx=0.0, ly=-0.6)
    for h0 in JOY:
        kk = hop_k(t, h0 + 0.1, h0 + 0.75)
        if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 70
    if t >= FRONT: f.update(ly=0.1, lx=-0.3, eyes="happy", mouth="grin", cheek=1.0)
    if t >= JAR_IN[1]: f.update(eyes="open", mouth="o", lx=0.0, ly=-1.0)
    if JAR_IN[1] <= t < JAR_IN[1] + 0.25: k["sq"] = 1 - 0.12 * math.sin(seg(t, JAR_IN[1], JAR_IN[1] + 0.25) * math.pi)
    return k

def hop_k(t, a, b): return seg(t, a, b) if a <= t < b else None

SL = 700; OL, BL = 400, 600            # layer: boot shaft bottom center at (OL, BL)
EYELET = (66, -250)                    # lace eyelet (heel side), relative to (OL, BL) before scale

def boot_layer(t, k):
    warm = k["warm"]; s = BS
    lay = Image.new("RGBA", (SL, SL), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    O, B = OL, BL
    br = mix(B_COLD, B_WARM, warm); dk = mix((100, 86, 86), (120, 66, 40), warm)
    w = int(8 * s)
    d.rounded_rectangle((O - 150 * s, B - 118 * s, O + 74 * s, B - 6 * s), radius=int(50 * s), fill=br + (255,), outline=INK, width=w)   # foot (toe left)
    d.rounded_rectangle((O - 154 * s, B - 30 * s, O + 78 * s, B + 4 * s), radius=int(14 * s), fill=dk + (255,), outline=INK, width=int(6 * s))  # sole
    d.rounded_rectangle((O - 72 * s, B - 340 * s, O + 72 * s, B - 60 * s), radius=int(28 * s), fill=br + (255,), outline=INK, width=w)    # shaft
    d.rectangle((O - 64 * s, B - 100 * s, O + 64 * s, B - 52 * s), fill=br + (255,))
    for j in range(4):                                  # criss-cross laces on the toe side
        y = B - 300 * s + j * 46 * s
        d.line((O - 66 * s, y, O - 30 * s, y + 30 * s), fill=(235, 225, 210, 255), width=int(6 * s))
        d.line((O - 66 * s, y + 30 * s, O - 30 * s, y), fill=(235, 225, 210, 255), width=int(6 * s))
    d.ellipse((O + EYELET[0] * s - 10 * s, B + EYELET[1] * s - 10 * s, O + EYELET[0] * s + 10 * s, B + EYELET[1] * s + 10 * s), fill=(235, 225, 210, 255), outline=INK, width=int(4 * s))
    # fluffy cuff
    d.rounded_rectangle((O - 92 * s, B - 392 * s, O + 92 * s, B - 322 * s), radius=int(32 * s), fill=mix((226, 232, 244), (255, 250, 240), warm) + (255,), outline=INK, width=w)
    for j in range(5):
        cx = O - 72 * s + j * 36 * s
        d.ellipse((cx - 17 * s, B - 400 * s, cx + 17 * s, B - 374 * s), fill=mix((236, 240, 250), (255, 252, 244), warm) + (255,))
    # frost + icicles while cold
    if warm < 0.95:
        fa = int(235 * (1 - warm))
        for j in range(5):
            x = O - 70 * s + j * 35 * s; y = B - 322 * s
            d.polygon([(x - 6 * s, y), (x + 6 * s, y), (x, y + (18 + 10 * (j % 2)) * s)], fill=(215, 238, 255, fa))
        for j in range(4):
            x = O - 132 * s + j * 30 * s; y = B - 112 * s
            d.polygon([(x - 7 * s, y), (x + 7 * s, y), (x, y - (14 + 6 * (j % 2)) * s)], fill=(240, 250, 255, fa))
        for j in range(4):
            sx = O - 20 * s + j * 26 * s; sy = B - 140 * s - (j % 3) * 30 * s
            d.line((sx - 6, sy, sx + 6, sy), fill=(255, 255, 255, fa), width=3); d.line((sx, sy - 6, sx, sy + 6), fill=(255, 255, 255, fa), width=3)
    draw_face(d, O + 14 * s, B - 232 * s, k["f"], warm, t, sc=0.9 * s)
    return lay

def _rot(dx, dy, deg):
    a = math.radians(deg)
    return dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)

PIV = (0, -60)                          # rotation pivot (relative to shaft bottom center), near the heel
def boot_point(k, rel):
    """world position of a point given relative to the boot's base (unscaled units)"""
    px, py = PIV[0] * BS, PIV[1] * BS
    dx, dy = rel[0] * BS - px, rel[1] * BS * k["sq"] - py
    rx, ry = _rot(dx, dy, k["rot"])
    return k["x"] + px + rx, k["y"] + py + ry

def place_boot(frame, t, k):
    lay = boot_layer(t, k)
    sv = 2.4 * k["shiver"] * math.sin(t * 60)
    S = SL; ox, oy = OL, BL; sq = k["sq"]
    if abs(sq - 1) > 0.005:
        nh = int(S * sq); nw = int(S * (2 - sq) ** 0.5)
        lay = lay.resize((nw, nh), Image.BICUBIC); ox, oy = OL * nw / S, BL * nh / S
    if abs(k["rot"]) > 0.01: lay = lay.rotate(k["rot"], resample=Image.BICUBIC, center=(ox + PIV[0] * BS, oy + PIV[1] * BS))
    if k["warm"] > 0.05: add_glow(frame, k["x"], k["y"] - 200, 280, (255, 200, 160), 0.3 * k["warm"])
    paste(frame, lay, k["x"] - ox + sv, k["y"] - oy)

# ---------------------------------------------------------------- lace + ice knot
def draw_lace(frame, t, k):
    d = ImageDraw.Draw(frame, "RGBA")
    ex, ey = boot_point(k, EYELET)
    # post frost cap + ice knot
    melt = ease(seg(t, MELT[0] + 0.25, SLACK))
    kx, ky = KNOT
    if melt < 1:
        r = 30 * (1 - melt) + 4
        d.ellipse((kx - r, ky - r * 0.8, kx + r, ky + r * 0.8), fill=(205, 232, 255, int(240 * (1 - melt))), outline=(150, 190, 230, int(255 * (1 - melt))), width=4)
        d.line((kx - r * 0.5, ky - r * 0.3, kx - r * 0.1, ky - r * 0.5), fill=(255, 255, 255, int(230 * (1 - melt))), width=4)
    # warmth running down the lace
    run = seg(t, MELT[0], MELT[0] + 0.45)
    lace_col = mix((200, 225, 245), (240, 225, 200), warm_of(t))
    if t < SLACK:
        taut = t < BONK + 0.15 or TRY2[0] + 0.1 <= t < TRY2[1] - 0.1
        hum = math.sin(t * 80) * 4 if taut else 0
        mx, my = (ex + kx) / 2, (ey + ky) / 2 + (0 if taut else 22) + hum
        pts = [(lerp(lerp(ex, mx, u), lerp(mx, kx, u), u), lerp(lerp(ey, my, u), lerp(my, ky, u), u)) for u in [i / 16 for i in range(17)]]
        d.line(pts, fill=INK, width=12); d.line(pts, fill=lace_col + (255,), width=6)
        if taut and t < TWANG:
            for j in range(3):                          # tension lines
                u = 0.3 + j * 0.2; px, py = pts[int(u * 16)]
                d.line((px - 10, py - 22, px + 10, py - 30), fill=(230, 240, 255, 200), width=4)
        if 0 < run < 1:
            px, py = pts[int(run * 16)]
            add_glow(frame, px, py, 70, (255, 200, 120), 0.85)
            d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(255, 245, 210, 255))
    else:                                              # slack: the lace drops and hangs from the boot
        kk = ease_out(seg(t, SLACK, SLACK + 0.35))
        endx = lerp(kx, ex + 60, kk); endy = lerp(ky, GROUND - 6, kk)
        mx, my = (ex + endx) / 2, max(ey, endy) + 30
        pts = [(lerp(lerp(ex, mx, u), lerp(mx, endx, u), u), lerp(lerp(ey, my, u), lerp(my, endy, u), u)) for u in [i / 12 for i in range(13)]]
        d.line(pts, fill=INK, width=12); d.line(pts, fill=lace_col + (255,), width=6)
    # drips from the melting knot
    if MELT[0] + 0.2 <= t < SLACK + 0.8:
        for (dx, ph) in DRIPS:
            kk = ((t - MELT[0] - 0.2) * 1.6 + ph) % 1.0
            y = ky + 20 + kk * (GROUND - ky - 20)
            d.ellipse((kx + dx - 6, y - 8, kx + dx + 6, y + 8), fill=(170, 220, 255, 220), outline=(90, 140, 210, 255), width=2)

# ---------------------------------------------------------------- the smell cloud (joke)
def cloud_xy(t, rs):
    k = ease(seg(t, *CLOUD))
    sx, sy = HX - 10, GROUND - 440
    fx, fy = flame_tip(rs)
    ex, ey = rs["x"] + 30, rs["y"] - 470
    return lerp(sx, ex, k) + math.sin(k * 7) * 18, lerp(sy, ey, k) - math.sin(k * math.pi) * 90

def draw_cloud(frame, t, rs):
    if not (CLOUD[0] <= t < HIT + 1.1): return
    d = ImageDraw.Draw(frame, "RGBA")
    cx, cy = cloud_xy(min(t, CLOUD[1]), rs)
    grow = ease_out(seg(t, CLOUD[0], CLOUD[0] + 0.4)); fa = 1 - ease(seg(t, HIT + 0.3, HIT + 1.1))
    spread = 1 + 0.8 * seg(t, HIT, HIT + 1.1)
    for (u, v, r, ph) in CLOUDB:
        x = cx + u * 60 * spread + math.sin(t * 5 + ph) * 8; y = cy + v * 36 * spread + math.cos(t * 4 + ph) * 6
        rr = r * grow
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(170, 205, 110, int(185 * fa)))
    for j in range(3):                                  # wobbly smell lines
        x0 = cx - 40 + j * 40
        pts = [(x0 + math.sin(i * 1.3 + t * 9 + j) * 10, cy - 50 - i * 14) for i in range(6)]
        d.line(pts, fill=(120, 160, 70, int(230 * fa * grow)), width=6)

# ---------------------------------------------------------------- teaser: frozen jam jar
def draw_jar(frame, t):
    if t < JAR_IN[0]: return
    top = GROUND - 372 * BS
    y = top if t >= JAR_IN[1] else top - 800 * (1 - seg(t, *JAR_IN)) ** 2
    sq = 1.0
    if JAR_IN[1] <= t < JAR_IN[1] + 0.25: sq = 1 - 0.18 * math.sin(seg(t, JAR_IN[1], JAR_IN[1] + 0.25) * math.pi)
    x = JX; d = ImageDraw.Draw(frame, "RGBA")
    h = 150 * sq; wdt = 60
    d.rounded_rectangle((x - wdt, y - h, x + wdt, y), radius=28, fill=(190, 80, 110, 235), outline=INK, width=7)        # jam
    d.rounded_rectangle((x - wdt + 8, y - h + 8, x + wdt - 8, y - 8), radius=22, outline=(225, 240, 255, 200), width=4)  # glass shine
    d.rounded_rectangle((x - wdt - 8, y - h - 38, x + wdt + 8, y - h + 4), radius=12, fill=(235, 70, 70, 255), outline=INK, width=7)  # lid
    for j in range(5): d.rectangle((x - wdt + j * 30, y - h - 30, x - wdt + j * 30 + 14, y - h - 18), fill=(255, 250, 245, 255))
    d.rectangle((x - wdt - 8, y - h - 44, x + wdt + 8, y - h - 30), fill=(225, 240, 255, 240))                         # frost on the lid
    for sd in (-1, 1): d.arc((x + sd * 24 - 12, y - h * 0.55 - 10, x + sd * 24 + 12, y - h * 0.55 + 6), 20, 160, fill=INK, width=6)
    d.line((x - 10, y - h * 0.55 + 22, x + 10, y - h * 0.55 + 22), fill=INK, width=5)
    for j in range(3):
        xx = x - 40 + j * 40
        d.polygon([(xx - 6, y - h - 44), (xx + 6, y - h - 44), (xx, y - h - 44 + 20)], fill=(215, 238, 255, 230))
    if t >= QPOP:
        kk = ease_out(seg(t, QPOP, QPOP + 0.3))
        d.text((x + 80, y - h - 230), "?", font=font(FONT_BLACK, int(110 * kk) + 4), fill=(255, 214, 140, int(255 * kk)))

# ---------------------------------------------------------------- ranta
def look_at(st, x, y):
    st["lookx"] = clamp((x - st["x"]) / 300, -1, 1)
    st["looky"] = clamp((y - (GROUND - 250)) / 300, -1, 1)

def walk_seg(st, t, t0, t1, x0, x1, rate=9, bob=12):
    k = seg(t, t0, t1)
    st["x"] = lerp(x0, x1, ease(k) * 0.4 + k * 0.6)
    st["walking"] = t0 < t < t1 - 0.05; st["walk"] = t * rate
    st["y"] = GROUND - abs(math.sin(t * rate)) * bob * st["walking"]
    st["lean"] = (0.10 if x1 > x0 else -0.06) if st["walking"] else 0.0

def hop(st, t, t0, dur, h, sq=0.12):
    if t0 <= t < t0 + dur:
        kk = seg(t, t0, t0 + dur)
        st.update(y=GROUND - math.sin(kk * math.pi) * h, squash=1 + sq * math.sin(kk * math.pi * 2))
        return kk
    return None

def fwoom_xy(t):
    k = ease(seg(t, FWOOM0, FWOOM))
    x0, y0 = 1560, GROUND - 420
    ex, ey = RX1, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(x0, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(y0, ey, k) - math.sin(k * math.pi) * 120

def ranta_state(t):
    st = ranta(x=RX0)
    cy = GROUND - 300
    if t < HOPB[0]:
        st.update(mouth="o", flame=1.0); look_at(st, HX + 60, GROUND - 250)
    elif t < HOPB[1]:                                  # surprise: hop back, flame stretches
        k = seg(t, *HOPB)
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 80,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi)); look_at(st, HX, cy)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o" if t < 1.0 else "line"); look_at(st, HX, cy)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=8, bob=8); st["mouth"] = "line"; look_at(st, HX, cy)
    elif t < SAD0:
        st.update(x=RX1, mouth="line"); look_at(st, HX, cy - 40)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.25))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, HX, cy)
    elif t < IDEA0 + 0.4:
        k = seg(t, IDEA0, IDEA0 + 0.4)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX1
        base_fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3)) if t >= SHARE else 1.0
        gb = lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.7)))
        if t < SHARE - 0.2:
            st.update(mouth="smile"); look_at(st, HX, cy)
        elif t < CLOUD[0]:                              # THE SHARE ... melt ... free
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.2, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.7))),
                      mouth="smile", flame=max(0.32, base_fl), glassb=gb); look_at(st, HX, cy)
            if t >= LIT0: st["mouth"] = "grin"
            if MELT[0] <= t < SLACK: look_at(st, KNOT[0], KNOT[1])
            hop(st, t, SLACK + 0.05, 0.35, 40, 0.1)
        elif t < HIT:                                  # sees the cloud coming
            st.update(flame=0.32, glassb=0.72, mouth="o"); x, y = cloud_xy(t, st); look_at(st, x, y + 250)
        elif t < BLUSH[1]:                             # smell hits: flame ducks, eyes shut, lean back; deadpan
            k = seg(t, HIT, HIT + 0.25)
            st.update(flame=0.32, glassb=0.72, mouth="line", lean=-0.16 * ease_out(k), x=lerp(RX1, RX1 - 14, ease_out(k)),
                      squash=1 - 0.08 * math.sin(k * math.pi) * (k < 1), blink=1.0)
            if t >= DEADBLINK - 0.25: st.update(blink=0.0, lookx=0.0, looky=0.15, lean=-0.1)
            if DEADBLINK <= t < DEADBLINK + 0.15: st["blink"] = 1.0
        elif t < FWOOM0:                               # stomps: joy, world lights up
            st.update(x=RX1 - 14, flame=0.32, glassb=0.72, mouth="smile"); look_at(st, HX, cy)
            if t >= STOMPS[0]: st["mouth"] = "grin"; st.update(lookx=0.3, looky=-0.3)
            for t0 in STOMPS:
                kk = hop(st, t, t0 + 0.03, 0.3, 30, 0.1)
                if kk is not None: st["flame"] = 0.32 + 0.3 * math.sin(kk * math.pi)
        elif t < FWOOM:
            st.update(x=RX1 - 14, flame=0.32, glassb=0.72, mouth="o")
            lx, ly = fwoom_xy(t); look_at(st, lx, ly + 200)
            if t > FWOOM - 0.2: st.update(mouth="line", blink=1.0)
        else:
            k = seg(t, FWOOM, FWOOM + 0.6)
            st.update(x=RX1 - 14, mouth="o", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                      y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
            if t > FWOOM + 0.35: st["mouth"] = "grin"
        if t >= FRONT:
            k = ease(seg(t, FRONT, FRONT + 0.3))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1, y=GROUND, lean=0.0)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.65, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if t >= JAR_IN[1]:                          # loop: a THUD like frame 0's BONK
                k = seg(t, JAR_IN[1], JAR_IN[1] + 0.35)
                st.update(mouth="o", flame=1.35 + 0.3 * math.sin(k * math.pi) * (k < 1), y=GROUND - math.sin(k * math.pi) * 50 * (k < 1))
                look_at(st, JX, GROUND - 450)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- scene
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

def draw_scene(frame, t, rs):
    draw_world(frame, t)
    k = boot_state(t)
    draw_lace(frame, t, k)
    place_boot(frame, t, k)
    for t0 in STOMPS: draw_puffs(frame, t, HX, t0, 0.55)

def draw_front(frame, t, rs):
    draw_cloud(frame, t, rs)
    draw_jar(frame, t)
    d = ImageDraw.Draw(frame, "RGBA")
    if BONK - 0.05 <= t < BONK + 0.35: bump_mark(d, POST[0] - 20, POST[1] - 80, seg(t, BONK - 0.05, BONK + 0.35), 1.0)
    if JAR_IN[1] <= t < JAR_IN[1] + 0.35: bump_mark(d, JX, GROUND - 372 * BS - 80, seg(t, JAR_IN[1], JAR_IN[1] + 0.35), 1.1)
    if SHARE - 0.15 <= t < SHARE + 0.5:                # THE SHARE: a spark jumps to the boot
        fx, fy = flame_tip(rs); ex, ey = HX, GROUND - 330
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.5)))
        kk = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < kk < 1:
            x = lerp(fx, ex, kk); y = lerp(fy, ey, kk) - math.sin(kk * math.pi) * 90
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

# ---------------------------------------------------------------- cameras
SHAKES = [BONK, JAR_IN[1]] + STOMPS

def _cam(t, ks):
    cx, cy, z = keyframes(t, ks)
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 7
    return cx, cy, z

def camera(t):
    return _cam(t, [(0.0, 1260, 880, 1.45), (1.7, 1260, 880, 1.45), (2.2, 1220, 880, 1.45), (5.1, 1220, 880, 1.45),
                    (5.4, 1180, 860, 1.6), (6.9, 1180, 860, 1.6), (7.5, 1250, 720, 1.0), (10.2, 1250, 720, 1.0),
                    (10.8, 1230, 800, 1.2), (15.5, 1230, 800, 1.2)])

def camera_v(t):
    return _cam(t, [(0.0, 1255, 860, 1.42), (1.7, 1255, 860, 1.42), (2.2, 1225, 860, 1.42), (5.1, 1225, 860, 1.42),
                    (5.4, 1170, 840, 1.6), (6.9, 1170, 840, 1.6), (7.5, 1230, 800, 1.3), (10.2, 1230, 800, 1.3),
                    (10.8, 1215, 800, 1.25), (15.5, 1215, 800, 1.25)])

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.7, [57, 60, 64], 45), (2.7, 3.05, [50, 53, 57], 38), (3.05, 3.5, [53, 56, 60], 41),
        (3.5, 5.1, [55, 59, 62, 65], 43), (5.1, 7.2, [53, 57, 60, 64], 44), (7.2, 15.5, [60, 64, 67, 71], 48)])
    # frame 0: the lace hums under tension (R2: loud from 0.0 s, no fade-in)
    snd.add(snd.boing(180, 240, TWANG), 0.0, 0.10, 0.2)
    for i in range(3): snd.add(snd.tok(300 + 40 * i, 0.05), 0.02 + i * 0.08, 0.10, 0.2)
    snd.add(snd.boing(900, 160, 0.2), TWANG, 0.14, 0.3)                              # TWANG
    snd.add(snd.boing(160, 60, 0.3), BONK, 0.16, 0.35); snd.add(snd.tok(420, 0.07), BONK, 0.12, 0.35)   # BONK
    snd.add(snd.boing(500, 1100, 0.3), HOPB[0] + 0.03, 0.08, -0.2)
    snd.play(THEME, 1.0, 0.30, 0.10)
    snd.add(snd.boing(200, 260, 0.5), TRY2[0], 0.06, 0.2)
    for i in range(4): snd.add(snd.tok(600 - 60 * i, 0.05), TRY2[0] + 0.2 + i * 0.08, 0.05, 0.2)
    snd.add(snd.boing(700, 300, 0.3), TRY2[1] - 0.2, 0.05, 0.2)                       # sad slip
    snd.steps(WALK1[0] + 0.03, WALK1[1] - 0.03, math.pi / 6, 0.07, (700, 850), -0.2)
    snd.play([(76, 1), (72, 1), (69, 1.2)], SAD0 + 0.03, 0.22, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.03, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.15, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.28, 0.12, 0.2)
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.musicbox(PENTA[3 + i], 1.0, 3), LIT0 + i * 0.1, 0.05, 0.2)
    for i in range(4): snd.add(snd.musicbox(96 - (i % 2) * 3, 0.3, 10), MELT[0] + 0.3 + i * 0.12, 0.04, 0.4)   # drips
    snd.add(snd.boing(600, 250, 0.25), SLACK, 0.06, 0.4)                              # lace falls
    snd.add(snd.boing(380, 900, 0.4), FREEHOP[0], 0.08, 0.3)
    # joke: happy sigh -> smell cloud -> flame ducks -> deadpan -> blush squeak
    snd.add(snd.noise(0.5, 700, 300, lambda x: np.clip(x / 0.05, 0, 1) * np.exp(-x * 4)), SIGH[0], 0.10, 0.3)
    snd.add(snd.boing(260, 180, 0.6), CLOUD[0] + 0.1, 0.05, 0.1)
    snd.add(snd.boing(900, 300, 0.25), HIT, 0.08, -0.2); snd.add(snd.noise(0.3, 3000, 900, lambda x: np.exp(-x * 10)), HIT, 0.05, -0.2)
    snd.add(snd.tok(1200, 0.04), DEADBLINK, 0.07, -0.2)
    snd.add(snd.boing(900, 1500, 0.15), BLUSH[0] + 0.1, 0.05, 0.3); snd.add(snd.boing(1000, 1600, 0.12), BLUSH[0] + 0.3, 0.04, 0.3)
    # peak: three stomps, the city lights up
    for i, t0 in enumerate(STOMPS):
        snd.add(snd.boing(170, 55, 0.35), t0, 0.15, 0.3); snd.add(snd.tok(300, 0.08), t0, 0.1, 0.3)
        for j in range(5 + i * 2): snd.add(snd.musicbox(PENTA[(j * 2 + i) % 8 + 3], 0.9, 4), t0 + 0.12 + j * 0.07, 0.035, -0.6 + j * 0.15)
    snd.play(THEME_B, STOMPS[2] + 0.3, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    snd.add(snd.noise(1.0, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.33, 0.05, 0.4)
    # loop + teaser: the jar THUDs in
    snd.add(snd.boing(1300, 500, 0.2), JAR_IN[0], 0.07, 0.0)
    snd.add(snd.boing(160, 60, 0.3), JAR_IN[1], 0.15, 0.0); snd.add(snd.tok(380, 0.07), JAR_IN[1], 0.11, 0.0)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, 0.4); snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.04, 0.4)
    snd.ambience()
    snd.title_music()
