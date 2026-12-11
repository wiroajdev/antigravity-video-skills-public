"""True OpenType Thai Text Shaping & Rendering via HarfBuzz (uharfbuzz) + FreeType (freetype-py).
Fixes Pillow's missing-raqm Thai stacked tone-mark bug on Windows (e.g. ตั้ง, ชั้น, ทั้ง, รั่ว, ขึ้น, ชิ้น).
"""
from functools import lru_cache
import numpy as np
from PIL import Image
import uharfbuzz as hb
import freetype

_HB_CACHE = {}
_FT_CACHE = {}


def _get_hb_font(font_path, size_px):
    key = (font_path, int(size_px))
    if key not in _HB_CACHE:
        blob = hb.Blob.from_file_path(font_path)
        face = hb.Face(blob)
        font = hb.Font(face)
        upem = face.upem
        scale = int(round(size_px * 64))
        font.scale = (scale, scale)
        hb.ot_font_set_funcs(font)
        _HB_CACHE[key] = (font, upem)
    return _HB_CACHE[key]


def _get_ft_face(font_path, size_px):
    key = (font_path, int(size_px))
    if key not in _FT_CACHE:
        face = freetype.Face(font_path)
        face.set_pixel_sizes(0, int(size_px))
        _FT_CACHE[key] = face
    return _FT_CACHE[key]


def shape_text(font_path, size_px, text):
    """Returns list of (gid, x_adv, y_adv, x_off, y_off) in float pixels."""
    hb_font, _ = _get_hb_font(font_path, size_px)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf, {"kern": True, "mark": True, "mkmk": True, "ccmp": True})
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        out.append((
            info.codepoint,
            pos.x_advance / 64.0,
            pos.y_advance / 64.0,
            pos.x_offset / 64.0,
            pos.y_offset / 64.0,
        ))
    return out


@lru_cache(maxsize=512)
def _render_mask_cached(font_path, size_px, text):
    """Renders shaped text into an anti-aliased L-mode alpha mask + (width, height, baseline_y)."""
    if not text:
        return Image.new("L", (1, 1), 0), 0, 0, 0
    glyphs = shape_text(font_path, size_px, text)
    face = _get_ft_face(font_path, size_px)

    pen_x = 0.0
    pen_y = 0.0
    items = []
    min_x, min_y = 1e9, 1e9
    max_x, max_y = -1e9, -1e9

    for gid, x_adv, y_adv, x_off, y_off in glyphs:
        face.load_glyph(gid, freetype.FT_LOAD_RENDER)
        slot = face.glyph
        bm = slot.bitmap
        w, h = bm.width, bm.rows
        gx = int(round(pen_x + x_off + slot.bitmap_left))
        # FreeType/HarfBuzz y_offset is positive UP; screen y is positive DOWN
        gy = int(round(pen_y - y_off - slot.bitmap_top))
        if w > 0 and h > 0:
            buf = np.array(bm.buffer, dtype=np.uint8).reshape((h, w))
            items.append((gx, gy, buf))
            min_x = min(min_x, gx)
            min_y = min(min_y, gy)
            max_x = max(max_x, gx + w)
            max_y = max(max_y, gy + h)
        pen_x += x_adv
        pen_y -= y_adv

    if not items:
        w_tot = max(1, int(round(pen_x)))
        return Image.new("L", (w_tot, max(1, int(size_px))), 0), w_tot, int(size_px), int(size_px * 0.8)

    # Consistent vertical metrics so Thai tone marks never shift baseline between lines
    asc = int(round(size_px * 1.15))
    desc = int(round(size_px * 0.35))
    top_y = min(-asc, int(min_y) - 2)
    bot_y = max(desc, int(max_y) + 2)
    left_x = min(0, int(min_x))
    right_x = max(int(round(pen_x)), int(max_x))

    canvas_w = max(1, right_x - left_x)
    canvas_h = max(1, bot_y - top_y)
    canvas = np.zeros((canvas_h, canvas_w), dtype=np.uint8)

    for gx, gy, buf in items:
        x0 = gx - left_x
        y0 = gy - top_y
        h, w = buf.shape
        # Max/screen blend so overlapping strokes never darken or clip
        region = canvas[y0:y0 + h, x0:x0 + w]
        canvas[y0:y0 + h, x0:x0 + w] = np.maximum(region, buf)

    baseline_y = -top_y
    return Image.fromarray(canvas, mode="L"), canvas_w, canvas_h, baseline_y


def measure(font_path, size_px, text):
    """Returns (width_px, height_px) of HarfBuzz-shaped text."""
    _, w, h, _ = _render_mask_cached(font_path, int(size_px), text)
    return w, h


def draw_text(img_rgba, pos, text, font_path, size_px, fill=(15, 23, 42, 255), anchor="lt"):
    """Draws HarfBuzz-shaped Thai/EN text onto a PIL RGBA image at pos=(x, y).
    anchor: 'lt' (left-top of ascender box), 'mt' (center-top), 'lm' (left-middle), 'mm' (center-middle).
    """
    if not text:
        return
    mask, w, h, baseline_y = _render_mask_cached(font_path, int(size_px), text)
    if w <= 0 or h <= 0:
        return
    r, g, b = fill[0], fill[1], fill[2]
    a_mult = (fill[3] / 255.0) if len(fill) > 3 else 1.0
    if a_mult <= 0.004:
        return
    if a_mult < 0.996:
        mask = mask.point(lambda p: int(p * a_mult))

    x, y = pos
    if anchor[0] == "m":
        x = x - w * 0.5
    elif anchor[0] == "r":
        x = x - w
    if anchor[1] == "m":
        y = y - h * 0.5
    elif anchor[1] == "b":
        y = y - h

    color_patch = Image.new("RGBA", (w, h), (r, g, b, 255))
    color_patch.putalpha(mask)
    img_rgba.alpha_composite(color_patch, (int(round(x)), int(round(y))))
