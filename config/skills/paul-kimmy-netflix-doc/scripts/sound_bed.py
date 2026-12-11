"""Paul Kimmy — Netflix-Style Cinema Sound Bed Synthesizer (no external downloads).
Usage: python3 sound_bed.py cues.json out.wav
cues.json = {"duration": 60.0, "boom": [2.5, 18.0], "riser": [[1.0, 2.5]],
             "whoosh": [4.0], "chat": [8.2, 9.1], "type": [[12.0, 14]],
             "thud": [20.0], "cctv": [[25.0, 30.0]], "tension": [15.0, 42.0]}
"""
import json
import sys
import wave
import numpy as np


def main():
    c = json.load(open(sys.argv[1]))
    sr = 48000
    D = float(c["duration"])
    n = int(sr * D)
    t = np.arange(n) / sr
    rng = np.random.default_rng(42)

    # Dark cinema analog tension pad
    pad = sum(a * np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.06 * t) * 1.8)
              for f, a in [(41.2, 1.0), (55.0, 0.7), (82.4, 0.45), (110.0, 0.25)])
    pad *= (0.55 + 0.45 * np.sin(2 * np.pi * t / 19.0) ** 2)
    pad *= np.clip(t / 2.5, 0, 1) * np.clip((D - t) / 2.5, 0, 1)
    for p in c.get("tension", []):
        pad *= 1.0 + 0.65 * np.exp(-((t - float(p)) / 4.5) ** 2)
    x = pad / (np.abs(pad).max() + 1e-9) * 0.16

    # Subtle cinema pulse
    for b in np.arange(8.0, max(8.0, D - 2.0), 1.5):
        i = int(b * sr)
        L = min(int(0.28 * sr), n - i)
        if L > 0:
            lt = np.arange(L) / sr
            x[i:i + L] += 0.07 * np.sin(2 * np.pi * 46 * lt) * np.exp(-lt * 16)

    def add(s, at, gain):
        i = int(at * sr)
        if i >= n or i < 0:
            return
        e = min(n, i + len(s))
        x[i:e] += gain * s[:e - i]

    # Sub-bass boom
    bt = np.arange(int(1.8 * sr)) / sr
    boom = np.sin(2 * np.pi * (85 * np.exp(-bt * 4.5) + 32) * bt) * np.exp(-bt * 3.2)
    for ts in c.get("boom", []):
        add(boom, float(ts), 0.55)

    # Risers
    for a, b in c.get("riser", []):
        L = max(1, int((float(b) - float(a)) * sr))
        rt = np.arange(L) / sr
        prog = rt / max(1e-3, float(b) - float(a))
        riser = np.sin(2 * np.pi * (55 + 220 * prog ** 2) * rt) * (prog ** 2)
        riser += 0.25 * rng.normal(0, 1, L) * (prog ** 2)
        add(riser, float(a), 0.22)

    # Whoosh
    def make_whoosh(d=0.55):
        L = int(d * sr)
        r = rng.normal(0, 1, L)
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        y = np.zeros(L)
        acc = 0.0
        for k in range(L):
            acc += (0.02 + 0.25 * env[k]) * (r[k] - acc)
            y[k] = acc
        return y * env / (np.abs(y).max() + 1e-9)

    w_sfx = make_whoosh()
    for ts in c.get("whoosh", []):
        add(w_sfx, float(ts), 0.25)

    # Chat pop-up ping
    ct = np.arange(int(0.18 * sr)) / sr
    chat_sfx = (np.sin(2 * np.pi * 980 * ct) + 0.5 * np.sin(2 * np.pi * 1470 * ct)) * np.exp(-ct * 28)
    for ts in c.get("chat", []):
        add(chat_sfx, float(ts), 0.20)

    # Typing clicks
    click = rng.normal(0, 1, int(0.025 * sr)) * np.exp(-np.arange(int(0.025 * sr)) / sr * 260)
    for ts, n_chars in c.get("type", []):
        for k in range(int(n_chars)):
            add(click, float(ts) + k * 0.045, 0.10)

    # Thud
    tt = np.arange(int(0.9 * sr)) / sr
    thud = np.sin(2 * np.pi * (75 * np.exp(-tt * 7) + 38) * tt) * np.exp(-tt * 8)
    for ts in c.get("thud", []):
        add(thud, float(ts), 0.42)

    # CCTV hum/static
    for a, b in c.get("cctv", []):
        L = max(1, int((float(b) - float(a)) * sr))
        ct2 = np.arange(L) / sr
        hum = 0.4 * np.sin(2 * np.pi * 60 * ct2) + 0.6 * rng.normal(0, 0.35, L)
        add(hum, float(a), 0.08)

    pcm = np.clip(x, -0.98, 0.98)
    pcm16 = (pcm * 32767.0).astype(np.int16)
    with wave.open(sys.argv[2], "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())
    print(f"Wrote {sys.argv[2]} ({D:.2f}s)")


if __name__ == "__main__":
    main()
