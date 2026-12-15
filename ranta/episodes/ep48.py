"""Episode 48 "Little Bun, Big Puff"
Beat: frame 0 -> a frosty bamboo steamer lid sits next to Ranta and RATTLES (something is hiding inside, shivering);
      at 0.5 s it pops up and two cold little eyes peek out; Ranta surprise-hops back. The lid slides off: a little
      steamed bun, gray-blue, cold and flat.
      -> Ranta stares -> the bun tries to puff itself up ... a tiny cold "pff" and it sinks flat again. sad.
      -> JOKE: Ranta shows it how: a big deep breath (he puffs up tall, flame big); the bun copies, puffs up round ...
         and goes PFFFFT like a balloon, flat as a pancake, eyes blinking. Ranta winces, leans in, nudges it (boing).
      -> still cold -> sad (blue flame) -> idea
      -> THE SHARE: flame to the top swirl of the bun, a spark jumps (ting-ting) -> it turns warm and white and
         PUFFS up big and soft, steam curls rise
      -> PEAK (new): three big puffs of warm steam rise into the sky and join into one big glowing HEART over the city;
         the whole city below turns warm
      -> one little warm puff floats down from the heart into Ranta's flame -> 1.35 -> face front, grin, hops (bun hops)
      -> loop: the bun's happy hop flips the lid up, it lands back over the bun (clap) and two (now happy) eyes peek out,
         like frame 0; Ranta hops in surprise again, then grins
Changes vs ep45-47: first image (something hiding under a rattling lid; not dark eyes, wrapped up, sliding in),
partner type (food: a steamed bun; ep45 animal, ep46 decoration, ep47 toy), title form ("Little X, Big Y"),
peak (steam rises into one big glowing heart; not a ring, a tree, a snowfall).
Refs: USE NEXT 1 (one tiny joke: the copy-puff goes pfffft, flat as a pancake), 2 (loop: peeks out of the lid like frame 0).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 48
EP_TITLE = "Little Bun, Big Puff"
SYNOPSIS = "Something is shaking under a lid on the roof. It is a little bun, too cold to puff up, and when it tries, it goes flat! Ranta shares a spark, and its warm steam makes a big heart over the city."
STORY = 21.8
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (3.7, 7.2, "Puff... pfff!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 14.0
EGG_POS = (1110, GROUND - 2)

def stars(): return base_stars(seed=484)

RX0, RXB, RX1, RX2 = 1280, 1230, 1290, 1320
HX0 = 1580
LIDX = 1730                         # where the lid rests on the roof
GS = 1.25
PEEK = 0.5
HOP1 = (0.5, 1.15)
LIDOFF = (1.1, 1.5)
WALK1 = (1.5, 2.1)
ROCK = (2.4, 3.4)
SHAKE = (3.8, 4.7)
COPY0, TIP0, TIP1 = 4.8, 5.3, 5.6
PUSH0, PUSH1 = 6.4, 7.0
SAD0, IDEA0 = 7.2, 8.0
WALK2 = (8.5, 8.75)
SHARE = 8.95
LIT0 = 9.25
GHOP = (10.2, 10.7)
FOUNT0, FOUNT1 = 11.0, 12.9
BURST = 12.9
FALL0 = 13.1
DROP0, FWOOM = 15.0, 16.2
FRONT = 16.8
JOY = (17.3, 18.1)
FLIP = (19.0, 19.6)
PEEK2 = (19.95, 20.4)
HOP3 = (19.6, 20.2)

GOLD = (255, 214, 120)
COLS = [(255, 236, 170), (255, 200, 120), (190, 220, 255), (255, 170, 200), (255, 250, 230)]
BUN_COLD = (168, 178, 204); BUN_WARM = (255, 246, 228)
BAMBOO = (214, 170, 100); BAMBOO_D = (160, 116, 64)
HEART_XY = (1460, 330)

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

def surprise(st, t, t0, t1, x0, x1):
    k = seg(t, t0, t1)
    st.update(x=lerp(x0, x1, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
              squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=1.0, looky=0.4)

# ---------------------------------------------------------------- the bun
def bun_state(t):
    b = dict(x=HX0, y=GROUND, sq=0.86, lit=0.0, puff=0.0, eyes="open", mouth="sad", lx=-0.8, ly=-0.4, shiver=1.0, cheek=0.0)
    if t < PEEK: b.update(eyes="closed", mouth="line")
    elif t < WALK1[0]: b.update(eyes="open", mouth="o", lx=-1.0, ly=-0.3)
    elif t < ROCK[0]: b.update(lx=-1.0, ly=-0.6)
    elif t < ROCK[1]:                                    # tries to puff itself up ... pff
        k = seg(t, ROCK[0], ROCK[1])
        up = math.sin(clamp(k / 0.6) * math.pi / 2) if k < 0.6 else 1 - ease(seg(k, 0.6, 0.8))
        b.update(sq=0.86 + 0.14 * up, eyes="closed", mouth="line" if k < 0.6 else "o", cheek=up)
    elif t < SHAKE[0]: b.update(mouth="sad", lx=0.0, ly=1.0, sq=0.86 - 0.05 * ease(seg(t, ROCK[1], ROCK[1] + 0.3)))
    elif t < COPY0: b.update(mouth="o", lx=-1.0, ly=-0.6, sq=0.82)
    elif t < TIP0:                                       # copies the big breath ... rounder and rounder
        k = ease(seg(t, COPY0, TIP0))
        b.update(sq=0.82 + 0.45 * k, eyes="closed", mouth="line", cheek=1.0)
    elif t < PUSH0:                                      # PFFFFT - flat as a pancake
        k = ease_out(seg(t, TIP0, TIP1))
        sq = lerp(1.27, 0.5, k)
        if t > TIP1: sq = 0.5 + 0.04 * math.sin(t * 18) * (1 - seg(t, TIP1, TIP1 + 0.6))
        b.update(sq=sq, mouth="o", eyes="open" if t > TIP1 + 0.25 else "closed", lx=-1.0, ly=0.0, shiver=0.3)
        if t > TIP1 + 0.25: b["blinky"] = True
    elif t < PUSH1 + 0.3:                                # Ranta nudges it - boing, back up
        k = seg(t, PUSH0 + 0.2, PUSH1)
        b.update(sq=lerp(0.5, 0.86, ease(k)) + 0.08 * math.sin(seg(t, PUSH1, PUSH1 + 0.3) * math.pi * 2) * (t > PUSH1), mouth="o", lx=-1.0, ly=-0.4)
    elif t < SHARE: b.update(mouth="sad", lx=0.0, ly=1.0, sq=0.86 - 0.04 * ease(seg(t, SAD0, SAD0 + 0.5)))
    else:
        b.update(mouth="o", lx=-1.0, ly=-0.8, sq=0.82)
        b["lit"] = ease(seg(t, LIT0, LIT0 + 0.5)); b["shiver"] = 1 - b["lit"]
        if t >= LIT0:
            k = seg(t, LIT0, LIT0 + 0.6)
            b.update(eyes="happy", mouth="smile", sq=lerp(0.82, 1.12, ease_out(k)) + 0.06 * math.sin(k * math.pi * 3) * (1 - k), puff=ease(k))
        if t >= LIT0 + 0.8: b.update(eyes="open", lx=0.0, ly=-1.0)
        if GHOP[0] <= t < GHOP[1]:
            k = seg(t, GHOP[0], GHOP[1]); b.update(y=GROUND - math.sin(k * math.pi) * 50, eyes="happy")
        if FOUNT0 <= t < BURST + 0.6: b.update(mouth="o", lx=0.0, ly=-1.0, sq=1.12 + 0.05 * math.sin(t * 9))
        if t >= BURST + 0.6: b.update(eyes="happy", mouth="smile")
        if DROP0 <= t < FWOOM: b.update(eyes="open", lx=-1.0, ly=-0.6)
        if t >= FRONT: b.update(eyes="happy", mouth="smile")
        for h0 in JOY + (FLIP[0] - 0.5,):
            if h0 <= t < h0 + 0.55:
                k = seg(t, h0, h0 + 0.55); b["y"] = GROUND - math.sin(k * math.pi) * 60
        if FLIP[0] <= t < FLIP[1]: b.update(eyes="open", mouth="o", lx=1.0, ly=-1.0)
        if t >= FLIP[1] - 0.05: b.update(sq=0.9, eyes="open" if t < PEEK2[1] + 0.3 else "happy", mouth="smile", lx=-1.0, ly=-0.3)
    b["shiver"] *= 1.0 if t < SHARE else 0.0
    return b

def lid_state(t):
    """bamboo steamer lid: x, bottom y, rotation, visible"""
    L = dict(x=HX0, y=GROUND, rot=0.0, on=True)
    if t < PEEK: L["x"] = HX0 + 3 * math.sin(t * 70); L["rot"] = 2.5 * math.sin(t * 55)
    elif t < LIDOFF[0]:
        k = seg(t, PEEK, PEEK + 0.25)
        L["y"] = GROUND - 120 * ease_out(k) + 6 * math.sin(t * 40) * (t > PEEK + 0.25)
        L["rot"] = 3 * math.sin(t * 30)
    elif t < LIDOFF[1]:                                   # it slides off to the right and drops flat
        k = seg(t, LIDOFF[0], LIDOFF[1])
        L.update(x=lerp(HX0, LIDX, ease(k)), y=lerp(GROUND - 120, GROUND, ease_in(k)) - math.sin(k * math.pi) * 40, rot=-28 * math.sin(k * math.pi))
    elif t < FLIP[0]: L.update(x=LIDX)
    elif t < FLIP[1]:                                     # the happy hop flips it up ... and back over the bun
        k = seg(t, FLIP[0], FLIP[1])
        L.update(x=lerp(LIDX, HX0, ease(k)), y=lerp(GROUND, GROUND, k) - math.sin(k * math.pi) * 260, rot=360 * ease(k))
    elif t < PEEK2[0]:
        k = seg(t, FLIP[1], FLIP[1] + 0.2); L["y"] = GROUND - 10 * math.sin(k * math.pi)
    else:
        k = seg(t, PEEK2[0], PEEK2[1]); L["y"] = GROUND - 120 * ease_out(k)
    return L

def draw_bun(frame, t, b):
    S = 900; lay = Image.new("RGBA", (S, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 450, 540
    sq = b["sq"]; sx, sy = GS / sq ** 0.45, GS * sq
    sv = 2.0 * b["shiver"] * math.sin(t * 60)
    X = lambda v: ox + v * sx + sv
    Y = lambda v: oy + v * sy
    lit = b["lit"]
    body = mix(BUN_COLD, BUN_WARM, lit)
    W, H = 104, 150
    # dome body: half-ellipse on a short straight base
    CY = -60; RY = H + CY
    d.chord((X(-W) - 5, Y(-H) - 5, X(W) + 5, Y(CY + RY) + 5), 180, 360, fill=INK)
    d.rectangle((X(-W) - 5, Y(CY) - 1, X(W) + 5, Y(0) + 4), fill=INK)
    d.chord((X(-W), Y(-H), X(W), Y(CY + RY)), 180, 360, fill=body + (255,))
    d.rectangle((X(-W), Y(CY) - 1, X(W), Y(-1)), fill=body + (255,))
    d.rounded_rectangle((X(-W) - 5, Y(-26), X(W) + 5, Y(4)), radius=int(14 * GS), fill=INK)
    d.rounded_rectangle((X(-W), Y(-24), X(W), Y(-1)), radius=int(12 * GS), fill=mix(body, (200, 180, 160), 0.15) + (255,))
    # top swirl (pleats)
    tx, ty = 0, -H - 2
    for j in range(5):
        a = math.pi * (0.15 + 0.7 * j / 4)
        x0, y0 = math.cos(a) * 58, -H + 30 + 18 * abs(math.cos(a))
        d.line((X(x0), Y(-y0 * -1 if False else y0), X(tx + math.cos(a) * 8), Y(ty + 6)), fill=mix((90, 90, 120), (200, 170, 150), lit) + (255,), width=4)
    d.ellipse((X(-9), Y(ty - 6), X(9), Y(ty + 10)), fill=INK)
    d.ellipse((X(-5), Y(ty - 2), X(5), Y(ty + 6)), fill=body + (255,))
    # sheen
    d.arc((X(-W + 22), Y(-H + 18), X(W - 22), Y(-H + 2 * (H - 60) - 18)), 210, 245, fill=(255, 255, 255, int(110 + 100 * lit)), width=6)
    # face
    ey = -62; lx, ly = b["lx"] * 5, b["ly"] * 4
    bl = blink_at(t, [3.0, 6.1, 6.5, 12.0, 18.6])
    for side in (-1, 1):
        ex = side * 30 + lx
        if b["eyes"] == "open" and bl < 0.5:
            d.ellipse((X(ex) - 9, Y(ey + ly) - 12, X(ex) + 9, Y(ey + ly) + 12), fill=(40, 22, 30, 255))
            d.ellipse((X(ex) - 6, Y(ey + ly) - 9, X(ex), Y(ey + ly) - 3), fill=(255, 255, 255, 255))
        elif b["eyes"] == "happy":
            d.arc((X(ex) - 12, Y(ey) - 8, X(ex) + 12, Y(ey) + 12), 200, 340, fill=INK, width=5)
        else:
            d.arc((X(ex) - 12, Y(ey) - 12, X(ex) + 12, Y(ey) + 4), 20, 160, fill=INK, width=5)
        cr = 11 + 8 * b["cheek"]
        cx = X(side * (54 + 8 * b["cheek"]) + lx * 0.5); cy = Y(-42)
        d.ellipse((cx - cr, cy - cr * 0.6, cx + cr, cy + cr * 0.6), fill=mix((190, 130, 150), (255, 160, 160), lit) + (210,))
    mx, my = X(lx * 0.8), Y(-40 + ly)
    if b["cheek"] > 0.5 and b["mouth"] == "line":           # cheeks full of air
        d.ellipse((mx - 7, my - 5, mx + 7, my + 5), fill=INK)
    elif b["mouth"] == "smile": d.arc((mx - 13, my - 12, mx + 13, my + 9), 20, 160, fill=INK, width=4)
    elif b["mouth"] == "o": d.ellipse((mx - 7, my - 6, mx + 7, my + 9), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif b["mouth"] == "line": d.line((mx - 10, my + 2, mx + 10, my + 2), fill=INK, width=4)
    else: d.arc((mx - 12, my, mx + 12, my + 16), 205, 335, fill=INK, width=4)
    if lit < 0.6:                                          # frost
        fa = int(210 * (1 - lit / 0.6))
        for (fx, fy) in ((-70, -120), (66, -110), (-88, -60), (84, -50), (20, -140), (-30, -136), (40, -80)):
            d.ellipse((X(fx) - 6, Y(fy) - 6, X(fx) + 6, Y(fy) + 6), fill=(230, 242, 255, fa))
    if lit > 0.02: add_glow(frame, b["x"], b["y"] - 90 * GS * sq, int(300 + 80 * b["puff"]), (255, 214, 150), 0.45 * lit)
    paste(frame, lay, b["x"] - ox, b["y"] - oy)

def bun_top(b): return b["x"], b["y"] - 150 * GS * b["sq"]

def draw_lid(frame, t, L):
    lay = Image.new("RGBA", (640, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, by = 320, 420
    W, H = 136 * GS, 142 * GS
    cold = mix((150, 150, 170), BAMBOO, 0.55)
    col = mix(cold, BAMBOO, ease(seg(t, LIT0, LIT0 + 0.8)))
    d.chord((cx - W - 5, by - H - 5, cx + W + 5, by + H + 5), 180, 360, fill=INK)
    d.chord((cx - W, by - H, cx + W, by + H), 180, 360, fill=col + (255,))
    for j in range(1, 4):                                   # weave rings
        yy = by - H * j / 4.0
        hw = W * math.sqrt(max(0, 1 - ((by - yy) / H) ** 2))
        d.line((cx - hw + 10, yy, cx + hw - 10, yy), fill=mix(col, BAMBOO_D, 0.6) + (255,), width=4)
    d.rounded_rectangle((cx - W - 8, by - 28, cx + W + 8, by + 6), radius=10, fill=INK)
    d.rounded_rectangle((cx - W - 3, by - 23, cx + W + 3, by + 1), radius=8, fill=mix(col, BAMBOO_D, 0.35) + (255,))
    d.rounded_rectangle((cx - 24, by - H - 20, cx + 24, by - H + 8), radius=8, fill=INK)
    d.rounded_rectangle((cx - 19, by - H - 15, cx + 19, by - H + 3), radius=6, fill=mix(col, BAMBOO_D, 0.3) + (255,))
    if t < SHARE:                                           # frost on the lid
        for (fx, fy) in ((-90, -60), (70, -110), (-30, -140), (110, -40), (-130, -30)):
            d.ellipse((cx + fx - 6, by + fy - 6, cx + fx + 6, by + fy + 6), fill=(230, 242, 255, 190))
    if L["rot"]: lay = lay.rotate(L["rot"], resample=Image.BICUBIC, center=(cx, by - H / 2))
    paste(frame, lay, L["x"] - cx, L["y"] - by)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < HOP1[0]:                                       # the lid next to him rattles
        st.update(mouth="o", lookx=1.0, looky=0.4)
    elif t < HOP1[1]:
        surprise(st, t, HOP1[0], HOP1[1], RX0, RXB)
    elif t < WALK1[0]:
        k = seg(t, HOP1[1], HOP1[1] + 0.25)
        st.update(x=RXB, mouth="o" if t < 1.35 else "line", squash=1 - 0.08 * math.sin(k * math.pi)); look_at(st, HX0, GROUND - 120)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st.update(mouth="line", lean=0.06 * st["walking"]); look_at(st, HX0, GROUND - 120)
    elif t < SHAKE[0]:
        st.update(x=RX1, mouth="line", lean=0.08 * ease(seg(t, WALK1[1], ROCK[0]))); look_at(st, HX0, GROUND - 150)
        if ROCK[0] <= t < ROCK[1]: st["mouth"] = "o"; look_at(st, HX0, GROUND - 200)
    elif t < SHAKE[1]:                                    # JOKE part 1: "like this!" - one big deep breath
        k = seg(t, SHAKE[0], SHAKE[1])
        inh = math.sin(clamp(k / 0.7) * math.pi / 2) if k < 0.7 else 1 - ease(seg(k, 0.7, 1.0))
        st.update(x=RX1, mouth="line" if k < 0.7 else "o", squash=1 - 0.13 * inh, flame=1.0 + 0.5 * inh, lookx=0.0, looky=-0.2)
    elif t < TIP0:
        st.update(x=RX1, mouth="smile"); look_at(st, HX0, GROUND - 180)
    elif t < PUSH0:                                       # PFFFT - the gust ruffles his flame
        k = seg(t, TIP0, TIP0 + 0.6)
        st.update(x=RX1, mouth="o", flame=1.0 + 0.4 * math.sin(k * math.pi), lean=-0.10 * math.sin(k * math.pi),
                  squash=1 - 0.06 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.3)
        if t > TIP1 + 0.5: st["mouth"] = "line"
    elif t < PUSH1 + 0.2:                                 # leans in and nudges it
        st.update(x=RX1, mouth="line", lean=0.22 * math.sin(clamp((t - PUSH0 - 0.1) / 0.7) * math.pi)); look_at(st, HX0, GROUND - 100)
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
        elif t < FOUNT0:                                  # THE SHARE, then the bun puffs up
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.28 * ease(seg(t, WALK2[0], SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))), lookx=1.0, looky=0.0,
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            if t >= LIT0: st.update(mouth="o" if t < LIT0 + 0.8 else "grin"); look_at(st, HX0, GROUND - 180)
        elif t < DROP0:
            st.update(flame=0.32, glassb=0.72, mouth="o" if t < BURST else "grin")
            if t < BURST: look_at(st, HX0, lerp(GROUND - 300, 200, seg(t, FOUNT0, BURST)))
            else: st.update(lookx=0.3 * math.sin(t * 1.5), looky=-0.9)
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
            if FLIP[0] <= t < HOP3[0]:
                L = lid_state(t); look_at(st, L["x"], L["y"] - 120); st["mouth"] = "o"
            if HOP3[0] <= t < HOP3[1]:
                k = seg(t, HOP3[0], HOP3[1])
                st.update(mouth="o", y=GROUND - math.sin(k * math.pi) * 80, flame=1.35 + 0.4 * math.sin(k * math.pi), lookx=1.0, looky=0.4)
            if t >= HOP3[1]: st.update(mouth="grin", lookx=0.5, looky=0.2)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
def heart_pts(cx, cy, s, n=48):
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * s, cy - y * s))
    return pts

def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    x = lerp(HEART_XY[0], RX2, k) + math.sin(k * math.pi * 2) * 60
    return x, lerp(HEART_XY[1] + 120, GROUND - (372 + 110 * 0.32) * 1.25 + 20, k)

PUFFS = [(FOUNT0 + i * 0.55, (-1) ** i * 0.6) for i in range(3)]
SPARK = [(random.Random(500 + i).uniform(0, 6.28), random.Random(600 + i).uniform(0.6, 1.4)) for i in range(40)]

def heart_scale(t):
    if t < FOUNT0 + 1.6: return 0.0
    return 11.0 * ease_out(seg(t, FOUNT0 + 1.6, BURST + 0.3)) + 0.5 * math.sin(t * 3) * (t > BURST + 0.3)

def draw_scene(frame, t, rs):
    b = bun_state(t); L = lid_state(t)
    if t >= BURST:                                      # the whole city turns warm under the heart
        a = ease(seg(t, BURST, BURST + 2.0))
        add_glow(frame, 1500, GROUND - 80, 1000, (255, 196, 140), 0.24 * a)
        add_glow(frame, HEART_XY[0], HEART_XY[1], 700, (255, 170, 170), 0.22 * a)
    d = ImageDraw.Draw(frame, "RGBA")
    d.ellipse((b["x"] - 140, GROUND - 10, b["x"] + 140, GROUND + 14), fill=(10, 8, 20, 90))
    lid_over = t < LIDOFF[0] or t >= FLIP[1] - 0.05
    if not lid_over: draw_lid(frame, t, L)
    hidden = (t < PEEK) or (FLIP[1] - 0.05 <= t < PEEK2[0])
    if not hidden: draw_bun(frame, t, b)
    if lid_over: draw_lid(frame, t, L)

def draw_front(frame, t, rs):
    b = bun_state(t)
    d = ImageDraw.Draw(frame, "RGBA")
    if t < PEEK:                                         # rattle lines + cold breath puffs from under the lid
        for s in (-1, 1):
            x = HX0 + s * 190; y0 = GROUND - 120
            d.arc((x - 18, y0 - 30, x + 18, y0 + 30), 270 - 60 if s > 0 else 90 - 60, 270 + 60 if s > 0 else 90 + 60, fill=(210, 228, 255, 200), width=5)
    for t0, x0 in ((FLIP[1], HX0), (LIDOFF[1], LIDX)):   # clap
        if t0 - 0.05 <= t < t0 + 0.4:
            k = seg(t, t0 - 0.05, t0 + 0.4)
            for j in range(6):
                a = -math.pi * (0.1 + 0.8 * j / 5); dist = 120 + 60 * ease_out(k)
                x = x0 + math.cos(a) * dist; y = GROUND - 20 + math.sin(a) * 50 * ease_out(k); r = 8 * (1 - k)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 236, 220, int(220 * (1 - k))))
    if ROCK[1] - 0.25 <= t < ROCK[1] + 0.6:              # tiny cold "pff"
        k = seg(t, ROCK[1] - 0.25, ROCK[1] + 0.6)
        for j in range(3):
            x = HX0 + (j - 1) * 20; y = GROUND - 230 - 50 * ease_out(k) - j * 10; r = 8 + 8 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(170, 176, 200, int(150 * (1 - k))))
    if SHAKE[0] <= t < SHAKE[1]:                         # breath-in lines around Ranta
        k = seg(t, SHAKE[0], SHAKE[1])
        if k < 0.7:
            for s in (-1, 1):
                for j in range(2):
                    x = rs["x"] + s * (210 - 40 * (k / 0.7) + j * 26); y0 = GROUND - 320 + j * 40
                    d.line((x, y0, x + s * 30, y0), fill=(255, 236, 190, 200), width=5)
    if TIP0 <= t < TIP1 + 0.5:                           # PFFFFT - air whooshes out the top in loops
        k = seg(t, TIP0, TIP1 + 0.5); tx, ty = bun_top(b)
        for j in range(7):
            kk = clamp(k * 1.4 - j * 0.07)
            if 0 < kk < 1:
                a = kk * 9 + j
                x = tx + math.cos(a) * 60 * kk - 140 * kk; y = ty - 280 * kk + math.sin(a) * 40 * kk; r = 16 - 6 * kk
                d.ellipse((x - r, y - r, x + r, y + r), fill=(210, 218, 236, int(200 * (1 - kk))))
    if TIP1 - 0.05 <= t < TIP1 + 0.6:                    # flat splat lines
        k = seg(t, TIP1 - 0.05, TIP1 + 0.6)
        for s in (-1, 1):
            x = HX0 + s * (170 + 40 * ease_out(k))
            d.line((x, GROUND - 20, x + s * 34, GROUND - 26), fill=(230, 236, 255, int(220 * (1 - k))), width=5)
    if SHARE - 0.15 <= t < SHARE + 0.45:                 # THE SHARE: a spark jumps to the bun
        fx, fy = flame_tip(rs); ex, ey = bun_top(b)
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.2, SHARE + 0.45)))
        k = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 50
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if LIT0 <= t < LIT0 + 1.2:                           # warm burst
        kk = seg(t, LIT0, LIT0 + 1.2); cx, cy = HX0, GROUND - 120
        add_glow(frame, cx, cy, 380 * ease_out(kk), (255, 200, 110), 0.5 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = cx + math.cos(a) * dist; y = cy + math.sin(a) * dist * 0.7; rr = 7 * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 230, 170, int(255 * (1 - kk))))
    if t >= LIT0 + 0.3:                                  # gentle steam curls from the warm bun
        tx, ty = bun_top(b)
        for j in range(3):
            ph = (t * 0.7 + j / 3) % 1
            x = tx + (j - 1) * 30 + 14 * math.sin(ph * 8 + j); y = ty - 20 - 150 * ph; r = 9 + 10 * ph
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 240, int(150 * math.sin(ph * math.pi))))
    if FOUNT0 <= t < BURST + 0.4:                        # PEAK: three big warm puffs rise and join up high
        tx, ty = bun_top(b)
        for i, (t0, sp) in enumerate(PUFFS):
            if t0 <= t:
                k = ease(seg(t, t0, t0 + 1.5))
                x = lerp(tx, HEART_XY[0] + sp * 120, k) + 40 * math.sin(k * math.pi * 2 + i)
                y = lerp(ty - 30, HEART_XY[1], k)
                r = 30 + 50 * k
                fade = 1 - seg(t, BURST - 0.1, BURST + 0.4)
                add_glow(frame, x, y, int(r * 2.4), (255, 226, 190), 0.45 * fade)
                for q in range(3):
                    qx = x + (q - 1) * r * 0.6; qy = y + (q % 2) * r * 0.25
                    d.ellipse((qx - r * 0.6, qy - r * 0.6, qx + r * 0.6, qy + r * 0.6), fill=(255, 248, 236, int(230 * fade)))
    hs = heart_scale(t)
    if hs > 0.3:                                         # the big glowing heart over the city
        hx, hy = HEART_XY
        a = ease(seg(t, FOUNT0 + 1.6, BURST))
        add_glow(frame, hx, hy, int(hs * 34), (255, 190, 170), 0.65 * a)
        d.polygon(heart_pts(hx, hy, hs + 0.6), fill=(255, 236, 220, int(120 * a)))
        d.polygon(heart_pts(hx, hy, hs), fill=(255, 214, 200, int(235 * a)))
        d.polygon(heart_pts(hx - hs * 3, hy - hs * 3, hs * 0.35), fill=(255, 250, 244, int(200 * a)))
    if BURST <= t < BURST + 1.4:                         # it glows on - sparkles ring out
        kk = seg(t, BURST, BURST + 1.4)
        add_glow(frame, HEART_XY[0], HEART_XY[1], int(300 + 700 * ease_out(kk)), (255, 226, 190), 0.6 * (1 - kk))
        for j in range(16):
            a = j / 16 * 6.283 + 0.2; dist = 200 + 300 * ease_out(kk)
            x = HEART_XY[0] + math.cos(a) * dist; y = HEART_XY[1] + math.sin(a) * dist * 0.8
            d.polygon(star_poly(x, y, 13 * (1 - kk) + 2, t * 3 + j), fill=COLS[j % 5] + (int(255 * (1 - kk)),))
    if t >= BURST:                                       # twinkles around the heart
        a = ease(seg(t, BURST, BURST + 1.0))
        for i, (ph, sp) in enumerate(SPARK):
            ang = ph + t * 0.25 * sp; rr = 260 + 120 * math.sin(t * sp + i)
            x = HEART_XY[0] + math.cos(ang) * rr; y = HEART_XY[1] + math.sin(ang) * rr * 0.6
            tw = 0.5 + 0.5 * math.sin(t * 4 * sp + i)
            d.ellipse((x - 3 - 2 * tw, y - 3 - 2 * tw, x + 3 + 2 * tw, y + 3 + 2 * tw), fill=COLS[i % 5] + (int(220 * a * tw),))
    if DROP0 <= t < FWOOM + 0.02:                        # one little warm puff floats down to his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 190), 0.75 * gg + 0.15)
        d.polygon(heart_pts(x, y, 2.2), fill=(255, 236, 226, int(255 * max(0.3, gg))))
    if FWOOM <= t < FWOOM + 1.6:                         # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=COLS[j % 5] + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1460, 860, 1.5), (1.4, 1440, 860, 1.5), (7.0, 1440, 840, 1.45), (9.0, 1450, 860, 1.5),
        (10.8, 1450, 820, 1.35), (12.0, 1460, 640, 1.0), (15.4, 1460, 680, 1.0), (16.6, 1440, 800, 1.35), (19.0, 1450, 820, 1.4),
        (21.8, 1440, 840, 1.5)])
    for t0 in (LIDOFF[1], TIP1, FLIP[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1490, 840, 1.32), (1.4, 1480, 840, 1.3), (7.0, 1490, 820, 1.3), (9.0, 1500, 820, 1.3),
                              (10.8, 1500, 790, 1.24), (12.0, 1500, 680, 1.0), (15.2, 1500, 700, 1.0), (16.6, 1490, 790, 1.28),
                              (21.8, 1490, 820, 1.32)])
    for t0 in (LIDOFF[1], TIP1, FLIP[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.5, [57, 60, 64], 45), (1.5, 2.4, [53, 57, 60], 41), (2.4, 3.8, [55, 59, 62], 43),
        (3.8, 7.2, [57, 60, 64], 45), (7.2, 8.0, [50, 53, 57], 38), (8.0, 8.95, [53, 56, 60], 41),
        (8.95, 11.0, [55, 59, 62, 65], 43), (11.0, 12.9, [53, 57, 60, 64], 41), (12.9, 21.6, [60, 64, 67, 71], 48)])
    # hook: rattle-rattle under the lid ... it pops up, he hops
    for j in range(8): snd.add(snd.tok(1700 + 250 * (j % 2), 0.025), 0.0 + j * 0.06, 0.09, 0.3)
    snd.add(snd.musicbox(64, 2.0, 2.0), 0.0, 0.05, -0.3)
    snd.add(snd.boing(500, 1100, 0.3), PEEK, 0.08, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), HOP1[0] + 0.05, 0.07, -0.2)
    snd.add(snd.tok(600, 0.06), LIDOFF[1], 0.12, 0.5); snd.add(snd.thump(), LIDOFF[1], 0.06, 0.5)
    snd.play(THEME, 1.4, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    # it tries to puff ... pff
    snd.add(snd.boing(300, 520, 1.1), ROCK[0] + 0.1, 0.04, 0.3)
    snd.add(snd.noise(0.4, 1500, 4000, lambda x: np.sin(x * math.pi) * 0.6), ROCK[1] - 0.25, 0.05, 0.3)
    snd.add(snd.boing(500, 250, 0.4), ROCK[1] + 0.05, 0.05, 0.3)
    # joke: big breath ... copy ... PFFFFT
    snd.add(snd.boing(260, 700, 0.6), SHAKE[0], 0.06, -0.2)
    snd.add(snd.noise(0.25, 1500, 4000, lambda x: np.sin(x * math.pi) * 0.5), SHAKE[0] + 0.65, 0.04, -0.2)
    snd.add(snd.boing(260, 760, 0.5), COPY0, 0.06, 0.3)
    snd.add(snd.boing(900, 200, 0.6), TIP0, 0.08, 0.3)
    snd.add(snd.noise(0.6, 600, 3000, lambda x: (1 - x) * (0.6 + 0.4 * np.sin(x * 60))), TIP0, 0.08, 0.3)
    snd.add(snd.thump(), TIP1, 0.08, 0.3); snd.add(snd.musicbox(84, 0.4, 8.0), TIP1 + 0.05, 0.06, 0.3)
    snd.add(snd.boing(300, 900, 0.35), PUSH1 - 0.1, 0.07, 0.2)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.1, 0.30, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... warm, puff
    snd.share_ting(SHARE)
    snd.add(snd.boing(300, 1000, 0.45), LIT0 + 0.1, 0.07, 0.3)
    for i, m in enumerate([72, 76, 79, 84, 88]): snd.add(snd.musicbox(m, 1.4, 2.5), LIT0 + 0.2 + i * 0.12, 0.07, 0.3 - i * 0.1)
    snd.add(snd.noise(1.5, 2000, 6000, lambda x: np.sin(x * math.pi) * 0.5), LIT0 + 0.3, 0.04, 0.2)
    snd.add(snd.boing(380, 900, 0.4), GHOP[0], 0.06, 0.3)
    # PEAK: three puffs rise ... the heart glows over the city
    for i, (t0, sp) in enumerate(PUFFS):
        snd.add(snd.noise(1.0, 500, 3000, lambda x: np.sin(x * math.pi) * 0.7), t0, 0.05, 0.2)
        snd.add(snd.musicbox([72, 76, 79][i], 1.2, 3.0), t0 + 0.1, 0.07, 0.2 - 0.2 * i)
    snd.play(THEME_B, FOUNT0 + 0.2, 0.25, 0.08, pan=0.2)
    snd.add(snd.noise(1.6, 800, 6000, lambda x: np.exp(-x * 2.5)), BURST, 0.07, 0.0)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), BURST + i * 0.07, 0.08, -0.4 + i * 0.16)
    for j in range(6): snd.add(snd.musicbox(PENTA[10 - (j * 3) % 11], 1.2, 3.5), FALL0 + 0.4 + j * 0.3, 0.03, -0.4 + 0.15 * j)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # loop: the hop flips the lid ... clap, it lands over the bun; peek
    snd.add(snd.boing(400, 900, 0.3), FLIP[0] - 0.5, 0.06, 0.3)
    snd.add(snd.noise(0.5, 1500, 5000, lambda x: np.sin(x * math.pi) * 0.7), FLIP[0], 0.05, 0.4)
    snd.add(snd.tok(600, 0.06), FLIP[1], 0.13, 0.3); snd.add(snd.thump(), FLIP[1], 0.06, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), HOP3[0] + 0.03, 0.08, -0.2)
    for j in range(4): snd.add(snd.tok(1700 + 250 * (j % 2), 0.025), PEEK2[0] - 0.3 + j * 0.06, 0.07, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), PEEK2[0], 0.07, 0.3)
    snd.add(snd.musicbox(88, 1.4, 2.5), 21.2, 0.07, 0.3)
    snd.ambience()
    snd.title_music()
