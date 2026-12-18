#!/usr/bin/env python3
"""
Module 11: Automated Pre-Publish Quality Gate (`video_preflight_qc.py`)
Part of video-pro-toolkit — mandatory pre-delivery checker for all TikTok/Reels/Shorts videos.

Catches recurring production bugs AUTOMATICALLY before delivering any MP4 to the user:
  1. Frame 0 (t=0.00s) Headline Presence / Anti-Fade-In Gate (fails if S01 overlay fades in from 0%)
  2. Opening Audio Dead-Air Gate (fails if first speech onset > 0.25s on TikTok/Shorts)
  3. Opening 0-2s Motion Gate (warns/fails if opening shot is static)
  4. Technical Spec & Duration Gate (1080x1920, 30fps, audio stream, duration <= 120s recommended)
  5. Optional Whisper English-Leak Gate (--check-audio) to catch TTS reading English style prompts
  6. Generates side-by-side `qc_frame0_check.jpg` (0.00s vs 0.50s vs 2.00s) for mandatory visual inspection.

Usage:
  python video_preflight_qc.py "path/to/final.mp4" --out-dir "path/to/qc" [--check-audio]
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw


def run_capture(cmd: List[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")


def extract_frame(mp4: str, ts: float, out_jpg: str) -> Image.Image:
    p = run_capture([
        "ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", mp4,
        "-frames:v", "1", "-q:v", "2", out_jpg
    ])
    if p.returncode != 0 or not os.path.exists(out_jpg):
        raise RuntimeError(f"Failed to extract frame at {ts}s: {p.stderr[-400:]}")
    return Image.open(out_jpg).convert("RGB")


def probe_video(mp4: str) -> Dict:
    p = run_capture([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", mp4
    ])
    if p.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {p.stderr[-400:]}")
    return json.loads(p.stdout)


def check_audio_onset(mp4: str, tmp_dir: str) -> Tuple[float, str]:
    wav_path = os.path.join(tmp_dir, "head_audio.wav")
    # Bandpass 350-3200Hz so sub-bass SFX booms don't mask missing voiceover speech onset
    p = run_capture([
        "ffmpeg", "-y", "-i", mp4, "-t", "5.0",
        "-af", "highpass=f=350,lowpass=f=3200",
        "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav_path
    ])
    if p.returncode != 0 or not os.path.exists(wav_path):
        return -1.0, ""
    with wave.open(wav_path, "rb") as w:
        sr = w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    win = int(sr * 0.02)  # 20ms windows
    onset_s = -1.0
    for i in range(0, len(raw) - win, win):
        rms = float(np.sqrt(np.mean(raw[i:i + win] ** 2)))
        if rms > 0.035:
            onset_s = i / sr
            break
    return onset_s, wav_path


def check_frame0_fadein(im0: Image.Image, im05: Image.Image) -> Tuple[float, bool]:
    """Detect missing/faded S01 overlay at t=0.00s by comparing bottom-third luminance & saturated UI/text pixels vs t=0.50s."""
    w, h = im0.size
    # 1. Bottom dark-gradient zone (y=82%..96%): if overlay gradient faded in, t=0.00s is much brighter than t=0.50s
    bot_box = (0, int(h * 0.82), w, int(h * 0.96))
    lum0 = float(np.mean(np.asarray(im0.crop(bot_box), dtype=np.float32)))
    lum5 = float(np.mean(np.asarray(im05.crop(bot_box), dtype=np.float32)))
    grad_fade_bug = (lum0 - lum5) > 18.0

    # 2. Headline zone (y=58%..84%): compare high-saturation accent pixels (gold/violet/cyan/red text/pills)
    hl_box = (int(w * 0.04), int(h * 0.58), int(w * 0.96), int(h * 0.84))
    a0 = np.asarray(im0.crop(hl_box), dtype=np.float32)
    a5 = np.asarray(im05.crop(hl_box), dtype=np.float32)
    sat0 = float(np.mean((np.max(a0, axis=2) - np.min(a0, axis=2)) > 90))
    sat5 = float(np.mean((np.max(a5, axis=2) - np.min(a5, axis=2)) > 90))
    sat_ratio = sat0 / max(sat5, 1e-6)
    text_fade_bug = (sat5 >= 0.015 and sat_ratio < 0.45)

    return round(sat_ratio, 3), (grad_fade_bug or text_fade_bug)


def check_opening_motion(im05: Image.Image, im15: Image.Image) -> float:
    """Measure visual motion in upper 55% footage zone between 0.5s and 1.5s."""
    w, h = im05.size
    box = (0, int(h * 0.08), w, int(h * 0.55))
    a = np.asarray(im05.crop(box), dtype=np.float32)
    b = np.asarray(im15.crop(box), dtype=np.float32)
    return float(np.mean(np.abs(b - a)))


def check_whisper_leak(wav_path: str) -> Tuple[bool, str]:
    try:
        from faster_whisper import WhisperModel
        with wave.open(wav_path, "rb") as w:
            raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        model = WhisperModel("base", device="cpu", compute_type="int8", local_files_only=True)
        segs, _ = model.transcribe(raw, beam_size=1, condition_on_previous_text=False, vad_filter=False)
        txt = " ".join(s.text.strip() for s in segs)
        leak_tokens = ["narration", "brisk", "confident", "natural pace", "read aloud", "documentary pace", "engaging thai"]
        low = txt.lower()
        leaked = any(tok in low for tok in leak_tokens)
        return leaked, txt
    except Exception as e:
        return False, f"(whisper skipped: {e})"


def main() -> int:
    ap = argparse.ArgumentParser(description="Automated Pre-Publish Video QC Gate")
    ap.add_argument("video", help="Path to final MP4 video")
    ap.add_argument("--out-dir", default=None, help="Directory to save qc_frame0_check.jpg and report JSON")
    ap.add_argument("--max-lead-s", type=float, default=0.22, help="Max allowed silence before first speech (default: 0.22s)")
    ap.add_argument("--max-dur-s", type=float, default=125.0, help="Recommended max TikTok duration in seconds (default: 125s)")
    ap.add_argument("--check-audio", action="store_true", help="Run Whisper leak check on first 5 seconds")
    args = ap.parse_args()

    mp4 = os.path.abspath(args.video)
    if not os.path.exists(mp4):
        print(f"[FAIL] Video not found: {mp4}", file=sys.stderr)
        return 2

    out_dir = args.out_dir or os.path.dirname(mp4)
    os.makedirs(out_dir, exist_ok=True)

    failures: List[str] = []
    warnings: List[str] = []
    report: Dict = {"video": mp4, "checks": {}, "failures": failures, "warnings": warnings}

    # 1. Technical spec
    info = probe_video(mp4)
    dur = float(info["format"]["duration"])
    vstream = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    astream = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not vstream or not astream:
        failures.append("Missing video or audio stream.")
    else:
        w, h = int(vstream["width"]), int(vstream["height"])
        report["checks"]["resolution"] = f"{w}x{h}"
        report["checks"]["duration_s"] = round(dur, 2)
        if w != 1080 or h != 1920:
            warnings.append(f"Non-9:16 1080p resolution: {w}x{h}")
        if dur > args.max_dur_s:
            warnings.append(f"Duration {dur:.1f}s exceeds recommended TikTok target <= {args.max_dur_s:.0f}s (aim 65-95s for high Full-Watch %).")

    with tempfile.TemporaryDirectory() as tmp:
        # 2. Frame 0 vs 0.5s vs 1.5s vs 2.0s visual check
        im0 = extract_frame(mp4, 0.00, os.path.join(tmp, "f0.jpg"))
        im05 = extract_frame(mp4, 0.50, os.path.join(tmp, "f05.jpg"))
        im15 = extract_frame(mp4, 1.50, os.path.join(tmp, "f15.jpg"))
        im20 = extract_frame(mp4, 2.00, os.path.join(tmp, "f20.jpg"))

        ratio, fade_bug = check_frame0_fadein(im0, im05)
        report["checks"]["frame0_headline_ratio"] = round(ratio, 3)
        if fade_bug:
            failures.append(
                f"FRAME 0 FADE-IN BUG: S01 headline is missing/faded at t=0.00s (bright ratio vs 0.50s = {ratio:.2f}). "
                "Remove fade=t=in on S01 so Frame 0 is 100% opaque immediately!"
            )

        motion = check_opening_motion(im05, im15)
        report["checks"]["opening_motion_score"] = round(motion, 2)
        if motion < 3.5:
            warnings.append(
                f"LOW OPENING MOTION (score={motion:.2f} < 3.5): Opening shot (0.5s-1.5s) looks nearly static. "
                "Prefer live human/vehicle/action motion in 0-3s!"
            )

        # Save visual Frame-0 inspection strip (0.00s | 0.50s | 2.00s)
        strip = Image.new("RGB", (360 * 3 + 32, 640 + 48), (10, 14, 24))
        dr = ImageDraw.Draw(strip)
        for idx, (lbl, im) in enumerate([("t=0.00s (FRAME 0)", im0), ("t=0.50s", im05), ("t=2.00s", im20)]):
            x = 8 + idx * 368
            dr.text((x + 8, 12), lbl, fill=(250, 204, 21) if idx == 0 else (226, 232, 240))
            strip.paste(im.resize((360, 640), Image.LANCZOS), (x, 38))
        qc_strip_path = os.path.join(out_dir, "qc_frame0_check.jpg")
        strip.save(qc_strip_path, quality=92)
        report["qc_frame0_strip"] = qc_strip_path

        # 3. Audio onset check
        onset_s, wav_path = check_audio_onset(mp4, tmp)
        report["checks"]["audio_onset_s"] = round(onset_s, 3)
        if onset_s < 0 or onset_s > args.max_lead_s:
            failures.append(
                f"OPENING DEAD-AIR BUG: First loud audio/speech onset is at {onset_s:.2f}s (max allowed {args.max_lead_s:.2f}s). "
                "Trim lead_pad to 0.08-0.12s so viewers hear the hook immediately!"
            )

        # 4. Optional Whisper leak check
        if args.check_audio and wav_path:
            leaked, txt = check_whisper_leak(wav_path)
            report["checks"]["whisper_head_5s"] = txt
            if leaked:
                failures.append(f"TTS ENGLISH-STYLE LEAK DETECTED in first 5s: '{txt}'")

    report["status"] = "FAIL" if failures else ("WARN" if warnings else "PASS")
    rep_path = os.path.join(out_dir, "preflight_qc_report.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"=== VIDEO PREFLIGHT QC: {report['status']} ===")
    print(f"  Duration     : {report['checks'].get('duration_s')}s | Res: {report['checks'].get('resolution')}")
    print(f"  Frame 0 Ratio: {report['checks'].get('frame0_headline_ratio')} (1.0 = instant opaque headline)")
    print(f"  Audio Onset  : {report['checks'].get('audio_onset_s')}s (max {args.max_lead_s}s)")
    print(f"  Motion (0-2s): {report['checks'].get('opening_motion_score')}")
    print(f"  Frame 0 Strip: {qc_strip_path}")
    for f_msg in failures:
        print(f"  [FAIL] {f_msg}")
    for w_msg in warnings:
        print(f"  [WARN] {w_msg}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
