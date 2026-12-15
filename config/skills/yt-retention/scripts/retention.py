#!/usr/bin/env python3
"""retention.py - read a YouTube Studio audience-retention export and find the leaks.

    python retention.py retention.csv
    python retention.py retention.csv --duration 600 --transcript transcript.srt
    python retention.py retention.csv --json

Standalone zero-dependency script (with built-in SRT/VTT cue loader, UTF-8 Thai+EN ready).
"""
import csv
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TS_RE = re.compile(
    r"(\d{1,2}:)?(\d{2}):(\d{2})[.,](\d{3})\s*-->\s*(\d{1,2}:)?(\d{2}):(\d{2})[.,](\d{3})"
)


def _to_seconds(h: str | None, m: str, s: str, ms: str) -> float:
    hours = int(h.rstrip(":")) if h else 0
    return hours * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def load_cues(path: str) -> list[tuple[float, float, str]]:
    """Parse SRT or VTT into list of (start_sec, end_sec, text)."""
    cues: list[tuple[float, float, str]] = []
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        blocks = re.split(r"\r?\n\s*\r?\n", fh.read().strip())
    for block in blocks:
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        for idx, line in enumerate(lines):
            m = TS_RE.search(line)
            if m:
                start = _to_seconds(m.group(1), m.group(2), m.group(3), m.group(4))
                end = _to_seconds(m.group(5), m.group(6), m.group(7), m.group(8))
                text = " ".join(lines[idx + 1 :])
                text = re.sub(r"<[^>]+>", "", text).strip()
                if text:
                    cues.append((start, end, text))
                break
    return cues


def load_csv(path: str) -> list[tuple[float, float]]:
    rows = []
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        for r in csv.reader(fh):
            nums = []
            for c in r:
                c = c.strip().replace("%", "").replace(",", "")
                try:
                    nums.append(float(c))
                except ValueError:
                    nums.append(None)
            vals = [n for n in nums if n is not None]
            if len(vals) >= 2:
                rows.append((vals[0], vals[1]))
    return rows


def main() -> None:
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    tr = a[a.index("--transcript") + 1] if "--transcript" in a else None
    dur = float(a[a.index("--duration") + 1]) if "--duration" in a else None
    skip_vals = {tr}
    if "--duration" in a:
        skip_vals.add(a[a.index("--duration") + 1])
    files = [x for x in a if not x.startswith("--") and x not in skip_vals]

    if not files or not os.path.exists(files[0]):
        print(__doc__)
        sys.exit(1)

    rows = load_csv(files[0])
    if len(rows) < 8:
        print("could not read at least 8 data points from that csv")
        sys.exit(1)

    xs = [r[0] for r in rows]
    ys = [r[1] for r in rows]
    pct_axis = max(xs) <= 100.5

    def at(x: float) -> float:
        return (x / 100.0 * dur) if (pct_axis and dur) else x

    start = ys[0] or 100.0
    # HOOK: first 30 seconds, or first 10% when axis is percentage and no duration provided
    cutoff = 30.0 if not pct_axis else (30.0 / dur * 100 if dur else 10.0)
    hook_end = min((y for x, y in rows if x <= cutoff), default=start)
    hook_leak = start - hook_end

    drops = []
    for i in range(1, len(rows)):
        d = ys[i - 1] - ys[i]
        span = xs[i] - xs[i - 1] or 1
        drops.append((d / span, xs[i - 1], xs[i], d))
    drops.sort(reverse=True)

    cliffs = [
        {
            "from": round(a1, 2),
            "to": round(b1, 2),
            "lost": round(d, 2),
            "at_seconds": round(at(a1), 1) if (not pct_axis or dur) else None,
        }
        for _, a1, b1, d in drops[:5]
        if d > 0.8
    ]

    mid = [d for d, x0, _, _ in drops if x0 > cutoff]
    slide = sum(mid) / len(mid) if mid else 0.0

    said = {}
    if tr and os.path.exists(tr):
        cues = load_cues(tr)
        for c in cliffs:
            if c["at_seconds"] is None:
                continue
            t = c["at_seconds"]
            near = [q[2] for q in cues if q[0] <= t + 4 and q[1] >= t - 4]
            said[str(c["from"])] = " ".join(near)[:140]

    out = {
        "points": len(rows),
        "start": start,
        "hook_leak": round(hook_leak, 2),
        "end": ys[-1],
        "cliffs": cliffs,
        "slide_per_unit": round(slide, 3),
        "said": said,
    }
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    print(f"\n  {files[0]}   {len(rows)} points   {ys[0]:.1f}% -> {ys[-1]:.1f}%\n")
    verdict = "healthy" if hook_leak < 25 else "leaking" if hook_leak < 40 else "severe"
    print(f"  HOOK LEAK   {hook_leak:.1f}% lost in the opening   [{verdict}]")
    print("              under 25 is healthy for this length. Fix the first line before anything else.\n")
    print("  CLIFFS      the moments people actually left")
    for c in cliffs:
        where = f"{c['at_seconds']:.0f}s" if c["at_seconds"] is not None else f"{c['from']}"
        quote = f'   "{said.get(str(c["from"]), "")}"' if said else ""
        print(f"    -{c['lost']:5.1f}%  at {where:>8}{quote}")
    if not cliffs:
        print("    none steeper than 0.8% - the loss is all slide, not moments")
    print(f"\n  SLIDE       {slide:.3f}% per unit across the middle")
    print("              a flat slide is pacing, not content. Cut the middle, do not rewrite it.\n")


if __name__ == "__main__":
    main()
