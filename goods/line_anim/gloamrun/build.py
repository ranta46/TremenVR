"""LINE animated stickers "Gloamrun: Rook & the Hush" (X21) - 24 APNG stickers 320x270 + main 240x240 APNG + tab 96x74.
Spec used (LINE Creators Market animated stickers, same as X19 Ranta / X20 Plink; guideline page could not be re-read
from the build machine on 2026-12-25 -> VERIFY on launch day at creator.line.me/en/guideline/animationsticker/):
  APNG, max 320x270 (we use exactly 320x270), 5-20 frames, playback 1-4 s, loops 1-4, total <= 4 s,
  <= 300 KB per file, set of 8 / 16 / 24, main image 240x240 APNG, tab 96x74 PNG, transparent background, ~10 px margin.
Motion = the X18 animated-emoji loops (goods/line_emoji_anim/gloamrun/build.py SPECS: Rook / the Hush drawn ONLY by the
canonical film engine TheHush/film_kit/gloamrun_engine.py through the sticker pipeline; frame 1 = clearest pose) ->
emoji and stickers move the same way (one motion source). Sticker size adds:
  * one short English line per Rook sticker in Rook's own voice (CANON + static set words: short, fast, jokes,
    whisper at the peak) in the static set's lettering (make_stickers.text_img); long lines may break into two -
    the placement search keeps whichever version lets Rook be biggest, words >= 40 working px from art on EVERY frame
    and never smaller than the static set's legibility floor (MIN_TXT / MIN_TXT_SHORT at store size)
  * the Hush never speaks: its stickers have no words (canon); it points in exactly one sticker (#023 hush_point)
  * whispers / sleepy lines do not bob; loud lines bob with the loop
  * the white die-cut of the static set is cut per frame around art + words (one piece), one fixed 320:270 crop
    per loop (union of all frames) -> no jitter, no rescale
Set = 24 of the 27 X18 loops: all 20 Rook loops + hush, hush_peek, hush_point, hiding (honest_key / train symbol loops
and hush_stare stay emoji-only).
Usage: python3 build.py --preset {draft|standard|max} [ids...] [-j N]
  draft    = stickers/*.png only
  standard = + main.png + tab.png + masters/standard/NNN.png (640x540 APNG, 2x, lossless)
  max      = + masters/max/NNN/ffff.png native die-cut frames (not committed; deterministic)
Needs the TheHush repo cloned next to TremenVR.
"""
import os, sys, math, argparse, json
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util
_p = os.path.join(HERE, "..", "..", "line_emoji_anim", "gloamrun", "build.py")
_s = importlib.util.spec_from_file_location("gloam_emoji_anim", _p); A = importlib.util.module_from_spec(_s); _s.loader.exec_module(A)
E, M, G = A.E, A.M, A.G
INK, BRASS, PALE, SIGNAL, TIE, WHISPER, NIGHTBLUE = M.INK, M.BRASS, M.PALE, M.SIGNAL, M.TIE, M.WHISPER, M.NIGHTBLUE
W_, H_, MARGIN = 320, 270, 10
WORK, BORDER = A.WORK, A.BORDER       # art normalised to 860 px max side; white die-cut 17 working px (as the emoji sets)
GAP = 40                               # min working-px gap between words and any art pixel on any frame
PAD = 520                              # working canvas padding so words can sit beside / above Rook
MIN_TXT, MIN_TXT_SHORT = 34, 48        # static set floors (38 / 60 at 370x320) scaled to the 320x270 sticker
SKY = (110, 200, 255)

# X18 loop name -> (line, colour, working size, still?)   Rook's voice; "" = no words (the Hush never speaks)
WORDS = {
 "hi": ("Hi!", BRASS, 250, False), "smile": ("All aboard!", BRASS, 200, False), "haha": ("Haha!", BRASS, 240, False),
 "love": ("Love it!", TIE, 210, False), "wow": ("Wow!", BRASS, 260, False), "shock": ("No way!", SIGNAL, 220, False),
 "question": ("Huh?", BRASS, 240, False), "hmm": ("Hmm.", WHISPER, 230, True), "cry": ("Sorry...", NIGHTBLUE, 210, True),
 "sleepy": ("So tired...", NIGHTBLUE, 190, True), "shh": ("Shh.", PALE, 240, True), "ok": ("OK!", BRASS, 270, False),
 "no": ("Nope.", SIGNAL, 240, False), "thanks": ("Thank you!", TIE, 200, False), "lights_on": ("Lights on.", SIGNAL, 210, False),
 "nervous_key": ("Not scary!", BRASS, 200, False), "not_a_word": ("...Not a word.", WHISPER, 180, True),
 "run": ("Run!", SIGNAL, 260, False), "yay": ("Made it!", BRASS, 200, False), "this_way": ("This way!", BRASS, 210, False),
 "hush": ("", None, 0, True), "hush_peek": ("", None, 0, True), "hush_point": ("", None, 0, True), "hiding": ("", None, 0, True),
}
# sticker-size prop pull-in (like X19/X20 PULL 0.8): same pose/motion, props nearer Rook so he is not shrunk by a prop's widest
# frame. v1.0: wow burst pulled in. v1.1 (X29, 2026-12-25): the four smallest-Rook stickers re-framed (Rook share in ()):
#   wow    burst only over the hat (surprise lines), hop 10 -> 5            (0.608 -> 0.639)
#   shock  hop 14 -> 7, "!!" a little nearer the head                        (0.676 -> 0.706)
#   sleepy z's rise less far from the head                                   (0.666 -> 0.680)
#   yay    hop 28 -> 10, wings 1.0-1.5 (was 1.3-1.8), sparkles in; line "We made it!" -> "Made it!" (same meaning,
#          Rook's short fast voice) so the words sit beside him instead of a full-width line under him  (0.652 -> 0.752)
TAU = 2 * math.pi
OVERRIDE = {
 "wow": lambda p: A.bust(p, look=0.1, beak=0.9, eye=1.5, dy=-5 * A.bump(p, .5, .8),
                         props=lambda s: M.lines_burst(s, 0, -262, 88, 100 + 12 * A.tri(p * 2), a0=-140, a1=-40)),
 "shock": lambda p: A.bust(p, look=-0.2, beak=0.9, eye=1.6, dy=-7 * max(0.0, 1 - p / .45), tilt=.08 * math.sin(p * TAU * 3) * (1 - p),
                           props=lambda s: E.mark(s, "!!", 125, -310 - 6 * (1 - p), 58 + 12 * (1 - p), SIGNAL)),
 "sleepy": lambda p: A.bust(p, blink=1.0, eye=0.35, tilt=.12 * A.bump((p * 2) % 1, .2, .9),
                            props=lambda s: [M.words_on(s.img, "z", s.P(90 + 22 * A.rise(p * 2, 3, j), -290 - 40 * A.rise(p * 2, 3, j)),
                                                        (22 + 20 * A.rise(p * 2, 3, j)) * s.sc, NIGHTBLUE) for j in range(3)]),
 "yay": lambda p: A.full(p, t=A.keyt(p, 1), pose=A.wings(1.0 + .5 * A.tri(p * 2), 1.0 + .5 * A.tri(p * 2)), look=0.2, beak=0.8,
                         dy=-10 * A.bump(p, .05, .7),
                         props=lambda s: (M.sparkle(s, -100, -300, 22 * A.pop(A.tri(p))), M.sparkle(s, 100, -325, 17 * A.pop(A.tri(p + .5))))),
}
SET = [dict(s, fn=OVERRIDE.get(s["name"], s["fn"])) for s in A.SPECS if s["name"] in WORDS]
assert len(SET) == 24, len(SET)
MAIN = "hi"

def variants(s):
    """the line as written + every 2-line break at a space (no 2-letter lines)"""
    out = [s]
    for k, ch in enumerate(s):
        if ch == " " and min(k, len(s) - k - 1) >= 3: out.append(s[:k] + "\n" + s[k + 1:])
    return out

def _fitk(box):
    return min((W_ - 2 * MARGIN) / (box[2] - box[0] + 2 * BORDER), (H_ - 2 * MARGIN) / (box[3] - box[1] + 2 * BORDER))

def art_mask(frames, q=4):
    U = np.zeros((frames[0].height // q, frames[0].width // q), bool)
    for f in frames: U |= np.array(f.getchannel("A").resize((f.width // q, f.height // q))) > 8
    return U

def place(U, tile, bob, size, short, q=4, step=12):
    """grid search: words never within GAP of art on any frame (incl. bob); best = biggest final scale (Rook biggest)
    with the words' effective size >= the legibility floor; ties -> nearer the art centre"""
    CH, CW = U.shape[0] * q, U.shape[1] * q
    ab = tuple(v * q for v in Image.fromarray(U.astype(np.uint8) * 255).getbbox())
    Ud = ndimage.binary_dilation(U, iterations=GAP // q + 1)
    tw, th = tile.size; tm = np.array(tile.getchannel("A").resize((max(1, tw // q), max(1, th // q)))) > 8
    if bob: tm = ndimage.binary_dilation(tm, iterations=int(bob / q) + 1)
    mh, mw = tm.shape; best = None; cx, cy = (ab[0] + ab[2]) / 2, (ab[1] + ab[3]) / 2
    floor = MIN_TXT_SHORT if short else MIN_TXT
    for y in range(max(0, ab[1] - th - GAP - 40), min(CH - th, ab[3] + GAP + 40), step):
        for x in range(max(0, ab[0] - tw - GAP - 40), min(CW - tw, ab[2] + GAP + 40), step):
            yy, xx = y // q, x // q
            if yy + mh > Ud.shape[0] or xx + mw > Ud.shape[1]: continue
            if (Ud[yy:yy + mh, xx:xx + mw] & tm).any(): continue
            box = (min(ab[0], x), min(ab[1], y - bob), max(ab[2], x + tw), max(ab[3], y + th + bob))
            k = _fitk(box)
            if size * k < floor: continue
            sc = (round(k, 4), -abs(x + tw / 2 - cx) - abs(y + th / 2 - cy))
            if best is None or sc > best[0]: best = (sc, x, y, box)
    return best

def build(sp):
    raw = [sp["fn"](k / sp["n"]) for k in range(sp["n"])]
    ims = [r[0] for r in raw]; rh = raw[0][1]
    ub = A._ubox(ims); k0 = WORK / max(ub[2] - ub[0], ub[3] - ub[1])
    frames = []
    for im in ims:
        s = M.scale(im.crop(ub), k0); o = Image.new("RGBA", (s.width + 2 * PAD, s.height + 2 * PAD), (0, 0, 0, 0))
        o.alpha_composite(s, (PAD, PAD)); frames.append(o)
    line, col, size, still = WORDS[sp["name"]]; info = dict(word=line.replace("\n", " / "))
    if line:
        U = art_mask(frames); best = None; short = len(line) <= 5
        for s in variants(line):
            for f in (1.0, 0.86, 0.74):                 # smaller words only if Rook grows by > 6 %
                tile = M.text_img(s, int(size * f), col); bob = 0 if still else int(16 * f)
                b = place(U, tile, bob, int(size * f), short)
                if b and (best is None or b[0][0] > best[0][0][0] * 1.06): best = (b, tile, bob, s, int(size * f))
        assert best, sp["name"]
        (sc, x, y, box), tile, bob, s, sz = best; info["word"] = s.replace("\n", " / ")
        for i, f in enumerate(frames):
            dy = -bob * abs(math.sin(math.pi * 2 * i / sp["n"])); f.alpha_composite(tile, (int(x), int(y + dy)))
    ub2 = A._ubox(frames); frames = [f.crop(ub2) for f in frames]     # same crop for every frame -> fixed origin
    pad = 4 * BORDER + 8
    cut = [die_cut(f, pad) for f in frames]
    full = A._ubox(cut, 2)
    k = min((W_ - 2 * MARGIN) / (full[2] - full[0]), (H_ - 2 * MARGIN) / (full[3] - full[1]))
    w, h = W_ / k, H_ / k; cx, cy = (full[0] + full[2]) / 2, (full[1] + full[3]) / 2
    crop = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
    info["scale"] = round(k, 4)
    if rh: info["rook_share"] = round(rh * k0 * k / H_, 3)       # Rook height share of the sticker height
    if line: info["word_px"] = round(sz * k)                      # effective lettering size at 320x270
    return [c.crop(crop) for c in cut], info

def die_cut(art, pad):
    """the X18 die_cut_fixed look (white border BORDER, closed + hole-filled so words and art are one piece, faint grey
    rim for white chats) with EDT morphology instead of iterated disc dilation: ~10x faster on sticker-size canvases"""
    b = BORDER
    big = Image.new("RGBA", (art.width + 2 * pad, art.height + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(art, (pad, pad))
    a = np.array(big.getchannel("A")) > 40
    m = ndimage.distance_transform_edt(~a) <= b                       # dilate by the disc
    c = ndimage.distance_transform_edt(~m) <= 2 * b                   # closing (2 iterations of the disc)
    m = ndimage.distance_transform_edt(c) > 2 * b
    m = ndimage.binary_fill_holes(m | (ndimage.distance_transform_edt(~a) <= b))
    soft = ndimage.gaussian_filter(m.astype(np.float32), 1.2)
    rim = ndimage.binary_dilation(m, iterations=3) & ~m
    base = np.zeros((*m.shape, 4), np.float32); base[..., :3] = 255; base[..., 3] = soft * 255
    rr = ndimage.gaussian_filter(rim.astype(np.float32), 1.0)
    base[..., :3] = base[..., :3] * (1 - rr[..., None] * 0.35) + np.array([170, 170, 180]) * rr[..., None] * 0.35
    base[..., 3] = np.maximum(base[..., 3], rr * 150)
    out = Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGBA"); out.alpha_composite(big)
    return out

def to_size(im, w, h, margin):
    k = min((w - 2 * margin) / im.width, (h - 2 * margin) / im.height)
    sm = M.scale(im, k); o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    o.alpha_composite(sm, ((w - sm.width) // 2, (h - sm.height) // 2)); return o

def clean(im):
    """X18 export clean-up at any size: no near-invisible dust, no soft pixels away from solid art, no tiny islands"""
    a = np.array(im); a[a[..., 3] < 3] = 0
    far = ~ndimage.binary_dilation(a[..., 3] >= 230, iterations=2); a[far & (a[..., 3] < 230)] = 0
    lab, nl = ndimage.label(a[..., 3] > 0)
    if nl > 1:
        sz = ndimage.sum(a[..., 3] > 0, lab, range(1, nl + 1))
        for j, v in enumerate(sz, 1):
            if v < 20: a[lab == j] = 0
    return Image.fromarray(a)

def save_apng(frs, path, secs, loops, max_kb=300):
    """lossless RGBA first; over the cap -> ONE shared palette for all frames as an 8-bit indexed APNG with tRNS
    (disposal none + blend source = exact playback; the X20 saver)"""
    kw = dict(save_all=True, duration=A.durations(len(frs), secs), loop=loops, blend=0, default_image=False)
    frs[0].save(path, format="PNG", optimize=True, append_images=frs[1:], disposal=1, **kw)
    sz = os.path.getsize(path)
    for ncol in (256, 192, 128, 96):
        if sz <= max_kb * 1024: break
        strip = Image.new("RGBA", (frs[0].width, frs[0].height * len(frs))); [strip.paste(f, (0, k * f.height)) for k, f in enumerate(frs)]
        qs = strip.quantize(ncol, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE); h = frs[0].height
        q = [qs.crop((0, k * h, qs.width, (k + 1) * h)) for k in range(len(frs))]
        q[0].save(path, format="PNG", optimize=True, append_images=q[1:], disposal=0, **kw); sz = os.path.getsize(path)
    return sz

PRESETS = {"draft": dict(masters=None), "standard": dict(masters=2), "max": dict(masters="native")}

def one(args):
    i, preset = args; sp = SET[i - 1]; pr = PRESETS[preset]
    big, info = build(sp)
    small = A.breathe([clean(to_size(f, W_, H_, 0)) for f in big])
    kb = save_apng(small, os.path.join(HERE, "stickers", f"{i:03d}.png"), sp["secs"], sp["loops"]) // 1024
    if pr["masters"] == 2:
        md = os.path.join(HERE, "masters", "standard"); os.makedirs(md, exist_ok=True)
        save_apng(A.breathe([clean(to_size(f, 2 * W_, 2 * H_, 0)) for f in big]), os.path.join(md, f"{i:03d}.png"), sp["secs"], sp["loops"], max_kb=10 ** 6)
    elif pr["masters"] == "native":
        md = os.path.join(HERE, "masters", "max", f"{i:03d}"); os.makedirs(md, exist_ok=True)
        for k, f in enumerate(big): f.save(os.path.join(md, f"{k:04d}.png"), optimize=True)
    if pr["masters"] and sp["name"] == MAIN:
        sq = A.breathe([clean(to_size(f, 240, 240, 8)) for f in big])
        save_apng(sq, os.path.join(HERE, "main.png"), sp["secs"], sp["loops"]); print("main.png")
    print(i, sp["name"], info, f"{sp['n']}f {sp['secs']}s x{sp['loops']} {kb}KB", flush=True)
    return f"{i:03d}", dict(name=sp["name"], kind=sp["kind"], frames=sp["n"], secs=sp["secs"], loops=sp["loops"], **info)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ids", nargs="*", type=int); ap.add_argument("--preset", default="standard", choices=PRESETS)
    ap.add_argument("-j", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    os.makedirs(os.path.join(HERE, "stickers"), exist_ok=True); os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
    ids = a.ids or list(range(1, len(SET) + 1)); lp = os.path.join(HERE, "source", "sticker_list.json")
    meta = json.load(open(lp)).get("stickers", {}) if os.path.exists(lp) else {}
    if a.j > 1 and len(ids) > 1:
        from multiprocessing import Pool
        with Pool(min(a.j, len(ids))) as pool: res = pool.map(one, [(i, a.preset) for i in ids])
    else: res = [one((i, a.preset)) for i in ids]
    meta.update(dict(res))
    if a.preset != "draft":
        json.dump({"preset": a.preset, "stickers": dict(sorted(meta.items()))}, open(lp, "w"), indent=1)
        if not a.ids:
            tab, _ = E.die_cut(E.B("idle", look=0.25, eye=1.2, beak=0.3, cut=-215)[0])
            E.export(tab, 96, 74, 2)[0].save(os.path.join(HERE, "tab.png"), optimize=True); print("tab.png")
