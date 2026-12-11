"""Google AI Studio / Gemini TTS Generator with Primary -> Secondary API Key Fallback.
Policy (Quality-First):
- Always uses Google AI Studio Gemini TTS (loaded from %USERPROFILE_ESCAPED%\\.gemini\\config\\shared\\gemini_tts.env).
- Tries PRIMARY key first; automatically switches to SECONDARY key on 429 / RESOURCE_EXHAUSTED.
- NEVER silently downgrades to edge-tts. If both keys are exhausted, raises a clear RuntimeError.
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave

ENV_PATH = r"%USERPROFILE%\.gemini\config\shared\gemini_tts.env"
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKENS_PATH = os.path.join(SKILL_DIR, "references", "style_tokens.json")

MODELS_PRIORITY = [
    "gemini-3.8-flash-tts",
    "gemini-3.1-flash-tts-preview",
    "gemini-2.5-flash-preview-tts",
]


def load_api_keys(env_path=ENV_PATH):
    if not os.path.exists(env_path):
        raise FileNotFoundError(
            f"Gemini TTS env file not found at {env_path}. "
            "Please configure GEMINI_TTS_API_KEY_PRIMARY and GEMINI_TTS_API_KEY_SECONDARY."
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
        raise ValueError(f"No GEMINI_TTS_API_KEY_PRIMARY or SECONDARY found in {env_path}")
    return keys


def call_gemini_tts(text, voice_name, style_prompt, keys, active_key_idx=0, timeout=60):
    """Generates audio bytes + mime_type via Gemini TTS API with Primary->Secondary key fallback."""
    # Send pure spoken script only — gemini-3.8-flash-tts & 3.1-flash-tts read inline English style prefixes aloud!
    prompt_text = text.strip()
    payload = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": prompt_text}]}],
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
                req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
                try:
                    with urllib.request.urlopen(req, timeout=timeout) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                    for p in parts:
                        if "inlineData" in p and p["inlineData"].get("data"):
                            mime = p["inlineData"].get("mimeType", "audio/wav")
                            raw = base64.b64decode(p["inlineData"]["data"])
                            return raw, mime, key_idx, key_label, model
                    last_err = f"No inlineData returned from {model} ({key_label}): {str(data)[:250]}"
                except urllib.error.HTTPError as e:
                    body = e.read().decode("utf-8", errors="replace")
                    last_err = f"{model} ({key_label}) HTTP {e.code}: {body[:250]}"
                    if e.code == 429 or "RESOURCE_EXHAUSTED" in body or "quota" in body.lower():
                        print(f"  [!] {key_label} hit quota/rate limit on {model}.", flush=True)
                        # If rate limit, try switching key immediately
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
            # If we broke out due to 429 on this key, move to next key
            if last_err and ("HTTP 429" in last_err or "RESOURCE_EXHAUSTED" in last_err):
                break

    raise RuntimeError(
        "ALL Gemini TTS API keys (PRIMARY and SECONDARY) failed or exhausted quota! "
        "Per Quality-First policy, refusing to downgrade to edge-tts. "
        f"Please wait for quota reset or supply manual Google AI Studio audio. Last error: {last_err}"
    )


def save_clean_wav(raw_bytes, mime_type, out_wav_path, sample_rate=48000):
    """Writes raw PCM or WAV bytes and normalizes to clean mono 48kHz WAV with tight silence trim."""
    tmp_path = out_wav_path + ".raw.wav"
    if raw_bytes[:4] == b"RIFF" or "wav" in mime_type.lower():
        with open(tmp_path, "wb") as f:
            f.write(raw_bytes)
    else:
        # Assume 24kHz 16-bit signed LE mono PCM (standard Gemini TTS output)
        rate = 24000
        if "rate=" in mime_type:
            try:
                rate = int(mime_type.split("rate=")[1].split(";")[0])
            except Exception:
                pass
        with wave.open(tmp_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(rate)
            wf.writeframes(raw_bytes)

    # Convert to 48kHz mono WAV and trim only excessive leading/trailing dead air
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", tmp_path,
        "-af", "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-48dB:stop_periods=-1:stop_duration=0.25:stop_threshold=-48dB",
        "-ar", str(sample_rate), "-ac", "1", "-c:a", "pcm_s16le",
        out_wav_path,
    ]
    subprocess.run(cmd, check=True)
    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    with wave.open(out_wav_path, "rb") as wf:
        dur = wf.getnframes() / float(wf.getframerate())
    return dur


def distribute_subtitles(subtitles, total_dur):
    """Distributes subtitle pill display windows proportionally by text length across total_dur."""
    if not subtitles:
        return []
    weights = [max(4, len(s.strip())) for s in subtitles]
    total_w = float(sum(weights))
    timed = []
    cur = 0.0
    for s, w in zip(subtitles, weights):
        seg = total_dur * (w / total_w)
        timed.append({
            "text": s.strip(),
            "start": round(cur, 3),
            "end": round(cur + seg, 3),
        })
        cur += seg
    if timed:
        timed[-1]["end"] = round(total_dur, 3)
    return timed


def generate_for_storyboard(storyboard_path, out_dir):
    with open(storyboard_path, "r", encoding="utf-8") as f:
        sb = json.load(f)
    with open(TOKENS_PATH, "r", encoding="utf-8") as f:
        tokens = json.load(f)

    os.makedirs(out_dir, exist_ok=True)
    keys = load_api_keys()

    voice_preset_name = sb.get("voice_preset", tokens["default_voice_preset"])
    vp = tokens["voice_presets"].get(voice_preset_name, tokens["voice_presets"]["male_friendly_energetic"])
    voice_name = sb.get("voice_name", vp["voice_name"])
    style_prompt = sb.get("voice_style_prompt", vp["style_prompt"])
    leading_sil = float(tokens["audio"]["leading_silence_sec"])
    scene_gap = float(tokens["audio"]["scene_gap_sec"])
    trailing_pad = float(tokens["audio"]["trailing_pad_sec"])

    active_key_idx = 0
    manifest_scenes = []
    timeline_cursor = leading_sil

    for idx, sc in enumerate(sb["scenes"]):
        sc_id = sc.get("id", f"scene_{idx+1:02d}")
        tts_text = sc["tts_text"].strip()
        wav_path = os.path.join(out_dir, f"{sc_id}.wav")

        print(f"[{idx+1}/{len(sb['scenes'])}] Generating TTS for {sc_id}...", flush=True)
        raw, mime, active_key_idx, key_label, model_used = call_gemini_tts(
            tts_text, voice_name, style_prompt, keys, active_key_idx=active_key_idx
        )
        dur = save_clean_wav(raw, mime, wav_path)
        print(f"  -> OK ({key_label} / {model_used}) | {dur:.2f}s | {wav_path}", flush=True)

        subs = sc.get("subtitles", [])
        timed_subs = distribute_subtitles(subs, dur)

        manifest_scenes.append({
            "id": sc_id,
            "wav_path": wav_path,
            "duration": round(dur, 3),
            "timeline_start": round(timeline_cursor, 3),
            "timeline_end": round(timeline_cursor + dur, 3),
            "subtitles": timed_subs,
        })
        timeline_cursor += dur + scene_gap
        # Gentle pacing to stay friendly with free tier RPM
        if idx < len(sb["scenes"]) - 1:
            time.sleep(1.2)

    total_duration = round(timeline_cursor - scene_gap + trailing_pad, 3)
    manifest = {
        "voice_name": voice_name,
        "leading_silence_sec": leading_sil,
        "scene_gap_sec": scene_gap,
        "trailing_pad_sec": trailing_pad,
        "total_duration": total_duration,
        "scenes": manifest_scenes,
    }
    manifest_path = os.path.join(out_dir, "audio_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"Audio manifest saved: {manifest_path} (total={total_duration:.2f}s)")
    return manifest_path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", help="Path to storyboard.json")
    ap.add_argument("--out-dir", help="Output directory for WAV files and audio_manifest.json")
    ap.add_argument("--test-text", help="Quick single-sentence TTS smoke test")
    ap.add_argument("--test-out", help="Output WAV path for smoke test")
    args = ap.parse_args()

    if args.test_text:
        keys = load_api_keys()
        with open(TOKENS_PATH, "r", encoding="utf-8") as f:
            tokens = json.load(f)
        vp = tokens["voice_presets"][tokens["default_voice_preset"]]
        raw, mime, _, klabel, model = call_gemini_tts(args.test_text, vp["voice_name"], vp["style_prompt"], keys)
        out_p = args.test_out or "test_tts.wav"
        dur = save_clean_wav(raw, mime, out_p)
        print(f"TEST OK: {klabel} / {model} | {dur:.2f}s -> {out_p}")
    elif args.storyboard and args.out_dir:
        generate_for_storyboard(args.storyboard, args.out_dir)
    else:
        ap.print_help()
        sys.exit(1)
