"""RANTA engine — shared, CANONICAL drawing/rendering code for every episode.
DO NOT change character geometry, colors or proportions here: they are the canon
(see the character bible). Episodes import this module and only supply timelines.

Episode module contract (see episodes/ep01.py):
  EP_NO:int, EP_TITLE:str, DUR:float (story + TITLE_LEN=3.5s end card), CAPTION:str|None
  END_CARD = False (RUNBOOK R1, 2026-12-31): DUR = story only, no static card / fade; END_TEXT = ("line", ...) shows
  small over the last 2 s of moving footage.
  All on-screen text (EP_TITLE, CAPTION, anything drawn) must be SIMPLE ENGLISH — enforced by check_english().
  stars()                        -> list of star dicts (use base_stars() + extras)
  ranta_state(t)                 -> dict for draw_ranta
  draw_scene(frame, t, rs)       -> draw props / other characters / fx BEFORE ranta
  draw_front(frame, t, rs)       -> optional, drawn AFTER ranta
  camera(t)                      -> (cx, cy, zoom) in 2x canvas space
  camera_v(t)                    -> optional, framing for the 9:16 frame (narrow: ~800px of canvas width)
  score(snd)                     -> builds the soundtrack via ranta_sound
"""
import math, random, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 2560, 1440          # 2x working canvas
OW, OH = 1280, 720         # output
FPS = 24
GROUND = 1150
TITLE_LEN = 3.5
FONT_BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_MED = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"

# ---------------------------------------------------------------- math helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_in(t): t = clamp(t); return t ** 3
def seg(t, a, b): return clamp((t - a) / (b - a))
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

def keyframes(t, keys):
    """keys: [(t, v1, v2, ...)] eased interpolation -> tuple"""
    for k0, k1 in zip(keys, keys[1:]):
        if k0[0] <= t <= k1[0]:
            k = ease(seg(t, k0[0], k1[0]))
            return tuple(lerp(a, b, k) for a, b in zip(k0[1:], k1[1:]))
    return tuple(keys[-1][1:]) if t > keys[-1][0] else tuple(keys[0][1:])

def blink_at(t, times, dur=0.16):
    for b in times:
        if b <= t < b + dur:
            return math.sin((t - b) / dur * math.pi)
    return 0.0

def auto_blinks(dur, seed=1):
    r = random.Random(seed); t = 1.5; out = []
    while t < dur:
        out.append(t); t += r.uniform(2.8, 4.2)
    return out

def paste(dst, src, x, y):
    x, y = int(round(x)), int(round(y))
    sw, sh = src.size
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w = min(sw - sx0, dst.width - dx0); h = min(sh - sy0, dst.height - dy0)
    if w <= 0 or h <= 0: return
    dst.alpha_composite(src, (dx0, dy0), (sx0, sy0, sx0 + w, sy0 + h))

_glow_base = None
_glow_cache = {}
def glow(radius, color, alpha):
    global _glow_base
    if _glow_base is None:
        n = 256
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.sqrt((xx - n / 2 + .5) ** 2 + (yy - n / 2 + .5) ** 2) / (n / 2)
        _glow_base = np.clip(1 - d, 0, 1) ** 2.2
    r = max(4, int(radius // 4 * 4))
    a = int(clamp(alpha) * 20) / 20
    key = (r, color, a)
    if key not in _glow_cache:
        s = r * 2
        m = Image.fromarray((_glow_base * 255 * a).astype(np.uint8)).resize((s, s), Image.BILINEAR)
        im = Image.new("RGBA", (s, s), color + (0,)); im.putalpha(m)
        if len(_glow_cache) > 400: _glow_cache.clear()
        _glow_cache[key] = im
    return _glow_cache[key]

def add_glow(dst, x, y, radius, color, alpha):
    if alpha <= 0.01 or radius < 4: return
    g = glow(radius, color, alpha)
    paste(dst, g, x - g.width / 2, y - g.height / 2)

# ---------------------------------------------------------------- world (canon: night rooftop)
def build_background(seed=3):
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([8, 10, 34]); mid = np.array([22, 26, 70]); bot = np.array([70, 52, 96])
    t1 = np.clip(yy / 0.62, 0, 1); t2 = np.clip((yy - 0.62) / 0.2, 0, 1)
    col = top + (mid - top) * t1 + (bot - mid) * t2
    bg = Image.fromarray(np.repeat(col[:, None, :], W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    add_glow(bg, 2080, 250, 420, (180, 190, 255), 0.35)
    moon = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(moon)
    d.ellipse((50, 50, 250, 250), fill=(250, 240, 210, 255)); d.ellipse((105, 25, 305, 225), fill=(0, 0, 0, 0))
    paste(bg, moon, 1930, 100)
    d = ImageDraw.Draw(bg); r = random.Random(seed)
    x = -20
    while x < W:
        w = r.randint(90, 200); h = r.randint(120, 330)
        d.rectangle((x, GROUND - 80 - h, x + w, GROUND), fill=(30, 30, 66)); x += w + r.randint(0, 20)
    x = -40
    while x < W:
        w = r.randint(140, 260); h = r.randint(60, 240); top_y = GROUND - 20 - h
        d.rectangle((x, top_y, x + w, GROUND), fill=(18, 18, 42))
        for wy in range(top_y + 24, GROUND - 30, 44):
            for wx in range(x + 18, x + w - 30, 40):
                if r.random() < 0.22:
                    c = r.choice([(255, 200, 120), (255, 226, 160), (170, 200, 255)])
                    d.rectangle((wx, wy, wx + 16, wy + 22), fill=c + (200,))
        x += w + r.randint(10, 40)
    hz = np.zeros((400, W, 4), np.uint8); hz[..., 0], hz[..., 1], hz[..., 2] = 255, 150, 110
    hz[..., 3] = (np.linspace(0, 55, 400)[:, None]).astype(np.uint8)
    paste(bg, Image.fromarray(hz, "RGBA"), 0, GROUND - 400)
    d = ImageDraw.Draw(bg)
    d.rectangle((0, GROUND, W, H), fill=(26, 22, 36)); d.rectangle((0, GROUND, W, GROUND + 14), fill=(58, 48, 70))
    for i in range(0, W, 160): d.line((i, GROUND + 14, i - 200, H), fill=(34, 29, 46), width=3)
    for px in range(40, W, 110): d.rectangle((px, GROUND - 150, px + 10, GROUND), fill=(40, 36, 58))
    d.rectangle((0, GROUND - 160, W, GROUND - 146), fill=(46, 40, 66)); d.rectangle((0, GROUND - 80, W, GROUND - 72), fill=(40, 36, 58))
    d.rectangle((2180, GROUND - 330, 2440, GROUND - 60), fill=(30, 26, 44)); d.ellipse((2180, GROUND - 370, 2440, GROUND - 290), fill=(40, 34, 56))
    for lx in (2200, 2300, 2400): d.rectangle((lx, GROUND - 60, lx + 16, GROUND), fill=(30, 26, 44))
    d.rectangle((300, GROUND - 520, 312, GROUND), fill=(34, 30, 50))
    for k, yv in enumerate(range(GROUND - 500, GROUND - 300, 60)):
        d.line((306 - 70 + k * 10, yv, 306 + 70 - k * 10, yv), fill=(34, 30, 50), width=8)
    return bg

def draw_egg(bg, ep):
    """LANTERNFOLD hidden easter egg (2026-12-07): one tiny folded-paper lantern hidden in EVERY episode of EVERY IP.
    Position changes per episode (seeded by EP_NO) so fans hunt for it; episode may set EGG_POS=(x, y_bottom)."""
    r = random.Random(1000 + int(getattr(ep, "EP_NO", 0)))
    x, yb = getattr(ep, "EGG_POS", (r.randint(820, 1740), r.choice([GROUND - 2, GROUND - 146, GROUND - 72])))
    s = 1.6; d = ImageDraw.Draw(bg)
    add_glow(bg, x, int(yb - 16 * s), int(22 * s), (255, 190, 100), 0.35)
    q = lambda pts: [(x + a * s, yb - b * s) for a, b in pts]
    lit, shade, cap = (255, 190, 90), (205, 120, 45), (60, 48, 70)
    d.rectangle((x - 6 * s, yb - 3 * s, x + 6 * s, yb), fill=cap)
    for i, c in enumerate((shade, lit, shade, lit)):
        a0, a1 = -6 + i * 3, -6 + (i + 1) * 3; m0, m1 = -9 + i * 4.5, -9 + (i + 1) * 4.5
        d.polygon(q([(a0, 3), (a1, 3), (m1, 15), (m0, 15)]), fill=c)
        d.polygon(q([(m0, 15), (m1, 15), (a1, 27), (a0, 27)]), fill=(lit if c == shade else shade))
    d.rectangle((x - 6 * s, yb - 30 * s, x + 6 * s, yb - 27 * s), fill=cap)
    d.arc((x - 5 * s, yb - 37 * s, x + 5 * s, yb - 27 * s), 180, 360, fill=(240, 228, 200), width=2)

def build_vignette(ow=OW, oh=OH):
    yy, xx = np.mgrid[0:oh, 0:ow]
    d = np.sqrt(((xx - ow / 2) / (ow / 2)) ** 2 + ((yy - oh / 2) / (oh / 2)) ** 2)
    a = np.clip((d - 0.75) / 0.8, 0, 1) ** 1.5 * 150
    v = np.zeros((oh, ow, 4), np.uint8); v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v, "RGBA")

def base_stars(seed=11, n=230):
    r = random.Random(seed)
    return [dict(x=r.uniform(0, W), y=r.uniform(0, 900), s=r.uniform(2, 5), ph=r.uniform(0, 6.28), sp=r.uniform(1, 3), on=-1)
            for _ in range(n)]

def draw_stars(img, t, stars):
    d = ImageDraw.Draw(img)
    for s in stars:
        if s["on"] > 0 and t < s["on"]: continue
        b = 0.55 + 0.45 * math.sin(t * s["sp"] + s["ph"]); pop = 1.0
        if s["on"] > 0:
            k = t - s["on"]; pop = 1 + 2.2 * math.exp(-k * 5); b = min(1, b + math.exp(-k * 3))
        rr = s["s"] * pop * (0.7 + 0.3 * b)
        c = (int(200 + 55 * b), int(200 + 50 * b), 255, int(255 * (0.35 + 0.65 * b)))
        d.ellipse((s["x"] - rr, s["y"] - rr, s["x"] + rr, s["y"] + rr), fill=c)
        if s["on"] > 0 and t - s["on"] < 0.8:
            add_glow(img, s["x"], s["y"], 40, (255, 230, 170), 0.8 * (1 - (t - s["on"]) / 0.8))

# ---------------------------------------------------------------- RANTA (canon — do not modify)
def flame_poly(cx, cy, r, h, sway):
    pts = []; n = 14
    for i in range(n + 1):
        s = i / n; w = r * (1 - s) ** 1.25; pts.append((cx + w + sway * s * s * h * 0.35, cy - s * h))
    for i in range(n, -1, -1):
        s = i / n; w = r * (1 - s) ** 1.25; pts.append((cx - w + sway * s * s * h * 0.35, cy - s * h))
    for i in range(1, 12):
        a = math.pi * i / 12; pts.append((cx - r * math.cos(a), cy + r * math.sin(a) * 0.9))
    return pts

RANTA_DEFAULT = dict(sc=1.25, x=1280, y=GROUND, walk=0.0, walking=False, squash=1.0, lean=0.0, blink=0.0,
                     lookx=0.0, looky=0.0, mouth="smile", flame=1.0, sad=0.0, glassb=1.0)
MOUTHS = ("smile", "grin", "sad", "o", "line")

def ranta(**kw):
    st = dict(RANTA_DEFAULT); st.update(kw); return st

def draw_ranta(frame, t, st, ground=GROUND, shadow=True):
    """st: x,y(feet), sc, walk, walking, squash, lean, blink, lookx, looky, mouth, flame, sad, glassb"""
    sc = st["sc"]; S = 900
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ax, ay = S / 2, S - 60
    sq = st.get("squash", 1.0)
    fx = lambda v: ax + v * sc / sq ** 0.5
    fy = lambda v: ay + v * sc * sq
    ink = (58, 36, 40, 255); bronze = (120, 78, 58, 255)
    wp = st.get("walk", 0.0)
    for side, ph in ((-1, 0), (1, math.pi)):
        lift = max(0, math.sin(wp + ph)) * 22 if st.get("walking") else 0
        lx = side * 42
        d.rounded_rectangle((fx(lx - 20), fy(-52 - lift), fx(lx + 20), fy(-lift)), radius=12 * sc, fill=ink)
    bright = st.get("glassb", 1.0)
    glass = mix((120, 110, 140), (255, 196, 112), bright) + (240,)
    d.rounded_rectangle((fx(-98), fy(-310), fx(98), fy(-44)), radius=72 * sc, fill=glass, outline=ink, width=int(11 * sc))
    d.rounded_rectangle((fx(-70), fy(-280), fx(-44), fy(-120)), radius=13 * sc, fill=(255, 240, 200, 130))
    d.rounded_rectangle((fx(-108), fy(-80), fx(108), fy(-36)), radius=18 * sc, fill=bronze, outline=ink, width=int(8 * sc))
    d.polygon([(fx(-112), fy(-296)), (fx(112), fy(-296)), (fx(58), fy(-352)), (fx(-58), fy(-352))], fill=bronze, outline=ink)
    d.line([(fx(-112), fy(-296)), (fx(-58), fy(-352)), (fx(58), fy(-352)), (fx(112), fy(-296)), (fx(-112), fy(-296))], fill=ink, width=int(8 * sc), joint="curve")
    d.ellipse((fx(-20), fy(-378), fx(20), fy(-340)), fill=bronze, outline=ink, width=int(7 * sc))
    lx, ly = st.get("lookx", 0) * 10, st.get("looky", 0) * 10
    blink = st.get("blink", 0.0)
    for side in (-1, 1):
        ex, ey = side * 40 + lx, -186 + ly
        eh = 34 * (1 - blink) + 4
        d.ellipse((fx(ex - 17), fy(ey - eh / 2), fx(ex + 17), fy(ey + eh / 2)), fill=(40, 22, 30, 255))
        if blink < 0.5:
            d.ellipse((fx(ex - 9), fy(ey - eh / 2 + 5), fx(ex + 1), fy(ey - eh / 2 + 15)), fill=(255, 255, 255, 255))
        d.ellipse((fx(side * 66 - 17 + lx * .5), fy(-150 + ly), fx(side * 66 + 17 + lx * .5), fy(-134 + ly)), fill=(255, 120, 110, 150))
    m = st.get("mouth", "smile"); mx, my = lx * 0.8, -146 + ly; w8 = int(7 * sc)
    if m == "smile":
        d.arc((fx(mx - 18), fy(my - 18), fx(mx + 18), fy(my + 12)), 20, 160, fill=ink, width=w8)
    elif m == "grin":
        d.chord((fx(mx - 22), fy(my - 16), fx(mx + 22), fy(my + 20)), 0, 180, fill=(120, 40, 50, 255), outline=ink, width=w8)
    elif m == "sad":
        d.arc((fx(mx - 16), fy(my - 2), fx(mx + 16), fy(my + 22)), 205, 335, fill=ink, width=w8)
    elif m == "o":
        d.ellipse((fx(mx - 10), fy(my - 8), fx(mx + 10), fy(my + 16)), fill=(120, 40, 50, 255), outline=ink, width=int(5 * sc))
    elif m == "line":
        d.line((fx(mx - 12), fy(my + 4), fx(mx + 12), fy(my + 4)), fill=ink, width=w8)
    fl = st.get("flame", 1.0); sad = st.get("sad", 0.0)
    if fl > 0.02:
        sway = math.sin(t * 7.3) * 0.25 + math.sin(t * 13.1) * 0.12 + st.get("lean", 0) * 1.2
        fh = (130 + 18 * math.sin(t * 11)) * fl * (1 - 0.45 * sad); fr = 34 * fl ** 0.7
        base_x, base_y = fx(0), fy(-372)
        outer = mix((255, 128, 48), (150, 150, 230), sad * 0.6); inner = mix((255, 224, 120), (210, 220, 255), sad * 0.6)
        d.polygon(flame_poly(base_x, base_y, fr * sc, fh * sc, sway), fill=outer + (255,))
        d.polygon(flame_poly(base_x, base_y + 4 * sc, fr * .6 * sc, fh * .62 * sc, sway * 1.1), fill=inner + (255,))
        d.ellipse((base_x - 8 * sc * fl, base_y - 4 * sc, base_x + 8 * sc * fl, base_y + 10 * sc), fill=(255, 255, 240, 255))
    lean = st.get("lean", 0.0)
    if abs(lean) > 0.005:
        lay = lay.rotate(-lean * 20, resample=Image.BICUBIC, center=(ax, ay))
    X, Y = st["x"], st["y"]
    if shadow:
        sh = Image.new("RGBA", (int(260 * sc), int(50 * sc)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, sh.height - 1), fill=(5, 0, 15, 110))
        paste(frame, sh, X - sh.width / 2, ground - sh.height / 2 + 8)
    gl = 0.35 + 0.35 * fl * (1 - sad * 0.7)
    add_glow(frame, X, Y - 200 * sc * sq, 520 * sc * (0.6 + 0.4 * fl), (255, 170, 90), gl)
    paste(frame, lay, X - ax, Y - ay)
    if fl > 0.02:
        add_glow(frame, X + lean * 90 * sc, Y - 430 * sc * sq, 160 * sc * fl, (255, 210, 130), 0.7 * (1 - sad * 0.5))

def flame_tip(st):
    """approx world position of Ranta's flame tip (for spark effects)"""
    return st["x"] + st.get("lean", 0) * 90 * st["sc"], st["y"] - (372 + 110 * st.get("flame", 1)) * st["sc"] * st.get("squash", 1)

# ---------------------------------------------------------------- HOSHI (canon — do not modify)
def star_poly(cx, cy, R, rot):
    pts = []
    for i in range(10):
        a = rot + math.pi * i / 5 - math.pi / 2; rr = R if i % 2 == 0 else R * 0.52
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts

def draw_hoshi(frame, t, st):
    x, y, R = st["x"], st["y"], st["R"]; lit = st["lit"]
    col = mix((110, 118, 150), (255, 214, 90), lit)
    add_glow(frame, x, y, R * (2.2 + 3.5 * lit), (255, 220, 130), 0.25 + 0.6 * lit)
    S = int(R * 3); lay = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = S / 2
    d.polygon(star_poly(c, c, R, st.get("rot", 0)), fill=col + (255,), outline=mix((60, 60, 90), (190, 120, 40), lit) + (255,))
    d.polygon(star_poly(c - R * .06, c - R * .08, R * .55, st.get("rot", 0)), fill=mix((140, 146, 175), (255, 245, 180), lit) + (255,))
    eo = st.get("eyes", 0.0)
    for side in (-1, 1):
        ex, ey = c + side * R * 0.2, c + R * 0.02
        if eo > 0.5: d.ellipse((ex - R * .06, ey - R * .09, ex + R * .06, ey + R * .09), fill=(60, 36, 30, 255))
        else: d.arc((ex - R * .08, ey - R * .06, ex + R * .08, ey + R * .06), 20, 160, fill=(60, 50, 70, 255), width=max(2, int(R * .04)))
    if eo > 0.5:
        d.arc((c - R * .1, c + R * .05, c + R * .1, c + R * .22), 20, 160, fill=(60, 36, 30, 255), width=max(2, int(R * .04)))
    paste(frame, lay, x - c, y - c)

# ---------------------------------------------------------------- text / title card
def font(p, size): return ImageFont.truetype(p, size, index=0)
F_CAP = font(FONT_MED, 34); F_LOGO = font(FONT_BLACK, 140); F_EN = font(FONT_MED, 34)
F_EP = font(FONT_MED, 40); F_SMALL = font(FONT_MED, 26)

ALLOWED_PUNCT = set("’‘“”…—–")  # ’ ‘ “ ” … — –

def check_english(txt):
    """Canon rule (森さん, 2026-09-28): every on-screen word is simple English. No Japanese or other scripts."""
    bad = [c for c in str(txt) if ord(c) > 0x7E and c not in ALLOWED_PUNCT]
    if bad:
        raise ValueError(f"on-screen text must be simple English (ASCII). Found {''.join(bad)!r} in {txt!r}")
    return txt

def text_center(img, y, txt, f, color, alpha, spacing=0):
    check_english(txt)
    if alpha <= 0.01: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if spacing:
        widths = [d.textlength(ch, font=f) for ch in txt]
        x = (img.width - (sum(widths) + spacing * (len(txt) - 1))) / 2
        for ch, w in zip(txt, widths):
            d.text((x, y), ch, font=f, fill=color + (int(255 * alpha),)); x += w + spacing
    else:
        w = d.textlength(txt, font=f)
        d.text(((img.width - w) / 2, y), txt, font=f, fill=color + (int(255 * alpha),))
    img.alpha_composite(lay)

SIZES = {"h": (1280, 720), "v": (1080, 1920)}

def title_card(t, t0, ep_no, ep_title, orient="h", note=None):
    """End card. Compressed to TITLE_LEN seconds (timeline authored for 7s).
    note: optional short English line shown instead of "To be continued" (episode END_NOTE, e.g. a follow invite)."""
    ow, oh = SIZES[orient]
    img = Image.new("RGBA", (ow, oh), (10, 10, 28, 255)); k = (t - t0) * (7.0 / TITLE_LEN)
    v = orient == "v"
    sc = 0.75 if v else 0.45; ry = 820 if v else 330
    a_char = ease(seg(k, 0.0, 0.8))
    if a_char > 0:
        tmp = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
        st = ranta(sc=sc, x=ow / 2, y=ry - abs(math.sin(t * 2.2)) * 14 * (k > 5.0), mouth="grin", flame=1.2,
                   looky=0.1, blink=blink_at(k, [2.2, 4.6]), squash=1 + 0.03 * math.sin(t * 3), glassb=1.05)
        draw_ranta(tmp, t, st, shadow=False)
        if a_char < 1: tmp.putalpha(tmp.getchannel("A").point(lambda q: int(q * a_char)))
        img.alpha_composite(tmp)
    f_logo = font(FONT_BLACK, 190 if v else 140); f_en = font(FONT_MED, 48 if v else 34)
    f_ep = font(FONT_MED, 60 if v else 40); f_sm = font(FONT_MED, 40 if v else 26)
    y0 = 900 if v else 370
    text_center(img, y0, "RANTA", f_logo, (255, 206, 120), ease(seg(k, 0.5, 1.5)), spacing=26 if v else 22)
    text_center(img, y0 + (250 if v else 178), f"EPISODE {ep_no}", f_en, (230, 200, 170), ease(seg(k, 1.2, 2.1)), spacing=4)
    ts = f_ep
    if ImageDraw.Draw(img).textlength(ep_title, font=ts) > ow - 80: ts = font(FONT_MED, 44 if v else 32)
    text_center(img, y0 + (330 if v else 230), ep_title, ts, (240, 236, 255), ease(seg(k, 2.0, 3.0)))
    fade = ease(seg(k, 2.4, 3.0) if note else seg(k, 3.6, 4.4)) * (1 - ease(seg(k, 6.3, 6.9)))
    if note: f_sm = f_en
    lay = Image.new("RGBA", (ow, oh), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    tbc = note or "Glow on."; tw = ld.textlength(tbc, font=f_sm)
    if v: ld.text(((ow - tw) / 2, (y0 + 450) if note else (oh - 260)), tbc, font=f_sm, fill=(255, 206, 120, int(255 * fade)))
    else: ld.text((ow - 40 - tw, oh - 60), tbc, font=f_sm, fill=(255, 206, 120, int(255 * fade)))
    img.alpha_composite(lay)
    out_fade = ease(seg(k, 6.5, 7.0))
    if out_fade > 0: img.alpha_composite(Image.new("RGBA", (ow, oh), (0, 0, 0, int(255 * out_fade))))
    return img

# ---------------------------------------------------------------- render
class Renderer:
    """orient "h" = 1280x720 (library / PC), "v" = 1080x1920 full-frame vertical (Shorts / TikTok / Reels)."""
    def __init__(self, ep, orient="h"):
        self.ep = ep; self.orient = orient
        self.ow, self.oh = SIZES[orient]
        self.bg = build_background(getattr(ep, "BG_SEED", 3)); draw_egg(self.bg, ep)
        self.vig = build_vignette(self.ow, self.oh)
        self.stars = ep.stars()
        self.card = getattr(ep, "END_CARD", True)      # R1 2026-12-31: END_CARD = False -> no static end card
        self.story_end = ep.DUR - (TITLE_LEN if self.card else 0.0)
        self.f_cap = font(FONT_MED, 56 if orient == "v" else 34)
        self.f_end = font(FONT_MED, 50 if orient == "v" else 30)

    def frame(self, t):
        ep = self.ep; ow, oh = self.ow, self.oh
        if t >= self.story_end:
            return title_card(t, self.story_end, ep.EP_NO, ep.EP_TITLE, self.orient, getattr(ep, "END_NOTE", None)).convert("RGB")
        fr = self.bg.copy()
        draw_stars(fr, t, self.stars)
        rs = ep.ranta_state(t)
        ep.draw_scene(fr, t, rs)
        if rs["x"] > -280: draw_ranta(fr, t, rs)
        if hasattr(ep, "draw_front"): ep.draw_front(fr, t, rs)
        if self.orient == "v" and hasattr(ep, "camera_v"):
            cx, cy, z = ep.camera_v(t)          # optional framing made for the vertical frame
        else:
            cx, cy, z = ep.camera(t)
        cx += math.sin(t * 0.7) * 6; cy += math.sin(t * 0.53) * 5
        if self.orient == "v":
            zv = max(1.0, z * 0.85)
            vh = H / zv; vw = vh * 9 / 16
            if rs["x"] > -280:  # keep all of Ranta inside the narrow frame
                m = max(0.0, vw / 2 - 170 * rs["sc"] - 20)
                cx = clamp(cx, rs["x"] - m, rs["x"] + m)
        else:
            vw, vh = W / z, H / z
        cx = clamp(cx, vw / 2, W - vw / 2); cy = clamp(cy, vh / 2, H - vh / 2)
        out = fr.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((ow, oh), Image.LANCZOS)
        out.alpha_composite(self.vig)
        cap = getattr(ep, "CAPTION", None)
        if cap:
            ca = ease(seg(t, 0.2, 0.6)) * (1 - ease(seg(t, 2.4, 3.0)))
            text_center(out, int(oh * (0.70 if self.orient == "v" else 0.83)), cap, self.f_cap, (245, 240, 255), ca, spacing=4)
        end_txt = getattr(ep, "END_TEXT", None)    # R1: small text over the last 2 s of MOVING footage (no card)
        if end_txt and not self.card:
            ea = ease(seg(t, ep.DUR - 2.0, ep.DUR - 1.6))
            for i, line in enumerate(end_txt):
                text_center(out, int(oh * (0.80 if self.orient == "v" else 0.84)) + i * (70 if self.orient == "v" else 40),
                            line, self.f_end, (255, 226, 160) if i == 0 else (240, 236, 255), ea, spacing=3)
        if not self.card: return out.convert("RGB")
        fa = ease(seg(t, self.story_end - 0.5, self.story_end))   # no fade-in: frame 0 must already show the story
        if fa > 0.005: out.alpha_composite(Image.new("RGBA", (ow, oh), (0, 0, 0, int(255 * clamp(fa)))))
        return out.convert("RGB")

def render_range(ep, path, lo, hi, orient="h"):
    rd = Renderer(ep, orient)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{rd.ow}x{rd.oh}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(lo, hi):
        p.stdin.write(rd.frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()

def preview(ep, times, outdir, orient="v"):
    """Contact sheet. Default is the vertical (posted) version."""
    rd = Renderer(ep, orient); os.makedirs(outdir, exist_ok=True)
    fs = []
    for t in times:
        f = os.path.join(outdir, f"prev_{orient}_{t:05.1f}.png"); rd.frame(t).save(f); fs.append(f)
    tw, th = (270, 480) if orient == "v" else (640, 360)
    cols = 4 if orient == "v" else 2
    sheet = Image.new("RGB", (tw * cols, th * ((len(fs) + cols - 1) // cols)))
    for i, f in enumerate(fs):
        sheet.paste(Image.open(f).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
    out = os.path.join(outdir, f"sheet_{orient}.png"); sheet.save(out)
    return out
