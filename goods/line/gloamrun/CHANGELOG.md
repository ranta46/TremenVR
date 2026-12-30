# CHANGELOG - LINE stickers "Gloamrun: Rook & the Hush"
## 1.2.0 - 2026-12-30 (remaster: canon change "Dew" flows into the set)
- EN: Dew joins (CANON 2026-12-27: the tiny duckling in an eggshell hat that Rook looks after; same shapes/colours as game night 24, plus the set's ink outline). #21 "Yes!" (same celebrate pose as #14; "OK!" covers yes) -> Dew alone, big, "Peep!" (its one sound; Dew never talks). #24 "Here!" (third wave pose after #01/#25/#40) -> Rook looks down at Dew at his feet: "Hmph. Stay close." (game night 24 end line). main.png: Dew peeks out of Rook's coat pocket (canon: Rook is never alone on screen). qa.py FAILS 0; compare_v11_v12.jpg.
- EN store text: "through endless night" -> "through the long nights" (the 12-27 canon fix had missed the English description; canon has mornings) + Dew named; tags + duckling / ひよこ / デュー.
- JA: ルークが世話をするひよこ「デュー」（正典 2026-12-27）が仲間入り。21番「Yes!」→「Peep!」（デュー）、24番「Here!」→「Hmph. Stay close.（そばにいろ）」、メイン画像のポケットにデュー。英語説明の「endless night」も修正。
- Why: the canon itself names Dew as the answer to 4 weeks of flat likeability (cute small companion + bond, refs Punch the Monkey / Unloved 2 / Chiikawa); a sticker set is the product people send every day, so the companion should be in it. The two replaced stickers were the clearest duplicates. Measure on launch: sends of #21/#24 vs set median (LINE stats).

## 1.1.1 - 2026-12-27 (weekly remaster: canon fix in store text only; art files unchanged)
- Store text said the Gloamrun night never ends (EN "the night never ends" / JA 終わらない夜), but canon has mornings (Film 1 ending, Film 51 First Light); the books were fixed 12-25 -> now "the nights last for years" / とても長い夜. Same fix in the launch_kit copies and ja_goods.py.
- JA: ストア説明の「終わらない夜」を正典どおり「とても長い夜」に修正（朝は来る世界）。画像ファイルは変更なし。
- Why: one consistent world across books, goods and films; a buyer who later reads Film 51 / the books should not find a contradiction.

## 1.0.0 (2026-12-24)
- EN: First set: 40 stickers (33 Rook, 4 the Hush, 1 Rook + the Hush, 1 the Long Back, ...), main + tab, white die-cut border for dark chat themes.
- JA: 初版：40種（Rook 中心、Hush 4種、Long Back 1種）＋メイン・タブ画像。ダークモードでも見える白フチ付き。
- store text (2026-12-24, X7): complete Japanese store section added (title, catch, description, tags, JPY price, SNS post). / 日本語ストアテキストを追加。
## 1.1.0 (2026-12-25)
Why: weakest finished goods item after X8-X11 (no qa, Rook small in wide poses / busts, some words tiny). CONTENT_VERSIONING s6 (craft + defects).
- EN: Layout search per sticker (side vs top, word share 26-58 %): Rook as big as possible while words stay legible (>= 38 px, one-word stickers >= 60 px). Mean Rook height 0.553 -> 0.613 of the sticker (+11 %); biggest gains 08 This way 0.53->0.72, 17 Hmm 0.46->0.65, 19 Wow 0.39->0.53, 20 No way 0.50->0.68, 31 Good job 0.53->0.70.
- EN: 32 "Got it!" (same idle pose as 05/10) -> "...Not a word." (canon 2026-12-20 honest key: key spins, Rook glances at you and whispers).
- EN: Export drops resampling specks apart from the body (tab.png had 25 one-pixel islands). New qa.py (spec, margin, dust, Rook share; FAILS 0) + compare_v10_v11.jpg. masters/max rebuilt.
- JA: ルークをできるだけ大きく（平均 +11 %）、文字は読める大きさを保証。32番「Got it!」→「...Not a word.（ないしょ）」（正直な鍵の設定）。タブ画像の小さなゴミ点を除去。qa.py と比較シートを追加。
- 10 "Hmph. Too slow." Rook 0.66 -> 0.55 on purpose: the two-line words were 30 px in v1.0 (too small on phones).
