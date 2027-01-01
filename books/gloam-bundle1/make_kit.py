#!/usr/bin/env python3
"""gloam-bundle1 "Gloamrun: The Last Train Collection" - bundle kit builder (PRICING ladder: 3-book bundle ~2x a single).

Builds from the finished books' own dist/ files (no new renders, no PC load):
  dist/cover_1600x2560.png      bundle box art (3 paid covers fanned + free webtoon badge)
  dist/itch_630x500.png         itch / sale page cover
  dist/social_1200x630.png      link card for socials
  dist/start_here.pdf (+ pages/) 2-page bonus: Rook's letter + reading order, ride log (simple English)
  dist/gloamrun_last_train_collection_v<ver>.zip   BOOTH / Gumroad file (4 books PDF+EPUB + start_here + README)
Usage: python3 books/gloam-bundle1/make_kit.py [--preset draft|standard|max] [--no-zip]
Guards: text must fit its box (raises), all source files present, ASCII only in book text.
"""
import json, os, sys, zipfile, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BOOKS = os.path.dirname(HERE)
FONTS = os.path.join(BOOKS, "tools", "fonts")
DIST = os.path.join(HERE, "dist")
VERSION = "1.2.2"
PRESET = sys.argv[sys.argv.index("--preset") + 1] if "--preset" in sys.argv else "standard"
SCALE = {"draft": 0.5, "standard": 1.0, "max": 1.0}[PRESET]

NAVY = (16, 20, 44); CREAM = (255, 226, 170); BRASS = (214, 170, 92); WHITE = (238, 240, 248); RED = (220, 60, 50)
PAID = ["gloam-D1", "gloam-F1", "gloam-H1"]
FREE = "gloam-C1"
INFO = {  # title, format line, price (from each STORE.md)
    "gloam-C1": ("Gloamrun: Night One", "webtoon, 3 episodes", "free"),
    "gloam-D1": ("Hold the Bar", "novella, 9 chapters", "$3.99"),
    "gloam-F1": ("The Last Train Field Guide", "lore book, 22 pages", "$4.99"),
    "gloam-H1": ("Survive the Night", "gamebook, 5 endings", "$3.99"),
}
BUNDLE_PRICE = "$7.99"


CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"


def jfont(weight, size):
    return ImageFont.truetype(CJK.format(weight), size, index=0)  # index 0 = JP


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), int(size))


def cover(bid):
    p = os.path.join(BOOKS, bid, "dist", "cover_1600x2560.png")
    if not os.path.exists(p):
        raise SystemExit("missing " + p)
    return Image.open(p).convert("RGB")


def sky(w, h, seed=7, density=2600):
    """Night sky like gloam-D1's cover: navy gradient + stars + a low warm horizon glow."""
    im = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        c = tuple(int(a + (b - a) * t ** 2.2) for a, b in zip((10, 12, 30), (52, 44, 70)))
        d.line([(0, y), (w, y)], fill=c)
    rnd = random.Random(seed)
    for _ in range(int(w * h / density)):
        x, y = rnd.random() * w, rnd.random() * h * 0.8
        r = rnd.choice([1, 1, 1, 1.5, 2, 2.5]) * w / 1600
        a = rnd.randint(120, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(a, a, min(255, a + 15)))
    return im


def fit_text(d, text, fnt_name, size, max_w, max_h=None, min_size=20, spacing=1.18):
    """Wrap text into max_w; shrink until it fits max_h. Returns (font, lines, line_h). Raises if impossible."""
    assert all(ord(ch) < 128 for ch in text), "non-ASCII book text: " + text
    s = size
    while s >= min_size:
        f = font(fnt_name, s)
        lines = []
        for para in text.split("\n"):
            cur = ""
            for wd in para.split(" "):
                t = (cur + " " + wd).strip()
                if d.textlength(t, font=f) <= max_w:
                    cur = t
                else:
                    if not cur:
                        break
                    lines.append(cur); cur = wd
            lines.append(cur)
        lh = int(s * spacing)
        widest = max(d.textlength(l, font=f) for l in lines)
        if widest <= max_w and (max_h is None or lh * len(lines) <= max_h):
            return f, lines, lh
        s -= 2
    raise ValueError("text does not fit: " + text[:40])


def draw_block(d, xy, text, fnt_name, size, max_w, max_h=None, fill=WHITE, align="left", min_size=20, spacing=1.18):
    f, lines, lh = fit_text(d, text, fnt_name, size, max_w, max_h, min_size, spacing)
    x, y = xy
    for l in lines:
        lw = d.textlength(l, font=f)
        lx = x + (max_w - lw) / 2 if align == "center" else x
        d.text((lx, y), l, font=f, fill=fill)
        y += lh
    return y


def paste_card(base, im, cx, cy, w, angle=0, border=6):
    """Paste a cover as a framed card with a soft shadow, rotated around its centre."""
    h = int(w * im.height / im.width)
    card = Image.new("RGB", (w + 2 * border, h + 2 * border), BRASS)
    card.paste(im.resize((w, h), Image.LANCZOS), (border, border))
    card = card.convert("RGBA")
    shadow = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([40, 40, 40 + card.width, 40 + card.height], fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    if angle:
        card = card.rotate(angle, resample=Image.BICUBIC, expand=True)
        shadow = shadow.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.paste(shadow, (int(cx - shadow.width / 2 + 14), int(cy - shadow.height / 2 + 22)), shadow)
    base.paste(card, (int(cx - card.width / 2), int(cy - card.height / 2)), card)


def badge(d, cx, cy, r, lines, f):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=CREAM, width=max(3, r // 18))
    lh = f.size * 1.08
    y = cy - lh * len(lines) / 2
    for l in lines:
        d.text((cx - d.textlength(l, font=f) / 2, y), l, font=f, fill=WHITE)
        y += lh


def box_art():
    W, H = 1600, 2560
    im = sky(W, H).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.text((W / 2, 150), "GLOAMRUN  -  3 BOOKS", font=font("Poppins-Bold.ttf", 46), fill=BRASS, anchor="mm")
    y = draw_block(d, (120, 210), "The Last Train Collection", "Anton-Regular.ttf", 190, W - 240, 470, CREAM, "center", spacing=1.05)
    draw_block(d, (160, y + 45), "A novella, a field guide and a gamebook.\nOne long night with Rook and the Hush.",
               "Poppins-Medium.ttf", 54, W - 320, 150, WHITE, "center")
    covers = {b: cover(b) for b in PAID}
    paste_card(im, covers["gloam-D1"], 420, 1290, 600, angle=6)
    paste_card(im, covers["gloam-H1"], 1180, 1290, 600, angle=-6)
    paste_card(im, covers["gloam-F1"], 800, 1790, 640, angle=0)  # below the side cards' titles (series covers: title top-left)
    d = ImageDraw.Draw(im)
    badge(d, 1340, 2250, 160, ["+ FREE", "Night One", "webtoon"], font("Poppins-Bold.ttf", 50))
    d.text((W / 2, 2440), "Lanternfold Studio", font=font("Poppins-Regular.ttf", 50), fill=WHITE, anchor="mm")
    return im.convert("RGB")


def itch_cover():
    W, H = 630, 500
    im = sky(W, H, seed=3).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.text((W / 2, 36), "GLOAMRUN  -  3 BOOKS", font=font("Poppins-Bold.ttf", 18), fill=BRASS, anchor="mm")
    draw_block(d, (20, 52), "The Last Train Collection", "Anton-Regular.ttf", 54, W - 40, 70, CREAM, "center")
    covers = [cover(b) for b in ["gloam-D1", "gloam-F1", "gloam-H1"]]
    for i, c in enumerate(covers):
        paste_card(im, c, 120 + i * 195, 300, 165, angle=[5, 0, -5][i], border=3)
    d = ImageDraw.Draw(im)
    badge(d, 560, 430, 56, ["+ FREE", "webtoon"], font("Poppins-Bold.ttf", 17))
    return im.convert("RGB")


def social_card():
    W, H = 1200, 630
    im = sky(W, H, seed=5).convert("RGBA")
    d = ImageDraw.Draw(im)
    for i, b in enumerate(["gloam-D1", "gloam-F1", "gloam-H1"]):
        paste_card(im, cover(b), 150 + i * 190, 330, 200, angle=[6, 0, -6][i], border=4)
    d = ImageDraw.Draw(im)
    d.text((660, 120), "GLOAMRUN  -  3 BOOKS", font=font("Poppins-Bold.ttf", 26), fill=BRASS)
    y = draw_block(d, (660, 160), "The Last Train Collection", "Anton-Regular.ttf", 84, 500, 200, CREAM)
    y = draw_block(d, (660, y + 16), "Novella + field guide + gamebook.\nPlus the free webtoon.", "Poppins-Medium.ttf", 30, 500, 90, WHITE)
    d.text((660, 540), "Lanternfold Studio", font=font("Poppins-Regular.ttf", 26), fill=WHITE)
    return im.convert("RGB")


LETTER = ("Hello again, passenger.\n\n"
          "You have three books now. Four, with the free one. "
          "That is a lot of night. So here is the order I would ride.\n\n"
          "I don't know which one you will like best. I won't make it up. "
          "But I know this: read in the light, and keep the lamp steady.\n\n"
          "No time to lose. Hold the bar.")
ORDER = [
    ("gloam-C1", "1", "Night One", "Free webtoon. Meet the Hush. Learn the rule: it only moves when the lamp blinks."),
    ("gloam-D1", "2", "Hold the Bar", "A novella. One long night on the last train, with Rook at the front."),
    ("gloam-H1", "3", "Survive the Night", "A gamebook. Now YOU ride. Choose well. Five endings."),
    ("gloam-F1", "4", "The Field Guide", "Rook's notes. Keep it close. Read it any time - before, after, or in the middle."),
]
LOG = [
    ("I read Night One.", "gloam-C1"),
    ("I held the bar to the end of Hold the Bar.", "gloam-D1"),
    ("I reached Morning in Survive the Night.", "gloam-H1"),
    ("I found the other four endings.", "gloam-H1"),
    ("I filled in my ticket in the Field Guide.", "gloam-F1"),
    ("I did not blink. (Not even once?)", None),
]


def page_frame(im):
    d = ImageDraw.Draw(im)
    d.rectangle([40, 40, im.width - 40, im.height - 40], outline=BRASS, width=5)
    d.rectangle([56, 56, im.width - 56, im.height - 56], outline=(120, 96, 60), width=2)
    return d


def start_page1():
    W, H = 1400, 2000
    im = sky(W, H, seed=11, density=9000)
    d = page_frame(im)
    d.text((W / 2, 140), "START HERE", font=font("Anton-Regular.ttf", 120), fill=CREAM, anchor="mm")
    d.text((W / 2, 232), "A letter from Rook, the conductor", font=font("Poppins-Medium.ttf", 40), fill=BRASS, anchor="mm")
    y = draw_block(d, (130, 300), LETTER, "CrimsonText-Regular.ttf", 50, W - 260, 560, WHITE, spacing=1.25)
    y = max(y + 30, 860)
    d.line([(130, y), (W - 130, y)], fill=BRASS, width=3)
    y += 40
    d.text((130, y), "THE ORDER I WOULD RIDE", font=font("Poppins-Bold.ttf", 42), fill=CREAM)
    y += 80
    row_h = (H - 120 - y) // 4
    for bid, num, title, line in ORDER:
        c = cover(bid)
        cw = int((row_h - 30) * c.width / c.height)
        im.paste(c.resize((cw, row_h - 30), Image.LANCZOS), (210, y))
        d.rectangle([210, y, 210 + cw, y + row_h - 30], outline=BRASS, width=3)
        d.ellipse([110, y + 20, 190, y + 100], fill=RED, outline=CREAM, width=4)
        d.text((150, y + 60), num, font=font("Poppins-Bold.ttf", 48), fill=WHITE, anchor="mm")
        tx = 210 + cw + 40
        d.text((tx, y + 10), title, font=font("Poppins-Bold.ttf", 46), fill=CREAM)
        draw_block(d, (tx, y + 80), line, "Poppins-Regular.ttf", 36, W - 130 - tx, row_h - 110, WHITE)
        y += row_h
    return im


def start_page2():
    W, H = 1400, 2000
    im = sky(W, H, seed=13, density=9000)
    d = page_frame(im)
    d.text((W / 2, 150), "MY RIDE LOG", font=font("Anton-Regular.ttf", 120), fill=CREAM, anchor="mm")
    draw_block(d, (130, 240), "Print this page, or tick it in your head.\nRook checks every ticket.",
               "Poppins-Medium.ttf", 40, W - 260, 110, BRASS, "center")
    y = 420
    for text, _ in LOG:
        d.rectangle([150, y, 230, y + 80], outline=CREAM, width=5)
        draw_block(d, (270, y + 8), text, "Poppins-Regular.ttf", 44, W - 420, 100, WHITE)
        y += 150
    y += 20
    d.text((150, y), "How many THUMPs did you count tonight?", font=font("Poppins-Bold.ttf", 40), fill=CREAM)
    y += 80
    d.rectangle([150, y, 700, y + 100], outline=CREAM, width=4)
    # 1.2.0: Japanese readers - every book has a Japanese guide (BOOTH zip: in each folder; itch: extra file)
    jx0, jx1 = 770, W - 150
    d.rounded_rectangle([jx0, y, jx1, y + 100], radius=14, fill=NAVY, outline=BRASS, width=3)
    for txt, fnt, cy in (("日本語ガイドつき", jfont("Bold", 36), y + 32), ("4冊とも 日本語訳PDF あり", jfont("Regular", 28), y + 72)):
        assert d.textlength(txt, font=fnt) <= jx1 - jx0 - 30, txt
        d.text(((jx0 + jx1) / 2, cy), txt, font=fnt, fill=CREAM, anchor="mm")
    y += 170
    d.line([(130, y), (W - 130, y)], fill=BRASS, width=3)
    y += 40
    y = draw_block(d, (130, y), "\"Hmph. Not bad, passenger.\" - Rook", "CrimsonText-Italic.ttf", 54, W - 260, 90, CREAM, "center")
    draw_block(d, (130, y + 40), "Rook and the Hush star in Gloamrun, a free game and a film series by Lanternfold Studio.\n"
               "Play: ranta46.github.io/TheHush/?s=book-gloam-bundle1", "Poppins-Regular.ttf", 34, W - 260, 160, WHITE, "center")
    return im


README = """Gloamrun: The Last Train Collection (v{v}) - Lanternfold Studio
Inside:
  start_here.pdf                - Rook's letter, reading order and ride log (bonus)
  1_Night_One/                  - webtoon, 3 episodes (PDF + EPUB)
  2_Hold_the_Bar/               - illustrated novella (PDF + EPUB)
  3_Survive_the_Night/          - gamebook with tap links (PDF + EPUB)
  4_The_Last_Train_Field_Guide/ - lore book (PDF + EPUB)
PDF: any device. EPUB: Apple Books, Google Play Books, Kobo, Calibre (fixed layout for the webtoon and the guide).
Updates: when we remaster the books (better stills), download this file again from the store page.
Japanese guides (new in 1.2.0): each folder also has <name>_Japanese_guide.pdf.
Play the free game: https://ranta46.github.io/TheHush/?s=book-gloam-bundle1

日本語ガイド（1.2.0 から）：各フォルダに「<名前>_Japanese_guide.pdf」が入っています。
  1_Night_One                  - 全40コマのナレーションとセリフの日本語訳（6ページ）
  2_Hold_the_Bar               - 「乗る前に」と全9章の日本語版・全文の訳（16ページ）
  3_Survive_the_Night          - 全42パート＋5エンディングの日本語プレイシート。日本語だけでも遊べます（11ページ）
  4_The_Last_Train_Field_Guide - 全22ページの文章の日本語訳（8ページ）
おすすめ：英語の本と日本語ガイドを並べて、見くらべながら読んでください。
"""
ZIPDIRS = {"gloam-C1": "1_Night_One", "gloam-D1": "2_Hold_the_Bar", "gloam-H1": "3_Survive_the_Night",
           "gloam-F1": "4_The_Last_Train_Field_Guide"}


def main():
    os.makedirs(os.path.join(DIST, "pages"), exist_ok=True)
    def save(im, name, size=None):
        if SCALE != 1.0:
            im = im.resize((int(im.width * SCALE), int(im.height * SCALE)), Image.LANCZOS)
        im.save(os.path.join(DIST, name), optimize=True)
    save(box_art(), "cover_1600x2560.png")
    itch_cover().save(os.path.join(DIST, "itch_630x500.png"), optimize=True)
    social_card().save(os.path.join(DIST, "social_1200x630.png"), optimize=True)
    pages = [start_page1(), start_page2()]
    for i, p in enumerate(pages, 1):
        p.save(os.path.join(DIST, "pages", "start_p%d.png" % i), optimize=True)
    pages[0].save(os.path.join(DIST, "start_here.pdf"), save_all=True, append_images=pages[1:], resolution=200,
                  title="Gloamrun: Start Here", author="Lanternfold Studio")
    if "--no-zip" not in sys.argv:
        zp = os.path.join(DIST, "gloamrun_last_train_collection_v%s.zip" % VERSION)
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("README.txt", README.format(v=VERSION))
            z.write(os.path.join(DIST, "start_here.pdf"), "start_here.pdf")
            for bid, folder in ZIPDIRS.items():
                for ext in ("pdf", "epub"):
                    src = os.path.join(BOOKS, bid, "dist", "%s.%s" % (bid, ext))
                    if not os.path.exists(src):
                        raise SystemExit("missing " + src)
                    z.write(src, "%s/%s.%s" % (folder, folder, ext))
                ja = os.path.join(BOOKS, bid, "dist", "%s_ja_guide.pdf" % bid)
                if not os.path.exists(ja):
                    raise SystemExit("missing " + ja)
                z.write(ja, "%s/%s_Japanese_guide.pdf" % (folder, folder))
        print("zip", zp, os.path.getsize(zp) // 1024, "KB")
    print("ok preset", PRESET)


if __name__ == "__main__":
    main()
