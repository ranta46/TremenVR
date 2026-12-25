"""Writes STORE.md (EN/JA store kit + launch-day text-box table), product.json and copies STORE.md to launch_kit/line/gloamrun_msg_STORE.md.
Run after build.py + qa.py:  python3 docs.py"""
import os, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "1.0.0"; DATE = "2026-12-25"
A = json.load(open(os.path.join(HERE, "text_areas.json")))["stickers"]
Q = json.load(open(os.path.join(HERE, "qa.json")))["summary"]
kb = max(os.path.getsize(os.path.join(HERE, "stickers", f)) for f in os.listdir(os.path.join(HERE, "stickers"))) // 1024
rows = "\n".join(f"| {k} | {v['name']} | {v['layout']} / {v['card']} | {v['box_px']} | {v['box_pct']} | {v['sample']} |" for k, v in A.items())
store = f"""# LINE message stickers "Gloamrun: Rook & the Hush" (X34, メッセージスタンプ) - store kit
Status: READY (assets only; the OWNER uploads on launch day, launch_kit/README.md). Nothing uploaded, no account made.
Files: stickers/01.png-24.png (370x320 transparent PNG, no text, <= {kb} KB each), main.png 240x240, tab.png 96x74.
What is special: the BUYER types their own words (1-100 characters) on each sticker. Rook, the brave little conductor of the last night train, holds up a ticket, a station sign, a timetable or a lamp-lit card with your message - or peeks over it. Once, the Hush peeks over the card behind him.
Rebuild: `python3 build.py --preset max && python3 qa.py && for k in check dark guide chat; do python3 sheet.py $k; done && python3 docs.py` (0 FAILS). Needs TheHush cloned next to TremenVR. Version: product.json / CHANGELOG.md.
Upload zip: `mkdir up && cp stickers/*.png main.png tab.png up/ && cd up && zip ../gloamrun_msg.zip *.png`.

## Launch-day steps in LINE Creators Market (owner)
1. New item -> メッセージスタンプ -> count 24 -> upload the zip.
2. スタイル情報: for each sticker draw the text box on the red rectangle shown in contact_sheet_guide.png (exact numbers below: left, top, right, bottom on the 370x320 image). Rotation 0, align center, a bold gothic font, colour near-black navy (all cards are light paper colours), outline off.
3. Preview each with a short and a long text (e.g. "OK!" and "Thank you so much for today, see you next week!"). previews/ shows how sample words should sit.
4. Export the style files and save them to goods/line_msg/gloamrun/style/ so the next version can re-import them (do not rename).

| no. | theme | layout / card | text box px [l,t,r,b] | box % | sample words (preview only) |
|---|---|---|---|---|---|
{rows}

## Title (max 40 chars)
- EN: Gloamrun: Rook's Night Train Messages
- JA: グロームラン 車掌ルークのメッセージスタンプ

## Description (max 160 chars)
- EN: Write your own words! Rook, the little conductor of the last night train, shows your message on a ticket, station sign or timetable. Hi, thanks, sorry, good night and more. 24 stickers.
- JA: 好きな言葉を入れられる！最後の夜行列車の小さな車掌「ルーク」が、切符・駅名標・時刻表であなたのメッセージを見せます。あいさつ・お礼・おやすみ・お祝いなど24種。

## Catch (JA, for posts)
- 文字が打てるルーク、発車します。「いま向かってる」も「おやすみ」も、切符や駅名標に書いて車掌がお届け。

## Creator / copyright
- Creator name: Lanternfold Studio / Copyright: (c) Lanternfold Studio

## Price (PRICING.md logic)
- Suggested: 250 JPY (verify the message-sticker tier in the uploader). The 40-sticker static Gloamrun set stays the 120 JPY door item; this is the everyday upgrade, same tier as the Ranta and Gloamrun message sets and the animated sets. No permanent cuts; join LINE sales events.

## Tags / keywords
train, night train, conductor, ticket, station, timetable, message, custom text, your words, greeting, thanks, sorry, good night, birthday, New Year, Rook, Hush, Gloamrun, メッセージ, 文字入れ, 電車, 夜行列車, 車掌, 切符, 駅, ルーク, グロームラン, あいさつ, おやすみ

## Canon check
Rook only from TheHush/film_kit/gloamrun_engine.py draw_rook through the X6 sticker module (poses idle/wave/point/ahead/sad/celebrate/down/shh/flinch, engine inputs only; soft glows off); white die-cut like the whole Gloamrun line. Only Rook "talks": the Hush never holds a card - it appears once (16), peeking over the card behind a scared Rook (lamp dimmed, eye 0.35 = canon hiding rule). Honest key spins fast = scared (15 Not scary!, 23 Hurry!). No text in any image.
"""
open(os.path.join(HERE, "STORE.md"), "w").write(store)
lk = os.path.join(HERE, "..", "..", "..", "launch_kit", "line", "gloamrun_msg_STORE.md"); shutil.copy(os.path.join(HERE, "STORE.md"), lk)
prod = {
 "id": "line-msg-gloamrun-X34", "kind": "LINE message sticker set (メッセージスタンプ: 24 base PNG 370x320 + main 240x240 + tab 96x74 + one text box per sticker)",
 "ip": "Gloamrun (Rook & the Hush)", "version": VERSION, "preset": "max", "date": DATE,
 "spec": {"source": "creator.line.me/ja/guideline/messagesticker/ + /detail/ (read 2026-12-25 for X32)", "count": "8/16/24 (this set 24)",
          "base": "max 370x320 PNG, transparent, RGB, >= 72 dpi, even sizes, <= 1 MB; NO text in the image",
          "text": "one box per sticker drawn in LINE's style tool, inside the image, 1-100 chars, auto wrap/shrink", "main": "240x240", "tab": "96x74", "margin": "added by LINE; we keep ~10 px"},
 "source": ["build.py (sticker table: Rook pose + layout R/L/P/W + card style ticket/sign/timetable/lantern/night/note + props; compose (padded) -> die-cut -> text_area -> normalize margin)",
            "TremenVR/goods/line/gloamrun/make_stickers.py (X6: Stage, bust, props, hush_img, die-cut look)", "TheHush/film_kit/gloamrun_engine.py draw_rook / draw_hush (canonical)"],
 "build": "python3 build.py --preset max && python3 qa.py && for k in check dark guide chat; do python3 sheet.py $k; done && python3 docs.py",
 "presets": {"draft": "store PNGs + text_areas.json + previews", "standard": "+ masters/standard 740x640", "max": "+ masters/max 1480x1280 (Rook re-rendered from the engine at 2x)"},
 "outputs": ["stickers/01-24.png 370x320", "main.png", "tab.png", "text_areas.json (box per sticker, px + %)", "contact_sheet_guide.png (red = text box to copy)",
             "previews/ (sample words, NOT uploaded)", "masters/standard", "masters/max"],
 "qa": {"tool": "qa.py", "fails": len(Q["fails"]), "smallest_text_box_px": Q["box_min"], "min_sample_words_px": Q["font_px_min"], "text_box_dirty_px": 0},
 "changelog": "CHANGELOG.md", "stores": {"line": "not uploaded (owner, launch day)"}}
json.dump(prod, open(os.path.join(HERE, "product.json"), "w"), indent=1, ensure_ascii=False)
print("STORE.md product.json", lk)
