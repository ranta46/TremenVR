"""Gloamrun POD designs (X3) - Rook, the Hush and the Long Back drawn ONLY by the canonical TheHush/film_kit/gloamrun_engine.py
(draw_rook / draw_hush / draw_longback, the same calls the films use; geometry untouched, soft glows off on transparent goods).
Needs the TheHush repo cloned next to TremenVR. Words: simple English (check_english), only lines Rook would say
(CANON: "Hmph. Too slow." / "...Not a word." are his own lines; the Hush never speaks - its stickers have no words except "Shh.").
Usage: python3 make_pod.py [--preset draft|standard|max]
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "TheHush", "film_kit"))
import podlib as L
import gloamrun_engine as G

G.add_glow = lambda *a, **k: None
FB = G.FONT_BLACK
INK, BRASS, PALE, SIGNAL, COAT, BONE = G.INK, G.BRASS, G.PALE, G.SIGNAL, G.COAT, G.BONE

def words(img, s, cx, cy, size, col, stroke=INK, sw=None, anchor="mm"):
    G.check_english(s)
    f = ImageFont.truetype(FB, size, index=0); sw = sw or max(6, size // 9)
    ImageDraw.Draw(img).text((cx, cy), s, font=f, fill=col + (255,), anchor=anchor, stroke_width=sw, stroke_fill=stroke + (255,), align="center")

def rook_on(img, t=0.3, **kw):
    G.draw_rook(img, t, G.rook(**kw))

def hush_head(sc=2.0, hand="shh", eye=1.0, fade=0.55):
    """the Hush's hood + mask (+ shoulders), robe faded out below; transparent"""
    big = Image.new("RGBA", (int(1400 * sc), int(1500 * sc)), (0, 0, 0, 0))
    cx, cy = big.width / 2, 330 * sc
    G.draw_hush(big, 0.7, G.hush(sc=sc, x=cx, y=cy, hand=hand, eye=eye))
    a = np.array(big.getchannel("A")).astype(np.float32)
    ys = np.arange(big.height)[:, None]; y0, y1 = cy + 260 * sc, cy + (260 + 700 * fade) * sc
    a *= np.clip((y1 - ys) / (y1 - y0), 0, 1)
    big.putalpha(Image.fromarray(a.astype(np.uint8)))
    return L.trim(big)

# ------------------------------------------------------------------ T-shirts
def tee_dark():
    """for dark shirts: the Hush over the last conductor, both saying Shh."""
    W, H = 4500, 5400
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hh = hush_head(sc=4.6, fade=0.9)
    hh = L.scale_to(hh, w=3900) if hh.width > 3900 else hh
    img.alpha_composite(hh, ((W - hh.width) // 2, 120))
    rook_on(img, x=W / 2 + 120, y=4650, sc=5.2, face=-1, pose="shh", look=-0.2, eye=1.3)
    words(img, "Shh.", W / 2 + 1350, 3900, 620, PALE, sw=60)
    return img

def tee_light():
    """for light shirts: Rook alone, copying the Hush (canon joke), + Shh."""
    W, H = 4500, 5400
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rook_on(img, x=W / 2, y=4100, sc=10.5, face=1, pose="shh", look=0.15, eye=1.2)
    words(img, "Shh.", W / 2, 4800, 700, SIGNAL, sw=60)
    return img

# ------------------------------------------------------------------ stickers (12)
def st_rook(pose, txt=None, col=BRASS, face=1, look=0.0, tilt=0.0, eye=1.0, beak=0.0, blink=0.0, tx=1260, ty=520, size=200, lines=None):
    """Rook left, words in a left-aligned column to his right (never over his head, beak or wings)"""
    img = Image.new("RGBA", (2600, 1400), (0, 0, 0, 0))
    rook_on(img, x=560, y=1300, sc=3.4, face=face, pose=pose, look=look, tilt=tilt, eye=eye, beak=beak, blink=blink)
    if txt:
        lines = txt.split("\n"); size = int(size * 1.25)
        tx = img.getbbox()[2] + 50; y0 = 420 - (len(lines) - 1) * size * 0.58      # beside his head
        for k, line in enumerate(lines): words(img, line, tx, y0 + k * size * 1.15, size, col, anchor="lm")
    return L.trim(img)

def st_hush(hand, txt=None):
    img = hush_head(sc=2.2, hand=hand, fade=0.35)
    if txt:
        can = Image.new("RGBA", (img.width + 700, img.height), (0, 0, 0, 0)); can.alpha_composite(img, (0, 0))
        words(can, txt, img.width + 300, img.height * 0.62, 230, PALE); img = L.trim(can)
    return img

def st_longback():
    img = Image.new("RGBA", (G.W, G.H), (0, 0, 0, 0))
    G.draw_longback(img, 0.4, 1550, 600, sc=0.62)
    rook_on(img, x=1450, y=560, sc=1.7, face=1, pose="wave", look=0.2)   # Rook riding his old friend
    return L.trim(img)

STICKERS = [
    ("all_aboard", lambda: st_rook("wave", "All\naboard!", look=0.3, beak=0.6, ty=430)),
    ("shh", lambda: st_rook("shh", "Shh.", PALE, size=260, ty=600)),
    ("too_slow", lambda: st_rook("idle", "Hmph.\nToo slow.", face=-1, look=-0.8, tilt=-0.2, ty=430, size=180)),
    ("not_a_word", lambda: st_rook("down", "...Not\na word.", (200, 206, 216), look=0.6, tilt=0.1, eye=0.6, ty=430, size=180)),
    ("this_way", lambda: st_rook("point", "This way!", look=0.5, beak=0.5, ty=380, size=180)),
    ("hush_shh", lambda: st_hush("shh")),
    ("we_made_it", lambda: st_rook("celebrate", "We made it!", look=0.2, beak=0.8, ty=300, size=170)),
    ("lights_on", lambda: st_rook("spread", "Lights on.", SIGNAL, look=0.0, eye=1.6, ty=300, size=180)),
    ("long_back", st_longback),
    ("hush_point", lambda: st_hush("point")),
    ("eek", lambda: st_rook("flinch", "!!", SIGNAL, face=-1, look=-0.4, eye=1.6, beak=0.9, ty=420, size=300)),
    ("goodnight", lambda: st_rook("sad", "Good night.", (157, 190, 255), blink=1.0, eye=0.3, ty=420, size=170)),
]

def acrylic_art():
    img = Image.new("RGBA", (3000, 3400), (0, 0, 0, 0))
    rook_on(img, x=1500, y=3200, sc=9.0, face=1, pose="wave", look=0.25, beak=0.4, eye=1.2)
    return img

def preset_arg():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=L.PRESETS)
    return ap.parse_args().preset

if __name__ == "__main__":
    pre = preset_arg()
    arts = [(n, f()) for n, f in STICKERS]
    acr = L.acrylic_kit(acrylic_art(), "Rook", FB, BRASS, INK, (60, 66, 110), (77, 255, 173)) if pre == "standard" else None
    tee = L.PRESETS[pre]["tee"]
    L.write_all(HERE, tee_light() if tee else None, tee_dark() if tee else None, arts, 9, acr, pre)
    if pre == "standard": L.check_sheet(HERE, os.path.join(HERE, "check_pod.jpg"), f"Gloamrun POD v{L.VERSION} - check", tee_dark_bg=(20, 20, 28))
