#!/usr/bin/env python3
"""Gloamrun series covers (one trade dress for all Gloamrun books, from the strongest pilot cover: gloam-F1).

Why (2026-12-25 pre-launch cover pass): on the itch upload sheet the C1/H1/D1 covers were grey, low-contrast film stills
with the title on a soft gradient; F1's navy + brass frame + Anton title read best at thumbnail size, and a shared dress
lets a reader see "same world, same series" (bundle, collections, social posts).

For each book this writes
  books/<id>/art/cover_series.jpg  1600x2560 prebaked cover (book.json cover.image, prebaked)
  books/<id>/art/itch_series.jpg   1260x1000 prebaked itch image (book.json cover.itch_image, itch_prebaked)
Stills = frames of the rendered Gloamrun films (ranta-videos/gloamrun/films, ffmpeg, no Blender, no redraw), from the
clean band between the burned-in hook and the subtitle bar, with a light contrast grade (films are graded flat for phones).
gloam-F1 keeps its own cover (art/cover.jpg); only its itch image is redone here.
Guards: ASCII text, every line must fit its box (Overflow), still crop must stay inside the clean band.

  python3 books/tools/gloam_covers.py [--videos /path/to/ranta-videos] [--preset draft|standard]
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__)); BOOKS = os.path.dirname(HERE); FONTS = os.path.join(HERE, "fonts")
VID = sys.argv[sys.argv.index("--videos") + 1] if "--videos" in sys.argv else os.path.join(BOOKS, "..", "..", "ranta-videos")
PRESET = sys.argv[sys.argv.index("--preset") + 1] if "--preset" in sys.argv else "standard"
SCALE = {"draft": 0.5, "standard": 1.0}[PRESET]
CACHE = os.path.join(HERE, ".frames"); os.makedirs(CACHE, exist_ok=True)
INK = (16, 22, 44); BRASS = (212, 168, 90); CREAM = (255, 226, 170); PAPER = (239, 232, 218); SIGNAL = (222, 58, 46)
BAND = (430, 1600)  # rows below the burned-in hook; below ~1380 only at moments with no subtitle bar (each still looked at)

# id: label, title lines, line under the title, cover still (film, t, x0, y0, x1, y1), itch still, itch title
BOOKS_SPEC = {
    "gloam-C1": dict(label="A WEBTOON IN 3 EPISODES", title=["GLOAMRUN:", "NIGHT ONE"], sub="The train stopped. Did the Hush? Don't blink.",
                     still=(45, 5, 0, 430, 1080, 1375), itch=(45, 5, 0, 560, 1080, 1250), itch_title="NIGHT ONE",
                     itch_label="GLOAMRUN  -  WEBTOON EP 1-3"),
    "gloam-H1": dict(label="GLOAMRUN  -  A GAMEBOOK", title=["SURVIVE", "THE NIGHT"], sub="You choose. Rook drives. 5 endings.",
                     still=(45, 16, 0, 570, 1080, 1560), itch=(45, 16, 0, 770, 1080, 1350), itch_title="SURVIVE THE NIGHT",
                     itch_label="GLOAMRUN  -  YOU CHOOSE THE PATH"),
    "gloam-D1": dict(label="GLOAMRUN  -  A NOVELLA", title=["HOLD", "THE BAR"], sub="Rook, the last train and the Hush",
                     still=(44, 20, 0, 430, 1080, 1375), itch=(44, 20, 0, 430, 1080, 1250), itch_title="HOLD THE BAR",
                     itch_label="GLOAMRUN  -  A NOVELLA"),
    "gloam-F1": dict(itch=(42, 20, 0, 470, 1080, 1290), itch_title="THE LAST TRAIN FIELD GUIDE", itch_label="GLOAMRUN  -  A LORE BOOK",
                     keep_cover=True),
}


class Overflow(Exception):
    pass


def fnt(name, s): return ImageFont.truetype(os.path.join(FONTS, name), max(8, int(s * SCALE)))
BODY = lambda s: fnt("Poppins-Medium.ttf", s)
BOLD = lambda s: fnt("Poppins-Bold.ttf", s)
DISP = lambda s: fnt("Anton-Regular.ttf", s)
S = lambda v: int(round(v * SCALE))


def ascii_ok(t):
    if any(ord(c) > 126 for c in t): raise ValueError(f"non-ASCII text: {t!r}")
    return t


def frame(film, t):
    p = os.path.join(CACHE, f"f{film}_{t}.png")
    if not os.path.exists(p):
        src = os.path.join(VID, "gloamrun", "films", f"gloamrun_film{film}_9x16.mp4")
        subprocess.run(["nice", "ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")


def grade(im):
    """Films are graded flat for phones; a book cover needs deep blacks and a little more colour."""
    im = ImageOps.autocontrast(im, cutoff=(1.0, 0.4))
    im = ImageEnhance.Contrast(im).enhance(1.10)
    return ImageEnhance.Color(im).enhance(1.15)


def still(spec, w, h):
    film, t, x0, y0, x1, y1 = spec
    if y0 < BAND[0] - 60 or y1 > BAND[1]: raise Overflow(f"still {spec} leaves the clean band {BAND}")
    im = grade(frame(film, t).crop((x0, y0, x1, y1))); sw, sh = im.size
    r = max(w / sw, h / sh); nw, nh = int(sw * r + .999), int(sh * r + .999)
    im = im.resize((nw, nh), Image.LANCZOS); x = (nw - w) // 2; y = (nh - h) // 2
    return im.crop((x, y, x + w, y + h))


def gradient(Wc, Hc):
    im = Image.new("RGB", (Wc, Hc), INK); d = ImageDraw.Draw(im)
    for y in range(Hc): d.line((0, y, Wc, y), fill=(int(16 + 14 * y / Hc), int(22 + 12 * y / Hc), int(44 + 24 * y / Hc)))
    return im


def spaced(d, xy, text, f, fill, gap):
    x, y = xy
    for ch in ascii_ok(text):
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + gap
    return x


def spaced_w(d, text, f, gap): return sum(d.textlength(c, font=f) + gap for c in text) - gap


def photo(im, d, ph, x, y, mat=12):
    w, h = ph.size
    d.rectangle((x - S(mat), y - S(mat), x + w + S(mat), y + h + S(mat)), fill=BRASS); im.paste(ph, (x, y))
    d.rectangle((x - 2, y - 2, x + w + 2, y + h + 2), outline=(20, 16, 30), width=max(1, S(3)))


def cover(spec):
    """1600x2560, same geometry as gloam-F1's cover (frame inside the 0.7 page crop)."""
    Wc, Hc = S(1600), S(2560); im = gradient(Wc, Hc); d = ImageDraw.Draw(im)
    d.rectangle((S(50), S(175), Wc - S(50), Hc - S(175)), outline=BRASS, width=S(6))
    d.rectangle((S(70), S(195), Wc - S(70), Hc - S(195)), outline=BRASS, width=S(2))
    spaced(d, (S(130), S(250)), spec["label"], BOLD(40), BRASS, S(7))
    for i, l in enumerate(spec["title"]):
        ff = DISP(210)
        while d.textlength(ascii_ok(l), font=ff) > Wc - S(260): ff = ImageFont.truetype(ff.path, ff.size - 4)
        d.text((S(133), S(326) + i * S(240)), l, font=ff, fill=(4, 4, 12)); d.text((S(130), S(320) + i * S(240)), l, font=ff, fill=CREAM)
    f = BODY(52)
    if d.textlength(ascii_ok(spec["sub"]), font=f) > Wc - S(260): raise Overflow(f"subtitle too long: {spec['sub']}")
    d.text((S(132), S(830)), spec["sub"], font=f, fill=PAPER)
    photo(im, d, still(spec["still"], S(1340), S(1220)), S(130), S(940))
    d.ellipse((Wc / 2 - S(12), S(2210) - S(12), Wc / 2 + S(12), S(2210) + S(12)), fill=SIGNAL)
    a = "Lanternfold Studio"; fa = BOLD(46); tw = d.textlength(a, font=fa); d.text(((Wc - tw) / 2, S(2250)), a, font=fa, fill=BRASS)
    return im


def itch(spec):
    """1260x1000 (itch shows 315x250 in browse): title over a wide framed still, all inside one brass frame."""
    Wc, Hc = S(1260), S(1000); im = gradient(Wc, Hc); d = ImageDraw.Draw(im)
    d.rectangle((S(22), S(22), Wc - S(22), Hc - S(22)), outline=BRASS, width=S(5))
    d.rectangle((S(36), S(36), Wc - S(36), Hc - S(36)), outline=BRASS, width=S(2))
    fl = BOLD(34); lw = spaced_w(d, spec["itch_label"], fl, S(6))
    if lw > Wc - S(140): raise Overflow(f"itch label too long: {spec['itch_label']}")
    spaced(d, ((Wc - lw) / 2, S(64)), spec["itch_label"], fl, BRASS, S(6))
    t = ascii_ok(spec["itch_title"]); ff = DISP(158)
    while d.textlength(t, font=ff) > Wc - S(130): ff = ImageFont.truetype(ff.path, ff.size - 3)
    if ff.size < S(110): raise Overflow(f"itch title too small: {t}")
    tw = d.textlength(t, font=ff); top = S(108) + (S(158) - ff.size) // 2
    d.text(((Wc - tw) / 2 + S(3), top + S(5)), t, font=ff, fill=(4, 4, 12)); d.text(((Wc - tw) / 2, top), t, font=ff, fill=CREAM)
    y = S(352); ph = still(spec["itch"], Wc - S(150), Hc - y - S(75))
    photo(im, d, ph, S(75), y, mat=8)
    return im


def main():
    for bid, spec in BOOKS_SPEC.items():
        art = os.path.join(BOOKS, bid, "art")
        if not spec.get("keep_cover"):
            cover(spec).save(os.path.join(art, "cover_series.jpg"), quality=92)
        itch(spec).save(os.path.join(art, "itch_series.jpg"), quality=92)
        print(bid, "ok")


if __name__ == "__main__":
    main()
