#!/usr/bin/env python3
"""gloam-H1 art: stills from the rendered Gloamrun 3D films (ranta-videos/gloamrun/films, 1080x1920), cropped to the clean band
between the burned-in hook text (y < ~430) and the subtitle bar (y > ~1385). No Blender, no redraw (FORMATS.md PC safety).
  python3 books/gloam-H1/art/make_art.py [--videos /path/to/ranta-videos]"""
import os, subprocess, sys
from PIL import Image, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
VID = sys.argv[sys.argv.index("--videos") + 1] if "--videos" in sys.argv else os.path.join(HERE, "..", "..", "..", "..", "ranta-videos")
FR = os.path.join(HERE, "frames"); os.makedirs(FR, exist_ok=True)
# key: (film, time s, crop box) - every trick in the book is from its film (47 mirror, 48 blinks, 49 snowman, 50 lamp, 51 morning, 52 tunnel, 53 door)
STILLS = {
 "aisle": (48, 14, (0, 430, 1080, 1375)), "town": (42, 20, (0, 430, 1080, 1380)), "face": (49, 10, (0, 430, 1080, 1375)),
 "eye": (48, 12.8, (0, 975, 1080, 1920)), "key": (47, 14, (0, 430, 1080, 1375)), "snowtrack": (49, 6, (0, 430, 1080, 1375)),
 "snowman": (49, 8.5, (0, 430, 1080, 1375)), "mirror": (47, 9, (0, 430, 1080, 1375)), "lamp": (50, 3.6, (0, 430, 1080, 1375)),
 "lake": (50, 4.5, (0, 470, 1080, 1415)), "smoke": (50, 10, (0, 430, 1080, 1375)), "tunnel": (52, 12, (0, 430, 1080, 1375)),
 "sunsoon": (51, 3, (0, 430, 1080, 1375)), "sunrise": (51, 12, (0, 430, 1080, 1375)), "longback": (51, 13, (0, 430, 1080, 1375)),
 "hmph": (48, 18, (0, 430, 1080, 1375)), "door": (53, 22, (0, 430, 1080, 1370)),
 "cover": (51, 4.6, (0, 120, 1080, 1920)), "itch": (51, 4.6, (0, 330, 1080, 1250)),
}

def clean_hook(im):
    """Remove the burned-in yellow hook text (y < 380) by inpainting, so the Hush's hood top stays whole (cover only)."""
    import cv2, numpy as np
    a = np.array(im); hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    m = ((hsv[..., 0] > 12) & (hsv[..., 0] < 40) & (hsv[..., 1] > 80) & (hsv[..., 2] > 150)).astype(np.uint8) * 255
    m[372:] = 0; m = cv2.dilate(m, np.ones((25, 25), np.uint8)) > 0
    # fill the text with the clean sky of the same row (left edge); the hood dome starts just below the text
    yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    sky = np.median(a[:, 10:60], axis=1).astype(np.uint8)
    out = a.copy(); out[m] = sky[yy[m]]
    return Image.fromarray(out)

def frame(film, t):
    p = os.path.join(FR, f"f{film}_{t}.png")
    if not os.path.exists(p):
        src = os.path.join(VID, "gloamrun", "films", f"gloamrun_film{film}_9x16.mp4")
        subprocess.run(["nice", "ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")

if __name__ == "__main__":
    for k, (film, t, box) in STILLS.items():
        im = frame(film, t)
        if k in ("cover", "itch"): im = clean_hook(im)
        im = im.crop(box)
        if k not in ("cover", "itch"): im = ImageEnhance.Brightness(im).enhance(1.06)  # films are graded dark for phones; paper/e-ink needs a touch more
        im.save(os.path.join(HERE, f"{k}.jpg"), quality=90)
        print(k, im.size)
