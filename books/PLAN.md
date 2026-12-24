# Book production order (slow and steady; one step per run)
1. DONE 2026-12-24 (see tools/README.md) Tooling: books/tools/build_book.py - builds fixed-layout EPUB3 (spreads), reflowable EPUB3, PDF and vertical webtoon strips from books/<id>/book.json + images. Validate EPUBs with epubcheck (Java) if installable, else structural checks.
2. DONE 2026-12-24 ranta-A1  Picture book "Ranta and the Cold Little Mug" (16 pages, PDF + fixed EPUB valid, STORE.md; itch free + suggested $2.99).
3. DONE 2026-12-24 plink-B1  "Plink! Pop Comics" 4-panel gags (16 strips + intro, PDF + fixed EPUB valid, STORE.md; itch minimum $2.99).
4. DONE 2026-12-24 gloam-C1  "Gloamrun: Night One" webtoon episodes 1-3 (40 panels from Films 43/45/48/52, PDF + EPUB valid + 40 Webtoon Canvas slices, STORE.md; itch free + suggested $1.99). Night Two (eps 4-6) from Film 53+ stills when the format earns a sequel.
5. DONE 2026-12-24 gloam-F1  "The Last Train Field Guide" (lore book, 22 designed pages + cover + back, PDF + fixed EPUB valid, STORE.md; itch minimum $4.99). v1.1 swaps the 2 sketch pages for 3D stills when the PC renders the BOOK STILL REQUEST.
6. DONE 2026-12-24 ranta-E1  "Little Lights" short-story collection (intro + 6 stories, 3,896 words, 16 illustrations from canon episodes 42/44/50/51/53 + canon-function scenes; PDF 30 p + reflowable EPUB valid, STORE.md; itch minimum $2.99 = Ranta's minimum-price pilot vs A1 free+suggested).
7. plink-G1  Plink colouring + activity book.
8. gloam-H1  "Survive the Night" gamebook.
9. gloam-D1  novella; plink-A1 picture book; ranta-B1 comics (to complete the matrix).
Each book: books/<id>/book.json, art/, dist/ (epub, pdf, cover 1600x2560 + 630x500 itch cover), STORE.md (title, subtitle, description, tags, suggested price, 3 sample pages), and a line in books/LOG.md.

## Extra assets from the same pipelines (2026-12-24: the "goods sprint" task builds X1-X5 today; book task: books only today. Claim an item by adding "IN PROGRESS <task> <time>" to its line and pushing before starting; mark "DONE" when finished) (REVENUE_STREAMS.md; fit them between book steps, one per run at most)
X1. LINE sticker set "Ranta" (40 stickers, 370x320 png, transparent, simple English/no text, LINE Creators Market guidelines) + main/tab images + store text -> TremenVR/goods/line/ranta/ DONE goods-sprint 2026-12-24 (40 + main + tab, STORE.md, launch_kit/line/)
X2. LINE sticker set "Plink" (40) -> goods/line/plink/ DONE goods-sprint 2026-12-24 (40 + main + tab, STORE.md, launch_kit/line/)
X3. POD designs (sticker sheet, acrylic stand, T-shirt print 4500x5400 transparent) for each IP -> goods/pod/<ip>/ DONE goods-sprint 2026-12-24 (3 IPs x: T-shirt light+dark 4500x5400, A5 sticker sheet + cut, 12 die-cut stickers, acrylic stand + base 600 dpi; STORE.md, launch_kit/suzuri/ + booth/)
X4. Wallpaper + phone icon packs (3 IPs) -> goods/digital/<ip>/ DONE goods-sprint 2026-12-24 (3 IPs x: 3 phone + 1 story + 2 desktop wallpapers, 13 icons 1024 + avatar; zips + bundle in dist/, STORE.md, launch_kit/itch/ + booth/)
X5. Launch kit upkeep: whenever a book or goods asset is finished, update TremenVR/launch_kit/STATUS.md and put a copy of its store texts in launch_kit/<store>/. Once: write launch_kit/legal/ (privacy policy + terms drafts for the 3 games) and launch_kit/brand/ (Lanternfold Studio icon 1024, banner 1920x480, short/long bio in English and Japanese). DONE goods-sprint 2026-12-24 (legal/: privacy + terms EN/JA drafts + html/, owner fills [[...]]; brand/: icon 1024, mark png+svg, logos, banner 1920x480, BRAND.md bios EN/JA; STATUS updated)
