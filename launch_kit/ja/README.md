# X7 Japanese store-text pass (日本語ストアテキスト) - 2026-12-24
Every finished product's STORE.md now has a complete Japanese section; launch_kit copies are synced. Nothing uploaded.

| products | where the JA text is | source of truth / rebuild |
|---|---|---|
| 8 books (ranta-A1, ranta-E1, plink-A1, plink-B1, plink-G1, gloam-C1, gloam-F1, gloam-H1) | `## 日本語ストアテキスト（BOOTH / Kindle 日本 / 日本語SNS）` in books/<id>/STORE.md + launch_kit/itch/<id>_STORE.md: タイトル, サブタイトル, キャッチ (<=100字), 説明文, タグ10, 価格 (円), SNS投稿文 | `python3 launch_kit/ja/ja_books.py` |
| LINE x3, POD x3, wallpaper/icon x3 | existing `- JA:` title/description/tags + `## 日本語ストアテキスト（X7 仕上げ）`: キャッチ, 価格, JA 商品名 table (POD), SNS投稿文; applied to goods/ and every launch_kit copy (line/, suzuri/, booth/, itch/) | `python3 launch_kit/ja/ja_goods.py` (checks LINE JA title <=40 / description <=160) |
| check sheet | contact_sheet_ja.jpg (cover + JA title + catch per product, kinsoku wrap) | `python3 launch_kit/ja/sheet_ja.py` |
Both scripts are idempotent: edit the dicts, re-run, commit (versioning per CONTENT_VERSIONING.md).

## Canon JA names (use these everywhere)
ランタ / ホシ / マグカップ | プリンク (虹色のペンキのかたまり) / ヒュータウン / グレイ / バン・ペタル・スクープ・フィン・ドット・トック |
ゴーラムラン / ルーク (ぜんまい仕掛けのカラスの車掌; CANON: ROOK（ルーク）) / ハッシュ (夜の巨人) / ロングバック / ケスムーア.
Fixed in this pass: POD Gloamrun said "ルック" and mixed "Hush"; wallpaper Gloamrun mixed English names; Plink was "しずく"/"ペイント" -> "ペンキのかたまり"; ルーク/ハッシュ added to Gloamrun JA tags.

## Owner checks on launch day
- Kindle 日本 prices are "前後" (approx.): confirm the 70% royalty band on the KDP page before setting them.
- BOOTH/SUZURI: paste 商品名 + 説明文 + タグ; SUZURI margins are "ベース価格＋N円".
- The English text on the art stays as is (simple English); the JA texts say so (英語学習にも).
