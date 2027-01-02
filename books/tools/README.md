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

plink-B1 (2026-12-24, comic): strip panels can carry "alt" (the dialogue drawn as speech bubbles in the art) -> EPUB alt text +
readability report. Lessons: page 1400x2400, panel box 1232x489, draw panels at 1.5x (1848x734); bubble text 84 px on the canvas
(~56 px on the page) is the smallest that reads on a phone, so keep each bubble <= ~30 characters. Python default args are bound
at def time: when a cover/intro draws on another canvas size, pass gy= explicitly (a global GY swap does not move the characters).
Lying-down poses pivot at the feet: raise gy by ~R so the body is not cut by the ground line.

gloam-C1 (2026-12-24, webtoon): film frames carry burned-in text - hook/ask at y ~170-360 (2-line hooks to ~410) and the
subtitle bar at y ~1385-1555 of 1080x1920; crop panels to y 370(420)-1375, or 370-1920 when the frame has no subtitle.
Reader PDF/EPUB now use one page per panel (title card joined to panel 1, end card to the last), so bubbles are never cut;
Webtoon Canvas slices (800x1280 JPG) go to dist/canvas/. Bubbles drawn in the art: put their text in panel "speech" so the
readability report counts it. Balance bubble lines (narrowest box with the same line count) or 1-word last lines appear.

gloam-F1 (2026-12-24, lore book as designed "picture" pages): compose each page yourself (art/make_art.py Page class) and pass it as
box "none" + "alt" (all text on the page) so EPUB alt + readability still work. Lessons: 2-pass layout - build once, measure free height,
rebuild with the first photo taller (cap ~380 px) so no page has an empty bottom; a prebaked 1600x2560 cover is cropped to the page ratio
in the PDF (0.7 vs 0.625 = ~137 px off top and bottom) - keep frame and text inside; word marks ("NOT TRUE") need a wider marker column;
the 2D-era films (1-28) look different from the 3D films (29+) - use 3D frames only for character consistency.

ranta-E1 (2026-12-24, prose short stories): ranta_still.episode_frame(ep, t) + crop_still(...) give a canon episode's full 2x canvas
at any time (same draw calls as the shorts, no caption/title card) -> stories that retell an episode get pixel-true stills for free.
A prose paras[] item may be {"image", "alt"} (spot illustration mid-chapter; EPUB figure + PDF image). Chapter "ending" = centered
closing line (used for "Glow on."). Lessons: write the story AFTER looking at the episode frames (the rice cake story first said "no moon",
but the frames have a thin moon; the cookie falls on its back, not its face); a wide group (6 characters) does not fit a portrait crop -
render it landscape and set it into a tall sky (cover()); a full-width 3:2 illustration in a 6x9 PDF can push to the next page and leave
a half-empty page - acceptable in a chapter book, but keep the last chapter's final lines short so the ending page looks intentional.
Fixed: prose_pdf cleanup no longer tries to delete dist/_check (a directory).

plink-G1 (2026-12-24, activity / colouring): art/make_art.py LineCtx wraps a cairo context so the canon COLOUR drawing code
(make_stickers.plink, plink-B1 mem/props) draws colouring line art: colour fill -> white + ink outline, dark (lum < .2) -> solid ink,
thick colour strokes -> hollow tubes, alpha effects (gloss, cheeks, shadows) dropped. Lessons: cairo copy_path(_flat) returns USER
coordinates (add your translate back); overlapping sub-path circles (clouds) need a union outline (ink circles grown by lw/2, then
fill circles shrunk by lw/2 on the raw context); very dark accessories (Bun's hat) stay solid black; residents at r 640 fill a page
and hide their props - r ~470 on a 2100x2800 page; activity pages carry no text in book.json, so the readability report says "no text".

gloam-H1 (2026-12-24, gamebook): write the text by LABEL (story.py) and let a script give shuffled numbers (make_book.py, section 1 fixed) -
links and "Turn to N" never go stale while rewriting. PDF fix: gamebook sections keep the number + first paragraph together and the last
paragraph + choices together (KeepTogether), so no number sits alone at a page bottom. "*" in text is italics markup: use "-" for drawn lines.
Burned-in hook text over sky (cover stills): fill the text mask with the same row's sky (left-edge median); pick a frame where the text does
not touch the character (Film 51 @4.6 s, not 5.5 s) - inpainting/circle-fitting a hood top looked worse than choosing a better frame.

ranta-B1 (2026-12-24, silent comic): art/cast.py draws every canon partner by its episode's own function with a state dict built from
the episode's *_state keys (mug ep40 via ranta-A1, mitten ep42, cookie ep44, bun ep48, teapot ep55, tree ep57) - partners whose
position is a module global (ep55.TX, ep57.TX) are moved by setting it before the draw; use partner clock t=1.0 (no fixed blink there).
Wordless strips: no "caption", only sound words drawn on the finished panel (sfx(), Comic Relief with stroke) + panel "alt" for EPUB.
Lessons: panel aspect 2.52 at zoom 1.8 (cy ~850) = two characters big; jumps need zoom ~1.42 and cy ~640-700 or the flame/feet are cut;
a rotated mitten takes radians (ep42 rot), the cookie degrees; to hide a partner behind a snow pile draw it on a layer and erase below
GROUND-40 first; "only eyes and flame show through steam" = draw Ranta again on a transparent layer and composite through soft ellipses
(a rectangle mask shows the glow's square edge).

gloam-D1 (2026-12-24, illustrated novella): prose PDFs no longer get a blank page before the back page (chapters already end with a page
break; the extra break is kept only for gamebooks). Lessons: an 8k-word novella in B1 English fits ~49 pages at 6x9; a quiet chapter
(Night Rounds) between action chapters is where the side character and the payoffs (map, "Ask me later") are planted. Film frames with a
burned-in hook: build the cover from the clean band (y 430-1375) on a drawn star sky with a long (0.3 W) fade so the Hush's mask
"rises out of the night" instead of a flat cut; the builder puts the title on the sky.

`upload_checklist.py` (2026-12-25): one-page owner itch checklist for all finished books -> launch_kit/itch/BOOKS_UPLOAD.md + books_upload_order.png (+ LINKS.md once). Fails if a STORE.md short description > 100 chars, > 10 tags, or a finished book is missing from ORDER (add new books there).

qa_books.py (2026-12-25): one command for all finished books -> books/QA.md, exit 1 on any FAIL.
    python3 books/tools/qa_books.py [--no-epubcheck]
Checks product.json version == newest CHANGELOG, dist files (PDF opens, covers 1600x2560 + 630x500, 3 samples), epubcheck,
EPUB dc:title == STORE title, ASCII, STORE fields (short <= 100, tags <= 10, itch price, ?s=book-<id>, JA section),
launch_kit/itch copy == STORE.md, CANON_LINT phrases (EN + JA) and words per sentence. First run found: Gloamrun C1/F1/H1 said
"the night never ends" (canon has mornings: Film 1 ending, Film 51) - fixed to "the nights last for years"; ranta-E1 product.json
behind its CHANGELOG; ranta-E1 launch_kit copy stale. Lesson: when a book is fixed, rebuild every bundle zip that contains it.

gloam_covers.py (2026-12-25): one Gloamrun series dress (from gloam-F1's cover) for every Gloamrun book: prebaked cover_series.jpg
+ designed itch_series.jpg (book.json cover.prebaked + cover.itch_prebaked -> build_book uses them as they are). Lessons:
- On the itch upload sheet the film-still covers with a gradient title read grey and weak; navy + brass frame + Anton title
  and a contrast-graded still (autocontrast + 10 % contrast + 15 % colour) read at 315x250.
- Itch image: title above a wide still, not on it; keep the still's subject (Hush eyes, Rook's cap) inside the wide crop.
- Film frames below the subtitle row (~1380) are usable only at moments with no subtitle bar: look at the frame first.
- After a cover change, re-run gloam-bundle1/make_kit.py (box art uses dist covers), upload_checklist.py and qa_books.py.

Accessibility (2026-12-25, all EPUB kinds): optional books/<id>/a11y.json (never written by make_art.py, so re-runs keep it):
{"cover": "Book cover: <title>. <every word on the cover> + what the picture shows", "pages": {"<n>": "picture description"},
"panels": {"<page>.<panel>": "panel description"}, "text_alone": true (alts carry the whole story), "summary": "override"}.
Fixed pages: alt = page words + " Picture: " + description (a designed page with no "text" may give both in one string);
strips: "Comic: <title>. Panel 1: ..."; webtoon: title card + caption + "Picture: " alt + say + end card; back page read in full.
The OPF gets schema.org accessMode / accessModeSufficient / accessibilityFeature / accessibilityHazard none / accessibilitySummary
(honest features only, no WCAG conformance claim). qa_books.py FAILs on missing metadata or an empty / "Picture" alt.
Write descriptions after looking at the page, in the same simple English caps (they count in the reading check).
Lesson: the webtoon alt used to drop the caption narration (the story text) - a screen-reader user heard only "The last train in the snow".

## ja_guide.py (2026-12-26)
`python3 books/tools/ja_guide.py books/<id>` -> dist/<id>_ja_guide.pdf: Japanese read-aloud sheet for an English picture book (A4 300 dpi; page thumbnail + English line + Japanese from books/<id>/ja_guide.json; back message + word list) and dist/ja_guide_preview/pN.png. Fonts: Poppins (fonts/) + system Noto Sans CJK JP. Look at every page after building. Line breaks: on spaces and after 、。！？」）… (never before them; never right after an opening 「… alone). Optional "accent"/"night" [r,g,b] in ja_guide.json for the book's own colours (plink-A1 uses Plink pink/plum). Used by ranta-A1, plink-A1.

## ja_comic_guide.py (2026-12-27)
`python3 books/tools/ja_comic_guide.py books/<id>` -> dist/<id>_ja_guide.pdf: Japanese guide for an English 4-panel comic book (format B; A4 300 dpi). Page 1: header with the cover + a sound-word dictionary (English sound in the book's Comic Relief font -> Japanese onomatopoeia + one-line meaning, asserted to fit one line). Then per strip: number + JA/EN title, the 4 real panels in a row, one hiragana line under each (from books/<id>/ja_comic_guide.json; asserts one JA line per panel), back message. Reuses ja_guide.py fonts/wrapping; dist/ja_guide_preview/pN.png for checks. Look at every page after building. Used by ranta-B1, plink-B1 (speech bubbles translated in the panel lines; the 'sounds' list doubles as a phrase dictionary). Prints how many px the back box is short of fitting on the last page - shorten panel lines rather than spill one box onto a new page.
`python3 books/tools/ja_webtoon_guide.py books/<id>` -> dist/<id>_ja_guide.pdf: Japanese guide for an English webtoon (format C; A4 300 dpi). Page 1: header with the cover + intro + a 2-column word dictionary (Rook's lines + sound words, meaning asserted one line). Then per episode: title bar (JA + EN), panels 3 per row, each fitted (never cropped: bubbles are in the art) into one fixed box on the night colour, numbered, with the JA narration and 'ルーク「…」' line + sound chip under it (books/<id>/ja_webtoon_guide.json; asserts a JA cap/say exactly where the English panel has caption/speech), end card, back message. Normal kanji-kana Japanese: per-character wrap with kinsoku (no line starts with 、。！？」ー/small kana), never splits after a small tsu, U+2060 in the JSON glues words (3\u2060メ\u2060ー\u2060ト\u2060ル). Look at every page. Used by gloam-C1.
- ja_lore_guide.py (2026-12-28): Japanese guide for a lore book (format F, designed pages). python3 books/tools/ja_lore_guide.py books/gloam-F1 -> dist/<id>_ja_guide.pdf (A4) + dist/ja_guide_preview/. Source books/<id>/ja_lore_guide.json: names dictionary + one entry per book page (label/title/en + parts t text, n Rook's note, i item (1./・/？/本当：/うそ： markers), f fact 'key：value', c caption). Reuses ja_webtoon_guide.wrap_ja (kinsoku) + thumb; asserts one entry per page and the English title matches the page alt.
- ja_gamebook_guide.py (2026-12-29): Japanese play sheet for a gamebook (format H). python3 books/tools/ja_gamebook_guide.py books/gloam-H1 -> dist/<id>_ja_guide.pdf (A4) + dist/ja_guide_preview/. Source books/<id>/ja_gamebook_guide.json: intro, howto + rule box, start line, 12-word dictionary, play memo labels, banner (still + Rook quote, one list item per line), sections[] in book number order = {p: paras ('!' bold reminder, 'DOT' = stare game), c: choice texts (numbers come from book.json and are asserted against 'Turn to N.'), end: ending text}, back. Two-column flow; a section header never sits alone, a continued section gets '<n> のつづき'.
- ja_story_guide.py (2026-12-29): Japanese read-aloud edition for a prose story collection (format E; also fits a novella). python3 books/tools/ja_story_guide.py books/ranta-E1 -> dist/<id>_ja_guide.pdf (A4, 300 dpi) + dist/ja_guide_preview/. Source books/<id>/ja_story_guide.json: title/sheet name, intro, tips (box), names (sound/word dictionary, 2 columns, meaning asserted one line), banner (still + theme, one line per item), chapters[] = {title_ja, p: one JA para per EN para of book.json ("IMG" where the EN para is a picture; asserted), key: [EN line found in the chapter, JA] -> 'えいごで よんでみよう' box, no_image}, back + back_url. Two-column flow: chapter head keeps with its picture and first lines, a picture never ends a column, the last two paras keep with the key box, '<title> のつづき' at a continued column top.

Back page (2027-01-03): links are drawn as their own block at their own size so a URL stays on one line (floor 60 % of body size); if it cannot, it breaks once just before '?'. Never write a back link that needs a cut inside '?s=book-<id>'.
