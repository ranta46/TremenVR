"""store/SNS preview: all stickers playing together in one looping GIF (6x4 grid, 160x135, 4 s) -> preview.gif
python3 preview.py   (GIF = 1-bit alpha, so it is drawn on the cream studio colour; not an upload file)"""
import os
from PIL import Image, ImageSequence
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "stickers")
fs = sorted(f for f in os.listdir(D) if f[:3].isdigit()); T, TH, COLS, STEP = 160, 135, 6, 100       # 100 ms per GIF frame
def timeline(f):
    im = Image.open(os.path.join(D, f))
    seq = [(x.convert("RGBA").resize((T, TH), Image.LANCZOS), x.info["duration"]) for x in ImageSequence.Iterator(im)]
    out, t, k, acc = [], 0, 0, seq[0][1]
    while t < 4000:
        while t >= acc: k = (k + 1) % len(seq); acc += seq[k][1]
        out.append(seq[k][0]); t += STEP
    return out
tl = [timeline(f) for f in fs]; rows = (len(fs) + COLS - 1) // COLS; frames = []
for n in range(len(tl[0])):
    c = Image.new("RGBA", (COLS * T + 20, rows * TH + 20), (255, 246, 228, 255))
    for i, s in enumerate(tl): c.alpha_composite(s[n], (10 + (i % COLS) * T, 10 + (i // COLS) * TH))
    frames.append(c.convert("RGB"))
frames[0].save(os.path.join(H, "preview.gif"), save_all=True, append_images=frames[1:], duration=STEP, loop=0, optimize=True)
print("preview.gif", len(frames), "frames", os.path.getsize(os.path.join(H, "preview.gif")) // 1024, "KB")
