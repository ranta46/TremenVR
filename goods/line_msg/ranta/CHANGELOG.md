# CHANGELOG - LINE message stickers "Ranta" (メッセージスタンプ)
## 1.0.0 (2026-12-25, goods-sprint X32)
- Why: message stickers (buyer types the words) are one of LINE's most-used sticker formats in Japan; we had static/animated/emoji Ranta but nothing where people can say exactly what they mean.
- EN: 24 base stickers + main + tab. Ranta (engine-only) peeks over, sits on or stands beside a blank pastel card (card / note / cloud / ticket / paper-lantern styles), one mood each. Text box per sticker measured automatically as the largest clean card area (18 px from any line or prop) -> text_areas.json + contact_sheet_guide.png. qa.py: spec, margin, clean text box, halo - 0 FAILS. Presets draft/standard/max, masters up to 1480x1280.
- JA: 好きな言葉を入れられるメッセージスタンプ24種＋メイン＋タブ。ランタがパステルのカードを差し出す構図（のぞく・座る・となりに立つ）。文字エリアは線や小物から離れた最大の領域を自動計測し text_areas.json とガイド画像に出力。qa.py 0件。
