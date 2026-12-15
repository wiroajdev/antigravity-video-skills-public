#!/usr/bin/env python3
"""
Standalone TikTok outlier & engagement ranker for tt-viral (Antigravity Skill).
Ranks TikTok videos by multiple over each channel's own median views,
computes Save/Share/Like/Comment rates, flags potential boosted/old videos,
and checks captions against references/tt-hooks.json.
"""

import argparse
import datetime
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Optional

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HASHTAG_RE = re.compile(r"#[\w\u0E00-\u0E7F]+", re.UNICODE)


def load_hooks(hooks_path: Path) -> list[dict]:
    if not hooks_path.exists():
        return []
    with hooks_path.open("r", encoding="utf-8-sig") as f:
        data = json.load(f)
    compiled = []
    for h in data.get("hooks", []):
        patterns = []
        for p in h.get("match", []):
            try:
                patterns.append(re.compile(p, re.IGNORECASE))
            except re.error:
                continue
        compiled.append({
            "id": h.get("id", ""),
            "name": h.get("name", h.get("id", "unknown")),
            "patterns": patterns,
        })
    return compiled


def classify_text(text: str, hooks: list[dict]) -> str:
    if not text:
        return "no_caption"
    for h in hooks:
        for pat in h["patterns"]:
            if pat.search(text):
                return f"{h['name']} ({h['id']})"
    return "unclassified"


def to_int(val) -> Optional[int]:
    if val is None or val == "":
        return None
    try:
        return int(val)
    except (ValueError, TypeError):
        return None


def first_non_none(item: dict, *keys) -> Optional[int]:
    for k in keys:
        if k in item and item[k] is not None and item[k] != "":
            val = to_int(item[k])
            if val is not None:
                return val
    return None


def parse_date(upload_date, timestamp) -> tuple[str, Optional[int]]:
    dt = None
    if upload_date and isinstance(upload_date, str):
        clean = upload_date.replace("-", "").strip()
        if len(clean) == 8 and clean.isdigit():
            try:
                dt = datetime.datetime.strptime(clean, "%Y%m%d").date()
            except ValueError:
                dt = None
    if dt is None and timestamp is not None:
        try:
            dt = datetime.datetime.fromtimestamp(
                float(timestamp), tz=datetime.timezone.utc
            ).date()
        except (ValueError, TypeError, OSError):
            dt = None

    if dt is None:
        return ("unknown", None)

    today = datetime.datetime.now(tz=datetime.timezone.utc).date()
    age_days = max(0, (today - dt).days)
    return (dt.isoformat(), age_days)


def normalize_handle(raw: str) -> str:
    raw = str(raw).strip()
    if not raw:
        return "unknown"
    return raw


def extract_entry(item: dict, fallback_channel: str) -> Optional[dict]:
    views = first_non_none(item, "view_count", "views")
    if views is None or views <= 0:
        return None

    uid = item.get("uploader_id") or item.get("channel") or item.get("uploader")
    if uid:
        channel = f"@{uid}" if (item.get("uploader_id") and not str(uid).startswith("@")) else str(uid)
    else:
        channel = fallback_channel

    raw_caption = item.get("description") or item.get("caption") or item.get("title") or ""
    caption = " ".join(str(raw_caption).split())
    hashtags = HASHTAG_RE.findall(caption)

    vid_id = str(item.get("id") or "")
    url = item.get("webpage_url") or item.get("url") or ""
    if not url and vid_id and item.get("uploader_id"):
        url = f"https://www.tiktok.com/@{item['uploader_id']}/video/{vid_id}"

    upload_date_str, age_days = parse_date(
        item.get("upload_date"), item.get("timestamp")
    )

    return {
        "id": vid_id,
        "channel": normalize_handle(channel),
        "caption": caption,
        "hashtags": hashtags,
        "views": views,
        "likes": first_non_none(item, "like_count", "likes"),
        "comments": first_non_none(item, "comment_count", "comments"),
        "shares": first_non_none(item, "repost_count", "share_count", "shares"),
        "saves": first_non_none(item, "save_count", "collect_count", "bookmark_count", "saves"),
        "duration": to_int(item.get("duration")),
        "upload_date": upload_date_str,
        "age_days": age_days,
        "url": url,
    }


def extract_from_object(data, fallback_channel: str) -> list[dict]:
    results = []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                v = extract_entry(item, fallback_channel)
                if v:
                    results.append(v)
    elif isinstance(data, dict):
        if "entries" in data and isinstance(data["entries"], list):
            ch = (
                (f"@{data['uploader_id']}" if data.get("uploader_id") else None)
                or data.get("channel")
                or data.get("uploader")
                or data.get("title")
                or fallback_channel
            )
            for item in data["entries"]:
                if not isinstance(item, dict):
                    continue
                if "entries" in item and isinstance(item["entries"], list):
                    results.extend(extract_from_object(item, ch))
                else:
                    v = extract_entry(item, ch)
                    if v:
                        results.append(v)
        else:
            v = extract_entry(data, fallback_channel)
            if v:
                results.append(v)
    return results


def load_videos(file_paths: list[str]) -> list[dict]:
    all_videos = []
    seen = set()

    for fp in file_paths:
        path = Path(fp)
        raw_text = path.read_text(encoding="utf-8-sig").strip()
        if not raw_text:
            continue

        parsed_items = []
        try:
            obj = json.loads(raw_text)
            parsed_items.extend(extract_from_object(obj, path.stem))
        except json.JSONDecodeError:
            # Support NDJSON (yt-dlp --dump-json / -j)
            for line in raw_text.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    parsed_items.extend(extract_from_object(obj, path.stem))
                except json.JSONDecodeError:
                    continue

        for v in parsed_items:
            dedup_key = (
                v["channel"],
                v["id"] or v["url"] or f"{v['caption'][:60]}:{v['views']}",
            )
            if dedup_key not in seen:
                seen.add(dedup_key)
                all_videos.append(v)

    return all_videos


def pct(num: Optional[int], denom: int) -> Optional[float]:
    if num is None or denom <= 0:
        return None
    return round((num / denom) * 100.0, 2)


def compute_flags(v: dict, multiple: float, min_mult: float) -> list[str]:
    flags = []
    views = v["views"]
    like_r = pct(v["likes"], views)
    comment_r = pct(v["comments"], views)
    share_r = pct(v["shares"], views)
    save_r = pct(v["saves"], views)

    if save_r is not None and save_r >= 1.0:
        flags.append("HIGH SAVE")
    if share_r is not None and share_r >= 0.5:
        flags.append("HIGH SHARE")

    # Heuristic warning for possible Spark Ads / boosted videos:
    # Very high views + outlier multiple, yet unusually low organic interaction.
    if views >= 50000 and multiple >= min_mult and like_r is not None:
        total_eng = (like_r or 0.0) + (comment_r or 0.0) + (share_r or 0.0) + (save_r or 0.0)
        if total_eng < 1.5 or (like_r < 1.0 and (comment_r is None or comment_r < 0.05)):
            flags.append("CHECK: LOW ENG / AD?")

    if v["age_days"] is not None and v["age_days"] > 180:
        flags.append(f"OLD: {v['upload_date']}")

    return flags


def format_rate(label: str, val: Optional[float]) -> Optional[str]:
    if val is None:
        return None
    return f"{label}: {val:.2f}%"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rank TikTok outlier videos by multiple over channel median + engagement."
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="One or more JSON/NDJSON files (yt-dlp -J / --dump-json or custom JSON array)",
    )
    parser.add_argument(
        "--min",
        dest="min_mult",
        type=float,
        default=3.0,
        help="Minimum multiple over channel median (default: 3.0)",
    )
    parser.add_argument(
        "--min-videos",
        type=int,
        default=10,
        help="Minimum videos required per channel to compute a reliable median (default: 10)",
    )
    parser.add_argument(
        "--max-days",
        type=int,
        default=0,
        help="Exclude videos older than N days before ranking (0 = keep all, default: 0)",
    )
    parser.add_argument(
        "--sort",
        choices=["multiple", "save", "share", "views"],
        default="multiple",
        help="Sort outliers by: multiple (default), save, share, or views",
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
        help="Path to tt-hooks.json (defaults to ../references/tt-hooks.json)",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="Output structured JSON",
    )
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    hooks_path = (
        Path(args.hooks)
        if args.hooks
        else script_dir.parent / "references" / "tt-hooks.json"
    )
    hooks = load_hooks(hooks_path)

    videos = load_videos(args.inputs)
    filtered_old = 0
    by_channel: dict[str, list[dict]] = defaultdict(list)

    for v in videos:
        if args.max_days > 0 and v["age_days"] is not None and v["age_days"] > args.max_days:
            filtered_old += 1
            continue
        by_channel[v["channel"]].append(v)

    outliers = []
    skipped = []

    for channel, vids in by_channel.items():
        if len(vids) < args.min_videos:
            skipped.append((channel, len(vids)))
            continue

        med = statistics.median(v["views"] for v in vids)
        if med <= 0:
            skipped.append((channel, len(vids)))
            continue

        for v in vids:
            mult = v["views"] / med
            if mult >= args.min_mult:
                like_r = pct(v["likes"], v["views"])
                comment_r = pct(v["comments"], v["views"])
                share_r = pct(v["shares"], v["views"])
                save_r = pct(v["saves"], v["views"])
                flags = compute_flags(v, mult, args.min_mult)

                outliers.append({
                    "channel": channel,
                    "caption": v["caption"],
                    "hashtags": v["hashtags"],
                    "views": v["views"],
                    "median": int(round(med)),
                    "multiple": round(mult, 2),
                    "likes": v["likes"],
                    "comments": v["comments"],
                    "shares": v["shares"],
                    "saves": v["saves"],
                    "like_rate": like_r,
                    "comment_rate": comment_r,
                    "share_rate": share_r,
                    "save_rate": save_r,
                    "duration": v["duration"],
                    "upload_date": v["upload_date"],
                    "age_days": v["age_days"],
                    "flags": flags,
                    "caption_formula": classify_text(v["caption"], hooks),
                    "url": v["url"],
                })

    if args.sort == "save":
        outliers.sort(key=lambda x: ((x["save_rate"] or -1), x["multiple"]), reverse=True)
    elif args.sort == "share":
        outliers.sort(key=lambda x: ((x["share_rate"] or -1), x["multiple"]), reverse=True)
    elif args.sort == "views":
        outliers.sort(key=lambda x: (x["views"], x["multiple"]), reverse=True)
    else:
        outliers.sort(key=lambda x: (x["multiple"], x["views"]), reverse=True)

    top_outliers = outliers[: args.top]

    if args.as_json:
        print(
            json.dumps(
                {
                    "min_multiple": args.min_mult,
                    "min_videos_per_channel": args.min_videos,
                    "max_days": args.max_days,
                    "filtered_old_videos": filtered_old,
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

    if filtered_old:
        print(f"Filtered out {filtered_old} video(s) older than {args.max_days} days.\n")

    if skipped:
        print(f"Skipped channels (< {args.min_videos} valid videos):")
        for c, n in skipped:
            print(f"  - {c}: {n} video(s)")
        print()

    if not top_outliers:
        print(f"No TikTok outliers found at >= {args.min_mult}x channel median.")
        return

    print(
        f"Found {len(outliers)} TikTok outlier(s) >= {args.min_mult}x channel median "
        f"(sorted by {args.sort}, showing top {len(top_outliers)}):\n"
    )

    for i, item in enumerate(top_outliers, 1):
        flag_str = f" [{' | '.join(item['flags'])}]" if item["flags"] else ""
        cap_preview = (
            item["caption"][:110] + "..."
            if len(item["caption"]) > 110
            else (item["caption"] or "(no caption)")
        )
        dur_str = f"{item['duration']}s" if item["duration"] is not None else "?s"

        print(f"{i}. [{item['multiple']}x]{flag_str} {cap_preview}")
        print(
            f"   Channel: {item['channel']} | Date: {item['upload_date']} | Dur: {dur_str}"
        )
        print(
            f"   Views: {item['views']:,} (Median: {item['median']:,})"
        )

        rates = [
            format_rate("Like", item["like_rate"]),
            format_rate("Comment", item["comment_rate"]),
            format_rate("Share", item["share_rate"]),
            format_rate("Save", item["save_rate"]),
        ]
        rates = [r for r in rates if r]
        if rates:
            print(f"   Rates: {' | '.join(rates)}")

        print(f"   Caption Formula (verify 3s video hook!): {item['caption_formula']}")
        if item["url"]:
            print(f"   URL: {item['url']}")
        print()


if __name__ == "__main__":
    main()
