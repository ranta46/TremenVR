"""Episode 56 "The Sock That Got Stuck"
Beat: frame 0 -> a little frosty Christmas sock STUCK in a chimney right next to Ranta, only its cuff and face poking out,
      wiggling hard (FWUMP - a puff of snow), Ranta hops back.
      -> Ranta comes close and stares. The sock droops.
      -> JOKE: Ranta leans in and nudges - nothing; nudges harder - POP! the sock shoots out of the chimney, and a little
         orange flies out of it ... and lands BONK on Ranta's head. Squash. Deadpan blink. The orange rolls away.
      -> the sock lies flat beside the chimney, cold and sad -> Ranta sad (blue flame) -> idea
      -> THE SHARE: flame to the sock's cuff, a spark jumps (ting-ting) -> red and white stripes, it fluffs up
      -> it hops right back into the chimney (on purpose this time) and pours a fountain of gold stars into the sky
      -> PEAK (new): the stars draw one big glowing SNOWFLAKE, arm by arm
      -> one star floats down into Ranta's flame -> 1.35 -> face front, grin, both hop
      -> BIG CHANGE (12-23): no loop. NEXT-EPISODE TEASER: the light fades, and on the dark roof to the left a tiny
         shivering shadow (a little tree) blinks two eyes - "?" - Ranta turns to it. End card: "Who is next? Follow to find out"
Changes vs ep53-55: first image (stuck in a chimney, face up; not bouncing in / nose-first in snow / plugged spout),
partner type (Christmas decoration / clothing; ep53 food, ep54 toy, ep55 kitchen thing), title form ("The X That Got Y"),
peak (a star snowflake drawn arm by arm; not becoming the moon / a heart trail / a steam flower).
Refs: USE NEXT 1 (one tiny joke: orange BONK), 2 (frame 0 reads in one second: sock stuck in a chimney, face visible),
4 (series thread: tomorrow's partner teased as a shadow).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 56
EP_TITLE = "The Sock That Got Stuck"
SYNOPSIS = "A little Christmas sock is stuck in a chimney. Ranta helps, and gets a surprise on his head! Then Ranta shares a spark, and the sock draws a big snowflake of stars in the sky."
STORY = 18.6
DUR = STORY + TITLE_LEN
CAPTION = None
END_NOTE = "Who is next? Follow to find out"
MOMENT = (2.2, 5.0, "Bonk!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 11.8
EGG_POS = (1900, GROUND - 2)

def stars(): return base_stars(seed=556)

# chimney
CX, CW, CTOP = 1600, 220, GROUND - 250
# sock layer: local origin = cuff top center; layer center = rotation pivot
SL, SOX, SOY = 440, 200, 90          # layer size, local origin inside the layer
PIV = (220, 220)
P_IN = (CX - 40, CTOP - 165 + (PIV[1] - SOY))       # pivot position when the sock sits in the chimney (cuff top at CTOP-165)
P_LAND = (1560, GROUND - 88)
FLAKE = (1500, GROUND - 790)
RX0, RXB, RX1 = 1250, 1210, 1290
TREE = (1030, GROUND - 168)          # tomorrow's shadow (bottom center, on the far ledge)

WIG = 0.35
DODGE = (0.35, 0.85)
WALK1 = (1.05, 1.45)
DROOP = 1.7
NUDGE1 = (2.1, 2.45)
NUDGE2 = (2.55, 2.85)
POP = 2.85
LAND = 3.55
ORANGE0, BONK = 3.05, 3.7
DEAD = 4.05
SAD0, IDEA0 = 5.0, 5.55
SHARE = 6.15
LIT0 = 6.45
HOPIN = (7.6, 8.25)
FOUNT = (8.35, 9.9)
FLAKE0, ARM_DT = 9.9, 0.24
FLAKE1 = FLAKE0 + 6 * ARM_DT + 0.25
DROP0, FWOOM = 12.0, 12.7
FRONT = 13.2
JOY = (13.7, 14.4)
HFADE = (15.0, 15.9)
TEASE = 15.9
QPOP = 16.6
TURN = 16.3

SOCK_C, SOCK_W = (118, 136, 186), (214, 58, 64)
CUFF_C, CUFF_W = (206, 220, 240), (255, 250, 244)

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

def warm_of(t): return ease(seg(t, LIT0, LIT0 + 0.9)) if t >= SHARE else 0.0

HEAD = (RX1 - 10, GROUND - 470)

def orange_xy(t):
    """the orange: flies out of the sock, BONK on Ranta's head, rolls away left (None when not shown)"""
    if t < ORANGE0 or t > BONK + 1.3: return None
    if t < BONK:
        k = seg(t, ORANGE0, BONK)
        sx, sy = sock_pivot(ORANGE0)
        return lerp(sx, HEAD[0], k), lerp(sy - 60, HEAD[1], k) - 4 * 260 * k * (1 - k), k * 7
    k = seg(t, BONK, BONK + 1.3)
    x = lerp(HEAD[0], HEAD[0] - 600, k)
    if k < 0.35:
        kk = k / 0.35; y = lerp(HEAD[1], GROUND - 34, kk) - 4 * 120 * kk * (1 - kk)
    else:
        kk = (k - 0.35) / 0.65; y = GROUND - 34 - abs(math.sin(kk * math.pi * 2)) * 40 * (1 - kk)
    return x, y, 7 - k * 14

# ---------------------------------------------------------------- sock state
def sock_pivot(t):
    if t < POP: return P_IN
    if t < LAND:
        k = seg(t, POP, LAND)
        return lerp(P_IN[0], P_LAND[0], k), lerp(P_IN[1], P_LAND[1], k) - 4 * 330 * k * (1 - k)
    if t < HOPIN[0]: return P_LAND
    if t < HOPIN[1]:
        k = seg(t, HOPIN[0], HOPIN[1])
        return lerp(P_LAND[0], P_IN[0], k), lerp(P_LAND[1], P_IN[1], k) - 4 * 260 * k * (1 - k)
    return P_IN

def sock_state(t):
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, shiver=1.0, cheek=0.0)
    c = dict(warm=warm_of(t), rot=0.0, dy=0.0, sqy=1.0, fluff=0.0, f=f)
    if t < DROOP:                                                  # frame 0: stuck, wiggling hard
        w = math.sin(t * 16) * 7
        if WIG <= t < WIG + 0.3:
            k = seg(t, WIG, WIG + 0.3); w = math.sin(k * math.pi * 3) * 14; c["dy"] = -26 * math.sin(k * math.pi)
        c["rot"] = w; f.update(eyes="closed", mouth="line", lx=-0.4)
        if t > WIG + 0.3:
            c["rot"] = math.sin(t * 12) * 5; f.update(eyes="open", mouth="o", lx=-0.8, ly=0.0)
    elif t < NUDGE1[0]:
        k = seg(t, DROOP, DROOP + 0.3); c["sqy"] = 1 - 0.07 * ease(k); c["rot"] = 8 * ease(k)
        f.update(eyes="open", mouth="sad", lx=-0.8, ly=0.3)
    elif t < POP:                                                  # nudges: a wiggle ... a bigger wiggle
        c["rot"] = 8
        if NUDGE1[0] + 0.2 <= t < NUDGE1[1]: c["rot"] = 8 + math.sin(t * 40) * 4
        if t >= NUDGE2[0]:
            k = seg(t, NUDGE2[0], POP); c["rot"] = math.sin(t * 50) * 9 * k; c["dy"] = -12 * k
            f.update(eyes="closed", mouth="line")
        else: f.update(eyes="open", mouth="o", lx=-0.8)
    elif t < LAND:                                                 # POP - flies out, flips, lands flat
        k = seg(t, POP, LAND); c["rot"] = 90 * ease(k) + 360 * ease_out(k) * 0
        c["rot"] = lerp(0, 450, ease_out(k)) % 360 if k < 1 else 90
        if k > 0.85: c["rot"] = lerp(c["rot"], 90, (k - 0.85) / 0.15)
        f.update(eyes="open", mouth="o", lx=0.0, ly=-0.3)
    elif t < SHARE:                                                # flat on the ground, cold, sad
        k = seg(t, LAND, LAND + 0.18); c["rot"] = 90; c["sqy"] = 1 - 0.1 * math.sin(k * math.pi)
        f.update(eyes="closed" if t < LAND + 0.25 else "open", mouth="sad", lx=-0.6, ly=0.4)
        if BONK <= t < DEAD + 0.6: f.update(eyes="open", mouth="o", lx=-1.0, ly=-0.4)
    else:
        w = c["warm"]; c["rot"] = 90; c["fluff"] = w
        f.update(shiver=max(0.0, 1 - 2 * w), mouth="o", eyes="open", lx=-0.7, ly=-0.4)
        if t >= LIT0 + 0.4: f.update(eyes="happy", mouth="grin", cheek=1.0)
        if HOPIN[0] <= t < HOPIN[1]:
            k = seg(t, HOPIN[0], HOPIN[1]); c["rot"] = lerp(90, 0, ease(k)); f.update(eyes="happy", mouth="o")
        elif t >= HOPIN[1]:
            c["rot"] = math.sin(t * 5) * 3
            k = seg(t, HOPIN[1], HOPIN[1] + 0.15); c["sqy"] = 1 - 0.1 * math.sin(k * math.pi)
            if FOUNT[0] <= t < FLAKE1:
                c["rot"] = math.sin(t * 9) * 4; c["dy"] = -abs(math.sin(t * 9)) * 10
                f.update(eyes="happy", mouth="o", cheek=1.0, lx=-0.3, ly=-1.0)
            else:
                f.update(eyes="happy", mouth="grin", cheek=1.0, lx=-0.5, ly=-0.6 if t < FRONT else 0.0)
            for h0 in JOY:
                if h0 <= t < h0 + 0.7:
                    k = seg(t, h0, h0 + 0.7); c["dy"] = -math.sin(k * math.pi) * 60
            if t >= TURN: f.update(eyes="open", mouth="o", lx=-1.0, ly=0.3)
    return c

# ---------------------------------------------------------------- sock drawing
def draw_sock(frame, t, c):
    warm, f = c["warm"], c["f"]
    px, py = sock_pivot(t); py += c["dy"]
    if warm > 0.02:
        add_glow(frame, px, py, int(200 + 60 * warm), (255, 180, 150), 0.4 * warm)
    lay = Image.new("RGBA", (SL, SL), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    sy = c["sqy"]; fl = 1 + 0.06 * c["fluff"]
    X = lambda v: SOX + v * fl
    Y = lambda v: SOY + v * sy * fl
    body = mix(SOCK_C, SOCK_W, warm); cuff = mix(CUFF_C, CUFF_W, warm)
    # leg + foot (toe points right)
    d.rounded_rectangle((X(-54), Y(40), X(54), Y(210)), radius=30, fill=body + (255,), outline=INK, width=8)
    d.rounded_rectangle((X(-54), Y(140), X(140), Y(250)), radius=52, fill=body + (255,), outline=INK, width=8)
    d.rectangle((X(-46), Y(120), X(46), Y(200)), fill=body + (255,))
    # heel + toe patches
    pc = mix((150, 164, 205), (255, 248, 240), warm)
    d.chord((X(-54), Y(180), X(10), Y(250)), 90, 270, fill=pc + (255,))
    d.chord((X(80), Y(150), X(140), Y(250)), 270, 90, fill=pc + (255,))
    if warm > 0.05:                                               # white stripes appear
        for yy in (92, 124):
            d.rectangle((X(-50), Y(yy), X(50), Y(yy + 13)), fill=(255, 250, 244, int(235 * warm)))
        for sx2, sy2 in ((60, 196), (100, 214)):
            d.polygon(star_poly(X(sx2), Y(sy2), 11, t * 0.6), fill=(255, 214, 110, int(255 * warm)))
    # cuff (fluffy)
    d.rounded_rectangle((X(-66), Y(0), X(66), Y(52)), radius=22, fill=cuff + (255,), outline=INK, width=8)
    for j in range(6):
        bx = X(-50 + j * 20); d.ellipse((bx - 9, Y(-6) - 9, bx + 9, Y(-6) + 9), fill=cuff + (255,))
    d.line((X(-58), Y(0), X(58), Y(0)), fill=INK, width=0)
    # face (on the leg, just under the cuff)
    lx, ly = f["lx"] * 6, f["ly"] * 5
    bl = blink_at(t, [3.4, 7.1, 11.0, 14.9])
    ey = Y(82); fx0 = X(0)
    for sd in (-1, 1):
        ex = fx0 + sd * 24 + lx
        e = f["eyes"]
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 8, ey + ly - 11, ex + 8, ey + ly + 11), fill=(40, 22, 30, 255))
            d.ellipse((ex - 5, ey + ly - 8, ex + 1, ey + ly - 3), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 10, ey - 5, ex + 10, ey + 13), 200, 340, fill=INK, width=6)
        else:
            d.arc((ex - 10, ey - 10, ex + 10, ey + 5), 20, 160, fill=INK, width=6)
        cr = 10 + 4 * f["cheek"]
        d.ellipse((fx0 + sd * 40 - cr, Y(104) - cr * 0.6, fx0 + sd * 40 + cr, Y(104) + cr * 0.6),
                  fill=mix((180, 150, 205), (255, 170, 150), warm) + (220,))
    mx, my = fx0 + lx * 0.6, Y(104)
    m = f["mouth"]
    if m == "grin": d.chord((mx - 12, my - 6, mx + 12, my + 12), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "o": d.ellipse((mx - 7, my - 3, mx + 7, my + 12), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "line": d.line((mx - 8, my + 3, mx + 8, my + 3), fill=INK, width=5)
    else: d.arc((mx - 10, my, mx + 10, my + 14), 205, 335, fill=INK, width=5)
    if warm < 0.5:                                                 # frost
        fa = int(235 * (1 - warm / 0.5))
        for fx, fy, rr in ((-40, 150, 7), (30, 176, 6), (110, 220, 6), (-30, 60, 5), (40, 40, 6), (-50, 10, 6)):
            d.ellipse((X(fx) - rr, Y(fy) - rr, X(fx) + rr, Y(fy) + rr), fill=(236, 246, 255, fa))
    rot = c["rot"]
    if abs(rot) > 0.01:
        lay = lay.rotate(rot, resample=Image.BICUBIC, center=PIV)
    sv = 2.0 * f["shiver"] * math.sin(t * 60)
    paste(frame, lay, px - PIV[0] + sv, py - PIV[1])

def draw_chimney(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    x0, x1 = CX - CW / 2, CX + CW / 2
    d.rectangle((x0, CTOP + 20, x1, GROUND + 4), fill=(132, 66, 62, 255), outline=INK, width=8)
    for r, yy in enumerate(range(int(CTOP + 50), GROUND, 38)):
        d.line((x0 + 4, yy, x1 - 4, yy), fill=(96, 46, 48, 255), width=4)
        off = 0 if r % 2 else 42
        for bx in range(int(x0 + off), int(x1), 84):
            d.line((bx, yy, bx, yy - 38), fill=(96, 46, 48, 255), width=4)
    d.rounded_rectangle((x0 - 18, CTOP, x1 + 18, CTOP + 34), radius=8, fill=(110, 56, 56, 255), outline=INK, width=8)
    melt = ease(seg(t, LIT0, LIT0 + 1.2))
    if melt < 1:                                                   # snow on the cap
        a = int(255 * (1 - melt))
        d.ellipse((x0 - 26, CTOP - 14, x0 + 50, CTOP + 18), fill=(240, 246, 255, a))
        d.ellipse((x1 - 50, CTOP - 12, x1 + 26, CTOP + 18), fill=(240, 246, 255, a))

def draw_orange(frame, t):
    p = orange_xy(t)
    if p is None: return
    x, y, sp = p; r = 40
    d = ImageDraw.Draw(frame, "RGBA")
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 150, 50, 255), outline=INK, width=5)
    d.ellipse((x - r * 0.55, y - r * 0.6, x - r * 0.1, y - r * 0.2), fill=(255, 220, 170, 220))
    a = sp
    lx, ly = x + math.cos(a - 1.2) * r, y + math.sin(a - 1.2) * r
    d.ellipse((lx - 10, ly - 6, lx + 10, ly + 6), fill=(90, 170, 90, 255), outline=INK, width=3)

def draw_tree(frame, t):
    """tomorrow's friend, a shadow only: tiny shivering tree with two blinking eyes"""
    a = ease(seg(t, TEASE, TEASE + 0.5))
    if a <= 0.01: return
    bx, by = TREE; sv = 3 * math.sin(t * 55); Z = 1.4
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    col = (14, 14, 34, int(255 * a)); edge = (120, 140, 210, int(200 * a))
    d.rectangle((bx - 12 * Z + sv, by - 24 * Z, bx + 12 * Z + sv, by), fill=col)
    for i, (w2, y0, y1) in enumerate(((70, -24, -80), (56, -64, -122), (40, -106, -160))):
        d.polygon([(bx - w2 * Z + sv, by + y0 * Z), (bx + w2 * Z + sv, by + y0 * Z), (bx + sv, by + y1 * Z)], fill=col, outline=edge, width=3)
    d.polygon(star_poly(bx + sv, by - 170 * Z, 16, 0), fill=(30, 30, 60, int(255 * a)), outline=edge, width=2)
    frame.alpha_composite(lay)
    d = ImageDraw.Draw(frame, "RGBA")
    bl = 1.0 if (TEASE + 0.9 <= t < TEASE + 1.05) or t < TEASE + 0.35 else blink_at(t, [17.6])
    if bl < 0.5:
        for sd in (-1, 1):
            ex, ey = bx + sd * 17 + sv, by - 100
            d.ellipse((ex - 6, ey - 8, ex + 6, ey + 8), fill=(250, 250, 255, int(255 * a)))
    if t >= QPOP:                                                  # "?"
        k = ease_out(seg(t, QPOP, QPOP + 0.3)); f = font(FONT_BLACK, int(120 * k) + 4)
        d.text((bx - 170, by - 300), "?", font=f, fill=(255, 214, 140, int(255 * k)))

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:
        st.update(mouth="o"); look_at(st, P_IN[0], P_IN[1] - 80)
    elif t < DODGE[1]:                                     # FWUMP - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=-0.2)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, P_IN[0], P_IN[1] - 80)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, P_IN[0], P_IN[1] - 80)
    elif t < NUDGE1[0]:                                    # stares
        st.update(x=RX1, mouth="line"); look_at(st, P_IN[0], P_IN[1] - 80)
    elif t < POP:                                          # nudge ... nudge harder
        k1 = math.sin(seg(t, NUDGE1[0], NUDGE1[1]) * math.pi)
        k2 = math.sin(seg(t, NUDGE2[0], NUDGE2[1] + 0.1) * math.pi)
        st.update(x=RX1 + 10 * k1 + 24 * k2, lean=0.2 * k1 + 0.34 * k2, mouth="line", lookx=0.9, looky=-0.4)
        if t >= NUDGE2[0]: st["mouth"] = "o"
    elif t < BONK:                                         # POP! eyes follow the sock ... and the orange
        o = orange_xy(t)
        st.update(x=RX1, mouth="o", lean=0.34 * (1 - ease(seg(t, POP, POP + 0.25))))
        if o: look_at(st, o[0], o[1])
        else: sx, sy = sock_pivot(t); look_at(st, sx, sy)
    elif t < SAD0:                                         # BONK. squash, deadpan
        k = seg(t, BONK, BONK + 0.3)
        st.update(x=RX1, mouth="line", squash=1 - 0.18 * math.sin(k * math.pi), flame=1.0 - 0.3 * math.sin(k * math.pi))
        if t < BONK + 0.3: st["blink"] = 1.0
        if DEAD <= t < DEAD + 0.35: st["blink"] = 1.0
        if t >= DEAD + 0.35: st.update(lookx=0.0, looky=0.1)        # a look to us
        if t >= DEAD + 0.8: look_at(st, P_LAND[0], P_LAND[1])
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.4))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, P_LAND[0], P_LAND[1])
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX1
        if t < SHARE - 0.3:
            st.update(mouth="smile"); look_at(st, P_LAND[0], P_LAND[1])
        elif t < DROP0:                                    # THE SHARE ... hop in ... fountain ... snowflake
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))),
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            sx, sy = sock_pivot(t); look_at(st, sx, sy)
            if t >= LIT0: st["mouth"] = "grin"
            if HOPIN[0] <= t < HOPIN[1] + 0.3: st["mouth"] = "o"
            if t >= FOUNT[0]:
                if t < FLAKE0: look_at(st, lerp(P_IN[0], FLAKE[0], seg(t, FOUNT[0], FLAKE0)), lerp(P_IN[1] - 120, FLAKE[1], seg(t, FOUNT[0], FLAKE0)))
                else: look_at(st, FLAKE[0], FLAKE[1])
                st["mouth"] = "o" if t < FLAKE0 + 0.8 else "grin"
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
            k = ease(seg(t, FRONT, FRONT + 0.5))
            st.update(lookx=0.0, looky=lerp(-0.8, 0.1, k), mouth="grin", flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1, y=GROUND)
            for h0 in JOY:
                kk = hop(st, t, h0, 0.7, 100, 0.14)
                if kk is not None: st["flame"] += 0.3 * math.sin(kk * math.pi)
            if t >= TURN:                                  # tomorrow's shadow: turn, a small surprised hop
                st.update(mouth="o"); look_at(st, TREE[0], TREE[1] - 80)
                kk = hop(st, t, QPOP, 0.4, 45, 0.1)
                if kk is not None: st["flame"] = 1.35 + 0.3 * math.sin(kk * math.pi)
                if t >= QPOP + 0.6: st.update(mouth="smile", lean=-0.08)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX1, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(FLAKE[0] + 120, ex, k) + math.sin(k * math.pi * 2) * 60, lerp(FLAKE[1] + 60, ey, k)

def fade_amt(t): return 1 - ease(seg(t, HFADE[0], HFADE[1]))

MOUTH = (P_IN[0] - 20, CTOP - 175)                         # top of the cuff while in the chimney
GOLD = [(255, 214, 120), (255, 236, 170), (255, 200, 150), (255, 246, 210)]
SPARK = []
_r = random.Random(56)
for j in range(24):
    a = _r.uniform(0, 6.28); rr = _r.uniform(110, 340)
    SPARK.append((FLAKE[0] + math.cos(a) * rr, FLAKE[1] + math.sin(a) * rr * 0.9, _r.uniform(0, 6.28), _r.uniform(0.8, 1.3)))

def fount_path(k, j):
    p0, p2 = MOUTH, FLAKE; p1 = (MOUTH[0] - 60 + 120 * math.sin(j * 1.7), MOUTH[1] - 420)
    return ((1 - k) ** 2 * p0[0] + 2 * (1 - k) * k * p1[0] + k * k * p2[0],
            (1 - k) ** 2 * p0[1] + 2 * (1 - k) * k * p1[1] + k * k * p2[1])

def arm_lines(i, g):
    """one snowflake arm (main line + 2 pairs of branches), grown by g (0..1)"""
    a = -math.pi / 2 + i / 6 * 2 * math.pi
    L = 270 * g; cx, cy = FLAKE
    ex, ey = cx + math.cos(a) * L, cy + math.sin(a) * L
    out = [((cx, cy), (ex, ey))]
    for pos, bl in ((0.45, 80), (0.75, 55)):
        if g * 270 < pos * 270: continue
        bx, by = cx + math.cos(a) * 270 * pos, cy + math.sin(a) * 270 * pos
        bg = min(1.0, (g - pos) / 0.25)
        for s in (-1, 1):
            b = a + s * 0.85
            out.append(((bx, by), (bx + math.cos(b) * bl * bg, by + math.sin(b) * bl * bg)))
    return out

def draw_scene(frame, t, rs):
    a = fade_amt(t)
    if FOUNT[0] <= t < FLAKE1 + 0.3:                       # a fountain of gold stars rises from the sock
        d = ImageDraw.Draw(frame, "RGBA")
        for j in range(18):
            ph = ((t - FOUNT[0]) * 0.9 + j / 18) % 1.0
            if t - FOUNT[0] < j / 18 / 0.9: continue
            x, y = fount_path(ph, j)
            al = int(255 * min(1, (1 - ph) * 3) * (1 - seg(t, FLAKE1 - 0.2, FLAKE1 + 0.3)))
            if al > 0:
                add_glow(frame, x, y, 50, (255, 210, 130), 0.5 * al / 255); d = ImageDraw.Draw(frame, "RGBA")
                d.polygon(star_poly(x, y, 13, t * 3 + j), fill=GOLD[j % 4] + (al,))
    if t >= FLAKE0 and a > 0.01:                           # the snowflake, arm by arm
        spin = (t - FLAKE0) * 0.1
        lines = []
        for i in range(6):
            g = ease_out(seg(t, FLAKE0 + i * ARM_DT, FLAKE0 + i * ARM_DT + 0.4))
            if g > 0: lines += arm_lines(i, g)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for p, q in lines: ld.line((p, q), fill=(255, 210, 140, int(200 * a)), width=34)
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(frame, "RGBA")
        for p, q in lines:
            d.line((p, q), fill=(255, 244, 214, int(255 * a)), width=12)
            d.ellipse((q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9), fill=(255, 236, 170, int(255 * a)))
        cg = ease_out(seg(t, FLAKE1 - 0.3, FLAKE1 + 0.2))
        if cg > 0:
            add_glow(frame, FLAKE[0], FLAKE[1], int(560 * cg), (255, 210, 150), 0.32 * a * cg)
            d = ImageDraw.Draw(frame, "RGBA")
            d.polygon(star_poly(FLAKE[0], FLAKE[1], 46 * cg, spin), fill=(255, 226, 130, int(255 * a)), outline=(255, 248, 225, int(255 * a)))
            for (x, y, ph, sp) in SPARK:
                tw = 0.6 + 0.4 * math.sin(t * 4 * sp + ph)
                d.polygon(star_poly(x, y, (6 + 4 * sp) * tw * cg, t * 0.7 + ph), fill=(255, 236, 170, int(230 * a)))
    if FLAKE1 <= t < FLAKE1 + 1.2:                         # a soft ring when it is done
        k = seg(t, FLAKE1, FLAKE1 + 1.2); r = lerp(200, 700, ease_out(k))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((FLAKE[0] - r, FLAKE[1] - r, FLAKE[0] + r, FLAKE[1] + r), outline=(255, 220, 180, int(150 * (1 - k))), width=18)
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    draw_tree(frame, t)
    c = sock_state(t)
    inside = t < POP or t >= HOPIN[1] - 0.1
    if inside: draw_sock(frame, t, c); draw_chimney(frame, t)
    else: draw_chimney(frame, t); draw_sock(frame, t, c)

def burst(d, x, y, k, big=1.0, col=(240, 246, 255)):
    for j in range(9):
        a = j / 9 * 6.283; dist = (30 + 110 * ease_out(k)) * big
        px = x + math.cos(a) * dist; py = y + math.sin(a) * dist * 0.8 + 90 * k * k; r = (11 - 5 * k) * big ** 0.5
        d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(240 * (1 - k)),))

def bump_mark(d, x, y, k, big=1.0):
    for j in range(8):
        a = j / 8 * 6.283; r0, r1 = (60 + 20 * k) * big, (80 + 50 * k) * big
        d.line((x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1),
               fill=(225, 230, 248, int(230 * (1 - k))), width=6)

def draw_front(frame, t, rs):
    draw_orange(frame, t)
    d = ImageDraw.Draw(frame, "RGBA")
    if WIG <= t < WIG + 0.45: burst(d, CX, CTOP - 20, seg(t, WIG, WIG + 0.45), 1.0)
    if POP <= t < POP + 0.45: burst(d, CX, CTOP - 20, seg(t, POP, POP + 0.45), 1.2); bump_mark(d, CX, CTOP - 60, seg(t, POP, POP + 0.4), 0.9)
    if LAND <= t < LAND + 0.4: burst(d, P_LAND[0], GROUND - 20, seg(t, LAND, LAND + 0.4), 0.8)
    if BONK <= t < BONK + 0.45:
        k = seg(t, BONK, BONK + 0.45); bump_mark(d, HEAD[0], HEAD[1], k, 0.8)
    if BONK + 0.1 <= t < DEAD + 0.6:                       # little dizzy stars over his head
        for j in range(3):
            a = t * 5 + j * 2.09; x = HEAD[0] + math.cos(a) * 70; y = HEAD[1] - 50 + math.sin(a) * 18
            d.polygon(star_poly(x, y, 12, a), fill=(255, 236, 160, 230))
    if HOPIN[1] <= t < HOPIN[1] + 0.4: burst(d, CX, CTOP - 10, seg(t, HOPIN[1], HOPIN[1] + 0.4), 0.8, (255, 236, 200))
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the cuff
        fx, fy = flame_tip(rs); ex, ey = P_LAND[0] - 90, P_LAND[1] - 10
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        k = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:                          # one star floats down into his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 140), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, 22, t * 2), fill=(255, 230, 150, 255), outline=(255, 248, 225, 255))
    if FWOOM <= t < FWOOM + 1.6:                           # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=(255, 220, 130, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
SHAKES = [WIG, POP, BONK, HOPIN[1]]

def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1560, 880, 1.45), (2.8, 1540, 880, 1.4), (3.2, 1520, 800, 1.2), (4.0, 1480, 880, 1.4), (8.2, 1520, 860, 1.35),
        (9.4, 1500, 700, 1.0), (12.4, 1500, 700, 1.0), (13.2, 1480, 860, 1.35), (15.6, 1480, 860, 1.35), (16.4, 1200, 880, 1.45),
        (18.6, 1190, 890, 1.5)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1480, 880, 1.35), (2.8, 1470, 880, 1.35), (3.3, 1440, 780, 1.1), (4.2, 1440, 860, 1.3), (8.3, 1460, 850, 1.25),
        (9.4, 1480, 720, 1.0), (12.4, 1480, 720, 1.0), (13.2, 1440, 860, 1.25), (15.7, 1440, 860, 1.25), (16.5, 1100, 880, 1.3),
        (18.6, 1090, 890, 1.32)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.1, [57, 60, 64], 45), (2.1, 3.7, [55, 59, 62], 43), (3.7, 5.0, [53, 57, 60], 41),
        (5.0, 5.55, [50, 53, 57], 38), (5.55, 6.15, [53, 56, 60], 41), (6.15, 8.35, [55, 59, 62, 65], 43),
        (8.35, 9.9, [53, 57, 60, 64], 41), (9.9, 15.9, [60, 64, 67, 71], 48), (15.9, 18.6, [57, 60, 64, 69], 40)])
    def rustle(t0, dur=0.2, g=0.05, p=0.4):
        snd.add(snd.noise(dur, 700, 2200, lambda x: np.sin(np.clip(x / dur, 0, 1) * math.pi) * 0.5), t0, g, p)
    def fwump(t0, g=0.08, p=0.4):
        snd.add(snd.noise(0.25, 1800, 300, lambda x: np.exp(-x * 12)), t0, g, p); snd.add(snd.thump(), t0, g * 0.6, p)
    # hook: wiggling in the chimney, FWUMP
    for i in range(3): rustle(0.0 + i * 0.12, 0.1, 0.05)
    fwump(WIG, 0.1)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    for i in range(4): rustle(0.9 + i * 0.2, 0.12, 0.03)
    snd.play(THEME, 1.0, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    snd.add(snd.noise(0.4, 600, 300, lambda x: np.clip(1 - x / 0.4, 0, 1) * 0.4), DROOP, 0.035, 0.3)   # droop sigh
    # joke: nudge ... nudge harder ... POP ... the orange ... BONK
    snd.add(snd.tok(800, 0.05), NUDGE1[0] + 0.2, 0.06, 0.3); rustle(NUDGE1[0] + 0.2, 0.15, 0.03)
    snd.add(snd.tok(820, 0.05), NUDGE2[0] + 0.15, 0.07, 0.3); rustle(NUDGE2[0] + 0.1, 0.3, 0.05)
    snd.add(snd.boing(200, 900, 0.25), POP, 0.12, 0.3); fwump(POP, 0.08)
    snd.add(snd.boing(500, 1100, 0.3), POP + 0.05, 0.06, -0.1)
    snd.add(snd.boing(700, 1600, 0.4), ORANGE0, 0.04, 0.0)                       # the orange flies up ...
    snd.add(snd.boing(1600, 500, 0.4), ORANGE0 + 0.3, 0.04, -0.1)                # ... and down
    fwump(LAND, 0.05)
    snd.add(snd.tok(420, 0.07), BONK, 0.16, -0.2); snd.add(snd.boing(300, 160, 0.25), BONK, 0.09, -0.2)   # BONK
    for i in range(3): snd.add(snd.musicbox(96 + i * 2, 0.6, 5), BONK + 0.15 + i * 0.12, 0.03, -0.2)   # dizzy twinkle
    for i in range(4): snd.add(snd.tok(600 - i * 40, 0.04), BONK + 0.45 + i * 0.22, 0.04, -0.5)        # rolling away
    snd.add(snd.tok(1200, 0.04), DEAD, 0.04, -0.2)                               # blink
    for i in range(4): snd.add(snd.tok(1600 + 150 * (i % 2), 0.03), LAND + 0.9 + i * 0.08, 0.025, 0.3)   # shiver
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... warm ... hop in
    snd.share_ting(SHARE)
    for i, m in enumerate([72, 76, 79]): snd.add(snd.musicbox(m, 2.0, 2.0), LIT0 + 0.1 + i * 0.12, 0.06, 0.2)
    snd.add(snd.boing(300, 900, 0.35), HOPIN[0], 0.08, 0.3); snd.add(snd.boing(900, 400, 0.25), HOPIN[1] - 0.1, 0.06, 0.3)
    fwump(HOPIN[1], 0.05)
    # fountain: rising sparkles
    for i in range(10): snd.add(snd.musicbox(PENTA[3 + i % 8], 0.8, 4), FOUNT[0] + i * 0.15, 0.04, -0.3 + 0.06 * i)
    snd.add(snd.noise(1.5, 2000, 6000, lambda x: np.sin(np.clip(x / 1.5, 0, 1) * math.pi) * 0.3), FOUNT[0], 0.03, 0.2)
    # PEAK: the snowflake, a note per arm
    snd.play(THEME_B, FLAKE0 - 0.1, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 76, 79, 84, 88, 91]): snd.add(snd.musicbox(m, 2.0, 2.0), FLAKE0 + i * ARM_DT, 0.06, -0.5 + i * 0.2)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), FLAKE1 + i * 0.07, 0.07, -0.4 + i * 0.16)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.12, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.35, 0.05, 0.4)
    # teaser: a tiny cold shiver in the dark ... "?"
    for i in range(6): snd.add(snd.tok(1700 + 120 * (i % 2), 0.03), TEASE + 0.3 + i * 0.07, 0.03, -0.6)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, -0.4); snd.add(snd.musicbox(91, 1.4, 3), QPOP + 0.2, 0.06, -0.4)
    snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.05, 0.0)
    snd.ambience()
    snd.title_music()
