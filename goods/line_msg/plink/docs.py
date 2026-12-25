"""Writes STORE.md (EN/JA store kit + launch-day text-box table), product.json and copies STORE.md to launch_kit/line/plink_msg_STORE.md.
Run after build.py + qa.py:  python3 docs.py"""
import os, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "1.0.0"; DATE = "2026-12-25"
A = json.load(open(os.path.join(HERE, "text_areas.json")))["stickers"]
Q = json.load(open(os.path.join(HERE, "qa.json")))["summary"]
kb = max(os.path.getsize(os.path.join(HERE, "stickers", f)) for f in os.listdir(os.path.join(HERE, "stickers"))) // 1024
rows = "\n".join(f"| {k} | {v['name']} | {v['layout']} / {v['card']} | {v['box_px']} | {v['box_pct']} | {v['sample']} |" for k, v in A.items())
store = f"""# LINE message stickers "Plink" (X33, メッセージスタンプ) - store kit
Status: READY (assets only; the OWNER uploads on launch day, launch_kit/README.md). Nothing uploaded, no account made.
Files: stickers/01.png-24.png (370x320 transparent PNG, no text, <= {kb} KB each), main.png 240x240, tab.png 96x74.
What is special: the BUYER types their own words (1-100 characters) on each sticker. Plink, the rainbow drum major of Paint Parade, presents a blank card with his paintbrush baton, peeks over it or stands on it.
Rebuild: `python3 build.py --preset max && python3 qa.py && for k in check dark guide chat; do python3 sheet.py $k; done && python3 docs.py` (0 FAILS). Version: product.json / CHANGELOG.md.
Upload zip: `mkdir up && cp stickers/*.png main.png tab.png up/ && cd up && zip ../plink_msg.zip *.png`.

## Launch-day steps in LINE Creators Market (owner)
1. New item -> メッセージスタンプ -> count 24 -> upload the zip.
2. スタイル情報: for each sticker draw the text box on the red rectangle shown in contact_sheet_guide.png (exact numbers below: left, top, right, bottom on the 370x320 image). Rotation 0, align center, font: a round gothic (Plink's game font Fredoka is round too), colour dark purple-brown or black (cards are light pastels), outline off.
3. Preview each with a short and a long text (e.g. "OK!" and "Thank you so much for today, see you next week!"). R/L stickers have tall boxes: long words wrap to 3-4 lines. previews/ shows how sample words should sit.
4. Export the style files (message-<id>.style) and save them to goods/line_msg/plink/style/ so the next version can re-import them (do not rename).

| no. | theme | layout / card | text box px [l,t,r,b] | box % | sample words (preview only, Plink voice) |
|---|---|---|---|---|---|
{rows}

## Title (max 40 chars)
- EN: Plink the Paint Blob: Your Words
- JA: ペイントパレード プリンク メッセージスタンプ

## Description (max 160 chars)
- EN: Write your own words! Plink, the loud rainbow drum major of Paint Parade, shows your message on a card: hi, thanks, sorry, good night, birthday, New Year and more. 24 stickers.
- JA: 好きな言葉を入れられる！ペイントパレードのにぎやかな虹色ドラムメジャー「プリンク」が、あなたのメッセージをカードで見せます。あいさつ・お礼・おやすみ・誕生日・お正月など24種。

## Catch (JA, for posts)
- 文字が打てるプリンク、できました。「ありがとう」も「いま向かってる」も、プリンクがバトンで大きく見せます。

## Creator / copyright
- Creator name: Lanternfold Studio / Copyright: (c) Lanternfold Studio

## Price (PRICING.md logic)
- Suggested: 250 JPY (verify the message-sticker tier in the uploader). The 40-sticker static Plink set stays the 120 JPY door item; this is the "use it every day" upgrade for people who already like Plink, same tier as the animated set and the Ranta message set. No permanent cuts; join LINE sales events.

## Tags / keywords
paint, rainbow, blob, parade, cute, message, custom text, your words, greeting, thanks, sorry, good night, birthday, New Year, Christmas, Plink, Paint Parade, メッセージ, 文字入れ, 虹色, パレード, プリンク, かわいい, あいさつ, ありがとう, おやすみ, 誕生日

## Canon check
Plink only from the canonical cairo geometry (goods/line/plink/make_stickers.plink = paintparade plinkDraw: drip body, rainbow gradient, ink #3a2340, drum hat + pixel plume, paintbrush baton in the right hand); loud/cheerful moods + the canon deadpan/smug side (10 peek glance, 20 tired flat, 22 "Told you." smirk); "Pop it!" + parade notes on the paint-drip cards; never the Grey; no text in any image.
"""
open(os.path.join(HERE, "STORE.md"), "w").write(store)
lk = os.path.join(HERE, "..", "..", "..", "launch_kit", "line", "plink_msg_STORE.md"); shutil.copy(os.path.join(HERE, "STORE.md"), lk)
prod = {
 "id": "line-msg-plink-X33", "kind": "LINE message sticker set (メッセージスタンプ: 24 base PNG 370x320 + main 240x240 + tab 96x74 + one text box per sticker)",
 "ip": "Plink", "version": VERSION, "preset": "max", "date": DATE,
 "spec": {"source": "creator.line.me/ja/guideline/messagesticker/ + /detail/ (read 2026-12-25 for X32)", "count": "8/16/24 (this set 24)",
          "base": "max 370x320 PNG, transparent, RGB, >= 72 dpi, even sizes, <= 1 MB; NO text in the image",
          "text": "one box per sticker drawn in LINE's style tool, inside the image, 1-100 chars, auto wrap/shrink", "main": "240x240", "tab": "96x74", "margin": "added by LINE; we keep ~10 px"},
 "source": ["build.py (sticker table: pose + layout R/L/P/S + card style card/note/cloud/ticket/paint/canvas + props; compose -> text_area -> normalize margin)",
            "TremenVR/goods/line/plink/make_stickers.py plink() (canonical Plink cairo geometry = paintparade plinkDraw) + prop art", "Fredoka-Bold.ttf (previews only)"],
 "build": "python3 build.py --preset max && python3 qa.py && for k in check dark guide chat; do python3 sheet.py $k; done && python3 docs.py",
 "presets": {"draft": "store PNGs + text_areas.json + previews", "standard": "+ masters/standard 740x640", "max": "+ masters/max 1480x1280 (vector re-render at 2x)"},
 "outputs": ["stickers/01-24.png 370x320", "main.png", "tab.png", "text_areas.json (box per sticker, px + %)", "contact_sheet_guide.png (red = text box to copy)",
             "previews/ (sample words, NOT uploaded)", "masters/standard", "masters/max"],
 "qa": {"tool": "qa.py", "fails": len(Q["fails"]), "plink_body_share_mean": Q["plink_share_mean"], "plink_body_share_min": Q["plink_share_min"],
        "smallest_text_box_px": Q["box_min"], "min_sample_words_px": Q["font_px_min"], "text_box_dirty_px": 0},
 "changelog": "CHANGELOG.md", "stores": {"line": "not uploaded (owner, launch day)"}}
json.dump(prod, open(os.path.join(HERE, "product.json"), "w"), indent=1, ensure_ascii=False)
print("STORE.md product.json", lk)
