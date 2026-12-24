"""LINE emoji set "Gloamrun: Rook & the Hush" (X15) - 40 emoji 180x180 + tab 96x74, transparent PNG.
Rook and the Hush come ONLY from the canonical film engine TheHush/film_kit/gloamrun_engine.py (draw_rook / draw_hush /
draw_longback = the exact calls the films use; geometry, colours and the 12 poses untouched) through the sticker pipeline
goods/line/gloamrun/make_stickers.py (Stage, bust, hush_img, prop library), so stickers and emoji are one look.
No words: emoji sit inside text, so they carry a face or a symbol only ("?" / "!" are marks, not words).
Canon kept: Rook's signal-lamp eye (1.0 normal, 1.6 danger/bright, 0.35 only when hiding in the dark), the honest key (spins fast
= scared, #019/#020), the Hush never speaks and points only in one emoji (#031), Hush is never attacked.
Emoji rule of thumb: one idea per emoji, readable at 30-40 px inline -> head-and-shoulders busts (the face is the message),
props tucked around the hat, thick white die-cut border (dark chat + white chat).
Usage: python3 build.py --preset {draft|standard|max} [ids...]
  draft    = emoji/*.png only
  standard = emoji/ + tab.png + masters/standard (360x360, 2x)
  max      = + masters/max (die-cut working render, ~900 px, lossless) for print / a bigger future spec / animated emoji
Needs the TheHush repo cloned next to TremenVR.
"""
import os, sys, math, json, argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "gloamrun"))
import make_stickers as M          # canonical engine import + Stage/bust/hush_img + props
G = M.G
INK, BRASS, PALE, SIGNAL, COAT, TIE, WHITE = M.INK, M.BRASS, M.PALE, M.SIGNAL, M.COAT, M.TIE, M.WHITE
WHISPER, NIGHTBLUE = M.WHISPER, M.NIGHTBLUE
SIZE, MARGIN = 180, 6
WORK = 860                          # art is normalised to this max side before the die-cut
BORDER = 17                         # white border in working px (~3.4 px in the store file)

# ------------------------------------------------------------------ art helpers
def keep_main(img, frac=0.03):
    """drop small pieces cut off by a bust crop (e.g. a sliver of the key ring)"""
    a = np.array(img); lab, n = ndimage.label(a[..., 3] > 8)
    if n > 1:
        sz = ndimage.sum(a[..., 3] > 8, lab, range(1, n + 1)); big = sz.max()
        for k, v in enumerate(sz, 1):
            if v < big * frac: a[lab == k] = 0
    return M.trim(Image.fromarray(a))

def B(pose="idle", props=None, cut=-150, face=1, **kw):
    """head + shoulders bust (Stage sc 4); props in Rook-local units, drawn after the crop so they never get cut"""
    st = M.Stage(sc=4.0); st.rook(face=face, pose=pose, **kw)
    y = int(st.P(0, cut)[1]); a = np.array(st.img); a[y:, :, 3] = 0
    body = keep_main(Image.fromarray(a))
    st.img = Image.new("RGBA", st.img.size, (0, 0, 0, 0)); st.img.alpha_composite(Image.fromarray(a)); st.d = ImageDraw.Draw(st.img)
    st.img = keep_main_im(st.img)
    st.d = ImageDraw.Draw(st.img)
    if props: props(st)
    return M.trim(st.img), body.height

def keep_main_im(img):
    """keep_main without trimming (positions stay valid for props)"""
    a = np.array(img); lab, n = ndimage.label(a[..., 3] > 8)
    if n > 1:
        sz = ndimage.sum(a[..., 3] > 8, lab, range(1, n + 1)); big = sz.max()
        for k, v in enumerate(sz, 1):
            if v < big * 0.03: a[lab == k] = 0
    return Image.fromarray(a)

def F(pose="idle", props=None, face=1, **kw):
    """full body (Stage sc 3)"""
    st = M.Stage(sc=3.0); st.rook(face=face, pose=pose, **kw); h = M.trim(st.img).height
    if props: props(st)
    return M.trim(st.img), h

def mark(st, ch, x, y, size, col):
    M.words_on(st.img, ch, st.P(x, y), size * st.sc, col); st.d = ImageDraw.Draw(st.img)

def check(st, x, y, s, col=(120, 220, 120)):
    pts = [st.P(x - s, y), st.P(x - s * .3, y + s * .7), st.P(x + s, y - s * .8)]
    st.d.line(pts, fill=INK + (255,), width=st.lw(14), joint="curve")
    st.d.line(pts, fill=col + (255,), width=st.lw(8), joint="curve")

def cross(st, x, y, s, col=SIGNAL):
    for (a, b) in (((x - s, y - s), (x + s, y + s)), ((x + s, y - s), (x - s, y + s))):
        st.d.line((*st.P(*a), *st.P(*b)), fill=INK + (255,), width=st.lw(14))
    for (a, b) in (((x - s, y - s), (x + s, y + s)), ((x + s, y - s), (x - s, y + s))):
        st.d.line((*st.P(*a), *st.P(*b)), fill=col + (255,), width=st.lw(8))

def lamp_rays(st, face=1):
    """bright signal lamp (eye 1.6): short red rays around the right (lamp) eye"""
    M.lines_burst(st, 46 * face, -232, 60, 96, n=5, a0=-150, a1=-30, col=SIGNAL, w=6)

# ------------------------------------------------------------------ symbols (canon colours, flat ink style)
def sym_canvas(w=1000, h=1000):
    st = M.Stage(sc=1.0, w=w, h=h, fx=w // 2, fy=h // 2); return st

def key_sym():
    """the honest key alone (same build as the engine: brass shaft + two brass loops), spinning-fast arcs"""
    st = sym_canvas(); d = st.d; c = 500
    d.rectangle((c - 60, c - 30, c + 260, c + 30), fill=BRASS + (255,), outline=INK + (255,), width=12)
    for sd in (-1, 1):
        cx, cy = c - 150, c + sd * 120; r = 125
        d.ellipse((cx - r * .8 - 14, cy - r - 14, cx + r * .8 + 14, cy + r + 14), outline=INK + (255,), width=62)
        d.ellipse((cx - r * .8, cy - r, cx + r * .8, cy + r), outline=BRASS + (255,), width=36)
    d.rectangle((c + 230, c - 50, c + 300, c + 50), fill=BRASS + (255,), outline=INK + (255,), width=12)
    for r, a0 in ((330, 200), (390, 20)):
        for k in range(2):
            d.arc((c - 40 - r, c - r, c - 40 + r, c + r), a0 + k * 180, a0 + k * 180 + 60, fill=BRASS + (255,), width=26)
    return M.trim(st.img)

def lamp_sym():
    """Rook's right eye = red signal lamp in a steel ring"""
    st = sym_canvas(); d = st.d; c = 500
    M.lines_burst(st, 0, 0, 300, 430, n=10, a0=0, a1=324, col=SIGNAL, w=26)
    d.ellipse((c - 250, c - 250, c + 250, c + 250), fill=(120, 128, 140, 255), outline=INK + (255,), width=18)
    d.ellipse((c - 175, c - 175, c + 175, c + 175), fill=(235, 50, 40, 255), outline=INK + (255,), width=12)
    d.ellipse((c - 95, c - 95, c + 95, c + 95), fill=(255, 120, 90, 255))
    d.ellipse((c - 110, c - 130, c - 40, c - 60), fill=(255, 235, 225, 255))
    return M.trim(st.img)

def train_sym():
    """the last train: the canonical locomotive from the film engine (draw_train, cars=0), headlamp glow off"""
    img = Image.new("RGBA", (G.W, G.H), (0, 0, 0, 0)); G.draw_train(img, 0.0, G.train(x=1600, cars=0, lamp=0.0, smoke=0.0), 0.0)
    return M.trim(img)

def ticket_sym():
    st = sym_canvas(); M.ticket(st, 0, 0, 5.5, -0.25); return M.trim(st.img)

def moon_sym():
    st = sym_canvas(); M.moon(st, 0, 0, 300)
    M.sparkle(st, 230, -260, 70, PALE); M.sparkle(st, 300, 120, 45, PALE); return M.trim(st.img)

def sun_sym():
    st = sym_canvas(); M.sun(st, 0, 150, 260); return M.trim(st.img)

def heart_sym():
    st = sym_canvas(); M.heart(st, 0, 0, 330, TIE); M.sparkle(st, 300, -260, 60); return M.trim(st.img)

def longback_sym():
    img = Image.new("RGBA", (G.W, G.H), (0, 0, 0, 0)); G.draw_longback(img, 0.4, 1600, 600, sc=0.55)
    return M.trim(img)

def hush_and_rook():
    return M.hush_and_rook()

R0 = 1     # face
# (name, builder) - builder returns (art, rook_height_px or 0)
SPECS = [
 # --- Rook faces (busts: the face is the message) ---
 ("smile",     lambda: B("idle", look=0.25, beak=0.3)),
 ("haha",      lambda: B("idle", look=0.2, beak=1.0, blink=1.0, props=lambda s: (M.sparkle(s, 140, -335, 26), M.sparkle(s, 150, -265, 17)))),
 ("love",      lambda: B("idle", look=0.3, beak=0.4, blink=1.0, props=lambda s: (M.heart(s, 138, -335, 30), M.heart(s, 150, -270, 18)))),
 ("wow",       lambda: B("idle", look=0.1, beak=0.9, eye=1.5, props=lambda s: M.lines_burst(s, 0, -262, 100, 140, a0=-170, a1=-10))),
 ("shock",     lambda: B("idle", look=-0.2, beak=0.9, eye=1.6, props=lambda s: mark(s, "!!", 135, -320, 70, SIGNAL))),
 ("question",  lambda: B("idle", look=-0.3, tilt=-0.25, props=lambda s: mark(s, "?", 140, -320, 90, BRASS))),
 ("hmm",       lambda: B("idle", look=0.7, tilt=0.2, beak=0.0)),
 ("sad",       lambda: B("sad", look=-0.2, eye=0.6, props=lambda s: M.drops(s, 95, -320, n=1))),
 ("cry",       lambda: B("sad", blink=1.0, eye=0.6, props=lambda s: (M.drops(s, 70, -215, 0.9, n=1), M.drops(s, -45, -215, 0.9, n=1)))),
 ("sleepy",    lambda: B("idle", blink=1.0, eye=0.35, props=lambda s: M.zz(s, 95, -330, 0.75))),
 ("shh",       lambda: B("shh", look=0.15, eye=1.1)),
 ("hi",        lambda: B("wave", look=0.2, beak=0.6)),
 ("ok",        lambda: B("idle", look=0.3, beak=0.5, props=lambda s: check(s, 135, -320, 34))),
 ("no",        lambda: B("idle", look=-0.6, beak=0.3, tilt=-0.1, props=lambda s: cross(s, 140, -320, 24))),
 ("thanks",    lambda: B("down", look=0.4, blink=1.0, props=lambda s: M.heart(s, 135, -325, 30))),
 ("hmph",      lambda: B("idle", face=-1, look=-0.8, tilt=-0.2)),          # canon "Hmph. Too slow." (beak up, face turned away)
 ("dont_move", lambda: B("idle", look=-0.2, eye=0.35, props=lambda s: M.drops(s, 95, -330, 0.9))),
 ("lights_on", lambda: B("idle", look=0.4, beak=0.5, eye=1.6, props=lambda s: lamp_rays(s))),
 ("tired",     lambda: B("down", look=0.2, eye=0.35, blink=0.6, props=lambda s: M.drops(s, 100, -320, 0.9, n=1))),
 ("christmas", lambda: B("idle", look=0.2, beak=0.7, props=lambda s: (M.star(s, 138, -335, 30), M.star(s, 152, -268, 18, PALE)))),
 ("morning",   lambda: B("idle", look=0.2, beak=0.6, props=lambda s: M.sun(s, 140, -300, 34))),
 ("night",     lambda: B("down", blink=1.0, eye=0.3, props=lambda s: M.moon(s, 130, -320, 30))),
 # --- Rook actions (full body) ---
 ("nervous_key", lambda: F("idle", look=0.4, beak=0.6, eye=1.3, props=lambda s: (M.key_whirl(s), M.drops(s, 90, -335, 0.8)))),
 ("not_a_word",  lambda: F("down", look=0.9, beak=0.2, eye=0.8, props=lambda s: M.key_whirl(s))),
 ("full_steam",  lambda: F("pull", look=0.6, beak=0.8, eye=1.4, props=lambda s: M.speed_lines(s, -200, -100, (-210, -150, -90)))),
 ("run",         lambda: F("ahead", look=0.8, beak=0.9, eye=1.6, lean=0.15, props=lambda s: M.speed_lines(s, -220, -110, (-230, -160, -90)))),
 ("yay",         lambda: F("celebrate", look=0.2, beak=0.8, props=lambda s: (M.sparkle(s, -130, -300, 26), M.sparkle(s, 130, -330, 20)))),
 ("this_way",    lambda: F("point", look=0.6, beak=0.5)),
 # --- the Hush (never speaks; points only in #031) ---
 ("hush",        lambda: (M.hush_img("shh", fade=0.05), 0)),
 ("hush_peek",   lambda: (M.hush_img("none", peek=-25, fade=1.0), 0)),
 ("hush_point",  lambda: (M.hush_img("point", fade=0.05), 0)),
 ("hush_stare",  lambda: (M.hush_img("none", fade=0.05), 0)),
 ("hiding",      lambda: (hush_and_rook(), 0)),
 # --- symbols from the world of the last train ---
 ("honest_key",  lambda: (key_sym(), 0)),
 ("signal_lamp", lambda: (lamp_sym(), 0)),
 ("train",       lambda: (train_sym(), 0)),
 ("ticket",      lambda: (ticket_sym(), 0)),
 ("moon",        lambda: (moon_sym(), 0)),
 ("sunrise",     lambda: (sun_sym(), 0)),
 ("heart",       lambda: (heart_sym(), 0)),
]
assert len(SPECS) == 40, len(SPECS)

# ------------------------------------------------------------------ die-cut + export
def die_cut(art):
    k = WORK / max(art.size); art = M.scale(art, k)
    b = BORDER; pad = 4 * b + 8                 # room for the closing (2 x dilation) so the canvas edge never erodes the border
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
    return M.trim(out), k

def export(img, w=SIZE, h=SIZE, margin=MARGIN):
    k = min((w - 2 * margin) / img.width, (h - 2 * margin) / img.height)
    s = M.scale(img, k); out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(s, ((w - s.width) // 2, (h - s.height) // 2))
    a = np.array(out); a[a[..., 3] < 3] = 0
    far = ~ndimage.binary_dilation(a[..., 3] >= 230, iterations=2); a[far & (a[..., 3] < 230)] = 0   # soft tail of the rim > 2 px out = specks
    lab, nl = ndimage.label(a[..., 3] > 0)
    if nl > 1:
        sz = ndimage.sum(a[..., 3] > 0, lab, range(1, nl + 1))
        for j, v in enumerate(sz, 1):
            if v < 20: a[lab == j] = 0
    return Image.fromarray(a), k

def build(ids=None, preset="standard"):
    out = os.path.join(HERE, "emoji"); os.makedirs(out, exist_ok=True)
    log = {}
    for i, (name, fn) in enumerate(SPECS, 1):
        if ids and str(i) not in ids and name not in ids: continue
        art, rh = fn(); dc, k1 = die_cut(art)
        e, k2 = export(dc); e.save(os.path.join(out, f"{i:03d}.png"), optimize=True)
        share = round(rh * k1 * k2 / SIZE, 3) if rh else 0
        log[f"{i:03d}"] = {"name": name, "rook_share": share}
        if preset in ("standard", "max"):
            md = os.path.join(HERE, "masters", "standard"); os.makedirs(md, exist_ok=True)
            export(dc, 360, 360, 12)[0].save(os.path.join(md, f"{i:03d}.png"), optimize=True)
        if preset == "max":
            md = os.path.join(HERE, "masters", "max"); os.makedirs(md, exist_ok=True)
            dc.save(os.path.join(md, f"{i:03d}.png"), optimize=True)
        print(f"{i:03d} {name:12s} rook share {share}")
    if not ids and preset != "draft":
        tab, _ = die_cut(B("idle", look=0.25, eye=1.2, beak=0.3, cut=-215)[0])
        export(tab, 96, 74, 2)[0].save(os.path.join(HERE, "tab.png"), optimize=True)
    if not ids:
        json.dump({"emoji": log}, open(os.path.join(HERE, "source", "emoji_list.json"), "w"), indent=1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=["draft", "standard", "max"]); ap.add_argument("ids", nargs="*")
    a = ap.parse_args(); os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
    build(a.ids, a.preset)
