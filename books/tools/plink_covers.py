#!/usr/bin/env python3
"""Plink series covers: one series look, own face per book (pre-launch cover pass, 2026-12-25).

Why: on the itch upload sheet (launch_kit/itch/books_upload_order.png) plink-B1 "Plink! Pop Comics" looked like
plink-G1 (same big centred Plink, pale sky, cream title) and did not say "comics" at a glance; plink-A1 had no
series mark. Same fix as tools/ranta_covers.py, with Plink's own colours.
Series look (all Plink books): Poppins Bold cream title with an ink stroke, a rounded series pill with the
Lanternfold mark ("A PLINK PICTURE BOOK" / "A PLINK COMIC BOOK"), Plink from the canon geometry (each book's own
art/ renders, never redrawn), the rainbow parade ribbon, "Lanternfold Studio" at the bottom.
Own face per book:
  plink-A1 picture book : night stage blue, the big quiet-drum scene (Plink + drum + the Grey's back), gold star glow
  plink-B1 comics       : candy pink + halftone + rainbow ribbon, a 2x2 grid of real panels from the strips,
                          hook line "Find the Grey's footprint in every comic!"
  plink-G1 activity     : sky blue + paint splats, the book's own half line-art / half painted scene shown as a
                          tilted colouring PAGE (white sheet, ink edge, hard shadow) on the ribbon, activity chips,
                          "Print at home - A4 + US Letter". Also art/cover_print.jpg (A4 2480x3508, Letter-safe) for
                          the cover page of the printable PDFs (cover.print_image in build_book.py).
Writes books/<id>/art/cover_series.jpg (1600x2560) + art/itch_series.jpg (1260x1000); book.json uses them
(cover.prebaked / itch_prebaked). Guards (from ranta_covers): ASCII text, every line fits its box, crops clamped.

  python3 books/tools/plink_covers.py [--preset draft|standard] [ids...]
"""
import os, sys
from PIL import Image, ImageDraw

import ranta_covers as rc
from ranta_covers import S, fit, text_c, pill, title_block, vgrad, load, footer, Overflow

INK = (43, 28, 60); CREAM = (255, 240, 196); WHITE = (255, 255, 255)
RAINBOW = [(239, 68, 68), (249, 146, 40), (250, 204, 21), (74, 196, 96), (56, 140, 240), (150, 90, 220)]


def ribbon(img, y, h, x0=0, x1=None):
    """the parade ribbon: 6 flat stripes, full width"""
    d = ImageDraw.Draw(img); x1 = img.width / rc.SCALE if x1 is None else x1; sh = h / len(RAINBOW)
    for i, c in enumerate(RAINBOW): d.rectangle((S(x0), S(y + i * sh), S(x1), S(y + (i + 1) * sh) + 1), fill=c)


# ------------------------------------------------------------------ plink-A1: night stage, one big scene
A1_SKY = ((22, 18, 52), (52, 44, 104))


def a1_art_block(img, art, y_art, W):
    top_col = tuple(int(v) for v in art.crop((0, 0, art.width, S(16))).resize((1, 1)).getpixel((0, 0)))
    img.paste(vgrad(W, y_art + 60, A1_SKY[0], top_col), (0, 0))
    img.paste(art, (0, S(y_art)))
    m = Image.linear_gradient("L").resize((art.width, S(140)))
    img.paste(vgrad(W, 140, top_col, top_col), (0, S(y_art)), Image.eval(m, lambda v: 255 - v))
    rc.snow(img, 70, 11, 0, y_art + 40, 2, 4)          # tiny stars (same dots as the book's sky)


def a1_cover():
    W, H = 1600, 2560; img = vgrad(W, H, *A1_SKY)
    art = load("plink-A1", "art/cover.png", (1600, 1792)); y_art = H - 1792
    a1_art_block(img, art, y_art, W)
    y = pill(img, W / 2, 120, "A PLINK PICTURE BOOK", (255, 226, 140), INK) / rc.SCALE
    y = title_block(img, ["Plink and the", "Quiet Drum"], y + 60, CREAM, 1380, 160, 96, stroke=8, stroke_fill=INK, shadow=(10, 8, 30))
    d = ImageDraw.Draw(img); t = "A loud little hero learns to listen"
    text_c(d, W / 2, y + 36, t, fit(d, t, "Poppins-Medium.ttf", 1300, 56, 34), (226, 222, 255))
    footer(img, 2440, (236, 232, 255)); return img


def a1_itch():
    W, H = 1260, 1000; img = load("plink-A1", "art/itch.png", (W, H))
    sh = vgrad(W, 440, (12, 10, 34), (12, 10, 34))
    m = Image.linear_gradient("L").resize((S(W), S(440))).point(lambda v: int(215 * (1 - v / 255) ** 1.3))
    img.paste(sh, (0, 0), m)
    y = pill(img, W / 2, 40, "A PLINK PICTURE BOOK", (255, 226, 140), INK, px=32) / rc.SCALE
    title_block(img, ["Plink and the", "Quiet Drum"], y + 20, CREAM, 1100, 116, 70, stroke=6, stroke_fill=INK, shadow=(10, 8, 30))
    return img


# ------------------------------------------------------------------ plink-B1: candy pink comic, 2x2 real panels
B1_BG, B1_DOT = (255, 168, 200), (255, 140, 182)
# panel, centre x of the crop window in the 1848x734 panel (chosen on the panel contact sheet so the bubble is whole)
# (panel, centre for the portrait cover window, centre for the wider itch window)
B1_PANELS = [("s01_p4", 510, 640), ("s05_p4", 820, 1090), ("s08_p4", 640, 700), ("s09_p4", 780, None)]
B1_ITCH_SWAP = {"s09_p4": ("s10_p3", 960)}      # the wide itch window cannot drop Finn's bubble from s09 -> use s10 there


def halftone(img, step, rmax):
    d = ImageDraw.Draw(img)
    for j, y in enumerate(range(0, img.height + S(step), S(step))):
        for x in range(-S(step), img.width + S(step), S(step)):
            xx = x + (S(step) // 2 if j % 2 else 0); r = S(rmax) * (0.4 + 0.6 * y / img.height)
            d.ellipse((xx - r, y - r, xx + r, y + r), fill=B1_DOT)


def panel_crop(name, cx, cw, ch):
    im = load("plink-B1", f"art/{name}.png"); PW, PH = im.size
    win_h = PH; win_w = win_h * cw / ch
    if win_w > PW: win_w = PW; win_h = win_w * ch / cw
    k = PW / 1848; x0 = min(max(cx * k - win_w / 2, 0), PW - win_w); y0 = (PH - win_h) / 2
    return im.crop((int(x0), int(y0), int(x0 + win_w), int(y0 + win_h))).resize((S(cw), S(ch)), Image.LANCZOS)


def b1_grid(img, x0, y0, w, h, gap, border, itch=False):
    cw = (w - gap) / 2; ch = (h - gap) / 2; d = ImageDraw.Draw(img)
    for i, (name, cx_c, cx_i) in enumerate(B1_PANELS):
        cx = cx_i if itch else cx_c
        if itch and name in B1_ITCH_SWAP: name, cx = B1_ITCH_SWAP[name]
        x = x0 + (i % 2) * (cw + gap); y = y0 + (i // 2) * (ch + gap)
        d.rectangle((S(x + 12), S(y + 14), S(x + cw + 12), S(y + ch + 14)), fill=INK)          # hard comic shadow
        img.paste(panel_crop(name, cx, int(cw), int(ch)), (S(x), S(y)))
        d.rectangle((S(x), S(y), S(x + cw), S(y + ch)), outline=INK, width=S(border))


def b1_cover():
    W, H = 1600, 2560; img = Image.new("RGB", (S(W), S(H)), B1_BG); halftone(img, 34, 7)
    ribbon(img, 1500, 150)                                   # parade ribbon runs behind the panel grid
    y = pill(img, W / 2, 120, "A PLINK COMIC BOOK", INK, (255, 226, 140)) / rc.SCALE
    y = title_block(img, ["Plink! Pop", "Comics"], y + 50, CREAM, 1400, 180, 100, stroke=12, stroke_fill=INK)
    d = ImageDraw.Draw(img); t = "16 funny four-panel comics"
    text_c(d, W / 2, y + 30, t, fit(d, t, "Poppins-Bold.ttf", 1300, 62, 36), INK)
    b1_grid(img, 100, 960, 1400, 1110, 44, 12)
    t = "Find the Grey's footprint in every comic!"
    f = fit(d, t, "Poppins-Bold.ttf", 1400, 64, 40); tw = d.textlength(t, font=f)
    d.rounded_rectangle((S(W / 2) - tw / 2 - S(40), S(2150), S(W / 2) + tw / 2 + S(40), S(2150) + f.size * 1.7), radius=S(36), fill=WHITE, outline=INK, width=S(6))
    text_c(d, W / 2, 2150 + f.size / rc.SCALE * 0.3, t, f, INK)
    footer(img, 2430, INK); return img


def b1_itch():
    W, H = 1260, 1000; img = Image.new("RGB", (S(W), S(H)), B1_BG); halftone(img, 28, 6)
    ribbon(img, 560, 110)
    y = pill(img, W / 2, 30, "A PLINK COMIC BOOK", INK, (255, 226, 140), px=30) / rc.SCALE
    title_block(img, ["Plink! Pop Comics"], y + 10, CREAM, 1160, 110, 64, stroke=8, stroke_fill=INK)
    b1_grid(img, 70, 290, 1120, 670, 30, 9, itch=True)
    return img


# ------------------------------------------------------------------ plink-G1: sky blue, a tilted colouring page
G1_SKY = ((70, 146, 232), (150, 205, 255)); G1_SPLATS = [(239, 68, 68), (250, 204, 21), (74, 196, 96), (150, 90, 220), (249, 146, 40)]
_G1 = None


def g1_scene(w, h):
    """the book's own cover scene (plink-G1/art/make_art.py cover_scene: canon Plink, half line art / half painted)"""
    global _G1
    if _G1 is None:
        import importlib.util
        sp = importlib.util.spec_from_file_location("g1_art", os.path.join(rc.BOOKS, "plink-G1", "art", "make_art.py"))
        _G1 = importlib.util.module_from_spec(sp); sp.loader.exec_module(_G1)
    return _G1.cover_scene(S(w), S(h)).convert("RGB")


def splats(img, n, seed, y0, y1, keep_out=()):
    d = ImageDraw.Draw(img); r = rc.random.Random(seed); done = 0; tries = 0
    while done < n and tries < 500:
        tries += 1; x = r.uniform(40, img.width / rc.SCALE - 40); y = r.uniform(y0, y1); rad = r.uniform(14, 34)
        if any(a - rad - 20 < x < b + rad + 20 and c - rad - 20 < y < e + rad + 20 for a, c, b, e in keep_out): continue
        col = G1_SPLATS[done % len(G1_SPLATS)]
        d.ellipse((S(x - rad), S(y - rad), S(x + rad), S(y + rad)), fill=col)
        for k in range(5):                                   # little drops around the blob
            a = r.uniform(0, 6.283); dd = rad * r.uniform(1.3, 1.8); rr_ = rad * r.uniform(.15, .3)
            cx = x + dd * rc.math.cos(a); cy = y + dd * rc.math.sin(a)
            d.ellipse((S(cx - rr_), S(cy - rr_), S(cx + rr_), S(cy + rr_)), fill=col)
        done += 1


def page_card(img, cx, cy, w, h, angle, label=None):
    """the scene on a white sheet with an ink edge + hard shadow, tilted by angle degrees"""
    pad = 26; sheet = Image.new("RGB", (S(w), S(h)), WHITE)
    sheet.paste(g1_scene(w - 2 * pad, h - 2 * pad), (S(pad), S(pad)))
    d = ImageDraw.Draw(sheet); d.rectangle((S(pad), S(pad), S(w - pad), S(h - pad)), outline=INK, width=S(5))
    d.rectangle((0, 0, S(w) - 1, S(h) - 1), outline=INK, width=S(8))
    if label:
        f = rc.font("Poppins-Bold.ttf", 54); tw = d.textlength(label, font=f); x0 = S(pad + 40); y0 = S(pad + 36)
        d.rounded_rectangle((x0, y0, x0 + tw + S(64), y0 + S(92)), radius=S(46), fill=WHITE, outline=INK, width=S(6))
        d.text((x0 + S(32), y0 + S(14)), rc.ascii_ok(label), font=f, fill=INK)
    m = Image.new("L", sheet.size, 255)
    sh = Image.new("RGB", sheet.size, INK).rotate(angle, expand=True, resample=Image.BICUBIC)
    shm = m.rotate(angle, expand=True, resample=Image.BICUBIC)
    sheet = sheet.rotate(angle, expand=True, resample=Image.BICUBIC); m = m.rotate(angle, expand=True, resample=Image.BICUBIC)
    x = S(cx) - sheet.width // 2; y = S(cy) - sheet.height // 2
    img.paste(sh, (x + S(18), y + S(22)), shm); img.paste(sheet, (x, y), m)


def chips(img, cx, y, words, px=46, gap=22):
    d = ImageDraw.Draw(img); f = rc.font("Poppins-Bold.ttf", px); h = S(px * 1.8); padx = S(px * .7)
    ws = [d.textlength(rc.ascii_ok(t), font=f) + 2 * padx for t in words]; tot = sum(ws) + S(gap) * (len(words) - 1)
    if tot > img.width - S(80): raise Overflow(f"chips {words} too wide")
    x = S(cx) - tot / 2
    for t, w in zip(words, ws):
        d.rounded_rectangle((x + S(6), S(y) + S(8), x + w + S(6), S(y) + h + S(8)), radius=h / 2, fill=INK)
        d.rounded_rectangle((x, S(y), x + w, S(y) + h), radius=h / 2, fill=WHITE, outline=INK, width=S(5))
        asc, desc = f.getmetrics(); d.text((x + padx, S(y) + (h - asc - desc) / 2 + S(2)), t, font=f, fill=INK); x += w + S(gap)
    return y + h / rc.SCALE


def g1_layout(H):
    """H = 2560 (store cover, 1600x2560) or 2263 (A4 print cover; Letter crops ~100 units at top and bottom).
    Two passes: pass 1 draws the text on a scratch image to measure it, pass 2 places splats/ribbon/card in the
    space that is left, so nothing can overlap (Overflow if the card gets too small)."""
    W = 1600; pr = H < 2400
    top = 150 if pr else 120; bottom = H - (150 if pr else 70)       # last usable y (print: Letter-safe)
    tmax = 150 if pr else 175

    def texts(img):
        y = pill(img, W / 2, top, "A PLINK ACTIVITY BOOK", (255, 226, 140), INK) / rc.SCALE
        y = title_block(img, ["Plink's", "Colour Parade"], y + 36, CREAM, 1400, tmax, 100, stroke=12, stroke_fill=INK)
        d = ImageDraw.Draw(img); t = "Colour, solve and play!"
        text_c(d, W / 2, y + 30, t, fit(d, t, "Poppins-Bold.ttf", 1300, 62, 40), WHITE, stroke=7, stroke_fill=INK)
        return y + 30 + 62 * 1.25

    def foot(img):                                            # bottom block, drawn upwards from `bottom`
        fy = bottom - 50; footer(img, fy, INK)
        ly = fy - 80; d = ImageDraw.Draw(img); t = "23 pages - print at home - A4 + US Letter"
        text_c(d, W / 2, ly, t, fit(d, t, "Poppins-Bold.ttf", 1360, 46, 32), INK)
        y2 = ly - 30 - 83; chips(img, W / 2, y2, ["Word search", "Spot 6", "Certificate"])
        y1 = y2 - 20 - 83; chips(img, W / 2, y1, ["Colouring", "Mazes", "Dot to dot"])
        return y1

    scratch = Image.new("RGB", (S(W), S(H))); y_text = texts(scratch); y_foot = foot(scratch)
    gap = 60; card_h = min(1240, y_foot - y_text - 2 * gap)
    if card_h < 820: raise Overflow(f"G1 card only {card_h} high (H={H})")
    card_cy = (y_text + y_foot) / 2
    img = vgrad(W, H, *G1_SKY)
    splats(img, 9, 4, 30, H - 60, keep_out=[(300, top - 30, 1300, y_text + 10),
           (100, card_cy - card_h / 2 - 40, 1500, card_cy + card_h / 2 + 60), (60, y_foot - 30, 1540, H - 30)])
    ribbon(img, card_cy - 75, 150)
    texts(img); foot(img)
    card_w = min(1340, card_h * 1.1)     # cover_scene sizes Plink by width: a wider card would cut his hat off
    page_card(img, W / 2, card_cy, card_w, card_h, -2.5, "Colour me in!")
    return img


def g1_cover(): return g1_layout(2560)


def g1_print():
    """A4 page cover (2480x3508); Letter (0.773) centre-crops ~100 units top + bottom -> layout keeps 110-2150 clear"""
    return g1_layout(2263).resize((2480, 3508), Image.LANCZOS)


def g1_itch():
    W, H = 1260, 1000; img = vgrad(W, H, *G1_SKY)
    ribbon(img, 560, 110)
    y = pill(img, W / 2, 30, "A PLINK ACTIVITY BOOK", (255, 226, 140), INK, px=30) / rc.SCALE
    title_block(img, ["Plink's Colour Parade"], y + 10, CREAM, 1160, 110, 64, stroke=8, stroke_fill=INK)
    page_card(img, W / 2, 630, 740, 660, -2)          # no label here: it would sit on the hat
    return img


SPEC = {"plink-A1": (a1_cover, a1_itch), "plink-B1": (b1_cover, b1_itch), "plink-G1": (g1_cover, g1_itch)}

if __name__ == "__main__":
    for bid in rc.ARGS or list(SPEC):
        cov, itch = SPEC[bid]
        out = os.path.join(rc.BOOKS, bid, "art")
        cov().save(os.path.join(out, "cover_series.jpg"), quality=92)
        itch().save(os.path.join(out, "itch_series.jpg"), quality=92)
        if bid == "plink-G1": g1_print().save(os.path.join(out, "cover_print.jpg"), quality=92)
        print(bid, "cover_series.jpg + itch_series.jpg" + (" + cover_print.jpg" if bid == "plink-G1" else ""), rc.PRESET)
