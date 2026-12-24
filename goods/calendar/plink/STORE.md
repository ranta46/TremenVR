# Plink 2027 Printable Calendar (X25) - store kit
Version 1.1.0 (CHANGELOG.md). Status: READY (assets only). Nothing is uploaded, no account was made: the OWNER uploads on launch day (launch_kit/README.md: itch + BOOTH).
Files (300 dpi, built by ../build.py from the canonical character code): print/plink_calendar_2027_A4_sun.pdf, _A4_mon.pdf, _Letter_sun.pdf, _Letter_mon.pdf
(13 pages each: cover with year-at-a-glance + 12 months, one scene per month)
+ 72 monthly calendar WALLPAPERS (X25b, wallib.py): wallpapers/phone_1170x2532_{sun,mon}/ (iPhone), phone_1080x2400_{sun,mon}/ (Android 20:9), desktop_1920x1080_{sun,mon}/ - 12 months each, same month scenes, lock-screen clock zone (top 27 %) and dock/taskbar kept clear. PDFs + zips are git-ignored (72 MB for 3 IPs): run `cd goods/calendar && python3 build.py && python3 docs.py` (~40 s).
Download zip: ../dist/plink_calendar_2027_v1.1.0.zip (+ HOW_TO_PRINT.txt EN/JA); bundle ../dist/lanternfold_calendar_2027_bundle_v1.1.0.zip.
Store images: contact_sheet.jpg (cover + months), contact_sheet_wallpapers.jpg (phone + desktop months, safe zones), page 1 (cover) as the itch cover crop 630x500, a photo of the printed calendar on a wall later (owner).
Masters: masters/max (600 dpi PNG pages A4/Letter Sunday, art re-drawn 2x; `python3 build.py --preset max`). QA: ../qa.py 0 FAILS, 0 WARNS (art share min 0.603); ../qa_walls.py 0 FAILS, 0 WARNS (72 wallpapers, character share of its box min 0.602). Wallpaper masters: masters/max/wallpapers (phone 1290x2796 + 1440x3200, desktop 3840x2160 4K).
SELL WINDOW: a 2027 calendar sells from now to about February 2027. Launch it first among the goods (owner launch day). Next year: set YEAR = 2028 in callib.py -> v2.0.0 (new content), same pages.

## Title
- EN: Plink 2027 Printable Calendar + Monthly Wallpapers (A4 + US Letter, phone + desktop, Sunday or Monday start)
- JA: プリンク 2027年 印刷できるカレンダー＋毎月の壁紙（A4・レター／スマホ・PC／日曜・月曜はじまり）

## Description
- EN: A print-at-home 2027 wall calendar with Plink, the rainbow paint drop who leads the Paint Parade. A new scene every month: confetti, heart eyes, the morning sun, a parade march, three Parade residents, music notes, a rainbow dash, ice cream, a cheer, Pop it! stars, tea time and a gift. 13 pages: a cover with the whole year at a glance + 12 month pages with big boxes to write in. Ready-to-print PDFs for A4 and US Letter, with weeks starting on Sunday or Monday (4 files). Plus 12 monthly calendar wallpapers for your phone (iPhone 1170x2532 and Android 1080x2400, clock area kept clear) and desktop (1920x1080), in both week starts. Simple English month names, no holidays printed, so it works in any country. Print at home as often as you like. Free updates. Original characters by Lanternfold Studio.
- JA: パレードを率いる虹色の絵の具のしずく「プリンク」が、毎月ちがうポーズで1年を彩ります。毎月ちがう絵：紙吹雪、ハートの目、朝のおひさま、パレード行進、住人たち、音符、虹のダッシュ、アイス、応援、Pop it! の星、ティータイム、プレゼント。表紙（1年カレンダー）＋12か月の全13ページ、予定を書きこめる大きめのマス。A4・レターの印刷用PDFを、日曜はじまり・月曜はじまりの両方でお届けします（4ファイル）。さらに毎月のカレンダー壁紙（12か月分）つき：スマホ（iPhone 1170x2532・Android 1080x2400、ロック画面の時計にかからない配置）とPC（1920x1080）、日曜・月曜はじまりの両方。月名はかんたんな英語、祝日は入っていないのでどの国でも使えます。おうちで何度でも印刷OK。アップデート無料。Lanternfold Studio のオリジナルキャラクターです。

## Tags
2027 calendar, printable calendar, wall calendar, monthly calendar, planner, calendar wallpaper, phone wallpaper, lock screen, desktop wallpaper, print at home, PDF, A4, US Letter, Monday start, Sunday start, digital download, cute, kawaii, original character, Lanternfold Studio, Plink, Paint Parade, rainbow, colourful, pixel, プリンク, 虹色, カラフル, 2027年, カレンダー, 印刷, 卓上, 壁掛け, ダウンロード, 壁紙, スマホ壁紙, 待ち受け, カレンダー壁紙

## Price (PRICING.md: G printable $2.99-4.99 band, itch = price-discovery lab, bundle ~2x a single, door items alternate by IP, no permanent cuts)
| store | single | 3-IP bundle | note |
|---|---|---|---|
| itch.io | free + suggested $2.99 | min $5.99 | free + suggested price (door item; alternates with Ranta/Gloamrun minimum); read average payment |
| BOOTH | 400 JPY | 1,000 JPY | digital download item |
Seasonal item: after February use a time-limited sale, never a permanent cut. Licence line for the page: personal, family, classroom and gift printing; no resale of files or printed calendars, no re-upload.

## 日本語ストアテキスト
- タイトル: プリンク 2027年 印刷できるカレンダー＋毎月の壁紙（A4・レター／スマホ・PC／日曜・月曜はじまり）
- キャッチ: おうちのプリンターで、プリンクの2027年カレンダー。毎月ちがう絵の全13ページ＋スマホ・PCの毎月の壁紙つき。
- 説明: パレードを率いる虹色の絵の具のしずく「プリンク」が、毎月ちがうポーズで1年を彩ります。表紙（1年カレンダー）＋12か月、書きこめる大きめのマス。A4・レター × 日曜・月曜はじまりの印刷用PDF（4ファイル）＋毎月の壁紙72枚（スマホ2サイズ・PC）。祝日なし・月名は英語。印刷の手順つき（HOW_TO_PRINT.txt）。
- 価格: BOOTH 400円 ／ 3作品セット 1,000円（ダウンロード商品）。
- タグ: 2027年カレンダー, 印刷できるカレンダー, 壁掛けカレンダー, 月間カレンダー, 手帳, かわいい, プリンク
- SNS 投稿文（日本語）: プリンクの2027年カレンダー、できました。おうちで印刷して、毎月ちがう絵をどうぞ。 #2027年カレンダー #印刷できるカレンダー #プリンク
- SNS post (EN): The Plink 2027 printable calendar is here: 12 new scenes, A4 + US Letter, Sunday or Monday start, plus a matching phone + desktop wallpaper for every month. #2027calendar #printable
