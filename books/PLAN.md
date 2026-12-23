# Book production order (slow and steady; one step per run)
1. Tooling: books/tools/build_book.py - builds fixed-layout EPUB3 (spreads), reflowable EPUB3, PDF and vertical webtoon strips from books/<id>/book.json + images. Validate EPUBs with epubcheck (Java) if installable, else structural checks.
2. ranta-A1  Picture book "Ranta and the Cold Little Mug" style: cold winter friend story (our best-performing topic).
3. plink-B1  "Plink! Pop Comics" 4-panel gags (16 strips).
4. gloam-C1  "Gloamrun: Night One" webtoon episodes 1-3 from film stills.
5. gloam-F1  "The Last Train Field Guide" - lore book: Rook, the Hush, passengers, clues.
6. ranta-E1  "Little Lights" short-story collection (6 stories).
7. plink-G1  Plink colouring + activity book.
8. gloam-H1  "Survive the Night" gamebook.
9. gloam-D1  novella; plink-A1 picture book; ranta-B1 comics (to complete the matrix).
Each book: books/<id>/book.json, art/, dist/ (epub, pdf, cover 1600x2560 + 630x500 itch cover), STORE.md (title, subtitle, description, tags, suggested price, 3 sample pages), and a line in books/LOG.md.
