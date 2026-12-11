"""Cross-platform Hybrid Compositor for Paul Kimmy Netflix-Style Pipeline.

Normalizes Google Flow (Veo) cinematic clips to target resolution & 30 fps,
applies the Unified Netflix Dark-Cinema Color Grade (obsidian shadows, subtle
desaturation, vignette, optional 2.39:1 letterbox), and splices them seamlessly
into the main `netflix_engine.py` video render.

Usage:
  # Single clip splice (seconds):
  python hybrid_splice.py --main main.mp4 --clip veo_cold_open.mp4 \\
      --start 0.0 --end 8.0 --letterbox --out hybrid.mp4

  # Multi-clip batch splice via JSON manifest:
  python hybrid_splice.py --main main.mp4 --manifest inserts.json --out hybrid.mp4

Manifest format (inserts.json):
  [
    {"clip": "veo_cold_open.mp4", "start": 0.0, "end": 8.0, "letterbox": true},
    {"clip": "veo_act2_turn.mp4", "start": 42.5, "end": 49.0, "letterbox": true}
  ]
"""
import argparse
import json
import os
import subprocess
import tempfile


def probe_video(path):
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,nb_frames",
        "-show_entries", "format=duration",
        "-of", "json", path,
    ]
    raw = subprocess.check_output(cmd, text=True)
    info = json.loads(raw)
    stream = info["streams"][0]
    w = int(stream["width"])
    h = int(stream["height"])
    num, den = map(int, stream["r_frame_rate"].split("/"))
    fps = num / den if den else 30.0
    dur = float(info["format"]["duration"])
    return w, h, fps, dur


def grade_clip(clip_path, out_path, w, h, fps, target_dur, letterbox=False, grade=True):
    """Scale, center-crop, match FPS, apply unified Netflix dark-cinema grade, and trim."""
    filters = [
        f"scale={w}:{h}:force_original_aspect_ratio=increase",
        f"crop={w}:{h}",
        f"fps={fps:.6g}",
        "format=yuv420p",
    ]
    if grade:
        # Unified Netflix Studio Dark-Obsidian Grade: deeper blacks, slight cool desat, vignette
        filters.append("eq=contrast=1.08:brightness=-0.04:saturation=0.84:gamma=0.95")
        filters.append("colorbalance=rs=-0.02:gs=0.0:bs=0.03:rm=-0.01:gm=0.0:bm=0.02")
        filters.append("vignette=angle=PI/4.2")
    if letterbox and w > h:
        # 2.39:1 cinematic letterbox bars (138 px top/bottom at 1080p)
        bar = max(1, int(round(h * (138.0 / 1080.0))))
        filters.append(f"drawbox=x=0:y=0:w={w}:h={bar}:color=black:t=fill")
        filters.append(f"drawbox=x=0:y={h - bar}:w={w}:h={bar}:color=black:t=fill")

    vf = ",".join(filters)
    cmd = [
        "ffmpeg", "-loglevel", "error", "-y",
        "-stream_loop", "-1", "-i", clip_path,
        "-t", f"{target_dur:.6f}",
        "-vf", vf,
        "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        out_path,
    ]
    subprocess.run(cmd, check=True)


def splice_all(main_path, inserts, out_path):
    w, h, fps, main_dur = probe_video(main_path)
    inserts = sorted(inserts, key=lambda x: float(x["start"]))

    # Validate non-overlapping intervals
    prev_end = 0.0
    for item in inserts:
        s, e = float(item["start"]), float(item["end"])
        if s < prev_end - 1e-3 or e <= s or e > main_dur + 0.05:
            raise ValueError(f"Invalid or overlapping insert range [{s}, {e}] for duration {main_dur:.2f}s")
        prev_end = e

    with tempfile.TemporaryDirectory(prefix="netflix_hybrid_") as tmp:
        segments = []
        cursor = 0.0

        for idx, item in enumerate(inserts):
            s = float(item["start"])
            e = min(float(item["end"]), main_dur)
            dur = e - s

            # Main segment before insert
            if s > cursor + 1e-3:
                seg_main = os.path.join(tmp, f"seg_{idx:03d}_main.mp4")
                subprocess.run([
                    "ffmpeg", "-loglevel", "error", "-y",
                    "-i", main_path, "-ss", f"{cursor:.6f}", "-t", f"{(s - cursor):.6f}",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    seg_main,
                ], check=True)
                segments.append(seg_main)

            # Graded Veo insert segment
            seg_ins = os.path.join(tmp, f"seg_{idx:03d}_veo.mp4")
            grade_clip(
                item["clip"], seg_ins, w, h, fps, dur,
                letterbox=bool(item.get("letterbox", False)),
                grade=bool(item.get("grade", True)),
            )
            segments.append(seg_ins)
            cursor = e

        # Trailing main segment
        if cursor < main_dur - 1e-3:
            seg_tail = os.path.join(tmp, "seg_tail_main.mp4")
            subprocess.run([
                "ffmpeg", "-loglevel", "error", "-y",
                "-i", main_path, "-ss", f"{cursor:.6f}",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                seg_tail,
            ], check=True)
            segments.append(seg_tail)

        # Concatenate all segments cleanly
        list_file = os.path.join(tmp, "concat.txt")
        with open(list_file, "w", encoding="utf-8") as f:
            for seg in segments:
                safe_path = seg.replace("\\", "/").replace("'", "'\\''")
                f.write(f"file '{safe_path}'\n")

        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", list_file,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            out_path,
        ], check=True)


def main():
    parser = argparse.ArgumentParser(description="Grade and splice Google Flow Veo clips into Netflix pipeline render.")
    parser.add_argument("--main", required=True, help="Main rendered video from netflix_engine.py")
    parser.add_argument("--out", required=True, help="Output hybrid MP4 path")
    parser.add_argument("--manifest", help="JSON file listing [{clip, start, end, letterbox, grade}, ...]")
    parser.add_argument("--clip", help="Single Google Flow clip path (if not using --manifest)")
    parser.add_argument("--start", type=float, help="Start time in seconds")
    parser.add_argument("--end", type=float, help="End time in seconds")
    parser.add_argument("--letterbox", action="store_true", help="Apply 2.39:1 letterbox bars (16:9 only)")
    parser.add_argument("--no-grade", action="store_true", help="Skip dark-cinema color grading")
    args = parser.parse_args()

    if args.manifest:
        with open(args.manifest, "r", encoding="utf-8") as f:
            inserts = json.load(f)
    elif args.clip and args.start is not None and args.end is not None:
        inserts = [{
            "clip": args.clip,
            "start": args.start,
            "end": args.end,
            "letterbox": args.letterbox,
            "grade": not args.no_grade,
        }]
    else:
        parser.error("Provide either --manifest OR (--clip, --start, --end).")

    splice_all(args.main, inserts, args.out)
    print(f"Hybrid master written to: {args.out}")


if __name__ == "__main__":
    main()
