# LINE message stickers "Gloamrun: Rook & the Hush" (X34, メッセージスタンプ) - store kit
Status: READY (assets only; the OWNER uploads on launch day, launch_kit/README.md). Nothing uploaded, no account made.
Files: stickers/01.png-24.png (370x320 transparent PNG, no text, <= 49 KB each), main.png 240x240, tab.png 96x74.
What is special: the BUYER types their own words (1-100 characters) on each sticker. Rook, the brave little conductor of the last night train, holds up a ticket, a station sign, a timetable or a lamp-lit card with your message - or peeks over it. Once, the Hush peeks over the card behind him.
Rebuild: `python3 build.py --preset max && python3 qa.py && for k in check dark guide chat; do python3 sheet.py $k; done && python3 docs.py` (0 FAILS). Needs TheHush cloned next to TremenVR. Version: product.json / CHANGELOG.md.
Upload zip: `mkdir up && cp stickers/*.png main.png tab.png up/ && cd up && zip ../gloamrun_msg.zip *.png`.

## Launch-day steps in LINE Creators Market (owner)
1. New item -> メッセージスタンプ -> count 24 -> upload the zip.
2. スタイル情報: for each sticker draw the text box on the red rectangle shown in contact_sheet_guide.png (exact numbers below: left, top, right, bottom on the 370x320 image). Rotation 0, align center, a bold gothic font, colour near-black navy (all cards are light paper colours), outline off.
3. Preview each with a short and a long text (e.g. "OK!" and "Thank you so much for today, see you next week!"). previews/ shows how sample words should sit.
4. Export the style files and save them to goods/line_msg/gloamrun/style/ so the next version can re-import them (do not rename).

| no. | theme | layout / card | text box px [l,t,r,b] | box % | sample words (preview only) |
|---|---|---|---|---|---|
| 01 | hi | R / note | [195, 41, 339, 212] | [52.7, 12.8, 91.6, 66.2] | Hi! Long time no see |
| 02 | all_aboard | R / ticket | [192, 51, 339, 216] | [51.9, 15.9, 91.6, 67.5] | All aboard! Party at 7 |
| 03 | thank_you | L / lantern | [46, 41, 173, 235] | [12.4, 12.8, 46.8, 73.4] | Thank you so much! |
| 04 | ok | L / sign | [37, 47, 173, 223] | [10.0, 14.7, 46.8, 69.7] | OK! See you there |
| 05 | good_morning | P / lantern | [54, 176, 317, 289] | [14.6, 55.0, 85.7, 90.3] | Good morning! Have a nice day |
| 06 | good_night | P / night | [50, 187, 320, 276] | [13.5, 58.4, 86.5, 86.2] | Good night. Sleep well |
| 07 | sorry | L / note | [31, 50, 193, 246] | [8.4, 15.6, 52.2, 76.9] | Sorry! I'm late... |
| 08 | on_my_way | R / timetable | [196, 62, 339, 235] | [53.0, 19.4, 91.6, 73.4] | On my way! 10 min |
| 09 | this_way | R / sign | [196, 47, 333, 223] | [53.0, 14.7, 90.0, 69.7] | Meet at the east gate |
| 10 | congrats | R / ticket | [156, 51, 339, 191] | [42.2, 15.9, 91.6, 59.7] | Congrats!! |
| 11 | wow | P / note | [59, 192, 291, 292] | [15.9, 60.0, 78.6, 91.2] | Wow! Really?! |
| 12 | question | L / note | [31, 50, 188, 246] | [8.4, 15.6, 50.8, 76.9] | What time is it? |
| 13 | hmm | P / timetable | [37, 194, 333, 289] | [10.0, 60.6, 90.0, 90.3] | Hmm... let me think |
| 14 | shh | R / night | [192, 64, 325, 232] | [51.9, 20.0, 87.8, 72.5] | Shh. It's a secret |
| 15 | not_scary | L / note | [31, 41, 174, 238] | [8.4, 12.8, 47.0, 74.4] | Not scary! (a little) |
| 16 | hush_behind | R / night | [187, 80, 316, 237] | [50.5, 25.0, 85.4, 74.1] | ...Is someone there? |
| 17 | so_tired | L / lantern | [46, 52, 199, 245] | [12.4, 16.2, 53.8, 76.6] | So tired... going home |
| 18 | good_job | R / lantern | [196, 41, 325, 235] | [53.0, 12.8, 87.8, 73.4] | Good job! So proud of you |
| 19 | happy_birthday | L / ticket | [31, 51, 194, 235] | [8.4, 15.9, 52.4, 73.4] | Happy Birthday, Mika! |
| 20 | merry_christmas | R / lantern | [196, 41, 324, 235] | [53.0, 12.8, 87.6, 73.4] | Merry Xmas! |
| 21 | happy_new_year | P / ticket | [37, 184, 312, 289] | [10.0, 57.5, 84.3, 90.3] | Happy New Year! 2027 |
| 22 | ticket_please | L / ticket | [31, 51, 173, 235] | [8.4, 15.9, 46.8, 73.4] | Ticket, please. Lunch? |
| 23 | run | W / timetable | [31, 126, 188, 230] | [8.4, 39.4, 50.8, 71.9] | Hurry! Last train! |
| 24 | bye | R / night | [196, 53, 326, 222] | [53.0, 16.6, 88.1, 69.4] | Bye! See you! |

## Title (max 40 chars)
- EN: Gloamrun: Rook's Night Train Messages
- JA: グロームラン 車掌ルークのメッセージスタンプ

## Description (max 160 chars)
- EN: Write your own words! Rook, the little conductor of the last night train, shows your message on a ticket, station sign or timetable. Hi, thanks, sorry, good night and more. 24 stickers.
- JA: 好きな言葉を入れられる！最後の夜行列車の小さな車掌「ルーク」が、切符・駅名標・時刻表であなたのメッセージを見せます。あいさつ・お礼・おやすみ・お祝いなど24種。

## Catch (JA, for posts)
- 文字が打てるルーク、発車します。「いま向かってる」も「おやすみ」も、切符や駅名標に書いて車掌がお届け。

## Creator / copyright
- Creator name: Lanternfold Studio / Copyright: (c) Lanternfold Studio

## Price (PRICING.md logic)
- Suggested: 250 JPY (verify the message-sticker tier in the uploader). The 40-sticker static Gloamrun set stays the 120 JPY door item; this is the everyday upgrade, same tier as the Ranta and Gloamrun message sets and the animated sets. No permanent cuts; join LINE sales events.

## Tags / keywords
train, night train, conductor, ticket, station, timetable, message, custom text, your words, greeting, thanks, sorry, good night, birthday, New Year, Rook, Hush, Gloamrun, メッセージ, 文字入れ, 電車, 夜行列車, 車掌, 切符, 駅, ルーク, グロームラン, あいさつ, おやすみ

## Canon check
Rook only from TheHush/film_kit/gloamrun_engine.py draw_rook through the X6 sticker module (poses idle/wave/point/ahead/sad/celebrate/down/shh/flinch, engine inputs only; soft glows off); white die-cut like the whole Gloamrun line. Only Rook "talks": the Hush never holds a card - it appears once (16), peeking over the card behind a scared Rook (lamp dimmed, eye 0.35 = canon hiding rule). Honest key spins fast = scared (15 Not scary!, 23 Hurry!). No text in any image.
