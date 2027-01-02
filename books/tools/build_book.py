#!/usr/bin/env python3
"""build_book.py - one builder for every character book format (books/FORMATS.md).

Usage:
  python3 books/tools/build_book.py build books/<id>      # -> books/<id>/dist/
  python3 books/tools/build_book.py check books/<id>      # pdftoppm contact sheets + epubcheck + text report
  python3 books/tools/build_book.py demo  <outdir>        # tiny self-test book (all layouts)

Input: books/<id>/book.json (paths relative to books/<id>/). Kinds:
  "picture"  fixed-layout EPUB3 (+ landscape spreads) + PDF. pages[]: {image, text, box, fit, bg, color}
             "alt": text drawn in the art (designed pages, e.g. a lore guide) -> EPUB alt + readability report.
             box: bottom | top | overlay-bottom | overlay-top | none | text (text-only page)
  "comic"    fixed-layout EPUB3 + PDF. pages[] as picture, or {"strip": {title, panels:[{image, caption}]}}
             (4-panel strip composed on one page). Panel "alt": dialogue drawn in the art
             (speech bubbles) -> EPUB alt text + readability report; not drawn by the builder.
  "webtoon"  episodes[]: {title, end, panels:[{image, caption, say, speech, alt, gap}]} (speech = bubbles drawn in the art, for the report) -> 800px-wide long PNG per episode,
             800x1280 slices (Webtoon Canvas limit), PDF of slices, reflowable EPUB of slices.
  "prose"    reflowable EPUB3 + 6x9in PDF. chapters[]: {id, title, image, alt, paras[], choices[{text,to}]}
             a paras[] item may be {"image", "alt"}: a spot illustration inside the chapter (ranta-E1).
  "gamebook" same as prose; each chapter is a numbered section, choices become internal links.
  "activity" print PDFs (A4 + Letter, 300 dpi, contain-fit with margins). pages[]: {image, title}
Common: id, title, subtitle, author, lang, description, cover {image, itch_image, wide_image (landscape pages), print_image (activity PDF cover page), title_color, fit, focus, prebaked, itch_prebaked},
        back {title, paras[], links[]}, page {w, h} (fixed kinds), spreads (bool, picture/comic).
Rules enforced: every text is plain ASCII simple English (canon), text never overflows its box (error),
images exist. Outputs: dist/<id>.pdf, dist/<id>.epub, dist/cover_1600x2560.png, dist/itch_630x500.png,
dist/pages/*.png (composed pages; postable samples), dist/report.txt.
"""
import json, os, re, sys, zipfile, uuid, html, datetime, subprocess, shutil, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
F = {k: os.path.join(FONTS, v) for k, v in {
    "body": "Poppins-Medium.ttf", "bold": "Poppins-Bold.ttf", "reg": "Poppins-Regular.ttf",
    "ital": "Poppins-Italic.ttf", "serif": "CrimsonText-Regular.ttf", "serif_i": "CrimsonText-Italic.ttf",
    "serif_b": "CrimsonText-Bold.ttf", "comic": "ComicRelief-Bold.ttf", "comic_r": "ComicRelief-Regular.ttf",
    "display": "Anton-Regular.ttf"}.items()}
ALLOWED = set("\u2019\u2018\u201c\u201d\u2026\u2014\u2013")


class BookError(Exception):
    pass


def check_text(t, where):
    bad = [c for c in str(t) if (ord(c) > 0x7E and c not in ALLOWED) or (ord(c) < 0x20 and c != "\n")]
    if bad:
        raise BookError(f"{where}: text must be simple English (ASCII). Found {''.join(bad)!r} in {t[:60]!r}")
    return t


def hexc(c, default=(255, 255, 255)):
    if c is None: return default
    if isinstance(c, (list, tuple)): return tuple(c)
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def font(key, size): return ImageFont.truetype(F.get(key, key), int(size))


# ------------------------------------------------------------------ text layout
def split_long(draw, w, fnt, width):
    """A word wider than the box (e.g. a URL) is cut after a '/' or '&', or just BEFORE the '?',
    so a '?s=book-...' query always starts a line whole (never 'TheHush/?' + 's=book-...'); else by characters."""
    if draw.textlength(w, font=fnt) <= width: return [w]
    out, cur = [], ""
    for ch in w:
        if cur and draw.textlength(cur + ch, font=fnt) > width:
            q = cur.find("?")
            cuts = [cur.rfind("/", 0, q if q >= 0 else len(cur)) + 1, q if q > 0 else -1, cur.rfind("&") + 1]
            cut = max(cuts)
            if cut > len(cur) // 3: out.append(cur[:cut]); cur = cur[cut:]
            else: out.append(cur); cur = ""
        cur += ch
    return out + [cur]


def wrap(draw, text, fnt, width):
    """Greedy word wrap; honours explicit newlines. Returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words: lines.append(""); continue
        words = [piece for w in words for piece in split_long(draw, w, fnt, width)]
        cur = words[0]
        for w in words[1:]:
            if draw.textlength(cur + " " + w, font=fnt) <= width: cur += " " + w
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines


def fit_text(draw, text, key, box_w, box_h, size, min_size, lh=1.35):
    """Largest size <= size where text fits (box_w x box_h). Raises BookError if even min_size overflows."""
    s = size
    while s >= min_size:
        f = font(key, s); lines = wrap(draw, text, f, box_w)
        too_wide = any(draw.textlength(l, font=f) > box_w for l in lines)
        if not too_wide and len(lines) * s * lh <= box_h:
            if len(lines) > 1 and "\n" not in text:  # balance: narrowest width that keeps the same line count
                w = box_w
                while w > box_w * 0.5:
                    l2 = wrap(draw, text, f, w * 0.95)
                    if len(l2) > len(lines): break
                    w *= 0.95; lines = l2
            return f, lines, s
        s -= max(1, int(s * 0.05))
    raise BookError(f"text overflows its box even at {min_size}px: {text[:70]!r}")


def draw_lines(img, lines, f, s, x0, y0, w, h, color, align="center", lh=1.35, shadow=None, valign="middle"):
    d = ImageDraw.Draw(img)
    th = len(lines) * s * lh
    y = y0 + ((h - th) / 2 if valign == "middle" else 0) + (s * lh - s) / 2
    for l in lines:
        tw = d.textlength(l, font=f)
        x = x0 + ((w - tw) / 2 if align == "center" else 0)
        if shadow: d.text((x + s * .05, y + s * .06), l, font=f, fill=shadow)
        d.text((x, y), l, font=f, fill=color)
        y += s * lh


def fit_image(im, w, h, mode="cover", focus=(0.5, 0.5), bg=(0, 0, 0)):
    im = im.convert("RGB")
    sw, sh = im.size
    if mode == "contain":
        r = min(w / sw, h / sh); nw, nh = max(1, int(sw * r)), max(1, int(sh * r))
        out = Image.new("RGB", (w, h), bg); out.paste(im.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
        return out
    r = max(w / sw, h / sh); nw, nh = int(sw * r + .999), int(sh * r + .999)
    big = im.resize((nw, nh), Image.LANCZOS)
    x = int((nw - w) * focus[0]); y = int((nh - h) * focus[1])
    return big.crop((x, y, x + w, y + h))


def rounded_panel(img, box, fill, radius):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, radius=radius, fill=fill)
    base = img.convert("RGBA"); base.alpha_composite(lay); return base.convert("RGB")


# ------------------------------------------------------------------ fixed pages
class Ctx:
    def __init__(self, root, book):
        self.root = root; self.book = book; self.report = []
        self.dist = os.path.join(root, "dist"); os.makedirs(os.path.join(self.dist, "pages"), exist_ok=True)
        ap = os.path.join(root, "a11y.json")    # picture descriptions for screen readers (never overwritten by make_art.py)
        self.a11y = json.load(open(ap)) if os.path.exists(ap) else {}
        for k, v in self.a11y.items():
            for t in (v.values() if isinstance(v, dict) else [v]): check_text(t, f"a11y {k}") if isinstance(t, str) else None

    def cover_alt(self):
        b = self.book; return self.a11y.get("cover") or f"Book cover: {b['title']}. {b.get('subtitle', '')}".strip()

    def back_alt(self):
        bb = self.book.get("back") or {}; xs = [x.strip() for x in [bb.get("title", "")] + bb.get("paras", []) + bb.get("links", []) if x.strip()]
        return " ".join(x if x[-1] in ".!?" else x + "." for x in xs)

    def img(self, rel):
        p = os.path.join(self.root, rel)
        if not os.path.exists(p): raise BookError(f"missing image {rel}")
        return Image.open(p)


def compose_page(ctx, pg, W, H, n):
    box = pg.get("box", "bottom" if pg.get("text") else "none")
    text = check_text(pg.get("text", ""), f"page {n}")
    check_text(pg.get("alt", ""), f"page {n} alt")
    bg = hexc(pg.get("bg"), (24, 22, 40)); color = hexc(pg.get("color"), (250, 246, 236))
    size = pg.get("size", H * 0.048); mins = pg.get("min", H * 0.028); key = pg.get("font", "body")
    if box == "text":
        img = Image.new("RGB", (W, H), bg)
        if pg.get("image"): img = fit_image(ctx.img(pg["image"]), W, H, pg.get("fit", "cover"), tuple(pg.get("focus", (.5, .5))), bg)
        d = ImageDraw.Draw(img); m = int(W * 0.12)
        f, lines, s = fit_text(d, text, key, W - 2 * m, H * 0.7, pg.get("size", H * 0.06), mins)
        draw_lines(img, lines, f, s, m, H * 0.15, W - 2 * m, H * 0.7, color)
        return img
    if box in ("bottom", "top"):
        band = int(H * pg.get("band", 0.24))
        img = Image.new("RGB", (W, H), bg)
        art = fit_image(ctx.img(pg["image"]), W, H - band, pg.get("fit", "cover"), tuple(pg.get("focus", (.5, .5))), bg)
        img.paste(art, (0, band if box == "top" else 0))
        ty = 0 if box == "top" else H - band; m = int(W * 0.08)
        d = ImageDraw.Draw(img)
        f, lines, s = fit_text(d, text, key, W - 2 * m, band * 0.8, size, mins)
        draw_lines(img, lines, f, s, m, ty + band * 0.1, W - 2 * m, band * 0.8, color)
        return img
    img = fit_image(ctx.img(pg["image"]), W, H, pg.get("fit", "cover"), tuple(pg.get("focus", (.5, .5))), bg)
    if box in ("overlay-bottom", "overlay-top") and text:
        d = ImageDraw.Draw(img); m = int(W * 0.07); pad = int(W * 0.035)
        f, lines, s = fit_text(d, text, key, W - 2 * m - 2 * pad, H * 0.26, size, mins)
        th = len(lines) * s * 1.35 + 2 * pad
        y0 = H * 0.04 if box == "overlay-top" else H - th - H * 0.04
        pc = hexc(pg.get("panel"), (16, 14, 30))
        img = rounded_panel(img, (m, y0, W - m, y0 + th), pc + (int(255 * pg.get("panel_alpha", 0.72)),), int(pad * .8))
        draw_lines(img, lines, f, s, m + pad, y0 + pad, W - 2 * m - 2 * pad, th - 2 * pad, color)
    elif text and box != "none":
        raise BookError(f"page {n}: unknown box {box!r}")
    return img


def compose_strip(ctx, st, W, H, n):
    """4-panel gag strip on one page: title on top, panels stacked, caption under each."""
    bg = hexc(st.get("bg"), (255, 252, 244)); ink = hexc(st.get("ink"), (34, 30, 44))
    img = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(img)
    m = int(W * 0.06); title = check_text(st.get("title", ""), f"strip {n}")
    th = int(H * 0.07)
    if title:
        f, lines, s = fit_text(d, title, "comic", W - 2 * m, th, th * 0.62, th * 0.3)
        draw_lines(img, lines, f, s, m, m * .6, W - 2 * m, th, ink)
    panels = st["panels"]; k = len(panels); gap = int(H * 0.018)
    top = int(m * .6 + th + gap); avail = H - top - m * .6
    ph = int((avail - gap * (k - 1)) / k)
    for i, p in enumerate(panels):
        y = top + i * (ph + gap); cap = check_text(p.get("caption", ""), f"strip {n} panel {i+1}"); check_text(p.get("alt", ""), f"strip {n} panel {i+1} alt")
        ch = int(ph * 0.22) if cap else 0
        art = fit_image(ctx.img(p["image"]), W - 2 * m, ph - ch, p.get("fit", "cover"), tuple(p.get("focus", (.5, .5))), bg)
        img.paste(art, (m, y))
        d = ImageDraw.Draw(img)
        d.rectangle((m, y, W - m, y + ph - ch), outline=ink, width=max(3, W // 300))
        if cap:
            f, lines, s = fit_text(d, cap, "comic_r", W - 2 * m - 20, ch * .9, ch * 0.42, ch * 0.22, lh=1.2)
            draw_lines(img, lines, f, s, m + 10, y + ph - ch + ch * .05, W - 2 * m - 20, ch * .9, ink, lh=1.2)
    return img


def compose_cover(ctx, W, H, itch=False):
    b = ctx.book; c = b.get("cover", {})
    key = "itch_image" if itch and c.get("itch_image") else ("wide_image" if W > H and c.get("wide_image") else "image")
    art = ctx.img(c[key])
    if c.get("prebaked") and not itch and key == "image": return fit_image(art, W, H, "cover")  # a landscape wide_image still gets the composed title
    if itch and c.get("itch_prebaked"): return fit_image(art, W, H, "cover")  # designed itch image (e.g. tools/gloam_covers.py): title already on it
    at = c.get("art_top", 0) if not itch else c.get("itch_art_top", 0)
    if at:  # art fills the lower part; the top band is a soft blurred stretch of the art's top rows (sky) for the title
        y0 = int(H * at); B = 60
        low = fit_image(art, W, H - y0, "cover", tuple(c.get("focus", (.5, .5))))
        sky = low.crop((0, 0, W, max(8, (H - y0) // 12))).resize((W, y0 + B), Image.BICUBIC).filter(ImageFilter.GaussianBlur(W / 60))
        img = Image.new("RGB", (W, H)); img.paste(sky, (0, 0)); img.paste(low, (0, y0))
        mask = Image.linear_gradient("L").resize((W, B))          # 0 at top -> 255 at bottom: fade sky into art
        img.paste(Image.composite(low.crop((0, 0, W, B)), sky.crop((0, y0, W, y0 + B)), mask), (0, y0))
    else:
        img = fit_image(art, W, H, "cover", tuple(c.get("focus", (.5, .5))))
    col = hexc(c.get("title_color"), (255, 236, 190)); d = ImageDraw.Draw(img); m = int(W * 0.08)
    title = check_text(b["title"], "title"); sub = check_text(b.get("subtitle", ""), "subtitle")
    pos = c.get("title_pos", "top")
    th = H * (0.30 if itch else 0.2)
    # soft dark gradient behind the title for legibility
    grad = Image.new("L", (1, 256)); grad.putdata([int(200 * (1 - i / 255) ** 1.6) for i in range(256)])
    grad = grad.resize((W, int(th * 1.9)))
    shade = Image.new("RGBA", (W, grad.size[1]), (8, 6, 20, 0)); shade.putalpha(grad)
    if pos == "bottom": shade = shade.transpose(Image.FLIP_TOP_BOTTOM)
    base = img.convert("RGBA"); base.alpha_composite(shade, (0, 0 if pos == "top" else H - shade.size[1])); img = base.convert("RGB")
    y0 = H * 0.05 if pos == "top" else H - th - H * (0.11 if sub and not itch else 0.05)
    f, lines, s = fit_text(d, title, c.get("font", "bold"), W - 2 * m, th, th * (0.42 if itch else 0.36), th * 0.15, lh=1.1)
    draw_lines(img, lines, f, s, m, y0, W - 2 * m, th, col, lh=1.1, shadow=(10, 8, 24))
    if sub and not itch:
        d = ImageDraw.Draw(img)
        f2, l2, s2 = fit_text(d, sub, "body", W - 2 * m, H * 0.06, H * 0.03, H * 0.016)
        draw_lines(img, l2, f2, s2, m, y0 + th, W - 2 * m, H * 0.06, (240, 236, 250), shadow=(10, 8, 24))
    if not itch:
        a = check_text(b.get("author", "Lanternfold Studio"), "author"); d = ImageDraw.Draw(img)
        f3 = font("reg", H * 0.022); tw = d.textlength(a, font=f3)
        yy = H * 0.94 if pos == "top" else H * 0.03
        d.text(((W - tw) / 2 + 2, yy + 2), a, font=f3, fill=(10, 8, 24)); d.text(((W - tw) / 2, yy), a, font=f3, fill=(240, 236, 250))
    return img


def back_page(ctx, W, H):
    """Thank-you page. Title + paras are fitted as one block; links get their own (smaller) size so that
    every URL stays on ONE line (a reader can type it); then both blocks are centred together."""
    b = ctx.book.get("back")
    if not b: return None
    main = "\n".join([b.get("title", "")] + b.get("paras", [])).strip()
    links = [check_text(l, "back") for l in b.get("links", []) if l.strip()]
    check_text(main, "back")
    bg = hexc(b.get("bg", "#18162a"), (24, 22, 40)); color = (250, 246, 236)
    img = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(img)
    m = int(W * 0.12); lm = int(W * 0.06); area = H * 0.7; gap = H * 0.035
    size, mins = H * 0.04, H * 0.018
    urls = [w for l in links for w in l.split() if "/" in w or "?" in w]
    ls = size * 0.85  # link size: largest that keeps every URL whole, never above the body size
    lfloor = max(mins, size * 0.6)  # below this a URL is too small on a phone: then it breaks once, just before '?'
    while ls > lfloor and any(d.textlength(u, font=font("body", ls)) > W - 2 * lm for u in urls): ls -= 1
    ls = max(ls, lfloor)
    fl = font("body", ls); llines = [x for l in links for x in wrap(d, l, fl, W - 2 * lm)]
    lh_links = len(llines) * ls * 1.35
    f, lines, s = fit_text(d, main, "body", W - 2 * m, area - lh_links - gap, size, mins) if main else (None, [], 0)
    if s and ls > s: ls = s; fl = font("body", ls); llines = [x for l in links for x in wrap(d, l, fl, W - 2 * lm)]; lh_links = len(llines) * ls * 1.35
    th = len(lines) * s * 1.35 + (gap if lines and llines else 0) + lh_links
    y0 = H * 0.15 + (area - th) / 2
    if lines: draw_lines(img, lines, f, s, m, y0, W - 2 * m, len(lines) * s * 1.35, color, valign="top")
    if llines: draw_lines(img, llines, fl, ls, lm, y0 + len(lines) * s * 1.35 + (gap if lines else 0), W - 2 * lm, lh_links, color, valign="top")
    return img


# ------------------------------------------------------------------ EPUB writer
CSS_FIXED = "html,body{margin:0;padding:0;}img{display:block;width:100%;height:100%;}"
CSS_REFLOW = """@font-face{font-family:'Body';src:url(../fonts/CrimsonText-Regular.ttf);}
@font-face{font-family:'Body';font-style:italic;src:url(../fonts/CrimsonText-Italic.ttf);}
@font-face{font-family:'Head';src:url(../fonts/Poppins-Bold.ttf);}
body{font-family:'Body',serif;line-height:1.5;margin:0 5%;}
h1,h2{font-family:'Head',sans-serif;text-align:center;margin:1.6em 0 1em;}
h1{font-size:1.6em;}h2{font-size:1.25em;}
p{margin:0 0 .8em;text-indent:0;}
figure{margin:1.2em 0;text-align:center;}figure img{max-width:100%;max-height:90vh;}
.choices{margin:1.4em 0;padding:.6em 1em;border-left:4px solid #c9a24a;}
.choices p{margin:.4em 0;}a{color:#7a4fb0;}
.end{text-align:center;font-family:'Head',sans-serif;margin-top:2em;}
.strip img{width:100%;display:block;margin:0;}
"""


def xhtml(title, body, css, lang="en", head_extra=""):
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{lang}" xml:lang="{lang}">\n'
            f'<head><meta charset="utf-8"/><title>{html.escape(title)}</title>{head_extra}'
            f'<link rel="stylesheet" type="text/css" href="../css/{css}"/></head>\n<body>{body}</body></html>')


A11Y_SUMMARY = {
    "picture": "Fixed-layout picture book. The words are part of each page picture. Every page image has alt text with all the words on the page{d}.",
    "comic": "Fixed-layout comic book. The words are part of each page picture. Every page image has alt text with the comic title and, panel by panel, the words and sounds{d}.",
    "webtoon": "Comic in scrolling panels. Every panel image has alt text with the caption, the speech and a short picture description.",
    "prose": "Text book with headings and a table of contents. The text can be resized and restyled. Every picture has a short description.",
    "gamebook": "Choose-your-path book. Each numbered section is a heading with links to the next sections, so it works with a screen reader. Every picture has a short description."}


def a11y_meta(ctx, fixed):
    """EPUB Accessibility 1.1 discovery metadata (schema.org). We describe features honestly and claim no WCAG conformance."""
    b = ctx.book; kind = b["kind"]; A = ctx.a11y
    d = ", plus a short picture description" if A.get("panels") or (kind != "comic" and A.get("pages")) else ""
    m = ['<meta property="schema:accessMode">visual</meta>', '<meta property="schema:accessMode">textual</meta>' if not fixed else "",
         '<meta property="schema:accessModeSufficient">textual</meta>' if not fixed or d or A.get("text_alone") else "",
         '<meta property="schema:accessModeSufficient">visual</meta>' if fixed else '<meta property="schema:accessModeSufficient">textual,visual</meta>',
         '<meta property="schema:accessibilityFeature">alternativeText</meta>', '<meta property="schema:accessibilityFeature">readingOrder</meta>',
         '<meta property="schema:accessibilityFeature">tableOfContents</meta>' if not fixed else "",
         '<meta property="schema:accessibilityFeature">structuralNavigation</meta>' if not fixed else "",
         '<meta property="schema:accessibilityFeature">displayTransformability</meta>' if kind in ("prose", "gamebook") else "",
         '<meta property="schema:accessibilityHazard">none</meta>',
         f'<meta property="schema:accessibilitySummary">{html.escape(A.get("summary") or A11Y_SUMMARY.get(kind, "").format(d=d))}</meta>']
    return "".join(x for x in m if x)


def write_epub(ctx, path, items, fixed=None, nav=None, fonts=False):
    """items: list of dict(id, href (in OEBPS/text/), html, props, spread, title), images in ctx._imgs."""
    b = ctx.book; uid = b.get("uuid") or str(uuid.uuid5(uuid.NAMESPACE_URL, "lanternfold/" + b["id"]))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    man, spine = [], []
    for it in items:
        props = it.get("props", "")
        man.append(f'<item id="{it["id"]}" href="text/{it["href"]}" media-type="application/xhtml+xml"{" properties=%s" % chr(34) + props + chr(34) if props else ""}/>')
        sp = f' properties="{it["spread"]}"' if it.get("spread") else ""
        spine.append(f'<itemref idref="{it["id"]}"{sp}/>')
    mo = getattr(ctx, "_mo", None) or {}     # Media Overlays: page href -> (smil name, mp3 name, seconds)
    for it in items:
        if it["href"] in mo:
            sm, au, sec = mo[it["href"]]
            k = next(i for i, m in enumerate(man) if f'id="{it["id"]}"' in m)
            man[k] = man[k].replace("/>", f' media-overlay="mo_{it["id"]}"/>')
            man.append(f'<item id="mo_{it["id"]}" href="smil/{sm}" media-type="application/smil+xml"/>')
            man.append(f'<item id="au_{it["id"]}" href="audio/{au}" media-type="audio/mpeg"/>')
    for i, (name, _) in enumerate(ctx._imgs):
        props = ' properties="cover-image"' if name == "cover.jpg" else ""
        mt = "image/jpeg" if name.endswith(".jpg") else "image/png"
        man.append(f'<item id="img{i}" href="images/{name}" media-type="{mt}"{props}/>')
    man.append('<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>')
    man.append(f'<item id="css" href="css/{"fixed.css" if fixed else "reflow.css"}" media-type="text/css"/>')
    fl = []
    if fonts:
        for i, fn in enumerate(["CrimsonText-Regular.ttf", "CrimsonText-Italic.ttf", "Poppins-Bold.ttf"]):
            man.append(f'<item id="font{i}" href="fonts/{fn}" media-type="font/ttf"/>'); fl.append(fn)
    meta_fixed = ""
    if fixed:
        meta_fixed = ('<meta property="rendition:layout">pre-paginated</meta>'
                      f'<meta property="rendition:spread">{"landscape" if fixed.get("spreads") else "none"}</meta>'
                      '<meta property="rendition:orientation">auto</meta>')
    desc = html.escape(b.get("description", b.get("subtitle", "")))
    meta_fixed += a11y_meta(ctx, fixed)
    if mo:
        clk = lambda x: f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:06.3f}"
        meta_fixed += f'<meta property="media:duration">{clk(sum(v[2] for v in mo.values()))}</meta>'
        meta_fixed += "".join(f'<meta property="media:duration" refines="#mo_{it["id"]}">{clk(mo[it["href"]][2])}</meta>' for it in items if it["href"] in mo)
        meta_fixed += '<meta property="media:narrator">Lanternfold Studio (synthetic voice)</meta><meta property="media:active-class">-epub-media-overlay-active</meta>'
        meta_fixed += '<meta property="schema:accessMode">auditory</meta>'
    opf = f'''<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="{b.get('lang','en')}" prefix="rendition: http://www.idpf.org/vocab/rendition/#">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">urn:uuid:{uid}</dc:identifier><dc:title>{html.escape(b['title'])}</dc:title>
<dc:creator>{html.escape(b.get('author','Lanternfold Studio'))}</dc:creator><dc:language>{b.get('lang','en')}</dc:language>
<dc:publisher>Lanternfold Studio</dc:publisher><dc:description>{desc}</dc:description>
<meta property="dcterms:modified">{now}</meta>{meta_fixed}
</metadata>
<manifest>{"".join(man)}</manifest>
<spine page-progression-direction="ltr">{"".join(spine)}</spine>
</package>'''
    navl = nav or [(items[0]["href"], b["title"])]
    navhtml = ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">'
               f'<head><meta charset="utf-8"/><title>{html.escape(b["title"])}</title></head><body><nav epub:type="toc" id="toc"><h1>Contents</h1><ol>'
               + "".join(f'<li><a href="text/{h}">{html.escape(t)}</a></li>' for h, t in navl) + '</ol></nav></body></html>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zc = dict(compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>', **zc)
        z.writestr("OEBPS/content.opf", opf, **zc); z.writestr("OEBPS/nav.xhtml", navhtml, **zc)
        z.writestr("OEBPS/css/" + ("fixed.css" if fixed else "reflow.css"), CSS_FIXED if fixed else CSS_REFLOW, **zc)
        for fn in fl: z.write(os.path.join(FONTS, fn), "OEBPS/fonts/" + fn, **zc)
        for it in items: z.writestr("OEBPS/text/" + it["href"], it["html"], **zc)
        for name, data in ctx._imgs: z.writestr("OEBPS/images/" + name, data, compress_type=zipfile.ZIP_STORED)
        for href, (sm, au, sec) in mo.items():
            z.writestr("OEBPS/smil/" + sm, ('<?xml version="1.0" encoding="utf-8"?>\n<smil xmlns="http://www.w3.org/ns/SMIL" xmlns:epub="http://www.idpf.org/2007/ops" version="3.0">'
                       f'<body><seq id="s1" epub:textref="../text/{href}"><par id="p1"><text src="../text/{href}#page"/>'
                       f'<audio src="../audio/{au}" clipBegin="0s" clipEnd="{sec:.3f}s"/></par></seq></body></smil>'), **zc)
            z.write(os.path.join(ctx.root, "audio", au), "OEBPS/audio/" + au, compress_type=zipfile.ZIP_STORED)


def jpg_bytes(img, q=88):
    import io; bio = io.BytesIO(); img.convert("RGB").save(bio, "JPEG", quality=q, optimize=True, progressive=True); return bio.getvalue()


# ------------------------------------------------------------------ builders
def fixed_alt(ctx, k, name, texts):
    """Alt text for one fixed-layout page: all words drawn on the page + a picture description from a11y.json."""
    b = ctx.book; A = ctx.a11y
    if name == "cover": return ctx.cover_alt()
    if name == "back": return ctx.back_alt() or "The end."
    pg = b["pages"][k - 1]; desc = A.get("pages", {}).get(str(k), "")
    if "strip" in pg:
        st = pg["strip"]; t_ = st.get("title", "").strip(); parts = ["Comic: " + t_ + ("" if t_[-1:] in ".!?" else ".") if t_ else ""]
        for i, p in enumerate(st.get("panels", []), 1):
            pd = A.get("panels", {}).get(f"{k}.{i}", "")
            words = " ".join(x for x in (p.get("caption", ""), p.get("alt", "")) if x)
            parts.append(f"Panel {i}: " + " ".join(x for x in (pd, words) if x))
        return " ".join(x for x in parts if x).strip()
    txt = texts[k] if k < len(texts) else ""
    if desc and not txt and "Picture:" in desc: return desc     # designed page: a11y gives words + picture together
    if desc: return f"{txt} Picture: {desc}".strip()
    return txt or "Picture"


def build_fixed(ctx):
    b = ctx.book; W, H = b.get("page", {}).get("w", 2048), b.get("page", {}).get("h", 2048)
    pages = [("cover", compose_cover(ctx, W, H))]
    for i, pg in enumerate(b["pages"], 1):
        pages.append((f"p{i:02d}", compose_strip(ctx, pg["strip"], W, H, i) if "strip" in pg else compose_page(ctx, pg, W, H, i)))
    bp = back_page(ctx, W, H)
    if bp: pages.append(("back", bp))
    for name, im in pages: im.save(os.path.join(ctx.dist, "pages", f"{name}.png"))
    # PDF (one image per page, 300 dpi-equivalent sizing: page = W/H px at 300 dpi)
    pdf = os.path.join(ctx.dist, f"{b['id']}.pdf")
    ims = [im.convert("RGB") for _, im in pages]
    ims[0].save(pdf, "PDF", resolution=300, save_all=True, append_images=ims[1:], title=b["title"], author=b.get("author", "Lanternfold Studio"))
    # EPUB fixed layout
    ctx._imgs = []; items = []; texts = [""] + [pg.get("text", "") or pg.get("alt", "") or " ".join(p.get("caption", "") or p.get("alt", "") for p in pg.get("strip", {}).get("panels", [])) for pg in b["pages"]] + [""]
    spreads = b.get("spreads", b["kind"] == "picture")
    ctx._mo = {}
    ap = os.path.join(ctx.root, "audio", "read_aloud.json")   # made by books/tools/read_aloud.py (narration per page)
    if os.path.exists(ap):
        am = {f["name"]: f for f in json.load(open(ap))["files"]}
        for name, _ in pages:
            f = am.get({"cover": "p00"}.get(name, name))
            if f: ctx._mo[f"{name}.xhtml"] = (f"{name}.smil", os.path.basename(f["file"]), float(f["seconds"]))
        ctx.report.append(f"read-aloud: {len(ctx._mo)} pages with narration (EPUB3 Media Overlays)")
    for k, (name, im) in enumerate(pages):
        fn = "cover.jpg" if name == "cover" else f"{name}.jpg"
        ctx._imgs.append((fn, jpg_bytes(im.resize((min(W, 1600), int(H * min(W, 1600) / W)), Image.LANCZOS))))
        alt = html.escape(fixed_alt(ctx, k, name, texts))
        body = f'<img id="page" src="../images/{fn}" alt="{alt}"/>'
        head = f'<meta name="viewport" content="width={W}, height={H}"/>'
        spread = None
        if spreads: spread = "page-spread-right" if k % 2 == 0 else "page-spread-left"
        items.append({"id": f"pg{k}", "href": f"{name}.xhtml", "html": xhtml(b["title"], body, "fixed.css", b.get("lang", "en"), head), "spread": spread})
    write_epub(ctx, os.path.join(ctx.dist, f"{b['id']}.epub"), items, fixed={"spreads": spreads})
    if ctx._mo:   # small twin without narration for stores that charge delivery per MB or drop audio (Kindle, BOOTH light)
        ctx._mo = {}; write_epub(ctx, os.path.join(ctx.dist, f"{b['id']}_no_audio.epub"), items, fixed={"spreads": spreads})
        ctx.report.append(f"also {b['id']}_no_audio.epub (same pages, no narration: Kindle upload)")
    ctx.report.append(f"fixed layout: {len(pages)} pages at {W}x{H} (cover + {len(b['pages'])} + back)")
    return [p for _, p in pages]


def build_webtoon(ctx):
    """Long strip per episode (+ 800x1280 Webtoon Canvas slices in dist/canvas/). PDF and EPUB use one page per panel
    (caption + art + say together), so no panel or bubble is ever cut by a page break."""
    b = ctx.book; Wt = 800; SL = 1280; pages_all = []; items = []; ctx._imgs = []; nav = []
    cdir = os.path.join(ctx.dist, "canvas"); os.makedirs(cdir, exist_ok=True)
    def stack(parts, bg):
        st = Image.new("RGB", (Wt, sum(p.height for p in parts)), bg); y = 0
        for p in parts: st.paste(p, (0, y)); y += p.height
        return st
    for e, ep in enumerate(b["episodes"], 1):
        ink = (245, 242, 250); bg = hexc(ep.get("bg"), (10, 10, 16))
        title = check_text(ep.get("title", f"Episode {e}"), f"episode {e}")
        t = Image.new("RGB", (Wt, 360), bg); d = ImageDraw.Draw(t)
        f, lines, s = fit_text(d, title, "bold", Wt - 120, 220, 64, 30, lh=1.15); draw_lines(t, lines, f, s, 60, 70, Wt - 120, 220, (255, 226, 170), lh=1.15)
        groups = [[t]]
        for i, p in enumerate(ep["panels"], 1):
            g = []; say = None
            for key in ("caption", "say"):
                if p.get(key):
                    txt = check_text(p[key], f"ep {e} panel {i}"); check_text(p.get("speech", ""), f"ep {e} panel {i} speech")
                    box = Image.new("RGB", (Wt, 10), bg); d = ImageDraw.Draw(box)
                    f, lines, s = fit_text(d, txt, "ital" if key == "caption" else "comic", Wt - 200, 600, 34, 22)
                    hh = int(len(lines) * s * 1.35 + 60)
                    box = Image.new("RGB", (Wt, hh + 40), bg); d = ImageDraw.Draw(box)
                    d.rounded_rectangle((70, 20, Wt - 70, 20 + hh), radius=26, fill=(240, 236, 226) if key == "say" else (34, 30, 52))
                    draw_lines(box, lines, f, s, 100, 50, Wt - 200, hh - 60, (30, 26, 40) if key == "say" else ink)
                    if key == "caption": g.append(box)
                    else: say = box
            im = ctx.img(p["image"]).convert("RGB"); im = im.resize((Wt, int(im.height * Wt / im.width)), Image.LANCZOS)
            if p.get("crop_h"): im = fit_image(im, Wt, int(p["crop_h"]), "cover", tuple(p.get("focus", (.5, .5))))
            g.append(im)
            if say: g.append(say)
            g.append(Image.new("RGB", (Wt, int(p.get("gap", 90))), bg)); groups.append(g)
        end = check_text(ep.get("end", "To be continued"), f"episode {e} end")
        t = Image.new("RGB", (Wt, 420), bg); d = ImageDraw.Draw(t)
        f, lines, s = fit_text(d, end, "bold", Wt - 120, 200, 48, 24); draw_lines(t, lines, f, s, 60, 110, Wt - 120, 200, (255, 226, 170))
        groups.append([t])
        strip = stack([x for g in groups for x in g], bg); strip.save(os.path.join(ctx.dist, f"webtoon_ep{e:02d}.jpg"), quality=90)
        sl = smart_slices(strip, SL, bg)
        for j, s_ in enumerate(sl, 1): s_.save(os.path.join(cdir, f"ep{e:02d}_{j:02d}.jpg"), quality=92)
        # reader pages: title card + first panel together, then one panel per page, end card on the last panel page
        pgs = [stack(g, bg) for g in groups]
        pgs = [stack(pgs, bg)] if len(pgs) == 3 else [stack([pgs[0], pgs[1]], bg)] + pgs[2:-2] + [stack([pgs[-2], pgs[-1]], bg)]
        body = []
        for j, pg in enumerate(pgs, 1):
            fn = f"ep{e:02d}_{j:02d}.jpg"; pg.save(os.path.join(ctx.dist, "pages", fn.replace(".jpg", ".png")))
            alt = webtoon_alt(ep, j, len(pgs), title, end)
            ctx._imgs.append((fn, jpg_bytes(pg))); body.append(f'<img src="../images/{fn}" alt="{html.escape(check_text(alt, "alt"))}"/>')
        items.append({"id": f"ep{e}", "href": f"ep{e:02d}.xhtml", "html": xhtml(title, f'<h2>{html.escape(title)}</h2><div class="strip">{"".join(body)}</div>', "reflow.css")})
        nav.append((f"ep{e:02d}.xhtml", title)); pages_all += pgs
        ctx.report.append(f"episode {e}: {strip.height}px tall, {len(pgs)} reader pages, {len(sl)} canvas slices of 800x1280")
    bk = back_page(ctx, Wt, SL)
    if bk is not None:  # thank-you / links page (same text as the fixed kinds)
        bb = ctx.book["back"]; ctx._imgs.append(("back.jpg", jpg_bytes(bk)))
        body = [f'<h2>{html.escape(bb.get("title", "Thank you"))}</h2>'] + [f"<p>{md_inline(check_text(p_, 'back'))}</p>" for p_ in bb.get("paras", [])]
        body += [f"<p>{html.escape(check_text(l, 'back'))}</p>" for l in bb.get("links", [])]
        items.append({"id": "back", "href": "back.xhtml", "html": xhtml("Thank you", "".join(body), "reflow.css")}); nav.append(("back.xhtml", bb.get("title", "Thank you")))
        pages_all.append(bk); bk.save(os.path.join(ctx.dist, "pages", "back.png"))
    cov = compose_cover(ctx, 1600, 2560); ctx._imgs.insert(0, ("cover.jpg", jpg_bytes(cov.resize((1200, 1920)))))
    items.insert(0, {"id": "cov", "href": "cover.xhtml", "html": xhtml(b["title"], f'<figure><img src="../images/cover.jpg" alt="{html.escape(ctx.cover_alt())}"/></figure>', "reflow.css")})
    write_epub(ctx, os.path.join(ctx.dist, f"{b['id']}.epub"), items, nav=nav, fonts=True)
    pdf = os.path.join(ctx.dist, f"{b['id']}.pdf")
    first = cov.resize((800, 1280)); first.save(pdf, "PDF", resolution=150, save_all=True, append_images=pages_all, title=b["title"])
    return [first] + pages_all


def webtoon_alt(ep, j, n, title, end):
    """Reader page j of n: every word drawn on it (title card, caption, bubbles, end card) + the picture description."""
    p = ep["panels"][j - 1] if j <= len(ep["panels"]) else {}
    parts = [title + "." if j == 1 else "", p.get("caption", "")]
    if p.get("alt"): parts.append("Picture: " + p["alt"])
    if p.get("say") and p["say"] not in p.get("alt", ""): parts.append(p["say"])
    if j == n: parts.append(end)
    return " ".join(x for x in parts if x).strip() or title


def smart_slices(strip, SL, bg, look=420):
    """Cut the long strip into <=SL tall slices, preferring rows that are pure background (gaps between panels)."""
    import numpy as np
    a = np.asarray(strip).astype(int); plain = (np.abs(a - np.array(bg)).max(axis=2) < 6).all(axis=1)
    out, y, Ht = [], 0, strip.height
    while y < Ht:
        end = min(Ht, y + SL)
        if end < Ht:
            for c in range(end, max(y + SL - look, y + 200), -1):
                if plain[c - 1]: end = c; break
        out.append(strip.crop((0, y, strip.width, end))); y = end
    for i, im in enumerate(out):
        if im.height < SL:
            pad = Image.new("RGB", (strip.width, SL), bg); pad.paste(im, (0, 0)); out[i] = pad
    return out


def md_inline(t):
    t = html.escape(t); t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t); return re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)


def build_prose(ctx):
    b = ctx.book; gb = b["kind"] == "gamebook"; ctx._imgs = []; items = []; nav = []
    cov = compose_cover(ctx, 1600, 2560); ctx._imgs.append(("cover.jpg", jpg_bytes(cov.resize((1200, 1920)))))
    items.append({"id": "cov", "href": "cover.xhtml", "html": xhtml(b["title"], f'<figure><img src="../images/cover.jpg" alt="{html.escape(ctx.cover_alt())}"/></figure>', "reflow.css")})
    ids = {c["id"]: f"c{i:03d}.xhtml" for i, c in enumerate(b["chapters"], 1)}
    words = 0
    for i, c in enumerate(b["chapters"], 1):
        title = check_text(c.get("title", str(i)), f"chapter {i}"); body = [f'<h2 id="{c["id"]}">{html.escape(title)}</h2>']
        if c.get("image"):
            fn = f"ill{i:03d}.jpg"; im = ctx.img(c["image"]).convert("RGB"); im.thumbnail((1400, 1400))
            ctx._imgs.append((fn, jpg_bytes(im))); body.append(f'<figure><img src="../images/{fn}" alt="{html.escape(c.get("alt", "Picture"))}"/></figure>')
        for j, p in enumerate(c.get("paras", [])):
            if isinstance(p, dict):                     # spot illustration inside the chapter {"image", "alt"}
                fn = f"ill{i:03d}_{j:03d}.jpg"; im = ctx.img(p["image"]).convert("RGB"); im.thumbnail((1400, 1400))
                ctx._imgs.append((fn, jpg_bytes(im)))
                body.append(f'<figure><img src="../images/{fn}" alt="{html.escape(check_text(p.get("alt", "Picture"), f"chapter {i}"))}"/></figure>')
                continue
            check_text(p, f"chapter {i}"); words += len(p.split()); body.append(f"<p>{md_inline(p)}</p>")
        if c.get("choices"):
            body.append('<div class="choices">')
            for ch in c["choices"]:
                if ch["to"] not in ids: raise BookError(f"chapter {c['id']}: choice to unknown section {ch['to']}")
                body.append(f'<p><a href="{ids[ch["to"]]}#{ch["to"]}">{md_inline(check_text(ch["text"], "choice"))}</a></p>')
            body.append("</div>")
        if c.get("ending"): body.append(f'<p class="end">{md_inline(check_text(c["ending"], "ending"))}</p>')
        items.append({"id": f"c{i}", "href": ids[c["id"]], "html": xhtml(title, "".join(body), "reflow.css")})
        if not gb or c.get("nav", i == 1): nav.append((ids[c["id"]], title))
    if b.get("back"):
        bk = b["back"]; body = [f'<h2>{html.escape(bk.get("title", "Thank you"))}</h2>'] + [f"<p>{md_inline(check_text(p, 'back'))}</p>" for p in bk.get("paras", [])]
        body += [f'<p><a href="{html.escape(l.split()[-1])}">{html.escape(l)}</a></p>' if "http" in l else f"<p>{html.escape(l)}</p>" for l in bk.get("links", [])]
        items.append({"id": "back", "href": "back.xhtml", "html": xhtml("Thank you", "".join(body), "reflow.css")}); nav.append(("back.xhtml", bk.get("title", "Thank you")))
    if gb:  # unreachable-section check
        seen, todo = set(), [b["chapters"][0]["id"]]; byid = {c["id"]: c for c in b["chapters"]}
        while todo:
            k = todo.pop()
            if k in seen: continue
            seen.add(k); todo += [ch["to"] for ch in byid[k].get("choices", [])]
        lost = [c["id"] for c in b["chapters"] if c["id"] not in seen]
        if lost: raise BookError(f"gamebook sections nobody can reach: {lost}")
        ends = [c["id"] for c in b["chapters"] if not c.get("choices")]
        ctx.report.append(f"gamebook: {len(b['chapters'])} sections, {len(ends)} endings {ends}")
    write_epub(ctx, os.path.join(ctx.dist, f"{b['id']}.epub"), items, nav=nav, fonts=True)
    prose_pdf(ctx, cov, ids)
    ctx.report.append(f"prose: {len(b['chapters'])} chapters, {words} words")
    return [cov]


def prose_pdf(ctx, cov, ids):
    from reportlab.lib.pagesizes import inch
    from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Image as RLImage, PageBreak, KeepTogether
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.enums import TA_CENTER
    for n, k in (("Body", "serif"), ("BodyI", "serif_i"), ("BodyB", "serif_b"), ("Head", "bold")):
        pdfmetrics.registerFont(TTFont(n, F[k]))
    from reportlab.lib.fonts import addMapping
    addMapping("Body", 0, 0, "Body"); addMapping("Body", 0, 1, "BodyI"); addMapping("Body", 1, 0, "BodyB"); addMapping("Body", 1, 1, "BodyB")
    b = ctx.book; PW, PH = 6 * inch, 9 * inch; pdf = os.path.join(ctx.dist, f"{b['id']}.pdf")
    body = ParagraphStyle("b", fontName="Body", fontSize=12.5, leading=18, spaceAfter=8)
    head = ParagraphStyle("h", fontName="Head", fontSize=17, leading=22, alignment=TA_CENTER, spaceBefore=24, spaceAfter=16)
    ch_st = ParagraphStyle("c", parent=body, leftIndent=14, textColor="#5b3a8c")
    end_st = ParagraphStyle("e", fontName="Head", fontSize=13, leading=18, alignment=TA_CENTER, spaceBefore=16)

    def cover_page(c, d):
        tmp = os.path.join(ctx.dist, "_cov.jpg"); cov.convert("RGB").save(tmp, quality=90)
        c.drawImage(tmp, 0, 0, PW, PH)

    def num(c, d):
        c.setFont("Body", 9); c.drawCentredString(PW / 2, 0.45 * inch, str(d.page - 1))
    doc = BaseDocTemplate(pdf, pagesize=(PW, PH), title=b["title"], author=b.get("author", "Lanternfold Studio"),
                          leftMargin=.7 * inch, rightMargin=.7 * inch, topMargin=.75 * inch, bottomMargin=.8 * inch)
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate("cover", [Frame(0, 0, PW, PH)], onPage=cover_page), PageTemplate("body", [fr], onPage=num)])
    from reportlab.platypus.doctemplate import NextPageTemplate
    story = [NextPageTemplate("body"), PageBreak()]
    gb = b["kind"] == "gamebook"
    for i, c in enumerate(b["chapters"], 1):
        blk = [Paragraph(f'<a name="{c["id"]}"/>{html.escape(c.get("title", str(i)))}', head)]
        if c.get("image"):
            im = ctx.img(c["image"]); r = min(doc.width / im.width, doc.height * .45 / im.height)
            tmp = os.path.join(ctx.dist, f"_ill{i}.jpg"); im.convert("RGB").save(tmp, quality=88)
            blk.append(RLImage(tmp, im.width * r, im.height * r)); blk.append(Spacer(1, 10))
        paras = c.get("paras", []); first_txt = next((j for j, p in enumerate(paras) if not isinstance(p, dict)), None)
        if gb and not c.get("image") and first_txt == 0:   # gamebook: never leave a section number alone at a page bottom
            blk.append(Paragraph(md_inline(paras[0]), body)); story.append(KeepTogether(blk)); paras = paras[1:]
        else:
            story.append(KeepTogether(blk[:2]) if len(blk) > 1 else blk[0]); story += blk[2:]
        tail = []                                          # gamebook: last paragraph stays on the page with its choices
        if gb and paras and not isinstance(paras[-1], dict) and (c.get("choices") or c.get("ending")):
            tail = [Paragraph(md_inline(paras[-1]), body)]; paras = paras[:-1]
        for j, p in enumerate(paras):
            if isinstance(p, dict):                     # spot illustration: keep it with the next paragraph
                im = ctx.img(p["image"]); r = min(doc.width / im.width, doc.height * .42 / im.height)
                tmp = os.path.join(ctx.dist, f"_ill{i}_{j}.jpg"); im.convert("RGB").save(tmp, quality=88)
                story.append(Spacer(1, 6)); story.append(RLImage(tmp, im.width * r, im.height * r)); story.append(Spacer(1, 10))
                continue
            story.append(Paragraph(md_inline(p), body))
        for chx in c.get("choices", []):
            tail.append(Paragraph(f'&gt; <a href="#{chx["to"]}" color="#5b3a8c">{md_inline(chx["text"])}</a>', ch_st))
        if c.get("ending"): tail.append(Paragraph(md_inline(c["ending"]), end_st))
        if tail: story.append(KeepTogether(tail) if gb else tail[0]); story += [] if gb else tail[1:]
        if not gb or c.get("page_break"): story.append(PageBreak())
        else: story.append(Spacer(1, 22))
    if b.get("back"):
        bk = b["back"]; story += ([PageBreak()] if gb else []) + [Paragraph(html.escape(bk.get("title", "Thank you")), head)]
        story += [Paragraph(md_inline(p), body) for p in bk.get("paras", []) + bk.get("links", [])]
    doc.build(story)
    for f in os.listdir(ctx.dist):
        if f.startswith("_") and os.path.isfile(os.path.join(ctx.dist, f)): os.remove(os.path.join(ctx.dist, f))


def build_activity(ctx):
    b = ctx.book; out = []
    for name, (wmm, hmm) in {"A4": (210, 297), "Letter": (215.9, 279.4)}.items():
        W, H = int(wmm / 25.4 * 300), int(hmm / 25.4 * 300); m = int(W * 0.07); ims = []
        for i, pg in enumerate([{"image": b["cover"]["image"], "cover": True}] + b["pages"], 1):
            if pg.get("cover"):
                pi = b["cover"].get("print_image")   # designed print cover (A4 ratio, Letter-safe centre crop), e.g. tools/plink_covers.py
                im = fit_image(ctx.img(pi), W, H, "cover") if pi else compose_cover(ctx, W, H); ims.append(im); continue
            im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im); top = m
            if pg.get("title"):
                f, lines, s = fit_text(d, check_text(pg["title"], f"page {i}"), "bold", W - 2 * m, H * .07, H * .035, H * .018)
                draw_lines(im, lines, f, s, m, m, W - 2 * m, H * .07, (30, 30, 30)); top = int(m + H * .08)
            art = fit_image(ctx.img(pg["image"]), W - 2 * m, H - top - m, "contain", bg=(255, 255, 255)); im.paste(art, (m, top))
            ims.append(im)
        p = os.path.join(ctx.dist, f"{b['id']}_{name}.pdf"); ims[0].save(p, "PDF", resolution=300, save_all=True, append_images=ims[1:], title=b["title"])
        if name == "A4":
            for k, im in enumerate(ims): im.save(os.path.join(ctx.dist, "pages", f"p{k:02d}.png"))
            out = ims
    ctx.report.append(f"activity: {len(out)} pages, A4 + Letter at 300 dpi")
    return out


def readability(texts):
    words = [w for t in texts for w in re.findall(r"[A-Za-z']+", t)]
    sents = [s for t in texts for s in re.split(r"[.!?]+", t) if s.strip()]
    if not words: return "no text"
    long_w = sorted({w for w in words if len(w) >= 10})
    return f"{len(words)} words, {len(sents)} sentences, {len(words)/max(1,len(sents)):.1f} words/sentence, long words: {', '.join(long_w[:20]) or 'none'}"


def build(root):
    root = os.path.abspath(root); book = json.load(open(os.path.join(root, "book.json")))
    ctx = Ctx(root, book)
    for k in ("title", "subtitle", "description"): check_text(book.get(k, ""), k)
    kind = book["kind"]
    if kind in ("picture", "comic"): pages = build_fixed(ctx)
    elif kind == "webtoon": pages = build_webtoon(ctx)
    elif kind in ("prose", "gamebook"): pages = build_prose(ctx)
    elif kind == "activity": pages = build_activity(ctx)
    else: raise BookError(f"unknown kind {kind}")
    compose_cover(ctx, 1600, 2560).save(os.path.join(ctx.dist, "cover_1600x2560.png"))
    compose_cover(ctx, 630, 500, itch=True).save(os.path.join(ctx.dist, "itch_630x500.png"))
    texts = [p.get("text", "") or p.get("alt", "") for p in book.get("pages", [])] + [p for c in book.get("chapters", []) for p in c.get("paras", []) if isinstance(p, str)] + \
            [x.get("caption", "") + " " + x.get("say", "") + " " + x.get("speech", "") for e in book.get("episodes", []) for x in e["panels"]] + \
            [x.get("caption", "") or x.get("alt", "") for p in book.get("pages", []) for x in p.get("strip", {}).get("panels", [])]
    ctx.report.append("text: " + readability(texts))
    open(os.path.join(ctx.dist, "report.txt"), "w").write("\n".join(ctx.report) + "\n")
    print("\n".join(ctx.report)); return ctx


def check(root, outdir=None):
    """Render every PDF page to PNG contact sheets (for a human/AI look) and run epubcheck."""
    root = os.path.abspath(root); dist = os.path.join(root, "dist"); outdir = outdir or os.path.join(dist, "_check")
    os.makedirs(outdir, exist_ok=True); res = []
    for f in sorted(os.listdir(dist)):
        p = os.path.join(dist, f)
        if f.endswith(".pdf"):
            pre = os.path.join(outdir, f[:-4]); subprocess.run(["pdftoppm", "-r", "40", "-png", p, pre], check=True)
            pngs = sorted(x for x in os.listdir(outdir) if x.startswith(f[:-4] + "-") and x.endswith(".png"))
            ims = [Image.open(os.path.join(outdir, x)) for x in pngs]; tw = 360
            ims = [im.resize((tw, int(im.height * tw / im.width))) for im in ims]
            th = max(im.height for im in ims); cols = 4; rows = (len(ims) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * (tw + 10), rows * (th + 30)), "white"); d = ImageDraw.Draw(sheet)
            for i, im in enumerate(ims):
                x, y = (i % cols) * (tw + 10), (i // cols) * (th + 30); sheet.paste(im, (x, y + 24)); d.text((x + 4, y + 4), f"page {i+1}", fill="black")
            sp = os.path.join(outdir, f"sheet_{f[:-4]}.png"); sheet.save(sp); res.append(f"{f}: {len(ims)} pages -> {sp}")
            for x in pngs: os.remove(os.path.join(outdir, x))
        if f.endswith(".epub"):
            ec = shutil.which("epubcheck")
            if ec:
                r = subprocess.run([ec, p], capture_output=True, text=True)
                tail = [l for l in (r.stdout + r.stderr).splitlines() if l.strip() and ("ERROR" in l or "FATAL" in l or "WARNING" in l or "Messages" in l or "No errors" in l)]
                res.append(f"{f}: epubcheck " + ("VALID (no errors)" if r.returncode == 0 and not tail else f"rc={r.returncode}\n  " + "\n  ".join(tail[-12:])))
            else:
                res.append(f"{f}: epubcheck not installed (pip install epubcheck)")
    print("\n".join(res)); return res


def demo(out):
    """Self-test: makes simple art and builds one book of every kind."""
    out = os.path.abspath(out); art = os.path.join(out, "art"); os.makedirs(art, exist_ok=True)
    for i in range(1, 5):
        im = Image.new("RGB", (1600, 1200), (20 + i * 30, 30, 80)); d = ImageDraw.Draw(im)
        d.ellipse((600, 350, 1000, 750), fill=(255, 200, 90)); d.text((60, 60), f"art {i}", font=font("bold", 90), fill="white"); im.save(os.path.join(art, f"a{i}.png"))
    base = {"title": "Demo Book", "subtitle": "A test of every layout", "author": "Lanternfold Studio", "lang": "en",
            "cover": {"image": "../art/a1.png"}, "back": {"title": "The End", "paras": ["Thank you for reading."], "links": ["Play: https://example.com/?s=book-demo"]}}
    books = {
        "picture": {"page": {"w": 1600, "h": 1600}, "pages": [
            {"image": "../art/a2.png", "text": "One cold night, a little light woke up."},
            {"image": "../art/a3.png", "text": "It looked up at the big sky.", "box": "overlay-bottom"},
            {"image": "../art/a4.png", "text": "Then it smiled.", "box": "top"},
            {"box": "text", "text": "Lights are better when we share them."}]},
        "comic": {"page": {"w": 1500, "h": 2400}, "pages": [{"strip": {"title": "Pop!", "panels": [{"image": f"../art/a{k}.png", "caption": f"Panel {k}."} for k in range(1, 5)]}}]},
        "webtoon": {"episodes": [{"title": "Episode 1: The Train", "panels": [{"image": "../art/a2.png", "caption": "The last train comes at night."}, {"image": "../art/a3.png", "say": "Is someone there?"}]}]},
        "gamebook": {"chapters": [{"id": "1", "title": "1", "paras": ["You are on a train. It is dark."], "choices": [{"text": "Go left. Turn to 2.", "to": "2"}, {"text": "Go right. Turn to 3.", "to": "3"}]},
                                  {"id": "2", "title": "2", "image": "../art/a3.png", "paras": ["A light! You are safe."], "ending": "THE END (good ending)"},
                                  {"id": "3", "title": "3", "paras": ["The lights go out."], "ending": "THE END"}]},
        "activity": {"pages": [{"image": "../art/a2.png", "title": "Colour me!"}]},
    }
    for kind, extra in books.items():
        d = os.path.join(out, kind); os.makedirs(d, exist_ok=True)
        bj = dict(base, id=f"demo-{kind}", kind=kind, **extra); json.dump(bj, open(os.path.join(d, "book.json"), "w"), indent=1)
        print(f"== {kind}"); build(d); check(d)


if __name__ == "__main__":
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    cmd, arg = sys.argv[1], sys.argv[2]
    try:
        {"build": build, "check": check, "demo": demo}[cmd](arg)
    except BookError as e:
        print("BOOK ERROR:", e); sys.exit(2)
