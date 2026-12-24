# CHANGELOG - LINE animated stickers "Plink" (X20)

## 1.0.0 - 2026-12-25
- First version: 24 animated stickers (APNG 320x270) + main 240x240 APNG ("Pop it!", the catchphrase) + tab 96x74.
- Motion reuses the X17 animated-emoji specs (PLINK.md canon: hops, squash at the feet, hat flies on shock, deadpan hm/smug, Pop it! splats, parade notes, party confetti; frame 1 = clearest pose), drawn only by the canonical cairo plink() (= paintparade plinkDraw) -> emoji and stickers move the same way.
- Sticker-size layer = the X19 Ranta builder idea: props 0.8x about Plink's centre (fixed transform = no jitter), one simple English word per sticker in Plink's fixed voice (YES!, NO NO NO!, Told you., ...hm., Pop it!, Let's parade!), grid search keeps Plink as big as possible and the word >= 40 working px from art on every frame; one fixed 320:270 crop per loop.
- New vs X19: long words may break into two lines (no 2-letter lines) - the search keeps whichever version lets Plink be bigger; deadpan/sleepy words (hm, smug, sleepy, good night) do not bob.
- New vs X19: files over 300 KB are saved as 8-bit indexed APNG with one shared palette (tRNS alpha, disposal none + blend source = exact playback). Plink's rainbow gradient made RGBA-quantized loops 350+ KB; indexed ones are ~1/3 of that with identical pixels.
- Spec: built to the known LINE animated-sticker spec (320x270 max, 5-20 frames, <= 4 s, loops 1-4, <= 300 KB, 8/16/24, main 240x240, tab 96x74); the guideline page could not be re-read from the build machine. VERIFY on launch day.
