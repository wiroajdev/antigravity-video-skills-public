#!/usr/bin/env python3
"""
Module 3: HyperFrames Themeable Motion Graphics Runner
Part of video-pro-toolkit — shared across all video production skills.

Renders reusable HTML/CSS/GSAP templates (with native Chromium HarfBuzz Thai shaping!)
using HyperFrames CLI (`hyperframes.cmd` on Windows).

Built-in theme presets match our existing video skills:
  - netflix       (paul-kimmy-netflix-doc: obsidian dark, crimson accent, glassmorphic)
  - marvel        (ww-marvel-epic: deep void, emerald/gold metallic, blockbuster slam)
  - shopee        (shopee-affiliate-video: vibrant orange/gold, punchy pop)
  - cyber_indigo  (github-skill-tutorial-video: dark indigo, cyan/violet glow)
  - creator_cream (TarHarit / modern creator: warm grid paper, coral-orange & ink)
  - peak_picks    (Peak Product Picks Top-N roundup: charcoal-navy #1B1E26, signal-orange #F36815, condensed caps)

Usage:
  python hf_render.py --template title_card --theme netflix --aspect 9:16 --duration 3.5 \
    --props '{"badge":"EP.01","title":"ความลับเบื้องหลัง AI","subtitle":"เจาะลึกข้อมูลจริง พ.ศ. 2569"}' \
    --output ./title.mp4

  python hf_render.py --template karaoke_subs --theme creator_cream --aspect 9:16 \
    --karaoke-json ./voice.karaoke.json --output ./subs.mp4
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict

SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = SCRIPT_DIR.parent / "templates"

THEME_PRESETS: Dict[str, Dict[str, str]] = {
    "netflix": {
        "name": "netflix",
        "bg": "#0B0C10",
        "bg_alt": "#14161F",
        "card_bg": "rgba(18, 20, 28, 0.84)",
        "card_border": "rgba(229, 9, 20, 0.45)",
        "ink": "#F8FAFC",
        "ink_muted": "#94A3B8",
        "accent": "#E50914",
        "accent_2": "#F59E0B",
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "font_mono": "'IBM Plex Mono', monospace",
        "grid_color": "rgba(255, 255, 255, 0.04)",
    },
    "marvel": {
        "name": "marvel",
        "bg": "#07090F",
        "bg_alt": "#0D1321",
        "card_bg": "rgba(10, 18, 28, 0.86)",
        "card_border": "rgba(16, 185, 129, 0.55)",
        "ink": "#F8FAFC",
        "ink_muted": "#CBD5E1",
        "accent": "#10B981",
        "accent_2": "#F59E0B",
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "font_mono": "'IBM Plex Mono', monospace",
        "grid_color": "rgba(16, 185, 129, 0.06)",
    },
    "shopee": {
        "name": "shopee",
        "bg": "#1A0A04",
        "bg_alt": "#2B1106",
        "card_bg": "rgba(255, 255, 255, 0.96)",
        "card_border": "rgba(238, 77, 45, 0.85)",
        "ink": "#1E293B",
        "ink_muted": "#64748B",
        "accent": "#EE4D2D",
        "accent_2": "#FACC15",
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "font_mono": "'IBM Plex Mono', monospace",
        "grid_color": "rgba(238, 77, 45, 0.08)",
    },
    "cyber_indigo": {
        "name": "cyber_indigo",
        "bg": "#0A0A1A",
        "bg_alt": "#131332",
        "card_bg": "rgba(19, 19, 50, 0.86)",
        "card_border": "rgba(99, 102, 241, 0.55)",
        "ink": "#F8FAFC",
        "ink_muted": "#A5B4FC",
        "accent": "#6366F1",
        "accent_2": "#22D3EE",
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "font_mono": "'IBM Plex Mono', monospace",
        "grid_color": "rgba(99, 102, 241, 0.07)",
    },
    "creator_cream": {
        "name": "creator_cream",
        "bg": "#F5F2E9",
        "bg_alt": "#ECE7DA",
        "card_bg": "rgba(255, 255, 255, 0.94)",
        "card_border": "rgba(15, 23, 42, 0.16)",
        "ink": "#0F172A",
        "ink_muted": "#475569",
        "accent": "#F05A28",
        "accent_2": "#2563EB",
        "font_display": "'Kanit', 'Noto Sans Thai', sans-serif",
        "font_mono": "'IBM Plex Mono', monospace",
        "grid_color": "rgba(15, 23, 42, 0.06)",
    },
    "peak_picks": {
        "name": "peak_picks",
        "bg": "#1B1E26",
        "bg_alt": "#181920",
        "card_bg": "#222630",
        "card_border": "#F36815",
        "ink": "#F5F3EF",
        "ink_dark": "#1B1E26",
        "ink_muted": "#9AA3B2",
        "accent": "#F36815",
        "accent_2": "#CA5918",
        "pro_green": "#1F9D55",
        "con_red": "#E5432A",
        "font_display": "'Barlow Condensed', 'Kanit', 'Noto Sans Thai', sans-serif",
        "font_body": "'Inter', 'Prompt', 'Noto Sans Thai', sans-serif",
        "font_mono": "'IBM Plex Mono', monospace",
        "grid_color": "rgba(255, 255, 255, 0.04)",
    },
}

ASPECT_MAP = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
}


def find_hyperframes_bin() -> str:
    if os.name == "nt":
        for candidate in ["hyperframes.cmd", "hyperframes"]:
            found = shutil.which(candidate)
            if found:
                return found
    else:
        found = shutil.which("hyperframes")
        if found:
            return found
    raise FileNotFoundError(
        "HyperFrames CLI not found. Install with: npm.cmd install -g hyperframes"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render themeable HyperFrames motion graphics templates."
    )
    parser.add_argument(
        "--template",
        required=True,
        help="Template name (title_card, lower_third, callout_card, karaoke_subs, broll_overlay_beat, news_highlighter, evidence_collage, finance_chart_anim, world_geo_map, satellite_route_map, workflow_pipeline, isometric_stack, case_study_kpi_flow, screen_studio_3d, etc.) or path to .html",
    )
    parser.add_argument(
        "--theme",
        default="cyber_indigo",
        help="Built-in theme preset or any dynamic theme ID discovered by style_registry.py",
    )
    parser.add_argument(
        "--theme-json",
        default=None,
        help="Optional JSON string or file path to override theme tokens",
    )
    parser.add_argument(
        "--theme-file",
        default=None,
        help="Path to JSON file overriding theme tokens (PowerShell-safe alternative to --theme-json)",
    )
    parser.add_argument("--aspect", default="9:16", choices=list(ASPECT_MAP.keys()))
    parser.add_argument("--width", type=int, default=None)
    parser.add_argument("--height", type=int, default=None)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--duration", type=float, default=None, help="Duration in seconds")
    parser.add_argument("--props", default="{}", help="JSON string or path to props JSON file")
    parser.add_argument(
        "--props-file",
        default=None,
        help="Path to props JSON file (PowerShell-safe alternative to --props)",
    )
    parser.add_argument(
        "--karaoke-json",
        default=None,
        help="Path to *.karaoke.json from whisper_sync.py (auto-injects chunks & duration)",
    )
    parser.add_argument(
        "--transparent",
        action="store_true",
        help="Render with transparent background (use .webm or .mov output)",
    )
    parser.add_argument(
        "--font-preset",
        default=None,
        help="Optional Text Style Preset ID from data/thai_google_fonts.json (e.g. viral_double_stroke, sports_impact_glow, brush_dramatic, creator_condensed, editorial_serif)",
    )
    parser.add_argument(
        "--google-font",
        default=None,
        help="Optional Thai Google Font name from data/thai_google_fonts.json (overrides preset/theme display font, e.g. 'Sriracha', 'Mitr', 'Chakra Petch')",
    )
    parser.add_argument("--quality", default="standard", choices=["draft", "standard", "high"])
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--output", required=True, help="Output video path (.mp4 or .webm)")
    parser.add_argument("--keep-temp", action="store_true", help="Keep generated HTML project dir")
    args = parser.parse_args()

    # Locate template
    tpl_path = Path(args.template)
    if not tpl_path.exists():
        tpl_path = TEMPLATES_DIR / f"{args.template}.html"
    if not tpl_path.exists():
        print(f"[ERROR] Template not found: {args.template}", file=sys.stderr)
        return 1

    # Load props (--props-file preferred on Windows PowerShell)
    if args.props_file:
        props: Dict[str, Any] = json.loads(Path(args.props_file).read_text(encoding="utf-8-sig"))
    else:
        props_raw = args.props.strip()
        if Path(props_raw).exists():
            props = json.loads(Path(props_raw).read_text(encoding="utf-8-sig"))
        else:
            props = json.loads(props_raw)

    # Load optional karaoke JSON from whisper_sync.py
    duration = args.duration
    if args.karaoke_json:
        kj = json.loads(Path(args.karaoke_json).read_text(encoding="utf-8-sig"))
        props["karaoke"] = kj
        if duration is None:
            duration = max(1.0, float(kj.get("duration", 5.0)))

    if duration is None:
        duration = 4.0

    # Merge theme (built-in presets untouched; fallback to live style_registry.py for external/new themes)
    if args.theme in THEME_PRESETS:
        theme = dict(THEME_PRESETS[args.theme])
    else:
        if str(SCRIPT_DIR) not in sys.path:
            sys.path.insert(0, str(SCRIPT_DIR))
        import style_registry
        resolved = style_registry.resolve_theme(args.theme)
        if not resolved:
            print(f"[ERROR] Unknown theme '{args.theme}'. Run style_registry.py list to see available themes.", file=sys.stderr)
            return 1
        theme = resolved
    if args.theme_file:
        theme.update(json.loads(Path(args.theme_file).read_text(encoding="utf-8-sig")))
    elif args.theme_json:
        if Path(args.theme_json).exists():
            theme.update(json.loads(Path(args.theme_json).read_text(encoding="utf-8-sig")))
        else:
            theme.update(json.loads(args.theme_json))
    if args.transparent:
        theme["bg"] = "transparent"
        theme["bg_alt"] = "transparent"
        theme["grid_color"] = "transparent"

    w, h = ASPECT_MAP[args.aspect]
    if args.width:
        w = args.width
    if args.height:
        h = args.height

    payload = {
        "width": w,
        "height": h,
        "fps": args.fps,
        "duration": round(float(duration), 3),
        "transparent": bool(args.transparent),
        "theme": theme,
        "props": props,
    }

    # Optional Font & Text Style Preset injection (from data/thai_google_fonts.json)
    extra_head_html = ""
    if args.font_preset or args.google_font:
        cat_path = SCRIPT_DIR.parent / "data" / "thai_google_fonts.json"
        if cat_path.exists():
            cat = json.loads(cat_path.read_text(encoding="utf-8"))
            specs = []
            chosen_font = None
            effect_css = ""
            if args.font_preset:
                for pr in cat.get("presets", []):
                    if pr["id"] == args.font_preset:
                        specs.extend(pr.get("google_specs", []))
                        chosen_font = pr.get("default_font")
                        et = pr.get("effect_type", "")
                        if et == "neon_red_impact":
                            effect_css = "h1, .split-left, .split-right, .w-line1, .cta-title { text-shadow: 0 0 14px rgba(255,30,30,0.9), 0 0 28px rgba(220,38,38,0.75), 0 6px 18px rgba(0,0,0,0.85) !important; }"
                        elif et == "double_stroke_fire":
                            effect_css = "h1, .split-left, .split-right, .w-line1, .cta-title { -webkit-text-stroke: 3px #111111; paint-order: stroke fill; filter: drop-shadow(0 0 8px #F97316) drop-shadow(0 4px 10px rgba(0,0,0,0.8)); }"
                        elif et == "variety_brush_glow":
                            effect_css = ".sub-model, .w-line2, .label-sub { font-family: 'Sriracha', cursive !important; text-shadow: 0 6px 18px rgba(185,28,28,0.75) !important; }"
                        elif et == "tricolor_business_hook":
                            effect_css = "h1, .split-left, .cta-title { color: #F5D042 !important; } .hl, .sub-model, .split-right { color: #EF4444 !important; } .w-line2, .cta-sub { color: #FFFFFF !important; }"
                        elif et == "ecommerce_ribbon_sticker":
                            effect_css = "h1, .split-left, .split-right, .w-line1, .cta-title { font-style: italic !important; color: #FDE047 !important; -webkit-text-stroke: 4px #111827; paint-order: stroke fill; filter: drop-shadow(0 0 3px #FFFFFF) drop-shadow(0 6px 12px rgba(0,0,0,0.65)); }"
                        break
            if args.google_font:
                for f in cat.get("fonts", []):
                    if f["name"].lower() == args.google_font.strip().lower():
                        specs.append(f["google_spec"])
                        chosen_font = f["name"]
                        break
                if not chosen_font:
                    chosen_font = args.google_font.strip()
                    specs.append(chosen_font.replace(" ", "+") + ":wght@400;600;700;800")
            if chosen_font:
                theme["font_display"] = f"'{chosen_font}', 'Noto Sans Thai', sans-serif"
            if specs:
                uniq_specs = list(dict.fromkeys(specs))
                gf_url = "https://fonts.googleapis.com/css2?" + "&".join(f"family={s}" for s in uniq_specs) + "&display=swap"
                extra_head_html = (
                    f'<link rel="stylesheet" href="{gf_url}" />'
                    f"<style>:root {{ --font-display: {theme['font_display']}; }} body {{ font-family: {theme['font_display']}; }} {effect_css}</style>"
                )

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    work_dir = Path(tempfile.mkdtemp(prefix="hf_vpt_"))
    try:
        # Stage any local image paths inside props (e.g. satellite_route_map basemap & polaroids) into work_dir/assets
        assets_dir = work_dir / "assets"
        staged_idx = 0

        def stage_local_asset(raw_path: Any) -> Any:
            nonlocal staged_idx
            if not isinstance(raw_path, str) or not raw_path.strip():
                return raw_path
            if raw_path.startswith(("http://", "https://", "data:", "./assets/")):
                return raw_path
            p_src = Path(raw_path)
            if p_src.exists() and p_src.is_file():
                assets_dir.mkdir(parents=True, exist_ok=True)
                staged_idx += 1
                dst_name = f"asset_{staged_idx}_{p_src.name}"
                shutil.copy2(p_src, assets_dir / dst_name)
                return f"./assets/{dst_name}"
            return raw_path

        if isinstance(props.get("basemap"), dict) and props["basemap"].get("image_path"):
            props["basemap"]["image_path"] = stage_local_asset(props["basemap"]["image_path"])
        for pol in props.get("polaroids", []) if isinstance(props.get("polaroids"), list) else []:
            if isinstance(pol, dict) and pol.get("image"):
                pol["image"] = stage_local_asset(pol["image"])

        html = tpl_path.read_text(encoding="utf-8")
        html = (
            html.replace("__WIDTH__", str(w))
            .replace("__HEIGHT__", str(h))
            .replace("__DURATION__", str(payload["duration"]))
            .replace("__PAYLOAD_JSON__", json.dumps(payload, ensure_ascii=False))
        )
        if extra_head_html and "</head>" in html:
            html = html.replace("</head>", extra_head_html + "\n</head>", 1)

        (work_dir / "index.html").write_text(html, encoding="utf-8")
        # Copy bundled local geo data if referenced by template
        for geo_file in ("world_countries_50m.json", "world_topo_relief.jpg"):
            if geo_file in html:
                geo_src = SCRIPT_DIR.parent / "data" / geo_file
                if geo_src.exists():
                    assets_dir.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(geo_src, assets_dir / geo_file)
        (work_dir / "hyperframes.json").write_text(
            json.dumps(
                {
                    "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                    "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        hf_bin = find_hyperframes_bin()
        cmd = [
            hf_bin,
            "render",
            "--output",
            str(out_path),
            "--fps",
            str(args.fps),
            "--quality",
            args.quality,
            "--workers",
            str(args.workers),
        ]
        if args.transparent:
            ext = out_path.suffix.lower()
            fmt = "mov" if ext == ".mov" else "webm"
            if ext not in (".webm", ".mov"):
                out_path = out_path.with_suffix(".webm")
                cmd[3] = str(out_path)
            cmd.extend(["--format", fmt])

        print(f"[hf_render] Rendering {tpl_path.name} ({w}x{h}, {payload['duration']}s, theme={args.theme})...")
        proc = subprocess.run(cmd, cwd=str(work_dir), capture_output=True, text=True)
        if proc.returncode != 0:
            print("[ERROR] HyperFrames render failed:", file=sys.stderr)
            print(proc.stdout, file=sys.stderr)
            print(proc.stderr, file=sys.stderr)
            return proc.returncode

        print(f"[hf_render] Rendered -> {out_path}")
        return 0
    finally:
        if args.keep_temp:
            print(f"[hf_render] Temp dir kept at: {work_dir}")
        else:
            shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
