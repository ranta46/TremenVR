#!/usr/bin/env python3
"""stories.md (the script, source of truth) -> book.json for build_book.py (kind prose)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "stories.md")).read()
src = re.sub(r"<!--.*?-->", "", src, flags=re.S)
parts = re.split(r"\n## ", src)[1:]
IMG = {  # chapter no -> (top image, alt, [(anchor paragraph start, image, alt)])
    1: ("art/s1a.png", "A frosty gray mitten sits in the snow next to Ranta.",
        [("It jumped onto the glowing yarn", "art/s1b.png", "A red mitten slides down a glowing line of yarn from a far roof.")]),
    2: ("art/s2a.png", "A frosty gingerbread cookie lies stiff on its back next to Ranta.",
        [("The cookie jumped. FWOOSH!", "art/s2b.png", "The warm cookie jumps and sprinkle fireworks open in the sky.")]),
    3: ("art/s3a.png", "A frosty scarf flaps on an antenna in the wind, next to Ranta.",
        [("Then it flew.", "art/s3b.png", "The warm scarf flies and paints a ribbon of light across the sky.")]),
    4: ("art/s4a.png", "Ranta leans close to a teddy bear frozen in a block of ice.",
        [("It did not wait a second.", "art/s4b.png", "The warm teddy bear hugs Ranta.")]),
    5: ("art/s5a.png", "Ranta bumps into a hard, cracked rice cake.",
        [("And there, in the big empty place", "art/s5b.png", "The rice cake floats high in the sky and glows like a full moon.")]),
    6: ("art/s6a.png", "Ranta sits in the dark with a tiny blue flame. A star flies back up to the sky.",
        [("Ranta's flame began to grow.", "art/s6b.png", "All of Ranta's friends share their light with him, and his flame is big and bright.")]),
}
chapters = [{"id": "meet", "title": "Meet Ranta", "image": "art/intro.png", "alt": "Ranta the little lantern on his rooftop. A smiling star watches from the sky.",
             "paras": ["Ranta is a little lantern. He lives on a rooftop in a big city.",
                       "Ranta cannot talk. He has no arms. He is a little shy, and he jumps when something surprises him.",
                       "But Ranta has a light. And when he finds someone who is cold, or lost, or alone, he does the one thing he always does.",
                       "He shares it.",
                       "Here are six nights on Ranta's roof. Read one at bedtime, or read them all."]}]
for no, p in enumerate(parts, 1):
    title, body = p.split("\n", 1)
    paras = [x.strip().replace("\n", " ") for x in body.strip().split("\n\n") if x.strip()]
    top, alt, inl = IMG[no]
    for anchor, im, a in inl:
        k = [i for i, x in enumerate(paras) if x.startswith(anchor)]
        assert len(k) == 1, (no, anchor, k)
        paras.insert(k[0], {"image": im, "alt": a})
    ch = {"id": f"s{no}", "title": title.strip(), "image": top, "alt": alt, "paras": paras}
    if paras[-1] == "Glow on.": ch["ending"] = paras.pop()          # the signature line, centered (canon end card)
    chapters.append(ch)
book = {
    "id": "ranta-E1", "kind": "prose", "title": "Little Lights", "subtitle": "Six warm stories about Ranta",
    "author": "Lanternfold Studio", "lang": "en", "version": "1.1.0",
    "description": "Six cozy bedtime stories about Ranta, a shy little lantern who cannot talk but always shares his light.",
    "cover": {"image": "art/cover_series.jpg", "itch_image": "art/itch_series.jpg", "prebaked": True, "itch_prebaked": True, "title_color": "#ffe2a8"},  # tools/ranta_covers.py
    "chapters": chapters,
    "back": {"title": "Glow on", "paras": ["Thank you for reading Little Lights.",
                                          "Every friend in this book is from the Ranta short films. You can watch Ranta, and play with him too."],
             "links": ["Play Ranta's Lantern House: https://ranta46.github.io/paintparade/ranta/?s=book-ranta-E1",
                       "More books: Ranta and the Cold Little Mug (a picture book)",
                       "Made with love by Lanternfold Studio."]},
}
json.dump(book, open(os.path.join(HERE, "book.json"), "w"), indent=1)
print("chapters", len(chapters))
