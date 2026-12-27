#!/usr/bin/env python3
"""
Module 12: Cinematic Film Polish Engine (Color Grading Presets + Smooth Transitions + Grain)
Part of video-pro-toolkit — shared across all video production skills.

Unifies multi-source real B-roll footage into a cohesive broadcast/documentary look
with FFmpeg color presets, micro-sharpening, subtle organic film grain, vignette,
and smooth xfade camera transitions.

Built-in Looks (--look):
  - vox_editorial      : Warm documentary contrast, clean skin tones, subtle film depth
  - tech_cobalt        : Crisp cool-blue shadows, punchy modern AI/tech clarity
  - cinema_teal_orange : Blockbuster teal shadows + warm highlights
  - high_contrast_news : Bright, vibrant broadcast news look optimized for mobile TikTok
  - clean_neutral      : Gentle contrast + crispness without heavy color cast

Built-in Transitions (--transition):
  - smooth_fade   (fade)
  - whip_left     (smoothleft)
  - whip_right    (smoothright)
  - zoom_in       (zoomin)
  - flash_white   (fadewhite)
  - slide_up      (smoothup)
  - wipe_left     (wipeleft)

Usage:
  # Grade a single clip:
  python film_polish.py grade input.mp4 --look vox_editorial --grain 5 --vignette --output graded.mp4

  # Grade + stitch multiple clips with smooth transitions (normalizes resolution & fps):
  python film_polish.py stitch clip1.mp4 clip2.mp4 clip3.mp4 --look tech_cobalt \
    --transition whip_left --trans-dur 0.35 --aspect 9:16 --output polished_reel.mp4
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

LOOK_FILTERS: Dict[str, str] = {
    "vox_editorial": (
        "eq=contrast=1.08:brightness=0.015:saturation=1.10:gamma=0.98,"
        "colorbalance=rs=0.03:gs=0.01:bs=-0.03:rm=0.02:gm=0.0:bm=-0.02:rh=0.03:gh=0.01:bh=-0.02,"
        "unsharp=5:5:0.45:5:5:0.0"
    ),
    "tech_cobalt": (
        "eq=contrast=1.10:brightness=0.01:saturation=1.12:gamma=0.97,"
        "colorbalance=rs=-0.04:gs=0.01:bs=0.06:rm=-0.02:gm=0.01:bm=0.03:rh=0.02:gh=0.02:bh=0.04,"
        "unsharp=5:5:0.55:5:5:0.0"
    ),
    "cinema_teal_orange": (
        "eq=contrast=1.12:brightness=0.0:saturation=1.15:gamma=0.96,"
        "colorbalance=rs=-0.06:gs=0.02:bs=0.07:rm=0.02:gm=0.0:bm=-0.02:rh=0.07:gh=0.02:bh=-0.05,"
        "unsharp=5:5:0.45:5:5:0.0"
    ),
    "high_contrast_news": (
        "eq=contrast=1.11:brightness=0.03:saturation=1.16:gamma=1.02,"
        "unsharp=5:5:0.60:5:5:0.0"
    ),
    "clean_neutral": (
        "eq=contrast=1.04:brightness=0.01:saturation=1.05,"
        "unsharp=5:5:0.35:5:5:0.0"
    ),
}

TRANSITION_MAP: Dict[str, str] = {
    "smooth_fade": "fade",
    "whip_left": "smoothleft",
    "whip_right": "smoothright",
    "zoom_in": "zoomin",
    "flash_white": "fadewhite",
    "slide_up": "smoothup",
    "wipe_left": "wipeleft",
}

ASPECT_MAP: Dict[str, Tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
}


def probe_duration(path: Path) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def build_polish_vf(
    look: str,
    grain: int = 0,
    vignette: bool = False,
    scale_wh: Tuple[int, int] = None,
    fps: int = None,
) -> str:
    chain: List[str] = []
    if scale_wh:
        w, h = scale_wh
        chain.append(f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1")
    if fps:
        chain.append(f"fps={fps}")
    if look in LOOK_FILTERS:
        chain.append(LOOK_FILTERS[look])
    if grain > 0:
        g = max(1, min(20, grain))
        chain.append(f"noise=alls={g}:allf=t+u")
    if vignette:
        chain.append("vignette=angle=PI/5:mode=forward")
    chain.append("format=yuv420p")
    return ",".join(chain)


def cmd_grade(args: argparse.Namespace) -> int:
    src = Path(args.input).resolve()
    dst = Path(args.output).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    scale_wh = ASPECT_MAP[args.aspect] if args.aspect else None
    vf = build_polish_vf(args.look, args.grain, args.vignette, scale_wh=scale_wh, fps=args.fps)

    cmd = [
        "ffmpeg", "-y", "-i", str(src),
        "-vf", vf,
        "-c:v", "libx264", "-crf", str(args.crf), "-preset", "medium",
        "-c:a", "copy",
        str(dst),
    ]
    print(f"[film_polish] Grading '{src.name}' (look={args.look}, grain={args.grain}, vignette={args.vignette})...")
    subprocess.run(cmd, check=True)
    print(f"[film_polish] Saved -> {dst}")
    return 0


def cmd_stitch(args: argparse.Namespace) -> int:
    clips = [Path(c).resolve() for c in args.inputs]
    if len(clips) < 2:
        print("[ERROR] Need at least 2 input clips to stitch.", file=sys.stderr)
        return 1

    dst = Path(args.output).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    w, h = ASPECT_MAP[args.aspect]
    fps = args.fps
    tdur = args.trans_dur
    xfade_name = TRANSITION_MAP[args.transition]

    durations = [probe_duration(c) for c in clips]
    grade_vf = build_polish_vf(args.look, args.grain, args.vignette, scale_wh=(w, h), fps=fps)

    ffmpeg_inputs: List[str] = []
    filter_parts: List[str] = []
    for i, c in enumerate(clips):
        ffmpeg_inputs.extend(["-i", str(c)])
        filter_parts.append(f"[{i}:v]{grade_vf},settb=AVTB,setpts=PTS-STARTPTS[v{i}]")

    # Chain xfade filters sequentially
    prev_label = "v0"
    offset = max(0.2, durations[0] - tdur)
    for i in range(1, len(clips)):
        out_label = f"xf{i}" if i < len(clips) - 1 else "vout"
        filter_parts.append(
            f"[{prev_label}][v{i}]xfade=transition={xfade_name}:duration={tdur:.3f}:offset={offset:.3f}[{out_label}]"
        )
        prev_label = out_label
        if i < len(clips) - 1:
            offset += max(0.2, durations[i] - tdur)

    filter_complex = ";".join(filter_parts)
    cmd = [
        "ffmpeg", "-y",
        *ffmpeg_inputs,
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(args.crf), "-preset", "medium",
        "-an",
        str(dst),
    ]
    print(
        f"[film_polish] Stitching {len(clips)} clips ({w}x{h}@{fps}fps, look={args.look}, "
        f"transition={args.transition}/{tdur}s)..."
    )
    subprocess.run(cmd, check=True)
    print(f"[film_polish] Saved -> {dst}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Cinematic color grading & smooth transitions engine.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_grade = sub.add_parser("grade", help="Apply cinematic look/grain/vignette to a single video")
    p_grade.add_argument("input")
    p_grade.add_argument("--look", default="vox_editorial", choices=list(LOOK_FILTERS.keys()))
    p_grade.add_argument("--grain", type=int, default=4, help="Subtle film grain strength (0..12)")
    p_grade.add_argument("--vignette", action="store_true", help="Add subtle documentary vignette")
    p_grade.add_argument("--aspect", default=None, choices=list(ASPECT_MAP.keys()))
    p_grade.add_argument("--fps", type=int, default=None)
    p_grade.add_argument("--crf", type=int, default=18)
    p_grade.add_argument("--output", required=True)
    p_grade.set_defaults(func=cmd_grade)

    p_stitch = sub.add_parser("stitch", help="Grade & stitch multiple clips with smooth xfade transitions")
    p_stitch.add_argument("inputs", nargs="+")
    p_stitch.add_argument("--look", default="vox_editorial", choices=list(LOOK_FILTERS.keys()))
    p_stitch.add_argument("--transition", default="whip_left", choices=list(TRANSITION_MAP.keys()))
    p_stitch.add_argument("--trans-dur", type=float, default=0.35)
    p_stitch.add_argument("--grain", type=int, default=4)
    p_stitch.add_argument("--vignette", action="store_true")
    p_stitch.add_argument("--aspect", default="9:16", choices=list(ASPECT_MAP.keys()))
    p_stitch.add_argument("--fps", type=int, default=30)
    p_stitch.add_argument("--crf", type=int, default=18)
    p_stitch.add_argument("--output", required=True)
    p_stitch.set_defaults(func=cmd_stitch)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
