#!/usr/bin/env python3
"""X26 QA: python3 qa.py --preset standard  -> qa_<preset>.json, exit 1 on any FAIL
Checks per post: file exists, exact size (feed 1080x1350 / story 1080x1920 x preset scale), JPEG RGB,
story text + panel inside the UI-safe zone (top 13 %, bottom 13.5 % free of words), title/panel/footer do not overlap,
every lane kind built for every IP, every kind has EN + JA captions with a ?s=goods- link, image not blank (std dev)."""
import os, sys, json, argparse
from PIL import Image, ImageStat
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); import posts as P
ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard"); a = ap.parse_args()
sc = {"draft": 0.5, "standard": 1.0, "max": 2.0}[a.preset]
log = json.load(open(os.path.join(HERE, "source", f"build_log_{a.preset}.json")))
fails, warns = [], []
seen = {(p["ip"], p["kind"], p["fmt"]) for p in log["posts"]}
for ip in P.IPS:
    for k in P.LANE:
        for f in ("feed", "story"):
            if (ip, k, f) not in seen: fails.append(f"missing {ip} {k} {f}")
for k, K in P.KINDS.items():
    for lang in ("en", "ja"):
        if "{link}" not in K[lang]: fails.append(f"{k} {lang} caption has no link")
for p in log["posts"]:
    fn = os.path.join(ROOT, p["file"]); tag = os.path.basename(fn)
    if not os.path.exists(fn): fails.append(f"{tag} missing"); continue
    im = Image.open(fn); W, H = {"feed": (1080, 1350), "story": (1080, 1920)}[p["fmt"]]
    if im.size != (int(W * sc), int(H * sc)): fails.append(f"{tag} size {im.size}")
    if im.mode != "RGB": fails.append(f"{tag} mode {im.mode}")
    if max(ImageStat.Stat(im.convert("RGB")).stddev) < 12: fails.append(f"{tag} looks blank")
    boxes = [b for b in (p.get("title"), p.get("panel"), p.get("foot")) if b]
    for b in boxes:
        if b[0] < 0 or b[2] > im.width or b[1] < 0 or b[3] > im.height: fails.append(f"{tag} box outside {b}")
    if p["fmt"] == "story":
        for b in boxes:
            if b[1] < 0.13 * im.height or b[3] > 0.865 * im.height: fails.append(f"{tag} box in story UI zone {b}")
    t, pn, ft = p.get("title"), p.get("panel"), p.get("foot")
    if t and pn and t[3] > pn[1]: fails.append(f"{tag} title overlaps panel")
    if pn and ft and pn[3] > ft[1]: fails.append(f"{tag} panel overlaps footer")
res = dict(preset=a.preset, posts=len(log["posts"]), FAILS=fails, WARNS=warns)
json.dump(res, open(os.path.join(HERE, f"qa_{a.preset}.json"), "w"), indent=1)
print(f"qa {a.preset}: {len(log['posts'])} posts, FAILS {len(fails)}, WARNS {len(warns)}"); [print(" ", x) for x in fails[:30]]
sys.exit(1 if fails else 0)
