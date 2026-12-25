"""Episode 58 "Roll, Little Bauble!"  (Christmas Day; pays off ep57's teaser)
Beat: frame 0 -> a little frosty Christmas bauble FROZEN in a block of ice right next to Ranta, face visible,
      wiggling - CRACK - Ranta hops back.
      -> Ranta comes close and stares. The bauble droops.
      -> JOKE: Ranta nudges the ice - CRACK! the bauble pops out, lands, ROLLS ... into Ranta - BONK -
         Ranta wobbles like a bowling pin (tonk, tonk, tonk) and stays up. Deadpan blink at us.
      -> the bauble is gray and cold -> Ranta sad (blue flame) -> idea
      -> THE SHARE: flame to its cap, a spark jumps (ting-ting) -> it turns red and gold from the cap down
      -> PEAK (new): it floats up and spins like a mirror ball - dots of light sweep the whole roof and sky,
         and they find the little tree (ep57) with Hoshi on top and the sock (ep56) hanging on it: both light up
      -> one dot floats into Ranta's flame -> 1.35 -> face front, grin, everyone hops
      -> SERIES THREAD (3rd): the lights dim; on the left a little kettle shadow shivers, two eyes, "?"
Changes vs ep55-57: first image (frozen in an ice block; not plugged spout / chimney / squashed under snow),
title form (imperative "Roll, Little X!"), peak (mirror-ball light dots + friends return; not flower / snowflake / star on top).
Refs: USE NEXT 1 (tiny joke: bowling-pin wobble), 2 (frame 0 readable: trapped in ice, face visible),
4 (series thread: payoff + friends return + next teaser).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 58
EP_TITLE = "Roll, Little Bauble!"
SYNOPSIS = "A little Christmas ball is stuck in the ice. Ranta helps, and it rolls right into him! Then Ranta shares a spark, and the ball spins and fills the night with dots of light for all his friends."
STORY = 18.0
DUR = STORY + TITLE_LEN
CAPTION = None
END_NOTE = "Who is next? Follow to find out"
MOMENT = (2.3, 4.7, "Bonk!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 9.2
EGG_POS = (1960, GROUND - 2)

def stars(): return base_stars(seed=558)

BX = 1540                       # bauble rest x
R = 112                         # bauble radius
RX0, RXB, RX1 = 1220, 1150, 1300
HEAD = (RX1, GROUND - 452)
KETTLE = (1060, GROUND - 58)    # tomorrow's shadow
MTX = 1800                      # mini tree (friends) base x

WIG = 0.15
DODGE = (0.3, 0.8)
WALK1 = (1.0, 1.4)
DROOP = 1.6
NUDGE = (2.0, 2.35)
CRACK = 2.4
LAND = 2.9
ROLL = (3.0, 3.38)
BONK = 3.38
BACK = (3.38, 3.95)
WOB = (3.38, 4.45)
DEAD = 4.5
SAD0, IDEA0 = 4.85, 5.35
SHARE = 5.9
LIT0 = 6.15
RISE = (7.3, 7.9)
SPIN = (7.9, 10.0)
FRIENDS = 8.7
DOWN = (10.0, 10.5)
DROP0, FWOOM = 10.4, 11.0
FRONT = 11.5
JOY = (11.9, 12.6)
HFADE = (13.4, 14.2)
TEASE = 14.2
TURN = 14.6
QPOP = 14.9

COLD, WARM = (120, 136, 170), (214, 54, 64)
COLD_D, WARM_D = (90, 104, 140), (160, 30, 46)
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

# ---------------------------------------------------------------- bauble state
def bauble_state(t):
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, cheek=0.0)
    b = dict(x=BX, y=GROUND - R, rot=0.0, sq=1.0, shiver=1.0, warm=warm_of(t), mirror=0.0, f=f)
    rest = GROUND - R
    if t < CRACK:                                          # frozen, sunk in the ice, wiggling
        b["y"] = GROUND - R - 22
        b["rot"] = math.sin(t * 16) * 4
        f.update(eyes="closed", mouth="line")
        if t > WIG + 0.4: f.update(eyes="open", mouth="o", lx=-0.9, ly=-0.2)
        if t >= DROOP: f.update(mouth="sad", lx=-0.9, ly=0.2); b["rot"] = math.sin(t * 30) * 1.5
        if t >= NUDGE[0] + 0.15: f.update(mouth="o")
    elif t < LAND:                                         # POP - flies up, one spin
        k = seg(t, CRACK, LAND)
        b["y"] = lerp(GROUND - R - 22, rest, k) - math.sin(k * math.pi) * 300
        b["rot"] = -360 * ease(k)
        f.update(eyes="closed" if k < 0.5 else "open", mouth="o", lx=0, ly=-0.5)
    elif t < ROLL[0]:
        k = seg(t, LAND, ROLL[0]); b["sq"] = 1 - 0.18 * math.sin(k * math.pi)
        f.update(eyes="open", mouth="o", lx=-0.5)
    elif t < BACK[0]:                                      # rolls left ... into Ranta
        k = ease_in(seg(t, ROLL[0], ROLL[1])) * 0.5 + seg(t, ROLL[0], ROLL[1]) * 0.5
        b["x"] = lerp(BX, RX1 + 205, k)
        b["rot"] = math.degrees((BX - b["x"]) / R)
        f.update(eyes="closed", mouth="o")
    elif t < BACK[1]:                                      # BONK - rolls back
        k = ease_out(seg(t, BACK[0], BACK[1]))
        b["x"] = lerp(RX1 + 205, BX, k)
        b["rot"] = math.degrees((BX - b["x"]) / R)
        f.update(eyes="closed", mouth="o")
    elif t < SHARE:                                        # gray, cold
        k = seg(t, BACK[1], BACK[1] + 0.3); b["rot"] = math.sin(k * math.pi * 2) * 6 * (1 - k)
        f.update(eyes="open", mouth="o", lx=-1.0, ly=-0.2)
        if t >= SAD0 - 0.2: f.update(mouth="sad", lx=-0.8, ly=0.3); b["sq"] = 0.96
    else:
        w = b["warm"]; b["shiver"] = max(0.0, 1 - 2 * w)
        f.update(mouth="o", lx=-0.7, ly=0.0)
        if t >= LIT0 + 0.5: f.update(eyes="happy", mouth="grin", cheek=1.0)
        if t >= RISE[0]:
            up = ease(seg(t, RISE[0], RISE[1])) * (1 - ease(seg(t, DOWN[0], DOWN[1])))
            b["y"] = rest - 330 * up + math.sin(t * 3) * 10 * up
            b["mirror"] = ease(seg(t, RISE[1] - 0.2, RISE[1] + 0.3)) * (1 - ease(seg(t, HFADE[0], HFADE[1])) * 0.6)
            if t < DOWN[1]: f.update(eyes="happy", mouth="grin", cheek=1.0, lx=0.0, ly=0.0)
        if t >= DOWN[1]:
            k = seg(t, DOWN[1], DOWN[1] + 0.25); b["sq"] = 1 - 0.12 * math.sin(k * math.pi)
        for h0 in JOY:
            if h0 <= t < h0 + 0.7: b["y"] = rest - math.sin(seg(t, h0, h0 + 0.7) * math.pi) * 60
        if t >= TURN: f.update(eyes="open", mouth="o", lx=-1.0, ly=0.3)
    return b

def draw_face(d, cx, cy, f, warm, t, blinks, sc=1.0):
    lx, ly = f["lx"] * 7 * sc, f["ly"] * 6 * sc
    bl = blink_at(t, blinks)
    for sd in (-1, 1):
        ex = cx + sd * 34 * sc + lx; ey = cy
        e = f["eyes"]
        if e == "open" and bl < 0.5:
            d.ellipse((ex - 12 * sc, ey + ly - 15 * sc, ex + 12 * sc, ey + ly + 15 * sc), fill=(40, 22, 30, 255))
            d.ellipse((ex - 6 * sc, ey + ly - 9 * sc, ex + 1 * sc, ey + ly - 3 * sc), fill=(255, 255, 255, 255))
        elif e == "happy":
            d.arc((ex - 12 * sc, ey - 6 * sc, ex + 12 * sc, ey + 14 * sc), 200, 340, fill=INK, width=max(3, int(6 * sc)))
        else:
            d.arc((ex - 12 * sc, ey - 10 * sc, ex + 12 * sc, ey + 6 * sc), 20, 160, fill=INK, width=max(3, int(6 * sc)))
        cr = (12 + 4 * f["cheek"]) * sc
        d.ellipse((cx + sd * 52 * sc - cr, ey + 26 * sc - cr * 0.6, cx + sd * 52 * sc + cr, ey + 26 * sc + cr * 0.6),
                  fill=mix((170, 150, 205), (255, 170, 160), warm) + (220,))
    mx, my = cx + lx * 0.6, cy + 28 * sc
    m = f["mouth"]; w3 = max(2, int(3 * sc)); w5 = max(3, int(5 * sc))
    if m == "grin": d.chord((mx - 14 * sc, my - 6 * sc, mx + 14 * sc, my + 14 * sc), 0, 180, fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "o": d.ellipse((mx - 8 * sc, my - 3 * sc, mx + 8 * sc, my + 14 * sc), fill=(120, 40, 50, 255), outline=INK, width=w3)
    elif m == "line": d.line((mx - 10 * sc, my + 4 * sc, mx + 10 * sc, my + 4 * sc), fill=INK, width=w5)
    else: d.arc((mx - 12 * sc, my, mx + 12 * sc, my + 16 * sc), 205, 335, fill=INK, width=w5)

def draw_bauble(frame, t, b):
    warm = b["warm"]; f = b["f"]
    S = 420; O = S // 2
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    body = mix(COLD, WARM, warm); dark = mix(COLD_D, WARM_D, warm); band = mix(GRAY, GOLD, warm)
    # loop + cap
    d.arc((O - 18, O - R - 62, O + 18, O - R - 22), 180, 360, fill=INK, width=7)
    d.rounded_rectangle((O - 30, O - R - 34, O + 30, O - R + 8), radius=6, fill=band + (255,), outline=INK, width=7)
    d.ellipse((O - R, O - R, O + R, O + R), fill=body + (255,))
    d.chord((O - R, O - R, O + R, O + R), 20, 160, fill=dark + (140,))
    d.rectangle((O - R + 4, O - 66, O + R - 4, O - 44), fill=band + (255,))
    d.ellipse((O - R, O - R, O + R, O + R), outline=INK, width=8)
    # mirror tiles (peak): little bright squares that slide around as it spins
    if b["mirror"] > 0.01:
        mm = b["mirror"]
        for row in range(-3, 4):
            yy = O + row * 30
            half = math.sqrt(max(0, R * R - (row * 30) ** 2)) - 10
            if -50 < row * 30 < 80: continue
            for j in range(10):
                u = (j / 10 + t * 0.6) % 1.0
                xx = O + math.sin((u - 0.5) * math.pi) * half
                vis = math.cos((u - 0.5) * math.pi)
                if vis < 0.2: continue
                s = 9 * vis
                a = int(220 * mm * (0.5 + 0.5 * math.sin(t * 9 + j * 1.7 + row)))
                d.rectangle((xx - s, yy - 8, xx + s, yy + 8), fill=(255, 245, 210, a))
    # shine
    d.ellipse((O - R * 0.62, O - R * 0.72, O - R * 0.22, O - R * 0.42), fill=(255, 255, 255, int(140 + 80 * warm)))
    draw_face(d, O, O + 10, f, warm, t, [3.0, 7.0, 12.9, 16.6])
    if abs(b["rot"]) > 0.01:
        lay = lay.rotate(b["rot"], resample=Image.BICUBIC, center=(O, O))
    if abs(b["sq"] - 1) > 0.005:
        nh = int(S * b["sq"]); lay = lay.resize((int(S * (2 - b["sq"])), nh), Image.BICUBIC)
        ox, oy = lay.width / 2, O * b["sq"] + R * (1 - b["sq"])
    else: ox, oy = O, O
    sv = 2.0 * b["shiver"] * math.sin(t * 60)
    if warm > 0.05:
        add_glow(frame, b["x"], b["y"], int(220 + 120 * b["mirror"]), (255, 150, 120), 0.35 * warm * fade_amt(t, 0.5))
    paste(frame, lay, b["x"] - ox + sv, b["y"] - oy)

# ---------------------------------------------------------------- ice block
CHUNKS = []
_r = random.Random(58)
for j in range(9):
    CHUNKS.append((_r.uniform(-160, 160), _r.uniform(-120, -20), _r.uniform(-1, 1), _r.uniform(260, 520), _r.uniform(20, 36)))

def draw_ice(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    if t < CRACK:
        x0, x1, y0 = BX - 165, BX + 165, GROUND - 330
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((x0, y0, x1, GROUND + 6), radius=30, fill=(170, 215, 255, 55), outline=(120, 170, 230, 255), width=7)
        ld.rounded_rectangle((x0 + 14, y0 + 14, x1 - 14, GROUND - 8), radius=22, outline=(235, 248, 255, 120), width=4)
        frame.alpha_composite(lay); d = ImageDraw.Draw(frame, "RGBA")
        d.line((x0 + 30, y0 + 24, x0 + 90, y0 + 24), fill=(255, 255, 255, 200), width=8)
        d.line((x1 - 60, y0 + 70, x1 - 30, y0 + 40), fill=(255, 255, 255, 170), width=6)
        if t >= NUDGE[0] + 0.15:                           # crack lines grow
            k = seg(t, NUDGE[0] + 0.15, CRACK)
            pts = [(BX - 150, y0 + 10), (BX - 90, y0 + 60), (BX - 40, y0 + 40), (BX + 20, y0 + 100), (BX + 90, y0 + 70)]
            n = max(2, int(len(pts) * k) + 1)
            d.line(pts[:n], fill=(255, 255, 255, 255), width=6)
        if WIG <= t < WIG + 0.4:
            d.line((BX + 40, y0 + 6, BX + 70, y0 + 60, BX + 110, y0 + 80), fill=(255, 255, 255, 220), width=5)
    elif t < CRACK + 0.9:                                  # chunks fly
        k = seg(t, CRACK, CRACK + 0.9)
        for (dx, dy, vx, vy, s) in CHUNKS:
            x = BX + dx + vx * 380 * k; y = GROUND + dy - vy * k + 900 * k * k
            a = int(230 * (1 - k))
            ang = k * 6 * vx
            pts = [(x + math.cos(ang + q * 2.1) * s, y + math.sin(ang + q * 2.1) * s) for q in range(3)]
            d.polygon(pts, fill=(190, 225, 255, a), outline=(90, 120, 170, a))

# ---------------------------------------------------------------- friends (ep56 sock + ep57 tree with Hoshi)
def draw_friends(frame, t):
    a = ease(seg(t, FRIENDS - 0.3, FRIENDS + 0.4))
    lit = ease(seg(t, FRIENDS, FRIENDS + 0.5)) * fade_amt(t, 0.45)
    d = ImageDraw.Draw(frame, "RGBA")
    dy = 0.0
    for h0 in JOY:
        if h0 + 0.1 <= t < h0 + 0.75: dy = -math.sin(seg(t, h0 + 0.1, h0 + 0.75) * math.pi) * 34
    sc = 0.42
    green = mix((40, 50, 70), (64, 158, 104), lit)
    tiers = ((-50, 175, 250), (-190, 140, 370), (-305, 104, 486))
    d.rounded_rectangle((MTX - 13, GROUND - 30 + dy, MTX + 13, GROUND + dy), radius=4, fill=mix((40, 36, 44), (150, 96, 64), lit) + (255,), outline=INK, width=4)
    for by, hw, ty in tiers:
        pts = [(MTX - hw * sc, GROUND + by * sc + dy), (MTX + hw * sc, GROUND + by * sc + dy), (MTX, GROUND - ty * sc + dy)]
        d.polygon(pts, fill=green + (255,)); d.line(pts + [pts[0]], fill=INK, width=4, joint="curve")
    for i in range(9):
        yy = 40 + i * 20; hw = (165 - yy * 0.6 / 0.42 * 0.3) * sc
        x = MTX + (-1 if i % 2 else 1) * hw * 0.55 * (1 - yy / 230); y = GROUND - yy * 1.0 + dy - 4
        col = mix((70, 76, 96), [(255, 90, 90), (255, 210, 90), (110, 200, 255), (255, 150, 220)][i % 4], lit)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=col + (255,))
    # tiny face
    draw_face(d, MTX, GROUND - 58 + dy, dict(eyes="happy" if lit > 0.5 else "open", mouth="grin" if lit > 0.5 else "o",
              lx=-0.4, ly=0, cheek=1.0 * lit), lit, t, [9.9, 15.0], sc=0.42)
    # Hoshi as the star on top
    hy = GROUND - 486 * sc - 18 + dy
    if lit > 0.05: add_glow(frame, MTX, hy, 90, (255, 214, 140), 0.5 * lit)
    d = ImageDraw.Draw(frame, "RGBA")
    d.polygon(star_poly(MTX, hy, 24, 0.0), fill=mix((90, 90, 110), (255, 220, 120), lit) + (255,), outline=INK)
    # the sock hanging on a branch (red with white cuff)
    sx, sy = MTX + 44, GROUND - 120 + dy
    red = mix((60, 50, 64), (214, 60, 70), lit)
    d.line((sx, sy - 22, sx, sy - 10), fill=INK, width=3)
    d.polygon([(sx - 14, sy - 10), (sx + 14, sy - 10), (sx + 14, sy + 30), (sx + 36, sy + 30), (sx + 36, sy + 50), (sx - 14, sy + 50)],
              fill=red + (255,), outline=INK)
    d.rectangle((sx - 17, sy - 14, sx + 17, sy), fill=mix((90, 96, 110), (250, 250, 255), lit) + (255,), outline=INK)
    for sd in (-1, 1):
        d.arc((sx + sd * 6 - 4, sy + 12, sx + sd * 6 + 4, sy + 20), 200, 340, fill=INK, width=3)
    if a < 1:                                              # fade in (draw dark veil)
        pass

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:
        st.update(mouth="o"); look_at(st, BX, GROUND - 120)
    elif t < DODGE[1]:                                     # CRACK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.2)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, BX, GROUND - 100)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st["mouth"] = "line"; look_at(st, BX, GROUND - 100)
    elif t < NUDGE[0]:                                     # stares
        st.update(x=RX1, mouth="line"); look_at(st, BX, GROUND - 100)
    elif t < CRACK:                                        # nudge the ice
        k = math.sin(seg(t, NUDGE[0], NUDGE[1] + 0.05) * math.pi)
        st.update(x=RX1 + 22 * k, lean=0.32 * k, mouth="line", lookx=0.9, looky=0.3)
    elif t < BONK:                                         # POP ... it lands ... it rolls at him
        b = bauble_state(t)
        st.update(x=RX1, mouth="o")
        if t < CRACK + 0.4: st.update(y=GROUND - math.sin(seg(t, CRACK, CRACK + 0.4) * math.pi) * 40, flame=1.5)
        look_at(st, b["x"], b["y"])
        if t >= ROLL[0]: st.update(flame=1.3, lookx=0.9, looky=0.4)
    elif t < SAD0:                                         # BONK - bowling-pin wobble, stays up, deadpan
        k = seg(t, WOB[0], WOB[1])
        st.update(x=RX1, mouth="o", flame=1.0 + 0.6 * (1 - k) * (t < WOB[1]))
        st["lean"] = -1.7 * math.exp(-k * 3.2) * math.cos(k * math.pi * 4.5) * (t < WOB[1])
        if t < BONK + 0.25: st["blink"] = 1.0
        if t >= WOB[1]: st.update(mouth="line", lookx=0.0, looky=0.1, lean=0.0)
        if DEAD <= t < DEAD + 0.15: st["blink"] = 1.0
        if t >= DEAD + 0.25: look_at(st, BX, GROUND - 100)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.4))
        st.update(x=RX1, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=-0.04 * k); look_at(st, BX, GROUND - 100)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RX1, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX1
        if t < SHARE - 0.3:
            st.update(mouth="smile"); look_at(st, BX, GROUND - 200)
        elif t < DROP0:                                    # THE SHARE ... warm ... mirror ball
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.3 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))),
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            b = bauble_state(t); look_at(st, b["x"], b["y"])
            if t >= LIT0: st["mouth"] = "grin"
            if FRIENDS <= t < FRIENDS + 0.7: st["mouth"] = "o"; look_at(st, MTX, GROUND - 150)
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
                st.update(mouth="o"); look_at(st, KETTLE[0], KETTLE[1] - 60)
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
    sx, sy = BX, GROUND - R - 250
    return lerp(sx, ex, k) + math.sin(k * math.pi * 2) * 40, lerp(sy, ey, k) - math.sin(k * math.pi) * 120

DOTS = []
_r2 = random.Random(5858)
for j in range(46):
    DOTS.append((_r2.uniform(0, 6.283), _r2.uniform(260, 1000), _r2.uniform(0.6, 1.0), _r2.uniform(0, 6.28)))
DCOLS = [(255, 236, 170), (255, 180, 170), (190, 225, 255), (255, 210, 120)]

def draw_dots(frame, t, b):
    a = ease(seg(t, RISE[1] - 0.1, RISE[1] + 0.4)) * fade_amt(t, 0.0)
    if a <= 0.01: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i, (ang, rr, ry, ph) in enumerate(DOTS):
        an = ang + t * 0.9
        x = b["x"] + math.cos(an) * rr; y = b["y"] + math.sin(an) * rr * 0.55 * ry
        y = min(y, GROUND + 20)
        s = 14 + 8 * math.sin(t * 5 + ph)
        ld.ellipse((x - s, y - s * 0.7, x + s, y + s * 0.7), fill=DCOLS[i % 4] + (int(230 * a),))
    frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
    frame.alpha_composite(lay)

def draw_kettle(frame, t):
    """tomorrow's friend, a shadow only: a little kettle, shivering, two eyes"""
    a = ease(seg(t, TEASE, TEASE + 0.5))
    if a <= 0.01: return
    kx, ky = KETTLE; sv = 3 * math.sin(t * 55); r = 60
    d = ImageDraw.Draw(frame, "RGBA")
    col = (14, 14, 34, int(255 * a)); edge = (120, 140, 210, int(200 * a))
    d.polygon([(kx - r - 52 + sv, ky - 46), (kx - r + 6 + sv, ky - 6), (kx - r + 6 + sv, ky + 20), (kx - r - 40 + sv, ky - 30)], fill=col, outline=edge)
    d.arc((kx - 44 + sv, ky - r - 50, kx + 44 + sv, ky - r + 30), 180, 360, fill=edge, width=5)
    d.ellipse((kx - r + sv, ky - r * 0.9, kx + r + sv, ky + r), fill=col, outline=edge, width=3)
    d.ellipse((kx - 12 + sv, ky - r * 0.9 - 18, kx + 12 + sv, ky - r * 0.9 + 4), fill=col, outline=edge, width=2)
    bl = 1.0 if (TEASE + 0.9 <= t < TEASE + 1.05) or t < TEASE + 0.35 else blink_at(t, [16.4])
    if bl < 0.5:
        for sd in (-1, 1):
            ex, ey = kx + sd * 15 + sv, ky - 2
            d.ellipse((ex - 6, ey - 8, ex + 6, ey + 8), fill=(250, 250, 255, int(255 * a)))
    if t >= QPOP:
        k = ease_out(seg(t, QPOP, QPOP + 0.3)); f = font(FONT_BLACK, int(120 * k) + 4)
        d.text((kx - 150, ky - 270), "?", font=f, fill=(255, 214, 140, int(255 * k)))

def draw_scene(frame, t, rs):
    b = bauble_state(t)
    if t >= FRIENDS - 0.3: draw_friends(frame, t)
    draw_kettle(frame, t)
    if t >= RISE[1] - 0.1:
        a = fade_amt(t)
        cg = ease_out(seg(t, RISE[1] - 0.1, RISE[1] + 0.5))
        add_glow(frame, b["x"], b["y"], int(640 * cg), (255, 200, 150), 0.25 * a * cg)
    if RISE[1] <= t < RISE[1] + 1.1:                       # a ring when the spin starts
        k = seg(t, RISE[1], RISE[1] + 1.1); r = lerp(120, 760, ease_out(k)); cx, cy = b["x"], b["y"]
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 220, 160, int(160 * (1 - k))), width=18)
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    if FRIENDS <= t < FRIENDS + 1.0:                       # a ring when the friends light up
        k = seg(t, FRIENDS, FRIENDS + 1.0); r = lerp(60, 380, ease_out(k)); cx, cy = MTX, GROUND - 120
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 230, 170, int(150 * (1 - k))), width=12)
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    draw_bauble(frame, t, b)
    draw_ice(frame, t)
    draw_dots(frame, t, b)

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
    d = ImageDraw.Draw(frame, "RGBA")
    if CRACK <= t < CRACK + 0.45:
        burst(d, BX, GROUND - 120, seg(t, CRACK, CRACK + 0.45), 1.2)
    if LAND <= t < LAND + 0.35:
        bump_mark(d, BX, GROUND - 20, seg(t, LAND, LAND + 0.35), 0.8)
    if BONK <= t < BONK + 0.45:                            # BONK mark between them
        k = seg(t, BONK, BONK + 0.45); bump_mark(d, RX1 + 95, GROUND - 120, k, 1.2)
        for j in range(3):                                 # little dizzy stars over Ranta
            a = t * 8 + j * 2.1
            d.polygon(star_poly(HEAD[0] + math.cos(a) * 70, HEAD[1] - 40 + math.sin(a) * 18, 14, a), fill=(255, 230, 140, int(255 * (1 - k))))
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps to the cap
        fx, fy = flame_tip(rs); ex, ey = BX, GROUND - R - R - 14
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        k = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    d = ImageDraw.Draw(frame, "RGBA")
    if DROP0 <= t < FWOOM + 0.02:                          # one dot of light floats down into his flame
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
SHAKES = [WIG, CRACK, BONK, RISE[1]]

def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1400, 860, 1.4), (2.3, 1400, 860, 1.4), (3.4, 1360, 860, 1.25), (5.6, 1410, 860, 1.3),
        (7.2, 1440, 800, 1.15), (8.2, 1530, 700, 0.95), (10.2, 1530, 720, 0.98), (11.4, 1500, 860, 1.15), (13.8, 1500, 860, 1.15),
        (14.7, 1200, 890, 1.35), (18.0, 1190, 895, 1.4)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1400, 860, 1.3), (2.3, 1400, 860, 1.3), (3.4, 1360, 860, 1.12), (5.6, 1410, 860, 1.25),
        (7.2, 1440, 790, 1.08), (8.2, 1530, 690, 0.9), (10.2, 1530, 720, 0.92), (11.4, 1520, 860, 1.0), (13.8, 1520, 860, 1.0),
        (14.7, 1150, 890, 1.28), (18.0, 1140, 895, 1.3)])
    for t0 in SHAKES:
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 2.4, [57, 60, 64], 45), (2.4, 3.9, [55, 59, 62], 43), (3.9, 4.85, [53, 57, 60], 41),
        (4.85, 5.35, [50, 53, 57], 38), (5.35, 5.9, [53, 56, 60], 41), (5.9, 7.3, [55, 59, 62, 65], 43),
        (7.3, 8.7, [53, 57, 60, 64], 44), (8.7, 14.2, [60, 64, 67, 71], 48), (14.2, 18.0, [57, 60, 64, 69], 40)])
    def crk(t0, g=0.08, p=0.3):
        snd.add(snd.noise(0.12, 4000, 1500, lambda x: np.exp(-x * 30)), t0, g, p); snd.add(snd.tok(1800, 0.04), t0, g * 0.6, p)
    def fwump(t0, g=0.08, p=0.4):
        snd.add(snd.noise(0.25, 1800, 300, lambda x: np.exp(-x * 12)), t0, g, p); snd.add(snd.thump(), t0, g * 0.6, p)
    # hook: frozen bauble wiggles - CRACK
    for i in range(3): snd.add(snd.tok(1500 + 200 * (i % 2), 0.03), 0.0 + i * 0.07, 0.05, 0.3)
    crk(WIG, 0.10)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 0.9, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    snd.add(snd.noise(0.4, 600, 300, lambda x: np.clip(1 - x / 0.4, 0, 1) * 0.4), DROOP, 0.035, 0.3)
    # joke: nudge ... CRACK ... POP ... land ... roll ... BONK ... tonk tonk tonk ... deadpan
    snd.add(snd.tok(800, 0.05), NUDGE[0] + 0.15, 0.06, 0.3)
    for i in range(3): crk(NUDGE[0] + 0.2 + i * 0.07, 0.05)
    crk(CRACK, 0.14); snd.add(snd.boing(200, 1000, 0.3), CRACK, 0.12, 0.3)
    snd.add(snd.tok(1300, 0.05), LAND, 0.08, 0.3); snd.add(snd.boing(300, 600, 0.2), LAND, 0.05, 0.3)
    snd.add(snd.noise(0.38, 300, 900, lambda x: np.clip(x / 0.38, 0, 1) * 0.6), ROLL[0], 0.06, 0.1)          # rumble roll
    snd.add(snd.tok(420, 0.08), BONK, 0.13, -0.1); snd.add(snd.thump(), BONK, 0.08, -0.1)
    for i, tt in enumerate((0.25, 0.5, 0.72, 0.9)): snd.add(snd.tok(700 + 120 * (i % 2), 0.05), BONK + tt, 0.06 * (1 - i * 0.18), -0.2)
    snd.add(snd.tok(1200, 0.04), DEAD, 0.04, -0.2)                                           # blink
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... warm from the cap down
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.musicbox(PENTA[3 + i], 1.0, 3), LIT0 + i * 0.12, 0.05, 0.2)
    # rise + mirror-ball spin: twinkles sweep left to right
    snd.add(snd.noise(0.6, 600, 3000, lambda x: np.clip(x / 0.6, 0, 1) * 0.4), RISE[0], 0.04, 0.2)
    snd.play(THEME_B, RISE[1], 0.25, 0.07, pan=0.0)
    for i in range(16): snd.add(snd.musicbox(PENTA[(i * 3) % len(PENTA)], 0.8, 4), RISE[1] + 0.05 + i * 0.13, 0.04, -0.7 + (i % 8) * 0.2)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), FRIENDS + i * 0.07, 0.07, 0.6 - i * 0.1)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.1, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.tok(1050, 0.05), h + 0.35, 0.05, 0.4)
    # teaser: a tiny cold shiver ... a little lid rattle ... "?"
    for i in range(6): snd.add(snd.tok(1700 + 120 * (i % 2), 0.03), TEASE + 0.3 + i * 0.07, 0.03, -0.6)
    snd.add(snd.musicbox(88, 1.2, 3), QPOP, 0.06, -0.4); snd.add(snd.musicbox(91, 1.4, 3), QPOP + 0.2, 0.06, -0.4)
    snd.add(snd.boing(500, 1000, 0.3), QPOP, 0.05, 0.0)
    snd.ambience()
    snd.title_music()
