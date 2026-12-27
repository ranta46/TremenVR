"""Japanese read-aloud sheet (にほんごやく・よみきかせシート) for an English picture book.
Why: the books are written in simple English. A Japanese parent who buys on BOOTH / Kindle Japan
can now read the story aloud in Japanese, page by page, with the English line beside it
(and a short word list for English learners). Bonus file, the book itself is unchanged.

Input : books/<id>/book.json (page images + English text) + books/<id>/ja_guide.json (translation)
Output: books/<id>/dist/<id>_ja_guide.pdf (A4 portrait, 300 dpi) + dist/ja_guide_preview/pN.png (for checks)
Run   : python3 books/tools/ja_guide.py books/ranta-A1
Colours: optional "accent" / "night" [r,g,b] in ja_guide.json (default Ranta orange / night blue).
Fonts : Poppins (books/tools/fonts, OFL) + Noto Sans CJK JP (system: fonts-noto-cjk, OFL).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
W, H, M = 2480, 3508, 190          # A4 at 300 dpi, outer margin
INK, SOFT, ACCENT, NIGHT = (40, 34, 52), (112, 104, 124), (214, 136, 40), (32, 30, 58)


def jf(weight, px): return ImageFont.truetype(CJK.format(weight), px, index=0)  # index 0 = JP
def lf(name, px): return ImageFont.truetype(os.path.join(FONTS, name), px)


BREAK_AFTER = "、。！？」）…"  # Japanese: a line may also break right after these (no space needed), never before them


def tokens(text):
    """(separator, token) pairs: split on spaces (wakachigaki / English) and after Japanese punctuation"""
    out = []
    for i, word in enumerate(text.split(" ")):
        sep, cur = (" " if i else ""), ""
        for k, ch in enumerate(word):
            cur += ch
            nxt = word[k + 1] if k + 1 < len(word) else ""
            if ch in BREAK_AFTER and nxt and nxt not in BREAK_AFTER and cur.strip("「（『…"):  # never leave 「… alone at a line end
                out.append((sep, cur)); sep, cur = "", ""
        if cur: out.append((sep, cur))
    return out


def wrap(d, text, font, maxw):
    """word wrap on spaces + after JA punctuation; char-break a token only if it is wider than a line"""
    lines, cur = [], ""
    for sep, tok in tokens(text):
        test = (cur + sep + tok) if cur else tok
        if d.textlength(test, font=font) <= maxw:
            cur = test; continue
        if cur: lines.append(cur)
        cur = ""
        while d.textlength(tok, font=font) > maxw:        # very long token
            i = len(tok)
            while i > 1 and d.textlength(tok[:i], font=font) > maxw: i -= 1
            lines.append(tok[:i]); tok = tok[i:]
        cur = tok
    if cur: lines.append(cur)
    return lines


def text_block(d, xy, text, font, maxw, fill, lh, draw=True):
    x, y = xy
    for ln in wrap(d, text, font, maxw):
        if draw: d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def rounded_thumb(path, w):
    im = Image.open(path).convert("RGB")
    h = round(w * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=28, fill=255)
    return im, mask


def build(book_dir):
    book = json.load(open(os.path.join(book_dir, "book.json"), encoding="utf-8"))
    ja = json.load(open(os.path.join(book_dir, "ja_guide.json"), encoding="utf-8"))
    assert len(ja["pages"]) == len(book["pages"]), "one translation per page"
    bid = book["id"]
    accent = tuple(ja.get("accent", ACCENT)); night = tuple(ja.get("night", NIGHT))  # optional per-book colours
    f_title, f_sub, f_body = jf("Bold", 82), jf("Medium", 46), jf("Regular", 40)
    f_ja, f_en, f_num = jf("Medium", 50), lf("Poppins-Regular.ttf", 38), lf("Poppins-Bold.ttf", 40)
    f_foot, f_word_en, f_word_ja = jf("Regular", 30), lf("Poppins-Medium.ttf", 44), jf("Regular", 42)
    TW = 600; GAP = 60; TX = M + TW + GAP; TXW = W - M - TX
    pages, page, d, y = [], None, None, 0

    def new_page():
        nonlocal page, d, y
        page = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(page); y = M
        pages.append(page)

    def footer(img, n, total):
        dd = ImageDraw.Draw(img)
        s = f"{ja['title_ja']} ― {ja['sheet_name']}   {n} / {total}"
        dd.line((M, H - M + 30, W - M, H - M + 30), fill=(226, 220, 232), width=3)
        dd.text((M, H - M + 52), s, font=f_foot, fill=SOFT)
        c = "(c) 2026 Lanternfold Studio"
        dd.text((W - M - dd.textlength(c, font=f_foot), H - M + 52), c, font=f_foot, fill=SOFT)

    bottom = H - M - 20
    new_page()
    # header band (night blue, the book's own colour) with the cover on the left
    band_h = 430
    d.rounded_rectangle((M, y, W - M, y + band_h), radius=40, fill=night)
    cov = book["cover"].get("image")
    cx = M + 40
    if cov and os.path.exists(os.path.join(book_dir, cov)):
        c = Image.open(os.path.join(book_dir, cov)).convert("RGB")
        ch = band_h - 80; cw = round(ch * c.width / c.height)
        page.paste(c.resize((cw, ch), Image.LANCZOS), (cx, y + 40)); cx += cw + 50
    d.text((cx, y + 70), ja["title_ja"], font=f_title, fill=(255, 226, 168))
    d.text((cx, y + 185), book["title"], font=lf("Poppins-Medium.ttf", 44), fill=(220, 214, 240))
    d.rounded_rectangle((cx, y + 270, cx + d.textlength(ja["sheet_name"], font=f_sub) + 60, y + 350), radius=40, fill=accent)
    d.text((cx + 30, y + 280), ja["sheet_name"], font=f_sub, fill="white")
    y += band_h + 50
    for ln in ja["intro"]:
        y = text_block(d, (M, y), ln, f_body, W - 2 * M, INK, 60)
    y += 40

    for i, (p, t) in enumerate(zip(book["pages"], ja["pages"]), 1):
        th, mk = rounded_thumb(os.path.join(book_dir, p["image"]), TW)
        # measure text height
        ty = text_block(d, (0, 0), p["text"], f_en, TXW, SOFT, 52, draw=False)
        ty = text_block(d, (0, ty + 22), t, f_ja, TXW, INK, 76, draw=False)
        row_h = max(th.height, ty)
        if y + row_h > bottom: new_page()
        page.paste(th, (M, y), mk)
        # page-number badge on the thumbnail
        d.ellipse((M + 18, y + 18, M + 96, y + 96), fill=accent)
        s = str(i); d.text((M + 57 - d.textlength(s, font=f_num) / 2, y + 30), s, font=f_num, fill="white")
        yy = text_block(d, (TX, y), p["text"], f_en, TXW, SOFT, 52)
        text_block(d, (TX, yy + 22), t, f_ja, TXW, INK, 76)
        y += row_h + 56
        if i < len(book["pages"]):
            d.line((TX, y - 30, W - M, y - 30), fill=(238, 233, 242), width=2)

    # back page message + word list
    words = ja.get("words", [])
    rows = (len(words) + 2) // 3
    need = 90 + 76 * 3 + 160 + rows * 130 + 140
    if y + need > bottom: new_page()
    y += 10
    bh = 0
    for ln in ja["back"]:
        bh = text_block(d, (0, bh), ln, f_ja, W - 2 * M - 100, INK, 76, draw=False)
    d.rounded_rectangle((M, y, W - M, y + bh + 90), radius=36, fill=(253, 246, 232))
    yy = y + 40
    for ln in ja["back"]:
        yy = text_block(d, (M + 50, yy), ln, f_ja, W - 2 * M - 100, INK, 76)
    y = y + bh + 90 + 70
    if words:
        d.text((M, y), ja["words_title"], font=f_sub, fill=night); y += 90
        colw = (W - 2 * M) // 3
        for k, (en, jj) in enumerate(words):
            x = M + (k % 3) * colw; yy = y + (k // 3) * 120
            d.rounded_rectangle((x, yy, x + colw - 30, yy + 100), radius=50, fill=(240, 237, 250))
            d.text((x + 36, yy + 20), en, font=f_word_en, fill=night)
            d.text((x + 60 + d.textlength(en, font=f_word_en), yy + 19), jj, font=f_word_ja, fill=INK)
        y += rows * 120
    assert y <= bottom + 1, "word list overflow"

    for n, pg in enumerate(pages, 1): footer(pg, n, len(pages))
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
