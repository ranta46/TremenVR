"""LINE emoji set "Ranta" (X13) - 40 emoji 180x180 + tab 96x74, transparent PNG.
Ranta is drawn ONLY by ranta_engine.draw_ranta / draw_hoshi (canon states, sc 1.25); props come from the sticker set's
prop library (goods/line/ranta/make_stickers.py) so both products share one art style. No words: emoji sit inside text,
so they carry a face or a symbol only (CANON: Ranta is silent).
Emoji rule of thumb: one idea per emoji, big shapes, readable at 30-40 px inline -> the whole Ranta fills the height,
one symbol beside him fills the square; thick white die-cut border so it reads on light and dark chat.
Usage: python3 build.py --preset {draft|standard|max} [ids...]
  draft    = emoji/*.png only
  standard = emoji/ + tab.png + masters/standard (360x360, 2x)
  max      = + masters/max (native working-canvas crop, lossless, ~1400 px) for print / a bigger future spec / animated emoji
"""
import os, sys, math, argparse, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "ranta"))
import make_stickers as M          # prop library + engine import (sets add_glow off)
E = M.E
INK, PINK, GOLD, BLUE, GREEN, ORANGE = M.INK, M.PINK, M.GOLD, M.BLUE, M.GREEN, M.ORANGE
CW, CH = 2400, 2000; FX, FY = 1200, 1600
SIZE, MARGIN, BORDER = 180, 6, 30          # store px, store margin, white border in working px (~3 px in the store file)

def R(**kw): return E.ranta(**{"x": FX, "y": FY, **kw})
def X(name, st=None, front=None, back=None, t=0.35, hoshi=None, center=False):
    return dict(name=name, st=st, front=front, back=back, t=t, hoshi=hoshi, center=center)

# ------------------------------------------------------------------ extra props (same style: round, ink outline, dot eyes)
def bang(d, x, y, s, col=(240, 90, 90)):
    d.rounded_rectangle((x - s * .22, y - s, x + s * .22, y + s * .35), radius=int(s * .2), fill=col + (255,), outline=INK + (255,), width=int(s * .12))
    d.ellipse((x - s * .24, y + s * .55, x + s * .24, y + s * 1.03), fill=col + (255,), outline=INK + (255,), width=int(s * .12))

def qmark(d, x, y, s, col=BLUE):
    w = int(s * .34)
    d.arc((x - s * .55, y - s, x + s * .55, y + s * .1), 180, 400, fill=INK + (255,), width=w + int(s * .2))
    d.line((x + s * .33, y - s * .1, x, y + s * .15, x, y + s * .4), fill=INK + (255,), width=w + int(s * .2), joint="curve")
    d.arc((x - s * .55, y - s, x + s * .55, y + s * .1), 180, 400, fill=col + (255,), width=w)
    d.line((x + s * .33, y - s * .1, x, y + s * .15, x, y + s * .4), fill=col + (255,), width=w, joint="curve")
    d.ellipse((x - s * .25, y + s * .62, x + s * .25, y + s * 1.1), fill=col + (255,), outline=INK + (255,), width=int(s * .1))

def dots(d, x, y, s):
    for k, r in enumerate((.2, .3, .42)):
        cx, cy = x - k * s * .7, y - k * s * .75
        d.ellipse((cx - s * r, cy - s * r, cx + s * r, cy + s * r), fill=(255, 255, 255, 255), outline=INK + (255,), width=int(s * .1))

def moon(d, x, y, s):
    m = Image.new("L", (int(s * 2.2), int(s * 2.2)), 0); md = ImageDraw.Draw(m); c = s * 1.1
    md.ellipse((c - s, c - s, c + s, c + s), fill=255); md.ellipse((c - s * .35, c - s * 1.15, c + s * 1.35, c + s * .6), fill=0)
    col = Image.new("RGBA", m.size, (255, 222, 120, 255)); lay = Image.new("RGBA", m.size, (0, 0, 0, 0)); lay.paste(col, (0, 0), m)
    edge = m.filter(__import__("PIL.ImageFilter", fromlist=["x"]).MaxFilter(int(s * .12) | 1))
    ink = Image.new("RGBA", m.size, (0, 0, 0, 0)); ink.paste(Image.new("RGBA", m.size, INK + (255,)), (0, 0), edge); ink.alpha_composite(lay)
    ld = ImageDraw.Draw(ink)
    ex, ey = c - s * .45, c + s * .05                                   # sleepy closed eye + smile on the crescent
    ld.arc((ex - s * .16, ey - s * .12, ex + s * .16, ey + s * .12), 20, 160, fill=INK + (255,), width=max(4, int(s * .07)))
    ld.arc((ex - s * .05, ey + s * .22, ex + s * .25, ey + s * .48), 20, 160, fill=INK + (255,), width=max(4, int(s * .07)))
    ld.ellipse((ex - s * .32, ey + s * .16, ex - s * .14, ey + s * .28), fill=(255, 150, 130, 255))
    d._image.alpha_composite(ink, (int(x - c), int(y - c)))

def sweat(d, x, y, s): M.drop(d, x, y, s, (150, 200, 255))

def motion_up(d, x, y0, s):
    for dx in (-s * .7, s * .7):
        d.line((x + dx, y0, x + dx, y0 + s * 1.2), fill=INK + (255,), width=int(s * .22))

def hoshi(img, x, y, R_, eyes=1.0, lit=1.0, rot=-0.1):
    E.draw_hoshi(img, 0, dict(x=x, y=y, R=R_, lit=lit, eyes=eyes, rot=rot))

RX = FX + 300; RY = FY - 720                     # symbol slot to Ranta's upper right (body edge ~ FX+140)
LX = FX - 300
SPECS = [
 # --- Ranta faces (full body = his whole face is the lantern) ---
 X("smile", R(mouth="smile")),
 X("happy", R(mouth="grin", flame=1.3), front=lambda d, i: (M.sparkle(d, RX + 20, RY, 75), M.sparkle(d, LX, RY + 120, 50))),
 X("haha", R(mouth="grin", blink=1.0, flame=1.3, squash=0.96), front=lambda d, i: (M.drop(d, RX, FY - 860, 55), M.lines_burst(d, FX, FY - 480, 330, 430, n=5, a0=210, a1=330, w=22))),
 X("love", R(mouth="smile", flame=1.15, looky=-0.2), front=lambda d, i: (M.heart(d, RX + 30, RY, 125, PINK, .2), M.heart(d, LX - 10, RY + 160, 75, PINK, -.25))),
 X("sad", R(mouth="sad", sad=1.0, flame=0.8, looky=0.4), front=lambda d, i: M.drop(d, RX, FY - 560, 80)),
 X("cry", R(mouth="sad", sad=1.0, flame=0.6, blink=1.0), front=lambda d, i: (M.drop(d, FX - 160, FY - 300, 70), M.drop(d, FX + 160, FY - 300, 70))),
 X("wow", R(mouth="o", flame=1.8, looky=-0.3), front=lambda d, i: (M.sparkle(d, RX + 20, RY - 40, 95), M.sparkle(d, LX - 20, RY + 60, 70))),
 X("surprised", R(mouth="o", flame=1.7, squash=0.9, lean=-0.1), front=lambda d, i: bang(d, RX + 40, RY + 60, 150)),
 X("question", R(mouth="line", lookx=0.3, looky=-0.5, lean=0.08), front=lambda d, i: qmark(d, RX + 40, RY + 40, 170)),
 X("hmm", R(mouth="line", lookx=-0.8, looky=-0.4), front=lambda d, i: dots(d, LX + 40, RY + 80, 120)),
 X("sleepy", R(mouth="smile", blink=1.0, flame=0.45), front=lambda d, i: M.zzz(d, RX - 20, RY + 120, 190)),
 X("shy", R(mouth="smile", looky=0.6, lookx=-0.4, flame=0.75), front=lambda d, i: (M.heart(d, RX + 20, RY + 80, 85, PINK, .2), M.lines_burst(d, FX, FY - 240, 210, 260, n=3, a0=-30, a1=30, w=14, col=PINK))),
 X("glow", R(mouth="grin", flame=1.6, glassb=1.05), front=lambda d, i: (M.sparkle(d, RX + 10, RY - 80, 80), M.sparkle(d, LX - 10, RY - 20, 60), M.sparkle(d, RX + 40, RY + 260, 45))),
 X("tired", R(mouth="line", blink=0.6, flame=0.32, squash=0.93), front=lambda d, i: sweat(d, RX - 40, FY - 600, 65)),
 X("cold", R(mouth="o", flame=0.7, squash=0.95), front=lambda d, i: (M.snowflake(d, RX + 20, RY + 40, 95), M.snowflake(d, LX - 10, RY + 220, 65))),
 X("thanks", R(mouth="smile", blink=1.0, squash=0.92, lean=0.25), front=lambda d, i: M.heart(d, RX + 70, RY + 120, 100, PINK, .3)),
 X("ok", R(mouth="grin", flame=1.2), front=lambda d, i: M.check(d, RX + 60, RY + 120, 150)),
 X("no", R(mouth="line", flame=0.9, lean=-0.05), front=lambda d, i: M.cross(d, RX + 60, RY + 120, 120)),
 X("nervous", R(mouth="smile", flame=0.85, lookx=0.6, squash=0.97), front=lambda d, i: (sweat(d, RX - 10, FY - 640, 75), sweat(d, RX + 90, FY - 470, 50))),
 X("yay", R(mouth="grin", flame=1.65, squash=1.1, blink=1.0), front=lambda d, i: (M.sparkle(d, RX, RY - 60, 80), M.sparkle(d, LX, RY - 20, 70), M.sparkle(d, RX + 30, RY + 250, 50), M.sparkle(d, LX - 20, RY + 280, 45)), center=True),
 X("shocked", R(mouth="o", flame=1.8, squash=0.84, lean=-0.2), front=lambda d, i: M.lines_burst(d, FX - 30, FY - 470, 360, 480, n=8, a0=190, a1=350, w=24)),
 X("peek", R(mouth="smile", lookx=0.6, looky=0.1, lean=0.2), t=0.35),
 # --- Ranta doing something ---
 X("hi", R(mouth="grin", lean=-0.35, looky=-0.1), front=lambda d, i: M.lines_burst(d, FX - 380, FY - 820, 70, 170, n=3, a0=190, a1=260, w=24)),
 X("go", R(mouth="grin", walking=True, walk=1.2, lean=0.3, flame=1.3), front=lambda d, i: M.speed_lines(d, LX - 120, LX + 60, [FY - 420, FY - 300, FY - 180], 26)),
 X("jump", R(mouth="grin", flame=1.5, squash=1.08, y=FY - 160, blink=1.0), front=lambda d, i: (M.lines_burst(d, FX, FY + 40, 230, 330, n=3, a0=145, a1=200, w=24), M.lines_burst(d, FX, FY + 40, 230, 330, n=3, a0=-20, a1=35, w=24)), center=True),
 X("for_you", R(mouth="smile", lean=0.4, lookx=0.7, flame=0.8), front=lambda d, i: (M.spark(d, RX + 90, RY + 140, 110), M.heart(d, RX + 120, FY - 150, 95, PINK, 0))),
 X("good_night", R(mouth="smile", blink=1.0, flame=0.55), back=lambda img, d: moon(d, LX - 140, RY - 60, 130)),
 X("with_hoshi", R(mouth="grin", lookx=0.6, looky=-0.5, flame=1.2), back=lambda img, d: hoshi(img, RX + 80, RY - 20, 150)),
 # --- symbols from Ranta's world (no Ranta) ---
 X("hoshi", hoshi=dict(eyes=1.0, lit=1.0, rot=-0.12)),
 X("hoshi_sleep", hoshi=dict(eyes=0.0, lit=0.75, rot=0.18), front=lambda d, i: M.zzz(d, FX + 330, FY - 1080, 150)),
 X("heart", front=lambda d, i: M.heart(d, FX, FY - 600, 330, PINK, 0)),
 X("share_spark", front=lambda d, i: (M.spark(d, FX, FY - 330, 330), M.sparkle(d, FX + 320, FY - 900, 70), M.sparkle(d, FX - 330, FY - 700, 50))),
 X("paper_lantern", front=lambda d, i: M.paper_lantern(d, FX, FY - 200, 22)),
 X("mug", front=lambda d, i: M.mug(d, FX - 60, FY - 200, 420)),
 X("cookie", front=lambda d, i: M.cookie(d, FX, FY - 600, 360)),
 X("gift", front=lambda d, i: M.gift(d, FX, FY - 200, 260)),
 X("cake", front=lambda d, i: M.cake(d, FX, FY - 200, 330)),
 X("snowflake", front=lambda d, i: M.snowflake(d, FX, FY - 600, 330)),
 X("moon", front=lambda d, i: moon(d, FX, FY - 600, 360)),
 X("sparkle", front=lambda d, i: (M.sparkle(d, FX - 60, FY - 560, 300), M.sparkle(d, FX + 280, FY - 900, 110))),
]

def _place(layer, win, avoid=None):
    """move (and if needed shrink) a symbol layer as one piece so it sits inside the emoji window `win`"""
    bb = layer.getbbox()
    if not bb: return layer
    wx0, wy0, wx1, wy1 = win; pad = BORDER + 6
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    k = min(1.0, (wx1 - wx0 - 2 * pad) / bw, (wy1 - wy0 - 2 * pad) / bh)
    im = layer.crop(bb)
    if k < 1: im = im.resize((max(1, int(bw * k)), max(1, int(bh * k))), Image.LANCZOS); bw, bh = im.size
    x = min(max(bb[0], wx0 + pad), wx1 - pad - bw); y = min(max(bb[1], wy0 + pad), wy1 - pad - bh)
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0)); out.alpha_composite(im, (int(x), int(y))); return out

def render(sp, window=True):
    """v1: Ranta keeps the full emoji height; symbols are pulled into the square around him (never shrink Ranta for a prop)"""
    back = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); front = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    if sp["back"]: sp["back"](back, ImageDraw.Draw(back))
    if sp["hoshi"]: hoshi(front, FX, FY - 600, 380, **sp["hoshi"])
    if sp["front"]: sp["front"](ImageDraw.Draw(front), front)
    rl = None
    if sp["st"]:
        rl = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); E.draw_ranta(rl, sp["t"], sp["st"], shadow=False)
        if sp["name"] == "peek":                             # peeking over the edge: cut under the eyes, little bronze bar
            cut = int(FY - 125 * 1.25); rl = rl.crop((0, 0, CW, cut)); full = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); full.alpha_composite(rl)
            ImageDraw.Draw(full).rounded_rectangle((FX - 230, cut - 40, FX + 230, cut + 4), radius=18, fill=(120, 78, 58, 255), outline=INK + (255,), width=12)
            rl = full
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    if rl is not None and window:
        rb = rl.getbbox(); side = max(rb[3] - rb[1], rb[2] - rb[0]) * 1.04 + 2 * BORDER
        sym = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); sym.alpha_composite(back); sym.alpha_composite(front); sb = sym.getbbox()
        rc = (rb[0] + rb[2]) / 2
        if not sb or sp.get("center"): x0 = rc - side / 2
        else:
            sc_ = (sb[0] + sb[2]) / 2
            x0 = rb[0] - BORDER - 10 if sc_ > rc + 60 else (rb[2] + BORDER + 10 - side if sc_ < rc - 60 else rc - side / 2)
        y1 = rb[3] + BORDER + 10; win = (x0, y1 - side, x0 + side, y1)
        back, front = _place(back, win), _place(front, win)
    img.alpha_composite(back)
    if rl is not None: img.alpha_composite(rl)
    img.alpha_composite(front)
    return M.outline(img, BORDER)

def fit_square(big, size, margin):
    a = big.getchannel("A").point(lambda v: 255 if v > 8 else 0); bb = a.getbbox(); im = big.crop(bb)
    k = min((size - 2 * margin) / im.width, (size - 2 * margin) / im.height)
    im = im.convert("RGBa").resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert("RGBA")
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); out.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return out

def clean_alpha(im):
    """drop isolated faint pixels left by resampling (halo specks) - keeps every pixel touching the main shape"""
    arr = np.array(im); arr[arr[..., 3] < 10] = 0; im = Image.fromarray(arr)     # Lanczos ringing: invisible 1-9 alpha fringe
    a = np.array(im.getchannel("A")); lab, n = ndimage.label(a > 0)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1)); keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= 12])
        arr = np.array(im); arr[~keep] = 0; im = Image.fromarray(arr)
    return im

PRESETS = {"draft": dict(masters=None), "standard": dict(masters=2), "max": dict(masters="native")}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    a = ap.parse_args(); pr = PRESETS[a.preset]
    out = os.path.join(HERE, "emoji"); os.makedirs(out, exist_ok=True)
    ids = a.ids or list(range(1, len(SPECS) + 1)); names = {}
    for i in ids:
        sp = SPECS[i - 1]; big = render(sp)
        clean_alpha(fit_square(big, SIZE, MARGIN)).save(os.path.join(out, f"{i:03d}.png"), optimize=True)
        if pr["masters"]:
            md = os.path.join(HERE, "masters", a.preset); os.makedirs(md, exist_ok=True)
            m = fit_square(big, 360, 12) if pr["masters"] == 2 else big.crop(big.getchannel("A").getbbox())
            m.save(os.path.join(md, f"{i:03d}.png"), optimize=True)
        names[f"{i:03d}"] = sp["name"]; print(i, sp["name"])
    if not a.ids and a.preset != "draft":
        tab = render(X("tab", R(mouth="smile", flame=1.1)))
        t = Image.new("RGBA", (96, 74), (0, 0, 0, 0)); sq = clean_alpha(fit_square(tab, 74, 2)); t.alpha_composite(sq, (11, 0))
        t.save(os.path.join(HERE, "tab.png"), optimize=True)
        os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
        json.dump({"preset": a.preset, "emoji": names}, open(os.path.join(HERE, "source", "emoji_list.json"), "w"), indent=1)
        print("tab.png")
