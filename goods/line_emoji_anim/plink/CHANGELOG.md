# CHANGELOG - LINE animated emoji "Plink" (X17)

## 1.0.0 - 2026-12-25
- First version: 24 animated emoji (APNG 180x180) + tab 96x74, no words.
- Plink drawn only by the canonical cairo plink() (paintparade plinkDraw look); motion uses only its own parameters (hop y, squash sq anchored at the feet, lean rot, discrete faces/arms) in PLINK.md canon: hops, squash, hype/shock/smile, deadpan hm/smug, hat flies off on shock, Pop it!, parade march with notes, party confetti pixels. Never the Grey.
- Frame 1 = clearest pose (shock with the hat in the air, thanks phase-shifted to the bow, wink on the wink, Pop it! with full splats).
- One fixed window per loop (Plink keeps the full height, props moved/shrunk together beside him); tiny idle breath so no two consecutive frames are equal (LINE rule).
- qa.py 0 FAILS (max 281 KB, all <= 4 s total). Also fixed save_apng's >300 KB fallback (Pillow refuses RGBA palette quantize) in this builder and in the Ranta X16 builder (shared code; Ranta output unchanged since no Ranta file hit the fallback).
- Why: second animated emoji product (Ranta X16 was first), same engine as the Plink sticker/emoji sets; step-up item on the Plink ladder.
