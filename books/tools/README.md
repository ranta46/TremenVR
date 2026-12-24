# books/tools

`build_book.py` builds every format in books/FORMATS.md from `books/<id>/book.json`.

    python3 books/tools/build_book.py build books/<id>    # -> books/<id>/dist/ (pdf, epub, covers, pages/, report.txt)
    python3 books/tools/build_book.py check books/<id>    # dist/_check/sheet_*.png contact sheets + epubcheck
    python3 books/tools/build_book.py demo  <tmpdir>      # self-test: one tiny book of every kind

Needs: Pillow, numpy, reportlab, pdftoppm (poppler), epubcheck (`pip install --break-system-packages epubcheck`, Java).
Fonts are in fonts/ (all SIL OFL 1.1: Poppins, Crimson Text, Comic Relief, Anton) so builds are the same everywhere.

Kinds: picture | comic | webtoon | prose | gamebook | activity (full schema in the docstring at the top of build_book.py).
Guards (build fails, never ships broken): non-ASCII text, text that does not fit its box, missing images,
gamebook sections nobody can reach / choices to unknown sections. Report shows words per sentence and long words
(simple English check).

Tested 2026-12-24: demo of all kinds -> 4/4 EPUBs pass epubcheck 5.4 with no errors; PDFs looked at page by page.
Real-art smoke test with 5 Ranta engine frames (ep40 "Warm Up, Little Mug!") as a 2048x1536 picture book.

Lessons from the smoke test (use them in ranta-A1):
- Engine frames from Renderer are only 1280x720 -> too soft for 2048 px pages. For books render stills from the
  2x canvas (2560x1440) with a book camera (write books/tools/ranta_still.py in the ranta-A1 run; import ranta_engine,
  never redraw Ranta).
- Bottom-band pages crop the top of the frame: frame each still with Ranta's flame below 70% of the art height,
  or use overlay-top / overlay-bottom.
- Cover: use cover.art_top (~0.3) so the title sits on sky, not on Ranta's flame. itch 630x500: set itch_art_top
  or pick a still with empty sky on top.
- Keep back-page links short (domain + ?s=book-<id>).

ranta_still.py (2026-12-24, ranta-A1): hi-res Ranta stills from the canon engine on the 2560x1440 canvas, book camera
(cx, cy, zoom, aspect), snow roof, flakes, mood tint, studio egg. Lessons:
- zoom 1.3-1.45 is the sweet spot for two characters on a 2048 px page (1.16x upscale max, still crisp).
- A partner "stuck in snow" must keep its face above the drift (raise it, small tilt) or the emotion is lost.
- Draw key emotional details (a tear) bigger than in the films: a still page has no motion to carry it.
- Keep the egg away from props that move between pages (the snow pile hid it once).
- cover.wide_image (landscape fixed-layout cover) and cover.itch_image (own framing, no clutter under the title) are supported.
