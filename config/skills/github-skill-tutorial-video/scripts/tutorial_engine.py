"""9:16 Vertical Tutorial Video Composer (1080x1920, 30fps) with HarfBuzz Thai Rendering.
Features:
  - Pre-rendered C2 Vibrant Cyber Indigo (or switchable preset) gradient canvas + top tag + 2-line headline + bottom 3-line summary
  - Center 16:9 viewport (1080x608) with smooth cubic ease-in-out Auto-Zoom & Pan (Screen Studio style)
  - Synced Capsule Thai Subtitles rendered exclusively via thai_text.py (uharfbuzz + freetype-py)
  - Supports MP4/GIF/PNG/JPG scene media + --qc-only mode to export a visual Storyboard QC contact sheet
"""
import argparse
import json
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, SCRIPT_DIR)
import thai_text

TOKENS_PATH = os.path.join(SKILL_DIR, "references", "style_tokens.json")
KANIT_BOLD = os.path.join(SKILL_DIR, "assets", "fonts", "Kanit-Bold.ttf")
KANIT_REG = os.path.join(SKILL_DIR, "assets", "fonts", "Kanit-Regular.ttf")

W, H, FPS = 1080, 1920, 30
VY, VW, VH = 610, 1080, 608


def make_gradient_bg(w, h, c_tl, c_tr, c_bl, c_br):
    y = np.linspace(0.0, 1.0, h)[:, None, None]
    x = np.linspace(0.0, 1.0, w)[None, :, None]
    tl = np.array(c_tl, dtype=np.float32)
    tr = np.array(c_tr, dtype=np.float32)
    bl = np.array(c_bl, dtype=np.float32)
    br = np.array(c_br, dtype=np.float32)
    top = tl * (1.0 - x) + tr * x
    bot = bl * (1.0 - x) + br * x
    arr = top * (1.0 - y) + bot * y
    rgba = np.dstack([arr.astype(np.uint8), np.full((h, w, 1), 255, dtype=np.uint8)])
    return Image.fromarray(rgba, mode="RGBA")


def build_base_canvas(sb, tokens):
    theme_key = sb.get("theme", tokens["default_theme"])
    t = tokens["themes"].get(theme_key, tokens["themes"][tokens["default_theme"]])

    img = make_gradient_bg(W, H, *t["grad"])

    # Soft top & bottom ambient glow
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gr, gg, gb = t["glow_rgb"]
    gd.ellipse([W // 2 - 520, -280, W // 2 + 520, 520], fill=(gr, gg, gb, t.get("glow_alpha", 80)))
    gr2, gg2, gb2 = t.get("glow2_rgb", t["glow_rgb"])
    gd.ellipse([W // 2 - 480, H - 480, W // 2 + 480, H + 280], fill=(gr2, gg2, gb2, 55))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(120))
    img = Image.alpha_composite(img, glow_layer)
    d = ImageDraw.Draw(img)

    # Top tag pill (alpha-composited on overlay so translucent fill blends cleanly)
    tag_text = sb.get("top_tag", "# AI ทำอะไรได้บ้าง")
    if tag_text:
        tw, _ = thai_text.measure(KANIT_BOLD, 40, tag_text)
        px, py = W // 2, 210
        tag_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        td = ImageDraw.Draw(tag_overlay)
        td.rounded_rectangle(
            [px - tw // 2 - 36, py - 34, px + tw // 2 + 36, py + 34],
            radius=34, fill=tuple(t["tag_bg"]), outline=tuple(t["tag_outline"]), width=2
        )
        img = Image.alpha_composite(img, tag_overlay)
        d = ImageDraw.Draw(img)
        thai_text.draw_text(img, (px, py), tag_text, KANIT_BOLD, 40, fill=tuple(t["tag_fg"]), anchor="mm")

    # 2-line Headline (auto-fit width <= 980px)
    h1 = sb.get("headline_line1", "")
    h2 = sb.get("headline_line2", "")
    for line, cy, base_sz, col in [
        (h1, 355, 74, tuple(t["head_fg"])),
        (h2, 460, 66, tuple(t["head_sub_fg"])),
    ]:
        if not line:
            continue
        sz = base_sz
        while sz > 40 and thai_text.measure(KANIT_BOLD, sz, line)[0] > 980:
            sz -= 2
        thai_text.draw_text(img, (W // 2, cy), line, KANIT_BOLD, sz, fill=col, anchor="mm")

    # Accent divider lines framing the 16:9 viewport
    ar, ag, ab = t["accent"]
    d.rectangle([0, VY - 5, W, VY], fill=(ar, ag, ab, 235))
    d.rectangle([0, VY + VH, W, VY + VH + 5], fill=(ar, ag, ab, 235))

    # Bottom 3-line summary (auto-fit width <= 960px)
    bot_lines = sb.get("bottom_lines", [])
    start_y = 1365
    for idx, line in enumerate(bot_lines[:3]):
        sz = 52
        while sz > 32 and thai_text.measure(KANIT_REG, sz, line)[0] > 960:
            sz -= 2
        thai_text.draw_text(img, (W // 2, start_y + idx * 88), line, KANIT_REG, sz, fill=tuple(t["bot_fg"]), anchor="mm")

    # Optional watermark (None by default per user branding)
    wm = sb.get("watermark", tokens.get("watermark"))
    if wm:
        thai_text.draw_text(img, (W // 2, 1730), wm, KANIT_REG, 34, fill=(255, 255, 255, 145), anchor="mm")

    return img, t


def draw_capsule_subtitle(frame_rgba, text, theme, pos_y=None):
    if not text:
        return
    sz = 44
    while sz > 28 and thai_text.measure(KANIT_BOLD, sz, text)[0] > 920:
        sz -= 2
    tw, th = thai_text.measure(KANIT_BOLD, sz, text)
    sx = W // 2
    sy = pos_y if pos_y is not None else (VY + VH - 62)
    pad_x, pad_y = 38, 22
    box = [sx - tw // 2 - pad_x, sy - th // 2 - pad_y + 2, sx + tw // 2 + pad_x, sy + th // 2 + pad_y - 2]

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle(box, radius=38, fill=tuple(theme["sub_bg"]), outline=tuple(theme["sub_outline"]), width=3)
    frame_rgba.alpha_composite(overlay)
    thai_text.draw_text(frame_rgba, (sx, sy), text, KANIT_BOLD, sz, fill=(255, 255, 255, 255), anchor="mm")


def ease_in_out(u):
    u = max(0.0, min(1.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def eval_zoom(keyframes, local_t):
    if not keyframes:
        return 1.0, 0.5, 0.5
    kfs = sorted(keyframes, key=lambda k: float(k.get("t", 0.0)))
    if local_t <= float(kfs[0]["t"]):
        return float(kfs[0].get("scale", 1.0)), float(kfs[0].get("cx", 0.5)), float(kfs[0].get("cy", 0.5))
    if local_t >= float(kfs[-1]["t"]):
        return float(kfs[-1].get("scale", 1.0)), float(kfs[-1].get("cx", 0.5)), float(kfs[-1].get("cy", 0.5))
    for i in range(len(kfs) - 1):
        t0, t1 = float(kfs[i]["t"]), float(kfs[i + 1]["t"])
        if t0 <= local_t <= t1:
            u = ease_in_out((local_t - t0) / max(1e-6, t1 - t0))
            s = float(kfs[i].get("scale", 1.0)) + (float(kfs[i + 1].get("scale", 1.0)) - float(kfs[i].get("scale", 1.0))) * u
            cx = float(kfs[i].get("cx", 0.5)) + (float(kfs[i + 1].get("cx", 0.5)) - float(kfs[i].get("cx", 0.5))) * u
            cy = float(kfs[i].get("cy", 0.5)) + (float(kfs[i + 1].get("cy", 0.5)) - float(kfs[i].get("cy", 0.5))) * u
            return s, cx, cy
    return 1.0, 0.5, 0.5


def apply_zoom_crop(vp_img, scale, cx, cy):
    if scale <= 1.001:
        return vp_img if vp_img.size == (VW, VH) else vp_img.resize((VW, VH), Image.LANCZOS)
    iw, ih = vp_img.size
    crop_w = iw / scale
    crop_h = ih / scale
    x0 = max(0.0, min(iw - crop_w, cx * iw - crop_w * 0.5))
    y0 = max(0.0, min(ih - crop_h, cy * ih - crop_h * 0.5))
    cropped = vp_img.crop((int(round(x0)), int(round(y0)), int(round(x0 + crop_w)), int(round(y0 + crop_h))))
    return cropped.resize((VW, VH), Image.LANCZOS)


def load_scene_frames_rgb(media_path, n_frames):
    """Loads a video/GIF or static image as a list of (VW, VH) RGB PIL Images of length n_frames."""
    ext = os.path.splitext(media_path)[1].lower()
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        im = Image.open(media_path).convert("RGB")
        # Fit cover or pad cleanly to 16:9
        im_ratio = im.width / float(im.height)
        vp_ratio = VW / float(VH)
        if abs(im_ratio - vp_ratio) < 0.15:
            im = im.resize((VW, VH), Image.LANCZOS)
        else:
            bg = Image.new("RGB", (VW, VH), (15, 23, 42))
            im.thumbnail((VW, VH), Image.LANCZOS)
            bg.paste(im, ((VW - im.width) // 2, (VH - im.height) // 2))
            im = bg
        return [im] * n_frames

    # Video or GIF via ffmpeg rawvideo pipe (looped if slightly shorter than scene)
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-stream_loop", "-1",
        "-i", media_path,
        "-vf", f"scale={VW}:{VH}:force_original_aspect_ratio=decrease,pad={VW}:{VH}:(ow-iw)/2:(oh-ih)/2:color=#0F172A,fps={FPS}",
        "-frames:v", str(n_frames),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    frame_bytes = VW * VH * 3
    frames = []
    for _ in range(n_frames):
        buf = proc.stdout.read(frame_bytes)
        if len(buf) < frame_bytes:
            if frames:
                frames.append(frames[-1])
            else:
                frames.append(Image.new("RGB", (VW, VH), (15, 23, 42)))
        else:
            frames.append(Image.frombytes("RGB", (VW, VH), buf))
    proc.stdout.close()
    proc.wait()
    return frames


def resolve_media_path(sc, media_dir):
    if sc.get("media_path") and os.path.exists(sc["media_path"]):
        return sc["media_path"]
    sc_id = sc["id"]
    for ext in (".mp4", ".mov", ".gif", ".png", ".jpg", ".jpeg"):
        cand = os.path.join(media_dir, sc_id + ext)
        if os.path.exists(cand):
            return cand
    raise FileNotFoundError(f"Media not found for scene {sc_id} in {media_dir}")


def render(storyboard_path, audio_manifest_path, media_dir, out_mp4=None, qc_out=None):
    with open(storyboard_path, "r", encoding="utf-8") as f:
        sb = json.load(f)
    with open(audio_manifest_path, "r", encoding="utf-8") as f:
        am = json.load(f)
    with open(TOKENS_PATH, "r", encoding="utf-8") as f:
        tokens = json.load(f)

    base_canvas, theme = build_base_canvas(sb, tokens)
    scene_specs = {s.get("id", f"scene_{i+1:02d}"): s for i, s in enumerate(sb["scenes"])}
    total_dur = float(am["total_duration"])
    total_frames = int(round(total_dur * FPS))

    # Build timeline intervals covering [0, total_dur] seamlessly
    am_scenes = am["scenes"]
    intervals = []
    for idx, asc in enumerate(am_scenes):
        t_start = 0.0 if idx == 0 else float(asc["timeline_start"]) - float(am["scene_gap_sec"]) * 0.5
        t_end = total_dur if idx == len(am_scenes) - 1 else float(am_scenes[idx + 1]["timeline_start"]) - float(am["scene_gap_sec"]) * 0.5
        intervals.append((idx, asc, t_start, t_end))

    # Storyboard Visual QC mode: capture middle frame of each scene into a clean grid
    if qc_out:
        thumbs = []
        for idx, asc, t_start, t_end in intervals:
            sc_id = asc["id"]
            sc_spec = scene_specs[sc_id]
            mpath = resolve_media_path(sc_spec, media_dir)
            mid_dur = max(0.5, (t_end - t_start) * 0.5)
            n_probe = max(2, int(mid_dur * FPS))
            frames = load_scene_frames_rgb(mpath, n_probe)
            vp = apply_zoom_crop(frames[-1], *eval_zoom(sc_spec.get("zoom_keyframes"), mid_dur))
            frame = base_canvas.copy()
            frame.paste(vp, (0, VY))
            # Pick middle subtitle
            subs = asc.get("subtitles", [])
            sub_txt = subs[len(subs) // 2]["text"] if subs else ""
            draw_capsule_subtitle(frame, sub_txt, theme)
            thumbs.append((sc_id, frame.convert("RGB").resize((360, 640), Image.LANCZOS)))

        cols = min(4, len(thumbs))
        rows = math.ceil(len(thumbs) / float(cols))
        pad = 24
        gw = cols * 360 + (cols + 1) * pad
        gh = rows * 680 + (rows + 1) * pad + 60
        grid = Image.new("RGBA", (gw, gh), (11, 18, 34, 255))
        thai_text.draw_text(grid, (gw // 2, 34), f"Storyboard Visual QC ({len(thumbs)} scenes)", KANIT_BOLD, 30, fill=(250, 204, 21, 255), anchor="mm")
        for i, (sid, th) in enumerate(thumbs):
            r, c = divmod(i, cols)
            x0 = pad + c * (360 + pad)
            y0 = 60 + pad + r * (680 + pad)
            grid.paste(th, (x0, y0))
            thai_text.draw_text(grid, (x0 + 180, y0 + 656), sid, KANIT_BOLD, 22, fill=(226, 232, 240, 255), anchor="mm")
        grid.convert("RGB").save(qc_out, quality=88)
        print(f"Storyboard QC saved: {qc_out}")
        if not out_mp4:
            return

    # Full 1080x1920 30fps render piped directly to FFmpeg
    ff_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-an",
        out_mp4,
    ]
    ff_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)

    written = 0
    for idx, asc, t_start, t_end in intervals:
        sc_id = asc["id"]
        sc_spec = scene_specs[sc_id]
        mpath = resolve_media_path(sc_spec, media_dir)

        f0 = int(round(t_start * FPS))
        f1 = total_frames if idx == len(intervals) - 1 else int(round(t_end * FPS))
        n_sc_frames = max(1, f1 - f0)

        print(f"[RENDER] {sc_id} ({n_sc_frames} frames, {n_sc_frames/FPS:.2f}s) <- {os.path.basename(mpath)}", flush=True)
        vp_frames = load_scene_frames_rgb(mpath, n_sc_frames)
        zoom_kfs = sc_spec.get("zoom_keyframes")
        subs = asc.get("subtitles", [])
        vo_start = float(asc["timeline_start"])

        for lf in range(n_sc_frames):
            global_t = (f0 + lf) / float(FPS)
            local_t = lf / float(FPS)
            vo_t = global_t - vo_start

            scale, cx, cy = eval_zoom(zoom_kfs, local_t)
            vp = apply_zoom_crop(vp_frames[lf], scale, cx, cy)

            frame = base_canvas.copy()
            frame.paste(vp, (0, VY))

            # Active capsule subtitle
            active_sub = ""
            for s in subs:
                if float(s["start"]) <= vo_t <= float(s["end"]):
                    active_sub = s["text"]
                    break
            if active_sub:
                draw_capsule_subtitle(frame, active_sub, theme)

            ff_proc.stdin.write(frame.convert("RGB").tobytes())
            written += 1

    ff_proc.stdin.close()
    ret = ff_proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg encode failed with code {ret}")
    print(f"Rendered silent 9:16 video: {out_mp4} ({written} frames, {written/FPS:.2f}s)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", required=True)
    ap.add_argument("--audio-manifest", required=True)
    ap.add_argument("--media-dir", required=True)
    ap.add_argument("--out", help="Output silent 9:16 MP4 path")
    ap.add_argument("--qc-out", help="Output Storyboard QC JPG path")
    args = ap.parse_args()
    render(args.storyboard, args.audio_manifest, args.media_dir, out_mp4=args.out, qc_out=args.qc_out)
