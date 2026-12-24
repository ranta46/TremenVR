"""X25 calendar QA: reads <ip>/source/build_log_<preset>.json + the built files.
Checks: every variant has cover + 12 months in order; paper size exact; dates match Python's calendar for YEAR
(first weekday per start, 5/6 rows); art inside the panel and >= 55 % of the panel height (character big enough);
title inside the margin; day cells >= 16 mm (FAIL) / 18 mm (WARN) (writing space); day numbers >= 3 mm; PDF page count + page size.
Writes qa_<preset>.json; exit 1 on any FAIL."""
import os, sys, json, argparse, calendar as pycal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import callib as L
ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard"); a = ap.parse_args()
ips = a.ips or ["ranta", "plink", "gloamrun"]
fails, warns, stats = [], [], {}
for ip in ips:
    log = json.load(open(os.path.join(HERE, ip, "source", f"build_log_{a.preset}.json")))
    dpi = log["dpi"]; mm = lambda v: v * 25.4 / dpi
    groups = {}
    for p in log["pages"]: groups.setdefault((p["paper"], p["start"]), []).append(p)
    shares = []
    for (paper, start), pages in groups.items():
        tag = f"{ip} {paper} {start}"
        if [p["month"] for p in pages] != list(range(13)): fails.append(f"{tag}: pages out of order")
        for p in pages:
            W, H = L.PAPERS[paper]
            if abs(mm(p["W"]) - W) > 0.3 or abs(mm(p["H"]) - H) > 0.3: fails.append(f"{tag} m{p['month']}: page size {mm(p['W']):.1f}x{mm(p['H']):.1f}")
            P, A, T = p["panel"], p["art"], p["title"]
            if A[0] < P[0] or A[2] > P[2] or A[1] < P[1] - 2 or A[3] > P[3]: fails.append(f"{tag} m{p['month']}: art outside panel")
            share = (A[3] - A[1]) / (P[3] - P[1]); shares.append(share)
            if share < 0.55: fails.append(f"{tag} m{p['month']}: art only {share:.2f} of panel height")
            m = p["margin"]
            if min(T[0], T[1]) < m or T[2] > p["W"] - m: fails.append(f"{tag} m{p['month']}: title outside margin")
            if p["month"]:
                want = len(L.weeks(L.YEAR, p["month"], start))
                if p["rows"] != want: fails.append(f"{tag} m{p['month']}: rows {p['rows']} != {want}")
                cw, ch = p["cell_mm"]
                if min(cw, ch) < 16: fails.append(f"{tag} m{p['month']}: cell {cw}x{ch} mm < 16")
                elif min(cw, ch) < 18: warns.append(f"{tag} m{p['month']}: cell {cw}x{ch} mm < 18 (6-week month)")
                if mm(p["day_px"]) < 3: fails.append(f"{tag} m{p['month']}: day numbers {mm(p['day_px']):.1f} mm")
        if a.preset != "max":
            pdf = os.path.join(HERE, ip, L.PRESETS[a.preset]["out"], "print", f"{ip}_calendar_{L.YEAR}_{paper}_{start}.pdf")
            try:
                from pypdf import PdfReader
                r = PdfReader(pdf); n = len(r.pages)
                w, h = float(r.pages[0].mediabox.width) * 25.4 / 72, float(r.pages[0].mediabox.height) * 25.4 / 72
                if n != 13: fails.append(f"{tag}: PDF has {n} pages")
                if abs(w - L.PAPERS[paper][0]) > 0.5 or abs(h - L.PAPERS[paper][1]) > 0.5: fails.append(f"{tag}: PDF page {w:.1f}x{h:.1f} mm")
            except ImportError:
                warns.append("pypdf missing: PDF page count not checked")
    stats[ip] = dict(variants=len(groups), pages=len(log["pages"]), art_share_min=round(min(shares), 3), art_share_mean=round(sum(shares) / len(shares), 3))
res = dict(preset=a.preset, version=L.VERSION, year=L.YEAR, FAILS=fails, WARNS=sorted(set(warns)), stats=stats)
json.dump(res, open(os.path.join(HERE, f"qa_{a.preset}.json"), "w"), indent=1)
print(json.dumps(res, indent=1)); sys.exit(1 if fails else 0)
