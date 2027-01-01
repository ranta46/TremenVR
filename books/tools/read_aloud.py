#!/usr/bin/env python3
"""Read-aloud audio for a picture book (format A): a warm narrator (Piper TTS, offline) + canon character sounds.

  python3 books/tools/read_aloud.py books/ranta-A1            # -> books/ranta-A1/audio/ (per page mp3 + manifest)
  python3 books/tools/read_aloud.py books/ranta-A1 --check    # speech-recognition recall + pace check only

Script: <book>/read_aloud.json (see ranta-A1). Outputs:
  audio/p00.mp3 (title) .. p16.mp3, back.mp3 (end), audio/read_aloud.json (durations, used by build_book.py for
  EPUB3 Media Overlays = "Read to Me" in Apple Books / Thorium), dist/<id>_read_aloud.mp3 (one track with ID3
  chapters) and dist/<id>_read_aloud_pages.zip (one mp3 per page, for reading along with the PDF).
Why: a child can hear the story while turning the pages; a Japanese family hears natural English (customer value,
CUSTOMER_VALUE.md "Ease" + "Content"). Character sounds come from the canon sound kit (e.g. Ranta's share ting).
"""
import json, os, re, sys, io, wave, subprocess, tempfile, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SR = 44100
MODEL_URL = "https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-libritts-high.tar.gz"
CACHE = os.path.join(tempfile.gettempdir(), "rook_voice_model")   # same cache as TheHush film3d/rook_voice.py
_voice = None


def voice():
    global _voice
    if _voice: return _voice
    onnx = os.path.join(CACHE, "en-us-libritts-high.onnx")
    if not os.path.exists(onnx):
        import urllib.request, tarfile
        os.makedirs(CACHE, exist_ok=True); tgz = os.path.join(CACHE, "v.tgz")
        urllib.request.urlretrieve(MODEL_URL, tgz)
        with tarfile.open(tgz) as t: t.extractall(CACHE)
    try:
        from piper_tts import PiperVoice
    except ImportError:
        subprocess.run(["pip", "install", "-q", "--break-system-packages", "piper-tts"], check=True)
        from piper_tts import PiperVoice
    _voice = PiperVoice.load(onnx); return _voice


def to_sr(a, sr0):
    """Resample mono float array to SR (ffmpeg soxr-quality)."""
    d = tempfile.mkdtemp(); i, o = os.path.join(d, "i.wav"), os.path.join(d, "o.wav")
    write_wav(i, a, sr0)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", i, "-af", f"aresample={SR}:resampler=soxr,highpass=f=70",
                    "-ac", "1", o], check=True)
    return read_wav(o)


def write_wav(path, a, sr=SR, ch=1):
    with wave.open(path, "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def read_wav(path):
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    return a


def trim(a, thr=0.01, fade_in=0.012, fade_out=0.04):
    """Cut leading/trailing silence, then short fades so no segment starts or stops with a click."""
    nz = np.nonzero(np.abs(a) > thr * max(1e-6, float(np.abs(a).max())))[0]
    a = (a[max(0, nz[0] - 200): nz[-1] + 1200] if len(nz) else a).copy()
    fi, fo = min(len(a), int(fade_in * SR)), min(len(a), int(fade_out * SR))
    if fi: a[:fi] *= np.linspace(0, 1, fi)
    if fo: a[-fo:] *= np.linspace(1, 0, fo)
    return a


def say(text, nar):
    """One phrase -> float array at SR. Sentences are spoken one by one with bedtime-length gaps; '...' = longer pause."""
    from piper_tts.config import SynthesisConfig
    cfg = SynthesisConfig(speaker_id=nar["speaker"], length_scale=nar.get("length_scale", 1.0),
                          noise_scale=nar.get("noise_scale", 0.5), noise_w_scale=nar.get("noise_w_scale", 0.7))
    parts = re.split(r"(\.\.\.|(?<=[.!?])\s+)", text.strip())
    out = []
    for p in parts:
        if p is None or not p.strip():
            continue
        if p == "...":
            out.append(np.zeros(int(0.45 * SR))); continue
        b = io.BytesIO()
        with wave.open(b, "wb") as w: voice().synthesize_wav(p.strip(), w, syn_config=cfg)
        b.seek(0)
        with wave.open(b) as w:
            sr0 = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        out.append(trim(to_sr(a, sr0)))
        out.append(np.zeros(int((0.55 if p.strip()[-1:] in ".!?" else 0.2) * SR)))
    if out and not out[-1].any(): out = out[:-1]
    return np.concatenate(out) if out else np.zeros(1)


# ---------------------------------------------------------------- canon sounds (Ranta kit)
def sfx(name, ip="ranta"):
    """Return (mono float array, gain). Ranta sounds come from TremenVR/ranta/ranta_sound.py (canon instruments)."""
    sys.path.insert(0, os.path.join(REPO, "ranta")); import ranta_sound as rs
    s = rs.Score(4.0, seed=7)
    if name == "share_ting":            # CANON signature: B6 then E7 music-box ting when the spark jumps
        s.share_ting(0.0, gain=0.5); g = 0.55
    elif name == "thump":
        s.add(s.thump(), 0.0, 0.9); s.add(s.noise(0.35, 900, 300, lambda t: np.exp(-t * 12)), 0.0, 0.5); g = 0.6
    elif name == "boing":
        s.add(s.boing(300, 700, 0.3), 0.0, 0.5); g = 0.35
    elif name == "pop":
        s.add(s.tok(700, 0.08), 0.0, 0.9); s.add(s.boing(500, 900, 0.12), 0.0, 0.4); g = 0.45
    elif name == "bloop":
        s.add(s.boing(250, 900, 0.32), 0.0, 0.6); g = 0.4
    elif name == "rise":                # steam going up: soft rising music-box notes C-E-G-C
        for i, m in enumerate([72, 76, 79, 84]): s.add(s.musicbox(m, 1.6, 2.5), i * 0.22, 0.25)
        g = 0.5
    elif name == "chime":               # page turn: the 'Ran-ta' motif start G-E, very soft
        s.add(s.musicbox(79, 1.6, 2.6), 0.0, 0.2); s.add(s.musicbox(76, 2.0, 2.2), 0.28, 0.2); g = 0.4
    elif name == "ending":              # canon end-card music (G-E-C + closing chord)
        s = rs.Score(rs.TITLE_LEN + 0.6, seed=7); s.title_music(); g = 0.5
    else:
        raise SystemExit(f"unknown sfx {name}")
    a = (s.L + s.R) / 2
    return trim(a, 0.002, fade_in=0.0, fade_out=0.25), g


def render_segments(segs, nar, spoken, chime_after=False):
    buf = [np.zeros(int(0.5 * SR))]
    for sg in segs:
        if isinstance(sg, str):
            t = sg
            for k, v in spoken.items(): t = re.sub(rf"\b{k}\b", v, t)
            buf.append(say(t, nar)); buf.append(np.zeros(int(0.25 * SR)))
        elif "pause" in sg:
            buf.append(np.zeros(int(sg["pause"] * SR)))
        elif "sfx" in sg:
            a, g = sfx(sg["sfx"]); a = a / max(1e-6, np.abs(a).max()) * g
            buf.append(a if sg["sfx"] == "ending" else trim(a[: int(0.9 * SR)], 0.0, 0.0, 0.1) if sg["sfx"] in ("boing", "pop", "bloop", "thump") else a)
            buf.append(np.zeros(int(0.15 * SR)))
    buf.append(np.zeros(int(0.6 * SR)))
    if chime_after:
        a, g = sfx("chime"); buf.append(a / max(1e-6, np.abs(a).max()) * g); buf.append(np.zeros(int(0.3 * SR)))
    return np.concatenate(buf)


def master(a):
    """Peak-safe level: narration peaks at -3 dBFS."""
    return a / max(1e-6, float(np.abs(a).max())) * 0.7


def mp3(wav, out, meta=None, chapters=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", wav]
    if chapters:
        cmd += ["-i", chapters, "-map_metadata", "1"]
    for k, v in (meta or {}).items(): cmd += ["-metadata", f"{k}={v}"]
    cmd += ["-af", "loudnorm=I=-18:TP=-2:LRA=11", "-ar", str(SR), "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
            "-id3v2_version", "3", out]
    subprocess.run(cmd, check=True)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def segments_for(book, S, k):
    """k = 0 title, 1..n pages, n+1 end."""
    n = len(book["pages"])
    if k == 0: return S.get("title", [book["title"] + "."])
    if k == n + 1: return S.get("end", ["The end."])
    return S.get("pages", {}).get(str(k)) or [book["pages"][k - 1].get("text", "")]


def build(root):
    root = os.path.abspath(root); book = json.load(open(os.path.join(root, "book.json")))
    S = json.load(open(os.path.join(root, "read_aloud.json"))); nar = S["narrator"]; spoken = S.get("spoken", {})
    n = len(book["pages"]); adir = os.path.join(root, "audio"); os.makedirs(adir, exist_ok=True)
    dist = os.path.join(root, "dist"); tmp = tempfile.mkdtemp()
    names = ["p00"] + [f"p{i:02d}" for i in range(1, n + 1)] + ["back"]
    labels = ["Title"] + [f"Page {i}" for i in range(1, n + 1)] + ["The end"]
    clips, man = [], {"book": book["id"], "version": book.get("version"), "narrator": nar, "files": []}
    for k, nm in enumerate(names):
        a = master(render_segments(segments_for(book, S, k), nar, spoken, chime_after=bool(S.get("turn_chime")) and k <= n))
        w = os.path.join(tmp, nm + ".wav"); write_wav(w, a); clips.append(a)
        out = os.path.join(adir, nm + ".mp3")
        mp3(w, out, {"title": f"{book['title']} - {labels[k]}", "artist": book.get("author", "Lanternfold Studio"),
                     "album": book["title"] + " (read aloud)", "track": f"{k + 1}/{len(names)}"})
        man["files"].append({"name": nm, "label": labels[k], "file": f"audio/{nm}.mp3", "seconds": round(duration(out), 3),
                             "text": " ".join(x for x in segments_for(book, S, k) if isinstance(x, str))})
        print(nm, man["files"][-1]["seconds"], "s")
    # one long track with ID3 chapters
    full = np.concatenate(clips); wfull = os.path.join(tmp, "full.wav"); write_wav(wfull, full)
    meta = os.path.join(tmp, "ch.txt"); t = 0; L = [";FFMETADATA1", f"title={book['title']} (read aloud)",
                                                     f"artist={book.get('author', 'Lanternfold Studio')}"]
    for k, c in enumerate(clips):
        d = len(c) / SR; L += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(t * 1000)}", f"END={int((t + d) * 1000)}", f"title={labels[k]}"]; t += d
    open(meta, "w").write("\n".join(L) + "\n")
    fmp3 = os.path.join(dist, f"{book['id']}_read_aloud.mp3")
    mp3(wfull, fmp3, {"album": book["title"] + " (read aloud)"}, chapters=meta)
    zp = os.path.join(dist, f"{book['id']}_read_aloud_pages.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED) as z:
        for k, nm in enumerate(names):
            z.write(os.path.join(adir, nm + ".mp3"), f"{k:02d} {labels[k]}.mp3")
        z.writestr("README.txt", f"{book['title']} - read aloud\n\nOne track per page. Open the book (PDF or EPUB) and play the track for the page you see.\n"
                   "A soft music-box 'ding' means: turn the page.\nTrack 00 = title, last track = the end.\n\n"
                   "ページごとの音声です。本（PDF/EPUB）をひらいて、そのページの番号のトラックを再生してください。\n"
                   "やさしい『チリン』の音がしたら、ページをめくる合図です。\n\n(c) Lanternfold Studio\n")
    man["full_seconds"] = round(duration(fmp3), 2)
    json.dump(man, open(os.path.join(adir, "read_aloud.json"), "w"), indent=1, ensure_ascii=False)
    print("full", man["full_seconds"], "s ->", fmp3, os.path.getsize(fmp3) // 1024, "KB;", zp, os.path.getsize(zp) // 1024, "KB")
    return man


def check(root):
    """Rough machine listening: pocketsphinx transcript vs the script (word recall) + pace (words per minute).
    pocketsphinx is weak, so recall is a smoke test (catches garbled or missing speech), not a proof."""
    from pocketsphinx import Decoder
    root = os.path.abspath(root); man = json.load(open(os.path.join(root, "audio", "read_aloud.json")))
    dec = Decoder(samprate=16000); rows, bad = [], 0
    for f in man["files"]:
        p = os.path.join(root, f["file"])
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-ar", "16000", "-ac", "1", "-f", "s16le", "-"], capture_output=True).stdout
        dec.start_utt(); dec.process_raw(raw, full_utt=True); dec.end_utt()
        hyp = (dec.hyp().hypstr if dec.hyp() else "").lower().split()
        want = re.findall(r"[a-z']+", f["text"].lower())
        rec = sum(1 for w in set(want) if w in hyp) / max(1, len(set(want)))
        wpm = len(want) / max(0.1, f["seconds"]) * 60
        flag = "" if rec >= 0.45 else "  <-- LOW recall, listen"
        bad += bool(flag)
        rows.append(f"{f['name']:5s} {f['seconds']:6.2f}s words {len(want):3d} wpm {wpm:5.0f} recall {rec:.2f}{flag}")
    print("\n".join(rows)); print("low-recall pages:", bad); return bad


if __name__ == "__main__":
    r = sys.argv[1]
    if "--check" not in sys.argv: build(r)
    check(r)
