# Updatable digital products (owner order 2026-12-24)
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

## 4. "Upgrade day" checklist (e.g. after a GPU upgrade)
1. Run all builders with --preset max (3D on the PC only, following GPU safety; 2D in the cloud).
2. Compare old vs new side by side; ship only if clearly better.
3. Bump minor versions, write changelogs, re-export store files, update launch_kit/STATUS.md.
4. Re-upload to each store (owner), announce "remastered" editions in the shorts (a free marketing moment).
