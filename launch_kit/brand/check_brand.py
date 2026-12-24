"""contact sheet for the brand kit: python3 launch_kit/brand/check_brand.py (run from anywhere)"""
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
def on(n, col):
    im = Image.open(n).convert('RGBA'); bg = Image.new('RGBA', im.size, col + (255,)); bg.alpha_composite(im); return bg.convert('RGB')
W = 1800; sheet = Image.new('RGB', (W, 1200), (236, 232, 224)); d = ImageDraw.Draw(sheet); ft = ImageFont.truetype('fonts/Fredoka-600.ttf', 22)
b = Image.open('lanternfold_banner_1920x480.png').convert('RGB').resize((1760, 440)); sheet.paste(b, (20, 20))
k = 1760 / 1920; x0 = 20 + (1920 - 1546) / 2 * k; d.rectangle((x0, 20 + 28 * k, x0 + 1546 * k, 20 + 452 * k), outline=(255, 80, 80), width=2)
d.text((24, 465), 'banner 1920x480 (red = 1546x423 centre safe area)', font=ft, fill=(40, 40, 40))
x = 20
for n, col, lab in (('lanternfold_icon_1024.png', (0, 0, 0), 'icon 1024'), ('lanternfold_mark_transparent_1024.png', (20, 20, 50), 'mark (transparent) on dark'),
                    ('lanternfold_mark_flat_1024.png', (250, 246, 236), 'mark flat on light')):
    sheet.paste(on(n, col).resize((300, 300)), (x, 500)); d.text((x, 805), lab, font=ft, fill=(40, 40, 40)); x += 320
ic = Image.open('lanternfold_icon_1024.png').convert('RGB')
for sz in (96, 48, 32):
    m = Image.new('L', (sz, sz), 0); ImageDraw.Draw(m).ellipse((0, 0, sz - 1, sz - 1), fill=255)
    sheet.paste(ic.resize((sz, sz), Image.LANCZOS), (x, 500), m); x += sz + 20
d.text((980, 600), 'circle crop 96 / 48 / 32 px', font=ft, fill=(40, 40, 40))
for i, (n, col) in enumerate((('lanternfold_logo_on_dark.png', (20, 20, 50)), ('lanternfold_logo_on_light.png', (250, 246, 236)))):
    im = on(n, col); im.thumbnail((860, 240)); sheet.paste(im, (20 + i * 880, 860)); d.text((20 + i * 880, 1110), n, font=ft, fill=(40, 40, 40))
sheet.save('contact_sheet_brand.jpg', quality=90); print('contact_sheet_brand.jpg')
