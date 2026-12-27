"""Japanese guide sheet for an English 4-panel comic book (format B): にほんご ガイド.
Why: ranta-B1 is silent but its drawn sound words are English (fsss, BOING, WHEEE); plink-B1 has English speech.
A Japanese buyer (BOOTH / Kindle JP) gets: a sound-word dictionary (English sound -> Japanese onomatopoeia + what
happens) and, per strip, the 4 real panels with one short hiragana line each. Bonus file; the book is unchanged.

Input : books/<id>/book.json (strip pages: panel images + alt) + books/<id>/ja_comic_guide.json
Output: books/<id>/dist/<id>_ja_guide.pdf (A4 portrait, 300 dpi) + dist/ja_guide_preview/pN.png (for checks)
Run   : python3 books/tools/ja_comic_guide.py books/ranta-B1
Shares fonts / wrapping with ja_guide.py (picture-book sheet).
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ja_guide import W, H, M, INK, SOFT, jf, lf, wrap, text_block, FONTS  # noqa: E402
from PIL import ImageFont  # noqa: E402

COMIC = os.path.join(FONTS, "ComicRelief-Bold.ttf")   # the book's own sound-word font


def thumb(path, w, radius=18):
    im = Image.open(path).convert("RGB")
    h = round(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return im, mask


def build(book_dir):
    book = json.load(open(os.path.join(book_dir, "book.json"), encoding="utf-8"))
    ja = json.load(open(os.path.join(book_dir, "ja_comic_guide.json"), encoding="utf-8"))
    strips = [p["strip"] for p in book["pages"] if "strip" in p]
    assert len(strips) == len(ja["strips"]), "one JA entry per strip"
    for s, j in zip(strips, ja["strips"]):
        assert len(s["panels"]) == len(j["panels"]), s["title"]
    bid = book["id"]
    accent, night = tuple(ja["accent"]), tuple(ja["night"])
    f_title, f_sub, f_body = jf("Bold", 80), jf("Medium", 46), jf("Regular", 40)
    f_st, f_en, f_num = jf("Bold", 50), lf("Poppins-Medium.ttf", 36), lf("Poppins-Bold.ttf", 38)
    f_pan, f_foot = jf("Regular", 38), jf("Regular", 30)
    f_snd, f_sja, f_smean = ImageFont.truetype(COMIC, 48), jf("Bold", 44), jf("Regular", 34)
    pages, st = [], {}
    bottom = H - M - 20

    def new_page():
        st["page"] = Image.new("RGB", (W, H), "white"); st["d"] = ImageDraw.Draw(st["page"]); st["y"] = M
        pages.append(st["page"])

    new_page(); d, page = st["d"], st["page"]; y = M
    # header band with the cover
    band_h = 430
    d.rounded_rectangle((M, y, W - M, y + band_h), radius=40, fill=night)
    cx = M + 40
    cov = book["cover"].get("image")
    if cov and os.path.exists(os.path.join(book_dir, cov)):
        c = Image.open(os.path.join(book_dir, cov)).convert("RGB")
        ch = band_h - 80; cw = round(ch * c.width / c.height)
        page.paste(c.resize((cw, ch), Image.LANCZOS), (cx, y + 40)); cx += cw + 50
    maxw = W - M - 40 - cx
    tf = f_title
    while d.textlength(ja["title_ja"], font=tf) > maxw: tf = jf("Bold", tf.size - 4)
    d.text((cx, y + 70), ja["title_ja"], font=tf, fill=(255, 226, 168))
    d.text((cx, y + 185), book["title"], font=lf("Poppins-Medium.ttf", 44), fill=(220, 214, 240))
    sw = d.textlength(ja["sheet_name"], font=f_sub) + 60
    sf = f_sub
    while sw > maxw: sf = jf("Medium", sf.size - 2); sw = d.textlength(ja["sheet_name"], font=sf) + 60
    d.rounded_rectangle((cx, y + 270, cx + sw, y + 350), radius=40, fill=accent)
    d.text((cx + 30, y + 350 - 40 - sf.size * 0.62), ja["sheet_name"], font=sf, fill="white")
    y += band_h + 50
    for ln in ja["intro"]:
        y = text_block(d, (M, y), ln, f_body, W - 2 * M, INK, 60)
    y += 30

    # sound-word dictionary: two columns of chips
    d.text((M, y), ja["sounds_title"], font=f_sub, fill=night); y += 90
    colw = (W - 2 * M - 40) // 2
    rows = (len(ja["sounds"]) + 1) // 2
    ENW = 330
    for k, (en, jj, mean) in enumerate(ja["sounds"]):
        col, row = k // rows, k % rows           # fill down the left column first
        x = M + col * (colw + 40)
        mw = colw - ENW - 40
        ml = wrap(d, mean, f_smean, mw)
        assert len(ml) == 1, "meaning too long (one line): " + mean
        yy = y + row * 150
        d.rounded_rectangle((x, yy, x + colw, yy + 132), radius=30, fill=(250, 244, 232))
        ef = f_snd
        while d.textlength(en, font=ef) > ENW - 30: ef = ImageFont.truetype(COMIC, ef.size - 2)
        d.text((x + 24, yy + 66), en, font=ef, fill=accent, anchor="lm")
        d.text((x + ENW, yy + 12), jj, font=f_sja, fill=INK)
        d.text((x + ENW, yy + 74), ml[0], font=f_smean, fill=SOFT)
    y += rows * 150 + 30
    assert y <= bottom, "dictionary overflow"

    # strips: title row + 4 panels in a row + one hiragana line under each
    gap = 28
    pw = (W - 2 * M - 3 * gap) // 4
    for i, (s, j) in enumerate(zip(strips, ja["strips"]), 1):
        ims = [thumb(os.path.join(book_dir, p["image"]), pw) for p in s["panels"]]
        ph = max(im.height for im, _ in ims)
        th = max(len(wrap(d, t, f_pan, pw - 8)) for t in j["panels"]) * 54
        need = 84 + ph + 22 + th + 70
        if y + need > bottom:
            new_page(); d, page = st["d"], st["page"]; y = M
        d.ellipse((M, y, M + 70, y + 70), fill=accent)
        s_ = str(i); d.text((M + 35, y + 35), s_, font=f_num, fill="white", anchor="mm")
        d.text((M + 96, y + 35), j["title_ja"], font=f_st, fill=night, anchor="lm")
        en_t = s["title"].split(". ", 1)[-1]
        d.text((M + 96 + d.textlength(j["title_ja"], font=f_st) + 30, y + 37), en_t, font=f_en, fill=SOFT, anchor="lm")
        y += 84
        for k, ((im, mk), t) in enumerate(zip(ims, j["panels"])):
            x = M + k * (pw + gap)
            page.paste(im, (x, y), mk)
            text_block(d, (x + 4, y + ph + 22), t, f_pan, pw - 8, INK, 54)
        y += ph + 22 + th + 70
        if i < len(strips):
            d.line((M, y - 36, W - M, y - 36), fill=(238, 233, 242), width=2)

    # back message
    bh = 0
    for ln in ja["back"]:
        bh = text_block(d, (0, bh), ln, f_body, W - 2 * M - 100, INK, 62, draw=False)
    print("back needs", y + bh + 90 - bottom, "px more" if y + bh + 90 > bottom else "fits")
    if y + bh + 90 > bottom:
        new_page(); d, page = st["d"], st["page"]; y = M
    d.rounded_rectangle((M, y, W - M, y + bh + 80), radius=36, fill=(253, 246, 232))
    yy = y + 40
    for ln in ja["back"]:
        yy = text_block(d, (M + 50, yy), ln, f_body, W - 2 * M - 100, INK, 62)

    for n, pg in enumerate(pages, 1):
        dd = ImageDraw.Draw(pg)
        s_ = f"{ja['title_ja']} ― {ja['sheet_name']}   {n} / {len(pages)}"
        dd.line((M, H - M + 30, W - M, H - M + 30), fill=(226, 220, 232), width=3)
        dd.text((M, H - M + 52), s_, font=f_foot, fill=SOFT)
        c = "(c) 2026 Lanternfold Studio"
        dd.text((W - M - dd.textlength(c, font=f_foot), H - M + 52), c, font=f_foot, fill=SOFT)
    dist = os.path.join(book_dir, "dist"); prev = os.path.join(dist, "ja_guide_preview")
    os.makedirs(prev, exist_ok=True)
    for f in os.listdir(prev): os.remove(os.path.join(prev, f))
    for n, pg in enumerate(pages, 1): pg.resize((W // 4, H // 4), Image.LANCZOS).save(os.path.join(prev, f"p{n}.png"))
    out = os.path.join(dist, f"{bid}_ja_guide.pdf")
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300, quality=88,
                  title=f"{ja['title_ja']} {ja['sheet_name']}", author="Lanternfold Studio")
    print(out, len(pages), "pages", round(os.path.getsize(out) / 1e6, 2), "MB")


if __name__ == "__main__":
    build(sys.argv[1])
