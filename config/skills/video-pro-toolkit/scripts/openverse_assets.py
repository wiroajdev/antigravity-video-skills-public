#!/usr/bin/env python3
"""
Module 2: Openverse Free SFX & Stock Image Fetcher with Shared Cache
Part of video-pro-toolkit — shared across all video production skills.

No API key required. Uses https://api.openverse.org/v1/ (Creative Commons / CC0).

Usage:
  # Search SFX (dry run)
  python openverse_assets.py search audio "whoosh" --limit 5

  # Fetch best CC0/BY SFX into shared cache (and optionally copy to project dir)
  python openverse_assets.py fetch audio "whoosh" --max-sec 4 --dest ./assets/sfx --name whoosh_01

  # Fetch CC0/BY stock image
  python openverse_assets.py fetch image "cyberpunk neon city" --dest ./assets/img --name bg_city
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import requests

API_BASE = "https://api.openverse.org/v1"
USER_AGENT = "AntigravityVideoProToolkit/1.0 (https://openverse.org)"
SHARED_CACHE_DIR = Path(r"C:\Users\wiroa\.gemini\config\shared\video_assets_cache")
MANIFEST_FILE = SHARED_CACHE_DIR / "cache_manifest.json"


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "_", text.strip().lower()).strip("_")
    return s[:48] or "asset"


def load_manifest() -> Dict[str, Any]:
    if MANIFEST_FILE.exists():
        try:
            return json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"items": {}}


def save_manifest(manifest: Dict[str, Any]) -> None:
    SHARED_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    MANIFEST_FILE.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def query_openverse(
    media_type: str,
    query: str,
    licenses: str = "cc0,pdm,by",
    source: Optional[str] = None,
    page_size: int = 10,
) -> List[Dict[str, Any]]:
    endpoint = f"{API_BASE}/{'audio' if media_type == 'audio' else 'images'}/"
    params: Dict[str, Any] = {
        "q": query,
        "license": licenses,
        "page_size": page_size,
    }
    if source:
        params["source"] = source
    resp = requests.get(
        endpoint, params=params, headers={"User-Agent": USER_AGENT}, timeout=20
    )
    resp.raise_for_status()
    data = resp.json()
    return data.get("results", [])


def _relevance_score(item: Dict[str, Any], query: str) -> float:
    """Score how well an Openverse item's title & tags match the search query words."""
    tokens = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) >= 3]
    if not tokens:
        return 0.0
    title = str(item.get("title") or "").lower()
    tags_raw = item.get("tags") or []
    tags_text = " ".join(
        str(t.get("name", "") if isinstance(t, dict) else t).lower() for t in tags_raw
    )
    score = 0.0
    for tok in tokens:
        if tok in title:
            score += 3.0
        elif tok in tags_text:
            score += 1.5
    # Slight bonus when all query words match
    if tokens and all((tok in title or tok in tags_text) for tok in tokens):
        score += 2.0
    return score


def pick_best_result(
    results: List[Dict[str, Any]],
    media_type: str,
    query: str = "",
    max_sec: Optional[float] = None,
    min_sec: Optional[float] = None,
) -> Optional[Dict[str, Any]]:
    """Rank by keyword relevance first, then CC0/PDM license, then duration."""
    license_rank = {"cc0": 0, "pdm": 1, "by": 2, "by-sa": 3}

    filtered = []
    for item in results:
        if not item.get("url"):
            continue
        if media_type == "audio":
            dur_ms = item.get("duration")
            dur_s = (dur_ms / 1000.0) if dur_ms else None
            if max_sec is not None and dur_s is not None and dur_s > max_sec:
                continue
            if min_sec is not None and dur_s is not None and dur_s < min_sec:
                continue
        filtered.append(item)

    if not filtered:
        return None

    filtered.sort(
        key=lambda x: (
            -_relevance_score(x, query),
            license_rank.get(str(x.get("license", "")).lower(), 9),
            x.get("duration") or 999999 if media_type == "audio" else 0,
        )
    )
    return filtered[0]


def guess_extension(url: str, media_type: str, content_type: str = "") -> str:
    path_ext = Path(urlparse(url).path).suffix.lower()
    if path_ext in {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".jpg", ".jpeg", ".png", ".webp"}:
        return path_ext
    ct = content_type.lower()
    if "mpeg" in ct or "mp3" in ct:
        return ".mp3"
    if "wav" in ct:
        return ".wav"
    if "ogg" in ct:
        return ".ogg"
    if "png" in ct:
        return ".png"
    if "webp" in ct:
        return ".webp"
    return ".mp3" if media_type == "audio" else ".jpg"


def append_credit(dest_dir: Path, item: Dict[str, Any], local_filename: str) -> None:
    credits_path = dest_dir / "CREDITS.md"
    if not credits_path.exists():
        credits_path.write_text("# Media Credits (Openverse)\n\n", encoding="utf-8")
    attribution = item.get("attribution") or (
        f"\"{item.get('title', 'Untitled')}\" by {item.get('creator', 'Unknown')} "
        f"({str(item.get('license', '')).upper()}) - {item.get('foreign_landing_url', item.get('url'))}"
    )
    line = f"- `{local_filename}`: {attribution}\n"
    existing = credits_path.read_text(encoding="utf-8")
    if line not in existing:
        credits_path.write_text(existing + line, encoding="utf-8")


def download_to_cache(media_type: str, item: Dict[str, Any], query: str) -> Path:
    manifest = load_manifest()
    oid = item.get("id") or hashlib.sha1(item["url"].encode("utf-8")).hexdigest()[:12]
    if oid in manifest["items"]:
        cached_path = Path(manifest["items"][oid]["path"])
        if cached_path.exists():
            return cached_path

    sub_dir = SHARED_CACHE_DIR / ("sfx" if media_type == "audio" else "images")
    sub_dir.mkdir(parents=True, exist_ok=True)

    resp = requests.get(item["url"], headers={"User-Agent": USER_AGENT}, timeout=30, stream=True)
    resp.raise_for_status()
    ext = guess_extension(item["url"], media_type, resp.headers.get("Content-Type", ""))
    filename = f"{slugify(query)}_{oid[:8]}{ext}"
    out_path = sub_dir / filename

    with out_path.open("wb") as f:
        for chunk in resp.iter_content(chunk_size=65536):
            if chunk:
                f.write(chunk)

    manifest["items"][oid] = {
        "id": oid,
        "media_type": media_type,
        "query": query,
        "title": item.get("title"),
        "creator": item.get("creator"),
        "license": item.get("license"),
        "source": item.get("source"),
        "duration_ms": item.get("duration"),
        "url": item.get("url"),
        "landing_url": item.get("foreign_landing_url"),
        "attribution": item.get("attribution"),
        "path": str(out_path),
    }
    save_manifest(manifest)
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Search & fetch free CC0/BY SFX & images via Openverse.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Search Openverse without downloading")
    p_search.add_argument("media_type", choices=["audio", "image"])
    p_search.add_argument("query")
    p_search.add_argument("--licenses", default="cc0,pdm,by")
    p_search.add_argument("--source", default=None, help="e.g. freesound, wikimedia")
    p_search.add_argument("--limit", type=int, default=5)

    p_fetch = sub.add_parser("fetch", help="Download best match to shared cache (and optional --dest)")
    p_fetch.add_argument("media_type", choices=["audio", "image"])
    p_fetch.add_argument("query")
    p_fetch.add_argument("--licenses", default="cc0,pdm,by")
    p_fetch.add_argument("--source", default=None)
    p_fetch.add_argument("--max-sec", type=float, default=None, help="Max duration in seconds (audio)")
    p_fetch.add_argument("--min-sec", type=float, default=None, help="Min duration in seconds (audio)")
    p_fetch.add_argument("--dest", default=None, help="Optional project folder to copy the file into")
    p_fetch.add_argument("--name", default=None, help="Optional filename stem when copying to --dest")
    p_fetch.add_argument("--json", action="store_true", help="Print machine-readable JSON output")

    args = parser.parse_args()

    # For audio SFX, default to freesound if user didn't pass source and wants short audio
    source = args.source
    results = query_openverse(
        args.media_type,
        args.query,
        licenses=args.licenses,
        source=source,
        page_size=max(10, getattr(args, "limit", 10)),
    )

    if args.cmd == "search":
        for idx, item in enumerate(results[: args.limit], 1):
            dur = f"{item['duration']/1000:.2f}s" if item.get("duration") else "-"
            print(
                f"{idx}. [{str(item.get('license','')).upper()}] {item.get('title')} "
                f"({item.get('source')}, {dur})\n   URL: {item.get('url')}"
            )
        return 0

    best = pick_best_result(
        results,
        args.media_type,
        query=args.query,
        max_sec=args.max_sec,
        min_sec=args.min_sec,
    )
    if not best:
        print(f"[ERROR] No matching {args.media_type} found for '{args.query}'", file=sys.stderr)
        return 1

    cached_path = download_to_cache(args.media_type, best, args.query)
    final_path = cached_path

    if args.dest:
        dest_dir = Path(args.dest).resolve()
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_name = f"{args.name}{cached_path.suffix}" if args.name else cached_path.name
        final_path = dest_dir / dest_name
        shutil.copy2(cached_path, final_path)
        append_credit(dest_dir, best, final_path.name)

    out = {
        "query": args.query,
        "media_type": args.media_type,
        "title": best.get("title"),
        "license": best.get("license"),
        "source": best.get("source"),
        "duration_ms": best.get("duration"),
        "cached_path": str(cached_path),
        "path": str(final_path),
        "attribution": best.get("attribution"),
    }
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"[openverse_assets] OK: {out['title']} ({str(out['license']).upper()})")
        print(f"  -> {final_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
