# POD designs (X3, v1.1.0 = X10) - Ranta, Plink, Gloamrun
Status: READY (assets only). Nothing is uploaded, no account was made: the OWNER uploads on launch day (launch_kit/README.md B3 BOOTH, B4 SUZURI).
Re-check every store's current template on launch day (canvas size, dpi, cut-line rules) - SUZURI/pixivFACTORY change them.

Per IP folder (`ranta/`, `plink/`, `gloamrun/`), all built by `python3 make_pod.py` from the IP's own canonical drawing code
(Ranta: TremenVR/ranta/ranta_engine.py, Plink: goods/line/plink/make_stickers.py cairo geometry, Gloamrun: TheHush/film_kit/gloamrun_engine.py - clone TheHush next to TremenVR):
| file | what | spec |
|---|---|---|
| tshirt_4500x5400.png | T-shirt print, light shirts | 4500x5400 transparent, 300 dpi (15x18 in) |
| tshirt_dark_4500x5400.png | T-shirt print, dark shirts (white keyline; Gloamrun: the Hush design) | same |
| sticker_sheet_A5.png + _cut.png | kiss-cut sheet, 9 stickers | 148x210 mm, 300 dpi, magenta cut lines on a separate layer |
| stickers/die_<name>.png + _cut.png | 12 single die-cut stickers (white 2.2 mm border, one-piece badge cut) | ~60 mm, 300 dpi |
| acrylic_stand_art.png / _white.png / _cut.png | acrylic stand: colour art, white-ink layer (opaque = print white), cut line 3 mm out + 30x9 mm tab | 600 dpi, art 95 mm tall |
| acrylic_base.png / _base_cut.png | oval base 60x34 mm, slot = tab + 0.4 mm (3 mm acrylic) | 600 dpi |
| check_pod.jpg | visual check (tees on light/dark, sheet + cut, acrylic + cut + base, stickers on grey/black) | - |
| STORE.md | titles, descriptions EN/JA, tags, prices | copies in launch_kit/suzuri/ and launch_kit/booth/ |

Shared code: podlib.py (die-cut border, one-piece cut paths, cut lines, sheet packing, acrylic kit, check sheet).
Text on goods: simple English only (each IP's check_english).

## v1.1.0 - updatable products (X10, CONTENT_VERSIONING.md)
- One command: `python3 build.py --all` (standard store files + masters/max + qa + contact_sheet_pod.jpg). Single preset: `python3 build.py --preset draft|standard|max [ip]`.
- Presets: draft = 150 dpi layout check (masters/draft, git-ignored); standard = the store files above (lossless = standard masters); max = masters/max/ die-cuts + A5 sheet at up to 600 dpi (Plink/Gloamrun 600, Ranta 336 = native scene resolution, never upsampled).
- qa.py: tee size/mode + no soft transparency (DTG-safe), die-cut one piece / no neck < 3 mm / art >= 1.5 mm inside the cut / art share, A5 margins, acrylic white layer + 2.5 mm cut + base slot. Exit 1 on any failure. Results: qa_store.json, qa_masters_max.json.
- Die-cut shape is now the art contour (podlib.contour_mask), not the convex hull: art share 0.28/0.44/0.46 -> 0.53/0.56/0.58 (Ranta/Plink/Gloamrun). compare_v10_v11.jpg.
- Print-safe tees (podlib.print_safe): Ranta light tee glass flattened onto warm white (26 % -> 0.2 % semi-transparent), Gloamrun dark tee Hush fade halftoned at 30 lpi (68 % -> 0 %).
- Per IP: product.json, CHANGELOG.md (EN/JA), source/build_log_<preset>.json.
