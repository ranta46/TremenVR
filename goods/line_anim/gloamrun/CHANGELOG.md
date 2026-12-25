# CHANGELOG - LINE animated stickers "Gloamrun: Rook & the Hush" (X21)

## 1.1.0 - 2026-12-25 (X29, weakest-item pass, CONTENT_VERSIONING s6 / CUSTOMER_VALUE)
- Why: at real chat size the four smallest-Rook stickers read tiny next to the busts (005 Wow! 0.608, 019 We made it! 0.652, 010 So tired... 0.666, 006 No way! 0.676 of the sticker height).
- 005 wow: surprise lines only over the hat (was a wide burst on both sides), hop 10 -> 5 -> Rook 0.608 -> 0.639.
- 006 shock: hop 14 -> 7, "!!" nearer the head -> 0.676 -> 0.706.
- 010 sleepy: the z's rise less far from the head -> 0.666 -> 0.680.
- 019 yay: hop 28 -> 10, wings 1.0-1.5 (was 1.3-1.8), sparkles in; line "We made it!" -> "Made it!" (same meaning, Rook's short fast voice) so the words sit beside him instead of a full-width line under him -> 0.652 -> 0.752 (+15 %).
- Sticker-only overrides in build.py OVERRIDE; the X18 animated-emoji motion source is untouched. Build is deterministic: the other 20 stickers, main.png and tab.png are byte-identical to v1.0.
- Result: Rook share min 0.608 -> 0.639, mean 0.758 -> 0.767; words still >= 36 px; qa.py 0 FAILS (margin >= 10 px every frame, max 143 KB). compare_v10_v11.jpg (new compare.py).
- Tried and rejected (worse): GAP 40 -> 28 (+1 % at most, 001 got smaller), moving the haha sparkles (0.66 -> 0.58-0.64).
- Downstream: the X26 social post / X27 shorts that show the Gloamrun animated stickers pick up the new 019 on their next rebuild.

## 1.0.0 - 2026-12-25
- First version: 24 animated stickers (APNG 320x270) + main 240x240 APNG ("Hi!", Rook waving) + tab 96x74.
- Motion = the X18 animated-emoji loops (one motion source): Rook and the Hush drawn only by the canonical film engine (gloamrun_engine draw_rook / draw_hush, geometry and colours untouched); honest key spins fast = scared; signal lamp 1.6 bright / 0.35 only when hiding; frame 1 = clearest pose.
- Set = all 20 Rook loops + 4 Hush loops (hush, peek, the ONE pointing Hush at #023, hiding). honest_key / train / hush_stare stay emoji-only.
- Words: one short line per Rook sticker in Rook's voice (static set words: All aboard!, Shh., Not scary!, ...Not a word., Run!, We made it!, This way!) in the static set's lettering; the Hush never speaks (no words on its 4 stickers).
- Word placement = the X19/X20 search (>= 40 working px from art on every frame incl. bob, 1/2-line breaks, smaller lettering only if Rook grows > 6 %) plus a legibility floor from the static set (>= 34 px, short words >= 48 px at 320x270; measured min 36 px). Whispers / sleepy lines do not bob.
- White die-cut of the static/emoji sets cut per frame around art + words (EDT morphology, ~10x faster, same look: 0.02 % pixels differ), one fixed 320:270 crop per loop -> no jitter.
- Sticker-size override: "wow" burst lines stay nearer the head (Rook share 0.51 -> 0.61).
- qa.py 0 FAILS, max 143 KB, Rook share min 0.61 / mean 0.76.
- Spec: built to the known LINE animated-sticker spec (320x270 max, 5-20 frames, <= 4 s, loops 1-4, <= 300 KB, 8/16/24, main 240x240, tab 96x74). VERIFY on launch day.
