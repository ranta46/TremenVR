"""X26 goods social kit - post specs + captions (data only; build.py renders, qa.py checks).
Each post = one finished goods product (or a New Year greeting) for one IP lane.
Image words: simple English only (kind pill, IP name, one fact line). Captions: EN + JA, links carry ?s=goods-<id>.
"""
IPS = ["ranta", "plink", "gloamrun"]
IPNAME = {"ranta": "Ranta", "plink": "Plink", "gloamrun": "Rook & the Hush"}
IPJA = {"ranta": "ランタ", "plink": "プリンク", "gloamrun": "ルークとハッシュ"}
TAG = {"ranta": "#ranta #cozy", "plink": "#plink #cute", "gloamrun": "#gloamrun #rookandthehush"}
TAGJA = {"ranta": "#ランタ #ほっこり", "plink": "#プリンク #かわいい", "gloamrun": "#ルークとハッシュ #Gloamrun"}
HOOK = {   # one line of character voice per IP (CANON tone), used by some captions
    "ranta": ("A tiny lantern who shares his light.", "ちいさな灯りをわけてくれる、ちいさなランタン。"),
    "plink": ("A paint blob who never says no to a parade.", "パレードには ぜったい ことわらない、ペンキのプリンク。"),
    "gloamrun": ("Rook keeps the last train running. Shh - the Hush is listening.", "ルークは最終列車の車掌。しーっ、ハッシュが聞いてるよ。"),
}

# kind -> product dir, image words, store, price note, caption templates ({ip}, {ipja}, {n}, {link}, {hook}, {hookja})
KINDS = {
 "newyear": dict(dir=None, pill="HAPPY NEW YEAR", fact="2027", store="socials", price="free post",
    en="Happy New Year 2027! {hook} Thank you for spending this year with {ip}. {link} {tag} #happynewyear #newyear2027",
    ja="あけましておめでとうございます！ {hookja} 2027年も{ipja}をよろしくお願いします。 {link} {tagja} #あけおめ #謹賀新年 #2027年",
    q=("What is your wish for 2027?", "2027年のねがいごとは？")),
 "line": dict(dir="line", pill="LINE STICKERS", fact="40 stickers", store="LINE STORE", price="120 JPY",
    en="{ip} LINE stickers are here: 40 stickers with simple English words. {hook} {link} {tag} #LINEstickers",
    ja="{ipja}のLINEスタンプができました。かんたん英語つきの40種。 {hookja} {link} {tagja} #LINEスタンプ",
    q=("Which one would you send first?", "さいしょに送るなら どれ？")),
 "line_emoji": dict(dir="line_emoji", pill="LINE EMOJI", fact="40 emoji", store="LINE STORE", price="120 JPY",
    en="Put {ip} inside every message: 40 LINE emoji, no words needed. {link} {tag} #LINEemoji",
    ja="{ipja}を、メッセージの中に。ことばいらずのLINE絵文字40種。 {link} {tagja} #LINE絵文字",
    q=None),
 "line_emoji_anim": dict(dir="line_emoji_anim", pill="ANIMATED EMOJI", fact="{n} moving emoji", store="LINE STORE", price="~250 JPY",
    en="{ip} moves now: {n} animated LINE emoji. (Video: post preview.gif.) {link} {tag} #LINEemoji #animated",
    ja="{ipja}が うごく！アニメーション絵文字{n}種。（動画は preview.gif を投稿） {link} {tagja} #LINE絵文字 #アニメーション絵文字",
    q=None),
 "line_anim": dict(dir="line_anim", pill="ANIMATED STICKERS", fact="24 moving stickers", store="LINE STORE", price="250 JPY",
    en="Big, moving {ip} stickers: 24 animated LINE stickers with simple English. (Video: post preview.gif.) {link} {tag} #LINEstickers #animated",
    ja="大きく うごく{ipja}。かんたん英語つきアニメーションスタンプ24種。（動画は preview.gif を投稿） {link} {tagja} #LINEスタンプ #動くスタンプ",
    q=("Which loop is your favourite?", "いちばん好きな うごきは？")),
 "pod": dict(dir="pod", pill="T-SHIRTS + STICKERS", fact="shirts | stickers | acrylic stand", store="SUZURI / BOOTH", price="SUZURI base + margin",
    en="Wear {ip}: T-shirts, die-cut stickers and an acrylic stand, printed when you order. {link} {tag} #tshirt #stickers #acrylicstand",
    ja="{ipja}グッズ：Tシャツ、ダイカットステッカー、アクリルスタンド。注文ごとに印刷します。 {link} {tagja} #SUZURI #Tシャツ #アクスタ",
    q=None),
 "digital": dict(dir="digital", pill="WALLPAPERS + ICONS", fact="phone | desktop | 13 app icons", store="itch.io / BOOTH", price="300 JPY / free+",
    en="Make your phone a little {ip} world: wallpapers for iPhone, Android and desktop + 13 app icons. {link} {tag} #wallpaper #homescreen",
    ja="スマホを{ipja}の世界に。iPhone・Android・PCの壁紙 + アプリアイコン13種。 {link} {tagja} #壁紙 #ホーム画面 #アイコン",
    q=("Lock screen or home screen?", "ロック画面派？ホーム画面派？")),
 "emotes": dict(dir="emotes", pill="DISCORD + TWITCH", fact="emoji | stickers | sub badges", store="itch.io / BOOTH", price="500 JPY / free+",
    en="{ip} for your server and stream: Discord emoji + stickers, Twitch emotes + sub badges. {link} {tag} #discordemoji #twitchemotes",
    ja="サーバーと配信に{ipja}を。Discord絵文字・スタンプ、Twitchエモート・サブバッジ。 {link} {tagja} #Discord絵文字 #Twitchエモート",
    q=None),
 "cards": dict(dir="cards", pill="PRINTABLE CARDS", fact="postcards | cards | gift tags", store="itch.io / BOOTH", price="400 JPY",
    en="Print {ip} at home: 8 postcards, 8 greeting cards and 12 gift tags (A4 + Letter). {link} {tag} #printable #greetingcards",
    ja="おうちで印刷できる{ipja}カード：ポストカード8種・グリーティングカード8種・ギフトタグ12種（A4/レター）。 {link} {tagja} #印刷できる #ポストカード",
    q=None),
 "calendar": dict(dir="calendar", pill="2027 CALENDAR", fact="print + phone + desktop", store="itch.io / BOOTH", price="400 JPY",
    en="A year with {ip}: printable 2027 calendar (A4 + Letter, Sun/Mon start) + 12 monthly wallpapers. {link} {tag} #calendar2027 #printable",
    ja="{ipja}と すごす1年。印刷できる2027年カレンダー（A4/レター・日曜/月曜はじまり）+ 毎月の壁紙12枚。 {link} {tagja} #2027年カレンダー #カレンダー",
    q=("Which month do you like best?", "何月の絵が好き？")),
}
# posting order per IP lane (day 1 = New Year post on 2027-01-01; the rest = days after the product is live)
LANE = ["newyear", "line", "line_emoji", "digital", "cards", "calendar", "pod", "line_anim", "line_emoji_anim", "emotes"]
ANIM_N = {"ranta": 24, "plink": 24, "gloamrun": 27}

def post_id(ip, kind): return f"{kind}-{ip}"
