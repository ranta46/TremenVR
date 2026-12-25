"""Ranta digital pack (X4): wallpapers (phone / desktop / story) + phone icon pack.
Ranta and Hoshi are drawn ONLY by the canonical ranta_engine.draw_ranta / draw_hoshi (geometry unchanged; the only
patch is the bigger working layer that make_pod.py also uses, so sc can go above 1.6). Props: goods/line/ranta/make_stickers.py.
World = the canon night rooftop (ranta_engine.build_background), re-drawn here with a scale factor so any size is sharp.
No words on the art. The studio paper lantern hides in every wallpaper (canon easter egg).
Usage: python3 make_digital.py [--preset draft|standard|max]
"""
import os, sys, math, random, inspect
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "line", "ranta"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "ranta"))
import digilib as D
import ranta_engine as E
import make_stickers as M

_src = inspect.getsource(E.draw_ranta).replace("S = 900", "S = int(900 * max(1.0, sc / 1.25))")
exec(compile(_src, "draw_ranta_big", "exec"), E.__dict__)

NAVY_STOPS = [(0, (8, 10, 34)), (0.62, (22, 26, 70)), (0.82, (70, 52, 96)), (1, (70, 52, 96))]

def ranta(img, x, y, sc, **kw):
    E.draw_ranta(img, 0.35, E.ranta(x=x, y=y, sc=sc, **kw), ground=y, shadow=True)

def hoshi(img, x, y, R, rot=-0.1, eyes=1.0):
    E.draw_hoshi(img, 0, dict(x=x, y=y, R=R, lit=1.0, eyes=eyes, rot=rot))

def moon(img, x, y, r):
    D.add_glow(img, x, y, r * 4.2, (180, 190, 255), 0.33)
    m = Image.new("RGBA", (int(r * 3), int(r * 3)), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    c = m.width / 2
    d.ellipse((c - r, c - r, c + r, c + r), fill=(250, 240, 210, 255))
    d.ellipse((c - r + r * .55, c - r - r * .25, c + r + r * .55, c + r - r * .25), fill=(0, 0, 0, 0))
    D.paste(img, m, x - c, y - c)

def world(W, H, ground, k, seed=3, moon_xy=None, star_n=None, tank_x=None, egg=None):
    """canon night rooftop at scale k (k=1 = engine size on its 2560x1440 canvas)"""
    sky_h = ground / H
    img = D.vgrad(W, H, [(0, (8, 10, 34)), (sky_h * .7, (22, 26, 70)), (sky_h, (70, 52, 96)), (1, (70, 52, 96))])
    D.stars(img, star_n or int(W * ground / 9000), 0, ground - 340 * k, seed=seed + 8, smin=1.4 * k ** .5, smax=4.2 * k ** .5)
    if moon_xy: moon(img, moon_xy[0], moon_xy[1], 100 * k)
    d = ImageDraw.Draw(img); r = random.Random(seed)
    x = -20 * k
    while x < W:      # far buildings
        w = r.randint(90, 200) * k; h = r.randint(120, 330) * k
        d.rectangle((x, ground - 80 * k - h, x + w, ground), fill=(30, 30, 66)); x += w + r.randint(0, 20) * k
    x = -40 * k
    while x < W:      # near buildings with warm windows
        w = r.randint(140, 260) * k; h = r.randint(60, 240) * k; top = ground - 20 * k - h
        d.rectangle((x, top, x + w, ground), fill=(18, 18, 42))
        wy = top + 24 * k
        while wy < ground - 30 * k:
            wx = x + 18 * k
            while wx < x + w - 30 * k:
                if r.random() < 0.22:
                    c = r.choice([(255, 200, 120), (255, 226, 160), (170, 200, 255)])
                    d.rectangle((wx, wy, wx + 16 * k, wy + 22 * k), fill=c + (200,))
                wx += 40 * k
            wy += 44 * k
        x += w + r.randint(10, 40) * k
    hz = D.vgrad(W, int(400 * k), [(0, (255, 150, 110)), (1, (255, 150, 110))])
    a = Image.linear_gradient("L").resize((W, int(400 * k))).point(lambda v: int(v * 55 / 255)); hz.putalpha(a)
    img.alpha_composite(hz, (0, int(ground - 400 * k)))
    d = ImageDraw.Draw(img)
    # rooftop: floor, ledge, railing, water tank, antenna (canon)
    d.rectangle((0, ground, W, H), fill=(26, 22, 36)); d.rectangle((0, ground, W, ground + 14 * k), fill=(58, 48, 70))
    i = 0
    while i < W + 400 * k:
        d.line((i, ground + 14 * k, i - 200 / 290 * (H - ground), H), fill=(34, 29, 46), width=max(2, int(3 * k))); i += 160 * k
    px = 40 * k
    while px < W: d.rectangle((px, ground - 150 * k, px + 10 * k, ground), fill=(40, 36, 58)); px += 110 * k
    d.rectangle((0, ground - 160 * k, W, ground - 146 * k), fill=(46, 40, 66)); d.rectangle((0, ground - 80 * k, W, ground - 72 * k), fill=(40, 36, 58))
    if tank_x is not None:
        tx = tank_x
        d.rectangle((tx, ground - 330 * k, tx + 260 * k, ground - 60 * k), fill=(30, 26, 44)); d.ellipse((tx, ground - 370 * k, tx + 260 * k, ground - 290 * k), fill=(40, 34, 56))
        for lx in (20, 120, 220): d.rectangle((tx + lx * k, ground - 60 * k, tx + (lx + 16) * k, ground), fill=(30, 26, 44))
    if egg: D.paper_lantern(img, egg[0], egg[1], egg[2])
    return img

def portrait(W, H, variant, ground_f=0.835):
    """phone (1170x2532) and story (1080x1920) layouts; u = 1 at 1170 px wide"""
    u = W / 1170; ground = H * ground_f; k = 1.05 * u
    if variant == "glow":            # Ranta + Hoshi, cozy, the classic
        img = world(W, H, ground, k, seed=5, moon_xy=(W * .2, H * .35), tank_x=W * .74, egg=(W * .9, ground - 146 * k, 1.5 * u))
        # v1.2: Ranta 1.55 -> 2.15 (reads big under the lock-screen clock), Hoshi 95 -> 115 and closer to him
        hy = ground - (H * .835 - H * .45)
        hoshi(img, W * .74, hy, 115 * u, rot=-0.15)
        ranta(img, W * .41, ground + 6 * u, 2.15 * u, mouth="smile", lookx=0.55, looky=-0.5, flame=1.15)
        d = ImageDraw.Draw(img)
        for (x, y, s) in ((.88, -.07, 26), (.62, -.08, 16), (.9, .07, 14)): M.sparkle(d, W * x, hy + H * y, s * u)
    elif variant == "wish":          # big sky, Hoshi falling with a trail, small Ranta looking up
        img = world(W, H, ground, k * .9, seed=8, star_n=int(W * H / 2600), egg=(W * .08, ground - 2 * u, 1.4 * u))
        # trail
        x0, y0, x1, y1 = W * 1.02, H * .29, W * .64, H * .53
        tr = Image.new("RGBA", img.size, (0, 0, 0, 0)); td = ImageDraw.Draw(tr)
        for i in range(60):
            t = i / 59; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + math.sin(t * 3.1) * 30 * u; r = (4 + 20 * t) * u
            td.ellipse((x - r, y - r, x + r, y + r), fill=(255, 214, 120, int(60 + 120 * t)))
        img.alpha_composite(tr.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(6 * u)))
        hoshi(img, x1, y1, 95 * u, rot=0.3)
        d = ImageDraw.Draw(img)
        for (x, y, s) in ((.86, .36, 22), (.76, .43, 14), (.95, .41, 12), (.55, .47, 12)): M.sparkle(d, W * x, H * y, s * u)
        ranta(img, W * .34, ground + 6 * u, 1.6 * u, mouth="o", lookx=0.7, looky=-0.8, flame=1.3)
    elif variant == "pattern":
        img = pattern(W, H, cell=300 * u)
    return img

def landscape(W, H, variant):
    u = H / 1080; ground = H * .83; k = 0.78 * u
    if variant == "rooftop":
        img = world(W, H, ground, k, seed=3, moon_xy=(W * .28, H * .2), tank_x=W * .86, egg=(W * .52, ground - 72 * k, 1.3 * u))
        hoshi(img, W * .79, H * .3, 62 * u, rot=-0.1)
        ranta(img, W * .66, ground + 4 * u, 1.05 * u, mouth="smile", lookx=0.5, looky=-0.5, flame=1.15)
        d = ImageDraw.Draw(img)
        for (x, y, s) in ((.86, .22, 18), (.73, .22, 11), (.88, .38, 10)): M.sparkle(d, W * x, H * y, s * u)
    elif variant == "pattern":
        img = pattern(W, H, cell=230 * u)
    return img

def pattern(W, H, cell):
    """tiled pattern: Ranta (4 moods), Hoshi, paper lantern, sparkles on the canon night navy"""
    img = D.vgrad(W, H, [(0, (14, 16, 46)), (1, (30, 28, 72))])
    D.stars(img, int(W * H / 9000), 0, H, seed=4, smin=1, smax=2.6)
    moods = ["smile", "grin", "o", "smile"]
    rows = int(H / cell) + 2; cols = int(W / cell) + 2; n = 0
    for j in range(rows):
        for i in range(cols):
            x = i * cell + (cell / 2 if j % 2 else 0); y = j * cell * .92
            kind = (i + j * 2) % 3
            if kind == 0:
                ranta(img, x, y + cell * .42, cell / 900 * 1.55, mouth=moods[n % 4], lookx=(-.4, .4)[n % 2], flame=1.0); n += 1
            elif kind == 1:
                hoshi(img, x, y, cell * .17, rot=(n % 5) * .2 - .4)
            else:
                d = ImageDraw.Draw(img); M.sparkle(d, x - cell * .12, y - cell * .1, cell * .07); M.sparkle(d, x + cell * .12, y + cell * .12, cell * .045)
                if (i * 7 + j * 3) % 5 == 0: D.paper_lantern(img, x + cell * .1, y - cell * .02, cell / 140)
    return img

# ------------------------------------------------------------------ icons
ICON_MOOD = {"phone": "grin", "messages": "smile", "camera": "o", "photos": "smile", "music": "grin", "mail": "smile",
             "browser": "o", "maps": "smile", "clock": "line", "weather": "grin", "notes": "smile", "settings": "line", "games": "grin"}

def icon(name, N):
    img = D.vgrad(N, N, [(0, (20, 24, 66)), (0.75, (44, 40, 92)), (1, (86, 60, 110))])
    D.stars(img, 14, N * .06, N * .5, seed=D.stable_seed(name), smin=N / 600, smax=N / 260)
    g = D.glyph(name, int(N * .43), (1, .86, .58), outline=(.23, .14, .16), ow=.035)   # v1.1: .36 -> .43 (legible at 60 px)
    D.add_glow(img, N * .5, N * .26, N * .30, (255, 190, 100), 0.32)
    img.alpha_composite(g, (int(N * .285), int(N * .045)))
    # little Ranta stands under the glyph (bottom centre stays inside the squircle mask)
    lay = Image.new("RGBA", (N, int(N * 1.6)), (0, 0, 0, 0))
    sc = N / 1024 * 0.86
    E.draw_ranta(lay, 0.35, E.ranta(x=N * .5, y=N * .965, sc=sc, mouth=ICON_MOOD[name], lookx=0.0, looky=-0.6,
                                    blink=1.0 if name == "clock" else 0.0, flame=1.0), ground=N * .965, shadow=False)
    img.alpha_composite(lay.crop((0, 0, N, N)))
    return img

def avatar(N):
    img = D.vgrad(N, N, [(0, (20, 24, 66)), (1, (86, 60, 110))])
    D.stars(img, 30, 0, N * .7, seed=9, smin=N / 700, smax=N / 300)
    hoshi(img, N * .76, N * .26, N * .085)
    ranta(img, N * .47, N * .92, N / 1024 * 1.5, mouth="smile", lookx=0.3, looky=-0.2, flame=1.1)
    return img

if __name__ == "__main__":
    PRE = D.preset_from_argv(sys.argv); P = D.PRESETS[PRE]; OUT = D.outdir("ranta", PRE); out = lambda *p: os.path.join(OUT, *p)
    made = {"phone": [], "desktop": [], "story": [], "icons": []}
    for (w, h) in P["phone"]:
        for v in ("glow", "wish", "pattern"):
            f = out("wallpapers", f"ranta_phone_{v}_{w}x{h}.png"); D.save_rgb(portrait(w, h, v), f); made["phone"].append(f)
    for (w, h) in P["desktop"]:
        for v in ("rooftop", "pattern"):
            f = out("wallpapers", f"ranta_desktop_{v}_{w}x{h}.png"); D.save_rgb(landscape(w, h, v), f); made["desktop"].append(f)
    for (w, h) in P["story"]:
        f = out("wallpapers", f"ranta_story_glow_{w}x{h}.png"); D.save_rgb(portrait(w, h, "glow", ground_f=0.78), f); made["story"].append(f)
    N = P["icon"]
    for n in D.ICONS:
        f = out("icons", f"ranta_icon_{n}.png"); D.save_rgb(icon(n, N), f); made["icons"].append(f)
    f = out("icons", "ranta_avatar.png"); D.save_rgb(avatar(N), f); made["icons"].append(f)
    print("\n".join(sum(made.values(), [])))
