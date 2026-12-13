#!/usr/bin/env python3
"""
Zero-Touch Read-Only Style & Theme Catalog for All Video & Image Skills.

Scans installed themes, HyperFrames templates, Thai Google Fonts / Text Style Presets,
and Companion Visual Skills LIVE from disk — without modifying any existing skill's DNA.

Usage:
  python style_registry.py list --media all --format menu
  python style_registry.py list --media video --category tech_review --format menu
  python style_registry.py list --format json
  python style_registry.py resolve bright_minimal_prompt
  python style_registry.py preview
  python style_registry.py register --file ./my_style.json --name my_style --media image --category thumbnail
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
VPT_DIR = SCRIPT_DIR.parent
SKILLS_ROOT = VPT_DIR.parent
CONFIG_ROOT = SKILLS_ROOT.parent
DATA_DIR = VPT_DIR / "data"
CENTRAL_THEMES_DIR = VPT_DIR / "themes"
FONTS_JSON = DATA_DIR / "thai_google_fonts.json"
PREVIEW_OUT_DEFAULT = DATA_DIR / "themes_preview.png"

# Ensure shared HarfBuzz Thai renderer is importable (NEVER use raw PIL ImageDraw.text for Thai!)
SHARED_DIR = CONFIG_ROOT / "shared"
for _p in (str(SCRIPT_DIR), str(SHARED_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# Built-in video-pro-toolkit themes (read-only mirror of hf_render.py defaults for discovery)
BUILTIN_THEMES: List[Dict[str, Any]] = [
    {
        "id": "netflix",
        "display_name": "Netflix Investigative Dark",
        "media_type": "video",
        "category": "documentary",
        "source_skill": "paul-kimmy-netflix-doc",
        "description_th": "โทนสารคดี Netflix ดำออบซิเดียน แดงคริมสัน การ์ดกระจกฝ้า",
        "colors": {"bg": "#0B0C10", "bg_alt": "#14161F", "card_bg": "#12141C", "accent": "#E50914", "accent_2": "#F59E0B", "ink": "#F8FAFC", "ink_muted": "#94A3B8"},
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "signature_templates": ["title_card", "lower_third", "callout_card"],
        "builtin": True,
    },
    {
        "id": "marvel",
        "display_name": "Marvel Blockbuster Metallic",
        "media_type": "video",
        "category": "epic_trailer",
        "source_skill": "ww-marvel-epic",
        "description_th": "โทนเทรลเลอร์มาร์เวล ดำลึก เขียวมรกต-ทองเมทัลลิก",
        "colors": {"bg": "#07090F", "bg_alt": "#0D1321", "card_bg": "#0A121C", "accent": "#10B981", "accent_2": "#F59E0B", "ink": "#F8FAFC", "ink_muted": "#CBD5E1"},
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "signature_templates": ["title_card", "callout_card"],
        "builtin": True,
    },
    {
        "id": "shopee",
        "display_name": "Shopee Affiliate Pop",
        "media_type": "both",
        "category": "ecommerce",
        "source_skill": "shopee-affiliate-video",
        "description_th": "โทนขายของ Shopee ส้มสด-เหลืองทอง การ์ดขาวเด่นอ่านง่าย",
        "colors": {"bg": "#1A0A04", "bg_alt": "#2B1106", "card_bg": "#FFFFFF", "accent": "#EE4D2D", "accent_2": "#FACC15", "ink": "#1E293B", "ink_muted": "#64748B"},
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "signature_templates": ["callout_card", "karaoke_subs"],
        "builtin": True,
    },
    {
        "id": "cyber_indigo",
        "display_name": "Cyber Indigo Tech Tutorial",
        "media_type": "both",
        "category": "tech_tutorial",
        "source_skill": "github-skill-tutorial-video",
        "description_th": "โทนสอนใช้เครื่องมือ/โค้ด น้ำเงินอินดิโก้-ฟ้าไซอัน",
        "colors": {"bg": "#0A0A1A", "bg_alt": "#131332", "card_bg": "#131332", "accent": "#6366F1", "accent_2": "#22D3EE", "ink": "#F8FAFC", "ink_muted": "#A5B4FC"},
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "signature_templates": ["title_card", "lower_third", "karaoke_subs"],
        "builtin": True,
    },
    {
        "id": "creator_cream",
        "display_name": "Creator Warm Cream Grid",
        "media_type": "both",
        "category": "creator_talking_head",
        "source_skill": "video-pro-toolkit",
        "description_th": "โทนครีเอเตอร์อบอุ่น กระดาษครีมกริด ส้มคอรัล-หมึกเข้ม",
        "colors": {"bg": "#F5F2E9", "bg_alt": "#ECE7DA", "card_bg": "#FFFFFF", "accent": "#F05A28", "accent_2": "#2563EB", "ink": "#0F172A", "ink_muted": "#475569"},
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "signature_templates": ["title_card", "lower_third", "karaoke_subs"],
        "builtin": True,
    },
    {
        "id": "peak_picks",
        "display_name": "Peak Picks Orange-Charcoal Roundup",
        "media_type": "both",
        "category": "roundup_ranking",
        "source_skill": "gadget-review-studio",
        "description_th": "โทนจัดอันดับ Top-N พื้นชาร์โคลน-กรมท่า สีส้มสด HUD 4 แท็บ + Pros/Cons + ตารางเทียบ 4 คอลัมน์",
        "colors": {"bg": "#1B1E26", "bg_alt": "#181920", "card_bg": "#222630", "accent": "#F36815", "accent_2": "#CA5918", "ink": "#F5F3EF", "ink_dark": "#1B1E26", "ink_muted": "#9AA3B2"},
        "font_display": "'Barlow Condensed', 'Kanit', 'Noto Sans Thai', sans-serif",
        "signature_templates": ["pros_cons_card", "compare_table_4col", "tier_hud_overlay"],
        "builtin": True,
    },
]

COMPANION_SKILLS = [
    {"id": "tech-neon-breakdown-reel", "name_th": "Dark-Neon เทียบสเปก/ชิป/สถาปัตยกรรม", "best_for": "เทียบสเปก Bluetooth, GaN, OLED vs IPS, AI/Tech architecture"},
    {"id": "3d-tech-explainer-reel", "name_th": "3D Cutaway อธิบายฟิสิกส์/กลไกภายใน (Three.js)", "best_for": "อธิบายคลื่น ANC, แบตเตอรี่, ไมโครโฟน, เซ็นเซอร์"},
    {"id": "cutaway-lab-reel", "name_th": "Emerald Drafting Board ผ่าเครื่องใช้ไฟฟ้า/กลไก", "best_for": "มอเตอร์, หม้อหุงข้าว, เครื่องใช้ในบ้าน, อุปกรณ์กลไก"},
    {"id": "thai-geo-story-reel", "name_th": "แผนที่ประเทศไทย 77 จังหวัด + เส้นระยะทาง + Diorama", "best_for": "สารคดีไทย, เรื่องราวท้องถิ่น, ประวัติศาสตร์จังหวัด"},
]

SKIP_THEME_FILES = {"environment_packs.json"}


def _infer_category(slug: str, data: Dict[str, Any]) -> str:
    if data.get("category"):
        return str(data["category"])
    s = slug.lower()
    if "roundup" in s or "peak" in s or "rank" in s:
        return "roundup_ranking"
    if "thumb" in s or "cover" in s or "poster" in s:
        return "image_cover"
    if "minimal" in s or "studio" in s or "freshz" in s or "neon" in s:
        return "tech_review"
    return "general"


def _infer_media_type(data: Dict[str, Any]) -> str:
    mt = str(data.get("media_type", "")).strip().lower()
    if mt in ("video", "image", "both"):
        return mt
    return "both"


def _normalize_theme_file(path: Path, source_skill: str) -> Optional[Dict[str, Any]]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return None
    if not isinstance(raw, dict):
        return None
    slug = str(raw.get("name") or path.stem).strip()
    colors = raw.get("colors") if isinstance(raw.get("colors"), dict) else {}
    typo = raw.get("typography") if isinstance(raw.get("typography"), dict) else {}
    return {
        "id": slug,
        "display_name": raw.get("display_name") or slug.replace("_", " ").title(),
        "media_type": _infer_media_type(raw),
        "category": _infer_category(slug, raw),
        "source_skill": source_skill,
        "description_th": raw.get("description_th") or raw.get("description") or "",
        "colors": {
            "bg": colors.get("bg", "#181920"),
            "bg_alt": colors.get("bg_alt", colors.get("bg", "#121318")),
            "card_bg": colors.get("card_bg", "#222630"),
            "card_border": colors.get("card_border", colors.get("accent", "#F36815")),
            "accent": colors.get("accent", "#F36815"),
            "accent_2": colors.get("accent_2", colors.get("rim_accent", colors.get("accent", "#F36815"))),
            "ink": colors.get("ink", "#F8FAFC"),
            "ink_dark": colors.get("ink_dark", "#0F172A"),
            "ink_muted": colors.get("ink_muted", "#94A3B8"),
            "grid_color": colors.get("grid_color", "rgba(255, 255, 255, 0.05)"),
            "pro_green": colors.get("pro_green", "#1F9D55"),
            "con_red": colors.get("con_red", "#E5432A"),
        },
        "font_display": typo.get("font_display", "'Kanit', 'Noto Sans Thai', sans-serif"),
        "font_body": typo.get("font_body", "'Prompt', 'Noto Sans Thai', sans-serif"),
        "font_mono": typo.get("font_mono", "'IBM Plex Mono', monospace"),
        "effect_preset": typo.get("effect_preset"),
        "signature_templates": raw.get("signature_templates") or [],
        "file_path": str(path),
        "builtin": False,
    }


def scan_themes() -> List[Dict[str, Any]]:
    by_id: Dict[str, Dict[str, Any]] = {}
    for b in BUILTIN_THEMES:
        by_id[b["id"]] = dict(b)

    # Scan all skills/*/themes/*.json dynamically (zero-touch, always fresh!)
    if SKILLS_ROOT.exists():
        for skill_dir in sorted(SKILLS_ROOT.iterdir()):
            if not skill_dir.is_dir():
                continue
            themes_dir = skill_dir / "themes"
            if not themes_dir.is_dir():
                continue
            for jf in sorted(themes_dir.glob("*.json")):
                if jf.name in SKIP_THEME_FILES:
                    continue
                entry = _normalize_theme_file(jf, skill_dir.name)
                if not entry:
                    continue
                # Avoid duplicate peak_picks alias clutter while keeping both resolvable
                by_id[entry["id"]] = entry

    return list(by_id.values())


def scan_templates() -> List[Dict[str, Any]]:
    seen: Dict[str, Dict[str, Any]] = {}
    for skill_name in ("video-pro-toolkit", "gadget-review-studio"):
        tdir = SKILLS_ROOT / skill_name / "templates"
        if not tdir.is_dir():
            continue
        for hf in sorted(tdir.glob("*.html")):
            tid = hf.stem
            if tid not in seen:
                seen[tid] = {"id": tid, "skill": skill_name, "path": str(hf)}
    return list(seen.values())


def load_font_summary() -> Dict[str, Any]:
    if not FONTS_JSON.exists():
        return {"font_count": 0, "presets": []}
    data = json.loads(FONTS_JSON.read_text(encoding="utf-8-sig"))
    return {
        "font_count": len(data.get("fonts", [])),
        "presets": [{"id": p["id"], "label": p.get("label_th") or p.get("name") or p["id"]} for p in data.get("presets", [])],
    }


def resolve_theme(theme_id: str) -> Optional[Dict[str, str]]:
    """Resolve any theme ID (built-in or discovered JSON) into a flat dict compatible with hf_render.py."""
    themes = scan_themes()
    target = theme_id.strip().lower()
    for t in themes:
        if t["id"].lower() == target:
            c = t.get("colors", {})
            flat = {
                "name": t["id"],
                "bg": c.get("bg", "#181920"),
                "bg_alt": c.get("bg_alt", "#121318"),
                "card_bg": c.get("card_bg", "#222630"),
                "card_border": c.get("card_border", c.get("accent", "#F36815")),
                "ink": c.get("ink", "#F8FAFC"),
                "ink_dark": c.get("ink_dark", "#0F172A"),
                "ink_muted": c.get("ink_muted", "#94A3B8"),
                "accent": c.get("accent", "#F36815"),
                "accent_2": c.get("accent_2", c.get("accent", "#F36815")),
                "pro_green": c.get("pro_green", "#1F9D55"),
                "con_red": c.get("con_red", "#E5432A"),
                "font_display": t.get("font_display", "'Kanit', 'Noto Sans Thai', sans-serif"),
                "font_body": t.get("font_body", "'Prompt', 'Noto Sans Thai', sans-serif"),
                "font_mono": t.get("font_mono", "'IBM Plex Mono', monospace"),
                "grid_color": c.get("grid_color", "rgba(255, 255, 255, 0.05)"),
            }
            return flat
    return None


def _hex_to_rgb(hex_str: str, default=(27, 30, 38)):
    if not isinstance(hex_str, str):
        return default
    m = re.match(r"^#([0-9a-fA-F]{6})$", hex_str.strip())
    if not m:
        return default
    h = m.group(1)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _find_thai_font(bold: bool = True) -> str:
    candidates = [
        r"C:\Windows\Fonts\Kanit-Bold.ttf" if bold else r"C:\Windows\Fonts\Kanit-Regular.ttf",
        r"C:\Windows\Fonts\Prompt-Bold.ttf" if bold else r"C:\Windows\Fonts\Prompt-Regular.ttf",
        r"C:\Windows\Fonts\LeelawUIb.ttf" if bold else r"C:\Windows\Fonts\LeelawUI.ttf",
        r"C:\Windows\Fonts\tahoma.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    return r"C:\Windows\Fonts\tahoma.ttf"


def generate_preview(out_path: Path) -> Path:
    from PIL import Image, ImageDraw
    import thai_text

    themes = [t for t in scan_themes() if t["id"] != "peak_picks"]  # peak_picks_orange_roundup already covers it
    cols = 3
    card_w, card_h = 540, 250
    pad_x, pad_y = 32, 28
    header_h = 110
    rows = max(1, (len(themes) + cols - 1) // cols)
    W = cols * card_w + (cols + 1) * pad_x
    H = header_h + rows * card_h + (rows + 1) * pad_y + 30

    img = Image.new("RGBA", (W, H), (14, 17, 23, 255))
    draw = ImageDraw.Draw(img)

    font_b = _find_thai_font(bold=True)
    font_r = _find_thai_font(bold=False)

    thai_text.draw_text(
        img, (pad_x, 28),
        f"Style & Theme Catalog ({len(themes)} ธีมพร้อมใช้งาน — วิดีโอ & ภาพ)",
        font_b, 38, (248, 250, 252, 255), anchor="lt"
    )
    thai_text.draw_text(
        img, (pad_x, 76),
        "เลือกชื่อ theme ID ได้ในขั้นตอน Interactive ของทุก Video / Image Skill (สแกนอัตโนมัติ ไม่กระทบ DNA เดิม)",
        font_r, 20, (148, 163, 184, 255), anchor="lt"
    )

    for idx, t in enumerate(themes):
        r, c = divmod(idx, cols)
        x0 = pad_x + c * (card_w + pad_x)
        y0 = header_h + pad_y + r * (card_h + pad_y)
        x1, y1 = x0 + card_w, y0 + card_h

        bg_rgb = _hex_to_rgb(t["colors"].get("bg"), (27, 30, 38))
        acc_rgb = _hex_to_rgb(t["colors"].get("accent"), (243, 104, 21))
        acc2_rgb = _hex_to_rgb(t["colors"].get("accent_2"), acc_rgb)
        ink_rgb = _hex_to_rgb(t["colors"].get("ink"), (248, 250, 252))

        # Ensure readable ink on card background
        bg_lum = 0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2]
        text_rgb = (15, 23, 42) if bg_lum > 165 else (248, 250, 252)
        sub_rgb = (71, 85, 105) if bg_lum > 165 else (168, 179, 196)

        draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=bg_rgb + (255,), outline=acc_rgb + (220,), width=3)
        # Top accent strip
        draw.rounded_rectangle([x0 + 18, y0 + 16, x0 + 18 + 110, y0 + 24], radius=4, fill=acc_rgb + (255,))
        # Color dots (bg, accent, accent_2)
        draw.ellipse([x1 - 92, y0 + 18, x1 - 66, y0 + 44], fill=acc_rgb + (255,), outline=(255, 255, 255, 140), width=2)
        draw.ellipse([x1 - 56, y0 + 18, x1 - 30, y0 + 44], fill=acc2_rgb + (255,), outline=(255, 255, 255, 140), width=2)

        # Theme ID & Display Name
        thai_text.draw_text(img, (x0 + 20, y0 + 40), t["id"], font_b, 26, acc_rgb + (255,), anchor="lt")
        disp = t["display_name"]
        if len(disp) > 38:
            disp = disp[:37] + "..."
        thai_text.draw_text(img, (x0 + 20, y0 + 78), disp, font_b, 21, text_rgb + (255,), anchor="lt")

        # Short description
        desc = (t.get("description_th") or "").replace("\n", " ").strip()
        if len(desc) > 54:
            desc = desc[:53] + "..."
        thai_text.draw_text(img, (x0 + 20, y0 + 118), desc, font_r, 17, sub_rgb + (255,), anchor="lt")

        # Footer pills: media_type & category
        meta = f"[{t['media_type'].upper()}]  •  {t['category']}  •  {t['source_skill']}"
        if len(meta) > 52:
            meta = meta[:51] + "..."
        thai_text.draw_text(img, (x0 + 20, y1 - 38), meta, font_r, 15, sub_rgb + (255,), anchor="lt")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, format="PNG")
    return out_path


def print_menu(themes: List[Dict[str, Any]], templates: List[Dict[str, Any]], fonts: Dict[str, Any], media: str, category: Optional[str]):
    filtered = [
        t for t in themes
        if (media == "all" or t["media_type"] in (media, "both"))
        and (not category or t["category"].lower() == category.lower())
    ]
    print(f"=== LIVE STYLE & THEME CATALOG (media={media}, count={len(filtered)}) ===")
    print("Note: สกิลเดิมยังคงใช้ DNA หลักของตัวเองเป็น Default — รายการด้านล่างคือตัวเลือกทั้งหมดที่ติดตั้งไว้:\n")
    print("[1] Installed Themes:")
    for t in filtered:
        acc = t["colors"].get("accent", "?")
        desc = (t.get("description_th") or "").replace("\n", " ").strip()
        if len(desc) > 85:
            desc = desc[:84] + "..."
        print(f"  - {t['id']:28s} | {t['media_type']:5s} | {t['category']:18s} | {acc:7s} | {desc}")
    print(f"\n[2] Reusable HyperFrames Templates ({len(templates)}):")
    print("  " + ", ".join(tpl["id"] for tpl in templates))
    print(f"\n[3] Thai Typography ({fonts['font_count']} Google Fonts x {len(fonts['presets'])} Text Style Presets):")
    print("  " + ", ".join(p["id"] for p in fonts["presets"]))
    print("\n[4] Companion Visual Skills (Zero-Credit HyperFrames Inserts):")
    for cs in COMPANION_SKILLS:
        print(f"  - {cs['id']:26s} | {cs['name_th']} ({cs['best_for']})")
    if PREVIEW_OUT_DEFAULT.exists():
        print(f"\n[Preview Swatches]: {PREVIEW_OUT_DEFAULT}")
    presets_png = DATA_DIR / "presets_preview.png"
    if presets_png.exists():
        print(f"[Font Presets Swatch]: {presets_png}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-Touch Read-Only Style & Theme Registry")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="Live-scan and list all installed themes, templates, and fonts")
    p_list.add_argument("--media", default="all", choices=["all", "video", "image"])
    p_list.add_argument("--category", default=None)
    p_list.add_argument("--format", default="menu", choices=["menu", "json"])

    p_res = sub.add_parser("resolve", help="Resolve a theme ID into flat tokens for hf_render.py")
    p_res.add_argument("theme_id")

    p_prev = sub.add_parser("preview", help="Generate visual swatch PNG of all installed themes")
    p_prev.add_argument("--out", default=str(PREVIEW_OUT_DEFAULT))

    p_cat = sub.add_parser("catalog", help="Generate interactive HTML visual style & skill catalog")
    p_cat.add_argument("--out", default=r"C:\HTML Docs\Antigravity_Style_Catalog.html")

    p_reg = sub.add_parser("register", help="Register a new video/image theme JSON into central themes/ folder")
    p_reg.add_argument("--file", required=True, help="Source theme JSON file")
    p_reg.add_argument("--name", required=True, help="Theme slug (e.g. apple_thumb_clean)")
    p_reg.add_argument("--media", default="both", choices=["video", "image", "both"])
    p_reg.add_argument("--category", default="general")
    p_reg.add_argument("--no-preview", action="store_true")

    args = ap.parse_args()

    if args.cmd == "list":
        themes = scan_themes()
        templates = scan_templates()
        fonts = load_font_summary()
        if args.format == "json":
            print(json.dumps({"themes": themes, "templates": templates, "fonts": fonts, "companion_skills": COMPANION_SKILLS}, ensure_ascii=False, indent=2))
        else:
            print_menu(themes, templates, fonts, args.media, args.category)
        return 0

    if args.cmd == "resolve":
        flat = resolve_theme(args.theme_id)
        if not flat:
            print(f"[ERROR] Theme not found: {args.theme_id}", file=sys.stderr)
            return 1
        print(json.dumps(flat, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "preview":
        out = generate_preview(Path(args.out))
        print(f"[style_registry] Generated preview -> {out}")
        return 0

    if args.cmd == "catalog":
        import build_catalog_html as _bch
        out = _bch.build_catalog_html(Path(args.out))
        print(f"[style_registry] Generated HTML catalog -> {out}")
        return 0

    if args.cmd == "register":
        src = Path(args.file)
        if not src.exists():
            print(f"[ERROR] File not found: {src}", file=sys.stderr)
            return 1
        slug = re.sub(r"[^a-z0-9_]+", "_", args.name.strip().lower()).strip("_")
        data = json.loads(src.read_text(encoding="utf-8-sig"))
        if not (isinstance(data.get("typography"), dict) and data["typography"].get("font_match")):
            print("[WARNING] typography.font_match missing! Run scripts/font_match.py against ALL fonts (thai_google_fonts.json + skills/*/assets/fonts) before registering (rule 6.1b).", file=sys.stderr)
        data["name"] = slug
        data["media_type"] = args.media
        data["category"] = args.category
        CENTRAL_THEMES_DIR.mkdir(parents=True, exist_ok=True)
        dst = CENTRAL_THEMES_DIR / f"{slug}.json"
        dst.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[style_registry] Registered theme -> {dst}")
        if not args.no_preview:
            out = generate_preview(PREVIEW_OUT_DEFAULT)
            print(f"[style_registry] Updated preview -> {out}")
            try:
                import build_catalog_html as _bch
                cat_out = _bch.build_catalog_html()
                print(f"[style_registry] Updated HTML catalog -> {cat_out}")
            except Exception as _exc:
                print(f"[style_registry] Warning: HTML catalog auto-update skipped ({_exc})", file=sys.stderr)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
