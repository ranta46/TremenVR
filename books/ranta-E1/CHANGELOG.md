# ranta-E1 "Little Lights" - changelog
- 1.0.0 (2026-12-24) First edition: intro + 6 stories (3,896 words, 7.5 words/sentence), 13 illustrations from the canon
  episodes 42/44/50/51/53 + 3 new canon-function scenes (intro, story 6 x2) + cover. PDF 6x9 in (30 pages) + reflowable EPUB3 (epubcheck VALID).
- store text (2026-12-24, X7): complete Japanese store section added (title, catch, description, tags, JPY price, SNS post). / 日本語ストアテキストを追加。
- 1.0.1 (2026-12-24, gloam-D1 run) PDF rebuilt: build_book.py no longer adds a blank page before the back page of prose books (30 -> 29 pages). Text unchanged.
- 1.1.0 (2026-12-25) Series covers (books/tools/ranta_covers.py): the 3 Ranta covers looked like one book on the itch sheet. Same series look (Poppins title, 'A RANTA ... BOOK' pill with the Lanternfold mark, Lanternfold Studio), own colour + scene per book: A1 icy night blue full scene, B1 comic yellow + 4 real panels, E1 plum + little lights + storybook arch. New cover_1600x2560 + itch_630x500; pages unchanged. / 表紙をシリーズ統一しつつ3冊を色と構図で区別。本文は変更なし。
- 1.1.1 (2026-12-25) simple-English pass: 11 long sentences (21-29 words) split, same stories and voice; no sentence over 20 words now. Page count same (29); samples unchanged. / 長い文11か所を短く分け、やさしい英語に。
- 1.1.2 (2026-12-25) Accessibility (screen readers): EPUB accessibility metadata (schema.org access modes, features, hazards none, summary); a real cover description instead of the bare title; back page read in full. PDF pages unchanged (pixel-checked). / スクリーンリーダー対応：EPUBにアクセシビリティ情報を追加、表紙の説明文。PDFは変更なし。
