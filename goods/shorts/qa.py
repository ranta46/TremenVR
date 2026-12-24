#!/usr/bin/env python3
"""QA for the X27 shorts (reads the ENCODED files back):
  spec    H.264 high / yuv420p, 9:16 at the preset size, preset fps, AAC 48 kHz stereo, +faststart, 8-16 s, <= 15 MB (standard)
  audio   not silent, not clipping: mean -32..-12 dB, max <= -0.3 dB
  picture first frame is not blank (IP name visible from frame 1), no black frames, no frozen stretch > 1.6 s
  layout  header/footer/panel inside the story-safe band (top 250 / bottom 260 px at 1080x1920) from the build log
    python3 qa.py [--preset standard]   -> qa_<preset>.json, exit 1 on FAILS
"""
import os, sys, json, re, argparse, subprocess
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SIZE = {"draft": (540, 960, 15), "standard": (1080, 1920, 30), "max": (2160, 3840, 30)}

def probe(f):
    return json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f], capture_output=True, text=True).stdout)

def ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args + ["-f", "null", "-"], capture_output=True, text=True).stderr

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--preset", default="standard"); a = ap.parse_args()
    W, H, FPS = SIZE[a.preset]; k = W / 1080
    log = json.load(open(os.path.join(HERE, "source", f"build_log_{a.preset}.json")))["shorts"]
    res, fails, warns = [], 0, 0
    for r in log:
        f = os.path.join(ROOT, r["file"]); p = probe(f); bad, warn = [], []
        v = [s for s in p["streams"] if s["codec_type"] == "video"][0]; au = [s for s in p["streams"] if s["codec_type"] == "audio"]
        if v["codec_name"] != "h264" or v.get("pix_fmt") != "yuv420p": bad.append(f"video {v['codec_name']} {v.get('pix_fmt')}")
        if (v["width"], v["height"]) != (W, H): bad.append(f"size {v['width']}x{v['height']}")
        fps = eval(v["r_frame_rate"])
        if abs(fps - FPS) > 0.01: bad.append(f"fps {fps}")
        dur = float(p["format"]["duration"])
        if not 8 <= dur <= 16: bad.append(f"duration {dur:.2f}")
        mb = os.path.getsize(f) / 1e6
        if a.preset == "standard" and mb > 15: bad.append(f"size {mb:.1f} MB")
        if not au: bad.append("no audio")
        else:
            s = au[0]
            if s["codec_name"] != "aac" or int(s["sample_rate"]) != 48000 or s["channels"] != 2: bad.append(f"audio {s['codec_name']} {s['sample_rate']} {s['channels']}")
            e = ff(["-i", f, "-af", "volumedetect", "-vn"])
            mean = float(re.search(r"mean_volume: (-?[\d.]+)", e).group(1)); mx = float(re.search(r"max_volume: (-?[\d.]+)", e).group(1))
            if not -32 <= mean <= -12: bad.append(f"audio mean {mean} dB")
            if mx > -0.3: bad.append(f"audio clips (max {mx} dB)")
        with open(f, "rb") as fh: head = fh.read(4096)
        if head.find(b"moov") < 0 or (head.find(b"mdat") >= 0 and head.find(b"moov") > head.find(b"mdat")): warn.append("moov not first (faststart)")
        e = ff(["-i", f, "-vf", "blackdetect=d=0.1:pix_th=0.06", "-an"])
        if "black_start" in e: bad.append("black frames")
        e = ff(["-i", f, "-vf", "freezedetect=n=0.001:d=1.6", "-an"])
        if "freeze_start" in e: warn.append("frozen > 1.6 s")
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        g = np.frombuffer(raw, np.uint8)
        if g.size and g.std() < 12: bad.append("first frame blank")
        lo, hi = 250 * k, (1920 - 260) * k
        for key in ("title", "foot", "panel"):
            b = r.get(key)
            if b and (b[1] < lo - 1 or b[3] > hi + 1): bad.append(f"{key} outside safe band {b}")
        res.append(dict(file=r["file"], dur=round(dur, 2), mb=round(mb, 2), mean_db=mean if au else None, fails=bad, warns=warn))
        fails += len(bad); warns += len(warn)
        print(("FAIL " if bad else "ok   ") + r["file"], f"{dur:.2f}s {mb:.2f}MB", bad, warn)
    json.dump(dict(preset=a.preset, fails=fails, warns=warns, shorts=res), open(os.path.join(HERE, f"qa_{a.preset}.json"), "w"), indent=1)
    print(f"FAILS {fails} WARNS {warns}"); sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
