# CHANGELOG - Emote packs for Discord + Twitch (X23)

## 1.0.0 - 2026-12-25
- First version, 3 IPs from one source each (no redraw): LINE emoji masters/max (static) + LINE animated-emoji masters (loops).
- Per IP: Discord static emoji 128 (40), animated emoji GIF 128 (24/24/27), server stickers APNG 320 (24/24/27), Twitch emotes 112/56/28 (40), animated emotes GIF 112/56/28, 6 sub badges 72/36/18 (symbol story: Ranta spark -> heart, Plink splat -> rainbow heart, Gloamrun ticket -> sunrise).
- Art refit: tight bbox square fit (art fills 91 % of the square, same as the LINE emoji; 4 % margin), one fixed box per loop (no jitter), premultiplied resize, 1-px clear ring at every size.
- GIF: one shared palette per loop, partial-alpha edge pixels matted over the white die-cut before the 1-bit cut -> no dark halo on light or dark chat. Stickers: indexed shared-palette APNG (max 201 KB of 512).
- Names: Discord `ranta_smile` style (file name = emoji name), Twitch suffix CamelCase (`Smile`, streamer adds own prefix).
- qa.py 0 FAILS 0 WARNS; contact sheets show dark/light Discord, 22 px inline, real 28 px Twitch chat, badges at 18 px.
- 日本語: 初版。LINE絵文字の原本から Discord 絵文字・アニメ絵文字・スタンプ、Twitch エモート・アニメエモート・サブスクバッジを3作品分作成。
