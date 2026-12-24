"""LINE animated emoji "Gloamrun: Rook & the Hush" (X18) - 27 APNG emoji 180x180 + tab 96x74, transparent.
Spec (creator.line.me/en/guideline/animationemoji, checked 2026-12-25 for X16): 180x180 APNG, 8-40 per set, 5-20 frames,
playback 1/2/3/4 whole seconds, total (time x loops) <= 4 s, frame 1 = the still image (must show the feeling).
We also keep each file <= 300 KB (safe side) and never repeat a frame back to back.
Rook and the Hush come ONLY from the canonical film engine TheHush/film_kit/gloamrun_engine.py (draw_rook / draw_hush /
draw_train; geometry and colours untouched) through the sticker pipeline goods/line/gloamrun/make_stickers.py (Stage,
prop library) and the static emoji set goods/line_emoji/gloamrun/build.py (same busts, marks, die-cut look) -> stickers,
emoji and animated emoji are one look (the film-still look).
Motion uses only the engine's own inputs: t (the wind-up key always turns; spinning FAST = scared, canon 2026-12-20),
look / tilt / lean / eye (signal lamp: 1.0 normal, 1.6 danger/bright, 0.35 ONLY when hiding in the dark) / blink / beak,
wing raise angles between the canon POSES (a temporary pose entry, the wing drawing is untouched), Hush lean / sink and
smoke time. The Hush never speaks, never is attacked, and points in exactly one emoji (#023).
Every frame of a loop shares ONE fixed window (union of all frames) -> no jitter or rescale; each frame gets the white
die-cut border of the static set.
Usage: python3 build.py --preset {draft|standard|max} [ids...]
  draft    = emoji/*.png (APNG) only
  standard = + tab.png + masters/standard/NNN.png (360x360 APNG, 2x)
  max      = + masters/max/NNN/ffff.png (die-cut working frames ~860 px, lossless) for video / GIF / a bigger spec
Needs the TheHush repo cloned next to TremenVR.
"""
import os, sys, math, json, argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_p = os.path.join(HERE, "..", "..", "line_emoji", "gloamrun", "build.py")     # static emoji set: marks, symbols, die-cut constants
_s = importlib.util.spec_from_file_location("gloam_emoji_static", _p); E = importlib.util.module_from_spec(_s); _s.loader.exec_module(E)
M = E.M; G = M.G
INK, BRASS, PALE, SIGNAL, TIE, WHISPER, NIGHTBLUE = M.INK, M.BRASS, M.PALE, M.SIGNAL, M.TIE, M.WHISPER, M.NIGHTBLUE
SIZE, MARGIN, WORK, BORDER = 180, 6, E.WORK, E.BORDER
TAU = 2 * math.pi
KEY_HALF = math.pi / 2.2            # engine: key loops squash with |cos(2.2 t)| -> one half turn every pi/2.2 of t

def tri(p): return 1 - abs(2 * (p % 1) - 1)
def bump(p, a, b):
    if p <= a or p >= b: return 0.0
    return math.sin(math.pi * (p - a) / (b - a))
def blinking(p, at, w=0.07): return 1.0 if abs(p - at) < w else 0.0
def keyt(p, turns=1): return p * turns * KEY_HALF          # monotone: the key keeps turning, seamless after `turns` half turns
def A(name, secs, loops, n, fn, kind="rook"): return dict(name=name, secs=secs, loops=loops, n=n, fn=fn, kind=kind)

# ------------------------------------------------------------------ frame makers (fixed canvas per emoji -> fixed origin)
def wings(l, r):
    """wing raise (radians) between canon poses, via a temporary POSES entry (wing geometry untouched)"""
    G.POSES["_anim"] = (l, r); return "_anim"

def bust(p, t=0.3, props=None, cut=-150, dy=0, **kw):
    """head + shoulders, Stage sc 4 (same as the static busts). dy = hop in Rook units (moves cut line with him)"""
    st = M.Stage(sc=4.0); st.fy += dy * st.sc; st.rook(t=t, **kw)
    y = int(st.P(0, cut)[1]); a = np.array(st.img); a[y:, :, 3] = 0
    st.img = E.keep_main_im(Image.fromarray(a)); h = _h(st.img); st.d = ImageDraw.Draw(st.img)
    if props: props(st)
    return st.img, h

def full(p, t=0.3, props=None, dy=0, dx=0, **kw):
    st = M.Stage(sc=3.0); st.fy += dy * st.sc; st.fx += dx * st.sc; st.rook(t=t, **kw); h = _h(st.img)
    if props: props(st)
    return st.img, h

def _h(img):
    bb = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(); return (bb[3] - bb[1]) if bb else 0

def pupil_glow(img, cx, cy, r, a):
    """the Hush's pale-green pupil glow (engine glow colour), kept inside the eye sockets so it never spills off the mask"""
    if a <= 0.01: return
    R = int(r); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; d = np.sqrt(xx ** 2 + yy ** 2) / R
    al = (np.clip(1 - d, 0, 1) ** 1.6 * 255 * a).astype(np.uint8)
    g = Image.new("RGBA", (2 * R + 1, 2 * R + 1), (120, 255, 190, 0)); g.putalpha(Image.fromarray(al))
    base = img.getchannel("A"); img.alpha_composite(g, (int(cx - R), int(cy - R)))
    img.putalpha(base)

HSC = 1.6
def hush(p, t=0.7, hand="shh", lean=0.0, sink=0.0, glow=0.0, fade=0.05, peek=None, canvas=None, at=None, point_dir=1):
    """the Hush on a fixed canvas (hush_img without trim). peek = hard edge in mask units below which nothing shows"""
    sc = HSC; W = int(1500 * sc)
    big = Image.new("RGBA", (W, W), (0, 0, 0, 0)); cx, cy = W / 2, 330 * sc
    G.draw_hush(big, t, G.hush(sc=sc, x=cx, y=cy, hand=hand, lean=lean, sink=sink, point_dir=point_dir))
    a = np.array(big.getchannel("A")).astype(np.float32); ys = np.arange(W)[:, None]
    y0, y1 = cy + sink + 260 * sc, cy + sink + (260 + 700 * max(fade, 0.02)) * sc
    a *= np.clip((y1 - ys) / (y1 - y0), 0, 1)
    if peek is not None: a[int(cy + peek * sc):, :] = 0
    big.putalpha(Image.fromarray(a.astype(np.uint8)))
    mx = cx + (lean * 220 * sc if abs(lean) <= 0.1 else 0)
    for sd in (-1, 1): pupil_glow(big, mx + sd * 56 * sc, cy + sink - 40 * sc, 30 * sc, glow)
    return big, 0

def hiding(p, t, shake, hush_t, glow=0.0):
    """#hiding (static #033 layout): Rook hides, lamp dimmed (eye 0.35, canon hiding rule), the Hush looms behind"""
    sc = 1.7; W = int(1500 * sc)
    h = Image.new("RGBA", (W, W), (0, 0, 0, 0)); cx, cy = W / 2, 330 * sc
    G.draw_hush(h, hush_t, G.hush(sc=sc, x=cx, y=cy, hand="shh"))
    a = np.array(h.getchannel("A")).astype(np.float32); ys = np.arange(W)[:, None]
    a *= np.clip((cy + 295 * sc - ys) / (35 * sc), 0, 1); h.putalpha(Image.fromarray(a.astype(np.uint8)))
    for sd in (-1, 1): pupil_glow(h, cx + sd * 56 * sc, cy - 40 * sc, 30 * sc, glow)
    can = Image.new("RGBA", (W + 900, int(860 * sc) + 300), (0, 0, 0, 0)); can.alpha_composite(h, (0, 0))
    G.draw_rook(can, t, G.rook(x=cx + 330 * sc + 300 + shake, y=cy + 780, sc=3.4, face=-1, pose="shh", look=0.3, eye=0.35))
    return can, 0

def train(p):
    """the last train (canonical locomotive, draw_train cars=0, lamp glow off): wheels turn, flat smoke puffs drift back"""
    img = Image.new("RGBA", (G.W, G.H), (0, 0, 0, 0)); x, y = 1700, 1100 + 6 * math.sin(p * TAU * 4)
    G.draw_train(img, 0.0, G.train(x=x, y=y, cars=0, lamp=0.0, smoke=0.0), p * 2 * 34 * math.pi / 3)
    d = ImageDraw.Draw(img)
    for k in range(3):
        q = (p + k / 3) % 1; sx = x - 95 - 360 * q; sy = y - 380 - 170 * q; r = 34 + 46 * q
        a = int(255 * min(1, 4 * (1 - q)))
        d.ellipse((sx - r - 8, sy - r - 8, sx + r + 8, sy + r + 8), fill=INK + (a,)); d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=WHISPER + (a,))
    return img, 0

def key_spin(p):
    """the honest key alone, spinning (key squash = the engine's |cos(2.2 t)| rule), brass motion arcs rotate"""
    st = E.sym_canvas(1200, 1200); d = st.d; c = 600; kw = max(.25, abs(math.cos(p * 2 * math.pi)))   # 2 half turns / loop
    d.rectangle((c - 60, c - 30, c + 260, c + 30), fill=BRASS + (255,), outline=INK + (255,), width=12)
    for sd in (-1, 1):
        cx, cy = c - 150, c + sd * 120 * kw; r = 125
        d.ellipse((cx - r * .8 - 14, cy - r * kw - 14, cx + r * .8 + 14, cy + r * kw + 14), outline=INK + (255,), width=62)
        d.ellipse((cx - r * .8, cy - r * kw, cx + r * .8, cy + r * kw), outline=BRASS + (255,), width=36)
    d.rectangle((c + 230, c - 50, c + 300, c + 50), fill=BRASS + (255,), outline=INK + (255,), width=12)
    rot = p * 360
    for r, a0 in ((330, 200), (390, 20)):
        for k in range(2):
            s0 = a0 + k * 180 + rot; d.arc((c - 40 - r, c - r, c - 40 + r, c + r), s0, s0 + 60, fill=BRASS + (255,), width=26)
    return st.img, 0

# ------------------------------------------------------------------ small animated props (static-set marks, flat ink style)
def dots(st, x, y, k):
    for j in range(k):
        cx, cy = st.P(x + j * 26, y); r = 9 * st.sc
        st.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHISPER + (255,), outline=INK + (255,), width=st.lw(3))
def pop(v): return 0.55 + 0.45 * v
def rise(p, k, j):  return (p + j / k) % 1

# ------------------------------------------------------------------ the 27 loops (20 Rook, 5 Hush, 2 symbols). fn(p): p in [0,1), p = 0 is the still -> clearest pose
SPECS = [
 A("hi", 1, 3, 10, lambda p: bust(p, pose=wings(0.2, 2.0 + 0.7 * tri(p * 2)), look=0.2, beak=0.6 * tri(p * 2) + .2, tilt=-.06 * math.sin(p * TAU))),
 A("smile", 2, 2, 12, lambda p: bust(p, look=0.25 + .1 * math.sin(p * TAU), beak=0.3, blink=blinking(p, .55), tilt=.06 * math.sin(p * TAU))),
 A("haha", 1, 4, 10, lambda p: bust(p, look=0.2, beak=.55 + .45 * abs(math.cos(p * TAU * 2)), blink=1.0, tilt=-.08 * math.sin(p * TAU * 2), dy=-6 * abs(math.sin(p * TAU * 2)),
      props=lambda s: (M.sparkle(s, 140, -335, 26 * pop(tri(p * 2))), M.sparkle(s, 150, -265, 17 * pop(tri(p * 2 + .5)))))),
 A("love", 2, 2, 16, lambda p: bust(p, look=0.3, beak=0.4, blink=1.0, tilt=.05 * math.sin(p * TAU),
      props=lambda s: [M.heart(s, 132 + 10 * math.sin(rise(p, 2, j) * TAU), -270 - 70 * rise(p, 2, j), 18 + 14 * bump(rise(p, 2, j), 0, 1) + 6 * (j == 0)) for j in range(2)])),
 A("wow", 2, 2, 12, lambda p: bust(p, look=0.1, beak=0.9, eye=1.5, dy=-10 * bump(p, .5, .8),
      props=lambda s: M.lines_burst(s, 0, -262, 100, 125 + 25 * tri(p * 2), a0=-170, a1=-10))),
 A("shock", 1, 3, 10, lambda p: bust(p, look=-0.2, beak=0.9, eye=1.6, dy=-14 * max(0.0, 1 - p / .45), tilt=.08 * math.sin(p * TAU * 3) * (1 - p),
      props=lambda s: E.mark(s, "!!", 135, -320 - 8 * (1 - p), 62 + 14 * (1 - p), SIGNAL))),
 A("question", 2, 2, 16, lambda p: bust(p, look=-0.3, tilt=-0.25 * math.cos(p * TAU), blink=blinking(p, .6),
      props=lambda s: E.mark(s, "?", 140, -320 - 12 * tri(p * 2), 90, BRASS))),
 A("hmm", 2, 2, 12, lambda p: bust(p, look=0.7 * math.cos(p * TAU), tilt=0.2, beak=0.0, blink=blinking(p, .5),
      props=lambda s: dots(s, 96, -330, (3, 1, 2, 3)[int(p * 4)]))),
 A("cry", 1, 4, 10, lambda p: bust(p, pose="sad", blink=1.0, eye=0.6, tilt=.03 * math.sin(p * TAU),
      props=lambda s: (M.drops(s, 70, -215 + 50 * p, 0.9 - .25 * p, n=1), M.drops(s, -45, -215 + 50 * ((p + .5) % 1), 0.9 - .25 * ((p + .5) % 1), n=1)))),
 A("sleepy", 4, 1, 16, lambda p: bust(p, blink=1.0, eye=0.35, tilt=.12 * bump((p * 2) % 1, .2, .9),
      props=lambda s: [M.words_on(s.img, "z", s.P(95 + 30 * rise(p * 2, 3, j), -300 - 60 * rise(p * 2, 3, j)), (24 + 26 * rise(p * 2, 3, j)) * s.sc, NIGHTBLUE) for j in range(3)])),
 A("shh", 2, 2, 12, lambda p: bust(p, pose="shh", look=0.15, eye=1.1 - .4 * bump(p, .3, .8), blink=blinking(p, .55), tilt=-.05 * math.sin(p * TAU))),
 A("ok", 1, 3, 10, lambda p: bust(p, look=0.3, beak=0.5, tilt=.12 * bump(p, .15, .55),
      props=lambda s: E.check(s, 135, -320, 34 * (1 + .2 * bump(p, .15, .55))))),
 A("no", 1, 3, 10, lambda p: bust(p, look=-0.6 * math.cos(p * TAU * 2), beak=0.3, tilt=-0.1,
      props=lambda s: E.cross(s, 140, -320, 24 * (1 + .1 * abs(math.sin(p * TAU * 2)))))),
 A("thanks", 2, 2, 16, lambda p: (lambda q: bust(p, pose="down", look=0.4 + .06 * math.sin(p * TAU * 2), blink=1.0 if bump(q, .1, .9) > .3 else 0.0, tilt=.3 * bump(q, .1, .9), dy=8 * bump(q, .1, .9),
      props=lambda s: M.heart(s, 135, -325 - 10 * bump(q, .1, .9), 22 + 10 * bump(q, .1, .9))))((p + .5) % 1)),
 A("lights_on", 2, 2, 12, lambda p: bust(p, look=0.4, tilt=.04 * math.sin(p * TAU), beak=0.5 * (p < .5) + .1, eye=1.6 if p < .5 else (0.35 if p < .65 else 1.0), blink=blinking(p, .58, .05),
      props=lambda s: E.lamp_rays(s) if p < .5 else None)),
 A("nervous_key", 1, 4, 10, lambda p: full(p, t=keyt(p, 4), look=0.4, beak=0.6, eye=1.3, dx=4 * math.sin(p * TAU * 3),
      props=lambda s: (M.key_whirl(s), M.drops(s, 90, -335 + 30 * p, 0.8)))),
 A("not_a_word", 2, 2, 12, lambda p: full(p, t=keyt(p, 6), pose="down", look=0.9, beak=0.2, eye=0.8, blink=blinking(p, .5),
      props=lambda s: M.key_whirl(s))),
 A("run", 1, 4, 8, lambda p: full(p, t=keyt(p, 2), pose="ahead", look=0.8, beak=0.9, eye=1.6, lean=0.15, dy=-8 * abs(math.sin(p * TAU * 2)),
      props=lambda s: M.speed_lines(s, -220 + 30 * ((p * 2) % 1), -110 + 30 * ((p * 2) % 1), (-230, -160, -90)))),
 A("yay", 1, 4, 10, lambda p: full(p, t=keyt(p, 1), pose=wings(1.3 + .5 * tri(p * 2), 1.3 + .5 * tri(p * 2)), look=0.2, beak=0.8, dy=-28 * bump(p, .05, .7),
      props=lambda s: (M.sparkle(s, -130, -300, 26 * pop(tri(p))), M.sparkle(s, 130, -330, 20 * pop(tri(p + .5)))))),
 A("this_way", 2, 2, 12, lambda p: full(p, t=keyt(p, 1), pose=wings(0.3, 1.5 + .25 * tri(p * 2)), look=0.6, beak=0.5 * tri(p * 2),
      props=lambda s: M.speed_lines(s, 150 + 20 * tri(p * 2), 190 + 20 * tri(p * 2), (-250, -215), col=BRASS))),
 A("hush", 2, 2, 12, lambda p: hush(p, t=0.7 + .5 * math.sin(p * TAU), lean=.08 * math.sin(p * TAU), glow=.25 + .25 * tri(p)), kind="hush"),
 A("hush_peek", 2, 2, 16, lambda p: hush(p, t=0.7 + .3 * math.sin(p * TAU), hand="none", peek=-25, fade=1.0,
      sink=200 * HSC * (0 if p < .35 else (bump(p, .35, .95) ** .7)), glow=.5 * (p < .35)), kind="hush"),
 A("hush_point", 2, 2, 12, lambda p: hush(p, t=0.7 + .4 * math.sin(p * TAU), hand="point", lean=.06 * math.sin(p * TAU), glow=.45 * tri(p * 2)), kind="hush"),
 A("hush_stare", 2, 2, 12, lambda p: hush(p, t=0.7 + .4 * math.sin(p * TAU), hand="none", glow=.7 * (1 - bump(p, .4, .7))), kind="hush"),
 A("hiding", 1, 4, 10, lambda p: hiding(p, t=keyt(p, 2), shake=6 * math.sin(p * TAU * 3), hush_t=0.7 + .3 * math.sin(p * TAU), glow=.3 + .2 * tri(p)), kind="hush"),
 A("honest_key", 1, 4, 10, lambda p: key_spin(p), kind="symbol"),
 A("train", 1, 4, 12, lambda p: train(p), kind="symbol"),
]
# hush_point is the set's ONE pointing Hush (canon). Frame 1: shock "!!" big, thanks phase-shifted to the bow, lights_on lamp bright,
# hush_peek eyes up over the edge, hush_stare eyes lit.
assert len(SPECS) == 27, len(SPECS)

# ------------------------------------------------------------------ fixed window + die-cut per frame
def _ubox(ims, thr=8):
    bbs = [b for b in (im.getchannel("A").point(lambda v: 255 if v > thr else 0).getbbox() for im in ims) if b]
    return (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))

def die_cut_fixed(art, pad):
    """the static set's die-cut (E.die_cut) without trim, so every frame keeps the same origin"""
    b = BORDER
    big = Image.new("RGBA", (art.width + 2 * pad, art.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(art, (pad, pad))
    a = np.array(big.getchannel("A")) > 40
    yy, xx = np.mgrid[-b:b + 1, -b:b + 1]; disc = xx ** 2 + yy ** 2 <= b * b
    m = ndimage.binary_dilation(a, structure=disc)
    m = ndimage.binary_closing(m, structure=disc, iterations=2)
    m = ndimage.binary_fill_holes(m)
    soft = ndimage.gaussian_filter(m.astype(np.float32), 1.2)
    rim = ndimage.binary_dilation(m, iterations=3) & ~m
    base = np.zeros((*m.shape, 4), np.float32); base[..., :3] = 255; base[..., 3] = soft * 255
    rr = ndimage.gaussian_filter(rim.astype(np.float32), 1.0)
    base[..., :3] = base[..., :3] * (1 - rr[..., None] * 0.35) + np.array([170, 170, 180]) * rr[..., None] * 0.35
    base[..., 3] = np.maximum(base[..., 3], rr * 150)
    out = Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGBA"); out.alpha_composite(big)
    return out

def frames_of(sp):
    raw = [sp["fn"](k / sp["n"]) for k in range(sp["n"])]
    ims = [r[0] for r in raw]; rh = raw[0][1]
    ub = _ubox(ims); k = WORK / max(ub[2] - ub[0], ub[3] - ub[1])
    small = [M.scale(im.crop(ub), k) for im in ims]
    pad = 4 * BORDER + 8
    cut = [die_cut_fixed(s, pad) for s in small]
    box = _ubox(cut, 2); side = max(box[2] - box[0], box[3] - box[1]); cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    sq = (int(cx - side / 2), int(cy - side / 2), int(cx - side / 2) + side, int(cy - side / 2) + side)
    big = [c.crop(sq) for c in cut]
    share = rh * k / side if rh else 0                   # Rook height share of the emoji art square (before the store margin)
    return big, share

def export(im, size=SIZE, margin=MARGIN):
    s = size - 2 * margin; sm = M.scale(im, s / im.width)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); out.alpha_composite(sm, ((size - sm.width) // 2, (size - sm.height) // 2))
    a = np.array(out); a[a[..., 3] < 3] = 0
    far = ~ndimage.binary_dilation(a[..., 3] >= 230, iterations=2); a[far & (a[..., 3] < 230)] = 0
    lab, nl = ndimage.label(a[..., 3] > 0)
    if nl > 1:
        sz = ndimage.sum(a[..., 3] > 0, lab, range(1, nl + 1))
        for j, v in enumerate(sz, 1):
            if v < 20: a[lab == j] = 0
    return Image.fromarray(a)

def durations(n, secs):
    ms = secs * 1000; e = [round(ms * k / n) for k in range(n + 1)]; return [e[k + 1] - e[k] for k in range(n)]

def save_apng(frs, path, secs, loops, max_kb=300):
    """lossless RGBA first; if too big, one shared 256-colour palette for all frames (no flicker)"""
    kw = dict(save_all=True, append_images=frs[1:], duration=durations(len(frs), secs), loop=loops, disposal=1, blend=0, default_image=False)
    frs[0].save(path, format="PNG", optimize=True, **kw)
    if os.path.getsize(path) > max_kb * 1024:
        strip = Image.new("RGBA", (frs[0].width, frs[0].height * len(frs))); [strip.paste(f, (0, k * f.height)) for k, f in enumerate(frs)]
        qs = strip.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert("RGBA")
        h = frs[0].height; q = [qs.crop((0, k * h, qs.width, (k + 1) * h)) for k in range(len(frs))]
        kw["append_images"] = q[1:]; q[0].save(path, format="PNG", optimize=True, **kw)
    return os.path.getsize(path)

def breathe(frs):
    """LINE rejects identical consecutive frames: if two match, nudge one pixel row of alpha-safe colour (invisible)"""
    for k in range(len(frs)):
        a, b = np.array(frs[k]), np.array(frs[(k + 1) % len(frs)])
        if (a == b).all():
            ys, xs = np.where(b[..., 3] == 255); j = len(ys) // 2; b[ys[j], xs[j], :3] = np.clip(b[ys[j], xs[j], :3].astype(int) + 1, 0, 255)
            frs[(k + 1) % len(frs)] = Image.fromarray(b)
    return frs

PRESETS = {"draft": dict(masters=None), "standard": dict(masters=2), "max": dict(masters="native")}

def one(args):
    i, preset = args; sp = SPECS[i - 1]; big, share = frames_of(sp)
    small = breathe([export(f) for f in big])
    kb = save_apng(small, os.path.join(HERE, "emoji", f"{i:03d}.png"), sp["secs"], sp["loops"]) // 1024
    if PRESETS[preset]["masters"] == 2:
        md = os.path.join(HERE, "masters", "standard"); os.makedirs(md, exist_ok=True)
        save_apng(breathe([export(f, 360, 12) for f in big]), os.path.join(md, f"{i:03d}.png"), sp["secs"], sp["loops"], max_kb=10 ** 6)
    elif PRESETS[preset]["masters"] == "native":
        md = os.path.join(HERE, "masters", "max", f"{i:03d}"); os.makedirs(md, exist_ok=True)
        for k, f in enumerate(big): f.save(os.path.join(md, f"{k:04d}.png"), optimize=True)
    rs = round(share * (SIZE - 2 * MARGIN) / SIZE, 3)
    print(i, sp["name"], f"{sp['n']}f {sp['secs']}s x{sp['loops']} {kb}KB rook {rs}", flush=True)
    return f"{i:03d}", dict(name=sp["name"], kind=sp["kind"], frames=sp["n"], secs=sp["secs"], loops=sp["loops"], rook_share=rs)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    ap.add_argument("-j", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    os.makedirs(os.path.join(HERE, "emoji"), exist_ok=True); os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
    ids = a.ids or list(range(1, len(SPECS) + 1)); lp = os.path.join(HERE, "source", "emoji_list.json")
    meta = json.load(open(lp)).get("emoji", {}) if os.path.exists(lp) else {}
    if a.j > 1:
        from multiprocessing import Pool
        with Pool(min(a.j, len(ids))) as pool: res = pool.map(one, [(i, a.preset) for i in ids])
    else: res = [one((i, a.preset)) for i in ids]
    meta.update(dict(res))
    if a.preset != "draft":
        json.dump({"preset": a.preset, "emoji": dict(sorted(meta.items()))}, open(lp, "w"), indent=1)
        if not a.ids:
            tab, _ = E.die_cut(E.B("idle", look=0.25, eye=1.2, beak=0.3, cut=-215)[0])
            E.export(tab, 96, 74, 2)[0].save(os.path.join(HERE, "tab.png"), optimize=True); print("tab.png")
