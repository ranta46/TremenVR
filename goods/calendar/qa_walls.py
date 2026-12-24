"""X25b calendar wallpaper QA: reads <ip>/source/walls_log_<preset>.json + opens every file.
Checks: 12 months per size x week start; file exists with the exact pixel size; week rows match Python's calendar;
phone: character + card below the clock zone (27 % of the height), card above the bottom 12 % (buttons/dock);
desktop: character right of the icon column (12 %), card above the taskbar (93 %); card never overlaps the character;
month name never runs into the year; day numbers >= 2.4 % (phone) / 2.0 % (desktop) of the short side; weekday names >= 1.1 %;
character height >= 45 % of its box (FAIL) / 55 % (WARN).
v1.1: phone "core" (character + ground props, wallib.core_bbox) below the clock zone; phone_character_h = core height / H (stats). Writes qa_walls_<preset>.json; exit 1 on any FAIL."""
import os, sys, json, argparse
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import callib as L, wallib as WL
ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard"); a = ap.parse_args()
ips = a.ips or ["ranta", "plink", "gloamrun"]; P = WL.WPRESETS[a.preset]
fails, warns, stats = [], [], {}
for ip in ips:
    log = json.load(open(os.path.join(HERE, ip, "source", f"walls_log_{a.preset}.json")))
    groups = {}
    for w in log["walls"]: groups.setdefault((w["kind"], w["W"], w["H"], w["start"]), []).append(w)
    want = {(k, W, H, s) for k in ("phone", "desktop") for (W, H) in P[k] for s in P["starts"]}
    if set(groups) != want: fails.append(f"{ip}: variants {sorted(groups)} != {sorted(want)}")
    shares, cores = [], []
    for key, ws in groups.items():
        kind, W, H, start = key; tag = f"{ip} {kind} {W}x{H} {start}"
        if [w["month"] for w in ws] != list(range(1, 13)): fails.append(f"{tag}: months out of order")
        for w in ws:
            t = f"{tag} m{w['month']}"
            fp = os.path.join(HERE, ip, w["file"])
            if not os.path.exists(fp): fails.append(f"{t}: missing file"); continue
            if Image.open(fp).size != (W, H): fails.append(f"{t}: size {Image.open(fp).size}")
            if w["rows"] != len(L.weeks(L.YEAR, w["month"], start)): fails.append(f"{t}: rows")
            A, B, C = w["art"], w["art_box"], w["card"]; short = min(W, H)
            if A[0] < B[0] - 2 or A[2] > B[2] + 2 or A[1] < B[1] - 2: fails.append(f"{t}: art outside its box")
            if not (A[2] <= C[0] or A[0] >= C[2] or A[3] <= C[1] or A[1] >= C[3]): fails.append(f"{t}: card overlaps the character")
            if kind == "phone":
                K = w.get("core")                                         # v1.1: the character itself (sky decorations fade out above 27 %)
                if K and K[1] < H * .27: fails.append(f"{t}: character in the clock zone")
                if K: cores.append((K[3] - K[1]) / H)
                if A[1] < H * .27 or C[1] < H * .27: fails.append(f"{t}: something in the clock zone")
                if C[3] > H * .88: fails.append(f"{t}: card in the bottom 12 %")
            else:
                if A[0] < W * .12: fails.append(f"{t}: character in the icon column")
                if C[3] > H * .93: fails.append(f"{t}: card behind the taskbar")
            tb = w["title_box"]
            if tb[1] > tb[2]: fails.append(f"{t}: month name runs into the year")
            if w["day_px"] < short * (0.024 if kind == "phone" else 0.020): fails.append(f"{t}: day numbers {w['day_px']} px")
            if w["weekday_px"] < short * 0.011: fails.append(f"{t}: weekday names {w['weekday_px']} px")
            sh = (A[3] - A[1]) / (B[3] - B[1]); shares.append(sh)
            if sh < .45: fails.append(f"{t}: character only {sh:.2f} of its box")
            elif sh < .55: warns.append(f"{t}: character {sh:.2f} of its box")
    stats[ip] = dict(files=len(log["walls"]), art_share_min=round(min(shares), 3), art_share_mean=round(sum(shares) / len(shares), 3),
                     phone_character_h_min=round(min(cores), 3) if cores else None, phone_character_h_mean=round(sum(cores) / len(cores), 3) if cores else None)
res = dict(preset=a.preset, version=WL.WALL_VERSION, year=L.YEAR, FAILS=fails, WARNS=warns, stats=stats)
json.dump(res, open(os.path.join(HERE, f"qa_walls_{a.preset}.json"), "w"), indent=1)
print(json.dumps(dict(res, WARNS=warns[:10], n_warns=len(warns)), indent=1)); sys.exit(1 if fails else 0)
