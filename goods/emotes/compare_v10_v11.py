"""X31 side-by-side: Ranta emotes v1.0.0 (full body) vs v1.1.0 (chat cut) at the sizes chat really uses.
Face scale = how much bigger Ranta's face is drawn in the same square (old fitted size / new fitted size of the art).
-> compare_v10_v11.jpg + source/face_scale_v11.json
Usage: python3 compare_v10_v11.py   (needs the v1.0.0 files from git: git show <rev>:goods/emotes/...)"""
import os, json, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import ranta_chat as RC

HERE = os.path.dirname(os.path.abspath(__file__))
REV = os.environ.get("V10_REV", "HEAD")      # commit that still holds v1.0.0 files
man = json.load(open(os.path.join(HERE, "ranta", "manifest.json")))
cut = man.get("chat_cut", [])
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
Fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)


def old(rel):
    b = subprocess.run(["git", "show", f"{REV}:goods/emotes/{rel}"], cwd=HERE, capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGBA")


def new(rel):
    return Image.open(os.path.join(HERE, rel)).convert("RGBA")


# face scale from the working renders (same engine units): full-body art max side / chat-cut art max side
scale = {}
for i, sp in enumerate(RC.B.SPECS, 1):
    eid = f"{i:03d}"
    if eid not in cut:
        continue
    full = RC.B.render(sp).getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    ch = RC.chat_render(sp).getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    scale[sp["name"]] = round(max(full[2] - full[0], full[3] - full[1]) / max(ch[2] - ch[0], ch[3] - ch[1]), 3)
v = list(scale.values())
summary = {"chat_cut": len(scale), "face_scale_mean": round(float(np.mean(v)), 3), "min": min(v), "max": max(v), "per_emoji": scale}
os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
json.dump(summary, open(os.path.join(HERE, "source", "face_scale_v11.json"), "w"), indent=1)
print({k: summary[k] for k in ("chat_cut", "face_scale_mean", "min", "max")})

# sheet: rows of (v1.0 | v1.1) at Twitch 28 true size (and x3 nearest to see pixels), Discord 22 inline, 48 jumbo
names = [man["static"][e]["twitch"] for e in cut]
dnames = [man["static"][e]["discord"] for e in cut]
W = 1800; TW, DK = (24, 24, 27), (49, 51, 56)
img = Image.new("RGB", (W, 1010), TW); d = ImageDraw.Draw(img)
d.text((10, 8), "RANTA emotes v1.0.0 (full body) vs v1.1.0 (chat cut) - %d emotes, face drawn %.2fx bigger (min %.2f)" %
       (len(scale), summary["face_scale_mean"], summary["min"]), font=F, fill=(240, 240, 240))
y = 44
for label, ver in (("v1.0.0", old), ("v1.1.0", new)):
    d.text((10, y), f"{label}  Twitch 28 px (true size)", font=Fs, fill=(190, 190, 200)); y += 20
    x = 10
    for n in names:
        im = ver(f"ranta/twitch/emotes/{n}/{n}_28.png"); img.paste(im, (x, y), im); x += 34
    y += 36
    d.text((10, y), f"{label}  Twitch 28 px, zoomed x2 (nearest) to show the pixels", font=Fs, fill=(190, 190, 200)); y += 20
    x = 10
    for n in names[:27]:
        im = ver(f"ranta/twitch/emotes/{n}/{n}_28.png").resize((56, 56), Image.NEAREST); img.paste(im, (x, y), im); x += 62
    y += 66
y += 6
img.paste(Image.new("RGB", (W, 1010 - y), DK), (0, y)); d = ImageDraw.Draw(img); y += 8
for label, ver in (("v1.0.0", old), ("v1.1.0", new)):
    d.text((10, y), f"{label}  Discord inline 22 px  +  emoji-only 48 px", font=Fs, fill=(220, 220, 230)); y += 20
    x = 10
    for n in dnames:
        im = ver(f"ranta/discord/emoji/{n}.png").convert("RGBa").resize((22, 22), Image.LANCZOS).convert("RGBA"); img.paste(im, (x, y), im); x += 26
    y += 30; x = 10
    for n in dnames:
        im = ver(f"ranta/discord/emoji/{n}.png").convert("RGBa").resize((48, 48), Image.LANCZOS).convert("RGBA"); img.paste(im, (x, y), im); x += 54
    y += 60
d.text((10, y), "unchanged: Twitch 112 (full body), 13 symbol emoji, 'peek', all animated emoji / stickers / badges, Plink + Gloamrun packs",
       font=Fs, fill=(170, 170, 180))
img = img.crop((0, 0, W, y + 26))
img.save(os.path.join(HERE, "compare_v10_v11.jpg"), quality=90)
print("compare_v10_v11.jpg", img.size)
