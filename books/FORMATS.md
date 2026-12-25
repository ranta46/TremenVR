# Character books: formats, tests and decision rules (owner order 2026-12-23)

> TOP RULE: read CUSTOMER_VALUE.md first. The purpose of everything here is to maximise the customer's experience value; the items below are means, not the goal.
Owner: "Books have many types (comics, one complete book, novels...). Which type suits which character can only be known by selling.
Make several types, test each, judge by the results. Start on the books we will sell. No rush: work when the PC won't fall over."
Goal: books that make each IP more loved AND earn (3 pillars: numbers, monthly revenue, likeability). Digital first.
Characters: Ranta (TremenVR/ranta/CANON.md), Plink (paintparade/ip/PLINK.md), Rook & the Hush (TheHush/film_kit/CANON.md). Text: simple English (A1-B1 by format); Japanese editions later if a format wins.

## The formats (each gets a short "pilot" edition first)
| id | format | pilot size | best guess for | output |
|---|---|---|---|---|
| A | Picture book: one complete story | 12-16 spreads | Ranta, Plink | fixed-layout EPUB3 + PDF |
| B | 4-panel gag comic collection | 16-24 strips | Plink, Ranta | PDF + EPUB, strips also postable |
| C | Serial comic / webtoon (vertical scroll, cliffhangers) | episodes 1-3 (~40 panels) | Gloamrun | long PNG + PDF + EPUB |
| D | Illustrated novella (chapters, spot illustrations) | 8-12k words, 8 illustrations | Gloamrun | EPUB (reflowable) + PDF |
| E | Short-story collection (each story complete) | 6-10 stories x 600-1,200 words | Ranta | EPUB + PDF |
| F | Lore / character guide book (world, members, clues) | 24-32 pages | Gloamrun, Plink | PDF + EPUB |
| G | Activity book (colouring pages, mazes, spot-the-difference) | 20-30 printable pages | Plink, Ranta | print-ready PDF (A4 + Letter) |
| H | Choose-your-path gamebook (nights, choices, endings) | 40-60 sections, 3-5 endings | Gloamrun | EPUB with internal links + PDF |
Case B (2026-12-24): Enix "4koma Gag Battle" anthologies (one per game IP, 1990s) sold on jokes about the game's own rules; "P.S. Three-san" game 4-koma passed 30k copies by mixing gags with a few warm strips -> plink-B1: 12 rule gags + 3 warm strips + running hidden-object hook.
Art: always from our own character pipelines (consistent characters): Ranta 2D (TremenVR/ranta build tools), Plink canvas/cairo (paintparade), Gloamrun = stills from the rendered films and posters in ranta-videos (no PC load), new Blender stills only via the PC rule below.

## Updatable products: follow TremenVR/CONTENT_VERSIONING.md (source + builder + quality presets, product.json, CHANGELOG, masters/). Build every book and goods item this way from the start.

## Pricing: follow TremenVR/PRICING.md (stages 0-2, decision rules).

## Test plan (cheap, honest)
- Each IP x format pilot ships as: 2-4 free sample pages posted on the IP's socials + a store page.
- Store (owner-only accounts): itch.io first (owner has it; pay-what-you-want with a suggested price measures both downloads and payers), later BOOTH / Gumroad / Kindle KDP (KDP needs the AI-content declaration). Until the owner uploads, the book waits in books/<id>/dist with its store text ready.
- Links carry ?s=book-<id> so book readers who visit the games are counted (src-book-*).
- Minimum before judging a pilot: 14 days live AND >= 300 store-page views (or 2 pilots of the same format for that IP).

## Decision rules
Score per IP x format = (revenue per 1,000 store views + 0.5 x paid-intent per 1,000) x (1 + IP lift) / production cost
- revenue per 1,000 store views (itch: paid downloads x average payment)
- paid-intent: payers / downloads; average payment vs suggested price
- IP lift = follows + game visits from src-book per 1,000 readers, compared with the IP's shorts
- likeability = comments/ratings that mention the character
- production cost = number of task runs spent
Keep the top 2 formats per IP (make full editions + sequels); drop a format when it scores < 50% of that IP's best after 2 pilots;
a format with serial potential (B, C) is judged also by episode 1 -> 2 click-through (>= 30% = keep).
Report a table every 2 weeks in Japanese (books/RESULTS.md).

## PC safety
Never start Blender work for books from the cloud. For a new Gloamrun still, add a line to TheHush/film3d/RUNBOOK_3D.md "Current rules":
"BOOK STILL REQUEST <date>: <scene>, <camera>, 1080x1440" - the PC film task renders it only when no film render is running (GPU safety rules).
