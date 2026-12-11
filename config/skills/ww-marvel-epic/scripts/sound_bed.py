"""WW — Marvel-Style Blockbuster Trailer Sound Bed Synthesizer (no external downloads).

Usage: python sound_bed.py cues.json out.wav
cues.json = {
  "duration": 30.0,
  "silence": [[8.5, 8.8], [13.4, 13.7]],
  "boom": [0.0, 8.8, 13.7],
  "braaam": [5.4, 14.7, 21.3],
  "riser": [[7.2, 8.8], [22.0, 23.6]],
  "whoosh": [10.0, 24.5],
  "thunder": [24.1, 25.5],
  "slam": [26.5]
}
"""
import json
import sys
import wave
import numpy as np


def main():
    c = json.load(open(sys.argv[1], "r", encoding="utf-8"))
    sr = 48000
    D = float(c["duration"])
    n = int(sr * D)
    t = np.arange(n) / sr
    rng = np.random.default_rng(77)

    # Dark cinematic orchestral low drone (F-minor/modal epic base)
    drone = sum(
        a * np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.09 * t) * 1.4)
        for f, a in [(43.65, 1.0), (65.41, 0.65), (87.31, 0.40), (130.81, 0.18)]
    )
    drone *= (0.60 + 0.40 * np.sin(2 * np.pi * t / 12.0) ** 2)
    drone *= np.clip(t / 1.2, 0, 1) * np.clip((D - t) / 1.8, 0, 1)
    x = drone / (np.abs(drone).max() + 1e-9) * 0.18

    # Escalating trailer pulse (doubles speed in final third)
    beat_t = 1.5
    while beat_t < D - 3.5:
        step = 0.67 if beat_t < D * 0.70 else 0.335
        i = int(beat_t * sr)
        L = min(int(0.24 * sr), n - i)
        if L > 0:
            lt = np.arange(L) / sr
            x[i:i + L] += 0.10 * np.sin(2 * np.pi * (52 * np.exp(-lt * 6) + 34) * lt) * np.exp(-lt * 14)
        beat_t += step

    # Strategic silence drops before reveals/intertitles
    for a, b in c.get("silence", []):
        ia, ib = max(0, int(float(a) * sr)), min(n, int(float(b) * sr))
        if ib > ia:
            fade = np.linspace(1.0, 0.04, min(int(0.06 * sr), ib - ia))
            x[ia:ia + len(fade)] *= fade
            x[ia + len(fade):ib] *= 0.04

    def add(s, at, gain):
        i = int(float(at) * sr)
        if i >= n or i < 0:
            return
        e = min(n, i + len(s))
        x[i:e] += gain * s[:e - i]

    # Sub-bass Boom
    bt = np.arange(int(1.9 * sr)) / sr
    boom = np.sin(2 * np.pi * (92 * np.exp(-bt * 5.0) + 30) * bt) * np.exp(-bt * 2.8)
    for ts in c.get("boom", []):
        add(boom, ts, 0.58)

    # Epic Trailer BRAAAM (detuned brassy low harmonics)
    brt = np.arange(int(2.2 * sr)) / sr
    env_b = np.clip(brt / 0.08, 0, 1) * np.exp(-brt * 1.45)
    braaam = np.tanh(2.4 * (
        0.55 * np.sin(2 * np.pi * 43.65 * brt)
        + 0.45 * np.sin(2 * np.pi * 44.1 * brt)
        + 0.35 * np.sin(2 * np.pi * 87.31 * brt)
        + 0.25 * np.sin(2 * np.pi * 130.81 * brt)
        + 0.15 * np.sin(2 * np.pi * 174.61 * brt)
    )) * env_b
    for ts in c.get("braaam", []):
        add(braaam, ts, 0.38)

    # Risers
    for a, b in c.get("riser", []):
        dur_r = max(0.2, float(b) - float(a))
        L = int(dur_r * sr)
        rt = np.arange(L) / sr
        prog = rt / dur_r
        riser = np.sin(2 * np.pi * (48 + 340 * prog ** 2.3) * rt) * (prog ** 2.2)
        riser += 0.30 * rng.normal(0, 1, L) * (prog ** 2.5)
        add(riser, a, 0.28)

    # Whip / Cape Whoosh
    wL = int(0.45 * sr)
    wr = rng.normal(0, 1, wL)
    wenv = np.sin(np.linspace(0, np.pi, wL)) ** 2
    wy = np.zeros(wL)
    acc = 0.0
    for k in range(wL):
        acc += (0.03 + 0.28 * wenv[k]) * (wr[k] - acc)
        wy[k] = acc
    whoosh = wy * wenv / (np.abs(wy).max() + 1e-9)
    for ts in c.get("whoosh", []):
        add(whoosh, ts, 0.30)

    # Thunder / Energy Crack
    thL = int(1.1 * sr)
    tht = np.arange(thL) / sr
    thunder = (rng.normal(0, 1, thL) * np.exp(-tht * 6.5) +
               0.7 * np.sin(2 * np.pi * (120 * np.exp(-tht * 9) + 36) * tht) * np.exp(-tht * 4.5))
    thunder /= (np.abs(thunder).max() + 1e-9)
    for ts in c.get("thunder", []):
        add(thunder, ts, 0.45)

    # Massive Metallic 3D Title Slam + Reverb Tail
    sL = int(2.8 * sr)
    st = np.arange(sL) / sr
    slam = (
        0.85 * np.sin(2 * np.pi * (110 * np.exp(-st * 7.5) + 32) * st) * np.exp(-st * 2.1)
        + 0.35 * np.sin(2 * np.pi * 261.6 * st) * np.exp(-st * 1.3)
        + 0.25 * np.sin(2 * np.pi * 523.2 * st) * np.exp(-st * 1.8)
        + 0.30 * rng.normal(0, 1, sL) * np.exp(-st * 9.0)
    )
    slam /= (np.abs(slam).max() + 1e-9)
    for ts in c.get("slam", []):
        add(slam, ts, 0.65)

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
