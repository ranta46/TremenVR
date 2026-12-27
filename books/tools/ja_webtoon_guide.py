"""Japanese guide sheet for an English webtoon (format C): 日本語ガイド（全コマの訳）.
Why: gloam-C1 is written in simple English (captions under the panels, Rook's bubbles drawn in the art).
A Japanese buyer (BOOTH / Kindle JP / Webtoon) gets: a word dictionary (Rook's lines + sound words) and,
per episode, every panel as a thumbnail with its narration + Rook's line in natural Japanese. Bonus file;
the book itself is unchanged.

Input : books/<id>/book.json (episodes[].panels[].image) + books/<id>/ja_webtoon_guide.json
Output: books/<id>/dist/<id>_ja_guide.pdf (A4 portrait, 300 dpi) + dist/ja_guide_preview/pN.png (for checks)
Run   : python3 books/tools/ja_webtoon_guide.py books/gloam-C1
Text  : normal kanji-kana Japanese (older readers than the picture-book sheets), so lines break per character
        with kinsoku (no line starts with 、。！？」ー or small kana); ASCII words (URLs, STILL) never split.
"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ja_guide import W, H, M, INK, SOFT, jf, lf  # noqa: E402

NO_START = set("、。，．！？」』）…ー〜ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮ・：")
NO_END = set("「『（")


def toks(text):
    out, cur = [], ""
    for ch in text:
        if ch.isascii() and ch != " ":
            cur += ch; continue
        if cur: out.append(cur); cur = ""
        out.append(ch)
    if cur: out.append(cur)
    glued, join = [], False                       # 真っ暗 / シュッ: never break right after a small tsu
    for t in out:                                 # U+2060 (word joiner) in the JSON glues two characters: 3\u2060メートル
        if t == "\u2060":
            join = True; continue
        if join and glued:
            glued[-1] += t; join = False; continue
        if glued and glued[-1] != " " and (t in "っッ" or (glued[-1][-1:] in "っッ" and t not in NO_START and t != " ")):
            glued[-1] += t
        else:
            glued.append(t)
    return glued


def wrap_ja(d, text, font, maxw):
    lines, cur = [], []
    for t in toks(text):
        if not cur and lines and t[:1] in NO_START:      # 。」 / …」: keep hanging on the line above
            lines[-1].append(t); continue
        if cur and d.textlength("".join(cur) + t, font=font) > maxw:
            if t[:1] in NO_START or t == " ":          # hang the punctuation / drop the space at the break
                if t != " ": cur.append(t)
                lines.append(cur); cur = []; continue
            carry = []
            while cur and cur[-1] in NO_END:
                carry.insert(0, cur.pop())
            lines.append(cur); cur = carry + [t]
        else:
            if t == " " and not cur: continue
            cur.append(t)
    if cur: lines.append(cur)
    out = ["".join(l).strip() for l in lines]
    for l in out[1:]:
        assert l[:1] not in NO_START, "kinsoku: " + l
    return out


def block(d, xy, text, font, maxw, fill, lh, draw=True):
    x, y = xy
    for ln in wrap_ja(d, text, font, maxw):
        if draw: d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def thumb(path, w, bh, bg, radius=22):
    """panel fitted (never cropped: bubbles are in the art) into a fixed w x bh box on the night colour,
    so square and tall panels sit in one even grid and the text under them lines up"""
    im = Image.open(path).convert("RGB")
    s = min(w / im.width, bh / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    box = Image.new("RGB", (w, bh), bg)
    box.paste(im, ((w - im.width) // 2, (bh - im.height) // 2))
    mask = Image.new("L", (w, bh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, bh - 1), radius=radius, fill=255)
    return box, mask


def build(book_dir):
    book = json.load(open(os.path.join(book_dir, "book.json"), encoding="utf-8"))
    ja = json.load(open(os.path.join(book_dir, "ja_webtoon_guide.json"), encoding="utf-8"))
    eps = book["episodes"]
    assert len(eps) == len(ja["episodes"]), "one JA entry per episode"
    for e, j in zip(eps, ja["episodes"]):
        assert len(e["panels"]) == len(j["panels"]), e["title"]
        for p, q in zip(e["panels"], j["panels"]):     # every English caption / bubble has a JA line, and no extra ones
            assert bool(p.get("caption")) == bool(q.get("cap")), (p["image"], "caption")
            assert bool(p.get("speech") or p.get("say")) == bool(q.get("say")), (p["image"], "speech")
    bid = book["id"]
    accent, night = tuple(ja["accent"]), tuple(ja["night"])
    deep = tuple(max(0, int(c * 0.72)) for c in accent)   # brass text colour readable on white
    f_title, f_sub, f_body = jf("Bold", 80), jf("Medium", 46), jf("Regular", 40)
    f_ep, f_epen, f_num = jf("Bold", 54), lf("Poppins-Medium.ttf", 36), lf("Poppins-Bold.ttf", 30)
    f_cap, f_say, f_sfx, f_foot = jf("Regular", 37), jf("Medium", 37), jf("Bold", 32), jf("Regular", 30)
    f_en, f_sja, f_smean = lf("Poppins-Bold.ttf", 40), jf("Bold", 44), jf("Regular", 34)
    pages, st = [], {}
    bottom = H - M - 20
    LH = 52

    def new_page():
        st["page"] = Image.new("RGB", (W, H), "white"); st["d"] = ImageDraw.Draw(st["page"])
        pages.append(st["page"])
        return st["d"], st["page"], M

    d, page, y = new_page()
    # header band with the cover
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
    d.text((cx, y + 185), book["title"], font=lf("Poppins-Medium.ttf", 44), fill=(214, 220, 240))
    sf = f_sub
    while d.textlength(ja["sheet_name"], font=sf) + 60 > maxw: sf = jf("Medium", sf.size - 2)
    sw = d.textlength(ja["sheet_name"], font=sf) + 60
    d.rounded_rectangle((cx, y + 270, cx + sw, y + 350), radius=40, fill=accent)
    d.text((cx + 30, y + 310), ja["sheet_name"], font=sf, fill="white", anchor="lm")
    y += band_h + 50
    for ln in ja["intro"]:
        y = block(d, (M, y), ln, f_body, W - 2 * M, INK, 56) + 10
    y += 10

    # word dictionary: two columns of chips (left column first)
    d.text((M, y), ja["sounds_title"], font=f_sub, fill=night); y += 90
    colw = (W - 2 * M - 40) // 2
    rows = (len(ja["sounds"]) + 1) // 2
    ENW = 430
    for k, (en, jj, mean) in enumerate(ja["sounds"]):
        col, row = k // rows, k % rows
        x = M + col * (colw + 40)
        ml = wrap_ja(d, mean, f_smean, colw - ENW - 30)
        assert len(ml) == 1, "meaning too long (one line): " + mean
        assert d.textlength(jj, font=f_sja) <= colw - ENW - 30, "JA too long: " + jj
        yy = y + row * 134
        d.rounded_rectangle((x, yy, x + colw, yy + 120), radius=30, fill=(244, 240, 230))
        ef = f_en
        while d.textlength(en, font=ef) > ENW - 50: ef = lf("Poppins-Bold.ttf", ef.size - 2)
        d.text((x + 28, yy + 60), en, font=ef, fill=night, anchor="lm")
        d.text((x + ENW, yy + 8), jj, font=f_sja, fill=INK)
        d.text((x + ENW, yy + 66), ml[0], font=f_smean, fill=SOFT)
    y += rows * 134 + 10
    assert y <= bottom, "dictionary overflow"

    # episodes: 3 panels per row, thumbnail + JA narration + Rook's line under each
    gap = 50
    pw = (W - 2 * M - 2 * gap) // 3
    tw = pw - 8

    def cell_text_h(q):
        h = 0
        if q.get("cap"): h += len(wrap_ja(d, q["cap"], f_cap, tw)) * LH + 10
        if q.get("say"): h += len(wrap_ja(d, "ルーク「" + q["say"] + "」", f_say, tw)) * LH + 10
        if q.get("sfx"): h += 52
        return h

    n = 0
    for e, (ep, j) in enumerate(zip(eps, ja["episodes"]), 1):
        cells = list(zip(ep["panels"], j["panels"]))
        rowsz = [cells[i:i + 3] for i in range(0, len(cells), 3)]
        ph = 640
        ims = {p["image"]: thumb(os.path.join(book_dir, p["image"]), pw, ph, night) for p, _ in cells}
        head_h = 100
        first_row_h = ph + 20 + max(cell_text_h(q) for _, q in rowsz[0]) + 10   # trailing row gap may fall off the page
        if y + head_h + first_row_h > bottom:          # never leave an episode title alone at a page end
            d, page, y = new_page()
        else:
            y += 20
        d.rounded_rectangle((M, y, W - M, y + 88), radius=44, fill=night)
        d.text((M + 44, y + 44), j["title_ja"], font=f_ep, fill=(255, 226, 168), anchor="lm")
        d.text((W - M - 44, y + 46), ep["title"], font=f_epen, fill=(200, 206, 228), anchor="rm")
        y += head_h
        for r, row in enumerate(rowsz):
            th = max(cell_text_h(q) for _, q in row)
            need = ph + 20 + th + 10
            if r == len(rowsz) - 1: need += 120          # the end card stays with the last row
            if y + need > bottom:
                d, page, y = new_page()
            for k, (p, q) in enumerate(row):
                n += 1
                x = M + k * (pw + gap)
                im, mk = ims[p["image"]]
                page.paste(im, (x, y), mk)
                d.rounded_rectangle((x + 14, y + 14, x + 84, y + 62), radius=24, fill=night)
                d.text((x + 49, y + 38), str(n), font=f_num, fill="white", anchor="mm")
                yy = y + ph + 20
                if q.get("cap"):
                    yy = block(d, (x + 4, yy), q["cap"], f_cap, tw, INK, LH) + 10
                if q.get("say"):
                    yy = block(d, (x + 4, yy), "ルーク「" + q["say"] + "」", f_say, tw, deep, LH) + 10
                if q.get("sfx"):
                    s_ = "おと：" + q["sfx"]
                    sw_ = d.textlength(s_, font=f_sfx) + 36
                    d.rounded_rectangle((x + 4, yy, x + 4 + sw_, yy + 46), radius=23, fill=(236, 232, 244))
                    d.text((x + 22, yy + 23), s_, font=f_sfx, fill=night, anchor="lm")
            y += ph + 20 + th + 50
        # end card
        ef = jf("Bold", 44)
        ew = d.textlength(j["end_ja"], font=ef) + 80
        d.rounded_rectangle((W / 2 - ew / 2, y - 10, W / 2 + ew / 2, y + 74), radius=42, outline=accent, width=4)
        d.text((W / 2, y + 32), j["end_ja"], font=ef, fill=deep, anchor="mm")
        y += 130
    assert n == sum(len(e["panels"]) for e in eps)

    # back message
    bw = W - 2 * M - 100
    bh = 0
    for ln in ja["back"]:
        bh = block(d, (0, bh), ln, f_body, bw, INK, 62, draw=False) + 14
    print("back needs", y + bh + 90 - bottom, "px more" if y + bh + 90 > bottom else "fits")
    if y + bh + 90 > bottom:
        d, page, y = new_page()
    d.rounded_rectangle((M, y, W - M, y + bh + 70), radius=36, fill=(244, 240, 230))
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
