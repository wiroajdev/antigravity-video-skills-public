#!/usr/bin/env python3
"""
Module 8: Studio Voice Cleanup & FX Engine (`voice_enhance.py`)
Part of video-pro-toolkit — shared across all video production skills.

Provides CPU-fast studio vocal cleanup (non-stationary spectral denoise via
noisereduce) and Spotify Pedalboard C++ audio FX presets + FFmpeg -14 LUFS
loudness normalization.

Presets:
  - clean   : Gentle highpass + light compression + clarity (ideal for TTS)
  - podcast : Broadcast vocal chain (warmth, mud cut, clarity, gate, compressor)
  - cinema  : Deep narrator weight + subtle room ambience (documentary/trailer)
  - warm    : Smooth, gentle storytelling tone
  - radio   : Band-limited walkie-talkie / dispatch FX
  - phone   : Telephone / wiretap / leaked call FX
  - none    : Bypass Pedalboard FX (only optional denoise / trim / loudnorm)

Usage:
  python voice_enhance.py input.wav -o clean.wav --preset podcast --denoise --lufs -14
  python voice_enhance.py voice.mp3 -o radio.wav --preset radio
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np

PRESETS = ("clean", "podcast", "cinema", "warm", "radio", "phone", "none")


def decode_audio_float32(path: Path, sr: int = 48000, mono: bool = True) -> Tuple[np.ndarray, int]:
    """Decode any audio/video file to float32 numpy array via ffmpeg."""
    ac = "1" if mono else "2"
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-i",
        str(path),
        "-f",
        "f32le",
        "-ac",
        ac,
        "-ar",
        str(sr),
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffmpeg decode failed for {path}: {proc.stderr.decode('utf-8', errors='replace')[:400]}"
        )
    arr = np.frombuffer(proc.stdout, dtype=np.float32).copy()
    if not mono:
        arr = arr.reshape(-1, 2).T  # (channels, samples)
    return arr, sr


def write_wav_pcm16(path: Path, audio: np.ndarray, sr: int = 48000) -> None:
    """Write mono (N,) or stereo (2, N) float32 audio in [-1, 1] to 16-bit PCM WAV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    arr = np.clip(audio, -1.0, 1.0)
    if arr.ndim == 2:
        nch = arr.shape[0]
        interleaved = arr.T.reshape(-1)
    else:
        nch = 1
        interleaved = arr
    pcm = (interleaved * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(nch)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def trim_silence_array(
    audio: np.ndarray,
    sr: int,
    thresh_db: float = -42.0,
    pad_start_s: float = 0.03,
    pad_end_s: float = 0.06,
    frame_ms: float = 10.0,
) -> Tuple[np.ndarray, Dict[str, float]]:
    """Trim leading and trailing silence below thresh_db while preserving small pads."""
    mono = audio.mean(axis=0) if audio.ndim == 2 else audio
    n = len(mono)
    if n == 0:
        return audio, {"trimmed_start_s": 0.0, "trimmed_end_s": 0.0, "duration_s": 0.0}

    win = max(1, int(round(sr * frame_ms / 1000.0)))
    thresh_lin = 10.0 ** (thresh_db / 20.0)

    # Compute RMS per frame
    n_frames = max(1, n // win)
    trimmed = mono[: n_frames * win].reshape(n_frames, win)
    rms = np.sqrt(np.mean(trimmed * trimmed, axis=1) + 1e-12)
    active = np.where(rms >= thresh_lin)[0]

    if active.size == 0:
        return audio, {"trimmed_start_s": 0.0, "trimmed_end_s": 0.0, "duration_s": round(n / sr, 4)}

    start_idx = max(0, int(active[0] * win) - int(round(pad_start_s * sr)))
    end_idx = min(n, int((active[-1] + 1) * win) + int(round(pad_end_s * sr)))

    out = audio[:, start_idx:end_idx] if audio.ndim == 2 else audio[start_idx:end_idx]
    info = {
        "trimmed_start_s": round(start_idx / sr, 4),
        "trimmed_end_s": round((n - end_idx) / sr, 4),
        "duration_s": round((end_idx - start_idx) / sr, 4),
    }
    return out, info


def build_pedalboard_preset(preset: str):
    """Build a Spotify Pedalboard FX chain for the given preset name."""
    from pedalboard import (
        Compressor,
        Distortion,
        Gain,
        HighpassFilter,
        HighShelfFilter,
        Limiter,
        LowpassFilter,
        LowShelfFilter,
        NoiseGate,
        PeakFilter,
        Pedalboard,
        Reverb,
    )

    p = preset.lower().strip()
    if p == "none":
        return Pedalboard([])
    if p == "clean":
        return Pedalboard(
            [
                HighpassFilter(cutoff_frequency_hz=80.0),
                Compressor(threshold_db=-20.0, ratio=2.5, attack_ms=10.0, release_ms=100.0),
                HighShelfFilter(cutoff_frequency_hz=3500.0, gain_db=1.5),
                Limiter(threshold_db=-1.0, release_ms=60.0),
            ]
        )
    if p == "podcast":
        return Pedalboard(
            [
                HighpassFilter(cutoff_frequency_hz=85.0),
                NoiseGate(threshold_db=-42.0, ratio=4.0, attack_ms=5.0, release_ms=120.0),
                LowShelfFilter(cutoff_frequency_hz=140.0, gain_db=2.0),
                PeakFilter(cutoff_frequency_hz=280.0, gain_db=-2.5, q=1.2),
                PeakFilter(cutoff_frequency_hz=3200.0, gain_db=2.5, q=1.1),
                Compressor(threshold_db=-18.0, ratio=3.5, attack_ms=8.0, release_ms=80.0),
                Gain(gain_db=2.0),
                Limiter(threshold_db=-1.0, release_ms=50.0),
            ]
        )
    if p == "cinema":
        return Pedalboard(
            [
                HighpassFilter(cutoff_frequency_hz=70.0),
                LowShelfFilter(cutoff_frequency_hz=120.0, gain_db=3.0),
                PeakFilter(cutoff_frequency_hz=2800.0, gain_db=2.0, q=1.0),
                Compressor(threshold_db=-16.0, ratio=4.0, attack_ms=8.0, release_ms=90.0),
                Reverb(room_size=0.22, damping=0.65, wet_level=0.07, dry_level=0.95, width=0.6),
                Gain(gain_db=1.5),
                Limiter(threshold_db=-1.0, release_ms=50.0),
            ]
        )
    if p == "warm":
        return Pedalboard(
            [
                HighpassFilter(cutoff_frequency_hz=75.0),
                LowShelfFilter(cutoff_frequency_hz=150.0, gain_db=2.5),
                HighShelfFilter(cutoff_frequency_hz=6500.0, gain_db=-1.0),
                Compressor(threshold_db=-19.0, ratio=2.5, attack_ms=12.0, release_ms=110.0),
                Limiter(threshold_db=-1.0, release_ms=60.0),
            ]
        )
    if p == "radio":
        return Pedalboard(
            [
                HighpassFilter(cutoff_frequency_hz=450.0),
                LowpassFilter(cutoff_frequency_hz=3200.0),
                Distortion(drive_db=10.0),
                Compressor(threshold_db=-22.0, ratio=6.0, attack_ms=3.0, release_ms=60.0),
                Gain(gain_db=-2.0),
                Limiter(threshold_db=-1.5, release_ms=40.0),
            ]
        )
    if p == "phone":
        return Pedalboard(
            [
                HighpassFilter(cutoff_frequency_hz=350.0),
                LowpassFilter(cutoff_frequency_hz=3400.0),
                PeakFilter(cutoff_frequency_hz=1500.0, gain_db=4.0, q=1.4),
                Distortion(drive_db=4.0),
                Compressor(threshold_db=-20.0, ratio=5.0, attack_ms=4.0, release_ms=70.0),
                Limiter(threshold_db=-1.5, release_ms=40.0),
            ]
        )
    raise ValueError(f"Unknown preset '{preset}'. Choose from: {', '.join(PRESETS)}")


def apply_loudnorm_ffmpeg(in_wav: Path, out_wav: Path, target_lufs: float = -14.0, sr: int = 48000) -> None:
    """Normalize loudness to target LUFS via FFmpeg loudnorm filter."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-loglevel",
        "error",
        "-i",
        str(in_wav),
        "-af",
        f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
        "-ar",
        str(sr),
        "-c:a",
        "pcm_s16le",
        str(out_wav),
    ]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"ffmpeg loudnorm failed: {proc.stderr.decode('utf-8', errors='replace')[:400]}"
        )


def enhance_audio_array(
    audio: np.ndarray,
    sr: int = 48000,
    preset: str = "podcast",
    denoise: bool = False,
    denoise_strength: float = 0.75,
    trim_silence: bool = False,
    trim_thresh_db: float = -42.0,
    pad_start_s: float = 0.03,
    pad_end_s: float = 0.06,
) -> Tuple[np.ndarray, Dict[str, object]]:
    """Run optional denoise, Pedalboard FX preset, and optional silence trimming on a float32 array."""
    y = audio.astype(np.float32, copy=True)
    meta: Dict[str, object] = {
        "preset": preset,
        "denoise": denoise,
        "sr": sr,
        "input_duration_s": round(y.shape[-1] / sr, 4),
    }

    if denoise:
        import noisereduce as nr

        y = nr.reduce_noise(
            y=y,
            sr=sr,
            prop_decrease=float(np.clip(denoise_strength, 0.0, 1.0)),
            stationary=False,
        ).astype(np.float32)

    if preset and preset.lower() != "none":
        board = build_pedalboard_preset(preset)
        y = board(y, sr).astype(np.float32)

    if trim_silence:
        y, trim_info = trim_silence_array(
            y,
            sr=sr,
            thresh_db=trim_thresh_db,
            pad_start_s=pad_start_s,
            pad_end_s=pad_end_s,
        )
        meta["trim"] = trim_info

    meta["output_duration_s"] = round(y.shape[-1] / sr, 4)
    return y, meta


def enhance_audio_file(
    input_path: Path,
    output_path: Path,
    preset: str = "podcast",
    denoise: bool = False,
    denoise_strength: float = 0.75,
    trim_silence: bool = False,
    trim_thresh_db: float = -42.0,
    pad_start_s: float = 0.03,
    pad_end_s: float = 0.06,
    lufs: Optional[float] = -14.0,
    sr: int = 48000,
) -> Dict[str, object]:
    """End-to-end file enhancement: decode -> denoise -> FX -> trim -> optional loudnorm."""
    audio, sr = decode_audio_float32(input_path, sr=sr, mono=True)
    processed, meta = enhance_audio_array(
        audio,
        sr=sr,
        preset=preset,
        denoise=denoise,
        denoise_strength=denoise_strength,
        trim_silence=trim_silence,
        trim_thresh_db=trim_thresh_db,
        pad_start_s=pad_start_s,
        pad_end_s=pad_end_s,
    )

    if lufs is not None:
        with tempfile.TemporaryDirectory() as td:
            tmp_wav = Path(td) / "pre_loudnorm.wav"
            write_wav_pcm16(tmp_wav, processed, sr=sr)
            apply_loudnorm_ffmpeg(tmp_wav, output_path, target_lufs=lufs, sr=sr)
        meta["lufs"] = lufs
    else:
        write_wav_pcm16(output_path, processed, sr=sr)
        meta["lufs"] = None

    meta["input"] = str(input_path)
    meta["output"] = str(output_path)
    return meta


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Studio vocal cleanup (noisereduce) + Spotify Pedalboard FX + FFmpeg loudnorm."
    )
    parser.add_argument("input", help="Input audio/video file (.wav, .mp3, .m4a, .mp4, etc.)")
    parser.add_argument("-o", "--output", required=True, help="Output WAV path")
    parser.add_argument(
        "--preset",
        choices=PRESETS,
        default="podcast",
        help="Studio FX preset (default: podcast)",
    )
    parser.add_argument("--denoise", action="store_true", help="Enable non-stationary noise reduction")
    parser.add_argument(
        "--denoise-strength",
        type=float,
        default=0.75,
        help="Denoise strength 0.0-1.0 (default: 0.75)",
    )
    parser.add_argument("--trim-silence", action="store_true", help="Trim leading/trailing silence")
    parser.add_argument("--trim-thresh-db", type=float, default=-42.0, help="Silence threshold in dB")
    parser.add_argument("--pad-start", type=float, default=0.03, help="Leading pad after trim (seconds)")
    parser.add_argument("--pad-end", type=float, default=0.06, help="Trailing pad after trim (seconds)")
    parser.add_argument(
        "--lufs",
        type=float,
        default=-14.0,
        help="Target loudness in LUFS (pass --no-loudnorm to skip; default: -14.0)",
    )
    parser.add_argument("--no-loudnorm", action="store_true", help="Skip FFmpeg loudnorm pass")
    parser.add_argument("--sr", type=int, default=48000, help="Output sample rate (default: 48000)")
    args = parser.parse_args()

    in_path = Path(args.input).resolve()
    out_path = Path(args.output).resolve()
    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 1

    meta = enhance_audio_file(
        input_path=in_path,
        output_path=out_path,
        preset=args.preset,
        denoise=args.denoise,
        denoise_strength=args.denoise_strength,
        trim_silence=args.trim_silence,
        trim_thresh_db=args.trim_thresh_db,
        pad_start_s=args.pad_start,
        pad_end_s=args.pad_end,
        lufs=None if args.no_loudnorm else args.lufs,
        sr=args.sr,
    )
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
