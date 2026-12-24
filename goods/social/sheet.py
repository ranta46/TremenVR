#!/usr/bin/env python3
"""Contact sheets for visual review: python3 sheet.py --preset standard [--fmt feed|story] [ip ...] -> contact_sheet_<fmt>.jpg"""
import os, sys, json, argparse
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard")
ap.add_argument("--fmt", default="feed"); ap.add_argument("--out"); ap.add_argument("--w", type=int, default=300); a = ap.parse_args()
log = json.load(open(os.path.join(HERE, "source", f"build_log_{a.preset}.json")))
ps = [p for p in log["posts"] if p["fmt"] == a.fmt and (not a.ips or p["ip"] in a.ips)]
ips = sorted({p["ip"] for p in ps}, key=["ranta", "plink", "gloamrun"].index); cols = max(len([p for p in ps if p["ip"] == i]) for i in ips)
tw = a.w; th = int(tw * ps[0]["H"] / ps[0]["W"]); pad = 10
sheet = Image.new("RGB", (cols * (tw + pad) + pad, len(ips) * (th + 30 + pad) + pad), (230, 230, 235)); d = ImageDraw.Draw(sheet)
for r, ip in enumerate(ips):
    for c, p in enumerate([p for p in ps if p["ip"] == ip]):
        im = Image.open(os.path.join(ROOT, p["file"])).convert("RGB").resize((tw, th), Image.LANCZOS)
        x, y = pad + c * (tw + pad), pad + r * (th + 30 + pad); sheet.paste(im, (x, y + 24))
        d.text((x, y + 4), p["kind"], fill=(40, 40, 50), font=ImageFont.load_default(16))
sheet.save(a.out or os.path.join(HERE, f"contact_sheet_{a.fmt}.jpg"), quality=88); print("sheet", a.out or f"contact_sheet_{a.fmt}.jpg", sheet.size)
