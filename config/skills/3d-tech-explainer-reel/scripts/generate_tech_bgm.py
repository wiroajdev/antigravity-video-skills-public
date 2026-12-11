#!/usr/bin/env python3
"""
Generate a subtle, copyright-free dark-minimal tech explainer soundtrack (WAV, 44.1kHz stereo).
Uses Python standard library only.
"""
import argparse
import math
import random
import struct
import wave


MOODS = {
    "pulse":     [(110.0, 164.81, 220.0, 261.63), (87.31, 130.81, 174.61, 220.0), (98.0, 146.83, 196.0, 246.94), (82.41, 123.47, 164.81, 196.0)],
    "minimal":   [(130.81, 196.0, 261.63, 329.63), (110.0, 164.81, 220.0, 293.66), (116.54, 174.61, 233.08, 293.66), (98.0, 146.83, 196.0, 261.63)],
    "cinematic": [(73.42, 110.0, 146.83, 220.0), (65.41, 98.0, 130.81, 196.0), (58.27, 87.31, 116.54, 174.61), (65.41, 98.0, 130.81, 196.0)],
}


def generate_tech_bgm(output_path: str, duration: float = 24.0, mood: str = "pulse", seed: int = 42):
    sr = 44100
    n_samples = int(duration * sr)
    chords = MOODS.get(mood, MOODS["pulse"])
    rng = random.Random(seed)
    step_sec = 0.25  # 120 BPM eighth-note soft pulse
    chord_sec = 4.0

    frames = bytearray()
    for i in range(n_samples):
        t = i / sr
        c_idx = int(t / chord_sec) % len(chords)
        chord = chords[c_idx]

        # Warm dark sub-pad with slow breathing LFO
        lfo = 0.72 + 0.28 * math.sin(2 * math.pi * 0.18 * t)
        pad = 0.0
        for j, freq in enumerate(chord):
            detune = 1.0 + (0.002 if j % 2 == 0 else -0.002)
            pad += math.sin(2 * math.pi * freq * detune * t) * (0.28 if j == 0 else 0.14)
        pad *= lfo * 0.42

        # Soft precision arpeggio tick every 0.25s (clean science-explainer pulse)
        step_t = t % step_sec
        step_i = int(t / step_sec)
        arp_freq = chord[(step_i + (step_i // 4)) % len(chord)] * 2.0
        env = math.exp(-step_t * 14.0)
        tick = math.sin(2 * math.pi * arp_freq * t) * env * 0.16

        # Subtle stereo spread & micro-air floor
        air = (rng.random() * 2.0 - 1.0) * 0.003
        pan = math.sin(2 * math.pi * 0.12 * t) * 0.18
        fade_in = min(1.0, t / 0.8)
        fade_out = min(1.0, max(0.0, (duration - t) / 1.2))
        gain = fade_in * fade_out

        left = max(-0.95, min(0.95, (pad + tick * (1.0 - pan) + air) * gain))
        right = max(-0.95, min(0.95, (pad + tick * (1.0 + pan) + air) * gain))
        frames += struct.pack("<hh", int(left * 32767), int(right * 32767))

    with wave.open(output_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(frames)


def main():
    ap = argparse.ArgumentParser(description="Generate dark-minimal tech explainer BGM WAV.")
    ap.add_argument("--output", required=True)
    ap.add_argument("--duration", type=float, default=24.0)
    ap.add_argument("--mood", choices=list(MOODS.keys()), default="pulse")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    generate_tech_bgm(args.output, args.duration, args.mood, args.seed)
    print(f"Generated {args.output} ({args.duration:.1f}s, mood={args.mood})")


if __name__ == "__main__":
    main()
