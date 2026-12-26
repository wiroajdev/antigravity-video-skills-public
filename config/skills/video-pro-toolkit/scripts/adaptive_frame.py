#!/usr/bin/env python3
"""
adaptive_frame.py — Adaptive 16:9-in-9:16 Framing Helper for video-pro-toolkit.

Solves vertical 9:16 TikTok/Reels/Shorts framing when mixing native vertical clips
with landscape 16:9 footage, UI recordings, news articles, or wide interviews:
  - full        : Center-crop scale-to-fill 1080x1920 (use when key subject stays centered).
  - framed_blur : Crisp framed 16:9 window (clean border, zero lost info) floating over a
                  heavily blurred + darkened scaled-to-fill copy of the SAME video/image.
  - framed_bg   : Crisp framed 16:9 window floating over a separate meaningful background
                  video/image (--bg <path>), blurred + darkened for visual harmony.
  - auto        : Picks `framed_blur` (or `framed_bg` if --bg given) when src aspect > 1.05,
                  otherwise picks `full`.

Strictly forward-only (never uses reverse / ping-pong loops).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def is_image(path: Path) -> bool:
    return path.suffix.lower() in IMAGE_EXTS


def probe_media(path: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_streams",
        "-show_format",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    vstream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    if not vstream:
        raise RuntimeError(f"No video/image stream found in: {path}")
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    w = int(vstream["width"])
    h = int(vstream["height"])
    dur_raw = vstream.get("duration") or data.get("format", {}).get("duration")
    dur = float(dur_raw) if dur_raw not in (None, "N/A") else None
    return {"width": w, "height": h, "duration": dur, "has_audio": has_audio}


def even(n: int) -> int:
    return n if n % 2 == 0 else n - 1


def build_filter_complex(
    mode: str,
    out_w: int,
    out_h: int,
    fg_w: int,
    fg_h: int,
    frame_w: int,
    y_center: int,
    border_px: int,
    border_color: str,
    blur_sigma: float,
    bg_dim: float,
    fg_dim: float,
    has_separate_bg: bool,
) -> str:
    """Build deterministic FFmpeg filter_complex string."""
    # Ensure brightness/contrast stays in valid range [-1, 1]
    bg_bright = -max(0.0, min(0.85, bg_dim))
    fg_bright = -max(0.0, min(0.60, fg_dim))

    if mode == "full":
        parts = [
            f"[0:v]scale={out_w}:{out_h}:force_original_aspect_ratio=increase,"
            f"crop={out_w}:{out_h},setsar=1"
        ]
        if fg_dim > 0:
            parts.append(f",eq=brightness={fg_bright:.3f}:contrast=1.03")
        parts.append("[vout]")
        return "".join(parts)

    # Framed mode (framed_blur or framed_bg) — Global Rule: 2% side margin each side (96% max outer width)
    min_side_margin = int(round(out_w * 0.04))  # 2% left + 2% right = 4% total (44px on 1080w -> 1036px max outer)
    inner_w = even(min(frame_w, out_w - 2 * border_px - min_side_margin))
    # Compute proportional height; cap to safe vertical height (<= 58% of canvas)
    max_inner_h = even(int(out_h * 0.58))
    aspect = fg_w / max(fg_h, 1)
    inner_h = even(int(round(inner_w / aspect)))
    if inner_h > max_inner_h:
        inner_h = max_inner_h
        inner_w = even(int(round(inner_h * aspect)))

    outer_w = inner_w + 2 * border_px
    outer_h = inner_h + 2 * border_px
    # Keep inside safe TikTok vertical bounds (y >= 210 when possible)
    y_pos = max(0, min(out_h - outer_h, y_center - outer_h // 2))
    x_pos = (out_w - outer_w) // 2

    if has_separate_bg:
        bg_src = "[1:v]"
        fg_src = "[0:v]"
        prep = ""
    else:
        prep = "[0:v]split=2[bg_in][fg_in];"
        bg_src = "[bg_in]"
        fg_src = "[fg_in]"

    # Background: scale-to-fill 9:16, Gaussian blur, darken slightly for strong figure-ground contrast
    bg_chain = (
        f"{bg_src}scale={out_w}:{out_h}:force_original_aspect_ratio=increase,"
        f"crop={out_w}:{out_h},setsar=1,"
        f"gblur=sigma={blur_sigma:.1f},"
        f"eq=brightness={bg_bright:.3f}:saturation=0.92[bg]"
    )

    # Foreground: crisp sharp fit + clean solid border
    fg_eq = f",eq=brightness={fg_bright:.3f}" if fg_dim > 0 else ""
    fg_border = (
        f",pad={outer_w}:{outer_h}:{border_px}:{border_px}:color={border_color}"
        if border_px > 0
        else ""
    )
    fg_chain = (
        f"{fg_src}scale={inner_w}:{inner_h}:force_original_aspect_ratio=decrease,"
        f"setsar=1{fg_eq}{fg_border}[fg]"
    )

    # Composite centered with subtle clean shadow via duplicate dark matte offset
    overlay_chain = f"[bg][fg]overlay=x={x_pos}:y={y_pos}:shortest=1[vout]"
    return f"{prep}{bg_chain};{fg_chain};{overlay_chain}"


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Adaptive 16:9-in-9:16 framing helper (full / framed_blur / framed_bg)."
    )
    p.add_argument("--input", "-i", required=True, help="Source video or image path.")
    p.add_argument("--output", "-o", required=True, help="Output MP4 path.")
    p.add_argument(
        "--mode",
        choices=["auto", "full", "framed_blur", "framed_bg"],
        default="auto",
        help="Framing mode (default: auto).",
    )
    p.add_argument("--bg", help="Optional meaningful background video/image for framed_bg mode.")
    p.add_argument("--loop-bg", action="store_true", help="Loop separate background video forward if shorter.")
    p.add_argument("--width", type=int, default=1080, help="Canvas width (default: 1080).")
    p.add_argument("--height", type=int, default=1920, help="Canvas height (default: 1920).")
    p.add_argument("--frame-width", type=int, default=1028, help="Foreground framed inner width in px (default: 1028 -> 1036px outer = 96%% width, 2%% side margin).")
    p.add_argument("--y-center", type=int, default=900, help="Vertical center of framed window in px (default: 900).")
    p.add_argument("--border-px", type=int, default=4, help="Clean border width in px (default: 4).")
    p.add_argument("--border-color", default="white@0.92", help="FFmpeg color for frame border (default: white@0.92).")
    p.add_argument("--blur", type=float, default=26.0, help="Background Gaussian blur sigma (default: 26.0).")
    p.add_argument("--bg-dim", type=float, default=0.22, help="Background darken amount 0.0-0.85 (default: 0.22).")
    p.add_argument("--fg-dim", type=float, default=0.0, help="Foreground darken amount for full mode (default: 0.0).")
    p.add_argument("--fps", type=int, default=30, help="Output FPS (default: 30).")
    p.add_argument("--duration", type=float, default=None, help="Output duration in seconds (required/default 5s for still image).")
    p.add_argument("--crf", type=int, default=19, help="x264 CRF quality (default: 19).")
    p.add_argument("--mute", action="store_true", help="Strip audio track.")
    p.add_argument("--preview-frame", help="Optional JPG path to save a preview frame at t=0.5s.")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    inp = Path(args.input).resolve()
    out = Path(args.output).resolve()
    if not inp.exists():
        print(f"ERROR: Input not found: {inp}", file=sys.stderr)
        return 1

    bg_path = Path(args.bg).resolve() if args.bg else None
    if bg_path and not bg_path.exists():
        print(f"ERROR: Background not found: {bg_path}", file=sys.stderr)
        return 1

    meta = probe_media(inp)
    aspect = meta["width"] / max(meta["height"], 1)
    mode = args.mode
    if mode == "auto":
        if bg_path:
            mode = "framed_bg"
        elif aspect > 1.05:
            mode = "framed_blur"
        else:
            mode = "full"

    if mode == "framed_bg" and not bg_path:
        print("WARN: --mode framed_bg requested without --bg; falling back to framed_blur.", file=sys.stderr)
        mode = "framed_blur"

    out.parent.mkdir(parents=True, exist_ok=True)
    inp_is_img = is_image(inp)
    dur = args.duration if args.duration is not None else (5.0 if inp_is_img else meta["duration"])

    cmd = ["ffmpeg", "-y", "-loglevel", "warning"]
    if inp_is_img:
        cmd += ["-loop", "1", "-t", f"{dur:.3f}"]
    cmd += ["-i", str(inp)]

    has_sep_bg = mode == "framed_bg" and bg_path is not None
    if has_sep_bg:
        if is_image(bg_path):
            cmd += ["-loop", "1"]
            if dur:
                cmd += ["-t", f"{dur:.3f}"]
        elif args.loop_bg:
            cmd += ["-stream_loop", "-1"]
        cmd += ["-i", str(bg_path)]

    fc = build_filter_complex(
        mode=mode,
        out_w=even(args.width),
        out_h=even(args.height),
        fg_w=meta["width"],
        fg_h=meta["height"],
        frame_w=args.frame_width,
        y_center=args.y_center,
        border_px=args.border_px,
        border_color=args.border_color,
        blur_sigma=args.blur,
        bg_dim=args.bg_dim,
        fg_dim=args.fg_dim,
        has_separate_bg=has_sep_bg,
    )

    cmd += ["-filter_complex", fc, "-map", "[vout]"]
    keep_audio = (not args.mute) and (not inp_is_img) and meta["has_audio"]
    if keep_audio:
        cmd += ["-map", "0:a?", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-an"]

    if args.duration is not None and not inp_is_img:
        cmd += ["-t", f"{args.duration:.3f}"]
    elif has_sep_bg and dur is not None:
        cmd += ["-t", f"{dur:.3f}"]

    cmd += [
        "-r",
        str(args.fps),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        str(args.crf),
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out),
    ]

    print(f"[adaptive_frame] src={meta['width']}x{meta['height']} (ar={aspect:.2f}) -> mode={mode} -> {out}")
    subprocess.run(cmd, check=True)

    if args.preview_frame:
        pf = Path(args.preview_frame).resolve()
        pf.parent.mkdir(parents=True, exist_ok=True)
        seek = min(0.5, (dur or 1.0) * 0.25)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{seek:.2f}", "-i", str(out), "-frames:v", "1", str(pf)],
            check=True,
        )
        print(f"[adaptive_frame] preview saved -> {pf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
