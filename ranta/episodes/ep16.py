"""Episode 16 "The Little Ghost"
Beat: meet (a little ghost on the roof; its glow flickers and it fades, see-through, and sinks down, plop!)
      -> surprise (Ranta hops, steps back) -> stare
      -> sad (it tries to float up, but it is too weak; it sinks back, shivers, and droops)
      -> idea -> share the light -> the ghost glows warm white and smiles; joy together
      -> it flies up and draws a big heart of light in the sky
      -> the heart turns into one big warm light, which comes down, bigger, into Ranta's fire
      -> Ranta faces front and smiles
Vertical-first: everything stays within x = 1240..1700; motion is up and down.
"""
import math, random
import numpy as np
from ranta_engine import *
from ranta_sound import THEME, THEME_B, PENTA

EP_NO = 16
EP_TITLE = "The Little Ghost"
SYNOPSIS = "A little ghost on the roof loses its glow and starts to fade. Ranta shares his fire, and the ghost shines again. It draws a heart of light in the sky, and the light comes back to make Ranta's fire bigger."
STORY = 25.0
DUR = STORY + TITLE_LEN
CAPTION = None                   # the fading ghost is the hook
BLINKS = auto_blinks(DUR - 3.5, seed=EP_NO)
INK = (58, 36, 40, 255)
START_X = 1300
BACK_X = 1240
CLOSE_X = 1340
PX = 1590                        # ghost x (home)
GR, GHT = 92, 210                # ghost half width / full height
HOME_Y = GROUND - 150            # ghost body center when resting on the roof
HC = (1490, 400)                 # heart center in the sky
HS = 13                          # heart scale
SKY = (HC[0], HC[1] + 10)        # where the big light is born
FLAME_TIP = (CLOSE_X, GROUND - (372 + 110 * 0.32) * 1.25)
POSTER_T = 22.0

_r = random.Random(1616)

def stars():
    return base_stars(seed=161)

def heart_pt(s):
    return (HC[0] + HS * 16 * math.sin(s) ** 3,
            HC[1] - HS * (13 * math.cos(s) - 5 * math.cos(2 * s) - 2 * math.cos(3 * s) - math.cos(4 * s)))

HEART_TIP = heart_pt(math.pi)

# ---------------------------------------------------------------- ranta
def walk_seg(st, t, t0, t1, x0, x1, rate=9, bob=12):
    k = seg(t, t0, t1)
    st["x"] = lerp(x0, x1, ease(k) * 0.4 + k * 0.6)
    st["walking"] = t0 < t < t1 - 0.05; st["walk"] = t * rate
    st["y"] = GROUND - abs(math.sin(t * rate)) * bob * st["walking"]
    st["lean"] = 0.10 if st["walking"] else 0.0

def look_at(st, x, y):
    st["lookx"] = clamp((x - st["x"]) / 300, -1, 1)
    st["looky"] = clamp((y - (GROUND - 250)) / 300, -1, 1)

def ranta_state(t):
    st = ranta(x=START_X)
    gx, gy = ghost_pos(t)
    if t < 1.0:                                       # the ghost flickers and fades ... he watches, worried
        st.update(mouth="o"); look_at(st, gx, gy)
    elif t < 1.7:                                     # plop! it sinks onto the roof -> surprise hop
        k = seg(t, 1.0, 1.7)
        st.update(mouth="o", lookx=1.0, looky=0.4, y=GROUND - math.sin(k * math.pi) * 85,
                  squash=1 + 0.12 * math.sin(k * math.pi * 2), flame=1.0 + 0.6 * math.sin(k * math.pi),
                  lean=-0.15 * math.sin(k * math.pi))
    elif t < 2.3:                                     # one step back
        k = seg(t, 1.7, 2.3)
        st["x"] = lerp(START_X, BACK_X, ease(k)); st["walking"] = 1.7 < t < 2.25; st["walk"] = t * 10
        st["y"] = GROUND - abs(math.sin(t * 10)) * 8 * st["walking"]; st["lean"] = -0.06 * st["walking"]
        st.update(mouth="o", lookx=1.0, looky=0.4)
    elif t < 3.4:                                     # stare
        st.update(x=BACK_X, mouth="line"); look_at(st, gx, gy)
    elif t < 5.0:                                     # walk closer, still staring
        walk_seg(st, t, 3.4, 5.0, BACK_X, CLOSE_X, rate=6, bob=9)
        st.update(mouth="line", lean=0.08 * st["walking"]); look_at(st, gx, gy)
    else:
        st.update(x=CLOSE_X, mouth="line"); look_at(st, gx, gy)
    # sad
    if 7.4 <= t < 9.4:
        k = ease(seg(t, 7.4, 8.1))
        st.update(sad=k, mouth="sad", lookx=1.0, looky=0.5, flame=1 - 0.2 * k, lean=0.08 * k)
    # idea
    if 9.4 <= t < 10.5:
        k = seg(t, 9.4, 10.5)
        st.update(sad=0.6 * (1 - ease(k * 3)), mouth="o" if k > 0.2 else "sad", y=GROUND - math.sin(clamp(k * 2) * math.pi) * 40,
                  flame=0.8 + 0.5 * math.sin(clamp(k * 2) * math.pi), lookx=0.0, looky=-0.6, lean=0.0)
    # share the light
    if 10.5 <= t < 14.0:
        st.update(lean=0.42 * ease(seg(t, 10.5, 11.2)) * (1 - ease(seg(t, 12.9, 13.6))), lookx=1.0, looky=0.4, mouth="smile",
                  flame=lerp(1.0, 0.32, ease(seg(t, 11.0, 12.9))), glassb=lerp(1.0, 0.72, ease(seg(t, 11.0, 12.9))))
        if t > 13.5: st["mouth"] = "grin"
    # the ghost shines: joy together
    if 14.0 <= t < 15.9:
        st.update(flame=0.32, glassb=0.72, mouth="grin"); look_at(st, gx, gy)
        for h0 in (14.5, 15.2):
            if h0 <= t < h0 + 0.6:
                kk = seg(t, h0, h0 + 0.6)
                st.update(y=GROUND - math.sin(kk * math.pi) * 70, squash=1 + 0.1 * math.sin(kk * math.pi * 2))
    # the ghost flies up and draws a heart in the sky
    if 15.9 <= t < 18.6:
        st.update(flame=0.32, glassb=0.72, mouth="grin" if t < 18.1 else "o"); look_at(st, gx, gy)
    # the big light comes down into Ranta's fire
    if t >= 18.6:
        bx, by = ball_pos(t); look_at(st, bx, by)
        g = ease(seg(t, 20.0, 21.0))
        st.update(mouth="o", flame=lerp(0.32, 1.35, g), glassb=lerp(0.72, 1.1, g))
        if t >= 20.1: st.update(mouth="grin", lookx=0.2, looky=lerp(-1.0, -0.6, ease(seg(t, 20.1, 20.8))))
    # face front and smile
    if t >= 21.3:
        k = ease(seg(t, 21.3, 21.9))
        st.update(lookx=lerp(0.2, 0.0, k), looky=lerp(-0.6, 0.1, k), mouth="grin",
                  flame=1.35 + 0.1 * math.sin(t * 3), glassb=1.1)
        for h0 in (22.2, 23.0):
            if h0 <= t < h0 + 0.7:
                kk = seg(t, h0, h0 + 0.7)
                st.update(y=GROUND - math.sin(kk * math.pi) * 100, squash=1 + 0.14 * math.sin(kk * math.pi * 2),
                          flame=st["flame"] + 0.3 * math.sin(kk * math.pi))
    st["blink"] = blink_at(t, BLINKS)
    return st

# ---------------------------------------------------------------- partner: a little ghost
G_BLINKS = [3.1, 6.0, 14.3, 17.4, 21.0, 23.6]
TRIES = (5.2, 5.9, 6.6)          # it tries to float up

def heart_s(t):
    return math.pi + 2 * math.pi * ease(seg(t, 16.6, 18.2))

def ghost_pos(t):
    bob = math.sin(t * 2.6) * 8
    if t < 1.0:                                       # hovering, then sinking as it fades
        return PX, lerp(GROUND - 300, HOME_Y, ease_in(seg(t, 0.15, 1.0))) + bob * (1 - seg(t, 0, 0.8))
    if t < 15.9:
        y = HOME_Y
        for i, t0 in enumerate(TRIES):
            if t0 <= t < t0 + 0.6:
                y -= (70 - i * 18) * math.sin(seg(t, t0, t0 + 0.6) * math.pi)
        if t >= 12.9: y += bob
        if 14.0 <= t < 15.9:
            for h0 in (14.5, 15.2):
                if h0 <= t < h0 + 0.6: y -= math.sin(seg(t, h0, h0 + 0.6) * math.pi) * 60
        return PX, y
    if t < 16.6:                                      # fly up to the bottom of the heart
        k = ease(seg(t, 15.9, 16.6))
        return lerp(PX, HEART_TIP[0], k) + math.sin(k * math.pi) * 90, lerp(HOME_Y, HEART_TIP[1], k)
    if t < 18.6:                                      # draw the heart, then rest at its tip
        return heart_pt(heart_s(t))
    if t < 20.8:                                      # float back down beside Ranta
        k = ease(seg(t, 18.6, 20.8))
        return lerp(HEART_TIP[0], PX, k) + math.sin(k * math.pi) * 120, lerp(HEART_TIP[1], HOME_Y, k)
    y = HOME_Y + math.sin(t * 2.6) * 8
    for h0 in (22.2, 23.0):
        if h0 <= t < h0 + 0.7: y -= math.sin(seg(t, h0, h0 + 0.7) * math.pi) * 70
    return PX, y

def ghost_state(t):
    p = dict(vis=0.35, lit=0.0, eyes=1, mouth="o", lx=-0.8, ly=0.2, sq=1.0, shake=0.0)
    if t < 1.0:                                       # its glow flickers and it fades
        f = (0.5 + 0.5 * math.sin(t * 29)) * (0.5 + 0.5 * math.sin(t * 13 + 1))
        k = ease_in(seg(t, 0.0, 0.95))
        p["vis"] = lerp(0.95, 0.35, k) * (0.8 + 0.2 * f)
        p["lit"] = 0.7 * (1 - k) * (0.4 + 0.6 * f)
        p.update(mouth="o", lx=0.0, ly=0.8)           # it looks down at itself, scared
    elif t < 5.0:                                     # faded and cold
        p["sq"] = 1 - 0.16 * math.sin(seg(t, 1.0, 1.4) * math.pi)
        p.update(mouth="o" if t < 1.6 else "sad", lx=-1.0, ly=0.2, shake=0.8 if t > 2.0 else 0.0)
    elif t < 7.4:                                     # it tries to float up
        p.update(mouth="o", lx=0.0, ly=-1.0, shake=0.4)
        for i, t0 in enumerate(TRIES):
            if t0 <= t < t0 + 0.6:
                p["vis"] = 0.35 + (0.25 - i * 0.07) * math.sin(seg(t, t0, t0 + 0.6) * math.pi)
        if t >= 7.0:
            k = seg(t, 7.0, 7.4); p.update(mouth="sad", sq=1 - 0.12 * math.sin(k * math.pi), eyes=0, vis=0.32)
    elif t < 12.9:                                    # it droops
        k = ease(seg(t, 7.4, 8.2))
        p.update(eyes=0, mouth="sad", sq=1 - 0.08 * k, shake=1.0, vis=0.32)
    elif t < 14.0:                                    # the light comes in: it glows
        k = ease(seg(t, 12.9, 13.7))
        p.update(lit=k, vis=lerp(0.32, 1.0, k), eyes=1 if t > 13.3 else 0, mouth="smile" if t > 13.6 else "sad", lx=-1.0, ly=0.1)
        p["sq"] = 1 + 0.12 * math.sin(seg(t, 12.9, 13.7) * math.pi)
    else:
        p.update(lit=1.0, vis=1.0, eyes=2, mouth="smile", lx=-1.0, ly=0.1)
        if t < 15.9:
            for h0 in (14.5, 15.2):
                if h0 <= t < h0 + 0.6: p["mouth"] = "o"
        elif t < 18.6:
            p.update(eyes=2, mouth="smile", lx=0.0, ly=0.0)
        else:
            p.update(eyes=1 if t < 20.6 else 2, lx=-1.0, ly=-0.4 if t < 20.1 else 0.1)
            if t >= 21.3: p.update(eyes=2, lx=-0.4, ly=0.2)
    return p

def draw_ghost(frame, t, x, y, p):
    """x, y = body center. Round dome top, soft wavy tail, dot eyes + white highlight, pale cheeks."""
    lit = clamp(p["lit"]); vis = clamp(p["vis"])
    x += p["shake"] * math.sin(t * 47) * 2
    body = mix((150, 156, 186), (250, 248, 255), lit)
    shade = mix((128, 132, 166), (255, 226, 190), lit)
    if lit > 0.02: add_glow(frame, x, y, 420 * (0.5 + 0.5 * lit), (255, 200, 140), 0.55 * lit)
    add_glow(frame, x, y, 220, (190, 200, 255), 0.18 * vis * (1 - lit))
    S = 480; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = S / 2, S / 2
    sq = p["sq"]; w = GR / sq ** 0.5; h = GHT * sq
    top = oy - h / 2; bot = oy + h / 2
    pts = []
    for i in range(0, 25):                            # dome
        a = math.pi + math.pi * i / 24
        pts.append((ox + w * math.cos(a), top + w + w * math.sin(a)))
    pts.append((ox + w * 1.04, bot - 30))
    n = 36
    for i in range(n + 1):                            # wavy tail, right to left
        s = i / n
        xx = ox + w * 1.04 - s * w * 2.08
        yy = bot - 18 + math.sin(s * math.pi * 6 + t * 5) * 14 - 10 * math.sin(s * math.pi)
        pts.append((xx, yy))
    pts.append((ox - w * 1.04, bot - 30))
    d.polygon(pts, fill=body + (255,))
    d.line(pts + pts[:1], fill=INK, width=8, joint="curve")
    # little side nubs
    for side in (-1, 1):
        cx_ = ox + side * (w + 6); cy_ = oy + 10 + math.sin(t * 4 + side) * 4
        d.ellipse((cx_ - 18, cy_ - 13, cx_ + 18, cy_ + 13), fill=body + (255,), outline=INK, width=6)
    d.ellipse((ox - w * 0.74, top + w * 0.32, ox - w * 0.56, top + w * 0.62), fill=(255, 255, 255, 120 + int(80 * lit)))
    # face
    fx, fy = p["lx"] * 10, p["ly"] * 8
    bl = blink_at(t, G_BLINKS)
    ey0 = top + w * 1.05
    for side in (-1, 1):
        ex, ey = ox + side * 30 + fx, ey0 + fy
        if p["eyes"] == 1:
            eh = 30 * (1 - bl) + 4
            d.ellipse((ex - 11, ey - eh / 2, ex + 11, ey + eh / 2), fill=(40, 22, 30, 255))
            if bl < 0.5: d.ellipse((ex - 7, ey - eh / 2 + 4, ex + 1, ey - eh / 2 + 12), fill=(255, 255, 255, 255))
        elif p["eyes"] == 2:
            d.arc((ex - 13, ey - 6, ex + 13, ey + 16), 200, 340, fill=INK, width=6)
        else:
            d.arc((ex - 13, ey - 8, ex + 13, ey + 10), 20, 160, fill=INK, width=6)
        d.ellipse((ox + side * 56 + fx * .5 - 14, ey0 + 30 + fy - 7, ox + side * 56 + fx * .5 + 14, ey0 + 30 + fy + 7),
                  fill=(255, 120, 130, int(90 + 100 * lit)))
    mx, my = ox + fx * 0.8, ey0 + 34 + fy
    m = p["mouth"]
    if m == "smile":
        d.arc((mx - 15, my - 14, mx + 15, my + 10), 20, 160, fill=INK, width=6)
    elif m == "sad":
        d.arc((mx - 12, my - 2, mx + 12, my + 16), 205, 335, fill=INK, width=6)
    else:
        d.ellipse((mx - 8, my - 6, mx + 8, my + 12), fill=(120, 40, 50, 255), outline=INK, width=4)
    if vis < 0.999:
        lay.putalpha(lay.getchannel("A").point(lambda q: int(q * vis)))
    paste(frame, lay, x - ox, y - oy)
    if lit > 0.3: add_glow(frame, x, y - 30, 160, (255, 236, 200), 0.3 * lit)

def shadow(frame, x, w, a=1.0):
    if a <= 0.02: return
    sh = Image.new("RGBA", (int(w), 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, sh.height - 1), fill=(5, 0, 15, int(100 * a)))
    paste(frame, sh, x - sh.width / 2, GROUND - 12)

# ---------------------------------------------------------------- effects
SPARKS = [dict(a=_r.uniform(0, 6.28), v=_r.uniform(250, 560), s=_r.uniform(4, 10)) for _ in range(36)]
WISPS = [dict(t0=-0.5 + i * 0.2, dx=_r.uniform(-60, 60), s=_r.uniform(8, 14)) for i in range(7)] + \
        [dict(t0=7.0 + i * 0.15, dx=_r.uniform(-50, 50), s=_r.uniform(6, 11)) for i in range(4)]

def ball_size(t): return 26 + 64 * ease(seg(t, 18.2, 18.7))

def ball_pos(t):
    """the big light is born at the heart, then floats down into Ranta's fire (arrives 20.0)"""
    if t < 18.6: return SKY
    k = ease(seg(t, 18.6, 20.0))
    return lerp(SKY[0], FLAME_TIP[0], k) + math.sin(k * math.pi) * 110, lerp(SKY[1], FLAME_TIP[1] - 30, k)

def draw_scene(frame, t, rs):
    d = ImageDraw.Draw(frame)
    p = ghost_state(t); gx, gy = ghost_pos(t)
    hgt = clamp((HOME_Y - gy) / 500)
    shadow(frame, gx, 220 * (1 - 0.5 * hgt), (0.4 + 0.6 * p["vis"]) * (1 - hgt))
    draw_ghost(frame, t, gx, gy, p)
    # little wisps of its glow float away as it fades
    for q in WISPS:
        k = (t - q["t0"]) / 1.4
        if not (0 <= k <= 1): continue
        x = PX + q["dx"] + math.sin(k * 6 + q["t0"]) * 20; y = HOME_Y - 60 - k * 300
        rr = q["s"] * (1 - 0.5 * k); a = (1 - k) * 0.7
        add_glow(frame, x, y, rr * 4, (190, 200, 255), 0.4 * a)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(220, 226, 255, int(255 * a)))
    # the shared light travels from Ranta's flame into the ghost
    if 11.0 <= t < 13.1:
        sx, sy = flame_tip(rs); ex, ey = gx, gy - 20
        for i in range(10):
            kk = ease(seg(t - i * 0.04, 11.0, 12.9)); x = lerp(sx, ex, kk); y = lerp(sy, ey, kk) - math.sin(kk * math.pi) * 170
            if kk <= 0 or kk >= 1: continue
            if i == 0:
                add_glow(frame, x, y, 120, (255, 190, 100), 0.9); d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(255, 245, 200, 255))
            else:
                add_glow(frame, x, y, 50, (255, 170, 80), 0.5 * (1 - i / 10))
    # the ghost glows: burst
    if 12.9 <= t < 14.9:
        kk = seg(t, 12.9, 14.9); cx_, cy_ = PX, HOME_Y - 20
        add_glow(frame, cx_, cy_, 600 * ease_out(kk), (255, 210, 150), 0.8 * (1 - kk))
        for sp in SPARKS:
            dist = sp["v"] * ease_out(kk)
            x = cx_ + math.cos(sp["a"]) * dist; y = cy_ + math.sin(sp["a"]) * dist * 0.7 + 200 * kk * kk; rr = sp["s"] * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 240, 210, int(255 * (1 - kk))))

def draw_front(frame, t, rs):
    d = ImageDraw.Draw(frame)
    # the heart of light the ghost draws in the sky
    if 16.6 <= t < 18.75:
        s1 = heart_s(t); n = int(90 * (s1 - math.pi) / (2 * math.pi)) + 1
        fade = 1 - seg(t, 18.3, 18.75)
        grow = 1 - 0.6 * ease(seg(t, 18.2, 18.7))
        pts = []
        for i in range(n + 1):
            s = math.pi + (s1 - math.pi) * i / max(1, n)
            x, y = heart_pt(s)
            pts.append((lerp(SKY[0], x, grow), lerp(SKY[1], y, grow)))
        for x, y in pts[::3]:
            add_glow(frame, x, y, 70, (255, 200, 140), 0.35 * fade)
        if len(pts) > 1:
            d.line(pts, fill=(255, 214, 150, int(200 * fade)), width=22, joint="curve")
            d.line(pts, fill=(255, 250, 230, int(255 * fade)), width=9, joint="curve")
    # it turns into one big light
    if 18.2 <= t < 19.4:
        kk = seg(t, 18.2, 19.4); add_glow(frame, SKY[0], SKY[1], 700 * ease_out(kk), (255, 210, 150), 0.55 * (1 - kk))
    if 18.4 <= t < 20.05:
        bx, by = ball_pos(t); r = ball_size(t)
        if t >= 18.6: r *= 1 - 0.55 * ease(seg(t, 19.5, 20.05))
        r *= 1 + 0.05 * math.sin(t * 6)
        add_glow(frame, bx, by, r * 5, (255, 200, 120), 0.55)
        add_glow(frame, bx, by, r * 2.2, (255, 236, 190), 0.9)
        d.ellipse((bx - r * 0.55, by - r * 0.55, bx + r * 0.55, by + r * 0.55), fill=(255, 248, 225, 255))
        if t >= 18.6:
            for i in range(1, 10):
                tt = t - i * 0.05
                if tt < 18.6: break
                x, y = ball_pos(tt); add_glow(frame, x, y, 50 * (1 - i / 12), (255, 210, 150), 0.4 * (1 - i / 10))
    fx_, fy_ = flame_tip(rs)
    if 20.0 <= t < 21.6:
        kk = seg(t, 20.0, 21.6)
        add_glow(frame, fx_, fy_ + 60, 440 * ease_out(kk), (255, 210, 130), 0.65 * (1 - kk))
        for sp in SPARKS[:20]:
            dist = sp["v"] * 0.5 * ease_out(kk)
            x = fx_ + math.cos(sp["a"]) * dist; y = fy_ + 60 + math.sin(sp["a"]) * dist * 0.7 + 150 * kk * kk; rr = sp["s"] * (1 - kk)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 240, 200, int(255 * (1 - kk))))

# ---------------------------------------------------------------- cameras
def camera(t):
    cx, cy, z = keyframes(t, [
        (0.0, 1460, 840, 1.6), (1.0, 1460, 860, 1.6), (3.4, 1470, 850, 1.6), (7.4, 1470, 880, 1.8),
        (10.0, 1470, 880, 1.8), (14.0, 1470, 850, 1.6), (15.9, 1470, 760, 1.35), (16.8, 1470, 640, 1.2),
        (19.0, 1470, 660, 1.2), (20.4, 1440, 790, 1.45), (25.0, 1440, 810, 1.55)])
    if 1.0 <= t < 1.4:
        a = (1 - seg(t, 1.0, 1.4)) * 10; cx += math.sin(t * 90) * a; cy += math.cos(t * 77) * a
    return cx, cy, z

def camera_v(t):
    Z0 = 1 / 0.85
    cx, cy, z = keyframes(t, [(0.0, 1470, 720, Z0), (25.0, 1470, 720, Z0)])
    if 1.0 <= t < 1.4:
        a = (1 - seg(t, 1.0, 1.4)) * 10; cx += math.sin(t * 90) * a; cy += math.cos(t * 77) * a
    return cx, cy, z

# ---------------------------------------------------------------- sound
def score(snd):
    snd.chords([
        (0.0, 1.0, [57, 60, 64], 45), (1.0, 3.4, [53, 57, 60], 41), (3.4, 5.0, [55, 59, 62], 43),
        (5.0, 7.4, [50, 53, 57], 38), (7.4, 9.4, [57, 60, 64], 45), (9.4, 10.5, [53, 56, 60], 41),
        (10.5, 12.9, [55, 59, 62, 65], 43), (12.9, 14.0, [57, 60, 64, 67], 45), (14.0, 15.9, [60, 64, 67, 72], 48),
        (15.9, 18.2, [53, 57, 60, 64], 41), (18.2, 20.0, [55, 59, 62, 67], 43), (20.0, 24.8, [60, 64, 67, 71], 48)])
    # hook: the glow flickers and fades (sound from frame 0), then plop
    for i in range(8):
        snd.add(snd.musicbox(88 - i * 2, 0.6, 7), 0.0 + i * 0.12, 0.05 * (1 - i / 10), 0.4)
    snd.add(snd.noise(1.0, 1500, 400, lambda x: np.sin(np.pi * np.clip(x, 0, 1)) ** 2), 0.0, 0.07, 0.4)
    snd.add(snd.thump(), 1.0, 0.18, 0.3)
    snd.add(snd.boing(260, 160, 0.3), 1.0, 0.05, 0.4)
    # surprise
    snd.add(snd.boing(500, 900, 0.3), 1.05, 0.08)
    snd.steps(1.75, 2.25, math.pi / 10, 0.07)
    # stare: the theme, once
    snd.play(THEME, 2.3, 0.42, 0.10)
    snd.steps(3.45, 4.95, math.pi / 6, 0.08, (700, 850), 0.1)
    # it tries to float up ... and sinks back
    for i, t0 in enumerate(TRIES):
        snd.add(snd.boing(300, 520 - i * 60, 0.3), t0, 0.05 - i * 0.01, 0.4)
        snd.add(snd.boing(480 - i * 60, 260, 0.3), t0 + 0.32, 0.04 - i * 0.008, 0.4)
    snd.add(snd.noise(0.7, 1200, 400, lambda x: np.exp(-x * 4)), 7.0, 0.06, 0.4)
    # sad
    snd.play([(76, 1), (72, 1), (69, 1.5), (68, 2)], 7.5, 0.45, 0.09)
    # idea
    snd.add(snd.boing(400, 800, 0.3), 9.45, 0.06)
    snd.add(snd.musicbox(84), 9.6, 0.11, -0.2); snd.add(snd.musicbox(91), 9.75, 0.12, 0.2)
    # share the light
    for i, m in enumerate([67, 71, 74, 77, 79, 83, 86, 89, 91]): snd.add(snd.musicbox(m, 1.5, 3.5), 11.0 + i * 0.21, 0.08, -0.6 + i * 0.15)
    snd.add(snd.noise(1.5, 800, 5000, lambda x: np.sin(np.pi * x / 1.5) ** 2), 11.2, 0.05, 0.3)
    # it glows
    for i, m in enumerate([72, 76, 79, 84, 88, 91, 96]): snd.add(snd.musicbox(m, 3.5, 1.2), 12.9 + i * 0.05, 0.09, -0.5 + i * 0.16)
    snd.play(THEME_B, 13.9, 0.4, 0.10, pan=0.3)
    for h in (14.5, 15.2): snd.add(snd.boing(420, 760, 0.3), h, 0.06)
    # it flies up and draws a heart
    snd.add(snd.noise(0.7, 600, 3000, lambda x: np.sin(np.pi * np.clip(x / 0.7, 0, 1)) ** 2), 15.9, 0.05, 0.2)
    for i in range(12):
        snd.add(snd.musicbox(PENTA[[0, 2, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3][i]], 1.2, 3.5), 16.6 + i * 0.13, 0.05, -0.5 + i * 0.09)
    # it turns into a big light that comes down
    for i, m in enumerate([72, 76, 79, 84, 88]): snd.add(snd.musicbox(m, 3.0, 1.4), 18.2 + i * 0.05, 0.08, -0.3 + i * 0.15)
    snd.add(snd.noise(1.6, 6000, 9000, lambda x: np.exp(-x * 2.5)), 18.2, 0.05, 0.4)
    for i in range(7):
        snd.add(snd.musicbox(random.Random(i + 170).choice(PENTA), 1.2, 4), 18.7 + i * 0.18, 0.035, 0.4 - i * 0.1)
    for i, m in enumerate([72, 76, 79, 84]): snd.add(snd.musicbox(m, 2.5, 1.5), 20.0 + i * 0.08, 0.08, -0.3 + i * 0.2)
    for h in (22.2, 23.0): snd.add(snd.boing(380, 900, 0.45), h, 0.08)
    snd.ambience()
    snd.title_music()
