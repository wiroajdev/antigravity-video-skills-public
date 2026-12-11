"""Shopee Affiliate Video — 1080p @ 30fps Commercial Motion-Graphics Engine (v2, Reference-Aware).

Supports 6 built-in product category themes + `custom_ref` themes cloned from a reference video
(via `rea-video` + `ref_to_brief.py`), 9:16 (default) & 16:9, Shopee/Reels/TikTok Safe Zones, and a
full packaging layer stack modelled on what `rea-video` measures in real ads:

  Base picture : HOOK_VIDEO_PATH (Google Flow clip) -> product CARDS with camera K keyframes
  Picture FX   : GRADE (colour grade / vignette), PUNCH (beat zoom), SHAKE, WHIP (motion-blur transition)
  Overlays     : PIP (picture-in-picture), PINS (labels that follow the product), SOCIAL_PROOF, REVIEWS,
                 PRICE_BADGE, STICKERS (image / GIF / emoji / burst / arrow / circle / check / stars),
                 TITLES (styled text / huazi / big headlines), COUNTERS (count-up numbers),
                 CAPTIONS (subtitles + keyword highlight / karaoke), PERSISTENT_LAYERS (always-on bars),
                 CTA_OVERLAY (orange-cart pointer), FLASH (white/colour flash on beats)

Every text layer accepts the style fields rea-video measures: fill, stroke (outline) colour & width,
box (background pill) colour / per-line or block, keyword highlight colour or highlight box, size,
position, tilt, entrance / exit animation (cut, fade, fade_up, pop, zoom, slide_*, reveal/typewriter),
loop motion (pulse, wiggle, float, blink) and shadow. Thai is shaped with HarfBuzz (thai_text.py) so
stacked vowels / tone marks never break.

CLI:
    python shopee_engine.py stills 1.0,6.0,12.0,18.0,24.0,28.0 [stills_grid.jpg]
    python shopee_engine.py cover cover_9x16.png
    python shopee_engine.py full 0 900 raw_video.mp4

Recommended per-project usage: a thin `render_ad.py` (see assets/templates/render_ad_template.py)
that imports this module, sets the config variables (E.THEME_NAME = ..., E.CAPTIONS = [...]) and calls E.main().
"""
import math
import os
import re
import sys
import unicodedata

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ---------- Paths & optional HarfBuzz Thai shaper ----------
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_SKILL_HOME = os.path.join(os.path.expanduser("~"), ".gemini", "config", "skills", "shopee-affiliate-video")
_SKILL_SCRIPTS = os.path.join(_SKILL_HOME, "scripts")
for _p in (_SCRIPT_DIR, _SKILL_SCRIPTS):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.append(_p)
try:
    import thai_text as _TT  # HarfBuzz + FreeType shaping (fixes Pillow-without-raqm Thai mark bugs)
    _HAS_HB = True
except Exception:  # pragma: no cover - graceful fallback to Pillow
    _TT = None
    _HAS_HB = False

# ---------- Canvas & Aspect Ratio ----------
ASPECT = "9:16"  # "9:16" (1080x1920) default for Shopee Video/Reels/TikTok, or "16:9" (1920x1080)
W, H = (1080, 1920) if ASPECT == "9:16" else (1920, 1080)
FPS = 30
WW, WH = 3200, 3800
R = 1.5  # card pixels per world unit


def set_aspect(aspect):
    global ASPECT, W, H
    ASPECT = aspect
    W, H = (1080, 1920) if aspect == "9:16" else (1920, 1080)


def safe_rect():
    """Active Safe Canvas (x0, y0, x1, y1) that clears platform UI (tabs, caption, like/share/cart icons)."""
    if ASPECT == "9:16":
        return (56, 190, 920, 1520)
    return (80, 60, W - 80, H - 60)


# ---------- Colour helpers (accept RGB/RGBA tuples or '#RRGGBB' / '#RRGGBBAA' strings) ----------
def rgb(c, default=None):
    if c is None:
        return default
    if isinstance(c, str):
        s = c.strip().lstrip("#")
        if len(s) == 3:
            s = "".join(ch * 2 for ch in s)
        if len(s) in (6, 8):
            try:
                return tuple(int(s[i:i + 2], 16) for i in range(0, len(s), 2))
            except ValueError:
                return default
        return default
    try:
        return tuple(int(x) for x in c)
    except TypeError:
        return default


def rgb3(c, default=(255, 255, 255)):
    v = rgb(c, None)
    return tuple(v[:3]) if v else default


def rgba(c, a=255, default=(0, 0, 0, 255)):
    v = rgb(c, None)
    if not v:
        return default
    return (v[0], v[1], v[2], v[3] if len(v) > 3 else a)


# ---------- 6 Product Category Themes (RGB for PIL) ----------
THEMES = {
    "flash_sale": {
        "dark": False,
        "bg_top": (255, 245, 240),
        "bg_bot": (255, 228, 214),
        "accent": (238, 77, 45),     # Shopee Orange #EE4D2D
        "sec": (255, 184, 0),        # Flash Yellow #FFB800
        "text": (24, 24, 27),
        "muted": (92, 92, 102),
        "card_bg": (255, 255, 255),
        "pill_bg": (24, 24, 27, 232),
        "pill_fg": (255, 255, 255),
        "highlight": (255, 214, 10),
        "font_scale": 1.0,
    },
    "tech_gadget": {
        "dark": True,
        "bg_top": (13, 17, 23),
        "bg_bot": (22, 29, 42),
        "accent": (56, 189, 248),    # Cyber Cyan #38BDF8
        "sec": (99, 102, 241),       # Electric Indigo #6366F1
        "text": (241, 245, 249),
        "muted": (148, 163, 184),
        "card_bg": (24, 30, 40),
        "pill_bg": (15, 23, 42, 232),
        "pill_fg": (248, 250, 252),
        "highlight": (56, 189, 248),
        "font_scale": 1.0,
    },
    "beauty_skincare": {
        "dark": False,
        "bg_top": (253, 246, 243),
        "bg_bot": (250, 232, 236),
        "accent": (225, 29, 72),     # Rose Pink #E11D48
        "sec": (217, 119, 6),        # Warm Gold #D97706
        "text": (42, 28, 34),
        "muted": (118, 92, 102),
        "card_bg": (255, 255, 255),
        "pill_bg": (46, 24, 34, 228),
        "pill_fg": (255, 250, 252),
        "highlight": (255, 196, 214),
        "font_scale": 1.0,
    },
    "home_lifestyle": {
        "dark": False,
        "bg_top": (247, 244, 239),
        "bg_bot": (235, 228, 216),
        "accent": (180, 83, 9),      # Terracotta #B45309
        "sec": (21, 128, 61),        # Sage #15803D
        "text": (38, 34, 30),
        "muted": (108, 98, 88),
        "card_bg": (255, 254, 250),
        "pill_bg": (38, 34, 30, 228),
        "pill_fg": (252, 250, 245),
        "highlight": (253, 224, 71),
        "font_scale": 1.0,
    },
    "viral_review": {
        "dark": True,
        "bg_top": (20, 24, 33),
        "bg_bot": (30, 24, 42),
        "accent": (255, 59, 92),     # Viral Coral #FF3B5C
        "sec": (45, 212, 191),       # Mint Cyan #2DD4BF
        "text": (248, 250, 252),
        "muted": (160, 170, 188),
        "card_bg": (30, 36, 48),
        "pill_bg": (15, 18, 26, 236),
        "pill_fg": (255, 255, 255),
        "highlight": (45, 212, 191),
        "font_scale": 1.0,
    },
    "health_care": {
        # Neutral, trustworthy palette for general wellness, medical devices & senior care
        "dark": False,
        "bg_top": (244, 249, 249),
        "bg_bot": (224, 242, 241),
        "accent": (13, 148, 136),    # Medical Teal #0D9488
        "sec": (15, 23, 42),         # Trust Navy #0F172A
        "text": (15, 23, 42),
        "muted": (71, 85, 105),
        "card_bg": (255, 255, 255),
        "pill_bg": (15, 23, 42, 238),
        "pill_fg": (255, 255, 255),
        "highlight": (94, 234, 212),
        "font_scale": 1.12,          # Larger, high-contrast typography for senior/caregiver readability
    },
}
THEMES["custom_ref"] = dict(THEMES["flash_sale"])  # placeholder; overwrite with register_theme("custom_ref", ...)

_THEME_EXTRAS = {"highlight": (255, 214, 10), "cta_bg": (238, 77, 45), "cta_fg": (255, 255, 255), "stroke": (20, 20, 24)}


def register_theme(name, base="flash_sale", **kw):
    """Create/override a theme (e.g. `custom_ref` cloned from a reference video). Colours may be hex strings."""
    th = dict(THEMES.get(base, THEMES["flash_sale"]))
    for k, v in kw.items():
        if k == "dark":
            th[k] = bool(v)
        elif k == "font_scale":
            th[k] = float(v)
        elif k == "pill_bg":
            th[k] = rgba(v, 232)
        else:
            th[k] = rgb3(v)
    THEMES[name] = th
    return th


def get_theme(name=None):
    th = dict(THEMES.get(name or THEME_NAME) or THEMES["flash_sale"])
    for k, v in _THEME_EXTRAS.items():
        th.setdefault(k, v)
    th["pill_bg"] = rgba(th["pill_bg"], 232)
    return th


# ---------- Cross-Platform Font Resolver (TH + EN) ----------
_FONT_DIRS = [
    os.path.join(os.path.dirname(_SCRIPT_DIR), "assets", "fonts"),
    os.path.join(_SKILL_HOME, "assets", "fonts"),
]
_FONT_CANDIDATES = {
    "sans_bold": [os.path.join(d, "Kanit-Bold.ttf") for d in _FONT_DIRS] + [
        r"C:\Windows\Fonts\leelawdb.ttf",
        r"C:\Windows\Fonts\tahoma.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf",
        "/System/Library/Fonts/Thonburi.ttc",
    ],
    "sans_reg": [os.path.join(d, "Kanit-Regular.ttf") for d in _FONT_DIRS] + [
        r"C:\Windows\Fonts\leelawad.ttf",
        r"C:\Windows\Fonts\tahoma.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf",
        "/System/Library/Fonts/Thonburi.ttc",
    ],
    "emoji": [r"C:\Windows\Fonts\seguiemj.ttf", "/System/Library/Fonts/Apple Color Emoji.ttc",
              "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"],
}
# Extra font roles per project, e.g. FONTS = {"display": r"C:\Fonts\Mitr-Bold.ttf"} when the reference uses a
# distinctive display face. Any style dict can then use "role": "display". MUST contain Thai glyphs for Thai copy.
FONTS = {}
_FONT_CACHE = {}


def resolve_font(role="sans_bold"):
    if role in FONTS and FONTS[role] and os.path.exists(FONTS[role]):
        return FONTS[role]
    if role in _FONT_CACHE:
        return _FONT_CACHE[role]
    for p in _FONT_CANDIDATES.get(role, _FONT_CANDIDATES["sans_bold"]):
        if os.path.exists(p):
            _FONT_CACHE[role] = p
            return p
    _FONT_CACHE[role] = None
    return None


def font(role="sans_bold", size=40):
    p = resolve_font(role)
    if p:
        return ImageFont.truetype(p, max(10, int(size)))
    return ImageFont.load_default()


# ---------- Math & Easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def backout(x, s=1.45):
    x = clamp(x) - 1.0
    return 1.0 + (s + 1.0) * x ** 3 + s * x ** 2


# ---------- Low-level text rendering (HarfBuzz when available, Pillow fallback) ----------
STAR = "\u2605"  # Kanit has no ★ glyph -> drawn as a polygon inline


def line_h(size):
    """Line box height used by every text layer (ascender 1.15 + descender 0.35)."""
    return int(round(size * 1.5))


def _use_hb(fp):
    return _HAS_HB and fp and fp.lower().endswith((".ttf", ".otf"))


def _star_pts(cx, cy, r_out, r_in=None, n=5, rot=-90.0):
    r_in = r_out * 0.45 if r_in is None else r_in
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180.0 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _plain_w(text, role, size):
    if not text:
        return 0
    fp = resolve_font(role)
    if _use_hb(fp):
        return int(_TT.measure(fp, int(size), text)[0])
    return int(font(role, size).getlength(text))


def text_w(text, role="sans_bold", size=40):
    if STAR not in text:
        return _plain_w(text, role, size)
    parts = text.split(STAR)
    return sum(_plain_w(p, role, size) for p in parts) + int(size * 0.95) * (len(parts) - 1)


def _text_mask(text, role, size):
    """Returns (L mask, width, baseline_y) — baseline sits at 1.15*size from the line-box top."""
    fp = resolve_font(role)
    if _use_hb(fp):
        mask, w, h, base = _TT._render_mask_cached(fp, int(size), text)
        return mask, w, base
    f = font(role, size)
    w = int(f.getlength(text)) + 4
    base = int(size * 1.15)
    m = Image.new("L", (max(1, w), line_h(size) + 4), 0)
    ImageDraw.Draw(m).text((0, base), text, font=f, fill=255, anchor="ls")
    return m, w, base


def _scale_alpha(mask, mult):
    if mult >= 0.996:
        return mask
    return mask.point(lambda p, m=mult: int(p * m))


def _safe_composite(img, patch, x, y):
    iw, ih = img.size
    pw, ph = patch.size
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(iw, x + pw), min(ih, y + ph)
    if x1 <= x0 or y1 <= y0:
        return
    if (x0, y0, x1, y1) != (x, y, x + pw, y + ph):
        patch = patch.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    img.alpha_composite(patch, (x0, y0))


def _comp_mask(img, mask, col, alpha, x, y):
    col = rgba(col)
    mult = (col[3] / 255.0) * alpha
    if mult <= 0.004:
        return
    patch = Image.new("RGBA", mask.size, col[:3] + (255,))
    patch.putalpha(_scale_alpha(mask, mult))
    _safe_composite(img, patch, int(round(x)), int(round(y)))


def _pad_mask(mask, pad):
    out = Image.new("L", (mask.width + 2 * pad, mask.height + 2 * pad), 0)
    out.paste(mask, (pad, pad))
    return out


def _dilate(mask, r):
    if r <= 0:
        return mask
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return Image.fromarray(cv2.dilate(np.array(mask), k))


def _norm_shadow(shadow):
    if not shadow:
        return None
    if shadow is True:
        return (0, 5, 7, (0, 0, 0, 140))
    dx, dy, blur, col = shadow
    return (int(dx), int(dy), float(blur), rgba(col, 140))


def _draw_plain(img, x, y, text, role, size, fill, stroke_w, stroke_fill, shadow, alpha):
    if not text:
        return
    mask, w, base = _text_mask(text, role, size)
    ox = x
    oy = y + size * 1.15 - base
    if shadow:
        dx, dy, blur, scol = shadow
        pad = int(blur * 2 + stroke_w + 2)
        m = _dilate(_pad_mask(mask, pad), stroke_w)
        if blur > 0:
            m = m.filter(ImageFilter.GaussianBlur(blur))
        _comp_mask(img, m, scol, alpha, ox - pad + dx, oy - pad + dy)
    if stroke_w > 0:
        m = _dilate(_pad_mask(mask, stroke_w), stroke_w)
        _comp_mask(img, m, stroke_fill, alpha, ox - stroke_w, oy - stroke_w)
    _comp_mask(img, mask, fill, alpha, ox, oy)


def draw_text(img, x, y, text, role="sans_bold", size=40, fill=(255, 255, 255, 255),
              stroke_w=0, stroke_fill=(0, 0, 0, 255), shadow=None, alpha=1.0):
    """Draws Thai/EN text onto RGBA `img`; (x, y) is the top-left of the line box (height line_h(size)).
    Supports outline (stroke), soft shadow and inline ★ stars. Returns drawn width."""
    if not text or alpha <= 0.004:
        return 0
    size = int(size)
    stroke_w = int(stroke_w or 0)
    shadow = _norm_shadow(shadow)
    fill = rgba(fill)
    stroke_fill = rgba(stroke_fill)
    parts = text.split(STAR)
    cx = x
    for i, part in enumerate(parts):
        if part:
            _draw_plain(img, cx, y, part, role, size, fill, stroke_w, stroke_fill, shadow, alpha)
            cx += _plain_w(part, role, size)
        if i < len(parts) - 1:
            sw = int(size * 0.95)
            d = ImageDraw.Draw(img)
            pts = _star_pts(cx + sw * 0.5, y + size * 0.78, size * 0.42)
            col = fill[:3] + (int(fill[3] * alpha),)
            if stroke_w > 0:
                d.polygon(pts, fill=col, outline=stroke_fill[:3] + (int(stroke_fill[3] * alpha),), width=max(1, stroke_w // 2))
            else:
                d.polygon(pts, fill=col)
            cx += sw
    return int(cx - x)


# ---------- Text blocks (subtitles / titles / persistent bars / labels share one renderer) ----------
_BLOCK_CACHE = {}


def _cache_get(key, builder):
    v = _BLOCK_CACHE.get(key)
    if v is None:
        if len(_BLOCK_CACHE) > 900:
            _BLOCK_CACHE.clear()
        v = builder()
        _BLOCK_CACHE[key] = v
    return v


def _freeze(o):
    if isinstance(o, dict):
        return tuple(sorted((k, _freeze(v)) for k, v in o.items()))
    if isinstance(o, (list, tuple)):
        return tuple(_freeze(x) for x in o)
    return o


def _as_list(hi):
    if not hi:
        return []
    if isinstance(hi, str):
        return [hi]
    return [h for h in hi if h]


def _segments(line, highlights):
    """Splits a line into [(text, is_highlight)] for every highlight word/phrase."""
    if not highlights:
        return [(line, False)]
    out, i = [], 0
    while i < len(line):
        best = None
        for h in highlights:
            j = line.find(h, i)
            if j >= 0 and (best is None or j < best[0] or (j == best[0] and len(h) > len(best[1]))):
                best = (j, h)
        if best is None:
            out.append((line[i:], False))
            break
        j, h = best
        if j > i:
            out.append((line[i:j], False))
        out.append((h, True))
        i = j + len(h)
    return out or [("", False)]


def _clusters(s):
    """Grapheme-ish clusters so a typewriter reveal never splits a Thai vowel/tone mark from its consonant."""
    out = []
    for ch in s:
        if out and unicodedata.category(ch) in ("Mn", "Me"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def _build_block(text, highlights, st, reveal_n=None):
    role = st.get("role", "sans_bold")
    size = int(st.get("size", 46))
    if st.get("uppercase"):
        text = text.upper()
    lines = text.split("\n")
    maxw = int(st.get("max_width") or 820)
    widest = max([text_w(l, role, size) for l in lines] + [1])
    if widest > maxw:
        size = max(int(size * st.get("min_scale", 0.68)), int(size * maxw / widest))
    lh = line_h(size)
    gap = int(st.get("line_gap", -0.12) * size)
    sw = int(st.get("stroke_width", 0) * size / max(1, int(st.get("size", size))))
    shadow = _norm_shadow(st.get("shadow"))
    boxed = bool(st.get("box"))
    padx = int(st.get("box_pad_x", 28)) if boxed else 0
    pady = int(st.get("box_pad_y", 4)) if boxed else 0
    fill = rgba(st.get("fill"), 255, (255, 255, 255, 255))
    hfill = rgba(st.get("highlight_fill"), 255, (255, 214, 10, 255))
    hbox = st.get("highlight_box")
    hbox_txt = rgba(st.get("highlight_box_text"), 255, (20, 20, 24, 255)) if hbox else None
    stroke_fill = rgba(st.get("stroke_fill"), 255, (0, 0, 0, 255))

    seg_lines, widths = [], []
    for l in lines:
        segs = _segments(l, highlights)
        ws = [text_w(s, role, size) for s, _ in segs]
        seg_lines.append(list(zip(segs, ws)))
        widths.append(sum(ws))
    content_w = max(widths + [1])
    n = len(lines)
    content_h = n * lh + (n - 1) * gap
    hpad = int(size * 0.16) if hbox else 0
    m = sw + hpad + 6 + (int(shadow[2] * 2 + max(abs(shadow[0]), abs(shadow[1]))) if shadow else 0)
    bw = content_w + 2 * padx + 2 * m
    bh = content_h + 2 * pady + 2 * m
    img = Image.new("RGBA", (max(1, bw), max(1, bh)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    align = st.get("align", "center")

    def line_x(w):
        if align == "left":
            return m + padx
        if align == "right":
            return m + padx + content_w - w
        return m + padx + (content_w - w) * 0.5

    if boxed:
        bfill = rgba(st.get("box_fill"), 230, (0, 0, 0, 200))
        bout = rgba(st.get("box_stroke"), 255) if st.get("box_stroke") else None
        bwid = int(st.get("box_stroke_width", 0) or 0)
        rad = int(st.get("box_radius", 20))
        if st.get("box_mode", "block") == "line":
            for i, w in enumerate(widths):
                if w <= 0:
                    continue
                lx = line_x(w)
                ly = m + pady + i * (lh + gap)
                d.rounded_rectangle([lx - padx, ly - pady, lx + w + padx, ly + lh + pady], radius=rad,
                                    fill=bfill, outline=bout, width=bwid if bout else 0)
        else:
            d.rounded_rectangle([m, m, bw - m, bh - m], radius=rad, fill=bfill, outline=bout, width=bwid if bout else 0)

    budget = reveal_n
    for i, segs in enumerate(seg_lines):
        x = line_x(widths[i])
        y = m + pady + i * (lh + gap)
        for (s, is_hi), w in segs:
            txt = s
            if budget is not None:
                cl = _clusters(s)
                if budget <= 0:
                    txt = ""
                elif len(cl) > budget:
                    txt = "".join(cl[:budget])
                budget -= len(cl)
            if is_hi and hbox and s.strip():
                d.rounded_rectangle([x - hpad, y + size * 0.16, x + w + hpad, y + lh - size * 0.02],
                                    radius=int(size * 0.18), fill=rgba(hbox, 255))
            col = (hbox_txt if hbox else hfill) if is_hi else fill
            if txt:
                draw_text(img, x, y, txt, role, size, col, sw, stroke_fill, shadow)
            x += w
    return img


def _place(ov, blk, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    if blk is None or alpha <= 0.004 or scale <= 0.01:
        return
    im = blk
    if abs(scale - 1.0) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.Resampling.BILINEAR)
    if abs(rot) > 0.05:
        im = im.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)
    if alpha < 0.996:
        im = im.copy()
        im.putalpha(_scale_alpha(im.getchannel("A"), alpha))
    _safe_composite(ov, im, int(round(cx - im.width / 2)), int(round(cy - im.height / 2)))


def _clamp_center(cx, cy, w, h):
    x0, y0, x1, y1 = safe_rect()
    cx = (x0 + x1) / 2 if w >= (x1 - x0) else clamp(cx, x0 + w / 2, x1 - w / 2)
    cy = (y0 + y1) / 2 if h >= (y1 - y0) else clamp(cy, y0 + h / 2, y1 - h / 2)
    return cx, cy


_NAMED_POS = {  # (x_mode, y) for 9:16; x_mode: 'c' centre, 'l' left edge, 'r' right edge
    "top": ("c", 225), "top_left": ("l", 225), "top_right": ("r", 225),
    "upper": ("c", 430), "center": ("c", 860), "lower": ("c", 1150),
    "bottom": ("c", 1470), "bottom_left": ("l", 1470), "bottom_right": ("r", 1470),
}


def _resolve_pos(st, w, h):
    x0, y0, x1, y1 = safe_rect()
    pos = st.get("pos")
    if pos in _NAMED_POS and st.get("y") is None:
        mode, y = _NAMED_POS[pos]
        if ASPECT != "9:16":
            y = y0 + (y - 190) / (1520 - 190) * (y1 - y0)
        cx = (x0 + x1) / 2 if mode == "c" else (x0 + w / 2 if mode == "l" else x1 - w / 2)
        cy = y
    else:
        cx = st.get("x")
        cx = (x0 + x1) / 2 if cx is None else cx
        cy = st.get("y")
        cy = (y0 + y1) / 2 if cy is None else cy
    if st.get("ignore_safe"):
        return cx, cy
    return _clamp_center(cx, cy, w, h)


def anim_state(t, t0, t1, a_in="fade", a_out="fade", d_in=0.28, d_out=0.2, reveal_dur=None):
    """Entrance/exit animation state -> dict(alpha, scale, dx, dy, reveal). Names match rea-video's
    measured kinds: cut, fade, pop, slide, reveal (+ fade_up, zoom, slide_left/right/up/down, typewriter)."""
    a_in = (a_in or "cut").replace("_in", "")
    a_out = (a_out or "cut").replace("_out", "")
    pin = clamp((t - t0) / d_in) if d_in > 1e-6 else 1.0
    pout = clamp((t1 - t) / d_out) if d_out > 1e-6 else 1.0
    s = {"alpha": 1.0, "scale": 1.0, "dx": 0.0, "dy": 0.0, "reveal": 1.0}
    if a_in == "fade":
        s["alpha"] *= ease(pin)
    elif a_in == "fade_up":
        s["alpha"] *= ease(pin)
        s["dy"] += (1 - ease_out(pin)) * 26
    elif a_in == "pop":
        s["scale"] *= max(0.02, 0.35 + 0.65 * backout(pin))
        s["alpha"] *= clamp(pin * 3)
    elif a_in == "zoom":
        s["scale"] *= 1.7 - 0.7 * ease_out(pin)
        s["alpha"] *= ease(pin)
    elif a_in in ("slide", "slide_left"):
        s["dx"] -= (1 - ease_out(pin)) * 160
        s["alpha"] *= clamp(pin * 2)
    elif a_in == "slide_right":
        s["dx"] += (1 - ease_out(pin)) * 160
        s["alpha"] *= clamp(pin * 2)
    elif a_in == "slide_up":
        s["dy"] += (1 - ease_out(pin)) * 120
        s["alpha"] *= clamp(pin * 2)
    elif a_in == "slide_down":
        s["dy"] -= (1 - ease_out(pin)) * 120
        s["alpha"] *= clamp(pin * 2)
    elif a_in in ("reveal", "typewriter"):
        rd = reveal_dur if reveal_dur else d_in
        s["reveal"] = clamp((t - t0) / max(1e-6, rd))
    if a_out == "fade":
        s["alpha"] *= ease(pout)
    elif a_out == "pop":
        s["scale"] *= 0.55 + 0.45 * ease(pout)
        s["alpha"] *= ease(pout)
    elif a_out in ("slide", "slide_left"):
        s["dx"] -= (1 - ease(pout)) * 160
        s["alpha"] *= ease(pout)
    elif a_out == "slide_right":
        s["dx"] += (1 - ease(pout)) * 160
        s["alpha"] *= ease(pout)
    elif a_out in ("slide_up", "slide_down"):
        s["dy"] += (1 - ease(pout)) * (-90 if a_out == "slide_up" else 90)
        s["alpha"] *= ease(pout)
    return s


def _loop_fx(loop, t, t0):
    """Continuous motion while visible: pulse | wiggle | float | blink | shake | spin."""
    dt = t - t0
    if loop == "pulse":
        return {"scale": 1.0 + 0.05 * math.sin(dt * 7.5)}
    if loop == "wiggle":
        return {"rot": 5.0 * math.sin(dt * 10.0)}
    if loop == "float":
        return {"dy": 9.0 * math.sin(dt * 3.2)}
    if loop == "blink":
        return {"alpha": 0.55 + 0.45 * (1.0 if math.sin(dt * 9.0) > 0 else 0.0)}
    if loop == "shake":
        return {"dx": 5.0 * math.sin(dt * 47.0), "dy": 4.0 * math.cos(dt * 39.0)}
    if loop == "spin":
        return {"rot": -dt * 120.0}
    return {}


_ITEM_KEYS = ("t0", "t1", "text", "highlight", "sub", "counter")


def _merge(base, item):
    st = dict(base)
    st.update({k: v for k, v in (item or {}).items() if k not in _ITEM_KEYS})
    return st


def _counter_text(item, t):
    c = item["counter"]
    t0 = item.get("t0", 0.0)
    p = ease_out(clamp((t - t0) / max(1e-6, c.get("dur", 1.2))))
    v = c.get("from", 0) + (c.get("to", 0) - c.get("from", 0)) * p
    dec = int(c.get("decimals", 0))
    val = f"{v:,.{dec}f}" if c.get("comma", True) else f"{v:.{dec}f}"
    return c.get("fmt", "{v}").replace("{v}", val)


def _draw_text_item(ov, t, item, base, kind):
    """Generic renderer for one text layer item; returns (cx, cy, w, h) or None."""
    t0 = item.get("t0", 0.0)
    t1 = item.get("t1", DUR + 1.0)
    if t1 is None:
        t1 = DUR + 1.0
    if not (t0 <= t <= t1):
        return None
    st = _merge(base, item)
    text = _counter_text(item, t) if item.get("counter") else str(item.get("text", ""))
    if not text.strip():
        return None
    hi = _as_list(item.get("highlight"))
    n_cl = len(_clusters(text.replace("\n", "")))
    reveal_dur = st.get("reveal_dur") or max(0.35, min(1.4, n_cl * 0.045))
    ast = anim_state(t, t0, t1, st.get("anim_in", "fade"), st.get("anim_out", "fade"),
                     st.get("in_dur", 0.28), st.get("out_dur", 0.2), reveal_dur)
    reveal_n = None if ast["reveal"] >= 1.0 else int(math.ceil(n_cl * ast["reveal"]))
    key = (kind, text, tuple(hi), _freeze(st), reveal_n)
    blk = _cache_get(key, lambda: _build_block(text, hi, st, reveal_n))
    cx, cy = _resolve_pos(st, blk.width, blk.height)
    lf = _loop_fx(st.get("loop"), t, t0)
    alpha = ast["alpha"] * lf.get("alpha", 1.0)
    scale = ast["scale"] * lf.get("scale", 1.0)
    rot = float(st.get("rot", 0.0)) + lf.get("rot", 0.0)
    _place(ov, blk, cx + ast["dx"] + lf.get("dx", 0.0), cy + ast["dy"] + lf.get("dy", 0.0), alpha, scale, rot)
    return cx, cy, blk.width, blk.height, ast, st


# ---------- Precision Card Geometry ----------
def card_anchor(cd, u, v):
    """Exact rotated world (x, y) on product card `cd` for normalized u, v in [-0.5, +0.5]."""
    dx = u * cd["ww"]
    dy = v * cd["wh"]
    a = math.radians(cd.get("rot", 0.0))
    ca, sa = math.cos(a), math.sin(a)
    return (cd["cx"] + dx * ca - dy * sa, cd["cy"] + dx * sa + dy * ca)


def _rounded_mask(w, h, radius):
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return mask


def make_product_card(path, ww, cx, cy, rot=0.0, label=None, theme_name=None):
    """Builds a crisp rounded product photo card with soft drop shadow."""
    th_cfg = get_theme(theme_name)
    if path and os.path.exists(path):
        im = Image.open(path).convert("RGB")
    else:
        im = Image.new("RGB", (900, 900), th_cfg["card_bg"])
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([36, 36, 864, 864], radius=48, outline=th_cfg["accent"], width=10)
        tmp = im.convert("RGBA")
        draw_text(tmp, 230, 390, "PRODUCT PHOTO", "sans_bold", 54, th_cfg["text"])
        im = tmp.convert("RGB")

    tw = int(ww * R)
    th = int(tw * im.height / max(1, im.width))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)

    b = 18
    cap_h = 68 if label else 0
    cw, ch = tw + 2 * b, th + 2 * b + cap_h
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    bg_layer = Image.new("RGBA", (cw, ch), th_cfg["card_bg"] + (255,))
    card.paste(bg_layer, (0, 0), _rounded_mask(cw, ch, 34))
    card.paste(im.convert("RGBA"), (b, b), _rounded_mask(tw, th, 22))
    d = ImageDraw.Draw(card)
    border_col = (255, 255, 255, 45) if th_cfg["dark"] else (0, 0, 0, 28)
    d.rounded_rectangle([1, 1, cw - 2, ch - 2], radius=34, outline=border_col, width=4)
    if label:
        draw_text(card, b + 12, th + b + 4, label, "sans_bold", int(32 * th_cfg["font_scale"]), th_cfg["text"])

    pad = 44
    out = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [pad + 6, pad + 18, pad + cw + 6, pad + ch + 18],
        radius=34, fill=(0, 0, 0, 110 if not th_cfg["dark"] else 175),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    out.alpha_composite(sh)
    out.alpha_composite(card, (pad, pad))
    return {
        "img": cv2.cvtColor(np.array(out), cv2.COLOR_RGBA2BGRA),
        "bw": cw, "bh": ch, "pad": pad,
        "ww": ww, "wh": ww * (ch / cw),
        "cx": cx, "cy": cy, "rot": rot,
    }


# =====================================================================================
# ---------- Editable Per-Video Configuration (Demo Defaults) ----------
# =====================================================================================
THEME_NAME = "health_care"
BG_IMAGE_PATH = None
HOOK_VIDEO_PATH = None   # Optional 3-8s Google Flow intro clip (.mp4) for Hybrid Workflow
HOOK_VIDEO_DUR = 5.0     # Seconds to show hook clip (None = auto full clip duration)
HOOK_XFADE = 0.45        # Crossfade duration (seconds) from hook clip into product cards
DUR = 12.0

CARDS = []  # Populated lazily if empty
K = [
    (0.0, 1600, 1900, 1.05, 0.0),
    (3.0, 1600, 1900, 1.18, -0.6),
    (6.0, 1600, 1900, 1.12, 0.5),
    (12.0, 1600, 1900, 1.20, 0.0),
]

# ---- Picture FX (cloned from rea-video rhythm / grade when a reference video is used) ----
GRADE = None        # e.g. {"saturation": 1.12, "contrast": 1.06, "brightness": 4, "warmth": 6, "vignette": 0.25}
PUNCH = []          # beat zoom pulses: [t, ...] or [(t, strength 0.03..0.12), ...]
SHAKE = []          # [(t, dur, amp_px), ...]
WHIP = []           # whip-pan motion-blur transitions: [(t_center, dur), ...]
FLASH = []          # [t, ...] or [(t, dur, "#FFFFFF"), ...]

# ---- Packaging layers ----
# Feature callout pins that follow the product: (t_start, t_end, world_xy, (dx_px, dy_px), label)
PINS = []
PIN_STYLE = {}      # {"size": 30, "pill_bg": "#18181BE8", "pill_fg": "#FFFFFF", "line": "#EE4D2D", "radius": 18}

# Subtitles: (t_start, t_end, text, highlight_word | [words] | None[, {per-caption style overrides}])
CAPTIONS = [
    (0.3, 3.0, "ไอเทมดูแลสุขภาพที่ทุกบ้านควรมี!", "ดูแลสุขภาพ"),
    (3.2, 6.2, "ใช้งานง่าย ตัวเลขใหญ่ ผู้สูงอายุอ่านชัด", "อ่านชัด"),
    (6.4, 9.2, "รีวิวแน่น 4.9 ดาว ใช้ดีบอกต่อ", "4.9 ดาว"),
    (9.4, 11.8, "โปรลดพิเศษ ส่งฟรี กดตะกร้าส้มเลย!", "ตะกร้าส้ม"),
]
# Global subtitle style (any key of the text-style schema, see references/engine-guide.md)
CAPTION_STYLE = {}

# Styled text / huazi / big headlines: list of dicts {t0, t1, text, highlight?, sub?, ...style}
TITLES = []
TITLE_STYLE = {}

# Always-on bars (series title, disclaimer, corner tag): list of dicts {t0=0, t1=None, text, pos, ...style}
PERSISTENT_LAYERS = []
PERSISTENT_STYLE = {}

# Count-up numbers: list of dicts {t0, t1, counter: {from, to, dur, fmt: "ขายแล้ว {v} ชิ้น"}, ...style}
COUNTERS = []

# Stickers: list of dicts {t0, t1, kind: image|emoji|burst|arrow|circle|check|stars, x, y, w, ...}
STICKERS = []
# Picture-in-picture: list of dicts {t0, t1, path (mp4/png/jpg), x, y, w, radius, border, border_color, src_t0}
PIP = []

# (t_start, t_end, rating_str, sold_str)
SOCIAL_PROOF = (6.2, 9.3, "4.9", "ขายแล้ว 8.5พัน ชิ้น")
# (t_start, t_end, author, quote, y_slot)
REVIEWS = [
    (6.6, 9.3, "คุณแม่น้องภูมิ", "ซื้อให้คุณตาใช้ ใช้ง่ายมาก จอใหญ่ชัดสุดๆ", 0),
    (7.4, 9.3, "Pim_Care", "แพ็กของดี ส่งไว คุ้มราคามากค่ะ", 1),
]
PRICE_BADGE = {
    "t_start": 9.0,
    "t_end": 12.0,
    "orig": "฿890",
    "promo": "฿399",
    "discount": "-55%",
    "tag": "ส่งฟรี + โค้ดลดเพิ่ม",
}
CTA_OVERLAY = {
    "t_start": 9.3,
    "t_end": 12.0,
    "text": "พิกัดของแท้ กดตะกร้าส้มซ้ายล่าง!",
    "sub": "โปรจำนวนจำกัด • มีเก็บเงินปลายทาง",
}
COVER_CONFIG = {
    "headline": "ดูแลสุขภาพที่บ้านง่ายขึ้น!",
    "subheadline": "ใช้ง่าย • จอใหญ่ชัด • เหมาะกับทุกคนในบ้าน",
    "badge": "4.9 ★ ขายดีอันดับ 1",
    "price": "฿399",
    "orig": "฿890",
    "hero_card_idx": 0,
}


def ensure_default_cards():
    global CARDS, PINS
    if not CARDS:
        c0 = make_product_card(None, ww=660, cx=1600, cy=1820, rot=-1.2, label="สินค้าตัวอย่าง", theme_name=THEME_NAME)
        CARDS = [c0]
        if not PINS:
            PINS = [
                (3.2, 6.0, card_anchor(c0, 0.20, -0.18), (110, -90), "ดีไซน์ปลอดภัย ใช้ง่าย"),
                (4.2, 6.0, card_anchor(c0, -0.22, 0.14), (-120, 85), "หน้าจอใหญ่ ชัดเจน"),
            ]


# ---------- Style defaults per layer (theme-aware; overridden by *_STYLE dicts and per-item keys) ----------
def caption_defaults(th):
    s = th["font_scale"]
    return {
        "role": "sans_bold", "size": int(46 * s), "fill": th["pill_fg"], "highlight_fill": th["highlight"],
        "highlight_box": None, "highlight_box_text": None, "stroke_width": 0, "stroke_fill": th["stroke"],
        "shadow": None, "box": True, "box_mode": "block", "box_fill": th["pill_bg"], "box_radius": 22,
        "box_pad_x": 30, "box_pad_y": 4, "box_stroke": None, "box_stroke_width": 0, "align": "center",
        "max_width": 820 if ASPECT == "9:16" else 1380, "x": None, "y": 1215 if ASPECT == "9:16" else H - 170,
        "anim_in": "fade_up", "anim_out": "fade", "in_dur": 0.16, "out_dur": 0.14, "uppercase": False,
        "karaoke": False, "line_gap": -0.12, "min_scale": 0.7, "rot": 0.0, "loop": None,
    }


def title_defaults(th):
    s = th["font_scale"]
    return {
        "role": "sans_bold", "size": int(88 * s), "fill": (255, 255, 255), "highlight_fill": th["highlight"],
        "highlight_box": None, "highlight_box_text": None, "stroke_width": 7, "stroke_fill": th["stroke"],
        "shadow": (0, 6, 10, (0, 0, 0, 130)), "box": False, "box_mode": "block", "box_fill": th["accent"],
        "box_radius": 24, "box_pad_x": 30, "box_pad_y": 6, "align": "center", "max_width": 860,
        "x": None, "y": 430 if ASPECT == "9:16" else 220, "anim_in": "pop", "anim_out": "fade",
        "in_dur": 0.32, "out_dur": 0.2, "line_gap": -0.18, "min_scale": 0.6, "rot": 0.0, "loop": None,
        "sub_size": None, "sub_fill": (255, 255, 255), "sub_box": True, "sub_box_fill": th["accent"],
        "sub_stroke_width": 0,
    }


def persistent_defaults(th):
    s = th["font_scale"]
    return {
        "role": "sans_bold", "size": int(30 * s), "fill": (255, 255, 255), "highlight_fill": th["highlight"],
        "stroke_width": 0, "stroke_fill": th["stroke"], "shadow": None, "box": True, "box_mode": "block",
        "box_fill": (0, 0, 0, 150), "box_radius": 14, "box_pad_x": 20, "box_pad_y": 0, "align": "center",
        "max_width": 860, "pos": "top", "anim_in": "fade", "anim_out": "cut", "in_dur": 0.4, "out_dur": 0.2,
        "line_gap": -0.12, "min_scale": 0.7, "rot": 0.0, "loop": None,
    }


def counter_defaults(th):
    d = title_defaults(th)
    d.update({"size": int(72 * th["font_scale"]), "anim_in": "pop", "fill": th["accent"],
              "stroke_width": 6, "stroke_fill": (255, 255, 255), "y": 760})
    return d


# ---------- Camera & World Compositing ----------
def cam_at(t):
    if t <= K[0][0]:
        return K[0][1:]
    if t >= K[-1][0]:
        return K[-1][1:]
    for i in range(len(K) - 1):
        t0, x0, y0, z0, r0 = K[i]
        t1, x1, y1, z1, r1 = K[i + 1]
        if t0 <= t <= t1:
            u = ease((t - t0) / max(1e-6, t1 - t0))
            z = math.exp(math.log(z0) * (1 - u) + math.log(z1) * u)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z, r0 + (r1 - r0) * u
    return K[-1][1:]


def cam_fx(t):
    """Camera with beat PUNCH zoom pulses and SHAKE applied."""
    cx, cy, z, r = cam_at(t)
    for p in PUNCH or []:
        tp, s = (p, 0.06) if isinstance(p, (int, float)) else (p[0], p[1])
        dt = t - tp
        if -0.04 <= dt <= 0.6:
            env = clamp((dt + 0.04) / 0.04) if dt < 0 else math.exp(-dt / 0.12)
            z *= 1.0 + s * env
    for sh in SHAKE or []:
        ts, dur, amp = sh
        if ts <= t <= ts + dur:
            k = 1.0 - (t - ts) / max(1e-6, dur)
            cx += amp * k * math.sin(t * 61.0) / max(0.5, z)
            cy += amp * k * math.cos(t * 53.0) / max(0.5, z)
    return cx, cy, z, r


def world_to_screen(wx, wy, cx, cy, zoom, rot):
    dx = (wx - cx) * zoom
    dy = (wy - cy) * zoom
    a = math.radians(-rot)
    ca, sa = math.cos(a), math.sin(a)
    return W * 0.5 + dx * ca - dy * sa, H * 0.5 + dx * sa + dy * ca


def build_background(theme_name=None):
    th = get_theme(theme_name)
    if BG_IMAGE_PATH and os.path.exists(BG_IMAGE_PATH):
        im = Image.open(BG_IMAGE_PATH).convert("RGB")
        im = Image.fromarray(_cover_fit_rgb(np.array(im), W, H))
        im = im.filter(ImageFilter.GaussianBlur(14))
        arr = np.array(im, dtype=np.float32)
        tint = np.array(th["bg_top"], dtype=np.float32)
        arr = arr * 0.45 + tint * 0.55
        return cv2.cvtColor(np.clip(arr, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    # Smooth vertical studio gradient + soft radial spotlight
    y = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    top = np.array(th["bg_top"], dtype=np.float32)[None, None, :]
    bot = np.array(th["bg_bot"], dtype=np.float32)[None, None, :]
    grad = top * (1.0 - y) + bot * y

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist2 = ((xx - W * 0.5) / (W * 0.65)) ** 2 + ((yy - H * 0.42) / (H * 0.45)) ** 2
    spot = np.exp(-dist2 * 1.6)[:, :, None]
    boost = 22.0 if th["dark"] else 16.0
    grad = np.clip(grad + spot * boost, 0, 255).astype(np.uint8)
    return cv2.cvtColor(grad, cv2.COLOR_RGB2BGR)


def blit_card(frame_bgr, cd, cx, cy, zoom, rot):
    img = cd["img"]
    ih, iw = img.shape[:2]
    scale = zoom / R
    sx, sy = world_to_screen(cd["cx"], cd["cy"], cx, cy, zoom, rot)
    ang = rot - cd.get("rot", 0.0)

    M = cv2.getRotationMatrix2D((iw * 0.5, ih * 0.5), ang, scale)
    M[0, 2] += sx - iw * 0.5
    M[1, 2] += sy - ih * 0.5

    warped = cv2.warpAffine(
        img, M, (W, H), flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0),
    )
    alpha = warped[:, :, 3:4].astype(np.float32) / 255.0
    if alpha.max() <= 0.001:
        return
    frame_bgr[:] = (frame_bgr.astype(np.float32) * (1.0 - alpha) + warped[:, :, :3].astype(np.float32) * alpha).astype(np.uint8)


# ---------- Picture FX: grade / whip / flash ----------
_VIGNETTE = {}


def _vignette_mask(strength):
    key = (W, H, round(strength, 3))
    if key not in _VIGNETTE:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        _VIGNETTE[key] = (1.0 - strength * np.clip(d, 0, 1) ** 2.2)[:, :, None].astype(np.float32)
    return _VIGNETTE[key]


def apply_grade(frame):
    g = GRADE
    if not g:
        return frame
    f = frame.astype(np.float32)
    c = float(g.get("contrast", 1.0))
    if abs(c - 1.0) > 1e-3:
        f = (f - 128.0) * c + 128.0
    b = float(g.get("brightness", 0.0))
    if b:
        f += b
    w = float(g.get("warmth", 0.0))  # +warm / -cool (BGR order)
    if w:
        f[:, :, 2] += w
        f[:, :, 0] -= w
    s = float(g.get("saturation", 1.0))
    if abs(s - 1.0) > 1e-3:
        gray = (f[:, :, 0] * 0.114 + f[:, :, 1] * 0.587 + f[:, :, 2] * 0.299)[:, :, None]
        f = gray + (f - gray) * s
    tint = g.get("tint")  # ("#RRGGBB", strength 0..0.3)
    if tint:
        col = np.array(rgb3(tint[0])[::-1], dtype=np.float32)
        f = f * (1.0 - tint[1]) + col * tint[1]
    v = float(g.get("vignette", 0.0))
    if v > 0:
        f *= _vignette_mask(v)
    return np.clip(f, 0, 255).astype(np.uint8)


def apply_whip(frame, t):
    for wp in WHIP or []:
        tc, dur = wp[0], (wp[1] if len(wp) > 1 else 0.24)
        dt = abs(t - tc)
        if dt < dur / 2:
            k = int(3 + (1.0 - dt / (dur / 2)) * 70)
            frame = cv2.blur(frame, (k, 1))
    return frame


def apply_flash(frame, t):
    for fl in FLASH or []:
        if isinstance(fl, (int, float)):
            tf, dur, col = fl, 0.18, (255, 255, 255)
        else:
            tf, dur = fl[0], fl[1] if len(fl) > 1 else 0.18
            col = rgb3(fl[2]) if len(fl) > 2 else (255, 255, 255)
        if tf <= t <= tf + dur:
            a = 0.85 * (1.0 - (t - tf) / dur)
            frame = (frame.astype(np.float32) * (1 - a) + np.array(col[::-1], dtype=np.float32) * a).astype(np.uint8)
    return frame


# ---------- Conversion UI Overlay Drawers (PIL RGBA) ----------
def _draw_pins(ov, t, cx, cy, zoom, rot, th):
    ps = PIN_STYLE or {}
    size = int(ps.get("size", 30) * th["font_scale"])
    acc = rgb3(ps.get("line"), th["accent"])
    pill_bg = rgba(ps.get("pill_bg"), 232, th["pill_bg"])
    pill_fg = rgba(ps.get("pill_fg"), 255, th["pill_fg"] + (255,))
    radius = int(ps.get("radius", 18))
    d = ImageDraw.Draw(ov)
    x0s, y0s, x1s, y1s = safe_rect()
    for t0, t1, wxy, (dx, dy), label in PINS:
        if not (t0 <= t <= t1):
            continue
        p = backout(clamp((t - t0) / 0.32))
        fade_out = clamp((t1 - t) / 0.22)
        a = int(255 * clamp(p, 0, 1) * fade_out)
        if a <= 2:
            continue
        sx, sy = world_to_screen(wxy[0], wxy[1], cx, cy, zoom, rot)
        ex, ey = clamp(sx + dx * p, 70, W - 180), clamp(sy + dy * p, 210, H - 440)
        d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=acc + (a,), outline=(255, 255, 255, a), width=4)
        d.line([(sx, sy), (ex, ey)], fill=acc + (a,), width=5)
        tw = text_w(label, "sans_bold", size)
        pw, ph = tw + 40, line_h(size) + 6
        bx0 = clamp(ex - pw * 0.5, x0s, x1s - pw)
        by0 = clamp(ey - ph * 0.5, y0s + 10, y1s - 40 - ph)
        d.rounded_rectangle([bx0, by0, bx0 + pw, by0 + ph], radius=radius,
                            fill=pill_bg[:3] + (int(pill_bg[3] * a / 255),), outline=acc + (a,), width=3)
        draw_text(ov, bx0 + 20, by0 + 3, label, "sans_bold", size, pill_fg, alpha=a / 255)


def _draw_social_proof(ov, t, th):
    if not SOCIAL_PROOF:
        return
    t0, t1, rating, sold = SOCIAL_PROOF
    if not (t0 <= t <= t1):
        return
    p = backout(clamp((t - t0) / 0.35))
    fade = clamp((t1 - t) / 0.25)
    a = clamp(p, 0, 1) * fade
    size = int(36 * th["font_scale"])
    star_w = int(size * 0.95)
    r_txt = f" {rating}"
    s_txt = f"  |  {sold}"
    tw = star_w + text_w(r_txt, "sans_bold", size) + text_w(s_txt, "sans_bold", size)
    pw, ph = tw + 56, line_h(size) + 10
    x0 = (W - pw) * 0.5 if ASPECT == "16:9" else clamp((920 - pw) * 0.5 + 30, 56, 910 - pw)
    y0 = 210 - int((1.0 - p) * 35)
    d = ImageDraw.Draw(ov)
    bg = (255, 255, 255, int(242 * a)) if not th["dark"] else (26, 32, 46, int(240 * a))
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=ph // 2, fill=bg, outline=th["accent"] + (int(255 * a),), width=4)
    star_col = (245, 158, 11, int(255 * a))
    d.polygon(_star_pts(x0 + 28 + star_w * 0.5, y0 + 5 + size * 0.78, size * 0.42), fill=star_col)
    xx = x0 + 28 + star_w
    xx += draw_text(ov, xx, y0 + 5, r_txt, "sans_bold", size, star_col[:3], alpha=a)
    draw_text(ov, xx, y0 + 5, s_txt, "sans_bold", size, th["text"], alpha=a)


def _draw_reviews(ov, t, th):
    s_auth = int(26 * th["font_scale"])
    s_msg = int(30 * th["font_scale"])
    base_y = 330 if ASPECT == "9:16" else 160
    max_w = 780 if ASPECT == "9:16" else 680
    d = ImageDraw.Draw(ov)
    for t0, t1, author, quote, slot in REVIEWS:
        if not (t0 <= t <= t1):
            continue
        p = backout(clamp((t - t0) / 0.32))
        fade = clamp((t1 - t) / 0.25)
        a = clamp(p, 0, 1) * fade
        x0 = 64 - int((1.0 - p) * 60)
        y0 = base_y + slot * 150
        bw, bh = max_w, 128
        bg = (255, 255, 255, int(240 * a)) if not th["dark"] else (32, 40, 56, int(238 * a))
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=24, fill=bg, outline=th["accent"] + (int(178 * a),), width=3)
        aw = draw_text(ov, x0 + 26, y0 + 8, author, "sans_bold", s_auth, th["accent"], alpha=a)
        for k in range(5):
            d.polygon(_star_pts(x0 + 26 + aw + 24 + k * 26, y0 + 8 + s_auth * 0.8, 11), fill=(245, 158, 11, int(255 * a)))
        q = f"“{quote}”"
        sz = s_msg
        while text_w(q, "sans_reg", sz) > bw - 52 and sz > 20:
            sz -= 1
        draw_text(ov, x0 + 26, y0 + 54, q, "sans_reg", sz, th["text"], alpha=a)


def _draw_price_badge(ov, t, th):
    if not PRICE_BADGE:
        return
    t0, t1 = PRICE_BADGE["t_start"], PRICE_BADGE["t_end"]
    if not (t0 <= t <= t1):
        return
    p = backout(clamp((t - t0) / 0.35))
    fade = clamp((t1 - t) / 0.25)
    a = clamp(p, 0, 1) * fade
    A = int(255 * a)
    fs = th["font_scale"]
    bw = 780 if ASPECT == "9:16" else 640
    bh = 210
    x0 = 64 if ASPECT == "9:16" else W - bw - 80
    y0 = (225 if ASPECT == "9:16" else 120) - int((1.0 - p) * 40)
    acc, sec = th["accent"], th["sec"]
    d = ImageDraw.Draw(ov)
    card_bg = (255, 255, 255, int(246 * a)) if not th["dark"] else (20, 26, 38, int(244 * a))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=28, fill=card_bg, outline=acc + (A,), width=5)

    disc = PRICE_BADGE.get("discount", "")
    if disc:
        s_disc = int(34 * fs)
        d.rounded_rectangle([x0 + bw - 175, y0 + 20, x0 + bw - 22, y0 + 82], radius=16, fill=acc + (A,))
        dw = text_w(disc, "sans_bold", s_disc)
        draw_text(ov, x0 + bw - 98.5 - dw / 2, y0 + 51 - line_h(s_disc) * 0.55, disc, "sans_bold", s_disc, (255, 255, 255), alpha=a)

    s_orig = int(36 * fs)
    orig_txt = f"ปกติ {PRICE_BADGE.get('orig', '')}"
    ow = draw_text(ov, x0 + 32, y0 + 14, orig_txt, "sans_reg", s_orig, th["muted"], alpha=a)
    sy_mid = y0 + 14 + s_orig * 0.86
    d.line([(x0 + 28, sy_mid), (x0 + 36 + ow, sy_mid)], fill=acc + (A,), width=4)

    s_promo = int(74 * fs)
    draw_text(ov, x0 + 30, y0 + 52, PRICE_BADGE.get("promo", ""), "sans_bold", s_promo, acc, alpha=a)

    tag = PRICE_BADGE.get("tag", "")
    if tag:
        s_tag = int(28 * fs)
        while text_w(tag, "sans_bold", s_tag) > bw - 24 - 340 - 20 and s_tag > 18:
            s_tag -= 1
        d.rounded_rectangle([x0 + 320, y0 + 114, x0 + bw - 24, y0 + 174], radius=14, fill=sec + (int(A * 0.92),))
        tag_fg = (255, 255, 255) if sec[0] + sec[1] < 360 else (20, 20, 24)
        draw_text(ov, x0 + 340, y0 + 144 - line_h(s_tag) * 0.55, tag, "sans_bold", s_tag, tag_fg, alpha=a)


def _draw_captions(ov, t, th):
    base = caption_defaults(th)
    base.update(CAPTION_STYLE or {})
    for cap in CAPTIONS:
        t0, t1, text = cap[0], cap[1], cap[2]
        if not (t0 <= t <= t1):
            continue
        hi = _as_list(cap[3] if len(cap) > 3 else None)
        extra = dict(cap[4]) if len(cap) > 4 and cap[4] else {}
        st = dict(base)
        st.update(extra)
        if st.get("karaoke"):
            words = [w for w in re.split(r"\s+", text) if w]
            if words:
                idx = min(len(words) - 1, int((t - t0) / max(1e-6, t1 - t0) * len(words)))
                hi = hi + [words[idx]]
        item = {"t0": t0, "t1": t1, "text": text, "highlight": hi}
        _draw_text_item(ov, t, item, st, "caption")


def _draw_titles(ov, t, th):
    base = title_defaults(th)
    base.update(TITLE_STYLE or {})
    for item in TITLES:
        res = _draw_text_item(ov, t, item, base, "title")
        if not res or not item.get("sub"):
            continue
        cx, cy, w, h, ast, st = res
        sub_st = dict(st)
        sub_st.update({
            "size": st.get("sub_size") or int(st["size"] * 0.42), "fill": st.get("sub_fill", (255, 255, 255)),
            "box": st.get("sub_box", True), "box_fill": st.get("sub_box_fill", th["accent"]),
            "stroke_width": st.get("sub_stroke_width", 0), "shadow": None, "rot": st.get("rot", 0.0),
            "box_pad_x": 24, "box_pad_y": 2, "box_radius": 16,
        })
        key = ("title_sub", item["sub"], _freeze(sub_st))
        blk = _cache_get(key, lambda: _build_block(item["sub"], [], sub_st))
        scy = cy + h / 2 + blk.height / 2 - 18
        _place(ov, blk, cx + ast["dx"], scy + ast["dy"], ast["alpha"], ast["scale"], float(sub_st.get("rot", 0.0)))


def _draw_persistent(ov, t, th):
    base = persistent_defaults(th)
    base.update(PERSISTENT_STYLE or {})
    for item in PERSISTENT_LAYERS:
        _draw_text_item(ov, t, item, base, "persistent")


def _draw_counters(ov, t, th):
    base = counter_defaults(th)
    for item in COUNTERS:
        _draw_text_item(ov, t, item, base, "counter")


# ---------- Stickers & PIP ----------
_GIF_CACHE = {}
_PIP_READERS = {}


def _load_gif_frames(path):
    if path not in _GIF_CACHE:
        im = Image.open(path)
        frames, durs = [], []
        try:
            while True:
                frames.append(im.convert("RGBA").copy())
                durs.append(max(20, im.info.get("duration", 80)) / 1000.0)
                im.seek(im.tell() + 1)
        except EOFError:
            pass
        _GIF_CACHE[path] = (frames, durs)
    return _GIF_CACHE[path]


def _sticker_image(item, th, t):
    kind = item.get("kind", "image")
    w = int(item.get("w", 200))
    if kind == "image":
        path = item.get("path")
        if not path or not os.path.exists(path):
            return None
        if path.lower().endswith(".gif"):
            frames, durs = _load_gif_frames(path)
            if not frames:
                return None
            total = sum(durs)
            lt = (t - item.get("t0", 0.0)) % max(1e-6, total)
            acc, idx = 0.0, 0
            for i, dd in enumerate(durs):
                acc += dd
                if lt < acc:
                    idx = i
                    break
            im = frames[idx]
            key = ("gif", path, idx, w)
        else:
            key = ("img", path, w)
            im = None
        def build(im=im):
            src = im if im is not None else Image.open(path).convert("RGBA")
            hh = max(1, int(w * src.height / max(1, src.width)))
            return src.resize((w, hh), Image.Resampling.LANCZOS)
        return _cache_get(key, build)

    def build_shape():
        img = Image.new("RGBA", (w + 40, w + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        c = (w + 40) / 2
        fill = rgba(item.get("fill"), 255, th["accent"] + (255,))
        outline = rgba(item.get("outline"), 255, (255, 255, 255, 255))
        if kind == "emoji":
            fp = resolve_font("emoji")
            try:
                fe = ImageFont.truetype(fp, max(16, int(w * 0.8))) if fp else None
                if fe:
                    d.text((c, c), item.get("text", "🔥"), font=fe, embedded_color=True, anchor="mm")
            except Exception:
                pass
        elif kind == "burst":
            n = int(item.get("points", 14))
            pts = _star_pts(c, c, w / 2, w / 2 * float(item.get("inner", 0.8)), n=n, rot=-90)
            d.polygon(pts, fill=fill, outline=outline, width=int(item.get("outline_width", 6)))
            txt = item.get("text", "")
            if txt:
                sz = int(item.get("size", w * 0.26))
                lines = txt.split("\n")
                while max(text_w(l, "sans_bold", sz) for l in lines) > w * 0.72 and sz > 14:
                    sz -= 2
                lh = line_h(sz)
                tot = lh * len(lines) - int(sz * 0.2) * (len(lines) - 1)
                for i, l in enumerate(lines):
                    lw = text_w(l, "sans_bold", sz)
                    draw_text(img, c - lw / 2, c - tot / 2 + i * (lh - int(sz * 0.2)) - sz * 0.08, l, "sans_bold", sz,
                              rgba(item.get("text_fill"), 255, (255, 255, 255, 255)),
                              int(item.get("stroke_width", 0)), rgba(item.get("stroke_fill"), 255, (0, 0, 0, 255)))
        elif kind == "arrow":
            col = fill
            L, T_ = w * 0.95, max(10, w * 0.14)
            y = c
            x0 = c - L / 2
            head = L * 0.36
            d.rectangle([x0, y - T_ / 2, x0 + L - head + 2, y + T_ / 2], fill=col)
            d.polygon([(x0 + L - head, y - T_ * 1.6), (x0 + L, y), (x0 + L - head, y + T_ * 1.6)], fill=col)
        elif kind == "circle":
            wd = int(item.get("width", 9))
            d.ellipse([20, 20, 20 + w, 20 + w], outline=rgba(item.get("fill"), 255, th["highlight"] + (255,)), width=wd)
        elif kind == "check":
            d.ellipse([20, 20, 20 + w, 20 + w], fill=fill)
            pts = [(c - w * 0.24, c + w * 0.01), (c - w * 0.06, c + w * 0.2), (c + w * 0.27, c - w * 0.18)]
            d.line(pts, fill=rgba(item.get("mark"), 255, (255, 255, 255, 255)), width=max(4, int(w * 0.11)), joint="curve")
        elif kind == "stars":
            n = int(item.get("count", 5))
            r = w / (2 * n) * 0.92
            col = rgba(item.get("fill"), 255, (245, 158, 11, 255))
            for k in range(n):
                d.polygon(_star_pts(20 + r + k * (w / n), c, r), fill=col)
        return img

    key = ("shape", kind, w, _freeze({k: v for k, v in item.items() if k not in ("t0", "t1", "x", "y", "anim_in", "anim_out", "loop", "rot")}))
    return _cache_get(key, build_shape)


def _draw_stickers(ov, t, th):
    for item in STICKERS:
        t0, t1 = item.get("t0", 0.0), item.get("t1", DUR + 1.0)
        if not (t0 <= t <= t1):
            continue
        im = _sticker_image(item, th, t)
        if im is None:
            continue
        ast = anim_state(t, t0, t1, item.get("anim_in", "pop"), item.get("anim_out", "fade"),
                         item.get("in_dur", 0.3), item.get("out_dur", 0.2))
        lf = _loop_fx(item.get("loop"), t, t0)
        cx = item.get("x", 760)
        cy = item.get("y", 520)
        if not item.get("ignore_safe"):
            cx, cy = _clamp_center(cx, cy, im.width * 0.8, im.height * 0.8)
        rot = float(item.get("rot", 0.0)) + lf.get("rot", 0.0)
        _place(ov, im, cx + ast["dx"] + lf.get("dx", 0.0), cy + ast["dy"] + lf.get("dy", 0.0),
               ast["alpha"] * lf.get("alpha", 1.0), ast["scale"] * lf.get("scale", 1.0), rot)


def _pip_frame(item, t):
    path = item.get("path")
    if not path or not os.path.exists(path):
        return None
    w = int(item.get("w", 360))
    if path.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        return _cache_get(("pip_img", path, w), lambda: Image.open(path).convert("RGBA").resize(
            (w, max(1, int(w * Image.open(path).height / max(1, Image.open(path).width)))), Image.Resampling.LANCZOS))
    rd = _PIP_READERS.get(path)
    if rd is None:
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            return None
        rd = {"cap": cap, "fps": cap.get(cv2.CAP_PROP_FPS) or 30.0, "n": int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 1),
              "last": -1, "frame": None}
        _PIP_READERS[path] = rd
    lt = t - item.get("t0", 0.0) + item.get("src_t0", 0.0)
    idx = int(lt * rd["fps"]) % max(1, rd["n"])
    if idx != rd["last"]:
        if idx != rd["last"] + 1:
            rd["cap"].set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = rd["cap"].read()
        if ok:
            rd["frame"], rd["last"] = fr, idx
    if rd["frame"] is None:
        return None
    fr = rd["frame"]
    hh = max(1, int(w * fr.shape[0] / max(1, fr.shape[1])))
    rgb_img = cv2.cvtColor(cv2.resize(fr, (w, hh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb_img).convert("RGBA")


def _draw_pip(ov, t, th):
    for item in PIP:
        t0, t1 = item.get("t0", 0.0), item.get("t1", DUR + 1.0)
        if not (t0 <= t <= t1):
            continue
        im = _pip_frame(item, t)
        if im is None:
            continue
        bd = int(item.get("border", 6))
        rad = int(item.get("radius", 24))
        out = Image.new("RGBA", (im.width + 2 * bd, im.height + 2 * bd), (0, 0, 0, 0))
        ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1], radius=rad + bd,
                                              fill=rgba(item.get("border_color"), 255, (255, 255, 255, 255)))
        out.paste(im, (bd, bd), _rounded_mask(im.width, im.height, rad))
        ast = anim_state(t, t0, t1, item.get("anim_in", "pop"), item.get("anim_out", "fade"), 0.3, 0.2)
        cx, cy = _clamp_center(item.get("x", 700), item.get("y", 520), out.width, out.height)
        _place(ov, out, cx + ast["dx"], cy + ast["dy"], ast["alpha"], ast["scale"], float(item.get("rot", 0.0)))


def _draw_cta(ov, t, th):
    if not CTA_OVERLAY:
        return
    t0, t1 = CTA_OVERLAY["t_start"], CTA_OVERLAY["t_end"]
    if not (t0 <= t <= t1):
        return
    p = backout(clamp((t - t0) / 0.35))
    fade = clamp((t1 - t) / 0.25)
    a = clamp(p, 0, 1) * fade
    bounce = int(math.sin((t - t0) * 8.0) * 10)
    bg = rgb3(CTA_OVERLAY.get("bg"), th["cta_bg"])
    fg = rgb3(CTA_OVERLAY.get("fg"), th["cta_fg"])
    x0 = 56
    y0 = (1355 if ASPECT == "9:16" else H - 180) + bounce
    bw = 790 if ASPECT == "9:16" else 760
    bh = 132
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=26, fill=bg + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=4)
    s_main = int(36 * th["font_scale"])
    s_sub = int(26 * th["font_scale"])
    main_txt = f"▼  {CTA_OVERLAY.get('text', '')}"
    while text_w(main_txt, "sans_bold", s_main) > bw - 50 and s_main > 22:
        s_main -= 1
    draw_text(ov, x0 + 30, y0 + 8, main_txt, "sans_bold", s_main, fg, alpha=a)
    if CTA_OVERLAY.get("sub"):
        draw_text(ov, x0 + 76, y0 + 68, CTA_OVERLAY["sub"], "sans_reg", s_sub, tuple(min(255, c + 20) for c in fg), alpha=a)


# ---------- Hook video ----------
_HOOK_READER = {"path": None, "cap": None, "fps": 30.0, "frames": 0, "dur": 0.0, "last_idx": -1, "last_frame": None}


def _cover_fit_rgb(arr, tw, th):
    sh, sw = arr.shape[:2]
    if sw == tw and sh == th:
        return arr
    scale = max(tw / max(1, sw), th / max(1, sh))
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    resized = cv2.resize(arr, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR)
    x0 = max(0, (nw - tw) // 2)
    y0 = max(0, (nh - th) // 2)
    return resized[y0:y0 + th, x0:x0 + tw].copy()


_cover_fit_bgr = _cover_fit_rgb  # same operation, channel-order agnostic


def _get_hook_video_frame(t):
    """Returns (hook_bgr, hook_end_sec) if HOOK_VIDEO_PATH is active at time t, else (None, 0.0)."""
    if not HOOK_VIDEO_PATH or not os.path.exists(HOOK_VIDEO_PATH):
        return None, 0.0

    hr = _HOOK_READER
    if hr["path"] != HOOK_VIDEO_PATH or hr["cap"] is None:
        if hr["cap"] is not None:
            hr["cap"].release()
        cap = cv2.VideoCapture(HOOK_VIDEO_PATH)
        if not cap.isOpened():
            return None, 0.0
        src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        src_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        src_dur = src_frames / max(1e-3, src_fps) if src_frames > 0 else 0.0
        hr.update({"path": HOOK_VIDEO_PATH, "cap": cap, "fps": src_fps, "frames": src_frames, "dur": src_dur, "last_idx": -1, "last_frame": None})

    hook_end = min(HOOK_VIDEO_DUR, hr["dur"]) if (HOOK_VIDEO_DUR is not None and hr["dur"] > 0) else hr["dur"]
    if hook_end <= 0.0 or t >= hook_end:
        return None, hook_end

    target_idx = int(clamp(t * hr["fps"], 0, max(0, hr["frames"] - 1)))
    if target_idx == hr["last_idx"] and hr["last_frame"] is not None:
        return hr["last_frame"], hook_end

    cap = hr["cap"]
    if target_idx != hr["last_idx"] + 1:
        cap.set(cv2.CAP_PROP_POS_FRAMES, target_idx)
    ok, raw = cap.read()
    if ok and raw is not None:
        fitted = _cover_fit_bgr(raw, W, H)
        hr["last_idx"] = target_idx
        hr["last_frame"] = fitted
        return fitted, hook_end
    return hr["last_frame"], hook_end


# ---------- Frame assembly ----------
def render_frame(t, bg_bgr):
    th = get_theme()
    cx, cy, zoom, rot = cam_fx(t)

    hook_fr, hook_end = _get_hook_video_frame(t)
    xf = max(0.0, min(HOOK_XFADE, hook_end * 0.5)) if hook_end > 0 else 0.0
    if hook_fr is not None and t < hook_end - xf:
        frame = hook_fr.copy()
    else:
        frame = bg_bgr.copy()
        for cd in CARDS:
            blit_card(frame, cd, cx, cy, zoom, rot)
        if hook_fr is not None and xf > 1e-6 and t < hook_end:
            mix = ease(clamp((t - (hook_end - xf)) / xf))
            frame = cv2.addWeighted(hook_fr, 1.0 - mix, frame, mix, 0.0)

    frame = apply_grade(frame)
    frame = apply_whip(frame, t)

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _draw_pip(ov, t, th)
    _draw_pins(ov, t, cx, cy, zoom, rot, th)
    _draw_social_proof(ov, t, th)
    _draw_reviews(ov, t, th)
    _draw_price_badge(ov, t, th)
    _draw_stickers(ov, t, th)
    _draw_counters(ov, t, th)
    _draw_titles(ov, t, th)
    _draw_captions(ov, t, th)
    _draw_persistent(ov, t, th)
    _draw_cta(ov, t, th)

    ov_bgra = cv2.cvtColor(np.array(ov), cv2.COLOR_RGBA2BGRA)
    alpha = ov_bgra[:, :, 3:4].astype(np.float32) / 255.0
    frame = (frame.astype(np.float32) * (1.0 - alpha) + ov_bgra[:, :, :3].astype(np.float32) * alpha).astype(np.uint8)
    return apply_flash(frame, t)


def render_cover(out_path):
    ensure_default_cards()
    th = get_theme()
    bg_bgr = build_background(THEME_NAME)
    frame = bg_bgr.copy()
    idx = COVER_CONFIG.get("hero_card_idx", 0)
    if 0 <= idx < len(CARDS):
        cd = CARDS[idx]
        blit_card(frame, cd, cd["cx"], cd["cy"] - 60, 1.02 if ASPECT == "9:16" else 0.9, 0.0)
    frame = apply_grade(frame)

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    acc = th["accent"]
    fs = th["font_scale"]
    cs = COVER_CONFIG.get("style") or {}

    hl = COVER_CONFIG.get("headline", "")
    sub = COVER_CONFIG.get("subheadline", "")
    if hl:
        st = title_defaults(th)
        st.update({"size": int(68 * fs), "fill": th["text"], "stroke_width": 0, "shadow": None})
        st.update(cs)
        blk = _build_block(hl, _as_list(COVER_CONFIG.get("highlight")), st)
        _place(ov, blk, W / 2, 190 + blk.height / 2)
    if sub:
        s_sub = int(36 * fs)
        while text_w(sub, "sans_reg", s_sub) > W - 140 and s_sub > 20:
            s_sub -= 1
        sw_ = text_w(sub, "sans_reg", s_sub)
        draw_text(ov, (W - sw_) / 2, 300, sub, "sans_reg", s_sub, th["muted"])

    badge = COVER_CONFIG.get("badge", "")
    if badge:
        s_b = int(34 * fs)
        bw_ = text_w(badge, "sans_bold", s_b)
        pw = bw_ + 60
        d.rounded_rectangle([(W - pw) * 0.5, 1340, (W + pw) * 0.5, 1418], radius=38, fill=th["pill_bg"])
        draw_text(ov, (W - bw_) * 0.5, 1379 - line_h(s_b) * 0.55, badge, "sans_bold", s_b, th["highlight"])

    price = COVER_CONFIG.get("price", "")
    if price:
        s_p = int(82 * fs)
        orig = COVER_CONFIG.get("orig", "")
        txt = f"{orig} → {price}" if orig else price
        tw_ = text_w(txt, "sans_bold", s_p)
        pw = tw_ + 84
        d.rounded_rectangle([(W - pw) * 0.5, 1445, (W + pw) * 0.5, 1570], radius=30, fill=acc + (255,))
        draw_text(ov, (W - tw_) * 0.5, 1507 - line_h(s_p) * 0.55, txt, "sans_bold", s_p, (255, 255, 255))

    for item in COVER_CONFIG.get("stickers", []) or []:
        im = _sticker_image(item, th, 0.0)
        if im is not None:
            _place(ov, im, item.get("x", 800), item.get("y", 640), 1.0, 1.0, float(item.get("rot", 0.0)))

    ov_bgra = cv2.cvtColor(np.array(ov), cv2.COLOR_RGBA2BGRA)
    alpha = ov_bgra[:, :, 3:4].astype(np.float32) / 255.0
    frame = (frame.astype(np.float32) * (1.0 - alpha) + ov_bgra[:, :, :3].astype(np.float32) * alpha).astype(np.uint8)
    cv2.imwrite(out_path, frame)
    print(f"Wrote cover {out_path} ({W}x{H})")


def draw_safe_zone_guides(frame):
    """Debug overlay (QC): red = platform UI zones, green = Active Safe Canvas."""
    x0, y0, x1, y1 = safe_rect()
    g = frame.copy()
    cv2.rectangle(g, (x0, y0), (x1, y1), (0, 220, 0), 3)
    over = frame.copy()
    cv2.rectangle(over, (0, y1), (W, H), (0, 0, 255), -1)
    cv2.rectangle(over, (x1, 0), (W, H), (0, 0, 255), -1)
    return cv2.addWeighted(over, 0.18, g, 0.82, 0)


def main():
    ensure_default_cards()
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    bg_bgr = build_background(THEME_NAME)

    if mode == "cover":
        out = sys.argv[2] if len(sys.argv) > 2 else "cover_9x16.png"
        render_cover(out)
        return

    if mode in ("stills", "stills_guides"):
        ts_arg = sys.argv[2] if len(sys.argv) > 2 else "1.0,4.0,7.0,9.5,10.5,11.5"
        times = [float(x.strip()) for x in ts_arg.split(",") if x.strip()]
        out_grid = sys.argv[3] if len(sys.argv) > 3 else "stills_grid.jpg"
        frames = []
        for ts in times:
            fr = render_frame(ts, bg_bgr)
            if mode == "stills_guides":
                fr = draw_safe_zone_guides(fr)
            cv2.putText(fr, f"t={ts:.2f}s", (28, 72), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 200, 255), 4)
            frames.append(fr)
        cols = min(3, max(1, len(frames)))
        rows = math.ceil(len(frames) / cols)
        tw, th = (450, 800) if ASPECT == "9:16" else (640, 360)
        grid = np.zeros((rows * th, cols * tw, 3), dtype=np.uint8)
        for i, fr in enumerate(frames):
            r, c = divmod(i, cols)
            grid[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = cv2.resize(fr, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.imwrite(out_grid, grid, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(f"Wrote {out_grid} ({len(frames)} stills)")
        return

    if mode == "frame":
        ts = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
        out = sys.argv[3] if len(sys.argv) > 3 else f"frame_{ts:.2f}.png"
        cv2.imwrite(out, render_frame(ts, bg_bgr))
        print(f"Wrote {out}")
        return

    if mode == "full":
        f0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        f1 = int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
        out_mp4 = sys.argv[4] if len(sys.argv) > 4 else "raw_video.mp4"
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        vw = cv2.VideoWriter(out_mp4, fourcc, FPS, (W, H))
        for fi in range(f0, f1):
            vw.write(render_frame(fi / FPS, bg_bgr))
        vw.release()
        print(f"Wrote {out_mp4} ({f1 - f0} frames @ {FPS}fps)")
        return

    print(f"Unknown mode: {mode}. Use 'stills', 'stills_guides', 'frame', 'cover', or 'full'.", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
