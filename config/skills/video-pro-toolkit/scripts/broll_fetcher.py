#!/usr/bin/env python3
"""
Module 11: Real 4K/HD Watermark-Free B-Roll Video Fetcher & Motion/Brightness Auto-Ranker
Part of video-pro-toolkit — shared across all video production skills.

Fetches real moving footage (4K/1080p, watermark-free) from Pixabay Video API
with shared caching, automatic brightness + motion scoring (enforcing bright,
high-motion real footage per channel standards), and optional best-window forward-only trim.

API key loading order (NEVER hardcode keys):
  1. Environment variable `PIXABAY_API_KEY`
  2. `C:\\Users\\wiroa\\.gemini\\config\\shared\\.env` (KEY=VALUE)

Usage:
  python broll_fetcher.py "shanghai skyline night" --count 3 --out-dir ./broll --rank
  python broll_fetcher.py "robot factory automation" --count 2 --trim-sec 4.5 --out-dir ./broll --rank
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SHARED_ENV_PATH = Path(r"C:\Users\wiroa\.gemini\config\shared\.env")
SHARED_CACHE_DIR = Path(r"C:\Users\wiroa\.gemini\config\shared\video_assets_cache\broll_videos")
PIXABAY_VIDEO_ENDPOINT = "https://pixabay.com/api/videos/"


def load_api_key(env_name: str = "PIXABAY_API_KEY") -> str:
    val = os.environ.get(env_name, "").strip()
    if val:
        return val
    if SHARED_ENV_PATH.exists():
        for line in SHARED_ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == env_name:
                return v.strip().strip('"').strip("'")
    return ""


def slugify(text: str, max_len: int = 36) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", text.lower()).strip("_")
    return (s or "clip")[:max_len]


def load_api_keys() -> List[str]:
    keys: List[str] = []
    for name in ("PIXABAY_API_KEY", "PIXABAY_API_KEY_BACKUP"):
        k = load_api_key(name)
        if k and k not in keys:
            keys.append(k)
    return keys


def search_pixabay_videos(
    api_keys: List[str],
    query: str,
    per_page: int = 12,
    video_type: str = "film",
    safesearch: bool = True,
) -> List[Dict[str, Any]]:
    last_err: Optional[Exception] = None
    for idx, api_key in enumerate(api_keys):
        params = {
            "key": api_key,
            "q": query,
            "per_page": max(3, min(50, per_page)),
            "video_type": video_type,
            "safesearch": "true" if safesearch else "false",
        }
        url = PIXABAY_VIDEO_ENDPOINT + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": "video-pro-toolkit/2.0"})
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data.get("hits", [])
        except Exception as exc:
            last_err = exc
            if idx + 1 < len(api_keys):
                print(
                    f"[broll_fetcher] Key #{idx + 1} failed ({exc}); failing over to backup key #{idx + 2}...",
                    file=sys.stderr,
                )
            else:
                raise
    if last_err:
        raise last_err
    return []


def pick_best_stream(hit: Dict[str, Any], prefer_4k: bool = True) -> Tuple[str, int, int]:
    videos = hit.get("videos", {})
    order = ["large", "medium", "small", "tiny"] if prefer_4k else ["medium", "large", "small", "tiny"]
    for tier in order:
        info = videos.get(tier)
        if info and info.get("url"):
            return info["url"], int(info.get("width", 0)), int(info.get("height", 0))
    return "", 0, 0


def download_with_cache(url: str, cache_name: str) -> Path:
    SHARED_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached = SHARED_CACHE_DIR / cache_name
    if cached.exists() and cached.stat().st_size > 10_000:
        return cached
    tmp = cached.with_suffix(".part")
    req = urllib.request.Request(url, headers={"User-Agent": "video-pro-toolkit/2.0"})
    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as f:
        shutil.copyfileobj(resp, f)
    tmp.replace(cached)
    return cached


def analyze_video_metrics(video_path: Path, sample_fps: float = 2.0) -> Dict[str, float]:
    """
    Computes brightness (luma 0..255), motion score (mean abs frame diff),
    and best forward-only window start time using OpenCV (cv2).
    """
    try:
        import cv2
        import numpy as np
    except ImportError:
        return {"luma": 120.0, "motion": 5.0, "best_start": 0.0, "duration": 0.0}

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return {"luma": 0.0, "motion": 0.0, "best_start": 0.0, "duration": 0.0}

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    duration = total_frames / fps if fps > 0 else 0.0
    step = max(1, int(round(fps / sample_fps)))

    prev_gray = None
    samples: List[Tuple[float, float, float]] = []  # (time_s, luma, motion)
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx % step == 0:
            small = cv2.resize(frame, (320, 180))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            luma = float(np.mean(gray))
            motion = float(np.mean(cv2.absdiff(gray, prev_gray))) if prev_gray is not None else 0.0
            prev_gray = gray
            samples.append((frame_idx / fps, luma, motion))
        frame_idx += 1
    cap.release()

    if not samples:
        return {"luma": 0.0, "motion": 0.0, "best_start": 0.0, "duration": duration}

    lumas = [s[1] for s in samples]
    motions = [s[2] for s in samples[1:]] or [0.0]
    avg_luma = sum(lumas) / len(lumas)
    avg_motion = sum(motions) / len(motions)

    # Find highest-scoring 4s forward window (favoring motion + non-dark frames)
    best_start = 0.0
    best_score = -1.0
    win_samples = max(2, int(round(4.0 * sample_fps)))
    for i in range(max(1, len(samples) - win_samples + 1)):
        chunk = samples[i : i + win_samples]
        c_luma = sum(x[1] for x in chunk) / len(chunk)
        c_mot = sum(x[2] for x in chunk) / len(chunk)
        luma_bonus = 1.0 if 50 <= c_luma <= 215 else 0.55
        score = (c_mot * 2.5 + min(c_luma, 160) * 0.08) * luma_bonus
        if score > best_score:
            best_score = score
            best_start = chunk[0][0]

    return {
        "luma": round(avg_luma, 2),
        "motion": round(avg_motion, 2),
        "best_start": round(best_start, 2),
        "duration": round(duration, 2),
    }


def trim_forward_clip(src: Path, dst: Path, start_s: float, dur_s: float) -> None:
    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{max(0.0, start_s):.2f}",
        "-i", str(src),
        "-t", f"{dur_s:.2f}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-an",
        str(dst),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch & auto-rank real 4K/HD watermark-free B-roll videos from Pixabay."
    )
    parser.add_argument("query", help="Search keywords (English works best, e.g. 'shanghai skyline night')")
    parser.add_argument("--count", type=int, default=3, help="Number of top clips to export")
    parser.add_argument("--candidates", type=int, default=8, help="Number of Pixabay hits to evaluate")
    parser.add_argument("--min-duration", type=int, default=4, help="Minimum clip duration in seconds")
    parser.add_argument("--max-duration", type=int, default=45, help="Maximum clip duration in seconds")
    parser.add_argument("--orientation", default="all", choices=["all", "horizontal", "vertical"])
    parser.add_argument("--prefer-1080p", action="store_true", help="Prefer 1080p medium stream over 4K for faster download")
    parser.add_argument("--rank", action="store_true", help="Score brightness + motion via OpenCV and sort best-first")
    parser.add_argument("--trim-sec", type=float, default=0.0, help="Optional forward-only trim duration (e.g. 4.5s) from best window")
    parser.add_argument("--out-dir", required=True, help="Output folder for selected clips & manifest.json")
    args = parser.parse_args()

    api_keys = load_api_keys()
    if not api_keys:
        print(
            f"[ERROR] PIXABAY_API_KEY not found in env or {SHARED_ENV_PATH}",
            file=sys.stderr,
        )
        return 1

    print(f"[broll_fetcher] Searching Pixabay Videos: '{args.query}' (keys configured: {len(api_keys)})...")
    hits = search_pixabay_videos(api_keys, args.query, per_page=max(args.candidates, args.count * 3))
    if not hits:
        print("[broll_fetcher] No hits found.", file=sys.stderr)
        return 1

    filtered = []
    for h in hits:
        dur = int(h.get("duration", 0))
        if dur < args.min_duration or dur > args.max_duration:
            continue
        url, w, ht = pick_best_stream(h, prefer_4k=not args.prefer_1080p)
        if not url:
            continue
        if args.orientation == "horizontal" and w < ht:
            continue
        if args.orientation == "vertical" and ht < w:
            continue
        filtered.append((h, url, w, ht))

    if not filtered:
        print("[broll_fetcher] No clips matched duration/orientation filters.", file=sys.stderr)
        return 1

    eval_pool = filtered[: max(args.count, args.candidates if args.rank else args.count)]
    scored: List[Dict[str, Any]] = []
    for h, url, w, ht in eval_pool:
        vid_id = h["id"]
        tier_tag = f"{w}x{ht}"
        cache_name = f"pixabay_{vid_id}_{tier_tag}.mp4"
        print(f"  -> Caching/checking pixabay_{vid_id} ({tier_tag}, {h.get('duration')}s)...")
        cached_path = download_with_cache(url, cache_name)
        metrics = analyze_video_metrics(cached_path) if args.rank else {
            "luma": 120.0, "motion": 5.0, "best_start": 0.0, "duration": float(h.get("duration", 0))
        }
        # Composite quality score: high motion + healthy brightness + high res
        luma = metrics["luma"]
        motion = metrics["motion"]
        res_bonus = 2.0 if w >= 3840 else (1.0 if w >= 1920 else 0.0)
        dark_penalty = -6.0 if luma < 35 else 0.0
        total_score = round(motion * 2.2 + min(luma, 170) * 0.06 + res_bonus + dark_penalty, 2)
        scored.append({
            "id": vid_id,
            "provider": "pixabay",
            "page_url": h.get("pageURL", ""),
            "author": h.get("user", ""),
            "tags": h.get("tags", ""),
            "width": w,
            "height": ht,
            "duration": metrics["duration"] or h.get("duration", 0),
            "luma": luma,
            "motion": motion,
            "best_start": metrics["best_start"],
            "score": total_score,
            "cached_path": str(cached_path),
        })

    if args.rank:
        scored.sort(key=lambda x: x["score"], reverse=True)

    selected = scored[: args.count]
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    q_slug = slugify(args.query)

    credits_lines = ["# B-Roll Video Credits (Pixabay License — Free Commercial Use, No Attribution Required)\n"]
    for idx, item in enumerate(selected, 1):
        src = Path(item["cached_path"])
        out_name = f"{idx:02d}_{q_slug}_px{item['id']}.mp4"
        dst = out_dir / out_name
        if args.trim_sec and args.trim_sec > 0 and item["duration"] > args.trim_sec + 0.3:
            start_s = min(item["best_start"], max(0.0, item["duration"] - args.trim_sec))
            trim_forward_clip(src, dst, start_s, args.trim_sec)
            item["trimmed_window"] = [round(start_s, 2), round(start_s + args.trim_sec, 2)]
        else:
            shutil.copy2(src, dst)
        item["output_path"] = str(dst)
        credits_lines.append(
            f"- `{out_name}` — Pixabay ID `{item['id']}` by **{item['author']}** ({item['width']}x{item['height']}, luma={item['luma']}, motion={item['motion']}, score={item['score']}) — {item['page_url']}"
        )

    manifest_path = out_dir / f"manifest_{q_slug}.json"
    manifest_path.write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
    credits_path = out_dir / "CREDITS_BROLL.md"
    credits_path.write_text("\n".join(credits_lines) + "\n", encoding="utf-8")

    print(f"\n[broll_fetcher] Exported {len(selected)} ranked clip(s) -> {out_dir}")
    for item in selected:
        print(
            f"  * {Path(item['output_path']).name} | {item['width']}x{item['height']} | "
            f"luma={item['luma']} | motion={item['motion']} | score={item['score']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
