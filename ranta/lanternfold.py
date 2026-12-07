"""LANTERNFOLD STUDIO brand layer (decided 2026-12-07). Same in EVERY video of EVERY IP (Gloamrun, Ranta, all future IPs).
  1. watermark: small folded-paper-lantern icon, 60% opacity, whole video (proves the source when reposted)
  2. ident: 1.0 s at the very end - dark screen, logo fades in, paper-fold rustle + 3-note chime (the sonic logo)
  3. (in the scene itself, not here) the hidden easter egg: one tiny folded-paper lantern somewhere in every film
Usage:  from lanternfold import brand;  brand("in.mp4", "out.mp4")   (in == out is fine)
CLI:    python3 lanternfold.py in.mp4 [out.mp4]
Never change the look, length or sound - consistency is the point (people learn the 3 notes).
"""
import os, sys, json, wave, shutil, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "brand")
ICON, MARK = os.path.join(ASSETS, "lanternfold_icon.png"), os.path.join(ASSETS, "lanternfold_mark.png")
IDENT = 1.0
BG = "0x0b0d1a"
SR = 48000


def chime_wav(path):
    """paper fold rustle (0-0.12 s) then three warm bell notes C6 E6 G6, ringing out to 1.0 s."""
    n = int(IDENT * SR); t = np.arange(n) / SR; out = np.zeros(n)
    rng = np.random.default_rng(7)
    m = int(0.12 * SR); noise = rng.standard_normal(m)
    noise = np.convolve(noise, np.ones(6) / 6, "same") - np.convolve(noise, np.ones(40) / 40, "same")  # band-pass-ish: crisp paper
    env = np.minimum(1, np.arange(m) / (0.01 * SR)) * np.exp(-np.arange(m) / (0.04 * SR))
    out[:m] += 0.35 * noise * env
    for k, (f, st) in enumerate(((1046.5, 0.14), (1318.5, 0.26), (1568.0, 0.38))):
        i = int(st * SR); tt = t[: n - i]
        tone = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2.0 * f * tt) + 0.12 * np.sin(2 * np.pi * 3.01 * f * tt))
        e = np.minimum(1, tt / 0.004) * np.exp(-tt / (0.45 if k == 2 else 0.28))
        out[i:] += (0.32 if k < 2 else 0.38) * tone * e
    fade = np.ones(n); fl = int(0.12 * SR); fade[-fl:] = np.linspace(1, 0, fl); out *= fade
    out = out / max(1e-6, np.abs(out).max()) * 0.7
    st = np.stack([out, out], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
    return path


def _probe(p):
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", p]).decode())
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = any(s["codec_type"] == "audio" for s in j["streams"])
    num, den = v.get("r_frame_rate", "30/1").split("/"); fps = round(float(num) / float(den or 1), 3) or 30
    return int(v["width"]), int(v["height"]), fps, a


def brand(src, dst, watermark=True, ident=True):
    w, h, fps, has_a = _probe(src)
    tmp = tempfile.mkdtemp(); cw = chime_wav(os.path.join(tmp, "chime.wav"))
    vert = h > w
    ih = int(h * (0.045 if vert else 0.07))                                  # icon height
    # vertical: left edge at 68% height (clear of TikTok/Reels right rail and bottom caption); horizontal: bottom-right
    wx, wy = (int(w * 0.035), int(h * 0.68)) if vert else (f"{w}-overlay_w-{int(w*0.02)}", f"{h}-overlay_h-{int(h*0.03)}")
    mw = int(w * (0.62 if vert else 0.38)); mw -= mw % 2
    ins = ["-i", src, "-i", ICON, "-i", MARK, "-i", cw]
    if not has_a: ins += ["-f", "lavfi", "-t", "0.1", "-i", f"anullsrc=r={SR}:cl=stereo"]
    f = []
    if watermark:
        f.append(f"[1:v]scale=-1:{ih},format=rgba,colorchannelmixer=aa=0.6[wm];[0:v][wm]overlay={wx}:{wy}[m0]")
    else:
        f.append("[0:v]null[m0]")
    f.append(f"[m0]fps={fps},scale={w}:{h},setsar=1,format=yuv420p[mv]")
    f.append(f"[{4 if not has_a else 0}:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[ma]")
    if ident:
        f.append(f"color=c={BG}:s={w}x{h}:r={fps}:d={IDENT}[bg];[2:v]scale={mw}:-1[mk];"
                 f"[bg][mk]overlay=(W-w)/2:(H-h)/2,fade=t=in:st=0:d=0.22,setsar=1,format=yuv420p[iv]")
        f.append(f"[3:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[ia]")
        f.append("[mv][ma][iv][ia]concat=n=2:v=1:a=1[v][a]")
    else:
        f.append("[mv]null[v];[ma]anull[a]")
    out = os.path.join(tmp, "branded.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    shutil.move(out, dst); shutil.rmtree(tmp, ignore_errors=True)
    return dst


def safe_brand(path):
    """brand in place; never let branding stop a post (the unbranded file stays if anything fails)."""
    try:
        return brand(path, path)
    except Exception as e:
        print("LANTERNFOLD BRAND FAILED (posting unbranded):", e); return path


if __name__ == "__main__":
    brand(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
