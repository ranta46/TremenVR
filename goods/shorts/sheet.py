#!/usr/bin/env python3
"""Contact sheets of the shorts (frames every --step s, read back from the encoded MP4 = what viewers get).
    python3 sheet.py [--preset standard] [--step 1.0] [--ip ranta] [--kind stickers]  -> contact_sheet_<ip|all>.jpg
"""
import os, sys, json, argparse, subprocess, tempfile, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def frames(mp4, step, tw):
    tmp = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-vf", f"fps=1/{step},scale={tw}:-2", os.path.join(tmp, "f%03d.png")], check=True)
    return [Image.open(p).convert("RGB") for p in sorted(glob.glob(os.path.join(tmp, "f*.png")))]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard"); ap.add_argument("--step", type=float, default=1.0)
    ap.add_argument("--ip"); ap.add_argument("--kind"); ap.add_argument("--tw", type=int, default=216); ap.add_argument("--out")
    a = ap.parse_args()
    log = json.load(open(os.path.join(HERE, "source", f"build_log_{a.preset}.json")))["shorts"]
    rows = [r for r in log if (not a.ip or r["ip"] == a.ip) and (not a.kind or r["kind"] == a.kind)]
    strips = []
    f = ImageFont.truetype(FONT, 22)
    for r in rows:
        fr = frames(os.path.join(ROOT, r["file"]), a.step, a.tw)
        th = fr[0].height; strip = Image.new("RGB", (len(fr) * (a.tw + 6) + 6, th + 44), (30, 30, 36))
        d = ImageDraw.Draw(strip); d.text((8, 8), f"{r['ip']} / {r['kind']}  {r['dur']} s  ({a.step} s step)", font=f, fill=(255, 255, 255))
        for i, im in enumerate(fr): strip.paste(im, (6 + i * (a.tw + 6), 38))
        strips.append(strip)
    W = max(s.width for s in strips); H = sum(s.height for s in strips)
    sheet = Image.new("RGB", (W, H), (30, 30, 36)); y = 0
    for s in strips: sheet.paste(s, (0, y)); y += s.height
    out = a.out or os.path.join(HERE, f"contact_sheet_{a.ip or 'all'}{'_' + a.kind if a.kind else ''}.jpg")
    sheet.save(out, quality=88); print(out, sheet.size)

if __name__ == "__main__":
    main()
