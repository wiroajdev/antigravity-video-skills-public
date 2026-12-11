"""Paul Kimmy — Bilingual (Thai & English) Voiceover Timing Aligner.
Usage: python3 align_timing.py voiceover.mp3 "Sentence 1|Sentence 2|..."
"""
import json
import re
import subprocess
import sys


def get_duration(audio_path):
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", audio_path],
        capture_output=True, text=True
    )
    return float(res.stdout.strip() or 60.0)


def weight_sentence(s):
    """Estimates speaking weight for both Thai (character clusters) and English (syllables)."""
    thai_chars = len(re.findall(r"[\u0E01-\u0E2E\u0E30-\u0E39\u0E40-\u0E44]", s))
    en_syl = sum(max(1, len(re.findall(r"[aeiouy]+", w.lower()))) for w in re.findall(r"[A-Za-z0-9]+", s))
    return max(1.0, thai_chars * 0.45 + en_syl * 1.0)


def align(audio_path, sentences):
    dur = get_duration(audio_path)
    out = subprocess.run(
        ["ffmpeg", "-i", audio_path, "-af", "silencedetect=n=-35dB:d=0.2", "-f", "null", "-"],
        capture_output=True, text=True
    ).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    speech = []
    t = 0.0
    for a, b in zip(st, en):
        speech.append((t, a))
        t = b
    speech.append((t, dur))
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
        starts.append(round(near if abs(near - est) < 1.2 else est, 2))
        cur += w
    return starts, dur


if __name__ == "__main__":
    audio = sys.argv[1] if len(sys.argv) > 1 else "vo.mp3"
    raw = sys.argv[2] if len(sys.argv) > 2 else "Sample sentence one.|Sample sentence two."
    starts, dur = align(audio, [s.strip() for s in raw.split("|") if s.strip()])
    print(json.dumps({"duration": round(dur, 2), "starts": starts}, ensure_ascii=False))
