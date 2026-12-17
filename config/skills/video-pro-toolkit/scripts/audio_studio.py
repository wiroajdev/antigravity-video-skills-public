#!/usr/bin/env python3
"""
Module 9: One-Command Audio Studio (`audio_studio.py`)
Part of video-pro-toolkit — shared across all video production skills.

Unified end-to-end audio production pipeline:
  1. Voiceover input: Gemini TTS (Primary->Secondary API keys, never silently
     downgrades), Microsoft Edge-TTS (explicit opt-in), or User Recording.
  2. Auto Silence Trimming per line + configurable leading silence pad (default
     0.45s so AAC/loudnorm never clips the first syllable).
  3. Studio Vocal Cleanup & FX Presets via `voice_enhance.py` (noisereduce +
     Spotify Pedalboard: clean, podcast, cinema, warm, radio, phone).
  4. Exact millisecond `vo_manifest.json` for automatic video cut & scene sync.
  5. Optional Whisper word-level sync (`whisper_sync.py` with forced alignment)
     producing `.words.json`, `.karaoke.json`, and `.srt`.
  6. Optional BGM with smooth voice-driven auto-ducking + SFX layering
     (real Openverse SFX or crisp procedural fallback SFX) + `-14 LUFS` master.

Usage:
  # Script -> Edge-TTS -> trimmed lines -> vo_manifest.json -> Whisper -> Master WAV
  python audio_studio.py --script-file script.txt --out-dir ./audio_out \\
    --engine edge --lang th --preset clean --whisper --bgm bgm.mp3

  # Script -> Gemini TTS -> Studio Master
  python audio_studio.py --script-file script.txt --out-dir ./audio_out \\
    --engine gemini --voice Kore --lang th --preset clean --whisper

  # User's own voice recording -> Denoise + Podcast FX + BGM ducking + Master WAV
  python audio_studio.py --voice-file my_mic.m4a --out-dir ./audio_out \\
    --preset podcast --denoise --whisper --bgm bgm.mp3
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from voice_enhance import (  # noqa: E402
    PRESETS,
    apply_loudnorm_ffmpeg,
    decode_audio_float32,
    enhance_audio_array,
    trim_silence_array,
    write_wav_pcm16,
)

GEMINI_ENV_PATH = r"C:\Users\wiroa\.gemini\config\shared\gemini_tts.env"
GEMINI_MODELS_PRIORITY = [
    "gemini-3.8-flash-tts",
    "gemini-3.8-flash-lite-tts",
]


# ---------------------------------------------------------------------------
# TTS Engines
# ---------------------------------------------------------------------------

def load_gemini_keys(env_path: str = GEMINI_ENV_PATH) -> List[Tuple[str, str]]:
    if not os.path.exists(env_path):
        raise FileNotFoundError(
            f"Gemini TTS env file not found at {env_path}. "
            "Configure GEMINI_TTS_API_KEY_PRIMARY / GEMINI_TTS_API_KEY_SECONDARY, "
            "or pass --engine edge explicitly."
        )
    env: Dict[str, str] = {}
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    keys: List[Tuple[str, str]] = []
    ordered_suffixes = ["PRIMARY", "SECONDARY", "TERTIARY", "QUATERNARY"]
    seen: set = set()
    for sfx in ordered_suffixes:
        env_k = f"GEMINI_TTS_API_KEY_{sfx}"
        if env.get(env_k):
            keys.append((sfx, env[env_k]))
            seen.add(env_k)
    for k, v in env.items():
        if k.startswith("GEMINI_TTS_API_KEY_") and k not in seen and v:
            keys.append((k.replace("GEMINI_TTS_API_KEY_", ""), v))
    if not keys:
        raise ValueError(f"No GEMINI_TTS_API_KEY_* found in {env_path}")
    return keys


def synth_gemini_line(
    text: str,
    voice_name: str,
    keys: List[Tuple[str, str]],
    active_key_idx: int = 0,
    style: Optional[str] = None,
    timeout: int = 120,
) -> Tuple[bytes, str, int, str]:
    """Call Google AI Studio Gemini TTS API with multi-key fallback (4+ keys)."""
    body_obj: Dict[str, Any] = {
        "contents": [{"role": "user", "parts": [{"text": text.strip()}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": voice_name}
                }
            },
        },
    }
    if style and style.strip():
        body_obj["systemInstruction"] = {
            "parts": [{"text": style.strip()}]
        }
    payload = json.dumps(body_obj).encode("utf-8")

    last_err = None
    for key_idx in range(active_key_idx, len(keys)):
        key_label, api_key = keys[key_idx]
        for model in GEMINI_MODELS_PRIORITY:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            for attempt in range(2):
                req = urllib.request.Request(
                    url, data=payload, headers={"Content-Type": "application/json"}
                )
                try:
                    with urllib.request.urlopen(req, timeout=timeout) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                    for p in parts:
                        if "inlineData" in p and p["inlineData"].get("data"):
                            mime = p["inlineData"].get("mimeType", "audio/pcm")
                            raw = base64.b64decode(p["inlineData"]["data"])
                            return raw, mime, key_idx, model
                    last_err = f"No inlineData from {model} ({key_label}): {str(data)[:200]}"
                except urllib.error.HTTPError as e:
                    body = e.read().decode("utf-8", errors="replace")
                    last_err = f"{model} ({key_label}) HTTP {e.code}: {body[:200]}"
                    if e.code == 429 or "RESOURCE_EXHAUSTED" in body or "quota" in body.lower():
                        break
                    if e.code in (404, 503):
                        break
                    if attempt == 0:
                        time.sleep(2.0)
                except Exception as e:
                    last_err = f"{model} ({key_label}) ERR: {e}"
                    if attempt == 0:
                        time.sleep(2.0)
            if last_err and ("HTTP 429" in last_err or "RESOURCE_EXHAUSTED" in last_err):
                break

    raise RuntimeError(
        "ALL Gemini TTS API keys failed or exhausted quota. "
        "Refusing to silently downgrade to edge-tts. "
        f"Pass --engine edge explicitly if you want edge-tts. Last error: {last_err}"
    )


def decode_gemini_bytes(raw: bytes, mime: str, target_sr: int = 48000) -> np.ndarray:
    """Convert Gemini TTS PCM/audio bytes to mono float32 at target_sr."""
    if "pcm" in mime.lower() or "L16" in mime:
        # Gemini returns 24kHz 16-bit signed little-endian mono PCM
        pcm_sr = 24000
        if "rate=" in mime:
            try:
                pcm_sr = int(mime.split("rate=")[1].split(";")[0])
            except ValueError:
                pass
        with tempfile.TemporaryDirectory() as td:
            raw_path = Path(td) / "in.pcm"
            raw_path.write_bytes(raw)
            cmd = [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-f",
                "s16le",
                "-ar",
                str(pcm_sr),
                "-ac",
                "1",
                "-i",
                str(raw_path),
                "-f",
                "f32le",
                "-ar",
                str(target_sr),
                "-ac",
                "1",
                "-",
            ]
            out = subprocess.check_output(cmd)
            return np.frombuffer(out, dtype=np.float32).copy()

    with tempfile.TemporaryDirectory() as td:
        ext = ".wav" if "wav" in mime.lower() else ".mp3"
        tmp = Path(td) / f"in{ext}"
        tmp.write_bytes(raw)
        arr, _ = decode_audio_float32(tmp, sr=target_sr, mono=True)
        return arr


async def _synth_edge_async(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    import edge_tts

    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await comm.save(str(out_mp3))


def synth_edge_line(text: str, voice: str, rate: str, target_sr: int = 48000) -> np.ndarray:
    """Synthesize one line with Microsoft Edge-TTS and return float32 mono array."""
    with tempfile.TemporaryDirectory() as td:
        mp3_path = Path(td) / "line.mp3"
        asyncio.run(_synth_edge_async(text, voice, rate, mp3_path))
        arr, _ = decode_audio_float32(mp3_path, sr=target_sr, mono=True)
        return arr


# ---------------------------------------------------------------------------
# Procedural Fallback SFX + BGM Auto-Ducking
# ---------------------------------------------------------------------------

def synth_procedural_sfx(name: str, sr: int = 48000) -> np.ndarray:
    """Generate clean procedural fallback SFX when no real file is found."""
    rng = np.random.default_rng(42)
    key = name.lower().strip()

    if "whoosh" in key or "swoosh" in key:
        dur = 0.45
        t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
        env = np.sin(np.pi * t / dur) ** 1.8
        noise = rng.standard_normal(len(t)).astype(np.float32)
        # Simple moving-average sweep approximation via modulated carrier
        sweep = np.sin(2.0 * np.pi * (180.0 + 700.0 * (t / dur)) * t)
        sig = (0.55 * noise + 0.45 * sweep) * env * 0.45
        return sig.astype(np.float32)

    if "boom" in key or "slam" in key or "impact" in key:
        dur = 0.75
        t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
        freq = 110.0 * np.exp(-5.0 * t) + 38.0
        phase = 2.0 * np.pi * np.cumsum(freq) / sr
        env = np.exp(-4.2 * t)
        thump = np.sin(phase) * env
        click = rng.standard_normal(len(t)).astype(np.float32) * np.exp(-35.0 * t) * 0.4
        return np.clip((thump + click) * 0.75, -1.0, 1.0).astype(np.float32)

    if "click" in key or "tick" in key:
        dur = 0.08
        t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
        sig = np.sin(2.0 * np.pi * 1900.0 * t) * np.exp(-65.0 * t) * 0.55
        return sig.astype(np.float32)

    # Default: crisp UI pop
    dur = 0.14
    t = np.linspace(0, dur, int(sr * dur), endpoint=False, dtype=np.float32)
    freq = 420.0 + 520.0 * (t / dur)
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    sig = np.sin(phase) * np.exp(-22.0 * t) * 0.50
    return sig.astype(np.float32)


def prepare_bgm_ducked(
    bgm_path: Path,
    voice_mono: np.ndarray,
    sr: int = 48000,
    base_gain: float = 0.22,
    duck_gain: float = 0.08,
    fade_in_s: float = 0.8,
    fade_out_s: float = 1.5,
) -> np.ndarray:
    """Loop/trim BGM to match voice length and smoothly duck whenever speech is active."""
    bgm, _ = decode_audio_float32(bgm_path, sr=sr, mono=True)
    n = len(voice_mono)
    if len(bgm) == 0 or n == 0:
        return np.zeros(n, dtype=np.float32)

    # Loop with short crossfade if BGM is shorter than voice
    if len(bgm) < n:
        reps = int(np.ceil(n / len(bgm)))
        bgm = np.tile(bgm, reps)[:n]
    else:
        bgm = bgm[:n].copy()

    # Peak normalize BGM to ~0.9 before gain envelope
    peak = float(np.abs(bgm).max())
    if peak > 1e-6:
        bgm = bgm / peak * 0.9

    # Compute speech activity envelope in 50ms hops, smoothed for natural ducking
    hop = max(1, int(sr * 0.05))
    n_hops = max(1, int(np.ceil(n / hop)))
    padded = np.pad(voice_mono, (0, n_hops * hop - n))
    rms = np.sqrt(np.mean(padded.reshape(n_hops, hop) ** 2, axis=1) + 1e-12)
    speech_active = (rms > 0.015).astype(np.float32)

    # Smooth attack/release (release slower than attack)
    env_hop = np.empty_like(speech_active)
    cur = 0.0
    for i, active in enumerate(speech_active):
        if active > cur:
            cur = cur + 0.45 * (active - cur)  # fast duck down
        else:
            cur = cur + 0.12 * (active - cur)  # smooth swell back up
        env_hop[i] = cur

    gain_hop = base_gain * (1.0 - env_hop) + duck_gain * env_hop
    x_old = np.linspace(0, n, n_hops, endpoint=False)
    x_new = np.arange(n, dtype=np.float32)
    gain = np.interp(x_new, x_old, gain_hop).astype(np.float32)

    out = bgm * gain

    # Edge fades
    fi = min(n, int(round(fade_in_s * sr)))
    if fi > 0:
        out[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    fo = min(n, int(round(fade_out_s * sr)))
    if fo > 0:
        out[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

    return out


def find_sfx_file(sfx_dir: Optional[Path], name: str) -> Optional[Path]:
    if not sfx_dir or not sfx_dir.exists():
        return None
    for cand_name in (name, f"sfx_{name}"):
        p = sfx_dir / cand_name
        if p.exists():
            return p
        for ext in (".wav", ".mp3", ".ogg", ".flac", ".m4a"):
            cand = sfx_dir / f"{cand_name}{ext}"
            if cand.exists():
                return cand
    return None


# ---------------------------------------------------------------------------
# Input Loaders
# ---------------------------------------------------------------------------

def load_script_items(
    script_file: Optional[Path],
    manifest_in: Optional[Path],
    default_gap: float,
) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    if manifest_in:
        raw = json.loads(manifest_in.read_text(encoding="utf-8-sig"))
        rows = raw.get("lines", raw) if isinstance(raw, dict) else raw
        for idx, row in enumerate(rows, start=1):
            if isinstance(row, str):
                text = row.strip()
                if text:
                    items.append(
                        {"id": f"line_{idx:02d}", "text": text, "pause_after": default_gap, "sfx": [], "fx": None}
                    )
            elif isinstance(row, dict) and str(row.get("text", "")).strip():
                items.append(
                    {
                        "id": str(row.get("id") or f"line_{idx:02d}"),
                        "text": str(row["text"]).strip(),
                        "pause_after": float(row.get("pause_after", default_gap)),
                        "sfx": list(row.get("sfx", []) or []),
                        "fx": row.get("fx"),
                    }
                )
    elif script_file:
        for idx, raw_line in enumerate(script_file.read_text(encoding="utf-8-sig").splitlines(), start=1):
            text = raw_line.strip()
            if not text or text.startswith("#"):
                continue
            items.append(
                {"id": f"line_{idx:02d}", "text": text, "pause_after": default_gap, "sfx": [], "fx": None}
            )
    return items


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="One-Command Audio Studio: TTS/Recording -> Trim/Enhance -> vo_manifest.json -> Whisper -> BGM/SFX -> -14 LUFS Master."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--script-file", help="Text file with 1 spoken line per row")
    src.add_argument("--manifest-in", help="JSON file with line objects [{id, text, pause_after, sfx, fx}]")
    src.add_argument("--voice-file", help="Existing voice recording (.wav/.mp3/.m4a/.mp4)")

    parser.add_argument("--out-dir", required=True, help="Output folder for lines/, vo_manifest.json, sync/, master_audio.wav")
    parser.add_argument("--engine", choices=("gemini", "edge"), default="gemini", help="TTS engine (default: gemini)")
    parser.add_argument("--lang", default="th", help="Language code for defaults & Whisper (default: th)")
    parser.add_argument("--voice", default=None, help="Voice name (e.g. Kore/Puck for gemini, th-TH-PremwadeeNeural/en-US-AndrewNeural for edge)")
    parser.add_argument("--rate", default="+0%", help="Edge-TTS speaking rate (e.g. +12%%, -5%%; default: +0%%)")
    parser.add_argument("--style", default=None, help="Plain-English Gemini TTS style/tone prompt (sent via systemInstruction)")
    parser.add_argument("--single-pass", action="store_true", help="Synthesize entire Gemini script in 1 single API call (10x quota savings; pair with --whisper)")

    parser.add_argument("--preset", choices=PRESETS, default=None, help="Vocal FX preset (default: clean for TTS, podcast for recording)")
    parser.add_argument("--denoise", action="store_true", help="Enable non-stationary noise reduction")
    parser.add_argument("--denoise-strength", type=float, default=0.75, help="Denoise strength 0.0-1.0 (default: 0.75)")
    parser.add_argument("--no-trim", action="store_true", help="Disable per-line auto silence trimming")
    parser.add_argument("--trim-thresh-db", type=float, default=-42.0, help="Silence trim threshold in dB (default: -42)")
    parser.add_argument("--lead-pad", type=float, default=0.45, help="Leading silence before first word in seconds (default: 0.45)")
    parser.add_argument("--tail-pad", type=float, default=0.35, help="Trailing silence after last word in seconds (default: 0.35)")
    parser.add_argument("--gap", type=float, default=0.22, help="Default pause between lines in seconds (default: 0.22)")

    parser.add_argument("--whisper", action="store_true", help="Run whisper_sync.py to produce .words.json, .karaoke.json, .srt")
    parser.add_argument("--whisper-model", default="base", help="Whisper model size (default: base)")

    parser.add_argument("--bgm", default=None, help="Optional BGM audio file (auto-ducked under speech)")
    parser.add_argument("--bgm-gain", type=float, default=0.22, help="BGM level when voice is silent (default: 0.22)")
    parser.add_argument("--bgm-duck", type=float, default=0.08, help="BGM level while speaking (default: 0.08)")
    parser.add_argument("--sfx-dir", default=None, help="Optional folder containing real SFX files")
    parser.add_argument("--sfx-gain", type=float, default=0.38, help="Default SFX gain (default: 0.38)")

    parser.add_argument("--lufs", type=float, default=-14.0, help="Master loudness target in LUFS (default: -14.0)")
    parser.add_argument("--sr", type=int, default=48000, help="Audio sample rate (default: 48000)")
    args = parser.parse_args()

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    sr = args.sr

    default_preset = args.preset or ("podcast" if args.voice_file else "clean")
    manifest: Dict[str, Any] = {
        "mode": "recording" if args.voice_file else f"tts:{args.engine}",
        "lang": args.lang,
        "sr": sr,
        "lead_pad_s": args.lead_pad,
        "preset": default_preset,
        "denoise": args.denoise,
        "lines": [],
    }
    sfx_events: List[Tuple[float, str]] = []
    clean_script_lines: List[str] = []

    if args.voice_file:
        rec_path = Path(args.voice_file).resolve()
        if not rec_path.exists():
            print(f"ERROR: Voice file not found: {rec_path}", file=sys.stderr)
            return 1
        raw_voice, _ = decode_audio_float32(rec_path, sr=sr, mono=True)
        proc_voice, _ = enhance_audio_array(
            raw_voice,
            sr=sr,
            preset=default_preset,
            denoise=args.denoise,
            denoise_strength=args.denoise_strength,
            trim_silence=not args.no_trim,
            trim_thresh_db=args.trim_thresh_db,
            pad_start_s=0.03,
            pad_end_s=0.06,
        )
        lead_samples = np.zeros(int(round(args.lead_pad * sr)), dtype=np.float32)
        tail_samples = np.zeros(int(round(args.tail_pad * sr)), dtype=np.float32)
        voice_track = np.concatenate([lead_samples, proc_voice, tail_samples])
        manifest["lines"].append(
            {
                "id": "recording_01",
                "file": str(rec_path),
                "start_s": round(args.lead_pad, 4),
                "end_s": round(args.lead_pad + len(proc_voice) / sr, 4),
                "duration_s": round(len(proc_voice) / sr, 4),
                "start_ms": int(round(args.lead_pad * 1000)),
                "end_ms": int(round((args.lead_pad + len(proc_voice) / sr) * 1000)),
                "duration_ms": int(round((len(proc_voice) / sr) * 1000)),
            }
        )
    else:
        items = load_script_items(
            Path(args.script_file).resolve() if args.script_file else None,
            Path(args.manifest_in).resolve() if args.manifest_in else None,
            default_gap=args.gap,
        )
        if not items:
            print("ERROR: No non-empty script lines found.", file=sys.stderr)
            return 1

        if args.engine == "gemini":
            voice_name = args.voice or "Kore"
            gemini_keys = load_gemini_keys()
            active_key_idx = 0
        else:
            if args.voice:
                voice_name = args.voice
            else:
                voice_name = "th-TH-PremwadeeNeural" if args.lang.lower().startswith("th") else "en-US-AndrewNeural"
            gemini_keys = []
            active_key_idx = 0

        manifest["voice"] = voice_name
        lines_dir = out_dir / "lines"
        lines_dir.mkdir(parents=True, exist_ok=True)

        chunks: List[np.ndarray] = [np.zeros(int(round(args.lead_pad * sr)), dtype=np.float32)]
        cursor_s = args.lead_pad

        if args.engine == "gemini" and args.single_pass:
            full_text = "\n\n".join(it["text"].strip() for it in items if it.get("text", "").strip())
            clean_script_lines = [it["text"].strip() for it in items if it.get("text", "").strip()]
            print(f"[1/1] Single-Pass Synthesizing {len(items)} lines ({args.engine}:{voice_name})...", flush=True)
            raw_b, mime, active_key_idx, used_model = synth_gemini_line(
                full_text, voice_name, gemini_keys, active_key_idx=active_key_idx, style=args.style
            )
            arr = decode_gemini_bytes(raw_b, mime, target_sr=sr)
            manifest["tts_model"] = used_model
            manifest["single_pass"] = True
            arr, _ = enhance_audio_array(
                arr, sr=sr, preset=default_preset, denoise=args.denoise,
                denoise_strength=args.denoise_strength, trim_silence=not args.no_trim,
                trim_thresh_db=args.trim_thresh_db, pad_start_s=0.02, pad_end_s=0.05,
            )
            chunks.append(arr)
            if args.tail_pad > 0:
                chunks.append(np.zeros(int(round(args.tail_pad * sr)), dtype=np.float32))
            dur_s = len(arr) / sr
            manifest["lines"].append({
                "id": "full", "text": full_text, "file": str(out_dir / "voiceover.wav"),
                "fx": default_preset, "sfx": [],
                "start_s": round(args.lead_pad, 4), "end_s": round(args.lead_pad + dur_s, 4),
                "duration_s": round(dur_s, 4),
                "start_ms": int(round(args.lead_pad * 1000)),
                "end_ms": int(round((args.lead_pad + dur_s) * 1000)),
                "duration_ms": int(round(dur_s * 1000)),
            })
        else:
            for idx, item in enumerate(items, start=1):
                lid = item["id"]
                text = item["text"]
                clean_script_lines.append(text)
                line_fx = item.get("fx") or default_preset
                print(f"[{idx}/{len(items)}] Synthesizing {lid} ({args.engine}:{voice_name})...", flush=True)

                if args.engine == "gemini":
                    raw_b, mime, active_key_idx, used_model = synth_gemini_line(
                        text, voice_name, gemini_keys, active_key_idx=active_key_idx, style=args.style
                    )
                    arr = decode_gemini_bytes(raw_b, mime, target_sr=sr)
                    manifest["tts_model"] = used_model
                else:
                    arr = synth_edge_line(text, voice_name, args.rate, target_sr=sr)

                arr, _ = enhance_audio_array(
                    arr,
                    sr=sr,
                    preset=line_fx,
                    denoise=args.denoise,
                    denoise_strength=args.denoise_strength,
                    trim_silence=not args.no_trim,
                    trim_thresh_db=args.trim_thresh_db,
                    pad_start_s=0.02,
                    pad_end_s=0.05,
                )

                line_wav = lines_dir / f"{lid}.wav"
                write_wav_pcm16(line_wav, arr, sr=sr)

                dur_s = len(arr) / sr
                start_s = cursor_s
                end_s = start_s + dur_s

                for sfx_name in item.get("sfx", []):
                    sfx_events.append((start_s, str(sfx_name)))

                manifest["lines"].append(
                    {
                        "id": lid,
                        "text": text,
                        "file": str(line_wav),
                        "fx": line_fx,
                        "sfx": item.get("sfx", []),
                        "start_s": round(start_s, 4),
                        "end_s": round(end_s, 4),
                        "duration_s": round(dur_s, 4),
                        "start_ms": int(round(start_s * 1000)),
                        "end_ms": int(round(end_s * 1000)),
                        "duration_ms": int(round(dur_s * 1000)),
                    }
                )

                chunks.append(arr)
                pause_s = float(item.get("pause_after", args.gap)) if idx < len(items) else args.tail_pad
                if pause_s > 0:
                    chunks.append(np.zeros(int(round(pause_s * sr)), dtype=np.float32))
                    cursor_s = end_s + pause_s
                else:
                    cursor_s = end_s

        voice_track = np.concatenate(chunks)

    total_duration_s = len(voice_track) / sr
    manifest["total_duration_s"] = round(total_duration_s, 4)
    manifest["total_duration_ms"] = int(round(total_duration_s * 1000))

    # Write clean voiceover.wav
    vo_wav = out_dir / "voiceover.wav"
    write_wav_pcm16(vo_wav, voice_track, sr=sr)
    manifest["voiceover_wav"] = str(vo_wav)

    # Mix BGM + SFX onto master buffer
    master_buf = voice_track.copy()
    if args.bgm:
        bgm_path = Path(args.bgm).resolve()
        if not bgm_path.exists():
            print(f"WARNING: BGM file not found, skipping: {bgm_path}", file=sys.stderr)
        else:
            ducked_bgm = prepare_bgm_ducked(
                bgm_path,
                voice_track,
                sr=sr,
                base_gain=args.bgm_gain,
                duck_gain=args.bgm_duck,
            )
            master_buf += ducked_bgm
            manifest["bgm"] = str(bgm_path)

    if sfx_events:
        sfx_dir = Path(args.sfx_dir).resolve() if args.sfx_dir else None
        sfx_cache: Dict[str, np.ndarray] = {}
        placed_sfx = []
        for ts, sfx_name in sfx_events:
            if sfx_name not in sfx_cache:
                found = find_sfx_file(sfx_dir, sfx_name)
                if found:
                    arr_sfx, _ = decode_audio_float32(found, sr=sr, mono=True)
                    pk = float(np.abs(arr_sfx).max())
                    sfx_cache[sfx_name] = (arr_sfx / pk) if pk > 1e-6 else arr_sfx
                else:
                    sfx_cache[sfx_name] = synth_procedural_sfx(sfx_name, sr=sr)
            s_arr = sfx_cache[sfx_name]
            idx0 = int(round(ts * sr))
            if 0 <= idx0 < len(master_buf):
                end0 = min(len(master_buf), idx0 + len(s_arr))
                master_buf[idx0:end0] += args.sfx_gain * s_arr[: end0 - idx0]
                placed_sfx.append({"name": sfx_name, "time_s": round(ts, 4)})
        manifest["sfx_placed"] = placed_sfx

    # Soft peak safety before loudnorm
    peak = float(np.abs(master_buf).max()) if master_buf.size else 0.0
    if peak > 0.98:
        master_buf = master_buf / peak * 0.98

    master_wav = out_dir / "master_audio.wav"
    with tempfile.TemporaryDirectory() as td:
        pre_master = Path(td) / "pre_master.wav"
        write_wav_pcm16(pre_master, master_buf, sr=sr)
        apply_loudnorm_ffmpeg(pre_master, master_wav, target_lufs=args.lufs, sr=sr)
    manifest["master_wav"] = str(master_wav)
    manifest["lufs"] = args.lufs

    # Optional Whisper word-level sync
    if args.whisper:
        sync_dir = out_dir / "sync"
        sync_dir.mkdir(parents=True, exist_ok=True)
        whisper_script = SCRIPT_DIR / "whisper_sync.py"
        cmd = [
            sys.executable,
            str(whisper_script),
            str(vo_wav),
            "--out-dir",
            str(sync_dir),
            "--lang",
            args.lang,
            "--model",
            args.whisper_model,
        ]
        if clean_script_lines:
            clean_txt = sync_dir / "clean_script.txt"
            clean_txt.write_text("\n".join(clean_script_lines), encoding="utf-8")
            cmd.extend(["--script-file", str(clean_txt)])
        print("[Whisper] Running word-level sync...", flush=True)
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"WARNING: whisper_sync.py failed: {proc.stderr[:400]}", file=sys.stderr)
        else:
            manifest["sync_dir"] = str(sync_dir)
            manifest["words_json"] = str(sync_dir / f"{vo_wav.stem}.words.json")
            manifest["karaoke_json"] = str(sync_dir / f"{vo_wav.stem}.karaoke.json")
            manifest["srt"] = str(sync_dir / f"{vo_wav.stem}.srt")

    manifest_path = out_dir / "vo_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[DONE] Manifest: {manifest_path}")
    print(f"[DONE] Master  : {master_wav} ({total_duration_s:.2f}s @ {args.lufs} LUFS)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
