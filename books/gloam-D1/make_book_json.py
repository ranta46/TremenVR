#!/usr/bin/env python3
"""story.md (the script, source of truth) -> book.json for build_book.py (kind prose)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = re.sub(r"<!--.*?-->", "", open(os.path.join(HERE, "story.md")).read(), flags=re.S)
parts = re.split(r"\n## ", src)[1:]
IMG = {  # chapter no -> (top image, alt, [(anchor paragraph start, image, alt)])
    1: ("art/c1_lamps.jpg", "Rook the brass crow conductor stands on the platform by an open box. He holds a small white lamp. Lights hang over the town behind him.", []),
    2: ("art/c2_window.jpg", "The white mask of the Hush is at the train window, a long finger at its mouth. Rook stands in front.",
        [("The Hush was not at the window any more.", "art/c2_glass.jpg", "The Hush's huge white face fills the whole window. Its long white finger is at its mouth.")]),
    3: ("art/c3_far.jpg", "Far down the line, between black pines, the Hush stands still. Rook watches from the train.",
        [("The snowman's lamp shone down the line.", "art/c3_snowman.jpg", "Rook and a snowman in a top hat stand in the snow by a crossing sign. The huge Hush leans in close beside them, its finger at its mouth.")]),
    4: ("art/c4_aisle.jpg", "The long aisle of the old train, with green seats, a red carpet and lamps in the ceiling. Rook walks his rounds.", []),
    5: (None, None, []),
    6: ("art/c6_above.jpg", "The giant Hush bends low over a little red engine in the snow. Rook stands small next to it, under a line of lamps.", []),
    7: ("art/c7_tunnel.jpg", "The train comes out of a dark stone tunnel into the snow.", []),
    8: ("art/c8_sink.jpg", "In the first pale morning light, the Hush sinks down.", []),
    9: ("art/c9_hmph.jpg", "Rook lifts his beak and looks away. Hmph. Behind him is the edge of the white Hush.",
        [("That night, the last train left", "art/c9_morning.jpg", "A small station hut by the line on a wide white plain in the morning. Mountains are far away. Dark blue shadows lie on the snow.")]),
}
chapters = [{"id": "board", "title": "Before You Board", "paras": [
    "This is a story about the last train in Gloamrun, a land where the night is very long.",
    "The conductor of the train is Rook, a brass crow with a red signal lamp for an eye. Out in the dark walks the Hush, a tall thing with a white face. It eats the light, and it eats the sound.",
    "There is one rule on the last train. Rook will tell you in Chapter 1. Remember it.",
    "Hold the bar."]}]
for no, p in enumerate(parts, 1):
    title, body = p.split("\n", 1)
    paras = [x.strip().replace("\n", " ") for x in body.strip().split("\n\n") if x.strip()]
    top, alt, inl = IMG[no]
    for anchor, im, a in inl:
        k = [i for i, x in enumerate(paras) if x.startswith(anchor)]
        assert len(k) == 1, (no, anchor, k)
        paras.insert(k[0], {"image": im, "alt": a})
    ch = {"id": f"c{no}", "title": title.strip(), "paras": paras}
    if top: ch.update(image=top, alt=alt)
    if paras[-1] == '"Hold the bar."': ch["ending"] = paras.pop()
    chapters.append(ch)
book = {
    "id": "gloam-D1", "kind": "prose", "title": "Hold the Bar", "subtitle": "A Gloamrun novella about Rook, the last train and the Hush",
    "author": "Lanternfold Studio", "lang": "en", "version": "1.1.3",
    "description": "One long night on the last train in Gloamrun. Rook the brass crow must bring 41 passengers to the morning - with the Hush one step behind.",
    "cover": {"image": "art/cover_series.jpg", "prebaked": True, "itch_image": "art/itch_series.jpg", "itch_prebaked": True, "title_color": "#ffe2aa"},
    "chapters": chapters,
    "back": {"title": "Thank you, passenger", "paras": [
        "You rode the whole night with Rook. Every passenger made it home.",
        "Rook and the Hush are from the Gloamrun short films by Lanternfold Studio. The Hush is still out there. You can ride the train yourself."],
        "links": ["Play Gloamrun: https://ranta46.github.io/TheHush/?s=book-gloam-D1",
                  "More Gloamrun books: Gloamrun: Night One (webtoon), The Last Train Field Guide, Survive the Night (gamebook)",
                  "Made by Lanternfold Studio."]},
}
json.dump(book, open(os.path.join(HERE, "book.json"), "w"), indent=1)
print("chapters", len(chapters))
