"""X23 contact sheets: per IP, the files as they are seen in Discord (dark + light, 48 px emoji + 22 px inline),
the animated GIFs (frame 1 + middle frame, on dark and light), stickers (160 px, as Discord shows them),
Twitch chat (28 px on #18181b) and the 6 sub badges at 72 / 36 / 18.  -> contact_sheet_<ip>.jpg + contact_sheet_emotes.jpg"""
import os, json, glob
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IPS = ["ranta", "plink", "gloamrun"]
DARK, LIGHT, TW = (49, 51, 56), (255, 255, 255), (24, 24, 27)
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    Fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except OSError:
    F = Fs = ImageFont.load_default()
W = 1800


def frame(path, k):
    im = Image.open(path)
    n = getattr(im, "n_frames", 1)
    im.seek(min(k if k >= 0 else n // 2, n - 1))
    return im.convert("RGBA").copy()


def grid(paths, disp, bg, cols, label=None, k=0, pad=8):
    rows = (len(paths) + cols - 1) // cols
    img = Image.new("RGB", (W, rows * (disp + pad) + pad + (30 if label else 0)), bg)
    d = ImageDraw.Draw(img)
    y0 = 0
    if label:
        d.text((10, 4), label, font=F, fill=(240, 240, 240) if sum(bg) < 300 else (30, 30, 30)); y0 = 30
    for i, p in enumerate(paths):
        im = frame(p, k)
        im = im if im.size[0] == disp else im.convert("RGBa").resize((disp, disp), Image.LANCZOS).convert("RGBA")
        x, y = pad + (i % cols) * (disp + pad), y0 + pad + (i // cols) * (disp + pad)
        img.paste(im, (x, y), im)
    return img


def chat(paths, bg, label, size, names=None):
    """fake chat lines with emotes inline at true size"""
    img = Image.new("RGB", (W, 40 + 4 * (size + 14)), bg)
    d = ImageDraw.Draw(img)
    tc = (239, 239, 241) if sum(bg) < 300 else (40, 40, 40)
    d.text((10, 4), label, font=F, fill=tc)
    per = (len(paths) + 3) // 4
    for r in range(4):
        y = 40 + r * (size + 14)
        d.text((10, y + (size - 15) // 2), ["mika:", "lantern_fan:", "rookie77:", "night_owl:"][r], font=Fs, fill=(145, 70, 255) if bg == TW else (88, 101, 242))
        x = 130
        for p in paths[r * per:(r + 1) * per]:
            im = frame(p, 0)
            if im.size[0] != size:
                im = im.convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA")
            img.paste(im, (x, y), im); x += size + 6
            if x > W - size - 10: break
        d.text((x + 8, y + (size - 15) // 2), "lol same", font=Fs, fill=tc)
    return img


def badges(ip, bg):
    fs = sorted(glob.glob(os.path.join(HERE, ip, "twitch", "badges", "*_72.png")))
    img = Image.new("RGB", (W, 150), bg)
    d = ImageDraw.Draw(img)
    d.text((10, 4), "Twitch sub badges 72 / 36 / 18 (1, 2, 3, 6, 9, 12 months)", font=F, fill=(239, 239, 241))
    x = 10
    for f in fs:
        for s in (72, 36, 18):
            im = Image.open(f.replace("_72.png", f"_{s}.png")).convert("RGBA")
            img.paste(im, (x, 40 + (72 - s) // 2), im); x += s + 8
        d.text((x - 140, 120), os.path.basename(f)[:3], font=Fs, fill=(180, 180, 180))
        x += 30
    return img


def stack(parts):
    h = sum(p.height for p in parts) + 6 * len(parts)
    out = Image.new("RGB", (W, h), (12, 12, 12)); y = 0
    for p in parts:
        out.paste(p, (0, y)); y += p.height + 6
    return out


if __name__ == "__main__":
    sheets = []
    for ip in IPS:
        b = os.path.join(HERE, ip)
        de = sorted(glob.glob(os.path.join(b, "discord", "emoji", "*.png")))
        man = json.load(open(os.path.join(b, "manifest.json")))
        order = {v["discord"]: k for k, v in man["static"].items()}
        de.sort(key=lambda p: order[os.path.basename(p)[:-4]])
        aorder = {v["discord"]: k for k, v in man["animated"].items()}
        da = sorted(glob.glob(os.path.join(b, "discord", "emoji_anim", "*.gif")), key=lambda p: aorder[os.path.basename(p)[:-4]])
        ds = sorted(glob.glob(os.path.join(b, "discord", "stickers", "*.png")))
        t28 = [os.path.join(b, "twitch", "emotes", v["twitch"], v["twitch"] + "_28.png") for v in man["static"].values()]
        parts = [
            grid(de, 64, DARK, 24, f"{ip.upper()} - Discord emoji 128 (shown 64) on dark"),
            grid(de, 64, LIGHT, 24, "on light"),
            grid(da, 64, DARK, 27, "Discord animated emoji GIF - frame 1 / middle frame", k=0),
            grid(da, 64, LIGHT, 27, None, k=-1),
            grid(ds, 160, DARK, 10, "Discord stickers APNG 320 (shown 160) - middle frame", k=-1),
            chat(t28, TW, "Twitch chat - real 28 px emotes", 28),
            chat(de, DARK, "Discord inline - 22 px", 22),
            badges(ip, TW),
        ]
        s = stack(parts)
        s.save(os.path.join(HERE, f"contact_sheet_{ip}.jpg"), quality=88)
        sheets.append(s)
        print(ip, s.size)
    # overview: emoji on dark + chat per IP
    ov = stack([grid(sorted(glob.glob(os.path.join(HERE, ip, "discord", "emoji", "*.png"))), 64, DARK, 24,
                     f"{ip} - Discord emoji") for ip in IPS] +
               [grid(sorted(glob.glob(os.path.join(HERE, ip, "discord", "stickers", "*.png")))[:10], 160, DARK, 10,
                     f"{ip} - stickers (first 10)", k=-1) for ip in IPS])
    ov.save(os.path.join(HERE, "contact_sheet_emotes.jpg"), quality=88)
    print("overview", ov.size)
