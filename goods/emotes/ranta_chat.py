"""X31 (emotes v1.1.0) - Ranta "chat cut" for small emote sizes (Discord 128 shown at 22-48 px, Twitch 56 / 28).

Why: Ranta is a tall lantern (flame + roof + glass + base + feet). Fitted whole into a square, his face (the glass)
is ~10 px wide at 28 px, eyes ~2 px. Streamer emotes are head-and-shoulders crops for the same reason.

What: the SAME emoji specs and the SAME canon engine (goods/line_emoji/ranta/build.py SPECS -> ranta_engine.draw_ranta,
nothing redrawn, nothing in the engine changed). Only the Ranta layer is cut flat below his face (local y = CUT_Y,
just under mouth + blush; the white die-cut border wraps the flat cut like a bust sticker), then the emoji window is
re-made around the shorter figure, so symbols are pulled in around him exactly like the LINE emoji rule
("never shrink Ranta for a prop"). Flame, roof and whole face stay: his silhouette still reads as Ranta.
Not cut: 'peek' (already a canon cut), the 12 world symbols (no Ranta), the Twitch 112 file and all masters
(full body: big enough to read), animated loops (v1.1 scope = static; see CHANGELOG).
"""
import os, sys, importlib.util
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "line_emoji", "ranta", "build.py")
_spec = importlib.util.spec_from_file_location("ranta_line_emoji_build", SRC)
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
E, M = B.E, B.M

CUT_Y = -104        # engine local units above the feet (mouth bottom ~-126, blush ~-134, glass bottom -44, base -80..-36)
NO_CUT = {"peek"}


def chat_render(sp):
    """B.render with the Ranta layer cut flat below the face. Returns the big working image (die-cut outlined)."""
    back = Image.new("RGBA", (B.CW, B.CH), (0, 0, 0, 0)); front = Image.new("RGBA", (B.CW, B.CH), (0, 0, 0, 0))
    if sp["back"]: sp["back"](back, ImageDraw.Draw(back))
    if sp["hoshi"]: B.hoshi(front, B.FX, B.FY - 600, 380, **sp["hoshi"])
    if sp["front"]: sp["front"](ImageDraw.Draw(front), front)
    if not sp["st"] or sp["name"] in NO_CUT:
        return B.render(sp)
    st = sp["st"]
    rl = Image.new("RGBA", (B.CW, B.CH), (0, 0, 0, 0)); E.draw_ranta(rl, sp["t"], st, shadow=False)
    cut = int(st["y"] + CUT_Y * st["sc"] * st.get("squash", 1.0))
    full = Image.new("RGBA", (B.CW, B.CH), (0, 0, 0, 0)); full.alpha_composite(rl.crop((0, 0, B.CW, cut))); rl = full
    # symbols that sat below the cut (tears, sweat at chin height, motion lines) move up with the shorter window
    rb = rl.getbbox(); side = max(rb[3] - rb[1], rb[2] - rb[0]) * 1.04 + 2 * B.BORDER
    sym = Image.new("RGBA", (B.CW, B.CH), (0, 0, 0, 0)); sym.alpha_composite(back); sym.alpha_composite(front); sb = sym.getbbox()
    rc = (rb[0] + rb[2]) / 2
    if not sb or sp.get("center"): x0 = rc - side / 2
    else:
        sc_ = (sb[0] + sb[2]) / 2
        x0 = rb[0] - B.BORDER - 10 if sc_ > rc + 60 else (rb[2] + B.BORDER + 10 - side if sc_ < rc - 60 else rc - side / 2)
    y1 = rb[3] + B.BORDER + 10; win = (x0, y1 - side, x0 + side, y1)
    back, front = B._place(back, win), B._place(front, win)
    img = Image.new("RGBA", (B.CW, B.CH), (0, 0, 0, 0))
    img.alpha_composite(back); img.alpha_composite(rl); img.alpha_composite(front)
    return M.outline(img, B.BORDER)


def chat_masters(out_dir, size=512, margin=12):
    """render every static emoji that shows Ranta in chat cut -> out_dir/<id>.png (square, transparent). Returns {id: name} of the cut ones."""
    os.makedirs(out_dir, exist_ok=True)
    names = {}
    for i, sp in enumerate(B.SPECS, 1):
        if not sp["st"] or sp["name"] in NO_CUT:
            continue                      # symbols + peek: the LINE emoji master is used unchanged
        big = chat_render(sp)
        B.clean_alpha(B.fit_square(big, size, margin)).save(os.path.join(out_dir, f"{i:03d}.png"), optimize=True)
        names[f"{i:03d}"] = sp["name"]
    return names


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "source", "ranta_chat")
    print(chat_masters(d))
