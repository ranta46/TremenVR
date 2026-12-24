"""Printable cards (X24) - shared layout code for all 3 IPs (Ranta, Plink, Gloamrun).
Every page is composed from SOURCE at export time (CONTENT_VERSIONING.md s1):
  - character + props art = the IP's canonical drawing code, rendered at the preset's scale (never upscaled bitmaps)
  - backgrounds = procedural (vector-like) drawing at page size
  - words = font + layout box (auto-fit), simple English only (each IP's check_english)
Sizes (mm, trim; bleed 3 mm, US sizes 1/8 in):
  postcard A6 148x105 (EU/JP)  |  postcard 4x6 in 152.4x101.6 (US)
  folded greeting card 5x7 in (127x178 panel, 254x178 spread) printed on A4 or US Letter landscape, side fold
  gift tags 46x86 mm, 12 per A4 / Letter sheet (cut lines, hole mark)
Print sheets carry crop marks outside the bleed; duplex = flip on short edge (folded cards) / long edge (postcards).
"""
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

VERSION = "1.0.0"
PRESETS = {
    "draft":    dict(dpi=150, k=0.45, out="masters/draft"),   # layout check only (git-ignored)
    "standard": dict(dpi=300, k=1.0,  out="."),                # store files (300 dpi) = lossless standard masters
    "max":      dict(dpi=600, k=2.0,  out="masters/max"),     # 600 dpi masters (art re-drawn 2x, never upsampled)
}
INCH = 25.4
SIZES = {   # name: (trim w mm, trim h mm, bleed mm)
    "postcard_A6":  (148.0, 105.0, 3.0),
    "postcard_4x6": (152.4, 101.6, 3.175),
    "card_5x7":     (127.0, 177.8, 3.175),     # one panel of the folded card (front)
    "tag":          (46.0, 86.0, 0.0),
}
PAPERS = {"A4": (210.0, 297.0), "Letter": (215.9, 279.4)}
GREY = (150, 150, 158)

def px(v_mm, dpi): return int(round(v_mm * dpi / INCH))

def page(size, dpi):
    w, h, b = SIZES[size]
    return px(w + 2 * b, dpi), px(h + 2 * b, dpi), px(b, dpi)

# ------------------------------------------------------------------ helpers
def trim(img, pad=0):
    bb = img.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if not bb: return img
    return img.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(img.width, bb[2] + pad), min(img.height, bb[3] + pad)))

def fit_into(img, w, h):
    s = min(w / img.width, h / img.height)
    return img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS), s

def font(path, size, index=0): return ImageFont.truetype(path, max(6, int(size)), index=index)

def text_block(lines, fpath, size, fill, stroke, sw_ratio=0.11, spacing=1.08, halo=None):
    """lines -> transparent RGBA, centred lines, fill + ink stroke (+ optional outer halo for dark backgrounds)"""
    f = font(fpath, size); sw = max(2, int(size * sw_ratio))
    hw = int(size * 0.07) if halo else 0
    pad = sw + hw + 4
    boxes = [f.getbbox(t, stroke_width=sw) for t in lines]
    lw = [b[2] - b[0] for b in boxes]; lh = int(size * spacing)
    W = max(lw) + 2 * pad; H = lh * (len(lines) - 1) + (boxes[-1][3] - boxes[0][1]) + 2 * pad
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    y0 = pad - boxes[0][1]
    for i, t in enumerate(lines):
        x = (W - lw[i]) / 2 - boxes[i][0]
        if halo: d.text((x, y0 + i * lh), t, font=f, fill=halo + (255,), stroke_width=sw + hw, stroke_fill=halo + (255,))
        d.text((x, y0 + i * lh), t, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    return trim(img)

def fit_text(lines, fpath, box_w, box_h, fill, stroke, max_size, **kw):
    """largest size (<= max_size) whose block fits the box"""
    lo, hi = 8, int(max_size)
    best = text_block(lines, fpath, lo, fill, stroke, **kw)
    while lo <= hi:
        mid = (lo + hi) // 2
        b = text_block(lines, fpath, mid, fill, stroke, **kw)
        if b.width <= box_w and b.height <= box_h: best, lo = b, mid + 1
        else: hi = mid - 1
    return best, lo - 1

# ------------------------------------------------------------------ fronts
def compose_front(W, H, bleed, bg, art, lines, style, orient, side="right", dpi=300):
    """bg(W, H, bleed, dpi) -> RGB page; art = trimmed RGBA (feet/props on its bottom edge);
    style = dict(font, fill, stroke, halo, ground) ; ground = fraction of trim height (from top) where feet stand.
    Returns (RGB image, layout dict with boxes for qa)."""
    page_img = bg(W, H, bleed, dpi).convert("RGBA")
    safe = bleed + px(5, dpi)                                   # 5 mm inside the trim = safe zone
    th = H - 2 * bleed
    gy = int(bleed + th * style.get("ground", 0.9))
    lay = {"W": W, "H": H, "bleed": bleed, "safe": safe}
    if orient == "land":
        sw = W - 2 * safe
        ab = (safe + int(sw * 0.40), safe, W - safe, gy) if side == "right" else (safe, safe, safe + int(sw * 0.60), gy)
        tb = (safe, safe, safe + int(sw * 0.42), gy) if side == "right" else (safe + int(sw * 0.58), safe, W - safe, gy)
    else:
        sh = gy - safe
        tb = (safe, safe, W - safe, safe + int(sh * 0.26))
        ab = (safe, safe + int(sh * 0.27), W - safe, gy)
    a, _ = fit_into(art, ab[2] - ab[0], ab[3] - ab[1])
    ax = (ab[0] + ab[2] - a.width) // 2; ay = ab[3] - a.height
    page_img.alpha_composite(a, (ax, ay))
    lay["art"] = [ax, ay, ax + a.width, ay + a.height]
    if lines:
        t, size = fit_text(lines, style["font"], tb[2] - tb[0], tb[3] - tb[1], style["fill"], style["stroke"],
                           max_size=style.get("max_text", 0.16) * th, halo=style.get("halo"), sw_ratio=style.get("sw", 0.11))
        tx = (tb[0] + tb[2] - t.width) // 2; ty = (tb[1] + tb[3] - t.height) // 2
        page_img.alpha_composite(t, (tx, ty))
        lay["text"] = [tx, ty, tx + t.width, ty + t.height]; lay["text_px"] = size
    return page_img.convert("RGB"), lay

# ------------------------------------------------------------------ postcard back
def postcard_back(size, dpi, icon, name, accent, fpath, ink=(60, 50, 70)):
    W, H, b = page(size, dpi)
    img = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    s = lambda v: px(v, dpi)
    x0, y0, x1, y1 = b, b, W - b, H - b
    d.rectangle((0, 0, W, s(2.2) + b), fill=accent)                          # thin colour band top (bleeds)
    mid = (x0 + x1) // 2
    d.line((mid, y0 + s(14), mid, y1 - s(12)), fill=GREY, width=max(1, s(0.35)))
    # stamp box
    sw_, sh_ = s(22), s(26)
    d.rectangle((x1 - s(8) - sw_, y0 + s(9), x1 - s(8), y0 + s(9) + sh_), outline=GREY, width=max(1, s(0.3)))
    f = font(fpath, s(2.6)); d.text((x1 - s(8) - sw_ / 2, y0 + s(9) + sh_ / 2), "STAMP", font=f, fill=GREY, anchor="mm")
    # address lines
    for i in range(4):
        y = y0 + s(48) + i * s(11.5)
        d.line((mid + s(7), y, x1 - s(8), y), fill=GREY, width=max(1, s(0.3)))
    # POSTCARD + credit + small character
    f2 = font(fpath, s(4.2)); d.text((x0 + s(8), y0 + s(9)), "POSTCARD", font=f2, fill=accent, anchor="lt")
    ic, _ = fit_into(icon, s(22), s(22))
    img.paste(ic, (x0 + s(8), y1 - s(8) - ic.height), ic)
    f3 = font(fpath, s(2.8))
    d.text((x0 + s(8) + ic.width + s(3), y1 - s(14)), name, font=font(fpath, s(3.6)), fill=ink, anchor="ls")
    d.text((x0 + s(8) + ic.width + s(3), y1 - s(9)), "(c) Lanternfold Studio", font=f3, fill=GREY, anchor="ls")
    return img

# ------------------------------------------------------------------ print sheets
def crop_marks(d, box, dpi, gap_mm=1.0, len_mm=5.0, bleed_px=0, width=None):
    """box = trim rectangle on the sheet; marks start outside the bleed"""
    x0, y0, x1, y1 = box; g = bleed_px + px(gap_mm, dpi); L = px(len_mm, dpi); w = width or max(1, px(0.2, dpi))
    for x in (x0, x1):
        for y, sgn in ((y0, -1), (y1, 1)):
            d.line((x, y + sgn * g, x, y + sgn * (g + L)), fill=(0, 0, 0), width=w)
    for y in (y0, y1):
        for x, sgn in ((x0, -1), (x1, 1)):
            d.line((x + sgn * g, y, x + sgn * (g + L), y), fill=(0, 0, 0), width=w)

def sheet(paper, dpi, landscape=False):
    w, h = PAPERS[paper]
    if landscape: w, h = h, w
    return Image.new("RGB", (px(w, dpi), px(h, dpi)), (255, 255, 255))

def footer(img, txt, dpi, fpath):
    d = ImageDraw.Draw(img)
    d.text((img.width / 2, img.height - px(6, dpi)), txt, font=font(fpath, px(2.6, dpi)), fill=GREY, anchor="mb")

def postcard_pages(fronts, back, size, paper, dpi, fpath, title):
    """2 postcards per page (stacked), front page then back page (duplex: flip on long edge)."""
    pages, boxes = [], []
    W, H, b = page(size, dpi)
    for i in range(0, len(fronts), 2):
        pair = fronts[i:i + 2]
        for kind in ("front", "back"):
            sh = sheet(paper, dpi); d = ImageDraw.Draw(sh)
            gap = px(14, dpi); tot = 2 * H + gap
            y = (sh.height - tot) // 2; x = (sh.width - W) // 2
            for j, fr in enumerate(pair):
                im = fr if kind == "front" else back
                sh.paste(im, (x, y + j * (H + gap)))
                trimbox = (x + b, y + j * (H + gap) + b, x + W - b, y + j * (H + gap) + H - b)
                crop_marks(d, trimbox, dpi, bleed_px=b); boxes.append(trimbox)
            footer(sh, f"{title} - {kind} - print at 100 % (actual size), duplex flip on long edge - cut on the marks", dpi, fpath)
            pages.append(sh)
    return pages, boxes

def folded_pages(front, back_panel, inside, paper, dpi, fpath, title):
    """5x7 in side-fold card on A4/Letter landscape. Page 1 outside: back panel | front. Page 2 inside: blank | message.
    Duplex: flip on short edge (inside message lands behind the back panel = right page of the open card)."""
    W, H, b = page("card_5x7", dpi)
    pw = W - 2 * b                                     # panel trim width
    spread_w, spread_h = 2 * pw + 2 * b, H
    out = []
    for kind in ("outside", "inside"):
        sh = sheet(paper, dpi, landscape=True); d = ImageDraw.Draw(sh)
        x = (sh.width - spread_w) // 2; y = (sh.height - spread_h) // 2
        if kind == "outside":
            sh.paste(back_panel.crop((0, 0, pw + b, H)), (x, y))           # left half incl. left bleed
            sh.paste(front.crop((b, 0, W, H)), (x + pw + b, y))             # right half incl. right bleed
        else:
            sh.paste(inside, (x, y))
        trimbox = (x + b, y + b, x + spread_w - b, y + spread_h - b)
        crop_marks(d, trimbox, dpi, bleed_px=b)
        fx = x + b + pw                                                      # fold line marks (dashed, outside the art)
        for yy in (y - px(9, dpi), y + spread_h + px(2, dpi)):
            for k in range(0, px(7, dpi), px(1.6, dpi)):
                d.line((fx, yy + k, fx, yy + k + px(0.8, dpi)), fill=(0, 0, 0), width=max(1, px(0.2, dpi)))
        footer(sh, f"{title} - {kind} - print at 100 %, duplex flip on SHORT edge - cut on the marks, fold on the dashed mark", dpi, fpath)
        out.append(sh)
    return out, (W, H, b, pw)

def save_pdf(pages, path, dpi):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pages[0].save(path, "PDF", resolution=dpi, save_all=True, append_images=pages[1:], quality=92)

def save_png(img, path, dpi):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, dpi=(dpi, dpi), optimize=True)

# ------------------------------------------------------------------ folded-card panels, tags
def back_panel(dpi, icon, name, fpath, ink, accent):
    W, H, b = page("card_5x7", dpi)
    img = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    ic, _ = fit_into(icon, px(26, dpi), px(26, dpi))
    cx = W // 2; y = H - b - px(40, dpi)
    img.paste(ic, (cx - ic.width // 2, y - ic.height), ic)
    d.text((cx, y + px(6, dpi)), name, font=font(fpath, px(4.2, dpi)), fill=ink, anchor="mt")
    d.text((cx, y + px(13, dpi)), "(c) Lanternfold Studio", font=font(fpath, px(2.8, dpi)), fill=GREY, anchor="mt")
    d.rectangle((0, H - b - px(3, dpi), W, H), fill=accent)
    return img

def inside_spread(dpi, lines, fpath, ink, accent, icon):
    W, H, b = page("card_5x7", dpi); pw = W - 2 * b
    img = Image.new("RGB", (2 * pw + 2 * b, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    x0 = b + pw                                                  # right panel
    t, _ = fit_text(lines, fpath, pw - px(24, dpi), px(34, dpi), accent, ink, max_size=px(9, dpi), sw_ratio=0.0)
    img.paste(t, (x0 + (pw - t.width) // 2, b + px(26, dpi)), t)
    for i in range(3):
        yy = b + px(84, dpi) + i * px(13, dpi)
        d.line((x0 + px(14, dpi), yy, x0 + pw - px(14, dpi), yy), fill=(205, 205, 212), width=max(1, px(0.3, dpi)))
    ic, _ = fit_into(icon, px(20, dpi), px(20, dpi))
    img.paste(ic, (x0 + pw - px(12, dpi) - ic.width, b + H - 2 * b - px(10, dpi) - ic.height), ic)
    return img

def tag(dpi, art, bg, fpath, ink):
    w, h = px(46, dpi), px(86, dpi)
    img = bg(w, int(h * 0.62), 0, dpi).convert("RGBA")
    a, _ = fit_into(art, int(w * 0.84), int(img.height * 0.70))
    img.alpha_composite(a, ((w - a.width) // 2, img.height - a.height - px(3, dpi)))
    full = Image.new("RGB", (w, h), (255, 255, 255)); full.paste(img.convert("RGB"), (0, 0))
    d = ImageDraw.Draw(full)
    r = px(2.6, dpi); cx, cy = w // 2, px(7, dpi)
    d.ellipse((cx - r - px(1.2, dpi), cy - r - px(1.2, dpi), cx + r + px(1.2, dpi), cy + r + px(1.2, dpi)), fill=(255, 255, 255))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GREY, width=max(1, px(0.3, dpi)))
    f = font(fpath, px(4.2, dpi))
    for i, word in enumerate(("To:", "From:")):
        yy = int(h * 0.62) + px(10, dpi) + i * px(12, dpi)
        d.text((px(4, dpi), yy), word, font=f, fill=ink, anchor="ls")
        d.line((px(4, dpi) + f.getlength(word) + px(1.5, dpi), yy, w - px(4, dpi), yy), fill=(190, 190, 198), width=max(1, px(0.3, dpi)))
    return full

def tag_sheet(tags, paper, dpi, fpath, title):
    sh = sheet(paper, dpi); d = ImageDraw.Draw(sh)
    w, h = tags[0].size; g = px(4, dpi); cols, rows = 4, 3
    x0 = (sh.width - (cols * w + (cols - 1) * g)) // 2; y0 = (sh.height - (rows * h + (rows - 1) * g)) // 2
    boxes = []
    for i in range(cols * rows):
        x = x0 + (i % cols) * (w + g); y = y0 + (i // cols) * (h + g)
        mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=px(4, dpi), fill=255)
        sh.paste(tags[i % len(tags)], (x, y), mask)
        d.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius=px(4, dpi), outline=GREY, width=max(1, px(0.25, dpi)))
        boxes.append((x, y, x + w, y + h))
    footer(sh, f"{title} - gift tags 46 x 86 mm - print at 100 %, cut on the grey lines, punch the circle", dpi, fpath)
    return sh, boxes

# ------------------------------------------------------------------ one IP, one preset
def build_ip(S, here, preset="standard"):
    """S = the IP's spec module (NAME, FONT, CARDS, bg, STYLE, icon, ACCENT, INK)."""
    P = PRESETS[preset]; dpi, k = P["dpi"], P["k"]
    out = os.path.normpath(os.path.join(here, P["out"]))
    log = dict(ip=S.ID, version=VERSION, preset=preset, dpi=dpi, cards=[], files=[])
    icon = trim(S.icon(k))
    fronts = {"postcard_A6": [], "postcard_4x6": [], "card_5x7": []}
    for c in S.CARDS:
        art = trim(c["art"](k))
        entry = dict(id=c["id"], words=c["lines"], inside=c["inside"], layouts={})
        for size in fronts:
            W, H, b = page(size, dpi)
            orient = "port" if size == "card_5x7" else "land"
            img, lay = compose_front(W, H, b, S.bg, art, c["lines"], {**S.STYLE, **c.get("style", {})}, orient, c.get("side", "right"), dpi)
            if preset != "max": fronts[size].append(img)    # max = 600 dpi PNG masters only (print PDFs come from standard)
            entry["layouts"][size] = lay
            sub = "folded" if size == "card_5x7" else "postcards"
            fn = f"{sub}/{c['id']}_{size.replace('postcard_', '').replace('card_', '')}.png"
            save_png(img, os.path.join(out, fn), dpi); log["files"].append(fn)
        log["cards"].append(entry)
    backs = {}
    for size in ("postcard_A6", "postcard_4x6"):
        backs[size] = postcard_back(size, dpi, icon, S.NAME, S.ACCENT, S.FONT, S.INK)
        fn = f"postcards/back_{size.replace('postcard_', '')}.png"; save_png(backs[size], os.path.join(out, fn), dpi); log["files"].append(fn)
    bp = back_panel(dpi, icon, S.NAME, S.FONT, S.INK, S.ACCENT)
    if preset == "max":
        save_png(bp, os.path.join(out, "folded/back_panel_5x7.png"), dpi); log["files"].append("folded/back_panel_5x7.png")
        os.makedirs(os.path.join(here, "source"), exist_ok=True)
        with open(os.path.join(here, "source", f"build_log_{preset}.json"), "w") as f: json.dump(log, f, indent=1)
        return log
    # print PDFs
    sheets = {}
    for paper, size in (("A4", "postcard_A6"), ("Letter", "postcard_4x6")):
        pages, boxes = postcard_pages(fronts[size], backs[size], size, paper, dpi, S.FONT, f"{S.NAME} postcards v{VERSION}")
        fn = f"print/{S.ID}_postcards_{paper}.pdf"; save_pdf(pages, os.path.join(out, fn), dpi); log["files"].append(fn)
        sheets[fn] = pages[0]
    for paper in ("A4", "Letter"):
        allp = []
        for i, c in enumerate(S.CARDS):
            ins = inside_spread(dpi, c["inside"], S.FONT, S.INK, S.ACCENT, icon)
            pg, geo = folded_pages(fronts["card_5x7"][i], bp, ins, paper, dpi, S.FONT, f"{S.NAME} card {i + 1} v{VERSION}")
            allp += pg
            if paper == "A4" and i == 0: sheets["folded_outside"], sheets["folded_inside"] = pg
        fn = f"print/{S.ID}_greeting_cards_{paper}.pdf"; save_pdf(allp, os.path.join(out, fn), dpi); log["files"].append(fn)
    tags = [tag(dpi, trim(a(k)), S.bg, S.FONT, S.INK) for a in S.TAG_ARTS]
    for paper in ("A4", "Letter"):
        sh, _ = tag_sheet(tags, paper, dpi, S.FONT, f"{S.NAME} v{VERSION}")
        fn = f"print/{S.ID}_gift_tags_{paper}.pdf"; save_pdf([sh], os.path.join(out, fn), dpi); log["files"].append(fn)
        if paper == "A4": sheets["tags"] = sh
    os.makedirs(os.path.join(here, "source"), exist_ok=True)
    with open(os.path.join(here, "source", f"build_log_{preset}.json"), "w") as f: json.dump(log, f, indent=1)
    if preset != "max":
        check_sheet(here, out, S, fronts, backs, bp, sheets, preset)
    return log

def check_sheet(here, out, S, fronts, backs, bp, sheets, preset):
    """visual check: 8 postcards A6 + back + 4x6 row + 8 folded fronts + folded outside/inside + tag sheet"""
    tw = 520
    def th(im, w=tw): r = w / im.width; return im.resize((w, int(im.height * r)), Image.LANCZOS)
    rows = []
    pc = [th(i) for i in fronts["postcard_A6"]] + [th(backs["postcard_A6"])]
    rows.append(("Postcards A6 (148 x 105 mm + bleed) + back", pc))
    rows.append(("Postcards 4x6 in (US) + back", [th(i) for i in fronts["postcard_4x6"][:4]] + [th(backs["postcard_4x6"])]))
    rows.append(("Folded card fronts 5 x 7 in", [th(i, 300) for i in fronts["card_5x7"]]))
    rows.append(("Print sheets (A4): postcards | folded card outside | inside | gift tags",
                 [th(sheets[k], 420) for k in sheets if k.endswith("A4.pdf")] + [th(sheets["folded_outside"], 600), th(sheets["folded_inside"], 600), th(sheets["tags"], 420)]))
    W = 40 + 5 * (tw + 20)
    lays = []
    for title, ims in rows:
        x, y, rh, pos = 20, 0, 0, []
        for im in ims:
            if x + im.width > W - 20: x = 20; y += rh + 20; rh = 0
            pos.append((x, y)); x += im.width + 20; rh = max(rh, im.height)
        lays.append((title, ims, pos, y + rh))
    H = 90 + sum(60 + h + 30 for *_, h in lays)
    sheet_img = Image.new("RGB", (W, H), (236, 236, 240)); d = ImageDraw.Draw(sheet_img)
    d.text((20, 24), f"{S.NAME} printable cards v{VERSION} ({preset}) - check", font=font(S.FONT, 38), fill=(40, 40, 50))
    y = 90
    for title, ims, pos, h in lays:
        d.text((20, y), title, font=font(S.FONT, 26), fill=(70, 70, 80)); y += 50
        for im, (x, yy) in zip(ims, pos):
            sheet_img.paste(im, (x, y + yy)); d.rectangle((x - 1, y + yy - 1, x + im.width, y + yy + im.height), outline=(180, 180, 190))
        y += h + 40
    name = "contact_sheet.jpg" if preset == "standard" else f"contact_sheet_{preset}.jpg"
    sheet_img.save(os.path.join(out if preset != "standard" else here, name), quality=88)
