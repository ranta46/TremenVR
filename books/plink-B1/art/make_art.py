"""plink-B1 "Plink! Pop Comics" - panel art for 16 four-panel strips (script: ../script.md).
Plink is drawn ONLY with the canonical cairo geometry (goods/line/plink/make_stickers.py plink(), = paintparade
marketing/plink.py sprite()); residents use the game's drawMember look (+ book moods flat/shock/sad/closed, same face style).
Speech bubbles are drawn here (Fredoka Bold = the game's font, OFL) so the text is part of the art; the dialogue also goes
into book.json as EPUB alt text. Running hook: one small grey footprint of the Grey hides in every strip.
Usage: python3 books/plink-B1/art/make_art.py [--preset draft|standard] [strip numbers...]   -> art/sNN_pK.png, cover, itch, book.json
"""
import os, sys, math, json, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "..", "..", "goods", "line", "plink"))
import make_stickers as ms
from make_stickers import (plink, splat, sparkle, heart, drop, burst, hlines, note, flame, trail, moon, star_path, fill_ink,
                           pixel, rr, to_pil, INK, INK8, RAINBOW, PINK, RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET, hexc)

FONT = os.path.join(ROOT, "..", "..", "goods", "line", "plink", "Fredoka-Bold.ttf")
PRESET = "standard"
CW, CH = 1848, 734          # panel canvas = 1.5x the panel box on a 1400x2400 page (1232x489)
GY = 690                    # ground line
GREY = (.62, .62, .66)

# ------------------------------------------------------------------ actors
def pl(c, x, R=150, gy=GY, **kw):
    cy = gy - R * 1.05; plink(c, x, cy, R, **kw); return (x, cy - R * .2)

def gold_pl(c, x, R=150, **kw):
    old = list(ms.RAINBOW)
    ms.RAINBOW[:] = [(1, .93, .55), (1, .82, .25), (.95, .7, .15), (1, .88, .4), (.9, .65, .12), (1, .95, .65)]
    try: return pl(c, x, R, **kw)
    finally: ms.RAINBOW[:] = old

MEMBERS = {"Bun": ("#ff7ac6", 1), "Petal": ("#ff4d5e", 4), "Scoop": ("#f6f1e7", 2), "Finn": ("#3a86ff", 0), "Dot": ("#9b6bff", 6), "Tock": ("#b8743a", 7)}
def mem(c, name, x, r=105, mood="smile", gy=GY, look=.03, tilt=0):
    """game drawMember look; moods: smile happy flat shock sad closed laugh"""
    col, a = MEMBERS[name]; ink2 = (.17, .09, .2); w = r * .09; y = gy - r * .78
    c.save(); c.translate(x, y + r * .76); c.rotate(tilt); c.translate(0, -r * .76)
    c.save(); c.translate(0, r * .78); c.scale(1, .2); c.set_source_rgba(0, 0, 0, .16); c.arc(0, 0, r * .85, 0, 7); c.fill(); c.restore()
    c.new_path(); c.move_to(-r, r * .2); c.curve_to(-r, -r * 1.2, r, -r * 1.2, r, r * .2); c.curve_to(r, r * .95, -r, r * .95, -r, r * .2); c.close_path()
    c.set_source_rgb(*hexc(col)); c.fill_preserve(); c.set_source_rgb(*ink2); c.set_line_width(w); c.stroke()
    c.set_source_rgba(1, 1, 1, .35); c.arc(-r * .4, -r * .45, r * .22, 0, 7); c.fill()
    dk = (.11, .1, .17); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for d in (-.32, .32):
        if mood in ("happy", "laugh"):
            c.set_source_rgb(*dk); c.set_line_width(r * .08); c.arc(d * r, -r * .06, r * .12, math.pi + .35, 2 * math.pi - .35); c.stroke()
        elif mood == "closed":
            c.set_source_rgb(*dk); c.set_line_width(r * .07); c.arc(d * r, -r * .14, r * .12, .4, math.pi - .4); c.stroke()
        else:
            big = 1.22 if mood == "shock" else 1
            c.set_source_rgb(1, 1, 1); c.save(); c.translate(d * r, -r * .12); c.scale(.17 / .2 * big, big); c.arc(0, 0, r * .2, 0, 7); c.restore(); c.fill()
            c.set_source_rgb(*dk); c.arc(d * r + r * look * 3, -r * .08, r * (.06 if mood == "shock" else .09), 0, 7); c.fill()
            if mood == "flat":
                c.set_source_rgb(*hexc(col)); c.rectangle(d * r - r * .2, -r * .36, r * .4, r * .22); c.fill()
                c.set_source_rgb(*dk); c.set_line_width(r * .06); c.move_to(d * r - r * .17, -r * .14); c.line_to(d * r + r * .17, -r * .14); c.stroke()
            if mood == "sad":
                c.set_source_rgb(*dk); c.set_line_width(r * .05); c.move_to(d * r - r * .15 * (1 if d < 0 else -1), -r * .42); c.line_to(d * r + r * .12 * (1 if d < 0 else -1), -r * .36); c.stroke()
    c.set_source_rgb(*dk); c.set_line_width(r * .075)
    if mood == "flat": c.move_to(-r * .13, r * .2); c.line_to(r * .13, r * .2); c.stroke()
    elif mood == "shock": c.save(); c.translate(0, r * .24); c.scale(1, 1.25); c.arc(0, 0, r * .1, 0, 7); c.restore(); c.fill()
    elif mood == "sad": c.arc(0, r * .34, r * .13, math.pi + .5, 2 * math.pi - .5); c.stroke()
    elif mood == "laugh":
        c.move_to(-r * .2, r * .1); c.curve_to(-r * .16, r * .45, r * .16, r * .45, r * .2, r * .1); c.close_path(); c.fill()
    else: c.arc(0, r * .18, r * .16, .3, math.pi - .3); c.stroke()
    c.set_source_rgb(*ink2); c.set_line_width(w * .8)
    if a == 1:
        c.set_source_rgb(.23, .14, .25); c.rectangle(-r * .35, -r * 1.45, r * .7, r * .6); c.fill(); c.rectangle(-r * .55, -r * .9, r * 1.1, r * .14); c.fill()
        c.set_source_rgb(1, .82, .25); c.rectangle(-r * .35, -r * 1.02, r * .7, r * .12); c.fill()
    elif a == 2:
        c.move_to(r * .25, -r * .85); c.line_to(r * .75, -r * 1.1); c.line_to(r * .75, -r * .6); c.close_path()
        c.move_to(r * .25, -r * .85); c.line_to(-r * .25, -r * 1.1); c.line_to(-r * .25, -r * .6); c.close_path(); fill_ink(c, (1, .3, .37), w * .8)
    elif a == 4:
        c.save(); c.translate(r * .15, -r * 1.05); c.rotate(.6); c.scale(.5, 1); c.arc(0, 0, r * .36, 0, 7); c.restore(); fill_ink(c, GREEN, w * .8)
    elif a == 6:
        c.set_source_rgb(1, 1, 1); c.rectangle(-r * .93, -r * .6, r * 1.86, r * .16); c.fill(); c.set_source_rgb(1, .3, .37); c.rectangle(-r * .93, -r * .55, r * 1.86, r * .06); c.fill()
    elif a == 7:
        c.move_to(0, -r * .85); c.line_to(r * .1, -r * 1.35); c.stroke(); c.arc(r * .1, -r * 1.4, r * .13, 0, 7); fill_ink(c, YELLOW, w * .8)
    c.restore()
    return (x, y - r * .1)

# ------------------------------------------------------------------ props
def blob(c, x, y, r, col, eyes=True):
    c.arc(x, y, r, 0, 7); fill_ink(c, col, max(3, r * .12))
    c.set_source_rgba(1, 1, 1, .5); c.arc(x - r * .38, y - r * .38, r * .22, 0, 7); c.fill()
    if eyes:
        c.set_source_rgb(*INK)
        for d in (-.3, .3): c.arc(x + d * r, y - r * .05, r * .11, 0, 7); c.fill()

def footprint(c, x, y, s, rot=0, col=GREY):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.save(); c.scale(1, .62); c.arc(0, 0, s, 0, 7); c.restore(); fill_ink(c, col, max(3, s * .1))
    for k in (-1, 0, 1):
        c.arc(k * s * .62, -s * .78 - (0 if k else s * .12), s * .26, 0, 7); fill_ink(c, col, max(3, s * .08))
    c.restore()

COLMAP = {"r": RED, "o": ORANGE, "y": YELLOW, "g": GREEN, "b": BLUE, "p": PINK, "v": VIOLET, "w": (.97, .95, .91), "n": (.72, .45, .23), "x": GREY}
HEART = [".rr.rr.", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]
def board(c, x, y, cell, rows, grey_cells=(), done=()):
    H_ = len(rows); W_ = len(rows[0])
    rr(c, x - cell * .5, y - cell * .5, W_ * cell + cell, H_ * cell + cell, cell * .4); fill_ink(c, (.98, .96, .92), cell * .12)
    c.set_source_rgb(.55, .4, .3); c.set_line_width(cell * .25)
    c.move_to(x + cell, y + H_ * cell + cell * .5); c.line_to(x + cell * .3, y + H_ * cell + cell * 3.2); c.stroke()
    c.move_to(x + (W_ - 1) * cell, y + H_ * cell + cell * .5); c.line_to(x + (W_ - .3) * cell, y + H_ * cell + cell * 3.2); c.stroke()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".": continue
            col = GREY if (i, j) in grey_cells else COLMAP[ch]
            c.rectangle(x + i * cell, y + j * cell, cell, cell); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()

def bench(c, x, w, cushion=False):
    y = GY - 70
    c.set_source_rgb(*INK); c.set_line_width(14)
    for k in (-.4, .4): c.move_to(x + k * w, y); c.line_to(x + k * w, GY); c.stroke()
    rr(c, x - w / 2, y - 22, w, 30, 10); fill_ink(c, (.75, .5, .3), 6)
    rr(c, x - w / 2, y - 120, w, 26, 10); fill_ink(c, (.75, .5, .3), 6)
    for k in (-.35, .35): c.set_source_rgb(*INK); c.set_line_width(12); c.move_to(x + k * w, y - 95); c.line_to(x + k * w, y - 22); c.stroke()
    if cushion:
        rr(c, x - 75, y - 52, 150, 38, 16); fill_ink(c, PINK, 6)

def flower(c, x, yb, s, bloom=1.0):
    c.set_source_rgb(*INK); c.set_line_width(s * .12); c.move_to(x, yb - s * .6); c.line_to(x, yb - s * 1.6); c.stroke()
    c.set_source_rgb(*GREEN); c.set_line_width(s * .07); c.move_to(x, yb - s * .6); c.line_to(x, yb - s * 1.6); c.stroke()
    for k in range(6):
        a = k * math.pi / 3
        c.save(); c.translate(x + math.cos(a) * s * .32 * bloom, yb - s * 1.75 + math.sin(a) * s * .32 * bloom); c.rotate(a); c.scale(1, .65)
        c.arc(0, 0, s * .26 * bloom, 0, 7); c.restore(); fill_ink(c, RED, s * .05)
    c.arc(x, yb - s * 1.75, s * .17, 0, 7); fill_ink(c, YELLOW, s * .05)
    c.move_to(x - s * .5, yb - s * .65); c.line_to(x + s * .5, yb - s * .65); c.line_to(x + s * .38, yb); c.line_to(x - s * .38, yb); c.close_path(); fill_ink(c, (.85, .45, .3), s * .06)

def petal(c, x, y, s, rot, col=RED):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1, .55); c.arc(0, 0, s, 0, 7); c.restore(); fill_ink(c, col, max(3, s * .14))

def scoop(c, x, y, r, col):
    c.arc(x, y, r, 0, 7); fill_ink(c, col, r * .1)
    c.set_source_rgba(1, 1, 1, .45); c.arc(x - r * .35, y - r * .35, r * .2, 0, 7); c.fill()

def cone_only(c, x, yb, s):
    c.move_to(x - s * .5, yb - s * 1.1); c.line_to(x + s * .5, yb - s * 1.1); c.line_to(x, yb); c.close_path(); fill_ink(c, (.85, .6, .32), s * .08)
    c.set_source_rgb(.7, .45, .22); c.set_line_width(s * .04)
    for k in (-1, 0, 1): c.move_to(x + k * s * .2 - s * .15, yb - s * 1.05); c.line_to(x + k * s * .2 + s * .1, yb - s * .45); c.stroke()

def wcan(c, x, y):
    c.save(); c.translate(x, y); c.rotate(-.5)
    rr(c, -55, -45, 110, 90, 16); fill_ink(c, BLUE, 7)
    c.move_to(-50, 10); c.line_to(-130, -40); c.line_to(-122, -55); c.line_to(-45, -15); c.close_path(); fill_ink(c, BLUE, 6)
    c.set_source_rgb(*INK); c.set_line_width(12); c.new_path(); c.arc(55, 0, 38, -1.4, 1.4); c.stroke()
    c.restore()

def spin_arcs(c, x, y, r, n=3, w=10):
    c.set_source_rgb(*INK); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(n):
        a0 = k * 2 * math.pi / n; c.new_path(); c.arc(x, y, r, a0, a0 + 1.3); c.stroke()

def wind(c, x0, x1, ys, w=10, col=INK):
    c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for y in ys: c.move_to(x0, y); c.line_to(x1, y); c.stroke()

def zz(c, x, y, s):
    for k in range(3):
        q = s * (1 - k * .25); xx, yy = x + k * s * .9, y - k * s * 1.0
        c.set_source_rgb(*INK); c.set_line_width(q * .18); c.move_to(xx, yy - q); c.line_to(xx + q, yy - q); c.line_to(xx, yy); c.line_to(xx + q, yy); c.stroke()

# ------------------------------------------------------------------ backgrounds
def sky(c, top, bot, ground, grey=False):
    g = cairo.LinearGradient(0, 0, 0, GY); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.rectangle(0, 0, CW, GY); c.set_source(g); c.fill()
    c.rectangle(0, GY, CW, CH - GY); c.set_source_rgb(*ground); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(5); c.move_to(0, GY); c.line_to(CW, GY); c.stroke()

HOUSE = [(1, .78, .85), (1, .88, .62), (.72, .9, .78), (.75, .83, 1), (.86, .78, 1), (1, .8, .68)]
def town(c, seed=1, grey=False, alpha=.55):
    rnd = random.Random(seed); x = -40
    while x < CW:
        w = rnd.randint(170, 260); h = rnd.randint(180, 330); col = HOUSE[rnd.randrange(6)]
        if grey: v = sum(col) / 3 * .85; col = (v, v, v + .02)
        c.save(); c.push_group()
        rr(c, x, GY - h, w, h + 10, 14); fill_ink(c, col, 5)
        c.move_to(x - 12, GY - h + 4); c.line_to(x + w / 2, GY - h - 70); c.line_to(x + w + 12, GY - h + 4); c.close_path()
        rc = (col[0] * .8, col[1] * .75, col[2] * .8); fill_ink(c, rc, 5)
        for wy in range(GY - h + 40, GY - 70, 90):
            for wx in (x + w * .22, x + w * .6):
                rr(c, wx, wy, w * .18, 48, 8); fill_ink(c, (.98, .95, .82) if not grey else (.85, .85, .87), 4)
        c.pop_group_to_source(); c.paint_with_alpha(alpha); c.restore()
        x += w + rnd.randint(20, 70)

def bg_day(c, seed=1):  sky(c, (.78, .9, 1), (1, .96, .9), (.98, .9, .78)); town(c, seed)
def bg_warm(c, seed=1): sky(c, (1, .93, .85), (1, .84, .74), (.95, .82, .68)); town(c, seed, alpha=.4)
def bg_park(c, seed=1): sky(c, (.82, .94, 1), (.93, .98, .9), (.7, .88, .62))
def bg_night(c, seed=1):
    sky(c, (.12, .12, .3), (.27, .25, .5), (.35, .32, .52)); town(c, seed, alpha=.3)
    rnd = random.Random(seed)
    for _ in range(16): sparkle(c, rnd.uniform(40, CW - 40), rnd.uniform(30, 360), rnd.uniform(9, 17), (.95, .95, 1))
def bg_grey(c, seed=1): sky(c, (.78, .78, .8), (.86, .86, .87), (.7, .7, .72)); town(c, seed, grey=True, alpha=.7)
def bg_hue(c, seed=1):  sky(c, (.7, .88, 1), (1, .93, .85), (.75, .9, .6)); town(c, seed, alpha=.95)

# ------------------------------------------------------------------ bubbles (PIL)
def B(text, cx, cy, tail=None, style="say", maxw=700, size=84, stop=None):
    return dict(text=text, cx=cx, cy=cy, tail=tail, style=style, maxw=maxw, size=size, stop=stop)

def wrapf(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def draw_bubble(img, b):
    ms.check_english(b["text"])
    f = ImageFont.truetype(FONT, b["size"]); d = ImageDraw.Draw(img)
    lines = wrapf(d, b["text"], f, b["maxw"]); lh = b["size"] * 1.12
    tw = max(d.textlength(l, font=f) for l in lines); th = lh * len(lines)
    padx, pady = b["size"] * .55, b["size"] * .42
    if b["style"] == "shout": padx, pady = b["size"] * .95, b["size"] * .75
    bw, bh = tw + 2 * padx, th + 2 * pady
    cx = min(max(b["cx"], bw / 2 + 24), CW - bw / 2 - 24); cy = min(max(b["cy"], bh / 2 + 20), CH - bh / 2 - 20)
    x0, y0, x1, y1 = cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2
    mask = Image.new("L", img.size, 0); md = ImageDraw.Draw(mask)
    fill = (255, 255, 255); tcol = INK8
    if b["style"] == "nar":
        md.rectangle((x0, y0, x1, y1), fill=255); fill = (255, 226, 120)
    elif b["style"] == "shout":
        pts = []; n = 22
        for i in range(n * 2):
            a = math.pi * i / n; k = 1 if i % 2 == 0 else .8
            pts.append((cx + math.cos(a) * bw * .56 * k, cy + math.sin(a) * bh * .62 * k))
        md.polygon(pts, fill=255)
    else:
        md.rounded_rectangle((x0, y0, x1, y1), radius=min(bh / 2, b["size"] * .8), fill=255)
    if b["tail"] and b["style"] != "nar":
        tx, ty = b["tail"]; dx, dy = tx - cx, ty - cy; L = math.hypot(dx, dy) or 1
        stop = b["stop"] if b["stop"] is not None else 120
        ex, ey = tx - dx / L * stop, ty - dy / L * stop
        nx, ny = -dy / L, dx / L; wb = min(bw, bh) * .2
        md.polygon([(cx + nx * wb, cy + ny * wb), (cx - nx * wb, cy - ny * wb), (ex, ey)], fill=255)
    ink = mask.filter(ImageFilter.MaxFilter(13))
    img.paste(Image.new("RGB", img.size, INK8), (0, 0), ink)
    img.paste(Image.new("RGB", img.size, fill), (0, 0), mask)
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        d.text((cx, y0 + pady + lh * i + lh / 2), l, font=f, fill=tcol, anchor="mm")

# ------------------------------------------------------------------ the 16 strips (see ../script.md)
R = 150
def S1(k, c):
    bg_day(c, 1)
    if k == 0:
        trail(c, -40, 470, GY - 40, 13); h = pl(c, 560, eyes="open", mouth="grin", left="wave", rot=-.06)
        return [B("Hi! I am Plink!", 1250, 300, h)]
    if k == 1:
        splat(c, 1650, 560, 50, PINK, 2); splat(c, 120, 200, 40, BLUE, 3)
        h = pl(c, 620, eyes="happy", mouth="grin", baton="up", left="up"); return [B("I lead the Paint Parade!", 1280, 300, h, maxw=620)]
    if k == 2:
        h = pl(c, 620, eyes="determined", mouth="grin", baton="up"); spin_arcs(c, 620 + R * 1.32, GY - R * 1.05 - R * .95, 95, 3, 11)
        return [B("Watch my baton!", 1300, 330, h)]
    burst(c, 900, 230, 40, 95, 7, 200, 340, 11)
    h = pl(c, 800, eyes="flat", mouth="flat", hat="fly", left="down"); footprint(c, 1780, 716, 22, .3)
    return [B("...and that was my hat.", 330, 300, h, maxw=520)]

def S2(k, c):
    bg_warm(c, 2); cell = 48; bx, by = 1330, 170
    if k == 0:
        board(c, bx, by, cell, HEART, grey_cells={(4, 3)}); h = pl(c, 380, eyes="flat", mouth="smirk", baton="side")
        return [B("One pixel left. Easy.", 860, 250, h, maxw=520)]
    if k == 1:
        board(c, bx, by, cell, HEART, grey_cells={(4, 3)})
        c.set_source_rgba(*INK, .5); c.set_line_width(8); c.set_dash([18, 18]); c.move_to(560, 420); c.curve_to(900, 120, 1300, 60, 1720, 90); c.stroke(); c.set_dash([])
        blob(c, 1730, 95, 34, RED)
        h = pl(c, 380, eyes="glance", mouth="flat", baton="open"); return [B("...come on.", 900, 470, h)]
    if k == 2:
        board(c, bx, by, cell, HEART, grey_cells={(4, 3)}); drop(c, 640, 330, 30); drop(c, 250, 300, 24)
        h = pl(c, 440, eyes="shock", mouth="o", left="up", baton="up"); return [B("COME ON!!", 950, 300, h, style="shout", size=100)]
    board(c, bx, by, cell, HEART); sparkle(c, bx + 4.5 * cell, by + 3.5 * cell, 40)
    t = mem(c, "Tock", 1110, 110, "happy"); h = pl(c, 250, eyes="flat", mouth="flat")
    footprint(c, 1780, 715, 22, .3)
    return [B("Tick tock. Pop.", 1060, 330, t, maxw=420), B("I was warming it up.", 560, 150, h, maxw=440, size=78)]

def S3(k, c):
    bg_park(c, 3)
    if k == 0:
        mem(c, "Bun", 1150, 100, look=-.05); mem(c, "Petal", 1420, 100, tilt=.15); mem(c, "Finn", 1680, 100, tilt=-.12, look=-.05)
        h = pl(c, 420, eyes="open", mouth="grin", left="up", baton="up")
        return [B("Line up! Every colour gets its turn!", 1000, 170, h, maxw=760, size=78)]
    if k == 1:
        h = pl(c, 300, eyes="open", mouth="small_o", lx=.1)
        p = mem(c, "Petal", 980, 110, look=.05); f = mem(c, "Finn", 1500, 110, look=-.05); burst(c, 1240, 460, 30, 80, 6, 0, 360, 9)
        return [B("Me first!", 900, 200, p), B("No, ME!", 1560, 200, f, style="shout", size=80)]
    if k == 2:
        mem(c, "Bun", 1250, 100, "shock"); mem(c, "Petal", 1480, 100, "shock"); mem(c, "Finn", 1710, 100, "shock")
        h = pl(c, 600, eyes="determined", mouth="o", baton="up", left="up"); return [B("STOP!", 1050, 220, h, style="shout", size=110)]
    footprint(c, 90, 712, 22, -.2)
    h = pl(c, 420, eyes="flat", mouth="smirk")
    mem(c, "Bun", 950, 95, "flat"); mem(c, "Petal", 1200, 95, "flat"); mem(c, "Finn", 1450, 95, "flat")
    return [B("I go first. I am ALL the colours.", 1120, 160, h, maxw=760, size=78)]

def S4(k, c):
    bg_warm(c, 4); cols = [RED, BLUE, YELLOW, GREEN, PINK, ORANGE, VIOLET]
    rnd = random.Random(4)
    if k == 0:
        h = pl(c, 520, eyes="flat", mouth="smirk", left="front"); blob(c, 1500, GY - 40, 40, BLUE); blob(c, 1600, GY - 40, 40, YELLOW)
        return [B("Relax. I never lose.", 1150, 280, h, maxw=560)]
    if k == 1:
        h = pl(c, 520, eyes="glance", mouth="flat", left="front")
        for i in range(14): blob(c, 900 + (i % 7) * 95, GY - 40 - (i // 7) * 85, 42, cols[i % 7])
        return [B("...hm.", 1250, 220, h)]
    if k == 2:
        h = pl(c, 520, eyes="shock", mouth="o", left="up", baton="up"); drop(c, 330, 330, 26)
        for i in range(12): blob(c, 820 + (i % 6) * 95, GY - 40 - (i // 6) * 85, 42, cols[i % 7])
        for i in range(5): blob(c, 380 + i * 80, 120 + (i % 2) * 70, 40, cols[(i + 3) % 7])
        wind(c, 400, 400, []); return [B("Uh oh.", 1350, 200, h, style="shout", size=90)]
    h = pl(c, 700, eyes="flat", mouth="flat")
    pts = [(x, y) for y in range(GY - 40, GY - 330, -75) for x in range(470, 950, 82)]
    for i, (x, y) in enumerate(pts):
        if y < GY - 140 and abs(x - 700) < 170: continue
        blob(c, x + rnd.uniform(-12, 12), y + rnd.uniform(-8, 8), 44, cols[i % 7], eyes=(i % 3 == 0))
    footprint(c, 1760, 716, 22, .2)
    return [B("...one more parade.", 1350, 260, (700, 400), maxw=560)]

def S5(k, c):
    bg_day(c, 5); scoops = [PINK, (.97, .95, .9), GREEN, YELLOW, BLUE, ORANGE, VIOLET]
    if k == 0:
        s = mem(c, "Scoop", 1350, 115, "happy"); cone_only(c, 1500, 560, 90); scoop(c, 1500, 450, 46, (.97, .95, .9))
        pl(c, 450, eyes="open", mouth="smile")
        return [B("One of every colour, please!", 900, 190, s, maxw=640)]
    if k == 1:
        h = pl(c, 500, eyes="happy", mouth="grin", baton="front"); cone_only(c, 900, 600, 80)
        for i in range(4): scoop(c, 900, 500 - i * 70, 44, scoops[i])
        mem(c, "Scoop", 1550, 105, "happy"); return [B("Coming right up!", 1250, 200, h)]
    if k == 2:
        h = pl(c, 480, eyes="determined", mouth="wavy", left="up"); drop(c, 300, 300, 24); drop(c, 660, 280, 22)
        cone_only(c, 860, 640, 80)
        for i in range(7): scoop(c, 860 + math.sin(i * .9) * 14 * i, 540 - i * 68, 42, scoops[i])
        wind(c, 990, 1040, [180, 220]); mem(c, "Scoop", 1600, 105, "shock")
        return [B("Steady... steady...", 1250, 170, h, maxw=600)]
    h = pl(c, 600, eyes="flat", mouth="flat")
    top = GY - R * 1.05 - R * 1.45
    for i in range(4): scoop(c, 600 + R * .15 + math.sin(i * 1.3) * 10, top - i * 58, 44, scoops[i])
    scoop(c, 830, GY - 30, 40, scoops[4]); drop(c, 640, GY - R * 1.05 + 40, 20, (.97, .95, .9)); drop(c, 520, GY - R * 1.05 - 40, 16, PINK)
    s = mem(c, "Scoop", 1500, 110, "laugh"); footprint(c, 1100, 714, 22, -.3)
    return [B("Perfect!", 1500, 150, s), B("I am the cone now.", 1060, 260, h, maxw=420, size=80)]

def S6(k, c):
    bg_day(c, 6)
    if k == 0:
        for i in range(5): footprint(c, 900 + i * 190, 712 - (i % 2) * 10, 32, 1.57)
        h = pl(c, 500, eyes="shock", mouth="o", left="up"); return [B("Grey footprints!", 1250, 280, h, style="shout", size=90)]
    if k == 1:
        for i in range(6): footprint(c, 80 + i * 190, 712 - (i % 2) * 10, 32, 1.57)
        h = pl(c, 1380, eyes="determined", mouth="grin", baton="up", left="open"); return [B("The Grey was here!", 600, 260, h, maxw=560)]
    if k == 2:
        h = pl(c, 600, eyes="glance", mouth="small_o", ly=.08, lx=0)
        c.set_source_rgb(*GREY);
        for dx in (-.5, 0, .4): c.arc(600 + dx * R, GY - 8, 22, 0, 7); fill_ink(c, GREY, 4)
        return [B("...oh. They are mine.", 1250, 300, h, maxw=520)]
    h = pl(c, 500, eyes="happy", mouth="grin", left="wave"); footprint(c, 1350, 560, 150, 1.57)
    return [B("False alarm!", 560, 110, (500, 330), stop=60)]

def S7(k, c):
    bg_park(c, 7)
    if k == 0:
        bench(c, 1250, 420); b = mem(c, "Bun", 1150, 100, "happy", gy=GY - 70)
        return [B("I always save a seat for you!", 600, 230, b, maxw=620)]
    if k == 1:
        for i, nm in enumerate(["Petal", "Finn", "Dot", "Tock", "Scoop"]): mem(c, nm, 950 + i * 190, 90, "happy")
        h = pl(c, 420, eyes="teary", mouth="sad", baton="down"); return [B("No seat for me...", 760, 170, h)]
    if k == 2:
        bench(c, 1250, 420, cushion=True); b = mem(c, "Bun", 1110, 100, "smile", gy=GY - 70, look=-.06)
        h = pl(c, 380, eyes="open", mouth="small_o", lx=.1)
        for k in range(3): burst(c, 1110, GY - 200, 120, 150, 3, 200, 250, 9)
        return [B("Plink! Over here!", 1150, 130, b)]
    bench(c, 950, 560, cushion=True); b = mem(c, "Bun", 790, 100, "happy", gy=GY - 70)
    h = pl(c, 1100, R=125, gy=GY - 55, eyes="happy", mouth="grin", baton="down")
    heart(c, 960, 170, 34); heart(c, 1060, 120, 22, (1, .55, .7)); footprint(c, 1770, 716, 20, .4)
    return [B("Thank you, Bun.", 1530, 230, h, maxw=420), B("Always.", 400, 230, b)]

def S8(k, c):
    bg_park(c, 8)
    if k == 0:
        flower(c, 1050, GY, 120); p = mem(c, "Petal", 1350, 110, "happy")
        return [B("Flowers go BOOM. Nice boom.", 550, 230, p, maxw=600)]
    if k == 1:
        flower(c, 1050, GY, 120); mem(c, "Petal", 1350, 110, "smile", look=-.05)
        h = pl(c, 450, eyes="flat", mouth="flat"); return [B("Flowers do not go boom.", 950, 160, h, maxw=520)]
    if k == 2:
        flower(c, 1000, GY, 120); p = mem(c, "Petal", 1350, 110, "closed")
        wcan(c, 1180, 250)
        for i in range(5): drop(c, 1075 - i * 6, 300 + i * 34, 14)
        h = pl(c, 450, eyes="glance", mouth="flat"); return [B("Watch.", 1500, 170, p)]
    burst(c, 1000, 380, 120, 260, 12, 0, 360, 12); rnd = random.Random(8)
    flower(c, 1000, GY, 120, bloom=1.5)
    h = pl(c, 450, eyes="flat", mouth="small_o", hat="fly")
    for i in range(40):
        petal(c, rnd.uniform(150, 1700), rnd.uniform(60, 650), rnd.uniform(16, 30), rnd.uniform(0, 6), [RED, PINK, (1, .6, .65)][i % 3])
    mem(c, "Petal", 1450, 110, "laugh"); footprint(c, 1790, 716, 20, .1)
    return [B("...Nice boom.", 450, 120, h, stop=200)]

def S9(k, c):
    bg_day(c, 9)
    if k == 0:
        f = mem(c, "Finn", 1300, 115, "happy"); wind(c, 1500, 1700, [520, 580, 640])
        pl(c, 450, eyes="open", mouth="smile")
        return [B("I swim wide. I pop wide!", 900, 190, f, maxw=560)]
    if k == 1:
        mem(c, "Finn", 1500, 100, "laugh", tilt=-.2); wind(c, 1650, 1820, [540, 600, 660]); wind(c, 800, 1350, [560, 620], 8)
        h = pl(c, 450, eyes="star", mouth="grin", left="up"); return [B("Wow! So fast!", 1000, 220, h)]
    if k == 2:
        f = mem(c, "Finn", 1000, 120, "laugh", tilt=.3)
        c.set_source_rgb(*INK); c.set_line_width(11); c.new_path(); c.arc(1000, 560, 330, math.pi * .95, math.pi * 1.45); c.stroke()
        c.new_path(); c.arc(1000, 560, 380, math.pi * 1.55, math.pi * 2.05); c.stroke()
        h = pl(c, 400, eyes="shock", mouth="o", left="up"); return [B("WIIIDE!", 1450, 210, f, style="shout", size=100)]
    h = pl(c, 700, gy=GY - R * .95, eyes="spiral", mouth="wavy", rot=-1.45, hat="fly")
    f = mem(c, "Finn", 1400, 105, "sad"); footprint(c, 80, 716, 20, -.3)
    return [B("Sorry!", 1450, 200, f), B("Next time... swim thin.", 620, 200, (560, 600), maxw=560, stop=180)]

def S10(k, c):
    bg_warm(c, 10)
    if k == 0:
        d = mem(c, "Dot", 1300, 115, "happy"); splat(c, 1550, 300, 40, VIOLET, 4); splat(c, 1700, 450, 30, YELLOW, 5)
        pl(c, 450, eyes="open", mouth="smile")
        return [B("Any colour? I can paint it!", 880, 200, d, maxw=560)]
    if k == 1:
        mem(c, "Dot", 1350, 110, "smile", look=-.05)
        h = pl(c, 520, eyes="star", mouth="grin", left="up", baton="up"); return [B("Paint me GOLD!", 1050, 170, h, style="shout", size=88)]
    if k == 2:
        h = gold_pl(c, 600, eyes="happy", mouth="grin", baton="up", left="up")
        for x, y, s in [(330, 240, 36), (900, 200, 44), (820, 520, 28), (300, 560, 24)]: sparkle(c, x, y, s, (1, .95, .6))
        mem(c, "Dot", 1450, 105, "laugh"); return [B("So shiny!", 1150, 220, h)]
    h = gold_pl(c, 450, eyes="shock", mouth="o", left="up")
    b = mem(c, "Bun", 1250, 100, "smile", look=-.05); mem(c, "Petal", 1520, 100, "smile", look=-.05); footprint(c, 1780, 716, 20, .3)
    return [B("Who are you?", 1250, 110, b), B("It is ME! Dot, paint me back!", 830, 360, h, style="say", maxw=420, size=74)]

def S11(k, c):
    bg_park(c, 11)
    if k == 0:
        h = pl(c, 600, eyes="determined", mouth="grin", baton="up", left="up"); note(c, 1700, 600, 40); note(c, 1580, 450, 30, PINK)
        return [B("Practice time! Baton up!", 1250, 280, h, maxw=560)]
    if k == 1:
        h = pl(c, 700, eyes="happy", mouth="grin", baton="open", left="open", rot=.15)
        spin_arcs(c, 700, GY - R * 1.1, R * 1.75, 4, 12); return [B("Spin, spin, spin!", 1400, 230, h)]
    if k == 2:
        h = pl(c, 700, eyes="spiral", mouth="wavy", rot=-.22, left="open")
        for x, y in [(520, 230), (900, 250)]: sparkle(c, x, y, 26, YELLOW)
        return [B("The town is spinning...", 1350, 260, h, maxw=520)]
    h = pl(c, 650, gy=GY - R * .95, eyes="flat", mouth="smirk", rot=1.45)
    b = mem(c, "Bun", 1250, 100, "happy"); mem(c, "Tock", 1480, 100, "happy"); mem(c, "Scoop", 1700, 100, "happy")
    for x in (1120, 1380): burst(c, x, 440, 25, 60, 5, 200, 340, 8)
    footprint(c, 90, 716, 20, -.3)
    return [B("Bravo!", 1250, 140, b), B("Yes. That was the plan.", 450, 200, (600, 560), maxw=520, stop=160)]

def S12(k, c):
    bg_night(c, 12); moon(c, 1700, 130, 60)
    if k == 0:
        h = pl(c, 700, eyes="closed", mouth="small_o", baton="down", cheeks=.3)
        return [B("Zzz...", 1150, 260, h, size=80)]
    if k == 1:
        pl(c, 500, eyes="closed", mouth="small_o", baton="down", cheeks=.3); t = mem(c, "Tock", 1150, 105, "smile")
        return [B("Tick tock.", 1150, 300, t, size=72)]
    if k == 2:
        pl(c, 500, eyes="closed", mouth="wavy", baton="down", cheeks=.3); t = mem(c, "Tock", 1000, 115, "happy")
        return [B("TICK TOCK!", 1400, 260, t, style="shout", size=96)]
    h = pl(c, 450, eyes="shock", mouth="o", left="up", baton="up", gy=GY - 40); t = mem(c, "Tock", 1300, 105, "closed")
    footprint(c, 1770, 716, 20, .3)
    return [B("Parade time?!", 880, 140, h), B("No. It is 3 a.m. I just like it.", 1350, 370, t, maxw=560, size=72)]

def S13(k, c):
    bg_warm(c, 13)
    if k == 0:
        splat(c, 1300, 420, 70, RED, 1); h = pl(c, 550, eyes="open", mouth="grin", baton="open")
        return [B("Pop!", 1000, 220, h)]
    if k == 1:
        splat(c, 1200, 450, 65, BLUE, 2); splat(c, 1500, 330, 70, YELLOW, 3); h = pl(c, 550, eyes="happy", mouth="grin", baton="up")
        return [B("Pop pop!", 1000, 200, h)]
    if k == 2:
        for i, col in enumerate([GREEN, PINK, ORANGE, VIOLET]): splat(c, 1150 + i * 170, 520 - (i % 2) * 170, 60, col, i + 4)
        h = pl(c, 550, eyes="star", mouth="laugh", baton="up", left="up")
        return [B("Pop pop pop! I am ON FIRE!", 1100, 170, h, maxw=640)]
    h = pl(c, 520, eyes="shock", mouth="o", left="up", baton="side")
    flame(c, 520 + R * .14, GY - R * 1.05 - R * 1.25, R * .62)
    f = mem(c, "Finn", 1400, 105, "laugh")
    for i in range(7): drop(c, 1250 - i * 85, 380 - math.sin(i / 6 * math.pi) * 120, 22)
    footprint(c, 1790, 716, 20, .2)
    return [B("NOT LIKE THAT!", 1000, 150, (560, 420), style="shout", size=80, stop=200), B("I got you!", 1600, 330, f)]

def S14(k, c):
    if k == 0:
        bg_hue(c, 14); trail(c, -40, 820, GY - 40, 13); pl(c, 900, eyes="happy", mouth="grin", baton="up", left="up")
        for x in (1400, 1600): note(c, x, 300, 36, PINK)
        return [B("Hue Town was full of colour.", 470, 80, None, style="nar", size=72, maxw=900)]
    if k == 1:
        bg_hue(c, 14)
        c.new_path(); c.move_to(0, 0); c.line_to(1000, 0)
        for i in range(9): c.curve_to(1000 + 120, 80 * i + 40, 1000 - 60, 80 * i + 60, 1050 - (i % 2) * 80, 80 * (i + 1))
        c.line_to(0, CH); c.close_path(); c.set_source_rgba(.55, .55, .58, .92); c.fill()
        h = pl(c, 1450, eyes="shock", mouth="o", left="up", lx=-.1)
        return [B("Then the Grey came.", 420, 80, None, style="nar", size=72, maxw=900)]
    if k == 2:
        bg_grey(c, 14); h = pl(c, 920, R=110, eyes="teary", mouth="sad", baton="down"); footprint(c, 1500, 716, 22, .4)
        return [B("Where did the colour go?", 920, 220, h, maxw=600, size=76)]
    bg_grey(c, 14)
    for x, y, col in [(300, 520, RED), (1500, 300, BLUE), (1650, 560, YELLOW), (420, 200, GREEN)]: splat(c, x, y, 46, col, int(x))
    h = pl(c, 900, eyes="determined", mouth="grin", baton="up", left="up")
    return [B("I will bring it back. Pop it!", 1450, 160, h, maxw=520)]

def S15(k, c):
    if k == 0:
        bg_warm(c, 15); board(c, 1320, 170, 48, HEART, grey_cells={(i, j) for i in range(7) for j in range(6)})
        h = pl(c, 450, eyes="shock", mouth="o", left="up"); return [B("Nooo! My parade!", 880, 200, h, style="shout", size=84)]
    if k == 1:
        bg_warm(c, 15); h = pl(c, 920, R=125, eyes="teary", mouth="sad", baton="down", left="front")
        return [B("...", 1250, 280, h, size=80)]
    if k == 2:
        bg_warm(c, 15); pl(c, 450, R=125, eyes="teary", mouth="small_o", baton="down", lx=.1)
        b = mem(c, "Bun", 950, 100, "smile", look=-.05); s = mem(c, "Scoop", 1250, 100, "smile", look=-.05); mem(c, "Petal", 1550, 100, "smile", look=-.05)
        return [B("Hey, Plink.", 1450, 130, s), B("We are here.", 760, 220, b, size=76)]
    bg_hue(c, 15); trail(c, -40, 1848, GY - 30, 10)
    h = pl(c, 900, eyes="happy", mouth="laugh", baton="up", left="up")
    for x, nm in [(300, "Bun"), (560, "Scoop"), (1250, "Petal"), (1520, "Finn")]: mem(c, nm, x, 95, "laugh")
    footprint(c, 1760, 716, 20, .3)
    return [B("ONE MORE PARADE!", 920, 100, None, style="shout", size=92)]

def S16(k, c):
    bg_day(c, 16)
    if k == 0:
        h = pl(c, 600, eyes="star", mouth="grin", left="up", baton="up"); return [B("You read the whole book!", 1300, 260, h, maxw=560)]
    if k == 1:
        h = pl(c, 600, eyes="glance", mouth="small_o", left="front"); return [B("So... are we friends now?", 1250, 280, h, maxw=520)]
    if k == 2:
        h = pl(c, 600, eyes="heart", mouth="laugh", left="up", baton="up")
        heart(c, 300, 230, 36); heart(c, 950, 180, 28, (1, .55, .7)); return [B("YES! Best friends!", 1300, 260, h, style="shout", size=88)]
    pl(c, 920, eyes="happy", mouth="grin", left="wave")
    for x, nm in [(180, "Bun"), (400, "Tock"), (620, "Scoop"), (1220, "Petal"), (1440, "Finn"), (1660, "Dot")]: mem(c, nm, x, 88, "happy")
    footprint(c, 1810, 718, 18, .3)
    return [B("See you at the next parade!", 920, 90, None, size=78, maxw=1000)]

STRIPS = [("Hi, I am Plink!", S1), ("The Last Pixel", S2), ("Line Up!", S3), ("Watch a Pro", S4), ("One of Every Colour", S5),
          ("Grey Footprints", S6), ("A Seat for You", S7), ("Nice Boom", S8), ("Swim Wide", S9), ("Any Colour", S10),
          ("Practice", S11), ("Tick Tock", S12), ("On Fire", S13), ("Hue Town", S14), ("One More Parade", S15), ("See You!", S16)]

def render_panel(fn, k):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    bubbles = fn(k, c) or []
    img = to_pil(s).convert("RGB")
    for b in bubbles: draw_bubble(img, b)
    return img, " ".join(b["text"] for b in bubbles)

# ------------------------------------------------------------------ cover + itch
def cover(W=1600, H=2560):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .55, .78, 1); g.add_color_stop_rgb(.6, 1, .9, .8); g.add_color_stop_rgb(1, 1, .8, .68)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    global GY, CW
    oGY, oCW = GY, CW; GY, CW = int(H * .86), W
    town(c, 99, alpha=.5)
    c.rectangle(0, GY, W, H - GY); c.set_source_rgb(.98, .9, .78); c.fill(); c.set_source_rgb(*INK); c.set_line_width(7); c.move_to(0, GY); c.line_to(W, GY); c.stroke()
    for i, (x, y, col) in enumerate([(200, 900, PINK), (1400, 1000, BLUE), (1300, 1550, YELLOW), (230, 1650, GREEN), (1420, 1350, ORANGE)]): splat(c, x, y, 70, col, i)
    trail(c, -60, 650, GY - 60, 22)
    for x, nm in [(200, "Bun"), (1400, "Petal"), (430, "Tock"), (1170, "Finn")]: mem(c, nm, x, 125, "laugh", gy=GY + 60)
    pl(c, 800, R=400, gy=GY, eyes="happy", mouth="laugh", baton="up", left="up")
    footprint(c, 1480, GY + 120, 32, .3)
    GY, CW = oGY, oCW
    return to_pil(s).convert("RGB")

def itch_art(W=1260, H=1000):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .55, .78, 1); g.add_color_stop_rgb(1, 1, .88, .76); c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    global GY, CW
    oGY, oCW = GY, CW; GY, CW = int(H * .93), W
    c.rectangle(0, GY, W, H - GY); c.set_source_rgb(.98, .9, .78); c.fill()
    for i, (x, y, col) in enumerate([(120, 520, PINK), (1150, 560, BLUE), (1100, 860, YELLOW)]): splat(c, x, y, 45, col, i)
    mem(c, "Bun", 250, 95, "laugh", gy=GY); mem(c, "Petal", 1010, 95, "laugh", gy=GY)
    pl(c, 640, R=200, gy=GY, eyes="happy", mouth="laugh", baton="up", left="up")
    GY, CW = oGY, oCW
    return to_pil(s).convert("RGB")

# ------------------------------------------------------------------ book.json
SAMPLES = [2, 7, 13]
def write_book(alts):
    pages = [{"strip": {"title": f"{i}. {t}", "panels": [{"image": f"art/s{i:02d}_p{k+1}.png", "alt": alts.get((i, k), "")} for k in range(4)]}}
             for i, (t, _) in enumerate(STRIPS, 1)]
    book = {
        "id": "plink-B1", "kind": "comic", "title": "Plink! Pop Comics", "subtitle": "16 funny four-panel comics from Hue Town",
        "author": "Lanternfold Studio", "lang": "en", "version": "1.1.0",
        "description": "Plink is loud, proud and the leader of the Paint Parade. He never loses. (He loses a lot.) Sixteen short, funny comics about Plink and his paint-blob friends in Hue Town.",
        "page": {"w": 1400, "h": 2400}, "spreads": False,
        "cover": {"image": "art/cover_series.jpg", "itch_image": "art/itch_series.jpg", "prebaked": True, "itch_prebaked": True, "art_top": 0.0, "title_color": "#fff3c4"},
        "intro": "Find the Grey's footprint in every comic!",
        "pages": [{"image": "art/intro.png", "box": "none"}] + pages,
        "back": {"title": "One more parade?", "paras": ["Play with Plink in the free game Plink! Paint Parade.", "Every colour gets its turn. Pop it!"],
                 "links": ["ranta46.github.io/paintparade/?s=book-plink-B1"], "bg": "#2a1d3a"}}
    json.dump(book, open(os.path.join(ROOT, "book.json"), "w"), indent=1)

def intro_page(W=1400, H=2400):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.rectangle(0, 0, W, H); c.set_source_rgb(1, .98, .93); c.fill()
    global GY, CW
    oGY, oCW = GY, CW; GY, CW = 1500, W
    pl(c, 700, R=260, gy=GY, eyes="open", mouth="grin", left="wave")
    for i, (x, nm) in enumerate([(200, "Bun"), (420, "Petal"), (980, "Scoop"), (1200, "Finn")]): mem(c, nm, x, 85, "happy", gy=1900)
    mem(c, "Dot", 560, 85, "happy", gy=2140); mem(c, "Tock", 840, 85, "happy", gy=2140)
    footprint(c, 700, 2290, 40, 0)
    GY, CW = oGY, oCW
    img = to_pil(s).convert("RGB"); d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(FONT, 92); f2 = ImageFont.truetype(FONT, 58); f3 = ImageFont.truetype(FONT, 44)
    d.text((W / 2, 200), "Hi! I am Plink!", font=f1, fill=INK8, anchor="mm")
    for i, l in enumerate(["I lead the Paint Parade in Hue Town.", "The Grey took our colours away.", "My friends and I paint them back!"]):
        d.text((W / 2, 330 + i * 80), l, font=f2, fill=INK8, anchor="mm")
    for x, nm in [(200, "Bun"), (420, "Petal"), (980, "Scoop"), (1200, "Finn")]: d.text((x, 1950), nm, font=f3, fill=INK8, anchor="mm")
    for x, nm in [(560, "Dot"), (840, "Tock")]: d.text((x, 2190), nm, font=f3, fill=INK8, anchor="mm")
    d.text((W / 2, 2365), "Find the Grey's footprint in every comic!", font=f3, fill=(120, 110, 130), anchor="mm")
    return img

if __name__ == "__main__":
    args = [a for a in sys.argv[1:]]
    if "--preset" in args: i = args.index("--preset"); PRESET = args[i + 1]; del args[i:i + 2]
    only = [int(a) for a in args] or list(range(1, 17))
    alts = {}
    for i in range(1, 17):
        for k in range(4):
            if i in only:
                img, alt = render_panel(STRIPS[i - 1][1], k)
                if PRESET == "draft": img = img.resize((CW // 2, CH // 2))
                img.save(os.path.join(HERE, f"s{i:02d}_p{k+1}.png"))
            else:
                alt = None
            alts[(i, k)] = alt
        print("strip", i, "done" if i in only else "skip")
    # alt text: always recompute dialogue (cheap) for book.json
    for i in range(1, 17):
        for k in range(4):
            if alts[(i, k)] is None:
                s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8); bs = STRIPS[i - 1][1](k, cairo.Context(s)) or []
                alts[(i, k)] = " ".join(b["text"] for b in bs)
    if not args:
        cover().save(os.path.join(HERE, "cover.png")); itch_art().save(os.path.join(HERE, "itch.png")); intro_page().save(os.path.join(HERE, "intro.png"))
    write_book(alts); print("book.json written")
