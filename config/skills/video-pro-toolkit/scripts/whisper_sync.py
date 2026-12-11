#!/usr/bin/env python3
"""
Module 1: Whisper Word-Level Audio/Video Sync (faster-whisper)
Part of video-pro-toolkit — shared across all video production skills.

Usage:
  python whisper_sync.py input.wav --out-dir ./sync --lang th --model small
  python whisper_sync.py voiceover.mp3 --max-chars 26 --min-silence 0.5
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")


def load_audio_16k_mono(path: Path) -> np.ndarray:
    """Decode any audio/video file to 16kHz mono float32 via ffmpeg (avoids PyAV version issues)."""
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-threads",
        "0",
        "-i",
        str(path),
        "-f",
        "s16le",
        "-ac",
        "1",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg decode failed: {proc.stderr.decode('utf-8', errors='replace')[:400]}")
    return np.frombuffer(proc.stdout, np.int16).astype(np.float32) / 32768.0


def format_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    hours, rem = divmod(ms, 3600000)
    minutes, rem = divmod(rem, 60000)
    secs, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def build_karaoke_chunks(
    words: List[Dict[str, Any]],
    max_chars: int = 24,
    max_words: int = 5,
    max_gap: float = 0.6,
) -> List[Dict[str, Any]]:
    """Group word-level timestamps into mobile-friendly 9:16 caption chunks."""
    chunks: List[Dict[str, Any]] = []
    current: List[Dict[str, Any]] = []
    current_len = 0

    for w in words:
        text = w["word"].strip()
        if not text:
            continue
        gap = (w["start"] - current[-1]["end"]) if current else 0.0
        would_exceed_chars = current and (current_len + len(text) + 1 > max_chars)
        would_exceed_words = len(current) >= max_words
        large_pause = current and (gap > max_gap)

        if would_exceed_chars or would_exceed_words or large_pause:
            chunks.append(
                {
                    "index": len(chunks) + 1,
                    "start": round(current[0]["start"], 3),
                    "end": round(current[-1]["end"], 3),
                    "text": "".join(x["raw"] for x in current).strip(),
                    "words": [
                        {
                            "word": x["word"].strip(),
                            "start": round(x["start"], 3),
                            "end": round(x["end"], 3),
                        }
                        for x in current
                    ],
                }
            )
            current = []
            current_len = 0

        current.append(w)
        current_len += len(text) + 1

    if current:
        chunks.append(
            {
                "index": len(chunks) + 1,
                "start": round(current[0]["start"], 3),
                "end": round(current[-1]["end"], 3),
                "text": "".join(x["raw"] for x in current).strip(),
                "words": [
                    {
                        "word": x["word"].strip(),
                        "start": round(x["start"], 3),
                        "end": round(x["end"], 3),
                    }
                    for x in current
                ],
            }
        )
    return chunks


def detect_silences(
    words: List[Dict[str, Any]], total_duration: float, min_silence: float = 0.45
) -> List[Dict[str, float]]:
    """Return silent intervals useful for jump-cut editing or SFX breathing room."""
    silences: List[Dict[str, float]] = []
    prev_end = 0.0
    for w in words:
        gap = w["start"] - prev_end
        if gap >= min_silence:
            silences.append(
                {
                    "start": round(prev_end, 3),
                    "end": round(w["start"], 3),
                    "duration": round(gap, 3),
                }
            )
        prev_end = max(prev_end, w["end"])
    if total_duration - prev_end >= min_silence:
        silences.append(
            {
                "start": round(prev_end, 3),
                "end": round(total_duration, 3),
                "duration": round(total_duration - prev_end, 3),
            }
        )
    return silences


def align_clean_script_to_words(
    script_lines: List[str],
    words: List[Dict[str, Any]],
    total_duration: float,
) -> List[Dict[str, Any]]:
    """Anchor-based forced alignment of clean script lines onto Whisper's word timeline.

    Uses difflib.SequenceMatcher over normalized character streams so every line
    locks onto Whisper's actual spoken timestamps (zero cumulative drift even when
    Whisper skips a phrase or mishears Thai/English loanwords).
    """
    import difflib
    import re

    clean_lines = [ln.strip() for ln in script_lines if ln.strip()]
    if not clean_lines:
        return []

    def norm_str(s: str) -> str:
        # Remove whitespace & punctuation; keep Thai/Latin/digits for matching
        return re.sub(r"[\s\.,!?;:\-\(\)\[\]\"\'/]+", "", s.lower())

    # 1. Build Whisper character timeline: each char maps to its exact (start, end)
    w_chars: List[str] = []
    w_times: List[tuple] = []
    for w in words:
        tok = norm_str(str(w.get("word", "")))
        if not tok:
            continue
        s, e = float(w["start"]), float(w["end"])
        if e < s:
            e = s
        n = len(tok)
        for i, ch in enumerate(tok):
            cs = s + (e - s) * (i / n)
            ce = s + (e - s) * ((i + 1) / n)
            w_chars.append(ch)
            w_times.append((cs, ce))

    if not w_chars:
        # Fallback if Whisper returned no words
        dur = max(0.1, total_duration)
        weights = [max(4, len(norm_str(ln))) for ln in clean_lines]
        tot = float(sum(weights))
        acc = 0.0
        chunks = []
        for idx, (ln, wt) in enumerate(zip(clean_lines, weights), 1):
            t0 = round(dur * (acc / tot), 3)
            acc += wt
            t1 = round(dur * (acc / tot), 3)
            chunks.append({
                "index": idx, "start": t0, "end": max(t0 + 0.2, t1),
                "text": ln, "words": [{"word": ln, "start": t0, "end": max(t0 + 0.2, t1)}],
            })
        return chunks

    w_flat = "".join(w_chars)

    # 2. Build script character offsets per line
    line_spans = []
    s_parts = []
    pos = 0
    for ln in clean_lines:
        nl = norm_str(ln)
        if not nl:
            nl = "x"
        line_spans.append((pos, pos + len(nl)))
        s_parts.append(nl)
        pos += len(nl)
    s_flat = "".join(s_parts)

    # 3. Run SequenceMatcher to get monotonic character anchors (script_idx -> wall_time)
    sm = difflib.SequenceMatcher(None, s_flat, w_flat, autojunk=False)
    anchors: List[tuple] = [(0, w_times[0][0])]
    for block in sm.get_matching_blocks():
        if block.size >= 4:
            # Anchor start & end of each matched block
            anchors.append((block.a, w_times[block.b][0]))
            anchors.append((block.a + block.size, w_times[block.b + block.size - 1][1]))
    anchors.append((len(s_flat), w_times[-1][1]))

    # Enforce strict monotonicity and reject wild anchor jumps (impossible speaking rate)
    mono: List[tuple] = []
    for idx_s, t_val in anchors:
        if mono and idx_s <= mono[-1][0]:
            continue
        if mono and t_val < mono[-1][1]:
            continue
        if mono and idx_s < len(s_flat):
            ds = idx_s - mono[-1][0]
            dt = t_val - mono[-1][1]
            # Normal Thai speech is ~8-22 chars/sec; reject outlier anchors that create
            # impossible jumps (e.g. > 6s gap for < 12 chars)
            if dt > 4.0 and (ds / dt) < 3.5:
                continue
        mono.append((idx_s, t_val))
    if not mono or mono[-1][0] < len(s_flat):
        mono.append((len(s_flat), max(w_times[-1][1], mono[-1][1] if mono else 0.0)))

    def script_pos_to_time(p: int) -> float:
        if p <= mono[0][0]:
            return mono[0][1]
        if p >= mono[-1][0]:
            return mono[-1][1]
        # Binary search
        lo, hi = 0, len(mono) - 1
        while lo + 1 < hi:
            mid = (lo + hi) // 2
            if mono[mid][0] <= p:
                lo = mid
            else:
                hi = mid
        p0, t0 = mono[lo]
        p1, t1 = mono[hi]
        frac = (p - p0) / max(1, p1 - p0)
        return t0 + frac * (t1 - t0)

    chunks: List[Dict[str, Any]] = []
    for idx, (ln, (a0, a1)) in enumerate(zip(clean_lines, line_spans), 1):
        t0 = round(script_pos_to_time(a0), 3)
        t1 = round(script_pos_to_time(a1), 3)
        t1 = max(t0 + 0.25, t1)
        chunks.append(
            {
                "index": idx,
                "start": t0,
                "end": t1,
                "text": ln,
                "words": [{"word": ln, "start": t0, "end": t1}],
            }
        )
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Transcribe audio/video to word-level JSON, karaoke chunks, and SRT."
    )
    parser.add_argument("input", help="Path to audio or video file (.wav, .mp3, .mp4, .m4a)")
    parser.add_argument("--out-dir", default=None, help="Output directory (default: same as input)")
    parser.add_argument("--lang", default="th", help="Language code (e.g. th, en, auto)")
    parser.add_argument(
        "--model",
        default="base",
        help="Whisper model size (tiny, base, small, medium, large-v3). Default: base (fast on CPU)",
    )
    parser.add_argument("--device", default="cpu", help="cpu or cuda (default: cpu)")
    parser.add_argument(
        "--compute-type",
        default="int8",
        help="CTranslate2 compute type (int8 for CPU, float16 for CUDA). Default: int8",
    )
    parser.add_argument("--max-chars", type=int, default=24, help="Max chars per caption chunk")
    parser.add_argument("--max-words", type=int, default=5, help="Max words per caption chunk")
    parser.add_argument("--min-silence", type=float, default=0.45, help="Min silence gap (sec)")
    parser.add_argument("--initial-prompt", default=None, help="Optional domain/script hint")
    parser.add_argument(
        "--script-file",
        default=None,
        help="Optional clean script .txt (1 subtitle per line) for 100%% accurate Thai forced alignment",
    )
    args = parser.parse_args()

    in_path = Path(args.input).resolve()
    if not in_path.exists():
        print(f"[ERROR] File not found: {in_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir).resolve() if args.out_dir else in_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = in_path.stem

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(
            "[ERROR] faster-whisper is not installed. Run: pip install faster-whisper",
            file=sys.stderr,
        )
        return 2

    print(f"[whisper_sync] Loading model '{args.model}' ({args.device}/{args.compute_type})...")
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)

    language = None if args.lang.lower() == "auto" else args.lang
    print(f"[whisper_sync] Decoding audio via ffmpeg & transcribing: {in_path.name} (lang={language or 'auto'})...")
    audio_np = load_audio_16k_mono(in_path)
    segments_gen, info = model.transcribe(
        audio_np,
        language=language,
        word_timestamps=True,
        vad_filter=True,
        initial_prompt=args.initial_prompt,
    )

    segments_out: List[Dict[str, Any]] = []
    words_flat: List[Dict[str, Any]] = []

    for seg in segments_gen:
        seg_words = []
        if seg.words:
            for w in seg.words:
                item = {
                    "raw": w.word,
                    "word": w.word.strip(),
                    "start": round(float(w.start), 3),
                    "end": round(float(w.end), 3),
                    "probability": round(float(w.probability), 4),
                }
                seg_words.append(item)
                words_flat.append(item)
        segments_out.append(
            {
                "id": seg.id,
                "start": round(float(seg.start), 3),
                "end": round(float(seg.end), 3),
                "text": seg.text.strip(),
                "words": seg_words,
            }
        )

    duration = round(float(getattr(info, "duration", 0.0)), 3)
    if args.script_file and Path(args.script_file).exists():
        script_lines = Path(args.script_file).read_text(encoding="utf-8-sig").splitlines()
        chunks = align_clean_script_to_words(script_lines, words_flat, duration)
        print(f"[whisper_sync] Forced-aligned {len(chunks)} clean script lines from {args.script_file}")
    else:
        effective_max_words = args.max_words
        if (info.language == "th") and args.max_words == 5:
            # Whisper splits Thai into sub-word tokens; avoid chopping mid-word
            effective_max_words = 18
        chunks = build_karaoke_chunks(
            words_flat, max_chars=args.max_chars, max_words=effective_max_words
        )
    silences = detect_silences(words_flat, duration, min_silence=args.min_silence)

    words_json_path = out_dir / f"{stem}.words.json"
    karaoke_json_path = out_dir / f"{stem}.karaoke.json"
    srt_path = out_dir / f"{stem}.srt"

    words_payload = {
        "source": str(in_path),
        "language": info.language,
        "language_probability": round(float(info.language_probability), 4),
        "duration": duration,
        "word_count": len(words_flat),
        "silences": silences,
        "segments": segments_out,
        "words": [
            {"word": w["word"], "start": w["start"], "end": w["end"], "probability": w["probability"]}
            for w in words_flat
        ],
    }
    words_json_path.write_text(
        json.dumps(words_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    karaoke_payload = {
        "source": str(in_path),
        "language": info.language,
        "duration": duration,
        "chunks": chunks,
    }
    karaoke_json_path.write_text(
        json.dumps(karaoke_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    srt_lines: List[str] = []
    for c in chunks:
        srt_lines.append(str(c["index"]))
        srt_lines.append(f"{format_srt_time(c['start'])} --> {format_srt_time(c['end'])}")
        srt_lines.append(c["text"])
        srt_lines.append("")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    print(f"[whisper_sync] Done! Duration: {duration}s | Words: {len(words_flat)} | Chunks: {len(chunks)}")
    print(f"  -> {words_json_path}")
    print(f"  -> {karaoke_json_path}")
    print(f"  -> {srt_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
