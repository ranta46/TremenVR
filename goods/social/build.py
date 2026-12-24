#!/usr/bin/env python3
"""X26 goods social kit - one command (CONTENT_VERSIONING.md s1):
    python3 build.py --preset {draft|standard|max} [ip ...]      then: python3 qa.py --preset <same>
Renders one promo post per finished goods product + one New Year 2027 greeting per IP:
    feed 1080x1350 (4:5: Instagram / X / Bluesky / Threads / Pinterest) + story 1080x1920 (9:16, UI-safe)
Sources (nothing is redrawn by hand):
  - background + New Year art = the IP's canonical code via goods/calendar/<ip>/make_calendar.py (cards scene helpers,
    calendar MONTH_ART[0] = "happy new year" scene), rendered at the preset's scale
  - product showcases = the product's OWN built files (sticker/emoji PNG, APNG frame 1, wallpapers, icons, POD prints,
    postcards, calendar page drawn by callib.month_page) -> rebuild the product first, then this kit
Presets: draft 540 wide (masters/draft) | standard 1080 (launch_kit/social/goods/<ip>/) | max 2160 (masters/max, git-ignored)
Also writes launch_kit/social/GOODS_POSTS.md (calendar + captions) and contact sheets.
"""
import os, sys, json, math, argparse, importlib.util, datetime
from PIL import Image, ImageDraw, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
GOODS = os.path.dirname(HERE); ROOT = os.path.dirname(GOODS)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(GOODS, "calendar")); sys.path.insert(0, os.path.join(GOODS, "cards"))
import posts as P
import callib as L
import cardlib as CL
VERSION = "1.0.0"
PRESETS = {"draft": dict(s=0.5, k=0.5, out=os.path.join(HERE, "masters", "draft")),
           "standard": dict(s=1.0, k=1.0, out=os.path.join(ROOT, "launch_kit", "social", "goods")),
           "max": dict(s=2.0, k=2.0, out=os.path.join(HERE, "masters", "max"))}
FORMATS = {"feed": (1080, 1350), "story": (1080, 1920)}
# layout in 1080-wide units: (pill_y, title box y0,y1, panel y0,y1, footer y). Story keeps 250 px top / 260 px bottom free (app UI)
LAY = {"feed": dict(pill=48, title=(120, 290), panel=(318, 1222), foot=1262),
       "story": dict(pill=262, title=(334, 530), panel=(556, 1566), foot=1592)}
WHITE = (255, 255, 255)

_mods = {}
def ipmod(ip):
    if ip not in _mods:
        p = os.path.join(GOODS, "calendar", ip, "make_calendar.py")
        spec = importlib.util.spec_from_file_location(f"cal_{ip}", p); m = importlib.util.module_from_spec(spec)
        sys.modules[f"cal_{ip}"] = m; spec.loader.exec_module(m); _mods[ip] = m
    return _mods[ip]

def load(path):
    im = Image.open(path); im.seek(0)                                 # APNG / GIF: frame 1 = clearest pose (product rule)
    return im.convert("RGBA")

def fit(img, w, h):
    s = min(w / img.width, h / img.height)
    return img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)

def shadow(base, img, x, y, r, alpha=80):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (x + r // 2, y + r, x + r // 2 + img.width, y + r + img.height), img.getchannel("A"))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(1, r))))
    base.alpha_composite(img, (x, y))

def rounded(w, h, r, fill, outline=None, ow=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=fill, outline=outline, width=ow)
    return im

def clip_round(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=r, fill=255)
    out = img.convert("RGBA"); out.putalpha(Image.composite(out.getchannel("A"), m, m) if img.mode == "RGBA" else m); return out

# ---------------- showcase renderers: (ip, kind, w, h, s) -> RGBA w x h ----------------
def grid(files, cols, rows, w, h, s, cell_bg=None, gap=0.06, panel=(255, 255, 255, 246), r=40):
    out = rounded(w, h, int(r * s), panel)
    pad = int(26 * s); cw = (w - 2 * pad) / cols; ch = (h - 2 * pad) / rows
    for i, f in enumerate(files[:cols * rows]):
        c, rr = i % cols, i // cols
        x0, y0 = pad + c * cw, pad + rr * ch
        if cell_bg: out.alpha_composite(rounded(int(cw * 0.94), int(ch * 0.94), int(16 * s), cell_bg), (int(x0 + cw * 0.03), int(y0 + ch * 0.03)))
        im = CL.trim(load(f)); im = fit(im, cw * (1 - 2 * gap), ch * (1 - 2 * gap))
        out.alpha_composite(im, (int(x0 + (cw - im.width) / 2), int(y0 + (ch - im.height) / 2)))
    return out

def pick(files, n):
    if len(files) <= n: return files
    return [files[round(i * (len(files) - 1) / (n - 1))] for i in range(n)]

def phone(wall, h, s, bezel=(24, 24, 30)):
    """a plain phone frame (no brand) with the wallpaper as the screen"""
    sw = round(h * wall.width / wall.height * 0.94); shh = round(h * 0.94)
    scr = clip_round(wall.convert("RGB").resize((sw, shh), Image.LANCZOS), int(sw * 0.11))
    W, H = sw + int(h * 0.06), h
    fr = rounded(W, H, int(W * 0.14), bezel + (255,))
    fr.alpha_composite(scr, ((W - sw) // 2, (H - shh) // 2))
    d = ImageDraw.Draw(fr); pw = int(W * 0.26)                            # pill camera cut-out
    d.rounded_rectangle(((W - pw) // 2, int(H * 0.035), (W + pw) // 2, int(H * 0.035 + W * 0.075)), radius=int(W * 0.04), fill=bezel)
    return fr

def show_line(ip, kind, w, h, s, story):
    d = os.path.join(GOODS, P.KINDS[kind]["dir"], ip)
    sub = "emoji" if "emoji" in kind else "stickers"
    files = sorted(os.path.join(d, sub, f) for f in os.listdir(os.path.join(d, sub)) if f.endswith(".png"))
    if "emoji" in kind: cols, rows = (5, 6) if story else (5, 4)
    else: cols, rows = (3, 5) if story else (3, 3)
    if len(files) < cols * rows:                                          # animated sets (24/27): no empty cells
        cols = 4; rows = min(rows, len(files) // cols)
    tint = (245, 245, 248, 255)
    return grid(pick(files, cols * rows), cols, rows, w, h, s, cell_bg=tint)

def show_emotes(ip, kind, w, h, s, story):
    d = os.path.join(GOODS, "emotes", ip)
    emo = sorted(os.path.join(d, "discord", "emoji", f) for f in os.listdir(os.path.join(d, "discord", "emoji")))
    stk = sorted(os.path.join(d, "discord", "stickers", f) for f in os.listdir(os.path.join(d, "discord", "stickers")))
    bad = sorted(os.path.join(d, "twitch", "badges", f) for f in os.listdir(os.path.join(d, "twitch", "badges")) if f.endswith("_72.png"))
    out = rounded(w, h, int(40 * s), (49, 51, 56, 250))                    # chat-app dark panel: where emotes live
    pad = int(30 * s)
    # top: emoji grid, middle: 3 big stickers, bottom: sub badge row
    ecols, erows = (6, 4) if story else (6, 3)
    eh = int(h * (0.40 if story else 0.40)); sh_ = int(h * (0.36 if story else 0.38)); bh = h - eh - sh_ - 2 * pad
    out.alpha_composite(grid(pick(emo, ecols * erows), ecols, erows, w - 2 * pad, eh, s, panel=(0, 0, 0, 0), gap=0.1), (pad, pad))
    out.alpha_composite(grid(pick(stk, 3), 3, 1, w - 2 * pad, sh_, s, panel=(0, 0, 0, 0), gap=0.04), (pad, pad + eh))
    out.alpha_composite(grid(bad[:6], 6, 1, w - 2 * pad, bh, s, panel=(0, 0, 0, 0), gap=0.18), (pad, pad + eh + sh_))
    return out

def show_digital(ip, kind, w, h, s, story):
    d = os.path.join(GOODS, "digital", ip)
    walls = sorted(os.path.join(d, "wallpapers", f) for f in os.listdir(os.path.join(d, "wallpapers")) if "phone" in f and "1170x2532" in f)
    icons = sorted(os.path.join(d, "icons", f) for f in os.listdir(os.path.join(d, "icons")) if "_icon_" in f)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ih = int(h * (0.15 if story else 0.19)); ph = h - ih - int(30 * s)
    phones = [phone(load(f), int(ph * (1.0 if i == 1 else 0.9)), s) for i, f in enumerate(walls[:3])]
    tot = sum(p.width for p in phones); gap = (w - tot) / 4
    x = gap
    for i, p in enumerate(phones):
        y = int((ph - p.height) / 2)
        shadow(out, p, int(x), y, int(16 * s)); x += p.width + gap
    n = 6 if not story else 6
    ics = pick(icons, n); cw = w / n; isz = int(min(cw * 0.86, ih * 0.96))
    for i, f in enumerate(ics):
        im = fit(load(f), isz, isz)
        shadow(out, im, int(cw * i + (cw - im.width) / 2), h - ih + (ih - im.height) // 2, int(8 * s), 70)
    return out

def show_calendar(ip, kind, w, h, s, story):
    S = ipmod(ip)
    dpi = 72 * s * (1.25 if story else 1.1)
    art = CL.trim(S.MONTH_ART[0]["art"](0.5 * s))
    pg, _ = L.month_page(S, art, 1, "sun", "A4", dpi, S.MONTH_ART[0]["colour"])
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pgh = int(h * (0.80 if story else 0.92)); page = fit(pg.convert("RGBA"), w * 0.62, pgh)
    page = page.rotate(3, resample=Image.BICUBIC, expand=True)
    shadow(out, page, int(w * 0.02), int((h - page.height) * (0.25 if story else 0.5)), int(18 * s))
    wall = os.path.join(GOODS, "calendar", ip, "wallpapers", "phone_1170x2532_sun", f"{ip}_2027_01_january.jpg")
    ph = phone(load(wall), int(h * (0.72 if story else 0.8)), s)
    shadow(out, ph, int(w - ph.width - w * 0.03), int(h - ph.height - h * 0.02), int(18 * s))
    return out

def show_cards(ip, kind, w, h, s, story):
    d = os.path.join(GOODS, "cards", ip, "postcards")
    cards = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith("_A6.png") and not f.startswith("back"))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sel = pick(cards, 5 if story else 4)
    ang = [-9, 5, -4, 8, -6]
    cw = w * (0.66 if story else 0.60)
    if story: pos = [(0.02, 0.0), (0.32, 0.17), (0.04, 0.38), (0.33, 0.56), (0.12, 0.73)]
    else: pos = [(0.0, 0.0), (0.38, 0.06), (0.02, 0.48), (0.38, 0.52)]
    for i, f in enumerate(sel):
        im = load(f); im = fit(im, cw, h); bw = max(2, int(10 * s))
        fr = Image.new("RGBA", (im.width + 2 * bw, im.height + 2 * bw), WHITE + (255,)); fr.alpha_composite(im, (bw, bw))
        fr = fr.rotate(ang[i], resample=Image.BICUBIC, expand=True)
        x = int(pos[i][0] * w); y = int(pos[i][1] * h)
        x = min(x, w - fr.width); y = min(y, h - fr.height)
        shadow(out, fr, x, y, int(14 * s))
    return out

def tee(w, h, colour):
    """a plain flat T-shirt silhouette (generic, no brand)"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0.30, 0.02), (0.40, 0.0), (0.5, 0.06), (0.60, 0.0), (0.70, 0.02), (1.0, 0.18), (0.88, 0.38), (0.78, 0.33),
           (0.78, 1.0), (0.22, 1.0), (0.22, 0.33), (0.12, 0.38), (0.0, 0.18)]
    d.polygon([(x * w, y * h) for x, y in pts], fill=colour)
    d.chord((0.39 * w, -0.06 * h, 0.61 * w, 0.08 * h), 0, 180, fill=tuple(max(0, c - 28) for c in colour[:3]) + (255,))
    return im

def show_pod(ip, kind, w, h, s, story):
    d = os.path.join(GOODS, "pod", ip)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dark = ip == "gloamrun"                                               # Gloamrun's strongest design = dark shirt (STORE.md)
    design = CL.trim(load(os.path.join(d, "tshirt_dark_4500x5400.png" if dark else "tshirt_4500x5400.png")))
    tw = int(w * (0.70 if story else 0.60)); th = int(tw * 1.12)
    t = tee(tw, th, (38, 40, 52, 255) if dark else (250, 248, 244, 255))
    dz = fit(design, tw * 0.42, th * 0.46); t.alpha_composite(dz, ((tw - dz.width) // 2, int(th * 0.2)))
    shadow(out, t, int(w * 0.02), int(h * 0.02), int(16 * s), 60)
    stand = CL.trim(load(os.path.join(d, "acrylic_stand_art.png")))
    st = fit(stand, w * 0.34, h * (0.55 if story else 0.62))
    shadow(out, st, int(w - st.width - w * 0.03), int(h * (0.30 if story else 0.08)), int(12 * s))
    stk = sorted(os.path.join(d, "stickers", f) for f in os.listdir(os.path.join(d, "stickers")) if f.endswith("_cut.png") is False and f.startswith("die_"))
    n = 4 if story else 3; sel = pick(stk, n)
    sw = w / n * 0.9; sy = int(h - h * (0.25 if story else 0.30))
    for i, f in enumerate(sel):
        im = fit(CL.trim(load(f)), sw * 0.9, h * (0.24 if story else 0.29)).rotate([-8, 6, -4, 9][i], resample=Image.BICUBIC, expand=True)
        shadow(out, im, int(w / n * i + (w / n - im.width) / 2), sy + int((h - sy - im.height) / 2), int(8 * s))
    return out

SHOW = {"line": show_line, "line_emoji": show_line, "line_emoji_anim": show_line, "line_anim": show_line,
        "emotes": show_emotes, "digital": show_digital, "calendar": show_calendar, "cards": show_cards, "pod": show_pod}

# ---------------- page ----------------
def pill(text, S, s, fill, ink):
    f = CL.font(S.FONT, 40 * s); tw = f.getlength(text); ph = int(66 * s); pw = int(tw + 64 * s)
    im = rounded(pw, ph, ph // 2, fill + (255,)); ImageDraw.Draw(im).text((pw / 2, ph / 2), text, font=f, fill=ink, anchor="mm")
    return im

def render(ip, kind, fmt, s, k):
    S = ipmod(ip); K = P.KINDS[kind]
    W, H = [int(v * s) for v in FORMATS[fmt]]; Lo = LAY[fmt]; story = fmt == "story"
    img = S.bg(W, H, 0, 300).convert("RGBA")
    if img.size != (W, H): img = img.resize((W, H), Image.LANCZOS)
    u = lambda v: int(v * s)
    acc = tuple(S.ACCENT); ink = tuple(S.INK) if len(S.INK) == 3 else tuple(S.INK[:3])
    lay = dict(ip=ip, kind=kind, fmt=fmt, W=W, H=H)
    if kind == "newyear":
        art = CL.trim(S.MONTH_ART[0]["art"](k))
        top = u(Lo["title"][1] + (60 if story else 30)); bot = u(Lo["foot"] - (40 if story else 10))
        a = CL.fit_into(art, int(W * 0.92), bot - top)[0]
        ax, ay = (W - a.width) // 2, bot - a.height
        img.alpha_composite(a, (ax, ay)); lay["art"] = [ax, ay, ax + a.width, ay + a.height]
        p = pill("2027", S, s * 1.3, acc, WHITE); img.alpha_composite(p, ((W - p.width) // 2, u(Lo["pill"])))
        t, _ = CL.fit_text(["Happy New Year!"], S.FONT, int(W * 0.9), u(Lo["title"][1] - Lo["title"][0] + 40), S.MONTH_ART[0]["colour"], ink, max_size=u(150), sw_ratio=0.08)
        ty = u(Lo["title"][0] + 10); img.alpha_composite(t, ((W - t.width) // 2, ty)); lay["title"] = [(W - t.width) // 2, ty, (W + t.width) // 2, ty + t.height]
    else:
        p = pill(K["pill"], S, s, acc, WHITE); img.alpha_composite(p, ((W - p.width) // 2, u(Lo["pill"])))
        t, _ = CL.fit_text([P.IPNAME[ip]], S.FONT, int(W * 0.86), u(Lo["title"][1] - Lo["title"][0]), acc, WHITE, max_size=u(170), sw_ratio=0.09)
        ty = u(Lo["title"][0]) + (u(Lo["title"][1] - Lo["title"][0]) - t.height) // 2
        img.alpha_composite(t, ((W - t.width) // 2, ty)); lay["title"] = [(W - t.width) // 2, ty, (W + t.width) // 2, ty + t.height]
        x0, x1 = u(40), W - u(40); y0, y1 = u(Lo["panel"][0]), u(Lo["panel"][1])
        sh = SHOW[kind](ip, kind, x1 - x0, y1 - y0, s, story)
        shadow(img, sh, x0, y0, u(14), 60); lay["panel"] = [x0, y0, x1, y1]
    # footer: fact (left) + studio (right), on a soft band so it reads on any background
    fact = K["fact"].format(n=P.ANIM_N[ip])
    f = CL.font(S.FONT, 34 * s); fy = u(Lo["foot"])
    band = rounded(W - u(80), u(62), u(31), (255, 255, 255, 225)); img.alpha_composite(band, (u(40), fy))
    d = ImageDraw.Draw(img)
    if kind != "newyear": d.text((u(72), fy + u(31)), fact, font=f, fill=ink, anchor="lm")
    d.text((W - u(72) if kind != "newyear" else W // 2, fy + u(31)), "Lanternfold Studio", font=CL.font(S.FONT, 28 * s), fill=acc, anchor="rm" if kind != "newyear" else "mm")
    lay["foot"] = [u(40), fy, W - u(40), fy + u(62)]
    return img.convert("RGB"), lay

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard", choices=PRESETS)
    ap.add_argument("--kinds", nargs="*"); a = ap.parse_args()
    ips = a.ips or P.IPS; src = os.path.join(HERE, "source"); os.makedirs(src, exist_ok=True)
    if len(ips) > 1:          # one process per IP: the IP pipelines share module names (make_stickers, ...) -> no cross-loading
        import subprocess
        rc = 0
        for ip in ips:
            rc |= subprocess.run([sys.executable, __file__, ip, "--preset", a.preset] + (["--kinds", *a.kinds] if a.kinds else [])).returncode
        merge(a.preset); sys.exit(rc)
    ip = ips[0]; pr = PRESETS[a.preset]; log = dict(version=VERSION, preset=a.preset, date=str(datetime.date.today()), posts=[])
    for kind in a.kinds or P.LANE:
        for fmt in FORMATS:
            img, lay = render(ip, kind, fmt, pr["s"], pr["k"])
            W, H = img.size; fn = os.path.join(pr["out"], ip, f"{P.post_id(ip, kind)}_{fmt}_{W}x{H}.jpg")
            os.makedirs(os.path.dirname(fn), exist_ok=True); img.save(fn, quality=92, subsampling=0, optimize=True)
            lay["file"] = os.path.relpath(fn, ROOT); log["posts"].append(lay); print("ok", lay["file"])
    json.dump(log, open(os.path.join(src, f"build_log_{a.preset}_{ip}.json"), "w"), indent=1)
    merge(a.preset)

def merge(preset):
    src = os.path.join(HERE, "source"); posts = []
    for ip in P.IPS:
        f = os.path.join(src, f"build_log_{preset}_{ip}.json")
        if os.path.exists(f): posts += json.load(open(f))["posts"]
    json.dump(dict(version=VERSION, preset=preset, date=str(datetime.date.today()), posts=posts), open(os.path.join(src, f"build_log_{preset}.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
