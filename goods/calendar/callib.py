"""2027 calendar pack (X25) - shared layout code for all 3 IPs (Ranta, Plink, Rook & the Hush).
Every page is composed from SOURCE at export time (CONTENT_VERSIONING.md s1):
  - month art = the IP's canonical drawing code (through goods/cards/<ip>/make_cards.py scene helpers), rendered at the
    preset's scale (never upscaled bitmaps); background = the IP's procedural card background drawn at panel size
  - month grid = computed from Python's calendar module (any year: YEAR below), drawn at page size
  - words = font + layout box (auto-fit), simple English only (month / weekday names, IP name)
Print: home printers -> 8 mm white paper margin (nothing important within 10 mm of the edge), no bleed needed.
Layout (portrait A4 210x297 / US Letter 215.9x279.4): art panel on top (52 % of the content height, rounded corners),
month name + year, weekday band, 5 or 6 week rows with writing space. Week start: Sunday (US/JP) or Monday (EU) variants.
Cover = art panel with the year + a 12-month year-at-a-glance.
"""
import os, json, calendar as pycal
from PIL import Image, ImageDraw
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cards"))
import cardlib as CL

VERSION = "1.1.0"
YEAR = 2027
PRESETS = {
    "draft":    dict(dpi=120, k=0.4, out="masters/draft"),   # layout check only (git-ignored)
    "standard": dict(dpi=300, k=1.0, out="."),                # store PDFs (300 dpi)
    "max":      dict(dpi=600, k=2.0, out="masters/max"),     # 600 dpi PNG page masters, art re-drawn 2x (git-ignored)
}
PAPERS = {"A4": (210.0, 297.0), "Letter": (215.9, 279.4)}
MARGIN = 8.0                     # mm white paper margin
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
WD = {"sun": ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"], "mon": ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]}
GRID = (178, 178, 188); FAINT = (196, 196, 204); WHITE = (255, 255, 255)
px = CL.px

def weeks(year, month, start):
    c = pycal.Calendar(firstweekday=6 if start == "sun" else 0)
    return c.monthdatescalendar(year, month)            # list of weeks, 7 datetime.date each (incl. adjacent months)

def rounded_paste(page, img, x, y, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=r, fill=255)
    page.paste(img, (x, y), m)

def panel(S, art, pw, ph, dpi, art_frac=0.95, side=None):
    """IP background at panel size + art standing on the ground line (art height <= art_frac of the ground height)"""
    bg = S.bg(pw, ph, 0, dpi).convert("RGBA")
    gy = int(ph * S.STYLE.get("ground", 0.88))
    m = px(5, dpi)
    box_w = pw - 2 * m if side is None else int(pw * 0.62)
    a, _ = CL.fit_into(art, box_w, int((gy - m) * art_frac) if art_frac < 1 else gy - m)
    if side is None: ax = (pw - a.width) // 2
    elif side == "right": ax = pw - m - a.width - int(pw * 0.03)
    else: ax = m + int(pw * 0.03)
    ay = gy - a.height + int(ph * 0.012)              # feet a little into the floor line (same as the cards)
    bg.alpha_composite(a, (ax, ay))
    return bg.convert("RGB"), [ax, ay, ax + a.width, ay + a.height]

def label(text, fpath, size, fill, stroke=None, sw=0.0):
    return CL.text_block([text], fpath, size, fill, stroke or fill, sw_ratio=sw)

def month_page(S, art, month, start, paper, dpi, colour):
    W, H = px(PAPERS[paper][0], dpi), px(PAPERS[paper][1], dpi)
    page = Image.new("RGB", (W, H), WHITE); d = ImageDraw.Draw(page)
    m = px(MARGIN, dpi); cw = W - 2 * m; chh = H - 2 * m
    lay = dict(W=W, H=H, margin=m, month=month, start=start, paper=paper)
    ph = int(chh * (0.47 if paper == "A4" else 0.45))
    pimg, abox = panel(S, art, cw, ph, dpi)
    rounded_paste(page, pimg, m, m, px(4, dpi))
    lay["panel"] = [m, m, m + cw, m + ph]; lay["art"] = [abox[0] + m, abox[1] + m, abox[2] + m, abox[3] + m]
    # title row: month name (colour, ink stroke) left, year right
    y = m + ph + px(4, dpi)
    th = px(13, dpi)
    t, size = CL.fit_text([MONTHS[month - 1]], S.FONT, int(cw * 0.7), th, colour, S.INK, max_size=th * 1.3, sw_ratio=0.06)
    page.paste(t, (m + px(1, dpi), y + (th - t.height) // 2), t)
    yr = label(str(YEAR), S.FONT, th * 0.62, S.ACCENT)
    page.paste(yr, (W - m - yr.width - px(1, dpi), y + th - yr.height - (th - t.height) // 2), yr)
    lay["title"] = [m, y, m + t.width, y + th]; lay["title_px"] = size
    # weekday band
    y += th + px(3, dpi)
    bh = px(7, dpi); colw = cw / 7
    d.rounded_rectangle((m, y, W - m, y + bh), radius=px(1.5, dpi), fill=S.ACCENT)
    fw = CL.font(S.FONT, bh * 0.55)
    for i, n in enumerate(WD[start]):
        d.text((m + colw * (i + 0.5), y + bh / 2), n, font=fw, fill=WHITE, anchor="mm")
    y += bh
    # week rows
    wk = weeks(YEAR, month, start)
    bottom = H - m - px(5, dpi)                       # 5 mm footer line
    rh = (bottom - y) / len(wk)
    lw = max(1, px(0.3, dpi))
    fn = CL.font(S.FONT, min(rh * 0.22, px(5.2, dpi))); fs = CL.font(S.FONT, min(rh * 0.16, px(3.6, dpi)))
    pad = px(1.6, dpi)
    weekend_cols = (0, 6) if start == "sun" else (5, 6)
    for r, week in enumerate(wk):
        for c, day in enumerate(week):
            x0, y0 = m + colw * c, y + rh * r
            if day.month == month:
                col = S.ACCENT if c == (0 if start == "sun" else 6) else S.INK
                d.text((x0 + pad, y0 + pad), str(day.day), font=fn, fill=col, anchor="la")
            else:
                d.text((x0 + pad, y0 + pad), str(day.day), font=fs, fill=FAINT, anchor="la")
    for r in range(len(wk) + 1):
        yy = int(y + rh * r); d.line((m, yy, W - m, yy), fill=GRID, width=lw)
    for c in range(8):
        xx = int(m + colw * c); d.line((xx, y, xx, bottom), fill=GRID, width=lw)
    lay["grid"] = [m, int(y), W - m, int(bottom)]; lay["cell_mm"] = [round(colw * 25.4 / dpi, 1), round(rh * 25.4 / dpi, 1)]
    lay["rows"] = len(wk); lay["day_px"] = fn.size
    footer(page, f"{S.NAME}  {YEAR} calendar  v{VERSION}", dpi, S.FONT, m)
    return page, lay

def footer(page, txt, dpi, fpath, m):
    d = ImageDraw.Draw(page)
    d.text((page.width / 2, page.height - m - px(1.5, dpi)), txt, font=CL.font(fpath, px(2.6, dpi)), fill=(150, 150, 158), anchor="ms")

def mini_month(d, x, y, w, h, month, start, S, dpi):
    """one small month of the year-at-a-glance (name + weekday initials + day numbers)"""
    fh = CL.font(S.FONT, h * 0.13); fd = CL.font(S.FONT, h * 0.085)
    d.text((x + w / 2, y), MONTHS[month - 1], font=fh, fill=S.INK, anchor="mt")
    cw = w / 7; y0 = y + h * 0.2
    for i, n in enumerate(WD[start]):
        d.text((x + cw * (i + .5), y0), n[0], font=fd, fill=S.ACCENT, anchor="mt")
    rh = (h * 0.78) / 6
    for r, week in enumerate(weeks(YEAR, month, start)):
        for c, day in enumerate(week):
            if day.month != month: continue
            d.text((x + cw * (c + .5), y0 + rh * (r + 1)), str(day.day), font=fd, fill=S.INK, anchor="mt")

def cover_page(S, art, start, paper, dpi):
    W, H = px(PAPERS[paper][0], dpi), px(PAPERS[paper][1], dpi)
    page = Image.new("RGB", (W, H), WHITE); d = ImageDraw.Draw(page)
    m = px(MARGIN, dpi); cw = W - 2 * m; chh = H - 2 * m
    ph = int(chh * 0.58)
    pimg, abox = panel(S, art, cw, ph, dpi, art_frac=0.92, side="right")
    # year + name on the panel, left (big, IP lettering style: fill + ink stroke + halo like the cards)
    tw = int(cw * 0.40)
    yt, ys = CL.fit_text([str(YEAR)], S.FONT, tw, int(ph * 0.30), S.STYLE["fill"], S.INK, max_size=ph * 0.3, halo=S.STYLE.get("halo"), sw_ratio=S.STYLE.get("sw", 0.11))
    nt, ns = CL.fit_text([S.NAME], S.FONT, tw, int(ph * 0.12), WHITE, S.INK, max_size=ph * 0.1, halo=None, sw_ratio=0.12)
    gy = int(ph * S.STYLE.get("ground", 0.88))
    bx = px(7, dpi); by = int(gy * 0.5 - (yt.height + nt.height + px(3, dpi)) / 2)
    pimg = pimg.convert("RGBA"); pimg.alpha_composite(yt, (bx + (tw - yt.width) // 2, by)); pimg.alpha_composite(nt, (bx + (tw - nt.width) // 2, by + yt.height + px(3, dpi)))
    rounded_paste(page, pimg.convert("RGB"), m, m, px(4, dpi))
    lay = dict(W=W, H=H, margin=m, month=0, start=start, paper=paper, panel=[m, m, m + cw, m + ph],
               art=[abox[0] + m, abox[1] + m, abox[2] + m, abox[3] + m],
               title=[m + bx, m + by, m + bx + tw, m + by + yt.height + nt.height], title_px=ys)
    # year at a glance: 4 x 3 mini months
    y = m + ph + px(6, dpi); bottom = H - m - px(6, dpi)
    gw, gh = cw / 4, (bottom - y) / 3
    for i in range(12):
        mini_month(d, m + gw * (i % 4) + px(2, dpi), y + gh * (i // 4), gw - px(4, dpi), gh - px(2, dpi), i + 1, start, S, dpi)
    lay["grid"] = [m, y, W - m, bottom]
    footer(page, f"{S.NAME}  {YEAR} calendar  v{VERSION}  -  print at 100 % (no scaling), portrait", dpi, S.FONT, m)
    return page, lay

# ------------------------------------------------------------------ one IP, one preset
def build_ip(S, here, preset="standard"):
    """S = the IP's calendar spec (ID, NAME, FONT, INK, ACCENT, STYLE, bg, COVER, MONTH_ART[12])"""
    P = PRESETS[preset]; dpi, k = P["dpi"], P["k"]
    out = os.path.normpath(os.path.join(here, P["out"]))
    log = dict(ip=S.ID, version=VERSION, year=YEAR, preset=preset, dpi=dpi, pages=[], files=[])
    arts = [CL.trim(S.COVER["art"](k))] + [CL.trim(mo["art"](k)) for mo in S.MONTH_ART]
    variants = {"draft": [("A4", "sun")], "max": [("A4", "sun"), ("Letter", "sun")]}.get(preset, [("A4", "sun"), ("A4", "mon"), ("Letter", "sun"), ("Letter", "mon")])   # max: Monday pages differ only in the grid
    first = {}
    for paper, start in variants:
        pages = []
        pg, lay = cover_page(S, arts[0], start, paper, dpi); pages.append(pg); log["pages"].append(lay)
        for mi, mo in enumerate(S.MONTH_ART, 1):
            pg, lay = month_page(S, arts[mi], mi, start, paper, dpi, mo["colour"]); lay["scene"] = mo["scene"]
            pages.append(pg); log["pages"].append(lay)
        if preset == "max":
            for i, p in enumerate(pages):
                fn = f"pages/{paper}_{start}/{i:02d}_{'cover' if i == 0 else MONTHS[i - 1].lower()}.png"
                CL.save_png(p, os.path.join(out, fn), dpi); log["files"].append(fn)
        else:
            fn = f"print/{S.ID}_calendar_{YEAR}_{paper}_{start}.pdf"
            save_pdf(pages, os.path.join(out, fn), dpi); log["files"].append(fn)
        first[(paper, start)] = pages
    os.makedirs(os.path.join(here, "source"), exist_ok=True)
    with open(os.path.join(here, "source", f"build_log_{preset}.json"), "w") as f: json.dump(log, f, indent=1)
    if preset != "max":
        check_sheet(here, out, S, first, preset)
    return log

def save_pdf(pages, path, dpi):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pages[0].save(path, "PDF", resolution=dpi, save_all=True, append_images=pages[1:], quality=90)

def check_sheet(here, out, S, first, preset):
    key = ("A4", "sun"); pages = first[key]
    tw = 360
    ths = [p.resize((tw, int(p.height * tw / p.width)), Image.LANCZOS) for p in pages]
    cols = 7; rows = (len(ths) + cols - 1) // cols + 1
    th_h = ths[0].height
    extra = []
    for k2 in (("A4", "mon"), ("Letter", "sun")):
        if k2 in first:
            p = first[k2][1]; extra.append((f"{k2[0]} {k2[1]}-start", p.resize((tw, int(p.height * tw / p.width)), Image.LANCZOS)))
    Wd = 20 + cols * (tw + 20); Hd = 80 + rows * (th_h + 50)
    sh = Image.new("RGB", (Wd, Hd), (226, 226, 232)); d = ImageDraw.Draw(sh)
    d.text((20, 20), f"{S.NAME} {YEAR} calendar v{VERSION} ({preset}) - A4 Sunday start: cover + 12 months | other variants", font=CL.font(S.FONT, 30), fill=(40, 40, 50))
    allp = [("cover" if i == 0 else MONTHS[i - 1], t) for i, t in enumerate(ths)] + extra
    for i, (name, t) in enumerate(allp):
        x = 20 + (i % cols) * (tw + 20); y = 80 + (i // cols) * (th_h + 50)
        sh.paste(t, (x, y)); d.rectangle((x - 1, y - 1, x + t.width, y + t.height), outline=(160, 160, 170))
        d.text((x, y + t.height + 8), name, font=CL.font(S.FONT, 22), fill=(60, 60, 70))
    name = "contact_sheet.jpg" if preset == "standard" else f"contact_sheet_{preset}.jpg"
    sh.save(os.path.join(here if preset == "standard" else out, name), quality=88)
