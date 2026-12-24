# ranta-A1 "Ranta and the Cold Little Mug" - store kit (format A: picture book, pilot)
Status: READY 2026-12-24 (files only; the OWNER uploads - nothing was uploaded, no account was made).
Files: dist/ranta-A1.pdf (18 pages, 2048x1536), dist/ranta-A1.epub (fixed layout, spreads, epubcheck VALID),
dist/cover_1600x2560.png (Kindle/BOOTH cover), dist/itch_630x500.png (itch cover), dist/samples/ (3 free sample pages).
Rebuild: `python3 books/ranta-A1/art/make_art.py && python3 books/tools/build_book.py build books/ranta-A1` (see product.json).

## Title / subtitle
- Title: Ranta and the Cold Little Mug
- Subtitle: A warm winter picture book
- JA (for BOOTH later): ランタと つめたい マグカップ - ふゆの あったか えほん

## Short description (itch "short description", <= 100 chars)
A shy little lantern, a mug stuck in the snow, and one warm spark. A cozy winter picture book.

## Description (itch / BOOTH / KDP)
On a snowy rooftop, a little lantern named Ranta sees something fall into the snow. FWUMP!
It is a little mug - cold, frosty and all alone.
Ranta has no hands and no words. He is a little shy. But he has a light, and a light can be shared.

A gentle picture book about kindness, for little readers and big ones.
- 16 full-color illustrated pages + cover, simple English (good for early readers and English learners)
- PDF (print or read on any screen) + EPUB (fixed layout for e-readers and tablets)
- Starring Ranta and the Little Mug from the Ranta short films
- Find the tiny paper lantern hiding on the roof!

Glow on.

## Tags (itch allows 10)
picture-book, children, bedtime-story, winter, christmas, cozy, kindness, cute, english-learning, ranta

## Price (PRICING.md stage 1)
- itch.io: FREE + suggested price $2.99 (pay what you want). Reason: first pilot of the Ranta IP = the "door" book;
  PRICING.md alternates pilots between "free + suggested" and "minimum price", and this one measures willingness to pay.
- Later stores (stage 2): Kindle $2.99 (inside the 70% band; EPUB is 2.9 MB - check the delivery cost on upload day),
  BOOTH 400 JPY. Never below $2.99 on Kindle.

## Free sample pages (post on Ranta's Instagram / TikTok / YouTube community, 1 per day)
1. dist/samples/sample1_p03.jpg - page 3, "FWUMP! Something fell into the snow" (the hook, same as our best frame-0 shorts)
2. dist/samples/sample2_p07.jpg - page 7, the icy tear and Ranta's blue fire (the emotional beat)
3. dist/samples/sample3_p13.jpg - page 13, the toasty marshmallow joke (the laugh; does not spoil the ending)
Post text: "Ranta's first picture book is here! Read it free (or pay what you want): <itch link>?s=book-ranta-A1 #ranta #picturebook #cozy"

## Links (all carry ?s=book-ranta-A1 so book readers are counted as src-book-ranta-A1)
- In the book (back page): ranta46.github.io/paintparade/ranta/?s=book-ranta-A1 (Ranta's Lantern House game)
- itch page link to the game: https://ranta46.github.io/paintparade/ranta/?s=book-ranta-A1
- From socials to the itch page: <itch page url>?s=book-ranta-A1 (itch keeps the query; count with the itch referrer report too)

## Upload checklist (owner, itch.io first)
1. itch.io -> Upload new project -> Kind: "Downloadable" (not HTML), Classification: "Book" (Comic/Book).
2. Pricing: "No payments" is NOT it -> choose "Donate"/"$0 or donate" with suggested $2.99.
3. Upload dist/ranta-A1.pdf and dist/ranta-A1.epub; cover image dist/itch_630x500.png; screenshots: the 3 samples.
4. Paste title, short description, description and tags above. Visibility: Public. Tell Claude the page URL (LOG it).
5. KDP later: needs the AI-generated content declaration (art made with our own code pipeline; text written with AI help).
