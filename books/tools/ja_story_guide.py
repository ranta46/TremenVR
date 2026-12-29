"""Japanese read-aloud edition for an English short-story collection (format E): 日本語版（よみきかせ用・全話の訳）.
Why: ranta-E1 "Little Lights" is 6 bedtime stories in simple English. A Japanese parent (BOOTH / Kindle JP) could
not read it aloud to a child. This bonus gives: read-aloud tips, a sound/word dictionary, then EVERY chapter in
natural Japanese, paragraph by paragraph in the same order as the English book (so the two can be compared),
with the book's own illustrations at the same places and one English line per story to try saying together.
Two-column flow like ja_gamebook_guide.py (a chapter head always stays with its picture and first lines).
The book itself is unchanged.

Input : books/<id>/book.json (chapters[].paras: str or {"image", "alt"}; chapters[].image)
        + books/<id>/ja_story_guide.json (chapters[] = {title_ja, p: [one JA para per EN para, "IMG" where the
          EN para is a picture], key: [EN line that must appear in the chapter, JA], no_image})
Output: books/<id>/dist/<id>_ja_guide.pdf (A4 portrait, 300 dpi) + dist/ja_guide_preview/pN.png
        Draft: with "draft": true and fewer JA chapters than the book, only those chapters are built, into
        books/<id>/work/ (never dist/, never shipped) - for long books translated over several runs (gloam-D1).
        A chapter whose EN title starts with "N." gets the number badge N.
Run   : python3 books/tools/ja_story_guide.py books/ranta-E1
"""
import json, os, re, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ja_guide import W, H, M, INK, SOFT, jf, lf                # noqa: E402
from ja_webtoon_guide import wrap_ja, block, thumb               # noqa: E402

PAPER = (247, 241, 232)


def build(book_dir):
    book = json.load(open(os.path.join(book_dir, "book.json"), encoding="utf-8"))
    ja = json.load(open(os.path.join(book_dir, "ja_story_guide.json"), encoding="utf-8"))
    chs = book["chapters"]
    draft = len(ja["chapters"]) < len(chs) and ja.get("draft")    # a long book is translated over several runs
    if draft:
        chs = chs[:len(ja["chapters"])]
    assert len(chs) == len(ja["chapters"]), f"one JA entry per chapter ({len(chs)} vs {len(ja['chapters'])})"
    for c, j in zip(chs, ja["chapters"]):
        assert len(c["paras"]) == len(j["p"]), f"{c['id']}: {len(c['paras'])} EN paras vs {len(j['p'])} JA"
        for e, t in zip(c["paras"], j["p"]):
            assert isinstance(e, dict) == (t == "IMG"), f"{c['id']}: picture place differs near {t[:20]}"
        if j.get("key"):
            assert j["key"][0] in " ".join(p for p in c["paras"] if isinstance(p, str)), "key line not in book: " + j["key"][0]
    bid = book["id"]
    accent, night = tuple(ja["accent"]), tuple(ja["night"])
    deep = tuple(max(0, int(v * 0.72)) for v in accent)
    f_title, f_sub, f_body = jf("Bold", 80), jf("Medium", 46), jf("Regular", 40)
    f_t, f_foot = jf("Regular", 42), jf("Regular", 30)
    f_num = lf("Poppins-Bold.ttf", 50)
    f_en, f_sja, f_smean = lf("Poppins-Bold.ttf", 34), jf("Bold", 38), jf("Regular", 29)
    LH = 64
    pages, st = [], {}
    bottom = H - M - 20

    def new_page():
        st["page"] = Image.new("RGB", (W, H), "white"); st["d"] = ImageDraw.Draw(st["page"])
        pages.append(st["page"])
        return st["d"], st["page"], M

    # ---------- page 1: header, intro, tips, dictionary, banner ----------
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
    en_t = f"{book['title']} - {book['subtitle']}"
    while d.textlength(en_t, font=ef) > maxw: ef = lf("Poppins-Medium.ttf", ef.size - 2)
    d.text((cx, y + 185), en_t, font=ef, fill=(226, 214, 236))
    sf = f_sub
    while d.textlength(ja["sheet_name"], font=sf) + 60 > maxw: sf = jf("Medium", sf.size - 2)
    sw = d.textlength(ja["sheet_name"], font=sf) + 60
    d.rounded_rectangle((cx, y + 270, cx + sw, y + 350), radius=40, fill=accent)
    d.text((cx + 30, y + 310), ja["sheet_name"], font=sf, fill="white", anchor="lm")
    y += band_h + 50
    for ln in ja["intro"]:
        y = block(d, (M, y), ln, f_body, W - 2 * M, INK, 58) + 10
    y += 24

    # tips in a paper box, each with a little flame dot
    tw = W - 2 * M - 160
    th = sum(block(d, (0, 0), t, f_body, tw, INK, 58, draw=False) + 12 for t in ja["tips"])
    d.rounded_rectangle((M, y, W - M, y + th + 150), radius=34, fill=PAPER)
    d.text((M + 60, y + 34), ja["tips_title"], font=f_sub, fill=night)
    yy = y + 115
    for t in ja["tips"]:
        d.ellipse((M + 66, yy + 16, M + 90, yy + 40), fill=accent)
        yy = block(d, (M + 120, yy), t, f_body, tw, INK, 58) + 12
    y += th + 150 + 40

    d.text((M, y), ja["names_title"], font=f_sub, fill=night); y += 80
    colw = (W - 2 * M - 40) // 2
    rows = (len(ja["names"]) + 1) // 2
    ENW = 330
    for k, (en, jj, mean) in enumerate(ja["names"]):
        col, row = k // rows, k % rows
        x = M + col * (colw + 40)
        assert len(wrap_ja(d, mean, f_smean, colw - ENW - 30)) == 1, "meaning too long: " + mean
        sj = f_sja
        while d.textlength(jj, font=sj) > colw - ENW - 30: sj = jf("Bold", sj.size - 2)
        assert sj.size >= 32, "JA too long: " + jj
        yy = y + row * 112
        d.rounded_rectangle((x, yy, x + colw, yy + 100), radius=26, fill=PAPER)
        enf = f_en
        while d.textlength(en, font=enf) > ENW - 50: enf = lf("Poppins-Bold.ttf", enf.size - 2)
        d.text((x + 26, yy + 50), en, font=enf, fill=night, anchor="lm")
        d.text((x + ENW, yy + 4), jj, font=sj, fill=INK)
        d.text((x + ENW, yy + 56), mean, font=f_smean, fill=SOFT)
    y += rows * 112 + 10
    assert y <= bottom, f"page 1 overflow by {y - bottom}px"

    # banner in the space left on page 1: Ranta picture + the theme
    y += 40
    bh_ = bottom - y
    if bh_ >= 360 and ja.get("banner"):
        bn = ja["banner"]
        d.rounded_rectangle((M, y, W - M, y + bh_), radius=40, fill=night)
        im = Image.open(os.path.join(book_dir, bn["image"])).convert("RGB")
        iw = min(round(bh_ * 1.5), (W - 2 * M) // 2)
        s_ = max(iw / im.width, bh_ / im.height)
        im = im.resize((round(im.width * s_), round(im.height * s_)), Image.LANCZOS)
        im = im.crop(((im.width - iw) // 2, (im.height - bh_) // 2, (im.width - iw) // 2 + iw, (im.height - bh_) // 2 + bh_))
        mk = Image.new("L", (iw, bh_), 0)
        ImageDraw.Draw(mk).rounded_rectangle((0, 0, iw - 1, bh_ - 1), radius=40, fill=255)
        page.paste(im, (M, y), mk)
        tx_ = M + iw + 70; tw_ = W - M - 60 - tx_
        fq = jf("Bold", 58)
        qh = sum(block(d, (0, 0), q_, fq, tw_, INK, 86, draw=False) for q_ in bn["quote"])
        yy = y + (bh_ - qh - 80) // 2
        for q_ in bn["quote"]:                    # one list item per line: breaks where the meaning breaks
            assert len(wrap_ja(d, q_, fq, tw_)) == 1, "banner line too long: " + q_
            yy = block(d, (tx_, yy), q_, fq, tw_, (255, 226, 168), 86)
        yy += 14
        block(d, (tx_, yy), bn["who"], jf("Medium", 36), tw_, (226, 214, 236), 50)

    # ---------- chapters: two-column flow ----------
    GAP = 80
    CW = (W - 2 * M - GAP) // 2
    TOP = M
    IMG_H = round(CW * 2 / 3)              # the stills are 3:2: fitted, never cropped
    f_head = jf("Bold", 50)

    def items_for(n, c, j):
        """list of (height, draw(x, y), keep_with_next)"""
        out = []
        mnum = re.match(r"^(\d+)\.", c["title"])
        story = c["id"].startswith("s") or bool(mnum)
        if mnum: n = int(mnum.group(1))
        en_title = re.sub(r"^\d+\.\s*", "", c["title"])
        hx = 150 if story else 0
        hl = wrap_ja(st["d"], j["title_ja"], f_head, CW - hx)
        hh = len(hl) * 66 + 56

        def head(x, y_, hl=hl, hx=hx, nn=n, et=en_title, story=story):
            d_ = st["d"]
            if story:
                d_.rounded_rectangle((x, y_, x + 120, y_ + 110), radius=34, fill=night)
                d_.text((x + 60, y_ + 55), str(nn), font=f_num, fill=(255, 226, 168), anchor="mm")
            yy_ = y_
            for ln in hl:
                d_.text((x + hx, yy_), ln, font=f_head, fill=night); yy_ += 66
            d_.text((x + hx, yy_ + 4), et, font=lf("Poppins-Medium.ttf", 32), fill=SOFT)
        out.append((max(hh, 110) + 34, head, True))
        first_img = c.get("image") if not j.get("no_image") else None
        if first_img:
            def img(x, y_, p=first_img):
                im, mk = thumb(os.path.join(book_dir, p), CW, IMG_H, night)
                st["page"].paste(im, (x, y_), mk)
            out.append((IMG_H + 30, img, True))
        for e, t in zip(c["paras"], j["p"]):
            if t == "IMG":
                def img2(x, y_, p=e["image"]):
                    im, mk = thumb(os.path.join(book_dir, p), CW, IMG_H, night)
                    st["page"].paste(im, (x, y_), mk)
                out.append((IMG_H + 30, img2, True))      # a picture never ends a column alone
                continue
            hgt = block(st["d"], (0, 0), t, f_t, CW, INK, LH, draw=False) + 18

            def txt(x, y_, t=t):
                block(st["d"], (x, y_), t, f_t, CW, INK, LH)
            out.append((hgt, txt, False))
        if j.get("key"):
            en, jj = j["key"]
            fe, fk = lf("Poppins-Medium.ttf", 38), jf("Regular", 36)
            eh = block(st["d"], (0, 0), en, fe, CW - 80, night, 54, draw=False)
            kh = block(st["d"], (0, 0), jj, fk, CW - 80, INK, 54, draw=False)
            box = 30 + 50 + eh + 10 + kh + 30
            out[-1] = (out[-1][0], out[-1][1], True)       # the last two paras stay with the key box
            if len(out) > 3 and not out[-2][2]: out[-2] = (out[-2][0], out[-2][1], True)

            def key(x, y_, en=en, jj=jj, eh=eh, box=box):
                d_ = st["d"]
                d_.rounded_rectangle((x, y_ + 6, x + CW, y_ + 6 + box), radius=28, fill=PAPER, outline=accent, width=4)
                d_.text((x + 40, y_ + 36), "えいごで よんでみよう", font=jf("Bold", 32), fill=deep)
                block(d_, (x + 40, y_ + 86), en, fe, CW - 80, night, 54)
                block(d_, (x + 40, y_ + 96 + eh), jj, fk, CW - 80, INK, 54)
            out.append((box + 20, key, False))
        h_last, f_last, _ = out[-1]
        out[-1] = (h_last + 70, f_last, False)                # space before the next chapter
        return out

    items, sec_of = [], []
    for n, (c, j) in enumerate(zip(chs, ja["chapters"])):
        its = items_for(n, c, j)
        items += its; sec_of += [n + 1] + [-(n + 1)] * (len(its) - 1)

    def cont_label(x, y_, k):
        """a chapter that goes on in a new column gets '<title> のつづき' at the column top"""
        if sec_of[k] > 0: return y_
        st["d"].text((x, y_), f"{ja['chapters'][-sec_of[k] - 1]['title_ja']} のつづき", font=jf("Medium", 30), fill=SOFT)
        return y_ + 56

    new_page()
    st["top"] = TOP
    y = TOP
    col = [0]

    def next_col():
        col[0] += 1
        if col[0] == 2:
            new_page(); col[0] = 0
        return TOP
    i = 0
    while i < len(items):
        j = i
        while items[j][2] and j + 1 < len(items): j += 1
        grp_h = sum(h for h, _, _ in items[i:j + 1])
        if y + grp_h > bottom and y != TOP:                 # a group splits only in an empty column
            y = next_col()
            continue
        x = M + col[0] * (CW + GAP)
        if y == TOP: y = cont_label(x, y, i)
        for k in range(i, j + 1):
            h, fn, _ = items[k]
            if y + h > bottom:                               # only when a group is taller than a column
                y = next_col()
                x = M + col[0] * (CW + GAP)
                y = cont_label(x, y, k)
            fn(x, y); y += h
        i = j + 1

    # back message
    bh = 0
    for ln in ja["back"]:
        bh = block(d, (0, bh), ln, f_t, CW - 80, INK, LH, draw=False) + 12
    f_url = lf("Poppins-Medium.ttf", 27)
    if ja.get("back_url"):
        assert d.textlength(ja["back_url"], font=f_url) <= CW - 80, "url too wide"
        bh += 50
    if y + bh + 70 > bottom:
        y = next_col()
    d = st["d"]
    x = M + col[0] * (CW + GAP)
    d.rounded_rectangle((x, y, x + CW, y + bh + 60), radius=30, fill=night)
    yy = y + 30
    for ln in ja["back"]:
        yy = block(d, (x + 40, yy), ln, f_t, CW - 80, (255, 236, 204), LH) + 12
    if ja.get("back_url"):
        d.text((x + 40, yy + 4), ja["back_url"], font=f_url, fill=(255, 210, 140))

    for k, pg in enumerate(pages, 1):
        dd = ImageDraw.Draw(pg)
        if k > 1: dd.line((M + CW + GAP / 2, TOP, M + CW + GAP / 2, bottom), fill=(236, 230, 238), width=3)
        s_ = f"{ja['title_ja']} ― {ja['sheet_name']}   {k} / {len(pages)}"
        dd.line((M, H - M + 30, W - M, H - M + 30), fill=(226, 222, 232), width=3)
        dd.text((M, H - M + 52), s_, font=f_foot, fill=SOFT)
        c_ = "(c) 2026 Lanternfold Studio"
        dd.text((W - M - dd.textlength(c_, font=f_foot), H - M + 52), c_, font=f_foot, fill=SOFT)
    dist = os.path.join(book_dir, "work" if draft else "dist"); prev = os.path.join(dist, "ja_guide_preview")
    os.makedirs(prev, exist_ok=True)
    for f in os.listdir(prev): os.remove(os.path.join(prev, f))
    for k, pg in enumerate(pages, 1): pg.resize((W // 4, H // 4), Image.LANCZOS).save(os.path.join(prev, f"p{k}.png"))
    out = os.path.join(dist, f"{bid}_ja_guide.pdf")
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=300, quality=88,
                  title=f"{ja['title_ja']} {ja['sheet_name']}", author="Lanternfold Studio")
    print(out, len(pages), "pages", round(os.path.getsize(out) / 1e6, 2), "MB")


if __name__ == "__main__":
    build(sys.argv[1])
