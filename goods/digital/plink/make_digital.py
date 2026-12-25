"""Plink digital pack (X4): wallpapers (phone / desktop / story) + phone icon pack.
Plink and the parade blobs are drawn ONLY by the canonical cairo geometry in goods/line/plink/make_stickers.py
(= paintparade ip/plink_draw.py = index.html plinkDraw); props (splats, pixels, hearts, notes) from the same file.
Colours: the game's peach background (index.html radial #ffe9d2 -> #ffc9a0) and its plum (dark mode).
Vector, so every size is just a cairo scale. No words on the art; the studio paper lantern hides in each wallpaper.
Usage: python3 make_digital.py [--preset draft|standard|max]
"""
import os, sys, math, random
import cairocffi as cairo
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "plink"))
import digilib as D
import make_stickers as M

PEACH_IN, PEACH_OUT = (1, .914, .824), (1, .788, .627)
PLUM_IN, PLUM_OUT = (.30, .17, .34), (.17, .09, .20)
MEMBERS = ["Bun", "Petal", "Scoop", "Finn", "Dot", "Tock"]

def surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); return s, c

def bg(c, w, h, inner, outer, cx=.5, cy=0.0, r=1.25):
    g = cairo.RadialGradient(w * cx, h * cy, 0, w * cx, h * cy, max(w, h) * r)
    g.add_color_stop_rgb(0, *inner); g.add_color_stop_rgb(1, *outer); c.set_source(g); c.paint()

def confetti(c, w, h, n, seed, s, avoid=None, alpha=0.55):
    """soft background pixels (faded, no ink) so the foreground reads"""
    r = random.Random(seed)
    for k in range(n):
        x, y = r.uniform(0, w), r.uniform(0, h)
        if avoid and avoid[0] < x < avoid[2] and avoid[1] < y < avoid[3]: continue
        sz = r.uniform(.5, 1) * s; col = M.RAINBOW[k % 6]
        c.save(); c.translate(x, y); c.rotate(r.uniform(-.6, .6)); c.rectangle(-sz / 2, -sz / 2, sz, sz); c.restore()
        c.set_source_rgba(*col, alpha); c.fill()

def plink_at(c, x, y, R, **kw):
    M.plink(c, x, y, R, **kw)

def done(s, egg=None):
    img = M.to_pil(s)
    if egg: D.paper_lantern(img, *egg)
    return img

def portrait(W, H, variant, story=False):
    u = W / 1170; s, c = surface(W, H)
    if variant == "pop":
        bg(c, W, H, PEACH_IN, PEACH_OUT, cy=.35)
        confetti(c, W, H, int(80 * W * H / 2.9e6), 3, 46 * u)
        cy = H * (.56 if not story else .5); R = 300 * u
        for (x, y, r, col, sd) in [(.2, -.17, 105, M.PINK, 1), (.82, -.2, 95, M.BLUE, 2), (.86, .2, 70, M.YELLOW, 3), (.14, .2, 80, M.GREEN, 4)]:
            M.splat(c, W * x, cy + H * y * (1 if not story else 1.25), r * u, col, sd)
        M.pixels(c, W / 2, cy, 470 * u, n=16, seed=7, avoid=(W * .2, cy - R * 1.9, W * .8, cy + R * 1.4), s=(30 * u, 52 * u))
        M.sparkle(c, W * .27, cy - R * 1.55, 44 * u); M.sparkle(c, W * .76, cy - R * 1.2, 34 * u)
        plink_at(c, W / 2, cy, R, eyes="happy", mouth="grin", baton="up", left="up", sq=1.04)
        img = done(s, (W * .9, H * .86, 1.6 * u))
    elif variant == "parade":
        bg(c, W, H, PLUM_IN, PLUM_OUT, cy=.4)
        confetti(c, W, H, int(70 * W * H / 2.9e6), 5, 40 * u, alpha=.35)
        # the parade marches up a wavy road toward the viewer: back members small and high, Plink big in front
        pts = [(.78, .36, 62), (.34, .42, 70), (.72, .5, 80), (.28, .57, 90), (.7, .645, 100), (.15, .71, 110)]   # v1.2: last member .26 -> .15 (clear of the bigger Plink)
        road = cairo.LinearGradient(0, H * .3, 0, H)
        road.add_color_stop_rgba(0, 1, .8, .55, 0); road.add_color_stop_rgba(1, 1, .8, .55, .22)
        c.new_path(); c.move_to(W * .5, H * .3)
        c.curve_to(W * 1.1, H * .45, W * -.1, H * .6, W * .55, H * .78); c.line_to(W * 1.0, H); c.line_to(W * 0, H)
        c.curve_to(W * -.35, H * .62, W * .9, H * .5, W * .5, H * .3); c.close_path(); c.set_source(road); c.fill()
        for k, (x, y, r) in enumerate(pts):
            M.member(c, MEMBERS[k], W * x, H * y, r * u, mood="happy" if k % 2 else "smile")
        for (x, y) in ((.53, .4), (.5, .55), (.48, .69)): M.note(c, W * x, H * y, 34 * u, M.RAINBOW[int(x * 10) % 6])
        plink_at(c, W * .54, H * .775, 255 * u, eyes="open", mouth="grin", baton="up", left="wave", rot=-.05)
        img = done(s, (W * .1, H * .465, 1.3 * u))
    elif variant == "pattern":
        img = pattern(W, H, 300 * u)
    return img

def landscape(W, H, variant):
    u = H / 1080; s, c = surface(W, H)
    if variant == "parade":
        bg(c, W, H, PEACH_IN, PEACH_OUT, cy=.2)
        confetti(c, W, H, int(70 * W * H / 2.1e6), 9, 34 * u)
        gy = H * .74
        c.rectangle(0, gy + 40 * u, W, H); c.set_source_rgba(1, .7, .5, .35); c.fill()
        for k, name in enumerate(MEMBERS):
            x = W * (.2 + k * .085); bob = (k % 2) * 18 * u
            M.member(c, name, x, gy - bob, (60 + k * 4) * u, mood="happy" if k % 2 else "smile")
        for k in range(4): M.note(c, W * (.26 + k * .14), H * (.36 + (k % 2) * .07), 30 * u, M.RAINBOW[k + 1])
        M.splat(c, W * .9, H * .2, 70 * u, M.PINK, 2); M.splat(c, W * .55, H * .14, 46 * u, M.BLUE, 3)
        plink_at(c, W * .8, gy - 150 * u, 210 * u, eyes="happy", mouth="grin", baton="up", left="wave", rot=.04)
        img = done(s, (W * .14, gy + 20 * u, 1.3 * u))
    elif variant == "pattern":
        img = pattern(W, H, 240 * u)
    return img

def pattern(W, H, cell):
    s, c = surface(W, H)
    bg(c, W, H, PEACH_IN, PEACH_OUT, cy=.5, r=.9)
    rows = int(H / cell) + 2; cols = int(W / cell) + 2; n = 0
    for j in range(rows):
        for i in range(cols):
            x = i * cell + (cell / 2 if j % 2 else 0); y = j * cell * .9
            kind = (i + 2 * j) % 4
            if kind == 0:
                plink_at(c, x, y, cell * .19, eyes=["open", "happy", "wink"][n % 3], mouth=["grin", "smile"][n % 2], baton=["up", "side"][n % 2], left=["wave", "down"][n % 2], rot=(n % 3 - 1) * .08); n += 1
            elif kind == 1:
                M.member(c, MEMBERS[(i + j) % 6], x, y, cell * .17, mood=["happy", "smile"][(i + j) % 2])
            elif kind == 2:
                M.heart(c, x - cell * .1, y, cell * .14, M.RAINBOW[(i + j) % 6], -.2); M.pixel(c, x + cell * .16, y + cell * .12, cell * .09, M.RAINBOW[(i + j + 2) % 6], .3)
            else:
                M.splat(c, x, y, cell * .12, M.RAINBOW[(i * 3 + j) % 6], i + j); M.sparkle(c, x + cell * .2, y - cell * .16, cell * .06)
    img = M.to_pil(s)
    D.paper_lantern(img, cell * 1.5 + cell * .15, cell * .9 * 2 + cell * .1, cell / 130)
    return img

# ------------------------------------------------------------------ icons (one parade colour per icon)
ICON_POSE = {"phone": dict(eyes="open", mouth="grin", left="wave"), "messages": dict(eyes="happy", mouth="grin"),
             "camera": dict(eyes="wink", mouth="grin"), "photos": dict(eyes="happy", mouth="smile"), "music": dict(eyes="happy", mouth="grin", baton="up"),
             "mail": dict(eyes="open", mouth="smile"), "browser": dict(eyes="open", mouth="small_o"), "maps": dict(eyes="open", mouth="smile", baton="up"),
             "clock": dict(eyes="closed", mouth="small_o"), "weather": dict(eyes="happy", mouth="grin", left="up"), "notes": dict(eyes="open", mouth="smile"),
             "settings": dict(eyes="open", mouth="smile"), "games": dict(eyes="happy", mouth="grin", baton="up", left="up")}

def icon(name, N, k):
    col = M.RAINBOW[k % 6]; light = tuple(min(1, v * .55 + .45) for v in col)
    s, c = surface(N, N)
    bg(c, N, N, light, col, cy=.0, r=1.1)
    img = M.to_pil(s)
    g = D.glyph(name, int(N * .46), (1, 1, 1), outline=M.INK, ow=.05)   # v1.1: .40 -> .46
    img.alpha_composite(g, (int(N * .27), int(N * .055)))
    s2, c2 = surface(N, N)
    c2.arc(N * .5, N * .8, N * .2, 0, 7); c2.set_source_rgba(1, 1, 1, .55); c2.fill()
    plink_at(c2, N * .5, N * .78, N * .15, cheeks=.4, **{"baton": "side", "left": "down", **ICON_POSE[name]})
    img.alpha_composite(M.to_pil(s2))
    return img

def avatar(N):
    s, c = surface(N, N); bg(c, N, N, PEACH_IN, PEACH_OUT, cy=.3, r=1)
    confetti(c, N, N, 16, 2, N * .05)
    plink_at(c, N * .5, N * .6, N * .27, eyes="happy", mouth="grin", baton="up", left="wave")
    return M.to_pil(s)

if __name__ == "__main__":
    PRE = D.preset_from_argv(sys.argv); P = D.PRESETS[PRE]; OUT = D.outdir("plink", PRE); out = lambda *p: os.path.join(OUT, *p)
    made = []
    for (w, h) in P["phone"]:
        for v in ("pop", "parade", "pattern"):
            f = out("wallpapers", f"plink_phone_{v}_{w}x{h}.png"); D.save_rgb(portrait(w, h, v), f); made.append(f)
    for (w, h) in P["desktop"]:
        for v in ("parade", "pattern"):
            f = out("wallpapers", f"plink_desktop_{v}_{w}x{h}.png"); D.save_rgb(landscape(w, h, v), f); made.append(f)
    for (w, h) in P["story"]:
        f = out("wallpapers", f"plink_story_pop_{w}x{h}.png"); D.save_rgb(portrait(w, h, "pop", story=True), f); made.append(f)
    N = P["icon"]
    for k, n in enumerate(D.ICONS):
        f = out("icons", f"plink_icon_{n}.png"); D.save_rgb(icon(n, N, k), f); made.append(f)
    f = out("icons", "plink_avatar.png"); D.save_rgb(avatar(N), f); made.append(f)
    print("\n".join(made))
