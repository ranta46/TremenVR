"""Plink 2027 calendar (X25). Plink drawn ONLY by the canonical cairo geometry (goods/line/plink/make_stickers.py =
paintparade plinkDraw) through goods/cards/plink/make_cards.py scene(): the month scenes ARE LINE sticker scenes without
their words, re-rendered as vectors at the preset's scale. Background: parade paper (light, cheap on ink).
Never the Grey (PLINK.md). Usage: python3 make_calendar.py [--preset draft|standard|max]  (or ../build.py)
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import callib as L
spec = importlib.util.spec_from_file_location("cards_plink", os.path.join(HERE, "..", "..", "cards", "plink", "make_cards.py"))
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
M, c8 = K.M, K.c8
ID, NAME, FONT, INK, ACCENT, STYLE, bg = "plink", "Plink", K.FONT, K.INK, K.ACCENT, K.STYLE, K.bg
def S(name, colour): return dict(scene=f"sticker {name}", art=lambda k, n=name: K.scene(n, k), colour=c8(colour))
MONTH_ART = [
 S("happy_new_year", M.YELLOW), S("love_it", M.PINK), S("good_morning", M.ORANGE), S("lets_parade", M.GREEN),
 S("team", M.PINK), S("one_more_parade", M.VIOLET), S("unstoppable", M.BLUE), S("snack_time", M.ORANGE),
 S("you_can_do_it", M.GREEN), S("pop_it", M.RED), S("tea_time", M.BLUE), S("merry_christmas", M.RED),
]
COVER = dict(art=lambda k: K.scene("yes", k))
if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=L.PRESETS)
    ap.add_argument("--part", default="all", choices=["all", "print", "walls"]); a = ap.parse_args()
    if a.part != "walls": L.build_ip(sys.modules[__name__], HERE, a.preset)
    if a.part != "print":
        import wallib; wallib.build_walls(sys.modules[__name__], HERE, a.preset)   # X25b monthly wallpapers
