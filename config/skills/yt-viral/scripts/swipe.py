#!/usr/bin/env python3
"""
Standalone outlier ranker for yt-viral (Antigravity Skill).
Ranks YouTube videos by multiple over each channel's own median views
and classifies English titles against references/hooks.json.
"""
import argparse
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MIN_VIDEOS_PER_CHANNEL = 4


def load_hooks(hooks_path: Path) -> list[dict]:
    if not hooks_path.exists():
        return []
    with hooks_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    hooks = data.get("hooks", [])
    compiled = []
    for h in hooks:
        patterns = [re.compile(p, re.IGNORECASE) for p in h.get("match", [])]
        compiled.append({
            "id": h.get("id", ""),
            "name": h.get("name", h.get("id", "unknown")),
            "patterns": patterns,
        })
    return compiled


def classify_title(title: str, hooks: list[dict]) -> str:
    for h in hooks:
        for pat in h["patterns"]:
            if pat.search(title):
                return f"{h['name']} ({h['id']})"
    return "unclassified"


def extract_yt_dlp_entries(data: dict, fallback_channel: str) -> list[dict]:
    channel_name = (
        data.get("channel")
        or data.get("uploader")
        or data.get("title")
        or fallback_channel
    )
    entries = data.get("entries") or []
    videos = []
    for item in entries:
        if not isinstance(item, dict):
            continue
        # Handle nested playlist tabs (e.g. channel URL without /videos)
        if "entries" in item and isinstance(item["entries"], list):
            videos.extend(extract_yt_dlp_entries(item, channel_name))
            continue
        views = item.get("view_count")
        title = item.get("title")
        if not title or views is None:
            continue
        try:
            views_int = int(views)
        except (ValueError, TypeError):
            continue
        if views_int <= 0:
            continue
        vid_url = item.get("webpage_url") or item.get("url") or ""
        if vid_url and not vid_url.startswith("http"):
            vid_url = f"https://www.youtube.com/watch?v={vid_url}"
        videos.append({
            "channel": item.get("channel") or item.get("uploader") or channel_name,
            "title": str(title).strip(),
            "views": views_int,
            "url": vid_url,
            "duration": item.get("duration"),
        })
    return videos


def load_videos(file_paths: list[str]) -> list[dict]:
    all_videos = []
    for fp in file_paths:
        path = Path(fp)
        with path.open("r", encoding="utf-8-sig") as f:
            data = json.load(f)
        if isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    continue
                views = item.get("views", item.get("view_count"))
                title = item.get("title")
                channel = item.get("channel", path.stem)
                if not title or views is None:
                    continue
                try:
                    views_int = int(views)
                except (ValueError, TypeError):
                    continue
                if views_int <= 0:
                    continue
                all_videos.append({
                    "channel": str(channel).strip(),
                    "title": str(title).strip(),
                    "views": views_int,
                    "url": item.get("url", ""),
                    "duration": item.get("duration"),
                })
        elif isinstance(data, dict) and "entries" in data:
            all_videos.extend(extract_yt_dlp_entries(data, path.stem))
    return all_videos


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rank YouTube outlier videos by multiple over channel median."
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="One or more JSON files (custom list or yt-dlp --flat-playlist -J output)",
    )
    parser.add_argument(
        "--min",
        dest="min_mult",
        type=float,
        default=2.0,
        help="Minimum multiple over channel median (default: 2.0)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Maximum number of outliers to display (default: 10)",
    )
    parser.add_argument(
        "--hooks",
        type=str,
        default=None,
        help="Path to hooks.json (defaults to ../references/hooks.json)",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="Output results as JSON",
    )
    args = parser.parse_args()
    script_dir = Path(__file__).resolve().parent
    hooks_path = (
        Path(args.hooks)
        if args.hooks
        else script_dir.parent / "references" / "hooks.json"
    )
    hooks = load_hooks(hooks_path)
    videos = load_videos(args.inputs)
    by_channel: dict[str, list[dict]] = defaultdict(list)
    for v in videos:
        by_channel[v["channel"]].append(v)

    outliers = []
    skipped = []
    for channel, vids in by_channel.items():
        if len(vids) < MIN_VIDEOS_PER_CHANNEL:
            skipped.append((channel, len(vids)))
            continue
        med = statistics.median(v["views"] for v in vids)
        if med <= 0:
            skipped.append((channel, len(vids)))
            continue
        for v in vids:
            mult = v["views"] / med
            if mult >= args.min_mult:
                outliers.append({
                    "channel": channel,
                    "title": v["title"],
                    "views": v["views"],
                    "median": int(round(med)),
                    "multiple": round(mult, 2),
                    "formula": classify_title(v["title"], hooks),
                    "url": v.get("url", ""),
                    "duration": v.get("duration"),
                })

    outliers.sort(key=lambda x: (x["multiple"], x["views"]), reverse=True)
    top_outliers = outliers[: args.top]

    if args.as_json:
        print(
            json.dumps(
                {
                    "min_multiple": args.min_mult,
                    "total_outliers": len(outliers),
                    "skipped_channels": [
                        {"channel": c, "count": n} for c, n in skipped
                    ],
                    "results": top_outliers,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    if skipped:
        print("Skipped channels (< 4 videos with valid views):")
        for c, n in skipped:
            print(f"  - {c}: {n} video(s)")
        print()

    if not top_outliers:
        print(f"No outliers found at >= {args.min_mult}x median.")
        return

    print(
        f"Found {len(outliers)} outlier(s) >= {args.min_mult}x channel median "
        f"(showing top {len(top_outliers)}):\n"
    )
    for i, item in enumerate(top_outliers, 1):
        print(f"{i}. [{item['multiple']}x] {item['title']}")
        print(
            f"   Channel: {item['channel']} | "
            f"Views: {item['views']:,} (Median: {item['median']:,})"
        )
        print(f"   Formula (title-only regex): {item['formula']}")
        if item["url"]:
            print(f"   URL: {item['url']}")
        print()


if __name__ == "__main__":
    main()
