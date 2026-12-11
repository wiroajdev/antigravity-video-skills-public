"""Audio Stitcher, Procedural SFX Synthesizer (Whoosh + Click), Loudnorm (-14 LUFS), and Final MP4 Muxer."""
import argparse
import json
import os
import subprocess
import wave
import numpy as np

SR = 48000


def _read_wav_f32(path):
    with wave.open(path, "rb") as wf:
        assert wf.getnchannels() == 1 and wf.getsampwidth() == 2
        rate = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if rate != SR:
        # Linear resample fallback
        n_new = int(round(len(arr) * SR / float(rate)))
        arr = np.interp(np.linspace(0, len(arr) - 1, n_new), np.arange(len(arr)), arr).astype(np.float32)
    return arr


def _make_whoosh(dur=0.28, amp=0.14):
    n = int(SR * dur)
    t = np.linspace(0.0, 1.0, n, dtype=np.float32)
    rng = np.random.default_rng(42)
    noise = rng.standard_normal(n).astype(np.float32)
    # Soft low-pass smoothing via moving average for cinema-clean air whoosh
    k = 19
    noise = np.convolve(noise, np.ones(k, dtype=np.float32) / k, mode="same")
    env = np.sin(np.pi * t) ** 2.2
    # Subtle pitch sweep
    sweep = np.sin(2.0 * np.pi * (180 + 420 * t) * (t * dur)) * 0.15
    return ((noise * 0.85 + sweep) * env * amp).astype(np.float32)


def _make_click(dur=0.045, amp=0.20):
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, dtype=np.float32)
    env = np.exp(-t * 95.0)
    tone = np.sin(2.0 * np.pi * 1650.0 * t) * 0.6 + np.sin(2.0 * np.pi * 3200.0 * t) * 0.4
    return (tone * env * amp).astype(np.float32)


def build_and_mux(video_silent_mp4, audio_manifest_path, storyboard_path, out_mp4):
    with open(audio_manifest_path, "r", encoding="utf-8") as f:
        am = json.load(f)
    with open(storyboard_path, "r", encoding="utf-8") as f:
        sb = json.load(f)

    total_dur = float(am["total_duration"])
    total_samples = int(round(total_dur * SR)) + SR  # safety buffer
    mix = np.zeros(total_samples, dtype=np.float32)

    whoosh = _make_whoosh()
    click = _make_click()

    scene_map = {s.get("id", f"scene_{i+1:02d}"): s for i, s in enumerate(sb["scenes"])}

    for idx, sc in enumerate(am["scenes"]):
        wav_path = sc["wav_path"]
        t_start = float(sc["timeline_start"])
        vo = _read_wav_f32(wav_path)
        s0 = int(round(t_start * SR))
        s1 = min(total_samples, s0 + len(vo))
        mix[s0:s1] += vo[: s1 - s0]

        # Subtle whoosh on scene transitions (skip very first scene)
        if idx > 0:
            w0 = max(0, s0 - int(0.14 * SR))
            w1 = min(total_samples, w0 + len(whoosh))
            mix[w0:w1] += whoosh[: w1 - w0]

        # Optional click SFX timestamps relative to scene start
        sc_spec = scene_map.get(sc["id"], {})
        for ct in sc_spec.get("click_times", []):
            c0 = int(round((t_start + float(ct)) * SR))
            c1 = min(total_samples, c0 + len(click))
            if 0 <= c0 < total_samples:
                mix[c0:c1] += click[: c1 - c0]

    # Trim to exact total_duration
    exact_n = int(round(total_dur * SR))
    mix = np.clip(mix[:exact_n], -0.98, 0.98)

    work_dir = os.path.dirname(os.path.abspath(out_mp4))
    raw_mix_wav = os.path.join(work_dir, "_master_mix_raw.wav")
    norm_mix_wav = os.path.join(work_dir, "_master_mix_lufs.wav")

    pcm = (mix * 32767.0).astype(np.int16)
    with wave.open(raw_mix_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # Normalize to -14 LUFS for TikTok / Reels / YouTube Shorts
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", raw_mix_wav,
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
        norm_mix_wav,
    ], check=True)

    # Mux video + normalized master audio
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", video_silent_mp4,
        "-i", norm_mix_wav,
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        out_mp4,
    ], check=True)

    for tmp in (raw_mix_wav, norm_mix_wav):
        if os.path.exists(tmp):
            os.remove(tmp)

    print(f"Final muxed video saved: {out_mp4} ({os.path.getsize(out_mp4)/1024/1024:.2f} MB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--audio-manifest", required=True)
    ap.add_argument("--storyboard", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    build_and_mux(args.video, args.audio_manifest, args.storyboard, args.out)
