"""X7: Japanese store-text pass for goods (LINE / POD / digital). Applies to goods/<kind>/<ip>/STORE.md AND its
launch_kit copies (copies keep their own rewritten paths, so we edit in place instead of copying).
Run: python3 launch_kit/ja/ja_goods.py (idempotent)."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
H = "## 日本語ストアテキスト（X7 仕上げ）"
COPIES = {"line": ["line/{ip}_STORE.md"], "pod": ["suzuri/{ip}_POD_STORE.md", "booth/{ip}_POD_STORE.md"],
          "digital": ["itch/{ip}_DIGITAL_STORE.md", "booth/{ip}_DIGITAL_STORE.md"]}
# canon names: ルーク (Rook), ハッシュ (the Hush), ロングバック (the Long Back), ケスムーア, ホシ, プリンク = 虹色のペンキのかたまり
FIX = {
 ("pod", "gloamrun"): [("- JA: Gloamrun（ゴーラムラン）ルックとハッシュ「Shh.」", "- JA: ゴーラムラン ルークとハッシュ「Shh.」"),
   ("- JA: 夜が終わらない土地 Gloamrun。勇敢なぜんまい仕掛けの車掌ルックは、明かりから明かりへ最後の列車を走らせる。そして Hush がついてくる。Shh.",
    "- JA: 夜が終わらない土地、ゴーラムラン。勇敢なぜんまい仕掛けのカラスの車掌ルークは、明かりから明かりへ最後の列車を走らせる。そのあとを、夜の巨人ハッシュがついてくる。Shh.")],
 ("digital", "gloamrun"): [("ゴーラムラン 壁紙＋アイコンパック ― Rookとthe Hush", "ゴーラムラン 壁紙＋アイコンパック ― ルークとハッシュ"),
   ("立ち上がる the Hush", "立ち上がるハッシュ"), ("カラスの車掌 Rook", "カラスの車掌ルーク"), ("空クジラ the Long Back", "空クジラのロングバック")],
 ("pod", "plink"): [("虹色のペンキのしずく「プリンク」", "虹色のペンキのかたまり「プリンク」")],
 ("digital", "plink"): [("虹色のペイントのかたまり「プリンク」", "虹色のペンキのかたまり「プリンク」")],
}
NAME = {"ranta": "ランタ", "plink": "プリンク", "gloamrun": "ゴーラムラン"}
J = {
 ("line", "ranta"): dict(catch="しゃべれないランタが、灯りとしぐさで気持ちを伝えるスタンプ。毎日のあいさつに、ちいさなあかりを。",
   items=None, price="120円（LINEスタンプの最低価格＝入口の商品）。続編（動くランタ）は 250円。恒常的な値下げはせず、LINE のセールで。",
   sns="ランタのLINEスタンプができました。おはよう・ありがとう・おやすみ、全部ちいさなあかりつき。#ランタ #LINEスタンプ"),
 ("line", "plink"): dict(catch="リアクションが全部大きい、虹色のペンキのかたまりプリンク。トークがにぎやかになる40種。",
   items=None, price="120円（入口の商品）。続編は 250円。恒常的な値下げはせず、LINE のセールで。",
   sns="プリンクのLINEスタンプ、リアクション大きめの40種です。YES! も NO NO NO! も全力。#プリンク #LINEスタンプ"),
 ("line", "gloamrun"): dict(catch="最後の列車の車掌ルークと、決して話さない夜の巨人ハッシュ。ちょっとこわくて、かわいい40種。ダークモードでも見やすい白フチつき。",
   items=None, price="120円（入口の商品）。続編（動くルーク、ナイト2）は 250円。恒常的な値下げはせず、LINE のセールで。",
   sns="ゴーラムランのLINEスタンプ。車掌ルークの All aboard! から、ハッシュの「しーっ」まで40種。#ゴーラムラン #LINEスタンプ"),
 ("pod", "ranta"): dict(catch="ちいさなランタンのランタを、着て・貼って・飾って。Tシャツのどこかに紙ちょうちんがかくれています。",
   items=[("Tシャツ（淡色 / 濃色）", "ランタ Tシャツ「Glow on.」", "SUZURI", "ベース価格＋700円"),
          ("ステッカー（12種・単品）", "ランタ ダイカットステッカー", "SUZURI", "ベース価格＋100円（入口の商品）"),
          ("ステッカーシート A5", "ランタ ステッカーシート", "BOOTH（pixivFACTORY）", "ベース価格＋300円"),
          ("アクリルスタンド", "ランタとホシ アクリルスタンド", "BOOTH（pixivFACTORY）/ SUZURI", "ベース価格＋500円")],
   price=None, sns="ランタのグッズができました。Tシャツ、ステッカー、アクスタ。今日も Glow on. #ランタ #オリジナルキャラクター #SUZURI"),
 ("pod", "plink"): dict(catch="ペイントパレードの隊長プリンクが、にぎやかにあなたの毎日へ。どの色にも出番がある。Pop it!",
   items=[("Tシャツ（淡色 / 濃色）", "プリンク Tシャツ「Pop it!」", "SUZURI", "ベース価格＋700円"),
          ("ステッカー（12種・単品）", "プリンク ダイカットステッカー", "SUZURI", "ベース価格＋100円（入口の商品）"),
          ("ステッカーシート A5", "プリンク ステッカーシート", "BOOTH（pixivFACTORY）", "ベース価格＋300円"),
          ("アクリルスタンド", "プリンク アクリルスタンド", "BOOTH（pixivFACTORY）/ SUZURI", "ベース価格＋500円")],
   price=None, sns="プリンクのグッズができました。Tシャツ・ステッカー・アクスタで Pop it! #プリンク #ゲームキャラ #SUZURI"),
 ("pod", "gloamrun"): dict(catch="明かりがまたたいた時だけ動く巨人ハッシュと、車掌ルーク。濃色Tシャツは短編アニメのポスターそのままの構図です。",
   items=[("Tシャツ 濃色（ハッシュ＋ルーク）", "ゴーラムラン Tシャツ「Shh.」（ブラック）", "SUZURI", "ベース価格＋800円"),
          ("Tシャツ 淡色（ルーク）", "ゴーラムラン 車掌ルーク Tシャツ「Shh.」", "SUZURI", "ベース価格＋700円"),
          ("ステッカー（12種・単品）", "ゴーラムラン ダイカットステッカー", "SUZURI", "ベース価格＋100円（入口の商品）"),
          ("ステッカーシート A5", "ゴーラムラン ステッカーシート", "BOOTH（pixivFACTORY）", "ベース価格＋300円"),
          ("アクリルスタンド", "車掌ルーク アクリルスタンド", "BOOTH（pixivFACTORY）/ SUZURI", "ベース価格＋500円")],
   price=None, sns="ゴーラムランのグッズ。濃色Tシャツはハッシュがルークの後ろに立つ、あの構図です。Shh. #ゴーラムラン #SUZURI"),
 ("digital", "ranta"): dict(catch="スマホとPCに、ランタのちいさなあかりを。夜の屋上の壁紙6枚＋アイコン13種＋アバター。",
   items=None, price="BOOTH 300円 ／ 3作品セット 700円（ダウンロード商品）。itch.io は無料＋おすすめ $2。個人利用のみ（README にJA/ENの使い方つき）。",
   sns="ランタの壁紙＆アイコンパック。ホーム画面を夜の屋上に。#ランタ #スマホ壁紙 #アイコン"),
 ("digital", "plink"): dict(catch="ホーム画面がパレードに。虹色のプリンクと仲間たちの壁紙6枚＋アイコン13種＋アバター。",
   items=None, price="BOOTH 300円 ／ 3作品セット 700円（ダウンロード商品）。itch.io は最低 $1.99。個人利用のみ。",
   sns="プリンクの壁紙＆アイコンパック。ホーム画面をカラフルなパレードに。#プリンク #スマホ壁紙 #アイコン"),
 ("digital", "gloamrun"): dict(catch="夜には顔がある。ハッシュ、最後の列車、9年ぶりの朝。ゴーラムランの壁紙6枚＋真鍮色のアイコン13種＋アバター。",
   items=None, price="BOOTH 300円 ／ 3作品セット 700円（ダウンロード商品）。itch.io は最低 $1.99。個人利用のみ。",
   sns="ゴーラムランの壁紙＆アイコンパック。ロック画面のハッシュと、目を合わせないで。#ゴーラムラン #スマホ壁紙"),
}

def section(kind, ip, d):
    s = f"{H}\n- キャッチ: {d['catch']}\n"
    if d["items"]:
        s += "\n| 商品 | 日本語の商品名 | ショップ | 価格（クリエイター利益） |\n|---|---|---|---|\n"
        s += "".join(f"| {a} | {b} | {c} | {e} |\n" for a, b, c, e in d["items"])
        s += "- 説明文・タグは上の「JA」を共通で使う。商品名の後ろに「｜Lanternfold Studio」を付けてもよい。\n"
    if d["price"]:
        s += f"- 価格: {d['price']}\n"
    s += f"- SNS 投稿文（日本語）: {d['sns']}\n"
    return s

def apply(p, kind, ip):
    t = p.read_text()
    for a, b in FIX.get((kind, ip), []):
        if a in t: t = t.replace(a, b)
    t = re.sub(r"\n" + re.escape(H) + r".*?(?=\n## (?!#)|\Z)", "", t, flags=re.S).rstrip("\n") + "\n"
    t += "\n" + section(kind, ip, J[(kind, ip)])
    assert "ルック" not in t and "the Hush、" not in t, p
    if kind == "line":  # LINE limits: JA title <= 40, description <= 160
        ti = re.search(r"## Title(?s:.*?)\n- JA: (.*)", t).group(1); de = re.search(r"## Description(?s:.*?)\n- JA: (.*)", t).group(1)
        assert len(ti) <= 40 and len(de) <= 160, (p, len(ti), len(de))
    p.write_text(t)

if __name__ == "__main__":
    for (kind, ip) in J:
        paths = [ROOT / "goods" / kind / ip / "STORE.md"] + [ROOT / "launch_kit" / c.format(ip=ip) for c in COPIES[kind]]
        for p in paths: apply(p, kind, ip)
        print(kind, ip, "ok", len(paths))
