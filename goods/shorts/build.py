#!/usr/bin/env python3
"""X27 goods promo shorts - one command (CONTENT_VERSIONING.md s1):
    python3 build.py --preset {draft|standard|max} [ip ...] [--kinds stickers emoji shop]   then: python3 qa.py --preset <same>
Renders per IP 3 vertical shorts (9:16 MP4, H.264 + AAC) for Reels / YouTube Shorts / TikTok:
  stickers  LINE animated stickers (the product's OWN APNG masters, X19-X21) answering a chat -> 3x3 sticker grid -> end card
  emoji     LINE animated emoji (X16-X18 APNG masters) inline in chat bubbles -> 4x4 emoji grid -> end card
  shop      the IP's 9 goods products = the X26 story posts (launch_kit/social/goods/<ip>/) in a push montage -> end grid
Nothing is redrawn by hand: background + fonts + colours = the IP's canonical code (goods/calendar/<ip>/make_calendar.py via
goods/social/build.py), characters = the products' built files, music + SFX = the IP's canonical sound kit
(ranta/ranta_sound.py, paintparade/marketing/cut.py soundtrack, TheHush/film_kit/gloamrun_sound.py).
Header (kind pill + IP name) and footer (fact + Lanternfold Studio) stay on screen from frame 1 (viewers watch ~3-4 s).
Safe zones: top 250 / bottom 260 px free (story UI), right-aligned content ends 120 px from the right edge (TikTok rail).
Presets: draft 540x960 15 fps (masters/draft) | standard 1080x1920 30 fps (launch_kit/social/goods_shorts/<ip>/) |
         max 2160x3840 30 fps (masters/max, git-ignored; sharper once the products have bigger masters)
"""
import os, sys, json, math, argparse, subprocess, tempfile, datetime, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); GOODS = os.path.dirname(HERE); ROOT = os.path.dirname(GOODS)
WORK = os.path.dirname(ROOT)                                                       # TremenVR, paintparade, TheHush side by side
sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(GOODS, "social"))
import shorts as P
def _load_social():                                                                # goods/social/build.py (X26 helpers), own name
    spec = importlib.util.spec_from_file_location("social_build", os.path.join(GOODS, "social", "build.py"))
    m = importlib.util.module_from_spec(spec); sys.modules["social_build"] = m; spec.loader.exec_module(m); return m
SB = _load_social()
CL = SB.CL
VERSION = "1.0.0"
PRESETS = {"draft": dict(s=0.5, fps=15, crf=26, out=os.path.join(HERE, "masters", "draft")),
           "standard": dict(s=1.0, fps=30, crf=20, out=os.path.join(ROOT, "launch_kit", "social", "goods_shorts")),
           "max": dict(s=2.0, fps=30, crf=18, out=os.path.join(HERE, "masters", "max"))}
W0, H0 = 1080, 1920
LAY = dict(pill=262, title=(334, 530), panel=(40, 556, 1040, 1566), foot=1592, rail=120)   # 1080-wide units
XF = 0.22                                                                          # crossfade between segments (s)
WHITE = (255, 255, 255)

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def pop(x, start=0.0):
    """scale for a pop-in: start -> small overshoot -> 1 over x in 0..1 (ease-out-back)"""
    x = min(1, max(0, x)); c1 = 1.4; c3 = c1 + 1
    return max(0.01, start + (1 - start) * (1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2))

# ---------------------------------------------------------------- APNG loops (the products' own files)
_anim = {}
def anim(path):
    if path not in _anim:
        im = Image.open(path); fr = []
        for i in range(getattr(im, "n_frames", 1)):
            im.seek(i); fr.append((im.convert("RGBA").copy(), max(0.02, (im.info.get("duration") or 100) / 1000)))
        _anim[path] = fr
    return _anim[path]

_scaled = {}
def anim_scaled(path, box_w, box_h):
    """frames scaled to fit (box_w, box_h), one shared scale for the whole loop (no jitter)"""
    key = (path, int(box_w), int(box_h))
    if key not in _scaled:
        fr = anim(path); w, h = fr[0][0].size; k = min(box_w / w, box_h / h)
        sz = (max(1, round(w * k)), max(1, round(h * k)))
        _scaled[key] = [(f.resize(sz, Image.LANCZOS), d) for f, d in fr]
    return _scaled[key]

def frame_at(frames, t):
    tot = sum(d for _, d in frames); t = max(0.0, t) % tot
    for f, d in frames:
        if t < d: return f
        t -= d
    return frames[-1][0]

def by_name(product, ip, sub):
    """name -> master APNG path (masters/standard: 640x540 stickers / 360x360 emoji)"""
    d = os.path.join(GOODS, product, ip)
    lst = json.load(open(os.path.join(d, "source", "sticker_list.json" if product == "line_anim" else "emoji_list.json")))
    items = lst["stickers" if product == "line_anim" else "emoji"]
    out = {}
    for k, v in items.items():
        p = os.path.join(d, "masters", "standard", f"{k}.png")
        out[v["name"]] = p if os.path.exists(p) else os.path.join(d, sub, f"{k}.png")
    return out

def scaled_alpha(img, k):
    if k >= 0.999 and k <= 1.001: return img
    return img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.BILINEAR)

def put(base, img, cx, cy, k=1.0, alpha=1.0):
    im = scaled_alpha(img, k)
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# ---------------------------------------------------------------- chat pieces
class Kit:
    def __init__(self, ip, s):
        self.ip, self.s = ip, s; self.S = SB.ipmod(ip)
        self.acc = tuple(self.S.ACCENT); ink = self.S.INK; self.ink = tuple(ink[:3])
        self.font = self.S.FONT; self._b = {}
    def u(self, v): return int(round(v * self.s))
    def f(self, size): return CL.font(self.font, size * self.s)
    def bubble(self, text, side, emoji=None, t_since=0.0):
        """chat bubble with text + inline animated emoji tokens {name}; emoji-only -> big emoji, no bubble"""
        import re
        toks = [x for x in re.split(r"(\{[a-z_]+\})", text) if x]
        only = all(x.startswith("{") for x in toks)
        if only:
            sz = self.u(250); gap = self.u(16)
            out = Image.new("RGBA", (len(toks) * sz + (len(toks) - 1) * gap, sz), (0, 0, 0, 0))
            for i, tk in enumerate(toks):
                fr = anim_scaled(emoji[tk[1:-1]], sz, sz)
                im = frame_at(fr, t_since - i * 0.12)
                k = pop((t_since - i * 0.12) / 0.32, 0.0) if t_since - i * 0.12 < 0.32 else 1.0
                if t_since - i * 0.12 < 0: continue
                put(out, im, i * (sz + gap) + sz / 2, sz / 2, k)
            return out
        fs = 66; f = self.f(fs); esz = self.u(150); padx, pady = self.u(34), self.u(22)
        d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
        widths = [esz + self.u(6) if tk.startswith("{") else d0.textlength(tk, font=f) for tk in toks]
        bw = int(sum(widths) + 2 * padx); bh = int(max(esz, self.u(fs * 1.25)) + 2 * pady)
        fill = (238, 238, 243, 255) if side == "L" else self.acc + (255,)
        col = self.ink if side == "L" else WHITE
        out = SB.rounded(bw, bh, bh // 2 if bh < self.u(170) else self.u(44), fill)
        d = ImageDraw.Draw(out); x = padx
        for tk, w in zip(toks, widths):
            if tk.startswith("{"):
                im = frame_at(anim_scaled(emoji[tk[1:-1]], esz, esz), t_since)
                out.alpha_composite(im, (int(x + (w - im.width) / 2), int((bh - im.height) / 2)))
            else:
                d.text((x, bh / 2), tk, font=f, fill=col, anchor="lm")
            x += w
        return out
    def typing(self, t):
        w, h = self.u(150), self.u(84); out = SB.rounded(w, h, h // 2, (238, 238, 243, 255)); d = ImageDraw.Draw(out)
        for i in range(3):
            yy = h / 2 - self.u(9) * max(0, math.sin((t * 7 - i * 0.9)))
            r = self.u(10); cx = w / 2 + (i - 1) * self.u(32)
            d.ellipse((cx - r, yy - r, cx + r, yy + r), fill=(150, 150, 160, 255))
        return out

# ---------------------------------------------------------------- segments: fn(local_t) -> RGBA panel (PW x PH)
def seg_hook_sticker(K, PW, PH, path):
    fr = anim_scaled(path, K.u(820), K.u(700))
    sh = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); a0 = fr[0][0]
    sh.paste((0, 0, 0, 70), ((PW - a0.width) // 2 + K.u(8), (PH - a0.height) // 2 + K.u(16)), a0.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(K.u(14)))
    def f(t):
        out = sh.copy(); put(out, frame_at(fr, t), PW / 2, PH / 2, pop(t / 0.35, 0.86)); return out
    return f

def seg_hook_emoji(K, PW, PH, paths):
    sz = K.u(300); frs = [anim_scaled(p, sz, sz) for p in paths]
    def f(t):
        out = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); card = SB.rounded(PW - K.u(60), K.u(420), K.u(60), (255, 255, 255, 235), outline=K.acc + (110,), ow=max(1, K.u(4)))
        out.alpha_composite(card, (K.u(30), PH // 2 - card.height // 2))
        for i, fr in enumerate(frs):
            ti = t - i * 0.14
            if ti < 0 and i: continue
            bob = math.sin(t * 5 + i * 1.3) * K.u(10)
            put(out, frame_at(fr, ti), PW / 2 + (i - 1) * K.u(310), PH / 2 + bob, pop(ti / 0.3, 0.6 if i == 0 else 0))
        return out
    return f

def seg_chat(K, PW, PH, msgs, emoji=None, t0=0.0):
    """msgs: list of dict(t, side, kind='text'|'sticker'|'typing', text/path, until) in short time; t0 = segment start"""
    msgs = [dict(m, t=m["t"] - t0, until=m.get("until", 1e9) - t0) for m in msgs]
    pad = K.u(34); right = PW - K.u(LAY["rail"] - 40) - pad                   # right edge kept clear of the TikTok rail
    card = SB.rounded(PW, PH, K.u(44), (255, 255, 255, 242), outline=K.acc + (110,), ow=max(1, K.u(4)))
    stick_h = K.u(420)
    def render_msg(m, tl):
        if m["kind"] == "typing": return K.typing(tl)
        if m["kind"] == "text": return K.bubble(m["text"], m["side"], emoji, tl)
        fr = anim_scaled(m["path"], K.u(500), stick_h); return frame_at(fr, tl)
    fade = Image.new("L", (PW, PH), 255); fd = ImageDraw.Draw(fade)
    for yy in range(pad + K.u(10)): fd.line((0, yy, PW, yy), fill=int(255 * ease(yy / (pad + K.u(10)))))
    def f(t):
        out = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); vis = []
        for m in msgs:
            if m["t"] <= t < m.get("until", 1e9): vis.append(m)
        ims = [(m, render_msg(m, t - m["t"])) for m in vis]
        heights = [stick_h if m["kind"] == "sticker" else max(im.height, K.u(84)) for m, im in ims]; heights = [h + (K.u(16) if m["kind"] == "text" else 0) for (m, _), h in zip(ims, heights)]
        gap = K.u(30); total = sum(heights) + gap * (len(heights) - 1) if heights else 0
        # scroll: newest at the bottom once the card is full; eased by the newest message's age
        inner = PH - 2 * pad; over = max(0, total - inner)
        if ims:
            last_h = heights[-1] + gap; age = t - ims[-1][0]["t"]
            over = max(0, over - last_h * (1 - ease(age / 0.28))) if over > 0 else 0
        y = pad - over
        for (m, im), hh in zip(ims, heights):
            age = t - m["t"]
            if m["kind"] == "sticker":
                k = pop(age / 0.32, 0.3); cx = (right - im.width / 2) if m["side"] == "R" else pad + im.width / 2
                put(out, im, cx, y + hh / 2, k)
            else:
                a = ease(age / 0.2); dy = K.u(30) * (1 - a)
                x = pad if m["side"] == "L" else right - im.width
                tmp = im if a >= 1 else im.copy()
                if a < 1: tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * a)))
                out.alpha_composite(tmp, (int(x), int(y + dy + (hh - im.height) / 2)))
            y += hh + gap
        a = out.getchannel("A"); out.putalpha(Image.composite(a, Image.new("L", a.size, 0), fade))   # scrolled-off messages fade at the top
        c = card.copy(); c.alpha_composite(out); return c
    return f

def seg_grid(K, PW, PH, paths, cols, rows, stagger=0.06):
    card = SB.rounded(PW, PH, K.u(44), (255, 255, 255, 242), outline=K.acc + (110,), ow=max(1, K.u(4)))
    pad = K.u(26); cw = (PW - 2 * pad) / cols; ch = (PH - 2 * pad) / rows
    frs = [anim_scaled(p, cw * 0.94, ch * 0.94) for p in paths]
    def f(t):
        out = card.copy()
        for i, fr in enumerate(frs):
            ti = t - i * stagger
            if ti < 0: continue
            c, r = i % cols, i // cols
            put(out, frame_at(fr, ti), pad + (c + 0.5) * cw, pad + (r + 0.5) * ch, pop(ti / 0.3, 0.2))
        return out
    return f

def seg_end(K, PW, PH, path, words):
    fr = anim_scaled(path, K.u(640), K.u(560))
    line, _ = CL.fit_text([words], K.font, int(PW * 0.8), K.u(120), K.acc, WHITE, max_size=K.u(96), sw_ratio=0.09)
    pl = SB.pill("Link in bio", K.S, K.s * 1.25, K.acc, WHITE)
    def f(t):
        out = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        put(out, line, PW / 2, K.u(80), 1.0, ease(t / 0.25))
        put(out, frame_at(fr, t), PW / 2, PH / 2 + K.u(10), pop(t / 0.32, 0.8))
        put(out, pl, PW / 2, PH - K.u(70), pop((t - 0.15) / 0.3, 0.0) if t > 0.15 else 0.01)
        return out
    return f

def seg_tiles(K, PW, PH, tiles, words=None):
    """shop end/hook: 3x3 tiles = each product's X26 story panel"""
    pad = K.u(18); cw = (PW - 2 * pad) / 3; ch = (PH - 2 * pad - (K.u(110) if words else 0)) / 3
    ims = [SB.clip_round(SB.fit(t, cw * 0.94, ch * 0.94).convert("RGBA"), K.u(22)) for t in tiles]
    pl = SB.pill("Link in bio", K.S, K.s * 1.2, K.acc, WHITE) if words else None
    def f(t):
        out = SB.rounded(PW, PH, K.u(44), (255, 255, 255, 238), outline=K.acc + (110,), ow=max(1, K.u(4)))
        for i, im in enumerate(ims):
            ti = t - i * 0.05
            if ti < 0: continue
            c, r = i % 3, i // 3
            put(out, im, pad + (c + 0.5) * cw, pad + (r + 0.5) * ch, pop(ti / 0.3, 0.3))
        if pl is not None: put(out, pl, PW / 2, PH - K.u(70), pop((t - 0.3) / 0.3, 0.0) if t > 0.3 else 0.01)
        return out
    return f

# ---------------------------------------------------------------- one short = static base + timed segments (+ full-frame overrides)
def base_frame(K, kind):
    s = K.s; W, H = int(W0 * s), int(H0 * s); u = K.u
    img = K.S.bg(W, H, 0, 300).convert("RGBA")
    if img.size != (W, H): img = img.resize((W, H), Image.LANCZOS)
    k = P.KINDS[kind]
    p = SB.pill(k["pill"], K.S, s, K.acc, WHITE); img.alpha_composite(p, ((W - p.width) // 2, u(LAY["pill"])))
    t, _ = CL.fit_text([P.IPNAME[K.ip]], K.font, int(W * 0.86), u(LAY["title"][1] - LAY["title"][0]), K.acc, WHITE, max_size=u(170), sw_ratio=0.09)
    ty = u(LAY["title"][0]) + (u(LAY["title"][1] - LAY["title"][0]) - t.height) // 2
    img.alpha_composite(t, ((W - t.width) // 2, ty))
    fact = k["fact"].format(n=P.ANIM_N[K.ip]); fy = u(LAY["foot"])
    img.alpha_composite(SB.rounded(W - u(80), u(62), u(31), (255, 255, 255, 225)), (u(40), fy))
    d = ImageDraw.Draw(img)
    d.text((u(72), fy + u(31)), fact, font=K.f(34), fill=K.ink, anchor="lm")
    d.text((W - u(72), fy + u(31)), "Lanternfold Studio", font=K.f(28), fill=K.acc, anchor="rm")
    return img, dict(title=[(W - t.width) // 2, ty, (W + t.width) // 2, ty + t.height], foot=[u(40), fy, W - u(40), fy + u(62)])

def plan(K, kind):
    """-> (segments [(t0, t1, fn)], full-frame overrides [(t0, t1, fn)], sound events [(t, name)], duration)"""
    x0, y0, x1, y1 = [K.u(v) for v in LAY["panel"]]; PW, PH = x1 - x0, y1 - y0; ip = K.ip
    segs, ev = [], []
    if kind == "stickers":
        st = by_name("line_anim", ip, "stickers"); main = st[P.STICKER_MAIN[ip]]
        segs.append((0.0, 1.6, seg_hook_sticker(K, PW, PH, main))); ev.append((0.02, "pop"))
        t = 1.6; msgs = []
        for txt, name in P.STICKER_CHAT[ip]:
            msgs.append(dict(t=t, kind="typing", side="L", until=t + 0.35))
            if txt is None:                                               # the Hush "sends" a sticker (never speaks)
                msgs.append(dict(t=t + 0.35, kind="sticker", side="L", path=st[name])); ev += [(t + 0.25, "hush")]; t += 1.9; continue
            msgs.append(dict(t=t + 0.35, kind="text", side="L", text=txt)); ev.append((t + 0.35, "msg"))
            msgs.append(dict(t=t + 0.85, kind="sticker", side="R", path=st[name])); ev.append((t + 0.85, "pop"))
            t += 2.0
        segs.append((1.6, t, seg_chat(K, PW, PH, msgs, t0=1.6)))
        g = [st[n] for n in P.STICKER_GRID[ip]]
        segs.append((t, t + 2.4, seg_grid(K, PW, PH, g, 3, 3))); ev += [(t + i * 0.06, "tick") for i in range(9)]; t += 2.4
        segs.append((t, t + 2.0, seg_end(K, PW, PH, main, P.END_LINE[ip]))); ev.append((t, "end")); t += 2.0
        return segs, [], ev, t
    if kind == "emoji":
        em = by_name("line_emoji_anim", ip, "emoji")
        segs.append((0.0, 1.5, seg_hook_emoji(K, PW, PH, [em[n] for n in P.EMOJI_HOOK[ip]]))); ev += [(0.02, "pop"), (0.16, "pop"), (0.30, "pop")]
        t = 1.5; msgs = []
        for side, txt in P.EMOJI_CHAT[ip]:
            if side == "L":
                msgs.append(dict(t=t, kind="typing", side="L", until=t + 0.3)); t += 0.3
            msgs.append(dict(t=t, kind="text", side=side, text=txt)); ev.append((t, "msg" if not txt.startswith("{") else "pop")); t += 1.15
        t += 0.3
        segs.append((1.5, t, seg_chat(K, PW, PH, msgs, em, t0=1.5)))
        names = [n for n in em if n not in P.EMOJI_GRID_SKIP.get(ip, [])]
        g = [em[n] for n in SB.pick(names, 16)]
        segs.append((t, t + 2.4, seg_grid(K, PW, PH, g, 4, 4, 0.04))); ev += [(t + i * 0.04, "tick") for i in range(0, 16, 2)]; t += 2.4
        segs.append((t, t + 2.0, seg_end(K, PW, PH, em[P.EMOJI_HOOK[ip][0]], P.END_LINE[ip]))); ev.append((t, "end")); t += 2.0
        return segs, [], ev, t
    # shop: hook tiles -> 9 full-frame story posts (push) -> end tiles
    stories = [Image.open(os.path.join(ROOT, "launch_kit", "social", "goods", ip, f"{k}-{ip}_story_1080x1920.jpg")).convert("RGB") for k in P.SHOP]
    tiles = [im.crop((40, 556, 1040, 1566)) for im in stories]
    W, H = int(W0 * K.s), int(H0 * K.s)
    stories = [im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im for im in stories]
    segs.append((0.0, 1.3, seg_tiles(K, PW, PH, tiles))); ev.append((0.02, "pop"))
    t = 1.3; full = []; SL = 1.25; PUSH = 0.22
    def slide_fn(i, t0):
        def f(t):
            lt = t - t0; z = 1.0 + 0.03 * lt / SL
            def zoom(im):
                if z <= 1.0005: return im
                w2, h2 = int(W * z), int(H * z); big = im.resize((w2, h2), Image.BILINEAR)
                return big.crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
            cur = zoom(stories[i])
            if lt < PUSH:                                             # push in from the right over the previous slide/frame
                a = ease(lt / PUSH); off = int(W * (1 - a))
                prev = stories[i - 1] if i else None
                canvas = Image.new("RGB", (W, H)) if prev is None else prev.copy()
                if prev is None: return None, (off, cur)
                canvas.paste(prev.crop((0, 0, W, H)), (off - W, 0)); canvas.paste(cur, (off, 0)); return canvas, None
            return cur, None
        return f
    for i in range(len(stories)):
        full.append((t, t + SL, slide_fn(i, t))); ev.append((t, "slide")); t += SL
    segs.append((t, t + 1.9, seg_tiles(K, PW, PH, tiles, words=True))); ev.append((t, "end")); t += 1.9
    return segs, full, ev, t

# ---------------------------------------------------------------- audio (canonical kits)
def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def audio(ip, dur, ev, path):
    if ip == "ranta":
        RS = load_mod("ranta_sound", os.path.join(ROOT, "ranta", "ranta_sound.py"))
        S = RS.Score(dur + 0.6, seed=27)
        beat = 0.6; bars = [([60, 64, 67], 48), ([57, 60, 64], 45), ([53, 57, 60], 41), ([55, 59, 62], 43)]
        t = 0.0; i = 0
        while t < dur:
            ns, b = bars[i % 4]; S.add(S.pad(ns, beat * 4), t, 0.10); S.add(S.bass(b, min(3, beat * 4)), t, 0.16); t += beat * 4; i += 1
        S.play(RS.THEME, 0.15, 0.3, 0.10); S.play(RS.THEME_B, 4.0, 0.3, 0.08)
        for tt, n in ev:
            if n == "pop": S.add(S.boing(300, 700, 0.3), tt, 0.16, 0.2)
            elif n == "msg": S.add(S.tok(1300), tt, 0.10, -0.2)
            elif n == "tick": S.add(S.musicbox(RS.PENTA[int(tt * 7) % 6 + 2], 0.8, 4), tt, 0.06, 0.3)
            elif n == "slide": S.add(S.tok(900), tt, 0.08)
            elif n == "end": S.share_ting(tt + 0.1, 0.45)                         # CANON signature: THE SHARE ting
        S.write(path); return
    if ip == "plink":
        cut = load_mod("plink_cut", os.path.join(WORK, "paintparade", "marketing", "cut.py"))
        m = {"pop": dict(k="p", v=22), "msg": dict(k="p", v=6), "tick": dict(k="p", v=30), "slide": dict(k="board"), "end": dict(k="clear")}
        a = cut.soundtrack([dict(m[n], t=tt) for tt, n in ev if n in m], dur)[: int((dur + 0.5) * cut.SR)]
        t = np.arange(len(a)) / cut.SR; a = a * np.clip((dur + 0.4 - t) / 0.8, 0, 1) * 0.9
        st = (np.stack([a, a], 1) * 32767).astype(np.int16)
        import wave
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(cut.SR); w.writeframes(st.tobytes())
        return
    GS = load_mod("gloamrun_sound", os.path.join(WORK, "TheHush", "film_kit", "gloamrun_sound.py"))
    S = GS.Score(dur + 0.6, seed=27)
    S.train_rhythm(0.0, dur, 0.42, 0.07); S.add(S.drone(dur, 38), 0, 0.22)
    S.play(GS.THEME, 0.15, 0.34, 0.16)
    for tt, n in ev:
        if n == "pop": S.add(S.pluck(81), tt, 0.16, 0.2)
        elif n == "msg": S.add(S.clack(), tt, 0.10, -0.2)
        elif n == "tick": S.add(S.pluck(74 + int(tt * 5) % 3 * 3), tt, 0.07)
        elif n == "slide": S.add(S.clack(), tt, 0.12)
        elif n == "hush": S.add(S.shh(1.4), tt, 0.4)
        elif n == "end": S.play(GS.THEME_HOPE, tt + 0.05, 0.3, 0.16); S.add(S.whistle(0.9), tt + 1.0, 0.25)
    S.write(path)

# ---------------------------------------------------------------- render
def render_short(ip, kind, pr):
    K = Kit(ip, pr["s"]); base, lay = base_frame(K, kind)
    segs, full, ev, dur = plan(K, kind)
    W, H = base.size; fps = pr["fps"]; n = int(round(dur * fps))
    x0, y0 = K.u(LAY["panel"][0]), K.u(LAY["panel"][1])
    out = os.path.join(pr["out"], ip, f"{P.short_id(ip, kind)}_{W}x{H}.mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, "a.wav"); audio(ip, dur, ev, wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(pr["crf"]), "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    stills = {}; want = {0, n // 4, n // 2, (3 * n) // 4, n - 1}
    for i in range(n):
        t = i / fps; frame = None
        for t0, t1, fn in full:
            if t0 <= t < t1:
                c, push = fn(t)
                if c is None:                                         # first slide pushes over the last panel frame
                    off, cur = push; prev = base.copy()
                    prev.alpha_composite(segs[0][2](min(t, segs[0][1] - 1e-3)), (x0, y0)); prev = prev.convert("RGB")
                    c = prev.copy(); c.paste(prev, (off - W, 0)); c.paste(cur, (off, 0))
                frame = c; break
        if frame is None:
            j = max(k for k, sg in enumerate(segs) if sg[0] <= t + 1e-9) if any(sg[0] <= t + 1e-9 for sg in segs) else 0
            t0, t1, fn = segs[j]; panel = fn(t - t0)
            prev_full = [f for f in full if abs(f[1] - t0) < 1e-6]
            if j > 0 and t - t0 < XF and not prev_full and abs(segs[j - 1][1] - t0) < 1e-6:
                a = ease((t - t0) / XF); pp = segs[j - 1][2](t - segs[j - 1][0])
                fa = base.copy(); fa.alpha_composite(pp, (x0, y0)); fb = base.copy(); fb.alpha_composite(panel, (x0, y0))
                frame = Image.blend(fa, fb, a)                       # blend whole frames (RGBA panel blend greys the card)
            else:
                frame = base.copy(); frame.alpha_composite(panel, (x0, y0))
            if prev_full and t - t0 < XF:                            # fade from the last slide into the end grid
                a = ease((t - t0) / XF); last = prev_full[0][2](t0 - 1e-3)[0]
                frame = Image.blend(last.convert("RGBA"), frame, a)
            frame = frame.convert("RGB")
        ff.stdin.write(frame.tobytes())
        if i in want: stills[i] = frame
    ff.stdin.close(); rc = ff.wait()
    if rc: raise SystemExit(f"ffmpeg failed for {out}")
    sd = os.path.join(HERE, "source", "stills", pr["name"]); os.makedirs(sd, exist_ok=True)
    for i, im in stills.items():
        im.resize((W // 4 if W > 1000 else W // 2, H // 4 if W > 1000 else H // 2)).save(os.path.join(sd, f"{P.short_id(ip, kind)}_{i:04d}.jpg"), quality=85)
    return dict(ip=ip, kind=kind, file=os.path.relpath(out, ROOT), W=W, H=H, fps=fps, frames=n, dur=round(dur, 3),
                events=[[round(a, 3), b] for a, b in ev], panel=[x0, y0, K.u(LAY["panel"][2]), K.u(LAY["panel"][3])], **lay)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard", choices=PRESETS)
    ap.add_argument("--kinds", nargs="*"); a = ap.parse_args()
    ips = a.ips or P.IPS
    if len(ips) > 1:                                                  # one process per IP (IP pipelines share module names)
        rc = 0
        for ip in ips:
            rc |= subprocess.run([sys.executable, __file__, ip, "--preset", a.preset] + (["--kinds", *a.kinds] if a.kinds else [])).returncode
        merge(a.preset); sys.exit(rc)
    ip = ips[0]; pr = dict(PRESETS[a.preset], name=a.preset)
    src = os.path.join(HERE, "source"); os.makedirs(src, exist_ok=True)
    lf = os.path.join(src, f"build_log_{a.preset}_{ip}.json")
    old = {x["kind"]: x for x in json.load(open(lf))["shorts"]} if os.path.exists(lf) else {}
    for kind in a.kinds or P.ORDER:
        r = render_short(ip, kind, pr); old[kind] = r; print("ok", r["file"], r["dur"], "s")
    json.dump(dict(version=VERSION, preset=a.preset, date=str(datetime.date.today()), shorts=[old[k] for k in P.ORDER if k in old]), open(lf, "w"), indent=1)
    merge(a.preset)

def merge(preset):
    src = os.path.join(HERE, "source"); allv = []
    for ip in P.IPS:
        f = os.path.join(src, f"build_log_{preset}_{ip}.json")
        if os.path.exists(f): allv += json.load(open(f))["shorts"]
    json.dump(dict(version=VERSION, preset=preset, date=str(datetime.date.today()), shorts=allv), open(os.path.join(src, f"build_log_{preset}.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
