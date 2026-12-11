"""Reusable Netflix-Style Full-Scene Labeled Storyboard QC Preview Builder.
Generates a clean, high-resolution, readable storyboard preview sheet covering
EVERY SINGLE distinct scene in the video (automatically scaling to any number
of rows), using HarfBuzz + FreeType (`thai_text.py`) for 100% accurate Thai
vowels and stacked tone marks.
"""
import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw
import thai_text as tt

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_FONTS_DIR = os.path.join(os.path.dirname(_SCRIPT_DIR), "assets", "fonts")
FONT_BOLD = os.path.join(_FONTS_DIR, "Kanit-Bold.ttf")
FONT_REG = os.path.join(_FONTS_DIR, "Kanit-Regular.ttf")


def build_storyboard_preview(
    title,
    subtitle,
    scenes,
    notes_title,
    notes_subtitle,
    notes_sections,
    footer_cta,
    out_path,
    aspect="9:16",
    accent_rgb=(229, 9, 20),
    sec_rgb=(56, 189, 248),
):
    """Builds a high-res labeled storyboard preview image for ANY number of scenes.

    scenes: list of dicts:
      {"label": "Scene 1 • Cold Open", "time": "00:00 – 00:07.9 (7.9s)", "frame_bgr": np.ndarray}
    notes_sections: list of (heading, [bullet_lines...])
    """
    cols = 4 if aspect == "9:16" else 3
    use_bottom_banner = (len(scenes) % cols == 0)
    rows = math.ceil((len(scenes) if use_bottom_banner else len(scenes) + 1) / cols)

    card_w = 540 if aspect == "9:16" else 620
    img_w = card_w - 28
    img_h = int(round(img_w * (16 / 9))) if aspect == "9:16" else int(round(img_w * (9 / 16)))
    hdr_h = 84
    card_h = hdr_h + img_h + 18

    pad_x = 44
    gap = 28
    top_hdr = 155
    bottom_banner_h = 250 if use_bottom_banner else 0
    canvas_w = pad_x * 2 + cols * card_w + (cols - 1) * gap
    canvas_h = top_hdr + rows * card_h + (rows - 1) * gap + (gap + bottom_banner_h if use_bottom_banner else 0) + 48

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (12, 15, 21, 255))
    d = ImageDraw.Draw(canvas)

    # Top Title Banner
    tt.draw_text(canvas, (pad_x, 30), title, FONT_BOLD, 44, fill=(246, 248, 252, 255))
    tt.draw_text(canvas, (pad_x, 92), subtitle, FONT_REG, 26, fill=(168, 178, 196, 255))

    # Draw ALL Scene Cards
    for idx, sc in enumerate(scenes):
        r, c = divmod(idx, cols)
        x0 = pad_x + c * (card_w + gap)
        y0 = top_hdr + r * (card_h + gap)

        d.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=16, fill=(20, 25, 35, 255), outline=(48, 58, 76, 255), width=2)
        d.rounded_rectangle([x0 + 14, y0 + 16, x0 + 22, y0 + 68], radius=4, fill=(*accent_rgb, 255))
        tt.draw_text(canvas, (x0 + 34, y0 + 12), sc["label"], FONT_BOLD, 25, fill=(244, 247, 252, 255))
        tt.draw_text(canvas, (x0 + 34, y0 + 48), sc["time"], FONT_REG, 20, fill=(156, 168, 188, 255))

        fr = sc["frame_bgr"]
        rgb = cv2.cvtColor(cv2.resize(fr, (img_w, img_h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
        im = Image.fromarray(rgb).convert("RGBA")
        mask = Image.new("L", (img_w, img_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, img_w, img_h], radius=12, fill=255)
        canvas.paste(im, (x0 + 14, y0 + hdr_h), mask)

    # Draw Summary Notes Panel (full-width bottom banner if exact grid, else trailing slot)
    if use_bottom_banner:
        bx0 = pad_x
        by0 = top_hdr + rows * card_h + rows * gap
        bx1 = canvas_w - pad_x
        by1 = by0 + bottom_banner_h
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=(18, 24, 34, 255), outline=(*sec_rgb, 210), width=3)
        tt.draw_text(canvas, (bx0 + 32, by0 + 20), f"{notes_title}  —  {notes_subtitle}", FONT_BOLD, 28, fill=(*sec_rgb, 255))
        tt.draw_text(canvas, (bx1 - 32, by0 + 22), footer_cta, FONT_BOLD, 26, fill=(245, 200, 85, 255), anchor="rt")
        d.line([(bx0 + 32, by0 + 66), (bx1 - 32, by0 + 66)], fill=(54, 66, 86, 255), width=2)

        n_sec = max(1, len(notes_sections))
        col_w = (bx1 - bx0 - 64) // n_sec
        for si, (heading, bullets) in enumerate(notes_sections):
            sx = bx0 + 32 + si * col_w
            tt.draw_text(canvas, (sx, by0 + 84), f"• {heading}", FONT_BOLD, 23, fill=(244, 247, 252, 255))
            sy = by0 + 124
            for b in bullets[:3]:
                tt.draw_text(canvas, (sx + 16, sy), b, FONT_REG, 20, fill=(188, 198, 216, 255))
                sy += 34
    else:
        idx_n = len(scenes)
        r, c = divmod(idx_n, cols)
        x0 = pad_x + c * (card_w + gap)
        y0 = top_hdr + r * (card_h + gap)
        d.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=16, fill=(18, 24, 34, 255), outline=(*sec_rgb, 210), width=3)

        tt.draw_text(canvas, (x0 + 30, y0 + 28), notes_title, FONT_BOLD, 30, fill=(*sec_rgb, 255))
        tt.draw_text(canvas, (x0 + 30, y0 + 70), notes_subtitle, FONT_REG, 21, fill=(245, 190, 80, 255))
        d.line([(x0 + 30, y0 + 112), (x0 + card_w - 30, y0 + 112)], fill=(54, 66, 86, 255), width=2)

        cur_y = y0 + 132
        for heading, bullets in notes_sections:
            tt.draw_text(canvas, (x0 + 30, cur_y), f"• {heading}", FONT_BOLD, 23, fill=(244, 247, 252, 255))
            cur_y += 38
            for b in bullets:
                tt.draw_text(canvas, (x0 + 46, cur_y), b, FONT_REG, 20, fill=(188, 198, 216, 255))
                cur_y += 31
            cur_y += 14

        tt.draw_text(canvas, (x0 + card_w // 2, y0 + card_h - 54), footer_cta, FONT_BOLD, 24, fill=(245, 200, 85, 255), anchor="mt")

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    canvas.convert("RGB").save(out_path, quality=93)
    return out_path
