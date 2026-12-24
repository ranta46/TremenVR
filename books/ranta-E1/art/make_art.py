#!/usr/bin/env python3
"""ranta-E1 "Little Lights" - art source (CONTENT_VERSIONING: rebuild any time).

    python3 books/ranta-E1/art/make_art.py [--preset draft|standard|max] [names...]

Stories 1-5 retell canon episodes 42 (mitten), 44 (cookie), 50 (scarf), 51 (teddy), 53 (rice cake), so their
illustrations are frames of those very episodes on the 2x canvas (ranta_still.episode_frame: same draw calls
as the shorts, nothing redrawn) cropped with a 3:2 book camera.
Intro + story 6 + cover are new scenes built only from canon draw functions: eng.draw_ranta / eng.draw_hoshi
and each episode's own partner function (draw_mitten, draw_cookie, draw_scarf, draw_teddy, draw_cake).
Only props drawn here: THE SHARE sparks (canon 2026-12-10).
"""
import math, os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from ranta_still import Still, eng, PRESETS, GROUND, episode_frame, crop_still   # noqa: E402
from PIL import Image, ImageDraw                                                  # noqa: E402

ASPECT = 3 / 2
EP = {n: importlib.import_module(f"ep{n}") for n in (42, 44, 50, 51, 53)}

# (file, episode, time, camera or None = the episode's own camera). Times picked from contact sheets.
SHOTS = [
    ("s1a", 42, 1.9, None),            # the mitten popped out of the snow: frosty, alone
    ("s1b", 42, 15.6, None),           # the other mitten slides down the glowing yarn
    ("s2a", 44, 6.53, None),           # too cold to bend: the cookie on its back, Ranta sad
    ("s2b", 44, 16.4, None),           # sprinkle fireworks
    ("s3a", 50, 0.25, (1380, 760, 1.5)),   # the scarf stuck on the antenna in the wind
    ("s3b", 50, 14.53, None),          # the ribbon of light
    ("s4a", 51, 4.1, None),            # Ranta's face stuck to the ice
    ("s4b", 51, 9.6, None),            # SQUEAK - the hug
    ("s5a", 53, 2.59, None),           # BOING off the rock-hard rice cake
    ("s5b", 53, 12.93, None),          # the rice cake becomes the moon
]
INK = (58, 36, 40, 255)


def spark(fr, p0, p1, lift=200, col=(255, 214, 140)):
    """THE SHARE (canon 2026-12-10): a spark jumps along a little arc"""
    d = ImageDraw.Draw(fr, "RGBA"); pts = []
    for i in range(41):
        u = i / 40
        pts.append((eng.lerp(p0[0], p1[0], u), eng.lerp(p0[1], p1[1], u) - math.sin(u * math.pi) * lift))
    for i in range(len(pts) - 1):
        d.line((pts[i], pts[i + 1]), fill=col + (int(220 * (i / len(pts)) ** 0.8),), width=7)
    x, y = pts[-1]
    eng.add_glow(fr, x, y, 120, col, 0.8)
    lay = Image.new("RGBA", (100, 100), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(eng.star_poly(50, 50, 26, 0.2), fill=(255, 244, 200, 255))
    eng.paste(fr, lay, x - 50, y - 50)


def intro(t=1.0):
    """Meet Ranta: alone on his roof, Hoshi watching from the sky"""
    def draw(fr, t):
        eng.draw_hoshi(fr, t, dict(x=1530, y=430, R=70, lit=1.0, eyes=1.0, rot=0.1))
        eng.draw_ranta(fr, t, eng.ranta(x=1240, mouth="smile", lookx=0.5, looky=-0.6, flame=1.1))
    return Still(seed=3, snow=False, egg=(1050, GROUND - 2)).render(draw, cam=(1330, 760, 1.45), aspect=ASPECT, out_w=OUT_W, t=t, flakes=False)


def s6a(t=1.0):
    """the light went out: Ranta's flame a tiny blue dot, Hoshi far up, going home"""
    def draw(fr, t):
        eng.draw_hoshi(fr, t, dict(x=1600, y=330, R=46, lit=0.9, eyes=1.0, rot=0.3))
        d = ImageDraw.Draw(fr, "RGBA")
        for i in range(14):                                   # its path back to the sky
            u = i / 13; x = eng.lerp(1460, 1590, u); y = eng.lerp(900, 250, u)
            eng.add_glow(fr, x, y, 30, (255, 220, 130), 0.25 * u)
        eng.draw_ranta(fr, t, eng.ranta(x=1280, mouth="sad", blink=1.0, flame=0.32, sad=1.0, squash=0.96))
    return Still(seed=3, snow=False).render(draw, cam=(1400, 720, 1.4), aspect=ASPECT, out_w=OUT_W, t=t, flakes=False,
                                            tint=((60, 80, 170), 0.22))


def friends(fr, t, rx=1280, share=True, big=True, sky=True):
    """story 6: every friend comes back (canon partner functions, happy states from their own episodes)"""
    e42, e44, e50, e51, e53 = (EP[n] for n in (42, 44, 50, 51, 53))
    # the moon with toasty spots (ep53 rice cake as the moon), Hoshi
    if sky: sky_friends(fr, t, (rx + 330, 420), (rx - 420, 230))
    # scarf curled on the roof behind/right
    pts, lit, f, sq = e50.scarf_state(17.6)
    hx = pts[0][0]; dx = (rx + 640) - hx
    pts = [(x + dx, y) for (x, y) in pts]
    e50.draw_scarf(fr, 17.6, pts, 1.0, dict(f, eyes="happy", mouth="smile"), sq)
    # the two mittens on the left
    m1 = e42.m1_state(22.6); m2 = e42.m2_state(22.6)
    m1.update(x=rx - 300); m2.update(x=rx - 470)
    for m in (m1, m2): eng.add_glow(fr, m["x"], m["y"] - 140, 260, (255, 150, 130), 0.3)
    e42.draw_mitten(fr, 22.6, m2, flip=-1, blinks=[]); e42.draw_mitten(fr, 22.6, m1, flip=1, blinks=[])
    # cookie and teddy on the right
    ck = e44.ck_state(23.5); ck.update(x=rx + 290, lift=0.0, button=True)
    e44.draw_cookie(fr, 23.5, ck)
    x, yb, warm, fc, p = e51.teddy_state(16.4)
    e51.draw_teddy(fr, 16.4, rx + 470, GROUND - 6, 1.0, fc, p)
    st = eng.ranta(x=rx, mouth="grin", flame=1.8 if big else 0.32, sad=0.0 if big else 1.0, looky=0.1)
    if big: eng.add_glow(fr, rx, GROUND - 600, 900, (255, 190, 110), 0.35)
    if share:
        tip = eng.flame_tip(st) if hasattr(eng, "flame_tip") else (rx, GROUND - (372 + 110 * st["flame"]) * 1.25)
        for (p0, col) in (((rx - 300, GROUND - 260), (255, 150, 140)), ((rx + 290, GROUND - 300), (255, 200, 120)),
                          ((rx + 470, GROUND - 260), (255, 220, 130)), ((rx + 330, 480), (255, 246, 200)),
                          ((rx - 420, 260), (255, 230, 140))):
            spark(fr, p0, (tip[0], tip[1] + 30), lift=120 if p0[1] > 600 else -60, col=col)
    eng.draw_ranta(fr, t, st)


def sky_friends(fr, t, cake_xy, hoshi_xy, R=58, cs=1.0):
    e53 = EP[53]
    rs53 = e53.ranta_state(13.0); c = e53.cake_state(13.0, rs53); c.update(x=cake_xy[0], y=cake_xy[1]); c["s"] *= cs
    e53.draw_cake(fr, 13.0, c)
    eng.draw_hoshi(fr, t, dict(x=hoshi_xy[0], y=hoshi_xy[1], R=R, lit=1.0, eyes=1.0, rot=0.2))


def s6b(t=1.0):
    return Still(seed=3, snow=False, egg=(700, GROUND - 2)).render(lambda fr, tt: friends(fr, tt), cam=(1380, 690, 1.12),
                                                                    aspect=ASPECT, out_w=OUT_W, t=t, flakes=False, tint=((255, 170, 110), 0.06))


def cover(t=1.0):
    """1600x2560 portrait cover: a tall sky (moon rice cake + Hoshi) over the whole group of friends.
    The group is too wide for a portrait crop, so it is rendered landscape and set into the bottom of the sky."""
    sky = Still(seed=3, snow=False).render(lambda fr, tt: sky_friends(fr, tt, (1460, 790), (1070, 640), R=50, cs=0.8),
                                           cam=(1280, 720, 1.0), aspect=1600 / 2560, out_w=1600, t=t, flakes=False).convert("RGBA")
    grp = Still(seed=3, snow=False, egg=(700, GROUND - 2)).render(lambda fr, tt: friends(fr, tt, share=False, sky=False),
                                           cam=(1360, 900, 1.5), aspect=ASPECT, out_w=1600, t=t, flakes=False,
                                           tint=((255, 170, 110), 0.05)).convert("RGBA")
    B = 260; y0 = 2560 - grp.height
    mask = Image.linear_gradient("L").resize((1600, B))
    a = Image.new("L", grp.size, 255); a.paste(mask, (0, 0)); grp.putalpha(a)
    sky.alpha_composite(grp, (0, y0))
    return sky.convert("RGB")


def itch(t=1.0):
    st = Still(seed=3, snow=False, egg=(700, GROUND - 2))
    return st.render(lambda fr, tt: friends(fr, tt, share=False, sky=False), cam=(1380, 700, 1.15), aspect=630 / 500,
                     out_w=1260, t=t, flakes=False, tint=((255, 170, 110), 0.05))


if __name__ == "__main__":
    args = sys.argv[1:]; preset = "standard"
    if "--preset" in args:
        i = args.index("--preset"); preset = args[i + 1]; del args[i:i + 2]
    OUT_W = {"draft": 800, "standard": 1600, "max": 2048}[preset]
    want = set(args)
    for name, n, t, cam in SHOTS:
        if want and name not in want: continue
        ep = EP[n]; fr = episode_frame(ep, t)
        crop_still(fr, cam, out_w=OUT_W, aspect=ASPECT, ep=ep, t=t).save(os.path.join(HERE, f"{name}.png")); print(name)
    for name, fn in (("intro", intro), ("s6a", s6a), ("s6b", s6b), ("cover", cover), ("itch", itch)):
        if want and name not in want: continue
        fn().save(os.path.join(HERE, f"{name}.png")); print(name)
