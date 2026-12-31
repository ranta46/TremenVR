"""Japanese play guide (にほんご あそびかたガイド) for an activity book (format G).
Why: plink-G1's pictures work without reading, but every page's instruction and Plink's lines are English.
A Japanese parent (BOOTH / Kindle JP) now gets, per page: thumbnail + the English on the page +
what to do (やりかた) + Plink's line in Japanese; then a parents' note and a word list (colours + word-search words).
Bonus file, the book itself is unchanged.

Input : books/<id>/book.json (page images) + books/<id>/ja_activity_guide.json ({"pages": [{"en","ja"}...]})
Output: books/<id>/dist/<id>_ja_guide.pdf (A4 portrait, 300 dpi) + dist/ja_guide_preview/pN.png
Run   : python3 books/tools/ja_activity_guide.py books/plink-G1
Reuses ja_guide.py (fonts, JA-aware wrap, thumbnails, header/footer style).
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ja_guide import jf, lf, text_block, rounded_thumb, W, H, M, INK, SOFT


def build(book_dir):
    book = json.load(open(os.path.join(book_dir, "book.json"), encoding="utf-8"))
    ja = json.load(open(os.path.join(book_dir, "ja_activity_guide.json"), encoding="utf-8"))
    assert len(ja["pages"]) == len(book["pages"]), "one entry per page"
    bid = book["id"]; accent = tuple(ja["accent"]); night = tuple(ja["night"])
    f_title, f_sub, f_body = jf("Bold", 82), jf("Medium", 46), jf("Regular", 40)
    f_ja, f_en, f_num, f_pt = jf("Regular", 44), lf("Poppins-Regular.ttf", 34), lf("Poppins-Bold.ttf", 36), lf("Poppins-Medium.ttf", 40)
    f_foot, f_word_en, f_word_ja = jf("Regular", 30), lf("Poppins-Medium.ttf", 40), jf("Regular", 38)
    TW = 400; GAP = 56; TX = M + TW + GAP; TXW = W - M - TX
    pages = []; st = {}

    def new_page():
        st["page"] = Image.new("RGB", (W, H), "white"); st["d"] = ImageDraw.Draw(st["page"]); st["y"] = M
        pages.append(st["page"])

    bottom = H - M - 20
    new_page(); d = st["d"]; page = st["page"]; y = st["y"]
    band_h = 430
    d.rounded_rectangle((M, y, W - M, y + band_h), radius=40, fill=night)
    cx = M + 40
    cov = book["cover"].get("image")
    if cov and os.path.exists(os.path.join(book_dir, cov)):
        c = Image.open(os.path.join(book_dir, cov)).convert("RGB"); ch = band_h - 80; cw = round(ch * c.width / c.height)
        page.paste(c.resize((cw, ch), Image.LANCZOS), (cx, y + 40)); cx += cw + 50
    d.text((cx, y + 70), ja["title_ja"], font=f_title, fill=(255, 226, 168))
    d.text((cx, y + 185), book["title"], font=lf("Poppins-Medium.ttf", 44), fill=(220, 214, 240))
    d.rounded_rectangle((cx, y + 270, cx + d.textlength(ja["sheet_name"], font=f_sub) + 60, y + 350), radius=40, fill=accent)
    d.text((cx + 30, y + 280), ja["sheet_name"], font=f_sub, fill="white")
    y += band_h + 50
    for ln in ja["intro"]:
        y = text_block(d, (M, y), ln, f_body, W - 2 * M, INK, 60) + 14
    y += 30

    for i, (p, t) in enumerate(zip(book["pages"], ja["pages"]), 1):
        th, mk = rounded_thumb(os.path.join(book_dir, p["image"]), TW)
        hy = 56  # page title line
        ty = text_block(d, (0, hy), t["en"], f_en, TXW, SOFT, 48, draw=False)
        ty = text_block(d, (0, ty + 16), t["ja"], f_ja, TXW, INK, 66, draw=False)
        row_h = max(th.height, ty)
        if y + row_h > bottom:
            new_page(); d = st["d"]; page = st["page"]; y = st["y"]
        page.paste(th, (M, y), mk)
        d.rounded_rectangle((M, y, M + TW - 1, y + th.height - 1), radius=28, outline=(226, 220, 232), width=3)
        d.ellipse((M + 14, y + 14, M + 84, y + 84), fill=accent)
        s = str(i); d.text((M + 49 - d.textlength(s, font=f_num) / 2, y + 24), s, font=f_num, fill="white")
        d.text((TX, y - 4), p.get("title", ""), font=f_pt, fill=night)
        yy = text_block(d, (TX, y + hy), t["en"], f_en, TXW, SOFT, 48)
        text_block(d, (TX, yy + 16), t["ja"], f_ja, TXW, INK, 66)
        y += row_h + 50
        if i < len(book["pages"]): d.line((TX, y - 26, W - M, y - 26), fill=(238, 233, 242), width=2)

    words = ja.get("words", []); cols = 4; rows = (len(words) + cols - 1) // cols
    bw = W - 2 * M - 100
    bh = 0
    for ln in ja["back"]: bh = text_block(d, (0, bh), ln, f_ja, bw, INK, 66, draw=False) + 20
    need = bh + 90 + 70 + 90 + rows * 115
    if y + need > bottom:
        new_page(); d = st["d"]; page = st["page"]; y = st["y"]
    d.rounded_rectangle((M, y, W - M, y + bh + 70), radius=36, fill=(253, 240, 246))
    yy = y + 40
    for ln in ja["back"]: yy = text_block(d, (M + 50, yy), ln, f_ja, bw, INK, 66) + 20
    y += bh + 70 + 70
    d.text((M, y), ja["words_title"], font=f_sub, fill=night); y += 90
    colw = (W - 2 * M) // cols
    for k, (en, jj) in enumerate(words):
        x = M + (k % cols) * colw; yy = y + (k // cols) * 115
        assert d.textlength(en, font=f_word_en) + 40 + d.textlength(jj, font=f_word_ja) < colw - 60, f"word too wide: {en}"
        d.rounded_rectangle((x, yy, x + colw - 24, yy + 96), radius=48, fill=(240, 237, 250))
        d.text((x + 30, yy + 20), en, font=f_word_en, fill=night)
        d.text((x + 50 + d.textlength(en, font=f_word_en), yy + 21), jj, font=f_word_ja, fill=INK)
    y += rows * 115
    assert y <= bottom + 1, "word list overflow"

    for n, pg in enumerate(pages, 1):
        dd = ImageDraw.Draw(pg)
        s = f"{ja['title_ja']} ― {ja['sheet_name']}   {n} / {len(pages)}"
        dd.line((M, H - M + 30, W - M, H - M + 30), fill=(226, 220, 232), width=3)
        dd.text((M, H - M + 52), s, font=f_foot, fill=SOFT)
        c = "(c) 2026 Lanternfold Studio"; dd.text((W - M - dd.textlength(c, font=f_foot), H - M + 52), c, font=f_foot, fill=SOFT)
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
