# gloam-D1 "Hold the Bar" - changelog
- 1.0.0 (2026-12-24) First edition: "Before You Board" + 9 chapters (8,100 words, 6.4 words/sentence), 11 stills from 3D Films 42-52
  + cover/itch on a drawn star sky. PDF 6x9 in (49 pages) + reflowable EPUB3 (epubcheck VALID). EN + JA store text.
- store text (2026-12-25, qa_books.py): JA catch "夜が明けない国" -> "夜がとても長い国" (matches the book's "Morning comes, but not often").
- 1.1.0 (2026-12-25) series cover (books/tools/gloam_covers.py): one Gloamrun trade dress from the F1 cover (navy, brass frame, Anton title, framed film still with a contrast grade); new prebaked cover + designed itch 630x500 (title readable at 315x250 browse size). Book pages unchanged. PDF/EPUB rebuilt, epubcheck VALID, cover pages looked at. / シリーズ共通の表紙に変更（中身は同じ）。
- 1.1.1 (2026-12-25) simple-English pass: 31 long sentences (21-40 words) split into short ones, same story and voice; no sentence over 22 words now (qa_books.py long-sentence check, all listed). Page count same (49), sample 1 (p3) re-rendered. / 長い文（21〜40語）31か所を短く分け、やさしい英語に。話は同じ。
- 1.1.2 (2026-12-25) Accessibility (screen readers): EPUB accessibility metadata (schema.org access modes, features, hazards none, summary); a real cover description instead of the bare title; back page read in full. PDF pages unchanged (pixel-checked). / スクリーンリーダー対応：EPUBにアクセシビリティ情報を追加、表紙の説明文。PDFは変更なし。
