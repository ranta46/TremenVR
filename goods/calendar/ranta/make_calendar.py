"""Ranta 2027 calendar (X25). Ranta drawn ONLY by the canonical ranta_engine (through goods/cards/ranta/make_cards.py
scene(): engine via goods/pod/ranta/make_pod.py + LINE sticker props, warm lit glass). 8 months reuse the card scenes,
4 seasonal scenes (Apr walk, Jun rain, Jul Hoshi night, Sep snack) are written here with the same helpers.
Background: Ranta's night rooftop (CANON). Usage: python3 make_calendar.py [--preset draft|standard|max]  (or ../build.py)
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import callib as L
spec = importlib.util.spec_from_file_location("cards_ranta", os.path.join(HERE, "..", "..", "cards", "ranta", "make_cards.py"))
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
M, E, FX, FY = K.M, K.E, K.FX, K.FY
ID, NAME, FONT, INK, ACCENT, STYLE, bg = "ranta", "Ranta", K.FONT, K.INK, K.ACCENT, K.STYLE, K.bg
card = {c["id"]: c for c in K.CARDS}
def C(cid, colour): return dict(scene=f"card {cid}", art=card[cid]["art"], colour=colour)

def rain(d, img, T, u):
    for x, y, s in ((430, 560, 46), (560, 780, 34), (1240, 520, 50), (1330, 760, 36), (1060, 430, 30), (380, 900, 28)):
        X, Y = T(K.px_(x), y); M.drop(d, X, Y, s * u, M.BLUE)
APR = lambda k: K.scene(k, dict(mouth="grin", walking=True, walk=1.2, lean=0.3, flame=1.3),
        front=K.seq(K.P(M.heart, 1230, 600, 50, M.PINK, .3), K.P(M.heart, 1320, 800, 36, M.PINK, -.2), K.P(M.sparkle, 470, 620, 50), K.P(M.sparkle, 1080, 450, 34)))
JUN = lambda k: K.scene(k, dict(mouth="smile", flame=1.0, looky=-0.5, lookx=0.2), front=rain)
JUL = lambda k: K.scene(k, dict(mouth="grin", flame=1.3, looky=-0.55, lookx=0.45, x=FX - 150),
        back=lambda img, T, u: K.hoshi(img, T, u, 1240, 520, 150, rot=-0.2),
        front=K.seq(K.P(M.sparkle, 430, 520, 55), K.P(M.sparkle, 560, 380, 34), K.P(M.sparkle, 1380, 860, 36)))
SEP = lambda k: K.scene(k, dict(mouth="grin", lookx=0.7, looky=0.3, x=FX - 220), front=K.seq(K.P(M.cookie, 1250, 1170, 150), K.P(M.sparkle, 1290, 700, 40)))

MONTH_ART = [
 C("07_happy_new_year", (255, 170, 60)),
 C("01_thank_you", M.PINK),
 C("04_good_luck", M.GREEN),
 dict(scene="spring walk (lets_go pose + hearts)", art=APR, colour=M.PINK),
 C("02_happy_birthday", M.ORANGE),
 dict(scene="rain drops (Ranta looks up, still glowing)", art=JUN, colour=M.BLUE),
 dict(scene="summer night with Hoshi", art=JUL, colour=(90, 110, 210)),
 C("03_congrats", M.ORANGE),
 dict(scene="snack time (cookie)", art=SEP, colour=(200, 130, 60)),
 C("08_glow_on", (232, 120, 40)),
 C("05_take_care", M.PINK),
 C("06_happy_holidays", (90, 150, 220)),
]
COVER = dict(art=lambda k: K.scene(k, dict(mouth="grin", flame=1.4, glassb=1.05),
        back=lambda img, T, u: K.hoshi(img, T, u, 430, 520, 110, rot=0.15),
        front=K.seq(K.P(M.sparkle, 1230, 600, 45), K.P(M.spark, 1110, 840, 60), K.lantern(1220, 4.2))))

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard", choices=L.PRESETS)
    ap.add_argument("--part", default="all", choices=["all", "print", "walls"]); a = ap.parse_args()
    if a.part != "walls": L.build_ip(sys.modules[__name__], HERE, a.preset)
    if a.part != "print":
        import wallib; wallib.build_walls(sys.modules[__name__], HERE, a.preset)   # X25b monthly wallpapers
