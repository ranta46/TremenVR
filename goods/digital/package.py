"""Build the store downloads (X4): one zip per IP + a 3-IP bundle, each with a bilingual how-to/licence text.
Usage: python3 package.py   (after the three make_digital.py runs)   -> dist/*.zip
"""
import os, glob, json, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, "dist")
NAMES = {"ranta": "Ranta the Little Lantern", "plink": "Plink! Paint Parade", "gloamrun": "Gloamrun: Rook and the Hush"}
VERSION = json.load(open(os.path.join(HERE, "product.json")))["version"]

HOWTO = """{name} - Wallpaper + Icon Pack (v{ver})
Lanternfold Studio

WHAT IS INSIDE
- wallpapers/  iPhone 1170x2532 (3), Android 1080x2400 (3), story 1080x1920 (1), desktop 1920x1080 (2)
- icons/       13 app icons 1024x1024 + 1 avatar (phone, messages, camera, photos, music, mail, browser, maps,
               clock, weather, notes, settings, games)

HOW TO USE THE ICONS
- iPhone: Shortcuts app > + > Add Action > "Open App" > choose the app > Share > Add to Home Screen >
  tap the icon > Choose Photo > pick the icon. (Hide the original app in the App Library if you like.)
- Android: use a launcher that supports custom icons (for example Nova Launcher): long-press an app > Edit > tap the icon.
- The avatar works as a profile picture.

UPDATES
This pack is an updatable product: when a new edition comes out, download it again from the store page (free for buyers).

LICENCE (personal use)
You may use these images on your own devices and as your own profile picture.
Please do not resell, re-upload, or use them in other products. (c) Lanternfold Studio. Original characters.

-----
{name} 壁紙＋アイコンパック（v{ver}）
Lanternfold Studio

中身
- wallpapers/  iPhone 1170x2532（3枚）、Android 1080x2400（3枚）、ストーリー 1080x1920（1枚）、PC 1920x1080（2枚）
- icons/       アプリアイコン 1024x1024 を13種＋アバター1種

アイコンの使い方
- iPhone：ショートカットApp > ＋ > アクションを追加 >「Appを開く」> アプリを選ぶ > 共有 > ホーム画面に追加 >
  アイコンをタップ > 写真を選択 > アイコン画像を選ぶ。
- Android：カスタムアイコン対応のランチャー（例：Nova Launcher）でアプリを長押し > 編集 > アイコンをタップ。
- アバターはSNSのプロフィール画像にどうぞ。

アップデート
このパックはアップデート対応です。新しい版が出たら、購入ページから無料で再ダウンロードできます。

ご利用について（個人利用）
ご自身の端末の壁紙・アイコン、ご自身のプロフィール画像としてお使いいただけます。
再配布・再販売・他の商品への利用はご遠慮ください。(c) Lanternfold Studio オリジナルキャラクター。
"""

def add_ip(z, ip, prefix=""):
    for f in sorted(glob.glob(os.path.join(HERE, ip, "wallpapers", "*.png")) + glob.glob(os.path.join(HERE, ip, "icons", "*.png"))):
        z.write(f, prefix + os.path.relpath(f, os.path.join(HERE, ip)))
    z.writestr(prefix + "README_how_to_use.txt", HOWTO.format(name=NAMES[ip], ver=VERSION))

if __name__ == "__main__":
    os.makedirs(DIST, exist_ok=True)
    for ip in NAMES:
        p = os.path.join(DIST, f"{ip}_wallpaper_icon_pack_v{VERSION}.zip")
        with zipfile.ZipFile(p, "w", zipfile.ZIP_STORED) as z: add_ip(z, ip)
        print(p, os.path.getsize(p) // 1024, "KB")
    p = os.path.join(DIST, f"lanternfold_3_pack_bundle_v{VERSION}.zip")
    with zipfile.ZipFile(p, "w", zipfile.ZIP_STORED) as z:
        for ip in NAMES: add_ip(z, ip, prefix=ip + "/")
    print(p, os.path.getsize(p) // 1024, "KB")
