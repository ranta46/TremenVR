"""Gloamrun digital pack (X4): wallpapers (phone / desktop / story) + phone icon pack.
Rook, the Hush, the Long Back and the last train come ONLY from the canonical TheHush/film_kit/gloamrun_engine.py
(draw_rook / draw_hush / draw_longback / draw_train - the same calls the films use, geometry untouched).
Rook and the Hush are drawn directly at the target size (they take a scale); the train and the Long Back are drawn on the
engine's own canvas and scaled (crisp up to k = 1; the max-preset 4K desktop upscales them slightly).
World (canon palette: night / dawn sky, the low big moon that backlights the Hush, the Needle, Kesmoor, the trestle) is
re-drawn here with a scale factor. Where the Hush passes, the town lights are out (canon). No words on the art.
Needs the TheHush repo cloned next to TremenVR. Usage: python3 make_digital.py [--preset draft|standard|max]
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "TheHush", "film_kit"))
import digilib as D
import gloamrun_engine as G

def sky(W, H, horizon, kind):
    if kind == "dawn": top, mid, low = G.DAWN_TOP, G.DAWN_MID, G.DAWN_LOW
    else: top, mid, low = G.NIGHT_TOP, G.NIGHT_MID, G.NIGHT_LOW
    h = horizon / H
    return D.vgrad(W, H, [(0, top), (h * .7, mid), (h, low), (1, low)])

def moon(img, x, y, r):
    D.add_glow(img, x, y, r * 3.8, (150, 160, 255), 0.30)
    d = ImageDraw.Draw(img); d.ellipse((x - r, y - r, x + r, y + r), fill=(236, 232, 214, 255))
    for cx, cy, rr in ((-.5, -.4, .2), (.4, .25, .27), (-.15, .45, .12)):
        d.ellipse((x + cx * r - rr * r, y + cy * r - rr * r, x + cx * r + rr * r, y + cy * r + rr * r), fill=(214, 208, 190, 255))

def far(img, rail, k, kind, seed=5, needle_x=None):
    d = ImageDraw.Draw(img); r = random.Random(seed); W = img.width
    col = (26, 22, 52, 255) if kind == "night" else (120, 86, 120, 255)
    x = 0
    while x < W:
        w = r.randint(60, 160) * k; h = r.randint(260, 620) * k; top = rail - 120 * k - h
        d.polygon([(x, rail), (x + w * .3, top + 40 * k), (x + w * .5, top), (x + w * .7, top + 50 * k), (x + w, rail)], fill=col)
        x += w + r.randint(40, 220) * k
    if needle_x is not None:
        nx = needle_x; ty = rail - 920 * k
        d.polygon([(nx - 70 * k, rail), (nx - 10 * k, ty), (nx + 10 * k, ty), (nx + 70 * k, rail)], fill=col)
        D.add_glow(img, nx, ty - 6 * k, 40 * k, (255, 58, 40), 0.8)
        d = ImageDraw.Draw(img); d.ellipse((nx - 9 * k, ty - 15 * k, nx + 9 * k, ty + 3 * k), fill=G.SIGNAL)

def town(img, rail, k, kind, seed=9, dark_left_of=None, bell_x=None):
    """Kesmoor: steep roofs, chimneys, warm windows; lights out left of dark_left_of (the Hush passed there)"""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed); W = img.width
    base = (34, 26, 50, 255) if kind == "night" else (90, 62, 86, 255)
    x = -30 * k
    while x < W:
        w = r.randint(150, 280) * k; h = r.randint(140, 340) * k; top = rail - 40 * k - h; peak = top - r.randint(70, 150) * k
        d.rectangle((x, top, x + w, rail), fill=base)
        d.polygon([(x - 12 * k, top + 4 * k), (x + w / 2, peak), (x + w + 12 * k, top + 4 * k)], fill=base)
        if r.random() < 0.6:
            cx = x + r.randint(20, max(21, int((w / k) - 50))) * k; d.rectangle((cx, peak + 40 * k, cx + 26 * k, top), fill=base)
        wy = top + 30 * k
        while wy < rail - 60 * k:
            wx = x + 26 * k
            while wx < x + w - 40 * k:
                if r.random() < 0.45:
                    lit = dark_left_of is None or wx > dark_left_of
                    d.rectangle((wx, wy, wx + 24 * k, wy + 34 * k), fill=(255, 196, 110, 255) if lit else (20, 16, 30, 255))
                wx += 64 * k
            wy += 70 * k
        x += w + r.randint(0, 30) * k
    if bell_x is not None:      # the bell tower of Kesmoor station
        bx = bell_x; d.rectangle((bx - 55 * k, rail - 620 * k, bx + 55 * k, rail), fill=base)
        d.polygon([(bx - 75 * k, rail - 610 * k), (bx, rail - 780 * k), (bx + 75 * k, rail - 610 * k)], fill=base)
        lit = dark_left_of is None or bx > dark_left_of
        d.rectangle((bx - 26 * k, rail - 560 * k, bx + 26 * k, rail - 490 * k), fill=(255, 210, 130, 255) if lit else (20, 16, 30, 255))
    g = lay.filter(ImageFilter.GaussianBlur(10 * k)); img.alpha_composite(Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 0)), g, 0.7)); img.alpha_composite(lay)

def trestle(img, rail, k, kind):
    d = ImageDraw.Draw(img); W, H = img.size
    wood = (40, 30, 34, 255) if kind == "night" else (80, 56, 52, 255)
    # the gorge under the line (mist fading to dark), so the trestle stands over depth
    top, bot = ((34, 26, 50), (8, 7, 14)) if kind == "night" else ((150, 104, 120), (60, 42, 64))
    gz = D.vgrad(W, max(1, H - int(rail)), [(0, top), (1, bot)]); img.alpha_composite(gz, (0, int(rail)))   # v1.1: was int(H - rail) -> 1-px sky line at the bottom edge
    d = ImageDraw.Draw(img)
    x = 0
    while x < W + 320 * k:
        d.polygon([(x, rail + 30 * k), (x + 40 * k, rail + 30 * k), (x + 140 * k, H), (x + 100 * k, H)], fill=wood)
        d.polygon([(x + 280 * k, rail + 30 * k), (x + 320 * k, rail + 30 * k), (x + 220 * k, H), (x + 180 * k, H)], fill=wood)
        d.line((x + 20 * k, rail + 160 * k, x + 300 * k, rail + 160 * k), fill=wood, width=max(2, int(12 * k)))
        if H - rail > 500 * k: d.line((x + 60 * k, rail + 420 * k, x + 260 * k, rail + 420 * k), fill=wood, width=max(2, int(12 * k)))
        x += 320 * k
    x = 0
    while x < W: d.rectangle((x, rail + 8 * k, x + 22 * k, rail + 30 * k), fill=(54, 42, 44, 255)); x += 40 * k
    d.rectangle((0, rail - 2 * k, W, rail + 10 * k), fill=(120, 120, 132, 255))

def engine_layer(draw, k, anchor):
    """draw with an engine-canvas function, scale by k, return (layer, offset of anchor) -> paste at target anchor"""
    lay = Image.new("RGBA", (G.W, G.H), (0, 0, 0, 0)); draw(lay)
    bb = lay.getbbox(); lay = lay.crop(bb)
    sl = lay.resize((max(1, round(lay.width * k)), max(1, round(lay.height * k))), Image.LANCZOS)
    return sl, ((anchor[0] - bb[0]) * k, (anchor[1] - bb[1]) * k)

def put_train(img, x, rail, k, cars=2, lamp=1.0, dark=0.0):
    ex = 1900
    sl, (ax, ay) = engine_layer(lambda L: G.draw_train(L, 0.3, G.train(x=ex, y=G.RAIL, cars=cars, lamp=lamp, dark=dark)), k, (ex, G.RAIL))
    D.paste(img, sl, x - ax, rail - ay)
    return lambda i: (x + (-860 - i * 500) * k, rail - 160 * k)      # car_seat in target coordinates

def put_longback(img, x, y, k, sc=0.5):
    sl, (ax, ay) = engine_layer(lambda L: G.draw_longback(L, 0.4, 1500, 700, sc=sc), k, (1500, 700))
    D.paste(img, sl, x - ax, y - ay)

def rook(img, **kw): G.draw_rook(img, 0.3, G.rook(**kw))
def hush(img, **kw):
    """the Hush drawn at 2x and scaled down (its smoke layer is half-res in the engine; this keeps the mask edge clean)"""
    big = Image.new("RGBA", (img.width * 2, img.height * 2), (0, 0, 0, 0))
    kw = dict(kw); kw["sc"] *= 2; kw["x"] *= 2; kw["y"] *= 2
    G.draw_hush(big, 0.7, G.hush(**kw))
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))

def portrait(W, H, variant, story=False):
    u = W / 1170; rail = H * (.8 if not story else .76); k = 1.0 * u
    if variant == "hush":            # the Hush rises behind Kesmoor; the last train runs with its lamp on
        img = sky(W, H, rail, "night"); D.stars(img, int(W * H / 5000), 0, rail * .7, seed=3)
        my = H * (.43 if not story else .4)
        moon(img, W * .5, my + 20 * u, 330 * u)
        far(img, rail, k, "night", needle_x=W * .86)
        hush(img, sc=1.25 * u, x=W * .5, y=my, hand="shh", eye=1.0, near=0.4)
        town(img, rail, k, "night", dark_left_of=W * .45, bell_x=W * .18)
        trestle(img, rail, k, "night")
        seat = put_train(img, W * 1.12, rail, k * .9, cars=2)
        sx, sy = seat(0); rook(img, x=sx, y=sy, sc=.75 * u, face=-1, pose="shh", look=-0.3, eye=1.3)
        D.paper_lantern(img, W * .62, rail - 2 * u, 1.3 * u)
    elif variant == "dawn":          # morning after the night: lights on, Rook waves from the rail
        img = sky(W, H, rail, "dawn")
        D.add_glow(img, W * .62, rail - 120 * u, 900 * u, (255, 214, 150), 0.6)
        d = ImageDraw.Draw(img); sr = 150 * u; d.ellipse((W * .62 - sr, rail - 260 * u - sr, W * .62 + sr, rail - 260 * u + sr), fill=(255, 236, 196, 255))
        far(img, rail, k, "dawn", needle_x=W * .16)
        town(img, rail, k, "dawn", bell_x=W * .84)
        trestle(img, rail, k, "dawn")
        rook(img, x=W * .47, y=rail, sc=2.55 * u, face=1, pose="wave", look=0.25, beak=0.5, eye=1.1)
        D.paper_lantern(img, W * .9, rail - 2 * u, 1.4 * u)
    elif variant == "longback":      # Rook rides his old friend across the night
        img = sky(W, H, rail, "night"); D.stars(img, int(W * H / 3800), 0, rail * .8, seed=12)
        moon(img, W * .78, H * .33, 120 * u)
        far(img, rail, k, "night", needle_x=W * .3)
        # v1.2: the Long Back 0.34 -> 0.48, tail off the left edge, head in frame, Rook 0.70 -> 1.0 on its back
        f = 0.48 / 0.34
        lbx, lby = W * .5 + 165 * u * f - W * .12, H * .47
        put_longback(img, lbx, lby, k, sc=0.48)
        rook(img, x=lbx - 120 * u * f, y=lby - 36 * u * f, sc=1.0 * u, face=1, pose="wave", look=0.3, beak=0.4)
        town(img, rail, k, "night", bell_x=W * .86)
        trestle(img, rail, k, "night")
        D.paper_lantern(img, W * .2, rail - 2 * u, 1.3 * u)
    return img

def landscape(W, H, variant):
    u = H / 1080; rail = H * .78; k = .75 * u
    if variant == "lasttrain":
        img = sky(W, H, rail, "night"); D.stars(img, int(W * H / 6000), 0, rail * .7, seed=5)
        moon(img, W * .3, H * .36, 170 * u)
        far(img, rail, k, "night", needle_x=W * .88)
        hush(img, sc=.95 * u, x=W * .3, y=H * .34, hand="shh", eye=1.0, near=0.3)
        town(img, rail, k, "night", dark_left_of=W * .4, bell_x=W * .62)
        trestle(img, rail, k, "night")
        seat = put_train(img, W * .93, rail, k, cars=2)
        sx, sy = seat(1); rook(img, x=sx, y=sy, sc=.62 * u, face=-1, pose="idle", look=-0.5, eye=1.4)
        D.paper_lantern(img, W * .5, rail - 2 * u, 1.1 * u)
    elif variant == "dawn":
        img = sky(W, H, rail, "dawn")
        D.add_glow(img, W * .7, rail - 60 * u, 700 * u, (255, 214, 150), 0.6)
        far(img, rail, k, "dawn", needle_x=W * .12)
        put_longback(img, W * .5, H * .34, k, sc=0.5)
        rook(img, x=W * .5 - 150 * k * 1.0, y=H * .34 - 30 * k, sc=.7 * u, face=1, pose="celebrate", look=0.2, beak=0.6)
        town(img, rail, k, "dawn", bell_x=W * .8)
        trestle(img, rail, k, "dawn")
        seat = put_train(img, W * .45, rail, k, cars=2, lamp=0.4)
        D.paper_lantern(img, W * .9, rail - 2 * u, 1.1 * u)
    return img

# ------------------------------------------------------------------ icons
HUSH_ICONS = {"clock", "settings"}
def icon(name, N):
    img = D.vgrad(N, N, [(0, G.NIGHT_TOP), (0.7, G.NIGHT_MID), (1, G.NIGHT_LOW)])
    D.stars(img, 12, N * .04, N * .45, seed=len(name) * 7, smin=N / 650, smax=N / 280)
    hz = name in HUSH_ICONS
    gcol = tuple(v / 255 for v in (G.PALE if hz else G.BRASS))
    g = D.glyph(name, int(N * .43), gcol, outline=tuple(v / 255 for v in G.INK), ow=.035)   # v1.1: .38 -> .43
    D.add_glow(img, N * .5, N * .26, N * .29, G.RIM if hz else (255, 196, 110), 0.30)
    img.alpha_composite(g, (int(N * .285), int(N * .045)))
    if hz:
        hush(img, sc=N / 1024 * .95, x=N * .5, y=N * .81, hand="shh", eye=1.0)
    else:
        rook(img, x=N * .5, y=N * .975, sc=N / 1024 * 1.42, face=1, pose="idle" if name not in ("phone", "messages") else "wave",
             look=0.15, beak=0.4 if name in ("phone", "messages", "music") else 0.0, eye=1.2)
    return img

def avatar(N):
    img = D.vgrad(N, N, [(0, G.NIGHT_TOP), (1, G.NIGHT_LOW)])
    D.stars(img, 30, 0, N * .7, seed=4, smin=N / 700, smax=N / 300)
    moon(img, N * .76, N * .26, N * .1)
    rook(img, x=N * .46, y=N * .97, sc=N / 1024 * 2.6, face=1, pose="shh", look=0.2, eye=1.3)
    return img

if __name__ == "__main__":
    PRE = D.preset_from_argv(sys.argv); P = D.PRESETS[PRE]; OUT = D.outdir("gloamrun", PRE); out = lambda *p: os.path.join(OUT, *p)
    made = []
    for (w, h) in P["phone"]:
        for v in ("hush", "dawn", "longback"):
            f = out("wallpapers", f"gloamrun_phone_{v}_{w}x{h}.png"); D.save_rgb(portrait(w, h, v), f); made.append(f)
    for (w, h) in P["desktop"]:
        for v in ("lasttrain", "dawn"):
            f = out("wallpapers", f"gloamrun_desktop_{v}_{w}x{h}.png"); D.save_rgb(landscape(w, h, v), f); made.append(f)
    for (w, h) in P["story"]:
        f = out("wallpapers", f"gloamrun_story_hush_{w}x{h}.png"); D.save_rgb(portrait(w, h, "hush", story=True), f); made.append(f)
    N = P["icon"]
    for n in D.ICONS:
        f = out("icons", f"gloamrun_icon_{n}.png"); D.save_rgb(icon(n, N), f); made.append(f)
    f = out("icons", "gloamrun_avatar.png"); D.save_rgb(avatar(N), f); made.append(f)
    print("\n".join(made))
