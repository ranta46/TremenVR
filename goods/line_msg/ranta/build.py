"""Ranta LINE MESSAGE stickers (X32, メッセージスタンプ) - 24 base images with a blank card where the BUYER types the words.

LINE message-sticker spec (creator.line.me/ja/guideline/messagesticker/ + /detail/, read 2026-12-25):
  set 8/16/24, base image max 370x320 PNG (transparent, RGB, >= 72 dpi, even sizes, <= 1 MB), main 240x240, tab 96x74,
  NO text in the base image: the creator draws ONE text box per sticker in LINE's style tool (1-100 chars, auto wrap/shrink).
  Margins are added by LINE; we still keep ~10 px.
So each sticker = Ranta (ranta_engine.draw_ranta only - canon geometry, silent: he never speaks, the card is a note he
SHOWS, never a speech bubble) + one pastel card + a few props. The text box per sticker is measured on the final pixels
(largest clean card-fill rectangle) and written to text_areas.json + text_area_guide.png for the owner to copy into the
LINE style tool on launch day. previews/ shows sample words (for QA / store screenshots only, never uploaded).

Usage: python3 build.py [--preset draft|standard|max] [ids...]
  draft    = store PNGs only
  standard = store PNGs + masters/standard 740x640 + text_areas.json + previews + sheets
  max      = + masters/max 1480x1280 (print, larger future spec)
"""
import os, sys, math, json, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "ranta"))      # shared prop art of the X1 set (same style)
import make_stickers as K                                                 # also sets E.add_glow = no-op (clean chat edges)
E = K.E
INK = K.INK; WHITE = (255, 255, 255)
PINK, GOLD, BLUE, GREEN, ORANGE = K.PINK, K.GOLD, K.BLUE, K.GREEN, K.ORANGE
BODY_W = 472                       # Ranta feet -> cap top in working px (378 * sc 1.25): fixed geometry, so every sticker has the same scale logic
FILLS = dict(cream=(255, 249, 236), pink=(255, 236, 241), blue=(233, 243, 255), yellow=(255, 246, 212), green=(234, 248, 233),
             lilac=(243, 237, 255), mint=(228, 247, 243))
CW, CH = 2400, 1800; FX, FY = 1200, 1400

# ------------------------------------------------------------------ Ranta layer (working canvas -> master canvas)
def ranta_layer(st):
    lay = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    E.draw_ranta(lay, 0.35, E.ranta(x=FX, y=FY, **st), shadow=False)
    return lay

def place_ranta(canvas, lay, fx, fy, body_h):
    """paste Ranta so his feet are at (fx, fy) and the body (feet->cap) is body_h master px"""
    k = body_h / BODY_W
    bb = lay.getbbox(); crop = lay.crop(bb)
    im = crop.convert("RGBa").resize((max(1, round(crop.width * k)), max(1, round(crop.height * k))), Image.LANCZOS).convert("RGBA")
    x = fx - (FX - bb[0]) * k; y = fy - (FY - bb[1]) * k
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); E.paste(layer, im, x, y)
    return layer

# ------------------------------------------------------------------ cards (the buyer's words go inside)
def card(d, box, fill, style, lw):
    x0, y0, x1, y1 = box; ink = INK + (255,); f = fill + (255,)
    if style == "card":
        d.rounded_rectangle(box, radius=int(lw * 6), fill=f, outline=ink, width=lw)
    elif style == "note":                 # folded corner bottom-right
        c = lw * 7
        pts = [(x0 + lw * 4, y0), (x1, y0), (x1, y1 - c), (x1 - c, y1), (x0, y1), (x0, y0 + lw * 4)]
        d.rounded_rectangle(box, radius=int(lw * 4), fill=f)
        d.polygon([(x1 - c - 2, y1 + 2), (x1 + 2, y1 + 2), (x1 + 2, y1 - c - 2)], fill=(0, 0, 0, 0))
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(lw * 4), outline=ink, width=lw)
        d.polygon([(x1 - c, y1 + lw), (x1 + lw, y1 + lw), (x1 + lw, y1 - c)], fill=(0, 0, 0, 0))
        d.line([(x1 - c, y1 - lw / 2), (x1 - lw / 2, y1 - c)], fill=ink, width=lw)
        d.polygon([(x1 - c, y1 - lw / 2), (x1 - c, y1 - c), (x1 - lw / 2, y1 - c)], fill=tuple(int(v * .9) for v in fill) + (255,), outline=ink)
        d.line([(x1 - c, y1 - c), (x1 - c, y1 - lw / 2)], fill=ink, width=lw); d.line([(x1 - c, y1 - c), (x1 - lw / 2, y1 - c)], fill=ink, width=lw)
    elif style == "cloud":                # scalloped edge
        r = lw * 5; step = r * 1.5
        def bumps():
            out = []
            nx = max(2, int((x1 - x0 - 2 * r) / step)); ny = max(2, int((y1 - y0 - 2 * r) / step))
            for i in range(nx + 1):
                x = x0 + r + (x1 - x0 - 2 * r) * i / nx; out += [(x, y0 + r), (x, y1 - r)]
            for j in range(ny + 1):
                y = y0 + r + (y1 - y0 - 2 * r) * j / ny; out += [(x0 + r, y), (x1 - r, y)]
            return out
        for (bx, by) in bumps(): d.ellipse((bx - r - lw, by - r - lw, bx + r + lw, by + r + lw), fill=ink)
        d.rectangle((x0 + r, y0 + r, x1 - r, y1 - r), fill=ink)
        for (bx, by) in bumps(): d.ellipse((bx - r, by - r, bx + r, by + r), fill=f)
        d.rectangle((x0 + r, y0 + r, x1 - r, y1 - r), fill=f)
    elif style == "ticket":               # notched corners (special days)
        n = lw * 6
        d.rounded_rectangle(box, radius=int(lw * 2), fill=f, outline=ink, width=lw)
        for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            d.ellipse((cx - n, cy - n, cx + n, cy + n), fill=(0, 0, 0, 0))
            d.arc((cx - n, cy - n, cx + n, cy + n), 0, 360, fill=ink, width=lw)
        # wipe the arcs' outer halves (outside the card)
    elif style == "lantern":              # paper-lantern-coloured card with folded top & bottom caps (studio motif)
        cap = (60, 48, 70, 255); h = lw * 3
        d.rounded_rectangle((x0, y0 + h, x1, y1 - h), radius=int(lw * 6), fill=f, outline=ink, width=lw)
        d.rounded_rectangle((x0 + lw * 6, y0, x1 - lw * 6, y0 + h * 2), radius=lw, fill=cap)
        d.rounded_rectangle((x0 + lw * 6, y1 - h * 2, x1 - lw * 6, y1), radius=lw, fill=cap)

def clean_ticket(img, box, lw):
    """ticket notches: remove the parts of the corner circles outside the card"""
    x0, y0, x1, y1 = box; a = np.array(img); H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    out = (xx < x0 - lw) | (xx > x1 + lw) | (yy < y0 - lw) | (yy > y1 + lw)
    a[out & (a[..., 3] > 0) & (np.abs(a[..., 0].astype(int) - INK[0]) < 30)] = 0
    return Image.fromarray(a)

# ------------------------------------------------------------------ layouts (master canvas 740x640, store = /2)
MW, MH = 740, 640
LAYOUTS = {
 # R: Ranta left, card right      L: mirror      P: Ranta peeks over a wide card (body hidden)      S: Ranta sits on top of a wide card
 "R": dict(card=(262, 64, 718, 566), ranta=(148, 618, 392)),
 "L": dict(card=(22, 64, 478, 566), ranta=(592, 618, 392)),
 "P": dict(card=(22, 340, 718, 618), ranta=(370, None, 330)),       # chin on the card's top edge (feet = card top + 0.28 body), body hidden
 "M": dict(card=(170, 400, 570, 560), ranta=(370, None, 420)),       # main/tab only: small blank note, Ranta big (P logic)
 "S": dict(card=(22, 362, 718, 618), ranta=(370, None, 300)),       # feet on the card's top edge
}
TOP = 22            # master px: nothing (flame tip included) may cross this

def S_(name, layout, st, fill="cream", style="card", props=None, sample="", tint=None):
    return dict(name=name, layout=layout, st=st, fill=fill, style=style, props=props or [], sample=sample)

# props are drawn with the X1 set's functions at master scale; positions are absolute master px (kept off the text area by QA)
P = dict(
 heart=lambda d, x, y, s, r=0: K.heart(d, x, y, s, PINK, r), sparkle=lambda d, x, y, s: K.sparkle(d, x, y, s),
 drop=lambda d, x, y, s: K.drop(d, x, y, s), snow=lambda d, x, y, s: K.snowflake(d, x, y, s),
 spark=lambda d, x, y, s: K.spark(d, x, y, s), zzz=lambda d, x, y, s: K.zzz(d, x, y, s),
 check=lambda d, x, y, s: K.check(d, x, y, s), mug=lambda d, x, y, s: K.mug(d, x, y, s),
 cookie=lambda d, x, y, s: K.cookie(d, x, y, s), gift=lambda d, x, y, s: K.gift(d, x, y, s),
 cake=lambda d, x, y, s: K.cake(d, x, y, s), lantern=lambda d, x, y, s: K.paper_lantern(d, x, y, s),
 burst=lambda d, x, y, s, a0=200, a1=340, n=5: K.lines_burst(d, x, y, s * .55, s, n=n, a0=a0, a1=a1, w=max(5, int(s / 9))),
 speed=lambda d, x, y, s: K.speed_lines(d, x - s, x, [y - s * .4, y, y + s * .4], max(5, int(s / 9))),
 star=lambda d, x, y, s: K.sparkle(d, x, y, s, (255, 236, 150)),
)
def pr(kind, x, y, s, *a): return (kind, x, y, s) + a

SPECS = [
 S_("hi", "R", dict(mouth="grin", lean=0.18, lookx=0.5, looky=-0.1), "cream", "card",
    [pr("burst", 120, 150, 80, 200, 290, 3)], "Hi! Long time no see"),
 S_("thank_you", "L", dict(mouth="smile", blink=1.0, squash=0.94, lean=-0.12), "pink", "cloud",
    [pr("heart", 650, 170, 30, .3), pr("heart", 700, 245, 20, .5)], "Thank you so much!"),
 S_("ok", "R", dict(mouth="grin", flame=1.2, lookx=0.4, looky=-0.1), "green", "card",
    [pr("check", 690, 70, 34)], "OK! See you at 7"),
 S_("sorry", "L", dict(mouth="sad", sad=1.0, flame=0.8, lookx=-0.4, looky=0.4, lean=-0.08), "blue", "note",
    [pr("drop", 520, 330, 24)], "Sorry I'm late!"),
 S_("good_morning", "P", dict(mouth="grin", flame=1.3, looky=-0.2), "yellow", "card",
    [pr("sparkle", 190, 190, 34), pr("sparkle", 560, 150, 26), pr("star", 610, 240, 16)], "Good morning! Have a nice day"),
 S_("good_night", "P", dict(mouth="smile", blink=1.0, flame=0.55), "lilac", "cloud",
    [pr("zzz", 520, 150, 46)], "Good night, sleep well"),
 S_("love_it", "R", dict(mouth="smile", flame=1.15, lookx=0.5, looky=-0.2, lean=0.1), "pink", "card",
    [pr("heart", 700, 74, 36, .25), pr("heart", 70, 150, 26, -.25)], "I love it!"),
 S_("wow", "S", dict(mouth="o", flame=1.35, looky=-0.3, squash=0.97), "yellow", "card",
    [pr("sparkle", 200, 200, 38), pr("sparkle", 545, 150, 30), pr("star", 580, 280, 18), pr("star", 150, 300, 16)], "Wow! Really?"),
 S_("question", "L", dict(mouth="line", lookx=-0.5, looky=-0.5, lean=-0.12), "mint", "card", [], "What time is it?"),
 S_("peek", "P", dict(mouth="smile", lookx=0.3, looky=0.2), "cream", "note", [], "Are you free today?"),
 S_("yay", "S", dict(mouth="grin", flame=1.3, squash=1.06, blink=1.0), "cream", "ticket",
    [pr("heart", 190, 230, 30, -.3), pr("star", 250, 120, 20), pr("star", 520, 150, 22), pr("heart", 560, 280, 22, .3)], "Yay! We did it!"),
 S_("congrats", "R", dict(mouth="grin", flame=1.5, squash=1.06, lookx=0.3), "yellow", "ticket",
    [pr("sparkle", 60, 150, 28), pr("star", 236, 70, 18), pr("heart", 700, 600, 24, .3)], "Congrats! So proud of you"),
 S_("sad", "L", dict(mouth="sad", sad=1.0, flame=0.6, blink=1.0), "blue", "card",
    [pr("drop", 650, 360, 20)], "That's so sad..."),
 S_("tea_time", "R", dict(mouth="smile", blink=1.0, flame=0.95, lean=0.05), "cream", "card",
    [pr("mug", 300, 620, 88)], "Tea break? Let's talk"),
 S_("snack_time", "L", dict(mouth="grin", lookx=-0.6, looky=0.3), "yellow", "note",
    [pr("cookie", 452, 566, 46)], "Snack time!"),
 S_("happy_birthday", "R", dict(mouth="grin", lean=0.15, lookx=0.6, looky=-0.1), "pink", "ticket",
    [pr("cake", 296, 620, 60), pr("star", 700, 72, 18)], "Happy Birthday, Mika!"),
 S_("merry_christmas", "L", dict(mouth="grin", lookx=-0.5), "green", "ticket",
    [pr("gift", 446, 620, 44), pr("snow", 40, 70, 18), pr("snow", 680, 170, 16)], "Merry Christmas!"),
 S_("happy_new_year", "P", dict(mouth="grin", flame=1.4, blink=1.0), "yellow", "ticket",
    [pr("sparkle", 170, 190, 32), pr("sparkle", 570, 170, 32), pr("star", 250, 110, 18), pr("star", 500, 90, 16)], "Happy New Year! 2027"),
 S_("you_can_do_it", "R", dict(mouth="grin", flame=1.6, looky=-0.1, lean=0.05), "cream", "card",
    [pr("burst", 148, 175, 110, 205, 335, 5)], "You can do it! Good luck"),
 S_("tired", "L", dict(mouth="line", blink=0.6, flame=0.32, squash=0.93), "lilac", "note",
    [pr("drop", 680, 330, 18)], "So tired... going home"),
 S_("on_my_way", "R", dict(mouth="o", walking=True, walk=2.6, lean=0.3, flame=1.1), "blue", "card",
    [pr("speed", 52, 480, 44)], "On my way! 5 min"),
 S_("cold", "S", dict(mouth="o", flame=0.7, squash=0.95), "blue", "cloud",
    [pr("snow", 200, 150, 22), pr("snow", 560, 120, 20), pr("snow", 600, 240, 14)], "So cold today!"),
 S_("glow_on", "L", dict(mouth="grin", flame=1.4, glassb=1.05, lookx=-0.3), "cream", "lantern",
    [pr("spark", 700, 120, 20), pr("lantern", 640, 620, 1.6)], "Glow on. You've got this"),
 S_("bye", "R", dict(mouth="grin", lean=0.25, lookx=0.4), "mint", "cloud",
    [pr("burst", 210, 170, 80, 280, 350, 3), pr("sparkle", 50, 160, 22)], "Bye! See you tomorrow"),
]

# ------------------------------------------------------------------ compose
def die_cut(img, rad):
    a = np.array(img.getchannel("A")).astype(np.float32) / 255
    dist = ndimage.distance_transform_edt(a < 0.5)
    o = np.clip(rad + 1 - dist, 0, 1)
    base = Image.new("RGBA", img.size, WHITE + (0,)); base.putalpha(Image.fromarray((np.maximum(o, a) * 255).astype(np.uint8)))
    base.alpha_composite(img); return base

def compose(sp, scale=1):
    """returns master RGBA (MW*scale x MH*scale) and the card box (master px)"""
    L = LAYOUTS[sp["layout"]]; s = scale
    cb = tuple(v * s for v in L["card"]); fx, fy, bh = ((v * s if v is not None else 0) for v in L["ranta"])
    lw = 8 * s
    W, H = MW * s, MH * s
    cardl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); card(ImageDraw.Draw(cardl), cb, FILLS[sp["fill"]], sp["style"], lw)
    if sp["style"] == "ticket": cardl = clean_ticket(cardl, cb, lw)
    lay = ranta_layer(sp["st"]); r_up = (FY - lay.getbbox()[1]) / BODY_W        # flame tip height / body height
    lay_k = sp["layout"]
    if lay_k in ("P", "M"):
        bh = min(bh, (cb[1] / s - TOP) / (r_up - 0.28) * s); fy = cb[1] + 0.28 * bh
    elif lay_k == "S":
        fy = cb[1] + 10 * s; bh = min(bh, (fy / s - TOP) / r_up * s)
    else:
        bh = min(bh, (fy / s - TOP) / r_up * s)
    sp["_body"] = bh / s
    rl = place_ranta(cardl, lay, fx, fy, bh)
    if sp["layout"] in ("P", "M"):           # body hidden behind the card: keep only what is above the card's top edge
        a = np.array(rl); a[int(cb[1] + lw * 2):, :, 3] = 0; rl = Image.fromarray(a)
    pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    for kind, x, y, sz, *a in sp["props"]: P[kind](d, x * s, y * s, sz * s, *a)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if sp["layout"] in ("P", "M"): img.alpha_composite(rl); img.alpha_composite(cardl)
    else: img.alpha_composite(cardl); img.alpha_composite(rl)
    img.alpha_composite(pl)
    return die_cut(img, 7 * s), cb

def text_area(img, cb, fill, s=1):
    """largest clean rectangle of card fill inside the card (master px), with an inner pad"""
    a = np.array(img).astype(int); x0, y0, x1, y1 = (int(v) for v in cb)
    clean = (np.abs(a[..., :3] - np.array(fill)).sum(-1) < 12) & (a[..., 3] > 250)
    inside = np.zeros_like(clean); inside[y0:y1, x0:x1] = True; clean &= inside
    pad = 18 * s                                   # words keep this distance from any line / prop / Ranta
    ok = ~ndimage.binary_dilation(~clean, iterations=pad)
    g = 2 * s; ok = ok[::g, ::g]                    # grid: 2 master px (= 1 store px)
    H, W = ok.shape; hist = np.zeros(W, int); best = (0, None)
    for y in range(H):                             # maximal rectangle (histogram method); score prefers text-friendly shapes
        hist = np.where(ok[y], hist + 1, 0); st = []
        for x in range(W + 1):
            h = hist[x] if x < W else 0; start = x
            while st and st[-1][1] >= h:
                sx, sh = st.pop(); w = x - sx
                if sh and w:
                    asp = w / sh; score = w * sh * (1 if 0.6 <= asp <= 3.2 else 0.7)
                    if score > best[0]: best = (score, (sx * g, (y - sh + 1) * g, x * g, (y + 1) * g))
                start = sx
            st.append((start, h))
    return list(best[1])

FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def sample_text(img, box, txt, scale_div=2):
    """preview only: fit the sample words into the text box like LINE's auto-shrink (wrap by words)"""
    im = img.copy(); d = ImageDraw.Draw(im); x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    for size in range(int(min(h * .5, 64 / scale_div * 2)), 10, -2):
        f = ImageFont.truetype(FB, size, index=0); words = txt.split(); lines = [""]
        for wd in words:
            t = (lines[-1] + " " + wd).strip()
            if d.textlength(t, font=f) <= w: lines[-1] = t
            else: lines.append(wd)
        lh = size * 1.25
        if max(d.textlength(l, font=f) for l in lines) <= w and lh * len(lines) <= h:
            y = y0 + (h - lh * len(lines)) / 2
            for l in lines: d.text(((x0 + x1) / 2, y + lh / 2), l, font=f, fill=(40, 30, 34), anchor="mm"); y += lh
            return im
    return im

MARGIN = 22        # master px (= 11 px on the 370x320 store image, LINE ~10 px)
def normalize(m, ta, s):
    """shrink/centre the whole sticker so every pixel keeps MARGIN; the text box moves with it (box is in master-1x px)"""
    W, H = m.size; bb = m.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(); M = MARGIN * s
    k = min(1.0, (W - 2 * M) / (bb[2] - bb[0]), (H - 2 * M) / (bb[3] - bb[1]))
    crop = m.crop(bb); nw, nh = round(crop.width * k), round(crop.height * k)
    im = crop.convert("RGBa").resize((nw, nh), Image.LANCZOS).convert("RGBA") if k < 1 else crop
    ox, oy = (W - nw) // 2, (H - nh) // 2
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(im, (ox, oy))
    t = [(ta[0] * s - bb[0]) * k + ox, (ta[1] * s - bb[1]) * k + oy, (ta[2] * s - bb[0]) * k + ox, (ta[3] * s - bb[1]) * k + oy]
    return out, [v / s for v in t]

PRESETS = {"draft": dict(masters=[]), "standard": dict(masters=[("standard", 1)]), "max": dict(masters=[("standard", 1), ("max", 2)])}

def build(ids, preset):
    os.makedirs(os.path.join(HERE, "stickers"), exist_ok=True); os.makedirs(os.path.join(HERE, "previews"), exist_ok=True)
    areas = {}
    for i in ids:
        sp = SPECS[i - 1]
        m, cb = compose(sp, 1)
        ta = text_area(m, cb, FILLS[sp["fill"]])
        m, ta = normalize(m, ta, 1)
        store = m.convert("RGBa").resize((370, 320), Image.LANCZOS).convert("RGBA")
        store.save(os.path.join(HERE, "stickers", f"{i:02d}.png"), optimize=True)
        sta = [ta[0] / 2, ta[1] / 2, ta[2] / 2, ta[3] / 2]
        sta = [math.ceil(sta[0]), math.ceil(sta[1]), math.floor(sta[2]), math.floor(sta[3])]
        areas[f"{i:02d}"] = dict(name=sp["name"], layout=sp["layout"], card=sp["style"], box_px=sta,
                                 box_pct=[round(sta[0] / 370 * 100, 1), round(sta[1] / 320 * 100, 1), round(sta[2] / 370 * 100, 1), round(sta[3] / 320 * 100, 1)],
                                 size_px=[sta[2] - sta[0], sta[3] - sta[1]], rotation=0, align="center", sample=sp["sample"])
        sample_text(store, sta, sp["sample"]).save(os.path.join(HERE, "previews", f"{i:02d}.png"), optimize=True)
        for name, sc in PRESETS[preset]["masters"]:
            md = os.path.join(HERE, "masters", name); os.makedirs(md, exist_ok=True)
            (m if sc == 1 else normalize(compose(sp, sc)[0], ta, sc)[0]).save(os.path.join(md, f"{i:02d}.png"), optimize=True)
        print(i, sp["name"], sp["layout"], "text box", sta, areas[f"{i:02d}"]["size_px"])
    return areas

def main_tab():
    # main 240x240: Ranta peeking over a blank note (what the set is), tab 96x74: same, tighter
    sp = S_("main", "M", dict(mouth="grin", flame=1.2, glassb=1.05), "cream", "note", [pr("sparkle", 230, 250, 30), pr("sparkle", 515, 200, 24)])
    m, cb = compose(sp, 1)
    bb = m.getbbox(); m = m.crop(bb)
    def fit(img, w, h, margin):
        k = min((w - 2 * margin) / img.width, (h - 2 * margin) / img.height)
        im = img.convert("RGBa").resize((round(img.width * k), round(img.height * k)), Image.LANCZOS).convert("RGBA")
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2)); return out
    # main: square crop around Ranta + top of the card so he reads big
    fit(m, 240, 240, 8).save(os.path.join(HERE, "main.png"), optimize=True)
    fit(m, 96, 74, 2).save(os.path.join(HERE, "tab.png"), optimize=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    a = ap.parse_args(); ids = a.ids or list(range(1, len(SPECS) + 1))
    areas = build(ids, a.preset)
    if not a.ids:
        main_tab()
        json.dump({"spec": "LINE message stickers: one text box per sticker, set in LINE's style tool (box must stay inside the image). box_px = [left, top, right, bottom] on the 370x320 sticker.",
                   "stickers": areas}, open(os.path.join(HERE, "text_areas.json"), "w"), indent=1, ensure_ascii=False)
        print("main.png tab.png text_areas.json")
