#!/usr/bin/env python3
"""title.py - lint a YouTube title and thumbnail pairing before you publish it (Thai & English).

    python title.py --title "..." --thumb "AI RAN IT"
    python title.py titles.txt            # one per line, ranked
    python title.py --title "..." --json

The pairing is the unit, not the title. A title that repeats the thumbnail text wastes half the
click surface, and that is the single most common mistake this checks for.
"""
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DESKTOP, MOBILE, HARD = 60, 40, 100

VAGUE_EN = {
    "amazing", "incredible", "insane", "crazy", "huge", "massive", "ultimate",
    "best", "powerful", "secret", "revolutionary", "mindblowing", "epic",
    "perfect", "complete", "everything",
}
VAGUE_TH = [
    "สุดยอด", "ตะลึง", "อึ้งมาก", "เทพมาก", "ปังมาก", "ที่สุดในโลก", "ห้ามพลาดเด็ดขาด",
]
STOP = {
    "the", "a", "an", "of", "for", "to", "in", "on", "and", "or", "is", "are",
    "with", "your", "you", "my", "i", "this", "that", "it", "how", "what", "why",
}


def has_thai(text: str) -> bool:
    return bool(re.search(r"[\u0E00-\u0E7F]", text))


def en_words(t: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", t.lower())


def th_chunks(t: str) -> list[str]:
    return [c for c in re.findall(r"[\u0E00-\u0E7F]+", t) if len(c) >= 3]


def check_overlap(title: str, thumb: str) -> list[str]:
    shared = []
    # English word overlap
    tw = set(en_words(title)) - STOP
    hw = set(en_words(thumb)) - STOP
    shared.extend(sorted(tw & hw))

    # Thai substring/phrase overlap (since Thai has no word spaces)
    t_low = title.lower()
    for chunk in th_chunks(thumb):
        if len(chunk) >= 4 and chunk in t_low:
            shared.append(chunk)
    return sorted(set(shared))


def check(title: str, thumb: str | None = None) -> dict:
    t = title.strip()
    n = len(t)
    issues, good = [], []

    if n > HARD:
        issues.append(("length", f"{n} characters - YouTube's hard limit is {HARD}"))
    elif n > DESKTOP:
        issues.append(("length", f"{n} characters - desktop search cuts near {DESKTOP}"))
    else:
        good.append(f"{n} characters, inside the {DESKTOP}-character desktop cut")

    if n > MOBILE:
        if has_thai(t):
            head = t[:MOBILE]
        else:
            head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("mobile", f'a mobile feed shows about "{head}..." - check the subject survives'))

    caps = [w for w in t.split() if len(w) > 2 and w.isascii() and w.isupper()]
    if len(caps) > 2:
        issues.append(("shouting", f"{len(caps)} all-caps words - two is the ceiling before it reads as spam"))
    elif caps:
        good.append(f"{len(caps)} all-caps word for emphasis")

    vague_found = [w for w in en_words(t) if w in VAGUE_EN]
    for vt in VAGUE_TH:
        if vt in t:
            vague_found.append(vt)
    if vague_found:
        issues.append(("vague", f"{', '.join(sorted(set(vague_found)))} - swap for a concrete number, name, or date"))

    nums = re.findall(r"\d[\d,.]*%?", t)
    if nums:
        good.append(f"carries a concrete figure ({', '.join(nums[:3])})")
    else:
        issues.append(("no-number", "no number, date or figure - often the most reliable concrete anchor"))

    if t.endswith("?") or t.endswith("ไหม") or "ทำไม" in t:
        good.append("open curiosity question in the title")

    if not has_thai(t):
        front = [w for w in en_words(t)[:3] if w not in STOP]
        if not front:
            issues.append(("front-load", "the first three words are all filler - move the subject forward"))

    if thumb:
        thumb_clean = thumb.strip()
        shared = check_overlap(t, thumb_clean)
        if shared:
            issues.append((
                "duplicate",
                f"thumbnail repeats the title on {', '.join(shared)} - "
                "the thumbnail should say what the title does not",
            ))
        else:
            good.append("thumbnail and title carry different words")

        if has_thai(thumb_clean):
            if len(thumb_clean) > 22:
                issues.append(("thumb-length", f"{len(thumb_clean)} Thai chars on thumbnail - keep under ~18-22 chars so it stays readable on mobile"))
        else:
            if len(en_words(thumb_clean)) > 4:
                issues.append(("thumb-length", f"{len(en_words(thumb_clean))} words on the thumbnail - three is the ceiling at feed size"))

    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good}


def show(r: dict) -> None:
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} chars   score {r['score']}/100")
    for k, m in r["issues"]:
        print(f"    x  {k:<12} {m}")
    for m in r["good"]:
        print(f"    ok              {m}")


def main() -> None:
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    thumb = a[a.index("--thumb") + 1] if "--thumb" in a else None
    if "--title" in a:
        rows = [check(a[a.index("--title") + 1], thumb)]
    elif a and os.path.exists(a[0]):
        with open(a[0], encoding="utf-8-sig") as fh:
            rows = [check(line, thumb) for line in fh.read().splitlines() if line.strip()]
    else:
        print(__doc__)
        sys.exit(1)

    rows.sort(key=lambda r: -r["score"])
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for r in rows:
        show(r)
    print()


if __name__ == "__main__":
    main()
