#!/usr/bin/env python3
"""
Flexible Voiceover Generator for gadget-review-studio.

Engines:
  - gemini (Default / Recommended): Auto Google AI Studio Gemini TTS API with
    Primary -> Secondary API key fallback (loaded from
    %USERPROFILE_ESCAPED%\\.gemini\\config\\shared\\gemini_tts.env).
    Never silently downgrades to edge-tts.
  - edge (Explicit opt-in only): Free local Microsoft edge-tts fallback.

Features:
  - Splits long review scripts by paragraph/chunk so 2-4 minute scripts synthesize
    cleanly without truncation.
  - Concatenates chunks with natural 0.25s breath pauses and adds 0.5s leading
    silence pad so AAC/loudnorm never clips the first syllable.
  - Writes <out>.chunks.json with exact per-paragraph timestamps.
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

ENV_PATH = r"%USERPROFILE%\.gemini\config\shared\gemini_tts.env"
MODELS_PRIORITY = [
    "gemini-3.8-flash-tts",
    "gemini-3.1-flash-tts-preview",
    "gemini-2.5-flash-preview-tts",
]


def load_api_keys(env_path: str = ENV_PATH):
    if not os.path.exists(env_path):
        raise FileNotFoundError(
            f"Gemini TTS env file not found at {env_path}. "
            "Configure GEMINI_TTS_API_KEY_PRIMARY and GEMINI_TTS_API_KEY_SECONDARY."
        )
    env = {}
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    keys = []
    if env.get("GEMINI_TTS_API_KEY_PRIMARY"):
        keys.append(("PRIMARY", env["GEMINI_TTS_API_KEY_PRIMARY"]))
    if env.get("GEMINI_TTS_API_KEY_SECONDARY"):
        keys.append(("SECONDARY", env["GEMINI_TTS_API_KEY_SECONDARY"]))
    if not keys:
        raise ValueError(f"No GEMINI_TTS_API_KEY_PRIMARY/SECONDARY found in {env_path}")
    return keys


def call_gemini_tts(text: str, voice_name: str, keys, active_key_idx: int = 0, timeout: int = 90):
    """Send pure spoken script to Gemini TTS API with Primary->Secondary fallback."""
    payload = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": text.strip()}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": voice_name}
                }
            },
        },
    }).encode("utf-8")

    last_err = None
    for key_idx in range(active_key_idx, len(keys)):
        key_label, api_key = keys[key_idx]
        for model in MODELS_PRIORITY:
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
                            return raw, mime, key_idx, key_label, model
                    last_err = f"No inlineData from {model} ({key_label}): {str(data)[:220]}"
                except urllib.error.HTTPError as e:
                    body = e.read().decode("utf-8", errors="replace")
                    last_err = f"{model} ({key_label}) HTTP {e.code}: {body[:220]}"
                    if e.code == 429 or "RESOURCE_EXHAUSTED" in body or "quota" in body.lower():
                        print(f"  [!] {key_label} hit quota on {model}, switching...", flush=True)
                        break
                    elif e.code in (404, 503):
                        print(f"  [!] {model} unavailable (HTTP {e.code}), trying next model...", flush=True)
                        break
                    elif attempt == 0:
                        time.sleep(2.0)
                except Exception as e:
                    last_err = f"{model} ({key_label}) ERR: {e}"
                    if attempt == 0:
                        time.sleep(2.0)
            if last_err and ("HTTP 429" in last_err or "RESOURCE_EXHAUSTED" in last_err):
                break

    raise RuntimeError(
        "ALL Gemini TTS API keys failed or exhausted quota! "
        "Refusing to silently downgrade to edge-tts. "
        f"Use --engine edge explicitly if you want edge-tts, or supply manual audio. Last error: {last_err}"
    )


def bytes_to_clean_wav(raw_bytes: bytes, mime_type: str, out_wav: str, sample_rate: int = 48000):
    raw_tmp = out_wav + ".raw.wav"
    if raw_bytes[:4] == b"RIFF" or "wav" in mime_type.lower():
        with open(raw_tmp, "wb") as f:
            f.write(raw_bytes)
    else:
        rate = 24000
        if "rate=" in mime_type:
            try:
                rate = int(mime_type.split("rate=")[1].split(";")[0].strip())
            except ValueError:
                pass
        with wave.open(raw_tmp, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(rate)
            wf.writeframes(raw_bytes)

    cmd = [
        "ffmpeg", "-y", "-i", raw_tmp,
        "-af", "silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,areverse,silenceremove=start_periods=1:start_threshold=-45dB:detection=peak,areverse",
        "-ar", str(sample_rate), "-ac", "1", "-c:a", "pcm_s16le", out_wav,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(raw_tmp):
        os.remove(raw_tmp)


def probe_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ], text=True).strip()
    return float(out)


def split_chunks(script_text: str, max_chars: int = 380):
    paragraphs = [p.strip() for p in script_text.splitlines() if p.strip()]
    chunks = []
    buf = ""
    for para in paragraphs:
        if len(buf) + len(para) + 1 <= max_chars:
            buf = (buf + " " + para).strip()
        else:
            if buf:
                chunks.append(buf)
            buf = para
    if buf:
        chunks.append(buf)
    return chunks


def generate_edge_tts(text: str, voice: str, out_wav: str, sample_rate: int = 48000):
    mp3_tmp = out_wav + ".mp3"
    subprocess.run(
        [sys.executable, "-m", "edge_tts", "--voice", voice, "--text", text, "--write-media", mp3_tmp],
        check=True,
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", mp3_tmp,
        "-ar", str(sample_rate), "-ac", "1", "-c:a", "pcm_s16le", out_wav,
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(mp3_tmp):
        os.remove(mp3_tmp)


def main():
    ap = argparse.ArgumentParser(description="Gadget Review Studio Voiceover Generator")
    ap.add_argument("--script", required=True, help="Path to clean UTF-8 spoken script text file")
    ap.add_argument("--out", required=True, help="Output WAV path (e.g. output/01_for_tools/vo.wav)")
    ap.add_argument("--engine", choices=["gemini", "edge"], default="gemini")
    ap.add_argument("--voice", default="Puck", help="Gemini voice (Puck, Kore, Aoede, Charon) or edge-tts voice")
    ap.add_argument("--lead-pad", type=float, default=0.5, help="Leading silence seconds (default 0.5)")
    ap.add_argument("--gap-sec", type=float, default=0.28, help="Pause seconds between chunks")
    ap.add_argument("--max-chars", type=int, default=380, help="Max characters per TTS chunk")
    args = ap.parse_args()

    script_text = Path(args.script).read_text(encoding="utf-8")
    chunks = split_chunks(script_text, max_chars=args.max_chars)
    if not chunks:
        raise ValueError("Script file is empty.")

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    keys = load_api_keys() if args.engine == "gemini" else []
    active_key_idx = 0

    chunk_meta = []
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        concat_inputs = []

        # Leading silence
        lead_wav = str(tmp / "lead.wav")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
            "-t", f"{args.lead_pad:.3f}", "-c:a", "pcm_s16le", lead_wav,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        concat_inputs.append(lead_wav)

        gap_wav = str(tmp / "gap.wav")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
            "-t", f"{args.gap_sec:.3f}", "-c:a", "pcm_s16le", gap_wav,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        cursor = args.lead_pad
        for idx, text in enumerate(chunks, 1):
            c_wav = str(tmp / f"chunk_{idx:03d}.wav")
            if args.engine == "gemini":
                print(f"[TTS {idx}/{len(chunks)}] Calling Gemini TTS ({args.voice})...", flush=True)
                raw, mime, active_key_idx, key_label, model = call_gemini_tts(
                    text, args.voice, keys, active_key_idx=active_key_idx
                )
                print(f"  -> OK ({model}, {key_label})", flush=True)
                bytes_to_clean_wav(raw, mime, c_wav)
            else:
                edge_voice = args.voice if "-" in args.voice else "th-TH-NiwatNeural"
                print(f"[TTS {idx}/{len(chunks)}] Calling edge-tts ({edge_voice})...", flush=True)
                generate_edge_tts(text, edge_voice, c_wav)

            dur = probe_duration(c_wav)
            chunk_meta.append({
                "index": idx,
                "start": round(cursor, 3),
                "end": round(cursor + dur, 3),
                "duration": round(dur, 3),
                "text": text,
            })
            concat_inputs.append(c_wav)
            cursor += dur
            if idx < len(chunks):
                concat_inputs.append(gap_wav)
                cursor += args.gap_sec

        # Trailing 0.4s pad
        tail_wav = str(tmp / "tail.wav")
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
            "-t", "0.4", "-c:a", "pcm_s16le", tail_wav,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        concat_inputs.append(tail_wav)

        list_file = tmp / "concat.txt"
        list_file.write_text(
            "\n".join(f"file '{p.replace(chr(92), '/')}'" for p in concat_inputs),
            encoding="utf-8",
        )
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(list_file),
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(out_path),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    total_dur = probe_duration(str(out_path))
    meta_path = out_path.with_suffix(".chunks.json")
    meta_path.write_text(
        json.dumps({"audio": str(out_path), "duration": round(total_dur, 3), "chunks": chunk_meta}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"DONE: {out_path} ({total_dur:.2f}s) | metadata: {meta_path}")


if __name__ == "__main__":
    main()
