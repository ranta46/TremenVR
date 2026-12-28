"""Japanese guide sheet for an English lore book (format F): 日本語ガイド（全ページの訳）.
Why: gloam-F1 is a designed field guide in simple English (text drawn into each page). A Japanese buyer
(BOOTH / Kindle JP) gets a names dictionary and, for every book page, a thumbnail + the full page text in
natural Japanese (kanji-kana, older readers), with Rook's notes in brass. Bonus file; the book is unchanged.

Input : books/<id>/book.json (pages[].image, alt starts with the English page title)
        + books/<id>/ja_lore_guide.json (pages[] = {label, title, en, parts: [[kind, text]]})
        kinds: t = text, n = Rook's note (brass, bar), i = list item (hanging indent), f = fact "key：value",
               c = picture caption / diagram words (soft, small)
Output: books/<id>/dist/<id>_ja_guide.pdf (A4 portrait, 300 dpi) + dist/ja_guide_preview/pN.png (for checks)
Run   : python3 books/tools/ja_lore_guide.py books/gloam-F1
"""
import json, os, re, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ja_guide import W, H, M, INK, SOFT, jf, lf          # noqa: E402
from ja_webtoon_guide import wrap_ja, block, thumb        # noqa: E402

PAPER = (244, 240, 230)


def build(book_dir):
    book = json.load(open(os.path.join(book_dir, "book.json"), encoding="utf-8"))
    ja = json.load(open(os.path.join(book_dir, "ja_lore_guide.json"), encoding="utf-8"))
    bp, jp = book["pages"], ja["pages"]
    assert len(bp) == len(jp), f"one JA entry per page ({len(bp)} vs {len(jp)})"
    for p, q in zip(bp, jp):
        assert p["alt"].startswith(q["en"]), (p["image"], q["en"])
        assert q["parts"], q["en"]
        for k, _ in q["parts"]: assert k in "tnifc", k
    bid = book["id"]
    accent, night = tuple(ja["accent"]), tuple(ja["night"])
    deep = tuple(max(0, int(c * 0.72)) for c in accent)
    f_title, f_sub, f_body = jf("Bold", 80), jf("Medium", 46), jf("Regular", 40)
    f_pt, f_pen, f_lab, f_num = jf("Bold", 52), lf("Poppins-Medium.ttf", 34), jf("Medium", 30), lf("Poppins-Bold.ttf", 34)
    f_t, f_n, f_c, f_k, f_foot = jf("Regular", 38), jf("Medium", 38), jf("Regular", 32), jf("Bold", 38), jf("Regular", 30)
    f_en, f_sja, f_smean = lf("Poppins-Bold.ttf", 40), jf("Bold", 44), jf("Regular", 34)
    pages, st = [], {}
    bottom = H - M - 20

    def new_page():
        st["page"] = Image.new("RGB", (W, H), "white"); st["d"] = ImageDraw.Draw(st["page"])
        pages.append(st["page"])
        return st["d"], st["page"], M

    d, page, y = new_page()
    band_h = 400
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
    ef = lf("Poppins-Medium.ttf", 44)
    while d.textlength(book["title"], font=ef) > maxw: ef = lf("Poppins-Medium.ttf", ef.size - 2)
    d.text((cx, y + 185), book["title"], font=ef, fill=(214, 220, 240))
    sf = f_sub
    while d.textlength(ja["sheet_name"], font=sf) + 60 > maxw: sf = jf("Medium", sf.size - 2)
    sw = d.textlength(ja["sheet_name"], font=sf) + 60
    d.rounded_rectangle((cx, y + 270, cx + sw, y + 350), radius=40, fill=accent)
    d.text((cx + 30, y + 310), ja["sheet_name"], font=sf, fill="white", anchor="lm")
    y += band_h + 50
    for ln in ja["intro"]:
        y = block(d, (M, y), ln, f_body, W - 2 * M, INK, 56) + 10
    y += 10

    # names dictionary: two columns of chips
    d.text((M, y), ja["names_title"], font=f_sub, fill=night); y += 90
    colw = (W - 2 * M - 40) // 2
    rows = (len(ja["names"]) + 1) // 2
    ENW = 430
    for k, (en, jj, mean) in enumerate(ja["names"]):
        col, row = k // rows, k % rows
        x = M + col * (colw + 40)
        ml = wrap_ja(d, mean, f_smean, colw - ENW - 30)
        assert len(ml) == 1, "meaning too long (one line): " + mean
        assert d.textlength(jj, font=f_sja) <= colw - ENW - 30, "JA too long: " + jj
        yy = y + row * 134
        d.rounded_rectangle((x, yy, x + colw, yy + 120), radius=30, fill=PAPER)
        enf = f_en
        while d.textlength(en, font=enf) > ENW - 50: enf = lf("Poppins-Bold.ttf", enf.size - 2)
        d.text((x + 28, yy + 60), en, font=enf, fill=night, anchor="lm")
        d.text((x + ENW, yy + 8), jj, font=f_sja, fill=INK)
        d.text((x + ENW, yy + 66), ml[0], font=f_smean, fill=SOFT)
    y += rows * 134 + 30
    assert y <= bottom, "dictionary overflow"

    # one row per book page: thumbnail left, page title + full JA text right
    TW, TH = 560, 800                     # 0.7 = the book page shape
    gap = 60
    tx = M + TW + gap
    textw = W - M - tx
    IND = 50                              # hanging indent for items / note bar

    def layout(q, draw, y0):
        yy = y0 + 66 + 12                 # under the title line
        lab = q["label"] + "   " + q["en"]
        if draw:
            d.text((tx, y0), q["title"], font=f_pt, fill=night)
            tw_ = d.textlength(q["title"], font=f_pt)
            enw = d.textlength(q["en"], font=f_pen)
            if tx + tw_ + 40 + enw <= W - M:
                d.text((W - M, y0 + 34), q["en"], font=f_pen, fill=SOFT, anchor="rm")
            d.text((tx, yy), q["label"], font=f_lab, fill=deep)
        yy += 56
        for kind, text in q["parts"]:
            if kind == "t":
                yy = block(d, (tx, yy), text, f_t, textw, INK, 54, draw) + 14
            elif kind == "c":
                yy = block(d, (tx, yy), text, f_c, textw, SOFT, 46, draw) + 14
            elif kind == "i":
                m = re.match(r"(\d+\.|・|？|本当：|うそ：)\s*(.*)", text)
                if m: mark, text = m.group(1), m.group(2)
                else: mark = None
                ind = IND
                if mark in ("本当：", "うそ："):       # True / Not true chips (p18)
                    ind = int(d.textlength("本当：", font=f_k)) + 12
                if draw:
                    if mark in (None, "・"): d.ellipse((tx + 12, yy + 22, tx + 26, yy + 36), fill=accent)
                    else: d.text((tx, yy), mark.rstrip(".："), font=f_k, fill=deep if mark != "うそ：" else (176, 60, 52))
                yy = block(d, (tx + ind, yy), text, f_t, textw - ind, INK, 54, draw) + 8
            elif kind == "f":
                key, val = text.split("：", 1)
                kw = d.textlength(key + "：", font=f_k)
                if draw: d.text((tx, yy), key + "：", font=f_k, fill=night)
                vx = tx + kw if kw < textw * 0.45 else tx + IND
                if vx == tx + IND: yy += 54
                yy = block(d, (vx, yy), val, f_t, W - M - vx, INK, 54, draw) + 8
            elif kind == "n":
                yy += 8
                y1 = block(d, (tx + IND, yy), text, f_n, textw - IND, deep, 54, draw)
                if draw: d.rounded_rectangle((tx + 8, yy + 4, tx + 18, y1 - 8), radius=5, fill=accent)
                yy = y1 + 14
        return yy

    for n, (p, q) in enumerate(zip(bp, jp), 1):
        th = layout(q, False, 0)
        rh = max(TH, th)
        if y + rh > bottom:
            d, page, y = new_page()
        im, mk = thumb(os.path.join(book_dir, p["image"]), TW, TH, night)
        page.paste(im, (M, y), mk)
        d.rounded_rectangle((M + 14, y + 14, M + 104, y + 66), radius=26, fill=night)
        d.text((M + 59, y + 40), f"p{n}", font=f_num, fill="white", anchor="mm")
        end = layout(q, True, y)
        assert end <= y + rh + 1
        y += rh + 40
        if n < len(bp) and y + 40 < bottom:
            d.line((M, y - 20, W - M, y - 20), fill=(230, 226, 236), width=3)

    # back message
    bw = W - 2 * M - 100
    bh = 0
    for ln in ja["back"]:
        bh = block(d, (0, bh), ln, f_body, bw, INK, 62, draw=False) + 14
    if y + bh + 90 > bottom:
        d, page, y = new_page()
    d.rounded_rectangle((M, y, W - M, y + bh + 70), radius=36, fill=PAPER)
    yy = y + 40
    for ln in ja["back"]:
        yy = block(d, (M + 50, yy), ln, f_body, bw, INK, 62) + 14

    for k, pg in enumerate(pages, 1):
        dd = ImageDraw.Draw(pg)
        s_ = f"{ja['title_ja']} ― {ja['sheet_name']}   {k} / {len(pages)}"
        dd.line((M, H - M + 30, W - M, H - M + 30), fill=(222, 222, 232), width=3)
        dd.text((M, H - M + 52), s_, font=f_foot, fill=SOFT)
        c = "(c) 2026 Lanternfold Studio"
        dd.text((W - M - dd.textlength(c, font=f_foot), H - M + 52), c, font=f_foot, fill=SOFT)
    dist = os.path.join(book_dir, "dist"); prev = os.path.join(dist, "ja_guide_preview")
    os.makedirs(prev, exist_ok=True)
    for f in os.listdir(prev): os.remove(os.path.join(prev, f))
    for k, pg in enumerate(pages, 1): pg.resize((W // 4, H // 4), Image.LANCZOS).save(os.path.join(prev, f"p{k}.png"))
    out = os.path.join(dist, f"{bid}_ja_guide.pdf")
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300, quality=88,
                  title=f"{ja['title_ja']} {ja['sheet_name']}", author="Lanternfold Studio")
    print(out, len(pages), "pages", round(os.path.getsize(out) / 1e6, 2), "MB")


if __name__ == "__main__":
    build(sys.argv[1])
