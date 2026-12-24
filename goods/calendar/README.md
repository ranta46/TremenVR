# 2027 printable calendar pack (X25, v1.0.0) - Ranta, Plink, Rook & the Hush
Status: PRINTABLE CALENDARS READY (assets only). Nothing is uploaded, no account was made: the OWNER uploads on launch day (launch_kit/README.md: itch + BOOTH).
Seasonal: a 2027 calendar sells best from now to about February 2027 -> launch it early. Store texts: <ip>/STORE.md (EN/JA) -> launch_kit/itch + booth <ip>_CALENDAR_STORE.md.
Still to do (second half of X25): monthly calendar WALLPAPERS (phone 1170x2532 + Android 1080x2400 with a lock-screen clock safe zone, desktop 1920x1080) from the same month scenes + grid code.

Per IP folder (`ranta/`, `plink/`, `gloamrun/`):
| file | what |
|---|---|
| print/<ip>_calendar_2027_{A4,Letter}_{sun,mon}.pdf | 13 pages: cover (art + year + 12-month year-at-a-glance) + 12 month pages (art panel, month name, weekday band, 5/6 week rows to write in); 300 dpi, 8 mm white margin for home printers |
| HOW_TO_PRINT.txt | print steps + licence EN/JA (goes in the zip) |
| contact_sheet.jpg | visual check (cover + 12 months A4 Sunday, + Monday and Letter samples) |
| make_calendar.py | the IP's 12 month scenes + cover (canonical character code via goods/cards/<ip>/make_cards.py) |
| product.json, CHANGELOG.md, STORE.md | written by docs.py |

Characters come only from canonical code: Ranta = ranta_engine (cards scene helpers, warm lit glass), Plink = goods/line/plink cairo sticker scenes (no words, never the Grey), Rook/Hush = TheHush/film_kit/gloamrun_engine.py via the LINE Stage (clone TheHush next to TremenVR).
Month scenes per IP are listed in <ip>/product.json "scenes" (8 reuse the card scenes, 4 seasonal ones are new).

## Build (CONTENT_VERSIONING.md)
- `python3 build.py && python3 docs.py` = standard PDFs (4 variants x 3 IPs, ~30 s) + qa + store texts + zips in dist/. PDFs, zips and masters are git-ignored (72 MB): rebuild before packaging.
- Presets: draft 120 dpi A4 Sunday only (masters/draft) | standard 300 dpi PDFs | max 600 dpi PNG page masters (A4 + Letter Sunday; art re-drawn 2x; `python3 build.py --preset max`, ~1 min per IP).
- Any year: set `YEAR` in callib.py (2028 -> v2.0.0 new content).
- qa.py: page order + paper size, week rows vs Python calendar, art inside the panel and >= 55 % of its height, title inside the margin, day cells >= 16 mm (WARN < 18), day numbers >= 3 mm, PDF page count/size. v1.0.0: 0 FAILS 0 WARNS (standard 156 pages; max ranta 26 pages 0 FAILS).
- Needs `pip install cairocffi pypdf`.
