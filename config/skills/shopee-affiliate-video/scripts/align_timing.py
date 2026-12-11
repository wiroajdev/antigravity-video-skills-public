"""Shopee Affiliate Video — Bilingual (Thai & English) Voiceover Timing Aligner.
Usage:
    python align_timing.py voiceover.mp3 "Sentence 1|Sentence 2|Sentence 3"
    python align_timing.py voiceover.mp3 --file sentences.txt
"""
import argparse
import json
import re
import subprocess
import sys


def get_duration(audio_path):
    res = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", audio_path,
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return float((res.stdout or "").strip() or 30.0)


def weight_sentence(s):
    """Estimates speaking weight for Thai character clusters + English syllables."""
    thai_chars = len(re.findall(r"[\u0E01-\u0E2E\u0E30-\u0E39\u0E40-\u0E44]", s))
    en_syl = sum(
        max(1, len(re.findall(r"[aeiouy]+", w.lower())))
        for w in re.findall(r"[A-Za-z0-9]+", s)
    )
    return max(1.0, thai_chars * 0.45 + en_syl * 1.0)


def align(audio_path, sentences):
    dur = get_duration(audio_path)
    out = subprocess.run(
        ["ffmpeg", "-i", audio_path, "-af", "silencedetect=n=-35dB:d=0.18", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    ).stderr or ""
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]

    speech = []
    t = 0.0
    for a, b in zip(st, en):
        if a > t:
            speech.append((t, a))
        t = b
    if dur > t:
        speech.append((t, dur))
    if not speech:
        speech = [(0.0, dur)]
    tot_speech = max(1e-3, sum(max(0.0, b - a) for a, b in speech))

    weights = [weight_sentence(s) for s in sentences]
    tot_w = max(1.0, sum(weights))

    def map_frac(frac):
        target = frac * tot_speech
        for a, b in speech:
            span = max(0.0, b - a)
            if target <= span:
                return a + target
            target -= span
        return dur

    cur = 0.0
    starts = []
    for w in weights:
        est = map_frac(cur / tot_w)
        near = min(en + [0.0], key=lambda e: abs(e - est))
        starts.append(round(near if abs(near - est) < 0.9 else est, 2))
        cur += w

    segments = []
    for idx, s in enumerate(sentences):
        t0 = starts[idx]
        t1 = starts[idx + 1] if idx + 1 < len(starts) else round(dur, 2)
        if t1 <= t0:
            t1 = round(min(dur, t0 + 0.5), 2)
        segments.append({"text": s, "start": t0, "end": t1})
    return starts, segments, dur


def main():
    parser = argparse.ArgumentParser(description="Align Thai/EN sentences to voiceover audio.")
    parser.add_argument("audio", help="Path to voiceover MP3/WAV")
    parser.add_argument("sentences", nargs="?", default="", help="Pipe-separated sentences")
    parser.add_argument("--file", dest="sent_file", help="UTF-8 text file (one sentence per line)")
    args = parser.parse_args()

    if args.sent_file:
        with open(args.sent_file, "r", encoding="utf-8") as f:
            sents = [line.strip() for line in f if line.strip()]
    else:
        sents = [s.strip() for s in args.sentences.split("|") if s.strip()]
    if not sents:
        print("Error: no sentences provided.", file=sys.stderr)
        sys.exit(1)

    starts, segments, dur = align(args.audio, sents)
    print(json.dumps({"duration": round(dur, 2), "starts": starts, "segments": segments}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
