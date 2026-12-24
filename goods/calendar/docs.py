"""X25 calendar docs: writes <ip>/STORE.md (EN/JA), product.json, CHANGELOG.md, HOW_TO_PRINT.txt,
copies STORE.md to launch_kit/itch + launch_kit/booth (<ip>_CALENDAR_STORE.md), and packs
dist/<ip>_calendar_<YEAR>_v<ver>.zip + the 3-IP bundle (run build.py first; zips + PDFs are git-ignored)."""
import os, sys, json, shutil, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import callib as L
V, Y = L.VERSION, L.YEAR
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATE = "2026-12-25"
IPS = {
 "ranta": dict(name="Ranta", ja="ランタ",
   about="Ranta, the tiny shy lantern who shares his light, on his night rooftop",
   about_ja="灯りを分けてくれる、ちょっと臆病なちいさなランタン「ランタ」が、夜の屋上から1年をいっしょに過ごします",
   months="New Year stars, hearts, Hoshi the star, a spring walk, a birthday cake, rain, a summer night, confetti, a cookie, his paper lantern, a warm mug and a gift",
   months_ja="お正月の星、ハート、相棒の星ホシ、春のおさんぽ、誕生日ケーキ、雨、夏の夜、紙吹雪、クッキー、紙ちょうちん、あったかいマグ、プレゼント",
   price="min $2.99", price_note="minimum price (alternates with Plink free+suggested)",
   tags="Ranta, Hoshi, lantern, cozy, night, ランタ, ランタン, ほっこり"),
 "plink": dict(name="Plink", ja="プリンク",
   about="Plink, the rainbow paint drop who leads the Paint Parade",
   about_ja="パレードを率いる虹色の絵の具のしずく「プリンク」が、毎月ちがうポーズで1年を彩ります",
   months="confetti, heart eyes, the morning sun, a parade march, three Parade residents, music notes, a rainbow dash, ice cream, a cheer, Pop it! stars, tea time and a gift",
   months_ja="紙吹雪、ハートの目、朝のおひさま、パレード行進、住人たち、音符、虹のダッシュ、アイス、応援、Pop it! の星、ティータイム、プレゼント",
   price="free + suggested $2.99", price_note="free + suggested price (door item; alternates with Ranta/Gloamrun minimum)",
   tags="Plink, Paint Parade, rainbow, colourful, pixel, プリンク, 虹色, カラフル"),
 "gloamrun": dict(name="Rook & the Hush", ja="ルークとハッシュ",
   about="Rook, the brave little conductor bird of the last train, and the silent Hush",
   about_ja="最終列車の小さな車掌ルークと、しずかなハッシュが、夜のホームから1年を見守ります",
   months="the first sunrise, hearts, This way!, a train ticket, a birthday cake, rain on the platform, a star night, a brass burst, the honest key, hiding from the Hush, the Hush keeping watch and holiday stars",
   months_ja="初日の出、ハート、こっちだ！、切符、誕生日ケーキ、ホームの雨、星の夜、真鍮の光、正直なカギ、ハッシュからかくれんぼ、見守るハッシュ、ホリデーの星",
   price="min $2.99", price_note="minimum price (cards were free+suggested; alternate)",
   tags="Gloamrun, Rook, the Hush, last train, night, spooky cute, ルーク, ハッシュ, 最終列車"),
}
HOW = f"""HOW TO PRINT - {Y} calendar (Lanternfold Studio)
1. Pick your file: A4 (Europe, Japan, most of the world) or Letter (US, Canada); _sun = weeks start on Sunday, _mon = weeks start on Monday.
2. Print at 100 % / "Actual size" (no "fit to page"), portrait. 13 pages: cover with the whole year + 12 months.
3. Thick matte paper (160-250 g/m2) looks best. Punch one hole at the top centre to hang it, or clip the pages.
Licence: print as many as you like for yourself, your family, your class or as a gift. Please do not sell or re-upload the files or printed calendars.
Updates: when we improve the art, you can download the new version for free from the same page.

印刷のしかた - {Y}年カレンダー（Lanternfold Studio）
1. 用紙を選ぶ: A4（日本・ヨーロッパなど）／Letter（アメリカ・カナダ）。_sun は日曜はじまり、_mon は月曜はじまりです。
2. 倍率100％（「実際のサイズ」、ページに合わせない）、縦向きで印刷。全13ページ（年間カレンダーの表紙＋12か月）。
3. 厚めのマット紙（160〜250 g/m²）がおすすめ。上の中央に穴をあけて吊るすか、クリップでとめてください。
ライセンス: ご自身・ご家族・クラス・プレゼント用なら何枚でも印刷OK。データや印刷したカレンダーの販売・再配布はご遠慮ください。
アップデート: 絵が良くなったときは、同じページから無料で新しい版をダウンロードできます。
"""

def store_md(ip, d, qa):
    return f"""# {d['name']} {Y} Printable Calendar (X25) - store kit
Version {V} (CHANGELOG.md). Status: READY (assets only). Nothing is uploaded, no account was made: the OWNER uploads on launch day (launch_kit/README.md: itch + BOOTH).
Files (300 dpi, built by ../build.py from the canonical character code): print/{ip}_calendar_{Y}_A4_sun.pdf, _A4_mon.pdf, _Letter_sun.pdf, _Letter_mon.pdf
(13 pages each: cover with year-at-a-glance + 12 months, one scene per month). PDFs + zips are git-ignored (72 MB for 3 IPs): run `cd goods/calendar && python3 build.py && python3 docs.py` (~40 s).
Download zip: ../dist/{ip}_calendar_{Y}_v{V}.zip (+ HOW_TO_PRINT.txt EN/JA); bundle ../dist/lanternfold_calendar_{Y}_bundle_v{V}.zip.
Store images: contact_sheet.jpg (cover + months), page 1 (cover) as the itch cover crop 630x500, a photo of the printed calendar on a wall later (owner).
Masters: masters/max (600 dpi PNG pages A4/Letter Sunday, art re-drawn 2x; `python3 build.py --preset max`). QA: ../qa.py {len(qa['FAILS'])} FAILS, {len(qa['WARNS'])} WARNS (art share min {qa['stats'][ip]['art_share_min']}).
SELL WINDOW: a {Y} calendar sells from now to about February {Y}. Launch it first among the goods (owner launch day). Next year: set YEAR = {Y + 1} in callib.py -> v2.0.0 (new content), same pages.

## Title
- EN: {d['name']} {Y} Printable Calendar (A4 + US Letter, Sunday or Monday start)
- JA: {d['ja']} {Y}年 印刷できるカレンダー（A4・レター／日曜・月曜はじまり）

## Description
- EN: A print-at-home {Y} wall calendar with {d['about']}. A new scene every month: {d['months']}. 13 pages: a cover with the whole year at a glance + 12 month pages with big boxes to write in. Ready-to-print PDFs for A4 and US Letter, with weeks starting on Sunday or Monday (4 files). Simple English month names, no holidays printed, so it works in any country. Print at home as often as you like. Free updates. Original characters by Lanternfold Studio.
- JA: {d['about_ja']}。毎月ちがう絵：{d['months_ja']}。表紙（1年カレンダー）＋12か月の全13ページ、予定を書きこめる大きめのマス。A4・レターの印刷用PDFを、日曜はじまり・月曜はじまりの両方でお届けします（4ファイル）。月名はかんたんな英語、祝日は入っていないのでどの国でも使えます。おうちで何度でも印刷OK。アップデート無料。Lanternfold Studio のオリジナルキャラクターです。

## Tags
{Y} calendar, printable calendar, wall calendar, monthly calendar, planner, print at home, PDF, A4, US Letter, Monday start, Sunday start, digital download, cute, kawaii, original character, Lanternfold Studio, {d['tags']}, {Y}年, カレンダー, 印刷, 卓上, 壁掛け, ダウンロード

## Price (PRICING.md: G printable $2.99-4.99 band, itch = price-discovery lab, bundle ~2x a single, door items alternate by IP, no permanent cuts)
| store | single | 3-IP bundle | note |
|---|---|---|---|
| itch.io | {d['price']} | min $5.99 | {d['price_note']}; read average payment |
| BOOTH | 400 JPY | 1,000 JPY | digital download item |
Seasonal item: after February use a time-limited sale, never a permanent cut. Licence line for the page: personal, family, classroom and gift printing; no resale of files or printed calendars, no re-upload.

## 日本語ストアテキスト
- タイトル: {d['ja']} {Y}年 印刷できるカレンダー（A4・レター／日曜・月曜はじまり）
- キャッチ: おうちのプリンターで、{d['ja']}の{Y}年カレンダー。毎月ちがう絵の全13ページ。
- 説明: {d['about_ja']}。表紙（1年カレンダー）＋12か月、書きこめる大きめのマス。A4・レター × 日曜・月曜はじまりの印刷用PDF（4ファイル）。祝日なし・月名は英語。印刷の手順つき（HOW_TO_PRINT.txt）。
- 価格: BOOTH 400円 ／ 3作品セット 1,000円（ダウンロード商品）。
- タグ: {Y}年カレンダー, 印刷できるカレンダー, 壁掛けカレンダー, 月間カレンダー, 手帳, かわいい, {d['ja']}
- SNS 投稿文（日本語）: {d['ja']}の{Y}年カレンダー、できました。おうちで印刷して、毎月ちがう絵をどうぞ。 #{Y}年カレンダー #印刷できるカレンダー #{d['ja'].replace('と', '')}
- SNS post (EN): The {d['name']} {Y} printable calendar is here: 12 new scenes, A4 + US Letter, Sunday or Monday start. #{Y}calendar #printable
"""

if __name__ == "__main__":
    qa = json.load(open(os.path.join(HERE, "qa_standard.json")))
    os.makedirs(os.path.join(HERE, "dist"), exist_ok=True)
    bundle = zipfile.ZipFile(os.path.join(HERE, "dist", f"lanternfold_calendar_{Y}_bundle_v{V}.zip"), "w", zipfile.ZIP_DEFLATED)
    for ip, d in IPS.items():
        here = os.path.join(HERE, ip)
        sys.path.insert(0, here)
        open(os.path.join(here, "STORE.md"), "w").write(store_md(ip, d, qa))
        open(os.path.join(here, "HOW_TO_PRINT.txt"), "w").write(HOW)
        log = json.load(open(os.path.join(here, "source", "build_log_standard.json")))
        scenes = [p.get("scene") for p in log["pages"] if p["paper"] == "A4" and p["start"] == "sun" and p["month"]]
        pj = dict(id=f"calendar-{Y}-{ip}-X25", kind=f"printable {Y} wall calendar (cover + 12 months)", ip=d["name"], version=V, preset="standard", date=DATE,
                  spec=dict(papers="A4 210x297 mm, US Letter 8.5x11 in, portrait", week_start=["sun", "mon"], dpi=300, margin="8 mm white (home printers)",
                            cells="16 mm min (qa)", words="simple English month/weekday names, no holidays"),
                  source=[f"{ip}/make_calendar.py (month scenes from canonical character code via goods/cards/{ip}/make_cards.py)", "callib.py (grid, layout, cover, PDFs)", "docs.py (store texts, zips)"],
                  build="python3 build.py && python3 docs.py   (add --all --max for 600 dpi masters)",
                  presets={k: f"{v['dpi']} dpi, art scale {v['k']}x -> {v['out']}" for k, v in L.PRESETS.items()},
                  outputs=dict(pdfs=[f"print/{ip}_calendar_{Y}_{p}_{s}.pdf" for p in ("A4", "Letter") for s in ("sun", "mon")], pages_per_pdf=13),
                  scenes=scenes, qa=dict(fails=len(qa["FAILS"]), warns=len(qa["WARNS"]), **qa["stats"][ip]),
                  stores=dict(itch=d["price"], booth="400 JPY", bundle_itch="min $5.99", bundle_booth="1,000 JPY"))
        json.dump(pj, open(os.path.join(here, "product.json"), "w"), indent=1, ensure_ascii=False)
        open(os.path.join(here, "CHANGELOG.md"), "w").write(f"# {d['name']} {Y} calendar - CHANGELOG\n## {V} ({DATE})\n- EN: First edition: cover with year-at-a-glance + 12 month scenes; A4 + US Letter, Sunday + Monday start.\n- JA: 初版：1年カレンダーの表紙＋毎月ちがう絵の12か月。A4・レター、日曜・月曜はじまり。\n")
        for store in ("itch", "booth"):
            dst = os.path.join(ROOT, "launch_kit", store); os.makedirs(dst, exist_ok=True)
            shutil.copy(os.path.join(here, "STORE.md"), os.path.join(dst, f"{ip}_CALENDAR_STORE.md"))
        z = zipfile.ZipFile(os.path.join(HERE, "dist", f"{ip}_calendar_{Y}_v{V}.zip"), "w", zipfile.ZIP_DEFLATED)
        for f in [f"print/{ip}_calendar_{Y}_{p}_{s}.pdf" for p in ("A4", "Letter") for s in ("sun", "mon")] + ["HOW_TO_PRINT.txt"]:
            fp = os.path.join(here, f)
            if not os.path.exists(fp): print("missing (run build.py):", fp); continue
            z.write(fp, f"{ip}_calendar_{Y}/{os.path.basename(f)}"); bundle.write(fp, f"lanternfold_calendar_{Y}/{ip}/{os.path.basename(f)}")
        z.close()
    bundle.close(); print("docs + zips ok")
