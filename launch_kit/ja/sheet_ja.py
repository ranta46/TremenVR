"""X7 check sheet: one card per finished product with its cover/thumbnail + JA title + catch (as a store would show them).
Run: python3 launch_kit/ja/sheet_ja.py -> launch_kit/ja/contact_sheet_ja.jpg"""
import pathlib, re, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "launch_kit" / "ja"))
import ja_books, ja_goods
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
ft, fc, fs = ImageFont.truetype(F, 26), ImageFont.truetype(FR, 19), ImageFont.truetype(FR, 16)
cards = []
for bid, d in ja_books.B.items():
    cards.append((ROOT / f"books/{bid}/dist/itch_630x500.png", d["title"], d["catch"], f"本 {bid}  |  " + d["price"].split("／")[0].strip()))
for (kind, ip), d in ja_goods.J.items():
    t = (ROOT / f"goods/{kind}/{ip}/STORE.md").read_text()
    title = re.search(r"## Title(?s:.*?)\n- JA: (.*)", t).group(1)
    img = {"line": f"goods/line/{ip}/main.png", "pod": f"goods/pod/{ip}/acrylic_stand_art.png", "digital": f"goods/digital/{ip}/check_{ip}.jpg"}[kind]
    lab = {"line": "LINEスタンプ 120円", "pod": "グッズ SUZURI / BOOTH", "digital": "壁紙＋アイコン BOOTH 300円"}[kind]
    cards.append((ROOT / img, title, d["catch"], lab))
NOSTART = "。、，．）」』！？ー・"
def wrap_ja(text, font, width):
    """pixel-width wrap with kinsoku: a line never starts with closing punctuation."""
    lines, cur = [], ""
    for ch in text:
        if dr.textlength(cur + ch, font=font) > width and cur:
            if ch in NOSTART: cur += ch; continue
            lines.append(cur); cur = ch
        else: cur += ch
    return lines + ([cur] if cur else [])
W, CH, COLS = 820, 300, 3
rows = (len(cards) + COLS - 1) // COLS
sheet = Image.new("RGB", (W * COLS, CH * rows + 70), (246, 242, 234))
dr = ImageDraw.Draw(sheet)
dr.text((24, 18), "X7 日本語ストアテキスト チェックシート（本8 + LINE3 + グッズ3 + 壁紙3）", font=ft, fill=(40, 40, 50))
for i, (img, title, catch, lab) in enumerate(cards):
    x, y = (i % COLS) * W, (i // COLS) * CH + 70
    dr.rounded_rectangle((x + 10, y + 8, x + W - 10, y + CH - 8), 14, fill="white", outline=(210, 205, 195))
    im = Image.open(img).convert("RGBA"); im.thumbnail((250, 250))
    bg = Image.new("RGBA", im.size, (235, 232, 226, 255)); bg.alpha_composite(im)
    sheet.paste(bg.convert("RGB"), (x + 24, y + (CH - im.size[1]) // 2))
    tx = x + 290
    f2 = ft
    while dr.textlength(title, font=f2) > W - 320: f2 = ImageFont.truetype(F, f2.size - 1)
    dr.text((tx, y + 22), title, font=f2, fill=(30, 30, 40))
    yy = y + 66
    for line in wrap_ja(catch, fc, W - 320)[:7]:
        dr.text((tx, yy), line, font=fc, fill=(60, 60, 70)); yy += 27
    lab = lab.split("（")[0]
    dr.text((tx, y + CH - 40), lab, font=fs, fill=(150, 90, 40))
out = ROOT / "launch_kit/ja/contact_sheet_ja.jpg"
sheet.save(out, quality=88); print(out, sheet.size)
