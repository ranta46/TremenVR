"""Rook & the Hush 2027 calendar (X25). Rook and the Hush drawn ONLY by the canonical film engine
TheHush/film_kit/gloamrun_engine.py (through goods/cards/gloamrun/make_cards.py scene() = the LINE sticker Stage + props).
8 months reuse the card scenes; 4 more (Jun rain, Jul moon night, Sep the honest key, Oct the Hush looms) use the same helpers.
The Hush never speaks and points only once in canon (not here). Needs TheHush cloned next to TremenVR.
Usage: python3 make_calendar.py [--preset draft|standard|max]  (or ../build.py)
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import callib as L
spec = importlib.util.spec_from_file_location("cards_gloamrun", os.path.join(HERE, "..", "..", "cards", "gloamrun", "make_cards.py"))
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
M = K.M
ID, NAME, FONT, INK, ACCENT, STYLE, bg = "gloamrun", "Rook & the Hush", K.FONT, K.INK, K.ACCENT, K.STYLE, K.bg
card = {c["id"]: c for c in K.CARDS}
def C(cid, colour): return dict(scene=f"card {cid}", art=card[cid]["art"], colour=colour)
seq = K.seq
JUN = lambda k: K.scene(k, pose="idle", look=-0.3, beak=0.2,
        props=seq(lambda s: M.drops(s, -200, -330, 1.3, 1), lambda s: M.drops(s, 170, -380, 1.2, 1), lambda s: M.drops(s, 230, -230, 1.0, 1), lambda s: M.drops(s, -240, -180, 0.9, 1)))
JUL = lambda k: K.scene(k, pose="ahead", look=-0.4,
        props=seq(lambda s: M.star(s, 200, -340, 34), lambda s: M.sparkle(s, 150, -250, 18, K.PALE), lambda s: M.star(s, -190, -340, 22, K.PALE), lambda s: M.sparkle(s, -240, -230, 16, K.PALE), lambda s: M.star(s, 260, -190, 16)))
SEP = lambda k: K.scene(k, pose="idle", look=0.2, eye=1.3, props=lambda s: (M.key_whirl(s), M.sparkle(s, 200, -300, 20)))
def OCT(k):
    """= make_stickers.hush_and_rook() re-drawn at the preset scale (Rook hides, lamp dimmed (eye 0.35 canon hiding rule),
    the Hush mask looms behind; no upscaling)"""
    from PIL import Image
    f = 1.75 * k
    h = M.hush_img(hand="shh", eye=1.0, fade=0.05, sc=1.7 * f)
    can = Image.new("RGBA", (h.width + int(900 * f), h.height + int(300 * f)), (0, 0, 0, 0)); can.alpha_composite(h, (0, 0))
    M.G.draw_rook(can, 0.3, M.G.rook(x=h.width + int(300 * f), y=can.height - int(20 * f), sc=3.4 * f, face=-1, pose="shh", look=0.3, eye=0.35))
    return M.trim(can)
MONTH_ART = [
 C("07_happy_new_year", (255, 170, 60)), C("01_thank_you", K.TIE), C("04_good_luck", (90, 190, 130)), C("08_all_aboard", K.BRASS),
 C("02_happy_birthday", K.TIE), dict(scene="rain on the platform", art=JUN, colour=(110, 160, 230)),
 dict(scene="star night, looking ahead (the sky moon is the background's)", art=JUL, colour=(90, 100, 190)), C("03_congrats", (255, 150, 50)),
 dict(scene="the honest key spins", art=SEP, colour=K.BRASS), dict(scene="hiding: lamp dimmed, the Hush looms", art=OCT, colour=(120, 110, 170)),
 C("05_take_care", (110, 150, 230)), C("06_happy_holidays", K.TIE),
]
COVER = dict(art=lambda k: K.scene(k, pose="wave", look=0.3, beak=0.6, behind=K.hush_behind,
        props=seq(lambda s: M.star(s, 210, -330, 26), lambda s: M.sparkle(s, 250, -220, 16, K.PALE))))
if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=L.PRESETS)
    ap.add_argument("--part", default="all", choices=["all", "print", "walls"]); a = ap.parse_args()
    if a.part != "walls": L.build_ip(sys.modules[__name__], HERE, a.preset)
    if a.part != "print":
        import wallib; wallib.build_walls(sys.modules[__name__], HERE, a.preset)   # X25b monthly wallpapers
