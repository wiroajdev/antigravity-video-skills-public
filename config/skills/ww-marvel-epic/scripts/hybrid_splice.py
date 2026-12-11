"""Cross-platform Hybrid Compositor for WW Marvel-Style Vertical Pipeline (9:16, 23.976 fps).

Normalizes Google Flow (Veo) clips to 1080x1920 @ 23.976 fps, applies selectable
Marvel Color Presets (doom_emerald, crimson_blast, storm_cyan, multiverse_void),
and splices them seamlessly into the master `marvel_engine.py` timeline.

Manifest format (inserts.json):
  [
    {"clip": "veo_01_hero.mp4", "start": 1.4, "end": 5.4, "preset": "doom_emerald"},
    {"clip": "veo_05_climax.mp4", "start": 23.6, "end": 26.0, "preset": "storm_cyan"}
  ]
"""
import argparse
import json
import os
import subprocess
import tempfile

PRESET_GRADES = {
    "doom_emerald": [
        "eq=contrast=1.10:brightness=-0.04:saturation=0.86:gamma=0.94",
        "colorbalance=rs=-0.03:gs=0.04:bs=-0.01:rm=-0.02:gm=0.03:bm=-0.01",
        "vignette=angle=PI/4.0",
    ],
    "crimson_blast": [
        "eq=contrast=1.12:brightness=-0.03:saturation=0.95:gamma=0.95",
        "colorbalance=rs=0.04:gs=-0.02:bs=-0.03:rm=0.03:gm=-0.01:bm=-0.02",
        "vignette=angle=PI/4.0",
    ],
    "storm_cyan": [
        "eq=contrast=1.10:brightness=-0.03:saturation=0.92:gamma=0.96",
        "colorbalance=rs=-0.04:gs=0.01:bs=0.05:rm=-0.03:gm=0.01:bm=0.04",
        "vignette=angle=PI/4.0",
    ],
    "multiverse_void": [
        "eq=contrast=1.10:brightness=-0.04:saturation=0.90:gamma=0.94",
        "colorbalance=rs=0.02:gs=-0.03:bs=0.05:rm=0.02:gm=-0.02:bm=0.04",
        "vignette=angle=PI/4.0",
    ],
}


def probe_video(path):
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate",
        "-show_entries", "format=duration",
        "-of", "json", path,
    ]
    info = json.loads(subprocess.check_output(cmd, text=True))
    st = info["streams"][0]
    w, h = int(st["width"]), int(st["height"])
    num, den = map(int, st["r_frame_rate"].split("/"))
    fps = num / den if den else 23.976
    return w, h, fps, float(info["format"]["duration"])


def grade_clip(clip_path, out_path, w, h, fps, target_dur, preset="doom_emerald", grade=True):
    filters = [
        f"scale={w}:{h}:force_original_aspect_ratio=increase",
        f"crop={w}:{h}",
        f"fps={fps:.6g}",
        "format=yuv420p",
    ]
    if grade:
        filters.extend(PRESET_GRADES.get(preset, PRESET_GRADES["doom_emerald"]))

    cmd = [
        "ffmpeg", "-loglevel", "error", "-y",
        "-stream_loop", "-1", "-i", clip_path,
        "-t", f"{target_dur:.6f}",
        "-vf", ",".join(filters),
        "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        out_path,
    ]
    subprocess.run(cmd, check=True)


def splice_all(main_path, inserts, out_path, default_preset="doom_emerald"):
    w, h, fps, main_dur = probe_video(main_path)
    inserts = sorted(inserts, key=lambda x: float(x["start"]))

    with tempfile.TemporaryDirectory(prefix="ww_marvel_hybrid_") as tmp:
        segments = []
        cursor = 0.0
        for idx, item in enumerate(inserts):
            s = float(item["start"])
            e = min(float(item["end"]), main_dur)
            dur = e - s
            if s > cursor + 1e-3:
                seg_main = os.path.join(tmp, f"seg_{idx:03d}_main.mp4")
                subprocess.run([
                    "ffmpeg", "-loglevel", "error", "-y",
                    "-i", main_path, "-ss", f"{cursor:.6f}", "-t", f"{(s - cursor):.6f}",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    seg_main,
                ], check=True)
                segments.append(seg_main)

            seg_ins = os.path.join(tmp, f"seg_{idx:03d}_veo.mp4")
            grade_clip(
                item["clip"], seg_ins, w, h, fps, dur,
                preset=item.get("preset", default_preset),
                grade=bool(item.get("grade", True)),
            )
            segments.append(seg_ins)
            cursor = e

        if cursor < main_dur - 1e-3:
            seg_tail = os.path.join(tmp, "seg_tail.mp4")
            subprocess.run([
                "ffmpeg", "-loglevel", "error", "-y",
                "-i", main_path, "-ss", f"{cursor:.6f}",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                seg_tail,
            ], check=True)
            segments.append(seg_tail)

        list_txt = os.path.join(tmp, "concat.txt")
        with open(list_txt, "w", encoding="utf-8") as f:
            for seg in segments:
                safe = seg.replace("\\", "/")
                f.write(f"file '{safe}'\n")

        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", list_txt,
            "-c", "copy", "-movflags", "+faststart", out_path,
        ], check=True)
    print(f"Spliced {len(inserts)} Veo clips ({default_preset}) -> {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", required=True)
    ap.add_argument("--manifest", help="JSON list of {clip, start, end, preset}")
    ap.add_argument("--clip", help="Single Veo clip path")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=4.0)
    ap.add_argument("--preset", default="doom_emerald", choices=list(PRESET_GRADES.keys()))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.manifest:
        inserts = json.load(open(args.manifest, "r", encoding="utf-8"))
    elif args.clip:
        inserts = [{"clip": args.clip, "start": args.start, "end": args.end, "preset": args.preset}]
    else:
        raise SystemExit("Provide --manifest or --clip")

    splice_all(args.main, inserts, args.out, default_preset=args.preset)


if __name__ == "__main__":
    main()
