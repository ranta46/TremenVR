#!/usr/bin/env python3
"""Ranta series covers: one series look, three different faces (pre-launch cover pass, 2026-12-25).

Why: on the itch upload sheet (launch_kit/itch/books_upload_order.png) the three Ranta covers looked almost the same:
navy snowy roof, Ranta in the centre, cream title on top. A shopper scrolling itch sees three thumbnails of "one book".
Series look kept (same on all three): Poppins Bold title, a rounded series pill with the Lanternfold mark at the top,
Ranta from the CANON engine art (never redrawn), "Lanternfold Studio" at the bottom.
Own face per book (colour + composition + a format cue a shopper reads in one second):
  ranta-A1 picture book : icy night blue, one big full-bleed scene (Ranta + the cold mug)       pill "A RANTA PICTURE BOOK"
  ranta-B1 comics       : sunny comic yellow + halftone, a 2x2 grid of real panels from the strips pill "A RANTA COMIC BOOK"
  ranta-E1 stories      : deep plum + many little lights, the scene inside a gold storybook arch  pill "RANTA STORIES"

Writes books/<id>/art/cover_series.jpg (1600x2560) and art/itch_series.jpg (1260x1000); book.json uses them as
cover.image (prebaked) and cover.itch_image (itch_prebaked). Source art = each book's own art/ files (engine stills).
Guards: ASCII text; every text line must fit its box (Overflow) ; panel crop windows are clamped inside the panel.

  python3 books/tools/ranta_covers.py [--preset draft|standard] [ids...]
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); BOOKS = os.path.dirname(HERE); FONTS = os.path.join(HERE, "fonts")
MARK = os.path.join(BOOKS, "..", "launch_kit", "brand", "lanternfold_mark_transparent_1024.png")
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
PRESET = sys.argv[sys.argv.index("--preset") + 1] if "--preset" in sys.argv else "standard"
if PRESET in ARGS: ARGS.remove(PRESET)
SCALE = {"draft": 0.5, "standard": 1.0}[PRESET]
INK = (30, 24, 52); CREAM = (255, 226, 168); WHITE = (255, 255, 255)


class Overflow(Exception):
    pass


def S(v): return int(round(v * SCALE))
def font(name, px): return ImageFont.truetype(os.path.join(FONTS, name), max(8, S(px)))
def ascii_ok(t):
    if any(ord(c) > 126 for c in t): raise ValueError(f"non-ASCII text: {t!r}")
    return t


def fit(d, text, name, max_w, max_px, min_px):
    """largest font size (<= max_px) at which text fits max_w on one line; Overflow below min_px"""
    ascii_ok(text)
    px = max_px
    while px >= min_px:
        f = font(name, px)
        if d.textlength(text, font=f) <= S(max_w): return f
        px -= 2
    raise Overflow(f"{text!r} does not fit {max_w}px at {min_px}px")


def text_c(d, cx, y, text, f, fill, stroke=0, stroke_fill=None, shadow=None):
    w = d.textlength(text, font=f); x = S(cx) - w / 2
    if shadow: d.text((x + S(5), S(y) + S(6)), text, font=f, fill=shadow, stroke_width=S(stroke), stroke_fill=shadow)
    d.text((x, S(y)), text, font=f, fill=fill, stroke_width=S(stroke), stroke_fill=stroke_fill)


def pill(img, cx, y, label, bg, fg, px=40):
    d = ImageDraw.Draw(img); f = fit(d, label, "Poppins-Bold.ttf", 1000, px, 24)
    tw = d.textlength(label, font=f); ic = S(px * 1.45); padx = S(px * 0.8); h = S(px * 1.9)
    w = tw + ic + padx * 2 + S(px * 0.35); x0 = S(cx) - w / 2; y0 = S(y)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=h / 2, fill=bg)
    m = Image.open(MARK).convert("RGBA").resize((ic, ic), Image.LANCZOS)
    img.paste(m, (int(x0 + padx * 0.7), int(y0 + (h - ic) / 2)), m)
    asc, desc = f.getmetrics()
    d.text((x0 + padx * 0.7 + ic + S(px * 0.35), y0 + (h - asc - desc) / 2 + S(2)), label, font=f, fill=fg)
    return y0 + h


def title_block(img, lines, y, color, max_w, max_px, min_px, lh=1.08, **kw):
    d = ImageDraw.Draw(img)
    f = min((fit(d, ln, "Poppins-Bold.ttf", max_w, max_px, min_px) for ln in lines), key=lambda f: f.size)
    W = img.width / SCALE
    for ln in lines:
        text_c(d, W / 2, y, ln, f, color, **kw); y += f.size / SCALE * lh
    return y


def vgrad(w, h, top, bot):
    g = Image.linear_gradient("L").resize((S(w), S(h)))
    return Image.composite(Image.new("RGB", g.size, bot), Image.new("RGB", g.size, top), g)


def load(bid, rel, size=None):
    im = Image.open(os.path.join(BOOKS, bid, rel)).convert("RGB")
    return im.resize((S(size[0]), S(size[1])), Image.LANCZOS) if size else im


def footer(img, y, color):
    d = ImageDraw.Draw(img); text_c(d, img.width / SCALE / 2, y, "Lanternfold Studio", font("Poppins-Medium.ttf", 40), color)


# ------------------------------------------------------------------ ranta-A1: icy blue, one big scene
A1_SKY = ((8, 12, 40), (40, 52, 104))


def snow(img, n, seed, y0, y1, smin=3, smax=8):
    d = ImageDraw.Draw(img, "RGBA"); r = random.Random(seed)
    for _ in range(n):
        x = r.uniform(0, img.width); y = r.uniform(S(y0), S(y1)); s = S(r.uniform(smin, smax))
        d.ellipse((x - s, y - s, x + s, y + s), fill=(235, 242, 255, r.randint(110, 220)))


def a1_cover():
    W, H = 1600, 2560; img = vgrad(W, H, *A1_SKY)
    art = load("ranta-A1", "art/cover.png", (1600, 1792)); y_art = H - 1792
    top_col = tuple(int(v) for v in art.crop((0, 0, art.width, S(20))).resize((1, 1)).getpixel((0, 0)))
    img.paste(vgrad(W, y_art + 80, A1_SKY[0], top_col), (0, 0))
    mask = Image.linear_gradient("L").resize((S(W), S(160)))
    img.paste(art, (0, S(y_art))); img.paste(vgrad(W, 160, top_col, top_col), (0, S(y_art)), Image.eval(mask, lambda v: 255 - v))
    snow(img, 120, 5, 0, y_art + 80)
    y = pill(img, W / 2, 120, "A RANTA PICTURE BOOK", (206, 226, 255), INK) / SCALE
    y = title_block(img, ["Ranta and the", "Cold Little Mug"], y + 70, CREAM, 1380, 150, 90, shadow=(6, 8, 26))
    d = ImageDraw.Draw(img); text_c(d, W / 2, y + 40, "A warm winter picture book", fit(d, "A warm winter picture book", "Poppins-Medium.ttf", 1300, 58, 36), (220, 230, 255))
    footer(img, 2440, (236, 240, 255)); return img


def a1_itch():
    W, H = 1260, 1000; img = load("ranta-A1", "art/itch.png", (W, H))
    sh = vgrad(W, 470, (6, 8, 30), (6, 8, 30)); m = Image.linear_gradient("L").resize((S(W), S(470))).point(lambda v: int(220 * (1 - v / 255) ** 1.3))
    img.paste(sh, (0, 0), m)
    y = pill(img, W / 2, 44, "A RANTA PICTURE BOOK", (206, 226, 255), INK, px=34) / SCALE
    title_block(img, ["Ranta and the", "Cold Little Mug"], y + 26, CREAM, 1120, 116, 70, shadow=(6, 8, 26))
    return img


# ------------------------------------------------------------------ ranta-B1: comic yellow, 2x2 real panels
B1_YEL, B1_DOT = (255, 206, 58), (255, 178, 40)
# panel, centre x of the crop window (px in the 1848x734 panel), checked by eye on the contact sheet
B1_PANELS = [("s01_p3", 950), ("s07_p3", 900), ("s03_p3", 590), ("s14_p1", 930)]


def halftone(img, step=34, rmax=7, seed=0):
    d = ImageDraw.Draw(img)
    for j, y in enumerate(range(0, img.height + S(step), S(step))):
        for x in range(-S(step), img.width + S(step), S(step)):
            xx = x + (S(step) // 2 if j % 2 else 0); r = S(rmax) * (0.45 + 0.55 * y / img.height)
            d.ellipse((xx - r, y - r, xx + r, y + r), fill=B1_DOT)


def panel_crop(name, cx, cw, ch):
    im = load("ranta-B1", f"art/{name}.png"); PW, PH = im.size
    win_h = PH; win_w = win_h * cw / ch
    if win_w > PW: win_w = PW; win_h = win_w * ch / cw
    k = PW / 1848; x0 = cx * k - win_w / 2; y0 = (PH - win_h) / 2
    x0 = min(max(x0, 0), PW - win_w)                   # wider windows (itch) slide back inside the panel
    return im.crop((int(x0), int(y0), int(x0 + win_w), int(y0 + win_h))).resize((S(cw), S(ch)), Image.LANCZOS)


def b1_grid(img, x0, y0, w, h, gap, border, tilt=True):
    cw = (w - gap) / 2; ch = (h - gap) / 2; d = ImageDraw.Draw(img)
    for i, (name, cx) in enumerate(B1_PANELS):
        x = x0 + (i % 2) * (cw + gap); y = y0 + (i // 2) * (ch + gap)
        d.rectangle((S(x + 12), S(y + 14), S(x + cw + 12), S(y + ch + 14)), fill=(196, 120, 20))      # drop shadow
        img.paste(panel_crop(name, cx, int(cw), int(ch)), (S(x), S(y)))
        d.rectangle((S(x), S(y), S(x + cw), S(y + ch)), outline=INK, width=S(border))


def b1_cover():
    W, H = 1600, 2560; img = Image.new("RGB", (S(W), S(H)), B1_YEL); halftone(img)
    y = pill(img, W / 2, 120, "A RANTA COMIC BOOK", INK, (255, 236, 150)) / SCALE
    y = title_block(img, ["Ranta: Tiny", "Light Comics"], y + 60, INK, 1400, 170, 100, stroke=10, stroke_fill=WHITE)
    d = ImageDraw.Draw(img)
    text_c(d, W / 2, y + 34, "16 silent four-panel comics", fit(d, "16 silent four-panel comics", "Poppins-Bold.ttf", 1300, 60, 36), INK)
    b1_grid(img, 100, 940, 1400, 1120, 44, 12)
    text_c(d, W / 2, 2160, "No words. Big feelings.", fit(d, "No words. Big feelings.", "Poppins-Bold.ttf", 1300, 76, 44), INK)
    footer(img, 2420, INK); return img


def b1_itch():
    W, H = 1260, 1000; img = Image.new("RGB", (S(W), S(H)), B1_YEL); halftone(img, step=28, rmax=6)
    y = pill(img, W / 2, 34, "A RANTA COMIC BOOK", INK, (255, 236, 150), px=30) / SCALE
    title_block(img, ["Ranta: Tiny Light Comics"], y + 14, INK, 1160, 96, 60, stroke=7, stroke_fill=WHITE)
    b1_grid(img, 70, 290, 1120, 670, 30, 9)
    return img


# ------------------------------------------------------------------ ranta-E1: plum + little lights, storybook arch
E1_TOP, E1_BOT, GOLD = (34, 14, 50), (92, 36, 78), (232, 186, 102)


def little_lights(img, n, seed, avoid=None):
    r = random.Random(seed); glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(glow)
    for _ in range(n):
        x = r.uniform(0, img.width); y = r.uniform(0, img.height)
        if avoid and avoid(x / SCALE, y / SCALE): continue
        s = S(r.choice([3, 4, 5, 6, 8, 11])); c = r.choice([(255, 206, 120), (255, 230, 170), (255, 170, 110)])
        d.ellipse((x - s * 3, y - s * 3, x + s * 3, y + s * 3), fill=c + (40,)); d.ellipse((x - s, y - s, x + s, y + s), fill=c + (235,))
    glow = glow.filter(ImageFilter.GaussianBlur(S(1.2))); base = img.convert("RGBA"); base.alpha_composite(glow); return base.convert("RGB")


def arch_mask(w, h):
    m = Image.new("L", (S(w), S(h)), 0); d = ImageDraw.Draw(m); r = w / 2
    d.pieslice((0, 0, S(w), S(w)), 180, 360, fill=255); d.rectangle((0, S(r), S(w), S(h)), fill=255); return m


def e1_arch(img, x0, y0, w, h, art, art_y):
    """art scaled to the arch width, bottom part shown (whole group of friends), gold double frame"""
    a = art.resize((S(w), int(art.height * S(w) / art.width)), Image.LANCZOS)
    ay = int(min(max(S(art_y), 0), a.height - S(h)))
    if a.height - ay < S(h): raise Overflow("arch art too short")
    img.paste(a.crop((0, ay, S(w), ay + S(h))), (S(x0), S(y0)), arch_mask(w, h))
    d = ImageDraw.Draw(img)
    for off, wd in ((-14, 10), (-34, 4)):
        r = w / 2 - off
        d.arc((S(x0 + off), S(y0 + off), S(x0 + w - off), S(y0 + w - off)), 180, 360, fill=GOLD, width=S(wd))
        for xx in (x0 + off, x0 + w - off - wd):
            d.rectangle((S(xx), S(y0 + w / 2), S(xx + wd), S(y0 + h - off)), fill=GOLD)
        d.rectangle((S(x0 + off), S(y0 + h - off - wd), S(x0 + w - off), S(y0 + h - off)), fill=GOLD)


def e1_cover():
    W, H = 1600, 2560; img = vgrad(W, H, E1_TOP, E1_BOT)
    ax, ay, aw, ah = 200, 760, 1200, 1560
    img = little_lights(img, 260, 9, avoid=lambda x, y: (ax - 50 < x < ax + aw + 50 and ay - 50 < y < ay + ah + 50) or (130 < x < 1470 and 90 < y < 600))
    y = pill(img, W / 2, 120, "RANTA STORIES", (246, 200, 214), INK) / SCALE
    y = title_block(img, ["Little Lights"], y + 60, CREAM, 1380, 190, 110, shadow=(20, 6, 30))
    d = ImageDraw.Draw(img)
    text_c(d, W / 2, y + 40, "Six warm stories about Ranta", fit(d, "Six warm stories about Ranta", "Poppins-Medium.ttf", 1300, 60, 36), (246, 214, 226))
    e1_arch(img, ax, ay, aw, ah, load("ranta-E1", "art/cover.png"), 2560 * aw / 1600 - ah)
    footer(img, 2420, (246, 214, 226)); return img


def e1_itch():
    W, H = 1260, 1000; img = vgrad(W, H, E1_TOP, E1_BOT)
    ax, ay, aw, ah = 610, 120, 600, 840
    img = little_lights(img, 120, 4, avoid=lambda x, y: x > ax - 50 or (40 < x < 560 and 50 < y < 720))
    pill(img, 300, 70, "RANTA STORIES", (246, 200, 214), INK, px=30)
    d = ImageDraw.Draw(img); f = fit(d, "Little", "Poppins-Bold.ttf", 520, 150, 90)
    for i, ln in enumerate(["Little", "Lights"]): text_c(d, 300, 300 + i * 165, ln, f, CREAM, shadow=(20, 6, 30))
    text_c(d, 300, 650, "Six warm stories", fit(d, "Six warm stories", "Poppins-Medium.ttf", 520, 48, 30), (246, 214, 226))
    art = load("ranta-E1", "art/cover.png")
    e1_arch(img, ax, ay, aw, ah, art, 2560 * aw / 1600 - ah)
    return img


SPEC = {"ranta-A1": (a1_cover, a1_itch), "ranta-B1": (b1_cover, b1_itch), "ranta-E1": (e1_cover, e1_itch)}

if __name__ == "__main__":
    for bid in ARGS or list(SPEC):
        cov, itch = SPEC[bid]
        out = os.path.join(BOOKS, bid, "art")
        cov().save(os.path.join(out, "cover_series.jpg"), quality=92)
        itch().save(os.path.join(out, "itch_series.jpg"), quality=92)
        print(bid, "cover_series.jpg + itch_series.jpg", PRESET)
