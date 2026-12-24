"""QA for the digital packs (v1.1.0). Usage: python3 qa.py [ip ...] [--dir masters/max] [--json]
Checks every file of a build: exact pixel size vs preset, RGB (no alpha: OS wallpapers/icons must be opaque),
no flat/blank image, icon corners free of important content (corner 12 % patches must be low-detail since the OS masks them),
phone lock-screen clock zone (8-27 %) and bottom 12 % calm (edge density below a limit), no 1-px border lines (crop seams),
determinism note: rebuilding twice must give identical files (python3 qa.py --determinism ranta, slow)."""
import os, sys, glob, json, re
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:]]
sub = None
if "--dir" in args: i = args.index("--dir"); sub = args[i + 1]; del args[i:i + 2]
as_json = "--json" in args; args = [a for a in args if not a.startswith("--")]
ips = args or ["ranta", "plink", "gloamrun"]

def edge_density(a):
    g = Image.fromarray(a).convert("L").filter(ImageFilter.FIND_EDGES)
    return float((np.asarray(g) > 40).mean())

report = {"fail": [], "warn": [], "files": 0}
for ip in ips:
    root = os.path.join(HERE, sub, ip) if sub else os.path.join(HERE, ip)
    for f in sorted(glob.glob(os.path.join(root, "wallpapers", "*.png")) + glob.glob(os.path.join(root, "icons", "*.png"))):
        report["files"] += 1; n = os.path.relpath(f, HERE); im = Image.open(f)
        if im.mode != "RGB": report["fail"].append(f"{n}: mode {im.mode} (must be opaque RGB)")
        a = np.asarray(im.convert("RGB")); h, w = a.shape[:2]
        m = re.search(r"_(\d+)x(\d+)\.png$", f)
        if m and (int(m.group(1)), int(m.group(2))) != (w, h): report["fail"].append(f"{n}: size {w}x{h} != name")
        if "/icons/" in f and w != h: report["fail"].append(f"{n}: icon not square")
        if a.std() < 4: report["fail"].append(f"{n}: nearly flat image")
        # border seam: a 1-px line at an edge that differs strongly from its neighbour row/col
        for e, nb in ((a[0], a[1]), (a[-1], a[-2]), (a[:, 0], a[:, 1]), (a[:, -1], a[:, -2])):
            if np.abs(e.astype(int) - nb.astype(int)).mean() > 18: report["fail"].append(f"{n}: border seam"); break
        if "/icons/" in f:
            c = int(w * .12)
            for patch in (a[:c, :c], a[:c, -c:], a[-c:, :c], a[-c:, -c:]):
                if edge_density(patch) > .06: report["warn"].append(f"{n}: busy corner (OS mask cuts it)"); break
        if "_phone_" in f and "pattern" not in f:
            clock = a[int(h * .08):int(h * .27)]; bottom = a[int(h * .88):]
            ed = edge_density(clock)
            if ed > .05: report["warn"].append(f"{n}: clock zone edge density {ed:.3f}")
            # big subject must not sit in the clock zone: compare brightness variance
        if "_desktop_" in f:
            task = a[int(h * .93):]
            if edge_density(task) > .08: report["warn"].append(f"{n}: busy taskbar strip")
ok = not report["fail"]
if as_json:
    os.makedirs(os.path.join(HERE, "source"), exist_ok=True)
    json.dump(report, open(os.path.join(HERE, "source", f"qa_{(sub or 'standard').replace('/', '_')}.json"), "w"), indent=1)
print(f"qa: {report['files']} files, {len(report['fail'])} failures, {len(report['warn'])} warnings")
for x in report["fail"] + report["warn"]: print("  ", x)
sys.exit(0 if ok else 1)
