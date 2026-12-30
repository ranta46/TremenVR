"""Gloamrun LINE sticker set "Rook & the Hush" (X6) - built ONLY from the canonical TheHush/film_kit/gloamrun_engine.py
(draw_rook / draw_hush / draw_longback = the exact calls the films use; geometry, colours and the 12 poses untouched;
soft glows off because they turn muddy on chat backgrounds). Props (moon, ticket, cake, speed lines...) are drawn here
in the same flat style (INK outline, canon palette) and never touch the characters.
Words: simple English only (G.check_english). Only Rook talks (short, fast, commands, jokes, whisper at the scary peak).
The Hush never speaks: its stickers have no words. Hush points only in one sticker (special moment, canon).

Every sticker gets a white die-cut border so the black smoke of the Hush and Rook's ink outline read on dark chat themes.

Output:  stickers/01.png .. 40.png (370x320, transparent, >=10 px margin), main.png 240x240, tab.png 96x74,
         masters/<preset>/NN.png (the high-res render before the store export).
Usage:   python3 make_stickers.py [--preset draft|standard|max] [ids...]
         draft = 1x (layout), standard = 2x render -> 370x320, max = 4x render (future: bigger LINE spec / print).
Needs the TheHush repo cloned next to TremenVR.
"""
import os, sys, math, json, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "TheHush", "film_kit"))
import gloamrun_engine as G

G.add_glow = lambda *a, **k: None
FB = G.FONT_BLACK
INK, BRASS, PALE, SIGNAL, COAT, BONE, TIE = G.INK, G.BRASS, G.PALE, G.SIGNAL, G.COAT, G.BONE, G.TIE
WHITE = (255, 255, 255); MOON = (255, 236, 170); WHISPER = (200, 206, 216); NIGHTBLUE = (157, 190, 255)
SW, SH, MARGIN = 370, 320, 10
PRESETS = {"draft": 1, "standard": 2, "max": 4}
K = 2                                     # render scale (set from preset)

def fnt(s): return ImageFont.truetype(FB, int(s), index=0)

def trim(img):
    bb = img.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    return img.crop(bb) if bb else img

def scale(img, k):
    return img.convert("RGBa").resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS).convert("RGBA")

# ------------------------------------------------------------------ Rook stage: Rook + props in Rook-local coordinates
class Stage:
    """big canvas, Rook feet at (FX, FY), scale RS. P(x, y) maps Rook-local units (1 unit = 1 px at sc 1) to the canvas."""
    def __init__(self, sc=3.0, w=2400, h=2000, fx=1200, fy=1800):
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); self.sc = sc; self.fx, self.fy = fx, fy
        self.d = ImageDraw.Draw(self.img)
    def P(self, x, y): return (self.fx + x * self.sc, self.fy + y * self.sc)
    def rook(self, t=0.3, **kw):
        G.draw_rook(self.img, t, G.rook(x=self.fx, y=self.fy, sc=self.sc, **kw)); self.d = ImageDraw.Draw(self.img); return self
    def lw(self, v=5): return max(2, int(v * self.sc))

def outlined_poly(d, pts, fill, w):
    d.polygon(pts, fill=fill + (255,)); d.line(pts + [pts[0]], fill=INK + (255,), width=w, joint="curve")

def star(st, x, y, r, col=BRASS, n=5):
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n - math.pi / 2; rr = r if i % 2 == 0 else r * 0.45
        pts.append(st.P(x + rr * math.cos(a), y + rr * math.sin(a)))
    outlined_poly(st.d, pts, col, st.lw(4))

def sparkle(st, x, y, r, col=BRASS):
    pts = []
    for i in range(8):
        a = math.pi * i / 4 - math.pi / 2; rr = r if i % 2 == 0 else r * 0.28
        pts.append(st.P(x + rr * math.cos(a), y + rr * math.sin(a)))
    outlined_poly(st.d, pts, col, st.lw(3))

def moon(st, x, y, r):
    big = Image.new("RGBA", st.img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    cx, cy = st.P(x, y); R = r * st.sc
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=MOON + (255,), outline=INK + (255,), width=st.lw(4))
    m = Image.new("L", st.img.size, 0); ImageDraw.Draw(m).ellipse((cx - R * .45, cy - R * 1.25, cx + R * 1.55, cy + R * .75), fill=255)
    big.putalpha(Image.fromarray(np.minimum(np.array(big.getchannel("A")), 255 - np.array(m))))
    d2 = ImageDraw.Draw(big)
    st.img.alpha_composite(big); st.d = ImageDraw.Draw(st.img)
    # redraw the inner ink edge of the crescent
    st.d.arc((cx - R * .45, cy - R * 1.25, cx + R * 1.55, cy + R * .75), 118, 228, fill=INK + (255,), width=st.lw(4))

def zz(st, x, y, s):
    for k, f in enumerate((1.0, 0.75, 0.55)):
        words_on(st.img, "z", st.P(x + k * 34 * s, y - k * 40 * s), 56 * s * f * st.sc, NIGHTBLUE)

def drops(st, x, y, s=1.0, n=2):
    for k in range(n):
        cx, cy = x + k * 26 * s, y + k * 20 * s; r = 13 * s
        pts = [st.P(cx, cy - r * 1.6)] + [st.P(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(-30, 211, 15)]
        outlined_poly(st.d, pts, (140, 200, 255), st.lw(3))

def lines_burst(st, cx, cy, r0, r1, n=7, a0=-150, a1=-30, col=INK, w=5):
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(1, n - 1))
        st.d.line((*st.P(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), *st.P(cx + r1 * math.cos(a), cy + r1 * math.sin(a))), fill=col + (255,), width=st.lw(w))

def speed_lines(st, x0, x1, ys, col=WHISPER, w=6):
    for k, y in enumerate(ys):
        st.d.line((*st.P(x0 + k * 18, y), *st.P(x1, y)), fill=col + (255,), width=st.lw(w))

def key_whirl(st, face=1):
    """the honest key (canon 2026-12-20): spinning fast = scared. motion arcs around it (key itself untouched)"""
    kx = -face * 86 - face * 20; ky = -132
    for r, a0 in ((52, 0), (70, 40)):
        x, y = st.P(kx, ky); R = r * st.sc
        for k in range(3):
            st.d.arc((x - R, y - R, x + R, y + R), a0 + k * 120, a0 + k * 120 + 70, fill=BRASS + (255,), width=st.lw(6))

def ticket(st, x, y, s=1.0, rot=-0.25):
    w, h = 120 * s, 64 * s
    def R(px, py):
        c, sn = math.cos(rot), math.sin(rot); return st.P(x + px * c - py * sn, y + px * sn + py * c)
    pts = [R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)]
    outlined_poly(st.d, pts, (250, 226, 160), st.lw(4))
    st.d.line((*R(w * .18, -h / 2), *R(w * .18, h / 2)), fill=INK + (255,), width=st.lw(3))
    cx, cy = R(-w * .15, 0); r = 12 * s * st.sc
    st.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TIE + (255,), outline=INK + (255,), width=st.lw(3))
    hx, hy = R(w * .33, 0); r = 7 * s * st.sc
    st.d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(0, 0, 0, 0), outline=INK + (255,), width=st.lw(3))

def cake(st, x, y, s=1.0):
    d = st.d
    d.rounded_rectangle((*st.P(x - 70 * s, y - 70 * s), *st.P(x + 70 * s, y)), radius=int(14 * s * st.sc), fill=(255, 214, 224, 255), outline=INK + (255,), width=st.lw(4))
    d.rectangle((*st.P(x - 66 * s, y - 68 * s), *st.P(x + 66 * s, y - 50 * s)), fill=WHITE + (255,))
    for k in (-40, 0, 40): d.ellipse((*st.P(x + k * s - 8 * s, y - 38 * s), *st.P(x + k * s + 8 * s, y - 22 * s)), fill=TIE + (255,))
    d.rectangle((*st.P(x - 6 * s, y - 118 * s), *st.P(x + 6 * s, y - 70 * s)), fill=COAT + (255,), outline=INK + (255,), width=st.lw(3))
    outlined_poly(d, [st.P(x, y - 156 * s), st.P(x + 14 * s, y - 128 * s), st.P(x, y - 116 * s), st.P(x - 14 * s, y - 128 * s)], BRASS, st.lw(3))

def sun(st, x, y, r):
    """the first sunrise in nine years (canon, end of Film 1): half sun with rays"""
    cx, cy = st.P(x, y); R = r * st.sc
    for i in range(9):
        a = math.radians(180 + 22.5 * i)
        st.d.line((cx + R * 1.2 * math.cos(a), cy + R * 1.2 * math.sin(a), cx + R * 1.55 * math.cos(a), cy + R * 1.55 * math.sin(a)), fill=(255, 170, 60, 255), width=st.lw(8))
    st.d.pieslice((cx - R, cy - R, cx + R, cy + R), 180, 360, fill=(255, 196, 110, 255), outline=INK + (255,), width=st.lw(4))
    st.d.line((cx - R * 1.3, cy, cx + R * 1.3, cy), fill=INK + (255,), width=st.lw(4))

def heart(st, x, y, s, col=TIE):
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        hx = 16 * math.sin(a) ** 3; hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append(st.P(x + hx * s / 16, y + hy * s / 16))
    outlined_poly(st.d, pts, col, st.lw(4))

# ------------------------------------------------------------------ words
def text_img(txt, size, col, stroke=INK):
    G.check_english(txt)
    f = fnt(size); sw = max(3, int(size / 8))
    lines = txt.split("\n")
    tmp = Image.new("RGBA", (int(size * 14), int(size * 1.4 * len(lines) + size)), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    for k, ln in enumerate(lines):
        d.text((tmp.width / 2, size * 0.7 + k * size * 1.12), ln, font=f, fill=col + (255,), anchor="mm", stroke_width=sw, stroke_fill=stroke + (255,))
    return trim(tmp)

def words_on(img, s, xy, size, col):
    G.check_english(s)
    ImageDraw.Draw(img).text(xy, s, font=fnt(size), fill=col + (255,), anchor="mm", stroke_width=max(2, int(size / 9)), stroke_fill=INK + (255,))

# ------------------------------------------------------------------ the Hush
def hush_img(hand="shh", eye=1.0, fade=0.4, sc=2.4, peek=None):
    big = Image.new("RGBA", (int(1500 * sc), int(1500 * sc)), (0, 0, 0, 0))
    cx, cy = big.width / 2, 330 * sc
    G.draw_hush(big, 0.7, G.hush(sc=sc, x=cx, y=cy, hand=hand, eye=eye))
    a = np.array(big.getchannel("A")).astype(np.float32)
    ys = np.arange(big.height)[:, None]; y0, y1 = cy + 260 * sc, cy + (260 + 700 * max(fade, 0.02)) * sc
    a *= np.clip((y1 - ys) / (y1 - y0), 0, 1)
    if peek is not None:            # only the top of the hood + eyes rise over a hard edge (peeking up from below)
        a[int(cy + peek * sc):, :] = 0
    big.putalpha(Image.fromarray(a.astype(np.uint8)))
    return trim(big)

# ------------------------------------------------------------------ layout + die-cut border + export
MIN_TXT_SHORT = 60    # one short word (OK!, Yes!, Run!) is the whole message: keep it big
MIN_TXT = 38          # v1.1: smallest allowed effective cap-line size of the words at 370x320 (legible in chat)

def _compose(art, t, where, f, box_w, box_h, g):
    """one candidate layout. f = share of the box the words may take (width for side, height for top/bottom).
    returns (img, art_area, eff_text_scale) or None"""
    if where in ("right", "left"):
        tw = int(box_w * f); ts = min(1.0, tw / t.width, box_h * 0.9 / t.height)
        tt = scale(t, ts) if ts < 1 else t
        aw = box_w - tt.width - g
        if aw <= 0: return None
        a = scale(art, min(aw / art.width, box_h / art.height))
        W_ = a.width + g + tt.width; H_ = max(a.height, tt.height)
        out = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
        ay = H_ - a.height
        ty = int(max(0, min(H_ - tt.height, ay + a.height * 0.28 - tt.height / 2)))     # beside his head
        if where == "right": out.alpha_composite(a, (0, ay)); out.alpha_composite(tt, (a.width + g, ty))
        else: out.alpha_composite(tt, (0, ty)); out.alpha_composite(a, (tt.width + g, ay))
    else:
        th = int(box_h * f); ts = min(1.0, th / t.height, box_w / t.width)
        tt = scale(t, ts) if ts < 1 else t
        ah = box_h - tt.height - g
        if ah <= 0: return None
        a = scale(art, min(box_w / art.width, ah / art.height))
        W_ = max(a.width, tt.width); H_ = a.height + g + tt.height
        out = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
        if where == "top": out.alpha_composite(tt, ((W_ - tt.width) // 2, 0)); out.alpha_composite(a, ((W_ - a.width) // 2, tt.height + g))
        else: out.alpha_composite(a, ((W_ - a.width) // 2, 0)); out.alpha_composite(tt, ((W_ - tt.width) // 2, a.height + g))
    # the whole piece is later fitted into the box: real scale of art/words = fit factor
    fit = min(box_w / out.width, box_h / out.height, 1.0)
    return out, a.width * a.height * fit * fit, ts * fit

def layout(art, txt=None, col=BRASS, where="right", size=None, gap=0.04, alt=True):
    """v1.1 layout search: tries the given side and the other axis (top<->right/left) with word shares 26-58 %,
    keeps the candidate where the CHARACTER is biggest while the words stay >= MIN_TXT px (effective, at 370x320).
    The designed side wins unless the other axis gives the character >= 10 % more area."""
    bw = border_px()
    box_w, box_h = (SW - 2 * MARGIN) * K - 2 * bw, (SH - 2 * MARGIN) * K - 2 * bw
    if not txt:
        return scale(art, min(box_w / art.width, box_h / art.height))
    lines = txt.count("\n") + 1
    size = size or (78 if lines == 1 and len(txt) <= 6 else 64 if len(max(txt.split("\n"), key=len)) <= 8 else 54)
    t = text_img(txt, size * K, col)
    g = int(gap * box_w)
    sides = [where] + ([] if not alt else (["right"] if where in ("top", "bottom") else ["top"]))
    best = {}
    for w in sides:
        for f in np.linspace(0.26, 0.58, 17):
            r = _compose(art, t, w, f, box_w, box_h, g)
            if not r: continue
            img, area, ts = r
            short = lines == 1 and len(txt) <= 5
            if size * ts < (MIN_TXT_SHORT if short else MIN_TXT) and f < 0.58: continue          # words too small: skip (the widest share is always allowed)
            if w not in best or area > best[w][1]: best[w] = (img, area)
    pick = best.get(where) or next(iter(best.values()))
    for w, v in best.items():
        if w != where and v[1] > pick[1] * 1.10: pick = v
    return pick[0]

def border_px(): return 7 * K

def die_cut(img):
    """white border (disc dilation, closed so words + character are one piece) + faint grey rim for white chats"""
    b = border_px(); pad = b + 4 * K
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(img, (pad, pad))
    a = np.array(big.getchannel("A")) > 40
    yy, xx = np.mgrid[-b:b + 1, -b:b + 1]; disc = xx ** 2 + yy ** 2 <= b * b
    m = ndimage.binary_dilation(a, structure=disc)
    m = ndimage.binary_closing(m, structure=disc, iterations=2)
    m = ndimage.binary_fill_holes(m)
    soft = ndimage.gaussian_filter(m.astype(np.float32), 0.7 * K)
    rim = ndimage.binary_dilation(m, iterations=max(1, K)) & ~m
    base = np.zeros((*m.shape, 4), np.float32)
    base[..., :3] = 255; base[..., 3] = soft * 255
    rr = ndimage.gaussian_filter(rim.astype(np.float32), 0.6 * K)
    base[..., :3] = base[..., :3] * (1 - rr[..., None] * 0.35) + np.array([170, 170, 180]) * rr[..., None] * 0.35
    base[..., 3] = np.maximum(base[..., 3], rr * 150)
    out = Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGBA")
    out.alpha_composite(big)
    return trim(out)

def export(img, w=SW, h=SH, margin=MARGIN):
    """fit inside w x h with >= margin px, centred horizontally, sitting slightly low (stickers read better grounded)"""
    k = min((w - 2 * margin) / img.width, (h - 2 * margin) / img.height)
    s = scale(img, k)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(s, ((w - s.width) // 2, (h - s.height) // 2))
    a = np.array(out)
    a[a[..., 3] < 3] = 0                                    # no near-invisible dust
    lab, nl = ndimage.label(a[..., 3] > 0)                  # v1.1: drop resampling specks apart from the body (tab QA find)
    if nl > 1:
        sz = ndimage.sum(a[..., 3] > 0, lab, range(1, nl + 1))
        for k, v in enumerate(sz, 1):
            if v < 30: a[lab == k] = 0
    return Image.fromarray(a)


# ------------------------------------------------------------------ Dew (CANON 2026-12-27, TheHush film_kit/CANON.md "DEW")
DEW_Y = (242, 208, 74); DEW_YL = (246, 220, 92); DEW_YD = (230, 192, 58); DEW_OR = (240, 138, 42); DEW_LEG = (232, 160, 48)
SHELL = (246, 240, 226); CHEEK = (240, 168, 160)
def dew(st, x, y, s=2.0, face=1, scared=False, sleep=False, look_up=0.0):
    """Dew: palm-sized duckling in its own eggshell hat, about 1/4 of Rook's height. Same shapes and colours as the game's
    drawDew (TheHush index.html, night 24) + the sticker set's INK outline. x,y = feet (Rook-local units); 1 Dew unit = s."""
    d = st.d; w = st.lw(3.2); thin = st.lw(2)
    def Q(u, v):
        if look_up and v < -1:                       # head tilts up (looking at Rook) around the neck
            a = -look_up * 0.45; cu, cv = u - 3, v + 2; u, v = 3 + cu * math.cos(a) - cv * math.sin(a), -2 + cu * math.sin(a) + cv * math.cos(a)
        return st.P(x + face * u * s, y + (v - 15) * s)
    def ell(cx, cy, rx, ry, fill, ow=w):
        pts = [Q(cx + rx * math.cos(k / 24 * math.pi), cy + ry * math.sin(k / 24 * math.pi)) for k in range(48)]
        d.polygon(pts, fill=fill + (255,))
        if ow: d.line(pts + [pts[0]], fill=INK + (255,), width=ow, joint="curve")
    for lx in (-4.5, 4.5):                               # legs + feet
        d.line((*Q(lx, 8), *Q(lx, 14.5)), fill=DEW_LEG + (255,), width=st.lw(4.5))
        d.line((*Q(lx, 14.5), *Q(lx + 4, 15)), fill=DEW_LEG + (255,), width=st.lw(4))
    ell(0, 4, 13, 11, DEW_Y)                             # body
    for lx in (-4.5, 4.5): d.line((*Q(lx, 14.6), *Q(lx + 4.5, 15.2)), fill=DEW_LEG + (255,), width=st.lw(4))   # feet in front
    ell(-5, 5, 6, 4, DEW_YD, 0)                          # little wing
    d.arc((*Q(-11, 1), *Q(1, 9)) if face > 0 else (*Q(1, 1), *Q(-11, 9)), 20, 160, fill=INK + (255,), width=thin)
    ell(5, -9, 9, 9, DEW_YL)                             # head
    bk = [Q(12.5, -10), Q(20, -7.5), Q(12.5, -4.5)]          # beak
    d.polygon(bk, fill=DEW_OR + (255,), outline=INK + (255,), width=thin)
    if sleep: d.arc((*Q(5, -12), *Q(9, -8)) if face > 0 else (*Q(9, -12), *Q(5, -8)), 20, 160, fill=INK + (255,), width=thin)
    else:
        r = 2.7 if scared else 2.2
        ell(7, -10, r, r * 1.1, (17, 17, 17), 0); ell(7.7, -11, .85, .85, (255, 255, 255), 0)
    ell(3, -4.6, 2, 1.6, CHEEK, 0)
    hat = [Q(-3.5, -14), Q(-1.5, -21), Q(1.5, -16.5), Q(5, -22), Q(8, -16.5), Q(11, -21), Q(13.5, -14)]
    hat += [Q(9, -12.4), Q(5, -11.8), Q(1, -12.4)]       # soft lower rim on the head
    d.polygon(hat, fill=SHELL + (255,)); d.line(hat + [hat[0]], fill=INK + (255,), width=thin, joint="curve")
    if scared: ell(-6, -13, 1.4, 2.2, (200, 230, 255), 0)

def rook_dew(face=1, pose="down", rook_kw=None, dew_kw=None, props=None, dx=150):
    """Rook with Dew at his feet (Rook always keeps himself between Dew and the dark)"""
    st = Stage(sc=3.0); st.rook(face=face, pose=pose, **(rook_kw or {}))
    dew(st, face * dx, 0, **dict(dict(s=2.1, face=-face), **(dew_kw or {})))
    if props: props(st)
    return trim(st.img)

def dew_alone(props=None, **kw):
    st = Stage(sc=3.0); dew(st, 0, 0, **dict(dict(s=6.0), **kw))
    if props: props(st)
    return trim(st.img)

def pocket_dew(st, face=1):
    """Dew peeking out of Rook's coat (game DEWPOCKET look): head + hat above a coat pocket flap on the chest"""
    px = face * 42
    dew(st, px - face * 3, -92, s=2.3, face=face)
    d = st.d
    d.rounded_rectangle((*st.P(px - 25, -106), *st.P(px + 25, -74)), radius=int(7 * st.sc), fill=COAT + (255,), outline=INK + (255,), width=st.lw(4))
    d.line((*st.P(px - 21, -98), *st.P(px + 21, -98)), fill=G.COAT_D + (255,), width=st.lw(3))

# ------------------------------------------------------------------ the 40 stickers
def R(pose="idle", face=1, props=None, sc=3.0, **kw):
    st = Stage(sc=sc); st.rook(face=face, pose=pose, **kw)
    if props: props(st)
    return trim(st.img)

def bust(pose="idle", face=1, props=None, cut=-150, **kw):
    """head + shoulders close-up: Rook cropped below the chest (the white border makes a clean flat base)"""
    st = Stage(sc=4.0); st.rook(face=face, pose=pose, **kw)
    if props: props(st)
    y = int(st.P(0, cut)[1]); im = st.img.copy(); a = np.array(im); a[y:, :, 3] = 0
    return trim(Image.fromarray(a))

def hush_and_rook():
    """Rook hides with his lamp dimmed (eye 0.35, canon hiding rule); the Hush mask looms behind him"""
    h = hush_img(hand="shh", eye=1.0, fade=0.05, sc=1.7)
    can = Image.new("RGBA", (h.width + 900, h.height + 300), (0, 0, 0, 0)); can.alpha_composite(h, (0, 0))
    G.draw_rook(can, 0.3, G.rook(x=h.width + 300, y=can.height - 20, sc=3.4, face=-1, pose="shh", look=0.3, eye=0.35))
    return trim(can)

def longback():
    img = Image.new("RGBA", (G.W, G.H), (0, 0, 0, 0))
    G.draw_longback(img, 0.4, 1550, 1000, sc=0.62)
    G.draw_rook(img, 0.3, G.rook(x=1450, y=960, sc=2.6, face=1, pose="wave", look=0.25, beak=0.5))
    return trim(img)

def main_img():
    st = Stage(sc=4.0); st.rook(face=1, pose="wave", look=0.25, beak=0.4, eye=1.2)
    pocket_dew(st, 1)                 # v1.2: Dew rides in his coat (CANON 2026-12-27: Rook is never alone on screen)
    return trim(st.img)

# (id, theme, word, builder)  words: Rook's own voice (CANON: short, fast, commands, jokes; whisper at the peak)
STICKERS = [
    ("all_aboard", "greeting", "All\naboard!", lambda: layout(R("wave", look=0.3, beak=0.6), "All\naboard!")),
    ("good_morning", "morning", "Morning!", lambda: layout(R("celebrate", look=0.2, beak=0.6, props=lambda s: sun(s, -150, -60, 70)), "Morning!", (255, 170, 60), where="top")),
    ("good_night", "night", "Good\nnight.", lambda: layout(R("sad", blink=1.0, eye=0.3, props=lambda s: (moon(s, 110, -330, 50), zz(s, 150, -240, 1.0))), "Good\nnight.", NIGHTBLUE)),
    ("thank_you", "thanks", "Thank\nyou!", lambda: layout(R("down", look=0.4, blink=1.0, props=lambda s: heart(s, 120, -300, 34)), "Thank\nyou!", TIE)),
    ("ok", "ok", "OK!", lambda: layout(R("point", look=0.5, beak=0.5), "OK!", BRASS)),
    ("full_steam", "go", "Full\nsteam!", lambda: layout(R("pull", look=0.6, beak=0.8, eye=1.4, props=lambda s: speed_lines(s, -200, -100, (-210, -150, -90))), "Full\nsteam!", SIGNAL)),
    ("hold_the_bar", "careful", "Hold\nthe bar!", lambda: layout(R("pull", look=0.5, beak=0.7, eye=1.3), "Hold\nthe bar!", BRASS, alt=False)),
    ("this_way", "this way", "This\nway!", lambda: layout(R("point", look=0.6, beak=0.5), "This\nway!", BRASS)),
    ("on_my_way", "coming", "On my\nway!", lambda: layout(R("ahead", look=0.7, beak=0.3, props=lambda s: speed_lines(s, -210, -110, (-200, -140, -80))), "On my\nway!", (110, 200, 255))),
    ("too_slow", "tease", "Hmph.\nToo slow.", lambda: layout(R("idle", face=-1, look=-0.8, tilt=-0.2), "Hmph.\nToo slow.", BRASS)),
    ("shh", "quiet", "Shh.", lambda: layout(R("shh", look=0.15, eye=1.1), "Shh.", PALE)),
    ("dont_move", "scared", "...Don't\nmove.", lambda: layout(R("flinch", look=-0.2, eye=0.35, props=lambda s: drops(s, 80, -330)), "...Don't\nmove.", WHISPER, size=52)),
    ("eek", "shock", "!!", lambda: layout(R("flinch", face=-1, look=-0.4, eye=1.6, beak=0.9, props=lambda s: lines_burst(s, 0, -270, 110, 160, a0=-160, a1=-20)), "!!", SIGNAL, size=110)),
    ("we_made_it", "happy", "We\nmade it!", lambda: layout(R("celebrate", look=0.2, beak=0.8, props=lambda s: (sparkle(s, -130, -300, 26), sparkle(s, 130, -330, 20))), "We made it!", BRASS, where="top")),
    ("lights_on", "bright", "Lights\non.", lambda: layout(R("spread", eye=1.6, props=lambda s: lines_burst(s, 24, -274, 70, 110, n=6, a0=-120, a1=-20, col=SIGNAL)), "Lights\non.", SIGNAL)),
    ("sorry", "sorry", "Sorry...", lambda: layout(R("sad", look=-0.2, eye=0.6, props=lambda s: drops(s, 85, -320, n=1)), "Sorry...", NIGHTBLUE, size=58)),
    ("hmm", "thinking", "Hmm.", lambda: layout(bust("idle", look=0.6, tilt=0.2), "Hmm.", WHISPER)),
    ("question", "question", "?", lambda: layout(bust("idle", look=-0.3, tilt=-0.25), "?", BRASS, size=130)),
    ("wow", "wow", "Wow!", lambda: layout(bust("idle", look=0.1, beak=0.9, eye=1.5, props=lambda s: lines_burst(s, 0, -262, 100, 140, a0=-170, a1=-10)), "Wow!", BRASS)),
    ("no_way", "no", "No\nway!", lambda: layout(R("flinch", look=-0.6, beak=0.8, eye=1.4), "No\nway!", SIGNAL)),
    # v1.2: Dew joins (CANON 2026-12-27). Replaces "Yes!" (same celebrate pose as 14; "OK!" 05 covers yes). Dew never talks:
    # one small "Peep!" is its only sound (canon), so the word is the sound itself.
    ("dew_peep", "Dew", "Peep!", lambda: layout(dew_alone(props=lambda s: (sparkle(s, -110, -150, 18), sparkle(s, 110, -170, 14))), "Peep!", DEW_YL)),
    ("haha", "laugh", "Haha!", lambda: layout(bust("idle", look=0.2, beak=1.0, blink=1.0, props=lambda s: (sparkle(s, -110, -330, 20), sparkle(s, 110, -320, 16))), "Haha!", BRASS, where="top")),
    ("ticket_please", "joke", "Ticket,\nplease.", lambda: layout(R("point", look=0.3, beak=0.4, props=lambda s: ticket(s, 170, -230, 0.9)), "Ticket,\nplease.", BRASS, size=54)),
    # v1.2: replaces "Here!" (third wave pose after 01/25/40). Game night 24 end line; Rook keeps himself between Dew and the dark.
    ("stay_close", "care", "Hmph.\nStay close.", lambda: layout(rook_dew(1, "down", dict(look=0.9, beak=0.3), dict(s=2.6, look_up=1.0), dx=118), "Hmph.\nStay\nclose.", BRASS, size=56, where="right")),
    ("see_you", "see you", "See\nyou!", lambda: layout(R("wave", face=-1, look=-0.2, beak=0.4), "See\nyou!", BRASS, where="left")),
    ("wait", "wait", "Wait!", lambda: layout(R("spread", look=0.6, beak=0.9, eye=1.3), "Wait!", SIGNAL, where="top")),
    ("not_scary", "brave", "Not\nscary!", lambda: layout(R("idle", look=0.4, beak=0.6, eye=1.3, props=lambda s: (key_whirl(s), drops(s, 90, -335, 0.8))), "Not\nscary!", BRASS)),
    ("merry_christmas", "Christmas", "Merry\nChristmas!", lambda: layout(R("celebrate", look=0.2, beak=0.7, props=lambda s: (star(s, -140, -330, 34), star(s, 150, -300, 26, PALE))), "Merry\nChristmas!", TIE, where="top")),
    ("happy_new_year", "New Year", "Happy\nNew Year!", lambda: layout(R("wave", look=0.2, beak=0.6, props=lambda s: sun(s, 0, 4, 130)), "Happy\nNew Year!", (255, 170, 60), where="top")),
    ("happy_birthday", "birthday", "Happy\nBirthday!", lambda: layout(R("celebrate", look=0.3, beak=0.8, props=lambda s: cake(s, 170, 0, 1.5)), "Happy\nBirthday!", BRASS, where="top")),
    ("good_job", "praise", "Good\njob!", lambda: layout(R("point", look=0.4, beak=0.5, props=lambda s: star(s, 150, -320, 30)), "Good\njob!", BRASS)),
    # v1.1: replaces "Got it!" (same idle pose as 05/10). CANON 2026-12-20 honest key: the key spins fast and gives him away,
    # Rook glances at you and whispers "...Not a word." (he never says he was not scared = no lie)
    ("not_a_word", "secret", "...Not\na word.", lambda: layout(R("down", look=0.9, beak=0.2, eye=0.8, props=lambda s: (key_whirl(s), drops(s, 85, -330, 0.8, n=1))), "...Not\na word.", WHISPER, size=56)),
    ("so_tired", "tired", "So\ntired...", lambda: layout(R("down", look=0.2, eye=0.35, blink=0.6, props=lambda s: zz(s, 100, -330, 0.8)), "So\ntired...", NIGHTBLUE, size=56)),
    ("hush_shh", "quiet", "", lambda: layout(hush_img("shh", fade=0.05))),
    ("hush_peek", "peek", "", lambda: layout(hush_img("none", peek=-25, fade=1.0))),
    ("hush_point", "you", "", lambda: layout(hush_img("point", fade=0.05))),
    ("hiding", "hide", "", lambda: layout(hush_and_rook())),
    ("long_back", "hi", "Hi!", lambda: layout(longback(), "Hi!", (127, 232, 255), where="top")),
    ("run", "hurry", "Run!", lambda: layout(R("ahead", look=0.8, beak=0.9, eye=1.6, lean=0.15, props=lambda s: (speed_lines(s, -220, -110, (-230, -160, -90)), key_whirl(s))), "Run!", SIGNAL)),
    ("bye", "bye", "Bye!", lambda: layout(R("wave", face=-1, look=-0.3, beak=0.5, blink=1.0), "Bye!", BRASS, where="left")),
]
assert len(STICKERS) == 40

def build(ids=None, preset="standard"):
    global K
    K = PRESETS[preset]
    out = os.path.join(HERE, "stickers"); mdir = os.path.join(HERE, "masters", preset)
    os.makedirs(out, exist_ok=True); os.makedirs(mdir, exist_ok=True)
    for i, (sid, theme, word, fn) in enumerate(STICKERS, 1):
        if ids and str(i) not in ids and sid not in ids: continue
        art = die_cut(fn())
        art.save(os.path.join(mdir, f"{i:02d}.png"), optimize=True)
        export(art).save(os.path.join(out, f"{i:02d}.png"), optimize=True)
        print(f"{i:02d} {sid}")
    if not ids:
        m = die_cut(layout(main_img()))
        export(m, 240, 240, 8).save(os.path.join(HERE, "main.png"), optimize=True)
        tab = die_cut(bust("idle", look=0.25, eye=1.2, cut=-215))
        export(tab, 96, 74, 2).save(os.path.join(HERE, "tab.png"), optimize=True)
        json.dump([{"no": i, "id": s, "theme": t, "word": w.replace("\n", " ")} for i, (s, t, w, _) in enumerate(STICKERS, 1)],
                  open(os.path.join(HERE, "source", "stickers.json"), "w"), indent=1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=PRESETS); ap.add_argument("ids", nargs="*")
    a = ap.parse_args()
    os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
    build(a.ids, a.preset)
