# CHANGELOG - Emote packs for Discord + Twitch (X23)

## 1.1.0 - 2026-12-25 (X31)
- Why: Ranta is a tall lantern; fitted whole into a square his face (the glass) was ~10 px wide at Twitch 28 px and eyes ~2 px - the weakest read of all 3 packs in the real-chat contact sheet.
- Ranta "chat cut" (ranta_chat.py): same LINE emoji SPECS + canon ranta_engine (nothing redrawn), the Ranta layer is cut flat just below mouth + blush, white die-cut wraps the cut like a bust sticker, the emoji window is re-made around the shorter figure so symbols pull in. Flame, roof and whole face kept.
- Used where chat shows emotes small: Discord static emoji 128 (shown 22-48 px) and Twitch 56 / 28. Twitch 112, masters, 'peek', the 13 symbol emoji, all animated files, badges and the Plink / Gloamrun packs are byte-identical.
- Result: 27 emoji, face drawn 1.25x bigger (min 1.20, max 1.30) - source/face_scale_v11.json, compare_v10_v11.jpg. qa.py 0 FAILS 0 WARNS. README in the zip explains the cut. Zips -> v1.1.0 (all 3 packs + bundle; Plink/Gloamrun content unchanged).
- Next: same cut for the Ranta animated emotes (GIF 28/56) from the X16 loops.
- 日本語: ランタの静止絵文字27種で、Discord 絵文字と Twitch 56/28 を顔から上の「チャット用カット」に。顔が平均1.25倍の大きさで描かれ、28px のチャットでも表情が読めるようになりました（112px と原本は全身のまま）。

## 1.0.0 - 2026-12-25
- First version, 3 IPs from one source each (no redraw): LINE emoji masters/max (static) + LINE animated-emoji masters (loops).
- Per IP: Discord static emoji 128 (40), animated emoji GIF 128 (24/24/27), server stickers APNG 320 (24/24/27), Twitch emotes 112/56/28 (40), animated emotes GIF 112/56/28, 6 sub badges 72/36/18 (symbol story: Ranta spark -> heart, Plink splat -> rainbow heart, Gloamrun ticket -> sunrise).
- Art refit: tight bbox square fit (art fills 91 % of the square, same as the LINE emoji; 4 % margin), one fixed box per loop (no jitter), premultiplied resize, 1-px clear ring at every size.
- GIF: one shared palette per loop, partial-alpha edge pixels matted over the white die-cut before the 1-bit cut -> no dark halo on light or dark chat. Stickers: indexed shared-palette APNG (max 201 KB of 512).
- Names: Discord `ranta_smile` style (file name = emoji name), Twitch suffix CamelCase (`Smile`, streamer adds own prefix).
- qa.py 0 FAILS 0 WARNS; contact sheets show dark/light Discord, 22 px inline, real 28 px Twitch chat, badges at 18 px.
- 日本語: 初版。LINE絵文字の原本から Discord 絵文字・アニメ絵文字・スタンプ、Twitch エモート・アニメエモート・サブスクバッジを3作品分作成。
