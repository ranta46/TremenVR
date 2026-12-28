"""Japanese play sheet for an English gamebook (format H): 日本語プレイシート（全パートの訳）.
Why: gloam-H1 is a choose-your-path gamebook in simple English. A Japanese buyer (BOOTH / Kindle JP) could not
play it. This sheet gives: how to play + the one rule, a word dictionary, a play memo (lamp check box + ending
boxes), then EVERY section in the same number order as the book, in natural kanji-kana Japanese, with each
choice and its section number (-> 36). Two columns, sections flow and may continue in the next column at a
paragraph break (a section header always stays with its first lines). Bonus file; the book is unchanged.

Input : books/<id>/book.json (chapters[1:] = sections in number order: choices[].to, image, ending)
        + books/<id>/ja_gamebook_guide.json (sections[] = {p: [paras], c: [choice texts], end: text})
        para "!..." = bold reminder line, "DOT" = the stare-at-the-dot mini game
Output: books/<id>/dist/<id>_ja_guide.pdf (A4 portrait, 300 dpi) + dist/ja_guide_preview/pN.png
Run   : python3 books/tools/ja_gamebook_guide.py books/gloam-H1
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ja_guide import W, H, M, INK, SOFT, jf, lf                # noqa: E402
from ja_webtoon_guide import wrap_ja, block, thumb               # noqa: E402

PAPER = (244, 240, 230)


def build(book_dir):
    book = json.load(open(os.path.join(book_dir, "book.json"), encoding="utf-8"))
    ja = json.load(open(os.path.join(book_dir, "ja_gamebook_guide.json"), encoding="utf-8"))
    secs = [c for c in book["chapters"] if c["id"].startswith("s")]
    assert [c["title"] for c in secs] == [str(i) for i in range(1, len(secs) + 1)], "sections in number order"
    assert len(secs) == len(ja["sections"]), f"one JA entry per section ({len(secs)} vs {len(ja['sections'])})"
    for c, s in zip(secs, ja["sections"]):
        assert len(c["choices"]) == len(s.get("c", [])), "choices " + c["title"]
        assert bool(c.get("ending")) == bool(s.get("end")), "ending " + c["title"]
        assert s["p"], c["title"]
    bid = book["id"]
    accent, night = tuple(ja["accent"]), tuple(ja["night"])
    deep = tuple(max(0, int(v * 0.72)) for v in accent)
    f_title, f_sub, f_body = jf("Bold", 80), jf("Medium", 46), jf("Regular", 40)
    f_t, f_b, f_ch, f_foot = jf("Regular", 37), jf("Bold", 37), jf("Medium", 37), jf("Regular", 30)
    f_num, f_to = lf("Poppins-Bold.ttf", 46), jf("Bold", 36)   # JA font: Poppins has no arrow
    f_en, f_sja, f_smean = lf("Poppins-Bold.ttf", 36), jf("Bold", 40), jf("Regular", 31)
    LH = 54
    pages, st = [], {}
    bottom = H - M - 20

    def new_page():
        st["page"] = Image.new("RGB", (W, H), "white"); st["d"] = ImageDraw.Draw(st["page"])
        pages.append(st["page"])
        return st["d"], st["page"], M

    # ---------- page 1: header, how to play, rule, dictionary, play memo ----------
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
    y += 20

    d.text((M, y), ja["howto_title"], font=f_sub, fill=night); y += 80
    for ln in ja["howto"]:
        y = block(d, (M, y), ln, f_t, W - 2 * M, INK, LH) + 8
    # the one rule, in a night box
    rh = block(d, (0, 0), ja["rule"], jf("Bold", 42), W - 2 * M - 120, INK, 62, draw=False)
    y += 14
    d.rounded_rectangle((M, y, W - M, y + rh + 70), radius=34, fill=night)
    block(d, (M + 60, y + 35), ja["rule"], jf("Bold", 42), W - 2 * M - 120, (255, 226, 168), 62)
    y += rh + 70 + 24
    y = block(d, (M, y), ja["start_line"], f_ch, W - 2 * M, deep, LH) + 30

    d.text((M, y), ja["names_title"], font=f_sub, fill=night); y += 80
    colw = (W - 2 * M - 40) // 2
    rows = (len(ja["names"]) + 1) // 2
    ENW = 400
    for k, (en, jj, mean) in enumerate(ja["names"]):
        col, row = k // rows, k % rows
        x = M + col * (colw + 40)
        assert len(wrap_ja(d, mean, f_smean, colw - ENW - 30)) == 1, "meaning too long: " + mean
        sj = f_sja
        while d.textlength(jj, font=sj) > colw - ENW - 30: sj = jf("Bold", sj.size - 2)
        assert sj.size >= 32, "JA too long: " + jj
        yy = y + row * 120
        d.rounded_rectangle((x, yy, x + colw, yy + 108), radius=28, fill=PAPER)
        enf = f_en
        while d.textlength(en, font=enf) > ENW - 50: enf = lf("Poppins-Bold.ttf", enf.size - 2)
        d.text((x + 28, yy + 54), en, font=enf, fill=night, anchor="lm")
        d.text((x + ENW, yy + 6), jj, font=sj, fill=INK)
        d.text((x + ENW, yy + 60), mean, font=f_smean, fill=SOFT)
    y += rows * 120 + 26

    # play memo: lamp check box + 5 ending boxes to write the number in
    n_end = sum(1 for c in secs if c.get("ending"))
    mh = 250
    d.rounded_rectangle((M, y, W - M, y + mh), radius=34, outline=night, width=5)
    d.text((M + 50, y + 30), ja["memo_title"], font=jf("Bold", 42), fill=night)
    bx = M + 50 + d.textlength(ja["memo_title"], font=jf("Bold", 42)) + 70
    d.rounded_rectangle((bx, y + 34, bx + 52, y + 86), radius=8, outline=deep, width=5)
    d.text((bx + 72, y + 60), ja["memo_lamp"], font=f_ch, fill=INK, anchor="lm")
    d.text((M + 50, y + 120), ja["memo_endings"], font=f_t, fill=INK)
    ew = (W - 2 * M - 100 - 4 * 30) // n_end
    for k in range(n_end):
        ex = M + 50 + k * (ew + 30)
        d.rounded_rectangle((ex, y + 180, ex + ew, y + 226), radius=12, fill=PAPER)
        d.text((ex + 22, y + 203), "No.", font=lf("Poppins-Medium.ttf", 28), fill=SOFT, anchor="lm")
    y += mh
    assert y <= bottom, f"page 1 overflow by {y - bottom}px"

    # ---------- sections: two-column flow ----------
    GAP = 80
    CW = (W - 2 * M - GAP) // 2
    TOP = M
    IMG_H = 600
    CHIP = 150                          # width kept for the '-> 36' chip

    def items_for(n, c, s):
        """list of (height, draw(x, y), keep_with_next)"""
        out = []

        def head(x, y_):
            d_ = st["d"]
            d_.rounded_rectangle((x, y_, x + 150, y_ + 84), radius=30, fill=night)
            d_.text((x + 75, y_ + 42), str(n), font=f_num, fill="white", anchor="mm")
            d_.line((x + 180, y_ + 42, x + CW, y_ + 42), fill=(222, 218, 232), width=3)
        out.append((84 + 26, head, True))
        if c.get("image"):
            def img(x, y_, p=c["image"]):
                im, mk = thumb(os.path.join(book_dir, p), CW, IMG_H, night)
                st["page"].paste(im, (x, y_), mk)
            out.append((IMG_H + 26, img, True))
        for para in s["p"]:
            if para == "DOT":
                def dot(x, y_):
                    d_ = st["d"]; cy = y_ + 60
                    for k in range(14):
                        xx = x + 40 + k * (CW - 80) / 13
                        if abs(xx - (x + CW / 2)) > 90: d_.line((xx - 14, cy, xx + 14, cy), fill=SOFT, width=6)
                    d_.ellipse((x + CW / 2 - 60, cy - 60, x + CW / 2 + 60, cy + 60), outline=INK, width=8)
                    d_.ellipse((x + CW / 2 - 16, cy - 16, x + CW / 2 + 16, cy + 16), fill=INK)
                out.append((150, dot, False))
                continue
            bold = para.startswith("!")
            text = para[1:] if bold else para
            hgt = block(st["d"], (0, 0), text, f_b if bold else f_t, CW, INK, LH, draw=False) + 14

            def txt(x, y_, t=text, b=bold):
                block(st["d"], (x, y_), t, f_b if b else f_t, CW, deep if b else INK, LH)
            out.append((hgt, txt, False))
        if s.get("c"):
            out[-1] = (out[-1][0] + 10, out[-1][1], True)   # last para stays with the choices
            for k, (ch_, to) in enumerate(zip(s["c"], c["choices"])):
                num = to["to"][1:]
                assert to["text"].endswith(f"Turn to {num}."), to["text"]
                tw = CW - 50 - CHIP
                hgt = block(st["d"], (0, 0), ch_, f_ch, tw, INK, LH, draw=False) + 20

                def cho(x, y_, t=ch_, nn=num, h_=hgt):
                    d_ = st["d"]
                    d_.polygon([(x + 6, y_ + 14), (x + 6, y_ + 46), (x + 32, y_ + 30)], fill=accent)
                    block(d_, (x + 50, y_), t, f_ch, tw, INK, LH)
                    d_.rounded_rectangle((x + CW - CHIP + 20, y_ + 2, x + CW, y_ + 58), radius=28, fill=accent)
                    d_.text((x + CW - (CHIP - 20) / 2, y_ + 30), f"→ {nn}", font=f_to, fill="white", anchor="mm")
                out.append((hgt, cho, k < len(s["c"]) - 1))
        if s.get("end"):
            out[-1] = (out[-1][0], out[-1][1], True)
            eh = block(st["d"], (0, 0), s["end"], f_b, CW - 80, INK, LH, draw=False)

            def end(x, y_, t=s["end"], h_=eh):
                d_ = st["d"]
                d_.rounded_rectangle((x, y_, x + CW, y_ + h_ + 60), radius=28, fill=PAPER, outline=accent, width=4)
                block(d_, (x + 40, y_ + 30), t, f_b, CW - 80, night, LH)
            out.append((eh + 60 + 10, end, False))
        h_last, f_last, _ = out[-1]
        out[-1] = (h_last + 60, f_last, False)                # space before the next section
        return out

    items, sec_of = [], []
    for n, (c, s) in enumerate(zip(secs, ja["sections"]), 1):
        its = items_for(n, c, s)
        items += its; sec_of += [n] + [-n] * (len(its) - 1)     # +n = the section head, -n = its other items

    def cont_label(x, y_, k):
        """a section that goes on in a new column gets '<n> のつづき' at the column top"""
        if sec_of[k] > 0: return y_
        st["d"].text((x, y_), f"{-sec_of[k]} のつづき", font=jf("Medium", 32), fill=SOFT)
        return y_ + 60

    # welcome banner in the space left on page 1: Rook still + his first promise (sections start on page 2)
    y += 50
    bh_ = bottom - y
    if bh_ >= 360 and ja.get("banner"):
        bn = ja["banner"]
        d.rounded_rectangle((M, y, W - M, y + bh_), radius=40, fill=night)
        im = Image.open(os.path.join(book_dir, bn["image"])).convert("RGB")
        iw = round(bh_ * 1.0)
        s_ = max(iw / im.width, bh_ / im.height)
        im = im.resize((round(im.width * s_), round(im.height * s_)), Image.LANCZOS)
        im = im.crop(((im.width - iw) // 2, (im.height - bh_) // 2, (im.width - iw) // 2 + iw, (im.height - bh_) // 2 + bh_))
        mk = Image.new("L", (iw, bh_), 0)
        ImageDraw.Draw(mk).rounded_rectangle((0, 0, iw - 1, bh_ - 1), radius=40, fill=255)
        page.paste(im, (M, y), mk)
        tx_ = M + iw + 70; tw_ = W - M - 60 - tx_
        fq = jf("Bold", 54)
        qh = sum(block(d, (0, 0), q_, fq, tw_, INK, 80, draw=False) for q_ in bn["quote"])
        yy = y + (bh_ - qh - 70) // 2
        for q_ in bn["quote"]:                    # one list item per line: breaks where the meaning breaks
            yy = block(d, (tx_, yy), q_, fq, tw_, (255, 226, 168), 80)
        yy += 10
        d.text((tx_, yy), bn["who"], font=jf("Medium", 38), fill=(214, 220, 240))
    new_page()
    first_top = TOP
    st["top"] = first_top
    col, y = 0, first_top

    def next_col():
        nonlocal_col[0] += 1
        if nonlocal_col[0] == 2:
            new_page(); nonlocal_col[0] = 0; st["top"] = TOP
        return st["top"]
    nonlocal_col = [0]
    i = 0
    while i < len(items):
        # group = this item + every following item it must stay with
        j = i
        while items[j][2] and j + 1 < len(items): j += 1
        grp_h = sum(h for h, _, _ in items[i:j + 1])
        # a long keep-chain (e.g. head + image + para) may not fit an empty column: then only keep head+next
        if y + grp_h > bottom and not (y == st["top"] == TOP):   # a group splits only in a full empty column
            y = next_col()
            continue
        x = M + nonlocal_col[0] * (CW + GAP)
        if y == st["top"]: y = cont_label(x, y, i)
        for k in range(i, j + 1):
            h, fn, _ = items[k]
            if y + h > bottom:                               # only when a group is taller than a column
                y = next_col()
                x = M + nonlocal_col[0] * (CW + GAP)
                y = cont_label(x, y, k)
            fn(x, y); y += h
        i = j + 1

    # back message under the last section (full width if it fits the current column, else new column)
    bh = 0
    for ln in ja["back"]:
        bh = block(d, (0, bh), ln, f_t, CW - 80, INK, LH, draw=False) + 12
    if y + bh + 70 > bottom:
        y = next_col()
    d = st["d"]
    x = M + nonlocal_col[0] * (CW + GAP)
    d.rounded_rectangle((x, y, x + CW, y + bh + 60), radius=30, fill=PAPER)
    yy = y + 30
    for ln in ja["back"]:
        yy = block(d, (x + 40, yy), ln, f_t, CW - 80, INK, LH) + 12

    for k, pg in enumerate(pages, 1):
        dd = ImageDraw.Draw(pg)
        if k > 1: dd.line((M + CW + GAP / 2, TOP, M + CW + GAP / 2, bottom), fill=(232, 228, 238), width=3)
        s_ = f"{ja['title_ja']} ― {ja['sheet_name']}   {k} / {len(pages)}"
        dd.line((M, H - M + 30, W - M, H - M + 30), fill=(222, 222, 232), width=3)
        dd.text((M, H - M + 52), s_, font=f_foot, fill=SOFT)
        c_ = "(c) 2026 Lanternfold Studio"
        dd.text((W - M - dd.textlength(c_, font=f_foot), H - M + 52), c_, font=f_foot, fill=SOFT)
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
