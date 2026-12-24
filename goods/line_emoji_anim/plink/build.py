"""LINE animated emoji "Plink" (X17) - 24 APNG emoji 180x180 + tab 96x74, transparent.
Spec (creator.line.me/en/guideline/animationemoji, checked 2026-12-25 for X16): 180x180 APNG, 8-40 per set, 5-20 frames,
playback 1/2/3/4 whole seconds, total (time x loops) <= 4 s, frame 1 = the still image (must show the feeling).
We also keep each file <= 300 KB (LINE animated-sticker limit; safe side).
Plink is drawn ONLY by the canonical cairo geometry goods/line/plink/make_stickers.py plink() (= paintparade plinkDraw):
drip body, rainbow gradient, ink outline, tilted drum hat with pixel plume, paintbrush baton. Props come from the same
library + the static emoji set (goods/line_emoji/plink/build.py) -> one art style across stickers / emoji / animated.
Canon motion (paintparade/ip/PLINK.md): Plink HOPS on every new line, SQUASHES while talking, moods hype / shock / smile,
deadpan flat / glance, hat flies off on shock, "Pop it!". Loud and cheerful, never mean. Never the Grey (no grey look-alike).
Motion is done only with plink()'s own parameters: y (hop), sq (squash/stretch, anchored at the feet), rot (lean),
eyes/mouth/arms (discrete poses). Every frame uses ONE fixed crop (union of all frames) -> no jitter or rescale in a loop.
Usage: python3 build.py --preset {draft|standard|max} [ids...]
  draft    = emoji/*.png (APNG) only
  standard = + tab.png + masters/standard/NNN.png (360x360 APNG, 2x)
  max      = + masters/max/NNN/ffff.png (native crop frames, lossless) for video / GIF / a bigger future spec
"""
import os, sys, math, argparse, json
import cairocffi as cairo
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_p = os.path.join(HERE, "..", "..", "line_emoji", "plink", "build.py")      # static emoji set: props + layer/outline helpers
_s = importlib.util.spec_from_file_location("plink_emoji_static", _p); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
M = B.M
PINK, RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET = M.PINK, M.RED, M.ORANGE, M.YELLOW, M.GREEN, M.BLUE, M.VIOLET
X0, Y0, R0 = B.X0, B.Y0, B.R0
RX, LX, RY = B.RX, B.LX, B.RY
SIZE, MARGIN, BORDER = 180, 5, B.BORDER
TAU = 2 * math.pi

def tri(p): return 1 - abs(2 * (p % 1) - 1)                # 0..1..0 over one loop
def bump(p, a, b):                                          # smooth 0..1..0 inside [a,b]
    if p <= a or p >= b: return 0.0
    return math.sin(math.pi * (p - a) / (b - a))
def hop(p, a, b, h=70): return -h * bump(p, a, b)
def blinking(p, at, w=0.07): return abs(p - at) < w
def P(**kw): return {"x": X0, "y": Y0, "R": R0, **kw}
def F(pl=None, back=None, front=None): return dict(pl=pl, back=back or [], front=front or [])
def A(name, secs, loops, n, fn, center=False): return dict(name=name, secs=secs, loops=loops, n=n, fn=fn, center=center)

# ---- small animated props (same flat style: ink outline, round caps)
def dots(c, x, y, s, k):
    for j in range(k):
        c.arc(x + j * s * 1.1, y, s * .36, 0, 7); M.fill_ink(c, (1, 1, 1), s * .12)
def twinkle(p, pts):
    return [lambda c, x=x, y=y, s=s, ph=ph: M.sparkle(c, x, y, s * (0.45 + 0.55 * tri(p + ph))) for x, y, s, ph in pts]
def hearts_up(p, k=2):
    out = []
    for j in range(k):
        q = (p + j / k) % 1
        out.append(lambda c, q=q, j=j: M.heart(c, RX - j * 860 + 30 * math.sin(q * TAU), RY + 300 - 380 * q, 60 + 55 * bump(q, 0, 1), rot=.25 - .5 * j))
    return out
def confetti(p, n=10):
    """falling paint pixels, one fixed lane each, wrap around the loop (seamless)"""
    out = []
    for j in range(n):
        lane = X0 - 560 + j * (1120 / (n - 1)); q = (p + j * 0.37) % 1
        out.append(lambda c, lane=lane, q=q, j=j: M.pixel(c, lane + 30 * math.sin(q * TAU + j), RY - 120 + 820 * q, 70 + 10 * (j % 3), M.RAINBOW[j % 6], q * 3 + j))
    return out

# ---- each fn(p) gets p in [0,1) and returns the frame; p=0 is the still image, so p=0 is always the clearest pose
SPECS = [
 A("hi", 1, 3, 8, lambda p: F(P(eyes="open", mouth="grin", left="wave" if int(p * 4) % 2 == 0 else "up", rot=-.06 + .05 * math.sin(p * TAU * 2), cheeks=.55))),
 A("yay", 1, 4, 10, lambda p: F(P(eyes="happy", mouth="grin", left="up", baton="up", y=Y0 + hop(p, .1, .75, 85),
      sq=1.0 - .09 * bump(p, 0, .12) + .06 * bump(p, .12, .6) - .08 * bump(p, .75, 1)),
      front=twinkle(p, [(RX, RY, 110, 0), (LX, RY + 120, 75, .5)]))),
 A("haha", 1, 4, 10, lambda p: F(P(eyes="happy", mouth="laugh", left="front", rot=-.08 + .06 * math.sin(p * TAU * 2), sq=.96 + .04 * math.sin(p * TAU * 2)),
      front=[lambda c: M.drop(c, RX - 60, RY + 40 + 70 * p, 85), lambda c: M.burst(c, X0, Y0 - 40, 440, 520 + 40 * tri(p * 2), 5, 210, 330, 22)]), center=True),
 A("love", 2, 2, 16, lambda p: F(P(eyes="heart", mouth="grin", left="up", sq=1.0 + .04 * tri(p * 2), cheeks=.5 + .3 * tri(p * 2)), front=hearts_up(p))),
 A("cry", 1, 4, 10, lambda p: F(P(eyes="closed", mouth="sad", baton="down", left="down", sq=.95 + .02 * math.sin(p * TAU * 2), cheeks=.6),
      front=[lambda c: M.drop(c, X0 - 150, Y0 + 40 + 200 * p, 62 * (1 - .3 * p)), lambda c: M.drop(c, X0 + 150, Y0 + 40 + 200 * ((p + .5) % 1), 62 * (1 - .3 * ((p + .5) % 1)))]), center=True),
 A("wow", 2, 2, 16, lambda p: F(P(eyes="star", mouth="o", left="up", y=Y0 + hop(p, .5, .8, 60), sq=1.0 - .06 * bump(p, .8, .95)),
      front=twinkle(p, [(RX, RY - 30, 115, 0), (LX, RY + 60, 80, .5)]))),
 A("shock", 1, 3, 10, lambda p: F(P(eyes="shock", mouth="o", left="up", baton="up", hat="fly" if p < .5 else "on", sq=.93 + .07 * bump(p, .5, 1), y=Y0 + hop(p, 0, .5, 50)),
      back=[lambda c: M.burst(c, X0, Y0 - 60, 460, 540 + 50 * (1 - p), 9, 190, 350, 26)]), center=True),
 A("question", 2, 2, 16, lambda p: F(P(eyes="closed" if blinking(p, .6) else "open", mouth="small_o", lx=.09, ly=-.06, rot=.12 * math.cos(p * TAU), baton="down"),
      front=[lambda c: B.qmark(c, RX + 20, RY + 20 - 40 * tri(p * 2), 170)])),
 A("hm", 2, 2, 12, lambda p: F(P(eyes="flat" if not blinking(p, .45) else "closed", mouth="flat", baton="down", cheeks=.2, lx=-.06 + .12 * (p > .5)),
      front=[lambda c: dots(c, RX - 120, RY + 60, 110, (3, 1, 2, 3)[int(p * 4)])])),
 A("sleepy", 4, 1, 16, lambda p: F(P(eyes="closed", mouth="small_o", baton="down", cheeks=.3, sq=1.0 + .03 * math.sin(p * TAU * 2)),
      front=[lambda c: B.zzz(c, RX - 60 + 30 * math.sin(p * TAU * 2), RY + 80 - 90 * ((p * 2) % 1), 90 + 40 * ((p * 2) % 1))])),
 A("smug", 2, 2, 12, lambda p: F(P(eyes="glance", mouth="smirk", left="front", rot=.04 * tri(p * 2)), front=twinkle(p, [(RX, RY, 95, 0)]))),
 A("wink", 2, 2, 12, lambda p: F(P(eyes="wink" if p < .5 else "open", mouth="tongue" if p < .5 else "grin", left="up", rot=-.06, cheeks=.7),
      front=[lambda c: M.heart(c, RX, RY, 80 * (1 + .25 * bump(p, 0, .5)), rot=.25)])),
 A("on_fire", 1, 4, 8, lambda p: F(P(eyes="determined", mouth="grin", left="up", baton="up", sq=1.0 + .03 * math.sin(p * TAU)),
      back=[lambda c: M.flame(c, LX + 40, Y0 + 260, 130 * (1 + .12 * math.sin(p * TAU))), lambda c: M.flame(c, RX - 20, Y0 + 300, 110 * (1 + .12 * math.sin(p * TAU + 2)), RED)]), center=True),
 A("thanks", 2, 2, 16, lambda p: (lambda q: F(P(eyes="happy" if bump(q, .15, .85) > .3 else "open", mouth="smile", rot=.22 * bump(q, .15, .85), sq=1.0 - .07 * bump(q, .15, .85), baton="down", left="front", cheeks=.75),
      front=[lambda c: M.heart(c, RX, RY + 40 - 40 * bump(q, .15, .85), 70 + 35 * bump(q, .1, .9), rot=.3)]))((p + .5) % 1)),
 A("ok", 1, 3, 10, lambda p: F(P(eyes="wink", mouth="grin", left="up", rot=.08 * bump(p, .1, .5), sq=1.0 - .06 * bump(p, .1, .5)),
      front=[lambda c: M.check(c, RX + 10, RY + 80, 130 * (1 + .18 * bump(p, .1, .5)))])),
 A("no", 1, 3, 10, lambda p: F(P(eyes="closed", mouth="flat", baton="down", left="front", cheeks=.2, rot=-.12 * math.sin(p * TAU)),
      front=[lambda c: B.cross(c, RX, RY + 80, 140 * (1 + .1 * abs(math.sin(p * TAU))))])),
 A("nervous", 1, 4, 10, lambda p: F(P(eyes="open", mouth="wavy", lx=.1 * math.cos(p * TAU * 2), baton="down", left="front", sq=.97, x=X0 + 10 * math.sin(p * TAU * 3)),
      front=[lambda c: M.drop(c, RX - 60, RY + 40 + 60 * p, 100, (.6, .8, 1)), lambda c: M.drop(c, RX + 40, RY + 280 + 60 * ((p + .5) % 1), 70, (.6, .8, 1))])),
 A("cold", 1, 4, 10, lambda p: F(P(eyes="open", mouth="wavy", baton="down", left="front", sq=.93, x=X0 + 9 * math.sin(p * TAU * 4)),
      front=[lambda c: M.snowflake(c, RX, RY + 120 * p, 120), lambda c: M.snowflake(c, LX, RY + 160 + 120 * ((p + .5) % 1), 85)]), center=True),
 A("pop_it", 1, 4, 8, lambda p: F(P(eyes="happy", mouth="grin", baton="up" if p < .5 else "open", left="up", sq=1.05 - .07 * bump(p, .5, 1)),
      back=[lambda c: M.splat(c, X0 - 420, Y0 - 330, 120 * (1 - .4 * tri(p)), PINK, 1), lambda c: M.splat(c, X0 + 430, Y0 + 230, 105 * (1 - .4 * tri(p + .25)), BLUE, 2)]), center=True),
 A("party", 2, 2, 16, lambda p: F(P(eyes="star", mouth="laugh", baton="up", left="up", y=Y0 + hop(p * 2 % 1, .1, .8, 50), sq=1.05 - .07 * bump(p * 2 % 1, .8, 1)),
      back=confetti(p)), center=True),
 A("dizzy", 2, 2, 16, lambda p: F(P(eyes="spiral", mouth="wavy", baton="down", left="up", rot=.12 * math.sin(p * TAU), cheeks=.3),
      front=[lambda c, k=k: M.sparkle(c, X0 + 420 * math.cos(p * TAU + k * TAU / 3), Y0 - 520 + 90 * math.sin(p * TAU + k * TAU / 3), 70, (YELLOW, BLUE, PINK)[k]) for k in range(3)]), center=True),
 A("hurry", 1, 4, 8, lambda p: F(P(eyes="shock", mouth="wavy", baton="up", left="up", rot=.2, y=Y0 - 30 * abs(math.sin(p * TAU)), sq=1.0 - .04 * abs(math.cos(p * TAU))),
      back=[lambda c: B.speed(c, LX - 160 + 60 * ((p * 2) % 1), LX + 50 + 60 * ((p * 2) % 1), [Y0 - 140, Y0, Y0 + 140])],
      front=[lambda c: M.drop(c, RX - 80, RY + 40 + 40 * p, 90, (.6, .8, 1))])),
 A("parade", 2, 2, 16, lambda p: F(P(eyes="happy" if (p * 2) % 1 < .5 else "open", mouth="grin", baton="up" if (p * 2) % 1 < .5 else "side", left="up" if (p * 2) % 1 >= .5 else "down",
      rot=.08 * math.sin(p * TAU * 2), y=Y0 + hop((p * 2) % 1, 0, .5, 45)),
      front=[lambda c, j=j: M.note(c, RX - 40 + 20 * math.sin(((p + j / 2) % 1) * TAU), RY + 300 - 330 * ((p + j / 2) % 1), 80 + 20 * j, (VIOLET, PINK)[j]) for j in range(2)])),
 A("good_night", 4, 1, 16, lambda p: F(P(eyes="open" if p < .25 else ("happy" if p < .45 else "closed"), mouth="smile" if p < .45 else "small_o", baton="down", left="front", cheeks=.4,
      sq=1.0 - .03 * min(1, p * 2) + .02 * math.sin(p * TAU * 2)),
      back=[lambda c: M.moon(c, LX + 20, RY + 40 + 15 * math.sin(p * TAU), 120)],
      front=[lambda c: B.zzz(c, RX - 40, RY + 120 - 60 * ((p * 2) % 1), 80)] if p >= .45 else [])),
]
# frame 1 must read: shock (hat in the air), thanks (deep bow via phase shift), wink (wink), good_night opens awake -> still = smile + moon
assert len(SPECS) == 24

def layers(sp, p):
    f = sp["fn"](p)
    f["pl"] = dict(f["pl"]); f["pl"]["sq"] = f["pl"].get("sq", 1.0) * (1 + .018 * math.sin(p * TAU + .3))   # idle breath: no frozen / duplicate frames
    back = B.layer(lambda c: [g(c) for g in f["back"]])
    hero = B.layer(lambda c: M.plink(c, **f["pl"]))
    front = B.layer(lambda c: [g(c) for g in f["front"]])
    return back, hero, front

def _ubox(ims):
    bbs = [b for b in (im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox() for im in ims) if b]
    if not bbs: return None
    return (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))

def frames_of(sp):
    """window layout of the static set, ONE transform for the whole loop (no jitter): Plink keeps the full emoji
    height; all props move/shrink together into the square beside him"""
    L = [layers(sp, k / sp["n"]) for k in range(sp["n"])]
    hb = _ubox([l[1] for l in L]); pb = _ubox([l[0] for l in L] + [l[2] for l in L])
    side = max(hb[3] - hb[1], hb[2] - hb[0]) * 1.04 + 2 * BORDER; hc = (hb[0] + hb[2]) / 2
    if pb and not sp["center"]:
        pc = (pb[0] + pb[2]) / 2
        x0 = hb[0] - BORDER - 10 if pc > hc + 60 else (hb[2] + BORDER + 10 - side if pc < hc - 60 else hc - side / 2)
    else: x0 = hc - side / 2
    y1 = hb[3] + BORDER + 10; win = (x0, y1 - side, x0 + side, y1); pad = BORDER + 6
    k = 1.0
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
    body = R0 * 2.15 / sq                                         # QA metric: drip-body height share of the emoji (before margin)
    return [f.crop(box) for f in out], body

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
        sp = SPECS[i - 1]; big, body = frames_of(sp)
        small = [B.clean_alpha(scale(f, SIZE, MARGIN)) for f in big]
        kb = save_apng(small, os.path.join(out, f"{i:03d}.png"), sp["secs"], sp["loops"]) // 1024
        if pr["masters"] == 2:
            md = os.path.join(HERE, "masters", "standard"); os.makedirs(md, exist_ok=True)
            save_apng([scale(f, 360, 10) for f in big], os.path.join(md, f"{i:03d}.png"), sp["secs"], sp["loops"], max_kb=10 ** 6)
        elif pr["masters"] == "native":
            md = os.path.join(HERE, "masters", "max", f"{i:03d}"); os.makedirs(md, exist_ok=True)
            for k, f in enumerate(big): f.save(os.path.join(md, f"{k:04d}.png"), optimize=True)
        meta[f"{i:03d}"] = dict(name=sp["name"], frames=sp["n"], secs=sp["secs"], loops=sp["loops"], body_share=round(body * (SIZE - 2 * MARGIN) / SIZE, 3))
        print(i, sp["name"], f"{sp['n']}f {sp['secs']}s x{sp['loops']} {kb}KB body {meta[f'{i:03d}']['body_share']}", flush=True)
    if a.preset != "draft":
        os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
        json.dump({"preset": a.preset, "emoji": dict(sorted(meta.items()))}, open(lp, "w"), indent=1)
        if not a.ids:
            tab = B.render(B.X("tab", B.P(eyes="open", mouth="grin", left="none", baton="front"), crop=Y0 + 240))
            t = Image.new("RGBA", (96, 74), (0, 0, 0, 0)); sq = B.clean_alpha(B.fit_square(tab, 74, 2)); t.alpha_composite(sq, ((96 - sq.width) // 2, 0))
            t.save(os.path.join(HERE, "tab.png"), optimize=True); print("tab.png")
