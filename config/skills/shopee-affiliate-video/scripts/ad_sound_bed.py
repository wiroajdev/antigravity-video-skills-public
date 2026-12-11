"""Shopee Affiliate Video — Commercial Ad SFX & Mood Bed Synthesizer (zero external downloads).

Usage:
    python ad_sound_bed.py cues.json bed.wav

cues.json example:
{
  "duration": 30.0,
  "mood": "bright",
  "pop": [0.2, 9.5, 14.2],
  "ding": [10.0, 14.8],
  "whoosh": [3.0, 23.0],
  "chat": [19.2, 21.0],
  "cash": [23.4],
  "chime": [25.0],
  "thud": [0.0],
  "riser": [[22.0, 23.2]]
}
Moods: "bright" (flash_sale/viral_review), "sleek" (tech_gadget),
       "soft" (beauty_skincare/home_lifestyle), "calm" (health_care), "none" (SFX only).
"""
import json
import sys
import wave
import numpy as np


def _make_whoosh(sr, rng, dur=0.38):
    L = int(dur * sr)
    r = rng.normal(0, 1, L)
    env = np.sin(np.linspace(0, np.pi, L)) ** 2
    y = np.zeros(L)
    acc = 0.0
    for k in range(L):
        acc += (0.04 + 0.32 * env[k]) * (r[k] - acc)
        y[k] = acc
    return y * env / (np.abs(y).max() + 1e-9)


def _make_pop(sr):
    t = np.arange(int(0.11 * sr)) / sr
    freq = 320.0 + 780.0 * np.exp(-t * 36.0)
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * 28.0)


def _make_ding(sr):
    t = np.arange(int(0.45 * sr)) / sr
    sig = (
        1.0 * np.sin(2 * np.pi * 1318.5 * t)
        + 0.45 * np.sin(2 * np.pi * 2637.0 * t)
        + 0.20 * np.sin(2 * np.pi * 3955.5 * t)
    )
    return sig * np.exp(-t * 9.5)


def _make_chime(sr):
    # Pleasant 2-note ascending CTA chime (E5 -> B5)
    L = int(0.55 * sr)
    y = np.zeros(L)
    t1 = np.arange(int(0.28 * sr)) / sr
    n1 = (np.sin(2 * np.pi * 659.25 * t1) + 0.35 * np.sin(2 * np.pi * 1318.5 * t1)) * np.exp(-t1 * 10.0)
    y[:len(n1)] += n1
    off = int(0.11 * sr)
    t2 = np.arange(L - off) / sr
    n2 = (np.sin(2 * np.pi * 987.77 * t2) + 0.35 * np.sin(2 * np.pi * 1975.5 * t2)) * np.exp(-t2 * 8.5)
    y[off:] += n2
    return y / (np.abs(y).max() + 1e-9)


def _make_cash(sr, rng):
    # Crisp mechanical click + bright bell ring (price drop / deal reveal)
    L = int(0.65 * sr)
    y = np.zeros(L)
    click_L = int(0.03 * sr)
    ct = np.arange(click_L) / sr
    y[:click_L] += 0.55 * rng.normal(0, 1, click_L) * np.exp(-ct * 140.0)
    off = int(0.06 * sr)
    bt = np.arange(L - off) / sr
    bell = (
        np.sin(2 * np.pi * 2093.0 * bt)
        + 0.55 * np.sin(2 * np.pi * 3136.0 * bt)
        + 0.30 * np.sin(2 * np.pi * 4186.0 * bt)
    ) * np.exp(-bt * 7.0)
    y[off:] += bell
    return y / (np.abs(y).max() + 1e-9)


def _make_chat(sr):
    t = np.arange(int(0.16 * sr)) / sr
    sig = (np.sin(2 * np.pi * 880.0 * t) + 0.5 * np.sin(2 * np.pi * 1320.0 * t)) * np.exp(-t * 26.0)
    return sig / (np.abs(sig).max() + 1e-9)


def _make_thud(sr):
    t = np.arange(int(0.45 * sr)) / sr
    return np.sin(2 * np.pi * (95.0 * np.exp(-t * 9.0) + 42.0) * t) * np.exp(-t * 10.0)


def _build_bed(mood, sr, n, t):
    if mood == "none":
        return np.zeros(n)

    fade = np.clip(t / 1.2, 0, 1) * np.clip((t[-1] - t) / 1.2, 0, 1) if n > 0 else 1.0

    if mood == "bright":
        # Light upbeat commercial marimba-like pulse (118 BPM)
        bed = np.zeros(n)
        step = 60.0 / 118.0 / 2.0  # eighth notes
        notes = [261.63, 329.63, 392.00, 523.25, 392.00, 329.63, 293.66, 392.00]
        for idx, ts in enumerate(np.arange(0.0, t[-1], step)):
            i = int(ts * sr)
            L = min(int(0.18 * sr), n - i)
            if L <= 0:
                continue
            lt = np.arange(L) / sr
            f = notes[idx % len(notes)]
            bed[i:i + L] += (np.sin(2 * np.pi * f * lt) + 0.25 * np.sin(2 * np.pi * 2 * f * lt)) * np.exp(-lt * 18.0)
        return bed / (np.abs(bed).max() + 1e-9) * 0.13 * fade

    if mood == "sleek":
        # Clean modern tech synth pad + subtle 110 BPM pulse
        pad = (
            0.7 * np.sin(2 * np.pi * 110.0 * t)
            + 0.45 * np.sin(2 * np.pi * 164.81 * t)
            + 0.30 * np.sin(2 * np.pi * 220.0 * t)
        ) * (0.65 + 0.35 * np.sin(2 * np.pi * t / 4.0) ** 2)
        for ts in np.arange(0.0, t[-1], 60.0 / 110.0):
            i = int(ts * sr)
            L = min(int(0.22 * sr), n - i)
            if L > 0:
                lt = np.arange(L) / sr
                pad[i:i + L] += 0.35 * np.sin(2 * np.pi * 55.0 * lt) * np.exp(-lt * 16.0)
        return pad / (np.abs(pad).max() + 1e-9) * 0.12 * fade

    if mood == "calm":
        # Warm, trustworthy major-7th ambient pad for Health & Care
        pad = (
            0.75 * np.sin(2 * np.pi * 174.61 * t)   # F3
            + 0.50 * np.sin(2 * np.pi * 220.00 * t) # A3
            + 0.40 * np.sin(2 * np.pi * 261.63 * t) # C4
            + 0.22 * np.sin(2 * np.pi * 329.63 * t) # E4
        ) * (0.72 + 0.28 * np.sin(2 * np.pi * t / 6.0) ** 2)
        return pad / (np.abs(pad).max() + 1e-9) * 0.10 * fade

    # "soft" (beauty_skincare / home_lifestyle)
    pad = (
        0.70 * np.sin(2 * np.pi * 196.00 * t)
        + 0.45 * np.sin(2 * np.pi * 246.94 * t)
        + 0.35 * np.sin(2 * np.pi * 293.66 * t)
    ) * (0.68 + 0.32 * np.sin(2 * np.pi * t / 5.0) ** 2)
    return pad / (np.abs(pad).max() + 1e-9) * 0.11 * fade


def main():
    if len(sys.argv) < 3:
        print("Usage: python ad_sound_bed.py cues.json out.wav", file=sys.stderr)
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        c = json.load(f)

    sr = 48000
    D = max(1.0, float(c.get("duration", 30.0)))
    n = int(sr * D)
    t = np.arange(n) / sr
    rng = np.random.default_rng(42)

    x = _build_bed(c.get("mood", "bright"), sr, n, t)

    def add(s, at, gain):
        i = int(float(at) * sr)
        if i < 0 or i >= n:
            return
        e = min(n, i + len(s))
        x[i:e] += gain * s[:e - i]

    pop_s = _make_pop(sr)
    ding_s = _make_ding(sr)
    whoosh_s = _make_whoosh(sr, rng)
    chat_s = _make_chat(sr)
    cash_s = _make_cash(sr, rng)
    chime_s = _make_chime(sr)
    thud_s = _make_thud(sr)

    for ts in c.get("pop", []):
        add(pop_s, ts, 0.32)
    for ts in c.get("ding", []):
        add(ding_s, ts, 0.24)
    for ts in c.get("whoosh", []):
        add(whoosh_s, ts, 0.26)
    for ts in c.get("chat", []):
        add(chat_s, ts, 0.26)
    for ts in c.get("cash", []):
        add(cash_s, ts, 0.34)
    for ts in c.get("chime", []):
        add(chime_s, ts, 0.28)
    for ts in c.get("thud", []):
        add(thud_s, ts, 0.38)
    for a, b in c.get("riser", []):
        L = max(1, int((float(b) - float(a)) * sr))
        rt = np.arange(L) / sr
        prog = rt / max(1e-3, float(b) - float(a))
        riser = (np.sin(2 * np.pi * (120 + 360 * prog ** 2) * rt) + 0.25 * rng.normal(0, 1, L)) * (prog ** 2)
        add(riser, a, 0.20)

    pcm = np.clip(x, -0.98, 0.98)
    pcm16 = (pcm * 32767.0).astype(np.int16)
    with wave.open(sys.argv[2], "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())
    print(f"Wrote {sys.argv[2]} ({D:.2f}s, mood={c.get('mood', 'bright')})")


if __name__ == "__main__":
    main()
