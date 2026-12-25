"""Gloamrun LINE MESSAGE stickers "Rook & the Hush" (X34, メッセージスタンプ) - 24 base images with a blank card where the
BUYER types the words.

LINE message-sticker spec (creator.line.me/ja/guideline/messagesticker/, read 2026-12-25 for X32, same day):
  set 8/16/24, base image max 370x320 PNG (transparent, RGB, >= 72 dpi, even sizes, <= 1 MB), main 240x240, tab 96x74,
  NO text in the base image: the creator draws ONE text box per sticker in LINE's style tool (1-100 chars, auto wrap/shrink).
  Margins are added by LINE; we still keep ~10 px.

Rook = ONLY the canonical TheHush/film_kit/gloamrun_engine.py draw_rook (through the X6 sticker module goods/line/gloamrun/
make_stickers.py: same Stage, poses, props, white die-cut look; soft glows off). Cards are Gloamrun night-railway paper:
  ticket   = the last train's ticket (brass paper, punched hole, perforation)          (X6 ticket prop, grown up)
  sign     = station name board on two posts (pale enamel blue, COAT frame)
  timetable= departure board paper with a COAT header strip and a tiny train
  lantern  = warm lamp-lit card with brass corner rivets
  night    = pale night card with tiny stars along the edge
  note     = conductor's note, folded corner
Rook presents the card (R = Rook left, L = Rook right) or peeks over it (P = bust behind the card).
CANON: only Rook talks; the Hush never speaks, so the Hush never holds or "says" a card - it appears in ONE sticker only, as a
shadow peeking behind Rook's card (the buyer's words stay Rook's). The honest key spins fast = scared (never a lie).

Text box per sticker = largest clean card-fill rectangle measured on the final pixels -> text_areas.json + contact_sheet_guide.png
for the owner to copy into the LINE style tool on launch day. previews/ = sample words (QA / store screenshots only).

Usage: python3 build.py [--preset draft|standard|max] [ids...]
  draft    = store PNGs + text_areas.json + previews
  standard = + masters/standard 740x640
  max      = + masters/max 1480x1280 (Rook re-rendered from the engine at 2x)
Needs the TheHush repo cloned next to TremenVR.
"""
import os, sys, math, json, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "gloamrun"))      # X6 module: canonical Rook/Hush + props
import make_stickers as M
G = M.G
INK, BRASS, PALE, SIGNAL, COAT, TIE = G.INK, G.BRASS, G.PALE, G.SIGNAL, G.COAT, G.TIE
INK8 = tuple(INK)
FONT = G.FONT_BLACK
FILLS = dict(ticket=(250, 232, 178), paper=(252, 246, 232), enamel=(226, 236, 250), warm=(255, 241, 212),
             night=(234, 233, 248), mint=(228, 244, 238), rose=(253, 234, 236))
MW, MH = 740, 640
TOP = 24            # master px around the art before normalize
LW = 8              # card outline (master px)
SS = 3              # supersampling for the PIL-drawn cards

# ------------------------------------------------------------------ cards (PIL at SS x, downsampled = anti-aliased)
def card_img(w, h, fill, style, s=1):
    """card of w x h master px at master scale s -> RGBA (w*s, h*s). Decorations only near the edges (text area stays clean)."""
    k = SS * s; W, H = int(w * k), int(h * k); pad = int(60 * k)
    im = Image.new("RGBA", (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H; lw = int(LW * k); F = fill + (255,); I = INK + (255,)
    if style == "ticket":
        n = int(40 * k)
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(18 * k), fill=F, outline=I, width=lw)
        st = int(22 * k)                                        # perforation along the top
        for x in range(x0 + int(40 * k), x1 - int(30 * k), st):
            d.ellipse((x, y0 + int(20 * k), x + int(7 * k), y0 + int(27 * k)), fill=I)
        r = int(12 * k); hx, hy = x1 - int(40 * k), y1 - int(36 * k)  # punched hole
        d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(0, 0, 0, 0), outline=I, width=int(5 * k))
    elif style == "sign":
        pw = int(18 * k)
        for px in (x0 + int(70 * k), x1 - int(70 * k) - pw):  # posts below
            d.rectangle((px, y1 - int(20 * k), px + pw, y1 + int(48 * k)), fill=COAT + (255,), outline=I, width=int(5 * k))
        d.rounded_rectangle((x0, y0, x1, y1 - int(14 * k)), radius=int(22 * k), fill=COAT + (255,), outline=I, width=lw)
        b = int(16 * k)
        d.rounded_rectangle((x0 + b, y0 + b, x1 - b, y1 - int(14 * k) - b), radius=int(12 * k), fill=F, outline=I, width=int(4 * k))
    elif style == "timetable":
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(20 * k), fill=F, outline=I, width=lw)
        hh = int(46 * k)
        d.rounded_rectangle((x0, y0, x1, y0 + hh), radius=int(20 * k), fill=COAT + (255,), outline=I, width=lw)
        d.rectangle((x0 + lw, y0 + hh - int(22 * k), x1 - lw, y0 + hh - lw // 2), fill=COAT + (255,))
        d.line((x0, y0 + hh, x1, y0 + hh), fill=I, width=lw)
        tx, ty = x0 + int(34 * k), y0 + int(12 * k); u = int(9 * k)   # tiny train in the header
        for j in range(3):
            d.rounded_rectangle((tx + j * 3 * u, ty, tx + j * 3 * u + int(2.6 * u), ty + 2 * u), radius=int(u * .4), fill=BRASS + (255,))
        for x in range(x0 + int(150 * k), x1 - int(30 * k), int(26 * k)):   # board lamps
            d.ellipse((x, y0 + int(17 * k), x + int(11 * k), y0 + int(28 * k)), fill=PALE + (255,))
    elif style == "lantern":
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(30 * k), fill=F, outline=I, width=lw)
        r = int(10 * k)
        for cx, cy in ((x0 + int(28 * k), y0 + int(28 * k)), (x1 - int(28 * k), y0 + int(28 * k)),
                       (x0 + int(28 * k), y1 - int(28 * k)), (x1 - int(28 * k), y1 - int(28 * k))):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BRASS + (255,), outline=I, width=int(4 * k))
    elif style == "night":
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(40 * k), fill=F, outline=I, width=lw)
        rng = np.random.default_rng(w * 7 + h)
        per = 2 * (W + H); n = max(8, int(per / (70 * k)))
        for i in range(n):                                      # little stars just inside the edge
            t = (i + .5) / n * per
            if t < W: x, y = x0 + t, y0 + 26 * k
            elif t < W + H: x, y = x1 - 26 * k, y0 + (t - W)
            elif t < 2 * W + H: x, y = x1 - (t - W - H), y1 - 26 * k
            else: x, y = x0 + 26 * k, y1 - (t - 2 * W - H)
            if min(abs(x - x0), abs(x - x1)) < 50 * k and min(abs(y - y0), abs(y - y1)) < 50 * k: continue
            rr = (6 + 4 * rng.random()) * k; pts = []
            for q in range(8):
                a = math.pi * q / 4; ro = rr if q % 2 == 0 else rr * .32
                pts.append((x + ro * math.cos(a), y + ro * math.sin(a)))
            d.polygon(pts, fill=(BRASS if i % 3 else PALE) + (255,))
    else:                                                       # note: folded corner bottom-right
        kk = int(56 * k)
        pts = [(x0, y0), (x1, y0), (x1, y1 - kk), (x1 - kk, y1), (x0, y1)]
        d.polygon(pts, fill=F); d.line(pts + [pts[0]], fill=I, width=lw, joint="curve")
        f2 = tuple(int(v * .86) for v in fill) + (255,)
        tri = [(x1, y1 - kk), (x1 - kk + int(8 * k), y1 - kk + int(8 * k)), (x1 - kk, y1)]
        d.polygon(tri, fill=f2); d.line(tri + [tri[0]], fill=I, width=int(LW * .8 * k), joint="curve")
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    return im, pad // SS

# ------------------------------------------------------------------ layouts (master canvas 740x640, store = /2)
LAYOUTS = {
 "R": dict(card=(282, 66, 718, 524), side="left"),      # Rook left, presenting the card on the right
 "L": dict(card=(22, 66, 458, 524), side="right"),      # Rook right, card left
 "P": dict(card=(36, 318, 704, 612), side="peek"),      # Rook bust peeks over a wide card
 "W": dict(card=(24, 290, 490, 604), side="right_low"), # wide-ish low card left, Rook right taller (big Rook)
 "M": dict(card=(70, 430, 670, 612), side="peek"),
}

def rook_art(sp, s):
    """the Rook (+ props) image from the canonical engine, rendered at stage scale 3*s (bust 4*s)"""
    kw = dict(sp["rk"]); props = sp.get("props")
    if sp["layout"] in ("P", "M"):
        return M.bust(sp.get("pose", "idle"), props=props, cut=sp.get("cut", -150), **kw) if s == 1 else _hi(M.bust, sp, s)
    return M.R(sp.get("pose", "idle"), props=props, **kw) if s == 1 else _hi(M.R, sp, s)

def _hi(fn, sp, s):
    """re-render at s x (Stage sc multiplied) for the max master"""
    old = M.Stage.__init__
    def init(self, sc=3.0, w=2400, h=2000, fx=1200, fy=1800): old(self, sc * s, w * s, h * s, fx * s, fy * s)
    M.Stage.__init__ = init
    try:
        kw = dict(sp["rk"])
        if fn is M.bust: return M.bust(sp.get("pose", "idle"), props=sp.get("props"), cut=sp.get("cut", -150), **kw)
        return M.R(sp.get("pose", "idle"), props=sp.get("props"), **kw)
    finally:
        M.Stage.__init__ = old

def scale(img, k): return M.scale(img, k)

def compose(sp, s=1):
    """master canvas (MW*s x MH*s): card + Rook (+ the Hush shadow for the one 'hush' sticker). returns RGBA, card box (1x px)"""
    L = LAYOUTS[sp["layout"]]; cb = L["card"]; fill = FILLS[sp["fill"]]
    PADM = 160; o = PADM * s                                          # working canvas padded: props/Hush over the top get a full die-cut
    out = Image.new("RGBA", ((MW + 2 * PADM) * s, (MH + 2 * PADM) * s), (0, 0, 0, 0))
    ci, cpad = card_img(cb[2] - cb[0], cb[3] - cb[1], fill, sp["style"], s)
    art = rook_art(sp, s)
    if L["side"] in ("left", "right", "right_low"):
        h = (MH - 2 * TOP) * s * sp.get("k", 1.0); k = h / art.height
        ov = sp.get("ov", 70); maxw = (cb[0] + ov if L["side"] == "left" else MW - cb[2] + ov) * s   # Rook may overlap the card edge by 110 px (wings/arm)
        k = min(k, maxw / art.width); a = scale(art, k)
        ay = MH * s - TOP * s - a.height
        ax = TOP * s if L["side"] == "left" else MW * s - TOP * s - a.width
        if sp.get("hush"):
            hs = M.hush_img("none", peek=-25, fade=1.0, sc=2.4 * s); hs = scale(hs, (250 * s) / hs.width)   # the Hush peeks over the card top
            out.alpha_composite(hs, (o + int(cb[2] * s - hs.width - 20 * s), o + int(cb[1] * s - hs.height * .55)))
        out.alpha_composite(ci, (o + int((cb[0] - cpad) * s), o + int((cb[1] - cpad) * s)))
        out.alpha_composite(a, (o + int(ax), o + int(ay)))
    else:
        top_room = (cb[1] + 60 - TOP) * s
        ref = rook_art(dict(sp, props=None), s).height                    # scale by Rook alone: props never shrink him
        k = min(top_room / (ref * .62), (MW - 2 * TOP) * s / art.width); a = scale(art, k)
        ax = (MW * s - a.width) // 2 + int(sp.get("dx", 0) * s); ay = int(TOP * s + ref * k - a.height)
        aa = np.array(a); cut = int((cb[3] - 30) * s) - ay                # bust never pokes out under the card
        if 0 < cut < aa.shape[0]: aa[cut:, :, 3] = 0
        out.alpha_composite(Image.fromarray(aa), (o + ax, o + ay))
        out.alpha_composite(ci, (o + int((cb[0] - cpad) * s), o + int((cb[1] - cpad) * s)))
    sp["_rook_h"] = None
    return die_cut(out, s), tuple(v + PADM for v in cb)

def die_cut(img, s):
    """the X6 white die-cut (disc dilation, closed, holes filled) + faint grey rim, without trimming"""
    b = 7 * s
    a = np.array(img.getchannel("A")) > 40
    yy, xx = np.mgrid[-b:b + 1, -b:b + 1]; disc = xx ** 2 + yy ** 2 <= b * b
    m = ndimage.binary_dilation(a, structure=disc)
    m = ndimage.binary_closing(m, structure=disc, iterations=2)
    m = ndimage.binary_fill_holes(m)
    soft = ndimage.gaussian_filter(m.astype(np.float32), 0.7 * s)
    rim = ndimage.binary_dilation(m, iterations=max(1, s)) & ~m
    base = np.zeros((*m.shape, 4), np.float32); base[..., :3] = 255; base[..., 3] = soft * 255
    rr = ndimage.gaussian_filter(rim.astype(np.float32), 0.6 * s)
    base[..., :3] = base[..., :3] * (1 - rr[..., None] * .35) + np.array([170, 170, 180]) * rr[..., None] * .35
    base[..., 3] = np.maximum(base[..., 3], rr * 150)
    out = Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGBA"); out.alpha_composite(img)
    return out

def text_area(img, cb, fill, s=1):
    """largest clean rectangle of card fill inside the card (master px), with an inner pad (same method as X32/X33)"""
    a = np.array(img).astype(int); x0, y0, x1, y1 = (int(v * s) for v in cb)
    clean = (np.abs(a[..., :3] - np.array(fill)).sum(-1) < 12) & (a[..., 3] > 250)
    inside = np.zeros_like(clean); inside[y0:y1, x0:x1] = True; clean &= inside
    ok = ~ndimage.binary_dilation(~clean, iterations=18 * s)
    g = 2 * s; ok = ok[::g, ::g]; H, W = ok.shape; hist = np.zeros(W, int); best = (0, None)
    for yy in range(H):
        hist = np.where(ok[yy], hist + 1, 0); st = []
        for xx in range(W + 1):
            h = hist[xx] if xx < W else 0; start = xx
            while st and st[-1][1] >= h:
                sx, sh = st.pop(); w = xx - sx
                if sh and w:
                    asp = w / sh; score = w * sh * (1 if 0.6 <= asp <= 3.2 else 0.7)
                    if score > best[0]: best = (score, (sx * g, (yy - sh + 1) * g, xx * g, (yy + 1) * g))
                start = sx
            st.append((start, h))
    return [v / s for v in best[1]]

MARGIN = 26        # master px (= 13 px on the 370x320 store image; ~11 px after the resample fringe, LINE ~10 px)
def normalize(m, ta, s, bb_k=None):
    W, H = MW * s, MH * s; Mg = MARGIN * s
    if bb_k is None:
        bb = m.getchannel("A").getbbox()
        k = min(1.0, (W - 2 * Mg) / (bb[2] - bb[0]), (H - 2 * Mg) / (bb[3] - bb[1]))
    else:
        bb1, k = bb_k; bb = tuple(int(round(v * s)) for v in bb1)
    crop = m.crop(bb); nw, nh = round(crop.width * k), round(crop.height * k)
    im = crop.convert("RGBa").resize((nw, nh), Image.LANCZOS).convert("RGBA") if k < 1 else crop
    ox, oy = (W - nw) // 2, (H - nh) // 2
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(im, (ox, oy))
    t = [(ta[0] * s - bb[0]) * k + ox, (ta[1] * s - bb[1]) * k + oy, (ta[2] * s - bb[0]) * k + ox, (ta[3] * s - bb[1]) * k + oy]
    return out, [v / s for v in t], (tuple(v / s for v in bb), k), k

def sample_text(img, box, txt):
    """preview only: fit sample words into the box like LINE's auto-shrink (word wrap)"""
    im = img.copy(); d = ImageDraw.Draw(im); x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    for size in range(int(min(h * .5, 50)), 10, -2):
        f = ImageFont.truetype(FONT, size, index=0); lines = [""]
        for wd in txt.split():
            t = (lines[-1] + " " + wd).strip()
            if d.textlength(t, font=f) <= w: lines[-1] = t
            else: lines.append(wd)
        lh = size * 1.2
        if max(d.textlength(l, font=f) for l in lines) <= w and lh * len(lines) <= h:
            yy = y0 + (h - lh * len(lines)) / 2
            for l in lines: d.text(((x0 + x1) / 2, yy + lh / 2), l, font=f, fill=INK8, anchor="mm"); yy += lh
            return im, size
    return im, 0

# ------------------------------------------------------------------ the 24 stickers (Rook voice in the samples: short, fast)
def S_(name, layout, pose, rk, fill, style, props=None, sample="", **kw):
    return dict(name=name, layout=layout, pose=pose, rk=rk, fill=fill, style=style, props=props, sample=sample, **kw)

SPECS = [
 S_("hi", "R", "wave", dict(look=0.3, beak=0.6), "paper", "note", None, "Hi! Long time no see"),
 S_("all_aboard", "R", "point", dict(look=0.5, beak=0.6), "ticket", "ticket", None, "All aboard! Party at 7", ov=60),
 S_("thank_you", "L", "down", dict(face=-1, look=-0.4, blink=1.0), "rose", "lantern",
    lambda s: M.heart(s, -110, -300, 32), "Thank you so much!"),
 S_("ok", "L", "point", dict(face=-1, look=-0.5, beak=0.5), "mint", "sign", None, "OK! See you there"),
 S_("good_morning", "P", "idle", dict(look=0.2, beak=0.6, eye=1.3), "warm", "lantern",
    lambda s: M.sun(s, 150, -300, 40), "Good morning! Have a nice day"),
 S_("good_night", "P", "idle", dict(look=0.1, blink=1.0, eye=0.35), "night", "night",
    lambda s: M.moon(s, 125, -320, 36), "Good night. Sleep well"),
 S_("sorry", "L", "sad", dict(face=-1, look=0.2, eye=0.6), "enamel", "note",
    lambda s: M.drops(s, -85, -320, n=1), "Sorry! I'm late..."),
 S_("on_my_way", "R", "ahead", dict(look=0.7, beak=0.3),
    "enamel", "timetable", lambda s: M.speed_lines(s, -210, -110, (-200, -140, -80)), "On my way! 10 min"),
 S_("this_way", "R", "point", dict(look=0.6, beak=0.5, eye=1.2), "enamel", "sign", None, "Meet at the east gate"),
 S_("congrats", "R", "celebrate", dict(look=0.2, beak=0.8),
    "ticket", "ticket", lambda s: (M.sparkle(s, -150, -300, 24), M.star(s, -170, -200, 20)), "Congrats!!", ov=50),
 S_("wow", "P", "idle", dict(look=0.1, beak=0.9, eye=1.5), "warm", "note",
    lambda s: M.lines_burst(s, 0, -262, 100, 140, a0=-170, a1=-10), "Wow! Really?!"),
 S_("question", "L", "idle", dict(face=-1, look=0.3, tilt=0.25), "mint", "note", None, "What time is it?"),
 S_("hmm", "P", "idle", dict(look=0.6, tilt=0.2), "paper", "timetable", None, "Hmm... let me think"),
 S_("shh", "R", "shh", dict(look=0.15, eye=1.1), "night", "night", None, "Shh. It's a secret"),
 S_("not_scary", "L", "idle", dict(face=-1, look=-0.4, beak=0.6, eye=1.3),
    "paper", "note", lambda s: (M.key_whirl(s, -1), M.drops(s, -90, -335, 0.8)), "Not scary! (a little)"),
 S_("hush_behind", "R", "flinch", dict(look=-0.2, eye=0.35), "night", "night",
    lambda s: M.drops(s, 80, -330), "...Is someone there?", hush=True, ov=50),
 S_("so_tired", "L", "down", dict(face=-1, look=0.2, eye=0.35, blink=0.6),
    "night", "lantern", lambda s: M.zz(s, -100, -330, 0.8), "So tired... going home"),
 S_("good_job", "R", "point", dict(look=0.4, beak=0.5),
    "ticket", "lantern", lambda s: M.star(s, -140, -330, 26), "Good job! So proud of you"),
 S_("happy_birthday", "L", "celebrate", dict(face=-1, look=-0.3, beak=0.8),
    "rose", "ticket", lambda s: M.cake(s, -170, 0, 1.3), "Happy Birthday, Mika!"),
 S_("merry_christmas", "R", "celebrate", dict(look=0.2, beak=0.7),
    "mint", "lantern", lambda s: (M.star(s, -140, -330, 30), M.star(s, 150, -300, 22, PALE)), "Merry Xmas!"),
 S_("happy_new_year", "P", "idle", dict(look=0.2, beak=0.6, eye=1.3), "warm", "ticket",
    lambda s: (M.sparkle(s, -150, -300, 26), M.sparkle(s, 150, -310, 22)), "Happy New Year! 2027"),
 S_("ticket_please", "L", "point", dict(face=-1, look=-0.3, beak=0.4),
    "ticket", "ticket", lambda s: M.ticket(s, -170, -230, 0.8, rot=0.25), "Ticket, please. Lunch?"),
 S_("run", "W", "ahead", dict(face=-1, look=-0.8, beak=0.9, eye=1.6, lean=0.15),
    "paper", "timetable", lambda s: (M.speed_lines(s, 110, 220, (-230, -160, -90)), M.key_whirl(s, -1)), "Hurry! Last train!"),
 S_("bye", "R", "wave", dict(look=0.2, beak=0.5, blink=1.0), "enamel", "night", None, "Bye! See you!"),
]

PRESETS = {"draft": dict(masters=[]), "standard": dict(masters=[("standard", 1)]), "max": dict(masters=[("standard", 1), ("max", 2)])}

def build(ids, preset):
    for d in ("stickers", "previews"): os.makedirs(os.path.join(HERE, d), exist_ok=True)
    areas = {}
    for i in ids:
        sp = SPECS[i - 1]
        m, cb = compose(sp, 1)
        ta = text_area(m, cb, FILLS[sp["fill"]])
        m, ta, bbk, k = normalize(m, ta, 1)
        store = m.convert("RGBa").resize((370, 320), Image.LANCZOS).convert("RGBA")
        a = np.array(store); a[a[..., 3] < 3] = 0; store = Image.fromarray(a)
        store.save(os.path.join(HERE, "stickers", f"{i:02d}.png"), optimize=True)
        sta = [math.ceil(ta[0] / 2), math.ceil(ta[1] / 2), math.floor(ta[2] / 2), math.floor(ta[3] / 2)]
        areas[f"{i:02d}"] = dict(name=sp["name"], layout=sp["layout"], card=sp["style"], box_px=sta,
                                 box_pct=[round(sta[0] / 3.7, 1), round(sta[1] / 3.2, 1), round(sta[2] / 3.7, 1), round(sta[3] / 3.2, 1)],
                                 size_px=[sta[2] - sta[0], sta[3] - sta[1]], rotation=0, align="center", sample=sp["sample"])
        pv, fpx = sample_text(store, sta, sp["sample"]); areas[f"{i:02d}"]["preview_font_px"] = fpx
        pv.save(os.path.join(HERE, "previews", f"{i:02d}.png"), optimize=True)
        for name, sc in PRESETS[preset]["masters"]:
            md = os.path.join(HERE, "masters", name); os.makedirs(md, exist_ok=True)
            (m if sc == 1 else normalize(compose(sp, sc)[0], ta, sc, bbk)[0]).save(os.path.join(md, f"{i:02d}.png"), optimize=True)
        print(i, sp["name"], sp["layout"], sp["style"], "box", sta, areas[f"{i:02d}"]["size_px"], "font", fpx)
    return areas

def fit(img, w, h, margin):
    k = min((w - 2 * margin) / img.width, (h - 2 * margin) / img.height)
    im = scale(img, k); out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2)); return out

def main_tab():
    sp = S_("main", "M", "idle", dict(look=0.25, beak=0.5, eye=1.2), "ticket", "ticket")
    m, _ = compose(sp, 1); m = m.crop(m.getbbox())
    fit(m, 240, 240, 8).save(os.path.join(HERE, "main.png"), optimize=True)
    tab = M.die_cut(M.bust("idle", look=0.25, eye=1.2, cut=-215))                  # same tab art grammar as the X6 set
    M.export(tab, 96, 74, 2).save(os.path.join(HERE, "tab.png"), optimize=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    a = ap.parse_args(); ids = a.ids or list(range(1, len(SPECS) + 1))
    assert len(SPECS) == 24, len(SPECS)
    M.K = 1
    areas = build(ids, a.preset)
    if not a.ids:
        main_tab()
        json.dump({"spec": "LINE message stickers: one text box per sticker, set in LINE's style tool (box must stay inside the image). box_px = [left, top, right, bottom] on the 370x320 sticker.",
                   "stickers": areas}, open(os.path.join(HERE, "text_areas.json"), "w"), indent=1, ensure_ascii=False)
        print("main.png tab.png text_areas.json")
