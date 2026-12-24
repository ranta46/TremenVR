#!/usr/bin/env python3
"""Writes book.json for gloam-H1 from story.py: labels -> shuffled section numbers (1 = start), 'Turn to N' added to every choice."""
import json, os, random
import story
HERE = os.path.dirname(os.path.abspath(__file__))
S = story.S; labels = list(S)
rest = labels[1:]; rng = random.Random(1225); rng.shuffle(rest)
num = {"start": 1, **{l: i + 2 for i, l in enumerate(rest)}}
ALT = {"lake": "The Hush stands over the snow. Far below, little Rook holds up his lamp."}
chapters = [{"id": "intro", "title": "How to Read This Book", "nav": True, "paras": [
    "This is not a normal book. You do not read it from the first page to the last page.",
    "In this book, **you** are the passenger on the last train in Gloamrun. At the end of each numbered part, you choose what to do. Then you turn to the number of your choice. (On a phone or e-reader, just tap it.)",
    "Some choices lead to the morning. Some lead to more night. There are five endings. Only one of them is the best.",
    "Before you start, learn the one rule of Gloamrun. Rook, the conductor, will tell you again. But you should know it now:",
    "**The Hush does not move when it is in the light. It only steps in the dark - when a lamp blinks, or when you blink.**",
    "Ready? Hold the bar."],
    "choices": [{"text": "Start the night. Turn to 1.", "to": "s1"}]}]
for l in sorted(labels, key=lambda x: num[x]):
    v = S[l]; paras = []
    for i, p in enumerate(v["p"]):
        if i in v["spots"]:
            k, alt = v["spots"][i]; paras.append({"image": f"art/{k}.jpg", "alt": alt})
        paras.append(p)
    ch = {"id": f"s{num[l]}", "title": str(num[l]), "nav": l == "start", "paras": paras,
          "choices": [{"text": f"{t} Turn to {num[to]}.", "to": f"s{num[to]}"} for t, to in v["c"]]}
    if v["img"]: ch["image"] = f"art/{v['img']}.jpg"; ch["alt"] = ALT.get(v["img"], v["alt"])
    if v["end"]: ch["ending"] = v["end"]; ch["page_break"] = True
    chapters.append(ch)
book = {"id": "gloam-H1", "kind": "gamebook", "title": "Survive the Night", "subtitle": "A Gloamrun gamebook. You choose. Rook drives.",
        "author": "Lanternfold Studio", "lang": "en", "version": "1.0.0",
        "description": "You wake up on the last train in Gloamrun. The Hush is outside. Choose your way to the morning - 42 parts, 5 endings.",
        "cover": {"image": "art/cover.jpg", "itch_image": "art/itch.jpg", "art_top": 0.2, "itch_art_top": 0.3, "title_color": "#ffe2a8", "focus": [0.5, 0.0]},
        "back": {"title": "Thank you, passenger",
                 "paras": ["You rode the last train with Rook. Did you find all five endings? The best one has the morning in it.",
                           "Rook and the Hush are from the Gloamrun short films by Lanternfold Studio. You can ride the train yourself, too."],
                 "links": ["Play Gloamrun: https://ranta46.github.io/TheHush/?s=book-gloam-H1",
                           "More Gloamrun books: Gloamrun: Night One (webtoon), The Last Train Field Guide",
                           "Made by Lanternfold Studio."]},
        "chapters": chapters}
json.dump(book, open(os.path.join(HERE, "book.json"), "w"), indent=1)
json.dump(num, open(os.path.join(HERE, "section_map.json"), "w"), indent=1)
print({k: num[k] for k in labels if not S[k]["c"]})
