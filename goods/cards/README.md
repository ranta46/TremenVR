# Printable cards (X24, v1.0.0) - Ranta, Plink, Rook & the Hush
Status: READY (assets only). Nothing is uploaded, no account was made: the OWNER uploads on launch day (launch_kit/README.md: itch + BOOTH).
REVENUE_STREAMS #9 "printable cards". Store texts: <ip>/STORE.md (EN/JA) -> launch_kit/itch + launch_kit/booth <ip>_CARDS_STORE.md.

Per IP folder (`ranta/`, `plink/`, `gloamrun/`), 8 occasions (Thank you, Happy Birthday, Congrats, Good luck, Take care, Happy Holidays, Happy New Year + the IP's signature line):
| file | what | spec |
|---|---|---|
| postcards/<id>_A6.png, <id>_4x6.png, back_A6/4x6.png | 8 postcard fronts + stamp/address back | A6 148x105 mm + 3 mm bleed / 4x6 in + 1/8 in bleed, 300 dpi RGB |
| folded/<id>_5x7.png | 8 folded-card fronts | 5x7 in panel (A7 / C6 envelopes) + bleed |
| print/<ip>_postcards_A4/Letter.pdf | 2 postcards per sheet, fronts then backs | duplex flip on long edge, crop marks |
| print/<ip>_greeting_cards_A4/Letter.pdf | 8 side-fold cards: outside (back panel + front) + inside (message + writing lines) | landscape, duplex flip on SHORT edge, crop + fold marks |
| print/<ip>_gift_tags_A4/Letter.pdf | 12 gift tags with To/From + hole mark | 46x86 mm, grey cut lines |
| HOW_TO_PRINT.txt | print steps + licence, EN/JA (goes in the zip) | - |
| contact_sheet.jpg | visual check (all fronts, backs, sheets) | - |

Characters come only from canonical code: Ranta = ranta_engine via goods/pod/ranta/make_pod.py (+ LINE sticker props; see-through glass drawn as lit warm glass), Plink = goods/line/plink/make_stickers.py cairo (LINE sticker scenes without words), Rook/Hush = TheHush/film_kit/gloamrun_engine.py via goods/line/gloamrun/make_stickers.py (clone TheHush next to TremenVR).

## Build (CONTENT_VERSIONING.md)
- `python3 build.py --all && python3 docs.py` = standard store files (committed) + masters/max (600 dpi PNG masters, art re-drawn 2x, git-ignored) + qa + store texts + zips (dist/, git-ignored). ~4 min.
- Presets: draft 150 dpi (masters/draft) | standard 300 dpi | max 600 dpi (PNG masters only; print PDFs are made from the standard preset).
- qa.py: page sizes, RGB/dpi, words inside the 5 mm safe zone and >= 6 mm, art inside the trim and >= 30 % of the trim height, words/art overlap, PDF page count + paper size. Result qa_<preset>.json. v1.0.0: 0 FAILS 0 WARNS (standard 96 files, max 81).
- Needs `pip install cairocffi` (Plink).
