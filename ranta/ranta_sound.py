"""RANTA sound kit — canonical instruments (music box, pad, bass, SFX) and mastering.
Theme motif (canon): G-E-C / G A G E D C on music box, C major.
"""
import numpy as np, math, random, wave

SR = 44100
TITLE_LEN = 3.5   # must match ranta_engine.TITLE_LEN
THEME = [(76, 1), (79, 1), (81, 1), (79, 1), (76, 1), (74, 1), (72, 2)]
THEME_B = [(72, 1), (74, 1), (76, 1), (79, 1), (81, 2), (79, 2)]
TITLE_MOTIF = [(79, 1), (76, 1), (72, 2), (0, 1), (79, 1), (81, 1), (79, 1), (76, 1), (74, 1), (72, 3)]
PENTA = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96]

def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def env_t(dur): return np.arange(int(dur * SR)) / SR

class Score:
    def __init__(self, dur, seed=5):
        self.dur = dur; self.N = int(SR * dur)
        self.L = np.zeros(self.N); self.R = np.zeros(self.N)
        self.rng = np.random.default_rng(seed)

    def add(self, sig, t0, gain=1.0, pan=0.0):
        i0 = int(t0 * SR)
        if i0 >= self.N or i0 < 0: return
        sig = sig[: self.N - i0]
        l = math.cos((pan + 1) * math.pi / 4); r = math.sin((pan + 1) * math.pi / 4)
        self.L[i0:i0 + len(sig)] += sig * gain * l * 1.41
        self.R[i0:i0 + len(sig)] += sig * gain * r * 1.41

    # instruments
    def musicbox(self, m, dur=2.2, decay=2.8):
        t = env_t(dur); f = mtof(m)
        s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3)
             + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 5) + 0.08 * np.sin(2 * np.pi * 4.2 * f * t) * np.exp(-t * 8))
        return s * np.exp(-t * decay) * np.minimum(1, t / 0.003)

    def pad(self, ms, dur, att=1.2, rel=1.5):
        t = env_t(dur + rel); s = np.zeros_like(t)
        for m in ms:
            f = mtof(m)
            for dt in (-0.12, 0.12):
                s += np.sin(2 * np.pi * f * (1 + dt / 100) * t + self.rng.uniform(0, 6)) * 0.5
                s += 0.18 * np.sin(2 * np.pi * 2 * f * (1 + dt / 100) * t)
        e = np.minimum(1, t / att) * np.where(t > dur, np.exp(-(t - dur) * 3 / rel), 1)
        return s * e / len(ms)

    def bass(self, m, dur):
        t = env_t(dur); f = mtof(m)
        return (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 1.2) * np.minimum(1, t / 0.01)

    def tok(self, pitch=900, dur=0.08):
        t = env_t(dur)
        return (np.sin(2 * np.pi * pitch * t * (1 - t * 3)) + 0.3 * self.rng.normal(size=len(t)) * np.exp(-t * 200)) * np.exp(-t * 60)

    def boing(self, f0=300, f1=700, dur=0.35):
        t = env_t(dur); f = f0 + (f1 - f0) * (t / dur) ** 0.6
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * np.minimum(1, t / 0.005)

    def noise(self, dur, fc0, fc1, amp_env):
        n = int(dur * SR); x = self.rng.normal(size=n); y = np.zeros(n); z = 0.0; z2 = 0.0
        a = 1 - np.exp(-2 * np.pi * np.linspace(fc0, fc1, n) / SR)
        for i in range(n):
            z += a[i] * (x[i] - z); z2 += a[i] * (z - z2); y[i] = z - z2 * 0.5
        return y * amp_env(np.arange(n) / SR)

    def thump(self):
        t = env_t(0.6); return np.sin(2 * np.pi * (70 - 30 * t) * t) * np.exp(-t * 9)

    # helpers
    def chords(self, chords, pad_gain=0.16, bass_gain=0.22):
        for s, e, ns, b in chords:
            self.add(self.pad(ns, e - s), s, pad_gain)
            self.add(self.bass(b, min(3, e - s + 0.8)), s, bass_gain)

    def play(self, seq, t0, beat, gain, transpose=0, pan=0.25):
        t = t0
        for m, d in seq:
            if m: self.add(self.musicbox(m + transpose), t, gain, pan * (1 if m % 2 else -1))
            t += d * beat
        return t

    def steps(self, t0, t1, period, gain=0.10, pitch=(800, 1000), pan=-0.3):
        for ts in np.arange(t0, t1, period):
            self.add(self.tok(self.rng.uniform(*pitch)), ts, gain, pan)

    def ambience(self, dur=None):
        d = dur or self.dur - TITLE_LEN
        self.add(self.noise(d, 250, 250, lambda t: 0.5 + 0.3 * np.sin(t * 0.4)), 0.0, 0.05)

    def title_music(self, t0=None):
        """Canonical ending over the end card (TITLE_LEN = 3.5s). The "Ran-ta" motif G-E-C, then the closing chord.
        Old episode code that passes DUR-7 is moved to the real card start automatically."""
        card = self.dur - TITLE_LEN
        if t0 is None or t0 < card - 0.5: t0 = card
        self.chords([(t0, t0 + 1.4, [60, 64, 67], 48), (t0 + 1.4, t0 + TITLE_LEN - 0.2, [55, 59, 62, 67], 43)])
        self.play([(79, 1), (76, 1), (72, 2)], t0 + 0.1, 0.32, 0.14)
        for i, m in enumerate([60, 64, 67, 72, 76, 79, 84]):
            self.add(self.musicbox(m, 3.0, 1.4), t0 + 1.5 + i * 0.04, 0.07, -0.4 + i * 0.13)

    def share_ting(self, t, gain=0.5):
        """SIGNATURE (CANON 2026-12-10): THE SHARE - flame touches flame, a spark jumps. Same 2 notes in EVERY episode
        (B6 then E7, bright music-box ting). Call it exactly when the spark jumps: snd.share_ting(t)."""
        self.add(self.musicbox(95, dur=1.2, decay=3.5), t, gain, -0.15)
        self.add(self.musicbox(100, dur=1.6, decay=3.0), t + 0.16, gain * 0.9, 0.15)

    def write(self, path):
        def reverb(x):
            y = x.copy()
            for d, g in ((0.037, .35), (0.061, .28), (0.089, .22), (0.131, .17), (0.197, .12), (0.283, .08)):
                k = int(d * SR); y[k:] += x[:-k] * g
            return y
        L, R = self.L, self.R
        L2 = L + 0.3 * reverb(R) + reverb(L) * 0.3
        R2 = R + 0.3 * reverb(L) + reverb(R) * 0.3
        t = np.arange(self.N) / SR
        # R2 (2026-12-31): no fade-in - the frame-0 hit must be loud (was a 1.0 s fade-in)
        fade = np.minimum(1, t / 0.01) * np.clip((self.dur - t) / 1.2, 0, 1)
        st = np.stack([L2 * fade, R2 * fade], 1)
        st = np.tanh(st / np.max(np.abs(st)) * 1.3) * 0.85
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((st * 32767).astype(np.int16).tobytes())
