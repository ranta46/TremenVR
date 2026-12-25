"""Plink LINE MESSAGE stickers (X33, メッセージスタンプ) - 24 base images with a blank card where the BUYER types the words.

LINE message-sticker spec (creator.line.me/ja/guideline/messagesticker/ + /detail/, read 2026-12-25 for X32, same day):
  set 8/16/24, base image max 370x320 PNG (transparent, RGB, >= 72 dpi, even sizes, <= 1 MB), main 240x240, tab 96x74,
  NO text in the base image: the creator draws ONE text box per sticker in LINE's style tool (1-100 chars, auto wrap/shrink).
  Margins are added by LINE; we still keep ~10 px.
Each sticker = Plink (the canonical cairo geometry of the X2 set = paintparade plinkDraw: drip body, rainbow gradient, ink
#3a2340, drum hat with pixel plume, paintbrush baton) + one pastel card in Paint Parade style (card / note / cloud / ticket /
paint = rainbow drips like Plink's feet / canvas = rainbow pixel border) + a few props from the X2 set (splats, pixels, notes,
residents). Plink is drawn in FRONT of the card, presenting it with the baton (R/L), peeking over it (P) or standing on it (S).
The text box per sticker is measured on the final pixels (largest clean card-fill rectangle) -> text_areas.json +
contact_sheet_guide.png for the owner to copy into the LINE style tool on launch day. previews/ shows sample words in Plink's
voice (QA / store screenshots only, never uploaded). Never the Grey (lore mystery stays out of goods).

Usage: python3 build.py [--preset draft|standard|max] [ids...]
  draft    = store PNGs + text_areas.json + previews
  standard = + masters/standard 740x640
  max      = + masters/max 1480x1280 (vector re-render at 2x: print, larger future spec)
"""
import os, sys, math, json, argparse
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "plink"))       # canonical Plink geometry + prop art of the X2 set
import make_stickers as K
INK = K.INK; INK8 = K.INK8
FONT = os.path.join(HERE, "..", "..", "line", "plink", "Fredoka-Bold.ttf")
FILLS = dict(cream=(255, 249, 236), pink=(255, 236, 243), blue=(232, 242, 255), yellow=(255, 246, 210), green=(233, 248, 234),
             lilac=(243, 237, 255), mint=(227, 247, 243), peach=(255, 239, 226))
MW, MH = 740, 640
TOP = 22            # master px margin for the art before normalize (normalize enforces it anyway)
LW = 8              # card outline (master px), same weight as the X32 set

# ------------------------------------------------------------------ Plink extents (measured once on the real geometry)
_EXT = {}
def extents(pl):
    """(left, top, right, bottom) of Plink in units of R relative to the body centre, for this pose"""
    key = tuple(sorted((k, v) for k, v in pl.items()))
    if key not in _EXT:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1400, 1400); c = cairo.Context(s)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        K.plink(c, 700, 760, 200, **pl); b = K.to_pil(s).getbbox()
        _EXT[key] = ((b[0] - 700) / 200, (b[1] - 760) / 200, (b[2] - 700) / 200, (b[3] - 760) / 200)
    return _EXT[key]

# ------------------------------------------------------------------ cards (cairo, master px)
def rgb(c8): return tuple(v / 255 for v in c8)
def card(c, box, fill, style):
    x0, y0, x1, y1 = box; f = rgb(fill)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    def ink(): c.set_source_rgb(*f); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(LW); c.stroke()
    if style == "card":
        K.rr(c, x0, y0, x1 - x0, y1 - y0, 46); ink()
    elif style == "note":                                   # folded corner bottom-right
        k = 54; r = 30
        c.new_path(); c.move_to(x0 + r, y0); c.line_to(x1 - r, y0); c.arc(x1 - r, y0 + r, r, -math.pi / 2, 0)
        c.line_to(x1, y1 - k); c.line_to(x1 - k, y1); c.line_to(x0 + r, y1); c.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi)
        c.line_to(x0, y0 + r); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path(); ink()
        c.new_path(); c.move_to(x1, y1 - k); c.line_to(x1 - k + 8, y1 - k + 8); c.line_to(x1 - k, y1); c.close_path()
        c.set_source_rgb(*[v * .88 for v in f]); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(LW); c.stroke()
    elif style == "cloud":                                  # scalloped edge
        r = 36; nx = max(2, round((x1 - x0 - 2 * r) / 52)); ny = max(2, round((y1 - y0 - 2 * r) / 52)); pts = []
        for i in range(nx + 1):
            x = x0 + r + (x1 - x0 - 2 * r) * i / nx; pts += [(x, y0 + r), (x, y1 - r)]
        for j in range(1, ny):
            y = y0 + r + (y1 - y0 - 2 * r) * j / ny; pts += [(x0 + r, y), (x1 - r, y)]
        def shape():
            c.new_path(); c.rectangle(x0 + r, y0 + r, x1 - x0 - 2 * r, y1 - y0 - 2 * r)
            for (x, y) in pts: c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi)
        shape(); c.set_source_rgb(*INK); c.set_line_width(LW * 2); c.stroke()
        shape(); c.set_source_rgb(*f); c.fill()
    elif style == "ticket":                                 # notched corners (special days)
        n = 40
        c.new_path(); c.move_to(x0 + n, y0); c.line_to(x1 - n, y0); c.arc_negative(x1, y0, n, math.pi, math.pi / 2)
        c.line_to(x1, y1 - n); c.arc_negative(x1, y1, n, 1.5 * math.pi, math.pi); c.line_to(x0 + n, y1)
        c.arc_negative(x0, y1, n, 0, 1.5 * math.pi); c.line_to(x0, y0 + n); c.arc_negative(x0, y0, n, math.pi / 2, 0); c.close_path(); ink()
        c.set_source_rgb(*INK); c.set_line_width(5); c.set_dash([14, 12])
        K.rr(c, x0 + 26, y0 + 26, x1 - x0 - 52, y1 - y0 - 52, 22); c.stroke(); c.set_dash([])
    elif style == "paint":                                  # rainbow paint drips from the bottom edge (Plink's drip feet)
        n = 6; w = (x1 - x0 - 60) / n
        for i in range(n):                                  # drips behind the card
            cx = x0 + 30 + w * (i + .5); dl = (34, 22, 42, 26, 38, 20)[i]; col = K.RAINBOW[i]
            c.new_path(); c.move_to(cx - w * .3, y1 - 10); c.line_to(cx - w * .3, y1 + dl - w * .3)
            c.arc_negative(cx, y1 + dl - w * .3, w * .3, math.pi, 0); c.line_to(cx + w * .3, y1 - 10); c.close_path()
            c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(LW); c.stroke()
        K.rr(c, x0, y0, x1 - x0, y1 - y0, 46); ink()
    elif style == "canvas":                                 # painter's canvas: rainbow pixel border
        K.rr(c, x0, y0, x1 - x0, y1 - y0, 24); ink()
        q = 22; k = 0
        for x in np.arange(x0 + 34, x1 - 34, q * 1.9):
            for yy in (y0 + 22, y1 - 22): K.pixel(c, x, yy, q, K.RAINBOW[k % 6], .0); k += 1
        for y in np.arange(y0 + 22 + q * 1.9, y1 - 30, q * 1.9):
            for xx in (x0 + 22, x1 - 22): K.pixel(c, xx, y, q, K.RAINBOW[k % 6], .0); k += 1

def moon(c, x, y, r):
    """crescent (the X2 moon reads as a ring at message-sticker size): yellow disc minus an offset disc, ink outline on both edges"""
    ox, oy, r2 = x + r * .55, y - r * .35, r * .82
    c.push_group()
    c.arc(x, y, r + LW / 2, 0, 7); c.set_source_rgb(*INK); c.fill()
    c.arc(x, y, r - LW / 2, 0, 7); c.set_source_rgb(*K.YELLOW); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.arc(ox, oy, r2, 0, 7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    c.save(); c.arc(x, y, r + LW / 2, 0, 7); c.clip(); c.arc(ox, oy, r2, 0, 7); c.set_source_rgb(*INK); c.set_line_width(LW); c.stroke(); c.restore()
    c.pop_group_to_source(); c.paint()

# ------------------------------------------------------------------ layouts (master canvas 740x640, store = /2)
#  R: Plink left presenting the card on the right      L: Plink right, card left
#  P: Plink peeks over a wide card (body hidden)        S: Plink stands on top of a wide card      M: main/tab (P, small note)
LAYOUTS = {
 "R": dict(card=(282, 52, 718, 560), side="left", R=130),
 "L": dict(card=(22, 52, 458, 560), side="right", R=130),
 "P": dict(card=(22, 338, 718, 618), side="peek", R=142),
 "S": dict(card=(22, 332, 718, 592), side="stand", R=124),
 "M": dict(card=(150, 420, 590, 600), side="peek", R=170),
}

def place(sp):
    """body centre (x, y) and R for Plink in master px (fits the 22 px frame for this pose)"""
    L = LAYOUTS[sp["layout"]]; pl = sp["pl"]; e = extents(pl); R = L["R"] * sp.get("k", 1.0); cb = L["card"]
    if L["side"] in ("left", "right"):
        R = min(R, (MH - 2 * TOP) / (e[3] - e[1]))
        y = MH - TOP - e[3] * R
        x = TOP - e[0] * R if L["side"] == "left" else MW - TOP - e[2] * R
    elif L["side"] == "peek":
        R = min(R, (cb[1] - TOP) / (.55 - e[1])); y = cb[1] - .55 * R; x = MW / 2 + sp.get("dx", 0)
    else:
        R = min(R, (cb[1] + 14 - TOP) / (e[3] - e[1])); y = cb[1] + 14 - e[3] * R; x = MW / 2 + sp.get("dx", 0)
    return x, y, R

def S_(name, layout, pl, fill="cream", style="card", props=None, sample="", **kw):
    return dict(name=name, layout=layout, pl=pl, fill=fill, style=style, props=props or (lambda c, x, y, R: None), sample=sample, **kw)
def P(**kw): return kw

# props: callables (c, x, y, R) with Plink's centre/radius, so they follow the auto placement; positions in master px or R units
SPECS = [
 S_("hi", "R", P(eyes="open", mouth="grin", left="wave", baton="up", rot=-.05), "cream", "card",
    None, "Hi! Long time no see"),
 S_("thank_you", "L", P(eyes="happy", mouth="grin", left="up", baton="up", rot=.04), "pink", "cloud",
    lambda c, x, y, R: (K.heart(c, x - R * .95, y - R * 1.35, 30, rot=-.3), K.heart(c, x + R * 1.0, y - R * 1.55, 22, rot=.3)), "Thank you so much!"),
 S_("ok", "R", P(eyes="wink", mouth="grin", left="up", baton="up"), "green", "card",
    lambda c, x, y, R: K.check(c, 676, 96, 26), "OK! See you at 7"),
 S_("sorry", "L", P(eyes="teary", mouth="sad", left="front", baton="down", ly=.1, rot=.05), "blue", "note",
    lambda c, x, y, R: K.drop(c, x + R * .95, y - R * .75, 26), "Sorry I'm late!"),
 S_("good_morning", "P", P(eyes="open", mouth="grin", left="open", baton="open", ly=-.06), "yellow", "card",
    lambda c, x, y, R: (K.sun(c, 640, 120, 46), K.sparkle(c, 110, 150, 30)), "Good morning! Have a nice day"),
 S_("good_night", "P", P(eyes="closed", mouth="smile", left="open", baton="open", cheeks=.6), "lilac", "cloud",
    lambda c, x, y, R: (moon(c, 630, 120, 40), K.sparkle(c, 120, 120, 22, (1, .93, .6)), K.sparkle(c, 170, 240, 14, (1, .93, .6))), "Good night, sleep well"),
 S_("love_it", "R", P(eyes="heart", mouth="grin", left="up", baton="up"), "pink", "card",
    lambda c, x, y, R: (K.heart(c, 682, 92, 30, rot=.25), K.heart(c, x - R * 1.05, y - R * 1.45, 24, rot=-.25)), "I love it!"),
 S_("wow", "R", P(eyes="shock", mouth="o", left="up", baton="front", hat="fly"), "yellow", "card",
    lambda c, x, y, R: (K.burst(c, x - R * .1, y - R * .3, R * 1.45, R * 1.8, 4, 195, 255, 9), K.sparkle(c, 676, 96, 24)), "Wow! Really?"),
 S_("question", "L", P(eyes="glance", mouth="small_o", left="front", baton="down"), "mint", "card",
    lambda c, x, y, R: K.pixels(c, x + R * .2, y - R * 1.95, R * .3, 3, 7, s=(16, 22)), "What time is it?"),
 S_("peek", "P", P(eyes="glance", mouth="smile", left="open", baton="open", lx=-.06), "cream", "note",
    None, "Are you free today?"),
 S_("pop_it", "S", P(eyes="happy", mouth="laugh", left="up", baton="up", sq=1.04), "cream", "paint",
    lambda c, x, y, R: (K.splat(c, 112, 170, 40, K.PINK, 1), K.splat(c, 640, 150, 34, K.BLUE, 2), K.splat(c, 600, 290, 22, K.YELLOW, 3)), "Pop it! Pop it!"),
 S_("congrats", "R", P(eyes="star", mouth="laugh", left="up", baton="up", sq=1.04), "yellow", "ticket",
    lambda c, x, y, R: (K.pixels(c, x, y - R * 1.75, R * .7, 7, 11, s=(16, 24)),), "Congrats! So proud of you"),
 S_("sad", "L", P(eyes="teary", mouth="wavy", left="down", baton="down", sq=.95), "blue", "card",
    lambda c, x, y, R: (K.drop(c, x - R * .55, y + R * .02, 16),), "That's so sad..."),
 S_("tea_time", "R", P(eyes="closed", mouth="smile", left="front", baton="side"), "peach", "card",
    lambda c, x, y, R: K.mug(c, x - R * .62, y + R * 1.12, R * .5), "Tea break? Let's talk"),
 S_("snack_time", "L", P(eyes="happy", mouth="tongue", left="front", baton="down"), "yellow", "note",
    lambda c, x, y, R: K.cone(c, x - R * .62, y + R * 1.18, R * .4), "Snack time!"),
 S_("happy_birthday", "R", P(eyes="happy", mouth="grin", left="front", baton="up"), "pink", "ticket",
    lambda c, x, y, R: K.cake(c, x - R * .7, y + R * 1.2, R * .42), "Happy Birthday, Mika!"),
 S_("merry_christmas", "L", P(eyes="open", mouth="grin", left="front", baton="up"), "green", "ticket",
    lambda c, x, y, R: (K.gift(c, x + R * .95, y + R * 1.2, R * .3), K.snowflake(c, 60, 40, 16), K.snowflake(c, 700, 40, 14)), "Merry Christmas!"),
 S_("happy_new_year", "P", P(eyes="star", mouth="laugh", left="open", baton="open"), "yellow", "ticket",
    lambda c, x, y, R: (K.sparkle(c, 110, 150, 34), K.sparkle(c, 640, 140, 30), K.pixels(c, 370, 60, 40, 0, 1)), "Happy New Year! 2027"),
 S_("you_can_do_it", "R", P(eyes="determined", mouth="grin", left="up", baton="up"), "cream", "card",
    lambda c, x, y, R: K.burst(c, x + R * .1, y - R * .3, R * 1.75, R * 2.1, 5, 200, 330, 10), "You can do it! Good luck"),
 S_("tired", "L", P(eyes="flat", mouth="flat", left="down", baton="down", sq=.92, ly=.12), "lilac", "note",
    lambda c, x, y, R: K.drop(c, x + R * .92, y - R * .62, 20), "So tired... going home"),
 S_("on_my_way", "R", P(eyes="determined", mouth="o", left="down", baton="up", rot=.12), "blue", "card",
    lambda c, x, y, R: K.hlines(c, x - R * 1.55, x - R * 1.15, [y - R * .3, y + R * .05, y + R * .4], 9), "On my way! 5 min"),
 S_("told_you", "L", P(eyes="glance", mouth="smirk", left="front", baton="side"), "mint", "canvas",
    None, "Told you."),
 S_("lets_parade", "S", P(eyes="happy", mouth="grin", left="wave", baton="up", rot=-.04), "cream", "paint",
    lambda c, x, y, R: (K.note(c, 120, 210, 40), K.note(c, 610, 160, 34, K.PINK), K.note(c, 668, 250, 24, K.BLUE)), "Let's parade!"),
 S_("bye", "R", P(eyes="happy", mouth="grin", left="wave", baton="up", rot=-.06), "pink", "cloud",
    None, "Bye! See you tomorrow"),
]

# ------------------------------------------------------------------ compose (vector at scale s -> RGBA)
def die_cut(img, rad):
    a = np.array(img.getchannel("A")).astype(np.float32) / 255
    dist = ndimage.distance_transform_edt(a < 0.5)
    o = np.clip(rad + 1 - dist, 0, 1)
    base = Image.new("RGBA", img.size, (255, 255, 255, 0)); base.putalpha(Image.fromarray((np.maximum(o, a) * 255).astype(np.uint8)))
    base.alpha_composite(img); return base

def compose(sp, s=1):
    L = LAYOUTS[sp["layout"]]; x, y, R = place(sp); sp["_R"] = R
    srf = cairo.ImageSurface(cairo.FORMAT_ARGB32, MW * s, MH * s); c = cairo.Context(srf); c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if L["side"] == "peek":
        K.plink(c, x, y, R, **sp["pl"]); card(c, L["card"], FILLS[sp["fill"]], sp["style"])
    else:
        card(c, L["card"], FILLS[sp["fill"]], sp["style"]); K.plink(c, x, y, R, **sp["pl"])
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    sp["props"](c, x, y, R)
    return die_cut(K.to_pil(srf), 7 * s), L["card"]

def text_area(img, cb, fill, s=1):
    """largest clean rectangle of card fill inside the card (master px), with an inner pad (same method as X32)"""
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

MARGIN = 26        # master px (= 13 px on the 370x320 store image; LANCZOS alpha fringe eats ~2 px -> ~11 px real, LINE ~10 px)
def normalize(m, ta, s, bb_k=None):
    """shrink/centre so every pixel keeps MARGIN; returns image, text box (master-1x px) and (bbox, k) to reuse at other scales"""
    W, H = m.size; M = MARGIN * s
    if bb_k is None:
        bb = m.getchannel("A").getbbox()
        k = min(1.0, (W - 2 * M) / (bb[2] - bb[0]), (H - 2 * M) / (bb[3] - bb[1]))
    else:
        bb1, k = bb_k; bb = tuple(v * s for v in bb1)
    crop = m.crop(bb); nw, nh = round(crop.width * k), round(crop.height * k)
    im = crop.convert("RGBa").resize((nw, nh), Image.LANCZOS).convert("RGBA") if k < 1 else crop
    ox, oy = (W - nw) // 2, (H - nh) // 2
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(im, (ox, oy))
    t = [(ta[0] * s - bb[0]) * k + ox, (ta[1] * s - bb[1]) * k + oy, (ta[2] * s - bb[0]) * k + ox, (ta[3] * s - bb[1]) * k + oy]
    return out, [v / s for v in t], (tuple(v / s for v in bb), k), k

def sample_text(img, box, txt):
    """preview only: fit sample words into the box like LINE's auto-shrink (word wrap), Plink's game font"""
    im = img.copy(); d = ImageDraw.Draw(im); x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    for size in range(int(min(h * .5, 52)), 10, -2):
        f = ImageFont.truetype(FONT, size); lines = [""]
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
        store.save(os.path.join(HERE, "stickers", f"{i:02d}.png"), optimize=True)
        sta = [math.ceil(ta[0] / 2), math.ceil(ta[1] / 2), math.floor(ta[2] / 2), math.floor(ta[3] / 2)]
        share = round(sp["_R"] * 2.15 * sp["pl"].get("sq", 1.0) * k / MH, 3)       # Plink body (drip body, no hat) / sticker height
        areas[f"{i:02d}"] = dict(name=sp["name"], layout=sp["layout"], card=sp["style"], box_px=sta,
                                 box_pct=[round(sta[0] / 3.7, 1), round(sta[1] / 3.2, 1), round(sta[2] / 3.7, 1), round(sta[3] / 3.2, 1)],
                                 size_px=[sta[2] - sta[0], sta[3] - sta[1]], rotation=0, align="center", sample=sp["sample"],
                                 plink_body_share=share)
        pv, fpx = sample_text(store, sta, sp["sample"]); areas[f"{i:02d}"]["preview_font_px"] = fpx
        pv.save(os.path.join(HERE, "previews", f"{i:02d}.png"), optimize=True)
        for name, sc in PRESETS[preset]["masters"]:
            md = os.path.join(HERE, "masters", name); os.makedirs(md, exist_ok=True)
            (m if sc == 1 else normalize(compose(sp, sc)[0], ta, sc, bbk)[0]).save(os.path.join(md, f"{i:02d}.png"), optimize=True)
        print(i, sp["name"], sp["layout"], sp["style"], "box", sta, areas[f"{i:02d}"]["size_px"], "share", share)
    return areas

def main_tab():
    sp = S_("main", "M", P(eyes="happy", mouth="grin", left="open", baton="open"), "cream", "note",
            lambda c, x, y, R: (K.splat(c, 90, 330, 34, K.PINK, 1), K.splat(c, 660, 300, 28, K.BLUE, 2)))
    m, cb = compose(sp, 1); m = m.crop(m.getbbox())
    def fit(img, w, h, margin):
        k = min((w - 2 * margin) / img.width, (h - 2 * margin) / img.height)
        im = img.convert("RGBa").resize((round(img.width * k), round(img.height * k)), Image.LANCZOS).convert("RGBA")
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2)); return out
    fit(m, 240, 240, 8).save(os.path.join(HERE, "main.png"), optimize=True)
    t = S_("tab", "M", P(eyes="open", mouth="grin", left="open", baton="open"), "cream", "card")
    mt, _ = compose(t, 1); mt = mt.crop(mt.getbbox()); mt = mt.crop((0, 0, mt.width, int(mt.height * .78)))   # face + hat read at 74 px
    fit(mt, 96, 74, 2).save(os.path.join(HERE, "tab.png"), optimize=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    a = ap.parse_args(); ids = a.ids or list(range(1, len(SPECS) + 1))
    assert len(SPECS) == 24, len(SPECS)
    areas = build(ids, a.preset)
    if not a.ids:
        main_tab()
        json.dump({"spec": "LINE message stickers: one text box per sticker, set in LINE's style tool (box must stay inside the image). box_px = [left, top, right, bottom] on the 370x320 sticker.",
                   "stickers": areas}, open(os.path.join(HERE, "text_areas.json"), "w"), indent=1, ensure_ascii=False)
        print("main.png tab.png text_areas.json")
