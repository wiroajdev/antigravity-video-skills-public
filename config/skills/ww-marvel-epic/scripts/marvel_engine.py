"""WW — Marvel-Style Vertical (9:16) Blockbuster Cinema Engine (23.976 fps).

Built from reverse-engineered Avengers: Doomsday official Thai 9:16 teaser DNA:
- 4 switchable Marvel Color Presets: doom_emerald, crimson_blast, storm_cyan, multiverse_void
- Mandatory HarfBuzz + FreeType Thai text shaping via thai_text.py (zero stacked-vowel bugs)
- Opening metallic studio logo with volumetric god-rays
- Pitch-black Intertitle & 4-Tier End Cards with horizontal anamorphic lens flare & particles
- 3D-style beveled chrome/accent Title Slam card with mini red/white studio badge
- Safe-Zone (y=68%) borderless white-with-black-stroke cinema subtitles (TikTok/Reels/Shorts safe)
"""
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
FONTS_DIR = os.path.join(SKILL_DIR, "assets", "fonts")
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import thai_text

FONT_BOLD = os.path.join(FONTS_DIR, "Kanit-Bold.ttf")
FONT_REG = os.path.join(FONTS_DIR, "Kanit-Regular.ttf")

W, H = 1080, 1920
FPS = 23.976

PRESETS = {
    "doom_emerald": {
        "name": "Doom Emerald",
        "void": (0, 0, 0),
        "bg_tint": (3, 15, 10),
        "dark": (10, 48, 25),
        "accent": (24, 125, 46),
        "glow": (137, 206, 109),
        "flare_core": (218, 250, 224),
        "metal_top": (232, 245, 236),
        "metal_bot": (89, 111, 103),
        "cta_muted": (154, 176, 163),
        "badge_red": (236, 29, 36),
    },
    "crimson_blast": {
        "name": "Crimson Blast",
        "void": (0, 0, 0),
        "bg_tint": (18, 4, 5),
        "dark": (68, 12, 16),
        "accent": (185, 28, 28),
        "glow": (248, 113, 113),
        "flare_core": (254, 240, 210),
        "metal_top": (254, 243, 199),
        "metal_bot": (140, 82, 76),
        "cta_muted": (196, 160, 152),
        "badge_red": (236, 29, 36),
    },
    "storm_cyan": {
        "name": "Storm Cyan",
        "void": (0, 0, 0),
        "bg_tint": (3, 14, 22),
        "dark": (4, 57, 85),
        "accent": (42, 131, 154),
        "glow": (125, 211, 252),
        "flare_core": (227, 242, 250),
        "metal_top": (235, 248, 255),
        "metal_bot": (92, 126, 142),
        "cta_muted": (154, 184, 198),
        "badge_red": (236, 29, 36),
    },
    "multiverse_void": {
        "name": "Multiverse Void",
        "void": (0, 0, 0),
        "bg_tint": (11, 5, 22),
        "dark": (46, 16, 84),
        "accent": (124, 58, 237),
        "glow": (196, 181, 253),
        "flare_core": (245, 240, 255),
        "metal_top": (243, 238, 255),
        "metal_bot": (118, 98, 148),
        "cta_muted": (175, 162, 198),
        "badge_red": (236, 29, 36),
    },
}


def get_preset(name="doom_emerald"):
    return PRESETS.get(name, PRESETS["doom_emerald"])


def _lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, float(t)))
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


def make_obsidian_backdrop(preset_name="doom_emerald", t=0.0, glow_y=0.45, flare_strength=1.0, seed=7):
    """Pitch-black Marvel graphic void with volumetric ambient glow, horizontal anamorphic lens flare & particles."""
    p = get_preset(preset_name)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.5)
    ny = (yy - H * glow_y) / (H * 0.35)

    # Radial ambient mist
    rad = np.exp(-(nx * nx * 1.1 + ny * ny * 1.4))
    arr = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        arr[:, :, c] += rad * p["dark"][c] * 1.35

    # Horizontal anamorphic lens flare
    if flare_strength > 0.01:
        fy = H * glow_y
        streak = np.exp(-((yy - fy) / 14.0) ** 2) * np.exp(-((xx - W * 0.48) / (W * 0.55)) ** 2)
        wide_halo = np.exp(-((yy - fy) / 85.0) ** 2) * np.exp(-((xx - W * 0.45) / (W * 0.48)) ** 2)
        pulse = 0.88 + 0.12 * math.sin(t * 2.8)
        for c in range(3):
            arr[:, :, c] += wide_halo * p["accent"][c] * 0.55 * flare_strength * pulse
            arr[:, :, c] += streak * p["flare_core"][c] * 0.72 * flare_strength * pulse

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # Subtle drifting luminous dust particles
    rng = np.random.default_rng(seed)
    n_pts = 48
    px0 = rng.uniform(0.05 * W, 0.95 * W, n_pts)
    py0 = rng.uniform(0.25 * H, 0.68 * H, n_pts)
    vx = rng.uniform(-18.0, 22.0, n_pts)
    vy = rng.uniform(-24.0, -6.0, n_pts)
    rad_p = rng.uniform(1.2, 3.8, n_pts)
    alphas = rng.uniform(55, 175, n_pts)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    gc = p["glow"]
    for i in range(n_pts):
        x = (px0[i] + vx[i] * t) % W
        y = py0[i] + vy[i] * t
        if 0 <= y < H:
            r = rad_p[i]
            a = int(alphas[i] * (0.65 + 0.35 * math.sin(t * 3.0 + i)))
            od.ellipse([x - r, y - r, x + r, y + r], fill=(gc[0], gc[1], gc[2], a))
    img = Image.alpha_composite(img, overlay)
    return img


def draw_metallic_text(img_rgba, text, center_x, center_y, size_px, preset_name="doom_emerald",
                       font_path=FONT_BOLD, tint_accent=False, glow_radius=12, alpha=1.0):
    """Draws HarfBuzz-shaped Thai/EN text with metallic vertical gradient, subtle bevel & preset glow."""
    if not text or alpha <= 0.01:
        return
    p = get_preset(preset_name)
    # Render crisp white alpha mask via thai_text on transparent canvas
    tw, th = thai_text.measure(font_path, size_px, text)
    pad = max(36, glow_radius * 3)
    cw, ch = int(tw + pad * 2), int(th + pad * 2)
    mask_rgba = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    thai_text.draw_text(mask_rgba, (cw // 2, ch // 2), text, font_path, size_px,
                        fill=(255, 255, 255, 255), anchor="mm")
    mask = mask_rgba.split()[3]

    # Build vertical metallic gradient
    top_col = p["glow"] if tint_accent else p["metal_top"]
    bot_col = p["accent"] if tint_accent else p["metal_bot"]
    grad = np.zeros((ch, cw, 4), dtype=np.uint8)
    ys = np.linspace(0.0, 1.0, ch)[:, None]
    for c in range(3):
        grad[:, :, c] = np.clip(top_col[c] * (1.0 - ys) + bot_col[c] * ys, 0, 255).astype(np.uint8)
    grad[:, :, 3] = (np.array(mask, dtype=np.float32) * alpha).astype(np.uint8)
    text_layer = Image.fromarray(grad, "RGBA")

    # Dark drop shadow for 3D depth
    sh_mask = mask.filter(ImageFilter.GaussianBlur(radius=4))
    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sh.paste((0, 0, 0, int(210 * alpha)), (0, 4), sh_mask)

    # Outer colored rim glow
    glow_mask = mask.filter(ImageFilter.GaussianBlur(radius=glow_radius))
    gc = p["glow"]
    gl = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    gl.paste((gc[0], gc[1], gc[2], int(125 * alpha)), (0, 0), glow_mask)

    comp = Image.alpha_composite(gl, sh)
    comp = Image.alpha_composite(comp, text_layer)
    x0 = int(round(center_x - cw / 2))
    y0 = int(round(center_y - ch / 2))
    img_rgba.alpha_composite(comp, (x0, y0))


def draw_cinema_subtitle(img_rgba, text, y_pct=0.68, size_px=54, font_path=FONT_REG, stroke_px=3):
    """Marvel Thai theatrical 9:16 subtitle: pure white fill + crisp thin black outline, no box, safe zone y=68%."""
    if not text:
        return
    lines = [ln.strip() for ln in text.strip().split("\n") if ln.strip()][:2]
    line_h = int(size_px * 1.32)
    base_y = int(H * y_pct) - int((len(lines) - 1) * line_h / 2)

    for idx, line in enumerate(lines):
        cy = base_y + idx * line_h
        # Draw crisp black outline via 8-direction offsets using thai_text
        for dx, dy in [(-stroke_px, 0), (stroke_px, 0), (0, -stroke_px), (0, stroke_px),
                       (-stroke_px, -stroke_px), (stroke_px, -stroke_px),
                       (-stroke_px, stroke_px), (stroke_px, stroke_px)]:
            thai_text.draw_text(img_rgba, (W // 2 + dx, cy + dy), line, font_path, size_px,
                                fill=(0, 0, 0, 235), anchor="mm")
        thai_text.draw_text(img_rgba, (W // 2, cy), line, font_path, size_px,
                            fill=(255, 255, 255, 255), anchor="mm")


def render_studio_opener(t, duration, studio_left="WW", studio_right="STUDIOS",
                         preset_name="doom_emerald", subtitle=""):
    """Shot #1 style: Brushed steel studio box logo backlit by volumetric god-rays on obsidian."""
    p = get_preset(preset_name)
    img = make_obsidian_backdrop(preset_name, t=t, glow_y=0.42, flare_strength=0.65, seed=11)

    # Volumetric top god-rays
    ray = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ray)
    gc = p["accent"]
    shift = int(28 * math.sin(t * 1.2))
    rd.polygon([(W // 2 - 140 + shift, 0), (W // 2 + 120 + shift, 0),
                (W // 2 + 340, int(H * 0.52)), (W // 2 - 360, int(H * 0.52))],
               fill=(gc[0], gc[1], gc[2], 58))
    ray = ray.filter(ImageFilter.GaussianBlur(radius=42))
    img = Image.alpha_composite(img, ray)

    # Center studio lockup box (left solid metallic plate + right outline plate)
    fade = min(1.0, t / 0.35) * min(1.0, max(0.0, (duration - t) / 0.35))
    cy = int(H * 0.48)
    box_h = 128
    lw, _ = thai_text.measure(FONT_BOLD, 84, studio_left)
    rw, _ = thai_text.measure(FONT_BOLD, 84, studio_right)
    lbox_w = int(lw + 52)
    rbox_w = int(rw + 52)
    total_w = lbox_w + 18 + rbox_w
    x0 = (W - total_w) // 2

    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    # Brushed dark-steel vertical gradient for the WW plate (matches real Marvel dark metallic steel)
    plate_top = _lerp_color(p["metal_top"], p["metal_bot"], 0.42)
    plate_bot = _lerp_color(p["metal_bot"], p["dark"], 0.48)
    y_top, y_bot = cy - box_h // 2, cy + box_h // 2
    for row in range(box_h):
        frac = row / max(1, box_h - 1)
        rc = _lerp_color(plate_top, plate_bot, frac)
        pd.line([x0, y_top + row, x0 + lbox_w, y_top + row],
                fill=(rc[0], rc[1], rc[2], int(205 * fade)))
    # Subtle metallic border highlight on the plate
    edge_c = _lerp_color(p["metal_top"], p["metal_bot"], 0.30)
    pd.rectangle([x0, y_top, x0 + lbox_w, y_bot], outline=(edge_c[0], edge_c[1], edge_c[2], int(160 * fade)), width=2)

    rx0 = x0 + lbox_w + 18
    line_c = _lerp_color(p["metal_top"], p["metal_bot"], 0.45)
    a_line = int(185 * fade)
    pd.line([rx0, y_top, rx0 + rbox_w, y_top], fill=(line_c[0], line_c[1], line_c[2], a_line), width=5)
    pd.line([rx0, y_bot, rx0 + rbox_w, y_bot], fill=(line_c[0], line_c[1], line_c[2], a_line), width=5)
    img = Image.alpha_composite(img, plate)

    thai_text.draw_text(img, (x0 + lbox_w // 2, cy), studio_left, FONT_BOLD, 84,
                        fill=(12, 16, 12, int(255 * fade)), anchor="mm")
    draw_metallic_text(img, studio_right, rx0 + rbox_w // 2, cy, 84, preset_name=preset_name,
                       glow_radius=8, alpha=fade)

    if subtitle:
        draw_cinema_subtitle(img, subtitle)
    return img.convert("RGB")


def render_intertitle_card(t, duration, headline, subline="", preset_name="doom_emerald"):
    """Shot #8 style: Pitch-black mid-trailer date/hook card with horizontal anamorphic lens flare."""
    img = make_obsidian_backdrop(preset_name, t=t, glow_y=0.45, flare_strength=1.15, seed=23)
    fade = min(1.0, t / 0.15) * min(1.0, max(0.0, (duration - t) / 0.18))
    cy = int(H * 0.45)
    draw_metallic_text(img, headline, W // 2, cy, 96, preset_name=preset_name,
                       glow_radius=14, alpha=fade)
    if subline:
        draw_metallic_text(img, subline, W // 2, cy + 112, 52, preset_name=preset_name,
                           tint_accent=True, glow_radius=10, alpha=fade * 0.92)
    return img.convert("RGB")


def render_title_slam_3d(t, duration, main_title, sub_title="", thai_title="",
                         studio_badge_left="WW", studio_badge_right="STUDIOS",
                         preset_name="doom_emerald"):
    """Shot #37 style: Monumental 3D beveled metallic franchise title slam with mini red/white studio badge."""
    p = get_preset(preset_name)
    img = make_obsidian_backdrop(preset_name, t=t, glow_y=0.46, flare_strength=0.95, seed=37)

    # Architectural radial ring backdrop behind title
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    cx, cy = W // 2, int(H * 0.46)
    ac = p["accent"]
    for rad_r, w_px, alp in [(430, 14, 90), (360, 4, 120), (260, 2, 70)]:
        rd.ellipse([cx - rad_r, cy - rad_r, cx + rad_r, cy + rad_r],
                   outline=(ac[0], ac[1], ac[2], alp), width=w_px)
    ring = ring.filter(ImageFilter.GaussianBlur(radius=3))
    img = Image.alpha_composite(img, ring)

    fade = min(1.0, t / 0.35) * min(1.0, max(0.0, (duration - t) / 0.25))

    # Mini iconic red/white studio badge centered above main title
    br = p["badge_red"]
    badge_y = cy - 150
    blw, _ = thai_text.measure(FONT_BOLD, 30, studio_badge_left)
    brw, _ = thai_text.measure(FONT_BOLD, 30, studio_badge_right)
    bw1, bw2 = int(blw + 22), int(brw + 18)
    bx0 = cx - (bw1 + 6 + bw2) // 2
    b_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(b_layer)
    bd.rectangle([bx0, badge_y - 22, bx0 + bw1, badge_y + 22], fill=(br[0], br[1], br[2], int(245 * fade)))
    bd.rectangle([bx0 + bw1 + 6, badge_y - 22, bx0 + bw1 + 6 + bw2, badge_y + 22],
                 outline=(240, 240, 240, int(230 * fade)), width=2)
    img = Image.alpha_composite(img, b_layer)
    thai_text.draw_text(img, (bx0 + bw1 // 2, badge_y), studio_badge_left, FONT_BOLD, 30,
                        fill=(255, 255, 255, int(255 * fade)), anchor="mm")
    thai_text.draw_text(img, (bx0 + bw1 + 6 + bw2 // 2, badge_y), studio_badge_right, FONT_BOLD, 30,
                        fill=(255, 255, 255, int(255 * fade)), anchor="mm")

    # Main massive chrome title
    draw_metallic_text(img, main_title, cx, cy - 30, 128, preset_name=preset_name,
                       tint_accent=False, glow_radius=18, alpha=fade)
    if sub_title:
        draw_metallic_text(img, sub_title, cx, cy + 78, 66, preset_name=preset_name,
                           tint_accent=True, glow_radius=14, alpha=fade)
    if thai_title:
        draw_metallic_text(img, thai_title, cx, cy + 162, 58, preset_name=preset_name,
                           tint_accent=True, glow_radius=12, alpha=fade)
    return img.convert("RGB")


def render_end_card(t, duration, hero_line, sub_line="", cta_line="", footer_line="© 2026 WW STUDIOS",
                    preset_name="doom_emerald"):
    """Shot #38 style: 4-tier Marvel theatrical end card on obsidian black with horizontal flare."""
    p = get_preset(preset_name)
    img = make_obsidian_backdrop(preset_name, t=t, glow_y=0.43, flare_strength=1.05, seed=38)
    fade = min(1.0, t / 0.20) * min(1.0, max(0.0, (duration - t) / 0.25))
    cy = int(H * 0.40)

    draw_metallic_text(img, hero_line, W // 2, cy, 108, preset_name=preset_name, glow_radius=14, alpha=fade)
    if sub_line:
        draw_metallic_text(img, sub_line, W // 2, cy + 115, 60, preset_name=preset_name, glow_radius=10, alpha=fade)
    if cta_line:
        cm = p["cta_muted"]
        thai_text.draw_text(img, (W // 2, cy + 205), cta_line, FONT_REG, 44,
                            fill=(cm[0], cm[1], cm[2], int(235 * fade)), anchor="mm")
    if footer_line:
        thai_text.draw_text(img, (W // 2, int(H * 0.65)), footer_line, FONT_REG, 24,
                            fill=(130, 142, 136, int(210 * fade)), anchor="mm")
    return img.convert("RGB")


def render_bg_still_scene(bg_image_path, t, duration, preset_name="doom_emerald",
                          subtitle="", zoom_start=1.0, zoom_end=1.08):
    """Smooth Ken Burns push-in over an Imagen/Veo background image with dark vignette & safe-zone subtitle."""
    p = get_preset(preset_name)
    if bg_image_path and os.path.exists(bg_image_path):
        src = Image.open(bg_image_path).convert("RGB")
        prog = max(0.0, min(1.0, t / max(0.01, duration)))
        z = zoom_start + (zoom_end - zoom_start) * prog
        tw, th = int(W * z), int(H * z)
        src_ratio = src.width / src.height
        tgt_ratio = tw / th
        if src_ratio > tgt_ratio:
            nh = th
            nw = int(th * src_ratio)
        else:
            nw = tw
            nh = int(tw / src_ratio)
        resized = src.resize((nw, nh), Image.LANCZOS)
        x0 = (nw - W) // 2
        y0 = (nh - H) // 2
        frame = resized.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
    else:
        frame = make_obsidian_backdrop(preset_name, t=t, glow_y=0.5, flare_strength=0.45)

    # Subtle preset dark vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((xx - W / 2) / (W * 0.65)) ** 2 + ((yy - H / 2) / (H * 0.65)) ** 2)
    vig = np.clip((dist - 0.45) * 1.4, 0.0, 0.85)
    bt = p["bg_tint"]
    vig_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    vig_rgba[:, :, 0] = bt[0]
    vig_rgba[:, :, 1] = bt[1]
    vig_rgba[:, :, 2] = bt[2]
    vig_rgba[:, :, 3] = (vig * 210).astype(np.uint8)
    frame = Image.alpha_composite(frame, Image.fromarray(vig_rgba, "RGBA"))

    if subtitle:
        draw_cinema_subtitle(frame, subtitle)
    return frame.convert("RGB")


def render_timeline_to_mp4(render_frame_fn, total_frames, out_mp4, fps=FPS):
    """Pipes RGB frames from render_frame_fn(frame_idx) directly into FFmpeg H.264 MP4."""
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", f"{fps:.3f}",
        "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for fidx in range(total_frames):
            img = render_frame_fn(fidx)
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg exited with code {ret}")
    finally:
        if proc.poll() is None:
            proc.kill()
    print(f"Rendered {total_frames} frames ({total_frames / fps:.2f}s) -> {out_mp4}")


if __name__ == "__main__":
    # Quick built-in self-test: outputs 4 sample stills for visual verification
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    preset = sys.argv[2] if len(sys.argv) > 2 else "doom_emerald"
    os.makedirs(out_dir, exist_ok=True)
    render_studio_opener(0.6, 1.4, "WW", "STUDIOS", preset,
                         subtitle="ข้าเคยต่อสู้เคียงข้าง\nนักสู้ผู้กล้ามากมาย").save(os.path.join(out_dir, "test_01_opener.jpg"), quality=92)
    render_intertitle_card(0.3, 0.8, "17 ธันวาคมนี้", "", preset).save(os.path.join(out_dir, "test_02_intertitle.jpg"), quality=92)
    render_title_slam_3d(1.0, 2.1, "DOOMSDAY", "RISE OF THE TITAN", "สงครามชี้ชะตาจักรวาล",
                         "WW", "STUDIOS", preset).save(os.path.join(out_dir, "test_03_title3d.jpg"), quality=92)
    render_end_card(0.7, 1.5, "17 ธันวาคม", "ในโรงภาพยนตร์",
                    "กดติดตามไว้ก่อนพลาดตอนต่อไป", "© 2026 WW STUDIOS", preset).save(os.path.join(out_dir, "test_04_endcard.jpg"), quality=92)
    print(f"Saved 4 Marvel engine test stills ({preset}) to {out_dir}")
