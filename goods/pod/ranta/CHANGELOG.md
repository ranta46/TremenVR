# CHANGELOG - POD goods "ranta" (T-shirts, die-cut stickers, A5 sticker sheet, acrylic stand)
## 1.1.0 (2026-12-24, goods-sprint X10 - proactive improvement, CONTENT_VERSIONING.md s6)
- Why this update: POD was the weakest goods item - not an updatable product (no presets/masters/product.json/CHANGELOG/qa), die-cut stickers used a convex-hull badge with lots of empty white, and some print files were not print-safe (soft transparency DTG printers cannot reproduce).
- EN: Die-cut stickers and the A5 sheet now follow the art (contour cut, 2.2 mm white border, notches rounded to >= 4 mm, no bridge under 3 mm, always one piece) - the character fills much more of each sticker. T-shirt files are print-safe: see-through glass is flattened onto warm white on light shirts, soft fades become a 30 lpi halftone on dark shirts (no semi-transparent pixels). Sticker "cozy" (removed from the LINE set in its v1.1.0, which broke the v1.0 builder) -> "take care". New: build.py --preset draft|standard|max, masters/max (600 dpi die-cuts + sheet, capped at native art resolution), qa.py (spec + print checks), product.json.
- JA: ダイカットステッカーとA5シートの切り取り線を、絵に沿った形（白フチ2.2mm、くぼみは4mm以上の丸み、3mm未満の細い部分なし、必ず1ピース）に変更し、キャラがより大きく見えるように。Tシャツデータを印刷向けに調整（淡色用はガラス部分を白に合成、濃色用はぼかしを網点化し半透明ピクセルをゼロに）。LINE版で廃止された「cozy」は「Take care」に差し替え。プリセット付きビルダー、600dpiマスター、品質チェック qa.py、product.json を追加。
- Side-by-side: ../compare_v10_v11.jpg.
## 1.0.0 (2026-12-24, X3)
- First release: 2 T-shirt prints 4500x5400, 12 die-cut stickers, A5 kiss-cut sheet + cut lines, acrylic stand + base (600 dpi).
