#!/usr/bin/env python3
"""gloam-F1 "The Last Train Field Guide" - lore book (format F) for Gloamrun (Rook & the Hush).

Every page is designed here (header, title, framed film stills, Rook's notes, fact files, sketches) and saved as
art/p/pNN.png (1400x2000). build_book.py then builds the PDF + fixed-layout EPUB ("picture" kind, box "none",
page "alt" = all text on the page for EPUB alt + readability report).
Stills = frames of the rendered Gloamrun 3D films (ranta-videos/gloamrun/films, ffmpeg, no Blender, no redraw),
cropped clear of the burned-in hook (top) and subtitle bar. Sketch pages (the Long Back, the rule
diagram, the ticket) are simple drawings: no film shows those yet (BOOK STILL REQUEST in TheHush RUNBOOK_3D.md).
3D book stills rendered on the PC for this book live in art/stills/ (kesmoor p6, morning p8; v1.3.0).
Canon: TheHush/film_kit/CANON.md (2026-12-24). Text: simple English, ASCII. Overflow = error (never ships broken).

  python3 books/gloam-F1/art/make_art.py [--videos /path/to/ranta-videos]
"""
import json, os, subprocess, sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FONTS = os.path.join(ROOT, "..", "tools", "fonts")
VID = sys.argv[sys.argv.index("--videos") + 1] if "--videos" in sys.argv else os.path.join(ROOT, "..", "..", "..", "ranta-videos")
FR = os.path.join(HERE, "frames"); OUT = os.path.join(HERE, "p"); os.makedirs(FR, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H, M = 1400, 2000, 110
INK = (18, 22, 40); PAPER = (239, 232, 218); BRASS = (212, 168, 90); CREAM = (255, 226, 170); CARD = (244, 234, 210); DARK = (42, 34, 54)
SIGNAL = (222, 58, 46); GREEN = (150, 225, 200)


def fnt(name, s): return ImageFont.truetype(os.path.join(FONTS, name), int(s))
BODY = lambda s: fnt("Poppins-Medium.ttf", s)
BOLD = lambda s: fnt("Poppins-Bold.ttf", s)
COMIC = lambda s: fnt("ComicRelief-Bold.ttf", s)
DISP = lambda s: fnt("Anton-Regular.ttf", s)


class Overflow(Exception):
    pass


def grade_morning(im):
    """Warm dawn grade for the flat-lit 'morning' render: soft-light a rose-to-gold sky gradient over it (our own render, no redraw)."""
    from PIL import ImageChops
    w, h = im.size; g = Image.new("RGB", (1, h))
    top, mid, low = (236, 150, 120), (255, 196, 110), (200, 170, 110)
    for y in range(h):
        t = y / (h - 1)
        a, b, u = (top, mid, t / .62) if t < .62 else (mid, low, (t - .62) / .38)
        g.putpixel((0, y), tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3)))
    g = g.resize((w, h)); return Image.blend(im, ImageChops.soft_light(im, g), .7)


def frame(film, t):
    if isinstance(film, str):   # 3D book still rendered on the PC (BOOK STILL REQUEST) -> art/stills/<name>.png, committed
        im = Image.open(os.path.join(HERE, "stills", f"{film}.png")).convert("RGB")
        return grade_morning(im) if film == "morning" else im
    p = os.path.join(FR, f"f{film}_{t}.png")
    if not os.path.exists(p):
        src = os.path.join(VID, "gloamrun", "films", f"gloamrun_film{film}_9x16.mp4")
        subprocess.run(["nice", "ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")


def still(spec, w, h):
    """spec = (film, t, x0, y0, x1, y1[, fx, fy]) -> cover-fit crop of that region into w x h."""
    film, t, x0, y0, x1, y1 = spec[:6]; fx, fy = (spec[6], spec[7]) if len(spec) > 6 else (.5, .5)
    im = frame(film, t).crop((x0, y0, x1, y1)); sw, sh = im.size
    r = max(w / sw, h / sh); nw, nh = int(sw * r + .999), int(sh * r + .999)
    im = im.resize((nw, nh), Image.LANCZOS); x = int((nw - w) * fx); y = int((nh - h) * fy)
    return im.crop((x, y, x + w, y + h))


def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            if cur and d.textlength(cur + " " + w, font=f) > maxw: out.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        out.append(cur)
    return out


def background():
    im = Image.new("RGB", (W, H), INK); px = im.load(); rnd = random.Random(7)
    lay = Image.new("L", (W // 4, H // 4)); lp = lay.load()
    for y in range(H // 4):
        for x in range(W // 4):
            dx, dy = (x - W / 8) / (W / 8), (y - H / 8) / (H / 8)
            lp[x, y] = int(max(0, min(255, 255 * (1 - 0.55 * (dx * dx + dy * dy) ** 0.8))) * 0.9 + rnd.random() * 25)
    lay = lay.resize((W, H), Image.BICUBIC)
    hi = Image.new("RGB", (W, H), (34, 40, 66)); im = Image.composite(hi, im, lay)
    d = ImageDraw.Draw(im)
    d.rectangle((44, 44, W - 44, H - 44), outline=BRASS, width=4); d.rectangle((56, 56, W - 56, H - 56), outline=BRASS + (0,), width=1)
    for (cx, cy) in [(44, 44), (W - 44, 44), (44, H - 44), (W - 44, H - 44)]:
        d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=BRASS)
    return im


def spaced(d, xy, text, f, fill, sp=4):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + sp
    return x


class Page:
    def __init__(self, n, label, title, grow=0):
        self.grow = grow; self.im = background(); self.d = ImageDraw.Draw(self.im); self.n = n; self.alt = [title]; self.y = 92
        spaced(self.d, (M, self.y), label.upper(), BOLD(27), BRASS, 5)
        self.y += 52
        f = DISP(100)
        while self.d.textlength(title, font=f) > W - 2 * M: f = DISP(f.size - 4)
        self.d.text((M + 3, self.y + 4), title, font=f, fill=(6, 6, 14)); self.d.text((M, self.y), title, font=f, fill=CREAM)
        self.y += int(f.size * 1.32)
        self.d.line((M, self.y, M + 170, self.y), fill=BRASS, width=5); self.y += 44
        num = str(n); fn = BOLD(30); tw = self.d.textlength(num, font=fn)
        self.d.text(((W - tw) / 2, H - 112), num, font=fn, fill=BRASS)

    def room(self, h):
        if self.y + h > H - 130: raise Overflow(f"page {self.n}: content runs off the page by {self.y + h - (H - 130)} px")

    def gap(self, g=34): self.y += g

    def framed(self, img, x, y):
        w, h = img.size
        sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 36, w + 30, h + 36), fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); base = self.im.convert("RGBA"); base.alpha_composite(sh, (x - 30, y - 30)); self.im = base.convert("RGB")
        self.im.paste(img, (x, y)); self.d = ImageDraw.Draw(self.im)
        self.d.rectangle((x - 8, y - 8, x + w + 8, y + h + 8), outline=BRASS, width=6)
        self.d.rectangle((x - 1, y - 1, x + w, y + h), outline=(20, 16, 30), width=2)

    def take(self, h):
        h += self.grow; self.grow = 0; return h

    def photo(self, spec, h, cap=None):
        h = self.take(h); w = W - 2 * M; self.room(h + (60 if cap else 0)); self.framed(still(spec, w, h), M, self.y); self.y += h + 14
        if cap: self.caption(cap)
        self.gap()

    def photos2(self, a, b, h, caps=(None, None)):
        h = self.take(h); w = (W - 2 * M - 40) // 2; self.room(h + (60 if any(caps) else 0))
        self.framed(still(a, w, h), M, self.y); self.framed(still(b, w, h), M + w + 40, self.y); y0 = self.y + h + 14
        for i, c in enumerate(caps):
            if c:
                f = fnt("Poppins-Italic.ttf", 30); self.d.text((M + i * (w + 40), y0 + 6), c, font=f, fill=(196, 190, 210)); self.alt.append(c)
        self.y = y0 + (50 if any(caps) else 0); self.gap()

    def caption(self, c):
        f = fnt("Poppins-Italic.ttf", 30); self.d.text((M, self.y + 6), c, font=f, fill=(196, 190, 210)); self.y += 50; self.alt.append(c)

    def text(self, t, size=42, color=PAPER):
        f = BODY(size); lh = int(size * 1.42); paras = [wrap(self.d, q, f, W - 2 * M) for q in t.split("\n")]
        self.room(sum(len(q) for q in paras) * lh + (len(paras) - 1) * lh // 3)
        for k, q in enumerate(paras):
            if k: self.y += lh // 3
            for l in q: self.d.text((M, self.y), l, font=f, fill=color); self.y += lh
        self.alt.append(t.replace("\n", " ")); self.gap(26)

    def note(self, t, who="ROOK'S NOTE"):
        f = COMIC(46); lh = int(46 * 1.3); pad = 40; lines = wrap(self.d, t, f, W - 2 * M - 2 * pad - 20)
        h = 64 + len(lines) * lh + pad; self.room(h)
        x0, y0, x1, y1 = M + 10, self.y, W - M - 10, self.y + h
        sh = Image.new("RGBA", (W, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, 16, x1 + 6, h + 16), 22, fill=(0, 0, 0, 140))
        sh = sh.filter(ImageFilter.GaussianBlur(10)); base = self.im.convert("RGBA"); base.alpha_composite(sh, (0, y0 - 4)); self.im = base.convert("RGB"); self.d = ImageDraw.Draw(self.im)
        self.d.rounded_rectangle((x0, y0, x1, y1), 22, fill=CARD, outline=BRASS, width=4)
        self.d.ellipse((x0 + pad - 4, y0 + 26, x0 + pad + 22, y0 + 52), fill=SIGNAL, outline=(90, 90, 100), width=3)
        spaced(self.d, (x0 + pad + 36, y0 + 24), who, BOLD(26), (150, 110, 50), 4)
        y = y0 + 70
        for l in lines: self.d.text((x0 + pad + 10, y), l, font=f, fill=DARK); y += lh
        self.y = y1 + 40; self.alt.append(t)

    def facts(self, rows, kw=330):
        fk, fv = BOLD(33), BODY(39); lh = int(39 * 1.36); vw = W - 2 * M - kw
        need = sum(max(1, len(wrap(self.d, v, fv, vw))) * lh + 22 for _, v in rows); self.room(need)
        for k, v in rows:
            vl = wrap(self.d, v, fv, vw)
            self.d.text((M, self.y + 5), k.upper(), font=fk, fill=BRASS)
            for i, l in enumerate(vl): self.d.text((M + kw, self.y + i * lh), l, font=fv, fill=PAPER)
            self.y += len(vl) * lh + 8
            for x in range(M, W - M, 18): self.d.line((x, self.y, x + 8, self.y), fill=(90, 88, 120), width=2)
            self.y += 14; self.alt.append(f"{k}: {v}.")
        self.gap(20)

    def items(self, rows, marks=None, size=40, sub=None):
        f = BODY(size); lh = int(size * 1.36); tx = M + (160 if marks and max(len(m) for m in marks) > 4 else 92); tw = W - M - tx
        need = sum(len(wrap(self.d, r, f, tw)) * lh + 22 for r in rows); self.room(need)
        for i, r in enumerate(rows):
            m = marks[i] if marks else str(i + 1)
            if len(m) <= 2:
                self.d.ellipse((M, self.y + 2, M + 62, self.y + 64), fill=BRASS)
                fm = BOLD(34); mw = self.d.textlength(m, font=fm); self.d.text((M + 31 - mw / 2, self.y + 8), m, font=fm, fill=INK)
            else:
                fm = BOLD(26); self.d.text((M, self.y + 10), m, font=fm, fill=GREEN if m == "TRUE" else SIGNAL)
            ls = wrap(self.d, r, f, tw)
            for j, l in enumerate(ls): self.d.text((tx, self.y + j * lh + 6), l, font=f, fill=PAPER)
            self.y += max(70, len(ls) * lh) + 22; self.alt.append(r)
        self.gap(10)

    def pairs(self, rows):
        fp, fm = COMIC(46), BODY(36); tw = W - 2 * M - 60
        need = sum(64 + len(wrap(self.d, m, fm, tw)) * 50 + 28 for _, m in rows); self.room(need)
        for p, m in rows:
            self.d.text((M, self.y), p, font=fp, fill=CREAM); self.y += 64
            for l in wrap(self.d, m, fm, tw): self.d.text((M + 60, self.y), l, font=fm, fill=(214, 208, 226)); self.y += 50
            self.y += 28; self.alt.append(f"{p} {m}")

    def sketch(self, fn, h, alt):
        h = self.take(h); w = W - 2 * M; self.room(h); img = fn(w, h); self.framed(img, M, self.y); self.y += h + 14
        self.alt.append(alt); self.gap()

    def toc(self, rows):
        fa, fb = BOLD(44), BODY(34)
        self.room(len(rows) * 132)
        for name, sub, pg in rows:
            self.d.text((M, self.y), name, font=fa, fill=CREAM); tw = self.d.textlength(pg, font=fa)
            self.d.text((W - M - tw, self.y), pg, font=fa, fill=BRASS)
            x = M + self.d.textlength(name, font=fa) + 20
            while x < W - M - tw - 30: self.d.ellipse((x, self.y + 40, x + 6, self.y + 46), fill=(110, 104, 140)); x += 22
            self.d.text((M, self.y + 62), sub, font=fb, fill=(196, 190, 210)); self.y += 132; self.alt.append(f"{name}, page {pg}: {sub}.")

    def left(self): return H - 130 - self.y

    def save(self):
        self.im.save(os.path.join(OUT, f"p{self.n:02d}.png")); return " ".join(self.alt)


# ------------------------------------------------------------------ sketches (no characters but the Long Back silhouette)
def sky(w, h, top, bottom, stars=140, seed=3):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h; d.line((0, y, w, y), fill=tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))
    rnd = random.Random(seed)
    for _ in range(stars):
        x, y, r = rnd.random() * w, rnd.random() * h * 0.7, rnd.choice([1, 1, 2, 2, 3])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 232, 255))
    return im


def hills(d, w, h, base, amp, col, seed):
    rnd = random.Random(seed); pts = [(0, h)]; ph = rnd.random() * 6
    for x in range(0, w + 20, 20): pts.append((x, base - amp * (0.6 * math.sin(x / w * 5 + ph) + 0.4 * math.sin(x / w * 13 + ph * 2))))
    pts.append((w, h)); d.polygon(pts, fill=col)


def little_train(d, x, y, s, lit=(255, 214, 140)):
    d.rectangle((x, y - 30 * s, x + 60 * s, y), fill=(120, 30, 34)); d.rectangle((x + 40 * s, y - 52 * s, x + 56 * s, y - 30 * s), fill=(120, 30, 34))
    d.ellipse((x + 52 * s, y - 24 * s, x + 64 * s, y - 12 * s), fill=lit)
    for k in range(3):
        cx = x - (k + 1) * 78 * s; d.rectangle((cx, y - 34 * s, cx + 70 * s, y), fill=(40, 52, 96))
        for j in range(3): d.rectangle((cx + 8 * s + j * 21 * s, y - 26 * s, cx + 22 * s + j * 21 * s, y - 14 * s), fill=lit)
    d.line((x - 260 * s, y + 2, x + 80 * s, y + 2), fill=(30, 26, 40), width=max(2, int(3 * s)))


def sk_longback(w, h):
    S = 2; W2, H2 = w * S, h * S; im = sky(W2, H2, (10, 14, 34), (40, 52, 92), 260); d = ImageDraw.Draw(im)
    glow = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    cx, cy, L, T = W2 * 0.52, H2 * 0.36, W2 * 0.62, H2 * 0.2   # whale body (left = head)
    body = [(cx - L / 2 + L * k / 60, cy + T / 2 * math.sin(math.pi * k / 60) ** 0.8) for k in range(61)]
    top = [(cx - L / 2 + L * k / 60, cy - T / 2 * math.sin(math.pi * k / 60) ** 0.6 * (1 - 0.25 * k / 60)) for k in range(60, -1, -1)]
    col = (52, 64, 104)
    d.polygon(body + top, fill=col)
    tx = cx + L / 2 - 10; d.polygon([(tx, cy), (tx + W2 * 0.09, cy - H2 * 0.11), (tx + W2 * 0.06, cy), (tx + W2 * 0.09, cy + H2 * 0.09)], fill=col)
    d.polygon([(cx - L * 0.1, cy + T * 0.3), (cx - L * 0.02, cy + T * 0.85), (cx + L * 0.04, cy + T * 0.32)], fill=col)   # fin
    d.ellipse((cx - L * 0.4 - 7 * S, cy - T * 0.08 - 7 * S, cx - L * 0.4 + 7 * S, cy - T * 0.08 + 7 * S), fill=(200, 210, 240))   # eye
    for k in range(9):   # glowing blue spots on its back
        px_ = cx - L * 0.3 + L * 0.075 * k; py_ = cy - T / 2 * math.sin(math.pi * (px_ - cx + L / 2) / L) ** 0.6 * (1 - 0.25 * (px_ - cx + L / 2) / L) + T * 0.16
        r = (9 + (k % 3) * 4) * S
        g.ellipse((px_ - r * 3, py_ - r * 3, px_ + r * 3, py_ + r * 3), fill=(90, 170, 255, 70)); d.ellipse((px_ - r, py_ - r, px_ + r, py_ + r), fill=(150, 215, 255))
    glow = glow.filter(ImageFilter.GaussianBlur(18)); base = im.convert("RGBA"); base.alpha_composite(glow); im = base.convert("RGB"); d = ImageDraw.Draw(im)
    hills(d, W2, H2, H2 * 0.8, H2 * 0.06, (22, 28, 50), 4); hills(d, W2, H2, H2 * 0.9, H2 * 0.03, (14, 16, 30), 9)
    little_train(d, W2 * 0.62, H2 * 0.9, 1.4 * S)
    return im.resize((w, h), Image.LANCZOS)


def sk_morning(w, h):
    S = 2; W2, H2 = w * S, h * S; im = sky(W2, H2, (34, 40, 86), (250, 170, 110), 40, 5); d = ImageDraw.Draw(im)
    glow = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); g = ImageDraw.Draw(glow); sx, sy, r = W2 * 0.5, H2 * 0.74, H2 * 0.2
    for k in range(14):
        a = math.pi + math.pi * (k + 0.5) / 14; g.polygon([(sx, sy), (sx + math.cos(a - .05) * W2, sy + math.sin(a - .05) * W2), (sx + math.cos(a + .05) * W2, sy + math.sin(a + .05) * W2)], fill=(255, 230, 170, 40))
    g.ellipse((sx - r * 1.6, sy - r * 1.6, sx + r * 1.6, sy + r * 1.6), fill=(255, 220, 150, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(10)); base = im.convert("RGBA"); base.alpha_composite(glow); im = base.convert("RGB"); d = ImageDraw.Draw(im)
    d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 236, 170))
    hills(d, W2, H2, H2 * 0.76, H2 * 0.05, (70, 56, 90), 2); hills(d, W2, H2, H2 * 0.88, H2 * 0.04, (40, 30, 56), 6)
    little_train(d, W2 * 0.3, H2 * 0.9, 1.3 * S, (255, 236, 190))
    return im.resize((w, h), Image.LANCZOS)


def lamp(d, cx, cy, s, on):
    d.rectangle((cx - 6 * s, cy - 70 * s, cx + 6 * s, cy - 50 * s), fill=(120, 110, 90))
    d.polygon([(cx - 36 * s, cy - 50 * s), (cx + 36 * s, cy - 50 * s), (cx + 28 * s, cy + 40 * s), (cx - 28 * s, cy + 40 * s)], fill=(255, 214, 120) if on else (40, 40, 56), outline=BRASS, width=int(5 * s))
    d.rectangle((cx - 40 * s, cy + 40 * s, cx + 40 * s, cy + 54 * s), fill=BRASS)
    if on: d.ellipse((cx - 14 * s, cy - 20 * s, cx + 14 * s, cy + 14 * s), fill=(255, 250, 220))


def sk_rule(w, h):
    S = 2; W2, H2 = w * S, h * S; im = Image.new("RGB", (W2, H2), (24, 28, 50)); d = ImageDraw.Draw(im)
    cw = (W2 - 60 * S) // 2
    for i, on in enumerate([True, False]):
        x0 = i * (cw + 60 * S); bg = (60, 58, 70) if on else (12, 12, 22)
        d.rounded_rectangle((x0, 0, x0 + cw, H2 - 1), 30 * S, fill=bg, outline=BRASS, width=4 * S)
        if on:
            gl = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((x0 + cw / 2 - 200 * S, H2 * 0.34 - 200 * S, x0 + cw / 2 + 200 * S, H2 * 0.34 + 200 * S), fill=(255, 210, 120, 90))
            gl = gl.filter(ImageFilter.GaussianBlur(40)); base = im.convert("RGBA"); base.alpha_composite(gl); im = base.convert("RGB"); d = ImageDraw.Draw(im)
        lamp(d, x0 + cw / 2, H2 * 0.34, 1.5 * S, on)
        f = BOLD(46 * S); t = "LAMP ON" if on else "LAMP OFF"; tw = d.textlength(t, font=f)
        d.text((x0 + (cw - tw) / 2, H2 * 0.6), t, font=f, fill=CREAM)
        f2 = BODY(32 * S); lines = ["It stays still.", "But it sees you."] if on else ["You can hide.", "But it takes a step."]
        for j, l in enumerate(lines):
            tw = d.textlength(l, font=f2); d.text((x0 + (cw - tw) / 2, H2 * 0.73 + j * 46 * S), l, font=f2, fill=PAPER)
    return im.resize((w, h), Image.LANCZOS)


def sk_ticket(w, h):
    S = 2; W2, H2 = w * S, h * S; im = Image.new("RGB", (W2, H2), (24, 28, 50)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 30 * S, 30 * S, W2 - 30 * S, H2 - 30 * S; stub = x1 - 300 * S
    d.rounded_rectangle((x0, y0, x1, y1), 30 * S, fill=CARD, outline=BRASS, width=6 * S)
    for y in range(y0 + 30 * S, y1 - 20 * S, 34 * S): d.ellipse((stub - 8 * S, y, stub + 8 * S, y + 16 * S), fill=(24, 28, 50))
    d.text((x0 + 50 * S, y0 + 40 * S), "THE LAST TRAIN", font=DISP(80 * S), fill=(120, 30, 34))
    d.text((x0 + 52 * S, y0 + 150 * S), "ONE RIDE - FROM LIGHT TO LIGHT", font=BOLD(30 * S), fill=(150, 110, 50))
    rows = ["Passenger:", "From:", "To:  the next light", "Steps I counted:"]
    for i, r in enumerate(rows):
        y = y0 + 240 * S + i * 92 * S; d.text((x0 + 50 * S, y), r, font=BODY(38 * S), fill=DARK)
        tx = x0 + 50 * S + d.textlength(r, font=BODY(38 * S)) + 20 * S
        if "next" not in r: d.line((tx, y + 50 * S, stub - 50 * S, y + 50 * S), fill=DARK, width=3 * S)
    d.text((x0 + 50 * S, y1 - 90 * S), "Hold the bar.  - R.", font=COMIC(40 * S), fill=DARK)
    cx = (stub + x1) / 2
    for i, l in enumerate(["NIGHT", "No."]):
        f = BOLD(34 * S); tw = d.textlength(l, font=f); d.text((cx - tw / 2, y0 + 70 * S + i * 230 * S), l, font=f, fill=(150, 110, 50))
        d.line((cx - 90 * S, y0 + 200 * S + i * 230 * S, cx + 90 * S, y0 + 200 * S + i * 230 * S), fill=DARK, width=3 * S)
    lamp(d, cx, y1 - 150 * S, 1.0 * S, True)
    return im.resize((w, h), Image.LANCZOS)


# ------------------------------------------------------------------ the book (script = the text below)
# Stills: (film, t, x0, y0, x1, y1[, focus x, focus y]) in 1080x1920 film frames.
ROOK_FRONT = (29, 24, 0, 420, 1080, 1375, .5, .3)
ROOK_DOOR = (53, 2, 0, 520, 1080, 1920, .2, .3)
ROOK_KEY = (37, 11, 0, 420, 1080, 1380, .3, .5)
ROOK_KEY2 = (50, 21, 0, 420, 1080, 1380, .5, .6)
ROOK_SIDE = (34, 12, 0, 420, 1080, 1380, .5, .3)
ROOK_TURN = (50, 19, 0, 420, 1080, 1380, .5, .15)
ROOK_HUSH = (44, 22, 0, 420, 1080, 1375, .5, .85)
TOWN_HUSH = (42, 20, 0, 430, 1080, 1380, .5, .5)
TOWN = (42, 4, 0, 430, 1080, 1380, .5, .5)
KESMOOR = ("kesmoor", 0, 0, 0, 1080, 1440, .5, .5)      # 3D book still (PC, 2027-01-01)
MORNING = ("morning", 0, 0, 210, 1080, 1130, .5, .5)    # 3D book still (PC, 2027-01-01): Rook in flight + the train
CAR = (46, 2, 0, 420, 1080, 1375, .5, .5)
HILL_TRAIN = (30, 4, 0, 420, 1080, 1920, .5, .55)
HUSH_FACE = (34, 0, 0, 420, 1080, 1920, .5, .25)
HUSH_SMOKE = (30, 4, 250, 640, 850, 1400, .5, .5)
HUSH_EYE3 = (37, 0, 250, 420, 1080, 1375, .5, .2)
LIGHTS_OUT = (37, 0, 0, 420, 1080, 1375, .5, .7)
WINDOW = (43, 2, 0, 420, 1080, 1375, .5, .5)
TUNNEL = (52, 12, 0, 420, 1080, 1375, .5, .5)
DOOR_EYE = (53, 22, 0, 420, 1080, 1370, .5, .5)
ROOK_DOOR2 = (53, 21, 0, 420, 1080, 1380, .5, .25)
ROOK_HEAD = (34, 12, 0, 470, 1080, 1060, .5, .4)
WINDOW2 = (44, 4, 0, 420, 1080, 1920, .5, .45)
BRIDGE = (34, 6, 0, 420, 1080, 1375, .5, .5)


def build_pages(grows=None):
    alts = []; P = []

    def page(label, title):
        g = min(380, max(0, grows[len(P)] - 20)) if grows else 0
        p = Page(len(P) + 1, label, title, g); P.append(p); return p

    p = page("Welcome", "Read This First")
    p.photo(ROOK_FRONT, 760)
    p.text("Hello, passenger. I am Rook. I am the conductor of the last train.\n"
           "This is my field guide. It holds all I know about Gloamrun, about my train, and about the Hush.\n"
           "Read it in the light. Keep it close.")
    p.note("No time to lose. Hold the bar. Here we go!")

    p = page("Contents", "In This Guide")
    TOC = p  # filled after all pages exist

    p = page("Part 1 - The Land", "Gloamrun")
    p.photo(TOWN_HUSH, 700)
    p.text("Gloamrun is a land of very long nights. Morning comes, but not often. Most of the time, there are only lights: lamps, windows and a few warm towns.\n"
           "The night here has a face. We call it the Hush. When the Hush comes, every light goes out and every sound stops.")
    p.note("So we keep our light moving. A moving light does not go out.")
    part = {"1": p.n}

    p = page("Part 1 - The Land", "The Last Train")
    p.photo(CAR, 640)
    p.text("One train still runs. It goes from light to light, and it takes people home. You are on it right now.")
    p.facts([("Name", "The Last Train"), ("Conductor", "Rook"), ("Runs", "From one light to the next"),
             ("Never", "Stops on a bridge"), ("Best seat", "Not by the window")])
    p.note("Tickets, please! You have yours? Good.")

    p = page("Part 1 - The Land", "How a Night Goes")
    p.photo(HILL_TRAIN, 560)
    p.items(["The bell rings. We leave the light.", "Something is wrong. A lamp goes out. A hill opens its eyes.",
             "It comes. Far, then near, then far, then right above us.", "Rook has an idea. He always has one.",
             "Dark. Quiet. \"...Don't move.\"", "We get out. Full steam!", "Rook says one last thing. And we ride on."], size=38)

    p = page("Part 1 - The Land", "Towns of Light")
    p.photos2(KESMOOR, TOWN, 700, ("Kesmoor, before the first night", "The first night"))
    p.text("Some towns still have their lights on. The train stops there, and people get on and off.\n"
           "Kesmoor was a town of steep roofs, with a station and a bell tower. On the first night, the Hush came to Kesmoor. "
           "Its lights went out, and the town was gone.")
    p.note("Every town is lit tonight. Let's keep it that way.")

    p = page("Field Sketch", "The Long Back")
    p.sketch(sk_longback, 760, "A sketch: a great whale swims across the night sky. Blue spots glow on its back. Far below, the last train runs.")
    p.text("Look up on a clear night. Sometimes a great whale swims across the sky. Blue spots glow on its back.\n"
           "This is the Long Back. It is Rook's old friend.")
    p.note("Old friend! Down here!")

    p = page("Part 1 - The Land", "The First Morning")
    p.photo(MORNING, 960)
    p.text("Once, the night broke. For the first time in nine years, the sun came up over Gloamrun.\n"
           "In the sun, the Hush sank down and was gone. And in that light, Rook flew for the first time. He can only fly in the light. "
           "At night, he walks.\nNow it is night again.")

    p = page("Part 2 - Rook", "Rook")
    part["2"] = p.n
    p.photo(ROOK_DOOR, 700)
    p.facts([("Job", "Conductor of the last train"), ("Made of", "Brass and clockwork. He is a crow."),
             ("He is", "Fast, brave and funny"), ("Right eye", "A red signal lamp"), ("Left eye", "White, with a black dot"),
             ("On his back", "A key that never stops"), ("Can fly", "Only in the light"),
             ("Wants", "To find the other trains still out in the dark")], kw=300)

    p = page("Part 2 - Rook", "Look Closely")
    p.photos2(ROOK_SIDE, ROOK_KEY, 700, ("Front: coat, tie, buttons.", "Back: the key."))
    p.items(["A blue cap with a red band and a gold badge.", "A blue coat, a white shirt and a red tie. Six gold buttons.",
             "A dark steel beak.", "A gold key on his back. It is always turning."],
            marks=["1", "2", "3", "4"], size=38)

    p = page("Part 2 - Rook", "The Honest Key")
    p.photo(ROOK_KEY2, 640)
    p.text("The key on Rook's back is always turning. When he is scared, it turns faster, and it ticks faster.\n"
           "Rook may say he is not scared. The key tells the truth.")
    p.note("\"Hmph. Too slow.\"   TIK. TIK. TIK.\n(A wing on the key.)   \"...Not a word.\"")

    p = page("Part 2 - Rook", "What Rook Believes")
    p.photo(ROOK_TURN, 520)
    p.items(["Passengers first. Never leave anyone in the dark.",
             "A moving light does not go out. To stop is the most dangerous thing.",
             "When you are scared, make a joke. A laugh is a kind of brave. But never laugh at someone who is afraid.",
             "Do not hate the Hush. Fear it, respect it, and run. Never try to beat it."], size=38)

    p = page("Part 2 - Rook", "Rook's Words")
    p.photo(ROOK_HEAD, 420)
    p.pairs([("\"Hold the bar.\"", "Hold on. Stay safe. He says it the most."),
             ("\"Full steam!\"", "Go fast. Now!"),
             ("\"...Don't move.\"", "A whisper. It is very close. Be still."),
             ("\"It will be back.\"", "Rook never lies, even when the truth is hard."),
             ("\"Hmph. Too slow.\"", "He is brave. (His key says he is scared, too.)")])
    p.note("When I whisper \"...Don't move.\" you answer with one word: STILL.")

    p = page("Part 3 - The Hush", "The Hush")
    part["3"] = p.n
    p.photo(HUSH_FACE, 760)
    p.facts([("What", "The face of the night"), ("Size", "As big as a hill. Or bigger."), ("Talks", "Never"),
             ("Sound", "None. Only its step."), ("Its finger", "Always at its mouth. Shh."), ("Can fly", "No")], kw=300)

    p = page("Part 3 - The Hush", "Look Closely")
    p.photos2(HUSH_EYE3, HUSH_SMOKE, 640, ("The face.", "The smoke."))
    p.items(["A white mask, like bone.", "Two slanted eye holes, with pale green eyes. And a small third eye up top.",
             "One long finger, always at its mouth.", "A body of black smoke with a green edge. Many small eyes look out of it."],
            marks=["1", "2", "3", "4"], size=38)

    p = page("Part 3 - The Hush", "The One Rule")
    p.photo(WINDOW, 520, "\"It only moves when I blink.\"")
    p.text("The Hush does not move in the light while you watch it. It moves only when the lamp blinks. One blink, one step.")
    p.sketch(sk_rule, 520, "Lamp on: it stays still, but it sees you. Lamp off: you can hide, but it takes a step.")

    p = page("Part 3 - The Hush", "When It Comes")
    p.photo(LIGHTS_OUT, 700)
    p.text("First, the lamps at the edge of town go out. Then the next ones. Then the music stops. The Hush eats sound.\n"
           "Then it is so quiet that you can hear only one thing. Its step. THUMP.")
    p.note("Lights out? Not one sound.")

    p = page("Part 3 - The Hush", "True or Not True?")
    p.photo(TUNNEL, 520, "Too big for our tunnel.")
    p.items(["It can't fly.", "It can't be beaten. You can only run, or be smart.", "It never gives up. It always comes back.",
             "It does not get angry when you get away.", "It remembers faces.", "In the morning sun, it sinks down.",
             "\"It is just a hill.\" ...Look again."],
            marks=["TRUE"] * 6 + ["NOT TRUE"], size=38)

    p = page("Part 4 - Survive", "Get Home in 7 Steps")
    part["4"] = p.n
    p.photo(BRIDGE, 420)
    p.items(["Keep your lamp on, and keep your eyes on it.", "Count its steps.", "Hold the bar.", "Never stop on a bridge.",
             "Find a small tunnel. It is too big to follow.", "When it is close, don't move. Not one sound.",
             "Never leave anyone in the dark."], size=38)
    p.note("Seven steps. Did you get seven?")

    p = page("Part 4 - Survive", "Night One: Notes")
    p.photo(DOOR_EYE, 560)
    p.text("On Night One, the Hush looked in at our window. Rook found the rule. His eye kept blinking, so you watched it for him. "
           "We ran into a small tunnel, and its face hit the stone. THUMP.\n"
           "We got away. But at the last door, one pale eye looked in.")
    p.note("...Tomorrow. It knows our door.")
    p.text("Read the full night in Gloamrun: Night One (webtoon).", size=34, color=(196, 190, 210))

    p = page("Part 5 - Clues", "Nobody Knows Yet")
    part["5"] = p.n
    p.photo((29, 10, 0, 420, 1080, 1375, .5, .4), 560)
    p.items(["Where did the Hush come from?", "Why does it eat light and sound?", "Who made Rook? What if his key stops?",
             "Are there other trains, with other conductors?", "Is there something the Hush can't cross?",
             "Who are you? And why does the Hush know your face?"], marks=["?"] * 6, size=38)
    p.note("I don't know yet. I won't make it up. But I will find out.")

    p = page("Part 5 - Clues", "Your Ticket")
    p.sketch(sk_ticket, 820, "A ticket for the last train, to fill in: passenger, from, to the next light, steps I counted. Hold the bar. R.")
    p.text("Fill in your ticket. Write your name, and where you got on. Count its steps on your next ride.\n"
           "Keep the ticket in this book. Rook checks tickets every night.")
    p.note("Thank you for riding. Hold the bar.")

    TOC.toc([("Part 1: The Land", "Gloamrun, the train, Kesmoor, the Long Back", str(part["1"])),
             ("Part 2: Rook", "The conductor, his key, his words", str(part["2"])),
             ("Part 3: The Hush", "The face of the night and its one rule", str(part["3"])),
             ("Part 4: Survive", "Seven steps, and notes on Night One", str(part["4"])),
             ("Part 5: Clues", "What nobody knows yet, and your ticket", str(part["5"]))])
    TOC.gap(20)
    TOC.photo(ROOK_DOOR2, 560)
    if grows is None: return build_pages([p.left() for p in P])
    for p in P:
        if p.grow: raise Overflow(f"page {p.n}: nothing took the extra height")
    return [p.save() for p in P]


def cover():
    """Prebaked 1600x2560 cover in the guide's style + a clean itch image (builder adds the title)."""
    Wc, Hc = 1600, 2560; im = Image.new("RGB", (Wc, Hc), (16, 22, 44)); d = ImageDraw.Draw(im)
    for y in range(Hc): d.line((0, y, Wc, y), fill=(int(16 + 14 * y / Hc), int(22 + 12 * y / Hc), int(44 + 24 * y / Hc)))
    d.rectangle((50, 175, Wc - 50, Hc - 175), outline=BRASS, width=6); d.rectangle((70, 195, Wc - 70, Hc - 195), outline=BRASS, width=2)  # inside the 0.7 page crop
    spaced(d, (130, 250), "GLOAMRUN  -  A LORE BOOK", BOLD(40), BRASS, 7)
    f = DISP(210)
    for i, l in enumerate(["THE LAST TRAIN", "FIELD GUIDE"]):
        ff = f
        while d.textlength(l, font=ff) > Wc - 260: ff = DISP(ff.size - 4)
        d.text((133, 320 + i * 240 + 6), l, font=ff, fill=(4, 4, 12)); d.text((130, 320 + i * 240), l, font=ff, fill=CREAM)
    d.text((132, 830), "Rook, the Hush, and how to get home", font=BODY(52), fill=PAPER)
    ph = still(WINDOW2, 1340, 1220); x, y = 130, 940
    d.rectangle((x - 12, y - 12, x + 1340 + 12, y + 1220 + 12), fill=BRASS); im.paste(ph, (x, y))
    d.rectangle((x - 2, y - 2, x + 1342, y + 1222), outline=(20, 16, 30), width=3)
    d.ellipse((Wc / 2 - 12, 2210 - 12, Wc / 2 + 12, 2210 + 12), fill=SIGNAL)
    a = "Lanternfold Studio"; fa = BOLD(46); tw = d.textlength(a, font=fa); d.text(((Wc - tw) / 2, 2250), a, font=fa, fill=BRASS)
    im.save(os.path.join(HERE, "cover.jpg"), quality=92)
    still(TOWN_HUSH, 1260, 1000).save(os.path.join(HERE, "itch.jpg"), quality=92)


if __name__ == "__main__":
    alts = build_pages(); cover()
    pages = [{"image": f"art/p/p{i:02d}.png", "box": "none", "alt": a} for i, a in enumerate(alts, 1)]
    book = {"id": "gloam-F1", "kind": "picture", "title": "The Last Train Field Guide",
            "subtitle": "Rook, the Hush, and how to get home",
            "author": "Lanternfold Studio", "lang": "en", "version": "1.3.0",
            "description": "A field guide to Gloamrun, the land of very long nights: Rook the brass conductor, the Hush, "
                           "its one rule, the last train, and the clues nobody has solved yet.",
            "page": {"w": W, "h": H}, "spreads": False,
            "cover": {"image": "art/cover.jpg", "prebaked": True, "itch_image": "art/itch_series.jpg", "itch_prebaked": True, "title_color": "#ffe2aa"},
            "back": {"title": "Thank you for riding!",
                     "paras": ["Rook and the Hush star in Gloamrun, a free game and a film series by Lanternfold Studio.",
                               "Count its steps. Then come and play."],
                     "links": ["Play: ranta46.github.io/TheHush/?s=book-gloam-F1"]},
            "pages": pages}
    json.dump(book, open(os.path.join(ROOT, "book.json"), "w"), indent=1)
    print(f"{len(pages)} pages written")
