# CHANGELOG - LINE animated stickers "Ranta" (X19)

## 1.1.0 - 2026-12-25 (X22, weakest-item pass, CONTENT_VERSIONING s6)
- Why: in v1.0 Ranta was smallest exactly in the long-word stickers (sleepy / thanks / good night, share 0.53-0.58 of the sticker height), so he read tiny in chat.
- 2-line word search (X20 Plink idea): every word is tried as written and broken at each space ("Thank / you!", "Good / night", "So / sleepy", "Glow / on.", "So / cold!", "For / you", "Love / it!"); pick = biggest Ranta, then among options within 2 % the biggest lettering; legibility floor: rendered font >= 38 px.
- Props pulled in harder only where they held Ranta small: sleepy zzz 0.66, shocked burst 0.68, good-night moon 0.70 (others stay 0.8).
- Result: Ranta height share mean 0.651 -> 0.675, min 0.53 -> 0.59; thanks 0.575 -> 0.703, glow 0.628 -> 0.707, good night 0.571 -> 0.627, sleepy 0.53 -> 0.59 (compare_v10_v11.jpg). 14 stickers unchanged.
- Saver: indexed shared-palette APNG (ported from X20) -> files 41-285 KB at 256 colours (v1.0 dropped to 64-128 colours to fit 300 KB) -> cleaner flame/glass gradients.
- Spec re-read 2026-12-25 from creator.line.me (see product.json spec.source); file-size cap is not printed there, kept <= 300 KB.
- qa.py: 0 FAILS. product.json now records ranta_share + font_px per sticker.

## 1.0.0 - 2026-12-25
- First version: 24 animated stickers (APNG 320x270) + main 240x240 APNG ("Hi!") + tab 96x74.
- Motion reuses the X16 animated-emoji specs (same canon motion grammar, frame 1 = clearest pose), so the emoji and sticker products move the same way; engine-only Ranta (ranta_engine.draw_ranta).
- New for the sticker size: one simple English word per sticker (ASCII check), placed by a grid search that keeps Ranta as big as possible and never within 40 working px of art on any frame; props drawn 0.8x and pulled toward Ranta (fixed transform = no jitter); one fixed 320:270 crop per loop.
- Files over 300 KB fall back to one shared palette with fewer colours (192/128/96/64) - see qa.py for final sizes.
- Spec: the LINE animated-sticker guideline page could not be re-read from the build machine on 2026-12-25; built to the known spec (320x270 max, 5-20 frames, <= 4 s, loops 1-4, <= 300 KB, 8/16/24, main 240x240, tab 96x74). VERIFY on launch day.
- Why: animated stickers sell at a higher tier than static ones (PRICING ladder: emoji 120 -> stickers -> animated); built from existing loops at low cost.
