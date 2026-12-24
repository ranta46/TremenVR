"""X27 goods promo shorts - specs + captions (data only; build.py renders, qa.py checks, docs.py writes the posting sheet).
Per IP 3 vertical shorts (9:16 1080x1920, Reels / YouTube Shorts / TikTok):
  stickers = LINE animated stickers in a chat (the product's own APNG loops) -> sticker grid -> end card
  emoji    = LINE animated emoji inline in chat bubbles -> emoji grid -> end card
  shop     = every goods product of the IP (X26 story posts) in one quick montage -> end card
Rules (data from our own clips, paintparade/marketing/cut.py notes 12-16..12-18): IG viewers watch ~3-4 s, so the IP name,
product and "link in bio" are on screen from frame 1 (persistent header + footer); 10-14 s total; last frame = first frame
idea (main sticker) so the loop is seamless. Image words: simple English only. Captions: EN + JA.
"""
IPS = ["ranta", "plink", "gloamrun"]
IPNAME = {"ranta": "Ranta", "plink": "Plink", "gloamrun": "Rook & the Hush"}
IPJA = {"ranta": "ランタ", "plink": "プリンク", "gloamrun": "ルークとハッシュ"}

# chat scripts: (friend text, sticker name) ; gloamrun ends with a wordless Hush peek "sent" from the left (canon: the Hush never speaks)
STICKER_CHAT = {
    "ranta": [("I made cocoa for you.", "thanks"), ("It's snowing!", "cold"), ("Movie night?", "go")],
    "plink": [("Want to paint today?", "yay"), ("I passed my test!", "party"), ("Parade at 5?", "parade")],
    "gloamrun": [("Is this the last train?", "smile"), ("Is the Hush near?", "nervous_key"), ("We're home!", "yay"),
                 (None, "hush_peek")],
}
STICKER_MAIN = {"ranta": "hi", "plink": "pop_it", "gloamrun": "hi"}        # = the set's main image (main.png word)
# grid picks (9) - never the ONE pointing Hush (#023) in promos
STICKER_GRID = {
    "ranta": ["hi", "love", "wow", "glow", "thanks", "jump", "for_you", "good_night", "with_hoshi"],
    "plink": ["hi", "yay", "smug", "on_fire", "pop_it", "party", "dizzy", "parade", "wink"],
    "gloamrun": ["hi", "smile", "wow", "shh", "lights_on", "nervous_key", "run", "this_way", "hush_peek"],
}
# emoji chat: side L/R, text with {emoji} tokens; a message of emoji only is shown big (as chat apps do)
EMOJI_CHAT = {
    "ranta": [("L", "Morning! {hi}"), ("R", "So sleepy {sleepy}"), ("L", "Cocoa? {for_you}"), ("R", "{love}{yay}{glow}")],
    "plink": [("L", "Paint day! {hi}"), ("R", "Yes! {on_fire}"), ("L", "I spilled the blue {cry}"), ("R", "{haha}{pop_it}{party}")],
    "gloamrun": [("L", "On the train? {question}"), ("R", "Lights on {lights_on}"), ("L", "Hush near?? {shock}"), ("R", "{shh}{honest_key}{train}")],
}
EMOJI_HOOK = {"ranta": ["hi", "love", "glow"], "plink": ["hi", "yay", "pop_it"], "gloamrun": ["hi", "lights_on", "train"]}
EMOJI_GRID_SKIP = {"gloamrun": ["hush_point"]}
# shop montage order (X26 story images) - newyear is a greeting, not a product
SHOP = ["line", "line_anim", "line_emoji", "line_emoji_anim", "emotes", "digital", "cards", "calendar", "pod"]

KINDS = {
    "stickers": dict(pill="ANIMATED STICKERS", fact="24 moving stickers", store="LINE STORE", product="line_anim",
        en="{ip} stickers that move: 24 animated LINE stickers with simple English. {hook} {link} {tag} #LINEstickers #animatedstickers",
        ja="{ipja}が うごく！かんたん英語つきアニメーションスタンプ24種。 {hookja} {link} {tagja} #LINEスタンプ #動くスタンプ"),
    "emoji": dict(pill="ANIMATED EMOJI", fact="{n} moving emoji", store="LINE STORE", product="line_emoji_anim",
        en="Put a moving {ip} inside your messages: {n} animated LINE emoji, no words needed. {link} {tag} #LINEemoji #animated",
        ja="メッセージの中で{ipja}が うごく。アニメーション絵文字{n}種。 {link} {tagja} #LINE絵文字 #アニメーション絵文字"),
    "shop": dict(pill="GOODS SHOP", fact="9 kinds of goods", store="LINE / itch.io / BOOTH / SUZURI", product=None,
        en="Everything {ip} in 14 seconds: stickers, emoji, Discord emotes, wallpapers, cards, a 2027 calendar and T-shirts. {hook} {link} {tag} #merch #stickers",
        ja="{ipja}グッズ、14秒で全部みせます：スタンプ・絵文字・Discord絵文字・壁紙・カード・2027年カレンダー・Tシャツ。 {hookja} {link} {tagja} #グッズ #LINEスタンプ"),
}
ORDER = ["stickers", "emoji", "shop"]
ANIM_N = {"ranta": 24, "plink": 24, "gloamrun": 27}
END_LINE = {"ranta": "Glow on.", "plink": "Let's parade!", "gloamrun": "...Don't move."}   # CANON end lines (Ranta end card, Plink board start, Rook signature)
TAG = {"ranta": "#ranta #cozy", "plink": "#plink #cute", "gloamrun": "#gloamrun #rookandthehush"}
TAGJA = {"ranta": "#ランタ #ほっこり", "plink": "#プリンク #かわいい", "gloamrun": "#ルークとハッシュ #Gloamrun"}
HOOK = {
    "ranta": ("A tiny lantern who shares his light.", "ちいさな灯りをわけてくれる、ちいさなランタン。"),
    "plink": ("A paint blob who never says no to a parade.", "パレードには ぜったい ことわらない、ペンキのプリンク。"),
    "gloamrun": ("Rook keeps the last train running. Shh - the Hush is listening.", "ルークは最終列車の車掌。しーっ、ハッシュが聞いてるよ。"),
}
def short_id(ip, kind): return f"short-{kind}-{ip}"
