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


# ---------------------------------------------------------------- character voices (canon, FIXED in each IP's CANON)
PLINK_MODEL_URL = "https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-amy-low.tar.gz"


def plink_say(text):
    """Plink's FIXED canon voice (paintparade/ip/PLINK.md 'Voice', same as marketing/plink.py say_wav):
    piper en-us-amy-low --length-scale 0.85, then +4 semitones, 5 % faster, highpass 120, compressor. Never change."""
    onnx = os.environ.get("PLINK_VOICE", "/home/claude/voices/voice-en-us-amy-low/en-us-amy-low.onnx")
    if not os.path.exists(onnx):
        import urllib.request, tarfile
        d = os.path.dirname(onnx); os.makedirs(d, exist_ok=True); tgz = os.path.join(d, "v.tgz")
        urllib.request.urlretrieve(PLINK_MODEL_URL, tgz)
        with tarfile.open(tgz) as t: t.extractall(d)
    voice()   # makes sure piper-tts is installed
    tmp = tempfile.mkdtemp(); raw, out = os.path.join(tmp, "r.wav"), os.path.join(tmp, "o.wav")
    subprocess.run([sys.executable, "-m", "piper", "-m", onnx, "-f", raw, "--length-scale", "0.85"], input=text.encode(),
                   check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                    f"asetrate=16000*1.26,aresample={SR},atempo={1.05 / 1.26:.4f},highpass=f=120,acompressor=threshold=-18dB:ratio=3",
                    "-ac", "1", "-ar", str(SR), out], check=True)
    return trim(read_wav(out))


VOICES = {"plink": plink_say}


# ---------------------------------------------------------------- canon sounds (Plink kit: paintparade game + clips)
def _env_sine(f0, d, decay, f_decay=0.0, gain=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * np.exp(-t * f_decay)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * decay) * gain


def _tone(f, d, v, kind="triangle"):
    """Same shape as the game's tone(): oscillator + exponential fade to 0.0001 over d."""
    n = int((d + 0.03) * SR); t = np.arange(n) / SR
    ph = (t * f) % 1.0
    w = (4 * np.abs(ph - 0.5) - 1) if kind == "triangle" else np.sin(2 * np.pi * f * t)
    env = v * np.exp(np.log(0.0001 / v) * np.minimum(t / d, 1.0))
    return w * env


def _place(buf, x, t):
    i = int(t * SR); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n]


SONG = [(784, .16, 0), (784, .16, .22), (659, .12, .5), (784, .12, .64), (1047, .42, .8)]   # paintparade index.html SONG


def plink_sfx(name):
    rng = np.random.default_rng(3); b = np.zeros(int(4.5 * SR))
    if name == "boom":      # Plink's BIG drum (clip 'drop' boom, shorter): 70 Hz falling sine + noise burst
        n = int(.9 * SR); t = np.arange(n) / SR
        x = _env_sine(70, .9, 3.5, 1.2, .9) + rng.standard_normal(n) * .12 * np.exp(-t * 9); _place(b, x, 0); g = 0.7
    elif name in ("tum", "tum_far"):   # the Grey's small slow sad drum (plinktalk.py grey thump, 92 Hz)
        far = name == "tum_far"
        for k, off in enumerate((0, .85, 1.7) if far else (0,)):
            _place(b, _env_sine(92 if k % 2 == 0 else 84, .7, 5, .8, .8), off)
        if far: b = np.convolve(b, np.ones(40) / 40, mode="same")      # softer edge = far away
        g = 0.32 if far else 0.5
    elif name == "duet":     # grey tum + Plink's light tap together, twice
        for off in (0, .9):
            _place(b, _env_sine(92, .7, 5, .8, .8), off); _place(b, _env_sine(140, .25, 14, 1.5, .35), off + .02)
        g = 0.5
    elif name == "pop":      # the clips' frame-0 pop blip + a game triangle 'plink'
        n = int(.07 * SR); t = np.arange(n) / SR
        _place(b, np.sin(2 * np.pi * (900 - 3000 * t) * t) * np.exp(-t * 40) * .8, 0); _place(b, _tone(1568, .15, .4), .03); g = 0.45
    elif name == "march":    # a tiny parade: boom-tap-tap-tap + the game's win arpeggio
        for i in range(4):
            _place(b, _env_sine(70, .5, 6, 1.2, .8) if i % 2 == 0 else _env_sine(160, .2, 18, 1.0, .35), i * .3)
        for j, f in enumerate([784, 988, 1175, 1568]): _place(b, _tone(f, .15, .35), 1.2 + j * .1)
        g = 0.45
    elif name == "drain":    # colour drains away: soft falling triangle notes C6-A5-F5-D5
        for j, f in enumerate([1047, 880, 698, 587]): _place(b, _tone(f, .5, .25), j * .28)
        g = 0.35
    elif name == "star":     # one grey star turns gold: rising sparkle
        for j, f in enumerate([1568, 2093, 2637, 3136]): _place(b, _tone(f, .35, .25), j * .12)
        g = 0.35
    elif name == "chime":    # page turn: the name-song's first two notes (G5 G5), very soft
        _place(b, _tone(784, .16, .3), 0); _place(b, _tone(784, .16, .3), .22); g = 0.22
    elif name == "ending":   # plinkSong(): 'Plink! Plink! Paint Parade!' jingle + soft bass + closing chord
        for f, d, w in SONG: _place(b, _tone(f, d + .08, .75), w); _place(b, _tone(f / 2, d, .3, "sine"), w)
        for j, f in enumerate([392, 523]): _place(b, _tone(f, .5, .3), .8 + j * .02)
        g = 0.5
    else:
        raise SystemExit(f"unknown plink sfx {name}")
    return trim(b, 0.002, fade_in=0.0, fade_out=0.15), g


# ---------------------------------------------------------------- canon sounds (Ranta kit)
def sfx(name, ip="ranta"):
    """Return (mono float array, gain). Ranta sounds come from TremenVR/ranta/ranta_sound.py (canon instruments)."""
    if ip == "plink": return plink_sfx(name)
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


def render_segments(segs, nar, spoken, chime_after=False, ip="ranta"):
    buf = [np.zeros(int(0.5 * SR))]
    for sg in segs:
        if isinstance(sg, str):
            t = sg
            for k, v in spoken.items(): t = re.sub(rf"\b{k}\b", v, t)
            buf.append(say(t, nar)); buf.append(np.zeros(int(0.25 * SR)))
        elif "voice" in sg:      # a character speaks in their canon voice; level relative to the narrator peak
            t = sg["text"]
            for k, v in spoken.items(): t = re.sub(rf"\b{k}\b", v, t)
            a = VOICES[sg["voice"]](t); a = a / max(1e-6, np.abs(a).max()) * sg.get("gain", 0.85)
            buf.append(a); buf.append(np.zeros(int(0.35 * SR)))
        elif "pause" in sg:
            buf.append(np.zeros(int(sg["pause"] * SR)))
        elif "sfx" in sg:
            a, g = sfx(sg["sfx"], ip); a = a / max(1e-6, np.abs(a).max()) * g
            buf.append(a if sg["sfx"] == "ending" else trim(a[: int(0.9 * SR)], 0.0, 0.0, 0.1) if sg["sfx"] in ("boing", "pop", "bloop", "thump") else a)
            buf.append(np.zeros(int(0.15 * SR)))
    buf.append(np.zeros(int(0.6 * SR)))
    if chime_after:
        a, g = sfx("chime", ip); buf.append(a / max(1e-6, np.abs(a).max()) * g); buf.append(np.zeros(int(0.3 * SR)))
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
        a = master(render_segments(segments_for(book, S, k), nar, spoken, chime_after=bool(S.get("turn_chime")) and k <= n, ip=S.get("sfx_kit", "ranta")))
        w = os.path.join(tmp, nm + ".wav"); write_wav(w, a); clips.append(a)
        out = os.path.join(adir, nm + ".mp3")
        mp3(w, out, {"title": f"{book['title']} - {labels[k]}", "artist": book.get("author", "Lanternfold Studio"),
                     "album": book["title"] + " (read aloud)", "track": f"{k + 1}/{len(names)}"})
        man["files"].append({"name": nm, "label": labels[k], "file": f"audio/{nm}.mp3", "seconds": round(duration(out), 3),
                             "text": " ".join(x if isinstance(x, str) else x["text"] for x in segments_for(book, S, k)
                                                  if isinstance(x, str) or "voice" in x)})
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
                   "A soft 'ding' means: turn the page.\nTrack 00 = title, last track = the end.\n\n"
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
