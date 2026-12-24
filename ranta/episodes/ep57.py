"""Episode 57 "A Star for the Little Tree"  (Christmas Eve; pays off ep56's teaser)
Beat: frame 0 -> a little frosty Christmas tree BENT OVER under a huge lump of snow right next to Ranta, face visible,
      pushing up - CREAK - snow plops, Ranta hops back.
      -> Ranta comes close and stares. The tree droops.
      -> JOKE: Ranta nudges the trunk - BOING! the tree springs up and shakes like a wet dog (fwip fwip fwip) ...
         the big lump flies up ... and lands SPLAT on Ranta, a snow hat to his eyes, only the flame poking out.
         Deadpan blink at us. Fsss - his flame melts it away.
      -> the tree stands bare and dark, cold, no lights, no star on top -> Ranta sad (blue flame) -> idea
      -> THE SHARE: flame to the lowest branch, a spark jumps (ting-ting) -> lights pop on, round and round, up the tree
      -> but the top is empty ... the tree looks up ... PEAK (new): Hoshi (the star friend) falls from the sky and lands
         on top as the tree's star - a gold garland spins down, the sky twinkles
      -> one light floats into Ranta's flame -> 1.35 -> face front, grin, both hop
      -> SERIES THREAD (2nd): the light dims; on the dark roof to the left a tiny round bauble shadow shivers, two eyes, "?"
Changes vs ep54-56: first image (a tree pressed flat under a snow lump; not nose-first / plugged spout / in a chimney),
title form ("A X for the Y"), peak (a friend lands on top as the star + garland; not a heart / flower / snowflake).
Refs: USE NEXT 1 (tiny joke: snow-hat splat + fsss), 2 (frame 0 readable: tree crushed under snow, face visible),
4 (series thread: yesterday's shadow pays off, next one teased).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 57
EP_TITLE = "A Star for the Little Tree"
SYNOPSIS = "A little Christmas tree is stuck under a big lump of snow. Ranta helps, and the snow lands on him! Then Ranta shares a spark, the lights come on, and a star friend falls from the sky to sit on top."
STORY = 18.0
DUR = STORY + TITLE_LEN
CAPTION = None
END_NOTE = "Who is next? Follow to find out"
MOMENT = (2.3, 4.6, "Splat!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 9.9
EGG_POS = (1880, GROUND - 2)

def stars(): return base_stars(seed=557)

TX = 1590                       # tree base (trunk bottom center)
TOPL = 486                      # local height of the tree tip
RX0, RXB, RX1 = 1250, 1200, 1300
HEAD = (RX1 - 6, GROUND - 452)
BAUBLE = (1070, GROUND - 60)    # tomorrow's shadow

WIG = 0.3
DODGE = (0.3, 0.8)
WALK1 = (1.0, 1.4)
DROOP = 1.6
NUDGE = (2.0, 2.35)
SPRING = 2.4
SHAKE = (2.55, 3.05)
SPLAT = 3.1
FSSS = 3.75
MELT = (3.9, 4.45)
SAD0, IDEA0 = 4.6, 5.1
SHARE = 5.7
LIT0 = 6.0
LIGHT_DT = 0.11
HOSHI0, HLAND = 7.9, 8.9
GARL = (9.0, 10.0)
DROP0, FWOOM = 10.7, 11.35
FRONT = 11.85
JOY = (12.25, 12.95)
HFADE = (13.6, 14.4)
TEASE = 14.4
TURN = 14.8
QPOP = 15.1

TREE_C, TREE_W = (112, 132, 168), (64, 158, 104)
TREE_D, TREE_DW = (84, 100, 138), (40, 120, 80)
LCOLS = [(255, 90, 90), (255, 210, 90), (110, 200, 255), (255, 150, 220), (140, 240, 140)]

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

def warm_of(t): return ease(seg(t, LIT0, LIT0 + 1.2)) if t >= SHARE else 0.0

# ---------------------------------------------------------------- tree state
def tree_state(t):
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, cheek=0.0)
    c = dict(rot=0.0, sqy=1.0, dy=0.0, shiver=1.0, warm=warm_of(t), f=f)
    if t < DROOP:                                          # crushed, bent toward Ranta, pushing up
        c["rot"] = 7 + math.sin(t * 14) * 1.5; c["sqy"] = 0.70
        f.update(eyes="closed", mouth="line", lx=-0.5)
        if WIG <= t < WIG + 0.4:
            k = seg(t, WIG, WIG + 0.4); c["rot"] = 7 - 4 * math.sin(k * math.pi); c["sqy"] = 0.70 + 0.07 * math.sin(k * math.pi)
        if t > WIG + 0.4: f.update(eyes="open", mouth="o", lx=-0.9, ly=-0.2)
    elif t < SPRING:
        k = seg(t, DROOP, DROOP + 0.3); c["rot"] = 7 + 3 * ease(k); c["sqy"] = 0.70 - 0.03 * ease(k)
        f.update(eyes="open", mouth="sad", lx=-0.9, ly=0.2)
        if NUDGE[0] + 0.15 <= t: c["rot"] += math.sin(t * 40) * 2; f.update(mouth="o")
    elif t < SHAKE[0]:                                     # BOING - springs up
        k = seg(t, SPRING, SHAKE[0]); c["rot"] = lerp(10, -6, ease_out(k)); c["sqy"] = lerp(0.67, 1.1, ease_out(k))
        f.update(eyes="open", mouth="o", lx=0.0, ly=-0.8)
    elif t < SHAKE[1]:                                     # shakes like a wet dog
        k = seg(t, SHAKE[0], SHAKE[1]); c["rot"] = math.sin(k * math.pi * 6) * 11 * (1 - k * 0.5)
        f.update(eyes="closed", mouth="line")
    elif t < SHARE:                                        # bare, dark, cold
        k = seg(t, SHAKE[1], SHAKE[1] + 0.3); c["rot"] = math.sin(k * math.pi * 2) * 3 * (1 - k)
        f.update(eyes="open", mouth="o", lx=-1.0, ly=-0.3)
        if t >= MELT[1]:
            kk = seg(t, MELT[1], MELT[1] + 0.3); c["sqy"] = 1 - 0.05 * ease(kk); c["rot"] = 3 * ease(kk)
            f.update(mouth="sad", lx=-0.8, ly=0.3)
    else:
        w = c["warm"]; c["shiver"] = max(0.0, 1 - 2 * w)
        f.update(mouth="o", lx=-0.7, ly=0.0)
        if t >= LIT0 + 0.5: f.update(eyes="happy", mouth="grin", cheek=1.0)
        if LIT0 + 1.6 <= t < HOSHI0 + 0.3: f.update(eyes="open", mouth="o", lx=0.0, ly=-1.0)   # the top is empty ...
        if HOSHI0 + 0.3 <= t < HLAND: f.update(eyes="open", mouth="o", lx=0.4, ly=-1.0)
        if t >= HLAND:
            k = seg(t, HLAND, HLAND + 0.25); c["sqy"] = 1 - 0.08 * math.sin(k * math.pi)
            f.update(eyes="happy", mouth="grin", cheek=1.0, lx=-0.4, ly=-0.3)
        for h0 in JOY:
            if h0 <= t < h0 + 0.7: c["dy"] = -math.sin(seg(t, h0, h0 + 0.7) * math.pi) * 50
        if t >= TURN: f.update(eyes="open", mouth="o", lx=-1.0, ly=0.3)
    return c

def tree_pt(t, c, lx, ly):
    """world position of a tree-local point (x right, y up from the trunk base)"""
    a = math.radians(c["rot"]); ly = ly * c["sqy"]
    sv = 2.0 * c["shiver"] * math.sin(t * 60)
    return TX + lx * math.cos(a) - ly * math.sin(a) + sv, GROUND + c["dy"] - (lx * math.sin(a) + ly * math.cos(a))

TIERS = ((-50, 175, 250), (-190, 140, 370), (-305, 104, TOPL))      # (base y, half width, tip y), local up = negative
LIGHTS = []
for i in range(13):
    yy = 70 + i * 30; tier_hw = 165 - yy * 0.30
    LIGHTS.append(((-1 if i % 2 else 1) * (tier_hw * (0.55 + 0.25 * ((i // 2) % 2))) * (1 - yy / 560), yy))

def draw_tree(frame, t, c):
    warm, f = c["warm"], c["f"]
    S, OX, OY = 760, 380, 700
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    body = mix(TREE_C, TREE_W, warm); dark = mix(TREE_D, TREE_DW, warm)
    d.rounded_rectangle((OX - 30, OY - 70, OX + 30, OY), radius=8, fill=mix((120, 104, 110), (150, 96, 64), warm) + (255,), outline=INK, width=8)
    for by, hw, ty in TIERS:
        pts = [(OX - hw, OY + by), (OX + hw, OY + by), (OX, OY - ty)]
        d.polygon(pts, fill=body + (255,))
        d.line(pts + [pts[0]], fill=INK, width=8, joint="curve")
        d.polygon([(OX + hw * 0.15, OY + by - 6), (OX + hw - 14, OY + by - 6), (OX + 8, OY - ty + 40)], fill=dark + (120,))
        if warm < 0.6:                                     # snow on each tier edge
            a = int(240 * (1 - warm / 0.6))
            for j in range(5):
                sx = OX - hw + 20 + j * (2 * hw - 40) / 4
                d.ellipse((sx - 20, OY + by - 16, sx + 20, OY + by + 8), fill=(238, 246, 255, a))
    # face on the bottom tier
    lx, ly = f["lx"] * 7, f["ly"] * 6
    bl = blink_at(t, [3.5, 7.2, 13.2, 16.3])
    ey = OY - 128
    for sd in (-1, 1):
        ex = OX + sd * 40 + lx
        e = f["eyes"]
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 13, ey + ly - 16, ex + 13, ey + ly + 16), fill=(40, 22, 30, 255))
            d.ellipse((ex - 6, ey + ly - 9, ex + 1, ey + ly - 3), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 12, ey - 6, ex + 12, ey + 14), 200, 340, fill=INK, width=6)
        else:
            d.arc((ex - 12, ey - 10, ex + 12, ey + 6), 20, 160, fill=INK, width=6)
        cr = 12 + 4 * f["cheek"]
        d.ellipse((OX + sd * 58 - cr, ey + 26 - cr * 0.6, OX + sd * 58 + cr, ey + 26 + cr * 0.6),
                  fill=mix((170, 150, 205), (255, 160, 150), warm) + (220,))
    mx, my = OX + lx * 0.6, ey + 30
    m = f["mouth"]
    if m == "grin": d.chord((mx - 14, my - 6, mx + 14, my + 14), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "o": d.ellipse((mx - 8, my - 3, mx + 8, my + 14), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif m == "line": d.line((mx - 10, my + 4, mx + 10, my + 4), fill=INK, width=5)
    else: d.arc((mx - 12, my, mx + 12, my + 16), 205, 335, fill=INK, width=5)
    # lights (dark bulbs, then on, one by one, round and round up the tree)
    for i, (lx2, ly2) in enumerate(LIGHTS):
        on = seg(t, LIT0 + i * LIGHT_DT, LIT0 + i * LIGHT_DT + 0.08) if t >= LIT0 else 0.0
        x, y = OX + lx2, OY - ly2 - 40
        col = mix((90, 96, 120), LCOLS[i % 5], on)
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=col + (255,), outline=INK, width=3)
    if abs(c["rot"]) > 0.01:
        lay = lay.rotate(c["rot"], resample=Image.BICUBIC, center=(OX, OY))
    if abs(c["sqy"] - 1) > 0.005:
        nh = int(S * c["sqy"]); lay = lay.resize((S, nh), Image.BICUBIC); oy = OY * c["sqy"]
    else: oy = OY
    sv = 2.0 * c["shiver"] * math.sin(t * 60)
    paste(frame, lay, TX - OX + sv, GROUND + c["dy"] - oy)
    # light glows
    if t >= LIT0:
        for i, (lx2, ly2) in enumerate(LIGHTS):
            on = seg(t, LIT0 + i * LIGHT_DT, LIT0 + i * LIGHT_DT + 0.08)
            if on > 0:
                x, y = tree_pt(t, c, lx2, ly2 + 40)
                pk = 1 + 0.6 * ease_out(seg(t, GARL[0], GARL[0] + 0.4)) * (1 - seg(t, GARL[0] + 0.4, GARL[1] + 0.5))
                add_glow(frame, x, y, int(44 * pk), LCOLS[i % 5], 0.55 * on * fade_amt(t, 0.5))

# ---------------------------------------------------------------- the snow lump
def lump_xy(t, c):
    """the big snow lump: on the bent tree, flies up, lands on Ranta's head; None once melted"""
    if t < SPRING: return tree_pt(t, c, 0, TOPL + 60) + (1.0,)
    if t < SPLAT:
        k = seg(t, SPRING, SPLAT)
        sx, sy = TX - 60, GROUND - 0.67 * (TOPL + 60)
        return lerp(sx, HEAD[0], k), lerp(sy, HEAD[1] + 30, k) - 4 * 380 * k * (1 - k), 1.0
    if t < MELT[1]:
        return HEAD[0], HEAD[1] + 30, 1 - ease(seg(t, MELT[0], MELT[1]))
    return None

def draw_lump(frame, t, c, rs):
    p = lump_xy(t, c)
    if p is None: return
    x, y, s = p
    d = ImageDraw.Draw(frame, "RGBA")
    if t < SPLAT:
        w, h = 200, 120
        d.ellipse((x - w, y - h, x + w, y + h * 0.7), fill=(240, 246, 255, 255), outline=INK, width=7)
        d.ellipse((x - w * 0.5, y - h * 0.75, x - w * 0.05, y - h * 0.35), fill=(255, 255, 255, 230))
        return
    # snow hat on Ranta: from his eyes up, the flame poking out
    k = seg(t, SPLAT, SPLAT + 0.15)
    w = (175 + 25 * math.sin(k * math.pi)) * (0.4 + 0.6 * s); h = 120 * (0.3 + 0.7 * s)
    cy = HEAD[1] + 120 - h * 0.5
    a = int(255 * min(1, s * 1.6))
    d.ellipse((x - w, cy - h, x + w, cy + h * 0.55), fill=(240, 246, 255, a), outline=INK[:3] + (a,), width=7)
    d.ellipse((x - w * 0.6, cy - h * 0.8, x - w * 0.15, cy - h * 0.4), fill=(255, 255, 255, int(a * 0.9)))
    for j in range(5):                                     # lumpy drips over his face edge
        dx = -w * 0.8 + j * w * 0.4; dl = 18 + 10 * (j % 2) + 30 * (1 - s) * (j % 3 == 0)
        d.ellipse((x + dx - 16, cy + h * 0.35, x + dx + 16, cy + h * 0.35 + dl), fill=(240, 246, 255, a))
    fx, fy = flame_tip(rs)                                 # flame poking out of the top
    fy2 = cy - h * 0.7
    fh = max(30, fy2 - fy)
    add_glow(frame, x, fy2 - fh * 0.4, 90, (255, 190, 110), 0.5)
    d = ImageDraw.Draw(frame, "RGBA")
    d.polygon([(x - 22, fy2), (x - 18, fy2 - fh * 0.5), (x, fy2 - fh), (x + 18, fy2 - fh * 0.5), (x + 22, fy2)], fill=(255, 170, 70, 255))
    d.polygon([(x - 10, fy2), (x - 8, fy2 - fh * 0.35), (x, fy2 - fh * 0.6), (x + 8, fy2 - fh * 0.35), (x + 10, fy2)], fill=(255, 238, 170, 255))

# ---------------------------------------------------------------- hoshi
def hoshi_state(t):
    if t < HOSHI0: return None
    tx, ty = TX, GROUND - TOPL - 26
    sx, sy = TX + 330, GROUND - 1010
    if t < HLAND:
        k = seg(t, HOSHI0, HLAND); kk = ease_in(k) * 0.6 + k * 0.4
        x = lerp(sx, tx, kk) + math.sin(k * math.pi) * 90; y = lerp(sy, ty, kk)
        return dict(x=x, y=y, R=46, lit=0.55 + 0.2 * k, rot=k * 6.0, eyes=1.0 if k < 0.85 else 0.0)
    k = seg(t, HLAND, HLAND + 0.3)
    c = tree_state(t)
    x, y = tree_pt(t, c, 0, TOPL + 26)
    return dict(x=x, y=y - 10 * math.sin(k * math.pi), R=46 + 8 * math.sin(k * math.pi), lit=1.0,
                rot=math.sin(t * 2) * 0.06, eyes=1.0 if t > HLAND + 0.35 else 0.0)

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:
        st.update(mouth="o"); look_at(st, TX - 180, GROUND - 400)
    elif t < DODGE[1]:                                     # CREAK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=-0.3)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, TX - 150, GROUND - 300)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, TX - 150, GROUND - 300)
    elif t < NUDGE[0]:                                     # stares
        st.update(x=RX1, mouth="line"); look_at(st, TX - 120, GROUND - 260)
    elif t < SPRING:                                       # nudge
        k = math.sin(seg(t, NUDGE[0], NUDGE[1] + 0.05) * math.pi)
        st.update(x=RX1 + 22 * k, lean=0.32 * k, mouth="line", lookx=0.9, looky=0.0)
    elif t < SPLAT:                                        # BOING, shake ... the lump flies ... eyes up
        p = lump_xy(t, tree_state(t))
        st.update(x=RX1, mouth="o", lean=0.0)
        if t < SHAKE[0]: st.update(y=GROUND - math.sin(seg(t, SPRING, SHAKE[0]) * math.pi) * 40, flame=1.5)
        if p: look_at(st, p[0], p[1])
    elif t < SAD0:                                         # SPLAT. snow hat. deadpan. fsss
        k = seg(t, SPLAT, SPLAT + 0.3)
        st.update(x=RX1, mouth="line", squash=1 - 0.2 * math.sin(k * math.pi), flame=1.0, lookx=0.0, looky=0.1)
        if t < SPLAT + 0.35: st["blink"] = 1.0
        if 3.55 <= t < 3.7: st["blink"] = 1.0
        if t >= MELT[1]: st.update(mouth="o"); look_at(st, TX, GROUND - 300)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.4))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, TX - 60, GROUND - 260)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX1
        if t < SHARE - 0.3:
            st.update(mouth="smile"); look_at(st, TX - 150, GROUND - 120)
        elif t < DROP0:                                    # THE SHARE ... lights ... Hoshi lands
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))),
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            look_at(st, TX - 120, GROUND - 120 - 300 * seg(t, LIT0, LIT0 + 1.4))
            if t >= LIT0: st["mouth"] = "grin"
            h = hoshi_state(t)
            if h and t < HLAND + 0.4: look_at(st, h["x"], h["y"]); st["mouth"] = "o"
            elif h: look_at(st, TX, GROUND - TOPL); st["mouth"] = "grin"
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
            if t >= TURN:                                  # tomorrow's shadow
                st.update(mouth="o"); look_at(st, BAUBLE[0], BAUBLE[1] - 60)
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
    sx, sy = TX, GROUND - TOPL - 26
    return lerp(sx, ex, k) + math.sin(k * math.pi * 2) * 50, lerp(sy, ey, k) - math.sin(k * math.pi) * 120

def fade_amt(t, floor=0.0): return floor + (1 - floor) * (1 - ease(seg(t, HFADE[0], HFADE[1])))

SPARK = []
_r = random.Random(57)
for j in range(26):
    a = _r.uniform(0, 6.28); rr = _r.uniform(160, 520)
    SPARK.append((TX + math.cos(a) * rr, GROUND - 560 + math.sin(a) * rr * 0.8 - 120, _r.uniform(0, 6.28), _r.uniform(0.8, 1.3)))

def draw_bauble(frame, t):
    """tomorrow's friend, a shadow only: a tiny round bauble, shivering, two eyes"""
    a = ease(seg(t, TEASE, TEASE + 0.5))
    if a <= 0.01: return
    bx, by = BAUBLE; sv = 3 * math.sin(t * 55); r = 62
    d = ImageDraw.Draw(frame, "RGBA")
    col = (14, 14, 34, int(255 * a)); edge = (120, 140, 210, int(200 * a))
    d.ellipse((bx - r + sv, by - r, bx + r + sv, by + r), fill=col, outline=edge, width=3)
    d.rectangle((bx - 14 + sv, by - r - 16, bx + 14 + sv, by - r + 2), fill=col, outline=edge, width=2)
    d.arc((bx - 10 + sv, by - r - 34, bx + 10 + sv, by - r - 12), 180, 360, fill=edge, width=3)
    bl = 1.0 if (TEASE + 0.9 <= t < TEASE + 1.05) or t < TEASE + 0.35 else blink_at(t, [16.2])
    if bl < 0.5:
        for sd in (-1, 1):
            ex, ey = bx + sd * 15 + sv, by - 6
            d.ellipse((ex - 6, ey - 8, ex + 6, ey + 8), fill=(250, 250, 255, int(255 * a)))
    if t >= QPOP:
        k = ease_out(seg(t, QPOP, QPOP + 0.3)); f = font(FONT_BLACK, int(120 * k) + 4)
        d.text((bx - 150, by - 260), "?", font=f, fill=(255, 214, 140, int(255 * k)))

def draw_scene(frame, t, rs):
    a = fade_amt(t)
    if t >= HLAND and a > 0.01:                            # PEAK: sky twinkles around the new star
        cg = ease_out(seg(t, HLAND, HLAND + 0.5))
        add_glow(frame, TX, GROUND - TOPL - 30, int(620 * cg), (255, 214, 140), 0.30 * a * cg)
        d = ImageDraw.Draw(frame, "RGBA")
        for (x, y, ph, sp) in SPARK:
            tw = 0.6 + 0.4 * math.sin(t * 4 * sp + ph)
            d.polygon(star_poly(x, y, (6 + 5 * sp) * tw * cg, t * 0.7 + ph), fill=(255, 236, 170, int(230 * a)))
    if HLAND <= t < HLAND + 1.2:                           # a ring when Hoshi lands
        k = seg(t, HLAND, HLAND + 1.2); r = lerp(120, 720, ease_out(k)); cx, cy = TX, GROUND - TOPL - 26
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 220, 160, int(160 * (1 - k))), width=18)
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    draw_bauble(frame, t)
    c = tree_state(t)
    draw_tree(frame, t, c)
    if t >= GARL[0]:                                       # gold garland spins down the tree
        g = ease(seg(t, GARL[0], GARL[1]))
        pts = []
        n = 60
        for i in range(int(n * g) + 1):
            u = i / n; yy = TOPL - 30 - u * (TOPL - 90)
            hw = (TOPL - yy) * 0.36 + 10
            pts.append(tree_pt(t, c, math.sin(u * math.pi * 5) * hw, yy))
        if len(pts) > 1:
            d = ImageDraw.Draw(frame, "RGBA")
            d.line(pts, fill=(255, 220, 120, int(255 * fade_amt(t, 0.5))), width=9, joint="curve")
    h = hoshi_state(t)
    if h:
        if t < HLAND:
            k = seg(t, HOSHI0, HLAND)
            d = ImageDraw.Draw(frame, "RGBA")
            for j in range(8):                             # a twinkly trail
                kk = max(0.0, k - j * 0.04); kq = ease_in(kk) * 0.6 + kk * 0.4
                x = lerp(TX + 330, TX, kq) + math.sin(kk * math.pi) * 90; y = lerp(GROUND - 1010, GROUND - TOPL - 26, kq)
                d.polygon(star_poly(x, y, 12 - j, t * 3 + j), fill=(255, 230, 160, 200 - j * 22))
        if t >= TEASE: h["lit"] = lerp(1.0, 0.75, fade_amt(t) * 0 + seg(t, HFADE[0], HFADE[1]))
        draw_hoshi(frame, t, h)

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
    c = tree_state(t)
    draw_lump(frame, t, c, rs)
    d = ImageDraw.Draw(frame, "RGBA")
    if WIG <= t < WIG + 0.45:
        x, y = tree_pt(t, c, 0, TOPL); burst(d, x, y, seg(t, WIG, WIG + 0.45), 0.9)
    if SHAKE[0] <= t < SHAKE[1] + 0.4:                     # snow sprays off the shaking tree
        k = seg(t, SHAKE[0], SHAKE[1] + 0.4)
        for j in range(14):
            a = j / 14 * 6.283 + 0.3; dist = 60 + 300 * ease_out(k)
            x = TX + math.cos(a) * dist; y = GROUND - 260 + math.sin(a) * dist * 0.6 + 200 * k * k
            r = 13 - 7 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 246, 255, int(240 * (1 - k))))
        bump_mark(d, TX, GROUND - 260, seg(t, SHAKE[0], SHAKE[0] + 0.35), 1.6)
    if SPLAT <= t < SPLAT + 0.45:
        k = seg(t, SPLAT, SPLAT + 0.45); burst(d, HEAD[0], HEAD[1] + 40, k, 1.3); bump_mark(d, HEAD[0], HEAD[1] + 40, k, 1.3)
    if FSSS <= t < MELT[1] + 0.3:                          # fsss - steam wisps
        k = seg(t, FSSS, MELT[1] + 0.3)
        for j in range(4):
            ph = (k * 1.6 + j / 4) % 1.0
            x = HEAD[0] - 60 + j * 40 + math.sin(ph * 6 + j) * 16; y = HEAD[1] - 30 - ph * 180
            r = 16 + ph * 18; d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 240, 255, int(150 * (1 - ph))))
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the lowest branch
        fx, fy = flame_tip(rs); ex, ey = TX - 140, GROUND - 90
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        k = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:                          # one light floats down into his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 140), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, 22, t * 2), fill=(255, 230, 150, 255), outline=(255, 248, 225, 255))
    if FWOOM <= t < FWOOM + 1.6:
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=(255, 220, 130, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
SHAKES = [WIG, SPRING, SPLAT, HLAND]

def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1460, 860, 1.4), (2.3, 1450, 860, 1.4), (2.7, 1430, 780, 1.2), (3.2, 1420, 820, 1.35), (5.6, 1440, 840, 1.3),
        (7.6, 1460, 760, 1.15), (8.6, 1520, 640, 0.95), (10.4, 1500, 680, 1.0), (11.6, 1450, 840, 1.3), (14.0, 1440, 850, 1.3),
        (14.9, 1200, 880, 1.4), (18.0, 1190, 890, 1.45)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1440, 860, 1.3), (2.3, 1440, 860, 1.3), (2.7, 1420, 780, 1.1), (3.2, 1400, 820, 1.28), (5.6, 1430, 840, 1.25),
        (7.6, 1460, 740, 1.08), (8.6, 1500, 640, 0.92), (10.4, 1480, 680, 0.98), (11.6, 1430, 840, 1.25), (14.0, 1430, 850, 1.25),
        (14.9, 1120, 880, 1.3), (18.0, 1110, 890, 1.32)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.4, [57, 60, 64], 45), (2.4, 3.9, [55, 59, 62], 43), (3.9, 4.6, [53, 57, 60], 41),
        (4.6, 5.1, [50, 53, 57], 38), (5.1, 5.7, [53, 56, 60], 41), (5.7, 7.9, [55, 59, 62, 65], 43),
        (7.9, 8.9, [53, 57, 60, 64], 41), (8.9, 14.4, [60, 64, 67, 71], 48), (14.4, 18.0, [57, 60, 64, 69], 40)])
    def rustle(t0, dur=0.2, g=0.05, p=0.4):
        snd.add(snd.noise(dur, 700, 2200, lambda x: np.sin(np.clip(x / dur, 0, 1) * math.pi) * 0.5), t0, g, p)
    def fwump(t0, g=0.08, p=0.4):
        snd.add(snd.noise(0.25, 1800, 300, lambda x: np.exp(-x * 12)), t0, g, p); snd.add(snd.thump(), t0, g * 0.6, p)
    # hook: crushed tree pushes up - CREAK - snow plops
    for i in range(3): rustle(0.0 + i * 0.1, 0.1, 0.05)
    snd.add(snd.boing(240, 150, 0.45), WIG, 0.09, 0.3); fwump(WIG + 0.2, 0.08)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 0.9, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    snd.add(snd.noise(0.4, 600, 300, lambda x: np.clip(1 - x / 0.4, 0, 1) * 0.4), DROOP, 0.035, 0.3)
    # joke: nudge ... BOING ... shake ... SPLAT ... fsss
    snd.add(snd.tok(800, 0.05), NUDGE[0] + 0.15, 0.06, 0.3)
    snd.add(snd.boing(200, 1000, 0.3), SPRING, 0.12, 0.3)
    for i in range(3): rustle(SHAKE[0] + i * 0.16, 0.13, 0.07, 0.4 - 0.3 * (i % 2))
    snd.add(snd.boing(700, 1500, 0.35), SPRING + 0.1, 0.04, 0.0)
    snd.add(snd.boing(1500, 400, 0.4), SPLAT - 0.4, 0.04, -0.1)
    fwump(SPLAT, 0.14, -0.2); snd.add(snd.tok(360, 0.07), SPLAT, 0.08, -0.2)
    snd.add(snd.tok(1200, 0.04), 3.55, 0.04, -0.2)                              # blink
    snd.add(snd.noise(0.7, 3000, 7000, lambda x: np.sin(np.clip(x / 0.7, 0, 1) * math.pi) * 0.5), FSSS, 0.05, -0.2)   # fsss
    for i in range(3): snd.add(snd.tok(1500 - i * 200, 0.03), MELT[0] + 0.1 + i * 0.15, 0.03, -0.2)                   # drips
    for i in range(4): snd.add(snd.tok(1600 + 150 * (i % 2), 0.03), MELT[1] + 0.1 + i * 0.08, 0.025, 0.3)              # shiver
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... the lights pop on one by one
    snd.share_ting(SHARE)
    for i in range(len(LIGHTS)): snd.add(snd.musicbox(PENTA[min(len(PENTA) - 1, 1 + i % 10)], 0.9, 3), LIT0 + i * LIGHT_DT, 0.05, -0.4 + 0.07 * i)
    snd.add(snd.musicbox(79, 1.0, 3), LIT0 + 1.7, 0.05, 0.3); snd.add(snd.musicbox(76, 1.2, 3), LIT0 + 1.95, 0.05, 0.3)   # "hm?"
    # Hoshi falls ... lands on top
    for i in range(9): snd.add(snd.musicbox(PENTA[max(0, len(PENTA) - 1 - i)], 0.7, 4), HOSHI0 + i * 0.1, 0.04, 0.4 - 0.08 * i)
    snd.add(snd.tok(1300, 0.05), HLAND, 0.07, 0.0)
    snd.play(THEME_B, HLAND, 0.25, 0.07, pan=0.0)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), HLAND + 0.05 + i * 0.07, 0.07, -0.4 + i * 0.16)
    snd.add(snd.noise(1.0, 2000, 6000, lambda x: np.sin(np.clip(x / 1.0, 0, 1) * math.pi) * 0.3), GARL[0], 0.03, 0.2)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.1, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.35, 0.05, 0.4)
    # teaser: a tiny cold shiver in the dark ... "?"
    for i in range(6): snd.add(snd.tok(1700 + 120 * (i % 2), 0.03), TEASE + 0.3 + i * 0.07, 0.03, -0.6)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, -0.4); snd.add(snd.musicbox(91, 1.4, 3), QPOP + 0.2, 0.06, -0.4)
    snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.05, 0.0)
    snd.ambience()
    snd.title_music()
