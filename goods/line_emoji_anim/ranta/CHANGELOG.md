# CHANGELOG - LINE animated emoji "Ranta" (X16)

## 1.0.0 - 2026-12-25
- First version: 24 animated emoji (APNG 180x180) + tab 96x74, no words (Ranta is silent).
- 21 Ranta motions following CANON's motion grammar (surprise = flame stretch + one hop, joy = hops in place, sad = pale-blue flame, no arms -> greet/bow/no by leaning) + 3 with Hoshi (with_hoshi, hoshi twinkle) - see source/emoji_list.json.
- Frame 1 of every emoji is its clearest pose (LINE uses it as the still); thanks/jump loops are phase-shifted so the still shows the bow / the jump.
- One fixed window per loop (hero keeps the full height, props moved/shrunk together beside him) -> no jitter or rescale inside a loop.
- Spec checked on creator.line.me 2026-12-25; qa.py 0 FAILS (max 254 KB, all <= 4 s total).
- Why: emoji are used in every message; motion adds a higher-priced second Ranta emoji product next to the static 120 JPY set, built from the same engine (one look across sticker / emoji / animated).
