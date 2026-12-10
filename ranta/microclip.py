"""SPREAD ENGINE micro-clip (2026-12-10): cut the ONE moment of a short that works out of context into a 4-8 s vertical
loop with its word big on screen - the unit people repost, stitch, use as a reaction and quote.
  python3 microclip.py <vertical_or_16x9.mp4> <t0> <t1> "<WORD>" <out.mp4>
  from microclip import make;  make(src, t0, t1, word, out)
- keeps original sound (the signature sound must be inside t0..t1)
- 16:9 input -> centre 9:16 crop; vertical input stays full frame
- word: 1-4 easy English words, big white with dark outline, top third, whole clip
- LANTERNFOLD watermark only (no end ident: the clip must loop cleanly)
"""
import os, sys, json, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

FONTS = ["/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/seguibl.ttf"]
W, H = 1080, 1920


def _font(size):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def _word_png(path, word):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    words = word.split(); lines = [word] if len(words) <= 2 else [" ".join(words[:(len(words) + 1) // 2]), " ".join(words[(len(words) + 1) // 2:])]
    size = 150; f = _font(size)
    while max(d.textlength(t, font=f) for t in lines) > W * 0.88 and size > 60:
        size -= 6; f = _font(size)
    y = int(H * 0.13)
    for t in lines:
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=(255, 255, 255), stroke_width=max(6, size // 9), stroke_fill=(8, 10, 20))
        y += int(size * 1.15)
    im.save(path)


def make(src, t0, t1, word, out):
    t0, t1 = float(t0), float(t1)
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", src]).decode())
    w, h = j["streams"][0]["width"], j["streams"][0]["height"]
    fit = f"scale={W}:{H}" if h > w else f"crop=ih*9/16:ih,scale={W}:{H}:flags=lanczos"
    tmp = tempfile.mkdtemp(); wp = os.path.join(tmp, "word.png"); _word_png(wp, word)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-i", wp, "-filter_complex",
                    f"[0:v]{fit},setsar=1,fps=30[b];[b][1:v]overlay=0:0,format=yuv420p[v];[0:a]afade=t=in:d=0.05,afade=t=out:st={max(0, t1 - t0 - 0.08)}:d=0.08[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", out], check=True)
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lanternfold
        lanternfold.brand(out, out, watermark=True, ident=False)
    except Exception as e:
        print("brand failed (clip kept):", e)
    return out


if __name__ == "__main__":
    make(*sys.argv[1:6])
