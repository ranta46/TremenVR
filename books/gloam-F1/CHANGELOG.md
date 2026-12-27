# gloam-F1 changelog
- 1.0.0 (2026-12-24) first edition: 22 designed pages + cover + back, 21 film stills, 4 drawn pages (Long Back, First Morning, lamp rule, ticket). PDF + fixed EPUB (epubcheck VALID).
- store text (2026-12-24, X7): complete Japanese store section added (title, catch, description, tags, JPY price, SNS post). / 日本語ストアテキストを追加。
- 1.0.1 (2026-12-25) canon fix (qa_books.py): p3 "the night never ends. There is no sun here." contradicted p8 (the first morning) and Film 51 -> "a land of very long nights. Morning comes, but not often."; description same; sample1 re-exported. PDF/EPUB rebuilt; looked at.
- 1.1.0 (2026-12-25) itch 630x500 redone in the Gloamrun series dress (books/tools/gloam_covers.py: title on the image, readable at 315x250); cover and pages unchanged. Planned stills upgrade is now v1.2. / itch用画像をシリーズ共通デザインに。
- 1.1.1 (2026-12-25) Accessibility (screen readers): EPUB accessibility metadata (schema.org access modes, features, hazards none, summary); a real cover description instead of the bare title; back page read in full. PDF pages unchanged (pixel-checked). / スクリーンリーダー対応：EPUBにアクセシビリティ情報を追加、表紙の説明文。PDFは変更なし。
- 1.1.2 (2026-12-25) Accessibility: picture descriptions for the 19 photo pages (who is in each film still and what happens), so screen-reader and read-aloud readers get the pictures too. PDF pages unchanged (pixel-checked). / 写真ページ19枚に画像の説明文（スクリーンリーダー用）。PDFは変更なし。
- store text (2026-12-28): JA description canon fix 夜が終わりません -> 夜がとても長い国 (qa_books.py JA lint now catches this form). Book files unchanged. / 日本語ストア説明を正典どおりに修正（本の中身は同じ）。
