"""Plink LINE sticker set (X2) - drawn with the canonical Plink cairo geometry (paintparade marketing/plink.py sprite()
= ip/plink_draw.py = index.html plinkDraw): same drip body path, rainbow gradient (pink-red-orange-yellow-green-blue), ink
#3a2340 outline, gloss, white eyes with ink pupils + highlight, pink cheeks, tilted dark hat with yellow band + pixel plume,
paintbrush baton with red tip in the right hand. Only the FACE / ARM states are extended for stickers (canon moods hype, shock,
flat, glance, smile + sticker moods happy, closed, wink, heart, star, teary, determined). Residents use the game's drawMember look.
Words: simple English only (canon), Fredoka Bold (the game's font, OFL).
Output: stickers/01.png .. 40.png (370x320, transparent, 10 px margin), main.png 240x240, tab.png 96x74.
Usage: python3 make_stickers.py [ids...] [--preset draft|standard|max] [--v10 --out DIR]
v1.1.0: compact word layout (words tuck over the drips), 20 Easy -> Oops!, 33 Waiting -> Whoa... (spiral eyes), presets + masters + body-share QA.
"""
import os, sys, math, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stickers")
FONT = os.path.join(HERE, "Fredoka-Bold.ttf")
CW, CH = 1500, 1300
INK = (.227, .137, .251); INK8 = (58, 35, 64)
RAINBOW = [(1, .48, .78), (1, .30, .37), (1, .62, .11), (1, .82, .25), (.24, .81, .43), (.23, .53, 1)]
PINK, RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET = (1, .48, .78), (1, .30, .37), (1, .62, .11), (1, .82, .25), (.24, .81, .43), (.23, .53, 1), (.61, .42, 1)
def c8(c): return tuple(int(v * 255) for v in c)

# ------------------------------------------------------------------ Plink (canon geometry, sticker face states)
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def body_path(c, R):
    c.new_path(); c.move_to(-R, 0)
    c.curve_to(-R, -R * 1.15, R, -R * 1.15, R, 0)
    c.curve_to(R, R * .6, R * .75, R * .95, R * .5, R * .95)
    c.curve_to(R * .42, R * 1.25, R * .22, R * 1.25, R * .18, R * .95)
    c.curve_to(0, R * 1.0, -R * .2, R * .98, -R * .35, R * .95)
    c.curve_to(-R * .42, R * 1.12, -R * .62, R * 1.12, -R * .66, R * .9)
    c.curve_to(-R * .9, R * .75, -R, R * .45, -R, 0); c.close_path()

def heart_path(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.new_path()
    for i in range(61):
        a = 2 * math.pi * i / 60
        hx = 16 * math.sin(a) ** 3; hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        (c.move_to if i == 0 else c.line_to)(hx * s / 16, hy * s / 16)
    c.close_path(); c.restore()

def star_path(c, x, y, s, n=5, inner=.45, rot=-math.pi / 2):
    c.new_path()
    for i in range(n * 2):
        a = rot + math.pi * i / n; r = s if i % 2 == 0 else s * inner
        (c.move_to if i == 0 else c.line_to)(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path()

def fill_ink(c, col, w):
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(w); c.stroke()

def plink(c, x, y, R, eyes="open", mouth="smile", lx=.04, ly=0, left="down", baton="side", rot=0, sq=1.0, hat="on", cheeks=.45):
    """x, y = body centre (canon cx, cy). left arm: down/up/wave/open/none; baton arm: side/up/open/down."""
    c.save(); c.translate(x, y + R); c.rotate(rot); c.scale(1 / math.sqrt(sq), sq); c.translate(0, -R)
    gr = cairo.LinearGradient(-R, -R, R, R)
    for i, col in enumerate(RAINBOW): gr.add_color_stop_rgb(i / 5, *col)
    lw = R * .07
    # arms behind? canon draws them after the body; keep canon order
    body_path(c, R); c.set_source(gr); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(R * .06); c.stroke()
    c.set_source_rgba(1, 1, 1, .45); c.save(); c.translate(-R * .45, -R * .55); c.rotate(-.5); c.scale(1, .55); c.arc(0, 0, R * .22, 0, 7); c.fill(); c.restore()
    # ---- eyes
    for k, dx in enumerate((-.33, .33)):
        ex, ey = dx * R, -R * .18
        e = eyes
        if e == "wink": e = "open" if k == 0 else "happy"
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        if e in ("open", "shock", "flat", "glance", "teary", "determined"):
            big = 1.25 if e == "shock" else 1
            c.set_source_rgb(1, 1, 1); c.save(); c.translate(ex, ey); c.scale(1, 1.15); c.arc(0, 0, R * .2 * big, 0, 7); c.restore(); c.fill()
            gx = {"glance": .1}.get(e, lx); gy = ly
            pr = R * (.07 if e == "shock" else .1)
            c.set_source_rgb(*INK); c.arc(ex + R * gx, ey + R * .03 + R * gy, pr, 0, 7); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(ex + R * (gx + .04), ey - R * .02 + R * gy, R * (.05 if e == "teary" else .035), 0, 7); c.fill()
            if e == "teary": c.arc(ex + R * (gx - .04), ey + R * .07 + R * gy, R * .022, 0, 7); c.fill()
            if e in ("flat", "glance"):
                c.save(); c.translate(ex, ey); c.scale(1, 1.15); c.rectangle(-R * .25, -R * .25, R * .5, R * .2); c.clip()
                c.arc(0, 0, R * .21, 0, 7); c.set_source(gr); c.fill(); c.restore()
                c.set_source_rgb(*INK); c.set_line_width(R * .045); c.move_to(ex - R * .2, ey - R * .05); c.line_to(ex + R * .2, ey - R * .05); c.stroke()
            if e == "determined":
                c.set_source_rgb(*INK); c.set_line_width(R * .06)
                c.move_to(ex - R * .2 * (1 if k == 0 else -1), ey - R * .36); c.line_to(ex + R * .14 * (1 if k == 0 else -1), ey - R * .27); c.stroke()
        elif e == "happy":
            c.set_source_rgb(*INK); c.set_line_width(R * .065); c.arc(ex, ey + R * .06, R * .15, math.pi + .35, 2 * math.pi - .35); c.stroke()
        elif e == "closed":
            c.set_source_rgb(*INK); c.set_line_width(R * .06); c.arc(ex, ey - R * .02, R * .15, .4, math.pi - .4); c.stroke()
        elif e == "heart":
            heart_path(c, ex, ey, R * .21); fill_ink(c, (1, .3, .45), R * .035)
            c.set_source_rgba(1, 1, 1, .9); c.arc(ex - R * .07, ey - R * .06, R * .035, 0, 7); c.fill()
        elif e == "star":
            star_path(c, ex, ey, R * .23); fill_ink(c, YELLOW, R * .035)
        elif e == "spiral":
            c.set_source_rgb(1, 1, 1); c.arc(ex, ey, R * .2, 0, 7); c.fill(); c.set_source_rgb(*INK); c.set_line_width(R * .035); c.new_path()
            for i in range(60):
                a = i / 59 * 4 * math.pi; r = R * .17 * i / 59
                (c.move_to if i == 0 else c.line_to)(ex + r * math.cos(a), ey + r * math.sin(a))
            c.stroke()
    # ---- mouth
    c.set_source_rgb(*INK); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if mouth == "flat":
        c.set_line_width(R * .05); c.move_to(-R * .14, R * .2); c.line_to(R * .14, R * .2); c.stroke()
    elif mouth in ("grin", "laugh"):
        w = .22 if mouth == "grin" else .3
        c.move_to(-R * w, R * .12); c.curve_to(-R * w * .8, R * .55, R * w * .8, R * .55, R * w, R * .12); c.close_path(); c.fill()
        c.set_source_rgb(1, .45, .5); c.arc(0, R * .36, R * .09 * (1.3 if mouth == "laugh" else 1), 0, math.pi); c.fill()
    elif mouth == "o":
        c.save(); c.translate(0, R * .3); c.scale(1, 1.3); c.arc(0, 0, R * .13, 0, 7); c.restore(); c.fill()
    elif mouth == "small_o":
        c.save(); c.translate(0, R * .24); c.scale(1, 1.2); c.arc(0, 0, R * .07, 0, 7); c.restore(); c.fill()
    elif mouth == "sad":
        c.set_line_width(R * .05); c.arc(0, R * .36, R * .14, math.pi + .5, 2 * math.pi - .5); c.stroke()
    elif mouth == "wavy":
        c.set_line_width(R * .05); c.new_path()
        for i in range(25):
            t = i / 24; (c.move_to if i == 0 else c.line_to)(-R * .2 + t * R * .4, R * .24 + math.sin(t * 3 * math.pi) * R * .04)
        c.stroke()
    elif mouth == "smirk":
        c.set_line_width(R * .05); c.move_to(-R * .14, R * .22); c.curve_to(-R * .02, R * .25, R * .1, R * .2, R * .17, R * .1); c.stroke()
    elif mouth == "tongue":
        c.set_line_width(R * .05); c.arc(0, R * .12, R * .16, .3, math.pi - .3); c.stroke()
        c.set_source_rgb(1, .45, .5); c.arc(R * .05, R * .27, R * .07, 0, math.pi); c.fill()
    else:
        c.set_line_width(R * .05); c.arc(0, R * .12, R * .16, .3, math.pi - .3); c.stroke()
    if cheeks:
        c.set_source_rgba(1, .4, .5, cheeks)
        for dx in (-.58, .58): c.save(); c.translate(dx * R, R * .1); c.scale(1, .6); c.arc(0, 0, R * .11, 0, 7); c.restore(); c.fill()
    # ---- hat (canon: tilted .18, yellow band + pom, pixel plume)
    hx, hy, hr = R * .12, -R * .78, .18
    if hat == "fly": hx, hy, hr = R * .35, -R * 1.45, .75
    if hat != "none":
        c.save(); c.translate(hx, hy); c.rotate(hr)
        c.set_source_rgb(.29, .27, .38); rr(c, -R * .32, -R * .55, R * .64, R * .6, R * .08); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(R * .04); c.stroke()
        c.set_source_rgb(1, .82, .25); c.rectangle(-R * .32, -R * .05, R * .64, R * .1); c.fill(); c.arc(0, -R * .28, R * .08, 0, 7); c.fill()
        for i, col in enumerate(RAINBOW[1:]):
            c.set_source_rgb(*col); q = R * .12; c.rectangle(-q / 2 + (i - 2) * q * .35, -R * .55 - q * (i % 2 + 1) - q * .2 * i, q, q); c.fill()
        c.restore()
        if hat == "fly":
            c.set_source_rgb(*INK); c.set_line_width(R * .04)
            for k in (-1, 0, 1): c.move_to(hx + k * R * .2, hy + R * .25); c.line_to(hx + k * R * .24, hy + R * .45); c.stroke()
    # ---- baton arm (right)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    hand = {"side": (1.25, -.35), "up": (1.2, -.62), "open": (1.38, -.2), "down": (1.22, .42), "front": (.75, .45)}[baton]
    tipd = {"side": (.15, -.6), "up": (.12, -.68), "open": (.45, -.45), "down": (.42, -.25), "front": (.5, -.4)}[baton]
    c.set_source_rgb(*INK); c.set_line_width(lw); c.move_to(R * .92, R * .1); c.line_to(R * hand[0], R * hand[1]); c.stroke()
    tx, ty = hand[0] + tipd[0], hand[1] + tipd[1]
    c.set_source_rgb(.55, .36, .2); c.set_line_width(R * .08); c.move_to(R * hand[0], R * hand[1]); c.line_to(R * tx, R * ty); c.stroke()
    n = math.hypot(*tipd); c.set_source_rgb(1, .3, .37); c.arc(R * (tx + tipd[0] / n * .07), R * (ty + tipd[1] / n * .07), R * .1, 0, 7); c.fill()
    # ---- left arm
    c.set_source_rgb(*INK); c.set_line_width(lw)
    if left == "down": c.move_to(-R * .92, R * .15); c.line_to(-R * 1.2, R * .45); c.stroke()
    elif left == "up": c.move_to(-R * .92, R * .1); c.line_to(-R * 1.25, -R * .5); c.stroke()
    elif left == "wave":
        c.move_to(-R * .92, R * .05); c.line_to(-R * 1.18, -R * .62); c.stroke()
        c.set_line_width(R * .045)
        for k in (0, 1): c.arc(-R * 1.18, -R * .62, R * (.22 + k * .13), math.pi * 1.05, math.pi * 1.45); c.new_sub_path()
        c.stroke()
    elif left == "open": c.move_to(-R * .92, R * .05); c.line_to(-R * 1.38, -R * .2); c.stroke()
    elif left == "front": c.move_to(-R * .9, R * .2); c.line_to(-R * .55, R * .48); c.stroke()
    c.restore()

# ------------------------------------------------------------------ residents (index.html drawMember look)
MEMBERS = {"Bun": ("#ff7ac6", 1), "Petal": ("#ff4d5e", 4), "Scoop": ("#f6f1e7", 2), "Finn": ("#3a86ff", 0), "Dot": ("#9b6bff", 6), "Tock": ("#b8743a", 7)}
def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def member(c, name, x, y, r, mood="smile"):
    col, a = MEMBERS[name]; ink2 = (.17, .09, .2); w = r * .09
    c.save(); c.translate(x, y)
    c.new_path(); c.move_to(-r, r * .2); c.curve_to(-r, -r * 1.2, r, -r * 1.2, r, r * .2); c.curve_to(r, r * .95, -r, r * .95, -r, r * .2); c.close_path()
    c.set_source_rgb(*hexc(col)); c.fill_preserve(); c.set_source_rgb(*ink2); c.set_line_width(w); c.stroke()
    c.set_source_rgba(1, 1, 1, .35); c.arc(-r * .4, -r * .45, r * .22, 0, 7); c.fill()
    for d in (-.32, .32):
        if mood == "happy":
            c.set_source_rgb(.11, .1, .17); c.set_line_width(r * .08); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(d * r, -r * .06, r * .12, math.pi + .35, 2 * math.pi - .35); c.stroke()
        else:
            c.set_source_rgb(1, 1, 1); c.save(); c.translate(d * r, -r * .12); c.scale(.17 / .2, 1); c.arc(0, 0, r * .2, 0, 7); c.restore(); c.fill()
            c.set_source_rgb(.11, .1, .17); c.arc(d * r + r * .03, -r * .08, r * .09, 0, 7); c.fill()
    c.set_source_rgb(.11, .1, .17); c.set_line_width(r * .075); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, r * .18, r * .16, .3, math.pi - .3); c.stroke()
    c.set_source_rgb(*ink2); c.set_line_width(w * .8)
    if a == 1:
        c.set_source_rgb(.23, .14, .25); c.rectangle(-r * .35, -r * 1.45, r * .7, r * .6); c.fill(); c.rectangle(-r * .55, -r * .9, r * 1.1, r * .14); c.fill()
        c.set_source_rgb(1, .82, .25); c.rectangle(-r * .35, -r * 1.02, r * .7, r * .12); c.fill()
    elif a == 2:
        c.set_source_rgb(1, .3, .37); c.move_to(r * .25, -r * .85); c.line_to(r * .75, -r * 1.1); c.line_to(r * .75, -r * .6); c.close_path()
        c.move_to(r * .25, -r * .85); c.line_to(-r * .25, -r * 1.1); c.line_to(-r * .25, -r * .6); c.close_path(); fill_ink(c, (1, .3, .37), w * .8)
    elif a == 4:
        c.save(); c.translate(r * .15, -r * 1.05); c.rotate(.6); c.scale(.5, 1); c.arc(0, 0, r * .36, 0, 7); c.restore(); fill_ink(c, GREEN, w * .8)
    elif a == 6:
        c.set_source_rgb(1, 1, 1); c.rectangle(-r * .93, -r * .6, r * 1.86, r * .16); c.fill(); c.set_source_rgb(1, .3, .37); c.rectangle(-r * .93, -r * .55, r * 1.86, r * .06); c.fill()
    elif a == 7:
        c.move_to(0, -r * .85); c.line_to(r * .1, -r * 1.35); c.stroke(); c.arc(r * .1, -r * 1.4, r * .13, 0, 7); fill_ink(c, YELLOW, w * .8)
    c.restore()

# ------------------------------------------------------------------ props (same flat style: ink outline, round caps)
def heart(c, x, y, s, col=(1, .4, .55), rot=0):
    heart_path(c, x, y, s, rot); fill_ink(c, col, max(4, s * .13))
    c.set_source_rgba(1, 1, 1, .85); c.arc(x - s * .4, y - s * .35, s * .14, 0, 7); c.fill()

def sparkle(c, x, y, s, col=YELLOW):
    star_path(c, x, y, s, 4, .32); fill_ink(c, col, max(4, s * .12))

def pixel(c, x, y, s, col, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.rectangle(-s / 2, -s / 2, s, s); c.restore(); fill_ink(c, col, max(3, s * .14))

def pixels(c, cx, cy, r, n=18, seed=1, avoid=None, s=(26, 44)):
    rr_ = random.Random(seed)
    k = 0
    while k < n:
        a = rr_.uniform(0, 2 * math.pi); d = rr_.uniform(.5, 1) * r
        x, y = cx + d * math.cos(a), cy + d * math.sin(a) * .75
        if avoid and avoid[0] < x < avoid[2] and avoid[1] < y < avoid[3]: continue
        pixel(c, x, y, rr_.uniform(*s), RAINBOW[k % 6], rr_.uniform(-.5, .5)); k += 1

def splat(c, x, y, s, col, seed=0):
    rr_ = random.Random(seed); c.new_path(); n = 14
    for i in range(n + 1):
        a = 2 * math.pi * i / n; r = s * (1 if i % 2 == 0 else .62) * rr_.uniform(.85, 1.1)
        (c.move_to if i == 0 else c.line_to)(x + r * math.cos(a), y + r * math.sin(a))
    c.close_path(); fill_ink(c, col, max(4, s * .1))
    for i in range(3):
        a = rr_.uniform(0, 2 * math.pi); c.arc(x + s * 1.35 * math.cos(a), y + s * 1.35 * math.sin(a), s * .14, 0, 7); fill_ink(c, col, max(3, s * .06))

def drop(c, x, y, s, col=(.55, .78, 1)):
    c.new_path(); c.move_to(x, y - s)
    c.curve_to(x + s * .2, y - s * .5, x + s * .62, y - s * .1, x + s * .62, y + s * .3)
    c.arc(x, y + s * .3, s * .62, 0, math.pi); c.curve_to(x - s * .62, y - s * .1, x - s * .2, y - s * .5, x, y - s); c.close_path()
    fill_ink(c, col, max(4, s * .14)); c.set_source_rgba(1, 1, 1, .9); c.arc(x - s * .22, y + s * .2, s * .13, 0, 7); c.fill()

def burst(c, cx, cy, r0, r1, n=8, a0=0, a1=360, w=14, col=INK):
    c.set_source_rgb(*col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + .5) / n)
        c.move_to(cx + r0 * math.cos(a), cy + r0 * math.sin(a)); c.line_to(cx + r1 * math.cos(a), cy + r1 * math.sin(a)); c.stroke()

def hlines(c, x0, x1, ys, w=14):
    c.set_source_rgb(*INK); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for y in ys: c.move_to(x0, y); c.line_to(x1, y); c.stroke()

def note(c, x, y, s, col=VIOLET):
    c.set_source_rgb(*INK); c.set_line_width(s * .16); c.move_to(x + s * .38, y); c.line_to(x + s * .38, y - s * 1.3); c.line_to(x + s * .9, y - s * 1.05); c.stroke()
    c.save(); c.translate(x, y); c.rotate(-.4); c.scale(1, .75); c.arc(0, 0, s * .45, 0, 7); c.restore(); fill_ink(c, col, s * .12)

def check(c, x, y, s, col=GREEN):
    for w, cc in ((s * .5, INK), (s * .3, col)):
        c.set_source_rgb(*cc); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(x - s, y); c.line_to(x - s * .3, y + s * .7); c.line_to(x + s, y - s * .7); c.stroke()

def flame(c, x, yb, s, col=ORANGE, inner=YELLOW):
    for k, (cc, f) in enumerate(((col, 1), (inner, .55))):
        h, w = s * 1.6 * f, s * .62 * f; y0 = yb - (0 if k == 0 else s * .05)
        c.new_path(); c.move_to(x, y0 - h)
        c.curve_to(x + w * .5, y0 - h * .55, x + w * 1.1, y0 - h * .35, x + w, y0 - h * .05)
        c.arc(x, y0 - h * .05, w, 0, math.pi); c.curve_to(x - w * 1.1, y0 - h * .35, x - w * .2, y0 - h * .5, x, y0 - h); c.close_path()
        if k == 0: fill_ink(c, cc, max(4, s * .1))
        else: c.set_source_rgb(*cc); c.fill()

def trail(c, x0, x1, yc, sw):
    """rainbow paint trail (Plink's parade path): wavy, rounded tail, ends behind the body"""
    def path(off):
        c.new_path()
        for i in range(81):
            t = i / 80; x = x0 + (x1 - x0) * t; y = yc + off + math.sin(t * 2 * math.pi * 1.2) * 45 * (1 - t)
            (c.move_to if i == 0 else c.line_to)(x, y)
    c.set_line_cap(cairo.LINE_CAP_ROUND); path(0); c.set_source_rgb(*INK); c.set_line_width(sw * 6 + 16); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    for i, col in enumerate(RAINBOW):
        path((i - 2.5) * sw); c.set_source_rgb(*col); c.set_line_width(sw + 1); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)

def snowflake(c, x, y, s):
    for w, cc in ((s * .3, INK), (s * .15, (.8, .9, 1))):
        c.set_source_rgb(*cc); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(3):
            a = math.pi * k / 3; c.move_to(x - s * math.cos(a), y - s * math.sin(a)); c.line_to(x + s * math.cos(a), y + s * math.sin(a)); c.stroke()

def mug(c, x, yb, s):
    w, h = s, s * 1.05; lw = s * .08
    c.set_source_rgb(*INK); c.set_line_width(s * .1); rr(c, x + w * .3, yb - h * .78, w * .45, h * .45, s * .16); c.stroke()
    rr(c, x - w * .5, yb - h, w, h, s * .16); fill_ink(c, (.98, .55, .78), lw)
    c.set_source_rgb(1, .9, .95); c.rectangle(x - w * .44, yb - h * .9, w * .88, h * .1); c.fill()
    pixel(c, x - w * .15, yb - h * .45, s * .18, YELLOW); pixel(c, x + w * .15, yb - h * .45, s * .18, BLUE)
    c.set_source_rgb(1, 1, 1); c.set_line_width(s * .07); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in (-1, 0, 1):
        sx = x + k * w * .25
        c.new_path(); c.arc(sx, yb - h - s * .4, s * .13, math.pi / 2, 1.5 * math.pi); c.stroke(); c.new_path(); c.arc(sx, yb - h - s * .14, s * .13, 1.5 * math.pi, math.pi / 2); c.stroke()

def cone(c, x, yb, s):
    c.move_to(x - s * .5, yb - s * 1.1); c.line_to(x + s * .5, yb - s * 1.1); c.line_to(x, yb); c.close_path(); fill_ink(c, (.85, .6, .32), s * .08)
    for k, col in enumerate((PINK, (.97, .95, .9), GREEN)):
        c.arc(x + (k - 1) * s * .32, yb - s * 1.25 - (k % 2) * s * .32, s * .34, 0, 7); fill_ink(c, col, s * .07)
    c.arc(x, yb - s * 1.95, s * .1, 0, 7); fill_ink(c, RED, s * .05)

def gift(c, x, yb, s):
    rr(c, x - s, yb - s * 1.5, s * 2, s * 1.5, s * .12); fill_ink(c, BLUE, s * .09)
    c.set_source_rgb(*YELLOW); c.rectangle(x - s * .17, yb - s * 1.5, s * .34, s * 1.5); c.fill()
    rr(c, x - s * 1.1, yb - s * 1.8, s * 2.2, s * .45, s * .1); fill_ink(c, BLUE, s * .09)
    c.set_source_rgb(*YELLOW); c.rectangle(x - s * .17, yb - s * 1.8, s * .34, s * .45); c.fill()
    for side in (-1, 1):
        c.save(); c.translate(x + side * s * .5, yb - s * 2.05); c.scale(1.4, 1); c.arc(0, 0, s * .27, 0, 7); c.restore(); fill_ink(c, YELLOW, s * .08)

def cake(c, x, yb, s):
    rr(c, x - s, yb - s * .9, s * 2, s * .9, s * .15); fill_ink(c, (1, .9, .8), s * .08)
    c.set_source_rgb(*PINK); rr(c, x - s, yb - s * .95, s * 2, s * .25, s * .1); c.fill()
    for i in range(5): pixel(c, x - s * .7 + i * s * .35, yb - s * .45, s * .14, RAINBOW[i + 1])
    rr(c, x - s * .08, yb - s * 1.5, s * .16, s * .55, s * .05); fill_ink(c, (.5, .8, 1), s * .05)
    flame(c, x, yb - s * 1.5, s * .22)

def moon(c, x, y, s):
    c.new_path(); c.arc(x, y, s, 0, 2 * math.pi); c.new_sub_path(); c.arc_negative(x + s * .45, y - s * .25, s * .8, 2 * math.pi, 0)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); fill_ink(c, YELLOW, s * .1); c.set_fill_rule(cairo.FILL_RULE_WINDING)

def sun(c, x, y, s):
    burst(c, x, y, s * 1.25, s * 1.6, 8, 0, 360, s * .16, ORANGE)
    c.arc(x, y, s, 0, 7); fill_ink(c, YELLOW, s * .1)

# ------------------------------------------------------------------ text (PIL, Fredoka Bold + ink stroke)
def check_english(s):
    bad = [ch for ch in s if ord(ch) > 0x7E]
    if bad: raise ValueError(f"simple English (ASCII) only: {s!r}")

def words(img, s, x, y, size, col, rot=0):
    check_english(s)
    f = ImageFont.truetype(FONT, size); sw = max(8, size // 8)
    tmp = Image.new("RGBA", (int(size * len(s) * .8 + 300), int(size * 2.4)), (0, 0, 0, 0)); td = ImageDraw.Draw(tmp)
    td.text((tmp.width / 2, tmp.height / 2), s, font=f, fill=c8(col) + (255,), anchor="mm", stroke_width=sw, stroke_fill=INK8 + (255,))
    if rot: tmp = tmp.rotate(rot, resample=Image.BICUBIC, expand=True)
    bb = tmp.getbbox()
    img.alpha_composite(tmp, (int(x - (bb[0] + bb[2]) / 2), int(y - (bb[1] + bb[3]) / 2)))

# ------------------------------------------------------------------ specs
X, Y, R0 = 750, 640, 300          # default Plink centre / radius on the work canvas
def P(**kw): return {"x": X, "y": Y, "R": R0, **kw}
def S(name, pl, back=None, front=None, w=None, crop=None):
    return dict(name=name, pl=pl, back=back, front=front, w=w or [], crop=crop)

TOPW, BOTW = 150, 1180            # word rows above the hat / below the feet
SPECS = [
 S("hi", P(eyes="open", mouth="grin", left="wave", rot=-.06), w=[("Hi!", 1230, 420, 230, ORANGE, 8)]),
 S("pop_it", P(eyes="happy", mouth="grin", baton="up", left="up", sq=1.05), back=lambda c: (splat(c, 330, 330, 80, PINK, 1), splat(c, 1210, 360, 70, BLUE, 2), splat(c, 1230, 790, 50, YELLOW, 3)),
   w=[("Pop it!", 750, BOTW, 210, RED, -3)]),
 S("good_morning", P(eyes="open", mouth="smile", left="up", ly=-.05), front=lambda c: sun(c, 1230, 330, 95),
   w=[("Good morning!", 750, BOTW, 160, ORANGE, 0)]),
 S("good_night", P(eyes="closed", mouth="small_o", baton="down", cheeks=.3), front=lambda c: (moon(c, 300, 330, 85), sparkle(c, 1200, 300, 40, (.85, .85, 1)), sparkle(c, 1270, 470, 28, (.85, .85, 1))),
   w=[("Good night", 750, BOTW, 170, BLUE, 0)]),
 S("thank_you", P(eyes="happy", mouth="smile", rot=.08, sq=.96, baton="down", left="front", cheeks=.7), front=lambda c: (heart(c, 1170, 320, 70, rot=.3), heart(c, 1270, 500, 45, rot=.5), heart(c, 330, 380, 55, rot=-.3)),
   w=[("Thank you!", 750, BOTW, 170, PINK, 0)]),
 S("ok", P(eyes="wink", mouth="grin", left="up"), front=lambda c: check(c, 1260, 380, 110), w=[("OK!", 750, BOTW, 220, GREEN, 0)]),
 S("yes", P(eyes="happy", mouth="laugh", baton="up", left="up", y=Y - 40, sq=1.07), back=lambda c: pixels(c, 750, 520, 560, 22, 4, avoid=(380, 120, 1180, 1100)),
   w=[("YES!", 750, BOTW, 230, YELLOW, 0)]),
 S("love_it", P(eyes="heart", mouth="grin", left="up"), front=lambda c: (heart(c, 300, 330, 80, rot=-.25), heart(c, 1230, 330, 95, rot=.2)),
   w=[("Love it!", 750, BOTW, 190, PINK, 0)]),
 S("sorry", P(eyes="teary", mouth="sad", baton="down", left="front", rot=.07, ly=.06, cheeks=.6), front=lambda c: drop(c, 1050, 340, 45),
   w=[("Sorry...", 750, BOTW, 180, BLUE, 0)]),
 S("no_no_no", P(eyes="shock", mouth="o", left="up", baton="up", hat="fly", sq=.93), back=lambda c: burst(c, 750, 620, 470, 560, 9, 190, 350, 16),
   w=[("NO NO NO!", 750, BOTW, 190, RED, -3)]),
 S("wow", P(eyes="star", mouth="o", left="up"), front=lambda c: (sparkle(c, 290, 360, 60), sparkle(c, 1240, 330, 50), sparkle(c, 1280, 560, 30)),
   w=[("Wow!", 750, BOTW, 220, YELLOW, 0)]),
 S("question", P(eyes="open", mouth="small_o", lx=.09, ly=-.06, rot=.12, baton="down"), w=[("?", 1260, 420, 320, BLUE, 12)]),
 S("hm", P(eyes="flat", mouth="flat", baton="down", cheeks=.2), w=[("...hm.", 750, BOTW, 180, VIOLET, 0)]),
 S("told_you", P(eyes="glance", mouth="smirk", baton="side", left="front"), front=lambda c: sparkle(c, 1230, 330, 40),
   w=[("Told you.", 750, BOTW, 180, VIOLET, 0)]),
 S("one_more_parade", P(eyes="determined", mouth="grin", baton="up", left="up"), front=lambda c: (note(c, 300, 430, 60), note(c, 1260, 330, 50, PINK)),
   w=[("One more", 750, 1120, 165, ORANGE, 0), ("parade!", 750, 1275, 165, ORANGE, 0)]),
 S("on_fire", P(eyes="determined", mouth="grin", left="up", baton="up"), back=lambda c: (flame(c, 290, 820, 110), flame(c, 1220, 860, 90, RED), flame(c, 1250, 470, 60)),
   w=[("On fire!", 750, BOTW, 200, ORANGE, 0)]),
 S("so_close", P(eyes="teary", mouth="wavy", left="up", baton="up", sq=.95, cheeks=.6), front=lambda c: (drop(c, 1060, 330, 45), pixel(c, 1240, 520, 60, RED, .2), burst(c, 1240, 520, 70, 110, 6, 0, 360, 10)),
   w=[("So close!", 750, BOTW, 190, RED, 0)]),
 S("lets_parade", P(eyes="happy", mouth="grin", baton="up", left="down", rot=.12), back=lambda c: (hlines(c, 120, 330, [560, 680, 800]), note(c, 1250, 330, 60), note(c, 1150, 230, 42, PINK)),
   w=[("Let's parade!", 750, BOTW, 170, GREEN, 0)]),
 S("see_you", P(eyes="wink", mouth="grin", left="wave", rot=.07), w=[("See you!", 750, BOTW, 190, BLUE, 0)]),
 S("oops", P(eyes="wink", mouth="tongue", baton="down", left="up", rot=-.1, ly=.04, cheeks=.7), back=lambda c: (splat(c, 1180, 980, 90, BLUE, 7), splat(c, 330, 420, 45, PINK, 8)), front=lambda c: drop(c, 1040, 330, 42),
   w=[("Oops!", 750, BOTW, 210, BLUE, -4)]),
 S("hurry", P(eyes="shock", mouth="wavy", baton="up", left="up", rot=.2, x=X + 60), back=lambda c: hlines(c, 120, 360, [520, 650, 780]), front=lambda c: (drop(c, 1230, 620, 40), drop(c, 440, 360, 34)),
   w=[("Hurry!", 750, BOTW, 210, ORANGE, -4)]),
 S("so_tired", P(eyes="flat", mouth="wavy", baton="down", left="down", sq=.82, rot=-.05, cheeks=.2), front=lambda c: drop(c, 1060, 420, 40),
   w=[("So tired", 750, BOTW, 180, BLUE, 0)]),
 S("snack_time", P(eyes="star", mouth="tongue", baton="down", left="open", x=X - 150), front=lambda c: cone(c, 1260, 1000, 150),
   w=[("Snack time!", 750, BOTW, 170, PINK, 0)]),
 S("tea_time", P(eyes="closed", mouth="smile", baton="down", left="open", x=X - 150, cheeks=.6), front=lambda c: mug(c, 1280, 1000, 230),
   w=[("Tea time", 750, BOTW, 180, PINK, 0)]),
 S("so_cold", P(eyes="open", mouth="wavy", baton="down", left="front", sq=.93), front=lambda c: (snowflake(c, 300, 330, 55), snowflake(c, 1230, 300, 45), snowflake(c, 1280, 560, 32), burst(c, 750, 650, 380, 440, 4, 160, 200, 12), burst(c, 750, 650, 380, 440, 4, -20, 20, 12)),
   w=[("So cold!", 750, BOTW, 190, BLUE, 0)]),
 S("merry_christmas", P(eyes="happy", mouth="grin", left="open", baton="up", x=X - 160), front=lambda c: (gift(c, 1270, 1010, 125), snowflake(c, 260, 300, 40), snowflake(c, 1330, 420, 34)),
   w=[("Merry", 750, 1120, 170, RED, 0), ("Christmas!", 750, 1275, 170, GREEN, 0)]),
 S("happy_new_year", P(eyes="happy", mouth="laugh", baton="up", left="up"), back=lambda c: pixels(c, 750, 500, 560, 20, 9, avoid=(380, 120, 1180, 1100)),
   w=[("Happy", 750, 1120, 170, YELLOW, 0), ("New Year!", 750, 1275, 170, YELLOW, 0)]),
 S("happy_birthday", P(eyes="happy", mouth="grin", left="open", baton="up", x=X - 160), front=lambda c: (cake(c, 1270, 1010, 160), pixels(c, 1270, 470, 200, 8, 5)),
   w=[("Happy", 750, 1120, 170, PINK, 0), ("Birthday!", 750, 1275, 170, PINK, 0)]),
 S("congrats", P(eyes="star", mouth="laugh", baton="up", left="up", sq=1.05), back=lambda c: (pixels(c, 750, 500, 570, 24, 12, avoid=(380, 120, 1180, 1100)), burst(c, 750, 560, 460, 540, 9, 195, 345, 14)),
   w=[("Congrats!", 750, BOTW, 200, ORANGE, 0)]),
 S("you_can_do_it", P(eyes="determined", mouth="grin", baton="up", left="up"), back=lambda c: burst(c, 750, 560, 470, 560, 7, 200, 340, 14, ORANGE), front=lambda c: sparkle(c, 290, 330, 55),
   w=[("You can", 750, 1120, 170, ORANGE, 0), ("do it!", 750, 1275, 170, ORANGE, 0)]),
 S("hugs", P(eyes="closed", mouth="smile", left="open", baton="open", sq=1.02, cheeks=.7), front=lambda c: (heart(c, 300, 300, 60, rot=-.3), heart(c, 1200, 280, 80, rot=.3)),
   w=[("Hugs!", 750, BOTW, 210, PINK, 0)]),
 S("peek", P(eyes="open", mouth="smile", lx=.09, ly=.03, rot=.12, left="none", baton="front"), crop=890),
 S("whoa", P(eyes="spiral", mouth="wavy", baton="down", left="up", rot=.1, hat="fly", cheeks=.3), front=lambda c: (sparkle(c, 330, 330, 46), sparkle(c, 1180, 250, 40, PINK), sparkle(c, 1280, 470, 30, BLUE), sparkle(c, 290, 560, 26, GREEN)),
   w=[("Whoa...", 750, BOTW, 200, VIOLET, 0)]),
 S("got_it", P(eyes="open", mouth="grin", baton="up", left="front"), front=lambda c: check(c, 1260, 470, 110), w=[("Got it!", 750, BOTW, 200, GREEN, 0)]),
 S("haha", P(eyes="happy", mouth="laugh", baton="side", left="front", rot=-.08, sq=.96), front=lambda c: (drop(c, 470, 560, 34), drop(c, 1030, 560, 34), burst(c, 750, 620, 460, 540, 5, 210, 330, 14)),
   w=[("Haha!", 1240, 860, 200, ORANGE, -8)]),
 S("miss_you", P(eyes="teary", mouth="sad", ly=-.06, baton="down", left="front", cheeks=.6), front=lambda c: heart(c, 1220, 330, 70, rot=.25),
   w=[("Miss you", 750, BOTW, 180, PINK, 0)]),
 S("unstoppable", P(eyes="determined", mouth="grin", baton="up", left="down", rot=.18, x=X + 120), back=lambda c: trail(c, 230, 830, 660, 46),
   w=[("Unstoppable!", 750, BOTW, 165, RED, -3)]),
 S("team", P(eyes="happy", mouth="grin", baton="up", left="up", R=240, x=750, y=560),
   front=lambda c: (member(c, "Bun", 330, 880, 140, "happy"), member(c, "Petal", 1170, 880, 140), member(c, "Scoop", 750, 1010, 120, "happy")),
   w=[("Teamwork!", 750, 1290, 170, GREEN, 0)]),
 S("so_clean", P(eyes="wink", mouth="grin", baton="side", left="up"), front=lambda c: (sparkle(c, 290, 330, 70), sparkle(c, 1240, 300, 60), sparkle(c, 1270, 560, 36), sparkle(c, 330, 600, 30)),
   w=[("So clean!", 750, BOTW, 190, BLUE, 0)]),
 S("bye", P(eyes="happy", mouth="grin", left="wave", baton="up", rot=-.05), w=[("Bye!", 1240, 440, 230, ORANGE, -8)]),
]

def to_pil(s):
    a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4)[:, :s.get_width()].astype(np.float32)
    al = a[..., 3:4]; rgb = np.where(al > 0, a[..., :3] * 255 / np.maximum(al, 1), 0)      # un-premultiply (no dark halos)
    out = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], al[..., 0]]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")

def outline(img, rad=14):
    a = np.array(img.getchannel("A")).astype(np.float32) / 255
    dist = ndimage.distance_transform_edt(a < 0.5)
    o = np.clip(rad + 1 - dist, 0, 1)
    base = Image.new("RGBA", img.size, (255, 255, 255, 0)); base.putalpha(Image.fromarray((np.maximum(o, a) * 255).astype(np.uint8)))
    base.alpha_composite(img)
    return base

def fit(img, w, h, margin):
    bb = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(); img = img.crop(bb)
    k = min((w - 2 * margin) / img.width, (h - 2 * margin) / img.height)
    im = img.convert("RGBa").resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS).convert("RGBA")
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
    return out

LAYOUTS = {"v10": {}, "compact": {1180: 1060, 1120: 1035, 1275: 1180, 1290: 1200}}   # v1.1: words tuck over the drips
LAYOUT = "compact"
def render(sp):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW, CH + 200); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if sp["back"]: sp["back"](c)
    plink(c, **sp["pl"])
    if sp["front"]: c.set_line_cap(cairo.LINE_CAP_ROUND); sp["front"](c)
    img = to_pil(s)
    lay = LAYOUTS[LAYOUT]
    for w in sp["w"]:
        w = list(w)
        if w[1] == 750: w[2] = lay.get(w[2], w[2])          # only bottom word rows move; side words stay
        words(img, *w)
    if sp["crop"]:
        img = img.crop((0, 0, CW, sp["crop"])); d = ImageDraw.Draw(img); bb = img.getbbox(); ext = sp.get("bar", 120)
        d.rounded_rectangle((bb[0] - ext, img.height - 40, bb[2] + ext, img.height - 2), radius=16, fill=(255, 210, 63, 255), outline=INK8 + (255,), width=10)
    return outline(img)

def body_share(sp, img, w=370, h=320, margin=10):
    """QA metric: Plink body height (drip body + hat excluded, R * 2.15 * sq) in final sticker px / sticker height"""
    bb = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    k = min((w - 2 * margin) / (bb[2] - bb[0]), (h - 2 * margin) / (bb[3] - bb[1]))
    pl = sp["pl"]; return pl["R"] * 2.15 * pl.get("sq", 1.0) * k / h

PRESETS = {"draft": dict(masters=None), "standard": dict(masters=2), "max": dict(masters="native")}

if __name__ == "__main__":
    import argparse, json
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    ap.add_argument("--v10", action="store_true", help="v1.0 word layout (for side-by-side / QA only)"); ap.add_argument("--out", default=OUT)
    a = ap.parse_args(); pr = PRESETS[a.preset]
    if a.v10: LAYOUT = "v10"
    os.makedirs(a.out, exist_ok=True)
    ids = a.ids or list(range(1, len(SPECS) + 1))
    assert len(SPECS) == 40, len(SPECS)
    log = {}
    for i in ids:
        sp = SPECS[i - 1]; big = render(sp)
        fit(big, 370, 320, 10).save(os.path.join(a.out, f"{i:02d}.png"), optimize=True)
        log[f"{i:02d}"] = {"name": sp["name"], "body_share": round(body_share(sp, big), 3)}
        if pr["masters"] and not a.v10:
            md = os.path.join(HERE, "masters", a.preset); os.makedirs(md, exist_ok=True)
            if pr["masters"] == 2: fit(big, 740, 640, 20).save(os.path.join(md, f"{i:02d}.png"), optimize=True)
            else: big.crop(big.getchannel("A").getbbox()).save(os.path.join(md, f"{i:02d}.png"), optimize=True)
        print(i, sp["name"], log[f"{i:02d}"]["body_share"])
    if not a.v10:
        os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
        json.dump({"preset": a.preset, "layout": LAYOUT, "stickers": log}, open(os.path.join(HERE, "source", "build_log.json"), "w"), indent=1)
    else:
        json.dump(log, open(os.path.join(a.out, "build_log.json"), "w"), indent=1)
    if not a.ids and not a.v10:
        main = S("main", P(eyes="happy", mouth="grin", baton="up", left="up"), back=lambda c: (splat(c, 330, 380, 70, PINK, 1), splat(c, 1180, 400, 60, BLUE, 2)))
        fit(render(main), 240, 240, 8).save(os.path.join(HERE, "main.png"), optimize=True)
        tab = S("tab", P(eyes="open", mouth="grin", left="none", baton="front"), crop=880); tab["bar"] = 10
        fit(render(tab), 96, 74, 2).save(os.path.join(HERE, "tab.png"), optimize=True)
        print("main.png tab.png")
