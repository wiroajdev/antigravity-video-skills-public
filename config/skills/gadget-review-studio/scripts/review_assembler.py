#!/usr/bin/env python3
"""
Gadget Review Studio Assembler (`review_assembler.py`).

Combines:
  - Google Flow realistic B-roll clips (.mp4) with optional dynamic zoom/pan punches
  - Real HD product photos (.jpg/.png) with smooth Ken Burns studio slider motion
  - Full-screen HyperFrames cards (.mp4) & transparent VP9 overlays (.webm alpha)
  - Voiceover (.wav/.mp3) + optional SFX/BGM bed normalized to -14 LUFS

Modes:
  --mode qc        : Fast contact sheet (stills_grid.jpg) for Visual QC before full render
  --mode render    : Full 1080p H.264 High (CRF 19, +faststart) final MP4
  --mode thumbnail : Crisp 16:9 YouTube Thumbnail or 9:16 Cover using HarfBuzz thai_text.py

Timeline JSON Schema:
{
  "aspect": "16:9",            // "16:9" (1920x1080) or "9:16" (1080x1920)
  "fps": 30,
  "theme": "freshz_clean",
  "audio": {
    "voiceover": "output/01_for_tools/vo.wav",
    "sfx_bed": "output/02_qc_preview/bed_pro.wav",   // optional
    "bgm": "assets/bgm.mp3",                         // optional
    "bgm_volume": 0.12
  },
  "clips": [
    {
      "type": "video",         // "video" or "image"
      "path": "output/01_for_tools/shot01_hero.mp4",
      "duration": 5.0,
      "trim_start": 0.0,       // optional for video
      "motion": "zoom_in"      // "none", "zoom_in", "zoom_out", "pan_left", "pan_right"
    }
  ],
  "overlays": [
    {
      "path": "output/02_qc_preview/ov_hero.webm",
      "start": 0.4,
      "duration": 4.0
    }
  ],
  "outputs": {
    "qc_grid": "output/02_qc_preview/stills_grid.jpg",
    "final_mp4": "output/03_final/final_review_1080p.mp4",
    "thumbnail": "output/03_final/thumbnail_16x9.png"
  },
  "thumbnail_spec": {
    "product_image": "input/product_front.png",
    "badge": "รีวิวจัดเต็ม",
    "title": "ไมค์หลักร้อยตัดเสียงเทพ!",
    "subtitle": "FANTECH MCX03 LEVIOSA MAX",
    "accent": "#E50914",
    "accent_2": "#FACC15"
  }
}
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))
import thai_text  # Mandatory HarfBuzz + FreeType Thai renderer

ASPECT_DIMS = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
}

DEFAULT_KANIT_BOLD = r"C:\Windows\Fonts\Kanit-Bold.ttf"
DEFAULT_KANIT_FALLBACKS = [
    r"C:\Windows\Fonts\Kanit-Bold.ttf",
    r"C:\Windows\Fonts\Kanit-SemiBold.ttf",
    r"C:\Users\wiroa\AppData\Local\Microsoft\Windows\Fonts\Kanit-Bold.ttf",
    r"C:\Windows\Fonts\leelawdb.ttf",
    r"C:\Windows\Fonts\tahoma.ttf",
]


def find_thai_font() -> str:
    for p in DEFAULT_KANIT_FALLBACKS:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("No Thai TTF font found in Windows Fonts.")


def run_ffmpeg(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def build_segment(clip: dict, idx: int, w: int, h: int, fps: int, tmp_dir: Path) -> Path:
    """Render a single normalized video/image segment with optional camera motion."""
    out_seg = tmp_dir / f"seg_{idx:03d}.mp4"
    ctype = clip.get("type", "video")
    src = str(Path(clip["path"]).resolve())
    dur = float(clip["duration"])
    motion = clip.get("motion", "none")
    frames = max(1, int(round(dur * fps)))

    if ctype == "image":
        # Smooth Ken Burns over real product photo on dark studio canvas
        if motion == "zoom_out":
            zp = f"zoompan=z='max(1.0,1.14-0.14*on/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}"
        elif motion == "pan_left":
            zp = f"zoompan=z='1.10':x='(iw-iw/zoom)*(1-on/{frames})':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}"
        elif motion == "pan_right":
            zp = f"zoompan=z='1.10':x='(iw-iw/zoom)*(on/{frames})':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}"
        else:  # zoom_in default
            zp = f"zoompan=z='min(1.14,1.0+0.14*on/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}"

        vf = (
            f"scale={w*2}:{h*2}:force_original_aspect_ratio=increase,"
            f"crop={w*2}:{h*2},{zp},format=yuv420p"
        )
        run_ffmpeg([
            "ffmpeg", "-y", "-loop", "1", "-i", src,
            "-vf", vf, "-t", f"{dur:.3f}", "-r", str(fps),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an",
            str(out_seg),
        ])
    else:
        trim_start = float(clip.get("trim_start", 0.0))
        base_scale = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"
        if motion == "zoom_in":
            # Subtle 6% dynamic push-in on video clip
            vf = (
                f"scale=iw*1.12:ih*1.12,{base_scale},"
                f"zoompan=z='1.0+0.06*(in/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={fps},format=yuv420p"
            )
        elif motion == "zoom_out":
            vf = (
                f"scale=iw*1.12:ih*1.12,{base_scale},"
                f"zoompan=z='1.06-0.06*(in/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={fps},format=yuv420p"
            )
        else:
            vf = f"{base_scale},fps={fps},format=yuv420p"

        cmd = ["ffmpeg", "-y"]
        if trim_start > 0:
            cmd += ["-ss", f"{trim_start:.3f}"]
        # Stream-loop short Flow clips gently if requested duration exceeds source clip
        cmd += [
            "-stream_loop", "-1", "-i", src,
            "-t", f"{dur:.3f}", "-vf", vf, "-r", str(fps),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an",
            str(out_seg),
        ]
        run_ffmpeg(cmd)

    return out_seg


def assemble_video(tl: dict, out_video: Path, crf: int = 19, preset: str = "medium"):
    aspect = tl.get("aspect", "16:9")
    w, h = ASPECT_DIMS.get(aspect, (1920, 1080))
    fps = int(tl.get("fps", 30))
    clips = tl.get("clips", [])
    overlays = tl.get("overlays", [])
    audio_cfg = tl.get("audio", {})

    if not clips:
        raise ValueError("Timeline has no clips.")

    out_video.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        seg_paths = []
        total_dur = 0.0
        for i, c in enumerate(clips, 1):
            print(f"[Segment {i}/{len(clips)}] {c.get('type', 'video')} ({c.get('duration')}s, motion={c.get('motion', 'none')})...", flush=True)
            seg = build_segment(c, i, w, h, fps, tmp)
            seg_paths.append(seg)
            total_dur += float(c["duration"])

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text(
            "\n".join(f"file '{str(p).replace(chr(92), '/')}'" for p in seg_paths),
            encoding="utf-8",
        )
        base_mp4 = tmp / "base_concat.mp4"
        run_ffmpeg([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", str(base_mp4),
        ])

        # Composite transparent HyperFrames overlays (.webm VP9 alpha)
        video_in = base_mp4
        if overlays:
            print(f"[Overlays] Compositing {len(overlays)} HyperFrames overlays...", flush=True)
            cmd = ["ffmpeg", "-y", "-i", str(base_mp4)]
            f_parts = []
            prev = "[0:v]"
            for idx, ov in enumerate(overlays, 1):
                ov_path = str(Path(ov["path"]).resolve())
                start_s = float(ov.get("start", 0.0))
                if ov_path.lower().endswith(".webm"):
                    cmd += ["-c:v", "libvpx-vp9", "-itsoffset", f"{start_s:.3f}", "-i", ov_path]
                else:
                    cmd += ["-itsoffset", f"{start_s:.3f}", "-i", ov_path]
                out_tag = f"[v{idx}]"
                f_parts.append(f"{prev}[{idx}:v]overlay=0:0:eof_action=pass:shortest=0{out_tag}")
                prev = out_tag

            comp_mp4 = tmp / "composited.mp4"
            cmd += [
                "-filter_complex", ";".join(f_parts),
                "-map", prev, "-t", f"{total_dur:.3f}",
                "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
                "-pix_fmt", "yuv420p", "-an", str(comp_mp4),
            ]
            run_ffmpeg(cmd)
            video_in = comp_mp4

        # Audio mix & -14 LUFS loudness normalization
        vo = audio_cfg.get("voiceover")
        sfx_bed = audio_cfg.get("sfx_bed")
        bgm = audio_cfg.get("bgm")
        bgm_vol = float(audio_cfg.get("bgm_volume", 0.12))

        audio_inputs = []
        if vo and os.path.exists(vo):
            audio_inputs.append(("vo", str(Path(vo).resolve())))
        if sfx_bed and os.path.exists(sfx_bed):
            audio_inputs.append(("sfx", str(Path(sfx_bed).resolve())))
        if bgm and os.path.exists(bgm):
            audio_inputs.append(("bgm", str(Path(bgm).resolve())))

        if not audio_inputs:
            run_ffmpeg([
                "ffmpeg", "-y", "-i", str(video_in),
                "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_video),
            ])
        else:
            print(f"[Audio] Mixing {len(audio_inputs)} track(s) & normalizing to -14 LUFS...", flush=True)
            cmd = ["ffmpeg", "-y", "-i", str(video_in)]
            for kind, path in audio_inputs:
                if kind == "bgm":
                    cmd += ["-stream_loop", "-1", "-i", path]
                else:
                    cmd += ["-i", path]

            af_parts = []
            mix_tags = []
            for idx, (kind, _) in enumerate(audio_inputs, 1):
                tag = f"[a{idx}]"
                if kind == "bgm":
                    af_parts.append(f"[{idx}:a]volume={bgm_vol:.3f},aresample=48000{tag}")
                elif kind == "sfx":
                    af_parts.append(f"[{idx}:a]volume=0.85,aresample=48000{tag}")
                else:
                    af_parts.append(f"[{idx}:a]volume=1.0,aresample=48000{tag}")
                mix_tags.append(tag)

            if len(mix_tags) > 1:
                af_parts.append(
                    f"{''.join(mix_tags)}amix=inputs={len(mix_tags)}:duration=first:dropout_transition=2,"
                    f"loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
                )
            else:
                af_parts.append(f"{mix_tags[0]}loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

            cmd += [
                "-filter_complex", ";".join(af_parts),
                "-map", "0:v", "-map", "[aout]",
                "-t", f"{total_dur:.3f}",
                "-c:v", "copy" if overlays else "libx264",
            ]
            if not overlays:
                cmd += ["-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p"]
            cmd += ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_video)]
            run_ffmpeg(cmd)

    print(f"RENDER COMPLETE: {out_video}")


def generate_qc_grid(tl: dict):
    """Build a fast preview and extract a 3x2 Visual QC contact sheet with HarfBuzz labels."""
    qc_path = Path(tl.get("outputs", {}).get("qc_grid", "output/02_qc_preview/stills_grid.jpg"))
    qc_path.parent.mkdir(parents=True, exist_ok=True)
    total_dur = sum(float(c["duration"]) for c in tl.get("clips", []))
    if total_dur <= 0:
        raise ValueError("Total timeline duration must be > 0.")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        preview_mp4 = tmp / "qc_preview.mp4"
        assemble_video(tl, preview_mp4, crf=24, preset="ultrafast")

        times = [round(total_dur * f, 2) for f in (0.06, 0.22, 0.40, 0.58, 0.76, 0.92)]
        thumbs = []
        for i, t in enumerate(times):
            jpg = tmp / f"f_{i}.jpg"
            run_ffmpeg([
                "ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(preview_mp4),
                "-frames:v", "1", "-q:v", "3", str(jpg),
            ])
            thumbs.append((t, Image.open(jpg).convert("RGBA")))

        tw, th = 640, 360 if tl.get("aspect", "16:9") == "16:9" else 640
        if tl.get("aspect") == "9:16":
            tw, th = 360, 640

        cols, rows = 3, 2
        pad = 16
        grid = Image.new("RGBA", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (15, 17, 22, 255))
        font_path = find_thai_font()

        for idx, (t, im) in enumerate(thumbs):
            r, c = divmod(idx, cols)
            im_r = im.resize((tw, th), Image.LANCZOS)
            x = pad + c * (tw + pad)
            y = pad + r * (th + pad)
            grid.paste(im_r, (x, y))
            # Timestamp pill using HarfBuzz thai_text
            draw = ImageDraw.Draw(grid)
            draw.rounded_rectangle([x + 10, y + 10, x + 150, y + 46], radius=10, fill=(0, 0, 0, 195))
            thai_text.draw_text(grid, (x + 22, y + 14), f"t = {t:.1f}s", font_path, 22, (250, 204, 21, 255))

        grid.convert("RGB").save(str(qc_path), quality=92)
    print(f"QC GRID READY: {qc_path}")


def hex_to_rgb(hex_str: str):
    h = hex_str.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def generate_thumbnail(tl: dict):
    """Generate crisp 16:9 YouTube thumbnail or 9:16 cover with HarfBuzz Thai text."""
    aspect = tl.get("aspect", "16:9")
    w, h = ASPECT_DIMS.get(aspect, (1920, 1080))
    spec = tl.get("thumbnail_spec", {})
    out_path = Path(tl.get("outputs", {}).get("thumbnail", "output/03_final/thumbnail_16x9.png"))
    out_path.parent.mkdir(parents=True, exist_ok=True)

    accent = hex_to_rgb(spec.get("accent", "#E50914"))
    accent_2 = hex_to_rgb(spec.get("accent_2", "#FACC15"))
    font_path = find_thai_font()

    canvas = Image.new("RGBA", (w, h), (14, 15, 20, 255))
    # Rim backlight radial glow behind product
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    if aspect == "16:9":
        gd.ellipse([int(w * 0.42), int(h * 0.08), int(w * 0.98), int(h * 0.98)], fill=(*accent, 175))
    else:
        gd.ellipse([int(w * 0.05), int(h * 0.25), int(w * 0.95), int(h * 0.85)], fill=(*accent, 175))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=110))
    canvas = Image.alpha_composite(canvas, glow)

    # Place product photo cleanly
    prod_path = spec.get("product_image")
    if prod_path and os.path.exists(prod_path):
        prod = Image.open(prod_path).convert("RGBA")
        if aspect == "16:9":
            max_pw, max_ph = int(w * 0.46), int(h * 0.86)
            prod.thumbnail((max_pw, max_ph), Image.LANCZOS)
            px = int(w * 0.72) - prod.width // 2
            py = int(h * 0.52) - prod.height // 2
        else:
            max_pw, max_ph = int(w * 0.82), int(h * 0.48)
            prod.thumbnail((max_pw, max_ph), Image.LANCZOS)
            px = (w - prod.width) // 2
            py = int(h * 0.62) - prod.height // 2
        canvas.alpha_composite(prod, (px, py))

    draw = ImageDraw.Draw(canvas)
    badge = spec.get("badge", "รีวิวจัดเต็ม")
    title = spec.get("title", "รีวิวแกดเจ็ตตัวคุ้ม!")
    subtitle = spec.get("subtitle", "")

    if aspect == "16:9":
        bx, by = 96, 170
        bw, bh = thai_text.measure(font_path, 42, badge)
        draw.rounded_rectangle([bx, by, bx + bw + 56, by + bh + 28], radius=999, fill=(*accent, 255))
        thai_text.draw_text(canvas, (bx + 28, by + 10), badge, font_path, 42, (255, 255, 255, 255))
        # Title shadow + crisp main text
        thai_text.draw_text(canvas, (100, 294), title, font_path, 96, (0, 0, 0, 180))
        thai_text.draw_text(canvas, (96, 290), title, font_path, 96, (*accent_2, 255))
        if subtitle:
            thai_text.draw_text(canvas, (98, 444), subtitle, font_path, 52, (255, 255, 255, 245))
    else:
        bw, bh = thai_text.measure(font_path, 44, badge)
        bx = (w - (bw + 56)) // 2
        draw.rounded_rectangle([bx, 160, bx + bw + 56, 160 + bh + 28], radius=999, fill=(*accent, 255))
        thai_text.draw_text(canvas, (bx + 28, 170), badge, font_path, 44, (255, 255, 255, 255))
        tw_m, _ = thai_text.measure(font_path, 86, title)
        tx = max(48, (w - tw_m) // 2)
        thai_text.draw_text(canvas, (tx + 4, 284), title, font_path, 86, (0, 0, 0, 180))
        thai_text.draw_text(canvas, (tx, 280), title, font_path, 86, (*accent_2, 255))
        if subtitle:
            sw, _ = thai_text.measure(font_path, 48, subtitle)
            thai_text.draw_text(canvas, (max(48, (w - sw) // 2), 410), subtitle, font_path, 48, (255, 255, 255, 245))

    canvas.convert("RGB").save(str(out_path))
    print(f"THUMBNAIL READY: {out_path}")


def main():
    ap = argparse.ArgumentParser(description="Gadget Review Studio Assembler")
    ap.add_argument("--timeline", required=True, help="Path to timeline.json")
    ap.add_argument("--mode", choices=["qc", "render", "thumbnail"], required=True)
    args = ap.parse_args()

    tl = json.loads(Path(args.timeline).read_text(encoding="utf-8"))
    if args.mode == "qc":
        generate_qc_grid(tl)
    elif args.mode == "render":
        out_mp4 = Path(tl.get("outputs", {}).get("final_mp4", "output/03_final/final_review_1080p.mp4"))
        assemble_video(tl, out_mp4)
    elif args.mode == "thumbnail":
        generate_thumbnail(tl)


if __name__ == "__main__":
    main()
