"""Episode 64 "A Hat Fell on Ranta"  (pays off ep63's loop teaser: the little blue wool hat)
Beat: frame 0 -> the frozen wool hat is ALREADY dropping onto Ranta's head (PLOMP at 0.05 s): stiff, icy, it covers his
      roof and smothers his light; he wiggles, hops, the hat pops off - TONK - and lands standing beside him, stiff as a
      board, shivering, face visible.  No on-screen text hook (test after 3 misses with text, ep60-62).
      -> Ranta steps back, then close, and stares. The hat tries to fold its top like a soft hat - CREAK - it cannot.
         Sad face. Ranta sad -> idea
      -> THE SHARE: flame to the hat, a spark jumps (ting-ting) -> FLOOF, the wool goes soft, bright and fluffy.
      -> JOKE (new): happy, it shakes off the melt water like a wet puppy... all the drops hit Ranta. Drips run down his
         glass, his tiny flame goes "fsss" with a puff of smoke. Deadpan blink at us. The hat giggles.
      -> PEAK (New Year's Eve): the hat crouches and its pom-pom shoots a glowing ball into the sky - whistle - BOOM,
         a big gold firework, then a pink and a blue one. Sparks fall; one floats into Ranta's flame -> 1.35 -> front, hops
      -> LOOP + TEASER: a frosty little snow boot drops onto Ranta's head exactly like frame 0 (PLOMP). "?"
RUNBOOK R1 (2026-12-31) = today's BIG CHANGE: NO STATIC END CARD. The story runs to the last frame; "Who is next?" sits
small over the last 2 s of moving footage. Only the 1 s Lanternfold ident follows.
Changes vs ep61-63: first image (a hat crashing ONTO Ranta, not a partner hanging / in a snowball / in an ice cage),
title form (sentence "A Hat Fell on Ranta"), peak (New Year fireworks; not a steam heart / grain snowfall / rings),
joke (wet-puppy shake soaks Ranta; not foggy glass / nori slap / sugar sneeze).
Refs: USE NEXT 1 (tiny joke), 2 (frame 0 readable at once, in motion + sound hit), 3 (loop), 5 (New Year season mixed in).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 64
EP_TITLE = "A Hat Fell on Ranta"
SYNOPSIS = "A frozen wool hat falls right on Ranta and covers his light. Ranta shares a spark, and the hat gets soft and warm. Then it shakes off the water... all over Ranta!"
STORY = 15.5
END_CARD = False                      # RUNBOOK R1 (2026-12-31)
DUR = STORY
CAPTION = None
END_TEXT = ("Who is next?",)
MOMENT = (4.9, 7.0, "Shake shake!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 5.6
EGG_POS = (1690, GROUND - 2)

def stars(): return base_stars(seed=564)

RX0, RXB, RX1 = 1120, 1070, 1140      # Ranta x: start, step back, close
HX = 1420                             # hat x when standing
HS = 1.45                             # hat scale
HEAD = 300                            # hat base above Ranta's feet while on his head

LAND = 0.12
WIGGLE = (0.4, 0.9)
POPHOP = (0.9, 1.25)
FLY = (0.95, 1.55)                    # hat flies off and lands at 1.55
STEPB = (1.6, 1.9)
WALK1 = (1.95, 2.35)
CREAK = (2.45, 2.85)
SAD0, IDEA0 = 2.95, 3.35
SHARE = 3.8
LIT0 = 4.0
FLOOF = 4.35
SHAKE = (5.0, 5.6)
SPLASH = 5.3
FSSS = 5.42
DEADBLINK = 6.05
GIGGLE = (6.3, 6.8)
CROUCH = (7.0, 7.3)
LAUNCH = (7.3, 8.1)
BURSTS = [(8.1, (1310, 330), 330, (255, 210, 110)), (8.5, (1060, 470), 220, (255, 140, 170)), (8.9, (1560, 450), 230, (130, 190, 255))]
DROP0, FWOOM = 9.7, 10.3
FRONT = 10.9
JOY = (11.2, 11.9)
BOOT_IN = (13.15, 13.4)
QPOP = 14.2

H_COLD, H_WARM = (165, 180, 206), (70, 120, 225)
C_COLD, C_WARM = (185, 198, 220), (110, 160, 240)
GOLD = (255, 210, 110)
rng = random.Random(64)
SPARKS = [(rng.uniform(0, 6.283), rng.uniform(0.6, 1.0), rng.uniform(0, 6.28)) for _ in range(40)]
DROPS = [(rng.uniform(-1, 1), rng.uniform(0.6, 1.2), rng.uniform(0, 1)) for _ in range(22)]
DRIPS = [(rng.uniform(-75, 75), rng.uniform(0, 0.6), rng.uniform(0.7, 1.3)) for _ in range(9)]
PUFFS = [(rng.uniform(-1, 1), rng.uniform(0.2, 1), rng.uniform(10, 22)) for _ in range(18)]

# ---------------------------------------------------------------- helpers
def walk_seg(st, t, t0, t1, x0, x1, rate=9, bob=12):
    k = seg(t, t0, t1)
    st["x"] = lerp(x0, x1, ease(k) * 0.4 + k * 0.6)
    st["walking"] = t0 < t < t1 - 0.05; st["walk"] = t * rate
    st["y"] = GROUND - abs(math.sin(t * rate)) * bob * st["walking"]
    st["lean"] = (0.10 if x1 > x0 else -0.06) if st["walking"] else 0.0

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

def draw_face(d, cx, cy, f, warm, t, sc=1.0):
    lx, ly = f["lx"] * 7 * sc, f["ly"] * 6 * sc
    bl = blink_at(t, [2.2, 7.6, 12.6])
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

# ---------------------------------------------------------------- the wool hat
def hat_state(t, rs):
    f = dict(eyes="closed", mouth="line", lx=0.0, ly=0.0, cheek=0.0)
    k = dict(x=HX, y=GROUND, rot=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), f=f, fold=0.0, fluff=0.0, on_head=False)
    if t < FLY[0]:                                     # on Ranta's head (frame 0: still dropping)
        k["on_head"] = True
        rsq = rs.get("squash", 1.0)
        k["x"] = rs["x"] + rs.get("lean", 0) * 60
        k["y"] = rs["y"] - HEAD * rsq - (120 * (1 - seg(t, 0, LAND)) ** 2 if t < LAND else 0)
        k["rot"] = rs.get("lean", 0) * -20
        f.update(eyes="closed", mouth="o" if t < 0.5 else "line")
        return k
    if t < FLY[1]:                                     # popped off: arc + spin
        kk = seg(t, *FLY)
        x0, y0 = RX0, GROUND - HEAD - 60
        k["x"] = lerp(x0, HX, kk); k["y"] = lerp(y0, GROUND, kk) - math.sin(kk * math.pi) * 330
        k["rot"] = -360 * ease(kk); f.update(eyes="closed", mouth="o"); return k
    kl = seg(t, FLY[1], FLY[1] + 0.5)                  # stiff wobble after the landing
    if kl < 1: k["rot"] = 9 * math.sin(kl * math.pi * 4) * (1 - kl)
    f.update(eyes="open", mouth="o", lx=-0.7)
    if t >= WALK1[1]: f.update(mouth="line")
    if CREAK[0] <= t < CREAK[1]:
        kk = seg(t, *CREAK); k["fold"] = 0.25 * math.sin(kk * math.pi); f.update(eyes="closed", mouth="line")
    if CREAK[1] <= t < SHARE: f.update(eyes="open", mouth="sad", ly=0.5)
    if SHARE <= t: f.update(eyes="open", mouth="o", ly=0.0, lx=-0.6)
    if t >= LIT0 + 0.3: k["shiver"] = 0.0; f.update(eyes="happy", mouth="grin", cheek=1.0)
    if t >= FLOOF:
        kk = seg(t, FLOOF, FLOOF + 0.4)
        k["fluff"] = 1.0
        k["sq"] = 1 + 0.16 * math.sin(kk * math.pi) * (1 - kk * 0.5)
        k["fold"] = 0.35 * ease(kk)                    # soft at last: the top flops over
    if SHAKE[0] <= t < SHAKE[1]:
        kk = seg(t, *SHAKE); k["rot"] = 16 * math.sin(kk * math.pi * 9) * math.sin(kk * math.pi)
        f.update(eyes="closed", mouth="grin")
    if SHAKE[1] <= t < GIGGLE[0]: f.update(eyes="open", mouth="o", lx=-1.0, cheek=1.0)
    if GIGGLE[0] <= t < GIGGLE[1]: k["rot"] = math.sin(t * 40) * 4; f.update(eyes="happy", mouth="grin", lx=-0.6)
    if CROUCH[0] <= t < LAUNCH[0]:
        k["sq"] = 1 - 0.14 * ease(seg(t, *CROUCH)); f.update(eyes="closed", mouth="line", ly=0.4)
    if LAUNCH[0] <= t < LAUNCH[0] + 0.3:
        kk = seg(t, LAUNCH[0], LAUNCH[0] + 0.3); k["sq"] = 0.86 + 0.26 * math.sin(kk * math.pi) + 0.14 * kk
    if LAUNCH[0] <= t < FRONT: f.update(eyes="open", mouth="o", lx=-0.2, ly=-1.0)
    if t >= BURSTS[0][0]: f.update(eyes="happy", mouth="grin", lx=0.0, ly=-0.8)
    for h0 in JOY:
        kk = hop_k(t, h0 + 0.1, h0 + 0.75)
        if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 70
    if t >= FRONT: f.update(ly=0.1, lx=-0.3, eyes="happy", mouth="grin")
    if t >= BOOT_IN[1] + 0.3: f.update(eyes="open", mouth="o", lx=-1.0, ly=-0.6)
    return k

SL = 640; OL, BL = SL // 2, 520                       # layer: hat base center at (OL, BL)

def hat_layer(t, k):
    warm = k["warm"]; s = HS
    lay = Image.new("RGBA", (SL, SL), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    O, B = OL, BL
    body = mix(H_COLD, H_WARM, warm); cuff = mix(C_COLD, C_WARM, warm)
    fl = k["fluff"]; fold = k["fold"]
    # dome (top part flops over to the side when soft)
    tipx = O + fold * 150 * s; tipy = B - 120 * s + fold * 60 * s
    dome = [(O - 84 * s, B - 40 * s)]
    for i in range(13):
        u = i / 12; a = math.pi * (1 - u)
        x = O + math.cos(a) * 84 * s; y = B - 40 * s - math.sin(a) * 85 * s
        x -= fold * 130 * s * math.sin(a) ** 4 * (1 if u > 0.3 else 0.4); y += fold * 50 * s * math.sin(a) ** 4
        if fl > 0: x += math.sin(i * 2.3 + t * 3) * 3 * fl; y += math.cos(i * 1.7 + t * 3) * 3 * fl
        dome.append((x, y))
    dome.append((O + 84 * s, B - 40 * s))
    d.polygon(dome, fill=body + (255,), outline=INK); d.line(dome + [dome[0]], fill=INK, width=int(7 * s), joint="curve")
    for j in range(4):                                  # knit ribs on the dome
        xx = O - 54 * s + j * 36 * s
        d.arc((xx - 14 * s, B - 150 * s, xx + 14 * s, B - 40 * s), 70, 110, fill=mix((60, 90, 170), (50, 95, 200), warm) + (200,), width=int(4 * s))
    # cuff
    d.rounded_rectangle((O - 92 * s, B - 50 * s, O + 92 * s, B), radius=int(16 * s), fill=cuff + (255,), outline=INK, width=int(7 * s))
    for j in range(7): d.line((O - 72 * s + j * 24 * s, B - 44 * s, O - 72 * s + j * 24 * s, B - 6 * s), fill=mix((150, 165, 190), (80, 130, 220), warm) + (255,), width=int(4 * s))
    # pom-pom
    px, py = dome[7] if fold > 0.01 else (O, B - 125 * s)
    pr = (26 + 6 * fl) * s
    d.ellipse((px - pr, py - pr - 8 * s, px + pr, py + pr - 8 * s), fill=mix((225, 230, 240), (255, 250, 240), warm) + (255,), outline=INK, width=int(6 * s))
    if fl > 0:
        for j in range(8):
            a = j / 8 * 6.283
            d.ellipse((px + math.cos(a) * pr - 6, py - 8 * s + math.sin(a) * pr - 6, px + math.cos(a) * pr + 6, py - 8 * s + math.sin(a) * pr + 6), fill=(255, 250, 240, 255))
    # frost + icicles while cold
    if warm < 0.95:
        fa = int(235 * (1 - warm))
        for j in range(6):
            x = O - 75 * s + j * 30 * s; y = B
            d.polygon([(x - 6 * s, y), (x + 6 * s, y), (x, y + (16 + 9 * (j % 2)) * s)], fill=(215, 238, 255, fa))
        d.arc((O - 80 * s, B - 160 * s, O + 80 * s, B - 60 * s), 200, 340, fill=(235, 248, 255, fa), width=int(7 * s))
        for j in range(5):
            sx = O - 60 * s + j * 30 * s; sy = B - 70 * s - (j % 3) * 22 * s
            d.line((sx - 6, sy, sx + 6, sy), fill=(255, 255, 255, fa), width=3); d.line((sx, sy - 6, sx, sy + 6), fill=(255, 255, 255, fa), width=3)
    draw_face(d, O, B - 88 * s, k["f"], warm, t, sc=0.62 * s)
    return lay

def place_hat(frame, t, k):
    lay = hat_layer(t, k)
    sv = 2.4 * k["shiver"] * math.sin(t * 60) * (not k["on_head"])
    S = SL; ox, oy = OL, BL; sq = k["sq"]
    if abs(sq - 1) > 0.005:
        nh = int(S * sq); nw = int(S * (2 - sq) ** 0.5)
        lay = lay.resize((nw, nh), Image.BICUBIC); ox, oy = OL * nw / S, BL * nh / S
    if abs(k["rot"]) > 0.01: lay = lay.rotate(k["rot"], resample=Image.BICUBIC, center=(ox, oy - 90 * HS))
    if k["warm"] > 0.05: add_glow(frame, k["x"], k["y"] - 120, 260, (255, 200, 160), 0.3 * k["warm"])
    paste(frame, lay, k["x"] - ox + sv, k["y"] - oy)

# ---------------------------------------------------------------- teaser: snow boot (upside down on his head)
def boot_y(t, rs):
    if t < BOOT_IN[0]: return None
    rsq = rs.get("squash", 1.0); base = rs["y"] - 310 * rsq
    if t < BOOT_IN[1]: return base - 700 * (1 - seg(t, *BOOT_IN)) ** 2
    return base

def draw_boot(frame, t, rs):
    y = boot_y(t, rs)
    if y is None: return
    x = rs["x"]; d = ImageDraw.Draw(frame, "RGBA")
    BR = (150, 120, 105)
    d.rounded_rectangle((x - 70, y - 270, x + 70, y - 40), radius=26, fill=BR + (255,), outline=INK, width=8)      # shaft
    d.rounded_rectangle((x - 70, y - 330, x + 175, y - 230), radius=44, fill=BR + (255,), outline=INK, width=8)    # foot (up)
    d.rounded_rectangle((x - 66, y - 336, x + 170, y - 312), radius=12, fill=(90, 72, 70, 255), outline=INK, width=6)  # sole
    d.rounded_rectangle((x - 86, y - 60, x + 86, y + 6), radius=30, fill=(244, 244, 252, 255), outline=INK, width=8)   # fluffy cuff
    for j in range(4):
        d.ellipse((x - 74 + j * 46, y - 70, x - 34 + j * 46, y - 40), fill=(255, 255, 255, 255))
    for sd in (-1, 1): d.arc((x + sd * 28 - 12, y - 170, x + sd * 28 + 12, y - 150), 20, 160, fill=INK, width=6)  # sleepy cold eyes
    d.line((x - 10, y - 128, x + 10, y - 128), fill=INK, width=5)
    for j in range(4):
        xx = x - 55 + j * 36
        d.polygon([(xx - 6, y + 4), (xx + 6, y + 4), (xx, y + 22)], fill=(215, 238, 255, 230))
    if t >= QPOP:
        kk = ease_out(seg(t, QPOP, QPOP + 0.3))
        d.text((x + 150, y - 470), "?", font=font(FONT_BLACK, int(120 * kk) + 4), fill=(255, 214, 140, int(255 * kk)))

# ---------------------------------------------------------------- water shake + drips + smoke
def draw_shake_drops(frame, t, rs):
    if not (SHAKE[0] + 0.05 <= t < SPLASH + 0.25): return
    d = ImageDraw.Draw(frame, "RGBA")
    for (u, v, ph) in DROPS:
        t0 = SHAKE[0] + 0.05 + ph * 0.2
        if t < t0: continue
        kk = clamp((t - t0) / (SPLASH + 0.05 - t0))
        x0, y0 = HX + u * 70, GROUND - 160 - v * 60
        ex, ey = rs["x"] + u * 80, GROUND - 300 - v * 90
        x = lerp(x0, ex, kk); y = lerp(y0, ey, kk) - math.sin(kk * math.pi) * 120 * v
        if kk >= 1: continue
        d.ellipse((x - 10, y - 13, x + 10, y + 13), fill=(160, 210, 255, 235), outline=(90, 140, 210, 255), width=3)

def draw_drips(frame, t, rs):
    if not (SPLASH <= t < GIGGLE[1] + 0.4): return
    d = ImageDraw.Draw(frame, "RGBA"); fa = 1 - seg(t, GIGGLE[0], GIGGLE[1] + 0.4)
    x0, y0 = rs["x"], rs["y"]
    for (dx, ph, sp) in DRIPS:
        kk = clamp((t - SPLASH - ph * 0.3) * 0.35 * sp)
        y = y0 - 370 + kk * 250
        d.ellipse((x0 + dx - 8, y - 11, x0 + dx + 8, y + 11), fill=(170, 220, 255, int(230 * fa)), outline=(90, 140, 210, int(255 * fa)), width=3)
        d.line((x0 + dx, y - 11, x0 + dx, y - 11 - 40 * kk), fill=(190, 230, 255, int(140 * fa)), width=5)
    if SPLASH <= t < SPLASH + 0.3:                       # splash burst on the glass
        kk = seg(t, SPLASH, SPLASH + 0.3)
        for j in range(10):
            a = -math.pi + j / 9 * math.pi; r = 60 + 90 * kk
            d.ellipse((x0 + math.cos(a) * r - 7, y0 - 330 + math.sin(a) * r * 0.6 - 7, x0 + math.cos(a) * r + 7, y0 - 330 + math.sin(a) * r * 0.6 + 7), fill=(170, 220, 255, int(230 * (1 - kk))))

def draw_smoke(frame, t, rs):
    if not (FSSS <= t < FSSS + 1.2): return
    d = ImageDraw.Draw(frame, "RGBA"); kk = seg(t, FSSS, FSSS + 1.2)
    fx, fy = flame_tip(rs)
    for j in range(3):
        k2 = clamp(kk * 1.3 - j * 0.15)
        x = fx + math.sin(k2 * 6 + j) * 18; y = fy - 20 - k2 * 160 - j * 30; r = 14 + 22 * k2
        d.ellipse((x - r, y - r, x + r, y + r), fill=(175, 170, 185, int(190 * (1 - k2))))

# ---------------------------------------------------------------- New Year fireworks
def launch_xy(t):
    k = seg(t, *LAUNCH); c = BURSTS[0][1]
    x0, y0 = HX, GROUND - 330
    return lerp(x0, c[0], k) + math.sin(k * 14) * 10 * (1 - k), lerp(y0, c[1], ease_out(k))

def draw_fireworks(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    if LAUNCH[0] <= t < LAUNCH[1]:
        k = seg(t, *LAUNCH)
        for j in range(10):                               # sparkle trail
            tj = max(LAUNCH[0], t - j * 0.035)
            x, y = launch_xy(tj)
            r = 12 - j
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 230, 170, int(255 * (1 - j / 10))))
        x, y = launch_xy(t); add_glow(frame, x, y, 110, GOLD, 0.9); d = ImageDraw.Draw(frame, "RGBA")
    for (t0, c, R, col) in BURSTS:
        if not (t0 <= t < t0 + 3.4): continue
        kk = seg(t, t0, t0 + 3.4)
        if t < t0 + 0.4:
            add_glow(frame, c[0], c[1], R * 1.6, (255, 240, 210), 0.8 * (1 - seg(t, t0, t0 + 0.4))); d = ImageDraw.Draw(frame, "RGBA")
        burst = ease_out(seg(t, t0, t0 + 0.7)); g = max(0.0, t - t0 - 0.3) ** 2 * 60
        fa = 1 - ease(seg(t, t0 + 1.6, t0 + 3.4))
        for (a, sp, ph) in SPARKS:
            r = R * sp * burst
            x = c[0] + math.cos(a) * r; y = c[1] + math.sin(a) * r + g
            r0 = R * sp * max(0, burst - 0.25)
            x0 = c[0] + math.cos(a) * r0; y0 = c[1] + math.sin(a) * r0 + g * 0.8
            tw = 0.6 + 0.4 * math.sin(t * 14 + ph)
            ccol = mix(col, (255, 255, 255), 0.3 * tw)
            if burst < 1: d.line((x0, y0, x, y), fill=ccol + (int(200 * fa),), width=6)
            s = 7 * tw + 2
            d.polygon(star_poly(x, y, s, ph + t * 2), fill=ccol + (int(255 * fa),))

def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX1, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    x0, y0 = BURSTS[0][1][0] - 80, BURSTS[0][1][1] + 260
    return lerp(x0, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(y0, ey, k)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    cy = GROUND - 330
    if t < LAND:
        st.update(mouth="o", flame=0.45, lookx=0.0, looky=-0.9)
    elif t < WIGGLE[0]:
        k = seg(t, LAND, WIGGLE[0])
        st.update(mouth="o", flame=0.45, squash=1 - 0.16 * math.sin(k * math.pi), looky=-0.9)
    elif t < POPHOP[0]:
        k = seg(t, *WIGGLE)
        st.update(mouth="line", flame=0.45, lean=0.09 * math.sin(k * math.pi * 6), looky=-0.8)
    elif t < POPHOP[1]:
        k = seg(t, *POPHOP)
        st.update(mouth="o", y=GROUND - math.sin(k * math.pi) * 90, squash=1 + 0.12 * math.sin(k * math.pi * 2),
                  flame=0.45 + 1.1 * math.sin(k * math.pi * 0.5) if k < 0.5 else 1.0 + 0.55 * math.sin(k * math.pi), looky=-0.6)
    elif t < STEPB[0]:
        st.update(mouth="o", flame=1.0); look_at(st, lerp(RX0, HX, seg(t, *FLY)), GROUND - 300)
    elif t < STEPB[1]:
        k = seg(t, *STEPB)
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 60, flame=1.0 + 0.5 * math.sin(k * math.pi),
                  squash=1 + 0.1 * math.sin(k * math.pi * 2)); look_at(st, HX, cy)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, HX, cy)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=8, bob=8); st["mouth"] = "line"; look_at(st, HX, cy)
    elif t < SAD0:
        st.update(x=RX1, mouth="line"); look_at(st, HX, cy - 60)
        if CREAK[0] <= t < CREAK[1]: st["mouth"] = "o"
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.3))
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
        elif t < SPLASH:                                # THE SHARE ... floof ... shake
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.2, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.7))),
                      mouth="smile", flame=max(0.32, base_fl), glassb=gb); look_at(st, HX, cy)
            if t >= LIT0: st["mouth"] = "grin"
            kk = hop(st, t, FLOOF, 0.35, 40, 0.1)
            if t >= SHAKE[0] + 0.1: st["mouth"] = "o"
        elif t < GIGGLE[0]:                             # soaked: drips, fsss, deadpan
            k = seg(t, SPLASH, SPLASH + 0.25)
            st.update(flame=0.32, glassb=0.72, mouth="line", x=lerp(RX1, RX1 - 12, ease_out(k)), squash=1 - 0.08 * math.sin(k * math.pi))
            look_at(st, HX, cy)
            if t >= FSSS + 0.2: st.update(lookx=0.0, looky=0.15)
            if DEADBLINK <= t < DEADBLINK + 0.15: st["blink"] = 1.0
        elif t < DROP0:
            st.update(x=RX1 - 12, flame=0.32, glassb=0.72, mouth="smile"); look_at(st, HX, cy)
            if t >= CROUCH[0]: st["mouth"] = "o"
            if t >= LAUNCH[0]:
                x, y = launch_xy(min(t, LAUNCH[1] - 0.01)) if t < LAUNCH[1] else BURSTS[0][1]; look_at(st, x, y + 300)
            if t >= BURSTS[0][0]: st["mouth"] = "grin"
            kk = hop(st, t, BURSTS[0][0] + 0.05, 0.35, 40, 0.1)
            if kk is not None: st["flame"] = 0.32 + 0.4 * math.sin(kk * math.pi)
        elif t < FWOOM:
            st.update(x=RX1 - 12, flame=0.32, glassb=0.72, mouth="o")
            lx, ly = drop_xy(t); look_at(st, lx, ly)
            if t > FWOOM - 0.2: st.update(mouth="line", blink=1.0)
        else:
            k = seg(t, FWOOM, FWOOM + 0.6)
            st.update(x=RX1 - 12, mouth="o", flame=1.35 + 0.35 * math.sin(k * math.pi), glassb=lerp(0.72, 1.1, ease(k)),
                      y=GROUND - math.sin(k * math.pi) * 60 * (k < 1), lookx=0.0, looky=-0.8)
            if t > FWOOM + 0.4: st["mouth"] = "grin"
        if t >= FRONT:
            k = ease(seg(t, FRONT, FRONT + 0.3))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1, y=GROUND)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.65, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if t >= BOOT_IN[1]:                          # loop: the boot covers him like frame 0
                k = seg(t, BOOT_IN[1], BOOT_IN[1] + 0.3)
                st.update(mouth="o", flame=0.6, looky=-0.9, lookx=0.0, squash=1 - 0.16 * math.sin(k * math.pi) * (k < 1))
                if t >= BOOT_IN[1] + 0.6: st.update(lookx=0.6, looky=-0.5, mouth="line")
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- scene
def draw_scene(frame, t, rs):
    draw_fireworks(frame, t)
    k = hat_state(t, rs)
    if not k["on_head"]: place_hat(frame, t, k)
    draw_puffs(frame, t, HX, FLY[1], 0.7)
    draw_puffs(frame, t, RX0, LAND, 0.5)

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

def draw_front(frame, t, rs):
    k = hat_state(t, rs)
    if k["on_head"]: place_hat(frame, t, k)
    draw_boot(frame, t, rs)
    draw_shake_drops(frame, t, rs)
    draw_drips(frame, t, rs)
    draw_smoke(frame, t, rs)
    d = ImageDraw.Draw(frame, "RGBA")
    if LAND - 0.1 <= t < LAND + 0.3: bump_mark(d, rs["x"], rs["y"] - 470, seg(t, LAND - 0.1, LAND + 0.3), 1.2)
    if FLY[1] <= t < FLY[1] + 0.35: bump_mark(d, HX, GROUND - 40, seg(t, FLY[1], FLY[1] + 0.35), 1.0)
    if BOOT_IN[1] <= t < BOOT_IN[1] + 0.35: bump_mark(d, rs["x"], rs["y"] - 470, seg(t, BOOT_IN[1], BOOT_IN[1] + 0.35), 1.2)
    if CREAK[0] <= t < CREAK[1]:                       # creak lines at the stiff top
        kk = seg(t, *CREAK)
        for j in range(3):
            x = HX + 60 + j * 26; y = GROUND - 330 - j * 18
            d.line((x, y, x + 22, y - 10), fill=(230, 240, 255, int(230 * math.sin(kk * math.pi))), width=6)
    if SHARE - 0.15 <= t < SHARE + 0.5:                # THE SHARE: a spark jumps to the hat
        fx, fy = flame_tip(rs); ex, ey = HX, GROUND - 200
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.5)))
        kk = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < kk < 1:
            x = lerp(fx, ex, kk); y = lerp(fy, ey, kk) - math.sin(kk * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if FLOOF <= t < FLOOF + 0.5:                        # floof: little wool puffs
        kk = seg(t, FLOOF, FLOOF + 0.5); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(10):
            a = j / 10 * 6.283; r = 140 + 110 * ease_out(kk)
            x = HX + math.cos(a) * r; y = GROUND - 150 + math.sin(a) * r * 0.7
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 250, 240, int(230 * (1 - kk))))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.3)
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
SHAKES = [0.0, FLY[1], SPLASH, BURSTS[0][0], BOOT_IN[1]]

def _cam(t, ks):
    cx, cy, z = keyframes(t, ks)
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 7
    return cx, cy, z

def camera(t):
    return _cam(t, [(0.0, 1250, 860, 1.5), (1.0, 1250, 860, 1.5), (1.6, 1310, 880, 1.4), (4.8, 1310, 880, 1.4),
                    (5.1, 1290, 900, 1.6), (6.9, 1290, 900, 1.6), (7.5, 1310, 720, 1.0), (10.4, 1310, 720, 1.0),
                    (11.0, 1300, 880, 1.3), (13.0, 1300, 880, 1.3), (13.4, 1240, 860, 1.45), (15.5, 1240, 860, 1.45)])

def camera_v(t):
    return _cam(t, [(0.0, 1130, 830, 1.75), (0.9, 1130, 830, 1.75), (1.6, 1275, 860, 1.45), (4.8, 1275, 860, 1.45),
                    (5.15, 1250, 880, 1.48), (6.9, 1250, 880, 1.48), (7.6, 1290, 700, 0.88), (10.4, 1290, 700, 0.88),
                    (11.0, 1275, 860, 1.42), (13.0, 1275, 860, 1.42), (13.35, 1240, 830, 1.45), (15.5, 1240, 830, 1.45)])

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.95, [57, 60, 64], 45), (2.95, 3.35, [50, 53, 57], 38), (3.35, 3.8, [53, 56, 60], 41),
        (3.8, 5.0, [55, 59, 62, 65], 43), (5.0, 7.0, [53, 57, 60, 64], 44), (7.0, 12.0, [60, 64, 67, 71], 48)])
    def plomp(t0, g=0.17):   # frame-0 hit (R2: >= -16 dB inside 0.3 s, no fade-in)
        snd.add(snd.boing(240, 80, 0.3), t0, g, 0.0); snd.add(snd.tok(360, 0.08), t0, g * 0.8, 0.0)
        snd.add(snd.noise(0.3, 900, 400, lambda x: np.clip(x / 0.004, 0, 1) * np.exp(-x * 14)), t0, g * 0.6, 0.0)
    snd.add(snd.boing(1300, 500, 0.12), 0.0, 0.07, 0.1)   # whoosh-in, already falling
    plomp(LAND - 0.05)
    for i in range(5): snd.add(snd.tok(700 + 60 * (i % 2), 0.04), WIGGLE[0] + i * 0.1, 0.05, (-1) ** i * 0.2)
    snd.add(snd.boing(500, 1100, 0.3), POPHOP[0] + 0.03, 0.08, -0.2)
    snd.add(snd.boing(300, 1300, 0.2), FLY[0], 0.07, 0.3)
    snd.add(snd.boing(160, 60, 0.3), FLY[1], 0.13, 0.3); snd.add(snd.tok(520, 0.06), FLY[1], 0.09, 0.3)
    snd.play(THEME, 1.6, 0.30, 0.10)
    snd.add(snd.boing(500, 1100, 0.3), STEPB[0] + 0.03, 0.06, -0.2)
    snd.steps(WALK1[0] + 0.03, WALK1[1] - 0.03, math.pi / 6, 0.07, (700, 850), -0.2)
    for i in range(4): snd.add(snd.tok(260 + 30 * i, 0.07), CREAK[0] + i * 0.09, 0.06, 0.3)   # creak
    snd.play([(76, 1), (72, 1), (69, 1.2)], SAD0 + 0.03, 0.22, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.03, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.15, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.28, 0.12, 0.2)
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.musicbox(PENTA[3 + i], 1.0, 3), LIT0 + i * 0.1, 0.05, 0.2)
    snd.add(snd.noise(0.45, 500, 1800, lambda x: np.clip(x / 0.05, 0, 1) * np.exp(-x * 6)), FLOOF, 0.09, 0.3)   # FLOOF
    snd.add(snd.boing(300, 700, 0.3), FLOOF, 0.07, 0.3)
    # wet-puppy shake -> splash -> fsss -> deadpan
    for i in range(9): snd.add(snd.noise(0.06, 3000, 2000, lambda x: np.exp(-x * 40)), SHAKE[0] + i * 0.065, 0.05, (-1) ** i * 0.3)
    snd.add(snd.noise(0.35, 2500, 900, lambda x: np.clip(x / 0.01, 0, 1) * np.exp(-x * 9)), SPLASH, 0.12, -0.1)
    for i in range(4): snd.add(snd.musicbox(96 - i * 2, 0.2, 12), SPLASH + 0.05 + i * 0.06, 0.04, -0.2)
    snd.add(snd.noise(0.7, 5000, 8000, lambda x: np.clip(x / 0.03, 0, 1) * np.exp(-x * 4) * 0.6), FSSS, 0.07, -0.1)   # fsss
    snd.add(snd.tok(1200, 0.04), DEADBLINK, 0.06, -0.2)
    for i, m in enumerate([84, 88, 84, 88, 91]): snd.add(snd.musicbox(m, 0.3, 8), GIGGLE[0] + 0.1 + i * 0.09, 0.05, 0.3)
    # peak: crouch, whistle up, BOOM x3, sparkles
    snd.add(snd.boing(500, 250, 0.3), CROUCH[0], 0.05, 0.3)
    snd.add(snd.boing(500, 2200, LAUNCH[1] - LAUNCH[0]), LAUNCH[0], 0.06, 0.2)
    for (t0, c, R, col) in BURSTS:
        g = 0.13 if t0 == BURSTS[0][0] else 0.08
        snd.add(snd.boing(180, 55, 0.5), t0, g, (c[0] - 1300) / 600)
        snd.add(snd.noise(1.4, 4000, 7000, lambda x: np.exp(-x * 2.5)), t0 + 0.02, g * 0.55, (c[0] - 1300) / 600)
        for i in range(6): snd.add(snd.musicbox(PENTA[(i * 3) % 8 + 3], 0.8, 4), t0 + 0.25 + i * 0.13, 0.03, -0.6 + i * 0.2)
    snd.play(THEME_B, BURSTS[0][0] + 0.2, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    snd.add(snd.noise(1.0, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.33, 0.05, 0.4)
    # loop + teaser: the boot drops just like frame 0
    snd.add(snd.boing(1300, 500, 0.15), BOOT_IN[0], 0.07, 0.1)
    plomp(BOOT_IN[1] - 0.03, 0.15)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, 0.4); snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.04, 0.4)
    snd.ambience()
    snd.title_music()
