#!/usr/bin/env python3
"""
Automated Interactive Visual Style & Theme Catalog HTML Generator.

Reads live data from:
  - style_registry.py (all built-in + skills/*/themes/*.json + templates + companion skills)
  - data/thai_google_fonts.json (all 34+ Thai Google Fonts + 8 Signature Text Style Presets)
  - data/references/* (embedded as compact base64 Data URIs so the HTML is 100% self-contained)

Outputs a rich, standalone HTML catalog page with:
  - Sticky left TOC sidebar (html-doc-toc style) + Dark/Light theme toggle
  - Quick Decision Matrix
  - 9 Core & Companion Video/Reel Skills (including Marvel 4 presets & Shopee 6 themes)
  - Live Filterable Themes Gallery with visual mini-mockups, reference lightbox & click-to-copy HEX swatches
  - Live Interactive 8 Text Style Presets (type your own Thai headline!) + 6 Ribbon Sub-variants
  - Live Searchable 34+ Thai Google Fonts Specimen
  - 13 Reusable HyperFrames Card/Overlay Templates
  - Sticky "Combo Prompt Builder" bar to pick Skill + Theme + Text Style + Font + Templates and copy a ready-to-use prompt

Usage:
  python build_catalog_html.py
  python build_catalog_html.py --out "C:\\HTML Docs\\Antigravity_Style_Catalog.html"
"""

import argparse
import base64
import html
import io
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
VPT_DIR = SCRIPT_DIR.parent
SKILLS_ROOT = VPT_DIR.parent
DATA_DIR = VPT_DIR / "data"
FONTS_JSON = DATA_DIR / "thai_google_fonts.json"
DEFAULT_OUT = Path(r"C:\HTML Docs\Antigravity_Style_Catalog.html")

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import style_registry  # noqa: E402


# Curated metadata for Core Video Pipeline Skills & Companion Skills
CORE_SKILLS: List[Dict[str, Any]] = [
    {
        "id": "gadget-review-studio",
        "name_th": "รีวิวแกดเจ็ต & สินค้าสมจริง (FreshZ / Studio)",
        "group": "core",
        "aspect": "16:9 & 9:16",
        "duration": "60s – 10m",
        "default_theme": "freshz_clean",
        "accent": "#2563EB",
        "best_for": "รีวิวสินค้าจริง, แกะกล่อง, จัดอันดับ Top-N, เทียบสเปก 2 รุ่น",
        "inputs": "รูปสินค้าจริง + สเปก/จุดเด่น (ระบบเลือกฉากหลัง + สร้าง B-roll Veo 3.1 + เสียงพากย์ + การ์ดกราฟิกให้)",
        "sub_presets": [],
    },
    {
        "id": "shopee-affiliate-video",
        "name_th": "คลิปขายของ & ป้ายยา Shopee Affiliate",
        "group": "core",
        "aspect": "9:16 (หลัก) / 16:9",
        "duration": "15s – 60s",
        "default_theme": "shopee",
        "accent": "#EE4D2D",
        "best_for": "คลิปขายของสั้น Shopee Video / TikTok / Reels ปิดการขายไว",
        "inputs": "รูปสินค้า + ราคา/โปรโมชัน/ลิงก์สินค้า (พร้อมปก 9:16 + แคปชัน + แฮชแท็ก)",
        "sub_presets": [
            {"name": "Shopee Flash Sale", "colors": ["#EE4D2D", "#FACC15", "#1A0A04"]},
            {"name": "Tech & Gadget", "colors": ["#2563EB", "#22D3EE", "#0B1120"]},
            {"name": "Beauty & Skincare", "colors": ["#EC4899", "#FDE68A", "#FFF1F2"]},
            {"name": "Home & Lifestyle", "colors": ["#16A34A", "#F59E0B", "#F5F2E9"]},
            {"name": "Viral Review", "colors": ["#F97316", "#FDE047", "#18181B"]},
            {"name": "Health & Care", "colors": ["#0EA5E9", "#10B981", "#F0FDF4"]},
        ],
    },
    {
        "id": "paul-kimmy-netflix-doc",
        "name_th": "สารคดี & สืบสวนสไตล์ Netflix",
        "group": "core",
        "aspect": "16:9 (1080p)",
        "duration": "1m – 20m",
        "default_theme": "netflix",
        "accent": "#E50914",
        "best_for": "ข่าวเจาะลึก, คดีปริศนา, สแกม/โกง, ประวัติศาสตร์, ดราม่าธุรกิจ",
        "inputs": "หัวข้อหรือลิงก์ข่าว (ระบบสแกนข่าว + เขียนบท + เอกสารขีดฆ่า/แชต/CCTV/แผนที่ + Sound Design)",
        "sub_presets": [],
    },
    {
        "id": "ww-marvel-epic",
        "name_th": "เล่าเรื่อง & เทรลเลอร์อลังการสไตล์ Marvel",
        "group": "core",
        "aspect": "9:16 (23.976fps)",
        "duration": "30s – 90s",
        "default_theme": "marvel",
        "accent": "#10B981",
        "best_for": "สงคราม AI/เทค, ประวัติศาสตร์มหากาพย์, ศึกธุรกิจ, What If...?, คลิปปลุกใจ",
        "inputs": "หัวข้อเรื่อง (4-Act ตัดต่อเร่งจังหวะ + Title Slam เมทัลลิก + Lens Flare + BRAAAM)",
        "sub_presets": [
            {"name": "doom_emerald", "colors": ["#10B981", "#F59E0B", "#07090F"]},
            {"name": "crimson_blast", "colors": ["#EF4444", "#F97316", "#11070A"]},
            {"name": "storm_cyan", "colors": ["#06B6D4", "#3B82F6", "#050B14"]},
            {"name": "multiverse_void", "colors": ["#A855F7", "#EC4899", "#0D0618"]},
        ],
    },
    {
        "id": "github-skill-tutorial-video",
        "name_th": "รีวิวโปรแกรม / สอนใช้เครื่องมือ & AI Skill",
        "group": "core",
        "aspect": "9:16 (Screen Studio)",
        "duration": "45s – 90s",
        "default_theme": "cyber_indigo",
        "accent": "#6366F1",
        "best_for": "รีวิวโปรแกรม/ซอฟต์แวร์, Web App, AI Tools, GitHub Repo & CLI แบบเห็นหน้าจอจริง",
        "inputs": "ลิงก์เว็บ/GitHub/ชื่อ Skill (อัดจอ Playwright อัตโนมัติ หรือแนบคลิป/ภาพหน้าจอสำหรับโปรแกรม Desktop)",
        "sub_presets": [],
    },
    {
        "id": "tech-neon-breakdown-reel",
        "name_th": "Dark-Neon เทียบสเปก / ชิป / สถาปัตยกรรม",
        "group": "companion",
        "aspect": "9:16 (Zero-Credit)",
        "duration": "60s – 120s",
        "default_theme": "cyber_indigo",
        "accent": "#22D3EE",
        "best_for": "เทียบ CPU vs GPU, RAM vs SSD, Wi-Fi vs 5G, Bluetooth 5.4, สถาปัตยกรรม AI",
        "inputs": "หัวข้อเทคสั้นๆ (สร้างแผนภาพนีออน + เส้นข้อมูลวิ่งจริง + ปุ่มแชปเตอร์ ①-⑦ อัตโนมัติ)",
        "sub_presets": [],
    },
    {
        "id": "3d-tech-explainer-reel",
        "name_th": "3D Cutaway อธิบายฟิสิกส์ & กลไกภายใน (Three.js)",
        "group": "companion",
        "aspect": "9:16 (Zero-Credit)",
        "duration": "45s – 75s",
        "default_theme": "cyber_indigo",
        "accent": "#F59E0B",
        "best_for": "อธิบายสิ่งที่มองไม่เห็น: คลื่น ANC, แบตลิเธียม, ไมค์มือถือ, เซ็นเซอร์แสง, Wi-Fi",
        "inputs": "หัวข้อเทค/วิทย์สั้นๆ (เรนเดอร์ WebGL 3D ผ่าครึ่ง + อนุภาคฟิสิกส์เรืองแสง + กราฟคลื่นสด)",
        "sub_presets": [],
    },
    {
        "id": "cutaway-lab-reel",
        "name_th": "Emerald Drafting Board ผ่าเครื่องใช้ไฟฟ้า/กลไก",
        "group": "companion",
        "aspect": "9:16 (Zero-Credit)",
        "duration": "35s – 65s",
        "default_theme": "marvel",
        "accent": "#34D399",
        "best_for": "หม้อหุงข้าว, เบรก ABS, ชักโครก, เข็มน้ำมัน, เครื่องใช้ไฟฟ้าและกลไกในบ้าน",
        "inputs": "หัวข้อกลไกสั้นๆ (กระดานเขียนแบบมรกต-งาช้าง + ซูมมาโครพร้อมแผนที่ PiP + กราฟฟิสิกส์)",
        "sub_presets": [],
    },
    {
        "id": "thai-geo-story-reel",
        "name_th": "แผนที่ประเทศไทย 77 จังหวัด & ประวัติศาสตร์ท้องถิ่น",
        "group": "companion",
        "aspect": "9:16 (Zero-Credit)",
        "duration": "45s – 95s",
        "default_theme": "creator_cream",
        "accent": "#D97706",
        "best_for": "ประวัติจังหวัด/อำเภอ, ที่มาชื่อสถานที่, แผนที่เส้นระยะทาง, สารคดีไทย",
        "inputs": "ชื่อจังหวัด/อำเภอ/ตำบล (แผนที่ GeoJSON 77 จังหวัดจริง + เส้นระยะทาง km + พิธีกรจิบิ 2 ตัว)",
        "sub_presets": [],
    },
]

TEMPLATE_DESCRIPTIONS: Dict[str, Dict[str, str]] = {
    "title_card": {"th": "การ์ดเปิดเรื่อง / ชื่อตอนเต็มจอ", "use": "เปิดคลิป, เปลี่ยนบท (Chapter)"},
    "lower_third": {"th": "แถบชื่อ-ตำแหน่งมุมล่าง", "use": "แนะนำตัวผู้พูด, ระบุแหล่งที่มา/ชื่อรุ่น"},
    "callout_card": {"th": "การ์ดเน้นจุดเด่น / สถิติ / ราคา", "use": "โชว์ตัวเลขสำคัญ, ไฮไลต์ฟีเจอร์"},
    "karaoke_subs": {"th": "ซับไตเติลคาราโอเกะซิงก์ระดับคำ", "use": "ซับวิ่งตามเสียงพูดอัตโนมัติ (Whisper Sync)"},
    "pros_cons_card": {"th": "การ์ดข้อดี vs ข้อเสีย (เขียว/แดง)", "use": "สรุปรีวิวสินค้า, จัดอันดับ Top-N"},
    "compare_table_4col": {"th": "ตารางเทียบสเปก 4 คอลัมน์", "use": "เทียบสินค้าหลายรุ่นในเฟรมเดียว"},
    "tier_hud_overlay": {"th": "แถบ HUD 4 แท็บจัดอันดับ (Top-N)", "use": "บอกตำแหน่งอันดับขณะรีวิว (Budget/Best/Pro)"},
    "callout_pointer": {"th": "เส้นชี้จุดโฟกัสบนตัวสินค้า", "use": "ชี้พอร์ต, ปุ่ม, กล้อง, วัสดุบนภาพสินค้า"},
    "broll_overlay_beat": {"th": "การ์ด Overlay โปร่งใสตามจังหวะคำพูด (Mode B)", "use": "ซ้อนขอบจอหลบจุดโฟกัส + นำสายตา 6 เฟรม + เด้งตรงคำพูด/กั๊กเฉลย (A/B/C Pacing)"},
    "chapter_kinetic": {"th": "หน้าคั่นบทแบบ Kinetic Type", "use": "คั่นช่วงรีวิว เช่น ดีไซน์ / สเปก / แบตเตอรี่"},
    "outro_cream_card": {"th": "การ์ดปิดคลิปโทนครีม + CTA", "use": "ปิดท้ายคลิป + ข้อความกดติดตามช่อง"},
    "pill_badge_overlay": {"th": "ป้ายแคปซูล (Pill Badge) มุมจอ", "use": "ติดป้ายโปรโมชัน, รุ่น, คะแนน, ป้ายเตือน"},
    "spec_compare_cards": {"th": "การ์ดเทียบสเปกซ้าย-ขวา (Side-by-Side)", "use": "เทียบ 2 รุ่น หรือ ก่อน/หลัง ใช้งาน"},
    "split_hero_title": {"th": "หน้าปกเปิดคลิปแบ่งครึ่ง (Split Hero)", "use": "เปิดคลิปสไตล์รีวิวแกดเจ็ต / FreshZ"},
}

CATEGORY_LABELS_TH: Dict[str, str] = {
    "documentary": "สารคดี / สืบสวน",
    "epic_trailer": "เทรลเลอร์ / มหากาพย์",
    "ecommerce": "ขายของ / โปสเตอร์โปรฯ",
    "tech_tutorial": "สอนเทค / เครื่องมือ",
    "creator_talking_head": "ครีเอเตอร์ / เล่าเรื่อง",
    "roundup_ranking": "จัดอันดับ Top-N",
    "tech_review": "รีวิวแกดเจ็ต / สตูดิโอ",
    "news_cover": "ปกข่าว / อินโฟกราฟิก",
    "image_cover": "ปกภาพ / Thumbnail",
    "general": "ทั่วไป",
}

FONT_CAT_LABELS_TH: Dict[str, str] = {
    "clean_sans": "ไม่มีหัว คลีน/โมเดิร์น",
    "rounded_friendly": "หัวมน / น่ารัก / ไวรัล",
    "editorial_serif": "มีเชิง / สารคดี / นิตยสาร",
    "brush_handwriting": "ลายมือ / พู่กัน / วินเทจ",
    "futuristic_tech": "ไซเบอร์ / เกม / กีฬา",
    "condensed_display": "ตัวสูงบีบแคบ / ตัวเลข",
}


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def _image_to_data_uri(path: Path, max_w: int = 440) -> Optional[str]:
    if not path.exists() or not path.is_file():
        return None
    try:
        from PIL import Image
        with Image.open(path) as im:
            im = im.convert("RGB")
            if im.width > max_w:
                ratio = max_w / float(im.width)
                im = im.resize((max_w, max(1, int(im.height * ratio))), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=82, optimize=True)
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            return f"data:image/jpeg;base64,{b64}"
    except Exception:
        return None


def _is_light_hex(hex_str: str) -> bool:
    if not isinstance(hex_str, str) or not hex_str.startswith("#") or len(hex_str) != 7:
        return False
    try:
        r = int(hex_str[1:3], 16)
        g = int(hex_str[3:5], 16)
        b = int(hex_str[5:7], 16)
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        return lum > 160
    except Exception:
        return False


def _enrich_themes() -> List[Dict[str, Any]]:
    raw_themes = style_registry.scan_themes()
    enriched: List[Dict[str, Any]] = []
    seen_ids = set()

    for t in raw_themes:
        tid = t["id"]
        # Skip redundant alias if peak_picks_orange_roundup is already present
        if tid == "peak_picks" and any(x["id"] == "peak_picks_orange_roundup" for x in raw_themes):
            continue
        if tid in seen_ids:
            continue
        seen_ids.add(tid)

        item = dict(t)
        extra: Dict[str, Any] = {}
        fp = t.get("file_path")
        if fp and Path(fp).exists():
            try:
                extra = json.loads(Path(fp).read_text(encoding="utf-8-sig"))
            except Exception:
                extra = {}

        item["usage_th"] = extra.get("usage_th") or ""
        item["aspect_ratios"] = extra.get("aspect_ratios") or (["9:16", "16:9"] if item["media_type"] != "image" else ["4:5", "1:1", "9:16"])
        typo = extra.get("typography") if isinstance(extra.get("typography"), dict) else {}
        item["font_match"] = typo.get("font_match") if isinstance(typo.get("font_match"), dict) else None
        raw_colors = extra.get("colors") if isinstance(extra.get("colors"), dict) else {}
        item["gradient_stops"] = raw_colors.get("gradient_stops") if isinstance(raw_colors.get("gradient_stops"), list) else None

        # Reference image resolution (check VPT_DIR or source skill dir)
        ref_rel = extra.get("reference_image")
        ref_uri = None
        if ref_rel:
            for base in (VPT_DIR, SKILLS_ROOT / item.get("source_skill", ""), DATA_DIR):
                cand = base / ref_rel
                if cand.exists():
                    ref_uri = _image_to_data_uri(cand, max_w=460)
                    if ref_uri:
                        break
        item["ref_data_uri"] = ref_uri
        enriched.append(item)

    return enriched


def _load_fonts_data() -> Dict[str, Any]:
    if not FONTS_JSON.exists():
        return {"fonts": [], "presets": []}
    return json.loads(FONTS_JSON.read_text(encoding="utf-8-sig"))


def _build_google_fonts_link(fonts: List[Dict[str, Any]]) -> str:
    specs: List[str] = [
        "Anuphan:wght@300;400;500;600;700",
        "IBM+Plex+Mono:wght@400;500;600",
        "Barlow+Condensed:wght@600;700;800",
    ]
    seen = set(specs)
    for f in fonts:
        gs = f.get("google_spec")
        if gs and gs not in seen:
            specs.append(gs)
            seen.add(gs)
    # Chunk into 2 stylesheet links so URL length stays safely under browser/CDN limits
    mid = len(specs) // 2
    chunks = [specs[:mid], specs[mid:]]
    links = []
    for ch in chunks:
        if not ch:
            continue
        q = "&family=".join(ch)
        links.append(f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={q}&display=swap">')
    return "\n".join(links)


def _render_skill_cards(skills: List[Dict[str, Any]]) -> str:
    cards = []
    for s in skills:
        badge_cls = "badge-core" if s["group"] == "core" else "badge-comp"
        badge_txt = "CORE PIPELINE" if s["group"] == "core" else "COMPANION REEL (0-CREDIT)"
        sub_html = ""
        if s.get("sub_presets"):
            pills = []
            for sp in s["sub_presets"]:
                dots = "".join(
                    f'<span class="mini-dot" style="background:{_esc(c)}" title="{_esc(c)}"></span>'
                    for c in sp["colors"]
                )
                pills.append(f'<span class="sub-preset-pill">{dots}<span>{_esc(sp["name"])}</span></span>')
            sub_html = f'<div class="sub-presets-wrap"><div class="sub-label">โทนสีย่อยในสกิล ({len(s["sub_presets"])}):</div><div class="sub-presets">{"".join(pills)}</div></div>'

        cards.append(f"""
        <div class="skill-card" data-skill-id="{_esc(s['id'])}" data-skill-group="{_esc(s['group'])}" style="--card-acc:{_esc(s['accent'])}">
          <div class="skill-head">
            <span class="badge {badge_cls}">{badge_txt}</span>
            <span class="meta-chip">{_esc(s['aspect'])} • {_esc(s['duration'])}</span>
          </div>
          <div class="skill-title">{_esc(s['name_th'])}</div>
          <div class="skill-slug"><code>{_esc(s['id'])}</code> • Default theme: <code>{_esc(s['default_theme'])}</code></div>
          <p class="skill-desc"><strong>เหมาะกับ:</strong> {_esc(s['best_for'])}</p>
          <p class="skill-inputs"><strong>สิ่งที่ต้องเตรียม:</strong> {_esc(s['inputs'])}</p>
          {sub_html}
          <div class="card-actions">
            <button type="button" class="pick-btn" onclick="pickSkill('{_esc(s['id'])}', '{_esc(s['default_theme'])}', '{_esc(s['group'])}', this)">{'+ เลือกสกิลหลัก' if s['group']=='core' else '+ แทรกซีนเสริมนี้'}</button>
            <button type="button" class="copy-mini-btn" onclick="copyText('{_esc(s['id'])}', this)">Copy ID</button>
          </div>
        </div>
        """)
    return "\n".join(cards)


def _render_theme_cards(themes: List[Dict[str, Any]]) -> str:
    cards = []
    for t in themes:
        c = t.get("colors", {})
        bg = c.get("bg", "#181920")
        bg_alt = c.get("bg_alt", bg)
        card_bg = c.get("card_bg", "#222630")
        accent = c.get("accent", "#F36815")
        accent_2 = c.get("accent_2", accent)
        ink = c.get("ink", "#F8FAFC")
        ink_muted = c.get("ink_muted", "#94A3B8")
        font_disp = t.get("font_display", "'Kanit', sans-serif")

        # Determine readable preview text color on bg
        light_bg = _is_light_hex(bg)
        prev_ink = "#0F172A" if light_bg else "#F8FAFC"
        prev_muted = "#475569" if light_bg else "#CBD5E1"
        acc_ink = "#0F172A" if _is_light_hex(accent) else "#FFFFFF"

        if t.get("gradient_stops"):
            bg_css = f"linear-gradient(180deg, {', '.join(t['gradient_stops'])})"
        else:
            bg_css = f"linear-gradient(135deg, {bg} 0%, {bg_alt} 100%)"

        # Color swatches
        swatch_keys = [
            ("BG", bg),
            ("BG Alt", bg_alt),
            ("Card", card_bg),
            ("Accent", accent),
            ("Accent 2", accent_2),
            ("Ink", ink),
        ]
        swatches_html = []
        seen_hex = set()
        for label, hx in swatch_keys:
            if not hx or not isinstance(hx, str) or not hx.startswith("#"):
                continue
            key_pair = (label, hx.upper())
            if key_pair in seen_hex:
                continue
            seen_hex.add(key_pair)
            swatches_html.append(
                f'<button type="button" class="swatch" onclick="copyText(\'{_esc(hx)}\', this)" title="คลิกเพื่อ Copy {_esc(hx)}">'
                f'<span class="swatch-dot" style="background:{_esc(hx)}"></span>'
                f'<span class="swatch-lbl">{_esc(label)}</span>'
                f'<span class="swatch-hex">{_esc(hx)}</span>'
                f'</button>'
            )

        # Optional reference image thumbnail
        ref_html = ""
        if t.get("ref_data_uri"):
            ref_html = f"""
            <div class="theme-ref-wrap" onclick="openLightbox('{t['ref_data_uri']}', '{_esc(t['display_name'])} ({_esc(t['id'])})')" title="คลิกเพื่อขยายดูภาพต้นฉบับ">
              <img src="{t['ref_data_uri']}" alt="{_esc(t['display_name'])}" loading="lazy">
              <span class="ref-tag">ภาพอ้างอิงจริง (คลิกขยาย)</span>
            </div>
            """

        cat_th = CATEGORY_LABELS_TH.get(t.get("category", "general"), t.get("category", "general"))
        media_badge = {"video": "VIDEO", "image": "IMAGE", "both": "VIDEO + IMAGE"}.get(t.get("media_type", "both"), "BOTH")
        ratios = " • ".join(t.get("aspect_ratios", []))
        font_note = ""
        if t.get("font_match") and t["font_match"].get("best"):
            fm = t["font_match"]
            alts = ", ".join(fm.get("alternates", []))
            font_note = f"Best Font: <strong>{_esc(fm['best'])}</strong>" + (f" (แทนได้: {_esc(alts)})" if alts else "")
        else:
            clean_f = font_disp.split(",")[0].strip(" '\"")
            font_note = f"Font: <strong>{_esc(clean_f)}</strong>"

        search_blob = f"{t['id']} {t['display_name']} {t.get('description_th','')} {t.get('category','')} {cat_th} {t.get('source_skill','')}".lower()

        cards.append(f"""
        <div class="theme-card" data-theme-id="{_esc(t['id'])}" data-media="{_esc(t.get('media_type','both'))}" data-category="{_esc(t.get('category','general'))}" data-search="{_esc(search_blob)}">
          <div class="theme-visual-row {'has-ref' if ref_html else ''}">
            <div class="theme-mockup" style="background:{bg_css}; color:{prev_ink}; border-color:{_esc(accent)}55;">
              <div class="mock-top">
                <span class="mock-pill" style="background:{_esc(accent)}; color:{acc_ink};">{media_badge}</span>
                <span class="mock-dots">
                  <i style="background:{_esc(accent)}"></i>
                  <i style="background:{_esc(accent_2)}"></i>
                </span>
              </div>
              <div class="mock-headline" style="font-family:{font_disp}; color:{prev_ink};">
                ตัวอย่างพาดหัว <span style="color:{_esc(accent)};">สไตล์นี้</span>
              </div>
              <div class="mock-card" style="background:{_esc(card_bg)}; border-left:3px solid {_esc(accent)}; color:{'#0F172A' if _is_light_hex(card_bg) else '#F8FAFC'};">
                <div class="mock-card-title">{_esc(t['display_name'][:32])}</div>
                <div class="mock-card-sub" style="color:{'#475569' if _is_light_hex(card_bg) else '#94A3B8'};">Accent {_esc(accent)} • {_esc(ratios)}</div>
              </div>
            </div>
            {ref_html}
          </div>
          <div class="theme-body">
            <div class="theme-meta-row">
              <code class="theme-id-code">{_esc(t['id'])}</code>
              <span class="cat-pill">{_esc(cat_th)}</span>
              <span class="src-pill">{_esc(t.get('source_skill',''))}</span>
            </div>
            <div class="theme-name">{_esc(t['display_name'])}</div>
            <p class="theme-desc">{_esc(t.get('description_th') or '')}</p>
            <div class="theme-font-note">{font_note}</div>
            <div class="swatches-grid">{''.join(swatches_html)}</div>
            <div class="card-actions">
              <button type="button" class="pick-btn" onclick="pickTheme('{_esc(t['id'])}')">+ เลือกธีมนี้ใส่ Combo</button>
              <button type="button" class="copy-mini-btn" onclick="copyText('{_esc(t['id'])}', this)">Copy ID</button>
            </div>
          </div>
        </div>
        """)
    return "\n".join(cards)


def _render_text_presets(presets: List[Dict[str, Any]]) -> str:
    cards = []
    for p in presets:
        pid = p["id"]
        eff = p.get("effect_type", "clean_drop_shadow")
        def_font = p.get("default_font", "Kanit")
        sec_font = p.get("secondary_font", "")
        l1 = p.get("sample_line1", "ตัวอย่างพาดหัว")
        l2 = p.get("sample_line2", "ข้อความรองทดสอบ")

        sub_html = ""
        if p.get("auto_subvariants"):
            sub_items = []
            for sv_id, sv in p["auto_subvariants"].items():
                best = ", ".join(sv.get("best_for", [])[:4])
                sub_items.append(f"""
                <div class="ribbon-sv-card" onclick="pickPreset('{_esc(pid)} ({_esc(sv_id)})', '{_esc(def_font)}')" title="คลิกเพื่อเลือกโทนสีย่อยนี้">
                  <div class="ribbon-sv-stage">
                    <span class="rsv-hl" style="color:{_esc(sv['headline'])}; -webkit-text-stroke: 1.5px {_esc(sv['stroke'])};">ลดแรง!</span>
                    <span class="rsv-bar" style="background:{_esc(sv['ribbon_bg'])}; color:{_esc(sv['ribbon_ink'])};">{_esc(sv_id)}</span>
                    <span class="rsv-badge" style="background:{_esc(sv['badge_bg'])}; color:#fff;">✓</span>
                  </div>
                  <div class="rsv-meta">{_esc(best)}</div>
                </div>
                """)
            sub_html = f"""
            <div class="subvariants-box">
              <div class="sub-label">6 โทนสีย่อย Auto-Match (ระบบเลือกให้อัตโนมัติตามหมวดสินค้า หรือคลิกเลือกเองได้เลย):</div>
              <div class="ribbon-sv-grid">{''.join(sub_items)}</div>
            </div>
            """

        cards.append(f"""
        <div class="preset-card" data-preset-id="{_esc(pid)}">
          <div class="preset-stage eff-{_esc(eff)}">
            <div class="preset-l1 live-l1" style="font-family:'{_esc(def_font)}', 'Noto Sans Thai', sans-serif;" data-default="{_esc(l1)}">{_esc(l1)}</div>
            <div class="preset-l2 live-l2" style="font-family:'{_esc(sec_font or def_font)}', 'Noto Sans Thai', sans-serif;" data-default="{_esc(l2)}">{_esc(l2)}</div>
          </div>
          <div class="preset-info">
            <div class="preset-head">
              <strong>{_esc(p.get('label_th', pid))}</strong>
              <code>{_esc(pid)}</code>
            </div>
            <p class="preset-desc">{_esc(p.get('description', ''))}</p>
            <div class="preset-fonts">ฟอนต์หลัก: <code>{_esc(def_font)}</code> {f'• ฟอนต์รอง: <code>{_esc(sec_font)}</code>' if sec_font else ''}</div>
            {sub_html}
            <div class="card-actions">
              <button type="button" class="pick-btn" onclick="pickPreset('{_esc(pid)}', '{_esc(def_font)}')">+ เลือกสไตล์ตัวอักษรนี้</button>
              <button type="button" class="copy-mini-btn" onclick="copyText('{_esc(pid)}', this)">Copy ID</button>
            </div>
          </div>
        </div>
        """)
    return "\n".join(cards)


def _render_font_cards(fonts: List[Dict[str, Any]]) -> str:
    cards = []
    for f in fonts:
        name = f["name"]
        css_family = f.get("alias") or name
        cat = f.get("category", "clean_sans")
        cat_th = FONT_CAT_LABELS_TH.get(cat, cat)
        moods = f.get("mood", [])
        mood_str = " • ".join(moods[:5])
        search_blob = f"{name} {cat} {cat_th} {' '.join(moods)}".lower()

        cards.append(f"""
        <div class="font-card" data-font-cat="{_esc(cat)}" data-search="{_esc(search_blob)}">
          <div class="font-card-top">
            <span class="font-name">{_esc(name)}</span>
            <span class="cat-pill">{_esc(cat_th)}</span>
          </div>
          <div class="font-sample live-font-sample" style="font-family:'{_esc(css_family)}', 'Noto Sans Thai', sans-serif;">
            ทันโลก AI 2569 — คมชัด อ่านง่ายทุกจอ
          </div>
          <div class="font-moods">{_esc(mood_str)}</div>
          <div class="card-actions">
            <button type="button" class="pick-btn" onclick="pickFont('{_esc(name)}')">+ เลือกฟอนต์นี้</button>
            <button type="button" class="copy-mini-btn" onclick="copyText('{_esc(name)}', this)">Copy ชื่อ</button>
          </div>
        </div>
        """)
    return "\n".join(cards)


def _render_template_cards(templates: List[Dict[str, Any]]) -> str:
    cards = []
    for tpl in templates:
        tid = tpl["id"]
        info = TEMPLATE_DESCRIPTIONS.get(tid, {"th": tid.replace("_", " ").title(), "use": "HyperFrames Motion Graphics Overlay"})
        cards.append(f"""
        <div class="tpl-card" data-tpl-id="{_esc(tid)}">
          <div class="tpl-top">
            <code>{_esc(tid)}</code>
            <span class="src-pill">{_esc(tpl.get('skill', ''))}</span>
          </div>
          <div class="tpl-name">{_esc(info['th'])}</div>
          <div class="tpl-use">เหมาะกับ: {_esc(info['use'])}</div>
          <div class="card-actions">
            <button type="button" class="pick-btn" onclick="toggleTemplate('{_esc(tid)}', this)">+ เพิ่มการ์ดนี้</button>
          </div>
        </div>
        """)
    return "\n".join(cards)


def build_catalog_html(out_path: Path = DEFAULT_OUT) -> Path:
    themes = _enrich_themes()
    templates = style_registry.scan_templates()
    fonts_data = _load_fonts_data()
    fonts = fonts_data.get("fonts", [])
    presets = fonts_data.get("presets", [])

    # Categories present in themes
    theme_cats = sorted({t.get("category", "general") for t in themes})
    cat_buttons = ['<button type="button" class="flt-btn on" data-cat="all" onclick="filterThemeCat(\'all\', this)">ทุกหมวด</button>']
    for cat in theme_cats:
        lbl = CATEGORY_LABELS_TH.get(cat, cat)
        cat_buttons.append(f'<button type="button" class="flt-btn" data-cat="{_esc(cat)}" onclick="filterThemeCat(\'{_esc(cat)}\', this)">{_esc(lbl)}</button>')

    font_cats = sorted({f.get("category", "clean_sans") for f in fonts})
    fcat_buttons = ['<button type="button" class="flt-btn on" data-fcat="all" onclick="filterFontCat(\'all\', this)">ทุกแนว ({len(fonts)})</button>'.replace("{len(fonts)}", str(len(fonts)))]
    for fc in font_cats:
        lbl = FONT_CAT_LABELS_TH.get(fc, fc)
        fcat_buttons.append(f'<button type="button" class="flt-btn" data-fcat="{_esc(fc)}" onclick="filterFontCat(\'{_esc(fc)}\', this)">{_esc(lbl)}</button>')

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    google_fonts_links = _build_google_fonts_link(fonts)

    core_skills = [s for s in CORE_SKILLS if s["group"] == "core"]
    comp_skills = [s for s in CORE_SKILLS if s["group"] == "companion"]

    html_doc = f"""<!doctype html>
<html lang="th" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Antigravity Visual Style &amp; Video Skill Catalog</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{google_fonts_links}
<style>
:root{{--bg:#f6f6f8;--card:#ffffff;--card2:#f9f9fb;--ink:#16171b;--muted:#5d6068;--line:#e3e3e8;--gold:#b8923c;--gold-l:#f6edd3;--code:#f0f0f3;--q:#fbf6e6;--accent:#e07a18}}
:root[data-theme=dark]{{--bg:#0c0d11;--card:#14161d;--card2:#1a1d27;--ink:#eceef5;--muted:#9aa0b0;--line:#262936;--gold:#d9b560;--gold-l:#2a2415;--code:#1f222e;--q:#201c11;--accent:#f59e0b}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:'Anuphan','Noto Sans Thai',system-ui,sans-serif;line-height:1.7;font-size:15.5px;padding-bottom:110px}}
.wrap{{max-width:1380px;margin:0 auto;padding:24px 56px 60px 18px;display:grid;grid-template-columns:235px minmax(0,1fr);gap:28px;transition:grid-template-columns .2s ease}}
body.toc-hidden .wrap{{grid-template-columns:minmax(0,1fr);gap:0;padding-left:56px}}
body.toc-hidden nav{{display:none}}
nav{{position:sticky;top:18px;align-self:start;max-height:calc(100vh - 36px);overflow:auto;font-size:13.5px;line-height:1.45}}
.nav-head{{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;padding-right:4px}}
nav b{{display:block;font-family:'IBM Plex Mono',monospace;font-size:11px;letter-spacing:.14em;color:var(--gold);margin:0}}
.toc-icon-btn{{width:28px;height:28px;padding:0;display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--line);background:var(--card2);color:var(--muted);border-radius:8px;cursor:pointer;transition:.15s;flex-shrink:0}}
.toc-icon-btn:hover{{border-color:var(--gold);color:var(--gold);background:var(--gold-l)}}
.toc-icon-btn svg{{width:15px;height:15px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
#toc-open-btn{{position:fixed;left:10px;top:18px;width:36px;height:36px;padding:0;display:none;align-items:center;justify-content:center;border:1px solid var(--line);background:var(--card);color:var(--gold);border-radius:10px;cursor:pointer;z-index:920;box-shadow:0 4px 14px rgba(0,0,0,.28);transition:.15s}}
#toc-open-btn:hover{{border-color:var(--gold);background:var(--gold);color:#111}}
#toc-open-btn svg{{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
body.toc-hidden #toc-open-btn{{display:inline-flex}}
nav a{{display:block;padding:6px 10px;border-left:2px solid var(--line);color:var(--muted);text-decoration:none;border-radius:0 8px 8px 0;transition:.15s}}
nav a.l3{{padding-left:20px;font-size:12.5px}}
nav a:hover,nav a.on{{border-color:var(--gold);color:var(--ink);background:var(--gold-l)}}
@media(max-width:1020px){{.wrap,body.toc-hidden .wrap{{grid-template-columns:1fr;padding-left:54px}}nav{{display:none}}#toc-open-btn{{display:inline-flex}}body.toc-mobile-open #toc-open-btn{{display:none}}body.toc-mobile-open nav{{display:block;position:fixed;left:0;top:0;bottom:0;width:270px;max-height:100vh;background:var(--card);border-right:1px solid var(--line);padding:18px 14px 120px;z-index:930;box-shadow:8px 0 32px rgba(0,0,0,.55)}}}}
article{{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:clamp(20px,3.2vw,40px);min-width:0}}
h1{{font-size:clamp(26px,3.6vw,36px);line-height:1.25;margin:0 0 10px;font-weight:700}}
h2{{font-size:clamp(20px,2.5vw,25px);margin:2.1em 0 .6em;padding-top:1.1em;border-top:1px solid var(--line);font-weight:700;scroll-margin-top:18px}}
h3{{font-size:18px;margin:1.4em 0 .5em;color:var(--gold);font-weight:600;scroll-margin-top:18px}}
blockquote{{margin:1em 0 1.4em;padding:12px 18px;background:var(--q);border-left:4px solid var(--gold);border-radius:0 12px 12px 0;font-size:14.5px}}
code{{font-family:'IBM Plex Mono',monospace;font-size:.86em;background:var(--code);padding:2px 6px;border-radius:6px}}
.stats-row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:12px;margin:16px 0 8px}}
.stat-box{{background:var(--card2);border:1px solid var(--line);border-radius:14px;padding:12px 16px}}
.stat-num{{font-size:26px;font-weight:800;color:var(--gold);line-height:1.1;font-family:'IBM Plex Mono',monospace}}
.stat-lbl{{font-size:12.5px;color:var(--muted);margin-top:4px}}

/* Tables */
.tw{{overflow-x:auto;margin:1em 0;border:1px solid var(--line);border-radius:12px}}
table{{border-collapse:collapse;width:100%;font-size:14px;min-width:640px}}
th,td{{border-bottom:1px solid var(--line);border-right:1px solid var(--line);padding:9px 12px;vertical-align:top;text-align:left}}
th:last-child,td:last-child{{border-right:0}}
tr:last-child td{{border-bottom:0}}
th{{background:var(--gold-l);font-weight:600}}

/* Filter Bars */
.toolbar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:12px 0 16px;padding:12px;background:var(--card2);border:1px solid var(--line);border-radius:14px}}
.flt-btn{{border:1px solid var(--line);background:var(--card);color:var(--muted);padding:5px 11px;border-radius:99px;font:inherit;font-size:12.5px;cursor:pointer;transition:.15s}}
.flt-btn:hover{{border-color:var(--gold);color:var(--ink)}}
.flt-btn.on{{background:var(--gold);color:#111;border-color:var(--gold);font-weight:600}}
.search-inp{{flex:1;min-width:200px;background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:99px;padding:6px 14px;font:inherit;font-size:13.5px;outline:none}}
.search-inp:focus{{border-color:var(--gold)}}
.live-tester{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:12px 0 16px;padding:12px 14px;background:var(--card2);border:1px solid var(--line);border-radius:14px}}
.live-tester label{{font-size:13px;color:var(--gold);font-weight:600}}

/* Grids */
.skills-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-top:12px}}
.themes-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(355px,1fr));gap:18px;margin-top:12px}}
.presets-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:16px;margin-top:12px}}
.fonts-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px;margin-top:12px}}
.tpl-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;margin-top:12px}}

/* Skill Cards */
.skill-card{{background:var(--card2);border:1px solid var(--line);border-top:3px solid var(--card-acc,var(--gold));border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:8px}}
.skill-head{{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}}
.badge{{font-family:'IBM Plex Mono',monospace;font-size:10.5px;font-weight:700;padding:3px 8px;border-radius:99px;letter-spacing:.05em}}
.badge-core{{background:#2563eb22;color:#60a5fa;border:1px solid #2563eb55}}
.badge-comp{{background:#10b98122;color:#34d399;border:1px solid #10b98155}}
.meta-chip{{font-size:11.5px;color:var(--muted);font-family:'IBM Plex Mono',monospace}}
.skill-title{{font-size:16.5px;font-weight:700;line-height:1.35}}
.skill-slug{{font-size:12.5px;color:var(--muted)}}
.skill-desc,.skill-inputs{{margin:0;font-size:13.5px;color:var(--ink)}}
.skill-inputs{{color:var(--muted);font-size:12.8px}}
.sub-presets-wrap{{margin-top:4px;padding-top:8px;border-top:1px dashed var(--line)}}
.sub-label{{font-size:11.8px;color:var(--gold);margin-bottom:6px;font-weight:600}}
.sub-presets{{display:flex;flex-wrap:wrap;gap:6px}}
.sub-preset-pill{{display:inline-flex;align-items:center;gap:4px;background:var(--card);border:1px solid var(--line);padding:3px 8px;border-radius:99px;font-size:11.5px}}
.mini-dot{{width:10px;height:10px;border-radius:50%;display:inline-block;border:1px solid rgba(255,255,255,.25)}}

/* Theme Cards */
.theme-card{{background:var(--card2);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}}
.theme-visual-row{{display:grid;grid-template-columns:1fr;gap:0;border-bottom:1px solid var(--line)}}
.theme-visual-row.has-ref{{grid-template-columns:1.25fr .95fr}}
.theme-mockup{{padding:14px;min-height:152px;display:flex;flex-direction:column;justify-content:space-between;gap:10px}}
.mock-top{{display:flex;justify-content:space-between;align-items:center}}
.mock-pill{{font-family:'IBM Plex Mono',monospace;font-size:10px;font-weight:700;padding:2px 8px;border-radius:99px}}
.mock-dots{{display:flex;gap:5px}}
.mock-dots i{{width:12px;height:12px;border-radius:50%;display:inline-block;border:1px solid rgba(255,255,255,.35)}}
.mock-headline{{font-size:19px;font-weight:800;line-height:1.2}}
.mock-card{{padding:8px 10px;border-radius:8px;font-size:12px}}
.mock-card-title{{font-weight:700;font-size:12.5px}}
.mock-card-sub{{font-size:11px;font-family:'IBM Plex Mono',monospace;margin-top:2px}}
.theme-ref-wrap{{position:relative;cursor:zoom-in;background:#000;overflow:hidden;min-height:152px;max-height:190px;display:flex;align-items:center;justify-content:center}}
.theme-ref-wrap img{{width:100%;height:100%;object-fit:cover;display:block;transition:.2s}}
.theme-ref-wrap:hover img{{transform:scale(1.04)}}
.ref-tag{{position:absolute;bottom:6px;right:6px;background:rgba(0,0,0,.78);color:#fff;font-size:10.5px;padding:2px 7px;border-radius:6px}}
.theme-body{{padding:14px;display:flex;flex-direction:column;gap:8px;flex:1}}
.theme-meta-row{{display:flex;flex-wrap:wrap;gap:6px;align-items:center}}
.theme-id-code{{font-weight:600;color:var(--gold)}}
.cat-pill,.src-pill{{font-size:11px;padding:2px 8px;border-radius:99px;background:var(--card);border:1px solid var(--line);color:var(--muted)}}
.theme-name{{font-size:15.5px;font-weight:700;line-height:1.3}}
.theme-desc{{margin:0;font-size:13px;color:var(--muted);line-height:1.55}}
.theme-font-note{{font-size:12px;color:var(--ink)}}
.swatches-grid{{display:flex;flex-wrap:wrap;gap:6px;margin-top:2px}}
.swatch{{display:inline-flex;align-items:center;gap:5px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:3px 7px;cursor:pointer;color:var(--ink);font:inherit;font-size:11px;transition:.12s}}
.swatch:hover{{border-color:var(--gold);transform:translateY(-1px)}}
.swatch-dot{{width:13px;height:13px;border-radius:4px;border:1px solid rgba(128,128,128,.4);flex-shrink:0}}
.swatch-lbl{{color:var(--muted);font-size:10.5px}}
.swatch-hex{{font-family:'IBM Plex Mono',monospace;font-size:10.5px}}

/* Text Style Presets */
.preset-card{{background:var(--card2);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}}
.preset-stage{{min-height:136px;padding:18px 16px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:8px;background:radial-gradient(circle at 50% 30%,#1e2436,#0b0d14)}}
.preset-l1{{font-size:24px;font-weight:800;line-height:1.25}}
.preset-l2{{font-size:16px;font-weight:600;line-height:1.3}}
/* 8 Preset Visual Styles */
.eff-clean_drop_shadow .preset-l1{{color:#ffffff;text-shadow:0 4px 16px rgba(0,0,0,.65)}}
.eff-clean_drop_shadow .preset-l2{{color:#93c5fd;font-size:14.5px}}
.eff-condensed_white_pill .preset-l1{{color:#fde047;letter-spacing:.03em;text-transform:uppercase;text-shadow:0 3px 10px rgba(0,0,0,.8)}}
.eff-condensed_white_pill .preset-l2{{background:#ffffff;color:#0f172a;padding:4px 14px;border-radius:99px;font-weight:700;font-size:14px}}
.eff-double_stroke_fire .preset-l1{{color:#ffffff;-webkit-text-stroke:1.5px #111827;text-shadow:0 0 0 #111,0 3px 0 #f59e0b,0 5px 12px #dc2626}}
.eff-double_stroke_fire .preset-l2{{color:#fde047;text-shadow:0 2px 6px rgba(0,0,0,.9)}}
.eff-neon_red_impact{{background:radial-gradient(circle at 50% 40%,#2a0a10,#09090d)}}
.eff-neon_red_impact .preset-l1{{color:#ffffff;text-shadow:0 0 12px rgba(255,255,255,.45)}}
.eff-neon_red_impact .preset-l2{{color:#ff3b3b;font-size:21px;font-weight:800;text-shadow:0 0 14px rgba(239,68,68,.9),0 0 28px rgba(239,68,68,.6)}}
.eff-variety_brush_glow .preset-l1{{color:#ffffff;text-shadow:0 4px 16px rgba(220,38,38,.85)}}
.eff-variety_brush_glow .preset-l2{{color:#fca5a5;font-size:20px;text-shadow:0 2px 10px rgba(220,38,38,.8)}}
.eff-luxury_editorial{{background:linear-gradient(135deg,#111318,#1c1914)}}
.eff-luxury_editorial .preset-l1{{color:#f5ebd6;font-weight:700;letter-spacing:.02em}}
.eff-luxury_editorial .preset-l2{{color:#d9b560;font-size:12.5px;letter-spacing:.18em;text-transform:uppercase}}
.eff-tricolor_business_hook{{background:#0a0a0c}}
.eff-tricolor_business_hook .preset-l1{{color:#facc15;font-weight:800}}
.eff-tricolor_business_hook .preset-l2{{color:#ef4444;font-weight:700;background:rgba(255,255,255,.06);padding:2px 10px;border-radius:6px}}
.eff-ecommerce_ribbon_sticker{{background:linear-gradient(135deg,#2a1006,#120906)}}
.eff-ecommerce_ribbon_sticker .preset-l1{{color:#fde047;font-style:italic;font-weight:900;-webkit-text-stroke:1.4px #111827;text-shadow:0 4px 0 #111827}}
.eff-ecommerce_ribbon_sticker .preset-l2{{background:#dc2626;color:#fff;padding:4px 16px;border-radius:6px;transform:rotate(-2deg);font-weight:700;box-shadow:0 4px 12px rgba(0,0,0,.5)}}

.preset-info{{padding:14px;display:flex;flex-direction:column;gap:7px;flex:1}}
.preset-head{{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}}
.preset-desc{{margin:0;font-size:13px;color:var(--muted)}}
.preset-fonts{{font-size:12px;color:var(--ink)}}
.subvariants-box{{margin-top:6px;padding-top:8px;border-top:1px dashed var(--line)}}
.ribbon-sv-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}}
.ribbon-sv-card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:7px;cursor:pointer;transition:.12s}}
.ribbon-sv-card:hover{{border-color:var(--gold)}}
.ribbon-sv-stage{{display:flex;align-items:center;gap:5px;flex-wrap:wrap;margin-bottom:4px}}
.rsv-hl{{font-weight:900;font-style:italic;font-size:13px}}
.rsv-bar{{font-size:10.5px;font-weight:700;padding:1px 6px;border-radius:4px;font-family:'IBM Plex Mono',monospace}}
.rsv-badge{{font-size:10px;font-weight:800;width:16px;height:16px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center}}
.rsv-meta{{font-size:10.5px;color:var(--muted);line-height:1.3}}

/* Fonts */
.font-card{{background:var(--card2);border:1px solid var(--line);border-radius:14px;padding:13px;display:flex;flex-direction:column;gap:8px}}
.font-card-top{{display:flex;justify-content:space-between;align-items:center;gap:6px}}
.font-name{{font-weight:700;font-size:14.5px}}
.font-sample{{font-size:21px;line-height:1.45;padding:10px 12px;background:var(--card);border:1px solid var(--line);border-radius:10px;min-height:68px;display:flex;align-items:center}}
.font-moods{{font-size:11.5px;color:var(--muted)}}

/* Templates */
.tpl-card{{background:var(--card2);border:1px solid var(--line);border-radius:14px;padding:13px;display:flex;flex-direction:column;gap:6px}}
.tpl-top{{display:flex;justify-content:space-between;align-items:center;gap:6px}}
.tpl-name{{font-weight:700;font-size:14px}}
.tpl-use{{font-size:12.5px;color:var(--muted)}}

/* Action Buttons */
.card-actions{{display:flex;gap:8px;margin-top:auto;padding-top:6px}}
.pick-btn{{flex:1;background:var(--gold-l);color:var(--ink);border:1px solid var(--gold);border-radius:9px;padding:6px 10px;font:inherit;font-size:12.5px;font-weight:600;cursor:pointer;transition:.15s}}
.pick-btn:hover,.pick-btn.active{{background:var(--gold);color:#111}}
.copy-mini-btn{{background:var(--card);color:var(--muted);border:1px solid var(--line);border-radius:9px;padding:6px 10px;font:inherit;font-size:12px;cursor:pointer}}
.copy-mini-btn:hover{{border-color:var(--gold);color:var(--ink)}}

/* Sticky Combo Builder Bar */
.combo-bar{{position:fixed;left:16px;right:16px;bottom:14px;max-width:1240px;margin:0 auto;background:var(--card);border:1.5px solid var(--gold);border-radius:16px;padding:10px 16px;box-shadow:0 12px 32px rgba(0,0,0,.45);display:flex;flex-wrap:wrap;align-items:center;gap:10px;z-index:900}}
.combo-title{{font-size:12.5px;font-weight:700;color:var(--gold);white-space:nowrap}}
.combo-chips{{display:flex;flex-wrap:wrap;gap:6px;flex:1;min-width:220px}}
.combo-chip{{display:inline-flex;align-items:center;gap:5px;background:var(--card2);border:1px solid var(--line);border-radius:99px;padding:3px 10px;font-size:12px}}
.combo-chip b{{color:var(--gold);font-weight:600}}
.combo-chip button{{background:none;border:0;color:var(--muted);cursor:pointer;font-size:13px;padding:0 2px}}
.combo-chip button:hover{{color:#ef4444}}
.combo-actions{{display:flex;gap:8px;align-items:center}}
.combo-copy{{background:var(--gold);color:#111;border:0;border-radius:10px;padding:8px 16px;font:inherit;font-size:13px;font-weight:700;cursor:pointer;white-space:nowrap}}
.combo-copy:hover{{filter:brightness(1.08)}}
.combo-clear{{background:var(--card2);color:var(--muted);border:1px solid var(--line);border-radius:10px;padding:8px 11px;font:inherit;font-size:12.5px;cursor:pointer}}

/* Floating Theme Icon Button & Lightbox & Toast */
#tt{{position:fixed;right:12px;top:18px;width:36px;height:36px;padding:0;display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--line);background:var(--card);color:var(--gold);border-radius:10px;cursor:pointer;z-index:920;box-shadow:0 4px 14px rgba(0,0,0,.28);transition:.15s}}
#tt:hover{{border-color:var(--gold);background:var(--gold);color:#111}}
#tt svg{{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
#tt .ico-moon{{display:none}}
:root[data-theme=light] #tt .ico-sun{{display:none}}
:root[data-theme=light] #tt .ico-moon{{display:block}}
#lightbox{{position:fixed;inset:0;background:rgba(0,0,0,.86);display:none;align-items:center;justify-content:center;flex-direction:column;gap:12px;z-index:1000;padding:24px;cursor:zoom-out}}
#lightbox.show{{display:flex}}
#lightbox img{{max-width:92vw;max-height:82vh;border-radius:12px;border:2px solid var(--gold);box-shadow:0 20px 60px rgba(0,0,0,.7)}}
#lightbox .lb-cap{{color:#fff;font-size:14px;background:rgba(0,0,0,.6);padding:6px 14px;border-radius:99px}}
#toast{{position:fixed;top:64px;right:18px;background:var(--gold);color:#111;font-weight:700;font-size:13px;padding:8px 16px;border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.35);opacity:0;pointer-events:none;transition:.2s;z-index:950}}
#toast.show{{opacity:1;transform:translateY(0)}}
.hidden{{display:none !important}}
@media print{{nav,#tt,#toc-open-btn,.toc-icon-btn,.combo-bar{{display:none}}.wrap{{display:block;padding:12px}}article{{border:0;padding:0}}}}
</style>
</head>
<body>
<button id="toc-open-btn" type="button" title="แสดงสารบัญ" aria-label="แสดงสารบัญ" onclick="toggleToc(true)">
  <svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/><path d="m14 9 3 3-3 3"/></svg>
</button>
<button id="tt" type="button" title="สลับโหมดสว่าง / โหมดมืด" aria-label="สลับโหมดสว่าง / โหมดมืด">
  <svg class="ico-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
  <svg class="ico-moon" viewBox="0 0 24 24"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
</button>
<div id="toast">คัดลอกแล้ว!</div>
<div id="lightbox" onclick="this.classList.remove('show')">
  <img id="lb-img" src="" alt="">
  <div class="lb-cap" id="lb-cap"></div>
</div>

<div class="wrap">
<nav>
  <div class="nav-head">
    <b>CONTENTS • สารบัญ</b>
    <button type="button" class="toc-icon-btn" title="ซ่อนสารบัญ" aria-label="ซ่อนสารบัญ" onclick="toggleToc(false)">
      <svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/><path d="m16 15-3-3 3-3"/></svg>
    </button>
  </div>
  <a class="l2" href="#s1">1. คู่มือเลือกสไตล์ด่วน</a>
  <a class="l2" href="#s2">2. Video &amp; Reel Skills</a>
  <a class="l3" href="#s2a">5 Pipeline หลัก</a>
  <a class="l3" href="#s2b">4 ซีนเสริม (0-Credit)</a>
  <a class="l2" href="#s3">3. Themes &amp; โทนสี ({len(themes)})</a>
  <a class="l2" href="#s4">4. Text Style Presets ({len(presets)})</a>
  <a class="l2" href="#s5">5. ฟอนต์ไทย ({len(fonts)} ฟอนต์)</a>
  <a class="l2" href="#s6">6. การ์ด &amp; Overlays ({len(templates)})</a>
</nav>

<article>
  <h1>Antigravity Studio — Visual Style &amp; Video Catalog</h1>
  <blockquote>
    <p><strong>แคตตาล็อกรวมทุก Video Skill, Theme, โทนสี, สไตล์ตัวอักษร, ฟอนต์ไทย และการ์ดกราฟิกที่ติดตั้งในเครื่อง</strong><br>
    กดปุ่ม <strong>+ เลือกใส่ Combo</strong> บนการ์ดที่ถูกใจ แล้วกด <strong>Copy คำสั่งพร้อมใช้</strong> ที่แถบด้านล่างเพื่อส่งให้ Antigravity เริ่มสร้างงานได้ทันที • อัปเดตล่าสุด: <code>{now_str}</code> (อัปเดตอัตโนมัติทุกครั้งที่ลงทะเบียนธีมใหม่)</p>
  </blockquote>

  <div class="stats-row">
    <div class="stat-box"><div class="stat-num">{len(CORE_SKILLS)}</div><div class="stat-lbl">Video &amp; Reel Skills</div></div>
    <div class="stat-box"><div class="stat-num">{len(themes)}</div><div class="stat-lbl">Registered Themes</div></div>
    <div class="stat-box"><div class="stat-num">{len(presets)}</div><div class="stat-lbl">Text Style Presets</div></div>
    <div class="stat-box"><div class="stat-num">{len(fonts)}</div><div class="stat-lbl">Thai Google Fonts</div></div>
    <div class="stat-box"><div class="stat-num">{len(templates)}</div><div class="stat-lbl">Card &amp; Overlay Templates</div></div>
  </div>

  <h2 id="s1">1. คู่มือเลือกสไตล์ด่วน (Quick Decision Matrix)</h2>
  <div class="tw">
    <table>
      <thead>
        <tr>
          <th>อยากทำผลงานแบบไหน?</th>
          <th>Skill ที่แนะนำ</th>
          <th>Theme / โทนสีที่เข้ากัน</th>
          <th>Text Style แนะนำ</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><strong>รีวิวแกดเจ็ต / แกะกล่อง / เทียบสเปก</strong></td>
          <td><code>gadget-review-studio</code></td>
          <td><code>freshz_clean</code>, <code>bright_minimal_prompt</code>, <code>fam_minimal_studio</code></td>
          <td><code>clean_tech</code></td>
        </tr>
        <tr>
          <td><strong>จัดอันดับ Top-N / เทียบหลายรุ่น</strong></td>
          <td><code>gadget-review-studio</code></td>
          <td><code>peak_picks_orange_roundup</code>, <code>ctr_highspeed_neon</code></td>
          <td><code>creator_condensed</code></td>
        </tr>
        <tr>
          <td><strong>คลิปขายของสั้น Shopee / TikTok ป้ายยา</strong></td>
          <td><code>shopee-affiliate-video</code></td>
          <td><code>shopee</code>, <code>warm_kitchen_product_ad</code>, <code>ember_orange_ebook_promo</code></td>
          <td><code>ecommerce_ribbon_sticker</code></td>
        </tr>
        <tr>
          <td><strong>ข่าวเทค / เคสธุรกิจ 9:16 (สไตล์ One-Person Company)</strong></td>
          <td><code>paul-kimmy-netflix-doc</code></td>
          <td><code>tech_biz_tricolor_reel</code> (Full-Bleed 9:16 แนะนำใน Interactive)</td>
          <td><code>business_tricolor_hook</code></td>
        </tr>
        <tr>
          <td><strong>สารคดี / ข่าวเจาะลึก / คดีปริศนา / สแกม</strong></td>
          <td><code>paul-kimmy-netflix-doc</code></td>
          <td><code>netflix</code>, <code>news_cyber_cobalt_cover</code></td>
          <td><code>editorial_serif</code> / <code>viral_double_stroke</code></td>
        </tr>
        <tr>
          <td><strong>เล่าเรื่องอลังการ / สงคราม AI / What If</strong></td>
          <td><code>ww-marvel-epic</code></td>
          <td><code>marvel</code> (4 โทน: doom_emerald, crimson_blast, storm_cyan, multiverse_void)</td>
          <td><code>sports_impact_glow</code></td>
        </tr>
        <tr>
          <td><strong>รีวิวโปรแกรม / สอนใช้เครื่องมือ AI / GitHub / Web App</strong></td>
          <td><code>github-skill-tutorial-video</code></td>
          <td><code>cyber_indigo</code>, <code>creator_cream</code></td>
          <td><code>clean_tech</code> / <code>business_tricolor_hook</code></td>
        </tr>
        <tr>
          <td><strong>คลิปสั้นอธิบายความรู้ 9:16 (ไม่ต้องใช้เครดิตสร้างวิดีโอ)</strong></td>
          <td><code>tech-neon-breakdown-reel</code> / <code>3d-tech-explainer-reel</code> / <code>cutaway-lab-reel</code> / <code>thai-geo-story-reel</code></td>
          <td>ใช้ DNA เฉพาะตัวของแต่ละสกิล (Dark-Neon / 3D WebGL / Drafting Board / แผนที่ไทย)</td>
          <td><code>clean_tech</code> / <code>editorial_serif</code></td>
        </tr>
      </tbody>
    </table>
  </div>

  <h2 id="s2">2. Video &amp; Reel Skills ({len(CORE_SKILLS)} สกิล)</h2>
  <h3 id="s2a">2.1 Core Video Pipelines (5 สกิลหลัก)</h3>
  <div class="skills-grid">
    {_render_skill_cards(core_skills)}
  </div>

  <h3 id="s2b">2.2 Companion Visual Reel Skills (4 สกิลซีนเสริม Zero-Credit)</h3>
  <p style="color:var(--muted);margin-top:0">สามารถสั่งสร้างเดี่ยวๆ เป็นคลิป Reels/TikTok 9:16 หรือสั่ง<strong>แทรกเป็นซีนอธิบายเพิ่มเติม</strong>เข้าไปในคลิปหลัก (เช่น แทรกซีนเทียบสเปกหรือ 3D ผ่าเครื่องเข้าไปในคลิปรีวิวสินค้า) ได้ทันที</p>
  <div class="skills-grid">
    {_render_skill_cards(comp_skills)}
  </div>

  <h2 id="s3">3. Themes &amp; โทนสีทั้งหมด ({len(themes)} ธีม — Live Registry)</h2>
  <p style="color:var(--muted);margin-top:0">คลิกที่ปุ่มสี <strong>HEX</strong> เพื่อคัดลอกโค้ดสีทันที • ธีมที่มีภาพอ้างอิงจริงสามารถคลิกที่รูปเพื่อขยายเต็มจอได้</p>

  <div class="toolbar">
    <button type="button" class="flt-btn on" data-media="all" onclick="filterThemeMedia('all', this)">ทุกสื่อ ({len(themes)})</button>
    <button type="button" class="flt-btn" data-media="video" onclick="filterThemeMedia('video', this)">วิดีโอ (Video)</button>
    <button type="button" class="flt-btn" data-media="image" onclick="filterThemeMedia('image', this)">ภาพนิ่ง (Image)</button>
    <button type="button" class="flt-btn" data-media="both" onclick="filterThemeMedia('both', this)">ใช้ได้ทั้งคู่ (Both)</button>
    <input type="text" class="search-inp" id="theme-search" placeholder="ค้นหาธีม... เช่น netflix, ส้ม, มินิมอล, ข่าว, ebook" oninput="applyThemeFilters()">
  </div>
  <div class="toolbar" style="margin-top:-8px">
    {''.join(cat_buttons)}
  </div>

  <div class="themes-grid" id="themes-grid">
    {_render_theme_cards(themes)}
  </div>

  <h2 id="s4">4. Signature Text Style Presets ({len(presets)} สไตล์ตัวอักษร)</h2>
  <div class="live-tester">
    <label for="preset-l1-inp">ทดลองพิมพ์พาดหัวสดๆ:</label>
    <input type="text" id="preset-l1-inp" class="search-inp" placeholder="บรรทัดที่ 1 (เว้นว่างเพื่อใช้ข้อความตัวอย่างเดิม)" oninput="updatePresetText()">
    <input type="text" id="preset-l2-inp" class="search-inp" placeholder="บรรทัดที่ 2 (ข้อความรอง)" oninput="updatePresetText()">
  </div>
  <div class="presets-grid">
    {_render_text_presets(presets)}
  </div>

  <h2 id="s5">5. ฟอนต์ไทยพร้อมใช้ ({len(fonts)} Thai Google Fonts)</h2>
  <div class="live-tester">
    <label for="font-sample-inp">ทดลองพิมพ์ข้อความดูฟอนต์:</label>
    <input type="text" id="font-sample-inp" class="search-inp" value="ทันโลก AI 2569 — คมชัด อ่านง่ายทุกจอ" oninput="updateFontSamples(this.value)">
    <input type="text" id="font-search-inp" class="search-inp" placeholder="ค้นหาฟอนต์หรืออารมณ์... เช่น สารคดี, น่ารัก, พู่กัน, ไซเบอร์" oninput="applyFontFilters()">
  </div>
  <div class="toolbar" style="margin-top:-8px">
    {''.join(fcat_buttons)}
  </div>
  <div class="fonts-grid" id="fonts-grid">
    {_render_font_cards(fonts)}
  </div>

  <h2 id="s6">6. การ์ด &amp; Motion-Graphics Overlays ({len(templates)} เทมเพลตใช้ร่วมข้ามสกิล)</h2>
  <p style="color:var(--muted);margin-top:0">เทมเพลต HyperFrames ที่สามารถหยิบไปใช้กับ Theme ไหนก็ได้ในข้อ 3</p>
  <div class="tpl-grid">
    {_render_template_cards(templates)}
  </div>
</article>
</div>

<!-- Sticky Combo Prompt Builder -->
<div class="combo-bar" id="combo-bar">
  <div class="combo-title">Combo Builder:</div>
  <div class="combo-chips" id="combo-chips">
    <span style="color:var(--muted);font-size:12.5px">ยังไม่ได้เลือก — กดปุ่ม <strong>+ เลือกใส่ Combo</strong> บนการ์ดด้านบนเพื่อประกอบคำสั่งสั่งงาน</span>
  </div>
  <div class="combo-actions">
    <button type="button" class="combo-clear" onclick="clearCombo()">ล้าง</button>
    <button type="button" class="combo-copy" onclick="copyComboPrompt()">Copy คำสั่งพร้อมใช้</button>
  </div>
</div>

<script>
const state = {{
  skill: null,
  companions: new Set(),
  theme: null,
  preset: null,
  font: null,
  templates: new Set(),
  themeMedia: 'all',
  themeCat: 'all',
  fontCat: 'all'
}};

// Scroll-spy TOC
const links = [...document.querySelectorAll('nav a')];
const io = new IntersectionObserver(es => es.forEach(e => {{
  if (e.isIntersecting) {{
    links.forEach(l => l.classList.toggle('on', l.getAttribute('href') === '#' + e.target.id));
  }}
}}), {{ rootMargin: '-15% 0px -75% 0px' }});
document.querySelectorAll('article h2, article h3').forEach(h => io.observe(h));

// Dark / Light icon toggle (with localStorage persistence)
const ttBtn = document.getElementById('tt');
function applyTheme(mode) {{
  document.documentElement.dataset.theme = mode;
  ttBtn.title = mode === 'dark' ? 'สลับเป็นโหมดสว่าง (Light Mode)' : 'สลับเป็นโหมดมืด (Dark Mode)';
}}
const savedTheme = localStorage.getItem('doc-theme');
applyTheme(savedTheme === 'light' || savedTheme === 'dark' ? savedTheme : (document.documentElement.dataset.theme || 'dark'));
ttBtn.onclick = () => {{
  const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  applyTheme(next);
  localStorage.setItem('doc-theme', next);
}};

// Collapsible TOC Sidebar (Zero-Overlap Icon Toggle + Mobile Drawer)
const mqToc = matchMedia('(max-width:1020px)');
if (!mqToc.matches && localStorage.getItem('toc-hidden') === '1') {{
  document.body.classList.add('toc-hidden');
}}
function toggleToc(show) {{
  if (mqToc.matches) {{
    document.body.classList.toggle('toc-mobile-open', !!show);
  }} else {{
    document.body.classList.toggle('toc-hidden', !show);
    localStorage.setItem('toc-hidden', show ? '0' : '1');
  }}
}}
links.forEach(a => a.addEventListener('click', () => {{
  if (mqToc.matches) document.body.classList.remove('toc-mobile-open');
}}));

// Toast
let toastTimer = null;
function showToast(msg) {{
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 1800);
}}

function copyText(txt, btn) {{
  navigator.clipboard.writeText(txt).then(() => {{
    showToast('คัดลอกแล้ว: ' + txt);
    if (btn && btn.classList.contains('copy-mini-btn')) {{
      const orig = btn.textContent;
      btn.textContent = 'Copied!';
      setTimeout(() => btn.textContent = orig, 1100);
    }}
  }});
}}

function openLightbox(src, cap) {{
  document.getElementById('lb-img').src = src;
  document.getElementById('lb-cap').textContent = cap;
  document.getElementById('lightbox').classList.add('show');
}}

// Theme Filters
function filterThemeMedia(m, btn) {{
  state.themeMedia = m;
  btn.parentElement.querySelectorAll('.flt-btn').forEach(b => b.classList.remove('on'));
  btn.classList.add('on');
  applyThemeFilters();
}}
function filterThemeCat(c, btn) {{
  state.themeCat = c;
  btn.parentElement.querySelectorAll('.flt-btn').forEach(b => b.classList.remove('on'));
  btn.classList.add('on');
  applyThemeFilters();
}}
function applyThemeFilters() {{
  const q = (document.getElementById('theme-search').value || '').trim().toLowerCase();
  document.querySelectorAll('#themes-grid .theme-card').forEach(card => {{
    const m = card.dataset.media;
    const c = card.dataset.category;
    const s = card.dataset.search || '';
    const okMedia = state.themeMedia === 'all' || m === state.themeMedia || (state.themeMedia !== 'both' && m === 'both');
    const okCat = state.themeCat === 'all' || c === state.themeCat;
    const okSearch = !q || s.includes(q);
    card.classList.toggle('hidden', !(okMedia && okCat && okSearch));
  }});
}}

// Live Text Preset Preview
function updatePresetText() {{
  const v1 = document.getElementById('preset-l1-inp').value.trim();
  const v2 = document.getElementById('preset-l2-inp').value.trim();
  document.querySelectorAll('.live-l1').forEach(el => el.textContent = v1 || el.dataset.default);
  document.querySelectorAll('.live-l2').forEach(el => el.textContent = v2 || el.dataset.default);
}}

// Font Filters & Live Preview
function updateFontSamples(val) {{
  const txt = val.trim() || 'ทันโลก AI 2569 — คมชัด อ่านง่ายทุกจอ';
  document.querySelectorAll('.live-font-sample').forEach(el => el.textContent = txt);
}}
function filterFontCat(fc, btn) {{
  state.fontCat = fc;
  btn.parentElement.querySelectorAll('.flt-btn').forEach(b => b.classList.remove('on'));
  btn.classList.add('on');
  applyFontFilters();
}}
function applyFontFilters() {{
  const q = (document.getElementById('font-search-inp').value || '').trim().toLowerCase();
  document.querySelectorAll('#fonts-grid .font-card').forEach(card => {{
    const fc = card.dataset.fontCat;
    const s = card.dataset.search || '';
    const okCat = state.fontCat === 'all' || fc === state.fontCat;
    const okSearch = !q || s.includes(q);
    card.classList.toggle('hidden', !(okCat && okSearch));
  }});
}}

// Combo Builder
function pickSkill(id, defTheme, group, btn) {{
  if (group === 'companion') {{
    if (state.companions.has(id)) {{
      state.companions.delete(id);
      if (btn) btn.classList.remove('active');
      showToast('นำซีนเสริมออก: ' + id);
    }} else {{
      state.companions.add(id);
      if (btn) btn.classList.add('active');
      if (!state.skill && !state.theme && defTheme) state.theme = defTheme;
      showToast('เพิ่มซีนเสริม: ' + id);
    }}
  }} else {{
    state.skill = id;
    document.querySelectorAll('[data-skill-group="core"] .pick-btn').forEach(b => b.classList.remove('active'));
    if (btn) btn.classList.add('active');
    if (!state.theme && defTheme) state.theme = defTheme;
    showToast('เลือกสกิลหลัก: ' + id);
  }}
  renderCombo();
}}
function pickTheme(id) {{
  state.theme = id;
  renderCombo();
  showToast('เลือก Theme: ' + id);
}}
function pickPreset(id, defFont) {{
  state.preset = id;
  if (!state.font && defFont) state.font = defFont;
  renderCombo();
  showToast('เลือก Text Style: ' + id);
}}
function pickFont(name) {{
  state.font = name;
  renderCombo();
  showToast('เลือกฟอนต์: ' + name);
}}
function toggleTemplate(id, btn) {{
  if (state.templates.has(id)) {{
    state.templates.delete(id);
    if (btn) btn.classList.remove('active');
  }} else {{
    state.templates.add(id);
    if (btn) btn.classList.add('active');
  }}
  renderCombo();
}}
function removeComboItem(key, val) {{
  if (key === 'templates') {{
    state.templates.delete(val);
    document.querySelectorAll(`[data-tpl-id="${{val}}"] .pick-btn`).forEach(b => b.classList.remove('active'));
  }} else if (key === 'companions') {{
    state.companions.delete(val);
    document.querySelectorAll(`[data-skill-id="${{val}}"] .pick-btn`).forEach(b => b.classList.remove('active'));
  }} else {{
    if (key === 'skill') {{
      document.querySelectorAll('[data-skill-group="core"] .pick-btn').forEach(b => b.classList.remove('active'));
    }}
    state[key] = null;
  }}
  renderCombo();
}}
function clearCombo() {{
  state.skill = state.theme = state.preset = state.font = null;
  state.companions.clear();
  state.templates.clear();
  document.querySelectorAll('.skill-card .pick-btn, .tpl-card .pick-btn').forEach(b => b.classList.remove('active'));
  renderCombo();
}}
function renderCombo() {{
  const box = document.getElementById('combo-chips');
  const chips = [];
  if (state.skill) chips.push(`<span class="combo-chip"><b>Skill หลัก:</b> ${{state.skill}} <button onclick="removeComboItem('skill')">×</button></span>`);
  state.companions.forEach(c => {{
    chips.push(`<span class="combo-chip"><b>ซีนเสริม:</b> ${{c}} <button onclick="removeComboItem('companions','${{c}}')">×</button></span>`);
  }});
  if (state.theme) chips.push(`<span class="combo-chip"><b>Theme:</b> ${{state.theme}} <button onclick="removeComboItem('theme')">×</button></span>`);
  if (state.preset) chips.push(`<span class="combo-chip"><b>Text:</b> ${{state.preset}} <button onclick="removeComboItem('preset')">×</button></span>`);
  if (state.font) chips.push(`<span class="combo-chip"><b>Font:</b> ${{state.font}} <button onclick="removeComboItem('font')">×</button></span>`);
  state.templates.forEach(t => {{
    chips.push(`<span class="combo-chip"><b>Card:</b> ${{t}} <button onclick="removeComboItem('templates','${{t}}')">×</button></span>`);
  }});
  if (!chips.length) {{
    box.innerHTML = '<span style="color:var(--muted);font-size:12.5px">ยังไม่ได้เลือก — กดปุ่ม <strong>+ เลือกใส่ Combo</strong> บนการ์ดด้านบนเพื่อประกอบคำสั่งสั่งงาน</span>';
  }} else {{
    box.innerHTML = chips.join('');
  }}
}}
function copyComboPrompt() {{
  const parts = [];
  if (state.skill) parts.push(`ใช้สกิลหลัก ${{state.skill}}`);
  if (state.companions.size) {{
    const compList = [...state.companions].join(', ');
    parts.push(state.skill ? `แทรกซีนเสริมจาก ${{compList}}` : `ใช้สกิล ${{compList}}`);
  }}
  if (state.theme) parts.push(`ธีมสี ${{state.theme}}`);
  if (state.preset) parts.push(`สไตล์ตัวอักษร ${{state.preset}}`);
  if (state.font) parts.push(`ฟอนต์ไทย ${{state.font}}`);
  if (state.templates.size) parts.push(`พร้อมการ์ด ${{[...state.templates].join(', ')}}`);
  if (!parts.length) {{
    showToast('กรุณากดเลือกอย่างน้อย 1 รายการก่อนครับ');
    return;
  }}
  const prompt = `สร้างผลงานโดย ${{parts.join(' • ')}} — หัวข้อ/รายละเอียด: [ระบุหัวข้อของคุณที่นี่]`;
  navigator.clipboard.writeText(prompt).then(() => showToast('คัดลอกคำสั่งพร้อมใช้แล้ว! วางในแชตได้เลย'));
}}
</script>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_doc, encoding="utf-8")
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate Interactive Visual Style & Video Skill Catalog HTML")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help=f"Output HTML file path (default: {DEFAULT_OUT})")
    args = ap.parse_args()
    out = build_catalog_html(Path(args.out))
    print(f"[build_catalog_html] Generated interactive catalog -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
