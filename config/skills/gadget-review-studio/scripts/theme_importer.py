#!/usr/bin/env python3
"""
Theme Preset Importer for gadget-review-studio.

Converts extracted style tokens (e.g. from `rea-video` analysis of any reference
review video) into a validated, reusable `themes/<name>.json` preset.

Usage:
  python theme_importer.py --name mkbhd_dark --from-json ./extracted_style.json
  python theme_importer.py --list
"""
import argparse
import copy
import json
import re
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
THEMES_DIR = SKILL_DIR / "themes"
BASE_THEME_PATH = THEMES_DIR / "freshz_clean.json"


def deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def list_themes():
    print("Installed gadget-review-studio themes:")
    for p in sorted(THEMES_DIR.glob("*.json")):
        if p.name == "environment_packs.json":
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        print(f"  - {p.stem:18s} | {data.get('display_name', p.stem)} | accent={data.get('colors', {}).get('accent', '?')}")


def import_theme(name: str, src_json: Path):
    slug = re.sub(r"[^a-z0-9_]+", "_", name.strip().lower()).strip("_")
    if not slug or slug == "environment_packs":
        raise ValueError(f"Invalid theme name: {name}")

    base = json.loads(BASE_THEME_PATH.read_text(encoding="utf-8"))
    override = json.loads(src_json.read_text(encoding="utf-8"))
    merged = deep_merge(base, override)
    merged["name"] = slug
    if not merged.get("display_name"):
        merged["display_name"] = slug.replace("_", " ").title()

    out_path = THEMES_DIR / f"{slug}.json"
    out_path.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved theme preset: {out_path}")


def main():
    ap = argparse.ArgumentParser(description="Import or list gadget-review-studio Theme Presets")
    ap.add_argument("--list", action="store_true", help="List installed themes")
    ap.add_argument("--name", help="New theme preset slug (e.g. mkbhd_dark, dave2d_teal)")
    ap.add_argument("--from-json", help="Path to extracted theme JSON (from rea-video analysis)")
    args = ap.parse_args()

    if args.list:
        list_themes()
        return

    if not args.name or not args.from_json:
        ap.error("Provide --list OR both --name and --from-json")

    import_theme(args.name, Path(args.from_json))


if __name__ == "__main__":
    main()
