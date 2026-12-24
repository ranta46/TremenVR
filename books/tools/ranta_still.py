#!/usr/bin/env python3
"""ranta_still.py - hi-res book stills of Ranta from the CANON engine (TremenVR/ranta/ranta_engine.py).

Never redraws Ranta: draw_ranta / draw_hoshi / build_background come from the engine.
A still is drawn on the engine's 2x canvas (2560x1440) and cropped with a book camera (cx, cy, zoom).
Keep zoom <= 1.3 so a 2048 px page is (almost) native resolution (lesson from the smoke test).

    from ranta_still import Still
    s = Still(seed=3, snow=True)
    img = s.render(draw_fn, cam=(1400, 820, 1.2), out_w=2048, t=1.0)

draw_fn(frame, t) draws props, partners and Ranta in canvas space (use eng.draw_ranta etc.).
Presets: draft (out_w 1024) | standard (2048) | max (2560, crop at zoom 1.0 is native).
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
RANTA = os.path.normpath(os.path.join(HERE, "..", "..", "ranta"))
sys.path.insert(0, RANTA); sys.path.insert(0, os.path.join(RANTA, "episodes"))
import ranta_engine as eng                      # noqa: E402
from PIL import Image, ImageDraw, ImageFilter   # noqa: E402
import numpy as np                              # noqa: E402

W, H, GROUND = eng.W, eng.H, eng.GROUND
PRESETS = {"draft": 1024, "standard": 2048, "max": 2560}


def snow_ground(bg):
    """moonlit snow on the roof floor, the rail and the water tank (scenery only, not a character)"""
    d = ImageDraw.Draw(bg, "RGBA")
    snow, shade = (196, 204, 236, 255), (150, 158, 204, 255)
    d.rectangle((0, GROUND - 4, W, GROUND + 30), fill=snow)
    r = random.Random(7)
    x = 0
    while x < W:                                       # soft lumpy edge on the floor
        w = r.randint(60, 140); d.ellipse((x, GROUND - 16, x + w, GROUND + 14), fill=snow); x += w - 20
    yy = np.linspace(0, 1, H - GROUND - 30)[:, None]
    col = np.array([150, 158, 204]) * (1 - yy) + np.array([92, 96, 140]) * yy
    a = np.repeat(col[:, None, :], W, axis=1).astype(np.uint8)
    floor = Image.fromarray(a, "RGB").convert("RGBA"); floor.putalpha(235)
    bg.alpha_composite(floor, (0, GROUND + 30))
    d = ImageDraw.Draw(bg, "RGBA")
    for i in range(0, W, 160): d.line((i, GROUND + 30, i - 200, H), fill=(120, 126, 176, 120), width=3)
    d.rounded_rectangle((0, GROUND - 172, W, GROUND - 150), radius=10, fill=snow)      # top rail
    d.rounded_rectangle((2170, GROUND - 392, 2450, GROUND - 350), radius=20, fill=snow)  # tank lid
    return bg


class Still:
    def __init__(self, seed=3, snow=True, egg=None, stars_seed=11, sky_tint=None):
        self.bg = eng.build_background(seed)
        if snow: snow_ground(self.bg)
        if egg:                                        # LANTERNFOLD easter egg (canon 2026-12-07)
            class _E: pass
            e = _E(); e.EP_NO = 0; e.EGG_POS = egg; eng.draw_egg(self.bg, e)
        self.stars = eng.base_stars(seed=stars_seed)
        self.snow = snow; self.tint = sky_tint

    def flakes(self, frame, t, seed=1, n=170, near=False):
        r = random.Random(seed); d = ImageDraw.Draw(frame, "RGBA")
        for _ in range(n):
            x = r.uniform(0, W); y = r.uniform(0, H); s = r.uniform(3, 7) * (1.8 if near else 1)
            x += math.sin(t * 0.7 + y * 0.01) * 20
            a = int(r.uniform(120, 230))
            d.ellipse((x - s, y - s, x + s, y + s), fill=(240, 244, 255, a))

    def render(self, draw_fn, cam=(1280, 720, 1.0), out_w=2048, t=1.0, flakes=True, flake_seed=1, tint=None, front=None, aspect=16 / 9):
        fr = self.bg.copy()
        eng.draw_stars(fr, t, self.stars)
        if flakes and self.snow: self.flakes(fr, t, seed=flake_seed)
        draw_fn(fr, t)
        if flakes and self.snow: self.flakes(fr, t, seed=flake_seed + 100, n=40, near=True)
        if front: front(fr, t)
        cx, cy, z = cam
        vh = H / z; vw = min(W, vh * aspect); vh = vw / aspect
        cx = eng.clamp(cx, vw / 2, W - vw / 2); cy = eng.clamp(cy, vh / 2, H - vh / 2)
        out = fr.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2)))
        out = out.resize((out_w, int(round(out_w / aspect))), Image.LANCZOS)
        tint = tint or self.tint
        if tint:                                        # whole-picture mood (cold blue / warm gold), alpha 0..1
            col, a = tint; out.alpha_composite(Image.new("RGBA", out.size, tuple(col) + (int(255 * a),)))
        out.alpha_composite(eng.build_vignette(out.width, out.height))
        return out.convert("RGB")


def episode_frame(ep, t, egg=True):
    """The full 2560x1440 canvas of a canon episode at time t (no caption, no title card, no vignette).
    Same drawing calls as eng.Renderer.frame, so book stills match the shorts exactly (ranta-E1)."""
    bg = eng.build_background(getattr(ep, "BG_SEED", 3))
    if egg: eng.draw_egg(bg, ep)
    fr = bg.copy()
    eng.draw_stars(fr, t, ep.stars())
    rs = ep.ranta_state(t)
    ep.draw_scene(fr, t, rs)
    if rs["x"] > -280: eng.draw_ranta(fr, t, rs)
    if hasattr(ep, "draw_front"): ep.draw_front(fr, t, rs)
    return fr


def crop_still(fr, cam=None, out_w=1600, aspect=3 / 2, ep=None, t=None, vignette=True):
    """Crop a canvas with a book camera (cx, cy, zoom); cam=None uses the episode's own camera(t)."""
    if cam is None: cam = ep.camera(t)
    cx, cy, z = cam
    vh = H / z; vw = min(W, vh * aspect); vh = vw / aspect
    cx = eng.clamp(cx, vw / 2, W - vw / 2); cy = eng.clamp(cy, vh / 2, H - vh / 2)
    out = fr.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2)))
    out = out.resize((out_w, int(round(out_w / aspect))), Image.LANCZOS)
    if vignette: out.alpha_composite(eng.build_vignette(out.width, out.height))
    return out.convert("RGB")
