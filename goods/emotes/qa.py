"""X23 QA - platform specs + edge checks for every emote-pack file. Exit 1 on any FAIL. Writes qa.json."""
import os, re, json, glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
IPS = ["ranta", "plink", "gloamrun"]
fails, warns, stats = [], [], {}


def frames_of(path):
    im = Image.open(path)
    out = []
    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i)
        out.append(np.array(im.convert("RGBA")))
    return im, out


def check_img(path, size, kb, fmt, max_frames=None, min_frames=1):
    rel = os.path.relpath(path, HERE)
    im, frs = frames_of(path)
    if im.size != (size, size):
        fails.append(f"{rel}: size {im.size} != {size}")
    if os.path.getsize(path) > kb * 1024:
        fails.append(f"{rel}: {os.path.getsize(path)//1024} KB > {kb}")
    if im.format != fmt:
        fails.append(f"{rel}: format {im.format} != {fmt}")
    n = len(frs)
    if n < min_frames or (max_frames and n > max_frames):
        fails.append(f"{rel}: {n} frames")
    dark_edge = []
    for k, a in enumerate(frs):
        al = a[..., 3]
        if al.max() < 200:
            fails.append(f"{rel} f{k}: empty"); continue
        # 1. nothing on the outer 1 px ring (art must not be cut by the square)
        ring = np.concatenate([al[0], al[-1], al[:, 0], al[:, -1]])
        if ring.max() > 16:
            fails.append(f"{rel} f{k}: art touches the edge")
        # 2. specks: small opaque islands far from the main art (resampling dust)
        lab, nl = ndimage.label(al > 40)
        if nl > 1:
            sizes = ndimage.sum(np.ones_like(al), lab, range(1, nl + 1))
            big = sizes.max()
            tiny = [s for s in sizes if s < max(3, 0.002 * big)]
            if len(tiny) > (2 if size <= 36 else 0):
                fails.append(f"{rel} f{k}: {len(tiny)} specks")
        # 3. halo: opaque pixels touching transparency should be the light die-cut border (no dark fringe)
        op = al >= 128
        edge = op & ~ndimage.binary_erosion(op)
        if edge.sum():
            lum = (a[..., :3][edge] @ np.array([0.299, 0.587, 0.114]))
            dark_edge.append(float((lum < 110).mean()))
    if dark_edge and max(dark_edge) > 0.15 and size >= 56:
        warns.append(f"{rel}: dark edge share {max(dark_edge):.2f}")
    return n


for ip in IPS:
    base = os.path.join(HERE, ip)
    man = json.load(open(os.path.join(base, "manifest.json")))
    ns, na = len(man["static"]), len(man["animated"])
    st = {"static": ns, "animated": na, "badges": len(man["badges"])}
    names = [v["discord"] for v in list(man["static"].values()) + list(man["animated"].values())]
    for n in names:
        if not re.fullmatch(r"[A-Za-z0-9_]{2,32}", n):
            fails.append(f"{ip}: bad Discord name {n}")
    if len(set(v["discord"] for v in man["static"].values())) != ns:
        fails.append(f"{ip}: duplicate static names")
    for v in list(man["static"].values()) + list(man["animated"].values()):
        if not re.fullmatch(r"[A-Z][A-Za-z0-9]{0,19}", v["twitch"]):
            fails.append(f"{ip}: bad Twitch suffix {v['twitch']}")
    de = sorted(glob.glob(os.path.join(base, "discord", "emoji", "*.png")))
    da = sorted(glob.glob(os.path.join(base, "discord", "emoji_anim", "*.gif")))
    ds = sorted(glob.glob(os.path.join(base, "discord", "stickers", "*.png")))
    te = sorted(glob.glob(os.path.join(base, "twitch", "emotes", "*", "*.png")))
    ta = sorted(glob.glob(os.path.join(base, "twitch", "emotes_anim", "*", "*.gif")))
    tb = sorted(glob.glob(os.path.join(base, "twitch", "badges", "*.png")))
    for got, want, what in ((de, ns, "discord emoji"), (da, na, "discord anim"), (ds, na, "stickers"),
                            (te, 3 * ns, "twitch emotes"), (ta, 3 * na, "twitch anim"), (tb, 18, "badges")):
        if len(got) != want:
            fails.append(f"{ip}: {what} {len(got)} != {want}")
    for f in de: check_img(f, 128, 256, "PNG")
    for f in da: check_img(f, 128, 256, "GIF", min_frames=2)
    for f in ds: check_img(f, 320, 512, "PNG", min_frames=2)
    for f in te: check_img(f, int(re.search(r"_(\d+)\.png$", f).group(1)), 1024, "PNG")
    for f in ta: check_img(f, int(re.search(r"_(\d+)\.gif$", f).group(1)), 1024, "GIF", max_frames=60, min_frames=2)
    for f in tb: check_img(f, int(re.search(r"_(\d+)\.png$", f).group(1)), 1024, "PNG")
    st["max_kb"] = {"discord_gif": max(os.path.getsize(f) for f in da) // 1024,
                    "sticker": max(os.path.getsize(f) for f in ds) // 1024}
    # art fill: how much of the 128 square the art occupies (bigger = more legible in chat)
    fill = []
    for f in de:
        a = np.array(Image.open(f))[..., 3] > 40
        ys, xs = np.where(a)
        fill.append(max(np.ptp(xs), np.ptp(ys)) / 128)
    st["fill_mean"] = round(float(np.mean(fill)), 3)
    stats[ip] = st

json.dump({"fails": fails, "warns": warns, "stats": stats}, open(os.path.join(HERE, "qa.json"), "w"), indent=1)
for w in warns: print("WARN", w)
for f in fails: print("FAIL", f)
print(json.dumps(stats))
print("FAILS", len(fails), "WARNS", len(warns))
sys.exit(1 if fails else 0)
