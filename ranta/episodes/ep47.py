"""Episode 47 "The Snow That Would Not Dance"
Beat: frame 0 -> a dark little snow globe (face on its wooden base) is already SLIDING across the icy roof toward Ranta;
      it clinks into his feet at 0.5 s and he surprise-hops back. Inside, the snow lies flat and the tiny house is dark.
      -> Ranta stares -> the globe rocks itself to make its snow dance: a few gray flakes lift ... and flop down. sad.
      -> JOKE: Ranta shows it how: a big full-body jiggle (flame flopping); the globe copies, rocks too hard and tips
         over onto its side (clunk), little wobble; Ranta winces, then leans in and pushes it back up (boing).
      -> still dark -> sad (blue flame) -> idea
      -> THE SHARE: flame to the top of the glass, a spark jumps (ting-ting) -> the tiny window lights, the snow inside
         glows gold and starts to dance
      -> PEAK (new): a fountain of glowing snow pours up out of the globe, bursts high in the sky, and glowing snow falls
         over the whole city; little lights stay on the roof
      -> one big flake floats down into Ranta's flame -> 1.35 -> face front, grin, hops (the globe hops too)
      -> loop: the globe's happy hop lands on the ice, it slides away ... and slides right back into his feet (clink),
         like frame 0; Ranta hops in surprise again, then grins
Changes vs ep44-46: first image (a partner sliding in on ice; not running/tripping, eyes in the dark, wrapped up),
partner type (toy: a snow globe), title form ("The X That Would Not Y"), peak (fountain of light that snows on the city).
Refs: USE NEXT 1 (one tiny joke: the copy-jiggle tips it over), 2 (loop: slides into his feet again like frame 0).
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 47
EP_TITLE = "The Snow That Would Not Dance"
SYNOPSIS = "A little snow globe slides up to Ranta on the ice. Its snow will not dance, and when it tries to shake, it falls over! Ranta shares a spark, and the snow inside lights up and snows light on the whole city."
STORY = 21.8
DUR = STORY + TITLE_LEN
CAPTION = None
MOMENT = (3.7, 7.2, "Shake, shake!")
BLINKS = [round(b * 12) / 12 - 0.08 for b in auto_blinks(DUR - 3.5, seed=EP_NO)]
INK = (58, 36, 40, 255)
POSTER_T = 14.2
EGG_POS = (1110, GROUND - 2)

def stars(): return base_stars(seed=474)

RX0, RXB, RX1, RX2 = 1280, 1230, 1290, 1320
HX0, HXS = 1640, 1790
GS = 1.25                          # globe scale             # globe rest x, globe x at frame 0
CLINK = 0.5
HOP1 = (0.5, 1.15)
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
SLIDE_OUT = (19.0, 19.6)
SLIDE_BACK = (19.9, 20.4)
HOP3 = (20.4, 21.0)

GOLD = (255, 214, 120)
COLS = [(255, 236, 170), (255, 200, 120), (190, 220, 255), (255, 170, 200), (255, 250, 230)]
GLASS_DARK = (70, 80, 112)
BASE = (176, 58, 62); BASE_D = (120, 40, 50); BAND = (232, 186, 92)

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

# ---------------------------------------------------------------- the snow globe
def globe_state(t):
    g = dict(x=HX0, y=GROUND, tilt=0.0, sq=1.0, lit=0.0, swirl=0.0, puff=0.0,
             eyes="open", mouth="sad", lx=-0.8, ly=-0.4)
    # position (slides)
    if t < CLINK: g["x"] = lerp(HXS, HX0, ease_out(seg(t, 0, CLINK)) * 0.5 + seg(t, 0, CLINK) * 0.5)
    if SLIDE_OUT[0] <= t < SLIDE_BACK[0]: g["x"] = lerp(HX0, HX0 + 380, ease_out(seg(t, SLIDE_OUT[0], SLIDE_OUT[1])))
    if SLIDE_BACK[0] <= t < SLIDE_BACK[1]: g["x"] = lerp(HX0 + 380, HX0, ease_in(seg(t, SLIDE_BACK[0], SLIDE_BACK[1])) * 0.5 + seg(t, SLIDE_BACK[0], SLIDE_BACK[1]) * 0.5)
    if t < CLINK: g["tilt"] = 6 * math.sin(t * 22); g.update(mouth="o", lx=-1.0, ly=-0.2)
    elif t < 0.9:
        k = seg(t, CLINK, 0.9); g["sq"] = 1 - 0.12 * math.sin(k * math.pi); g.update(eyes="closed", mouth="o")
    elif t < ROCK[0]: g.update(lx=-1.0, ly=-0.6)
    elif t < ROCK[1]:                                   # tries to make its snow dance
        k = seg(t, ROCK[0], ROCK[1])
        g.update(tilt=11 * math.sin(k * 6 * math.pi) * math.sin(k * math.pi), swirl=0.35 * math.sin(k * math.pi), eyes="closed", mouth="line")
    elif t < SHAKE[0]: g.update(mouth="sad", lx=0.0, ly=1.0, sq=1 - 0.05 * ease(seg(t, ROCK[1], ROCK[1] + 0.3)))
    elif t < COPY0: g.update(mouth="o", lx=-1.0, ly=-0.6)
    elif t < TIP0:                                      # copies the jiggle ... too hard
        k = seg(t, COPY0, TIP0)
        g.update(tilt=(6 + 18 * k) * math.sin(k * 5 * math.pi), mouth="smile", eyes="closed", swirl=0.2)
    elif t < PUSH0:                                     # tipped over onto its side
        k = ease_in(seg(t, TIP0, TIP1))
        g.update(tilt=33 * k + (2.5 * math.sin(t * 16) * (1 - seg(t, TIP1, TIP1 + 0.6)) if t > TIP1 else 0), mouth="o",
                 eyes="open" if t > TIP1 + 0.3 else "closed", lx=-1.0, ly=0.0)
    elif t < PUSH1 + 0.3:                               # Ranta pushes it back up (boing)
        k = seg(t, PUSH0 + 0.15, PUSH1)
        g.update(tilt=33 * (1 - ease(k)) + 7 * math.sin(seg(t, PUSH1, PUSH1 + 0.3) * math.pi * 2) * (t > PUSH1), mouth="o", lx=-1.0, ly=-0.4)
        if t > PUSH1: g["sq"] = 1 - 0.1 * math.sin(seg(t, PUSH1, PUSH1 + 0.3) * math.pi)
    elif t < SHARE: g.update(mouth="sad", lx=0.0, ly=1.0, tilt=-6 * ease(seg(t, SAD0, SAD0 + 0.5)))
    else:
        g.update(tilt=-6 * (1 - ease(seg(t, SHARE, SHARE + 0.3))), mouth="o", lx=-1.0, ly=-0.8)
        g["lit"] = ease(seg(t, LIT0, LIT0 + 0.5))
        if t >= LIT0: g.update(eyes="happy", mouth="smile", swirl=ease(seg(t, LIT0, LIT0 + 0.8)))
        if t >= LIT0 + 0.8: g.update(eyes="open", lx=0.0, ly=-1.0, mouth="grin" if False else "smile")
        if GHOP[0] <= t < GHOP[1]:
            k = seg(t, GHOP[0], GHOP[1]); g.update(y=GROUND - math.sin(k * math.pi) * 50, eyes="happy")
        if FOUNT0 <= t < BURST + 0.6: g.update(swirl=1.6, mouth="o", lx=0.0, ly=-1.0, sq=1.0 + 0.04 * math.sin(t * 30))
        if t >= BURST + 0.6: g.update(eyes="happy", mouth="smile", swirl=1.0)
        if DROP0 <= t < FWOOM: g.update(eyes="open", lx=-1.0, ly=-0.6)
        if t >= FRONT: g.update(eyes="happy", mouth="smile")
        for h0 in JOY + (SLIDE_OUT[0] - 0.55,):
            if h0 <= t < h0 + 0.55:
                k = seg(t, h0, h0 + 0.55); g["y"] = GROUND - math.sin(k * math.pi) * 60
        if SLIDE_OUT[0] <= t < SLIDE_BACK[1]:
            g.update(eyes="open", mouth="o", tilt=5 * math.sin(t * 22), lx=-1.0 if t >= SLIDE_BACK[0] else 1.0, ly=-0.2)
        if t >= SLIDE_BACK[1]:
            k = seg(t, SLIDE_BACK[1], SLIDE_BACK[1] + 0.35)
            g.update(sq=1 - 0.1 * math.sin(k * math.pi), eyes="happy" if t > 20.9 else "closed", mouth="smile")
    return g

FLAKES = [(random.Random(i).uniform(-70, 70), random.Random(i + 50).uniform(0, 1), random.Random(i + 99).uniform(0.6, 1.6),
           random.Random(i + 7).uniform(25, 92), random.Random(i + 3).uniform(0, 6.28)) for i in range(26)]

def draw_globe(frame, t, g):
    S = 1100; lay = Image.new("RGBA", (S, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 550, 540
    sq = g["sq"]; sx, sy = GS / sq ** 0.5, GS * sq
    X = lambda v: ox + v * sx
    Y = lambda v: oy + v * sy
    lit = g["lit"]
    cy0, R = -178, 112
    # glass (back)
    gl = mix(GLASS_DARK, (255, 226, 170), lit)
    d.ellipse((X(-R - 6), Y(cy0 - R - 6), X(R + 6), Y(cy0 + R + 6)), fill=INK)
    d.ellipse((X(-R), Y(cy0 - R), X(R), Y(cy0 + R)), fill=mix((40, 46, 74), (120, 96, 120), lit) + (255,))
    d.ellipse((X(-R + 8), Y(cy0 - R + 8), X(R - 8), Y(cy0 + R - 8)), fill=gl + (int(70 + 60 * lit),))
    # snow mound + tiny pine + tiny house
    snow = mix((150, 156, 180), (255, 248, 232), lit)
    d.chord((X(-R + 4), Y(cy0 - 10), X(R - 4), Y(cy0 + R - 4)), 0, 180, fill=snow + (255,))
    d.polygon([(X(46), Y(-150)), (X(66), Y(-104)), (X(26), Y(-104))], fill=mix((40, 70, 64), (60, 130, 90), lit) + (255,))
    d.polygon([(X(46), Y(-170)), (X(60), Y(-136)), (X(32), Y(-136))], fill=mix((40, 70, 64), (60, 130, 90), lit) + (255,))
    hx0, hy0 = -54, -100
    d.rectangle((X(hx0), Y(hy0 - 40), X(hx0 + 50), Y(hy0)), fill=mix((96, 80, 96), (214, 120, 96), lit) + (255,), outline=INK, width=3)
    d.polygon([(X(hx0 - 8), Y(hy0 - 38)), (X(hx0 + 25), Y(hy0 - 66)), (X(hx0 + 58), Y(hy0 - 38))], fill=mix((120, 126, 150), (250, 246, 236), lit) + (255,), outline=INK)
    win = mix((40, 40, 64), (255, 214, 110), lit)
    d.rectangle((X(hx0 + 16), Y(hy0 - 30), X(hx0 + 34), Y(hy0 - 12)), fill=win + (255,), outline=INK, width=2)
    if lit > 0.05: d.ellipse((X(hx0 + 4), Y(hy0 - 44), X(hx0 + 46), Y(hy0 + 2)), fill=(255, 210, 120, int(60 * lit)))
    # flakes: settled on the mound, or dancing
    sw = g["swirl"]
    for i, (fx, fy, w, r, a) in enumerate(FLAKES):
        hx, hy = fx, cy0 + 24 + 10 * fy
        ang = a + t * w * (1.4 + sw)
        rr = min(r * (0.6 + 0.4 * min(sw, 1.0)), R - 16)
        ox2, oy2 = rr * math.cos(ang), cy0 + rr * math.sin(ang) * 0.9
        k = min(sw, 1.0)
        px, py = lerp(hx, ox2, k), lerp(hy, oy2, k)
        c = mix((200, 206, 224), COLS[i % 5], lit)
        rf = 4.5 + 1.5 * (i % 3)
        d.ellipse((X(px) - rf, Y(py) - rf, X(px) + rf, Y(py) + rf), fill=c + (255,))
    # glass highlight
    d.arc((X(-R + 18), Y(cy0 - R + 18), X(R - 18), Y(cy0 + R - 18)), 200, 250, fill=(255, 255, 255, 170), width=7)
    d.ellipse((X(-62), Y(cy0 - 82), X(-44), Y(cy0 - 64)), fill=(255, 255, 255, 190))
    # wooden base (has the face)
    d.polygon([(X(-112), Y(0)), (X(112), Y(0)), (X(96), Y(-70)), (X(-96), Y(-70))], fill=INK)
    d.polygon([(X(-104), Y(-5)), (X(104), Y(-5)), (X(90), Y(-65)), (X(-90), Y(-65))], fill=mix(BASE_D, BASE, 0.4 + 0.6 * lit) + (255,))
    d.rectangle((X(-96), Y(-72), X(96), Y(-60)), fill=mix((150, 130, 90), BAND, lit) + (255,), outline=INK, width=3)
    ey = -36; lx, ly = g["lx"] * 5, g["ly"] * 4
    bl = blink_at(t, [3.0, 7.6, 12.0, 18.6])
    for side in (-1, 1):
        ex = side * 30 + lx
        if g["eyes"] == "open" and bl < 0.5:
            d.ellipse((X(ex - 7), Y(ey + ly - 10), X(ex + 7), Y(ey + ly + 10)), fill=(40, 22, 30, 255))
            d.ellipse((X(ex - 5), Y(ey + ly - 7), X(ex), Y(ey + ly - 2)), fill=(255, 255, 255, 255))
        elif g["eyes"] == "happy":
            d.arc((X(ex - 10), Y(ey - 6), X(ex + 10), Y(ey + 10)), 200, 340, fill=INK, width=5)
        else:
            d.arc((X(ex - 10), Y(ey - 10), X(ex + 10), Y(ey + 4)), 20, 160, fill=INK, width=5)
        d.ellipse((X(side * 52 + lx * 0.5) - 10, Y(-22) - 6, X(side * 52 + lx * 0.5) + 10, Y(-22) + 6), fill=mix((200, 120, 130), (255, 160, 160), lit) + (200,))
    mx, my = lx * 0.8, -22 + ly
    if g["mouth"] == "smile": d.arc((X(mx - 11), Y(my - 10), X(mx + 11), Y(my + 8)), 20, 160, fill=INK, width=4)
    elif g["mouth"] == "o": d.ellipse((X(mx - 6), Y(my - 5), X(mx + 6), Y(my + 8)), fill=(120, 40, 50, 255), outline=INK, width=3)
    elif g["mouth"] == "line": d.line((X(mx - 9), Y(my + 2), X(mx + 9), Y(my + 2)), fill=INK, width=4)
    else: d.arc((X(mx - 10), Y(my), X(mx + 10), Y(my + 14)), 205, 335, fill=INK, width=4)
    if lit < 0.6:                                       # frost on the cold glass
        fa = int(200 * (1 - lit / 0.6))
        for (fx, fy) in ((-80, -230), (78, -220), (-96, -150), (94, -140), (10, -284), (-40, -270)):
            d.ellipse((X(fx) - 6, Y(fy) - 6, X(fx) + 6, Y(fy) + 6), fill=(230, 242, 255, fa))
    tl = g["tilt"]
    if tl:
        piv = (ox + (110 if tl < 0 else -110) * GS, oy)
        lay = lay.rotate(tl, resample=Image.BICUBIC, center=piv)
    if lit > 0.02: add_glow(frame, g["x"], g["y"] - 180 * GS, int(360 + 60 * min(g["swirl"], 1.6)), (255, 210, 130), 0.5 * lit)
    paste(frame, lay, g["x"] - ox, g["y"] - oy)

def globe_top(g): return g["x"], g["y"] - 290 * GS

# ---------------------------------------------------------------- ranta
def ranta_state(t):
    st = ranta(x=RX0)
    if t < HOP1[0]:                                     # the globe slides right at him
        st.update(mouth="o", lookx=1.0, looky=0.5)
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
    elif t < SHAKE[1]:                                  # JOKE part 1: "like this!" - a big jiggle
        k = seg(t, SHAKE[0], SHAKE[1])
        st.update(x=RX1, mouth="grin", lean=0.13 * math.sin(t * 38) * math.sin(k * math.pi), squash=1 + 0.08 * math.sin(t * 46),
                  flame=1.0 + 0.3 * abs(math.sin(t * 19)), lookx=0.0, looky=0.0)
    elif t < TIP1:
        st.update(x=RX1, mouth="smile"); look_at(st, HX0, GROUND - 150)
        if t >= TIP0: st["mouth"] = "o"
    elif t < PUSH0:                                     # it tips over ONTO him - bonk, pushed back, wobble
        k = seg(t, TIP1, TIP1 + 0.5)
        st.update(x=RX1, mouth="o", flame=1.0 + 0.5 * math.sin(k * math.pi), lean=-0.10 * ease(seg(t, TIP1 - 0.1, TIP1 + 0.15)) + 0.03 * math.sin(t * 20) * (1 - k),
                  squash=1 - 0.08 * math.sin(k * math.pi), lookx=0.8, looky=-0.3)
        if t > TIP1 + 0.6: st["mouth"] = "line"
    elif t < PUSH1 + 0.2:                               # leans forward and pushes it back up
        k = seg(t, PUSH0, PUSH1 + 0.2)
        st.update(x=RX1, mouth="line", lean=lerp(-0.10, 0.0, ease(seg(t, PUSH0, PUSH0 + 0.2))) + 0.22 * math.sin(clamp((t - PUSH0 - 0.1) / 0.7) * math.pi)); look_at(st, HX0, GROUND - 150)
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
        elif t < FOUNT0:                                  # THE SHARE, then the snow inside dances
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
            if SLIDE_OUT[0] <= t < HOP3[0]:
                g = globe_state(t); look_at(st, g["x"], GROUND - 150); st["mouth"] = "o" if t >= SLIDE_BACK[0] else "smile"
            if HOP3[0] <= t < HOP3[1]:
                k = seg(t, HOP3[0], HOP3[1])
                st.update(mouth="o", y=GROUND - math.sin(k * math.pi) * 80, flame=1.35 + 0.4 * math.sin(k * math.pi), lookx=1.0, looky=0.4)
            if t >= HOP3[1]: st.update(mouth="grin", lookx=0.5, looky=0.2)
    if st.get("blink", 0) < 1.0:
        st["blink"] = max(st.get("blink", 0), blink_at(t, BLINKS))
    return st

# ---------------------------------------------------------------- effects
def drop_xy(t):
    k = ease(seg(t, DROP0, FWOOM))
    x = lerp(HX0 + 60, RX2, k) + math.sin(k * math.pi * 2) * 60
    return x, lerp(260, GROUND - (372 + 110 * 0.32) * 1.25 + 20, k)

FOUNT = [(random.Random(300 + i).uniform(FOUNT0, FOUNT1 - 0.5), random.Random(400 + i).uniform(-1, 1)) for i in range(70)]
SNOW = [(random.Random(500 + i).uniform(900, 2200), random.Random(600 + i).uniform(-300, 900),
         random.Random(700 + i).uniform(90, 170), random.Random(800 + i).uniform(0, 6.28)) for i in range(110)]
BURST_XY = (HX0, 240)

def draw_scene(frame, t, rs):
    g = globe_state(t)
    if t >= FALL0:                                      # warm light on the roofs as the light snow lands
        a = ease(seg(t, FALL0, FALL0 + 2.5))
        add_glow(frame, 1600, GROUND - 60, 900, (255, 200, 140), 0.22 * a)
    if t < CLINK + 0.1 or SLIDE_OUT[0] <= t < SLIDE_BACK[1] + 0.1:   # ice streak behind the sliding globe
        d = ImageDraw.Draw(frame, "RGBA")
        x = g["x"] + 60
        for j in range(3):
            d.line((x + 90 + j * 40, GROUND - 6 - j * 6, x + 220 + j * 70, GROUND - 6 - j * 6), fill=(210, 228, 255, 110 - j * 30), width=4)
    d = ImageDraw.Draw(frame, "RGBA")
    d.ellipse((g["x"] - 150, GROUND - 10, g["x"] + 150, GROUND + 14), fill=(10, 8, 20, 90))
    if not (TIP0 <= t < PUSH1 + 0.3): draw_globe(frame, t, g)

def draw_front(frame, t, rs):
    g = globe_state(t)
    if TIP0 <= t < PUSH1 + 0.3: draw_globe(frame, t, g)   # it leans on him (in front)
    d = ImageDraw.Draw(frame, "RGBA")
    for t0, x0 in ((CLINK, HX0 - 140), (TIP1, RX1 + 120), (SLIDE_BACK[1], HX0 - 140)):   # clink / clunk sparkle
        if t0 - 0.05 <= t < t0 + 0.4:
            k = seg(t, t0 - 0.05, t0 + 0.4)
            for j in range(6):
                a = -math.pi * (0.15 + 0.7 * j / 5); dist = 70 * ease_out(k)
                x = x0 + math.cos(a) * dist; y = GROUND - 30 + math.sin(a) * dist; r = 8 * (1 - k)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 236, 255, int(220 * (1 - k))))
    if ROCK[1] - 0.1 <= t < ROCK[1] + 0.6:             # fizz: a tiny gray puff
        k = seg(t, ROCK[1] - 0.1, ROCK[1] + 0.6)
        for j in range(3):
            x = HX0 + (j - 1) * 24; y = GROUND - 380 - 60 * ease_out(k) - j * 10; r = 10 + 10 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(170, 170, 190, int(140 * (1 - k))))
    if SHAKE[0] <= t < SHAKE[1]:                        # wiggle lines around Ranta
        for s in (-1, 1):
            for j in range(2):
                x = rs["x"] + s * (190 + j * 26); y0 = GROUND - 330 + j * 40
                d.arc((x - 18, y0 - 30, x + 18, y0 + 30), 270 - 60 if s > 0 else 90 - 60, 270 + 60 if s > 0 else 90 + 60,
                      fill=(255, 236, 190, 200), width=5)
    if SHARE - 0.15 <= t < SHARE + 0.45:               # THE SHARE: a spark jumps to the globe
        fx, fy = flame_tip(rs); ex, ey = globe_top(g)
        add_glow(frame, fx, fy, 120, (255, 200, 120), 0.8 * (1 - seg(t, SHARE + 0.2, SHARE + 0.45)))
        k = ease(seg(t, SHARE, SHARE + 0.3))
        if 0 < k < 1:
            x = lerp(fx, ex, k); y = lerp(fy, ey + 20, k) - math.sin(k * math.pi) * 50
            add_glow(frame, x, y, 90, (255, 190, 110), 0.9); d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 245, 210, 255))
    if LIT0 <= t < LIT0 + 1.2:                          # warm burst
        kk = seg(t, LIT0, LIT0 + 1.2); cx, cy = HX0, GROUND - 225
        add_glow(frame, cx, cy, 380 * ease_out(kk), (255, 200, 110), 0.5 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = cx + math.cos(a) * dist; y = cy + math.sin(a) * dist * 0.7; rr = 7 * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 230, 170, int(255 * (1 - kk))))
    if FOUNT0 <= t < BURST + 0.3:                       # PEAK: a fountain of light snow pours up
        tx, ty = globe_top(g)
        add_glow(frame, tx, ty, 160, (255, 220, 150), 0.6 * ease(seg(t, FOUNT0, FOUNT0 + 0.3)))
        for i, (t0, sp) in enumerate(FOUNT):
            if t0 <= t < t0 + 0.9:
                k = seg(t, t0, t0 + 0.9)
                x = lerp(tx, BURST_XY[0], k) + sp * 70 * math.sin(k * math.pi) + 18 * math.sin(t * 8 + i)
                y = lerp(ty, BURST_XY[1], ease_out(k))
                r = 6 + (i % 3) * 2
                add_glow(frame, x, y, 40, COLS[i % 5], 0.5)
                d.ellipse((x - r, y - r, x + r, y + r), fill=COLS[i % 5] + (255,))
        if t >= FOUNT0 + 0.8:                           # gathering ball at the top
            k = seg(t, FOUNT0 + 0.8, BURST)
            add_glow(frame, BURST_XY[0], BURST_XY[1], int(80 + 120 * k), (255, 236, 180), 0.7)
            d.ellipse((BURST_XY[0] - 16 - 20 * k, BURST_XY[1] - 16 - 20 * k, BURST_XY[0] + 16 + 20 * k, BURST_XY[1] + 16 + 20 * k), fill=(255, 250, 225, 255))
    if BURST <= t < BURST + 1.4:                        # POP - it bursts high in the sky
        kk = seg(t, BURST, BURST + 1.4)
        add_glow(frame, BURST_XY[0], BURST_XY[1], int(300 + 700 * ease_out(kk)), (255, 236, 180), 0.75 * (1 - kk))
        for j in range(16):
            a = j / 16 * 6.283 + 0.2; dist = 60 + 380 * ease_out(kk)
            x = BURST_XY[0] + math.cos(a) * dist; y = BURST_XY[1] + math.sin(a) * dist * 0.8
            d.polygon(star_poly(x, y, 13 * (1 - kk) + 2, t * 3 + j), fill=COLS[j % 5] + (int(255 * (1 - kk)),))
    if t >= FALL0:                                      # glowing snow falls on the whole city
        a = ease(seg(t, FALL0, FALL0 + 0.6))
        for i, (x0, y0, v, ph) in enumerate(SNOW):
            y = y0 + (t - FALL0) * v
            if y > GROUND - 4:                          # it stays on the roof as little lights
                y = GROUND - 4 - (i % 4) * 2; x = x0 + 26 * math.sin(ph + (GROUND - y0) / v * 1.3)
                if x0 < 1180 and abs(x - rs["x"]) < 140: continue
                add_glow(frame, x, y, 22, COLS[i % 5], 0.35 * a)
                d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=COLS[i % 5] + (int(230 * a),))
                continue
            if y < 0: continue
            x = x0 + 26 * math.sin(ph + t * 1.3)
            r = 4 + (i % 3) * 2
            add_glow(frame, x, y, 30, COLS[i % 5], 0.4 * a)
            d.ellipse((x - r, y - r, x + r, y + r), fill=COLS[i % 5] + (int(255 * a),))
    if DROP0 <= t < FWOOM + 0.02:                       # one big flake floats down to his flame
        x, y = drop_xy(t); gg = seg(t, DROP0, DROP0 + 0.4)
        add_glow(frame, x, y, 160, (255, 230, 170), 0.75 * gg + 0.15)
        d.polygon(star_poly(x, y, 22, t * 1.5), fill=(255, 250, 225, int(255 * max(0.3, gg))))
    if FWOOM <= t < FWOOM + 1.6:                        # FWOOM
        kk = seg(t, FWOOM, FWOOM + 1.6); fx, fy = flame_tip(rs)
        add_glow(frame, fx, fy + 60, 460 * ease_out(kk), (255, 210, 150), 0.65 * (1 - kk))
        for j in range(14):
            a = j / 14 * 6.283; dist = 200 * ease_out(kk)
            x = fx + math.cos(a) * dist; y = fy + 60 + math.sin(a) * dist * 0.7
            d.polygon(star_poly(x, y, 10 * (1 - kk) + 2, t * 3 + j), fill=COLS[j % 5] + (int(255 * (1 - kk)),))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1460, 860, 1.5), (1.4, 1420, 860, 1.5), (7.0, 1420, 840, 1.45), (9.0, 1440, 860, 1.5),
        (10.8, 1440, 820, 1.35), (12.0, 1460, 660, 1.0), (15.4, 1460, 680, 1.0), (16.6, 1420, 800, 1.35), (19.0, 1440, 820, 1.4),
        (21.8, 1420, 840, 1.5)])
    for t0 in (CLINK, TIP1, SLIDE_BACK[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

def camera_v(t):
    cx, cy, z = keyframes(t, [(0.0, 1440, 840, 1.32), (1.4, 1420, 840, 1.3), (7.0, 1430, 820, 1.3), (9.0, 1450, 820, 1.3),
                              (10.8, 1450, 790, 1.24), (12.0, 1460, 700, 1.0), (15.2, 1460, 720, 1.0), (16.6, 1440, 790, 1.28),
                              (21.8, 1430, 820, 1.32)])
    for t0 in (CLINK, TIP1, SLIDE_BACK[1]):
        if t0 <= t < t0 + 0.3: cy += math.sin(t * 90) * (1 - seg(t, t0, t0 + 0.3)) * 5
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.5, [57, 60, 64], 45), (1.5, 2.4, [53, 57, 60], 41), (2.4, 3.8, [55, 59, 62], 43),
        (3.8, 7.2, [57, 60, 64], 45), (7.2, 8.0, [50, 53, 57], 38), (8.0, 8.95, [53, 56, 60], 41),
        (8.95, 11.0, [55, 59, 62, 65], 43), (11.0, 12.9, [53, 57, 60, 64], 41), (12.9, 21.6, [60, 64, 67, 71], 48)])
    # hook: sliiide on the ice ... CLINK into his feet, he hops
    snd.add(snd.musicbox(64, 2.0, 2.0), 0.0, 0.05, -0.3)
    snd.add(snd.noise(0.5, 3000, 6000, lambda x: np.sin(x * math.pi) * 0.8), 0.0, 0.07, 0.3)
    snd.add(snd.musicbox(96, 0.6, 6.0), CLINK, 0.12, 0.2); snd.add(snd.tok(2600, 0.03), CLINK, 0.12, 0.2)
    snd.add(snd.boing(500, 1100, 0.3), HOP1[0] + 0.03, 0.08, -0.2)
    snd.play(THEME, 1.4, 0.40, 0.10)
    snd.steps(WALK1[0] + 0.05, WALK1[1] - 0.05, math.pi / 6, 0.07, (700, 850), -0.2)
    # it rocks itself ... a few flakes ... flop
    for j in range(6): snd.add(snd.tok(1500 + 300 * (j % 2), 0.03), ROCK[0] + j * 0.16, 0.08, 0.3 * (-1) ** j)
    snd.add(snd.boing(500, 250, 0.4), ROCK[1] + 0.05, 0.05, 0.3)
    # joke: jiggle jiggle ... copy ... CLUNK
    for j in range(9): snd.add(snd.boing(500 + 120 * (j % 2), 700 + 120 * (j % 2), 0.08), SHAKE[0] + j * 0.1, 0.05, -0.2 + 0.05 * j)
    for j in range(4): snd.add(snd.tok(1500 + 200 * (j % 2), 0.03), COPY0 + j * 0.12, 0.08, 0.3)
    snd.add(snd.tok(220, 0.1), TIP1, 0.18, 0.3); snd.add(snd.thump(), TIP1, 0.12, 0.3)
    snd.add(snd.musicbox(84, 0.4, 8.0), TIP1 + 0.05, 0.06, 0.3)
    snd.add(snd.boing(300, 900, 0.35), PUSH1 - 0.1, 0.07, 0.2)
    snd.play([(76, 1), (72, 1), (69, 1.5)], SAD0 + 0.1, 0.30, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), IDEA0 + 0.05, 0.06)
    snd.add(snd.musicbox(84), IDEA0 + 0.2, 0.11, -0.2); snd.add(snd.musicbox(91), IDEA0 + 0.35, 0.12, 0.2)
    # THE SHARE ... the globe lights, the snow dances
    snd.share_ting(SHARE)
    snd.add(snd.boing(300, 1000, 0.45), LIT0 + 0.1, 0.07, 0.3)
    for i, m in enumerate([72, 76, 79, 84, 88]): snd.add(snd.musicbox(m, 1.4, 2.5), LIT0 + 0.2 + i * 0.12, 0.07, 0.3 - i * 0.1)
    snd.add(snd.noise(1.5, 3000, 7000, lambda x: np.sin(x * math.pi) * 0.6), LIT0 + 0.3, 0.04, 0.2)
    snd.add(snd.boing(380, 900, 0.4), GHOP[0], 0.06, 0.3)
    # PEAK: the fountain pours up ... POP ... light snow falls on the city
    snd.add(snd.noise(1.9, 600, 5000, lambda x: x * 0.8), FOUNT0, 0.07, 0.2)
    for j in range(10): snd.add(snd.musicbox(PENTA[min(10, j)], 0.8, 4.0), FOUNT0 + j * 0.18, 0.05, 0.2)
    snd.play(THEME_B, FOUNT0 + 0.2, 0.25, 0.08, pan=0.2)
    snd.add(snd.noise(1.6, 800, 6000, lambda x: np.exp(-x * 2.5)), BURST, 0.09, 0.0)
    for i, m in enumerate([72, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.0, 1.4), BURST + i * 0.07, 0.08, -0.4 + i * 0.16)
    for j in range(8): snd.add(snd.musicbox(PENTA[10 - (j * 3) % 11], 1.2, 3.5), FALL0 + 0.3 + j * 0.25, 0.035, -0.4 + 0.1 * j)
    for i in range(6): snd.add(snd.musicbox(PENTA[10 - i], 1.0, 4), DROP0 + i * 0.2, 0.035, 0.0)
    snd.add(snd.noise(1.2, 900, 5000, lambda x: np.exp(-x * 3)), FWOOM, 0.06, 0.0)
    for i, m in enumerate([72, 76, 79, 84, 91]): snd.add(snd.musicbox(m, 2.5, 1.5), FWOOM + i * 0.06, 0.08, -0.3 + i * 0.15)
    for h in JOY: snd.add(snd.boing(380, 900, 0.45), h, 0.08); snd.add(snd.boing(330, 700, 0.4), h + 0.08, 0.05, 0.4)
    # loop: slides away on the ice ... and right back into his feet (clink), hop
    snd.add(snd.boing(400, 900, 0.3), SLIDE_OUT[0] - 0.55, 0.06, 0.3)
    snd.add(snd.noise(0.6, 3000, 6000, lambda x: np.sin(x * math.pi) * 0.8), SLIDE_OUT[0], 0.06, 0.5)
    snd.add(snd.noise(0.5, 3000, 6000, lambda x: np.sin(x * math.pi) * 0.8), SLIDE_BACK[0], 0.07, 0.3)
    snd.add(snd.musicbox(96, 0.6, 6.0), SLIDE_BACK[1], 0.12, 0.2); snd.add(snd.tok(2600, 0.03), SLIDE_BACK[1], 0.12, 0.2)
    snd.add(snd.boing(500, 1100, 0.3), HOP3[0] + 0.03, 0.08, -0.2)
    snd.add(snd.musicbox(88, 1.4, 2.5), 21.2, 0.07, 0.3)
    snd.ambience()
    snd.title_music()
