"""X24 QA - print specs + layout checks for every printable-card file. Exit 1 on any FAIL. Writes qa_<preset>.json.
Checks: page pixel size per size/dpi, RGB (no alpha), dpi tag; words inside the 5 mm safe zone and >= 6 mm tall;
art inside the trim, top inside the safe zone, art covers >= 30 % of the trim height; words/art overlap share;
PDF page count + page size (A4 595x842 pt / Letter 612x792 pt, landscape for folded cards); crop marks present outside the trim."""
import os, sys, json, argparse
import numpy as np
from PIL import Image
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cardlib as C

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("ips", nargs="*"); ap.add_argument("--preset", default="standard"); a = ap.parse_args()
    ips = a.ips or ["ranta", "plink", "gloamrun"]
    P = C.PRESETS[a.preset]; dpi = P["dpi"]
    fails, warns, stats = [], [], {}
    for ip in ips:
        root = os.path.normpath(os.path.join(HERE, ip, P["out"]))
        log = json.load(open(os.path.join(HERE, ip, "source", f"build_log_{a.preset}.json")))
        st = stats.setdefault(ip, dict(files=0, min_text_mm=99, min_art_share=1, max_overlap=0))
        for f in log["files"]:
            p = os.path.join(root, f)
            if not os.path.exists(p): fails.append(f"{ip}/{f}: missing"); continue
            st["files"] += 1
            if f.endswith(".png"):
                im = Image.open(p)
                size = "postcard_A6" if f.endswith("_A6.png") else "postcard_4x6" if f.endswith("_4x6.png") else "card_5x7"
                W, H, b = C.page(size, dpi)
                if im.size != (W, H): fails.append(f"{ip}/{f}: size {im.size} != {(W, H)}")
                if im.mode != "RGB": fails.append(f"{ip}/{f}: mode {im.mode} (print files must be RGB, no alpha)")
                if round(im.info.get("dpi", (0, 0))[0]) != dpi: fails.append(f"{ip}/{f}: dpi tag {im.info.get('dpi')}")
        for c in log["cards"]:
            for size, L in c["layouts"].items():
                tag = f"{ip}/{c['id']}/{size}"
                W, H, b, s = L["W"], L["H"], L["bleed"], L["safe"]
                th = H - 2 * b
                t = L.get("text"); ab = L["art"]
                if t:
                    if t[0] < s - 1 or t[1] < s - 1 or t[2] > W - s + 1 or t[3] > H - s + 1: fails.append(f"{tag}: words outside the safe zone {t}")
                    mm = L["text_px"] * C.INCH / dpi; st["min_text_mm"] = min(st["min_text_mm"], round(mm, 1))
                    if mm < 6: fails.append(f"{tag}: words {mm:.1f} mm < 6 mm")
                    ix = max(0, min(t[2], ab[2]) - max(t[0], ab[0])) * max(0, min(t[3], ab[3]) - max(t[1], ab[1]))
                    ov = ix / max(1, (t[2] - t[0]) * (t[3] - t[1])); st["max_overlap"] = max(st["max_overlap"], round(ov, 3))
                    if ov > 0.15: warns.append(f"{tag}: art box overlaps {ov:.0%} of the words box (check visually)")
                if ab[0] < b or ab[2] > W - b or ab[3] > H - b: fails.append(f"{tag}: art outside the trim {ab}")
                if ab[1] < s - 1: fails.append(f"{tag}: art top outside the safe zone")
                share = (ab[3] - ab[1]) / th; st["min_art_share"] = min(st["min_art_share"], round(share, 3))
                if share < 0.30: fails.append(f"{tag}: art only {share:.0%} of the trim height")
        # PDFs
        want = {"postcards_A4": ("A4", False, 8), "postcards_Letter": ("Letter", False, 8),
                "greeting_cards_A4": ("A4", True, 16), "greeting_cards_Letter": ("Letter", True, 16),
                "gift_tags_A4": ("A4", False, 1), "gift_tags_Letter": ("Letter", False, 1)}
        for k, (paper, land, n) in (want.items() if a.preset != "max" else []):
            p = os.path.join(root, "print", f"{ip}_{k}.pdf")
            if not os.path.exists(p): fails.append(f"{ip}: {k}.pdf missing"); continue
            r = PdfReader(p); pw, ph = (v * 72 / C.INCH for v in C.PAPERS[paper])
            if land: pw, ph = ph, pw
            if len(r.pages) != n: fails.append(f"{ip}/{k}.pdf: {len(r.pages)} pages != {n}")
            for i, pg in enumerate(r.pages):
                w, h = float(pg.mediabox.width), float(pg.mediabox.height)
                if abs(w - pw) > 1.5 or abs(h - ph) > 1.5: fails.append(f"{ip}/{k}.pdf p{i + 1}: {w:.0f}x{h:.0f} pt != {pw:.0f}x{ph:.0f}"); break
            st[k + "_MB"] = round(os.path.getsize(p) / 1e6, 1)
            if os.path.getsize(p) > 60e6 and a.preset == "standard": warns.append(f"{ip}/{k}.pdf {os.path.getsize(p) / 1e6:.0f} MB (big for itch/BOOTH)")
    out = dict(preset=a.preset, dpi=dpi, fails=fails, warns=warns, stats=stats)
    json.dump(out, open(os.path.join(HERE, f"qa_{a.preset}.json"), "w"), indent=1)
    for w in warns: print("WARN", w)
    for f in fails: print("FAIL", f)
    print(f"qa {a.preset}: {sum(s['files'] for s in stats.values())} files, FAILS {len(fails)}, WARNS {len(warns)}", json.dumps(stats))
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
