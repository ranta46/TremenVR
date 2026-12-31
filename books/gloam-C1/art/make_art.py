#!/usr/bin/env python3
"""gloam-C1 "Gloamrun: Night One" - webtoon panels from the rendered Gloamrun films (no Blender, no redraw).

Each panel = one frame of a film in ranta-videos/gloamrun/films (1080x1920), cropped to the clean band between the
burned-in hook text (top, y < ~370-420) and the subtitle bar (y ~1385-1555), or down to the bottom when the frame has no
subtitle. Rook's lines are drawn as speech bubbles (whisper = dashed); the Hush never speaks (canon). SFX = its footstep.
Writes art/p/eN_MM.png and ../book.json.

  python3 books/gloam-C1/art/make_art.py [--videos /path/to/ranta-videos] [--json-only]
"""
import json, os, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FONTS = os.path.join(ROOT, "..", "tools", "fonts")
VID = sys.argv[sys.argv.index("--videos") + 1] if "--videos" in sys.argv else os.path.join(ROOT, "..", "..", "..", "ranta-videos")
JSON_ONLY = "--json-only" in sys.argv  # rewrite book.json (alt text etc.) without re-rendering the panels
FR = os.path.join(HERE, "frames"); OUT = os.path.join(HERE, "p"); os.makedirs(FR, exist_ok=True); os.makedirs(OUT, exist_ok=True)

def fnt(name, s): return ImageFont.truetype(os.path.join(FONTS, name), s)

def frame(film, t):
    p = os.path.join(FR, f"f{film}_{t}.png")
    if not os.path.exists(p):
        src = os.path.join(VID, "gloamrun", "films", f"gloamrun_film{film}_9x16.mp4")
        subprocess.run(["nice", "ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", p], check=True)
    return Image.open(p).convert("RGB")

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and d.textlength(cur + " " + w, font=f) > maxw: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return lines + [cur]

def bubble(im, text, cx, cy, tail=None, whisper=False, maxw=560):
    d = ImageDraw.Draw(im)
    f = fnt("ComicRelief-Regular.ttf" if whisper else "ComicRelief-Bold.ttf", 46 if whisper else 52)
    lines = wrap(d, text, f, maxw); lh = int(f.size * 1.25)
    while len(lines) > 1 and maxw > 200:  # balance: narrowest box with the same number of lines
        l2 = wrap(d, text, f, maxw - 20)
        if len(l2) > len(lines): break
        maxw -= 20; lines = l2
    tw = max(d.textlength(l, font=f) for l in lines); th = lh * len(lines)
    px, py = 46, 30; w, h = tw + 2 * px, th + 2 * py
    x0, y0 = int(cx - w / 2), int(cy - h / 2); x0 = max(14, min(im.width - 14 - w, x0)); y0 = max(14, min(im.height - 14 - h, y0))
    x1, y1 = x0 + w, y0 + h; fill = (252, 250, 244) if not whisper else (232, 236, 246); ink = (24, 20, 34)
    if tail:  # tail from the bubble edge toward the speaker
        bx, by = (x0 + x1) / 2, (y0 + y1) / 2; tx, ty = tail
        ang = math.atan2(ty - by, tx - bx); nx, ny = -math.sin(ang), math.cos(ang); k = 26
        L = math.hypot(tx - bx, ty - by); ex, ey = bx + (tx - bx) * min(1, (L - 10) / L), by + (ty - by) * min(1, (L - 10) / L)
        poly = [(bx + nx * k, by + ny * k), (bx - nx * k, by - ny * k), (ex, ey)]
        d.polygon(poly, fill=fill); d.line([poly[0], poly[2], poly[1]], fill=ink, width=5)
    d.rounded_rectangle((x0, y0, x1, y1), radius=min(60, h // 2), fill=fill)
    if whisper:  # dashed outline = whisper
        r = min(60, h // 2); per = 2 * (w + h)
        for (a, b) in [((x0 + r, y0), (x1 - r, y0)), ((x0 + r, y1), (x1 - r, y1)), ((x0, y0 + r), (x0, y1 - r)), ((x1, y0 + r), (x1, y1 - r))]:
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L // 30))
            for i in range(0, n, 2):
                p0 = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); p1 = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
                d.line([p0, p1], fill=ink, width=5)
        for (cx_, cy_, st) in [(x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)]:
            for a in range(st, st + 90, 30): d.arc((cx_ - r, cy_ - r, cx_ + r, cy_ + r), a, a + 15, fill=ink, width=5)
    else:
        d.rounded_rectangle((x0, y0, x1, y1), radius=min(60, h // 2), outline=ink, width=5)
    if tail:  # re-cover the tail root inside the bubble
        d.polygon([(bx + nx * (k - 6), by + ny * (k - 6)), (bx - nx * (k - 6), by - ny * (k - 6)), (bx + (ex - bx) * .3, by + (ey - by) * .3)], fill=fill)
    y = y0 + py
    for l in lines:
        d.text((x0 + (w - d.textlength(l, font=f)) / 2, y), l, font=f, fill=(70, 70, 96) if whisper else ink); y += lh
    return (x0, y0, x1, y1)

def sfx(im, text, x, y, size=150, rot=-8, color=(236, 240, 250)):
    f = fnt("Anton-Regular.ttf", size); d = ImageDraw.Draw(im)
    w = int(d.textlength(text, font=f)) + 60; h = int(size * 1.6)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((30, 10), text, font=f, fill=color + (255,), stroke_width=max(6, size // 16), stroke_fill=(16, 12, 26, 255))
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC); base = im.convert("RGBA"); base.alpha_composite(lay, (int(x), int(y))); return base.convert("RGB")

# (film, time, y0, y1, caption, bubbles[(text, cx, cy, tail, whisper)], sfx[(text, x, y, size, rot)], alt)
EP = [
 ("Episode 1: The Window", "To be continued: the train stopped. Did the Hush?", [
  (52, 14.5, 370, 1370, "Gloamrun is a land of very long nights. One last train still runs, from light to light. You are on it.", [], [], "The last train rolls out under a stone gate in the snow. Its windows are lit."),
  (43, 15.0, 370, 1920, "This is Rook, the conductor. He is a brass bird. The key on his back never stops.", [("Tickets, please! Thank you, folks.", 680, 300, (330, 820), False)], [], "Rook, seen from behind, looks out of the train window."),
  (43, 0.5, 420, 1375, "Then the window shakes. It is not the wind.", [("...Huh?", 190, 560, (260, 760), True)], [], "A huge white face looks in at the window."),
  (43, 8.0, 370, 1375, "The Hush. The night has a face. When it comes, every light and every sound goes out.", [], [], "The Hush, finger at its mouth."),
  (43, 6.5, 370, 1375, None, [("Wait. It moved when my lamp blinked!", 250, 470, (430, 770), False)], [], "Rook in front of the Hush."),
  (43, 4.0, 370, 1375, None, [("Lamps out, folks! Hide with me.", 330, 330, (585, 600), False)], [], "The long passenger car."),
  (43, 10.0, 370, 1375, "Dark. Then one sound. Its step.", [], [("THUMP.", 250, 330, 190, -6)], "All black."),
  (43, 11.5, 370, 1375, None, [("...Don't move.", 800, 360, (700, 640), True)], [], "Rook's cap, very close. The Hush's white face is right behind him."),
  (43, 13.6, 370, 1920, "Its eyes look. And look. You hold your breath.", [], [], "The Hush's eyes at the window, Rook below."),
  (43, 14.6, 370, 1920, "Then the window is empty.", [], [], "The empty window. Rook stands below it."),
  (43, 16.0, 370, 1375, None, [("Hmph. Too slow.", 250, 150, (430, 330), False)], [], "Rook turns his beak up."),
  (43, 20.5, 370, 1920, "But the key on his back turns fast. Very fast.", [], [("TIK TIK TIK", 20, 690, 110, 10)], "Rook, close. His key turns fast."),
  (43, 21.0, 370, 1920, None, [("...Not a word.", 270, 160, (470, 520), True)], [], "Rook looks right at you."),
  (45, 0.5, 420, 1375, "Far out in the snow, the train slows down. Then it stops.", [], [], "Rook at the back of the stopped train. The empty track runs far behind."),
 ]),
 ("Episode 2: You Watch It", "To be continued: where is Rook?", [
  (45, 4.0, 370, 1920, "It stands on the line. Right behind the last car.", [("Hold still. It's on the tracks.", 270, 330, (310, 720), False)], [], "The Hush behind the last car."),
  (45, 5.5, 370, 1375, None, [("It only steps when I blink.", 830, 560, (640, 800), False)], [], "Rook and the Hush."),
  (45, 6.5, 370, 1375, None, [("But my eye blinks. I can't stop it.", 830, 400, (720, 790), False)], [], "Rook, worried, very close. The Hush's face is right behind him."),
  (45, 7.0, 370, 1375, "Rook looks at you. Only at you.", [("So YOU watch it. Don't look away.", 270, 450, (430, 800), False)], [], "Rook looks at you for help. The Hush's face is right behind him."),
  (45, 9.0, 370, 1375, None, [("See? You're holding it still.", 800, 720, (340, 860), False)], [], "The Hush stays still at the window. Rook's cap is at the bottom."),
  (45, 12.5, 370, 1375, "Your eyes burn. You do not blink.", [("...Don't move.", 300, 170, (420, 600), True)], [], "Rook's cap, very close, under the Hush's big eye."),
  (45, 14.0, 370, 1920, None, [("Keep watching. We're going!", 280, 330, (330, 760), False)], [("CHUFF", 640, 1230, 120, -4)], "Rook at the back window. The Hush is still right behind the train."),
  (45, 16.0, 370, 1920, "It gets small. Smaller. But the Hush never gives up.", [], [], "The Hush far behind on the tracks."),
  (48, 1.0, 420, 1375, "Next station. The train must stop for water. And the Hush is back.", [("It wants the train. Not tonight.", 760, 800, (180, 840), False)], [], "The Hush's face fills a high window. Rook is at the edge."),
  (48, 5.0, 370, 1920, "Rook walks away from the train. Alone.", [("Hey, big face! Over here!", 560, 260, (900, 560), False)], [], "Rook at the far end of the long station walkway."),
  (48, 6.5, 370, 1375, "Blink. Step. Blink. Step. It follows HIS lamp, away from you.", [], [("THUMP.", 560, 760, 150, -8)], "The Hush's face, very close."),
  (48, 8.0, 370, 1920, None, [("That's it. Follow my blinks.", 520, 1250, (1070, 1180), False)], [], "The Hush looks in at a far window of the walkway."),
  (48, 11.0, 370, 1920, "Then his lamp goes dark. All dark.", [], [], "Almost all dark. Rook's shape, and the Hush's eye at a window."),
 ]),
 ("Episode 3: The Tunnel", "End of Night One. Night Two is coming.", [
  (48, 14.0, 370, 1920, "Rook runs back in the dark. No lamp. Not one sound.", [], [], "Rook runs down the dark walkway. The Hush's face is at the windows."),
  (48, 16.0, 370, 1920, "Behind him, the Hush stands still. It lost him.", [], [], "The Hush stands behind the station. Its face looks over the roof."),
  (48, 17.0, 370, 1375, None, [("Six steps. Not one on the train.", 840, 220, (720, 360), False)], [], "Rook, back on the train, very close."),
  (52, 0.5, 420, 1920, "The last train runs on, through the snow.", [("Full steam!", 330, 1130, (560, 700), False)], [], "The train runs with steam. Rook rides at the back."),
  (52, 5.5, 370, 1920, "But it comes back. Now it is bigger than the hills.", [("It steps when my lamp blinks.", 600, 1290, (760, 940), False)], [], "The Hush, giant now, stands beside the small train."),
  (52, 3.0, 420, 1375, "Ahead: a tunnel in the cliff. Small. Very small.", [("Hold the bar. Ten more feet.", 270, 260, (420, 420), False)], [], "Rook at the window."),
  (52, 8.0, 370, 1375, "Inside the tunnel, Rook puts out his lamp.", [("...Don't move.", 330, 260, (520, 600), True)], [], "Rook's cap in the dark tunnel, very close."),
  (52, 11.0, 370, 1375, None, [("It's too big for our tunnel.", 760, 900, (1060, 990), False)], [], "The Hush's face at the tunnel mouth, very close."),
  (52, 12.0, 370, 1375, "It steps. Its face hits the stone. It cannot follow.", [], [("THUMP!", 560, 40, 170, 8)], "The Hush stuck at the tunnel."),
  (52, 16.5, 370, 1375, None, [("Seven steps. Did you get seven?", 250, 860, (430, 690), False)], [], "Rook turns to you, very close."),
  (52, 18.5, 370, 1920, None, [("Hmph. Too slow.", 230, 450, (460, 330), False)], [("TIK TIK TIK", 10, 660, 100, 10)], "Rook turns his beak up. His key turns fast."),
  (52, 20.5, 370, 1920, None, [("...Not a word.", 250, 430, (440, 300), True)], [], "Rook lifts his wing across his front."),
  (52, 23.0, 440, 1380, "The train stops for the night. Then something taps the last door.", [("...Tomorrow. It knows our door.", 540, 880, None, True)], [], "One pale eye at the last door."),
 ]),
]


def main():
    episodes = []
    for e, (title, end, panels) in enumerate(EP, 1):
        out = []
        for i, (film, t, y0, y1, cap, bubs, sf, alt) in enumerate(panels, 1):
            fn = f"e{e}_{i:02d}.jpg"
            if not JSON_ONLY:
                im = frame(film, t).crop((0, y0, 1080, y1))
                for s in sf: im = sfx(im, s[0], s[1], s[2], s[3], s[4])
                for b in bubs: bubble(im, b[0], b[1], b[2], b[3], b[4])
                im.save(os.path.join(OUT, fn), quality=93)
            p = {"image": f"art/p/{fn}", "alt": alt + (" Sound: " + " ".join(s[0] for s in sf).rstrip(".!") + "." if sf else "") + (" Rook: " + " ".join(b[0] for b in bubs) if bubs else "")}
            if cap: p["caption"] = cap
            if bubs: p["speech"] = " ".join(b[0] for b in bubs)
            out.append(p)
        episodes.append({"title": title, "end": end, "panels": out})
    # cover art: Rook small, the Hush huge behind the last car (full frame, no burned text in the lower 80%)
    if not JSON_ONLY:
        frame(45, 4.0).crop((0, 380, 1080, 1920)).save(os.path.join(HERE, "cover.jpg"), quality=93)
        frame(52, 12.0).crop((0, 380, 1080, 1240)).save(os.path.join(HERE, "itch.jpg"), quality=93)
    book = {"id": "gloam-C1", "kind": "webtoon", "title": "Gloamrun: Night One",
            "subtitle": "A webtoon in 3 episodes. Don't blink.", "author": "Lanternfold Studio", "lang": "en", "version": "1.2.1",
            "description": "In Gloamrun the nights last for years. The Hush, a giant with a white face, only moves when the lamp blinks. Rook, the brass conductor of the last train, has to get you home.",
            "cover": {"image": "art/cover_series.jpg", "prebaked": True, "itch_image": "art/itch_series.jpg", "itch_prebaked": True, "title_color": "#ffe2aa"},
            "episodes": episodes,
            "back": {"title": "Thank you for riding!", "paras": ["Rook and the Hush star in Gloamrun. It is a free game and a film series by Lanternfold Studio."],
                     "links": ["Play: ranta46.github.io/TheHush/?s=book-gloam-C1"]}}
    json.dump(book, open(os.path.join(ROOT, "book.json"), "w"), indent=1)
    print(sum(len(e["panels"]) for e in episodes), "panels")

if __name__ == "__main__":
    main()
