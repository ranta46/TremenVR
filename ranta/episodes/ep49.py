"""Episode 49 "A Gift Fell from the Sky"
Beat: frame 0 -> a cold little gift box is FALLING out of the night sky (a jingle and a sparkle trail far above: something
      flew by and dropped it); Ranta looks up, hop-dodges back; THUD, it bounces once, flips and lands upright, dizzy.
      -> Ranta comes close and stares -> the gift looks up at the sky and tries to hop back up there ... a tiny cold hop,
         its bow flops. sad.
      -> JOKE: Ranta shows it how: one big hop. The gift copies with a HUGE hop ... flips over and lands UPSIDE DOWN on its
         bow, spinning like a top (tick-tick-tick), wobble wobble. Ranta leans in and nudges it - it flips back (boing).
      -> still cold -> sad (blue flame) -> idea
      -> THE SHARE: flame toward the bow, a spark jumps (ting-ting) -> the box turns warm red, the ribbon gold, the bow pops up
      -> PEAK (new): the lid pops open and little lights fly out of the gift in arcs, one into every dark window of the
         city - window after window lights up until the whole city glows
      -> one last light floats out of the gift into Ranta's flame -> 1.35 -> face front, grin, hops (gift hops)
      -> loop: jingle again - a tiny second gift falls out of the sky (a thank-you), Ranta hops in surprise again like
         frame 0; it lands in front of them with a heart tag; Ranta grins
Changes vs ep46-48: first image (something already falling from the sky; not wrapped up, sliding in, hiding under a lid),
partner type (a Christmas gift box / present; ep46 decoration, ep47 toy, ep48 food), title form ("A X Fell from the Y"),
peak (every dark window in the city lights up one by one; not a tree, a snowfall, a heart).
Refs: USE NEXT 1 (one tiny joke: the copy-hop lands upside down and spins like a top), 2 (loop: another gift falls like
frame 0), 5 (season: Christmas gift, mixed with 1+2).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 49
EP_TITLE = "A Gift Fell from the Sky"
SYNOPSIS = "A little gift falls from the sky, cold and lost. It tries to jump like Ranta and lands upside down! Ranta shares a spark, and the gift sends its light to every dark window in the city."
STORY = 21.8
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (3.7, 7.3, "Upside down!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 13.8
EGG_POS = (1795, GROUND - 2)

def stars(): return base_stars(seed=494)

RX0, RXB, RX1, RX2 = 1280, 1215, 1290, 1320
GX0 = 1430                          # where it first hits the roof
HX0 = 1585                          # where the gift sits
GS = 1.25
BW, BH, BOWH = 80, 130, 40
FALL = (0.0, 0.45)
BOUNCE = (0.45, 1.0)
DODGE = (0.12, 0.72)
WALK1 = (1.5, 2.1)
ROCK = (2.4, 3.4)
SHAKE = (3.8, 4.7)
COPY0, JUMP0, LAND = 4.8, 5.0, 5.6
SPIN1 = 6.4
PUSH0, FLIP0, FLIP1 = 6.35, 6.6, 7.0
SAD0, IDEA0 = 7.3, 8.0
WALK2 = (8.5, 8.75)
SHARE = 8.95
LIT0 = 9.25
GHOP = (10.2, 10.7)
OPEN0 = 11.0
L0, L1, LTRAV = 11.25, 12.4, 1.0
BURST = 13.4
DROP0, FWOOM = 15.0, 16.2
CLOSE0 = 15.3
FRONT = 16.8
JOY = (17.3, 18.1)
JINGLE = 19.0
FALL2 = (19.25, 19.7)
HOP3 = (19.45, 20.05)

GOLD = (255, 214, 120)
COLS = [(255, 236, 170), (255, 200, 120), (190, 220, 255), (255, 170, 200), (255, 250, 230)]
BOX_C, BOX_W = (150, 160, 194), (232, 80, 92)
LID_C, LID_W = (128, 138, 176), (204, 56, 72)
RIB_C, RIB_W = (200, 204, 220), (255, 206, 92)
WIN_COL = (255, 214, 140)

# ---------------------------------------------------------------- the city's dark windows (same random walk as build_background)
def dark_windows(seed=3):
    """dark window slots: the unlit ones of the near buildings + a grid on the far (windowless) buildings"""
    r = random.Random(seed)
    far = []; x = -20
    while x < W:
        w = r.randint(90, 200); h = r.randint(120, 330); far.append((x, GROUND - 80 - h, x + w)); x += w + r.randint(0, 20)
    near = []; out = []; x = -40
    while x < W:
        w = r.randint(140, 260); h = r.randint(60, 240); top_y = GROUND - 20 - h; near.append((x, top_y, x + w))
        for wy in range(top_y + 24, GROUND - 30, 44):
            for wx in range(x + 18, x + w - 30, 40):
                if r.random() < 0.22: r.choice([0, 1, 2])
                else: out.append((wx, wy))
        x += w + r.randint(10, 40)
    for (x0, ty, x1) in far:                               # far building windows, only where no near building covers them
        for wy in range(ty + 22, GROUND - 120, 46):
            for wx in range(x0 + 16, x1 - 26, 38):
                if not any(a - 4 <= wx <= b + 4 and wy + 22 >= t2 for (a, t2, b) in near): out.append((wx, wy))
    return out

_W = [(x, y) for (x, y) in dark_windows() if (1090 <= x <= 1165 or 1475 <= x <= 1890) and y < GROUND - 40]
_W.sort(key=lambda p: (abs(p[0] - HX0) + 0.3 * abs(p[1] - 900)))
WINS = _W[:60]
NW = max(1, len(WINS))
LAUNCH = [L0 + (L1 - L0) * i / max(1, NW - 1) for i in range(NW)]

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

def hop(st, t, t0, dur, h, sq=0.12):
    if t0 <= t < t0 + dur:
        kk = seg(t, t0, t0 + dur)
        st.update(y=GROUND - math.sin(kk * math.pi) * h, squash=1 + sq * math.sin(kk * math.pi * 2))
        return kk
    return None

def ell_poly(cx, cy, rx, ry, a, n=24):
    ca, sa = math.cos(a), math.sin(a); pts = []
    for i in range(n):
        th = i / n * 2 * math.pi; px, py = rx * math.cos(th), ry * math.sin(th)
        pts.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    return pts

# ---------------------------------------------------------------- the gift
def gift_state(t):
    g = dict(x=HX0, y=GROUND, sq=1.0, rot=0.0, spin=1.0, lit=0.0, perk=0.0, lid=0.0, eyes="open", mouth="sad",
             lx=0.0, ly=-0.6, shiver=1.0, cheek=0.0)
    if t < FALL[1]:                                       # falling out of the sky, tumbling
        k = seg(t, FALL[0], FALL[1])
        g.update(x=GX0, y=lerp(GROUND - 760, GROUND, k * k), rot=12 + 28 * k, eyes="closed", mouth="o", sq=1.0)
    elif t < BOUNCE[1]:                                   # THUD - bounce, flip, land upright
        k = seg(t, BOUNCE[0], BOUNCE[1])
        g.update(x=lerp(GX0, HX0, ease(k)), y=GROUND - math.sin(k * math.pi) * 140, rot=lerp(40, 360, ease(k)), eyes="closed", mouth="o")
        if k < 0.12: g["sq"] = 1 - 0.25 * math.sin(k / 0.12 * math.pi)
    elif t < WALK1[0]:
        k = seg(t, BOUNCE[1], BOUNCE[1] + 0.3)
        g.update(sq=1 - 0.18 * math.sin(k * math.pi), eyes="closed" if t < 1.2 else "open", mouth="o", lx=-0.6, ly=-0.2)
    elif t < ROCK[0]: g.update(lx=-1.0, ly=-0.5, mouth="sad")
    elif t < ROCK[1]:                                     # looks up at the sky, tries to hop back up there ... tiny hop
        k = seg(t, ROCK[0], ROCK[1])
        g.update(lx=0.3, ly=-1.0, mouth="o", eyes="open")
        if 0.15 < k < 0.35: g.update(sq=1 - 0.12 * math.sin(seg(k, 0.15, 0.35) * math.pi / 2))
        elif 0.35 <= k < 0.62:
            kk = seg(k, 0.35, 0.62); g.update(y=GROUND - math.sin(kk * math.pi) * 28, sq=1.04)
        elif 0.62 <= k < 0.75: g.update(sq=1 - 0.1 * math.sin(seg(k, 0.62, 0.75) * math.pi), mouth="sad")
        if k >= 0.62: g.update(mouth="sad", ly=0.6, lx=0.0)
    elif t < SHAKE[0]: g.update(mouth="sad", lx=0.0, ly=1.0)
    elif t < COPY0: g.update(mouth="o", lx=-1.0, ly=-0.6)
    elif t < JUMP0:                                       # crouch, determined
        k = ease(seg(t, COPY0, JUMP0)); g.update(sq=1 - 0.2 * k, eyes="closed", mouth="line", cheek=1.0)
    elif t < LAND:                                        # HUGE hop ... flips over
        k = seg(t, JUMP0, LAND)
        g.update(y=GROUND - math.sin(k * math.pi) * 320 - BOWH * GS * ease(seg(k, 0.5, 1.0)), rot=180 * ease(k), mouth="o",
                 eyes="open", sq=1.06, lx=0.0, ly=-1.0)
    elif t < FLIP0:                                       # upside down on its bow, spinning like a top
        k = seg(t, LAND, SPIN1)
        ph = 34 * (k - k * k / 2)
        g.update(y=GROUND - BOWH * GS, rot=180 + (9 * math.sin(t * 22) * ease(seg(t, SPIN1 - 0.35, SPIN1)) if t < SPIN1 else 12 * math.sin(t * 9)),
                 spin=0.25 + 0.75 * abs(math.cos(ph)) if t < SPIN1 else 1.0, mouth="o", eyes="closed" if t < SPIN1 else "open", lx=0.0, ly=0.0)
    elif t < FLIP1:                                       # nudged - flips back upright (boing)
        k = seg(t, FLIP0, FLIP1)
        g.update(y=GROUND - BOWH * GS * (1 - ease(k)) - math.sin(k * math.pi) * 90, rot=lerp(180, 360, ease(k)), mouth="o", eyes="open")
    elif t < SHARE:
        k = seg(t, FLIP1, FLIP1 + 0.3)
        g.update(sq=1 - 0.15 * math.sin(k * math.pi) if k < 1 else 1.0, mouth="o" if t < SAD0 else "sad", lx=-0.8 if t < SAD0 else 0.0,
                 ly=-0.3 if t < SAD0 else 1.0)
    else:
        g.update(mouth="o", lx=-1.0, ly=-0.8)
        g["lit"] = ease(seg(t, LIT0, LIT0 + 0.5))
        if t >= LIT0:
            k = seg(t, LIT0, LIT0 + 0.6)
            g.update(eyes="happy", mouth="smile", sq=1.0 + 0.1 * math.sin(k * math.pi * 3) * (1 - k),
                     perk=min(1.25, ease_out(seg(t, LIT0, LIT0 + 0.35)) * 1.25) - 0.25 * ease(seg(t, LIT0 + 0.35, LIT0 + 0.7)))
        if t >= LIT0 + 0.8: g.update(eyes="open", lx=0.0, ly=-1.0)
        if GHOP[0] <= t < GHOP[1]:
            k = seg(t, GHOP[0], GHOP[1]); g.update(y=GROUND - math.sin(k * math.pi) * 55, eyes="happy")
        if t >= OPEN0:
            g["lid"] = ease_out(seg(t, OPEN0, OPEN0 + 0.3)) * (1 - ease(seg(t, CLOSE0, CLOSE0 + 0.25)))
            g.update(mouth="o" if t < BURST + 0.4 else "smile", eyes="open" if t < BURST + 0.4 else "happy", lx=0.0, ly=-1.0)
        if DROP0 <= t < FWOOM: g.update(eyes="open", lx=-1.0, ly=-0.6, mouth="smile")
        if t >= FRONT: g.update(eyes="happy", mouth="smile", lx=0.0, ly=0.0)
        for h0 in JOY:
            if h0 <= t < h0 + 0.55:
                k = seg(t, h0, h0 + 0.55); g["y"] = GROUND - math.sin(k * math.pi) * 60
        if JINGLE <= t < FALL2[1] + 0.3: g.update(eyes="open", mouth="o", lx=-0.6, ly=-1.0 + 1.4 * seg(t, FALL2[0], FALL2[1]))
        if t >= FALL2[1] + 0.3: g.update(eyes="happy", mouth="smile", lx=-0.8, ly=0.3)
    g["shiver"] = 1.0 if t < SHARE else 0.0
    return g

def draw_box(frame, t, g, scale=GS, cols=None, face=True, tag=True, frost=True):
    """gift box, origin = bottom centre; g: x,y,sq,rot,spin,lit,perk,lid,eyes,mouth,lx,ly,shiver,cheek"""
    S = 640; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 320, 470
    sq = g["sq"]; sx, sy = scale * g["spin"] / sq ** 0.45, scale * sq
    sv = 2.0 * g["shiver"] * math.sin(t * 60)
    X = lambda v: ox + v * sx + sv
    Y = lambda v: oy + v * sy
    lit = g["lit"]
    if cols: box, lidc, rib = cols
    else: box, lidc, rib = mix(BOX_C, BOX_W, lit), mix(LID_C, LID_W, lit), mix(RIB_C, RIB_W, lit)
    lu = -46 * g["lid"]                                    # lid lift
    if g["lid"] > 0.02:                                    # light pouring out of the open box
        add_glow(frame, g["x"], g["y"] - (BH - 10) * sy, int(260 * g["lid"] * scale / GS), (255, 220, 150), 0.6 * g["lid"])
    # body
    d.rounded_rectangle((X(-BW) - 5, Y(-BH + 26) - 5, X(BW) + 5, Y(0) + 5), radius=int(10 * scale), fill=INK)
    d.rounded_rectangle((X(-BW), Y(-BH + 26), X(BW), Y(0)), radius=int(8 * scale), fill=box + (255,))
    d.rectangle((X(-13), Y(-BH + 26), X(13), Y(-1)), fill=rib + (255,))
    d.line((X(-13), Y(-BH + 26), X(-13), Y(-1)), fill=INK, width=3); d.line((X(13), Y(-BH + 26), X(13), Y(-1)), fill=INK, width=3)
    if g["lid"] > 0.02:                                    # glowing inside
        d.rectangle((X(-BW + 6), Y(-BH + 22), X(BW - 6), Y(-BH + 30)), fill=(255, 236, 180, int(255 * g["lid"])))
    # lid band (+ bow), lifted when open
    ly0 = -BH + lu
    def YL(v): return Y(v + lu)
    d.rounded_rectangle((X(-BW - 9) - 5, YL(-BH) - 5, X(BW + 9) + 5, YL(-BH + 30) + 5), radius=int(8 * scale), fill=INK)
    d.rounded_rectangle((X(-BW - 9), YL(-BH), X(BW + 9), YL(-BH + 30)), radius=int(6 * scale), fill=lidc + (255,))
    d.rectangle((X(-13), YL(-BH), X(13), YL(-BH + 30)), fill=rib + (255,))
    if lit < 0.5:                                          # a little dent from the fall
        d.line((X(-BW + 2), YL(-BH + 6), X(-BW + 20), YL(-BH + 22)), fill=INK, width=3)
    perk = g["perk"]
    for s in (-1, 1):                                      # bow loops: flat and droopy when cold, up and proud when warm
        a = s * math.radians(32 * (1 - perk) - 22 * perk)
        cx, cy = X(s * 26), YL(-BH - 8 - 10 * perk)
        rx, ry = 25 * sx, (13 + 6 * perk) * sy
        d.polygon(ell_poly(cx, cy, rx + 5, ry + 5, a), fill=INK)
        d.polygon(ell_poly(cx, cy, rx, ry, a), fill=rib + (255,))
        d.polygon(ell_poly(cx, cy, rx * 0.45, ry * 0.35, a), fill=mix(rib, INK[:3], 0.45) + (255,))
    for s in (-1, 1):                                      # tails
        d.polygon([(X(s * 4), YL(-BH - 2)), (X(s * 22), YL(-BH + 26)), (X(s * 10), YL(-BH + 20))], fill=rib + (255,), outline=INK)
    d.ellipse((X(-11), YL(-BH - 16), X(11), YL(-BH + 2)), fill=INK)
    d.ellipse((X(-7), YL(-BH - 12), X(7), YL(-BH - 2)), fill=rib + (255,))
    if tag:                                                # little tag with a heart
        sw = 4 * math.sin(t * 3.0)
        tx, ty = X(BW + 18 + sw * 0.5), YL(-BH + 46)
        d.line((X(8), YL(-BH - 6), tx, ty - 16 * sy), fill=(240, 230, 210, 255), width=2)
        d.rounded_rectangle((tx - 13 * sx, ty - 16 * sy, tx + 13 * sx, ty + 16 * sy), radius=4, fill=(250, 240, 220, 255), outline=INK, width=3)
        hc = mix((200, 170, 180), (240, 80, 100), lit) if not cols else (240, 80, 100)
        hr = 4 * sx
        d.ellipse((tx - 2 * hr, ty - hr * 1.2, tx, ty + hr * 0.6), fill=hc + (255,)); d.ellipse((tx, ty - hr * 1.2, tx + 2 * hr, ty + hr * 0.6), fill=hc + (255,))
        d.polygon([(tx - 2 * hr, ty - hr * 0.1), (tx + 2 * hr, ty - hr * 0.1), (tx, ty + hr * 2.0)], fill=hc + (255,))
    if face:
        ey = -66; lx, ly = g["lx"] * 5, g["ly"] * 4
        bl = blink_at(t, [3.1, 7.9, 12.2, 18.7])
        for side in (-1, 1):
            ex = side * 44 + lx
            if g["eyes"] == "open" and bl < 0.5:
                d.ellipse((X(ex) - 9 * sx / GS, Y(ey + ly) - 12 * sy / GS, X(ex) + 9 * sx / GS, Y(ey + ly) + 12 * sy / GS), fill=(40, 22, 30, 255))
                d.ellipse((X(ex) - 6 * sx / GS, Y(ey + ly) - 9 * sy / GS, X(ex), Y(ey + ly) - 3 * sy / GS), fill=(255, 255, 255, 255))
            elif g["eyes"] == "happy":
                d.arc((X(ex) - 12, Y(ey) - 8, X(ex) + 12, Y(ey) + 12), 200, 340, fill=INK, width=5)
            else:
                d.arc((X(ex) - 12, Y(ey) - 12, X(ex) + 12, Y(ey) + 4), 20, 160, fill=INK, width=5)
            cr = 10 + 5 * g["cheek"]
            ccx = X(side * 60 + lx * 0.5); ccy = Y(-44)
            d.ellipse((ccx - cr, ccy - cr * 0.6, ccx + cr, ccy + cr * 0.6), fill=mix((190, 140, 170), (255, 170, 170), lit) + (210,))
        mx, my = X(lx * 0.8), Y(-38 + ly)
        m = g["mouth"]
        if m == "smile": d.arc((mx - 12, my - 11, mx + 12, my + 8), 20, 160, fill=INK, width=4)
        elif m == "o": d.ellipse((mx - 7, my - 6, mx + 7, my + 9), fill=(120, 40, 50, 255), outline=INK, width=3)
        elif m == "line": d.line((mx - 9, my + 2, mx + 9, my + 2), fill=INK, width=4)
        else: d.arc((mx - 11, my, mx + 11, my + 15), 205, 335, fill=INK, width=4)
    if frost and lit < 0.6:                                # frost
        fa = int(210 * (1 - lit / 0.6))
        for (fx, fy) in ((-60, -96), (58, -20), (-66, -20), (62, -82), (30, -140), (-40, -138), (-20, -60)):
            d.ellipse((X(fx) - 6, Y(fy) - 6, X(fx) + 6, Y(fy) + 6), fill=(230, 242, 255, fa))
    if lit > 0.02: add_glow(frame, g["x"], g["y"] - 70 * sy, int(280 + 60 * perk), (255, 190, 140), 0.42 * lit)
    if g["rot"] % 360:
        lay = lay.rotate(-g["rot"], resample=Image.BICUBIC, center=(ox, oy - BH * sy / 2))
    paste(frame, lay, g["x"] - ox, g["y"] - oy)

def bow_top(g):
    if 150 < g["rot"] % 360 < 210: return g["x"], g["y"] + 10
    return g["x"], g["y"] - (BH + 20 + 46 * g["lid"]) * GS * g["sq"]

def gift2_state(t):
    k = seg(t, FALL2[0], FALL2[1])
    g = dict(x=1452, y=lerp(GROUND - 760, GROUND, k * k), sq=1.0, rot=20 * (1 - k), spin=1.0, lit=1.0, perk=1.0, lid=0.0,
             eyes="closed" if t < FALL2[1] + 0.4 else "happy", mouth="smile", lx=0.0, ly=0.0, shiver=0.0, cheek=0.0)
    if t >= FALL2[1]:
        kk = seg(t, FALL2[1], FALL2[1] + 0.35); g["y"] = GROUND - math.sin(kk * math.pi) * 45
        if kk < 0.15: g["sq"] = 1 - 0.2 * math.sin(kk / 0.15 * math.pi)
    return g

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:                                      # looks up: something is falling!
        st.update(mouth="o", lookx=0.5, looky=-1.0)
    elif t < DODGE[1]:                                    # hop-dodge back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 100, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=-0.2 + 0.6 * k)
    elif t < WALK1[0]:
        k = seg(t, DODGE[1], DODGE[1] + 0.25)
        st.update(x=RXB, mouth="o" if t < 1.3 else "line", squash=1 - 0.08 * math.sin(k * math.pi))
        g = gift_state(t); look_at(st, g["x"], g["y"] - 120)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st.update(mouth="line", lean=0.06 * st["walking"]); look_at(st, HX0, GROUND - 120)
    elif t < SHAKE[0]:
        st.update(x=RX1, mouth="line", lean=0.08 * ease(seg(t, WALK1[1], ROCK[0]))); look_at(st, HX0, GROUND - 150)
        if ROCK[0] <= t < ROCK[1]: st["mouth"] = "o"; look_at(st, HX0 - 100, GROUND - 500)
    elif t < SHAKE[1]:                                    # JOKE part 1: "like this!" - one big hop
        st.update(x=RX1, mouth="smile", lookx=0.3, looky=0.0)
        kk = hop(st, t, SHAKE[0] + 0.05, 0.75, 150, 0.16)
        if kk is not None: st["flame"] = 1.0 + 0.5 * math.sin(kk * math.pi); st["mouth"] = "grin"
    elif t < LAND:
        st.update(x=RX1, mouth="smile"); g = gift_state(t); look_at(st, g["x"], g["y"] - 120)
        if t > JUMP0 + 0.25: st["mouth"] = "o"
    elif t < PUSH0:                                       # upside down?! - watches it spin, head wobbles along
        st.update(x=RX1, mouth="o", lookx=0.6 + 0.4 * math.sin(t * 16), looky=0.4)
        if t < LAND + 0.4:
            k = seg(t, LAND, LAND + 0.4); st.update(y=GROUND - math.sin(k * math.pi) * 40, flame=1.0 + 0.4 * math.sin(k * math.pi))
    elif t < FLIP1 + 0.2:                                 # leans in and nudges it
        st.update(x=RX1, mouth="line", lean=0.24 * math.sin(clamp((t - PUSH0) / 0.6) * math.pi)); look_at(st, HX0, GROUND - 100)
    elif t < SAD0:
        st.update(x=RX1, mouth="smile"); look_at(st, HX0, GROUND - 150)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.5))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=0.04 * k); look_at(st, HX0, GROUND - 120)
    elif t < WALK2[0]:
        k = seg(t, IDEA0, WALK2[0] - 0.05)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX2
        if t < WALK2[1]: walk_seg(st, t, WALK2[0], WALK2[1], RX1, RX2, rate=8, bob=6); st["mouth"] = "smile"
        elif t < OPEN0:                                   # THE SHARE, then the gift warms up
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.28 * ease(seg(t, WALK2[0], SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))), lookx=1.0, looky=-0.2,
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            if t >= LIT0: st.update(mouth="o" if t < LIT0 + 0.8 else "grin"); look_at(st, HX0, GROUND - 180)
        elif t < DROP0:
            st.update(flame=0.32, glassb=0.72, mouth="o" if t < BURST else "grin")
            if t < BURST:
                i = min(NW - 1, int(seg(t, L0, L1) * (NW - 1)))
                wx, wy = WINS[i] if WINS else (HX0, GROUND - 300)
                look_at(st, lerp(HX0, wx, 0.7), lerp(GROUND - 400, wy, 0.6))
            else: st.update(lookx=0.4 * math.sin(t * 1.5), looky=-0.3)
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
            k = ease(seg(t, FRONT, FRONT + 0.6))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.7, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if JINGLE <= t < HOP3[0]:
                st.update(mouth="o", lookx=0.4, looky=-1.0)
            if HOP3[0] <= t < HOP3[1]:
                k = seg(t, HOP3[0], HOP3[1])
                st.update(mouth="o", y=GROUND - math.sin(k * math.pi) * 85, flame=1.35 + 0.4 * math.sin(k * math.pi), lookx=0.8, looky=0.2)
            if t >= HOP3[1]: st.update(mouth="grin", lookx=0.6, looky=0.3)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    sx, sy = HX0, GROUND - (BH + 20) * GS
    ex, ey = RX2, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(sx, ex, k), lerp(sy, ey, k) - math.sin(k * math.pi) * 260

def light_xy(i, t):
    """i-th little light: from the open gift to its window; returns (x, y, k) or None"""
    if not WINS: return None
    t0 = LAUNCH[i]
    if t < t0: return None
    k = seg(t, t0, t0 + LTRAV)
    sx, sy = HX0, GROUND - (BH + 10) * GS
    wx, wy = WINS[i]; wx += 8; wy += 11
    e = ease(k)
    return lerp(sx, wx, e) + math.sin(k * math.pi) * 120 * ((i % 5) - 2) / 2, lerp(sy, wy, e) - math.sin(k * math.pi) * (480 + 110 * (i % 3)), k

def window_on(i, t):
    if not WINS: return 0.0
    return seg(t, LAUNCH[i] + LTRAV - 0.02, LAUNCH[i] + LTRAV + 0.15)

TRAIL = [(1120 + i * 34, 300 - 70 * math.sin(i / 22 * math.pi) + 10 * random.Random(70 + i).uniform(-1, 1)) for i in range(23)]
SPARK = [(random.Random(500 + i).uniform(0, 6.28), random.Random(600 + i).uniform(0.6, 1.4)) for i in range(30)]

def draw_trail(frame, t, t0):
    """something flew by up there: a jingle and a curved trail of sparkles that fades"""
    d = ImageDraw.Draw(frame, "RGBA")
    k = seg(t, t0 - 0.4, t0 + 0.5)
    fade = 1 - seg(t, t0 + 0.4, t0 + 1.4)
    if fade <= 0: return
    n = len(TRAIL)
    for i, (x, y) in enumerate(TRAIL):
        if i / n > k: break
        tw = 0.5 + 0.5 * math.sin(t * 9 + i)
        a = int(230 * fade * (0.4 + 0.6 * tw))
        d.polygon(star_poly(x, y, 5 + 4 * tw, t * 2 + i), fill=COLS[i % 5] + (a,))
    hx, hy = TRAIL[min(n - 1, int(k * (n - 1)))]
    if k < 1: add_glow(frame, hx, hy, 70, (255, 230, 170), 0.8 * fade)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    if t < 1.4: draw_trail(frame, t, 0.0)
    if t >= JINGLE - 0.4: draw_trail(frame, t, JINGLE + 0.1)
    for i in range(NW):                                    # windows that have caught a light stay lit
        a = window_on(i, t)
        if a > 0:
            wx, wy = WINS[i]
            d.rectangle((wx, wy, wx + 16, wy + 22), fill=WIN_COL + (int(225 * a),))
            fl = 1 - seg(t, LAUNCH[i] + LTRAV, LAUNCH[i] + LTRAV + 0.5)
            add_glow(frame, wx + 8, wy + 11, 56 + int(60 * fl), (255, 200, 120), 0.4 * a + 0.5 * fl)
    if t >= BURST:                                         # the whole city glows warm
        a = ease(seg(t, BURST, BURST + 2.0))
        add_glow(frame, 1500, GROUND - 160, 1000, (255, 190, 130), 0.22 * a)
    g = gift_state(t)
    d = ImageDraw.Draw(frame, "RGBA")
    if g["y"] > GROUND - 300:
        sh = 1 - (GROUND - g["y"]) / 300
        d.ellipse((g["x"] - 120 * sh, GROUND - 10, g["x"] + 120 * sh, GROUND + 14), fill=(10, 8, 20, int(90 * sh)))
    draw_box(frame, t, g)

def draw_front(frame, t, rs):
    g = gift_state(t)
    d = ImageDraw.Draw(frame, "RGBA")
    if t < FALL[1]:                                        # fall streaks above the gift
        for s in (-1, 1):
            x = g["x"] + s * 50
            d.line((x, g["y"] - 250, x, g["y"] - 330), fill=(220, 230, 255, 150), width=4)
    for t0, x0 in ((FALL[1], GX0), (BOUNCE[1], HX0), (FLIP1, HX0)):    # thud puffs
        if t0 - 0.03 <= t < t0 + 0.4:
            k = seg(t, t0 - 0.03, t0 + 0.4)
            for j in range(6):
                a = -math.pi * (0.1 + 0.8 * j / 5); dist = 110 + 60 * ease_out(k)
                x = x0 + math.cos(a) * dist; y = GROUND - 20 + math.sin(a) * 50 * ease_out(k); r = 8 * (1 - k)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 236, 220, int(220 * (1 - k))))
    if LAND <= t < SPIN1:                                  # spin lines
        k = seg(t, LAND, SPIN1)
        for s in (-1, 1):
            for j in range(2):
                yy = GROUND - 70 - j * 70; x = HX0 + s * (140 + 10 * math.sin(t * 30 + j))
                d.arc((x - 30, yy - 16, x + 30, yy + 16), 200 if s < 0 else -20, 340 if s < 0 else 120, fill=(230, 236, 255, int(200 * (1 - k * 0.6))), width=4)
    if SHARE - 0.15 <= t < SHARE + 0.45:                   # THE SHARE: a spark jumps to the bow
        fx, fy = flame_tip(rs); ex, ey = bow_top(g)
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.2, SHARE + 0.45)))
        k = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 50
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if LIT0 <= t < LIT0 + 1.2:                             # warm burst
        kk = seg(t, LIT0, LIT0 + 1.2); cx, cy = HX0, GROUND - 110
        add_glow(frame, cx, cy, 380 * ease_out(kk), (255, 200, 110), 0.5 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = cx + math.cos(a) * dist; y = cy + math.sin(a) * dist * 0.7; rr = 7 * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 230, 170, int(255 * (1 - kk))))
    for i in range(NW):                                    # PEAK: little lights fly to every dark window
        p = light_xy(i, t)
        if p and p[2] < 1:
            x, y, k = p
            add_glow(frame, x, y, 60, (255, 210, 140), 0.7)
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 248, 220, 255))
            for q in range(1, 4):                          # tiny tail
                pp = light_xy(i, t - q * 0.04)
                if pp: d.ellipse((pp[0] - 6 + q, pp[1] - 6 + q, pp[0] + 6 - q, pp[1] + 6 - q), fill=(255, 220, 160, 150 - q * 40))
    if BURST <= t < BURST + 1.5:                           # the city is lit - sparkles ring out over it
        kk = seg(t, BURST, BURST + 1.5)
        add_glow(frame, 1500, GROUND - 260, int(400 + 700 * ease_out(kk)), (255, 226, 170), 0.45 * (1 - kk))
        for j in range(16):
            a = j / 16 * 6.283 + 0.2; dist = 200 + 320 * ease_out(kk)
            x = 1500 + math.cos(a) * dist; y = GROUND - 420 + math.sin(a) * dist * 0.6
            d.polygon(star_poly(x, y, 13 * (1 - kk) + 2, t * 3 + j), fill=COLS[j % 5] + (int(255 * (1 - kk)),))
    if t >= BURST:                                         # twinkles over the warm city
        a = ease(seg(t, BURST, BURST + 1.0)) * (1 - seg(t, FRONT + 2.0, FRONT + 3.0) * 0.5)
        for i, (ph, sp) in enumerate(SPARK):
            x = 1120 + (ph / 6.28) * 760; y = GROUND - 380 - 260 * ((i * 37 % 100) / 100) + 20 * math.sin(t * sp + i)
            tw = 0.5 + 0.5 * math.sin(t * 4 * sp + i)
            d.ellipse((x - 3 - 2 * tw, y - 3 - 2 * tw, x + 3 + 2 * tw, y + 3 + 2 * tw), fill=COLS[i % 5] + (int(200 * a * tw),))
    if DROP0 <= t < FWOOM + 0.02:                          # one last light floats from the gift to his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 150), 0.75 * gg + 0.15)
        d.polygon(star_poly(x, y, 16, t * 2), fill=(255, 244, 210, int(255 * max(0.3, gg))))
    if FWOOM <= t < FWOOM + 1.6:                           # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=COLS[j % 5] + (int(255 * (1 - kk)),))
    if t >= FALL2[0]:                                      # loop: a tiny thank-you gift falls out of the sky
        g2 = gift2_state(t)
        if t < FALL2[1]:
            for s in (-1, 1):
                d.line((g2["x"] + s * 28, g2["y"] - 150, g2["x"] + s * 28, g2["y"] - 210), fill=(220, 230, 255, 150), width=4)
        if t >= FALL2[1] - 0.1:
            d.ellipse((g2["x"] - 70, GROUND - 6, g2["x"] + 70, GROUND + 10), fill=(10, 8, 20, 90))
        draw_box(frame, t, g2, scale=0.62, cols=((255, 206, 92), (240, 186, 70), (232, 70, 90)), frost=False)
        if t >= FALL2[1]:                                  # thud puffs + little hearts
            k = seg(t, FALL2[1], FALL2[1] + 0.4)
            if k < 1:
                for j in range(6):
                    a = -math.pi * (0.1 + 0.8 * j / 5); dist = 70 + 40 * ease_out(k)
                    x = g2["x"] + math.cos(a) * dist; y = GROUND - 14 + math.sin(a) * 34 * ease_out(k); r = 6 * (1 - k)
                    d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 236, 220, int(220 * (1 - k))))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1420, 760, 1.4), (1.0, 1440, 860, 1.5), (7.0, 1440, 840, 1.45), (9.0, 1450, 860, 1.5),
        (11.2, 1450, 820, 1.35), (12.2, 1480, 700, 1.0), (15.0, 1480, 720, 1.0), (16.6, 1440, 800, 1.35), (19.0, 1450, 800, 1.4),
        (21.8, 1440, 820, 1.45)])
    for t0 in (FALL[1], LAND, FLIP1, FALL2[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 6
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1460, 760, 1.3), (1.0, 1480, 840, 1.32), (7.0, 1490, 820, 1.3), (9.0, 1500, 820, 1.3),
                              (11.2, 1500, 790, 1.24), (12.2, 1500, 700, 1.0), (15.0, 1500, 720, 1.0), (16.6, 1490, 790, 1.28),
                              (19.0, 1490, 780, 1.28), (21.8, 1490, 810, 1.32)])
    for t0 in (FALL[1], LAND, FLIP1, FALL2[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 6
    return cx, cy, z

# ---------------------------------------------------------------- sound
def jingle(snd, t0, gain=0.06):
    r = random.Random(int(t0 * 100))
    for j in range(10): snd.add(snd.tok(r.uniform(2600, 3400), 0.05), t0 + j * 0.055, gain, 0.4 - j * 0.08)
    for i, m in enumerate([88, 91, 96]): snd.add(snd.musicbox(m, 1.0, 4.0), t0 + 0.1 + i * 0.1, 0.05, 0.3 - i * 0.2)

def score(snd):
    snd.chords([
        (0.0, 1.5, [57, 60, 64], 45), (1.5, 2.4, [53, 57, 60], 41), (2.4, 3.8, [55, 59, 62], 43),
        (3.8, 7.3, [57, 60, 64], 45), (7.3, 8.0, [50, 53, 57], 38), (8.0, 8.95, [53, 56, 60], 41),
        (8.95, 11.0, [55, 59, 62, 65], 43), (11.0, 13.4, [53, 57, 60, 64], 41), (13.4, 21.6, [60, 64, 67, 71], 48)])
    # hook: jingle far above ... whistle down ... THUD, bounce
    jingle(snd, 0.0, 0.07)
    snd.add(snd.boing(1400, 500, 0.45), 0.0, 0.06, 0.2)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.add(snd.thump(), FALL[1], 0.10, 0.2); snd.add(snd.tok(500, 0.07), FALL[1], 0.12, 0.2)
    snd.add(snd.boing(350, 800, 0.4), FALL[1] + 0.02, 0.05, 0.3)
    snd.add(snd.tok(600, 0.06), BOUNCE[1], 0.10, 0.4); snd.add(snd.thump(), BOUNCE[1], 0.05, 0.4)
    snd.play(THEME, 1.4, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    # it tries to hop back up to the sky ... tiny hop, flop
    snd.add(snd.boing(300, 520, 0.3), ROCK[0] + 0.35 * (ROCK[1] - ROCK[0]), 0.05, 0.3)
    snd.add(snd.boing(500, 250, 0.4), ROCK[0] + 0.65 * (ROCK[1] - ROCK[0]), 0.05, 0.3)
    # joke: big hop ... copy ... HUGE hop, flips, spins upside down
    snd.add(snd.boing(330, 900, 0.5), SHAKE[0] + 0.05, 0.07, -0.2)
    snd.add(snd.tok(700, 0.06), SHAKE[0] + 0.8, 0.06, -0.2)
    snd.add(snd.boing(260, 1200, 0.55), JUMP0, 0.08, 0.3)
    snd.add(snd.noise(0.5, 1500, 5000, lambda x: np.sin(x * math.pi) * 0.6), JUMP0 + 0.1, 0.04, 0.3)
    snd.add(snd.tok(520, 0.06), LAND, 0.12, 0.3); snd.add(snd.thump(), LAND, 0.06, 0.3)
    tt = LAND + 0.05; per = 0.05
    while tt < SPIN1:
        snd.add(snd.tok(1500 + 200 * ((int(tt * 40)) % 2), 0.03), tt, 0.06, 0.35); tt += per; per *= 1.09
    snd.add(snd.noise(SPIN1 - LAND, 1200, 400, lambda x: (1 - x) * 0.6), LAND, 0.05, 0.3)
    snd.add(snd.boing(300, 1000, 0.4), FLIP0, 0.08, 0.3)
    snd.add(snd.tok(600, 0.06), FLIP1, 0.10, 0.3)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... warm, bow pops up
    snd.share_ting(SHARE)
    snd.add(snd.boing(300, 1000, 0.45), LIT0 + 0.1, 0.07, 0.3)
    for i, m in enumerate([72, 76, 79, 84, 88]): snd.add(snd.musicbox(m, 1.4, 2.5), LIT0 + 0.2 + i * 0.12, 0.07, 0.3 - i * 0.1)
    snd.add(snd.boing(380, 900, 0.4), GHOP[0], 0.06, 0.3)
    # PEAK: the lid pops, little lights fly to every dark window
    snd.add(snd.boing(400, 1200, 0.35), OPEN0, 0.07, 0.3); snd.add(snd.tok(900, 0.05), OPEN0 + 0.05, 0.08, 0.3)
    snd.add(snd.noise(0.8, 1000, 6000, lambda x: np.sin(x * math.pi) * 0.6), OPEN0 + 0.1, 0.04, 0.3)
    for i in range(0, NW, 2):
        m = PENTA[(i // 2) % len(PENTA)]
        snd.add(snd.musicbox(m + 12, 0.9, 4.5), LAUNCH[i] + LTRAV, 0.035, -0.5 + (i / max(1, NW)) * 1.0)
    snd.play(THEME_B, OPEN0 + 0.3, 0.25, 0.08, pan=0.2)
    snd.add(snd.noise(1.6, 800, 6000, lambda x: np.exp(-x * 2.5)), BURST, 0.07, 0.0)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), BURST + i * 0.07, 0.08, -0.4 + i * 0.16)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.tok(700, 0.05), CLOSE0 + 0.25, 0.07, 0.3)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # loop: jingle again ... a tiny gift falls, he hops; thud; ting
    jingle(snd, JINGLE, 0.06)
    snd.add(snd.boing(1500, 600, 0.45), FALL2[0], 0.05, 0.1)
    snd.add(snd.boing(500, 1100, 0.3), HOP3[0] + 0.03, 0.08, -0.2)
    snd.add(snd.tok(700, 0.06), FALL2[1], 0.10, 0.1); snd.add(snd.thump(), FALL2[1], 0.05, 0.1)
    snd.add(snd.musicbox(88, 1.4, 2.5), 20.5, 0.07, 0.3); snd.add(snd.musicbox(91, 1.4, 2.5), 20.65, 0.06, -0.3)
    snd.ambience()
    snd.title_music()
