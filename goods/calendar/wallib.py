"""2027 calendar WALLPAPERS (X25b) - monthly phone + desktop wallpapers from the SAME source as the printable calendar:
month art = <ip>/make_calendar.py MONTH_ART (canonical character code, re-drawn at the preset's scale, never upscaled),
background = the IP's procedural card background drawn at wallpaper size, grid = callib.weeks() (Python calendar, any YEAR).

Sizes (presets): draft  phone 585x1266, desktop 960x540 (masters/draft, git-ignored)
                 standard phone 1170x2532 (iPhone) + 1080x2400 (Android 20:9), desktop 1920x1080  -> <ip>/wallpapers/
                 max    phone 1290x2796 + 1440x3200, desktop 3840x2160 (art re-drawn 2x)        -> <ip>/masters/max/wallpapers/
Week start: Sunday + Monday variants. JPEG q93 4:4:4 (sharp numbers), sRGB.
Safe zones (same as goods/digital/digilib.py):
  phone   status bar + lock-screen clock/date 0-27 % of the height: sky only (no character, no calendar)
          bottom 12 % (flashlight/camera buttons, home bar, dock): floor only
          -> character stands on a ground line at 60 %, calendar card 63.5-87.5 % (on the floor, like a sign)
  desktop taskbar/dock bottom 7 %, icon column left 12 %: character between 13 % and 55 % of the width,
          calendar card on the right (60-93 % x 10-84 %)
"""
import os, json
from PIL import Image, ImageDraw, ImageFilter
import callib as L
CL = L.CL
import numpy as np
from scipy import ndimage
WALL_VERSION = L.VERSION   # v1.1.0: phone layout scales by the CHARACTER (core), not by the sky decorations (print part stays callib.VERSION)

WPRESETS = {
    "draft":    dict(k=0.4, phone=[(585, 1266)], desktop=[(960, 540)], out="masters/draft/wallpapers", starts=["sun"]),
    "standard": dict(k=1.0, phone=[(1170, 2532), (1080, 2400)], desktop=[(1920, 1080)], out="wallpapers", starts=["sun", "mon"]),
    "max":      dict(k=2.0, phone=[(1290, 2796), (1440, 3200)], desktop=[(3840, 2160)], out="masters/max/wallpapers", starts=["sun", "mon"]),
}
LAYOUT = {   # fractions of W / H
    "phone":   dict(ground=0.60, art=(0.07, 0.29, 0.93), card=(0.06, 0.635, 0.94, 0.875)),
    "desktop": dict(ground=None, art=(0.13, 0.10, 0.55), card=(0.60, 0.10, 0.92, 0.84)),
}

def bg_at(S, W, H, ground):
    """IP background with its ground line moved (S.STYLE is the cards module's STYLE dict, read by bg())"""
    old = S.STYLE.get("ground")
    if ground is not None: S.STYLE["ground"] = ground
    try: img = S.bg(W, H, 0, 300).convert("RGBA")
    finally: S.STYLE["ground"] = old
    return img, int(H * (ground if ground is not None else old))

def card(S, month, start, w, h, colour):
    """the calendar card: white rounded panel, ink outline, month name in IP lettering, weekday band, day numbers"""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    r = int(min(w, h) * 0.07); ow = max(2, int(min(w, h) * 0.008))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=(255, 255, 255, 238), outline=S.INK + (255,), width=ow)
    pad = int(w * 0.05)
    hh = int(h * 0.19)                                                     # title row
    yr = L.label(str(L.YEAR), S.FONT, min(hh * 0.5, w * 0.075), S.ACCENT)          # year first: the month name gets the rest
    t, size = CL.fit_text([L.MONTHS[month - 1]], S.FONT, int(w - 2 * pad - yr.width - w * 0.04), int(hh * 0.92), colour, S.INK, max_size=hh, sw_ratio=0.07)
    img.alpha_composite(t, (pad, pad // 2 + (hh - t.height) // 2))
    img.alpha_composite(yr, (w - pad - yr.width, pad // 2 + (hh - t.height) // 2 + t.height - yr.height))
    y = pad // 2 + hh + int(h * 0.02)
    bh = int(h * 0.085); cw = (w - 2 * pad) / 7
    d.rounded_rectangle((pad, y, w - pad, y + bh), radius=bh // 3, fill=S.ACCENT + (255,))
    fs = bh * 0.56                                                         # weekday names must fit their column (narrow desktop card)
    while fs > 6 and max(CL.font(S.FONT, fs).getlength(n) for n in L.WD[start]) > cw * 0.80: fs -= 1
    fw = CL.font(S.FONT, fs)
    for i, n in enumerate(L.WD[start]):
        d.text((pad + cw * (i + .5), y + bh / 2), n, font=fw, fill=(255, 255, 255), anchor="mm")
    y += bh + int(h * 0.015)
    wk = L.weeks(L.YEAR, month, start)
    rh = (h - pad * 0.7 - y) / len(wk)
    fn = CL.font(S.FONT, min(rh * 0.56, cw * 0.42))
    red_col = 0 if start == "sun" else 6
    for ri, week in enumerate(wk):
        for c, day in enumerate(week):
            if day.month != month: continue
            col = S.ACCENT if c == red_col else S.INK
            d.text((pad + cw * (c + .5), y + rh * (ri + .5)), str(day.day), font=fn, fill=col, anchor="mm")
    for ri in range(1, len(wk)):                                          # faint week lines
        yy = int(y + rh * ri); d.line((pad + cw * 0.15, yy, w - pad - cw * 0.15, yy), fill=(214, 214, 222, 255), width=max(1, ow // 2))
    return img, dict(rows=len(wk), day_px=fn.size, title_px=size, weekday_px=int(fs),
                    title_box=[pad, t.width + pad, w - pad - yr.width])

def core_bbox(art):
    """the character (+ props standing on the ground) inside the month art: the largest alpha blob plus every blob
    >= 3 % of it whose bottom is in the lowest 12 % of the art; floating sky things (Hoshi, stars, hearts, drops,
    confetti) are left out - they may rise into the fading sky band"""
    a = np.asarray(art.getchannel("A")) > 8
    lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=max(1, art.width // 300)))
    if n == 0: return (0, 0, art.width, art.height)
    sizes = ndimage.sum(a, lab, range(1, n + 1)); objs = ndimage.find_objects(lab)
    big = [i + 1 for i, v in enumerate(sizes) if v == sizes.max() or (v >= sizes.max() * 0.03 and objs[i][0].stop >= art.height * 0.88)]
    ys, xs = np.nonzero(np.isin(lab, big) & a)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)

PHONE = dict(core_top=0.285, deco_top=0.20, clock=0.27, xmin=0.03, xmax=0.97)   # v1.1 phone: fractions of H / W

def place_phone(art, W, H, gy):
    """v1.1: biggest scale where the character's top stays below the clock zone (core_top), the art fits the width,
    and it is never upscaled past the drawn size; decorations may rise to deco_top and fade out before the clock zone"""
    cb = core_bbox(art)
    s = min((gy - H * PHONE["core_top"]) / max(1, art.height - cb[1]),     # bottom of the art on the ground line
            W * (PHONE["xmax"] - PHONE["xmin"]) / art.width, 1.0)
    a = art.resize((max(1, int(art.width * s)), max(1, int(art.height * s))), Image.LANCZOS)
    return a, s, [int(v * s) for v in cb]

def lift_sky_objects(lay, core_box, H):
    """v1.1: a BIG floating sky object (Hoshi, a big heart; >= 1.5 % of the largest blob) that the bigger scale pushed
    into the clock/fade band is moved down just below it (full opacity, no ghost), unless it would then touch the character"""
    A = np.asarray(lay.getchannel("A")) > 8; clock = int(np.ceil(H * PHONE["clock"])) + 4
    lab, n = ndimage.label(ndimage.binary_dilation(A, iterations=4))
    if n < 2: return lay
    sizes = ndimage.sum(A, lab, range(1, n + 1)); objs = ndimage.find_objects(lab)
    cx0, cy0, cx1, cy1 = core_box; pad = int(H * 0.01)
    arr = np.asarray(lay).copy(); out = arr.copy()
    for i, (sy, sx) in enumerate(objs):
        if sizes[i] < sizes.max() * 0.015 or sy.start >= clock: continue
        if sx.start < cx1 and sx.stop > cx0 and sy.stop > cy0: continue                    # part of / above the character
        dy = clock - sy.start
        nb = (sx.start, sy.start + dy, sx.stop, sy.stop + dy)
        if nb[0] < cx1 + pad and nb[2] > cx0 - pad and nb[3] > cy0 - pad: continue          # would touch the character -> fade instead
        m = lab[sy, sx] == i + 1
        out[sy, sx][m] = 0
        tgt = out[sy.start + dy:sy.stop + dy, sx]; tgt[m] = arr[sy, sx][m]
    return Image.fromarray(out)

def wallpaper(S, art, month, start, W, H, kind, colour):
    Lo = LAYOUT[kind]
    img, gy = bg_at(S, W, H, Lo["ground"])
    ax0, atop, ax1 = Lo["art"]
    box_w, box_h = int(W * (ax1 - ax0)), gy - int(H * atop)
    if kind == "phone":
        a, _, cb = place_phone(art, W, H, gy)
        ax = int(W / 2 - (cb[0] + cb[2]) / 2); ax = max(int(W * PHONE["xmin"]), min(ax, int(W * PHONE["xmax"]) - a.width))
        ay = gy - a.height + int(H * 0.008)
        lay_ = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay_.alpha_composite(a, (max(ax, 0), ay) if ax >= 0 else (0, ay))
        lay_ = lift_sky_objects(lay_, core_box=[ax + cb[0], ay + cb[1], ax + cb[2], ay + cb[3]], H=H)
        y0, y1 = int(H * PHONE["deco_top"]), int(H * PHONE["clock"])        # small sky decorations fade out before the lock-screen clock
        ramp = np.ones(H, np.float32); ramp[:y0] = 0; ramp[y0:y1] = np.linspace(0, 1, y1 - y0)
        al = (np.asarray(lay_.getchannel("A"), np.float32) * ramp[:, None]).astype(np.uint8)
        lay_.putalpha(Image.fromarray(al)); img.alpha_composite(lay_)
        core = [ax + cb[0], ay + cb[1], ax + cb[2], ay + cb[3]]
        atop = PHONE["clock"]; ax0, ax1 = PHONE["xmin"], PHONE["xmax"]
        vis = lay_.getchannel("A").getbbox() or (ax, ay, ax + a.width, ay + a.height)
        a_box = [vis[0], max(vis[1], -(-H * 27 // 100)), vis[2], vis[3]]
    else:
        a, _ = CL.fit_into(art, box_w, box_h)
        ax = int(W * (ax0 + ax1) / 2 - a.width / 2); ay = gy - a.height + int(H * 0.012)
        img.alpha_composite(a, (ax, ay))
        core = None; a_box = [ax, ay, ax + a.width, ay + a.height]
    cx0, cy0, cx1, cy1 = [int(v * (W if i % 2 == 0 else H)) for i, v in enumerate(Lo["card"])]
    cimg, info = card(S, month, start, cx1 - cx0, cy1 - cy0, colour)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))                          # soft drop shadow so the card sits on the scene
    so = max(3, int(min(W, H) * 0.008))
    sh.paste((0, 0, 0, 90), (cx0 + so, cy0 + so * 2, cx1 + so, cy1 + so * 2), cimg.getchannel("A"))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(so * 1.5)))
    img.alpha_composite(cimg, (cx0, cy0))
    lay = dict(W=W, H=H, kind=kind, month=month, start=start, art=a_box, core=core,
               art_box=[int(W * ax0), int(H * atop), int(W * ax1), gy], card=[cx0, cy0, cx1, cy1], **info)
    return img.convert("RGB"), lay

def build_walls(S, here, preset="standard"):
    P = WPRESETS[preset]; out = os.path.join(here, P["out"])
    arts = [CL.trim(mo["art"](P["k"])) for mo in S.MONTH_ART]
    log = dict(ip=S.ID, version=WALL_VERSION, year=L.YEAR, preset=preset, walls=[])
    for kind in ("phone", "desktop"):
        for (W, H) in P[kind]:
            for start in P["starts"]:
                sub = f"{kind}_{W}x{H}_{start}"
                for mi, mo in enumerate(S.MONTH_ART, 1):
                    img, lay = wallpaper(S, arts[mi - 1], mi, start, W, H, kind, mo["colour"])
                    fn = f"{sub}/{S.ID}_{L.YEAR}_{mi:02d}_{L.MONTHS[mi - 1].lower()}.jpg"
                    os.makedirs(os.path.join(out, sub), exist_ok=True)
                    img.save(os.path.join(out, fn), quality=93, subsampling=0, optimize=True)
                    lay["file"] = os.path.relpath(os.path.join(out, fn), here); log["walls"].append(lay)
    os.makedirs(os.path.join(here, "source"), exist_ok=True)
    json.dump(log, open(os.path.join(here, "source", f"walls_log_{preset}.json"), "w"), indent=1)
    sheet(S, here, log, preset)
    return log

def sheet(S, here, log, preset):
    """visual check: 12 phones (Sunday, first phone size) with the UI safe zones on January, 12 desktops, Monday sample"""
    import sys; sys.path.insert(0, os.path.join(L.HERE, "..", "digital")); import digilib as D
    walls = log["walls"]
    first_phone = next(w for w in walls if w["kind"] == "phone"); fp = (first_phone["W"], first_phone["H"])
    ph = [w for w in walls if w["kind"] == "phone" and (w["W"], w["H"]) == fp and w["start"] == "sun"]
    dk = [w for w in walls if w["kind"] == "desktop" and w["start"] == "sun"]
    other = [w for w in walls if w["kind"] == "phone" and (w["W"], w["H"]) != fp][:1] + [w for w in walls if w["start"] == "mon" and w["kind"] == "desktop"][:1]
    o = lambda w: Image.open(os.path.join(here, w["file"]))
    rows = [[(D.safe_overlay(o(ph[0]), "phone"), "safe zones")] + [(o(w), L.MONTHS[w["month"] - 1][:3]) for w in ph[:6]],
            [(o(w), L.MONTHS[w["month"] - 1][:3]) for w in ph[6:]],
            [(D.safe_overlay(o(dk[0]), "desktop"), "safe zones")] + [(o(w), L.MONTHS[w["month"] - 1][:3]) for w in dk[:3]],
            [(o(w), L.MONTHS[w["month"] - 1][:3]) for w in dk[3:7]],
            [(o(w), L.MONTHS[w["month"] - 1][:3]) for w in dk[7:]],
            [(o(w), f"{w['W']}x{w['H']} {w['start']}") for w in other]]
    name = "contact_sheet_wallpapers.jpg" if preset == "standard" else f"contact_sheet_wallpapers_{preset}.jpg"
    dst = os.path.join(here, name) if preset == "standard" else os.path.join(here, WPRESETS[preset]["out"], name)
    D.contact_sheet(rows, dst, f"{S.NAME} {L.YEAR} calendar wallpapers v{WALL_VERSION} ({preset})", heights=[700, 700, 400, 400, 400, 600])
