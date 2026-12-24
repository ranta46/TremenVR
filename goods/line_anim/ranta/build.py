"""LINE animated stickers "Ranta" (X19) - 24 APNG stickers 320x270 + main 240x240 APNG + tab 96x74, transparent.
Spec used (LINE Creators Market animated stickers, as known 2026-12; the guideline page could not be re-read from the
build machine on 2026-12-25 -> VERIFY on launch day at creator.line.me/en/guideline/animationsticker/):
  APNG, max 320x270 (we use exactly 320x270), 5-20 frames, playback 1-4 s, loops 1-4, total <= 4 s,
  <= 300 KB per file, set of 8 / 16 / 24, main image 240x240 APNG, tab 96x74 PNG, transparent background, ~10 px margin.
Motion = the X16 animated-emoji specs (goods/line_emoji_anim/ranta/build.py: canon state as a function of loop phase p,
frame 1 = clearest pose), so emoji and stickers move the same way. What the sticker size adds:
  * props stay where the motion spec puts them (no shrinking into a square) -> roomier, film-like staging
  * one simple English word per sticker (canon: ASCII only), placed by a search that keeps Ranta as big as possible
    and never lets the word touch Ranta or a prop on ANY frame
  * one fixed crop per loop (union of all frames + word) -> no jitter, no rescale
Usage: python3 build.py --preset {draft|standard|max} [ids...]
  draft    = stickers/*.png only
  standard = + main.png + tab.png + masters/standard/NNN.png (640x540 APNG, 2x, lossless)
  max      = + masters/max/NNN/ffff.png native frames (not committed; deterministic)
"""
import os, sys, math, argparse, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_p = os.path.join(HERE, "..", "..", "line_emoji_anim", "ranta", "build.py")
_s = importlib.util.spec_from_file_location("ranta_emoji_anim", _p); A = importlib.util.module_from_spec(_s); _s.loader.exec_module(A)
M, E, B = A.M, A.E, A.B
W_, H_, MARGIN = 320, 270, 10
BORDER = 30            # white die-cut in working px (same as the emoji set)
GAP = 40               # min working-px gap between the word and any art pixel on any frame
INK = M.INK
ORANGE, GOLD, PINK, BLUE, GREEN, RED, LILAC = M.ORANGE, M.GOLD, M.PINK, M.BLUE, M.GREEN, (240, 90, 90), (170, 140, 220)

# id order = X16 order; word, colour, working size (cap height ~0.72 x size), tilt
WORDS = {
 "hi": ("Hi!", ORANGE, 260, 6), "yay": ("Yay!", ORANGE, 280, 0), "haha": ("Haha!", ORANGE, 250, -6),
 "love": ("Love it!", PINK, 210, 0), "cry": ("Sad...", BLUE, 220, 4), "wow": ("Wow!", GOLD, 280, 6),
 "surprised": ("Oh!", RED, 230, -6), "question": ("Huh?", BLUE, 260, 6), "hmm": ("Hmm...", LILAC, 230, 0),
 "sleepy": ("So sleepy", BLUE, 200, 0), "shy": ("Hehe", PINK, 250, 4), "glow": ("Glow on.", GOLD, 210, 0),
 "thanks": ("Thank you!", PINK, 200, 0), "ok": ("OK!", GREEN, 260, -6), "no": ("No...", RED, 240, -4),
 "go": ("Let's go!", ORANGE, 210, -4), "nervous": ("Uh-oh...", BLUE, 210, 0), "cold": ("So cold!", BLUE, 210, 0),
 "shocked": ("What?!", RED, 240, 8), "jump": ("Woo-hoo!", ORANGE, 210, -4), "for_you": ("For you", PINK, 220, 0),
 "good_night": ("Good night", BLUE, 200, 0), "with_hoshi": ("Look!", GOLD, 260, 6), "hoshi": ("Twinkle!", GOLD, 220, 0),
}

def word_tile(s, col, size, rot):
    E.check_english(s)
    f = M.fnt(size); sw = max(6, size // 9)
    tmp = Image.new("RGBA", (int(size * len(s) * 0.9 + 200), int(size * 2.0)), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((tmp.width / 2, tmp.height / 2), s, font=f, fill=col + (255,), anchor="mm", stroke_width=sw, stroke_fill=INK + (255,))
    if rot: tmp = tmp.rotate(rot, resample=Image.BICUBIC, expand=True)
    return tmp.crop(tmp.getbbox())

PULL = 0.8             # props are drawn 0.8x and pulled 20 % toward Ranta (static set: HERO 1.32) -> Ranta reads bigger
def _pull(im, c):
    """scale a prop layer by PULL about the fixed point c (same transform on every frame -> no jitter)"""
    w, h = round(im.width * PULL), round(im.height * PULL)
    sm = im.resize((w, h), Image.LANCZOS); o = Image.new("RGBA", im.size, (0, 0, 0, 0))
    o.alpha_composite(sm, (round(c[0] - c[0] * PULL), round(c[1] - c[1] * PULL))); return o

def raw_frames(sp):
    c = (A.FX, A.FY - 430)                          # middle of Ranta's body (Hoshi hero: middle of the star)
    if sp["name"] == "hoshi": c = (A.FX, A.FY - 600)
    out = []
    for k in range(sp["n"]):
        back, hero, front = A.layers(sp, k / sp["n"])
        img = _pull(back, c); img.alpha_composite(hero); img.alpha_composite(_pull(front, c)); out.append(img)
    return out

def _fitk(box): return min((W_ - 2 * MARGIN) / (box[2] - box[0] + 2 * BORDER), (H_ - 2 * MARGIN) / (box[3] - box[1] + 2 * BORDER))

def place_word(frames, tile, bob):
    """search word positions on a 10-px grid (on a 1/4 mask): never within GAP of art on any frame (incl. its bob),
    choose the position that gives the biggest final scale; ties -> nearer to the art centre"""
    q = 4
    U = np.zeros((A.CH // q, A.CW // q), bool)
    for f in frames: U |= np.array(f.getchannel("A").resize((A.CW // q, A.CH // q)))[...] > 8
    ab = Image.fromarray(U.astype(np.uint8) * 255).getbbox(); ab = tuple(v * q for v in ab)
    Ud = ndimage.binary_dilation(U, iterations=GAP // q + 1)
    tw, th = tile.size; tm = np.array(tile.getchannel("A").resize((max(1, tw // q), max(1, th // q)))) > 8
    tm = ndimage.binary_dilation(tm, iterations=int(bob / q) + 1) if bob else tm
    mh, mw = tm.shape; best = None
    cx, cy = (ab[0] + ab[2]) / 2, (ab[1] + ab[3]) / 2
    for y in range(max(0, ab[1] - th - GAP - 40), min(A.CH - th, ab[3] + GAP + 40), 10):
        for x in range(max(0, ab[0] - tw - GAP - 40), min(A.CW - tw, ab[2] + GAP + 40), 10):
            yy, xx = y // q, x // q
            if yy + mh > Ud.shape[0] or xx + mw > Ud.shape[1]: continue
            if (Ud[yy:yy + mh, xx:xx + mw] & tm).any(): continue
            box = (min(ab[0], x), min(ab[1], y - bob), max(ab[2], x + tw), max(ab[3], y + th + bob))
            sc = (round(_fitk(box), 4), -abs(x + tw / 2 - cx) - abs(y + th / 2 - cy))
            if best is None or sc > best[0]: best = (sc, x, y, box)
    return best

def build(sp):
    frames = raw_frames(sp)
    s, col, size, rot = WORDS[sp["name"]]
    best = None
    for k in (1.0, 0.85, 0.72):                     # smaller word only if it lets Ranta grow by > 6 %
        tile = word_tile(s, col, int(size * k), rot); bob = int(18 * k)
        b = place_word(frames, tile, bob)
        if b and (best is None or b[0][0] > best[0][0][0] * 1.06): best = (b, tile, bob)
    (sc, x, y, box), tile, bob = best
    out = []
    for i, f in enumerate(frames):
        p = i / sp["n"]
        dy = -bob * abs(math.sin(math.pi * p * 2)) if sp["name"] not in ("sleepy", "good_night", "hmm") else 0
        f = f.copy(); f.alpha_composite(tile, (int(x), int(y + dy))); out.append(M.outline(f, BORDER))
    full = A._ubox(out)
    k = _fitk((full[0] + BORDER, full[1] + BORDER, full[2] - BORDER, full[3] - BORDER))
    w, h = W_ / k, H_ / k                 # crop of exactly the target aspect, centred
    cx, cy = (full[0] + full[2]) / 2, (full[1] + full[3]) / 2
    crop = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
    return [f.crop(crop) for f in out], dict(word=s, scale=round(k, 4))

def to_size(im, w, h, margin):
    k = min((w - 2 * margin) / im.width, (h - 2 * margin) / im.height)
    sm = im.convert("RGBa").resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert("RGBA")
    o = Image.new("RGBA", (w, h), (0, 0, 0, 0)); o.alpha_composite(sm, ((w - sm.width) // 2, (h - sm.height) // 2)); return o

def save_apng(frs, path, secs, loops, max_kb=300):
    """X16 saver (lossless, then one shared 256-colour palette); if still over the cap, fewer shared colours"""
    sz = A.save_apng(frs, path, secs, loops, max_kb)
    for ncol in (192, 128, 96, 64):
        if sz <= max_kb * 1024: break
        strip = Image.new("RGBA", (frs[0].width, frs[0].height * len(frs))); [strip.paste(f, (0, k * f.height)) for k, f in enumerate(frs)]
        qs = strip.quantize(ncol, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert("RGBA"); h = frs[0].height
        q = [qs.crop((0, k * h, qs.width, (k + 1) * h)) for k in range(len(frs))]
        q[0].save(path, format="PNG", optimize=True, save_all=True, append_images=q[1:], duration=A.durations(len(q), secs),
                  loop=loops, disposal=1, blend=0, default_image=False); sz = os.path.getsize(path)
    return sz

PRESETS = {"draft": dict(masters=None), "standard": dict(masters=2), "max": dict(masters="native")}
MAIN_ID = 1      # "hi"

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    a = ap.parse_args(); pr = PRESETS[a.preset]
    out = os.path.join(HERE, "stickers"); os.makedirs(out, exist_ok=True)
    ids = a.ids or list(range(1, len(A.SPECS) + 1))
    lp = os.path.join(HERE, "source", "sticker_list.json"); meta = json.load(open(lp))["stickers"] if os.path.exists(lp) else {}
    for i in ids:
        sp = A.SPECS[i - 1]; big, info = build(sp)
        small = [B.clean_alpha(to_size(f, W_, H_, 0)) for f in big]
        kb = save_apng(small, os.path.join(out, f"{i:03d}.png"), sp["secs"], sp["loops"]) // 1024
        if pr["masters"] == 2:
            md = os.path.join(HERE, "masters", "standard"); os.makedirs(md, exist_ok=True)
            A.save_apng([to_size(f, 2 * W_, 2 * H_, 0) for f in big], os.path.join(md, f"{i:03d}.png"), sp["secs"], sp["loops"], max_kb=10 ** 6)
        elif pr["masters"] == "native":
            md = os.path.join(HERE, "masters", "max", f"{i:03d}"); os.makedirs(md, exist_ok=True)
            for k, f in enumerate(big): f.save(os.path.join(md, f"{k:04d}.png"), optimize=True)
        if pr["masters"] and i == MAIN_ID:      # main image: the "Hi!" loop, square 240
            sq = [B.clean_alpha(to_size(f, 240, 240, 8)) for f in big]
            save_apng(sq, os.path.join(HERE, "main.png"), sp["secs"], sp["loops"]); print("main.png")
        meta[f"{i:03d}"] = dict(name=sp["name"], frames=sp["n"], secs=sp["secs"], loops=sp["loops"], **info)
        print(i, sp["name"], info, f"{sp['n']}f {sp['secs']}s x{sp['loops']} {kb}KB", flush=True)
    if a.preset != "draft":
        os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
        json.dump({"preset": a.preset, "stickers": dict(sorted(meta.items()))}, open(lp, "w"), indent=1)
        if not a.ids:
            tab = B.render(B.X("tab", B.R(mouth="smile", flame=1.1)))
            t = Image.new("RGBA", (96, 74), (0, 0, 0, 0)); t.alpha_composite(B.clean_alpha(B.fit_square(tab, 74, 2)), (11, 0))
            t.save(os.path.join(HERE, "tab.png"), optimize=True); print("tab.png")
