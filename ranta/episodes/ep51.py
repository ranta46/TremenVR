"""Episode 51 "Who Is in the Ice?"
Beat: frame 0 -> a little teddy bear is FROZEN inside an ice cube right next to Ranta; it knocks on the ice from inside
      (tok tok), the cube hops - CLONK - and Ranta hops back.
      -> Ranta comes close and stares, leaning in closer ... closer ... his face touches the ice - tink.
      -> JOKE: he is STUCK to the ice! He tugs once, twice, three times (squeak, squeak), stretching - POP, he flies back
         and lands on his bottom-ring with a wobble. The teddy giggles inside the ice.
      -> the teddy shivers, frost grows, its eyes droop -> sad (blue flame) -> idea
      -> THE SHARE: flame to the top of the ice, a spark jumps (ting-ting) into the teddy's heart patch -> it glows warm,
         cracks run through the ice - CRACK - the ice breaks into sparkles; the warm teddy pops out
      -> it runs and hugs Ranta - SQUEAK (he squishes; small second laugh)
      -> PEAK (new): from the hug a big warm ring rolls out over the whole city, and every snowflake it touches turns gold
      -> one gold snowflake floats down into Ranta's flame -> 1.35 -> face front, grin, hops together
      -> loop: rumble ... a big clump of snow falls - FLUMP - and buries them both; two pairs of eyes blink out of the
         snow, the teddy knocks (tok tok) like frame 0, Ranta grins
Changes vs ep48-50: first image (already trapped in a clear block; not hidden under a lid, falling, stuck on a pole),
partner type (toy; ep48 food, ep49 gift box, ep50 clothing), title form (a question "Who Is in the X?"),
peak (a ring of warmth that turns the snow gold; not a steam heart, windows lighting up, a sky ribbon).
Refs: USE NEXT 1 (one tiny joke: face stuck to the ice + squeak hug), 2 (loop: buried in a snow block like frame 0),
3 (frame 0 reads in one second: a teddy frozen in ice).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 51
EP_TITLE = "Who Is in the Ice?"
SYNOPSIS = "A little teddy bear is frozen in a block of ice. Ranta looks too close and gets stuck to the ice! Ranta shares a spark, the ice breaks, and a warm hug turns all the snow to gold."
STORY = 20.5
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (2.5, 5.4, "Stuck!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 12.4
EGG_POS = (1130, GROUND - 2)

def stars(): return base_stars(seed=515)

U = 1.35                     # teddy scale
IX = 1595                    # ice cube centre (bottom on the roof)
IW, IH = 135, 300            # half width, height
TX0 = IX                     # teddy inside the ice
RX0, RXB, RX1, RXS, RXT = 1300, 1250, 1290, 1308, 1284
RX2 = 1300
TXH = RX2 + 178              # teddy while hugging
TX2 = 1545                   # teddy after the hug

KNOCK = (0.1, 0.32)
CLONK = 0.5
DODGE = (0.5, 1.0)
WALK1 = (1.15, 1.6)
LEAN0, TOUCH = 1.8, 2.65
TUGS = [(2.95, 3.35), (3.4, 3.8), (3.85, 4.3)]
POP = 4.3
LANDB = 4.85
GIGGLE = (4.4, 5.3)
WALK1B = (5.35, 5.6)
SAD0, IDEA0 = 5.9, 6.6
SHARE = 7.25
LIT0 = 7.55
CR0, BREAK = 7.9, 8.75
OUT = (8.75, 9.25)
RUN = (9.3, 9.7)
SQUEEZE = (9.85, 10.35)
LET = 10.5
BACK = (10.6, 10.95)
RING0, RING1 = 10.9, 12.6
DROP0, FWOOM = 13.6, 14.8
FRONT = 15.3
JOY = (15.8, 16.6)
RUMBLE = 17.4
CLUMP0, FLUMP = 17.75, 18.2
TAP2 = (19.2, 19.5)

FUR_C, FUR_W = (150, 158, 192), (200, 142, 88)
MUZ_C, MUZ_W = (198, 204, 224), (244, 220, 178)
HRT_C, HRT_W = (150, 140, 182), (238, 92, 108)
EAR_C, EAR_W = (178, 170, 200), (236, 170, 150)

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

# ---------------------------------------------------------------- teddy
def teddy_state(t):
    """x, yb (feet), warm 0..1, face dict, pose dict"""
    f = dict(eyes="open", mouth="sad", lx=-0.6, ly=0.0, shiver=1.0, cheek=0.0)
    p = dict(armL=0.0, armR=0.0, hug=0.0, sq=1.0, lean=0.0)
    x, yb, warm = TX0, GROUND - 6, 0.0
    if t < CLONK:                                          # knock knock from inside
        f.update(mouth="o", lx=-1.0)
        for k0 in KNOCK:
            if k0 <= t < k0 + 0.16: p["armL"] = math.sin(seg(t, k0, k0 + 0.16) * math.pi)
    elif t < WALK1[1]:
        f.update(mouth="o", lx=-1.0, ly=-0.2)
    elif t < POP:                                          # watches Ranta come close ... and get stuck
        f.update(mouth="o" if t < TOUCH else "line", lx=-1.0, ly=-0.3)
        if LEAN0 + 0.3 <= t < TOUCH: p["armL"] = 0.7 * ease(seg(t, LEAN0 + 0.3, TOUCH))       # paw on the ice
        if t >= TOUCH: f.update(eyes="open", mouth="o")
    elif t < SAD0:                                         # giggles
        g = GIGGLE[0] <= t < GIGGLE[1]
        f.update(eyes="happy" if g else "open", mouth="smile" if g else "sad", cheek=1.0 if g else 0.0, shiver=0.0 if g else 1.0)
        if g: p["armR"] = 0.6; p["sq"] = 1 + 0.03 * math.sin(t * 40)
        if t >= GIGGLE[1]: f.update(lx=-0.3, ly=0.8)
    elif t < SHARE:
        f.update(eyes="closed" if t < IDEA0 + 0.3 else "open", mouth="sad", lx=-0.5, ly=0.8 if t < IDEA0 + 0.3 else -0.3)
    else:
        warm = ease(seg(t, LIT0, LIT0 + 1.0))
        f.update(shiver=0.0, mouth="o", lx=-0.6, ly=-0.6)
        if t >= LIT0 + 0.3: f.update(eyes="open", mouth="o")
        if t < OUT[0]:
            pass
        elif t < RUN[0]:                                   # pops out of the broken ice
            k = seg(t, OUT[0], OUT[1])
            yb = GROUND - 6 - math.sin(k * math.pi) * 120; f.update(eyes="happy", mouth="smile", cheek=1.0)
            p.update(armL=1.0 * math.sin(k * math.pi), armR=1.0 * math.sin(k * math.pi))
        elif t < SQUEEZE[0]:                               # runs to Ranta, arms out
            k = ease(seg(t, RUN[0], RUN[1]))
            x = lerp(TX0, TXH, k); yb = GROUND - 6 - abs(math.sin(t * 22)) * 10 * (k < 1)
            f.update(eyes="happy", mouth="smile", cheek=1.0); p.update(hug=k, lean=-0.15 * k)
        elif t < LET:                                      # SQUEEZE
            x = TXH; k = seg(t, SQUEEZE[0], SQUEEZE[1])
            p.update(hug=1.0, lean=-0.15, sq=1 - 0.1 * math.sin(k * math.pi))
            f.update(eyes="happy", mouth="smile", cheek=1.0)
        elif t < CLUMP0 + 0.3:
            k = ease(seg(t, BACK[0], BACK[1]))
            x = lerp(TXH, TX2, k); p.update(hug=1 - ease(seg(t, LET, LET + 0.2)))
            f.update(eyes="happy", mouth="smile", cheek=1.0, lx=0.0, ly=-0.9)
            if t >= RING1: f.update(eyes="open", lx=-0.9, ly=-0.6)
            if DROP0 <= t < FWOOM: f.update(lx=-0.8, ly=-0.8)
            if t >= FWOOM: f.update(eyes="happy", lx=-0.6, ly=0.0)
            if t >= FRONT: f.update(lx=0.0, ly=0.0, mouth="smile")
            for h0 in JOY:
                if h0 <= t < h0 + 0.62:
                    kk = seg(t, h0 + 0.05, h0 + 0.62); yb = GROUND - 6 - math.sin(kk * math.pi) * 80
                    p.update(armL=math.sin(kk * math.pi), armR=math.sin(kk * math.pi))
            if t >= RUMBLE: f.update(eyes="open", mouth="o", lx=0.0, ly=-1.0)
        else:                                              # buried in snow - eyes peek out
            x = TX2; f.update(eyes="open", mouth="o", lx=-0.8, ly=0.0)
            if t > 18.9: f.update(lx=-1.0)
            if TAP2[0] <= t < TAP2[1]: p["armL"] = 1.0
    return x, yb, warm, f, p

def draw_teddy(frame, t, x, yb, warm, f, p):
    LW, LH, OX, OY = 520, 520, 260, 440
    lay = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    _teddy_local(lay, t, OX, OY, warm, f, p)
    lay = lay.resize((int(LW * U), int(LH * U)), Image.BICUBIC)
    paste(frame, lay, x - OX * U, yb - OY * U)

def _teddy_local(frame, t, x, yb, warm, f, p):
    d = ImageDraw.Draw(frame, "RGBA")
    fur = mix(FUR_C, FUR_W, warm); muz = mix(MUZ_C, MUZ_W, warm); hrt = mix(HRT_C, HRT_W, warm); ear = mix(EAR_C, EAR_W, warm)
    sq = p["sq"]; sv = 2.2 * f["shiver"] * math.sin(t * 60)
    x = x + sv
    if warm > 0.02: add_glow(frame, x, yb - 80, int(170 + 60 * warm), (255, 190, 130), 0.4 * warm)
    d = ImageDraw.Draw(frame, "RGBA")
    def ell(cx, cy, rx, ry, c, o=5):
        d.ellipse((cx - rx - o, cy - ry - o, cx + rx + o, cy + ry + o), fill=INK)
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=c + (255,))
    lean = p["lean"] * 60
    by = yb - 54 * sq; hy = yb - 128 * sq
    # legs
    for s in (-1, 1): ell(x + s * 24, yb - 14, 21, 15, fur)
    for s in (-1, 1): d.ellipse((x + s * 24 - 10, yb - 20, x + s * 24 + 10, yb - 8), fill=muz + (255,))
    # body
    ell(x + lean * 0.3, by, 42, 46 * sq, fur)
    # heart patch
    hx_, hy_ = x + lean * 0.3, by + 4
    if warm > 0.05: add_glow(frame, hx_, hy_, 70, (255, 150, 140), 0.6 * warm); d = ImageDraw.Draw(frame, "RGBA")
    d.polygon([(hx_ - 15, hy_ - 6), (hx_, hy_ + 13), (hx_ + 15, hy_ - 6), (hx_ + 8, hy_ - 13), (hx_, hy_ - 7), (hx_ - 8, hy_ - 13)], fill=hrt + (255,), outline=INK)
    for i in range(5):                                      # stitches round the patch
        a = math.pi * (0.2 + i * 0.15)
        d.line((hx_ + math.cos(a) * 21, hy_ - 2 + math.sin(a) * 18, hx_ + math.cos(a) * 25, hy_ - 2 + math.sin(a) * 22), fill=INK, width=2)
    # arms
    def arm(s, up, hug):
        if hug > 0.01 and s < 0:                            # both arms reach left round Ranta
            pass
        ax_ = x + s * 44 + lean * 0.3; ay_ = by - 14
        ex_ = ax_ + s * 8 * (1 - up) + s * 10 * up; ey_ = ay_ + 22 * (1 - up) - 40 * up
        if hug > 0.01:
            ex_ = lerp(ex_, x - (84 if s < 0 else 66), hug); ey_ = lerp(ey_, by - (44 if s < 0 else -8), hug)
        d.line((ax_, ay_, ex_, ey_), fill=INK, width=36)
        d.line((ax_, ay_, ex_, ey_), fill=fur + (255,), width=26)
        d.ellipse((ex_ - 15, ey_ - 15, ex_ + 15, ey_ + 15), fill=INK); d.ellipse((ex_ - 11, ey_ - 11, ex_ + 11, ey_ + 11), fill=fur + (255,))
    arm(-1, p["armL"], p["hug"]); arm(1, p["armR"], p["hug"])
    # head
    hxx = x + lean
    for s in (-1, 1):
        ell(hxx + s * 34, hy - 34, 17, 17, fur); d.ellipse((hxx + s * 34 - 9, hy - 43, hxx + s * 34 + 9, hy - 25), fill=ear + (255,))
    ell(hxx, hy, 46, 42 * sq, fur)
    d.arc((hxx - 6, hy - 44, hxx + 6, hy - 20), 250, 290, fill=INK, width=2)
    for yy in (-38, -30): d.line((hxx - 4, hy + yy, hxx + 4, hy + yy), fill=INK, width=2)      # little stitch on the head
    d.ellipse((hxx - 22, hy + 2, hxx + 22, hy + 30), fill=muz + (255,), outline=INK, width=3)
    d.ellipse((hxx - 7, hy + 4, hxx + 7, hy + 13), fill=(52, 32, 38, 255))
    lx, ly = f["lx"] * 5, f["ly"] * 4
    bl = blink_at(t, [2.2, 6.2, 11.6, 16.3, 19.0])
    ey = hy - 8
    for s in (-1, 1):
        ex = hxx + s * 17 + lx
        if f["eyes"] == "open" and bl < 0.5:
            d.ellipse((ex - 6, ey + ly - 8, ex + 6, ey + ly + 8), fill=(40, 22, 30, 255))
            d.ellipse((ex - 4, ey + ly - 6, ex, ey + ly - 2), fill=(255, 255, 255, 255))
        elif f["eyes"] == "happy":
            d.arc((ex - 8, ey - 5, ex + 8, ey + 9), 200, 340, fill=INK, width=4)
        else:
            d.arc((ex - 8, ey - 8, ex + 8, ey + 3), 20, 160, fill=INK, width=4)
        cr = 7 + 3 * f["cheek"]
        d.ellipse((hxx + s * 31 - cr, hy + 10 - cr * 0.6, hxx + s * 31 + cr, hy + 10 + cr * 0.6), fill=mix((190, 150, 180), (255, 150, 150), warm) + (200,))
    mx, my = hxx + lx * 0.6, hy + 20
    m = f["mouth"]
    if m == "smile": d.arc((mx - 8, my - 6, mx + 8, my + 6), 20, 160, fill=INK, width=3)
    elif m == "o": d.ellipse((mx - 4, my - 1, mx + 4, my + 8), fill=(120, 40, 50, 255), outline=INK, width=2)
    elif m == "line": d.line((mx - 6, my + 3, mx + 6, my + 3), fill=INK, width=3)
    else: d.arc((mx - 7, my + 1, mx + 7, my + 10), 205, 335, fill=INK, width=3)
    if warm < 0.4:                                          # frost on the fur
        fa = int(210 * (1 - warm / 0.4))
        for fx, fy in ((-30, -150), (28, -160), (40, -60), (-36, -40)):
            d.ellipse((x + fx - 5, yb + fy - 5, x + fx + 5, yb + fy + 5), fill=(232, 244, 255, fa))

# ---------------------------------------------------------------- ice cube
def ice_hop(t):
    if CLONK <= t < CLONK + 0.3: return math.sin(seg(t, CLONK, CLONK + 0.3) * math.pi) * 34
    return 0.0

CRACKS = [[(0, -110), (-30, -150), (-22, -190), (-60, -215)], [(0, -110), (40, -80), (70, -40), (96, -10)],
          [(0, -110), (-50, -70), (-90, -50)], [(0, -110), (30, -170), (80, -200)], [(0, -110), (8, -40), (-20, 0)]]
SHARDS = [(random.Random(70 + i).uniform(-90, 90), random.Random(80 + i).uniform(-210, -10), random.Random(90 + i).uniform(0, 6.28),
           random.Random(95 + i).uniform(14, 30)) for i in range(18)]

def draw_ice(frame, t):
    if t >= BREAK + 0.9: return
    d = ImageDraw.Draw(frame, "RGBA")
    if t >= BREAK:                                          # shatter: shards fly and turn to sparkles
        k = seg(t, BREAK, BREAK + 0.9)
        for (sx, sy, a, r) in SHARDS:
            sx, sy, r = sx * U, sy * U, r * 1.2
            dx, dy = sx / 120, (sy + 150) / 150
            x = IX + sx + dx * 260 * ease_out(k); y = GROUND + sy + dy * 160 * ease_out(k) - 180 * math.sin(k * math.pi) * 0.5 + 300 * k * k
            rr = r * (1 - k * 0.7); al = int(230 * (1 - k))
            pts = [(x + math.cos(a + t * 6 + j * 2.1) * rr, y + math.sin(a + t * 6 + j * 2.1) * rr) for j in range(3)]
            d.polygon(pts, fill=(220, 240, 255, al), outline=(255, 255, 255, al))
            if k > 0.4: d.polygon(star_poly(x, y, 8 * (1 - k) + 2, t * 4 + a), fill=(255, 226, 150, al))
        return
    yo = -ice_hop(t)
    x0, x1, y0, y1 = IX - IW, IX + IW, GROUND - IH + yo, GROUND + yo
    warm = ease(seg(t, LIT0, LIT0 + 1.0)) if t >= SHARE else 0.0
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    body = mix((180, 214, 240), (255, 220, 170), warm)
    ld.rounded_rectangle((x0, y0, x1, y1), radius=26, fill=body + (105,), outline=(236, 248, 255, 235), width=6)
    ld.polygon([(x0 + 14, y0 + 10), (x1 - 14, y0 + 10), (x1 - 30, y0 + 38), (x0 + 30, y0 + 38)], fill=(240, 250, 255, 90))   # top face
    ld.rounded_rectangle((x0 + 18, y0 + 46, x0 + 34, y0 + 150), radius=8, fill=(255, 255, 255, 120))                       # shine
    ld.rounded_rectangle((x0 + 42, y0 + 50, x0 + 50, y0 + 96), radius=4, fill=(255, 255, 255, 90))
    frost = 1.0 + 0.4 * seg(t, GIGGLE[1], SHARE) - warm
    for i in range(16):
        r_ = random.Random(300 + i); fx = r_.uniform(x0 + 10, x1 - 10); fy = r_.uniform(y0 + 10, y1 - 10)
        if i % 2 == 0 or frost > 1.15:
            ld.ellipse((fx - 6, fy - 6, fx + 6, fy + 6), fill=(245, 252, 255, int(150 * clamp(frost))))
    if t >= CR0:                                            # cracks spread
        k = seg(t, CR0, BREAK)
        for cr in CRACKS:
            n = len(cr) - 1; upto = k * n
            for j in range(n):
                if j >= upto: break
                u = clamp(upto - j)
                (ax, ay), (bx, by) = (cr[j][0] * U, cr[j][1] * U), (cr[j + 1][0] * U, cr[j + 1][1] * U)
                ld.line((IX + ax, GROUND + ay + yo, IX + lerp(ax, bx, u), GROUND + lerp(ay, by, u) + yo), fill=(255, 255, 255, 240), width=5)
        add_glow(lay, IX, GROUND - 150, int(160 + 120 * k), (255, 210, 140), 0.5 * k)
    frame.alpha_composite(lay)
    d = ImageDraw.Draw(frame, "RGBA")
    d.ellipse((x0 - 10, GROUND - 6, x1 + 10, GROUND + 14), fill=(200, 230, 255, 60))

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < DODGE[0]:                                      # looks at the teddy knocking in the ice
        st.update(mouth="o" if t > 0.12 else "line"); look_at(st, IX, GROUND - 120); st["lean"] = 0.02
    elif t < DODGE[1]:                                    # CLONK - hop back
        k = seg(t, DODGE[0], DODGE[1])
        st.update(x=lerp(RX0, RXB, ease(k)), mouth="o", y=GROUND - math.sin(k * math.pi) * 95, flame=1.0 + 0.6 * math.sin(k * math.pi),
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), lookx=0.8, looky=0.2)
    elif t < WALK1[0]:
        st.update(x=RXB, mouth="o"); look_at(st, IX, GROUND - 120)
    elif t < WALK1[1]:
        walk_seg(st, t, WALK1[0], WALK1[1], RXB, RX1, rate=7, bob=8); st.update(mouth="line", lean=0.06 * st["walking"]); look_at(st, IX, GROUND - 120)
    elif t < TOUCH:                                       # stares ... leans closer ... closer
        k = ease(seg(t, LEAN0, TOUCH))
        st.update(x=lerp(RX1, RXS, k), mouth="line", lean=0.35 * k); look_at(st, IX, GROUND - 130)
    elif t < POP:                                         # JOKE: stuck! tug, tug, tug
        st.update(x=RXS, lean=0.35, mouth="o", lookx=0.3, looky=0.0)
        if t >= TOUCH + 0.15: st["blink"] = 0.0
        for i, (a, b) in enumerate(TUGS):
            if a <= t < b:
                k = math.sin(seg(t, a, b) * math.pi)
                pull = (0.5 + 0.25 * i) * k
                st.update(x=RXS - 24 * pull, lean=0.35 + 0.2 * pull, squash=1 + 0.10 * pull, mouth="line" if i < 2 else "o",
                          lookx=-0.4 * k, flame=1.0 + 0.15 * k * i)
    elif t < LANDB + 0.35:                                # POP - flies back, lands, wobble
        k = seg(t, POP, LANDB)
        st.update(x=lerp(RXT, RXB, ease_out(k)), y=GROUND - math.sin(k * math.pi) * 110, lean=lerp(0.35, -0.12, ease_out(k)) if k < 1 else 0.0,
                  mouth="o", flame=1.0 + 0.6 * math.sin(k * math.pi), lookx=0.6, looky=-0.1)
        if t >= LANDB:
            kk = seg(t, LANDB, LANDB + 0.35)
            st.update(squash=1 - 0.16 * math.sin(kk * math.pi), lean=0.08 * math.sin(kk * math.pi * 3) * (1 - kk), mouth="line")
    elif t < WALK1B[0]:
        st.update(x=RXB, mouth="line"); look_at(st, IX, GROUND - 120)
    elif t < WALK1B[1]:
        walk_seg(st, t, WALK1B[0], WALK1B[1], RXB, RX2 - 10, rate=8, bob=6); st["mouth"] = "line"; look_at(st, IX, GROUND - 120)
    elif t < SAD0:
        st.update(x=RX2 - 10, mouth="line"); look_at(st, IX, GROUND - 120)
    elif t < IDEA0:
        k = ease(seg(t, SAD0, SAD0 + 0.5))
        st.update(x=RX2 - 10, sad=k, mouth="sad", flame=1.0 - 0.15 * k, lean=0.04 * k); look_at(st, IX, GROUND - 100)
    elif t < IDEA0 + 0.45:
        k = seg(t, IDEA0, IDEA0 + 0.45)
        st.update(x=RX2 - 10, sad=0.8 * (1 - ease(seg(t, IDEA0, IDEA0 + 0.15))), mouth="o", y=GROUND - math.sin(k * math.pi) * 40,
                  flame=0.9 + 0.5 * math.sin(k * math.pi), lookx=0.0, looky=-0.7)
    else:
        st["x"] = RX2
        if t < SHARE - 0.3:
            walk_seg(st, t, IDEA0 + 0.45, SHARE - 0.3, RX2 - 10, RX2, rate=8, bob=4); st["mouth"] = "smile"
        elif t < RUN[1]:                                  # THE SHARE (careful: not touching the ice this time)
            fl = 1.0 - 0.68 * ease(seg(t, SHARE, SHARE + 0.3))
            st.update(lean=0.24 * ease(seg(t, SHARE - 0.3, SHARE)) * (1 - ease(seg(t, SHARE + 0.4, SHARE + 0.8))), lookx=0.9, looky=0.0,
                      mouth="smile", flame=max(0.32, fl), glassb=lerp(1.0, 0.72, ease(seg(t, SHARE, SHARE + 0.8))))
            if t >= LIT0: st.update(mouth="o" if t < BREAK + 0.3 else "grin")
            if BREAK <= t < BREAK + 0.4:
                k = seg(t, BREAK, BREAK + 0.4); st.update(y=GROUND - math.sin(k * math.pi) * 30, mouth="o")
        elif t < LET + 0.1:                               # SQUEAK hug
            k = seg(t, SQUEEZE[0], SQUEEZE[1]) if t >= SQUEEZE[0] else 0.0
            sqz = math.sin(k * math.pi)
            st.update(glassb=0.72, mouth="o", flame=0.32 + 0.3 * sqz, squash=1 - 0.13 * sqz, lookx=0.7, looky=0.1, blink=0.9 * sqz)
            if t < SQUEEZE[0]: st.update(mouth="o", lookx=0.9)
        elif t < DROP0:
            st.update(flame=0.32, glassb=0.72, mouth="grin" if t < RING0 else "o", lookx=0.5, looky=-0.2)
            if t >= RING0 + 0.4: st.update(lookx=0.0, looky=-0.9, mouth="o" if t < RING1 else "grin")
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
            if RUMBLE <= t < FLUMP: st.update(mouth="o", lookx=0.1, looky=-1.0, y=GROUND - abs(math.sin(t * 40)) * 3)
            if FLUMP <= t:                                # buried up to the chin
                kk = seg(t, FLUMP, FLUMP + 0.3)
                st.update(mouth="o" if t < 19.6 else "grin", squash=1 - 0.08 * math.sin(kk * math.pi), lookx=0.8 if t < 18.9 else 0.9, looky=0.1,
                          flame=1.35 + 0.25 * math.sin(kk * math.pi))
                if 18.9 <= t < 19.6: st["lookx"] = 1.0
                if t >= 19.6: st.update(lookx=0.0, looky=0.1)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
FLAKE0 = (1520, 380)
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    ex, ey = RX2, GROUND - (372 + 110 * 0.32) * 1.25 + 20
    return lerp(FLAKE0[0], ex, k) + math.sin(k * math.pi * 2) * 70, lerp(FLAKE0[1], ey, k)

SNOW = [(random.Random(800 + i).uniform(800, 2100), random.Random(900 + i).uniform(0, 1200), random.Random(1000 + i).uniform(0.7, 1.3)) for i in range(90)]
RC = (TXH - 60, GROUND - 120)                              # ring centre (the hug)

def snow_xy(i, t):
    x0, y0, sp = SNOW[i]
    y = (y0 + t * 70 * sp) % 1200 - 60
    x = x0 + math.sin(t * 0.9 * sp + i) * 18
    return x, y, sp

def ring_r(t):
    return 1500 * ease_out(seg(t, RING0, RING1))

def draw_snow(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    for i in range(len(SNOW)):
        x, y, sp = snow_xy(i, t)
        if y > GROUND: continue
        gold = 0.0
        if t >= RING0:
            dist = math.hypot(x - RC[0], y - RC[1])
            gold = clamp((ring_r(t) - dist) / 120)
        if gold < 0.05:
            r = 3 + 2 * sp
            d.ellipse((x - r, y - r, x + r, y + r), fill=(235, 242, 255, 190))
        else:
            tw = 0.6 + 0.4 * math.sin(t * 5 * sp + i)
            add_glow(frame, x, y, 34, (255, 200, 110), 0.30 * gold * tw)
            d = ImageDraw.Draw(frame, "RGBA")
            d.polygon(star_poly(x, y, (5 + 3 * sp) * (0.7 + 0.3 * tw), t * 1.5 + i), fill=(255, 222, 130, int(240 * gold)))

def draw_ring(frame, t):
    if not (RING0 <= t < RING1 + 0.3): return
    k = seg(t, RING0, RING1 + 0.3); r = ring_r(t)
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for w, a in ((40, 70), (16, 150)):
        ld.ellipse((RC[0] - r, RC[1] - r * 0.8, RC[0] + r, RC[1] + r * 0.8), outline=(255, 214, 140, int(a * (1 - k))), width=w)
    from PIL import ImageFilter
    frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8)))

def draw_scene(frame, t, rs):
    draw_snow(frame, t)
    draw_ring(frame, t)
    if t >= RING0 + 0.4:                                   # the whole city glows warm
        a = ease(seg(t, RING0 + 0.4, RING1 + 1.0)) * (1 - 0.3 * seg(t, RUMBLE, STORY))
        add_glow(frame, 1460, GROUND - 320, 1050, (255, 196, 130), 0.17 * a)
    if t < OUT[0]:                                         # teddy inside the ice (behind Ranta)
        x, yb, warm, f, p = teddy_state(t)
        draw_teddy(frame, t, x, yb - ice_hop(t), warm, f, p)
    draw_ice(frame, t)

MOUND = [(-260, 30), (-250, -60), (-200, -120), (-120, -150), (-40, -150), (40, -140), (110, -118), (170, -112), (230, -110),
         (280, -96), (330, -60), (360, 30)]

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame, "RGBA")
    if t >= OUT[0]:                                        # teddy in front (for the hug)
        x, yb, warm, f, p = teddy_state(t)
        draw_teddy(frame, t, x, yb, warm, f, p)
        d = ImageDraw.Draw(frame, "RGBA")
    for k0 in KNOCK:                                       # knock marks
        if k0 <= t < k0 + 0.25:
            k = seg(t, k0, k0 + 0.25)
            for j in range(3):
                a = math.pi + (j - 1) * 0.5
                x0, y0 = IX - IW - 4, GROUND - 120
                d.line((x0 + math.cos(a) * 14, y0 + math.sin(a) * 14, x0 + math.cos(a) * (14 + 26 * k), y0 + math.sin(a) * (14 + 26 * k)), fill=(240, 248, 255, int(230 * (1 - k))), width=4)
    if CLONK + 0.28 <= t < CLONK + 0.6:                    # clonk puffs
        k = seg(t, CLONK + 0.28, CLONK + 0.6)
        for j in range(6):
            a = -math.pi * (0.05 + 0.9 * j / 5); dist = 120 + 60 * ease_out(k)
            x = IX + math.cos(a) * dist; y = GROUND - 10 + math.sin(a) * 30 * ease_out(k); r = 8 * (1 - k)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 246, 255, int(220 * (1 - k))))
    if TOUCH <= t < POP:                                   # frosty contact patch
        cx, cy = IX - IW + 6, GROUND - 255
        k = ease(seg(t, TOUCH, TOUCH + 0.3))
        for j in range(8):
            a = j / 8 * 6.283
            d.line((cx + math.cos(a) * 6, cy + math.sin(a) * 8, cx + math.cos(a) * 20 * k, cy + math.sin(a) * 26 * k), fill=(240, 250, 255, 200), width=3)
        if t < TOUCH + 0.3:
            add_glow(frame, cx, cy, 60, (220, 240, 255), 0.6 * (1 - seg(t, TOUCH, TOUCH + 0.3)))
    if POP <= t < POP + 0.4:                               # POP burst
        k = seg(t, POP, POP + 0.4); cx, cy = IX - IW, GROUND - 255
        for j in range(8):
            a = j / 8 * 6.283; r0, r1 = 20 + 40 * k, 40 + 70 * k
            d.line((cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1), fill=(255, 250, 230, int(240 * (1 - k))), width=5)
    if LANDB - 0.03 <= t < LANDB + 0.4:                    # landing puff
        k = seg(t, LANDB - 0.03, LANDB + 0.4)
        for j in range(6):
            a = -math.pi * (0.05 + 0.9 * j / 5); dist = 130 + 60 * ease_out(k)
            x = RXB + math.cos(a) * dist; y = GROUND - 12 + math.sin(a) * 30 * ease_out(k); r = 8 * (1 - k)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 246, 255, int(220 * (1 - k))))
    if GIGGLE[0] <= t < GIGGLE[1]:                         # giggle notes from the ice
        for j in range(3):
            tt = t - GIGGLE[0] - j * 0.25
            if tt < 0: continue
            y = GROUND - 240 - tt * 120; x = IX + 30 + j * 22 + math.sin(tt * 9) * 8
            al = int(230 * clamp(1 - tt / 0.6))
            d.ellipse((x - 7, y - 5, x + 7, y + 5), fill=(255, 250, 240, al)); d.line((x + 6, y, x + 6, y - 22), fill=(255, 250, 240, al), width=3)
    if SHARE - 0.15 <= t < SHARE + 0.55:                   # THE SHARE: a spark jumps into the teddy's heart
        fx, fy = flame_tip(rs); ex, ey = IX, GROUND - 76
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.3, SHARE + 0.55)))
        k = ease(seg(t, SHARE, SHARE + 0.32))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey, k) - math.sin(k * math.pi) * 90
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d = ImageDraw.Draw(frame, "RGBA"); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if BREAK <= t < BREAK + 1.0:                           # warm burst as the ice breaks
        kk = seg(t, BREAK, BREAK + 1.0); cx, cy = IX, GROUND - 150
        add_glow(frame, cx, cy, 420 * ease_out(kk), (255, 205, 120), 0.55 * (1 - kk))
    if SQUEEZE[0] <= t < SQUEEZE[1] + 0.2:                 # squeak lines
        k = seg(t, SQUEEZE[0], SQUEEZE[1] + 0.2)
        for s in (-1, 1):
            for j in range(3):
                a = -math.pi / 2 + s * (0.5 + j * 0.35); cx, cy = RX2 + 60, GROUND - 330
                r0 = 150 + 20 * k
                d.line((cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * (r0 + 26), cy + math.sin(a) * (r0 + 26)), fill=(255, 245, 225, int(230 * (1 - k))), width=5)
    if DROP0 <= t < FWOOM + 0.02:                          # one gold snowflake floats down into his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 150, (255, 210, 140), 0.75 * gg + 0.15); d = ImageDraw.Draw(frame, "RGBA")
        d.polygon(star_poly(x, y, 15, t * 2), fill=(255, 230, 150, 255)); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 252, 235, 255))
    if FWOOM <= t < FWOOM + 1.6:                           # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk)); d = ImageDraw.Draw(frame, "RGBA")
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=(255, 220, 130, int(255 * (1 - kk))))
    # loop: a big snow clump falls and buries them
    if CLUMP0 <= t < FLUMP:
        k = seg(t, CLUMP0, FLUMP); cy = lerp(GROUND - 1100, GROUND - 120, k * k); cx = (RX2 + TX2) / 2 + 40
        for (ox, oy, r) in ((-90, 10, 90), (0, -20, 120), (100, 10, 95), (40, 50, 80), (-40, 50, 80)):
            d.ellipse((cx + ox - r - 5, cy + oy - r - 5, cx + ox + r + 5, cy + oy + r + 5), fill=(200, 210, 235, 255))
        for (ox, oy, r) in ((-90, 10, 90), (0, -20, 120), (100, 10, 95), (40, 50, 80), (-40, 50, 80)):
            d.ellipse((cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r), fill=(244, 248, 255, 255))
    if t >= FLUMP:
        k = ease_out(seg(t, FLUMP, FLUMP + 0.25))
        bx = RX2
        pts = [(bx + ox, GROUND + 20 + (oy - 20) * k + 8 * math.sin(ox * 0.05)) for ox, oy in MOUND]
        d.polygon(pts, fill=(200, 210, 235, 255))
        inner = [(x, y + 7) for x, y in pts]
        d.polygon(inner[1:-1] + [(pts[-1][0] - 8, GROUND + 20), (pts[0][0] + 8, GROUND + 20)], fill=(244, 248, 255, 255))
        for j in range(5):
            r_ = random.Random(40 + j); sx = bx + r_.uniform(-200, 300); sy = GROUND - r_.uniform(10, 80)
            d.ellipse((sx - 9, sy - 5, sx + 9, sy + 5), fill=(222, 230, 248, 255))
        if t < FLUMP + 0.5:                                 # snow puff
            kk = seg(t, FLUMP, FLUMP + 0.5)
            for j in range(10):
                a = -math.pi * (0.05 + 0.9 * j / 9); dist = 300 + 120 * ease_out(kk)
                x = bx + 50 + math.cos(a) * dist; y = GROUND - 120 + math.sin(a) * 120 * ease_out(kk); r = 14 * (1 - kk)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(245, 250, 255, int(230 * (1 - kk))))
        # the teddy's ears and eyes peek out of the snow
        x, yb, warm, f, p = teddy_state(t)
        hy = yb - 128 * U; hxx = x
        fur = mix(FUR_C, FUR_W, warm)
        for s in (-1, 1):
            ex0, ey0 = hxx + s * 34 * U, hy - 34 * U
            d.ellipse((ex0 - 22 * U, ey0 - 22 * U, ex0 + 22 * U, ey0 + 22 * U), fill=INK)
            d.ellipse((ex0 - 17 * U, ey0 - 17 * U, ex0 + 17 * U, ey0 + 17 * U), fill=fur + (255,))
            d.ellipse((ex0 - 9 * U, ey0 - 9 * U, ex0 + 9 * U, ey0 + 9 * U), fill=mix(EAR_C, EAR_W, warm) + (255,))
        lx = f["lx"] * 5 * U; bl = blink_at(t, [19.0])
        for s in (-1, 1):
            ex, ey = hxx + s * 17 * U + lx, hy - 8 * U
            if bl < 0.5:
                d.ellipse((ex - 6 * U, ey - 8 * U, ex + 6 * U, ey + 8 * U), fill=(40, 22, 30, 255)); d.ellipse((ex - 4 * U, ey - 6 * U, ex, ey - 2 * U), fill=(255, 255, 255, 255))
            else:
                d.arc((ex - 8 * U, ey - 8 * U, ex + 8 * U, ey + 3 * U), 20, 160, fill=INK, width=5)
        if TAP2[0] <= t < TAP2[1] + 0.2:                    # tok tok from inside the snow (like frame 0)
            k = seg(t, TAP2[0], TAP2[1] + 0.2)
            for j in range(3):
                a = -math.pi / 2 + (j - 1) * 0.5; x0, y0 = x + 60, GROUND - 120
                d.line((x0 + math.cos(a) * 14, y0 + math.sin(a) * 14, x0 + math.cos(a) * (14 + 26 * k), y0 + math.sin(a) * (14 + 26 * k)), fill=(255, 248, 230, int(230 * (1 - k))), width=4)

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1440, 900, 1.5), (2.0, 1420, 880, 1.55), (4.3, 1420, 880, 1.55), (7.0, 1430, 880, 1.5),
        (10.5, 1420, 880, 1.5), (11.6, 1450, 700, 1.05), (13.4, 1450, 720, 1.05), (15.2, 1420, 860, 1.4), (17.6, 1420, 860, 1.4),
        (20.5, 1420, 880, 1.45)])
    for t0 in (CLONK + 0.28, POP, LANDB, BREAK, FLUMP):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1440, 880, 1.32), (2.0, 1440, 860, 1.34), (4.3, 1440, 860, 1.34), (7.0, 1440, 860, 1.32),
                              (10.5, 1440, 860, 1.32), (11.6, 1450, 720, 1.0), (13.4, 1450, 740, 1.0), (15.2, 1440, 850, 1.28),
                              (17.6, 1440, 830, 1.28), (20.5, 1440, 860, 1.32)])
    for t0 in (CLONK + 0.28, POP, LANDB, BREAK, FLUMP):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.15, [57, 60, 64], 45), (1.15, 2.65, [53, 57, 60], 41), (2.65, 4.3, [55, 59, 62], 43),
        (4.3, 5.9, [57, 60, 64], 45), (5.9, 6.6, [50, 53, 57], 38), (6.6, 7.25, [53, 56, 60], 41),
        (7.25, 8.75, [55, 59, 62, 65], 43), (8.75, 10.9, [53, 57, 60, 64], 41), (10.9, 20.3, [60, 64, 67, 71], 48)])
    # hook: tok tok from inside the ice ... CLONK, Ranta hops
    for k0 in KNOCK: snd.add(snd.tok(1500, 0.04), k0 + 0.06, 0.12, 0.3); snd.add(snd.musicbox(96, 0.4, 6), k0 + 0.06, 0.03, 0.3)
    snd.add(snd.thump(), CLONK + 0.28, 0.05, 0.3); snd.add(snd.tok(700, 0.06), CLONK + 0.28, 0.10, 0.3)
    snd.add(snd.musicbox(91, 0.5, 5), CLONK + 0.3, 0.05, 0.3)
    snd.add(snd.boing(500, 1100, 0.3), DODGE[0] + 0.03, 0.07, -0.2)
    snd.play(THEME, 1.1, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    # joke: tink ... stuck! squeak, squeak, squeak ... POP
    snd.add(snd.musicbox(100, 0.5, 6), TOUCH, 0.09, 0.1); snd.add(snd.tok(1800, 0.03), TOUCH, 0.06, 0.1)
    for i, (a, b) in enumerate(TUGS):
        snd.add(snd.boing(700 + 150 * i, 1000 + 250 * i, 0.3), a + 0.05, 0.06, 0.0)
        snd.add(snd.noise(0.3, 2000, 4000, lambda x: np.sin(x / 0.3 * math.pi) * 0.5), a + 0.05, 0.02, 0.1)
    snd.add(snd.tok(1600, 0.05), POP, 0.14, 0.1); snd.add(snd.boing(1400, 400, 0.45), POP + 0.02, 0.08, -0.1)
    snd.add(snd.thump(), LANDB, 0.05, -0.2); snd.add(snd.boing(300, 600, 0.3), LANDB + 0.02, 0.06, -0.2)
    for i, m in enumerate([84, 88, 86, 91, 88]): snd.add(snd.musicbox(m, 0.5, 6), GIGGLE[0] + 0.05 + i * 0.16, 0.06, 0.3)   # giggle
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.05, 0.30, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... cracks ... CRACK, sparkles
    snd.share_ting(SHARE)
    for i in range(5): snd.add(snd.tok(2200 - 150 * i, 0.03), CR0 + i * 0.17, 0.06, 0.2)
    snd.add(snd.noise(0.6, 1500, 7000, lambda x: np.exp(-x * 6)), BREAK, 0.12, 0.2)
    for i, m in enumerate([84, 88, 91, 96, 100, 103]): snd.add(snd.musicbox(m, 1.5, 2.5), BREAK + 0.05 + i * 0.07, 0.06, -0.3 + i * 0.12)
    snd.add(snd.boing(500, 1200, 0.3), OUT[0] + 0.02, 0.06, 0.2)
    snd.steps(RUN[0], RUN[1], math.pi / 11, 0.05, (900, 1050), 0.2)
    snd.add(snd.boing(1100, 1900, 0.16), SQUEEZE[0] + 0.12, 0.10, 0.0); snd.add(snd.boing(1200, 2000, 0.12), SQUEEZE[0] + 0.3, 0.06, 0.0)   # SQUEAK
    # PEAK: the warm ring turns every snowflake gold
    snd.add(snd.noise(1.6, 400, 2500, lambda x: np.sin(np.clip(x / 1.6, 0, 1) * math.pi) * 0.6), RING0, 0.05, 0.0)
    snd.play(THEME_B, RING0, 0.25, 0.08, pan=0.2)
    for i in range(16): snd.add(snd.musicbox(PENTA[i % len(PENTA)] + 12, 1.2, 3.5), RING0 + 0.2 + i * 0.17, 0.03, -0.6 + (i % 7) * 0.2)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), RING1 + i * 0.07, 0.07, -0.4 + i * 0.16)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # loop: rumble ... FLUMP ... tok tok
    snd.add(snd.noise(0.5, 80, 300, lambda x: np.sin(np.clip(x / 0.5, 0, 1) * math.pi)), RUMBLE, 0.10, 0.0)
    snd.add(snd.noise(0.4, 1200, 3500, lambda x: np.clip(x / 0.4, 0, 1) * 0.6), CLUMP0, 0.04, 0.0)
    snd.add(snd.noise(0.35, 200, 900, lambda x: np.exp(-x * 10)), FLUMP, 0.16, 0.0); snd.add(snd.thump(), FLUMP, 0.07, 0.0)
    snd.add(snd.tok(1500, 0.04), TAP2[0] + 0.02, 0.10, 0.3); snd.add(snd.tok(1500, 0.04), TAP2[0] + 0.2, 0.10, 0.3)
    snd.add(snd.musicbox(88, 1.4, 2.5), 19.75, 0.07, 0.3); snd.add(snd.musicbox(91, 1.4, 2.5), 19.9, 0.06, -0.3)
    snd.ambience()
    snd.title_music()
