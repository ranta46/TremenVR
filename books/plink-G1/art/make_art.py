"""plink-G1 "Plink's Colour Parade" - activity / colouring pages (script: ../script.md).
Line art is made from the SAME canon drawing code as the stickers and comics (goods/line/plink/make_stickers.py plink(),
plink-B1 mem()/props): LineCtx wraps the cairo context and turns every colour fill into white + ink outline, colour strokes
into hollow tubes, and drops soft alpha effects (gloss, cheeks, shadows). So the colouring Plink is pixel-true to canon.
Usage: python3 books/plink-G1/art/make_art.py [--preset draft|standard] [page numbers...]  -> art/pNN.png, cover, itch, book.json
"""
import os, sys, math, json, random
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "..", "plink-B1", "art"))
import make_art as b1                      # plink-B1 residents + props (imports make_stickers too)
import make_stickers as ms
from make_stickers import INK, INK8, RAINBOW, PINK, RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET, to_pil, rr, fill_ink, star_path, heart_path

FONT = b1.FONT
PRESET = "standard"
AW, AH = 2100, 2800                       # page art (contain-fit into the A4 / Letter printable box by build_book.py)
LW = 7                                    # outline width of line art
RED8 = (230, 40, 60)

# ------------------------------------------------------------------ line-art context
def _lum(r, g, b): return .299 * r + .587 * g + .114 * b

class LineCtx:
    """cairo.Context proxy: colour -> white + outline; dark -> ink; alpha effects -> skipped."""
    def __init__(self, c, lw=LW): self._c = c; self.lw = lw; self.mode = "ink"; self._stack = []
    def __getattr__(self, n): return getattr(self._c, n)
    def _set(self, r, g, b, a=1.0):
        if a < .99: self.mode = "skip"
        elif _lum(r, g, b) < .2: self.mode = "ink"
        elif min(r, g, b) > .96: self.mode = "white"
        else: self.mode = "color"
    def set_source_rgb(self, r, g, b): self._set(r, g, b)
    def set_source_rgba(self, r, g, b, a=1.0): self._set(r, g, b, a)
    def set_source(self, p): self.mode = "color"
    def pop_group_to_source(self): self._c.pop_group_to_source(); self.mode = "group"
    def save(self): self._stack.append(self.mode); self._c.save()
    def restore(self): self._c.restore(); self.mode = self._stack.pop() if self._stack else self.mode
    def _fill(self, keep):
        c = self._c
        if self.mode == "skip": pass
        elif self.mode == "ink": c.set_source_rgb(*INK); c.fill_preserve()
        else:
            c.set_source_rgb(1, 1, 1); c.fill_preserve()
            w = c.get_line_width(); c.set_source_rgb(*INK); c.set_line_width(self.lw); c.stroke_preserve(); c.set_line_width(w)
        if not keep: c.new_path()
    def fill(self): self._fill(False)
    def fill_preserve(self): self._fill(True)
    def _stroke(self, keep):
        c = self._c; w = c.get_line_width()
        if self.mode == "skip": pass
        elif self.mode == "white": c.set_source_rgb(1, 1, 1); c.stroke_preserve()
        elif self.mode == "color" and w > self.lw * 2.6:
            c.set_source_rgb(*INK); c.stroke_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(w - self.lw * 1.6); c.stroke_preserve(); c.set_line_width(w)
        else: c.set_source_rgb(*INK); c.stroke_preserve()
        if not keep: c.new_path()
    def stroke(self): self._stroke(False)
    def stroke_preserve(self): self._stroke(True)
    def paint(self):
        if self.mode == "group": self._c.paint()
        elif self.mode in ("color", "white"): self._c.set_source_rgb(1, 1, 1); self._c.paint()
    def paint_with_alpha(self, a): self.paint()

def surface(w=AW, h=AH, line=True, bg=(1, 1, 1)):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_source_rgb(*bg); c.paint(); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    return s, (LineCtx(c) if line else c)

def img_of(s): return to_pil(s).convert("RGB")

# ------------------------------------------------------------------ actors (canon code)
def plink(c, x, gy, R, **kw):
    """feet on gy (canon body centre = gy - 1.05 R)"""
    ms.plink(c, x, gy - R * 1.05, R, **kw)

def mem(c, name, x, gy, r, mood="smile", **kw): b1.mem(c, name, x, r, mood, gy=gy, **kw)

def grey_back(c, x, gy, R):
    """the Grey from behind (canon: Plink-like body, hat, grey drum + baton; never its face)"""
    cy = gy - R * 1.05
    c.save(); c.translate(x, cy)
    ms.body_path(c, R); fill_ink(c, (.62, .62, .66), R * .06)
    c.save(); c.translate(-R * .1, -R * .78); c.rotate(-.12)
    c.set_source_rgb(.5, .5, .54); rr(c, -R * .32, -R * .55, R * .64, R * .6, R * .08); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(R * .04); c.stroke()
    c.set_source_rgb(.7, .7, .72); c.rectangle(-R * .32, -R * .05, R * .64, R * .1); c.fill(); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(R * .07); c.move_to(R * .92, R * .2); c.line_to(R * 1.15, R * .55); c.stroke()
    c.set_source_rgb(.55, .55, .58); c.set_line_width(R * .08); c.move_to(R * 1.15, R * .55); c.line_to(R * 1.5, R * .75); c.stroke()
    c.restore()

def drum(c, x, yb, s, col=RED):
    """parade drum standing on yb"""
    h = s * 1.0; top = yb - h
    c.new_path(); c.move_to(x - s, top); c.line_to(x - s, yb - s * .1); c.curve_to(x - s, yb + s * .25, x + s, yb + s * .25, x + s, yb - s * .1)
    c.line_to(x + s, top); c.close_path(); fill_ink(c, col, s * .07)
    c.set_source_rgb(*INK); c.set_line_width(s * .05)
    for k in range(5):
        x0 = x - s + k * s * .5; c.move_to(x0, top + s * .12); c.line_to(x0 + s * .5, yb - s * .05); c.stroke()
    c.save(); c.translate(x, top); c.scale(1, .32); c.arc(0, 0, s, 0, 7); c.restore(); fill_ink(c, (.98, .95, .88), s * .07)
    for a in (-.5, .5):
        c.save(); c.translate(x + a * s * .7, top - s * .55); c.rotate(a * .9)
        c.set_source_rgb(.75, .5, .3); c.set_line_width(s * .1); c.move_to(0, 0); c.line_to(0, s * .55); c.stroke()
        c.arc(0, 0, s * .1, 0, 7); fill_ink(c, YELLOW, s * .04); c.restore()

def cloud(c, x, y, s):
    line = isinstance(c, LineCtx); raw = c._c if line else c; w = max(LW, s * .05)
    circ = ((-.6, .1, .45), (-.15, -.2, .6), (.45, -.05, .5), (.85, .15, .35))
    for col, grow in ((INK, w / 2), ((1, 1, 1) if line else (.95, .97, 1), -w / 2)):
        raw.set_source_rgb(*col); raw.new_path()
        for dx, dy, r in circ: raw.new_sub_path(); raw.arc(x + dx * s, y + dy * s, r * s + grow, 0, 7)
        raw.set_fill_rule(cairo.FILL_RULE_WINDING); raw.fill()

def sun(c, x, y, s, rays=8):
    c.set_source_rgb(*ORANGE); c.set_line_width(s * .14)
    for k in range(rays):
        a = k * 2 * math.pi / rays; c.move_to(x + math.cos(a) * s * 1.3, y + math.sin(a) * s * 1.3); c.line_to(x + math.cos(a) * s * 1.75, y + math.sin(a) * s * 1.75); c.stroke()
    c.arc(x, y, s, 0, 7); fill_ink(c, YELLOW, s * .08)

def house(c, x, gy, w, h, windows=2, rows=2, col=(1, .78, .85)):
    rr(c, x, gy - h, w, h, 16); fill_ink(c, col, 6)
    c.move_to(x - 16, gy - h + 6); c.line_to(x + w / 2, gy - h - w * .38); c.line_to(x + w + 16, gy - h + 6); c.close_path(); fill_ink(c, (.85, .5, .45), 6)
    rr(c, x + w / 2 - w * .13, gy - h * .32, w * .26, h * .32, 10); fill_ink(c, (.75, .5, .3), 6)
    n = 0
    for j in range(rows):
        for i in range(windows):
            n += 1
            wx = x + w * (.14 + i * (.72 / max(1, windows - 1) if windows > 1 else .29)) - (w * .09 if windows > 1 and i == windows - 1 else 0)
            rr(c, wx, gy - h + h * .12 + j * h * .26, w * .18, h * .17, 8); fill_ink(c, (.98, .95, .82), 5)

def bush(c, x, gy, s):
    c.new_path()
    for dx, r in ((-.55, .45), (0, .62), (.55, .45)):
        c.new_sub_path(); c.arc(x + dx * s, gy - r * s * .8, r * s, math.pi, 2 * math.pi)
    c.close_path(); fill_ink(c, GREEN, s * .06)

def ground(c, gy, w=AW):
    c.set_source_rgb(*INK); c.set_line_width(8); c.move_to(0, gy); c.line_to(w, gy); c.stroke()

# ------------------------------------------------------------------ text (Fredoka = the game's font)
def text(img, s, x, y, size, col=INK8, anchor="mm", maxw=None):
    ms.check_english(s); d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, int(size))
    lines = b1.wrapf(d, s, f, maxw) if maxw else [s]
    for i, l in enumerate(lines): d.text((x, y + i * size * 1.15), l, font=f, fill=col, anchor=anchor)
    return len(lines)

def bubble(img, s, cx, cy, tail, size=78, maxw=900):
    """b1 speech bubble drawn on a page-size image"""
    oCW, oCH = b1.CW, b1.CH; b1.CW, b1.CH = img.size
    try: b1.draw_bubble(img, b1.B(s, cx, cy, tail, size=size, maxw=maxw, stop=60))
    finally: b1.CW, b1.CH = oCW, oCH

def guide(img, draw_fn, box=(1560, 40, 2060, 470), label="Colour guide"):
    """small full-colour reference in a corner"""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    s, c = surface(w * 2, h * 2, line=False, bg=(1, .99, .95)); draw_fn(c, w * 2, h * 2)
    g = img_of(s).resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=255)
    img.paste(g, (x0, y0), m); d = ImageDraw.Draw(img); d.rounded_rectangle(box, 30, outline=INK8, width=5)
    text(img, label, x0 + w / 2, y1 + 38, 40, (110, 100, 120))

# ------------------------------------------------------------------ pages
PAGES = {}
def page(n, title):
    def deco(fn): PAGES[n] = (title, fn); return fn
    return deco

@page(1, "Hue Town Went Grey!")
def p01():
    s, c = surface(); gy = 2050
    for i, x in enumerate((-40, 520, 1440)): house(c, x, gy, 420 if i != 1 else 360, 520 + 80 * (i % 2))
    cloud(c, 1650, 260, 160); cloud(c, 380, 330, 120)
    ground(c, gy)
    plink(c, 1050, gy + 120, 380, eyes="shock", mouth="o", left="up", baton="up")
    for x, y in ((300, 2260), (1820, 2300)): b1.footprint(c, x, y, 46, .3)
    img = img_of(s)
    bubble(img, "Hue Town went grey! Help me paint it back. Pop it!", 1050, 800, (1050, 1250), size=84, maxw=1500)
    d = ImageDraw.Draw(img)
    text(img, "This book belongs to:", AW / 2, 2470, 70)
    d.line((300, 2640, 1800, 2640), fill=INK8, width=6)
    return img

def colour_page(name, draw_main, draw_guide, line, ltail):
    s, c = surface(); draw_main(c); img = img_of(s)
    guide(img, draw_guide)
    bubble(img, line, ltail[0], ltail[1], ltail[2], size=80, maxw=1100)
    return img

@page(2, "Colour Plink")
def p02():
    def main(c):
        ground(c, 2500); plink(c, 1050, 2520, 640, eyes="open", mouth="grin", left="wave", baton="up")
        for x, col, k in ((260, PINK, 1), (1850, BLUE, 2), (330, YELLOW, 3)): ms.splat(c, x, 2650 - k * 40, 70, col, k)
    def g(c, w, h): plink(c, w / 2, h * .93, h * .36, eyes="open", mouth="grin", left="wave", baton="up")
    return colour_page("Plink", main, g, "Me first! I am the leader.", (650, 300, (900, 900)))

FRIENDS = [
    (3, "Bun", "Bun Joins the Parade!", "smile", "I love hats!", "bun"),
    (4, "Petal", "Petal Joins the Parade!", "happy", "Look at my flowers!", "petal"),
    (5, "Scoop", "Scoop Joins the Parade!", "smile", "Ice cream for all!", "scoop"),
    (6, "Finn", "Finn Joins the Parade!", "happy", "Splash! I help the plants.", "finn"),
    (7, "Dot", "Dot Joins the Parade!", "smile", "Dots, dots, dots!", "dot"),
    (8, "Tock", "Tock Joins the Parade!", "smile", "Tick, tock. Parade time!", "tock"),
]

def props(c, kind, gy):
    if kind == "bun":
        for x in (330, 1780): b1.flower(c, x, gy, 120)
        star_path(c, 1700, 700, 70); fill_ink(c, YELLOW, 6); star_path(c, 420, 900, 50); fill_ink(c, YELLOW, 6)
    elif kind == "petal":
        for x, s_ in ((280, 140), (1830, 130), (1600, 95), (480, 90)): b1.flower(c, x, gy, s_)
    elif kind == "scoop":
        for x, cols in ((330, (PINK, YELLOW)), (1780, (GREEN, (.98, .95, .9)))):
            b1.cone_only(c, x, gy - 60, 150)
            for k, col in enumerate(cols): b1.scoop(c, x, gy - 60 - 190 - k * 110, 85, col)
    elif kind == "finn":
        b1.wcan(c, 1700, gy - 380); b1.flower(c, 1800, gy, 120); b1.flower(c, 300, gy, 130)
        for x, y in ((1480, gy - 320), (1450, gy - 220), (1520, gy - 160)): ms.drop(c, x, y, 34)
    elif kind == "dot":
        rnd = random.Random(7)
        for _ in range(14):
            x = rnd.choice((rnd.uniform(120, 430), rnd.uniform(1670, 1980))); y = rnd.uniform(800, gy - 80)
            b1.blob(c, x, y, rnd.uniform(30, 60), VIOLET, eyes=False)
    elif kind == "tock":
        for x, y, r in ((330, 900, 170), (1760, 1200, 130)):
            c.arc(x, y, r, 0, 7); fill_ink(c, (.98, .95, .85), 8)
            c.set_source_rgb(*INK); c.set_line_width(14); c.move_to(x, y); c.line_to(x, y - r * .62); c.stroke(); c.move_to(x, y); c.line_to(x + r * .45, y + r * .1); c.stroke()
            for k in range(12):
                a = k * math.pi / 6; c.arc(x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, 7, 0, 7); c.fill()

def make_friend(n, name, title, mood, line, kind):
    def main(c):
        gy = 2550; ground(c, gy); props(c, kind, gy); mem(c, name, 1050, gy, 470, mood)
    def g(c, w, h): mem(c, name, w / 2, h * .93, h * .38, mood)
    return colour_page(name, main, g, line, (800, 1120, (930, 1560)))

for _n, _name, _title, _mood, _line, _kind in FRIENDS:
    page(_n, _title)(lambda n=_n, name=_name, t=_title, m=_mood, l=_line, k=_kind: make_friend(n, name, t, m, l, k))

# ---- mazes
def maze(cols, rows, seed):
    rnd = random.Random(seed); walls = {(x, y): {"N", "S", "E", "W"} for x in range(cols) for y in range(rows)}
    D = {"N": (0, -1, "S"), "S": (0, 1, "N"), "E": (1, 0, "W"), "W": (-1, 0, "E")}
    st = [(0, 0)]; seen = {(0, 0)}
    while st:
        x, y = st[-1]; opts = [(d, x + dx, y + dy, o) for d, (dx, dy, o) in D.items() if (x + dx, y + dy) in walls and (x + dx, y + dy) not in seen]
        if not opts: st.pop(); continue
        d, nx, ny, o = rnd.choice(opts); walls[(x, y)].discard(d); walls[(nx, ny)].discard(o); seen.add((nx, ny)); st.append((nx, ny))
    # solution (BFS)
    prev = {(0, 0): None}; q = [(0, 0)]
    while q:
        x, y = q.pop(0)
        for d, (dx, dy, o) in D.items():
            n_ = (x + dx, y + dy)
            if d not in walls[(x, y)] and n_ in walls and n_ not in prev: prev[n_] = (x, y); q.append(n_)
    path = []; p = (cols - 1, rows - 1)
    while p: path.append(p); p = prev[p]
    return walls, path[::-1]

def draw_maze(img, walls, cols, rows, box, lw=14, sol=None):
    x0, y0, x1, y1 = box; cs = min((x1 - x0) / cols, (y1 - y0) / rows)
    ox = x0 + ((x1 - x0) - cs * cols) / 2; oy = y0 + ((y1 - y0) - cs * rows) / 2
    d = ImageDraw.Draw(img)
    if sol:
        pts = [(ox + (x + .5) * cs, oy + (y + .5) * cs) for x, y in sol]; d.line(pts, fill=RED8, width=max(4, int(cs * .25)), joint="curve")
    for (x, y), w in walls.items():
        X, Y = ox + x * cs, oy + y * cs
        if "N" in w and (x, y) != (0, 0): d.line((X, Y, X + cs, Y), fill=INK8, width=lw)
        if "W" in w: d.line((X, Y, X, Y + cs), fill=INK8, width=lw)
        if "S" in w and (x, y) != (cols - 1, rows - 1): d.line((X, Y + cs, X + cs, Y + cs), fill=INK8, width=lw)
        if "E" in w: d.line((X + cs, Y, X + cs, Y + cs), fill=INK8, width=lw)
    for (X, Y) in [(ox, oy), (ox + cols * cs, oy), (ox, oy + rows * cs), (ox + cols * cs, oy + rows * cs)]:
        d.ellipse((X - lw / 2, Y - lw / 2, X + lw / 2, Y + lw / 2), fill=INK8)
    return ox, oy, cs

MAZES = {9: (8, 9, 4), 15: (13, 16, 21)}
def maze_page(n, line, size):
    cols, rows, seed = MAZES[n]; walls, sol = maze(cols, rows, seed)
    s, c = surface(); top, bot = 700, 2420
    plink(c, 300, 560, 190, eyes="open" if n == 9 else "flat", mouth="grin" if n == 9 else "flat", left="up" if n == 9 else "down")
    drum(c, 1800, 2700, 150)
    img = img_of(s)
    ox, oy, cs = draw_maze(img, walls, cols, rows, (150, top, 1950, bot), lw=16 if n == 9 else 12)
    d = ImageDraw.Draw(img)
    d.polygon([(ox + cs * .5 - 40, oy - 60), (ox + cs * .5 + 40, oy - 60), (ox + cs * .5, oy - 8)], fill=GREEN and (60, 190, 100))
    text(img, "START", ox + cs * .5 + 60, oy - 40, 50, anchor="lm")
    ex = ox + cs * (cols - .5); ey = oy + cs * rows
    d.polygon([(ex - 40, ey + 10), (ex + 40, ey + 10), (ex, ey + 60)], fill=(230, 60, 80))
    bubble(img, line, 1250, 260, (560, 300), size=size, maxw=1100)
    return img

page(9, "Find My Drum!")(lambda: maze_page(9, "Easy! Watch me.", 84))
page(15, "The Long Way Home")(lambda: maze_page(15, "...hm. This one is hard.", 80))

# ---- colour by number (pixel boards, like the game)
KEY = {"1": ("pink", PINK), "2": ("red", RED), "3": ("orange", ORANGE), "4": ("yellow", YELLOW), "5": ("green", GREEN), "6": ("blue", BLUE),
       "7": ("purple", VIOLET), "8": ("black", (.23, .14, .25))}
PIX_PLINK = ["......23......", ".....7777.....", ".....7777.....", ".....4444.....", "...11111111...", "..1111111111..",
             ".22..2222..22.", ".33.83333.833.", ".444444444444.", ".555558855555.", ".666666666666.", "..6666666666..",
             "..66..666..66.", "..6....6....6."]
PIX_HEART = [".22222...22222.", "2222222.2222222", "333333333333333", "333333333333333", "444444444444444", ".5555555555555.",
             "..55555555555..", "...666666666...", "....6666666....", ".....77777.....", "......777......", ".......7......."]

def pixel_board(img, grid, box, numbers=True, color=False):
    x0, y0, x1, y1 = box; rows, cols = len(grid), len(grid[0]); cs = int(min((x1 - x0) / cols, (y1 - y0) / rows))
    ox = int(x0 + ((x1 - x0) - cs * cols) / 2); oy = int(y0 + ((y1 - y0) - cs * rows) / 2)
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, int(cs * .5))
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            X, Y = ox + i * cs, oy + j * cs
            fill = tuple(int(v * 255) for v in KEY[ch][1]) if (color and ch != ".") else (255, 255, 255)
            d.rectangle((X, Y, X + cs, Y + cs), fill=fill, outline=(150, 140, 160) if not color else INK8, width=3)
            if numbers and ch != "." and not color: d.text((X + cs / 2, Y + cs / 2), ch, font=f, fill=(90, 80, 100), anchor="mm")
    d.rectangle((ox, oy, ox + cs * cols, oy + cs * rows), outline=INK8, width=8)

def key_row(img, used, y):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, 54); n = len(used); w = 1900 / ((n + 1) // 2)
    for k, ch in enumerate(used):
        X = 100 + (k % ((n + 1) // 2)) * w; Y = y + (k // ((n + 1) // 2)) * 130
        col = tuple(int(v * 255) for v in KEY[ch][1])
        d.rounded_rectangle((X, Y, X + 90, Y + 90), 14, fill=col, outline=INK8, width=5)
        d.text((X + 45, Y + 45), ch, font=f, fill=(255, 255, 255) if ch in "678" else INK8, anchor="mm")
        d.text((X + 115, Y + 45), KEY[ch][0], font=f, fill=INK8, anchor="lm")

def pix_page(grid, line=None):
    img = Image.new("RGB", (AW, AH), "white")
    pixel_board(img, grid, (100, 330 if line else 120, 2000, 2350))
    used = sorted({ch for r in grid for ch in r if ch != "."}); key_row(img, used, 2440)
    if line:
        s, c = surface(520, 330); plink(c, 230, 320, 140, eyes="happy", mouth="grin"); sm = img_of(s)
        img.paste(sm, (40, 0))
        bubble(img, line, 1200, 150, (480, 180), size=74, maxw=1300)
    return img

page(10, "Pixel Plink")(lambda: pix_page(PIX_PLINK, "Every colour gets its turn."))
page(18, "Rainbow Heart")(lambda: pix_page(PIX_HEART))

# ---- dot to dot (Plink's canon body outline)
def body_points(R, cx, cy, n=30):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8); c = cairo.Context(s); c.translate(cx, cy); ms.body_path(c, R)
    pts = []
    for kind, p in c.copy_path_flat():
        if p: pts.append((p[0] + cx, p[1] + cy))
    L = [0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    out = []; k = 0
    for i in range(n):
        t = L[-1] * i / n
        while L[k + 1] < t: k += 1
        u = (t - L[k]) / max(1e-6, L[k + 1] - L[k]); a, b = pts[k], pts[k + 1]
        out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    # start at the top centre, go clockwise
    top = min(range(n), key=lambda i: (abs(out[i][0] - cx) > R * .3, out[i][1]))
    return out[top:] + out[:top]

@page(11, "Who Is It? Connect the Dots")
def p11():
    R = 760; cx, cy = 1050, 1500
    s, c = surface()
    # face + hat + arms are drawn; the body outline is the dots
    c.save(); c.translate(cx, cy)
    for dx in (-.33, .33):
        c.arc(dx * R, -R * .18, R * .2, 0, 7); c.set_source_rgb(1, 1, 1); c.fill()
        c.arc(dx * R + R * .04, -R * .15, R * .1, 0, 7); c.set_source_rgb(*INK); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(R * .05); c.arc(0, R * .12, R * .16, .3, math.pi - .3); c.stroke()
    c.restore()
    cx2 = cx; ms.plink  # hat/arms: draw a full Plink with no body by clipping out the body area
    s2, c2 = surface(line=True)
    plink(c2, cx, cy + R * 1.05, R, eyes="open", mouth="smile", left="wave", baton="up")
    full = img_of(s2)
    msk_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, AW, AH); mc = cairo.Context(msk_s); mc.translate(cx, cy); ms.body_path(mc, R); mc.set_source_rgb(1, 1, 1); mc.fill_preserve(); mc.set_line_width(R * .09); mc.stroke()
    mask = to_pil(msk_s).split()[3]
    img = full.copy(); img.paste(img_of(s), (0, 0), mask)
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, 50)
    pts = body_points(R, cx, cy, 30)
    for i, (x, y) in enumerate(pts, 1):
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=INK8)
        vx, vy = x - cx, y - (cy + R * .1); L = math.hypot(vx, vy) or 1
        d.text((x - vx / L * 64, y - vy / L * 64), str(i), font=f, fill=INK8, anchor="mm")
    d.ellipse((pts[0][0] - 26, pts[0][1] - 26, pts[0][0] + 26, pts[0][1] + 26), outline=(60, 190, 100), width=8)
    text(img, "Start at 1. Then colour it!", AW / 2, 2700, 66)
    return img

# ---- spot the difference
def scene_spot(c, oy, diff):
    gy = oy + 1080
    c.rectangle(40, oy, AW - 80, 1180); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()
    sun(c, 1850, oy + 170, 75)
    cloud(c, 420, oy + 170, 110)
    if not diff: cloud(c, 1180, oy + 140, 90)
    house(c, 1300, gy, 420, 520, windows=2, rows=2 if not diff else 1)
    ground(c, gy, AW - 40)
    plink(c, 650, gy + 40, 300, eyes="open", mouth="grin", left="wave" if not diff else "down", baton="up")
    mem(c, "Bun", 1100, gy + 30, 150, "smile" if not diff else "happy")
    if not diff: b1.flower(c, 1830, gy + 60, 110)
    if diff: ms.splat(c, 250, gy + 60, 45, BLUE, 3)
    c.rectangle(40, oy, AW - 80, 1180); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()
SPOT_D = [(1180, 140, 140), (1510, 800, 210), (310, 780, 200), (1100, 975, 115), (1830, 1010, 150), (250, 1140, 90)]

@page(12, "Spot 6 Differences")
def p12():
    s, c = surface()
    c.save(); c.rectangle(0, 0, AW, AH); c.clip()
    scene_spot(c, 120, False); scene_spot(c, 1460, True); c.restore()
    img = img_of(s)
    text(img, "The pictures are not the same. Find 6 changes!", AW / 2, 1385, 60)
    return img

# ---- count the blobs
COUNT = {"round": 6, "star": 4, "heart": 5, "drop": 7}
def shape(c, kind, x, y, s):
    if kind == "round": b1.blob(c, x, y, s, PINK)
    elif kind == "star": star_path(c, x, y, s * 1.2); fill_ink(c, YELLOW, 7)
    elif kind == "heart": heart_path(c, x, y, s * 1.1); fill_ink(c, RED, 7)
    else: ms.drop(c, x, y, s * 1.1, BLUE); fill_ink(c, BLUE, 7)
    if kind != "round":
        c.set_source_rgb(*INK)
        for d in (-.28, .28): c.arc(x + d * s, y + s * .05, s * .1, 0, 7); c.fill()

COUNT_POS = []
@page(13, "Count the Blobs")
def p13():
    s, c = surface(); rnd = random.Random(13); placed = []
    items = [k for k, n in COUNT.items() for _ in range(n)]; rnd.shuffle(items)
    for k in items:
        for _ in range(500):
            x, y = rnd.uniform(200, 1900), rnd.uniform(480, 1900)
            if all(math.dist((x, y), p) > 250 for p in placed) and math.dist((x, y), (330, 380)) > 330: break
        placed.append((x, y)); shape(c, k, x, y, 85)
    plink(c, 300, 600, 200, eyes="happy", mouth="grin", left="up")
    img = img_of(s)
    bubble(img, "Count with me!", 820, 200, (420, 300), size=80)
    # answer boxes
    s2, c2 = surface(AW, 600);
    for i, k in enumerate(COUNT): shape(c2, k, 230 + i * 480, 200, 75)
    row = img_of(s2); img.paste(row, (0, 2050)); d = ImageDraw.Draw(img)
    for i, k in enumerate(COUNT):
        X = 330 + i * 480; d.text((X, 2250), "=", font=ImageFont.truetype(FONT, 90), fill=INK8, anchor="mm")
        d.rounded_rectangle((X + 50, 2170, X + 210, 2330), 20, outline=INK8, width=8)
    text(img, "How many of each? Write the number in the box.", AW / 2, 2560, 60)
    return img

# ---- find the footprints
FOOT = [(260, 1030, .4), (905, 820, -.3), (1640, 900, .2), (1420, 1720, .9), (560, 1990, -.6), (1250, 2350, .1), (1880, 2210, -.2), (130, 2470, .5)]
def scene_foot(c):
    gy = 1900
    cloud(c, 1550, 300, 150); cloud(c, 500, 260, 120); sun(c, 1880, 200, 80)
    house(c, 40, gy, 440, 640); house(c, 560, gy, 380, 760, rows=3); house(c, 1040, gy, 400, 560); house(c, 1520, gy, 520, 700, windows=3)
    ground(c, gy)
    for x in (480, 1460, 980): bush(c, x, gy + 5, 95)
    for x, s_ in ((240, 120), (1960, 110)): b1.flower(c, x, gy + 640, s_)
    c.set_source_rgb(*INK); c.set_line_width(8)
    for y in (2150, 2400, 2650): c.move_to(0, y); c.line_to(AW, y + 30); c.stroke()
    plink(c, 1000, 2600, 260, eyes="shock", mouth="o", left="up", baton="side")
    for x, y, r in FOOT: b1.footprint(c, x, y, 42, r)

@page(14, "Find the Grey's Footprints")
def p14():
    s, c = surface(); scene_foot(c); img = img_of(s)
    bubble(img, "The Grey left 8 footprints. Who IS the Grey?", 1050, 560, None, size=70, maxw=1500)
    return img

# ---- draw pages
@page(16, "Make a New Friend")
def p16():
    s, c = surface(); R = 640; cx, cy = 1050, 1250
    c.save(); c.translate(cx, cy); ms.body_path(c, R); c.set_source_rgb(*INK); c.set_line_width(10); c.set_dash([34, 26]); c.stroke(); c.restore()
    c.set_dash([])
    plink(c, 300, 2250, 200, eyes="happy", mouth="grin", left="wave")
    img = img_of(s); d = ImageDraw.Draw(img)
    text(img, "Draw a face. Add a hat. Give it a colour!", AW / 2, 160, 66)
    for i, lab in enumerate(("Name:", "Colour:", "It loves:")):
        y = 2200 + i * 180; text(img, lab, 640, y, 66, anchor="lm"); d.line((960, y + 40, 1960, y + 40), fill=INK8, width=6)
    return img

@page(17, "Draw Plink a Hat")
def p17():
    s, c = surface()
    plink(c, 1050, 2300, 620, eyes="open", mouth="grin", left="up", baton="side", hat="none")
    c.set_source_rgb(*INK); c.set_line_width(9); c.set_dash([30, 24]); rr(c, 650, 300, 800, 520, 60); c.stroke(); c.set_dash([])
    # idea hats (game outfits)
    s2, c2 = surface(AW, 420)
    # party hat
    c2.move_to(200, 360); c2.line_to(300, 60); c2.line_to(400, 360); c2.close_path(); fill_ink(c2, PINK, 7); c2.arc(300, 60, 30, 0, 7); fill_ink(c2, YELLOW, 6)
    # crown
    c2.move_to(820, 360); c2.line_to(820, 140); c2.line_to(900, 240); c2.line_to(980, 100); c2.line_to(1060, 240); c2.line_to(1140, 140); c2.line_to(1140, 360); c2.close_path(); fill_ink(c2, YELLOW, 7)
    # flower crown
    for k in range(5):
        x = 1520 + k * 90; c2.arc(x, 260 - abs(k - 2) * 20, 44, 0, 7); fill_ink(c2, (RED, PINK, ORANGE, VIOLET, BLUE)[k], 6); c2.arc(x, 260 - abs(k - 2) * 20, 15, 0, 7); fill_ink(c2, YELLOW, 4)
    row = img_of(s2); img = img_of(s); img.paste(row, (0, 1880 + 0)) if False else None
    img = img_of(s)
    small = row.resize((int(AW * .8), 336), Image.LANCZOS); img.paste(small, (int(AW * .17), 2400))
    text(img, "Ideas:", int(AW * .17) + 100, 2580, 60, anchor="rm")
    bubble(img, "Make me look cool!", 480, 980, (780, 1350), size=78)
    return img

# ---- word search
WORDS = ["PLINK", "PARADE", "PAINT", "DRUM", "BLOB", "POP", "GREY", "COLOUR"]
def wordsearch(seed=19, n=10):
    rnd = random.Random(seed)
    while True:
        g = [[None] * n for _ in range(n)]; pos = {}; ok = True
        for w in WORDS:
            for _ in range(300):
                dx, dy = rnd.choice(((1, 0), (0, 1)))
                x = rnd.randrange(n - (len(w) - 1) * dx); y = rnd.randrange(n - (len(w) - 1) * dy)
                if all(g[y + i * dy][x + i * dx] in (None, ch) for i, ch in enumerate(w)):
                    for i, ch in enumerate(w): g[y + i * dy][x + i * dx] = ch
                    pos[w] = (x, y, dx, dy); break
            else: ok = False; break
        if ok: break
    for y in range(n):
        for x in range(n):
            if g[y][x] is None: g[y][x] = rnd.choice("ABDEFHIJKMNSTUVWXYZ")
    return g, pos

def draw_ws(img, box, answers=False):
    g, pos = wordsearch(); n = len(g); x0, y0, x1, y1 = box; cs = min(x1 - x0, y1 - y0) / n
    ox = x0 + ((x1 - x0) - cs * n) / 2; oy = y0
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, int(cs * .62))
    if answers:
        for w, (x, y, dx, dy) in pos.items():
            L = len(w) - 1
            d.rounded_rectangle((ox + x * cs + 6, oy + y * cs + 6, ox + (x + L * dx + 1) * cs - 6, oy + (y + L * dy + 1) * cs - 6), int(cs / 2), outline=RED8, width=max(3, int(cs * .08)))
    for y in range(n):
        for x in range(n): d.text((ox + (x + .5) * cs, oy + (y + .5) * cs), g[y][x], font=f, fill=INK8, anchor="mm")
    d.rounded_rectangle((ox - 20, oy - 20, ox + cs * n + 20, oy + cs * n + 20), 40, outline=INK8, width=max(3, int(cs * .06)))

@page(19, "Word Search")
def p19():
    img = Image.new("RGB", (AW, AH), "white"); draw_ws(img, (150, 120, 1950, 1920))
    text(img, "Find these words. They go across or down.", AW / 2, 2020, 60)
    f = ImageFont.truetype(FONT, 84); d = ImageDraw.Draw(img)
    for i, w in enumerate(WORDS):
        x = 210 + (i % 4) * 470; y = 2200 + (i // 4) * 170
        d.rounded_rectangle((x - 40, y - 50, x - 0, y - 10), 8, outline=INK8, width=5)
        d.text((x + 20, y - 30), w, font=f, fill=INK8, anchor="lm")
    s, c = surface(400, 400); plink(c, 200, 390, 160, eyes="wink", mouth="grin", left="wave"); img.paste(img_of(s), (850, 2390))
    return img

# ---- the big parade
@page(20, "The Paint Parade")
def p20():
    s, c = surface(); gy = 2450
    for i, x in enumerate((-60, 470, 1000, 1530)): house(c, x, 1500, 420 + 40 * (i % 2), 420 + 90 * (i % 3), rows=1 + (i % 2))
    ground(c, 1500)
    cloud(c, 400, 300, 130); cloud(c, 1600, 240, 150); sun(c, 1040, 280, 100)
    c.set_source_rgb(*INK); c.set_line_width(10); c.move_to(0, gy + 80); c.line_to(AW, gy + 80); c.stroke()
    plink(c, 1600, 2050, 330, eyes="happy", mouth="laugh", left="up", baton="up")
    drum(c, 1950, 2100, 120)
    for (nm, x, yb) in (("Bun", 1150, 2000), ("Petal", 800, 1960), ("Scoop", 450, 1990), ("Finn", 1300, 2560), ("Dot", 900, 2560), ("Tock", 470, 2560)):
        mem(c, nm, x, yb, 165, "happy" if nm in ("Petal", "Finn", "Tock") else "smile")
    for x, y, k in ((150, 1700, 1), (1950, 1700, 2), (180, 2350, 3)): ms.note(c, x, y, 60, VIOLET)
    img = img_of(s)
    bubble(img, "Pop it!", 1650, 620, (1560, 1250), size=90)
    return img

# ---- emotional beat
@page(21, "Someone Is Alone")
def p21():
    s, c = surface(); gy = 1900
    rr(c, 650, gy, 1100, 140, 20); fill_ink(c, (.85, .7, .5), 8)              # drum stage
    c.set_source_rgb(*INK); c.set_line_width(10)
    for x in (720, 1680): c.move_to(x, gy + 140); c.line_to(x, gy + 420); c.stroke()
    grey_back(c, 1200, gy + 20, 330)
    drum(c, 1630, gy, 110, (.62, .62, .66))
    plink(c, 430, 2650, 300, eyes="teary", mouth="smile", left="open", baton="down")
    for x, y in ((520, 400), (1700, 520), (1100, 300)): cloud(c, x, y, 120)
    img = img_of(s)
    bubble(img, "Every colour gets its turn. Even grey.", 420, 1300, (440, 1760), size=72, maxw=640)
    text(img, "Colour it... or leave it grey. You choose.", AW / 2, 2740, 62, (110, 100, 120))
    return img

# ---- certificate
@page(22, "You Did It!")
def p22():
    s, c = surface()
    c.set_source_rgb(*INK); c.set_line_width(16); rr(c, 60, 60, AW - 120, AH - 120, 60); c.stroke()
    c.set_line_width(6); rr(c, 110, 110, AW - 220, AH - 220, 44); c.stroke()
    for i, (x, y) in enumerate(((160, 160), (AW - 160, 160), (160, AH - 160), (AW - 160, AH - 160))): star_path(c, x, y, 60); fill_ink(c, YELLOW, 6)
    plink(c, 1050, 1300, 270, eyes="happy", mouth="laugh", left="up", baton="up")
    for i, (nm, x) in enumerate((("Bun", 330), ("Petal", 560), ("Scoop", 1540), ("Finn", 1770))): mem(c, nm, x, 1250, 120, "happy")
    img = img_of(s); d = ImageDraw.Draw(img)
    text(img, "PAINT PARADE", AW / 2, 300, 150)
    text(img, "MEMBER", AW / 2, 470, 130, (200, 60, 120))
    text(img, "This is to say that", AW / 2, 1450, 66)
    d.line((350, 1680, 1750, 1680), fill=INK8, width=6)
    text(img, "painted Hue Town back and is now", AW / 2, 1800, 66)
    text(img, "a member of the Paint Parade!", AW / 2, 1890, 66)
    text(img, "Signed: Plink", 1450, 2150, 70)
    text(img, "Pop it!", 1450, 2260, 64, (200, 60, 120))
    text(img, "One more parade? Play with Plink:", AW / 2, 2480, 54, (110, 100, 120))
    text(img, "ranta46.github.io/paintparade/?s=book-plink-G1", AW / 2, 2560, 50, (110, 100, 120))
    return img

# ---- answers
def foot_scene_small(w):
    s, c = surface(); scene_foot(c); img = img_of(s); d = ImageDraw.Draw(img)
    for x, y, r in FOOT: d.ellipse((x - 95, y - 95, x + 95, y + 95), outline=RED8, width=14)
    return img.resize((w, int(w * AH / AW)), Image.LANCZOS)

@page(23, "Answers")
def p23():
    img = Image.new("RGB", (AW, AH), "white"); d = ImageDraw.Draw(img)
    cw, chh = 1000, 880
    cells = [(50, 40), (1050, 40), (50, 960), (1050, 960), (50, 1880), (1050, 1880)]
    labels = ["Find My Drum!", "The Long Way Home", "Spot 6 Differences", "The Grey's Footprints", "Word Search", "Count the Blobs"]
    for (x, y), lab in zip(cells, labels): text(img, lab, x + cw / 2, y + 30, 48)
    for k, n in enumerate((9, 15)):
        cols, rows, seed = MAZES[n]; walls, sol = maze(cols, rows, seed)
        x, y = cells[k]; draw_maze(img, walls, cols, rows, (x + 120, y + 90, x + cw - 120, y + chh - 20), lw=6, sol=sol)
    # spot
    s, c = surface(); c.save(); scene_spot(c, 0, True); c.restore(); sp = img_of(s).crop((0, 0, AW, 1200)); dd = ImageDraw.Draw(sp)
    for x, y, r in SPOT_D: dd.ellipse((x - r, y - r, x + r, y + r), outline=RED8, width=16)
    sp = sp.resize((cw - 40, int((cw - 40) * 1200 / AW)), Image.LANCZOS); img.paste(sp, (cells[2][0] + 20, cells[2][1] + 120))
    fs = foot_scene_small(560); img.paste(fs.crop((0, 0, 560, 760)), (cells[3][0] + 220, cells[3][1] + 90))
    draw_ws(img, (cells[4][0] + 150, cells[4][1] + 100, cells[4][0] + cw - 150, cells[4][1] + chh - 40), answers=True)
    x, y = cells[5]
    s2, c2 = surface(1000, 700)
    for i, k in enumerate(COUNT): shape(c2, k, 160, 110 + i * 160, 55)
    row = img_of(s2); img.paste(row, (x, y + 80)); f = ImageFont.truetype(FONT, 80)
    for i, k in enumerate(COUNT): d.text((x + 260, y + 190 + i * 160), f"= {COUNT[k]}", font=f, fill=RED8, anchor="lm")
    pixel_board(img, PIX_PLINK, (x + 560, y + 120, x + 960, y + 470), color=True)
    pixel_board(img, PIX_HEART, (x + 560, y + 500, x + 960, y + 840), color=True)
    return img

# ------------------------------------------------------------------ cover + itch (colour: half painted, half line art)
def painted_split(draw, W, H, seed=3):
    s1, c1 = surface(W, H, line=False, bg=(1, .98, .93)); draw(c1, True); col = img_of(s1)
    s2, c2 = surface(W, H, line=True); draw(c2, False); lin = img_of(s2)
    # brush-stroke mask: colour on the right of a wavy diagonal
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); rnd = random.Random(seed); pts = []
    for i in range(41):
        y = H * i / 40; pts.append((W * .42 + (y - H / 2) * -.12 + rnd.uniform(-30, 30) + math.sin(i * .9) * 40, y))
    d.polygon(pts + [(W, H), (W, 0)], fill=255)
    return Image.composite(col, lin, m)

def cover_scene(W, H):
    def draw(c, colour):
        if colour:
            g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .55, .78, 1); g.add_color_stop_rgb(.65, 1, .92, .82); g.add_color_stop_rgb(1, 1, .82, .7)
            c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
        gy = int(H * .86)
        for i, x in enumerate(range(-60, W, 360)): house(c, x, gy, 300, int(H * (.14 + .04 * (i % 3))), rows=1)
        c.rectangle(0, gy, W, H - gy); c.set_source_rgb(.98, .9, .78); c.fill(); ground(c, gy, W)
        for i, (x, y, col) in enumerate([(W * .14, H * .42, PINK), (W * .86, H * .44, BLUE), (W * .84, H * .62, YELLOW), (W * .16, H * .64, GREEN)]): ms.splat(c, x, y, W * .045, col, i)
        mem(c, "Bun", W * .16, gy + H * .03, W * .085, "happy"); mem(c, "Finn", W * .84, gy + H * .03, W * .085, "happy")
        plink(c, W * .5, gy, W * .25, eyes="happy", mouth="laugh", baton="up", left="up")
    return painted_split(draw, W, H)

def label(img, s, y, size):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, size); w = d.textlength(s, font=f)
    d.rounded_rectangle((img.width / 2 - w / 2 - 40, y - size * .75, img.width / 2 + w / 2 + 40, y + size * .75), int(size * .7), fill=(255, 255, 255), outline=INK8, width=6)
    d.text((img.width / 2, y), s, font=f, fill=INK8, anchor="mm")

def write_book():
    pages = [{"image": f"art/p{n:02d}.png", "title": PAGES[n][0]} for n in sorted(PAGES)]
    book = {
        "id": "plink-G1", "kind": "activity", "title": "Plink's Colour Parade", "subtitle": "A colouring and activity book from Hue Town",
        "author": "Lanternfold Studio", "lang": "en", "version": "1.1.0",
        "description": "Hue Town went grey! Help Plink and his paint-blob friends bring the colours back. 23 printable pages: colouring, mazes, dot to dot, colour by number, spot the difference, word search and a Paint Parade certificate. Answers included.",
        "cover": {"image": "art/cover_series.jpg", "itch_image": "art/itch_series.jpg", "print_image": "art/cover_print.jpg",
                  "prebaked": True, "itch_prebaked": True},   # series covers: python3 books/tools/plink_covers.py plink-G1
        "pages": pages,
        "back": {"title": "One more parade?", "paras": ["Play with Plink in the free game Plink! Paint Parade."], "links": ["ranta46.github.io/paintparade/?s=book-plink-G1"]}}
    json.dump(book, open(os.path.join(ROOT, "book.json"), "w"), indent=1)

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--preset" in args: i = args.index("--preset"); PRESET = args[i + 1]; del args[i:i + 2]
    only = [int(a) for a in args if a.isdigit()] or sorted(PAGES)
    for n in only:
        im = PAGES[n][1]()
        if PRESET == "draft": im = im.resize((AW // 2, AH // 2))
        im.save(os.path.join(HERE, f"p{n:02d}.png")); print("page", n, PAGES[n][0])
    if not [a for a in args if a.isdigit()] or "cover" in args:
        cv = cover_scene(1600, 2560); label(cv, "Colour me in!", 930, 70); cv.save(os.path.join(HERE, "cover.png"))
        cover_scene(1260, 1000).save(os.path.join(HERE, "itch.png")); print("cover + itch")
    write_book(); print("book.json written")
