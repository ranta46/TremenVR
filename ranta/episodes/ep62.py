"""Episode 62 "Who Is in the Snowball?"  (pays off ep61's A/B teaser: B = rice ball)
Beat: frame 0 -> a big snowball CRASHES down right next to Ranta (THUD, snow puffs) - a little rice ball's face peeks out
      of a hole in front, wiggling.  On-screen hook: "Who is in the snowball?"  Ranta hops back.
      -> Ranta steps close and stares. The snowball wiggles again; the face droops. Ranta sad -> idea
      -> THE SHARE: flame to the snowball, a spark jumps (ting-ting) -> the snow melts away, a warm white rice ball with
         pink cheeks and a nori belt hops out
      -> JOKE (new): it shakes off the snow like a puppy - its nori belt pops off and slaps onto Ranta's face (SLAP).
         Only his flame sticks out. The nori slowly slides down: deadpan blink at us. He hops, the nori flies back.
      -> PEAK (new): three hops, each higher, each leaves a gold ring of light on the roof; on the 3rd it pops up high and
         grains of rice burst into a slow snowfall of tiny lights; one floats down into Ranta's flame -> 1.35 -> front, hops
      -> LOOP + TEASER (new end): another snowball rolls in and THUDs down beside them, exactly like frame 0 - a red thermos
         cap sticks out of it. Ranta hops back (same as frame 0). "?" -> the short loops into its own start.
Changes vs ep59-61: first image (a crashing snowball with a face peeking out; not ice puddle / pole / ice cage),
title form ("Who Is in the X?" question), peak (rings of light + rice-light snowfall; not steam rings / sprinkles / firework),
joke (nori slap over his face; not sugar sneeze / landing on his head).
BIG CHANGE (2026-12-29): A/B vote teaser dropped -> stand-alone episode with a LOOP ending that is itself the next-episode
teaser (the 12-09..12-22 IG breakout form ep50/51/53 used loops; A/B era ep59-61 IG 1,151 / 138 / 106). Story 15.5 s
(13 s ep61 had IG skip 49.5% / avg 5.2 s vs 18 s ep60 38.9% / 7.1 s).
Refs: USE NEXT 1 (tiny joke: nori slap + deadpan), 2 (frame 0: crashing + trapped, face visible), 4 (loop ending).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 62
EP_TITLE = "Who Is in the Snowball?"
SYNOPSIS = "A big snowball crashes down next to Ranta, and someone small is inside. Ranta shares a spark, and a little rice ball hops out. Then its nori lands right on his face!"
STORY = 15.5
DUR = STORY + TITLE_LEN
CAPTION = "Who is in the snowball?"
END_NOTE = "Who is next? Follow to find out"
MOMENT = (4.6, 7.4, "Nori slap!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 6.0
EGG_POS = (1760, GROUND - 2)

def stars(): return base_stars(seed=562)

BX = 1440                          # rice ball / snowball x
SR = 178                           # snowball radius
RX0, RXB, RX1 = 1120, 1050, 1165
S2X0, S2X = 2150, 1645             # 2nd snowball (thermos) roll in
BURST = (BX, GROUND - 640)

LAND = 0.0
TUG = 0.1
DODGE = (0.2, 0.65)
WALK1 = (0.9, 1.3)
TUG2 = (1.5, 1.95)
SAD0, IDEA0 = 2.05, 2.5
SHARE = 3.0
LIT0 = 3.2
MELT = (3.3, 4.1)
HOPOUT = (4.15, 4.6)
SHAKE_R = (4.65, 5.05)
NORI_FLY = (5.0, 5.28)
DEAD0, DEAD1 = 5.9, 6.45           # nori slides down -> eyes show
DEADBLINK = 6.2
UNSTICK = (6.6, 7.0)
NORI_BACK = (6.75, 7.1)
GIGGLE = (7.1, 7.6)
HOPS = [(7.85, 0.55, 110), (8.45, 0.6, 190), (9.1, 0.75, 470)]
BOOM = 9.47
DROP0, FWOOM = 10.5, 11.1
FRONT = 11.45
JOY = (11.75, 12.4)
ROLL = (13.3, 13.85)
S2THUD = 13.85
S2HOP = (13.9, 14.35)
QPOP = 14.55

RICE_C, RICE_W = (170, 185, 210), (252, 250, 244)
NORI = (34, 52, 44)
GOLD = (255, 210, 110)
rng = random.Random(62)
GRAINS = [(rng.uniform(0, 6.283), rng.uniform(0.45, 1.0), rng.uniform(-1, 1)) for _ in range(40)]
LIGHTS = [(rng.uniform(-520, 520), rng.uniform(0, 1), rng.uniform(4, 9), rng.uniform(0, 6.28)) for _ in range(70)]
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
def warm_of(t): return ease(seg(t, LIT0, LIT0 + 0.8)) if t >= SHARE else 0.0

def transform(lay, O, B, sq, rot):
    S = lay.width; ox, oy = O, B
    if abs(sq - 1) > 0.005:
        nh = int(S * sq); nw = int(S * (2 - sq) ** 0.5)
        lay = lay.resize((nw, nh), Image.BICUBIC); ox, oy = O * nw / S, B * nh / S
    if abs(rot) > 0.01:
        big = Image.new("RGBA", (lay.width * 2, lay.height * 2), (0, 0, 0, 0))
        big.paste(lay, (int(lay.width - ox), int(lay.height - oy)))
        big = big.rotate(rot, resample=Image.BICUBIC, center=(lay.width, lay.height))
        ox, oy = lay.width, lay.height; lay = big
    return lay, ox, oy

# ---------------------------------------------------------------- rice ball
def rice_state(t):
    f = dict(eyes="open", mouth="o", lx=-0.6, ly=0.0, cheek=0.0)
    k = dict(x=BX, y=GROUND + sb_drop(t)[0], rot=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), f=f, nori=True)
    push = 0.0
    if t < 0.3: push = math.sin(seg(t, 0, 0.3) * math.pi)
    if TUG2[0] <= t < TUG2[1]: push = 0.8 * math.sin(seg(t, *TUG2) * math.pi * 2)
    k["rot"] = 7 * push
    f.update(eyes="closed" if abs(push) > 0.3 else "open", mouth="line" if abs(push) > 0.3 else "o")
    if TUG2[1] <= t < SHARE: f.update(mouth="sad", ly=0.4)
    if t >= SHARE: f.update(mouth="o", lx=-0.6, ly=-0.2)
    if t >= LIT0 + 0.3: f.update(eyes="happy", mouth="grin", cheek=1.0); k["shiver"] = 0.0
    if t >= MELT[0]: k["shiver"] = 0.0
    kk = hop_k(t, HOPOUT[0], HOPOUT[1])
    if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 80; k["sq"] = 1 + 0.1 * math.sin(kk * math.pi * 2)
    if SHAKE_R[0] <= t < SHAKE_R[1]:
        k["rot"] = math.sin(t * 55) * 12; f.update(eyes="closed", mouth="grin", cheek=1.0)
    if t >= NORI_FLY[0] and t < NORI_BACK[1]: k["nori"] = False
    if SHAKE_R[1] <= t < GIGGLE[0]: f.update(eyes="open", mouth="o", lx=-1.0, cheek=1.0)
    if GIGGLE[0] <= t < GIGGLE[1]: k["rot"] = math.sin(t * 40) * 4; f.update(eyes="happy", mouth="grin", lx=-0.6)
    for (h0, hd, hh) in HOPS:
        kk = hop_k(t, h0, h0 + hd)
        if kk is not None:
            k["y"] = GROUND - math.sin(kk * math.pi) * hh; k["sq"] = 1 + 0.12 * math.sin(kk * math.pi * 2)
            f.update(eyes="happy", mouth="grin", lx=0.0, ly=-0.5)
    if BOOM <= t < FRONT: f.update(eyes="happy", mouth="grin", lx=0.0, ly=-0.8)
    for h0 in JOY:
        kk = hop_k(t, h0, h0 + 0.65)
        if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 60
    if t >= FRONT: f.update(ly=0.1, lx=-0.3)
    if t >= S2THUD: f.update(eyes="open", mouth="o", lx=1.0, ly=0.1)
    kk = hop_k(t, S2HOP[0], S2HOP[1])
    if kk is not None: k["y"] = GROUND - math.sin(kk * math.pi) * 50
    return k

def draw_face(d, cx, cy, f, warm, t, sc=1.0):
    lx, ly = f["lx"] * 7 * sc, f["ly"] * 6 * sc
    bl = blink_at(t, [3.7, 8.2, 12.9])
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

def rice_poly(O, B, s=1.0):
    """rounded triangle (onigiri), bottom center at (O, B)"""
    pts = []
    corners = [(O, B - 250 * s), (O + 132 * s, B - 8 * s), (O - 132 * s, B - 8 * s)]
    cx = sum(p[0] for p in corners) / 3; cy = sum(p[1] for p in corners) / 3
    r = 46 * s
    for i, (px, py) in enumerate(corners):
        a0 = math.atan2(py - cy, px - cx)
        ix, iy = px + (cx - px) * 0.30, py + (cy - py) * 0.30
        for j in range(9):
            a = a0 - 1.05 + 2.1 * j / 8
            pts.append((ix + math.cos(a) * r * 1.35, iy + math.sin(a) * r * 1.35))
    return pts

def rice_layer(t, k):
    warm = k["warm"]
    S = 420; O = S // 2; B = S - 30
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    body = mix(RICE_C, RICE_W, warm)
    pts = rice_poly(O, B)
    d.polygon(pts, fill=body + (255,)); d.line(pts + [pts[0]], fill=INK, width=8, joint="curve")
    for j in range(7):                                         # rice grain texture
        gx = O - 60 + (j * 37) % 120; gy = B - 190 + (j * 53) % 90
        d.ellipse((gx - 7, gy - 4, gx + 7, gy + 4), fill=mix(body, (200, 200, 210), 0.35) + (200,))
    d.ellipse((O - 30, B - 214, O - 8, B - 196), fill=(255, 255, 255, int(140 + 100 * warm)))
    if k["nori"]:
        d.rounded_rectangle((O - 70, B - 92, O + 70, B - 2), radius=8, fill=NORI + (255,), outline=INK, width=7)
        d.line((O - 50, B - 80, O - 50, B - 14), fill=(60, 86, 70, 255), width=4)
    if warm < 0.95:
        fa = int(220 * (1 - warm))
        for j in range(4):
            x = O - 45 + j * 30; y = B - 96
            d.polygon([(x - 6, y), (x + 6, y), (x, y + 16 + 8 * (j % 2))], fill=(215, 238, 255, fa))
    draw_face(d, O, B - 140, k["f"], warm, t, sc=0.8)
    return transform(lay, O, B, k["sq"], k["rot"])

def place_rice(frame, t, k):
    lay, ox, oy = rice_layer(t, k)
    sv = 2.0 * k["shiver"] * math.sin(t * 60)
    if k["warm"] > 0.05:
        add_glow(frame, k["x"], k["y"] - 130, 240, (255, 220, 170), 0.30 * k["warm"])
    paste(frame, lay, k["x"] - ox + sv, k["y"] - oy)

# ---------------------------------------------------------------- snowballs
def snowball_layer(R, hole=None, rot=0.0, alpha=1.0, cap=False):
    S = int(R * 2 + 120); O = S // 2
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    a = int(255 * alpha)
    d.ellipse((O - R, O - R, O + R, O + R), fill=(232, 240, 252, a), outline=(110, 140, 190, a), width=8)
    d.chord((O - R + 10, O - R * 0.2, O + R - 10, O + R - 8), 20, 160, fill=(200, 214, 238, int(a * 0.8)))
    d.ellipse((O - R * 0.55, O - R * 0.75, O - R * 0.15, O - R * 0.45), fill=(255, 255, 255, int(a * 0.9)))
    for j in range(5):
        x = O - R * 0.6 + j * R * 0.3; y = O + R * 0.15 + (j % 2) * 30
        d.ellipse((x - 8, y - 6, x + 8, y + 6), fill=(190, 206, 232, int(a * 0.8)))
    if hole:
        hx, hy, hw, hh = hole
        dd = ImageDraw.Draw(lay)                                 # cut a real hole (alpha 0)
        dd.ellipse((O + hx - hw, O + hy - hh, O + hx + hw, O + hy + hh), fill=(0, 0, 0, 0))
        d.arc((O + hx - hw - 4, O + hy - hh - 4, O + hx + hw + 4, O + hy + hh + 4), 180, 360, fill=(150, 170, 210, a), width=8)
        d.arc((O + hx - hw - 4, O + hy - hh - 4, O + hx + hw + 4, O + hy + hh + 4), 0, 180, fill=(255, 255, 255, a), width=6)
    if cap:                                                     # thermos cap peeking out of the top (teaser)
        d.rounded_rectangle((O - 50, O - R - 30, O + 50, O - R + 40), radius=16, fill=(150, 160, 180, a), outline=INK, width=7)
        d.rounded_rectangle((O - 44, O - R - 92, O + 44, O - R - 22), radius=16, fill=(225, 60, 60, a), outline=INK, width=7)
        d.ellipse((O - 30, O - R - 80, O - 12, O - R - 64), fill=(255, 200, 200, a))
    if abs(rot) > 0.01: lay = lay.rotate(rot, resample=Image.BICUBIC, center=(O, O))
    return lay, O

def sb_drop(t):
    """frame-0 crash: (y offset, squash)"""
    if t < 0.12: return -60 * (1 - t / 0.12) ** 2, 1.0
    k = seg(t, 0.12, 0.42)
    return 0.0, 1 - 0.14 * math.sin(k * math.pi) * (1 - k)

def draw_snowball(frame, t, k):
    if t >= MELT[1]: return
    m = ease(seg(t, MELT[0], MELT[1]))
    R = SR * (1 - 0.55 * m)
    yo, sq = sb_drop(t)
    wob = k["rot"] if t < SHARE else 0.0
    sv = 2.0 * k["shiver"] * math.sin(t * 60)
    lay, O = snowball_layer(R, hole=(0, 28 - 20 * m, 74 + 60 * m, 50 + 50 * m), rot=wob, alpha=1 - m)
    if sq != 1.0:
        nw, nh = int(lay.width / sq ** 0.5), int(lay.height * sq)
        lay = lay.resize((nw, nh), Image.BICUBIC)
    cy = GROUND + 8 - R * sq + yo
    paste(frame, lay, BX - lay.width / 2 + sv, cy - lay.height / 2)
    d = ImageDraw.Draw(frame, "RGBA")
    if MELT[0] <= t < MELT[1]:                                  # drips
        for j in range(7):
            x = BX - 150 + j * 50; yy = GROUND - 260 + ((t * 480 + j * 61) % 250)
            d.ellipse((x - 6, yy - 9, x + 6, yy + 9), fill=(180, 220, 255, int(220 * (1 - m))))
        d.ellipse((BX - 200 * (0.6 + m * 0.5), GROUND - 10, BX + 200 * (0.6 + m * 0.5), GROUND + 16), fill=(170, 210, 255, int(120 * (1 - m))))

def draw_puffs(frame, t, x, t0, R=1.0):
    if not (t0 <= t < t0 + 0.6): return
    k = seg(t, t0, t0 + 0.6); d = ImageDraw.Draw(frame, "RGBA")
    for (u, v, r) in PUFFS:
        px = x + u * (150 + 160 * ease_out(k)) * R; py = GROUND - 20 - v * 110 * ease_out(k) * R
        rr = r * (1 + k) * R
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(240, 246, 255, int(220 * (1 - k))))

def s2_pos(t):
    if t < ROLL[0]: return None
    k = seg(t, ROLL[0], ROLL[1])
    x = lerp(S2X0, S2X, ease_out(k)) if k < 1 else S2X
    y = -200 * math.sin(k * math.pi) * 0.4 if k < 1 else 0
    rot = (S2X0 - x) / 140 * 57.3 * 0.5
    return x, y, rot

def draw_snowball2(frame, t):
    p = s2_pos(t)
    if p is None: return
    x, y, rot = p
    sv = 2.5 * math.sin(t * 55) if t > S2THUD + 0.3 else 0
    R = 128
    sq = 1 - 0.14 * math.sin(seg(t, S2THUD, S2THUD + 0.3) * math.pi) if t >= S2THUD else 1.0
    lay, O = snowball_layer(R, rot=(rot % 360) if t < S2THUD else 0.0, cap=t >= S2THUD - 0.05)
    if sq != 1.0: lay = lay.resize((int(lay.width / sq ** 0.5), int(lay.height * sq)), Image.BICUBIC)
    paste(frame, lay, x - lay.width / 2 + sv, GROUND - R * sq + 8 + y - lay.height / 2)
    if t >= QPOP:
        kk = ease_out(seg(t, QPOP, QPOP + 0.3)); d = ImageDraw.Draw(frame, "RGBA")
        d.text((x - 26, GROUND - 2 * R - 210), "?", font=font(FONT_BLACK, int(120 * kk) + 4), fill=(255, 214, 140, int(255 * kk)))

# ---------------------------------------------------------------- nori on Ranta's face
def nori_rect(t, rs):
    """returns (cx, cy, w, h, rot) or None"""
    fx, fy = rs["x"], GROUND - 215
    rx, ry = BX, GROUND - 60
    if NORI_FLY[0] <= t < NORI_FLY[1]:
        k = ease(seg(t, *NORI_FLY))
        return lerp(rx, fx, k), lerp(ry, fy, k) - math.sin(k * math.pi) * 120, lerp(140, 230, k), lerp(90, 120, k), 720 * k
    if NORI_FLY[1] <= t < UNSTICK[0] + 0.15:
        slide = ease(seg(t, DEAD0, DEAD1)) * 78
        return fx, fy + slide, 230, 120, 0
    if NORI_BACK[0] <= t < NORI_BACK[1]:
        k = ease(seg(t, *NORI_BACK))
        return lerp(fx, rx, k), lerp(fy + 78, ry, k) - math.sin(k * math.pi) * 160, lerp(230, 140, k), lerp(120, 90, k), -540 * k
    return None

def draw_nori(frame, t, rs):
    n = nori_rect(t, rs)
    if n is None: return
    cx, cy, w, h, rot = n
    lay = Image.new("RGBA", (int(w + 40), int(w + 40)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    O = lay.width / 2
    d.rounded_rectangle((O - w / 2, O - h / 2, O + w / 2, O + h / 2), radius=10, fill=NORI + (255,), outline=INK, width=7)
    for j in range(3): d.line((O - w / 2 + 30 + j * w / 3.5, O - h / 2 + 12, O - w / 2 + 30 + j * w / 3.5, O + h / 2 - 12), fill=(60, 86, 70, 255), width=4)
    if abs(rot) > 0.01: lay = lay.rotate(rot, resample=Image.BICUBIC, center=(O, O))
    paste(frame, lay, cx - O, cy - O)
    if NORI_FLY[1] <= t < NORI_FLY[1] + 0.3:
        bump_mark(ImageDraw.Draw(frame, "RGBA"), cx, cy, seg(t, NORI_FLY[1], NORI_FLY[1] + 0.3), 1.2)

# ---------------------------------------------------------------- rings + rice-light snowfall
def draw_peak(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    for i, (h0, hd, hh) in enumerate(HOPS[:2] + [(HOPS[2][0], HOPS[2][1], 0)]):
        tl = h0 + hd if i < 2 else HOPS[2][0]                    # rings at each take-off/landing
        if tl <= t < tl + 2.2:
            k = seg(t, tl, tl + 2.2); r = (120 + 120 * i) * ease_out(min(1, k * 2)) + 60
            fa = 1 - ease(seg(t, tl + 1.2, tl + 2.2))
            add_glow(frame, BX, GROUND, r * 1.1, GOLD, 0.35 * fa * (1 - k)); d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((BX - r, GROUND - r * 0.22, BX + r, GROUND + r * 0.22), outline=GOLD + (int(240 * fa),), width=8)
            d.ellipse((BX - r * 0.9, GROUND - r * 0.18, BX + r * 0.9, GROUND + r * 0.18), outline=(255, 245, 210, int(160 * fa)), width=4)
    if BOOM <= t < BOOM + 0.9:                                   # grains burst out
        k = seg(t, BOOM, BOOM + 0.9)
        if k < 0.3: add_glow(frame, BURST[0], BURST[1], 380, (255, 240, 210), 0.7 * (1 - k / 0.3)); d = ImageDraw.Draw(frame, "RGBA")
        for (a, sp, w) in GRAINS:
            r = 360 * sp * ease_out(k); px = BURST[0] + math.cos(a) * r; py = BURST[1] + math.sin(a) * r * 0.8 + 80 * k * k
            d.ellipse((px - 9, py - 6, px + 9, py + 6), fill=(255, 252, 240, int(255 * (1 - k * 0.6))))
    if BOOM + 0.5 <= t < BOOM + 4.5:                             # slow snowfall of tiny lights
        k = seg(t, BOOM + 0.5, BOOM + 4.5); fa = min(1, (t - BOOM - 0.5) * 3) * (1 - ease(seg(t, BOOM + 3.3, BOOM + 4.5)))
        for (u, v, r, ph) in LIGHTS:
            px = BURST[0] + u + math.sin(t * 1.5 + ph) * 26
            py = BURST[1] - 220 + v * 300 + (t - BOOM) * 170
            tw = 0.6 + 0.4 * math.sin(t * 6 + ph)
            col = mix(GOLD, (255, 255, 255), (ph % 1))
            add_glow(frame, px, py, r * 4, col, 0.12 * fa) if r > 8 else None
            d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((px - r * tw, py - r * tw, px + r * tw, py + r * tw), fill=col + (int(255 * fa),))

def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX1, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    x0, y0 = BURST[0] - 40, BURST[1] + 80
    return lerp(x0, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(y0, ey, k)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    cy = GROUND - 200
    if t < DODGE[0]:
        st.update(mouth="o", flame=1.0 + 0.5 * math.sin(seg(t, 0, DODGE[0]) * math.pi)); look_at(st, BX, cy)
    elif t < DODGE[1]:                                     # THUD - hop back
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
        elif t < NORI_FLY[0]:                              # THE SHARE ... melt ... it hops out, shakes
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.2, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.7))),
                      mouth="smile", flame=max(0.32, base_fl), glassb=gb)
            look_at(st, BX, cy)
            if t >= LIT0: st["mouth"] = "grin"
            if t >= SHAKE_R[0]: st["mouth"] = "o"
        elif t < UNSTICK[0]:                               # nori on his face; deadpan
            st.update(flame=0.32, glassb=0.72, mouth="line", lookx=0.0, looky=0.1)
            if t < NORI_FLY[1] + 0.3: st["squash"] = 1 - 0.1 * math.sin(seg(t, NORI_FLY[1], NORI_FLY[1] + 0.3) * math.pi); st["lean"] = -0.08
            if DEADBLINK <= t < DEADBLINK + 0.15: st["blink"] = 1.0
        elif t < UNSTICK[1]:                               # hop - nori flies off
            kk = hop(st, t, UNSTICK[0], UNSTICK[1] - UNSTICK[0], 70, 0.12)
            st.update(flame=0.32 + 0.3 * math.sin((kk or 0) * math.pi), glassb=0.72, mouth="o", lookx=0.6, looky=-0.3)
        elif t < DROP0:
            st.update(flame=0.32, glassb=0.72, mouth="smile"); look_at(st, BX, cy)
            if t >= HOPS[0][0]: st["mouth"] = "grin"
            for (h0, hd, hh) in HOPS:
                if h0 <= t < h0 + hd: look_at(st, BX, GROUND - 100 - math.sin(seg(t, h0, h0 + hd) * math.pi) * hh)
            if t >= HOPS[2][0] + 0.3: look_at(st, BURST[0], BURST[1]); st["mouth"] = "o"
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
            if t >= ROLL[0] + 0.2:
                st.update(mouth="o"); look_at(st, S2X, GROUND - 150)
            kk = hop(st, t, S2HOP[0], S2HOP[1] - S2HOP[0], 80, 0.12)
            if kk is not None: st["flame"] = 1.35 + 0.4 * math.sin(kk * math.pi)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- scene
def draw_scene(frame, t, rs):
    k = rice_state(t)
    draw_peak(frame, t)
    place_rice(frame, t, k)
    draw_snowball(frame, t, k)
    draw_puffs(frame, t, BX, LAND)
    draw_snowball2(frame, t)
    draw_puffs(frame, t, S2X, S2THUD, 0.8)

def bump_mark(d, x, y, kk, big=1.0):
    for j in range(8):
        a = j / 8 * 6.283; r0, r1 = (60 + 20 * kk) * big, (80 + 50 * kk) * big
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1),
               fill=(225, 230, 248, int(230 * (1 - kk))), width=6)

def draw_front(frame, t, rs):
    draw_nori(frame, t, rs)
    d = ImageDraw.Draw(frame, "RGBA")
    if SHAKE_R[0] <= t < SHAKE_R[1] + 0.2:                  # snow flicks off the rice ball
        k = seg(t, SHAKE_R[0], SHAKE_R[1] + 0.2)
        for (u, v, r) in PUFFS[:12]:
            px = BX + u * 220 * k; py = GROUND - 150 - v * 140 * k + 200 * k * k
            d.ellipse((px - r * 0.5, py - r * 0.5, px + r * 0.5, py + r * 0.5), fill=(235, 244, 255, int(230 * (1 - k))))
    if TUG <= t < TUG + 0.4: bump_mark(d, BX - 120, GROUND - 120, seg(t, TUG, TUG + 0.4), 1.0)
    if TUG2[0] + 0.1 <= t < TUG2[0] + 0.45: bump_mark(d, BX - 150, GROUND - 200, seg(t, TUG2[0] + 0.1, TUG2[0] + 0.45), 0.6)
    if S2THUD <= t < S2THUD + 0.4: bump_mark(d, S2X - 100, GROUND - 120, seg(t, S2THUD, S2THUD + 0.4), 0.9)
    if SHARE - 0.15 <= t < SHARE + 0.5:                    # THE SHARE: a spark jumps to the snowball
        fx, fy = flame_tip(rs); ex, ey = BX - 60, GROUND - 260
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.5)))
        kk = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < kk < 1:
            x = lerp(fx, ex, kk); y = lerp(fy, ey, kk) - math.sin(kk * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.3)
        add_glow(frame, x, y, 150, (255, 220, 170), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, 22, t * 2), fill=(255, 235, 200, 255), outline=(255, 248, 225, 255))
    if FWOOM <= t < FWOOM + 1.4:
        kk = seg(t, FWOOM, FWOOM + 1.4); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=mix(GOLD, (255, 255, 255), j / 14) + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- cameras
SHAKES = [LAND, NORI_FLY[1], BOOM, S2THUD]

def _cam(t, ks):
    cx, cy, z = keyframes(t, ks)
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 6
    return cx, cy, z

def camera(t):
    return _cam(t, [(0.0, 1310, 900, 1.4), (4.8, 1310, 900, 1.4), (5.2, 1240, 900, 1.6), (6.9, 1240, 900, 1.6),
                    (7.5, 1320, 860, 1.2), (8.9, 1320, 860, 1.2), (9.4, 1340, 700, 0.95), (10.6, 1340, 700, 0.95),
                    (11.4, 1320, 880, 1.15), (13.1, 1320, 880, 1.15), (13.7, 1430, 880, 1.0), (15.5, 1430, 880, 1.0)])

def camera_v(t):
    return _cam(t, [(0.0, 1305, 900, 1.15), (4.8, 1305, 900, 1.15), (5.2, 1235, 900, 1.35), (6.9, 1235, 900, 1.35),
                    (7.5, 1310, 860, 1.05), (8.9, 1310, 860, 1.05), (9.4, 1340, 720, 0.85), (10.6, 1340, 720, 0.85),
                    (11.4, 1310, 870, 1.05), (13.1, 1310, 870, 1.05), (13.7, 1420, 860, 0.9), (15.5, 1420, 860, 0.9)])

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.05, [57, 60, 64], 45), (2.05, 2.5, [50, 53, 57], 38), (2.5, 3.0, [53, 56, 60], 41),
        (3.0, 4.65, [55, 59, 62, 65], 43), (4.65, 7.1, [53, 57, 60, 64], 44), (7.1, 13.3, [60, 64, 67, 71], 48),
        (13.3, 15.5, [57, 60, 64, 69], 40)])
    def thud(t0, g=0.16):
        snd.add(snd.boing(160, 55, 0.35), t0, g, 0.2)
        snd.add(snd.noise(0.5, 300, 2500, lambda x: np.clip(x / 0.01, 0, 1) * np.exp(-x * 9)), t0, g * 0.6, 0.2)
    thud(0.0)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 0.75, 0.34, 0.10)
    snd.steps(WALK1[0] + 0.03, WALK1[1] - 0.03, math.pi / 6, 0.07, (700, 850), -0.2)
    for i in range(3): snd.add(snd.tok(700 + 120 * (i % 2), 0.05), TUG2[0] + 0.1 + i * 0.12, 0.06, 0.3)
    snd.play([(76, 1), (72, 1), (69, 1.2)], SAD0 + 0.03, 0.22, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.03, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.15, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.28, 0.12, 0.2)
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.musicbox(PENTA[3 + i], 1.0, 3), LIT0 + i * 0.1, 0.05, 0.2)
    snd.add(snd.noise(0.8, 2000, 800, lambda x: np.clip(1 - x / 0.8, 0, 1) * 0.5), MELT[0], 0.05, 0.3)
    snd.add(snd.boing(400, 900, 0.3), HOPOUT[0], 0.06, 0.3); snd.add(snd.tok(1000, 0.05), HOPOUT[1], 0.05, 0.3)
    for i in range(6): snd.add(snd.tok(1100 + 200 * (i % 2), 0.03), SHAKE_R[0] + i * 0.065, 0.05, 0.3)
    # joke: SLAP ... deadpan ... hop, fwip back ... giggle
    snd.add(snd.noise(0.12, 4000, 1200, lambda x: np.clip(x / 0.004, 0, 1) * np.exp(-x * 40)), NORI_FLY[1], 0.22, -0.1)
    snd.add(snd.tok(600, 0.06), NORI_FLY[1], 0.10, -0.1)
    snd.add(snd.noise(0.5, 800, 500, lambda x: np.exp(-x * 4) * 0.4), DEAD0, 0.04, -0.2)
    snd.add(snd.tok(1200, 0.04), DEADBLINK, 0.06, -0.2)
    snd.add(snd.boing(450, 1000, 0.3), UNSTICK[0], 0.07, -0.2)
    snd.add(snd.noise(0.25, 1500, 5000, lambda x: np.clip(x / 0.1, 0, 1) * np.exp(-x * 10)), NORI_BACK[0], 0.06, 0.2)
    for i, m in enumerate([84, 88, 84, 88, 91]): snd.add(snd.musicbox(m, 0.3, 8), GIGGLE[0] + 0.1 + i * 0.09, 0.05, 0.3)
    # peak: three hops, rings, burst
    for i, (h0, hd, hh) in enumerate(HOPS):
        snd.add(snd.boing(350 + 90 * i, 800 + 250 * i, hd * 0.7), h0, 0.08, 0.3)
        snd.add(snd.musicbox(PENTA[4 + i * 2], 2.0, 2), h0 + (hd if i < 2 else 0), 0.09, -0.2 + 0.2 * i)
    snd.add(snd.boing(200, 70, 0.5), BOOM, 0.10, 0.0)
    snd.add(snd.noise(1.2, 3000, 7000, lambda x: np.exp(-x * 3)), BOOM, 0.06, 0.0)
    for i in range(14): snd.add(snd.musicbox(PENTA[(i * 3) % 8 + 3], 0.8, 4), BOOM + 0.3 + i * 0.16, 0.035, -0.6 + (i % 7) * 0.2)
    snd.play(THEME_B, BOOM + 0.1, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    snd.add(snd.noise(1.0, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.33, 0.05, 0.4)
    # loop + teaser: rolling ... THUD (same as frame 0)
    for i in range(6): snd.add(snd.tok(500 + 60 * (i % 2), 0.05), ROLL[0] + i * 0.09, 0.04, 0.6)
    thud(S2THUD, 0.14)
    snd.add(snd.boing(500, 1100, 0.3), S2HOP[0] + 0.03, 0.07, -0.2)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, 0.4); snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.04, 0.4)
    snd.ambience()
    snd.title_music()
