"""Build one RANTA episode end-to-end.
  python3 build.py episodes/ep02.py --check              # canon lint only
  python3 build.py episodes/ep02.py --preview 0,2,5,12,20  # QA contact sheet (vertical, as posted)
  python3 build.py episodes/ep02.py                      # full build -> out/
Outputs (out/): ranta_epNN_16x9.mp4, ranta_epNN_9x16.mp4, ranta_epNN_poster.jpg, ranta_epNN_meta.json
"""
import sys, os, json, math, importlib.util, subprocess
from multiprocessing import Process
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ranta_engine as E
import ranta_sound as S
from PIL import Image, ImageDraw
import numpy as np

def load(path):
    spec = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(path))[0], path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def canon_check(ep):
    """Guards the character canon. Raises on violation."""
    errs = []
    for k in ("EP_NO", "EP_TITLE", "SYNOPSIS", "DUR"):
        if not hasattr(ep, k): errs.append(f"missing {k}")
    card = E.TITLE_LEN if getattr(ep, "END_CARD", True) else 0.0   # R1 2026-12-31: no-card episodes
    story = ep.DUR - card
    if not (12 <= story <= 35): errs.append(f"story length is {story:.1f}s; must be 12-35s (plus {E.TITLE_LEN}s end card). Length test since 2026-12-28 (owner 12-22: length may change by data).")
    # Hook rule (2026-09-29): Ranta is on screen from the first frame. No empty establishing shot.
    for i in range(0, 13):
        t = i / 12; st0 = ep.ranta_state(t)
        if not (250 <= st0["x"] <= 2310): errs.append(f"t={t:.2f}: Ranta must be on screen from the first second (x={st0['x']:.0f})"); break
    cap = getattr(ep, "CAPTION", None)
    if cap and len(cap) > 40: errs.append("CAPTION too long (max 40 chars; it is shown for about 2 seconds)")
    # Language rule (森さん, 2026-09-28): all text in the video and in its title is simple English.
    note = getattr(ep, "END_NOTE", None)
    if note and len(note) > 34: errs.append("END_NOTE too long (max 34 chars; it sits at the bottom of the end card)")
    for k in ("EP_TITLE", "CAPTION", "SYNOPSIS", "END_NOTE"):
        v = getattr(ep, k, None)
        if v:
            try: E.check_english(v)
            except ValueError as e: errs.append(f"{k}: {e}")
    if len(str(getattr(ep, "EP_TITLE", ""))) > 32: errs.append("EP_TITLE too long (max 32 chars, keep it short and simple)")
    blinks = 0; last_blink = 0
    for i in range(int(story * 12)):
        t = i / 12; st = ep.ranta_state(t)
        if st.get("sc") != 1.25 and not st.get("allow_scale"): errs.append(f"t={t:.1f}: sc must stay 1.25"); break
        if st.get("mouth") not in E.MOUTHS: errs.append(f"t={t:.1f}: mouth '{st.get('mouth')}' not canon {E.MOUTHS}"); break
        if st["x"] > -280 and not (0.3 <= st.get("flame", 1) <= 1.8): errs.append(f"t={t:.1f}: flame {st.get('flame'):.2f} outside 0.3-1.8"); break
        if st.get("sad", 0) > 0.05 and st.get("mouth") not in ("sad", "o", "line"): errs.append(f"t={t:.1f}: sad flame needs sad face"); break
        extra = set(st) - set(E.RANTA_DEFAULT) - {"allow_scale"}
        if extra: errs.append(f"unknown ranta keys {extra} (no new body parts)"); break
        if st.get("blink", 0) > 0.5 and t - last_blink > 0.5: blinks += 1; last_blink = t
    for k in ("END_TEXT",):
        for v in (getattr(ep, k, None) or ()):
            try: E.check_english(v)
            except ValueError as e: errs.append(f"{k}: {e}")
    if blinks < story / 6: errs.append(f"too few blinks ({blinks}); canon is every 3-4s")
    if errs: raise SystemExit("CANON CHECK FAILED:\n  " + "\n  ".join(errs))
    print("canon check: OK")

def _part(path, out, lo, hi, orient="h"):
    ep = load(path); E.render_range(ep, out, lo, hi, orient)

def main():
    path = sys.argv[1]; ep = load(path)
    canon_check(ep)
    if "--check" in sys.argv: return
    tag = f"ranta_ep{ep.EP_NO:02d}"
    out = os.path.join(HERE, "out"); tmp = os.path.join(HERE, "tmp", tag); os.makedirs(out, exist_ok=True); os.makedirs(tmp, exist_ok=True)
    if "--preview" in sys.argv:
        times = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
        print(E.preview(ep, times, tmp, "v")); return
    nf = int(ep.DUR * E.FPS)
    ph, pv = os.path.join(tmp, "h.mp4"), os.path.join(tmp, "v.mp4")
    ps = [Process(target=_part, args=(path, ph, 0, nf, "h")), Process(target=_part, args=(path, pv, 0, nf, "v"))]
    for p in ps: p.start()
    snd = S.Score(ep.DUR); ep.score(snd); wav = os.path.join(tmp, "audio.wav"); snd.write(wav)
    for p in ps: p.join()
    h = os.path.join(out, f"{tag}_16x9.mp4"); v = os.path.join(out, f"{tag}_9x16.mp4")
    for src, dst in ((ph, h), (pv, v)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", wav, "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", dst], check=True)
        import lanternfold; lanternfold.safe_brand(dst)   # LANTERNFOLD STUDIO watermark + 1 s ident (2026-12-07)
    poster = os.path.join(out, f"{tag}_poster.jpg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(getattr(ep, "POSTER_T", ep.DUR - (E.TITLE_LEN if getattr(ep, "END_CARD", True) else 0) - 2)), "-i", h, "-frames:v", "1", "-q:v", "3", poster], check=True)
    meta = dict(ep_no=ep.EP_NO, title=ep.EP_TITLE, synopsis=ep.SYNOPSIS, duration=ep.DUR + 1.0,
                files=dict(h=os.path.basename(h), v=os.path.basename(v), poster=os.path.basename(poster)),
                size_mb=dict(h=round(os.path.getsize(h) / 1e6, 1), v=round(os.path.getsize(v) / 1e6, 1)))
    mo = getattr(ep, "MOMENT", None)   # SPREAD ENGINE (2026-12-10): (t0, t1, "WORD") -> out/<tag>_moment.mp4
    if mo:
        try:
            import microclip; E.check_english(mo[2])
            clean = os.path.join(tmp, "clean_v.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pv, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-shortest", clean], check=True)
            mp = os.path.join(out, f"{tag}_moment.mp4"); microclip.make(clean, mo[0], mo[1], mo[2], mp); meta["files"]["moment"] = os.path.basename(mp)
        except Exception as e:
            print("MOMENT CLIP FAILED (main video unaffected):", e)
    json.dump(meta, open(os.path.join(out, f"{tag}_meta.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))

if __name__ == "__main__":
    main()
