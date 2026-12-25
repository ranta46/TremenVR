# LINE message stickers "Plink" (X33, メッセージスタンプ) - store kit
Status: READY (assets only; the OWNER uploads on launch day, launch_kit/README.md). Nothing uploaded, no account made.
Files: stickers/01.png-24.png (370x320 transparent PNG, no text, <= 55 KB each), main.png 240x240, tab.png 96x74.
What is special: the BUYER types their own words (1-100 characters) on each sticker. Plink, the rainbow drum major of Paint Parade, presents a blank card with his paintbrush baton, peeks over it or stands on it.
Rebuild: `python3 build.py --preset max && python3 qa.py && for k in check dark guide chat; do python3 sheet.py $k; done && python3 docs.py` (0 FAILS). Version: product.json / CHANGELOG.md.
Upload zip: `mkdir up && cp stickers/*.png main.png tab.png up/ && cd up && zip ../plink_msg.zip *.png`.

## Launch-day steps in LINE Creators Market (owner)
1. New item -> メッセージスタンプ -> count 24 -> upload the zip.
2. スタイル情報: for each sticker draw the text box on the red rectangle shown in contact_sheet_guide.png (exact numbers below: left, top, right, bottom on the 370x320 image). Rotation 0, align center, font: a round gothic (Plink's game font Fredoka is round too), colour dark purple-brown or black (cards are light pastels), outline off.
3. Preview each with a short and a long text (e.g. "OK!" and "Thank you so much for today, see you next week!"). R/L stickers have tall boxes: long words wrap to 3-4 lines. previews/ shows how sample words should sit.
4. Export the style files (message-<id>.style) and save them to goods/line_msg/plink/style/ so the next version can re-import them (do not rename).

| no. | theme | layout / card | text box px [l,t,r,b] | box % | sample words (preview only, Plink voice) |
|---|---|---|---|---|---|
| 01 | hi | R / card | [211, 40, 340, 254] | [57.0, 12.5, 91.9, 79.4] | Hi! Long time no see |
| 02 | thank_you | L / cloud | [36, 41, 173, 256] | [9.7, 12.8, 46.8, 80.0] | Thank you so much! |
| 03 | ok | R / card | [196, 67, 339, 256] | [53.0, 20.9, 91.6, 80.0] | OK! See you at 7 |
| 04 | sorry | L / note | [30, 36, 167, 258] | [8.1, 11.2, 45.1, 80.6] | Sorry I'm late! |
| 05 | good_morning | P / card | [35, 178, 336, 288] | [9.5, 55.6, 90.8, 90.0] | Good morning! Have a nice day |
| 06 | good_night | P / cloud | [35, 180, 336, 284] | [9.5, 56.2, 90.8, 88.8] | Good night, sleep well |
| 07 | love_it | R / card | [196, 69, 339, 256] | [53.0, 21.6, 91.6, 80.0] | I love it! |
| 08 | wow | R / card | [198, 69, 339, 254] | [53.5, 21.6, 91.6, 79.4] | Wow! Really? |
| 09 | question | L / card | [32, 37, 167, 256] | [8.6, 11.6, 45.1, 80.0] | What time is it? |
| 10 | peek | P / note | [30, 178, 317, 289] | [8.1, 55.6, 85.7, 90.3] | Are you free today? |
| 11 | pop_it | S / paint | [34, 177, 336, 272] | [9.2, 55.3, 90.8, 85.0] | Pop it! Pop it! |
| 12 | congrats | R / ticket | [193, 48, 329, 246] | [52.2, 15.0, 88.9, 76.9] | Congrats! So proud of you |
| 13 | sad | L / card | [31, 38, 162, 239] | [8.4, 11.9, 43.8, 74.7] | That's so sad... |
| 14 | tea_time | R / card | [185, 38, 339, 256] | [50.0, 11.9, 91.6, 80.0] | Tea break? Let's talk |
| 15 | snack_time | L / note | [30, 36, 167, 258] | [8.1, 11.2, 45.1, 80.6] | Snack time! |
| 16 | happy_birthday | R / ticket | [183, 50, 330, 245] | [49.5, 15.6, 89.2, 76.6] | Happy Birthday, Mika! |
| 17 | merry_christmas | L / ticket | [42, 53, 190, 252] | [11.4, 16.6, 51.4, 78.8] | Merry Christmas! |
| 18 | happy_new_year | P / ticket | [42, 189, 325, 277] | [11.4, 59.1, 87.8, 86.6] | Happy New Year! 2027 |
| 19 | you_can_do_it | R / card | [215, 43, 340, 252] | [58.1, 13.4, 91.9, 78.8] | You can do it! Good luck |
| 20 | tired | L / note | [30, 36, 159, 240] | [8.1, 11.2, 43.0, 75.0] | So tired... going home |
| 21 | on_my_way | R / card | [209, 41, 339, 254] | [56.5, 12.8, 91.6, 79.4] | On my way! 5 min |
| 22 | told_you | L / canvas | [45, 51, 185, 243] | [12.2, 15.9, 50.0, 75.9] | Told you. |
| 23 | lets_parade | S / paint | [35, 178, 336, 272] | [9.5, 55.6, 90.8, 85.0] | Let's parade! |
| 24 | bye | R / cloud | [208, 41, 335, 252] | [56.2, 12.8, 90.5, 78.8] | Bye! See you tomorrow |

## Title (max 40 chars)
- EN: Plink the Paint Blob: Your Words
- JA: ペイントパレード プリンク メッセージスタンプ

## Description (max 160 chars)
- EN: Write your own words! Plink, the loud rainbow drum major of Paint Parade, shows your message on a card: hi, thanks, sorry, good night, birthday, New Year and more. 24 stickers.
- JA: 好きな言葉を入れられる！ペイントパレードのにぎやかな虹色ドラムメジャー「プリンク」が、あなたのメッセージをカードで見せます。あいさつ・お礼・おやすみ・誕生日・お正月など24種。

## Catch (JA, for posts)
- 文字が打てるプリンク、できました。「ありがとう」も「いま向かってる」も、プリンクがバトンで大きく見せます。

## Creator / copyright
- Creator name: Lanternfold Studio / Copyright: (c) Lanternfold Studio

## Price (PRICING.md logic)
- Suggested: 250 JPY (verify the message-sticker tier in the uploader). The 40-sticker static Plink set stays the 120 JPY door item; this is the "use it every day" upgrade for people who already like Plink, same tier as the animated set and the Ranta message set. No permanent cuts; join LINE sales events.

## Tags / keywords
paint, rainbow, blob, parade, cute, message, custom text, your words, greeting, thanks, sorry, good night, birthday, New Year, Christmas, Plink, Paint Parade, メッセージ, 文字入れ, 虹色, パレード, プリンク, かわいい, あいさつ, ありがとう, おやすみ, 誕生日

## Canon check
Plink only from the canonical cairo geometry (goods/line/plink/make_stickers.plink = paintparade plinkDraw: drip body, rainbow gradient, ink #3a2340, drum hat + pixel plume, paintbrush baton in the right hand); loud/cheerful moods + the canon deadpan/smug side (10 peek glance, 20 tired flat, 22 "Told you." smirk); "Pop it!" + parade notes on the paint-drip cards; never the Grey; no text in any image.
