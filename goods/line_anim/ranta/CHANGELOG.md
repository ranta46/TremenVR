# CHANGELOG - LINE animated stickers "Ranta" (X19)

## 1.0.0 - 2026-12-25
- First version: 24 animated stickers (APNG 320x270) + main 240x240 APNG ("Hi!") + tab 96x74.
- Motion reuses the X16 animated-emoji specs (same canon motion grammar, frame 1 = clearest pose), so the emoji and sticker products move the same way; engine-only Ranta (ranta_engine.draw_ranta).
- New for the sticker size: one simple English word per sticker (ASCII check), placed by a grid search that keeps Ranta as big as possible and never within 40 working px of art on any frame; props drawn 0.8x and pulled toward Ranta (fixed transform = no jitter); one fixed 320:270 crop per loop.
- Files over 300 KB fall back to one shared palette with fewer colours (192/128/96/64) - see qa.py for final sizes.
- Spec: the LINE animated-sticker guideline page could not be re-read from the build machine on 2026-12-25; built to the known spec (320x270 max, 5-20 frames, <= 4 s, loops 1-4, <= 300 KB, 8/16/24, main 240x240, tab 96x74). VERIFY on launch day.
- Why: animated stickers sell at a higher tier than static ones (PRICING ladder: emoji 120 -> stickers -> animated); built from existing loops at low cost.
