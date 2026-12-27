# CHANGELOG - LINE animated stickers "Plink" (X20)

## 1.1.0 - 2026-12-27 (weekly remaster, weakest-item pass, CONTENT_VERSIONING s6 / CUSTOMER_VALUE)
- JA: チャットで小さく見えていた9個のスタンプでプリンクを大きくしました（最小 0.51 -> 0.56、平均 0.587 -> 0.605）。動き・言葉・セットの並びは同じです。
- Why: Plink was the only animated sticker set without the bigger-hero pass (Ranta X22, Gloamrun X29); at real chat size he read smallest exactly where props or hops were widest (020 Congrats! 0.51, 007 NO NO NO! 0.512, 019 Pop it! 0.528, 004 Love it! 0.544).
- Props pulled in harder only where they held Plink small (build.py PULLS: party 0.62, shock/pop_it/good_night 0.66, love 0.68, dizzy/sleepy/wow 0.7, yay 0.72; default stays 0.8).
- Lower hops at sticker size (HOPS: shock 0.45, party 0.4, yay 0.55, wow 0.6) - Plink still hops on the same beat; the X17 emoji motion source is untouched.
- 2-line words may now end in a 3-letter line (still no 2-letter lines): "NO NO / NO!", "Love / it!", "Good / night" sit beside Plink instead of a full-width line above him.
- Result (body share of sticker height): yay 0.553 -> 0.609, love 0.544 -> 0.624, wow 0.565 -> 0.582, shock 0.512 -> 0.581, sleepy 0.568 -> 0.600, pop_it 0.528 -> 0.564, party 0.510 -> 0.570, dizzy 0.550 -> 0.573, good night 0.551 -> 0.598. Set min 0.51 -> 0.564, mean 0.587 -> 0.605. 15 stickers + tab byte-identical; main.png (Pop it!) rebuilt.
- Tried and kept as v1.0: 016 no PULL 0.72 (no gain).
- qa.py 0 FAILS (margin >= 9 px every frame, max 164 KB). compare_v10_v11.jpg (frame 1 on LINE chat blue, compare.py). All frames looked at (contact_sheet_frames.png).

## 1.0.0 - 2026-12-25
- First version: 24 animated stickers (APNG 320x270) + main 240x240 APNG ("Pop it!", the catchphrase) + tab 96x74.
- Motion reuses the X17 animated-emoji specs (PLINK.md canon: hops, squash at the feet, hat flies on shock, deadpan hm/smug, Pop it! splats, parade notes, party confetti; frame 1 = clearest pose), drawn only by the canonical cairo plink() (= paintparade plinkDraw) -> emoji and stickers move the same way.
- Sticker-size layer = the X19 Ranta builder idea: props 0.8x about Plink's centre (fixed transform = no jitter), one simple English word per sticker in Plink's fixed voice (YES!, NO NO NO!, Told you., ...hm., Pop it!, Let's parade!), grid search keeps Plink as big as possible and the word >= 40 working px from art on every frame; one fixed 320:270 crop per loop.
- New vs X19: long words may break into two lines (no 2-letter lines) - the search keeps whichever version lets Plink be bigger; deadpan/sleepy words (hm, smug, sleepy, good night) do not bob.
- New vs X19: files over 300 KB are saved as 8-bit indexed APNG with one shared palette (tRNS alpha, disposal none + blend source = exact playback). Plink's rainbow gradient made RGBA-quantized loops 350+ KB; indexed ones are ~1/3 of that with identical pixels.
- Spec: built to the known LINE animated-sticker spec (320x270 max, 5-20 frames, <= 4 s, loops 1-4, <= 300 KB, 8/16/24, main 240x240, tab 96x74); the guideline page could not be re-read from the build machine. VERIFY on launch day.
