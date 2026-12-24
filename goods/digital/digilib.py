"""Shared helpers for the digital packs (X4): wallpapers + phone icon packs for Ranta, Plink, Gloamrun.
Everything is drawn at export time from each IP's canonical drawing code (2D, resolution independent), so any size
can be rebuilt: python3 <ip>/make_digital.py --preset draft|standard|max  (CONTENT_VERSIONING.md).

Sizes (standard):  phone 1170x2532 (iPhone 12-16 class; Android crops the sides)  desktop 1920x1080  story 1080x1920
max adds:          phone 1290x2796, desktop 2560x1440 + 3840x2160
icons:             1024x1024 square, full bleed, no transparency (iOS Shortcuts / Android launchers mask the corners)
Safe zones used for layout (and drawn on the check sheet):
  phone: lock-screen clock/date 8-27 % of height (keep empty), bottom 12 % (flashlight/camera + dock)
  story: top 14 % (profile bar), bottom 20 % (reply bar)
  desktop: taskbar/dock bottom 7 %, icon column left 12 %
  icon: keep glyph + character inside the central 80 % (squircle mask) - nothing important in the corners
"""
import math, os, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PRESETS = {
    "draft":    {"phone": [(585, 1266)], "desktop": [(960, 540)], "story": [(540, 960)], "icon": 256},
    "standard": {"phone": [(1170, 2532), (1080, 2400)], "desktop": [(1920, 1080)], "story": [(1080, 1920)], "icon": 1024},
    "max":      {"phone": [(1290, 2796), (1440, 3200)], "desktop": [(2560, 1440), (3840, 2160)],
                 "story": [(1440, 2560)], "icon": 1024},
}
# v1.1.0: standard adds the common Android size 1080x2400 (Pixel / Galaxy class, 20:9).
# draft + max write to masters/<preset>/<ip>/ (draft is git-ignored); standard writes the store files in <ip>/.
VERSION = "1.1.0"

def outdir(ip, preset):
    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, ip) if preset == "standard" else os.path.join(base, "masters", preset, ip)

def stable_seed(name, mod=97):
    """deterministic per-name seed (Python's hash() is randomised per process -> v1.0 icons changed on every build)"""
    return sum((i + 1) * ord(ch) for i, ch in enumerate(name)) % mod
FONT_BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"

def preset_from_argv(argv):
    p = "standard"
    if "--preset" in argv: p = argv[argv.index("--preset") + 1]
    assert p in PRESETS, p
    return p

# ------------------------------------------------------------------ painting helpers
def vgrad(w, h, stops):
    """vertical gradient, stops = [(t, (r,g,b)), ...]"""
    yy = np.linspace(0, 1, h)
    ts = [s[0] for s in stops]; cols = np.array([s[1] for s in stops], np.float32)
    col = np.stack([np.interp(yy, ts, cols[:, k]) for k in range(3)], 1)
    return Image.fromarray(np.repeat(col[:, None, :], w, axis=1).astype(np.uint8), "RGB").convert("RGBA")

def glow_img(radius, color, alpha):
    r = int(radius); s = 2 * r + 1
    yy, xx = np.mgrid[0:s, 0:s]
    d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / max(1, r)
    a = np.clip(1 - d, 0, 1) ** 2 * 255 * alpha
    g = np.zeros((s, s, 4), np.uint8); g[..., 0], g[..., 1], g[..., 2] = color; g[..., 3] = a.astype(np.uint8)
    return Image.fromarray(g, "RGBA")

def add_glow(dst, x, y, radius, color, alpha):
    if radius < 3 or alpha <= 0.01: return
    g = glow_img(radius, color, alpha); paste(dst, g, x - g.width / 2, y - g.height / 2)

def paste(dst, src, x, y):
    """alpha paste that clips at the borders"""
    x, y = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0 = max(0, x), max(0, y)
    w = min(src.width - sx0, dst.width - dx0); h = min(src.height - sy0, dst.height - dy0)
    if w <= 0 or h <= 0: return
    dst.alpha_composite(src.crop((sx0, sy0, sx0 + w, sy0 + h)), (dx0, dy0))

def stars(img, n, y0, y1, seed=11, smin=1.6, smax=4.4, col=(225, 228, 255), avoid=None):
    d = ImageDraw.Draw(img); r = random.Random(seed); W = img.width
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(y0, y1)
        if avoid and avoid[0] < x < avoid[2] and avoid[1] < y < avoid[3]: continue
        s = r.uniform(smin, smax); b = r.uniform(0.35, 1.0)
        d.ellipse((x - s, y - s, x + s, y + s), fill=col + (int(255 * b),))
        if s > smax * 0.8: add_glow(img, x, y, s * 6, col, 0.35)

def paper_lantern(img, x, yb, s):
    """LANTERNFOLD studio easter egg (canon 2026-12-07: one tiny folded-paper lantern hidden in every work of every IP)"""
    add_glow(img, x, yb - 16 * s, 24 * s, (255, 190, 100), 0.35)
    d = ImageDraw.Draw(img)
    q = lambda pts: [(x + a * s, yb - b * s) for a, b in pts]
    lit, shade, cap = (255, 190, 90), (205, 120, 45), (60, 48, 70)
    d.rectangle((x - 6 * s, yb - 3 * s, x + 6 * s, yb), fill=cap)
    for i, c in enumerate((shade, lit, shade, lit)):
        a0, a1 = -6 + i * 3, -6 + (i + 1) * 3; m0, m1 = -9 + i * 4.5, -9 + (i + 1) * 4.5
        d.polygon(q([(a0, 3), (a1, 3), (m1, 15), (m0, 15)]), fill=c)
        d.polygon(q([(m0, 15), (m1, 15), (a1, 27), (a0, 27)]), fill=(lit if c == shade else shade))
    d.rectangle((x - 6 * s, yb - 30 * s, x + 6 * s, yb - 27 * s), fill=cap)
    d.arc((x - 5 * s, yb - 37 * s, x + 5 * s, yb - 27 * s), 180, 360, fill=(240, 228, 200), width=max(2, int(s * .8)))

def vignette(img, power=0.55, col=(0, 0, 0)):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = (np.clip((d - 0.7) / 0.75, 0, 1) ** 1.6 * 255 * power).astype(np.uint8)
    v = np.zeros((h, w, 4), np.uint8); v[..., :3] = col; v[..., 3] = a
    img.alpha_composite(Image.fromarray(v, "RGBA"))

def fit(img, w, h):
    k = min(w / img.width, h / img.height)
    return img.convert("RGBa").resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS).convert("RGBA")

def trim(img):
    bb = img.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    return img.crop(bb)

def save_rgb(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert("RGB").save(path, optimize=True)

# ------------------------------------------------------------------ icon glyphs (cairo, unit box -1..1)
def _surface(n):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); return s, c

def _rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def _g_phone(c):
    """classic handset: earpiece upper-left, mouthpiece lower-right, the grip bulges to the lower left"""
    c.save(); c.scale(1.12, 1.12); c.translate(.09, -.09)
    cx, cy, R = .34, -.34, .86
    c.set_line_width(.3); c.new_path(); c.arc(cx, cy, R, math.radians(95), math.radians(175)); c.stroke()
    for ang in (90, 180):
        a = math.radians(ang); px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        c.save(); c.translate(px, py); c.rotate(a); _rr(c, -.2, -.25, .4, .5, .16); c.fill(); c.restore()
    c.restore()
def _g_message(c):
    c.save(); c.scale(1, .78); c.arc(0, -.08, .78, 0, 2 * math.pi); c.restore(); c.fill()
    c.move_to(-.48, .3); c.line_to(-.72, .78); c.line_to(-.08, .5); c.close_path(); c.fill()
def _g_camera(c):
    _rr(c, -.82, -.44, 1.64, 1.12, .2); c.fill()
    _rr(c, -.34, -.66, .68, .34, .1); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.arc(0, .1, .38, 0, 7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    c.arc(0, .1, .24, 0, 7); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.arc(.58, -.24, .07, 0, 7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
def _g_music(c):
    c.set_line_width(.14)
    c.move_to(-.28, .5); c.line_to(-.28, -.62); c.line_to(.56, -.82); c.line_to(.56, .32); c.stroke()
    c.move_to(-.28, -.62); c.line_to(.56, -.82); c.line_to(.56, -.56); c.line_to(-.28, -.36); c.close_path(); c.fill()
    for x, y in ((-.5, .56), (.34, .38)):
        c.save(); c.translate(x, y); c.rotate(-.35); c.scale(1.25, .9); c.arc(0, 0, .22, 0, 7); c.restore(); c.fill()
def _g_mail(c):
    _rr(c, -.84, -.56, 1.68, 1.12, .14); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.set_line_width(.12)
    c.move_to(-.7, -.42); c.line_to(0, .12); c.line_to(.7, -.42); c.stroke(); c.set_operator(cairo.OPERATOR_OVER)
def _g_photos(c):
    _rr(c, -.84, -.66, 1.68, 1.32, .18); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); _rr(c, -.7, -.52, 1.4, 1.04, .08); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    c.arc(.32, -.22, .14, 0, 7); c.fill()
    c.move_to(-.7, .52); c.line_to(-.28, -.06); c.line_to(.06, .3); c.line_to(.3, .08); c.line_to(.7, .52); c.close_path(); c.fill()
def _g_settings(c):
    n = 8; c.new_path()
    for i in range(n * 4):
        a = i / (n * 4) * 2 * math.pi; r = .84 if (i % 4) in (1, 2) else .62
        c.line_to(r * math.cos(a + math.pi / (n * 4)), r * math.sin(a + math.pi / (n * 4)))
    c.close_path(); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.arc(0, 0, .28, 0, 7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
def _g_browser(c):
    c.set_line_width(.12); c.arc(0, 0, .8, 0, 7); c.stroke()
    c.save(); c.scale(.38, 1); c.arc(0, 0, .8, 0, 7); c.restore(); c.stroke()
    c.move_to(0, -.8); c.line_to(0, .8); c.stroke()
    for y in (-.36, .36):
        hw = math.sqrt(.8 ** 2 - y ** 2); c.move_to(-hw, y); c.line_to(hw, y); c.stroke()
    c.move_to(-.8, 0); c.line_to(.8, 0); c.stroke()
def _g_clock(c):
    c.set_line_width(.13); c.arc(0, 0, .8, 0, 7); c.stroke()
    for i in range(12):
        a = i / 12 * 2 * math.pi; r0 = .58 if i % 3 == 0 else .64
        c.set_line_width(.09 if i % 3 == 0 else .05); c.move_to(r0 * math.cos(a), r0 * math.sin(a)); c.line_to(.7 * math.cos(a), .7 * math.sin(a)); c.stroke()
    c.set_line_width(.12); c.move_to(0, 0); c.line_to(0, -.46); c.stroke(); c.move_to(0, 0); c.line_to(.32, .14); c.stroke()
    c.arc(0, 0, .08, 0, 7); c.fill()
def _g_maps(c):
    c.new_path(); c.arc(0, -.28, .5, math.pi * .85, math.pi * 2.15)
    c.line_to(0, .86); c.close_path(); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.arc(0, -.28, .2, 0, 7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
def _g_notes(c):
    _rr(c, -.66, -.8, 1.32, 1.6, .14); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.set_line_width(.1)
    for y in (-.36, -.06, .24, .52): c.move_to(-.42, y); c.line_to(.42 if y < .5 else .1, y); c.stroke()
    c.set_operator(cairo.OPERATOR_OVER)
def _g_weather(c):
    c.arc(-.22, -.26, .36, 0, 7); c.fill()
    c.set_line_width(.08)
    for i in range(8):
        a = i / 8 * 2 * math.pi; c.move_to(-.22 + .48 * math.cos(a), -.26 + .48 * math.sin(a)); c.line_to(-.22 + .6 * math.cos(a), -.26 + .6 * math.sin(a)); c.stroke()
    c.set_operator(cairo.OPERATOR_CLEAR)
    for x, y, r in ((.1, .3, .4), (.5, .4, .32), (-.3, .44, .3)): c.arc(x, y, r + .1, 0, 7); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    for x, y, r in ((.1, .3, .4), (.5, .4, .32), (-.3, .44, .3)): c.arc(x, y, r, 0, 7); c.fill()
    c.rectangle(-.3, .44, .8, .3); c.fill()
def _g_game(c):
    _rr(c, -.86, -.4, 1.72, .9, .45); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR)
    c.rectangle(-.58, -.05, .34, .1); c.fill(); c.rectangle(-.46, -.17, .1, .34); c.fill()
    for x, y in ((.36, -.1), (.56, .1)): c.arc(x, y, .085, 0, 7); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)

GLYPHS = {"phone": _g_phone, "messages": _g_message, "camera": _g_camera, "music": _g_music, "mail": _g_mail,
          "photos": _g_photos, "settings": _g_settings, "browser": _g_browser, "clock": _g_clock, "maps": _g_maps,
          "notes": _g_notes, "weather": _g_weather, "games": _g_game}
ICONS = ["phone", "messages", "camera", "photos", "music", "mail", "browser", "maps", "clock", "weather", "notes", "settings", "games"]

def glyph(name, size, col, outline=None, ow=0.0, shadow=None):
    """glyph as RGBA (size x size). outline: ink keyline colour (0-1 rgb) of relative width ow."""
    n = size * 2
    s, c = _surface(n); c.translate(n / 2, n / 2); c.scale(n / 2 * .92, n / 2 * .92)
    c.push_group(); c.set_source_rgb(*col); GLYPHS[name](c); pat = c.pop_group()
    if outline:
        # keyline: dilate the glyph mask in PIL afterwards
        pass
    c.set_source(pat); c.paint()
    im = Image.frombuffer("RGBA", (n, n), bytes(s.get_data()), "raw", "BGRa", 0, 1).copy()
    if outline:
        a = im.getchannel("A")
        k = max(3, int(n * ow)) | 1
        grown = a.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(1.2))
        base = Image.new("RGBA", im.size, tuple(int(v * 255) for v in outline) + (0,)); base.putalpha(grown)
        base.alpha_composite(im); im = base
    if shadow:
        a = im.getchannel("A").filter(ImageFilter.GaussianBlur(n * .02))
        sh = Image.new("RGBA", im.size, shadow[:3] + (0,)); sh.putalpha(a.point(lambda v: int(v * shadow[3])))
        out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(sh, (0, int(n * .02))); out.alpha_composite(im); im = out
    return im.resize((size, size), Image.LANCZOS)

def squircle_mask(n, r=0.2237):
    """iOS-like rounded square for previews only (the files stay full-bleed squares)"""
    m = Image.new("L", (n * 2, n * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, n * 2 - 1, n * 2 - 1), int(n * 2 * r), fill=255)
    return m.resize((n, n), Image.LANCZOS)

# ------------------------------------------------------------------ check / contact sheets
def label(img, txt, size=28, col=(235, 235, 245), xy=(14, 8)):
    ImageDraw.Draw(img).text(xy, txt, font=ImageFont.truetype(FONT_BLACK, size, index=0), fill=col)
    return img

def safe_overlay(img, kind):
    """draws the UI zones that the wallpaper must keep clear (check sheet only)"""
    im = img.convert("RGBA"); w, h = im.size; o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    red = (255, 60, 60, 70); line = (255, 80, 80, 220)
    if kind == "phone":
        zones = [(0, int(h * .08), w, int(h * .27)), (0, int(h * .88), w, h)]
        d.text((w / 2, h * .17), "12:34", font=ImageFont.truetype(FONT_BLACK, int(w * .22), index=0), fill=(255, 255, 255, 170), anchor="mm")
    elif kind == "story": zones = [(0, 0, w, int(h * .14)), (0, int(h * .80), w, h)]
    else: zones = [(0, int(h * .93), w, h), (0, 0, int(w * .12), int(h * .93))]
    for z in zones: d.rectangle(z, fill=red, outline=line, width=max(2, w // 300))
    im.alpha_composite(o); return im

def contact_sheet(rows, out, title, bg=(26, 26, 34), gap=24, row_h=620, heights=None):
    """rows = [[(img, caption), ...], ...]; each row scaled to row_h"""
    built = []
    for ri, row in enumerate(rows):
        tiles = []; row_h = heights[ri] if heights else row_h
        for im, cap in row:
            t = fit(im, 10000, row_h - 44)
            tile = Image.new("RGBA", (t.width, row_h), bg + (255,)); tile.alpha_composite(t, (0, 44)); label(tile, cap, 24, xy=(2, 6))
            tiles.append(tile)
        wsum = sum(t.width for t in tiles) + gap * (len(tiles) + 1)
        r = Image.new("RGBA", (wsum, row_h), bg + (255,)); x = gap
        for t in tiles: r.alpha_composite(t, (x, 0)); x += t.width + gap
        built.append(r)
    W = max(r.width for r in built); H = sum(r.height for r in built) + gap * (len(built) + 1) + 70
    sheet = Image.new("RGBA", (W, H), bg + (255,)); y = 70
    for r in built: sheet.alpha_composite(r, (0, y)); y += r.height + gap
    label(sheet, title, 40, xy=(gap, 14))
    sheet.convert("RGB").save(out, quality=88)
    return out
