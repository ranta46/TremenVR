"""LINE animated emoji "Ranta" (X16) - 24 APNG emoji 180x180 + tab 96x74, transparent.
Spec (creator.line.me/en/guideline/animationemoji, checked 2026-12-25): 180x180 APNG, 8-40 per set, 5-20 frames,
playback 1/2/3/4 whole seconds, total (time x loops) <= 4 s, frame 1 = the still image (must show the feeling).
We also keep each file <= 300 KB (LINE animated-sticker limit; emoji page states none - safe side).
Ranta is drawn ONLY by ranta_engine.draw_ranta / draw_hoshi (canon states, sc 1.25); props = shared prop library
(goods/line/ranta/make_stickers.py + goods/line_emoji/ranta/build.py) -> same art as the static sticker/emoji sets.
Canon motion grammar (ranta/CANON.md): surprise = flame stretches to 1.6+ and ONE hop; joy = 1-2 hops in place;
sad = pale-blue flame with sad/o/line mouth; no arms -> greet/bow/point by leaning the whole body; blink stays short.
Every frame uses ONE fixed crop (union of all frames) so Ranta never jitters or rescales during the loop.
Usage: python3 build.py --preset {draft|standard|max} [ids...]
  draft    = emoji/*.png (APNG) only
  standard = + tab.png + masters/standard/NNN.png (360x360 APNG, 2x)
  max      = + masters/max/NNN/ffff.png (native crop frames, lossless) for video / GIF / a bigger future spec
"""
import os, sys, math, argparse, json
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_p = os.path.join(HERE, "..", "..", "line_emoji", "ranta", "build.py")      # static emoji set: extra props + clean_alpha
_s = importlib.util.spec_from_file_location("ranta_emoji_static", _p); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
M, E = B.M, B.E
PINK, GOLD, BLUE, GREEN = M.PINK, M.GOLD, M.BLUE, M.GREEN
CW, CH = 1800, 1600; FX, FY = 900, 1300
SIZE, MARGIN, BORDER = 180, 5, 30
RX, LX, RY = FX + 300, FX - 300, FY - 720
TAU = 2 * math.pi

def R(**kw): return E.ranta(**{"x": FX, "y": FY, **kw})
def tri(p): return 1 - abs(2 * (p % 1) - 1)               # 0..1..0 over one loop
def bump(p, a, b):                                         # smooth 0..1..0 inside [a,b]
    if p <= a or p >= b: return 0.0
    return math.sin(math.pi * (p - a) / (b - a))
def hop(p, a, b, h=150): return -h * bump(p, a, b)
def blink(p, at=0.8, w=0.08): return 1.0 if abs(p - at) < w / 2 else (0.5 if abs(p - at) < w else 0.0)
def _dots_k(d, x, y, s, k):
    r = (.2, .3, .42)[k]; cx, cy = x - k * s * .7, y - k * s * .75
    d.ellipse((cx - s * r, cy - s * r, cx + s * r, cy + s * r), fill=(255, 255, 255, 255), outline=M.INK + (255,), width=int(s * .1))
B.dots_k = _dots_k
def F(st=None, front=None, back=None, hoshi=None): return dict(st=st, front=front or [], back=back or [], hoshi=hoshi)
def A(name, secs, loops, n, fn, center=False): return dict(name=name, secs=secs, loops=loops, n=n, fn=fn, center=center)

def hearts_up(p, k=2):
    out = []
    for j in range(k):
        q = (p + j / k) % 1
        out.append(lambda d, i, q=q, j=j: M.heart(d, RX + 20 - j * 600 + 40 * math.sin(q * TAU), RY + 260 - 420 * q, 70 + 60 * bump(q, 0, 1), PINK, .2 - .4 * j))
    return out
def twinkle(p, pts):
    return [lambda d, i, x=x, y=y, s=s, ph=ph: M.sparkle(d, x, y, s * (0.45 + 0.55 * tri(p + ph))) for x, y, s, ph in pts]

# ---- each fn(p) gets p in [0,1) and returns the frame; frame 0 (p=0) is the still image, so p=0 is always the clearest pose
SPECS = [
 A("hi", 2, 2, 16, lambda p: F(R(mouth="grin", lean=-0.35 * (0.55 + 0.45 * math.cos(p * TAU * 2)), looky=-0.1, blink=blink(p, .62)),
      [lambda d, i: M.lines_burst(d, FX - 380, FY - 820, 70, 150 + 40 * math.cos(p * TAU * 2), n=3, a0=190, a1=260, w=24)])),
 A("yay", 1, 4, 12, lambda p: F(R(mouth="grin", flame=1.25 + 0.2 * bump(p, 0, .6), squash=1.0 + 0.1 * bump(p, 0, .6) - 0.08 * bump(p, .6, 1), y=FY + hop(p, 0, .6, 80), blink=1.0),
      twinkle(p, [(RX, RY - 60, 80, 0), (LX, RY - 20, 70, .5), (RX + 30, RY + 250, 50, .25), (LX - 20, RY + 280, 45, .75)]))),
 A("haha", 1, 4, 10, lambda p: F(R(mouth="grin", blink=1.0, flame=1.3, squash=0.96 + 0.05 * math.sin(p * TAU * 2), lean=0.06 * math.sin(p * TAU * 2)),
      [lambda d, i: M.drop(d, RX, FY - 860 + 60 * p, 55), lambda d, i: M.lines_burst(d, FX, FY - 480, 330, 400 + 50 * tri(p * 2), n=5, a0=210, a1=330, w=22)])),
 A("love", 2, 2, 16, lambda p: F(R(mouth="smile", flame=1.1 + 0.15 * tri(p * 2), looky=-0.2, glassb=1.0 + 0.06 * tri(p * 2), blink=blink(p, .7)), hearts_up(p))),
 A("cry", 1, 4, 10, lambda p: F(R(mouth="sad", sad=1.0, flame=0.6 + 0.05 * math.sin(p * TAU), blink=1.0, squash=0.98 + 0.02 * math.sin(p * TAU * 2)),
      [lambda d, i: M.drop(d, FX - 165, FY - 330 + 260 * p, 70 * (1 - .3 * p)), lambda d, i: M.drop(d, FX + 165, FY - 330 + 260 * ((p + .5) % 1), 70 * (1 - .3 * ((p + .5) % 1)))])),
 A("wow", 2, 2, 16, lambda p: F(R(mouth="o", flame=1.0 + 0.65 * (1 - bump(p, .55, 1.05) if p > .55 else 1), looky=-0.3, y=FY + hop(p, 0, .3, 70), squash=1.0 - 0.08 * bump(p, .3, .45)),
      twinkle(p, [(RX + 20, RY - 40, 95, 0), (LX - 20, RY + 60, 70, .5)]))),
 A("surprised", 1, 3, 12, lambda p: F(R(mouth="o", flame=1.65 - 0.45 * bump(p, .45, 1), squash=0.9 + 0.1 * bump(p, .45, 1), lean=-0.1, y=FY + hop(p, 0, .4, 80)),
      [lambda d, i: B.bang(d, RX + 40, RY + 60 - 40 * bump(p, 0, .4), 150 * (1 - .25 * bump(p, .45, 1)))])),
 A("question", 2, 2, 16, lambda p: F(R(mouth="line", lookx=0.3 * math.cos(p * TAU), looky=-0.5, lean=0.1 * math.cos(p * TAU), blink=blink(p, .55)),
      [lambda d, i: B.qmark(d, RX + 40, RY + 40 - 50 * tri(p * 2), 170)])),
 A("hmm", 2, 2, 12, lambda p: F(R(mouth="line", lookx=-0.8, looky=-0.4, lean=-0.04 * tri(p * 2), blink=blink(p, .45)),
      [lambda d, i, k=k: B.dots_k(d, LX + 40, RY + 80, 120, k) for k in range((3, 1, 2, 3)[int(p * 4)])])),
 A("sleepy", 4, 1, 16, lambda p: F(R(mouth="smile", blink=1.0, flame=0.45 + 0.08 * math.sin(p * TAU * 2), squash=1.0 + 0.03 * math.sin(p * TAU * 2)),
      [lambda d, i: M.zzz(d, RX - 20 + 30 * math.sin(p * TAU * 2), RY + 40 - 90 * ((p * 2) % 1), 110 + 45 * ((p * 2) % 1))])),
 A("shy", 2, 2, 12, lambda p: F(R(mouth="smile", looky=0.6, lookx=-0.4 + 0.15 * tri(p * 2), flame=0.75, lean=-0.06 * tri(p * 2)),
      [lambda d, i: M.heart(d, RX + 20, RY + 80, 70 + 25 * tri(p * 2), PINK, .2), lambda d, i: M.lines_burst(d, FX, FY - 240, 210, 230 + 40 * tri(p * 2), n=3, a0=-30, a1=30, w=14, col=PINK)])),
 A("glow", 2, 2, 16, lambda p: F(R(mouth="grin", flame=1.25 + 0.25 * tri(p), glassb=1.0 + 0.08 * tri(p)),
      twinkle(p, [(RX + 10, RY - 80, 80, 0), (LX - 10, RY - 20, 60, .33), (RX + 40, RY + 260, 45, .66)]))),
 A("thanks", 2, 2, 16, lambda p: (lambda p: F(R(mouth="smile", blink=1.0 if .2 < p < .75 else 0.0, squash=1.0 - 0.08 * bump(p, .15, .85), lean=0.3 * bump(p, .15, .85)),
      [lambda d, i: M.heart(d, RX + 70, RY + 120 - 40 * bump(p, .15, .85), 70 + 40 * bump(p, .1, .9), PINK, .3)]))((p + .5) % 1)),
 A("ok", 1, 3, 10, lambda p: F(R(mouth="grin", flame=1.2, squash=1.0 - 0.07 * bump(p, .1, .5), lean=0.08 * bump(p, .1, .5)),
      [lambda d, i: M.check(d, RX + 60, RY + 120, 150 * (1.0 + .18 * bump(p, .1, .5)))])),
 A("no", 1, 3, 10, lambda p: F(R(mouth="line", flame=0.9, lean=-0.12 * math.sin(p * TAU), lookx=-0.5 * math.sin(p * TAU)),
      [lambda d, i: M.cross(d, RX + 60, RY + 120, 120 * (1.0 + .1 * abs(math.sin(p * TAU))))])),
 A("go", 1, 4, 12, lambda p: F(R(mouth="grin", walking=True, walk=p * TAU, lean=0.3, flame=1.3, y=FY - 14 * abs(math.sin(p * TAU))),
      [lambda d, i: M.speed_lines(d, LX - 160 + 40 * ((p * 2) % 1), LX + 40 + 40 * ((p * 2) % 1), [FY - 420, FY - 300, FY - 180], 26)])),
 A("nervous", 1, 4, 10, lambda p: F(R(mouth="smile", flame=0.85, lookx=0.6 * math.cos(p * TAU * 2), squash=0.97, x=FX + 10 * math.sin(p * TAU * 3)),
      [lambda d, i: B.sweat(d, RX - 10, FY - 640 + 50 * p, 75), lambda d, i: B.sweat(d, RX + 90, FY - 470 + 50 * ((p + .5) % 1), 50)])),
 A("cold", 1, 4, 10, lambda p: F(R(mouth="o", flame=0.7, squash=0.95, x=FX + 9 * math.sin(p * TAU * 4)),
      [lambda d, i: M.snowflake(d, RX + 20, RY + 40 + 120 * p, 95), lambda d, i: M.snowflake(d, LX - 10, RY + 220 + 120 * ((p + .5) % 1), 65)])),
 A("shocked", 1, 3, 10, lambda p: F(R(mouth="o", flame=1.65 - 0.15 * tri(p * 2), squash=0.84 + 0.05 * tri(p * 2), lean=-0.2, x=FX + 8 * math.sin(p * TAU * 4)),
      [lambda d, i: M.lines_burst(d, FX - 30, FY - 470, 360, 440 + 60 * tri(p * 2), n=8, a0=190, a1=350, w=24)])),
 A("jump", 1, 4, 12, lambda p: (lambda p: F(R(mouth="grin", flame=1.3, squash=1.0 + 0.1 * bump(p, .1, .7) - 0.1 * bump(p, .7, 1) - 0.06 * bump(p, 0, .1), y=FY + hop(p, .0, .7, 90), blink=1.0 if p < .7 else 0.0),
      [lambda d, i: (M.lines_burst(d, FX, FY + 40, 230, 330, n=3, a0=145, a1=200, w=24), M.lines_burst(d, FX, FY + 40, 230, 330, n=3, a0=-20, a1=35, w=24)) if p >= .7 else None]))((p + .35) % 1)),
 A("for_you", 2, 2, 12, lambda p: F(R(mouth="smile", lean=0.15 + 0.25 * tri(p), lookx=0.7, flame=1.0 - 0.2 * tri(p)),
      [lambda d, i: M.spark(d, RX + 30 + 80 * tri(p), RY + 140, 80 + 40 * tri(p)), lambda d, i: M.heart(d, RX + 120, FY - 150, 60 + 40 * tri(p), PINK, 0)])),
 A("good_night", 4, 1, 16, lambda p: F(R(mouth="smile", blink=min(1.0, 0.25 + p * 1.5) if p < 0.9 else 1.0, flame=0.7 - 0.2 * min(1, p * 1.3), squash=1.0 + 0.02 * math.sin(p * TAU * 2)),
      back=[lambda img, d: B.moon(d, LX - 140, RY - 60 + 15 * math.sin(p * TAU), 130)])),
 A("with_hoshi", 2, 2, 16, lambda p: F(R(mouth="grin", lookx=0.6, looky=-0.5, flame=1.2, y=FY + hop(p, .5, .8, 70)),
      back=[lambda img, d: B.hoshi(img, RX + 80, RY - 20 - 50 * math.sin(p * TAU), 150, rot=-0.1 + 0.25 * math.sin(p * TAU), eyes=0.0 if abs(p - .3) < .04 else 1.0)])),
 A("hoshi", 2, 2, 16, lambda p: F(hoshi=dict(x=FX, y=FY - 600 - 50 * math.sin(p * TAU), R_=380, rot=-0.12 + 0.2 * math.sin(p * TAU), lit=0.85 + 0.15 * tri(p * 2), eyes=0.0 if abs(p - .6) < .04 else 1.0),
      front=twinkle(p, [(FX + 470, FY - 1050, 90, 0), (FX - 470, FY - 300, 70, .5)]))),
]

for _sp in SPECS: _sp["center"] = _sp["name"] in ("yay", "jump", "haha", "shocked", "cry", "hoshi")   # props on both sides

def layers(sp, p):
    """one frame as 3 un-outlined layers: back props, Ranta (or Hoshi as the hero), front props"""
    f = sp["fn"](p); t = p * sp["secs"]
    back, hero, front = (Image.new("RGBA", (CW, CH), (0, 0, 0, 0)) for _ in range(3))
    for g in f["back"]: g(back, ImageDraw.Draw(back))
    if f["hoshi"]: h = dict(f["hoshi"]); B.hoshi(hero, h.pop("x"), h.pop("y"), h.pop("R_"), **h)
    if f["st"]: E.draw_ranta(hero, 0.35 + t, f["st"], shadow=False)
    d = ImageDraw.Draw(front)
    for g in f["front"]: g(d, front)
    return back, hero, front

def _ubox(ims):
    bbs = [b for b in (im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox() for im in ims) if b]
    if not bbs: return None
    return (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))

def frames_of(sp):
    """window layout (as the static set, but ONE transform for the whole loop -> no jitter):
    the hero keeps the full emoji height; all props move/shrink together into the square beside him"""
    L = [layers(sp, k / sp["n"]) for k in range(sp["n"])]
    hb = _ubox([l[1] for l in L]); pb = _ubox([l[0] for l in L] + [l[2] for l in L])
    side = max(hb[3] - hb[1], hb[2] - hb[0]) * 1.04 + 2 * BORDER; hc = (hb[0] + hb[2]) / 2
    if pb and not sp.get("center"):
        pc = (pb[0] + pb[2]) / 2
        x0 = hb[0] - BORDER - 10 if pc > hc + 60 else (hb[2] + BORDER + 10 - side if pc < hc - 60 else hc - side / 2)
    else: x0 = hc - side / 2
    y1 = hb[3] + BORDER + 10; win = (x0, y1 - side, x0 + side, y1); pad = BORDER + 6
    k, dx, dy = 1.0, 0, 0
    if pb:
        bw, bh = pb[2] - pb[0], pb[3] - pb[1]
        k = min(1.0, (side - 2 * pad) / bw, (side - 2 * pad) / bh)
        nx0 = min(max(pb[0], win[0] + pad), win[2] - pad - bw * k); ny0 = min(max(pb[1], win[1] + pad), win[3] - pad - bh * k)
    def mv(im):
        if not pb: return im
        c = im.crop(pb)
        if k < 1: c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
        o = Image.new("RGBA", im.size, (0, 0, 0, 0)); o.alpha_composite(c, (int(nx0), int(ny0))); return o
    out = []
    for back, hero, front in L:
        img = mv(back); img.alpha_composite(hero); img.alpha_composite(mv(front)); out.append(M.outline(img, BORDER))
    box = tuple(int(v) for v in win)
    full = _ubox(out); box = (min(box[0], full[0]), min(box[1], full[1]), max(box[2], full[2]), max(box[3], full[3]))
    sq = max(box[2] - box[0], box[3] - box[1]); cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    box = (int(cx - sq / 2), int(cy - sq / 2), int(cx - sq / 2) + sq, int(cy - sq / 2) + sq)
    return [f.crop(box) for f in out]

def scale(im, size, margin):
    k = (size - 2 * margin) / im.width; s = max(1, round(im.width * k))
    sm = im.convert("RGBa").resize((s, s), Image.LANCZOS).convert("RGBA")
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); out.alpha_composite(sm, ((size - s) // 2, (size - s) // 2)); return out

def durations(n, secs):
    ms = secs * 1000; edges = [round(ms * k / n) for k in range(n + 1)]; return [edges[k + 1] - edges[k] for k in range(n)]

def save_apng(frs, path, secs, loops, max_kb=300):
    """lossless RGBA first; if too big, quantize to 256 colours with alpha (one shared palette = no flicker)"""
    kw = dict(save_all=True, append_images=frs[1:], duration=durations(len(frs), secs), loop=loops, disposal=1, blend=0, default_image=False)
    frs[0].save(path, format="PNG", optimize=True, **kw)
    if os.path.getsize(path) > max_kb * 1024:
        strip = Image.new("RGBA", (frs[0].width, frs[0].height * len(frs))); [strip.paste(f, (0, k * f.height)) for k, f in enumerate(frs)]
        qs = strip.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert("RGBA")   # one palette for all frames
        h = frs[0].height; q = [qs.crop((0, k * h, qs.width, (k + 1) * h)) for k in range(len(frs))]
        kw["append_images"] = q[1:]; q[0].save(path, format="PNG", optimize=True, **kw)
    return os.path.getsize(path)

PRESETS = {"draft": dict(masters=None), "standard": dict(masters=2), "max": dict(masters="native")}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    a = ap.parse_args(); pr = PRESETS[a.preset]
    out = os.path.join(HERE, "emoji"); os.makedirs(out, exist_ok=True)
    ids = a.ids or list(range(1, len(SPECS) + 1)); meta = {}
    lp = os.path.join(HERE, "source", "emoji_list.json")
    if os.path.exists(lp): meta = json.load(open(lp)).get("emoji", {})
    for i in ids:
        sp = SPECS[i - 1]; big = frames_of(sp)
        small = [B.clean_alpha(scale(f, SIZE, MARGIN)) for f in big]
        kb = save_apng(small, os.path.join(out, f"{i:03d}.png"), sp["secs"], sp["loops"]) // 1024
        if pr["masters"] == 2:
            md = os.path.join(HERE, "masters", "standard"); os.makedirs(md, exist_ok=True)
            save_apng([scale(f, 360, 10) for f in big], os.path.join(md, f"{i:03d}.png"), sp["secs"], sp["loops"], max_kb=10 ** 6)
        elif pr["masters"] == "native":
            md = os.path.join(HERE, "masters", "max", f"{i:03d}"); os.makedirs(md, exist_ok=True)
            for k, f in enumerate(big): f.save(os.path.join(md, f"{k:04d}.png"), optimize=True)
        meta[f"{i:03d}"] = dict(name=sp["name"], frames=sp["n"], secs=sp["secs"], loops=sp["loops"])
        print(i, sp["name"], f"{sp['n']}f {sp['secs']}s x{sp['loops']} {kb}KB", flush=True)
    if a.preset != "draft":
        os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
        json.dump({"preset": a.preset, "emoji": dict(sorted(meta.items()))}, open(lp, "w"), indent=1)
        if not a.ids:
            tab = B.render(B.X("tab", B.R(mouth="smile", flame=1.1)))
            t = Image.new("RGBA", (96, 74), (0, 0, 0, 0)); t.alpha_composite(B.clean_alpha(B.fit_square(tab, 74, 2)), (11, 0))
            t.save(os.path.join(HERE, "tab.png"), optimize=True); print("tab.png")
