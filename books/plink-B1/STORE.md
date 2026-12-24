# plink-B1 "Plink! Pop Comics" - store kit (format B: 4-panel gag comics, pilot)
Status: READY 2026-12-24 (files only; the OWNER uploads - nothing was uploaded, no account was made).
Files: dist/plink-B1.pdf (19 pages: cover, intro, 16 strips, back; 1400x2400), dist/plink-B1.epub (fixed layout, epubcheck VALID),
dist/cover_1600x2560.png (Kindle/BOOTH cover), dist/itch_630x500.png (itch cover), dist/samples/ (3 free sample strips).
Rebuild: `python3 books/plink-B1/art/make_art.py && python3 books/tools/build_book.py build books/plink-B1` (see product.json).

## Title / subtitle
- Title: Plink! Pop Comics
- Subtitle: 16 funny four-panel comics from Hue Town
- JA (for BOOTH later): プリンク！ポップ・コミックス - ヒュータウンの 4コマ まんが 16本

## Short description (itch, <= 100 chars)
Plink leads the Paint Parade. He never loses. (He loses a lot.) 16 short, funny four-panel comics.

## Description (itch / BOOTH / KDP)
Meet Plink: a loud, proud rainbow paint blob and the leader of the Paint Parade.
He is sure he never loses. The last pixel does not agree.

16 four-panel comics about Plink and his paint-blob friends in Hue Town:
Bun who always saves you a seat, Petal whose flowers go BOOM, Scoop who wants one of every colour,
Finn who swims a little too wide, Dot who can paint anything... and Tock, who just likes saying "tick tock".
Funny, kind and quick to read - and a little bit sweet.

- 16 full-color four-panel comics + intro page, simple English (great for kids, families and English learners)
- PDF (any screen or print) + EPUB (fixed layout for tablets and e-readers)
- Find the Grey's footprint hiding in every comic!
- Starring Plink from the free game Plink! Paint Parade

Pop it!

## Tags (itch allows 10)
comic, webcomic, 4-koma, funny, cute, kids, family, english-learning, colorful, plink

## Price (PRICING.md stage 1)
- itch.io: MINIMUM price $2.99 (pay what you want above it). Reason: PRICING.md alternates pilots between "free + suggested"
  (ranta-A1) and "minimum price = hypothesis"; format B entry price is $2.99. The 3 sample strips are free on socials, so
  people can try before paying. If 0 payers after 14 days AND >= 300 views, re-test as "free + suggested $2.99" (log it in RESULTS.md).
- Later stores (stage 2): Kindle $2.99 (keep 70% band; EPUB is ~5.5 MB - check the delivery cost on upload day), BOOTH 400 JPY.

## Free sample pages (post on Plink's TikTok / Instagram / YouTube community, 1 per day; strips are also good as single posts)
1. dist/samples/sample1_strip02.jpg - strip 2 "The Last Pixel" (the game's own pain point = the hook for players)
2. dist/samples/sample2_strip07.jpg - strip 7 "A Seat for You" (the warm one; tests likeability)
3. dist/samples/sample3_strip13.jpg - strip 13 "On Fire" (the biggest laugh; slapstick reads without words)
Post text: "Plink has a comic book! 16 funny four-panel comics from Hue Town: <itch link>?s=book-plink-B1 #plink #comics #4koma"
Post question (likeability test): "Which friend is your favourite: Bun, Petal, Scoop, Finn, Dot or Tock?"

## Links (all carry ?s=book-plink-B1 so book readers are counted as src-book-plink-B1)
- In the book (back page): ranta46.github.io/paintparade/?s=book-plink-B1 (Plink! Paint Parade game)
- itch page link to the game: https://ranta46.github.io/paintparade/?s=book-plink-B1
- From socials to the itch page: <itch page url>?s=book-plink-B1

## Upload checklist (owner, itch.io first)
1. itch.io -> Upload new project -> Kind: "Downloadable", Classification: "Comic".
2. Pricing: "Paid" -> minimum $2.99 (buyers can pay more).
3. Upload dist/plink-B1.pdf and dist/plink-B1.epub; cover image dist/itch_630x500.png; screenshots: the 3 samples.
4. Paste title, short description, description and tags above. Visibility: Public. Tell Claude the page URL (LOG it).
5. KDP later: needs the AI-generated content declaration (art made with our own code pipeline; text written with AI help).
