# Updatable digital products (owner order 2026-12-24)

> TOP RULE: read CUSTOMER_VALUE.md first. The purpose of everything here is to maximise the customer's experience value; the items below are means, not the goal.
Owner: "Make digital content updatable after sale - e.g. when GPU performance goes up."
Rule: we never sell a one-off file. We sell the OUTPUT of a source that can be rebuilt at a higher quality preset at any time.

## 1. Every product = source + builder + preset
- source/: story text, panel scripts, layout JSON, character poses, palettes, camera lists - everything needed to regenerate.
- build: one command rebuilds every file of the product: `python3 build.py --preset {draft|standard|max}`.
  - 2D art (Ranta, Plink): draw as vectors (cairo -> SVG/PDF) so any resolution can be exported; raster only at export time.
  - 3D art (Gloamrun): keep the .blend scene + build_scene.py + camera/frame list in TheHush; presets change samples, resolution, denoise, hair/volumetrics. A stronger GPU = re-run with --preset max.
  - Future AI-assisted styles (e.g. painterly look on a strong local GPU) plug in as an extra "style pass" step with its own preset; the base vector/3D render stays the source of truth (keeps characters consistent).
- masters/: keep the highest-resolution outputs (lossless) per version; store copies are exported from masters.
- product.json: id, version (semver: major = new content, minor = quality/fixes), preset used, date, changelog, store listings.

## 2. Versioning and changelog
- v1.0.0 = first sale. Quality-only rebuild (better GPU, better style) = v1.1.0. New pages/chapters = v2.0.0.
- CHANGELOG.md per product (English + Japanese line), shown on store pages as "Updated edition".
- Never break what buyers have: same title, same story, same page order unless a major version.

## 3. Updating each store (verify the current rules on update day)
- itch.io: upload the new file to the same page; buyers download the latest version from their library; post a devlog "Updated edition".
- Kindle KDP: upload the new EPUB to the same book (same ASIN); for significant quality updates request Amazon to notify existing buyers.
- BOOTH / Gumroad: replace the file; buyers re-download.
- LINE stickers: edits need re-review; publish improved art as a new set or update per LINE's current rules.
- POD goods (SUZURI etc.): replace the design file; new orders print the new version.
- Web games: deploy = instant update for everyone.

## 4. "Upgrade day" checklist (a GPU upgrade is ONE trigger among many; see CUSTOMER_VALUE.md)
1. Run all builders with --preset max (3D on the PC only, following GPU safety; 2D in the cloud).
2. Compare old vs new side by side; ship only if clearly better.
3. Bump minor versions, write changelogs, re-export store files, update launch_kit/STATUS.md.
4. Re-upload to each store (owner), announce "remastered" editions in the shorts (a free marketing moment).

## 5. AUTOMATIC remastering (owner: "automatically", 2026-12-24)
- GPU watch (PC film task, every run): reads Blender Cycles devices (name, type, VRAM) and writes TremenVR/hardware.json. If a new/stronger GPU appears (discrete GPU, more VRAM, or CUDA/OptiX/HIP/Metal device not seen before), it sets "upgrade_detected": date and fills REMASTER_QUEUE.md with every 3D product (books stills, covers, goods, game art renders).
- 3D re-render (PC film task): works through REMASTER_QUEUE.md with --preset max only when the GPU-safety rules allow (no film render running, stock >= 1); results go to masters/ via the cloud.
- Weekly remaster (cloud task, Sundays): for every product, rebuild with the best preset available (hardware.json decides 3D; 2D builders/style passes improve over time), compare old vs new side by side, keep only clearly better versions, bump minor version, write CHANGELOG, re-export store files, update launch_kit/STATUS.md.
- Delivery: web games deploy automatically (instant update for all players). Store files (itch, KDP, BOOTH, LINE, POD) are collected into launch_kit/UPDATE_PACK/<date>/ with a one-line upload list; the owner uploads (Claude never handles store credentials or API keys). If the owner later sets up an official uploader with their own key on their PC, the PC task can run it.

## 6. Proactive improvement for customer value - not only GPU (owner 2026-12-24: "if it can be improved, do it on your own initiative")
Every weekly remaster run actively LOOKS for reasons to improve each product, and acts on the strongest ones:
- Data: sales, page views -> purchase, ratings/reviews/comments, which sample pages get shared, where readers/players drop.
- Craft: story pacing, jokes, emotional beat, page layout, typography, colour, cover click-appeal (compare with this month's best sellers in the same format).
- References: new successful books/goods/games analysed by any task (GAME_IP_STRATEGY.md, references.md, library.md) -> apply what fits.
- Tools: any improved builder, renderer, style pass, font, compression, accessibility (alt text, contrast, dyslexia-friendly option), new languages (Japanese edition when a format wins).
- IP canon changes: a logged character update must flow into every product (consistency).
- Defects: typos, broken links, wrong prices, spec changes on a store.
Ship only clearly better versions (side-by-side check), bump version, write CHANGELOG, refresh store texts, and log the reason ("why this update") so the effect can be measured later.
