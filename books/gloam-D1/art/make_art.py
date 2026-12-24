#!/usr/bin/env python3
"""gloam-D1 art: stills from the rendered Gloamrun 3D films (ranta-videos/gloamrun/films, 1080x1920), cropped to the clean band
between the burned-in hook (y < ~430) and the subtitle bar (y > ~1380). No Blender, no redraw (FORMATS.md PC safety).
  python3 books/gloam-D1/art/make_art.py [--videos /path/to/ranta-videos] [--preset draft|standard|max]"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
VID = sys.argv[sys.argv.index("--videos") + 1] if "--videos" in sys.argv else os.path.join(HERE, "..", "..", "..", "..", "ranta-videos")
PRESET = sys.argv[sys.argv.index("--preset") + 1] if "--preset" in sys.argv else "standard"
MAXW = {"draft": 600, "standard": 1080, "max": 1080}[PRESET]
FR = os.path.join(HERE, "frames"); os.makedirs(FR, exist_ok=True)
B = (0, 430, 1080, 1375)  # clean band of the 3D shorts
# key: (film, time s, crop box) - chapter: what the still shows
STILLS = {
 "c1_lamps": (42, 7, (0, 470, 1080, 1370)),      # 1 Rook with the box of small lamps
 "c2_window": (43, 7, B),                         # 2 the Hush at the window, Rook in front
 "c2_glass": (48, 10, (0, 430, 1080, 1500)),      # 2 its face fills the glass, finger at its mouth
 "c3_far": (45, 16, B),                           # 3 far down the line, between the pines
 "c3_snowman": (49, 16, (0, 430, 1080, 1500)),    # 3 the snowman watches it
 "c4_aisle": (43, 4, B),                          # 4 night rounds down the aisle
 "c6_above": (42, 19, (0, 470, 1080, 1370)),      # 6 it bends over the little red car on the line
 "c7_tunnel": (52, 13, (0, 430, 1080, 1500)),     # 7 the train comes out of the tunnel
 "c8_sink": (51, 10, B),                          # 8 it sinks in the sun
 "c9_hmph": (44, 16, B),                          # 9 "Hmph. Too slow."
 "c9_morning": (51, 16, (0, 430, 1080, 1500)),    # 9 the morning station by the lake
}

def frame(film, t):
    p = os.path.join(FR, f"f{film}_{t}.png")
    if not os.path.exists(p):
        src = os.path.join(VID, "gloamrun", "films", f"gloamrun_film{film}_9x16.mp4")
        subprocess.run(["nice", "ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")

def night_cover(band, W, H, art_y):
    """Portrait cover: starry night sky on top (title space), the still below, faded together. Our own sky, no other art."""
    rng = np.random.default_rng(7)
    yy = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([10, 9, 24]), np.array([38, 44, 78])
    sky = (top + (bot - top) * yy[..., None] * np.ones((1, W, 1))).astype(np.uint8)
    img = Image.fromarray(sky)
    d = ImageDraw.Draw(img)
    for _ in range(int(W * H / 9000)):
        x, y = rng.integers(0, W), rng.integers(0, art_y + 40); r = rng.choice([1, 1, 1, 2])
        c = int(rng.integers(150, 255)); d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, min(255, c + 20)))
    art = band.resize((W, int(band.height * W / band.width)), Image.LANCZOS)
    if art_y + art.height < H:  # bottom: dark floor under the art
        pass
    F = int(W * 0.30)
    mask = Image.new("L", art.size, 255); md = ImageDraw.Draw(mask)
    for i in range(F): md.line((0, i, art.width, i), fill=int(255 * (i / F) ** 1.3))
    img.paste(art, (0, art_y), mask)
    return img

if __name__ == "__main__":
    for k, (film, t, box) in STILLS.items():
        im = frame(film, t).crop(box)
        im = ImageEnhance.Brightness(im).enhance(1.06)  # films are graded dark for phones; paper/e-ink needs a touch more
        if im.width > MAXW: im = im.resize((MAXW, int(im.height * MAXW / im.width)), Image.LANCZOS)
        im.save(os.path.join(HERE, f"{k}.jpg"), quality=90); print(k, im.size)
    band = ImageEnhance.Brightness(frame(43, 7).crop(B)).enhance(1.06)
    cov = night_cover(band, 1080, 1728, 1728 - band.height)
    cov.save(os.path.join(HERE, "cover.jpg"), quality=92); print("cover", cov.size)
    itch = night_cover(band.crop((0, 0, 1080, 760)), 1080, 1100, 340)  # title over the stars, mask eyes below
    itch.save(os.path.join(HERE, "itch.jpg"), quality=92); print("itch", itch.size)
