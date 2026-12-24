"""LINE emoji set "Plink" (X14) - 40 emoji 180x180 + tab 96x74, transparent PNG.
Plink is drawn ONLY by the canonical cairo geometry in goods/line/plink/make_stickers.py (plink() = paintparade marketing/plink.py
sprite() = ip/plink_draw.py = index.html plinkDraw): drip body, rainbow gradient, ink #3a2340 outline, tilted drum hat with pixel plume,
paintbrush baton. Props and residents (Bun, Petal, Scoop, Finn, Dot, Tock = game drawMember look) come from the same library, so the
sticker set and the emoji set are one art style. No words: emoji sit inside text, so they carry a face or a symbol only.
Never the Grey (open mystery, canon): no grey look-alike on any emoji.
Emoji rule of thumb: one idea per emoji, big shapes, readable at 30-40 px inline -> Plink keeps the full emoji height, symbols are
pulled into the square around him (never shrink Plink for a prop), thick white die-cut border for light and dark chat.
Usage: python3 build.py --preset {draft|standard|max} [ids...]
  draft    = emoji/*.png only
  standard = emoji/ + tab.png + masters/standard (360x360, 2x)
  max      = + masters/max (native vector-render crop, lossless, ~900 px) for print / a bigger future spec / animated emoji
"""
import os, sys, math, argparse, json
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "plink"))
import make_stickers as M          # canonical Plink geometry + prop library + residents
INK = M.INK; PINK, RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET = M.PINK, M.RED, M.ORANGE, M.YELLOW, M.GREEN, M.BLUE, M.VIOLET
CW = CH = 1600; X0, Y0, R0 = 800, 860, 300        # Plink centre / radius on the work canvas
SIZE, MARGIN, BORDER = 180, 6, 16                  # store px, store margin, white border in working px (~3 px in the store file)

def P(**kw): return {"x": X0, "y": Y0, "R": R0, **kw}
def X(name, pl=None, back=None, front=None, center=False, crop=None, sym=None, win=1.04):
    return dict(name=name, pl=pl, back=back, front=front, center=center, crop=crop, sym=sym, win=win)

# ------------------------------------------------------------------ extra props (same flat style: ink outline, round caps)
def qmark(c, x, y, s, col=BLUE):
    def path():
        c.new_path(); c.arc(x, y - s * .45, s * .5, math.pi * 1.05, math.pi * 2.25)
        c.line_to(x, y + s * .25)
    for w, cc in ((s * .5, INK), (s * .3, col)):
        c.set_source_rgb(*cc); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); path(); c.stroke()
    c.arc(x, y + s * .78, s * .22, 0, 7); M.fill_ink(c, col, s * .1)

def cross(c, x, y, s, col=RED):
    for w, cc in ((s * .55, INK), (s * .33, col)):
        c.set_source_rgb(*cc); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x - s * .7, y - s * .7); c.line_to(x + s * .7, y + s * .7); c.stroke()
        c.move_to(x + s * .7, y - s * .7); c.line_to(x - s * .7, y + s * .7); c.stroke()

def zee(c, x, y, s, col=(.85, .85, 1)):
    for w, cc in ((s * .42, INK), (s * .22, col)):
        c.set_source_rgb(*cc); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(x - s * .5, y - s * .5); c.line_to(x + s * .5, y - s * .5); c.line_to(x - s * .5, y + s * .5); c.line_to(x + s * .5, y + s * .5); c.stroke()

def zzz(c, x, y, s): zee(c, x, y, s); zee(c, x + s * 1.1, y - s * 1.2, s * .7)

def hat(c, x, y, R, rot=.18):
    """Plink's drum-major hat alone (canon geometry from plink(): dark crown, yellow band + pom, pixel plume)"""
    c.save(); c.translate(x, y); c.rotate(rot)
    c.set_source_rgb(.29, .27, .38); M.rr(c, -R * .32, -R * .55, R * .64, R * .6, R * .08); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(R * .04); c.stroke()
    c.set_source_rgb(1, .82, .25); c.rectangle(-R * .32, -R * .05, R * .64, R * .1); c.fill(); c.arc(0, -R * .28, R * .08, 0, 7); c.fill()
    for i, col in enumerate(M.RAINBOW[1:]):
        c.set_source_rgb(*col); q = R * .12; c.rectangle(-q / 2 + (i - 2) * q * .35, -R * .55 - q * (i % 2 + 1) - q * .2 * i, q, q); c.fill()
    c.restore()

def baton(c, x, y, s, rot=-.7):
    """paintbrush baton (canon: brown handle, red paint tip) - big diagonal, with ink outline for emoji size"""
    c.save(); c.translate(x, y); c.rotate(rot); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*INK); c.set_line_width(s * .28); c.move_to(0, s); c.line_to(0, -s * .55); c.stroke()
    c.set_source_rgb(.55, .36, .2); c.set_line_width(s * .17); c.move_to(0, s); c.line_to(0, -s * .55); c.stroke()
    c.arc(0, -s * .78, s * .32, 0, 7); M.fill_ink(c, (1, .3, .37), s * .06)
    c.set_source_rgba(1, 1, 1, .85); c.arc(-s * .1, -s * .88, s * .08, 0, 7); c.fill()
    c.restore()

def rainbow_heart(c, x, y, s):
    M.heart_path(c, x, y, s); gr = cairo.LinearGradient(x - s, y - s, x + s, y + s)
    for i, col in enumerate(M.RAINBOW): gr.add_color_stop_rgb(i / 5, *col)
    c.set_source(gr); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(s * .1); c.stroke()
    c.set_source_rgba(1, 1, 1, .8); c.arc(x - s * .42, y - s * .38, s * .15, 0, 7); c.fill()

def pixel_cluster(c, x, y, s):
    for (dx, dy, k, r) in ((-.55, -.5, 1, .2), (.1, -.65, 3, -.1), (.6, -.2, 5, .25), (-.45, .2, 2, -.2), (.2, .3, 4, .1), (-.05, -.1, 0, 0)):
        M.pixel(c, x + dx * s, y + dy * s, s * .48, M.RAINBOW[k], r)

def drum(c, x, y, s):
    """parade drum (bright, Plink's colours - never the Grey's grey drum)"""
    h = s * 1.1; e = .32; top, bot = y - h / 2, y + h / 2
    def ell(cy):
        c.save(); c.translate(x, cy); c.scale(1, e); c.arc(0, 0, s, 0, 2 * math.pi); c.restore()
    c.new_path(); c.move_to(x - s, top); c.line_to(x - s, bot)
    c.save(); c.translate(x, bot); c.scale(1, e); c.arc_negative(0, 0, s, math.pi, 0); c.restore()
    c.line_to(x + s, top); c.close_path(); M.fill_ink(c, RED, s * .08)
    c.save(); c.new_path(); c.move_to(x - s, top); c.line_to(x - s, bot)
    c.save(); c.translate(x, bot); c.scale(1, e); c.arc_negative(0, 0, s, math.pi, 0); c.restore()
    c.line_to(x + s, top); c.close_path(); c.clip()
    c.set_source_rgb(*YELLOW); c.set_line_width(s * .11)
    for k in range(6):
        xa = x - s * 1.1 + k * s * .44; c.move_to(xa, top); c.line_to(xa + s * .44, bot + s * .3); c.move_to(xa + s * .44, top); c.line_to(xa, bot + s * .3)
    c.stroke(); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(s * .08); c.new_path(); c.move_to(x - s, top); c.line_to(x - s, bot)
    c.save(); c.translate(x, bot); c.scale(1, e); c.arc_negative(0, 0, s, math.pi, 0); c.restore(); c.line_to(x + s, top); c.stroke()
    c.new_path(); ell(top); M.fill_ink(c, (.97, .95, .9), s * .08)
    for side in (-1, 1):                               # drum sticks
        a0, a1 = (x + side * s * .15, top - s * .02), (x + side * s * .9, top - s * .85)
        c.set_source_rgb(*INK); c.set_line_width(s * .17); c.move_to(*a0); c.line_to(*a1); c.stroke()
        c.set_source_rgb(.55, .36, .2); c.set_line_width(s * .08); c.move_to(*a0); c.line_to(*a1); c.stroke()
        c.new_path(); c.arc(a0[0], a0[1], s * .12, 0, 7); M.fill_ink(c, (.97, .95, .9), s * .045)

def pixel_trail(c, x, y):
    """rainbow pixel trail behind a running Plink (3 rows of paint pixels, shrinking away from him)"""
    for row, k0 in ((-1, 0), (0, 2), (1, 4)):
        for j in range(3):
            sz = 95 - j * 22; M.pixel(c, x - j * 125, y + row * 125, sz, M.RAINBOW[(k0 + j) % 6], .15 * (j - 1))

def speed(c, x0, x1, ys, w=26):
    M.hlines(c, x0, x1, ys, w)

RX, RY = X0 + 470, Y0 - 480                         # symbol slot to Plink's upper right
LX = X0 - 470
SPECS = [
 # --- Plink faces (canon moods hype / shock / flat / glance / smile + sticker moods) ---
 X("smile", P(eyes="open", mouth="smile")),
 X("happy", P(eyes="happy", mouth="grin", left="up"), front=lambda c: (M.sparkle(c, RX, RY, 110), M.sparkle(c, LX, RY + 120, 75))),
 X("haha", P(eyes="happy", mouth="laugh", rot=-.08, sq=.96, left="front"), front=lambda c: (M.drop(c, RX - 60, RY + 40, 85), M.burst(c, X0, Y0 - 40, 440, 540, 5, 210, 330, 22))),
 X("love", P(eyes="heart", mouth="grin", left="up"), front=lambda c: (M.heart(c, RX, RY, 110, rot=.2), M.heart(c, LX, RY + 120, 70, rot=-.25))),
 X("sad", P(eyes="teary", mouth="sad", baton="down", left="front", ly=.06, rot=.06, cheeks=.6), front=lambda c: M.drop(c, RX - 20, RY + 40, 110)),
 X("cry", P(eyes="closed", mouth="sad", baton="down", left="down", sq=.95, cheeks=.6), front=lambda c: (M.drop(c, X0 - 150, Y0 + 70, 62), M.drop(c, X0 + 150, Y0 + 70, 62))),
 X("wow", P(eyes="star", mouth="o", left="up"), front=lambda c: (M.sparkle(c, RX, RY - 30, 115), M.sparkle(c, LX, RY + 60, 80))),
 X("shock", P(eyes="shock", mouth="o", left="up", baton="up", hat="fly", sq=.93), back=lambda c: M.burst(c, X0, Y0 - 60, 460, 560, 9, 190, 350, 26), center=True),
 X("question", P(eyes="open", mouth="small_o", lx=.09, ly=-.06, rot=.12, baton="down"), front=lambda c: qmark(c, RX + 20, RY + 20, 170)),
 X("hm", P(eyes="flat", mouth="flat", baton="down", cheeks=.2)),
 X("smug", P(eyes="glance", mouth="smirk", left="front"), front=lambda c: M.sparkle(c, RX, RY, 95)),
 X("sleepy", P(eyes="closed", mouth="small_o", baton="down", cheeks=.3), front=lambda c: zzz(c, RX - 60, RY + 60, 110)),
 X("wink", P(eyes="wink", mouth="tongue", left="up", rot=-.06, cheeks=.7), front=lambda c: M.heart(c, RX, RY, 80, rot=.25)),
 X("on_fire", P(eyes="determined", mouth="grin", left="up", baton="up"), back=lambda c: (M.flame(c, LX + 40, Y0 + 260, 130), M.flame(c, RX - 20, Y0 + 300, 110, RED))),
 X("tired", P(eyes="flat", mouth="wavy", baton="down", sq=.85, rot=-.05, cheeks=.2), front=lambda c: M.drop(c, RX - 40, RY + 60, 100, (.6, .8, 1))),
 X("cold", P(eyes="open", mouth="wavy", baton="down", left="front", sq=.93), front=lambda c: (M.snowflake(c, RX, RY, 130), M.snowflake(c, LX, RY + 140, 90)), center=True, win=1.1),
 X("thanks", P(eyes="happy", mouth="smile", rot=.1, sq=.95, baton="down", left="front", cheeks=.75), front=lambda c: M.heart(c, RX, RY + 40, 95, rot=.3)),
 X("ok", P(eyes="wink", mouth="grin", left="up"), front=lambda c: M.check(c, RX + 10, RY + 80, 130)),
 X("no", P(eyes="closed", mouth="flat", baton="down", left="front", cheeks=.2), front=lambda c: cross(c, RX, RY + 80, 140)),
 X("nervous", P(eyes="open", mouth="wavy", lx=.1, baton="down", left="front", sq=.97), front=lambda c: (M.drop(c, RX - 60, RY + 40, 100, (.6, .8, 1)), M.drop(c, RX + 40, RY + 280, 70, (.6, .8, 1)))),
 X("pop_it", P(eyes="happy", mouth="grin", baton="up", left="up", sq=1.05), back=lambda c: (M.splat(c, X0 - 420, Y0 - 330, 120, PINK, 1), M.splat(c, X0 + 430, Y0 + 230, 105, BLUE, 2)), center=True),
 X("dizzy", P(eyes="spiral", mouth="wavy", baton="down", left="up", rot=.1, hat="fly", cheeks=.3), front=lambda c: (M.sparkle(c, LX + 40, RY + 120, 80), M.sparkle(c, RX + 40, RY + 260, 65, BLUE)), center=True),
 X("peek", P(eyes="open", mouth="smile", lx=.09, ly=.03, rot=.12, left="none", baton="front"), crop=Y0 + 250),
 X("hi", P(eyes="open", mouth="grin", left="wave", rot=-.06)),
 X("hugs", P(eyes="closed", mouth="smile", left="open", baton="open", sq=1.02, cheeks=.75), front=lambda c: (M.heart(c, LX + 40, RY - 20, 70, rot=-.3), M.heart(c, RX - 40, RY - 40, 90, rot=.3)), center=True),
 X("party", P(eyes="star", mouth="laugh", baton="up", left="up", sq=1.05), back=lambda c: M.pixels(c, X0, Y0 - 200, 640, 9, 12, avoid=(X0 - 380, Y0 - 520, X0 + 380, Y0 + 360), s=(80, 120)), center=True, win=1.14),
 X("hurry", P(eyes="shock", mouth="wavy", baton="up", left="up", rot=.2), back=lambda c: speed(c, LX - 120, LX + 90, [Y0 - 140, Y0, Y0 + 140]), front=lambda c: M.drop(c, RX - 80, RY + 40, 90, (.6, .8, 1))),
 X("unstoppable", P(eyes="determined", mouth="grin", baton="up", left="down", rot=.18), back=lambda c: pixel_trail(c, X0 - 330, Y0 + 40), win=1.16),
 # --- symbols from Plink's world (no Plink) - residents = game drawMember look; never the Grey ---
 X("hat", sym=lambda c: hat(c, X0, Y0, 900, .18)),
 X("baton", sym=lambda c: baton(c, X0, Y0, 420, .7)),
 X("rainbow_heart", sym=lambda c: rainbow_heart(c, X0, Y0, 380)),
 X("pixels", sym=lambda c: pixel_cluster(c, X0, Y0, 420)),
 X("splat", sym=lambda c: M.splat(c, X0, Y0, 300, PINK, 5)),
 X("drum", sym=lambda c: drum(c, X0, Y0 + 100, 360)),
 X("bun", sym=lambda c: M.member(c, "Bun", X0, Y0, 380, "happy")),
 X("petal", sym=lambda c: M.member(c, "Petal", X0, Y0, 380)),
 X("scoop", sym=lambda c: M.member(c, "Scoop", X0, Y0, 380, "happy")),
 X("finn", sym=lambda c: M.member(c, "Finn", X0, Y0, 380)),
 X("dot", sym=lambda c: M.member(c, "Dot", X0, Y0, 380, "happy")),
 X("tock", sym=lambda c: M.member(c, "Tock", X0, Y0, 380)),
]

def layer(fn):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if fn: fn(c)
    return M.to_pil(s)

def _place(lay, win):
    """move (and if needed shrink) a symbol layer as one piece so it sits inside the emoji window `win`"""
    bb = lay.getbbox()
    if not bb: return lay
    wx0, wy0, wx1, wy1 = win; pad = BORDER + 6
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    k = min(1.0, (wx1 - wx0 - 2 * pad) / bw, (wy1 - wy0 - 2 * pad) / bh)
    im = lay.crop(bb)
    if k < 1: im = im.resize((max(1, int(bw * k)), max(1, int(bh * k))), Image.LANCZOS); bw, bh = im.size
    x = min(max(bb[0], wx0 + pad), wx1 - pad - bw); y = min(max(bb[1], wy0 + pad), wy1 - pad - bh)
    out = Image.new("RGBA", lay.size, (0, 0, 0, 0)); out.alpha_composite(im, (int(x), int(y))); return out

def render(sp, window=True):
    """Plink keeps the full emoji height; symbols are pulled into the square around him (never shrink Plink for a prop)"""
    if sp["sym"]: return M.outline(layer(sp["sym"]), BORDER)
    back, front = layer(sp["back"]), layer(sp["front"])
    pl = layer(lambda c: M.plink(c, **sp["pl"]))
    if sp["crop"]:                                          # peeking over the edge: cut under the mouth, little yellow bar (sticker #32 look)
        cut = sp["crop"]; full = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); full.alpha_composite(pl.crop((0, 0, CW, cut)))
        bb = full.getbbox(); ImageDraw.Draw(full).rounded_rectangle((bb[0] - 60, cut - 40, bb[2] + 60, cut + 4), radius=16, fill=(255, 210, 63, 255), outline=M.INK8 + (255,), width=12)
        pl = full
    if window:
        rb = pl.getbbox(); side = max(rb[3] - rb[1], rb[2] - rb[0]) * sp["win"] + 2 * BORDER
        sym = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); sym.alpha_composite(back); sym.alpha_composite(front); sb = sym.getbbox()
        rc = (rb[0] + rb[2]) / 2
        if not sb or sp["center"]: x0 = rc - side / 2
        else:
            sc_ = (sb[0] + sb[2]) / 2
            x0 = rb[0] - BORDER - 10 if sc_ > rc + 60 else (rb[2] + BORDER + 10 - side if sc_ < rc - 60 else rc - side / 2)
        y1 = rb[3] + BORDER + 10; win = (x0, y1 - side, x0 + side, y1)
        back, front = _place(back, win), _place(front, win)
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); img.alpha_composite(back); img.alpha_composite(pl); img.alpha_composite(front)
    return M.outline(img, BORDER)

def fit_square(big, size, margin):
    a = big.getchannel("A").point(lambda v: 255 if v > 8 else 0); bb = a.getbbox(); im = big.crop(bb)
    k = min((size - 2 * margin) / im.width, (size - 2 * margin) / im.height)
    im = im.convert("RGBa").resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert("RGBA")
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); out.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return out

def clean_alpha(im):
    """drop isolated faint pixels left by resampling (halo specks) - keeps every pixel touching the main shape"""
    arr = np.array(im); arr[arr[..., 3] < 10] = 0; im = Image.fromarray(arr)
    a = np.array(im.getchannel("A")); lab, n = ndimage.label(a > 0)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1)); keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 12])
        arr = np.array(im); arr[~keep] = 0; im = Image.fromarray(arr)
    return im

def body_share(sp, big, size=SIZE, margin=MARGIN):
    """QA metric: Plink drip-body height (R * 2.15 * squash, hat excluded) in final emoji px / emoji height"""
    if not sp["pl"]: return 0.0
    bb = big.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    k = min((size - 2 * margin) / (bb[2] - bb[0]), (size - 2 * margin) / (bb[3] - bb[1]))
    pl = sp["pl"]; h = pl["R"] * 2.15 * pl.get("sq", 1.0)
    if sp["crop"]: h = sp["crop"] - (pl["y"] - pl["R"] * 1.05)
    return h * k / size

PRESETS = {"draft": dict(masters=None), "standard": dict(masters=2), "max": dict(masters="native")}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    a = ap.parse_args(); pr = PRESETS[a.preset]
    assert len(SPECS) == 40, len(SPECS)
    out = os.path.join(HERE, "emoji"); os.makedirs(out, exist_ok=True)
    ids = a.ids or list(range(1, len(SPECS) + 1)); log = {}
    for i in ids:
        sp = SPECS[i - 1]; big = render(sp)
        clean_alpha(fit_square(big, SIZE, MARGIN)).save(os.path.join(out, f"{i:03d}.png"), optimize=True)
        if pr["masters"]:
            md = os.path.join(HERE, "masters", a.preset); os.makedirs(md, exist_ok=True)
            m = fit_square(big, 360, 12) if pr["masters"] == 2 else big.crop(big.getchannel("A").getbbox())
            m.save(os.path.join(md, f"{i:03d}.png"), optimize=True)
        log[f"{i:03d}"] = {"name": sp["name"], "body_share": round(body_share(sp, big), 3)}; print(i, sp["name"], log[f"{i:03d}"]["body_share"])
    if not a.ids and a.preset != "draft":
        tab = render(X("tab", P(eyes="open", mouth="grin", left="none", baton="front"), crop=Y0 + 240))
        t = Image.new("RGBA", (96, 74), (0, 0, 0, 0)); sq = clean_alpha(fit_square(tab, 74, 2)); t.alpha_composite(sq, ((96 - sq.width) // 2, 0))
        t.save(os.path.join(HERE, "tab.png"), optimize=True)
        os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
        json.dump({"preset": a.preset, "emoji": log}, open(os.path.join(HERE, "source", "emoji_list.json"), "w"), indent=1)
        print("tab.png")
