# LINE message stickers "Ranta" (X32, メッセージスタンプ) - store kit
Status: READY (assets only; the OWNER uploads on launch day, launch_kit/README.md). Nothing uploaded, no account made.
Files: stickers/01.png-24.png (370x320 transparent PNG, no text, <= 52 KB each), main.png 240x240, tab.png 96x74.
What is special: the BUYER types their own words (1-100 characters) on each sticker. Ranta shows a blank card (a note he holds out - he is silent, never a speech bubble).
Rebuild: `python3 build.py --preset max && for k in check dark guide chat; do python3 sheet.py $k; done && python3 qa.py` (0 FAILS). Version: product.json / CHANGELOG.md.
Upload zip: `mkdir up && cp stickers/*.png main.png tab.png up/ && cd up && zip ../ranta_msg.zip *.png`.

## Launch-day steps in LINE Creators Market (owner)
1. New item -> メッセージスタンプ -> count 24 -> upload the zip.
2. スタイル情報: for each sticker draw the text box on the red rectangle shown in contact_sheet_guide.png (exact numbers below: left, top, right, bottom on the 370x320 image). Rotation 0, align center, font: a round/rounded gothic, colour dark brown or black (cards are light pastels), outline off.
3. Preview each with a short and a long text (e.g. "OK!" and "Thank you so much for today, see you next week!") - LINE warns positions can shift at some sizes. previews/ shows how sample words should sit.
4. Export the style files (message-<id>.style) and save them to goods/line_msg/ranta/style/ so the next version can re-import them (do not rename).

| no. | theme | layout / card | text box px [l,t,r,b] | box % | sample words (preview only) |
|---|---|---|---|---|---|
| 01 | hi | R / card | [149, 36, 340, 257] | [40.3, 11.2, 91.9, 80.3] | Hi! Long time no see |
| 02 | thank_you | L / cloud | [34, 45, 218, 253] | [9.2, 14.1, 58.9, 79.1] | Thank you so much! |
| 03 | ok | R / card | [142, 59, 336, 259] | [38.4, 18.4, 90.8, 80.9] | OK! See you at 7 |
| 04 | sorry | L / note | [29, 34, 204, 260] | [7.8, 10.6, 55.1, 81.2] | Sorry I'm late! |
| 05 | good_morning | P / card | [32, 183, 339, 292] | [8.6, 57.2, 91.6, 91.2] | Good morning! Have a nice day |
| 06 | good_night | P / cloud | [35, 177, 336, 277] | [9.5, 55.3, 90.8, 86.6] | Good night, sleep well |
| 07 | love_it | R / card | [143, 44, 321, 262] | [38.6, 13.8, 86.8, 81.9] | I love it! |
| 08 | wow | S / card | [32, 195, 339, 292] | [8.6, 60.9, 91.6, 91.2] | Wow! Really? |
| 09 | question | L / card | [30, 36, 223, 257] | [8.1, 11.2, 60.3, 80.3] | What time is it? |
| 10 | peek | P / note | [29, 183, 317, 293] | [7.8, 57.2, 85.7, 91.6] | Are you free today? |
| 11 | yay | S / ticket | [47, 192, 323, 288] | [12.7, 60.0, 87.3, 90.0] | Yay! We did it! |
| 12 | congrats | R / ticket | [143, 61, 335, 250] | [38.6, 19.1, 90.5, 78.1] | Congrats! So proud of you |
| 13 | sad | L / card | [30, 38, 226, 256] | [8.1, 11.9, 61.1, 80.0] | That's so sad... |
| 14 | tea_time | R / card | [173, 36, 341, 251] | [46.8, 11.2, 92.2, 78.4] | Tea break? Let's talk |
| 15 | snack_time | L / note | [28, 37, 228, 233] | [7.6, 11.6, 61.6, 72.8] | Snack time! |
| 16 | happy_birthday | R / ticket | [156, 40, 324, 258] | [42.2, 12.5, 87.6, 80.6] | Happy Birthday, Mika! |
| 17 | merry_christmas | L / ticket | [32, 56, 229, 239] | [8.6, 17.5, 61.9, 74.7] | Merry Christmas! |
| 18 | happy_new_year | P / ticket | [47, 180, 323, 288] | [12.7, 56.2, 87.3, 90.0] | Happy New Year! 2027 |
| 19 | you_can_do_it | R / card | [144, 44, 341, 264] | [38.9, 13.8, 92.2, 82.5] | You can do it! Good luck |
| 20 | tired | L / note | [29, 37, 224, 233] | [7.8, 11.6, 60.5, 72.8] | So tired... going home |
| 21 | on_my_way | R / card | [165, 40, 341, 252] | [44.6, 12.5, 92.2, 78.8] | On my way! 5 min |
| 22 | cold | S / cloud | [46, 193, 324, 283] | [12.4, 60.3, 87.6, 88.4] | So cold today! |
| 23 | glow_on | L / lantern | [28, 58, 228, 238] | [7.6, 18.1, 61.6, 74.4] | Glow on. You've got this |
| 24 | bye | R / cloud | [155, 42, 336, 254] | [41.9, 13.1, 90.8, 79.4] | Bye! See you tomorrow |

## Title (max 40 chars)
- EN: Ranta the Little Lantern: Your Words
- JA: ちいさなランタン ランタ メッセージスタンプ

## Description (max 160 chars)
- EN: Write your own words! Shy little lantern Ranta holds out a card for your message: hi, thanks, sorry, good night, birthday, New Year and more. 24 stickers.
- JA: 好きな言葉を入れられる！ちょっと臆病なちいさなランタン「ランタ」がカードを差し出します。あいさつ・お礼・おやすみ・誕生日・お正月など24種。

## Catch (JA, for posts)
- 文字が打てるランタ、できました。「ありがとう」も「いま向かってる」も、あなたの言葉で。

## Creator / copyright
- Creator name: Lanternfold Studio / Copyright: (c) Lanternfold Studio

## Price (PRICING.md logic)
- Suggested: 250 JPY (verify the message-sticker tier in the uploader). The 40-sticker static set stays the 120 JPY door item; this is the "use it every day" upgrade for people who already like Ranta, same tier as the animated set. No permanent cuts; join LINE sales events.

## Tags / keywords
lantern, cute, shy, message, custom text, your words, greeting, thanks, sorry, good night, birthday, New Year, Christmas, Ranta, メッセージ, 文字入れ, ランタン, ランタ, かわいい, ゆるい, あいさつ, ありがとう, おやすみ, 誕生日

## Canon check
Ranta only from ranta_engine.draw_ranta (sc fixed, mouth/look/blink/flame/sad/lean/squash states); silent (cards, not speech bubbles); sad = blue flame only in 04/13; studio paper lantern + THE SHARE spark in 23 "Glow on."; no text in any image.
