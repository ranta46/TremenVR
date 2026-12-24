"""X25 calendar docs: writes <ip>/STORE.md (EN/JA), product.json, CHANGELOG.md, HOW_TO_PRINT.txt,
copies STORE.md to launch_kit/itch + launch_kit/booth (<ip>_CALENDAR_STORE.md), and packs
dist/<ip>_calendar_<YEAR>_v<ver>.zip + the 3-IP bundle (run build.py first; zips + PDFs are git-ignored)."""
import os, sys, json, shutil, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import callib as L
V, Y = L.VERSION, L.YEAR
V10_CHAR = dict(ranta=0.241, plink=0.288, gloamrun=0.295)   # X28: v1.0.0 phone character height / screen (measured with wallib.core_bbox on the v1.0.0 layout)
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
4. Wallpapers (folder wallpapers/): phone_1170x2532 = iPhone, phone_1080x2400 = Android, desktop_1920x1080 = computer; _sun / _mon = week start. Set this month's picture as your lock screen or desktop; the clock area at the top stays clear.
Licence: print as many as you like for yourself, your family, your class or as a gift. Please do not sell or re-upload the files or printed calendars.
Updates: when we improve the art, you can download the new version for free from the same page.

印刷のしかた - {Y}年カレンダー（Lanternfold Studio）
1. 用紙を選ぶ: A4（日本・ヨーロッパなど）／Letter（アメリカ・カナダ）。_sun は日曜はじまり、_mon は月曜はじまりです。
2. 倍率100％（「実際のサイズ」、ページに合わせない）、縦向きで印刷。全13ページ（年間カレンダーの表紙＋12か月）。
3. 厚めのマット紙（160〜250 g/m²）がおすすめ。上の中央に穴をあけて吊るすか、クリップでとめてください。
4. 壁紙（wallpapers フォルダ）: phone_1170x2532 = iPhone、phone_1080x2400 = Android、desktop_1920x1080 = パソコン。_sun／_mon は週のはじまり。その月の画像をロック画面やデスクトップに設定してください（上の時計の部分はあけてあります）。
ライセンス: ご自身・ご家族・クラス・プレゼント用なら何枚でも印刷OK。データや印刷したカレンダーの販売・再配布はご遠慮ください。
アップデート: 絵が良くなったときは、同じページから無料で新しい版をダウンロードできます。
"""

def store_md(ip, d, qa, qw):
    return f"""# {d['name']} {Y} Printable Calendar (X25) - store kit
Version {V} (CHANGELOG.md). Status: READY (assets only). Nothing is uploaded, no account was made: the OWNER uploads on launch day (launch_kit/README.md: itch + BOOTH).
Files (300 dpi, built by ../build.py from the canonical character code): print/{ip}_calendar_{Y}_A4_sun.pdf, _A4_mon.pdf, _Letter_sun.pdf, _Letter_mon.pdf
(13 pages each: cover with year-at-a-glance + 12 months, one scene per month)
+ 72 monthly calendar WALLPAPERS (X25b, wallib.py): wallpapers/phone_1170x2532_{{sun,mon}}/ (iPhone), phone_1080x2400_{{sun,mon}}/ (Android 20:9), desktop_1920x1080_{{sun,mon}}/ - 12 months each, same month scenes, lock-screen clock zone (top 27 %) and dock/taskbar kept clear. PDFs + zips are git-ignored (72 MB for 3 IPs): run `cd goods/calendar && python3 build.py && python3 docs.py` (~40 s).
Download zip: ../dist/{ip}_calendar_{Y}_v{V}.zip (+ HOW_TO_PRINT.txt EN/JA); bundle ../dist/lanternfold_calendar_{Y}_bundle_v{V}.zip.
Store images: contact_sheet.jpg (cover + months), contact_sheet_wallpapers.jpg (phone + desktop months, safe zones), page 1 (cover) as the itch cover crop 630x500, a photo of the printed calendar on a wall later (owner).
Masters: masters/max (600 dpi PNG pages A4/Letter Sunday, art re-drawn 2x; `python3 build.py --preset max`). QA: ../qa.py {len(qa['FAILS'])} FAILS, {len(qa['WARNS'])} WARNS (art share min {qa['stats'][ip]['art_share_min']}); ../qa_walls.py {len(qw['FAILS'])} FAILS, {len(qw['WARNS'])} WARNS ({qw['stats'][ip]['files']} wallpapers, character share of its box min {qw['stats'][ip]['art_share_min']}). Wallpaper masters: masters/max/wallpapers (phone 1290x2796 + 1440x3200, desktop 3840x2160 4K).
SELL WINDOW: a {Y} calendar sells from now to about February {Y}. Launch it first among the goods (owner launch day). Next year: set YEAR = {Y + 1} in callib.py -> v2.0.0 (new content), same pages.

## Title
- EN: {d['name']} {Y} Printable Calendar + Monthly Wallpapers (A4 + US Letter, phone + desktop, Sunday or Monday start)
- JA: {d['ja']} {Y}年 印刷できるカレンダー＋毎月の壁紙（A4・レター／スマホ・PC／日曜・月曜はじまり）

## Description
- EN: A print-at-home {Y} wall calendar with {d['about']}. A new scene every month: {d['months']}. 13 pages: a cover with the whole year at a glance + 12 month pages with big boxes to write in. Ready-to-print PDFs for A4 and US Letter, with weeks starting on Sunday or Monday (4 files). Plus 12 monthly calendar wallpapers for your phone (iPhone 1170x2532 and Android 1080x2400, clock area kept clear) and desktop (1920x1080), in both week starts. Simple English month names, no holidays printed, so it works in any country. Print at home as often as you like. Free updates. Original characters by Lanternfold Studio.
- JA: {d['about_ja']}。毎月ちがう絵：{d['months_ja']}。表紙（1年カレンダー）＋12か月の全13ページ、予定を書きこめる大きめのマス。A4・レターの印刷用PDFを、日曜はじまり・月曜はじまりの両方でお届けします（4ファイル）。さらに毎月のカレンダー壁紙（12か月分）つき：スマホ（iPhone 1170x2532・Android 1080x2400、ロック画面の時計にかからない配置）とPC（1920x1080）、日曜・月曜はじまりの両方。月名はかんたんな英語、祝日は入っていないのでどの国でも使えます。おうちで何度でも印刷OK。アップデート無料。Lanternfold Studio のオリジナルキャラクターです。

## Tags
{Y} calendar, printable calendar, wall calendar, monthly calendar, planner, calendar wallpaper, phone wallpaper, lock screen, desktop wallpaper, print at home, PDF, A4, US Letter, Monday start, Sunday start, digital download, cute, kawaii, original character, Lanternfold Studio, {d['tags']}, {Y}年, カレンダー, 印刷, 卓上, 壁掛け, ダウンロード, 壁紙, スマホ壁紙, 待ち受け, カレンダー壁紙

## Price (PRICING.md: G printable $2.99-4.99 band, itch = price-discovery lab, bundle ~2x a single, door items alternate by IP, no permanent cuts)
| store | single | 3-IP bundle | note |
|---|---|---|---|
| itch.io | {d['price']} | min $5.99 | {d['price_note']}; read average payment |
| BOOTH | 400 JPY | 1,000 JPY | digital download item |
Seasonal item: after February use a time-limited sale, never a permanent cut. Licence line for the page: personal, family, classroom and gift printing; no resale of files or printed calendars, no re-upload.

## 日本語ストアテキスト
- タイトル: {d['ja']} {Y}年 印刷できるカレンダー＋毎月の壁紙（A4・レター／スマホ・PC／日曜・月曜はじまり）
- キャッチ: おうちのプリンターで、{d['ja']}の{Y}年カレンダー。毎月ちがう絵の全13ページ＋スマホ・PCの毎月の壁紙つき。
- 説明: {d['about_ja']}。表紙（1年カレンダー）＋12か月、書きこめる大きめのマス。A4・レター × 日曜・月曜はじまりの印刷用PDF（4ファイル）＋毎月の壁紙72枚（スマホ2サイズ・PC）。祝日なし・月名は英語。印刷の手順つき（HOW_TO_PRINT.txt）。
- 価格: BOOTH 400円 ／ 3作品セット 1,000円（ダウンロード商品）。
- タグ: {Y}年カレンダー, 印刷できるカレンダー, 壁掛けカレンダー, 月間カレンダー, 手帳, かわいい, {d['ja']}
- SNS 投稿文（日本語）: {d['ja']}の{Y}年カレンダー、できました。おうちで印刷して、毎月ちがう絵をどうぞ。 #{Y}年カレンダー #印刷できるカレンダー #{d['ja'].replace('と', '')}
- SNS post (EN): The {d['name']} {Y} printable calendar is here: 12 new scenes, A4 + US Letter, Sunday or Monday start, plus a matching phone + desktop wallpaper for every month. #{Y}calendar #printable
"""

if __name__ == "__main__":
    qa = json.load(open(os.path.join(HERE, "qa_standard.json"))); qw = json.load(open(os.path.join(HERE, "qa_walls_standard.json")))
    os.makedirs(os.path.join(HERE, "dist"), exist_ok=True)
    bundle = zipfile.ZipFile(os.path.join(HERE, "dist", f"lanternfold_calendar_{Y}_bundle_v{V}.zip"), "w", zipfile.ZIP_DEFLATED)
    for ip, d in IPS.items():
        here = os.path.join(HERE, ip)
        sys.path.insert(0, here)
        open(os.path.join(here, "STORE.md"), "w").write(store_md(ip, d, qa, qw))
        open(os.path.join(here, "HOW_TO_PRINT.txt"), "w").write(HOW)
        log = json.load(open(os.path.join(here, "source", "build_log_standard.json")))
        scenes = [p.get("scene") for p in log["pages"] if p["paper"] == "A4" and p["start"] == "sun" and p["month"]]
        pj = dict(id=f"calendar-{Y}-{ip}-X25", kind=f"printable {Y} wall calendar (cover + 12 months)", ip=d["name"], version=V, preset="standard", date=DATE,
                  spec=dict(papers="A4 210x297 mm, US Letter 8.5x11 in, portrait", week_start=["sun", "mon"], dpi=300, margin="8 mm white (home printers)",
                            cells="16 mm min (qa)", words="simple English month/weekday names, no holidays"),
                  source=[f"{ip}/make_calendar.py (month scenes from canonical character code via goods/cards/{ip}/make_cards.py)", "callib.py (grid, layout, cover, PDFs)", "docs.py (store texts, zips)"],
                  build="python3 build.py && python3 docs.py   (add --all --max for 600 dpi masters)",
                  presets={k: f"{v['dpi']} dpi, art scale {v['k']}x -> {v['out']}" for k, v in L.PRESETS.items()},
                  outputs=dict(pdfs=[f"print/{ip}_calendar_{Y}_{p}_{s}.pdf" for p in ("A4", "Letter") for s in ("sun", "mon")], pages_per_pdf=13,
                               wallpapers=dict(folders=[f"wallpapers/{k}_{s}/" for k in ("phone_1170x2532", "phone_1080x2400", "desktop_1920x1080") for s in ("sun", "mon")], per_folder=12, format="JPEG q93 4:4:4",
                                               safe_zones="phone: top 27 % sky only (status bar + lock-screen clock), bottom 12 % floor only; desktop: left 12 % icon column, bottom 7 % taskbar", source="wallib.py + the same MONTH_ART")),
                  scenes=scenes, qa=dict(fails=len(qa["FAILS"]), warns=len(qa["WARNS"]), **qa["stats"][ip], walls_fails=len(qw["FAILS"]), walls_warns=len(qw["WARNS"]), walls=qw["stats"][ip]),
                  stores=dict(itch=d["price"], booth="400 JPY", bundle_itch="min $5.99", bundle_booth="1,000 JPY"))
        json.dump(pj, open(os.path.join(here, "product.json"), "w"), indent=1, ensure_ascii=False)
        open(os.path.join(here, "CHANGELOG.md"), "w").write(f"# {d['name']} {Y} calendar - CHANGELOG\n## 1.1.0 ({DATE})\n- EN: Phone wallpapers: the character is scaled by itself, not by the sky decorations (wallib.core_bbox) -> bigger on the lock screen (phone character height mean {qw['stats'][ip]['phone_character_h_mean']} of the screen, v1.0.0: {V10_CHAR[ip]}); big sky friends (Hoshi, hearts) move down below the clock, small sparkles fade out before it. Print PDFs and desktop wallpapers unchanged except the version in the footer.\n- JA: スマホ壁紙：空のかざりではなくキャラクター自身の大きさで配置し、ロック画面でより大きく表示（画面高さに対する平均 {qw['stats'][ip]['phone_character_h_mean']}、v1.0.0 は {V10_CHAR[ip]}）。ホシなど大きな空のなかまは時計の下へ、小さなきらきらは時計の手前で消えるように。印刷用PDFとPC壁紙は（フッターの版数以外）変更なし。\n## 1.0.0 ({DATE})\n- EN: First edition: cover with year-at-a-glance + 12 month scenes; A4 + US Letter, Sunday + Monday start.\n- JA: 初版：1年カレンダーの表紙＋毎月ちがう絵の12か月。A4・レター、日曜・月曜はじまり。\n- EN: Monthly calendar wallpapers added before release (X25b): phone 1170x2532 + 1080x2400 and desktop 1920x1080, Sunday + Monday start, 72 files.\n- JA: 発売前に毎月のカレンダー壁紙を追加：スマホ 1170x2532・1080x2400、PC 1920x1080、日曜・月曜はじまり（72枚）。\n")
        for store in ("itch", "booth"):
            dst = os.path.join(ROOT, "launch_kit", store); os.makedirs(dst, exist_ok=True)
            shutil.copy(os.path.join(here, "STORE.md"), os.path.join(dst, f"{ip}_CALENDAR_STORE.md"))
        z = zipfile.ZipFile(os.path.join(HERE, "dist", f"{ip}_calendar_{Y}_v{V}.zip"), "w", zipfile.ZIP_DEFLATED)
        for f in [f"print/{ip}_calendar_{Y}_{p}_{s}.pdf" for p in ("A4", "Letter") for s in ("sun", "mon")] + ["HOW_TO_PRINT.txt"]:
            fp = os.path.join(here, f)
            if not os.path.exists(fp): print("missing (run build.py):", fp); continue
            z.write(fp, f"{ip}_calendar_{Y}/{os.path.basename(f)}"); bundle.write(fp, f"lanternfold_calendar_{Y}/{ip}/{os.path.basename(f)}")
        wd = os.path.join(here, "wallpapers")                       # X25b monthly wallpapers
        if not os.path.isdir(wd): print("missing (run build.py):", wd)
        else:
            for sub in sorted(os.listdir(wd)):
                for fn in sorted(os.listdir(os.path.join(wd, sub))):
                    fp = os.path.join(wd, sub, fn)
                    z.write(fp, f"{ip}_calendar_{Y}/wallpapers/{sub}/{fn}"); bundle.write(fp, f"lanternfold_calendar_{Y}/{ip}/wallpapers/{sub}/{fn}")
        z.close()
    bundle.close(); print("docs + zips ok")
