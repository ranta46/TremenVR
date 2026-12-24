"""Shared POD helpers (X3): die-cut white borders, smooth cut lines, sheet packing, print-ready saving, check sheets.
All sizes in px at DPI (300). Cut lines are separate PNGs (magenta 100 %, 1 mm wide) so any printer template can take them.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

DPI = 300
MM = DPI / 25.4                      # px per mm
CUT = (236, 0, 140)                  # magenta cut line
PAPER = (255, 251, 242)              # warm white behind see-through glass on prints
FONT_BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"

def mm(v): return int(round(v * MM))

# ---------------------------------------------------------------- v1.1.0: presets
VERSION = "1.1.0"
PRESETS = {
    "draft":    dict(dpi=150, tee=False, masters=None),   # quick layout check only (check_pod_draft.jpg), no store files touched
    "standard": dict(dpi=300, tee=True,  masters=None),   # store files (300 dpi) in the IP folder = the lossless standard masters
    "max":      dict(dpi=600, tee=False, masters="max"),  # masters/max/: die-cut stickers + A5 sheet at up to 600 dpi (native source res cap)
}
def set_dpi(d):
    global DPI, MM
    DPI = d; MM = DPI / 25.4

def trim(img, pad=0):
    bb = img.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    img = img.crop(bb)
    if pad:
        out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0)); out.alpha_composite(img, (pad, pad)); img = out
    return img

def scale_to(img, w=None, h=None):
    k = min((w or 1e9) / img.width, (h or 1e9) / img.height)
    return img.convert("RGBa").resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS).convert("RGBA")

def smooth_mask(alpha, offset, smooth=None, single=True, thr=100):
    """binary mask = alpha grown by `offset` px, concave notches closed (smooth cut path). single=True: grow the closing
    radius until every part (words, hearts, sparkles) is joined into ONE piece (a die-cut sticker / acrylic is one piece)."""
    a = np.array(alpha) > thr
    smooth = smooth or max(4, int(offset * 1.2))
    while True:
        pad = offset + smooth + 4
        ap = np.pad(a, pad)
        grown = ndimage.distance_transform_edt(~ap) <= offset + smooth
        closed = ndimage.distance_transform_edt(grown) > smooth            # morphological closing by distance
        closed = ndimage.binary_fill_holes(closed)
        f = ndimage.gaussian_filter(closed.astype(np.float32), max(1.5, offset / 6)) > 0.5
        f = f[pad:-pad, pad:-pad]
        if not single or ndimage.label(f)[1] <= 1: return f
        smooth = int(smooth * 1.3) + 2

def hull_mask(alpha, offset):
    """convex-hull outline grown by offset: clean one-piece badge shape for stickers with words/props around the character"""
    from scipy.spatial import ConvexHull
    a = np.array(alpha) > 100
    ys, xs = np.nonzero(a); pts = np.c_[xs, ys]
    hull = pts[ConvexHull(pts).vertices]
    im = Image.new("L", a.shape[::-1], 0); ImageDraw.Draw(im).polygon([tuple(p) for p in hull], fill=255)
    hm = np.array(im) > 0
    g = ndimage.distance_transform_edt(~hm) <= offset
    return ndimage.gaussian_filter(g.astype(np.float32), 1.2) > 0.5

def contour_mask(alpha, border):
    """v1.1.0 die-cut path: hugs the art at `border`, notches closed with a ~4 mm radius so the knife can follow it,
    all parts joined into one piece (smooth_mask grows the closing until single). Much less empty white than the hull."""
    smooth = max(4, mm(4.0))
    for _ in range(12):
        m = smooth_mask(alpha, border, smooth=smooth, thr=24)        # thr 24: faint fades (the Hush robe) stay inside the white
        if not has_neck(m): return m
        smooth = int(smooth * 1.25) + 2                               # thin bridge -> round it off with a bigger radius
    return m

def has_neck(m, min_mm=3.0):
    """True if the sticker has a bridge thinner than min_mm (would tear / bend when peeled)"""
    er = ndimage.binary_erosion(m, iterations=max(1, int(min_mm / 2 * MM)))
    lab, n = ndimage.label(er)
    if n <= 1: return False
    sizes = ndimage.sum(er, lab, range(1, n + 1))
    return sum(s > 0.03 * m.sum() for s in sizes) > 1

def die_cut(img, border=None, bleed=None, shape="contour"):
    """white die-cut border around the art (default 2.2 mm). Returns (art_with_border, cut_mask (bool)).
    shape: "contour" (v1.1.0 default, follows the art) | "hull" (v1.0.0 badge) | "auto" (contour unless it is not one piece)"""
    border = border or mm(2.2)
    pad = border + mm(6)
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(img, (pad, pad))
    big.putalpha(big.getchannel("A").point(lambda v: 0 if v < 24 else v))   # drop invisible fade tails (< 10 % on white)
    m = hull_mask(big.getchannel("A"), border) if shape == "hull" else contour_mask(big.getchannel("A"), border)
    # anti-aliased white plate from the smooth mask
    soft = ndimage.gaussian_filter(m.astype(np.float32), 1.0)
    plate = Image.new("RGBA", big.size, (255, 255, 255, 0)); plate.putalpha(Image.fromarray((soft * 255).astype(np.uint8)))
    plate.alpha_composite(big)
    ys, xs = np.where(m); x0, y0, x1, y1 = max(0, xs.min() - 3), max(0, ys.min() - 3), xs.max() + 4, ys.max() + 4
    return plate.crop((x0, y0, x1, y1)), m[y0:y1, x0:x1]

def cut_line(mask, width=None, color=CUT):
    """1 mm line on the edge of a bool mask, as RGBA"""
    width = width or mm(0.5)
    inner = ndimage.distance_transform_edt(mask)
    edge = (inner > 0) & (inner <= width)
    edge = ndimage.gaussian_filter(edge.astype(np.float32), .7)
    im = Image.new("RGBA", (mask.shape[1], mask.shape[0]), color + (0,)); im.putalpha(Image.fromarray((np.clip(edge * 1.6, 0, 1) * 255).astype(np.uint8)))
    return im

def pack(items, W, H, margin, gap):
    """shelf-pack RGBA items (already sized) into W x H; returns list of (item_index, x, y) or raises if they do not fit"""
    order = sorted(range(len(items)), key=lambda i: -items[i].height)
    x, y, row_h, out = margin, margin, 0, []
    for i in order:
        im = items[i]
        if x + im.width > W - margin:
            x, y, row_h = margin, y + row_h + gap, 0
        if y + im.height > H - margin: raise ValueError("does not fit")
        out.append((i, x, y)); x += im.width + gap; row_h = max(row_h, im.height)
    return out, y + row_h

def save(img, path, dpi=None):
    dpi = dpi or DPI
    img.save(path, dpi=(dpi, dpi), optimize=True)

def checker(size, s=48):
    w, h = size; a = (np.indices((h, w)) // s).sum(0) % 2
    g = np.where(a[..., None] == 1, 214, 245).astype(np.uint8).repeat(3, 2)
    return Image.fromarray(g, "RGB").convert("RGBA")

def on_bg(img, bg):
    base = checker(img.size) if bg == "checker" else Image.new("RGBA", img.size, bg + (255,))
    base.alpha_composite(img); return base

def label(img, txt, size=40, col=(40, 40, 50)):
    d = ImageDraw.Draw(img); d.text((20, 14), txt, font=ImageFont.truetype(FONT_BLACK, size, index=0), fill=col)
    return img

def edge_report(img):
    """halo check: share of semi-transparent edge pixels that are much darker than the opaque art next to them"""
    a = np.array(img.getchannel("A")); rgb = np.array(img.convert("RGB")).astype(int).sum(2)
    semi = (a > 10) & (a < 200)
    dark = semi & (rgb < 90)
    return int(semi.sum()), int(dark.sum())

def check_sheet(folder, out, title, tee_dark_bg=(28, 34, 60)):
    """one visual check image: tee light/dark, sheet + cut lines, acrylic art + cut + base, die-cut stickers on grey and dark"""
    import glob, os
    P = lambda n: os.path.join(folder, n)
    H = 1100; tiles = []
    t = Image.open(P("tshirt_4500x5400.png")); tiles.append(label(scale_to(on_bg(t, (250, 250, 248)), h=H), "tee / light"))
    if os.path.exists(P("tshirt_dark_4500x5400.png")):
        t = Image.open(P("tshirt_dark_4500x5400.png")); tiles.append(label(scale_to(on_bg(t, tee_dark_bg), h=H), "tee / dark", col=(230, 230, 240)))
    s = on_bg(Image.open(P("sticker_sheet_A5.png")), "checker"); s.alpha_composite(Image.open(P("sticker_sheet_A5_cut.png")))
    tiles.append(label(scale_to(s, h=H), "sheet A5 + cut"))
    a = on_bg(Image.open(P("acrylic_stand_art.png")), "checker"); a.alpha_composite(Image.open(P("acrylic_stand_cut.png")))
    b = on_bg(Image.open(P("acrylic_base.png")), "checker"); b.alpha_composite(Image.open(P("acrylic_base_cut.png")))
    b = scale_to(b, w=a.width)
    ab = Image.new("RGBA", (max(a.width, b.width), a.height + b.height + 60), (255, 255, 255, 255)); ab.alpha_composite(a, (0, 0)); ab.alpha_composite(b, (0, a.height + 60))
    tiles.append(label(scale_to(ab, h=H), "acrylic + cut + base"))
    row1 = Image.new("RGBA", (sum(x.width for x in tiles) + 20 * (len(tiles) + 1), H + 40), (255, 255, 255, 255)); x = 20
    for tl in tiles: row1.alpha_composite(tl, (x, 20)); x += tl.width + 20
    dies = [Image.open(f) for f in sorted(glob.glob(P("stickers/die_*.png"))) if not f.endswith("_cut.png")]
    dies = [scale_to(d, h=300) for d in dies]
    per = max(1, (len(dies) + 1) // 2)
    def strip(bg, lst):
        w = sum(d.width for d in lst) + 24 * (len(lst) + 1)
        im = Image.new("RGBA", (w, 340), bg + (255,)); x = 24
        for d in lst: im.alpha_composite(d, (x, 20)); x += d.width + 24
        return im
    strips = [strip((180, 180, 186), dies[:per]), strip((24, 24, 30), dies[per:])]
    W = max(row1.width, max(s.width for s in strips))
    sheet = Image.new("RGBA", (W, row1.height + 340 * 2 + 90), (255, 255, 255, 255)); sheet.alpha_composite(row1, (0, 70))
    y = row1.height + 70
    for st in strips: sheet.alpha_composite(st, (0, y)); y += 340
    label(sheet, title, 46)
    sheet.convert("RGB").save(out, quality=88)
    return out

def acrylic_kit(art, name, font_path, txt_col, ink, base_fill, ring, dpi=600, art_mm=95, font_index=0):
    """acrylic stand set from a trimmed character art: (art canvas, white-ink layer, cut line, base, base cut). 3 mm cut
    offset, tab 30x9 mm under the character's feet, oval base 60x34 mm with slot = tab + 0.4 mm (3 mm acrylic)."""
    M6 = dpi / 25.4
    art = scale_to(trim(art), h=int(art_mm * M6))
    off = int(3 * M6); tabh = int(9 * M6); tabw = int(30 * M6)
    Wc, Hc = art.width + 2 * off + 40, art.height + 2 * off + tabh + 80
    can = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); can.alpha_composite(art, ((Wc - art.width) // 2, 20 + off))
    m = smooth_mask(can.getchannel("A"), off, smooth=int(6 * M6))
    ys = np.where(m.any(1))[0]; ybot = ys.max()
    low = m[ybot - int(6 * M6):ybot + 1]; cx = int(np.where(low.any(0))[0].mean())
    m[ybot - int(4 * M6): ybot + tabh, cx - tabw // 2: cx + tabw // 2] = True
    m = ndimage.binary_fill_holes(m)                 # no inner cut-outs between feet and tab
    wa = np.array(can.getchannel("A")) > 128
    white = Image.new("RGBA", can.size, (0, 0, 0, 0)); white.putalpha(Image.fromarray((wa * 255).astype(np.uint8)))
    cut = cut_line(m, width=int(0.5 * M6))
    bw, bh = int(60 * M6), int(34 * M6); pad = 40
    base = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
    bd.ellipse((pad, pad, pad + bw, pad + bh), fill=base_fill + (255,))
    bd.ellipse((pad + 40, pad + 40, pad + bw - 40, pad + bh - 40), outline=ring + (255,), width=24)
    f = ImageFont.truetype(font_path, int(5.5 * M6), index=font_index)
    bd.text((pad + bw / 2, pad + bh * 0.74), name, font=f, fill=txt_col + (255,), anchor="mm", stroke_width=int(0.7 * M6), stroke_fill=ink + (255,))
    sw_, sh_ = tabw + int(0.4 * M6), int(3.2 * M6)
    sx0, sy0 = pad + (bw - sw_) // 2, pad + int(bh * 0.40) - sh_ // 2
    yy, xx = np.ogrid[:base.height, :base.width]
    bmask = ((xx - (pad + bw / 2)) / (bw / 2)) ** 2 + ((yy - (pad + bh / 2)) / (bh / 2)) ** 2 <= 1
    slot = np.zeros_like(bmask); slot[sy0:sy0 + sh_, sx0:sx0 + sw_] = True
    bcut = cut_line(bmask, width=int(0.5 * M6)); bcut.alpha_composite(cut_line(slot, width=int(0.5 * M6)))
    return can, white, cut, base, bcut

def sticker_sheet(arts, W=None, H=None, sizes_mm=(56, 54, 52, 50, 48, 46, 44, 42, 40, 38, 36, 34)):
    """A5 kiss-cut sheet: largest sticker size that fits; rows centred. Returns (sheet, cut, size_px)"""
    W, H = W or mm(148), H or mm(210); mg = mm(8)
    for t in [mm(x) for x in sizes_mm]:
        items, masks = [], []
        for a in arts:
            dc, m_ = die_cut(scale_to(a, t, t)); items.append(dc); masks.append(m_)
        try: pos, bottom = pack(items, W, H, mg, mm(3)); break
        except ValueError: continue
    sheet = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cut = np.zeros((H, W), bool)
    yoff = (H - mg - bottom) // 2; rows = {}
    for i, x, y in pos: rows.setdefault(y, []).append((i, x))
    for y, lst in rows.items():
        right = max(x + items[i].width for i, x in lst); shift = (W - right - mg) // 2
        for i, x in lst:
            X, Y = x + shift, y + yoff
            sheet.alpha_composite(items[i], (X, Y)); cut[Y:Y + masks[i].shape[0], X:X + masks[i].shape[1]] |= masks[i]
    return sheet, cut_line(cut), t

def print_safe(img, cell=10, thresh=0.01, flatten=True):
    """DTG/UV printers cannot print partial transparency cleanly (soft fades come out as muddy, blotchy underbase).
    If more than `thresh` of the art is semi-transparent, turn the soft alpha into a clustered round-dot halftone
    (cell px; 10 px at 300 dpi = 30 lpi, the usual screen-print look): every pixel ends fully opaque or fully clear.
    Thin anti-aliased edges (< thresh) are left alone. Returns (img, semi_share_before)."""
    a = np.array(img.getchannel("A")).astype(np.float32) / 255
    semi = ((a > 0.04) & (a < 0.96)).sum() / max(1, (a > 0.04).sum())
    if semi <= thresh: return img, float(semi)
    # 1) see-through areas ENCLOSED by opaque art (Ranta's glass body) -> flatten onto warm paper white, fully opaque
    solid = ndimage.binary_fill_holes(ndimage.binary_closing(a > 0.5, iterations=6))
    inner = solid
    enc = inner & (a < 0.96) & (a >= 0.45) & (ndimage.distance_transform_edt(inner) > 3)
    if flatten and enc.any():
        rgb = np.array(img.convert("RGB")).astype(np.float32)
        paper = np.array(PAPER, np.float32)
        rgb[enc] = rgb[enc] * a[enc, None] + paper * (1 - a[enc, None])
        a = a.copy(); a[enc] = 1.0
        img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        img.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
        if ((a > 0.04) & (a < 0.96)).sum() / max(1, (a > 0.04).sum()) <= thresh: return img, float(semi)
    # 2) open soft fades (the Hush's robe) -> halftone dots
    yy, xx = np.indices(a.shape).astype(np.float32)
    # 45-degree rotated clustered-dot screen: value 0 at dot centres -> 1 at cell corners
    u = (xx + yy) / (cell * 1.4142); v = (xx - yy) / (cell * 1.4142)
    du, dv = u - np.floor(u) - .5, v - np.floor(v) - .5
    screen = np.sqrt(du * du + dv * dv) / .7072
    keep = np.where(a >= 0.96, True, np.where(a <= 0.04, False, np.sqrt(a) * 1.0 > screen))
    # bright soft bits (eye glints, rim glows) would turn into a mesh: make them solid where alpha >= 0.35 instead
    lum = np.array(img.convert("L")).astype(np.float32)
    bright = (lum > 110) & (a > 0.04) & (a < 0.96)
    keep = np.where(bright, a >= 0.35, keep)
    out = img.copy(); out.putalpha(Image.fromarray((keep * 255).astype(np.uint8)))
    return out, float(semi)

def write_all(here, tee, tee_dark, sticker_arts, sheet_n, acr, preset="standard"):
    """writes the product for a preset (see PRESETS). Returns a build log dict (sizes, dpi, metrics) for product.json / qa."""
    import os, json
    pr = PRESETS[preset]; set_dpi(pr["dpi"]); log = {"preset": preset, "version": VERSION, "dpi": DPI, "stickers": {}}
    if preset == "draft":
        out = os.path.join(here, "masters", "draft"); os.makedirs(out, exist_ok=True)
    elif pr["masters"]:
        out = os.path.join(here, "masters", pr["masters"]); os.makedirs(os.path.join(out, "stickers"), exist_ok=True)
    else:
        out = here
    os.makedirs(os.path.join(out, "stickers"), exist_ok=True)
    if pr["tee"]:
        for im, n, fl in ((tee, "tshirt_4500x5400.png", True), (tee_dark, "tshirt_dark_4500x5400.png", False)):
            im, semi = print_safe(im, flatten=fl)          # light shirts: glass on paper white; dark shirts: halftone fades; log[n] = {"semi_transparent_share_before": round(semi, 4), "halftoned": semi > 0.01}
            save(im, os.path.join(out, n), dpi=300)
    for n, a in sticker_arts:
        native_dpi = max(a.size) / 60 * 25.4                    # never upsample past the art's native resolution
        d_eff = int(min(DPI, max(300, native_dpi))) if preset == "max" else DPI
        set_dpi(d_eff)
        dc, m_ = die_cut(scale_to(a, mm(60), mm(60)))
        save(dc, os.path.join(out, "stickers", f"die_{n}.png")); save(cut_line(m_), os.path.join(out, "stickers", f"die_{n}_cut.png"))
        al = np.array(dc.getchannel("A")) > 128; rgb = np.array(dc.convert("RGB")).astype(int)
        art = al & ~((rgb > 246).all(2))
        log["stickers"][n] = {"px": list(dc.size), "dpi": d_eff, "art_share": round(float(art.sum() / al.sum()), 3)}
        set_dpi(pr["dpi"])
    if preset == "max":
        set_dpi(int(min(log["stickers"][n]["dpi"] for n, _ in sticker_arts[:sheet_n])))
    sh, cut, size = sticker_sheet([a for _, a in sticker_arts[:sheet_n]])
    save(sh, os.path.join(out, "sticker_sheet_A5.png")); save(cut, os.path.join(out, "sticker_sheet_A5_cut.png"))
    log["sheet"] = {"px": list(sh.size), "dpi": DPI, "sticker_px": size}
    if preset == "standard":
        for im, n in zip(acr, ("acrylic_stand_art", "acrylic_stand_white", "acrylic_stand_cut", "acrylic_base", "acrylic_base_cut")):
            save(im, os.path.join(out, n + ".png"), dpi=600)
        log["acrylic"] = {"px": list(acr[0].size), "dpi": 600}
    set_dpi(300)
    os.makedirs(os.path.join(here, "source"), exist_ok=True)
    json.dump(log, open(os.path.join(here, "source", f"build_log_{preset}.json"), "w"), indent=1)
    print(preset, "sheet sticker px", size, "mean art share", round(np.mean([v["art_share"] for v in log["stickers"].values()]), 3))
    return log
