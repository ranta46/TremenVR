"""X24 store kit writer (idempotent): per IP STORE.md (EN/JA), product.json, CHANGELOG.md, HOW_TO_PRINT.txt (goes in the zip),
copies STORE.md to launch_kit/itch + launch_kit/booth, and packs dist/<ip>_printable_cards_v<ver>.zip + the 3-IP bundle
(zips are git-ignored: run `python3 build.py --preset standard && python3 docs.py` before upload)."""
import os, json, shutil, zipfile, glob
import cardlib as C
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
V = C.VERSION; DATE = "2026-12-25"

IPS = {
 "ranta": dict(name="Ranta", ja="ランタ", title="Ranta Printable Cards: Postcards, Greeting Cards + Gift Tags",
   ja_title="ランタ 印刷できるカードセット（ポストカード・二つ折りカード・ギフトタグ）",
   who="Ranta, the tiny shy lantern who shares his light", ja_who="灯りを分けてくれる、ちょっと臆病なちいさなランタン「ランタ」",
   scenes="on his night rooftop with a cake, a mug, a gift, Hoshi the star and THE SHARE spark",
   ja_scenes="夜の屋上で、ケーキ・マグ・プレゼント・相棒の星ホシ・灯りを分ける火花と一緒に",
   sig="Glow on.", ja_sig="Glow on.（灯りを、つないで。）",
   price="min $2.99", price_note="minimum price (alternates with Gloamrun free+suggested)", tags="Ranta, Hoshi, lantern, cozy, night, ランタ, ランタン, ほっこり"),
 "plink": dict(name="Plink", ja="プリンク", title="Plink Printable Cards: Postcards, Greeting Cards + Gift Tags",
   ja_title="プリンク 印刷できるカードセット（ポストカード・二つ折りカード・ギフトタグ）",
   who="Plink, the loud rainbow paint blob who leads the paint parade", ja_who="ペイントパレードを率いる、にぎやかな虹色のペンキのかたまり「プリンク」",
   scenes="with a cake, a mug, a gift, confetti pixels and paint splats",
   ja_scenes="ケーキ・マグ・プレゼント・紙ふぶきのピクセル・ペンキのしぶきと一緒に",
   sig="Pop it!", ja_sig="Pop it!（ポップしちゃえ！）",
   price="min $2.99", price_note="minimum price (alternates with Gloamrun free+suggested)", tags="Plink, Paint Parade, rainbow, colourful, pixel, プリンク, 虹色, カラフル"),
 "gloamrun": dict(name="Rook & the Hush", ja="ルーク＆ハッシュ", title="Gloamrun: Rook & the Hush Printable Cards - Postcards, Greeting Cards + Gift Tags",
   ja_title="Gloamrun ルーク＆ハッシュ 印刷できるカードセット（ポストカード・二つ折りカード・ギフトタグ）",
   who="Rook, the last train's grumpy-kind conductor, and the silent Hush", ja_who="最終列車の、ぶっきらぼうでやさしい車掌「ルーク」と、しゃべらない「ハッシュ」",
   scenes="on the night platform with a cake, stars, the first sunrise and a last-train ticket",
   ja_scenes="夜のホームで、ケーキ・星・はじめての朝日・最終列車のきっぷと一緒に",
   sig="All aboard!", ja_sig="All aboard!（ご乗車ください！）",
   price="free + suggested $2.99", price_note="free + suggested price (door item for the series; alternates with Ranta/Plink minimum)", tags="Gloamrun, Rook, the Hush, last train, night, spooky cute, ルーク, ハッシュ, 最終列車"),
}
OCC = "Thank you / Happy Birthday / Congrats / Good luck / Take care / Happy Holidays / Happy New Year / {sig}"
JA_OCC = "ありがとう・お誕生日おめでとう・おめでとう・がんばって・お大事に・ハッピーホリデー・あけましておめでとう・{sig}"

HOW = """{name} printable cards v{v} - Lanternfold Studio
HOW TO PRINT (EN)
- Print at 100 % / "actual size" (not "fit to page"). Matte card stock 200-300 gsm (A4 or US Letter) looks best.
- postcards_A4.pdf (A6 148 x 105 mm) / postcards_Letter.pdf (4 x 6 in): 2 cards per sheet. Page 1 = fronts, page 2 = backs:
  print double-sided, "flip on long edge" (or print page 1, put the sheet back in, print page 2). Cut on the black corner marks.
- greeting_cards_A4.pdf / _Letter.pdf: 8 folded cards, 5 x 7 in (fits A7 / C6-size envelopes). Each card = 2 pages (outside, inside):
  print double-sided, "flip on SHORT edge". Cut on the corner marks, fold on the small dashed marks at the top and bottom.
- gift_tags_A4.pdf / _Letter.pdf: 12 tags (46 x 86 mm). Cut on the grey lines, punch the small circle, add a ribbon.
- Single images (PNG, 300 dpi, 3 mm / 1/8 in bleed) are in postcards/ and folded/ for photo-print shops.
LICENCE: print as many as you like for yourself, family, friends, school and your own gifts. Please do not sell the files or
printed cards, and do not re-upload the files. Free updates: re-download this item when a new version is posted.

印刷のしかた（日本語）
- 「実際のサイズ（100%）」で印刷してください（「用紙に合わせる」はオフ）。厚手のマット紙（200〜300 g/m²、A4 またはレター）がおすすめです。
- postcards_A4.pdf（A6 148×105 mm）／ postcards_Letter.pdf（4×6 インチ）：1枚に2枚分。1ページ目が表、2ページ目が裏です。
  両面印刷「長辺とじ」（または1ページ目を印刷して紙を入れ直し、2ページ目を印刷）。黒いトンボで切ってください。
- greeting_cards_A4.pdf ／ _Letter.pdf：二つ折りカード8種（5×7 インチ）。1枚＝2ページ（外側・内側）。両面印刷「短辺とじ」。
  トンボで切り、上下の小さな点線の位置で折ってください。
- gift_tags_A4.pdf ／ _Letter.pdf：ギフトタグ12枚（46×86 mm）。グレーの線で切り、丸い印に穴をあけてリボンを通してください。
- 1枚ずつの画像（PNG・300 dpi・塗り足し3 mm）は postcards/ と folded/ にあります。写真プリント店でも使えます。
ライセンス：ご自身・ご家族・お友だち・学校・プレゼント用なら何枚でも印刷できます。データや印刷したカードの販売、再配布はご遠慮ください。
アップデートは無料：新しい版が出たら、このページから再ダウンロードしてください。
"""

def store(ip, d):
    occ = OCC.format(sig=d["sig"]); jocc = JA_OCC.format(sig=d["ja_sig"])
    return f"""# {d['title']} (X24) - store kit
Version {V} (CHANGELOG.md). Status: READY (assets only). Nothing is uploaded, no account was made: the OWNER uploads on launch day (launch_kit/README.md: itch + BOOTH).
Files (300 dpi, built by ../build.py from the canonical character code): postcards/ 8 fronts x A6 + 4x6 in + 2 backs; folded/ 8 card fronts 5x7 in;
print/ {ip}_postcards_A4/Letter.pdf, {ip}_greeting_cards_A4/Letter.pdf (8 cards, outside + inside), {ip}_gift_tags_A4/Letter.pdf (12 tags).
Download zip: ../dist/{ip}_printable_cards_v{V}.zip (+ HOW_TO_PRINT.txt EN/JA); bundle ../dist/lanternfold_printable_cards_bundle_v{V}.zip. Zips are git-ignored: run `cd goods/cards && python3 build.py && python3 docs.py`.
Store images: contact_sheet.jpg crops (postcard row = cover 630x500), folded/*.png, a photo of a printed card later (owner).
Masters: masters/max (600 dpi, art re-drawn 2x; git-ignored, `python3 build.py --preset max`). QA: ../qa.py 0 FAILS.

## Title
- EN: {d['title']}
- JA: {d['ja_title']}

## Description
- EN: Print-at-home cards with {d['who']}, {d['scenes']}. 8 occasions: {occ}. You get 8 postcards (A6 and 4x6 in, with a stamp-and-address back), 8 folded greeting cards (5x7 in, with a short message inside and room to write), and 12 gift tags with To/From lines - as ready-to-print PDFs for A4 and US Letter with crop marks, plus 300 dpi PNGs for photo-print shops. Simple English greetings. Print as many as you like for your own gifts. Free updates. Original characters by Lanternfold Studio.
- JA: {d['ja_who']}の、おうちで印刷できるカードセット。{d['ja_scenes']}。8つのシーン：{jocc}。ポストカード8種（A6・4×6インチ、宛名面つき）、二つ折りグリーティングカード8種（5×7インチ、中にひとことメッセージと書きこみ欄）、ギフトタグ12枚（To/From つき）を、A4・レター用のトンボつき印刷PDFと、写真プリント用の300dpi PNG でお届けします。文字はかんたんな英語。プレゼント用なら何枚でも印刷OK。アップデート無料。Lanternfold Studio のオリジナルキャラクターです。

## Tags
printable cards, printable postcards, greeting cards, birthday card, thank you card, holiday card, new year card, gift tags, print at home, PDF, digital download, cute, kawaii, original character, Lanternfold Studio, {d['tags']}, 印刷, ポストカード, グリーティングカード, 誕生日カード, ギフトタグ, ダウンロード

## Price (PRICING.md: G printable $2.99-4.99 band, itch = price-discovery lab, bundle ~2x a single, door items alternate by IP, no permanent cuts)
| store | single set | 3-IP bundle | note |
|---|---|---|---|
| itch.io | {d['price']} | min $5.99 | {d['price_note']}; read average payment |
| BOOTH | 400 JPY | 1,000 JPY | digital download item |
Licence line for the page: personal and gift printing; no resale of files or printed cards, no re-upload.

## 日本語ストアテキスト
- タイトル: {d['ja_title']}
- キャッチ: おうちのプリンターで、{d['ja']}のカードを。ポストカード8種＋二つ折りカード8種＋ギフトタグ12枚。
- 説明: {d['ja_who']}の、おうちで印刷できるカードセット。{jocc}の8シーン。A4・レター用のトンボつきPDFと300dpi PNG。両面印刷の手順つき（HOW_TO_PRINT.txt）。
- 価格: BOOTH 400円 ／ 3作品セット 1,000円（ダウンロード商品）。
- タグ: 印刷できるカード, ポストカード, グリーティングカード, 誕生日カード, お礼カード, 年賀状, ギフトタグ, かわいい, {d['ja']}
- SNS 投稿文（日本語）: {d['ja']}の「印刷できるカード」できました。お誕生日・ありがとう・お正月に。おうちのプリンターでどうぞ。 #印刷できるカード #ポストカード #{d['ja'].replace('＆', '')}
- SNS post (EN): Print-at-home {d['name']} cards are ready: birthday, thank you, holidays and more. 8 postcards, 8 folded cards, 12 gift tags. #printable #greetingcards
"""

def main():
    os.makedirs(os.path.join(HERE, "dist"), exist_ok=True)
    bundle = zipfile.ZipFile(os.path.join(HERE, "dist", f"lanternfold_printable_cards_bundle_v{V}.zip"), "w", zipfile.ZIP_DEFLATED)
    for ip, d in IPS.items():
        here = os.path.join(HERE, ip)
        log = json.load(open(os.path.join(here, "source", "build_log_standard.json")))
        open(os.path.join(here, "STORE.md"), "w").write(store(ip, d))
        open(os.path.join(here, "HOW_TO_PRINT.txt"), "w").write(HOW.format(name=d["name"], v=V))
        for st in ("itch", "booth"):
            shutil.copy(os.path.join(here, "STORE.md"), os.path.join(ROOT, "launch_kit", st, f"{ip}_CARDS_STORE.md"))
        prod = dict(id=f"printable-cards-{ip}-X24", kind="printable cards (postcards, folded greeting cards, gift tags)", ip=d["name"],
            version=V, preset="standard", date=DATE,
            spec=dict(postcard="A6 148x105 mm + 3 mm bleed; 4x6 in + 1/8 in bleed; 300 dpi RGB", folded="5x7 in panel, side fold, on A4/Letter landscape, duplex short edge",
                      tags="46x86 mm, 12 per A4/Letter", safe_zone="5 mm inside the trim", words=">= 6 mm, simple English"),
            source=[f"{ip}/make_cards.py (scenes: canonical character code, see its docstring)", "cardlib.py (layout, backs, sheets, crop marks, PDFs)", "docs.py (store texts, zips)"],
            build="python3 build.py --all && python3 docs.py",
            presets={k: f"{v['dpi']} dpi, art scale {v['k']}x -> {v['out']}" for k, v in C.PRESETS.items()},
            outputs=dict(postcards=len(log["cards"]), postcard_sizes=["A6", "4x6"], folded_cards=len(log["cards"]), gift_tags=12,
                         pdfs=sorted(f for f in log["files"] if f.endswith(".pdf"))),
            cards=[dict(id=c["id"], front=" / ".join(c["words"]), inside=" ".join(c["inside"])) for c in log["cards"]],
            stores=dict(itch=d["price"], booth="400 JPY", bundle_itch="min $5.99", bundle_booth="1,000 JPY"),
            changelog=[dict(version=V, date=DATE, en="First edition: 8 postcards (A6 + 4x6), 8 folded cards, 12 gift tags, A4 + Letter PDFs.",
                            ja="初版：ポストカード8種（A6・4×6）、二つ折りカード8種、ギフトタグ12枚、A4・レターPDF。")])
        json.dump(prod, open(os.path.join(here, "product.json"), "w"), indent=1, ensure_ascii=False)
        if not os.path.exists(os.path.join(here, "CHANGELOG.md")):
            open(os.path.join(here, "CHANGELOG.md"), "w").write(f"# {d['name']} printable cards - CHANGELOG\n## {V} ({DATE})\n- EN: First edition: 8 postcards (A6 + 4x6 in), 8 folded greeting cards (5x7 in), 12 gift tags; print PDFs for A4 + US Letter with crop marks; 300 dpi PNGs.\n- JA: 初版：ポストカード8種（A6・4×6インチ）、二つ折りカード8種（5×7インチ）、ギフトタグ12枚。A4・レター用トンボつきPDF、300dpi PNG。\n")
        zp = os.path.join(HERE, "dist", f"{ip}_printable_cards_v{V}.zip")
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for f in log["files"] + ["HOW_TO_PRINT.txt"]:
                z.write(os.path.join(here, f), f"{ip}_printable_cards_v{V}/{f}")
                bundle.write(os.path.join(here, f), f"lanternfold_printable_cards_v{V}/{ip}/{f}")
        print(ip, "zip", round(os.path.getsize(zp) / 1e6, 1), "MB")
    bundle.close()

if __name__ == "__main__":
    main()
