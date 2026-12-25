# Pricing plan (owner: "pricing is the most important decision") - books AND in-game offers

> TOP RULE: read CUSTOMER_VALUE.md first. The purpose of everything here is to maximise the customer's experience value; the items below are means, not the goal.
Principle: we never guess a price once. We start from a hypothesis, measure willingness to pay with real data, and pick the price that
maximises REVENUE PER 1,000 STORE VIEWS (not units sold), with guardrails for ratings and IP lift. Re-test every time the audience grows 3x.

## Facts that shape the price (check again before launch)
- Kindle KDP: 70% royalty only for $2.99-$12.99 on Amazon.com (since 2026-07-07; was $9.99); 35% outside the band; 70% has a delivery cost per MB.
  -> Never price a normal Kindle book below $2.99 (at $0.99 we keep ~$0.35). Picture books are image-heavy: keep files small (delivery cost).
- itch.io: everything is pay-what-you-want above the minimum; ~30% of all money is paid above the minimum; average purchase ~$1.50 above the minimum (itch docs, 2015 data).
  -> itch is our price-discovery lab: it shows what people choose to pay.

## Stage 0 - before any store (now): honest price-intent tests
- Books: each STORE.md page preview / sample post links to a "Coming soon" page that shows ONE price per visitor, rotated (e.g. $2.99 / $3.99 / $4.99), button "Tell me when it's out" records intent-<price>.
- Games: the fake-door offers in UNIT_ECONOMICS.md rotate price tiers the same way (buy-intent-<id>-<price>).
- Metric: intent rate x price = expected revenue per 1,000 views; the curve shows where demand drops.

## Stage 1 - itch.io (first real money, owner uploads)
- Pilot books: half the pilots "free + suggested price", half "minimum price = hypothesis" (alternate by book so each IP gets both).
- Read: download rate, payer rate, average payment, % paying above minimum. The average payment of the free+suggested pilots is our first real willingness-to-pay number.

## Stage 2 - Kindle / BOOTH / Gumroad (scale)
Starting hypotheses (USD, inside the 70% band; JPY versions set per market):
| format | entry price | notes |
| A picture book | $2.99-3.99 | first book of each IP can be the low "door" |
| B 4-panel comics | $2.99 | volume 1 low; volume 2+ $3.99 |
| C webtoon | episodes 1-3 free (door), volume (10 eps) $3.99-4.99 | serial -> judge ep1->ep2 |
| D novella | $3.99-4.99 | |
| E short stories | $2.99-3.99 | |
| F lore/guide book | $4.99-6.99 | for fans; pairs with game clues |
| G activity book (printable) | $2.99-4.99 | printable PDF on BOOTH/itch |
| H gamebook | $3.99-4.99 | |
Price changes: KDP has no A/B tests, so run time-split tests: 14 days per price step, same traffic sources, compare revenue per 1,000 views; keep the winner.
Ladder per IP (the core money engine): free door (sample/ep1) -> single book -> 3-book bundle at ~2x a single -> deluxe edition (extras: art pages, character notes) -> supporter edition. Book readers are sent to the game (src-book-*) and game players to the books.

## In-game offers (starting hypotheses, validated by Stage 0 intent first)
starter pack $0.99-1.99 (once) | chapter/night pass $2.99-4.99 | cosmetics $0.99-2.99 | season pass $4.99-9.99 | supporter pack $4.99.

## Decision rules
- Winner = highest revenue per 1,000 store views, unless its rating is >= 0.5 stars worse or refunds > 5% -> take the next price.
- A beloved IP never gets a permanent price cut to chase units; use time-limited sales and bundles instead.
- Re-test when traffic grows 3x or a new format/edition launches. Log every test in books/RESULTS.md (books) or the game's DEVLOG (offers).
