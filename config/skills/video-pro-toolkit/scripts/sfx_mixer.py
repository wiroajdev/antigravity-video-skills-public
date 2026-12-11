#!/usr/bin/env python3
"""
Module 4: Shared SFX Layer Mixer (`sfx_mixer.py`)
Part of video-pro-toolkit — shared across all video production skills.

Layers real Openverse CC0/CC-BY SFX files onto a base sound bed (`bed.wav` or silence)
at exact timestamps from `cues.json` with automatic peak limiting.

Usage:
  python sfx_mixer.py --bed bed.wav --cues cues.json --sfx-dir ./sfx --out bed_pro.wav
  python sfx_mixer.py --duration 45.0 --cues cues.json --sfx-dir ./sfx --out bed_pro.wav \
    --map '{"boom":"sfx_boom.mp3","whoosh":"sfx_whoosh_v2.mp3","slam":"sfx_slam.mp3"}'
"""

import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

DEFAULT_MAP = {
    "boom": ("sfx_boom", 0.42),
    "whoosh": ("sfx_whoosh_v2", 0.34),
    "slam": ("sfx_slam", 0.65),
    "thunder": ("sfx_thunder", 0.45),
    "click": ("sfx_click", 0.30),
    "pop": ("sfx_pop", 0.32),
}


def decode_audio_mono(path: Path, sr: int = 48000) -> np.ndarray:
    """Decode any audio file (.mp3/.wav/.ogg) to peak-normalized mono float32 via ffmpeg."""
    cmd = [
        "ffmpeg", "-loglevel", "error",
        "-i", str(path),
        "-f", "s16le", "-ac", "1", "-ar", str(sr), "-",
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    peak = float(np.abs(arr).max()) if arr.size else 0.0
    return (arr / peak) if peak > 1e-6 else arr


def find_sfx_file(sfx_dir: Path, name_or_stem: str) -> Optional[Path]:
    """Find an SFX file by exact filename or stem with common audio extensions."""
    p = sfx_dir / name_or_stem
    if p.exists():
        return p
    for ext in (".mp3", ".wav", ".ogg", ".flac", ".m4a"):
        cand = sfx_dir / f"{name_or_stem}{ext}"
        if cand.exists():
            return cand
    # Fallback: match fallback stem without _v2
    if name_or_stem.endswith("_v2"):
        return find_sfx_file(sfx_dir, name_or_stem[:-3])
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Layer real SFX files onto a sound bed at exact cues.json timestamps."
    )
    parser.add_argument("--bed", default=None, help="Optional base WAV (e.g. bed.wav from sound_bed.py)")
    parser.add_argument("--duration", type=float, default=None, help="Duration in seconds if no --bed")
    parser.add_argument("--cues", required=True, help="Path to cues.json")
    parser.add_argument("--sfx-dir", required=True, help="Directory containing Openverse SFX files")
    parser.add_argument("--out", required=True, help="Output mixed WAV path (e.g. bed_pro.wav)")
    parser.add_argument("--map-file", default=None, help="Optional JSON mapping cue_key -> filename or [filename, gain]")
    parser.add_argument("--sr", type=int, default=48000, help="Sample rate (default: 48000)")
    args = parser.parse_args()

    cues = json.loads(Path(args.cues).read_text(encoding="utf-8-sig"))
    sfx_dir = Path(args.sfx_dir).resolve()
    sr = args.sr

    if args.bed and Path(args.bed).exists():
        with wave.open(args.bed, "rb") as wf:
            sr = wf.getframerate()
            nch = wf.getnchannels()
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            if nch > 1:
                raw = raw.reshape(-1, nch).mean(axis=1)
            buf = raw.copy()
    else:
        dur = float(args.duration or cues.get("duration", 30.0))
        buf = np.zeros(int(round(dur * sr)), dtype=np.float32)

    sfx_map: Dict[str, tuple] = dict(DEFAULT_MAP)
    if args.map_file and Path(args.map_file).exists():
        custom = json.loads(Path(args.map_file).read_text(encoding="utf-8-sig"))
        for k, v in custom.items():
            if isinstance(v, list) and len(v) >= 2:
                sfx_map[k] = (str(v[0]), float(v[1]))
            else:
                sfx_map[k] = (str(v), DEFAULT_MAP.get(k, ("", 0.40))[1])

    placed = 0
    cache: Dict[Path, np.ndarray] = {}
    for cue_key, (stem, gain) in sfx_map.items():
        timestamps = cues.get(cue_key)
        if not timestamps or not isinstance(timestamps, list):
            continue
        sfx_path = find_sfx_file(sfx_dir, stem)
        if not sfx_path:
            continue
        if sfx_path not in cache:
            cache[sfx_path] = decode_audio_mono(sfx_path, sr=sr)
        arr = cache[sfx_path]
        for ts in timestamps:
            if isinstance(ts, (list, tuple)):
                continue
            idx = int(round(float(ts) * sr))
            if 0 <= idx < len(buf):
                end = min(len(buf), idx + len(arr))
                buf[idx:end] += gain * arr[: end - idx]
                placed += 1

    peak = float(np.abs(buf).max()) if buf.size else 0.0
    if peak > 0.95:
        buf = buf / peak * 0.95

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((np.clip(buf, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

    print(f"[sfx_mixer] Placed {placed} real SFX hits ({len(cache)} unique files) -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
