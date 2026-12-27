"""LINE animated stickers "Plink" (X20) - 24 APNG stickers 320x270 + main 240x240 APNG + tab 96x74, transparent.
Spec used (LINE Creators Market animated stickers, same as X19 Ranta; guideline page could not be re-read from the build
machine on 2026-12-25 -> VERIFY on launch day at creator.line.me/en/guideline/animationsticker/):
  APNG, max 320x270 (we use exactly 320x270), 5-20 frames, playback 1-4 s, loops 1-4, total <= 4 s,
  <= 300 KB per file, set of 8 / 16 / 24, main image 240x240 APNG, tab 96x74 PNG, transparent background, ~10 px margin.
Motion = the X17 animated-emoji specs (goods/line_emoji_anim/plink/build.py: SPECS / layers, drawn ONLY by the canonical
cairo plink() = paintparade plinkDraw; frame 1 = clearest pose) -> emoji and stickers move the same way. Sticker size adds:
  * props keep the motion spec's staging, scaled 0.8x about Plink's centre (same transform every frame -> no jitter)
  * one simple English word per sticker (canon voice, ASCII only, Fredoka Bold + ink stroke); long words may break into
    two lines - the placement search tries both and keeps whichever lets Plink be biggest, never touching art on ANY frame
  * one fixed 320:270 crop per loop (union of all frames + word) -> no jitter, no rescale
Never the Grey (no grey look-alike). Loud and cheerful, never mean (PLINK.md).
Usage: python3 build.py --preset {draft|standard|max} [ids...]
  draft    = stickers/*.png only
  standard = + main.png + tab.png + masters/standard/NNN.png (640x540 APNG, 2x, lossless)
  max      = + masters/max/NNN/ffff.png native frames (not committed; deterministic)
"""
import os, sys, math, argparse, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_p = os.path.join(HERE, "..", "..", "line_emoji_anim", "plink", "build.py")
_s = importlib.util.spec_from_file_location("plink_emoji_anim", _p); A = importlib.util.module_from_spec(_s); _s.loader.exec_module(A)
B, M = A.B, A.M
W_, H_, MARGIN = 320, 270, 10
BORDER = A.BORDER      # white die-cut in working px (same as the emoji sets)
GAP = 40               # min working-px gap between the word and any art pixel on any frame
PADX, PADY = 450, 350  # working canvas is padded so words can sit beside / above Plink
CW, CH = B.CW + 2 * PADX, B.CH + 2 * PADY
c8 = M.c8
ORANGE, YELLOW, PINK, BLUE, GREEN, RED, VIOLET = (c8(M.ORANGE), c8(M.YELLOW), c8(M.PINK), c8(M.BLUE), c8(M.GREEN), c8(M.RED), c8(M.VIOLET))

# id order = X17 order; word (PLINK.md voice / static set words), colour, working size, tilt
WORDS = {
 "hi": ("Hi!", ORANGE, 270, 6), "yay": ("YES!", ORANGE, 270, 0), "haha": ("Haha!", ORANGE, 250, -6),
 "love": ("Love it!", PINK, 220, 0), "cry": ("Sorry...", BLUE, 220, 4), "wow": ("Wow!", YELLOW, 280, 6),
 "shock": ("NO NO NO!", RED, 210, -4), "question": ("Huh?", BLUE, 260, 6), "hm": ("...hm.", VIOLET, 230, 0),
 "sleepy": ("So tired", BLUE, 210, 0), "smug": ("Told you.", VIOLET, 210, 0), "wink": ("Hehe", PINK, 250, 4),
 "on_fire": ("On fire!", ORANGE, 220, -4), "thanks": ("Thank you!", PINK, 210, 0), "ok": ("OK!", GREEN, 270, -6),
 "no": ("Nope.", RED, 250, -4), "nervous": ("Uh-oh...", BLUE, 220, 0), "cold": ("So cold!", BLUE, 220, 0),
 "pop_it": ("Pop it!", PINK, 250, -6), "party": ("Congrats!", ORANGE, 220, 0), "dizzy": ("Whoa...", VIOLET, 230, 4),
 "hurry": ("Hurry!", RED, 250, -6), "parade": ("Let's parade!", ORANGE, 210, -4), "good_night": ("Good night", BLUE, 210, 0),
}
STILL_WORD = ("hm", "sleepy", "good_night", "smug")      # deadpan / sleepy: the word does not bob

def word_tile(s, col, size, rot):
    M.check_english(s.replace("\n", " "))
    f = ImageFont.truetype(M.FONT, size); sw = max(8, size // 8)
    lines = s.count("\n") + 1
    tmp = Image.new("RGBA", (int(size * max(len(l) for l in s.split("\n")) * 0.9 + 300), int(size * (1.25 * lines + 1))), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).multiline_text((tmp.width / 2, tmp.height / 2), s, font=f, fill=col + (255,), anchor="mm", align="center",
                                       spacing=int(size * 0.05), stroke_width=sw, stroke_fill=M.INK8 + (255,))
    if rot: tmp = tmp.rotate(rot, resample=Image.BICUBIC, expand=True)
    return tmp.crop(tmp.getbbox())

def variants(s):
    """the word as written + every 2-line break at a space (for long words)"""
    out = [s]
    if " " in s and len(s) >= 8:
        for k, ch in enumerate(s):
            if ch == " " and min(k, len(s) - k - 1) >= 3: out.append(s[:k] + "\n" + s[k + 1:])   # no 2-letter lines (v1.1: 3-letter ok -> "NO NO / NO!")
    return out

PULL = 0.8
# v1.1 (weekly remaster 2026-12-27, weakest-item pass like Ranta X22 / Gloamrun X29): props that held Plink small are
# pulled in harder, and the two widest hops are lower at sticker size (sticker-only; the X17 emoji motion is untouched)
PULLS = {"shock": 0.66, "party": 0.62, "pop_it": 0.66, "love": 0.68, "good_night": 0.66, "dizzy": 0.7, "yay": 0.72,
         "sleepy": 0.7, "wow": 0.7}   # "no" 0.72 tried: no gain -> kept as v1.0
HOPS = {"shock": 0.45, "party": 0.4, "yay": 0.55, "wow": 0.6}   # hop height factor (Plink still hops, the loop keeps its beat)
def _pad(im):
    o = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); o.alpha_composite(im, (PADX, PADY)); return o
def _pull(im, c, pull=PULL):
    w, h = round(im.width * pull), round(im.height * pull)
    sm = im.resize((w, h), Image.LANCZOS); o = Image.new("RGBA", im.size, (0, 0, 0, 0))
    o.alpha_composite(sm, (round(c[0] - c[0] * pull), round(c[1] - c[1] * pull))); return o

def _spec(sp):
    """sticker-size motion override: lower hop (y offset scaled) for HOPS stickers"""
    h = HOPS.get(sp["name"])
    if not h: return sp
    def fn(p, _f=sp["fn"]):
        f = _f(p); pl = dict(f["pl"]); pl["y"] = A.Y0 + (pl.get("y", A.Y0) - A.Y0) * h; f["pl"] = pl; return f
    return dict(sp, fn=fn)

def raw_frames(sp):
    c = (A.X0 + PADX, A.Y0 + PADY - 60)                 # middle of Plink's drip body
    sp = _spec(sp); pl = PULLS.get(sp["name"], PULL)
    out = []
    for k in range(sp["n"]):
        back, hero, front = (_pad(l) for l in A.layers(sp, k / sp["n"]))
        img = _pull(back, c, pl); img.alpha_composite(hero); img.alpha_composite(_pull(front, c, pl)); out.append(img)
    return out

def _fitk(box): return min((W_ - 2 * MARGIN) / (box[2] - box[0] + 2 * BORDER), (H_ - 2 * MARGIN) / (box[3] - box[1] + 2 * BORDER))

def art_mask(frames, q=4):
    U = np.zeros((CH // q, CW // q), bool)
    for f in frames: U |= np.array(f.getchannel("A").resize((CW // q, CH // q))) > 8
    return U

def place_word(U, tile, bob, q=4, step=12):
    """grid search: word never within GAP of art on any frame (incl. its bob); best = biggest final scale,
    ties -> nearer the art centre"""
    ab = Image.fromarray(U.astype(np.uint8) * 255).getbbox(); ab = tuple(v * q for v in ab)
    Ud = ndimage.binary_dilation(U, iterations=GAP // q + 1)
    tw, th = tile.size; tm = np.array(tile.getchannel("A").resize((max(1, tw // q), max(1, th // q)))) > 8
    if bob: tm = ndimage.binary_dilation(tm, iterations=int(bob / q) + 1)
    mh, mw = tm.shape; best = None; cx, cy = (ab[0] + ab[2]) / 2, (ab[1] + ab[3]) / 2
    for y in range(max(0, ab[1] - th - GAP - 40), min(CH - th, ab[3] + GAP + 40), step):
        for x in range(max(0, ab[0] - tw - GAP - 40), min(CW - tw, ab[2] + GAP + 40), step):
            yy, xx = y // q, x // q
            if yy + mh > Ud.shape[0] or xx + mw > Ud.shape[1]: continue
            if (Ud[yy:yy + mh, xx:xx + mw] & tm).any(): continue
            box = (min(ab[0], x), min(ab[1], y - bob), max(ab[2], x + tw), max(ab[3], y + th + bob))
            sc = (round(_fitk(box), 4), -abs(x + tw / 2 - cx) - abs(y + th / 2 - cy))
            if best is None or sc > best[0]: best = (sc, x, y, box)
    return best

def build(sp):
    frames = raw_frames(sp); U = art_mask(frames)
    s0, col, size, rot = WORDS[sp["name"]]
    best = None
    for s in variants(s0):
        for k in (1.0, 0.85, 0.72):                 # a smaller word only if it lets Plink grow by > 6 %
            tile = word_tile(s, col, int(size * k), rot); bob = int(18 * k) if sp["name"] not in STILL_WORD else 0
            b = place_word(U, tile, bob)
            if b and (best is None or b[0][0] > best[0][0][0] * 1.06): best = (b, tile, bob, s)
    (sc, x, y, box), tile, bob, s = best
    out = []
    for i, f in enumerate(frames):
        p = i / sp["n"]; dy = -bob * abs(math.sin(math.pi * p * 2))
        f = f.copy(); f.alpha_composite(tile, (int(x), int(y + dy))); out.append(M.outline(f, BORDER))
    full = A._ubox(out)
    k = _fitk((full[0] + BORDER, full[1] + BORDER, full[2] - BORDER, full[3] - BORDER))
    w, h = W_ / k, H_ / k
    cx, cy = (full[0] + full[2]) / 2, (full[1] + full[3]) / 2
    crop = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
    body = A.R0 * 2.15 * k / H_                     # QA metric: drip-body height share of the sticker height
    return [f.crop(crop) for f in out], dict(word=s.replace("\n", " / "), scale=round(k, 4), body_share=round(body, 3))

def to_size(im, w, h, margin):
    k = min((w - 2 * margin) / im.width, (h - 2 * margin) / im.height)
    sm = im.convert("RGBa").resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).convert("RGBA")
    o = Image.new("RGBA", (w, h), (0, 0, 0, 0)); o.alpha_composite(sm, ((w - sm.width) // 2, (h - sm.height) // 2)); return o

def save_apng(frs, path, secs, loops, max_kb=300):
    """lossless RGBA first; if over the cap: ONE shared palette for all frames (no flicker) saved as an 8-bit indexed
    APNG with tRNS (disposal none + blend source: every frame fully replaces its changed rectangle -> exact playback).
    Plink's rainbow gradient makes RGBA-quantized frames > 300 KB; indexed frames are ~1/3 the size, same pixels."""
    kw = dict(save_all=True, duration=A.durations(len(frs), secs), loop=loops, blend=0, default_image=False)
    frs[0].save(path, format="PNG", optimize=True, append_images=frs[1:], disposal=1, **kw)
    sz = os.path.getsize(path)
    for ncol in (256, 192, 128):
        if sz <= max_kb * 1024: break
        strip = Image.new("RGBA", (frs[0].width, frs[0].height * len(frs))); [strip.paste(f, (0, k * f.height)) for k, f in enumerate(frs)]
        qs = strip.quantize(ncol, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE); h = frs[0].height
        q = [qs.crop((0, k * h, qs.width, (k + 1) * h)) for k in range(len(frs))]
        q[0].save(path, format="PNG", optimize=True, append_images=q[1:], disposal=0, **kw); sz = os.path.getsize(path)
    return sz

PRESETS = {"draft": dict(masters=None), "standard": dict(masters=2), "max": dict(masters="native")}
MAIN_ID = 19     # "Pop it!" (catchphrase) loop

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
        if pr["masters"] and i == MAIN_ID:
            sq = [B.clean_alpha(to_size(f, 240, 240, 8)) for f in big]
            save_apng(sq, os.path.join(HERE, "main.png"), sp["secs"], sp["loops"]); print("main.png")
        meta[f"{i:03d}"] = dict(name=sp["name"], frames=sp["n"], secs=sp["secs"], loops=sp["loops"], **info)
        print(i, sp["name"], info, f"{sp['n']}f {sp['secs']}s x{sp['loops']} {kb}KB", flush=True)
    if a.preset != "draft":
        os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
        json.dump({"preset": a.preset, "stickers": dict(sorted(meta.items()))}, open(lp, "w"), indent=1)
        if not a.ids:
            tab = B.render(B.X("tab", B.P(eyes="open", mouth="grin", left="none", baton="front"), crop=B.Y0 + 240))
            t = Image.new("RGBA", (96, 74), (0, 0, 0, 0)); sq = B.clean_alpha(B.fit_square(tab, 74, 2)); t.alpha_composite(sq, ((96 - sq.width) // 2, 0))
            t.save(os.path.join(HERE, "tab.png"), optimize=True); print("tab.png")
