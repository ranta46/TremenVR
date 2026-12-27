# CHANGELOG - POD goods "gloamrun" (T-shirts, die-cut stickers, A5 sticker sheet, acrylic stand)
## 1.1.1 - 2026-12-27 (weekly remaster: canon fix in store text only; art files unchanged)
- Store text said the Gloamrun night never ends (EN "the night never ends" / JA 終わらない夜), but canon has mornings (Film 1 ending, Film 51 First Light); the books were fixed 12-25 -> now "the nights last for years" / とても長い夜. Same fix in the launch_kit copies and ja_goods.py.
- JA: ストア説明の「終わらない夜」を正典どおり「とても長い夜」に修正（朝は来る世界）。画像ファイルは変更なし。
- Why: one consistent world across books, goods and films; a buyer who later reads Film 51 / the books should not find a contradiction.

## 1.1.0 (2026-12-24, goods-sprint X10 - proactive improvement, CONTENT_VERSIONING.md s6)
- Why this update: POD was the weakest goods item - not an updatable product (no presets/masters/product.json/CHANGELOG/qa), die-cut stickers used a convex-hull badge with lots of empty white, and some print files were not print-safe (soft transparency DTG printers cannot reproduce).
- EN: Die-cut stickers and the A5 sheet now follow the art (contour cut, 2.2 mm white border, notches rounded to >= 4 mm, no bridge under 3 mm, always one piece) - the character fills much more of each sticker. T-shirt files are print-safe: see-through glass is flattened onto warm white on light shirts, soft fades become a 30 lpi halftone on dark shirts (no semi-transparent pixels). New: build.py --preset draft|standard|max, masters/max (600 dpi die-cuts + sheet, capped at native art resolution), qa.py (spec + print checks), product.json.
- JA: ダイカットステッカーとA5シートの切り取り線を、絵に沿った形（白フチ2.2mm、くぼみは4mm以上の丸み、3mm未満の細い部分なし、必ず1ピース）に変更し、キャラがより大きく見えるように。Tシャツデータを印刷向けに調整（淡色用はガラス部分を白に合成、濃色用はぼかしを網点化し半透明ピクセルをゼロに）。プリセット付きビルダー、600dpiマスター、品質チェック qa.py、product.json を追加。
- Side-by-side: ../compare_v10_v11.jpg.
## 1.0.0 (2026-12-24, X3)
- First release: 2 T-shirt prints 4500x5400, 12 die-cut stickers, A5 kiss-cut sheet + cut lines, acrylic stand + base (600 dpi).
