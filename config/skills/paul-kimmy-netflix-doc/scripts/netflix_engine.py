"""Paul Kimmy — Netflix-Style Documentary Engine (1080p @ 30fps).
Supports bilingual Thai & English typography, 2.39:1 letterbox, chapter cards,
glassmorphic lower thirds, chat pop-ups, redacted docs, and precision anchors.
"""
import math
import os
import subprocess
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ASPECT = "16:9"  # "16:9" (1920x1080) or "9:16" (1080x1920)
W, H = (1920, 1080) if ASPECT == "16:9" else (1080, 1920)
FPS = 30
WW, WH = 5000, 4100
R = 2.0  # card pixels per world unit


def set_aspect(aspect):
    global ASPECT, W, H
    ASPECT = aspect
    W, H = (1920, 1080) if aspect == "16:9" else (1080, 1920)

THEMES = {
    "crime":   {"bg": (18, 15, 13), "accent": (229, 9, 20),   "sec": (56, 189, 248)},
    "scandal": {"bg": (20, 18, 16), "accent": (245, 158, 11), "sec": (229, 9, 20)},
    "news":    {"bg": (22, 18, 15), "accent": (229, 9, 20),   "sec": (56, 189, 248)},
    "history": {"bg": (20, 22, 26), "accent": (212, 175, 55), "sec": (229, 9, 20)},
    "scam":    {"bg": (18, 15, 13), "accent": (229, 9, 20),   "sec": (56, 189, 248)},
}

# ---------- Cross-Platform Font Resolver (TH + EN) ----------
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_ASSETS_FONTS = os.path.join(os.path.dirname(_SCRIPT_DIR), "assets", "fonts")

_FONT_CANDIDATES = {
    "sans_bold": [
        os.path.join(_ASSETS_FONTS, "Kanit-Bold.ttf"),
        os.path.join(_ASSETS_FONTS, "SansBold.ttf"),
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Thonburi.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansThai-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ],
    "sans_reg": [
        os.path.join(_ASSETS_FONTS, "Kanit-Regular.ttf"),
        os.path.join(_ASSETS_FONTS, "SansRegular.ttf"),
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Thonburi.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ],
    "mono_bold": [
        os.path.join(_ASSETS_FONTS, "MonoBold.ttf"),
        "/System/Library/Fonts/Supplemental/Ayuthaya.ttf",
        "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
    ],
    "serif_bold": [
        os.path.join(_ASSETS_FONTS, "SerifBold.ttf"),
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerifThai-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    ],
}
_FONT_PATH_CACHE = {}


def resolve_font(role="sans_bold"):
    if role in _FONT_PATH_CACHE:
        return _FONT_PATH_CACHE[role]
    for path in _FONT_CANDIDATES.get(role, []):
        if os.path.exists(path):
            _FONT_PATH_CACHE[role] = path
            return path
    _FONT_PATH_CACHE[role] = None
    return None


def font(role_or_path, size):
    p = role_or_path if os.path.exists(str(role_or_path)) else resolve_font(role_or_path)
    if p:
        return ImageFont.truetype(p, max(8, int(size)))
    return ImageFont.load_default()


# ---------- Math & Easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ss(x):
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def ease(x):
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def backout(x, s=1.5):
    x = clamp(x) - 1.0
    return 1.0 + (s + 1.0) * x ** 3 + s * x ** 2


# ---------- Precision Geometry Helpers ----------
def card_anchor(cd, u, v):
    """Exact rotated world (x, y) on card `cd` for normalized u, v in [-0.5, +0.5]."""
    dx = u * cd["ww"]
    dy = v * cd["wh"]
    a = math.radians(cd["rot"])
    ca, sa = math.cos(a), math.sin(a)
    return (cd["cx"] + dx * ca - dy * sa, cd["cy"] + dx * sa + dy * ca)


def _local_to_world(cd, px, py):
    dx = (px - cd["pad"] - cd["bw"] * 0.5) / R
    dy = (py - cd["pad"] - cd["bh"] * 0.5) / R
    a = math.radians(cd["rot"])
    ca, sa = math.cos(a), math.sin(a)
    return (cd["cx"] + dx * ca - dy * sa, cd["cy"] + dx * sa + dy * ca)


def text_highlight_world(cd, meta, line_idx, y_pad=4):
    """World start/end points (A, B) for highlighting line_idx on a tracked doc."""
    x0, y0, x1, y1 = meta["lines"][line_idx]
    ym = (y0 + y1) * 0.5 + y_pad * R * 0.2
    return _local_to_world(cd, x0, ym), _local_to_world(cd, x1, ym)


def text_circle_world(cd, meta, line_idx, pad_x=26, pad_y=18):
    """World (cx, cy, rx, ry) framing line_idx on a tracked doc."""
    x0, y0, x1, y1 = meta["lines"][line_idx]
    cx, cy = _local_to_world(cd, (x0 + x1) * 0.5, (y0 + y1) * 0.5)
    rx = (x1 - x0) * 0.5 / R + pad_x
    ry = (y1 - y0) * 0.5 / R + pad_y
    return cx, cy, rx, ry


# ---------- Card & Document Builders ----------
def _wrap_card(pil_img, ww):
    pad = 40
    bw, bh = pil_img.size
    out = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([pad + 8, pad + 14, pad + bw + 8, pad + bh + 14], fill=(0, 0, 0, 175))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    out.alpha_composite(sh)
    out.alpha_composite(pil_img, (pad, pad))
    return {"img": cv2.cvtColor(np.array(out), cv2.COLOR_RGBA2BGRA), "bw": bw, "bh": bh, "pad": pad,
            "ww": ww, "wh": ww * (bh / bw)}


def make_photo_card(path, ww, caption=None):
    if path and os.path.exists(path):
        im = Image.open(path).convert("RGB")
    else:
        im = Image.new("RGB", (960, 640), (28, 32, 40))
        d = ImageDraw.Draw(im)
        d.rectangle([20, 20, 940, 620], outline=(60, 68, 82), width=3)
        d.text((60, 290), "EVIDENCE ARCHIVE", font=font("mono_bold", 38), fill=(150, 160, 175))
    tw = int(ww * R)
    th = int(tw * im.height / im.width)
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    b = 14
    card = Image.new("RGBA", (tw + 2 * b, th + 2 * b + (56 if caption else 0)), (24, 27, 34, 255))
    card.paste(im, (b, b))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, card.width - 1, card.height - 1], outline=(58, 65, 78, 255), width=3)
    if caption:
        d.text((b + 8, th + b + 10), caption, font=font("sans_bold", 26), fill=(215, 220, 230, 255))
    return _wrap_card(card, ww)


def make_doc_tracked(lines, ww, header="CONFIDENTIAL FILE", dark=True):
    """Creates a tracked document card where every line's pixel bbox is recorded.
    `lines` is a list of (text, font_role, size, is_redacted).
    """
    tw = int(ww * R)
    pad_x = int(42 * R)
    y = int(42 * R)
    bg_col = (22, 25, 32, 255) if dark else (234, 229, 218, 255)
    fg_col = (232, 236, 244, 255) if dark else (30, 30, 32, 255)
    hdr_col = (229, 9, 20, 255) if dark else (180, 35, 30, 255)

    # Measure height first
    boxes = []
    cur_y = y + int(46 * R)
    for item in lines:
        txt, role, sz = item[0], item[1], item[2]
        f = font(role, sz * R)
        bb = f.getbbox(txt)
        lh = max(int(sz * R * 1.45), (bb[3] - bb[1]) + int(14 * R))
        boxes.append((pad_x, cur_y, pad_x + (bb[2] - bb[0]), cur_y + (bb[3] - bb[1]) + int(6 * R)))
        cur_y += lh
    th = cur_y + int(36 * R)

    card = Image.new("RGBA", (tw, th), bg_col)
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, tw - 1, th - 1], outline=(58, 66, 80, 255) if dark else (180, 172, 158, 255), width=3)
    d.text((pad_x, int(20 * R)), header, font=font("sans_bold", 16 * R), fill=hdr_col)
    d.line([(pad_x, int(48 * R)), (tw - pad_x, int(48 * R))], fill=(58, 66, 80, 255), width=2)

    for idx, item in enumerate(lines):
        txt, role, sz = item[0], item[1], item[2]
        redacted = item[3] if len(item) > 3 else False
        f = font(role, sz * R)
        x0, y0, x1, y1 = boxes[idx]
        d.text((x0, y0), txt, font=f, fill=fg_col)
        if redacted:
            d.rectangle([x0 - 4, y0 - 2, x1 + 6, y1 + 2], fill=(8, 8, 10, 245))
    wrapped = _wrap_card(card, ww)
    # Shift bboxes by shadow pad
    p = wrapped["pad"]
    meta = {"lines": [(x0 + p, y0 + p, x1 + p, y1 + p) for (x0, y0, x1, y1) in boxes]}
    return wrapped, meta


# ---------- World & Camera ----------
# Edit per video: THEME_NAME, BG_STYLE, BG_MAP_PATH, DUR, K, LETTERBOX, CHAPTERS, LOWER_THIRDS, CHATS, LINES, ELLS
THEME_NAME = "crime"
BG_STYLE = "scene"  # "scene" (colored cinematic dark photo) | "map" | "spotlight" | "grid"
BG_MAP_PATH = None  # Set to story_bg.jpg or map.jpg in Stage 4!
DUR = 12.0
K = [
    (0.0, 2350, 2050, 0.95, 0.0),
    (4.0, 2350, 2050, 1.05, -0.5),
    (5.5, 3050, 1960, 1.25, 1.0),
    (12.0, 3120, 1970, 1.32, 0.6),
]
LETTERBOX = [(0.0, 4.2)]
CHAPTERS = [(4.2, 1.8, "CHAPTER 01", "THE DIGITAL TRAIL")]
LOWER_THIRDS = [(1.0, 3.0, "PAUL KIMMY", "INVESTIGATIVE DOCUMENTARY")]
CHATS = []
LINES = []
ELLS = []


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


def world_M(cx, cy, zoom, rot):
    a = math.radians(-rot)
    ca, sa = math.cos(a) * zoom, math.sin(a) * zoom
    tx = W * 0.5 - (ca * cx - sa * cy)
    ty = H * 0.5 - (sa * cx + ca * cy)
    return np.array([[ca, -sa, tx], [sa, ca, ty]], dtype=np.float32)


def w2s(M, x, y):
    return (float(M[0, 0] * x + M[0, 1] * y + M[0, 2]), float(M[1, 0] * x + M[1, 1] * y + M[1, 2]))


def build_bg(theme, style=None, map_path=None):
    style = style or BG_STYLE
    map_path = map_path or BG_MAP_PATH
    rng = np.random.default_rng(7)
    base = np.array(theme["bg"], np.float32)
    bg = np.zeros((WH, WW, 3), np.float32) + base

    # Organic cloud/mottled cinema texture (gives depth like real film/board)
    cloud = cv2.resize(rng.random((WH // 45, WW // 45)).astype(np.float32), (WW, WH), interpolation=cv2.INTER_CUBIC)
    bg += (cloud[..., None] - 0.5) * 22.0

    # Radial studio spotlight
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    dist = ((xx - WW * 0.5) / (WW * 0.45)) ** 2 + ((yy - WH * 0.5) / (WH * 0.45)) ** 2
    glow = np.exp(-dist * 1.2) * 24.0
    bg += glow[:, :, None]

    # Rich feathered center layer (colored cinematic scene, real map, or procedural duotone)
    if style == "scene" and map_path and os.path.exists(map_path):
        sc = cv2.imread(map_path).astype(np.float32)
        sc = cv2.resize(sc, (WW, WH), interpolation=cv2.INTER_CUBIC)
        sc = cv2.GaussianBlur(sc, (0, 0), 6.0)
        # Cinematic dark grade: preserve real scene colors at ~42% brightness + vignette
        sc = sc * 0.42 + base * 0.25
        dist_bg = np.clip(1.0 - dist * 0.75, 0.25, 1.0)[..., None]
        bg = sc * dist_bg
        return np.clip(bg, 0, 255).astype(np.uint8)
    elif map_path and os.path.exists(map_path):
        m = cv2.cvtColor(cv2.imread(map_path), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        m = cv2.resize(m, (2200, 1650), interpolation=cv2.INTER_CUBIC)
        m = cv2.GaussianBlur(m, (0, 0), 1.2)
    else:
        my, mx = np.mgrid[0:1650, 0:2200].astype(np.float32)
        if style == "map":
            val = (np.sin(mx * 0.0055) * np.cos(my * 0.0065)
                   + 0.5 * np.sin((mx + my) * 0.008)
                   + 0.3 * np.cos((mx - my) * 0.012))
            m = np.clip((val + 1.4) / 2.8, 0.0, 1.0)
            # Add crisp contour lines & coordinate ticks
            contours = (np.abs((val * 4.5) - np.round(val * 4.5)) < 0.07).astype(np.float32)
            m = np.clip(m * 0.55 + contours * 0.45, 0.0, 1.0)
        elif style == "grid":
            # Forensic radar + city block grid
            r = np.hypot(mx - 1100, my - 825)
            rings = (np.abs((r / 160.0) - np.round(r / 160.0)) < 0.035).astype(np.float32)
            gx = ((mx % 140) < 2).astype(np.float32)
            gy = ((my % 140) < 2).astype(np.float32)
            m = np.clip(0.25 + rings * 0.55 + np.maximum(gx, gy) * 0.35, 0.0, 1.0)
        else:
            # Netflix editorial / architectural light streaks
            streaks = 0.5 + 0.5 * np.sin(mx * 0.003 + my * 0.002)
            diag = (np.abs(((mx * 0.6 + my) % 240) - 120) < 2).astype(np.float32)
            m = np.clip(streaks * 0.5 + diag * 0.35, 0.0, 1.0)

    # Duotone tint scaled to theme
    dark = base * 0.85
    light = np.array([min(255, base[0] + 68), min(255, base[1] + 74), min(255, base[2] + 82)], np.float32)
    tint = dark + (light - dark) * m[..., None]

    x0, y0 = (WW - 2200) // 2, (WH - 1650) // 2
    fy = np.minimum(np.arange(1650), np.arange(1650)[::-1]) / 320.0
    fx = np.minimum(np.arange(2200), np.arange(2200)[::-1]) / 320.0
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0.0, 1.0)[..., None] * 0.78
    reg = bg[y0:y0 + 1650, x0:x0 + 2200]
    bg[y0:y0 + 1650, x0:x0 + 2200] = reg * (1.0 - f) + tint * f

    # Faint world grid
    for g in range(0, WW, 250):
        bg[:, g:g + 2] += 6
    for g in range(0, WH, 250):
        bg[g:g + 2, :] += 6
    return np.clip(bg, 0, 255).astype(np.uint8)


def build_scene():
    cards = []

    def add(cd, cx, cy, rot=0.0, appear_t=0.0):
        cd.update({"cx": cx, "cy": cy, "rot": rot, "appear_t": appear_t})
        cards.append(cd)
        return cd

    c1 = add(make_photo_card(None, 760, "CASE FILE #001"), 2300, 2050, -2.5, 0.0)
    doc, meta = make_doc_tracked([
        ("SUBJECT: UNKNOWN INSIDER", "mono_bold", 22, False),
        ("TIMESTAMP: 02:14 UTC", "mono_bold", 20, False),
        ("TRANSFER: $4.2M CONFIRMED", "sans_bold", 24, False),
    ], 680, header="CLASSIFIED MEMO")
    c2 = add(doc, 3220, 1960, 2.2, 4.5)
    LINES.append((card_anchor(c1, 0.46, 0.0), card_anchor(c2, -0.46, 0.0), 5.6, 0.5))
    ELLS.append((*text_circle_world(c2, meta, 2), 6.4, 0.45))
    return cards


def composite_card(frame, cd, M, t):
    if t < cd["appear_t"]:
        return
    al = ss((t - cd["appear_t"]) / 0.25)
    img = cd["img"]
    h, w = img.shape[:2]
    sx = (cd["ww"] + 2 * cd["pad"] / R) / w
    sy = (cd["wh"] + 2 * cd["pad"] / R) / h
    a = math.radians(cd["rot"])
    ca, sa = math.cos(a), math.sin(a)
    Mc = np.array([
        [ca * sx, -sa * sy, cd["cx"] - (ca * sx * w * 0.5 - sa * sy * h * 0.5)],
        [sa * sx,  ca * sy, cd["cy"] - (sa * sx * w * 0.5 + ca * sy * h * 0.5)],
    ], dtype=np.float32)
    Mtot = M @ np.vstack([Mc, [0, 0, 1]])
    warped = cv2.warpAffine(img, Mtot[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    alpha = (warped[:, :, 3:4].astype(np.float32) / 255.0) * al
    frame[:] = np.clip(frame * (1.0 - alpha) + warped[:, :, :3] * alpha, 0, 255).astype(np.uint8)


def draw_overlays(frame, M, t, theme):
    # Lines & Circles in screen space
    for (p0, p1, t0, dur) in LINES:
        if t < t0:
            continue
        u = ss((t - t0) / max(1e-4, dur))
        a = w2s(M, *p0)
        b = w2s(M, *p1)
        cur = (int(a[0] + (b[0] - a[0]) * u), int(a[1] + (b[1] - a[1]) * u))
        acc_bgr = (theme["accent"][2], theme["accent"][1], theme["accent"][0])
        cv2.line(frame, (int(a[0]), int(a[1])), cur, acc_bgr, 3, cv2.LINE_AA)

    for (cx, cy, rx, ry, t0, dur) in ELLS:
        if t < t0:
            continue
        u = ss((t - t0) / max(1e-4, dur))
        sc = w2s(M, cx, cy)
        z = math.hypot(M[0, 0], M[0, 1])
        acc_bgr = (theme["accent"][2], theme["accent"][1], theme["accent"][0])
        cv2.ellipse(frame, (int(sc[0]), int(sc[1])), (max(4, int(rx * z)), max(4, int(ry * z))),
                    0, 0, int(360 * u), acc_bgr, 4, cv2.LINE_AA)

    # PIL Overlays: Lower Thirds, Chapter Cards, Letterbox
    pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    for (t0, dur, name, sub) in LOWER_THIRDS:
        if t0 <= t <= t0 + dur:
            k_in = ss((t - t0) / 0.35)
            k_out = ss((t0 + dur - t) / 0.35)
            k = min(k_in, k_out)
            x_off = int(-420 * (1.0 - k))
            margin_x = 56 if ASPECT == "9:16" else 84
            bw = min(560, W - margin_x * 2)
            by = H - (340 if ASPECT == "9:16" else 260)
            bx, bh = margin_x + x_off, 96
            d.rectangle([bx, by, bx + bw, by + bh], fill=(15, 18, 24, int(215 * k)))
            d.rectangle([bx, by, bx + 6, by + bh], fill=(*theme["accent"], int(255 * k)))
            d.text((bx + 24, by + 14), name, font=font("sans_bold", 32 if ASPECT == "16:9" else 28), fill=(244, 246, 250, int(255 * k)))
            d.text((bx + 24, by + 54), sub, font=font("sans_reg", 20 if ASPECT == "16:9" else 18), fill=(*theme["sec"], int(230 * k)))

    for (t0, dur, lbl, title) in CHAPTERS:
        if t0 <= t <= t0 + dur:
            k = min(ss((t - t0) / 0.35), ss((t0 + dur - t) / 0.35))
            d.rectangle([0, 0, W, H], fill=(8, 10, 13, int(242 * k)))
            f_lbl = font("sans_bold", 28 if ASPECT == "16:9" else 24)
            f_ttl = font("sans_bold", 64 if ASPECT == "16:9" else 46)
            lw = f_lbl.getbbox(lbl)[2]
            tw = f_ttl.getbbox(title)[2]
            d.text(((W - lw) // 2, H // 2 - 75), lbl, font=f_lbl, fill=(*theme["accent"], int(255 * k)))
            d.text(((W - tw) // 2, H // 2 - 20), title, font=f_ttl, fill=(245, 247, 250, int(255 * k)))
            rw = int((280 if ASPECT == "16:9" else 200) * k)
            d.line([(W // 2 - rw, H // 2 + 68), (W // 2 + rw, H // 2 + 68)], fill=(200, 205, 215, int(180 * k)), width=2)

    # Letterbox 2.39:1 (landscape 16:9 only)
    if ASPECT == "16:9":
        lb_k = 0.0
        for (a, b) in LETTERBOX:
            if a <= t <= b:
                lb_k = max(lb_k, min(ss((t - a) / 0.3), ss((b - t) / 0.3)))
        if lb_k > 0.01:
            bar_h = int(138 * lb_k)
            d.rectangle([0, 0, W, bar_h], fill=(0, 0, 0, 255))
            d.rectangle([0, H - bar_h, W, H], fill=(0, 0, 0, 255))

    pil.alpha_composite(ov)
    return cv2.cvtColor(np.array(pil.convert("RGB")), cv2.COLOR_RGB2BGR)


def render_frame(fi, bg, cards, theme):
    t = fi / FPS
    cx, cy, zoom, rot = cam_at(t)
    M = world_M(cx, cy, zoom, rot)
    frame = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    for cd in cards:
        composite_card(frame, cd, M, t)
    frame = draw_overlays(frame, M, t, theme)
    return frame


def main():
    theme = THEMES[THEME_NAME]
    bg = build_bg(theme)
    cards = build_scene()
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"

    if mode == "stills":
        ts = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1.5,5.0,7.5,10.0").split(",")]
        frames = [render_frame(int(round(t * FPS)), bg, cards, theme) for t in ts]
        # Write contact sheet grid
        cols = min(4 if ASPECT == "9:16" else 2, len(frames))
        rows = math.ceil(len(frames) / cols)
        tw, th = (360, 640) if ASPECT == "9:16" else (640, 360)
        grid = np.zeros((rows * th, cols * tw, 3), np.uint8)
        for idx, fr in enumerate(frames):
            r, c = divmod(idx, cols)
            sm = cv2.resize(fr, (tw, th))
            cv2.putText(sm, f"t={ts[idx]:.2f}s", (16, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            grid[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = sm
        cv2.imwrite("stills_grid.jpg", grid)
        print(f"Wrote stills_grid.jpg ({len(frames)} frames)")
    elif mode == "full":
        s_fi = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        e_fi = int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
        out = sys.argv[4] if len(sys.argv) > 4 else "board.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "18", "-pix_fmt", "yuv420p", out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for fi in range(s_fi, e_fi):
            p.stdin.write(render_frame(fi, bg, cards, theme).tobytes())
        p.stdin.close()
        p.wait()
        print(f"Wrote {out} ({e_fi - s_fi} frames)")


if __name__ == "__main__":
    main()
