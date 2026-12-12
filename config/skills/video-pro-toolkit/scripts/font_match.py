#!/usr/bin/env python3
"""Font-match sheet: compare text crops from a reference image against ALL fonts we have.
Sources scanned LIVE: data/thai_google_fonts.json + any skills/*/assets/fonts/*.ttf|otf + skills/*/data/*fonts*.json.
Usage:
  python font_match.py --list-sources
  python font_match.py --image ref.jpg --crop x0,y0,x1,y1 --text "ข้อความในภาพ" --out sheet.png [--fonts "Prompt,Kanit"] [--category clean_sans]
Repeat --crop/--text pairs via multiple calls. Default candidates = every font in the catalog.
"""
import argparse, json, re, sys, tempfile
from pathlib import Path
SD = Path(__file__).resolve().parent
sys.path.insert(0, str(SD))
SKILLS = SD.parent.parent

def catalog_fonts():
    out = {}
    j = json.loads((SD.parent / "data" / "thai_google_fonts.json").read_text(encoding="utf-8"))
    for f in j["fonts"]:
        out[f["name"]] = f.get("category", "")
    for p in SKILLS.glob("*/data/*fonts*.json"):
        if p.name == "thai_google_fonts.json":
            continue
        try:
            for f in json.loads(p.read_text(encoding="utf-8")).get("fonts", []):
                out.setdefault(f["name"], f.get("category", "extra"))
        except Exception:
            pass
    return out

def local_fonts():
    return sorted({p.stem.split("-")[0] for ext in ("ttf", "otf") for p in SKILLS.glob(f"*/assets/fonts/*.{ext}")})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list-sources", action="store_true")
    ap.add_argument("--image"); ap.add_argument("--crop"); ap.add_argument("--text")
    ap.add_argument("--fonts"); ap.add_argument("--category"); ap.add_argument("--out", default="font_match.png")
    a = ap.parse_args()
    cat = catalog_fonts()
    if a.list_sources:
        print(f"catalog fonts ({len(cat)}):", ", ".join(cat)); print("local asset fonts:", ", ".join(local_fonts())); return
    names = [n.strip() for n in a.fonts.split(",")] if a.fonts else [n for n, c in cat.items() if not a.category or c == a.category]
    from PIL import Image
    import font_catalog as fc
    tmp = Path(tempfile.mkdtemp())
    crop = tmp / "ref.png"
    im = Image.open(a.image).convert("RGB")
    if a.crop: im = im.crop(tuple(int(x) for x in a.crop.split(",")))
    w = 600; im = im.resize((w, int(im.height * w / im.width))); im.save(crop)
    fam = "&".join("family=" + n.replace(" ", "+") + ":wght@400;600;700" for n in names)
    cells = "".join(f"<div style=\"font-family:'{n}'\"><small>{n}</small>{a.text}</div>" for n in names)
    html = (f"<html><head><link href='https://fonts.googleapis.com/css2?{fam}&display=swap' rel='stylesheet'><style>"
            "body{margin:12px;width:1900px;font-family:sans-serif}.r{margin-bottom:12px}.g{display:flex;flex-wrap:wrap;gap:10px}"
            ".g div{width:420px;font-size:30px;font-weight:700;line-height:1.3;background:#eee;padding:6px}small{display:block;font:12px monospace;color:#c00}</style></head><body>"
            f"<div class='r'><small>REFERENCE</small><img src='{crop.as_uri()}' width={w}></div><div class='g'>{cells}</div></body></html>")
    rows = (len(names) + 3) // 4
    print(fc.render_html_to_png(html, Path(a.out), 2000, 260 + rows * 150))

if __name__ == "__main__":
    main()