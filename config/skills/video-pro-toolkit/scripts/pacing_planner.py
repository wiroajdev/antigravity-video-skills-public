#!/usr/bin/env python3
r"""
Module 7: A/B/C Visual Pacing & Precision Timing Engine
Part of video-pro-toolkit — shared across all video production skills.

Turns a Whisper `.words.json` (or `.karaoke.json`) transcript into a structured
A/B/C visual pacing plan with precision 3-clock timing:
  - Mode A (`base`):    Clean base footage / speaker / AI video (no graphic clutter)
  - Mode B (`overlay`): Transparent edge-positioned HyperFrames overlay (1 idea/beat)
  - Mode C (`cover`):   Full-frame motion graphic / explainer / comparison (3–8s)

3-Clock Visual Timing per beat:
  - `lead`:            Structure/frame enters ~6 frames (~0.20s @ 30fps) early
  - `sync`:            Key fact / number / metric lands at exact `word_start`
  - `withheld_reveal`: Punchline / answer / negation stays hidden until exact `word_start`

Usage:
  python pacing_planner.py plan --words .\sync\vo.words.json --fps 30 --out .\pacing_plan.json --md-out .\pacing_plan.md
  python pacing_planner.py validate --plan .\pacing_plan.json
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# Patterns for Thai + English cue detection
NUMBER_METRIC_RE = re.compile(
    r"(\d+(?:[.,]\d+)?\s*(?:%|เปอร์เซ็นต์|บาท|฿|\$|ล้าน|พัน|ร้อย|เท่า|วินาที|นาที|ชั่วโมง|วัน|ปี|GB|TB|W|Hz|fps|px|K|M|B)\b|\b\d+(?:[.,]\d+)?\b)",
    re.IGNORECASE,
)
COVER_CUE_RE = re.compile(
    r"(เปรียบเทียบ|ต่างกัน|เทียบกับ|vs\.?|ขั้นตอน|ข้อที่|อันดับ|วิธีทำ|โครงสร้าง|ระบบ|ทำงานยังไง|3\s*อย่าง|4\s*อย่าง|5\s*อย่าง|step\s*\d|compare|versus|architecture|workflow|how\s+it\s+works)",
    re.IGNORECASE,
)
REVEAL_CUE_RE = re.compile(
    r"(แต่|จริงๆ\s*แล้ว|ความลับ|คำตอบ|ผลลัพธ์|สรุป|ไม่ใช่|ห้าม|ระวัง|ความจริง|เฉลย|however|actually|secret|answer|result|instead|never|but\s+actually)",
    re.IGNORECASE,
)

OVERLAY_POSITIONS = ["top-right", "top-left", "bottom-right", "bottom-left"]


def _load_segments_from_json(path: Path) -> Tuple[List[Dict[str, Any]], float]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    segments: List[Dict[str, Any]] = []

    if isinstance(data, dict) and "segments" in data:
        for seg in data["segments"]:
            text = (seg.get("text") or "").strip()
            if not text:
                continue
            words = seg.get("words") or []
            start = float(seg.get("start", words[0]["start"] if words else 0.0))
            end = float(seg.get("end", words[-1]["end"] if words else start + 2.0))
            segments.append({"text": text, "start": start, "end": end, "words": words})
    elif isinstance(data, dict) and "chunks" in data:
        for ch in data["chunks"]:
            text = (ch.get("text") or "").strip()
            if not text:
                continue
            words = ch.get("words") or []
            start = float(ch.get("start", 0.0))
            end = float(ch.get("end", start + 2.0))
            segments.append({"text": text, "start": start, "end": end, "words": words})
    elif isinstance(data, list):
        for item in data:
            text = (item.get("text") or "").strip()
            if not text:
                continue
            start = float(item.get("start", 0.0))
            end = float(item.get("end", start + 2.0))
            segments.append({"text": text, "start": start, "end": end, "words": item.get("words") or []})
    else:
        raise ValueError(f"Unsupported transcript JSON schema in {path}")

    duration = float(data.get("duration", 0.0)) if isinstance(data, dict) else 0.0
    if duration <= 0.0 and segments:
        duration = max(s["end"] for s in segments)
    return segments, duration


def _find_anchor_word(seg: Dict[str, Any], pattern: re.Pattern) -> Optional[Dict[str, Any]]:
    words = seg.get("words") or []
    for w in words:
        wtxt = (w.get("word") or "").strip()
        if wtxt and pattern.search(wtxt):
            return {
                "word": wtxt,
                "start": round(float(w.get("start", seg["start"])), 3),
                "end": round(float(w.get("end", seg["end"])), 3),
            }
    m = pattern.search(seg["text"])
    if m:
        ratio = m.start() / max(1, len(seg["text"]))
        est_start = seg["start"] + ratio * (seg["end"] - seg["start"])
        return {
            "word": m.group(0).strip(),
            "start": round(est_start, 3),
            "end": round(min(seg["end"], est_start + 0.4), 3),
        }
    return None


def build_pacing_plan(
    segments: List[Dict[str, Any]],
    total_duration: float,
    fps: float = 30.0,
    lead_frames: int = 6,
    max_a_sec: float = 8.0,
    min_c_sec: float = 3.0,
    max_c_sec: float = 8.0,
) -> Dict[str, Any]:
    lead_sec = round(lead_frames / fps, 3) if fps > 0 else 0.2
    beats: List[Dict[str, Any]] = []
    n = len(segments)

    consecutive_a_dur = 0.0
    prev_mode = None
    overlay_idx = 0

    for i, seg in enumerate(segments):
        text = seg["text"]
        start = round(seg["start"], 3)
        end = round(seg["end"], 3)
        dur = round(max(0.1, end - start), 3)

        is_first = i == 0
        is_last = i == n - 1
        num_anchor = _find_anchor_word(seg, NUMBER_METRIC_RE)
        cover_match = COVER_CUE_RE.search(text)
        reveal_anchor = _find_anchor_word(seg, REVEAL_CUE_RE)

        # Editorial A/B/C decision
        if is_first:
            mode = "A"
            reason = "Opening beat: establish base visual / hook cleanly."
        elif is_last:
            mode = "A"
            reason = "Closing beat: clean visual breathing room / CTA."
        elif cover_match and prev_mode != "C" and min_c_sec <= dur <= max_c_sec:
            mode = "C"
            reason = f"Full-frame visual explainer cue ('{cover_match.group(0)}')."
        elif num_anchor:
            mode = "B"
            reason = f"Concrete figure/metric ('{num_anchor['word']}') worth highlighting as overlay."
        elif reveal_anchor:
            mode = "B"
            reason = f"Punchline/contrast cue ('{reveal_anchor['word']}') for withheld reveal."
        elif consecutive_a_dur + dur > max_a_sec:
            mode = "B"
            reason = f"Break long Mode A stretch (> {max_a_sec:.1f}s) to keep visual momentum."
        else:
            mode = "A"
            reason = "Let base footage / voice carry the beat without clutter."

        if mode == "A":
            consecutive_a_dur += dur
        else:
            consecutive_a_dur = 0.0

        # 3-Clock Visual Timing
        if mode == "A":
            timing_mode = "none"
            anchor = None
            structure_in = start
            reveal_at = start
        elif reveal_anchor:
            timing_mode = "withheld_reveal"
            anchor = reveal_anchor
            structure_in = round(max(0.0, start - lead_sec), 3)
            reveal_at = anchor["start"]
        elif num_anchor:
            timing_mode = "sync"
            anchor = num_anchor
            structure_in = round(max(0.0, start - lead_sec), 3)
            reveal_at = anchor["start"]
        else:
            timing_mode = "lead"
            anchor = {"word": text.split()[0] if text.split() else text[:12], "start": start, "end": min(end, start + 0.4)}
            structure_in = round(max(0.0, start - lead_sec), 3)
            reveal_at = start

        beat: Dict[str, Any] = {
            "id": f"beat_{i + 1:02d}",
            "mode": mode,
            "mode_label": {"A": "Base Footage", "B": "Transparent Overlay", "C": "Full-Frame Cover"}[mode],
            "start": start,
            "end": end,
            "duration": dur,
            "text": text,
            "reason": reason,
            "timing": {
                "timing_mode": timing_mode,
                "lead_frames": lead_frames if mode != "A" else 0,
                "lead_sec": lead_sec if mode != "A" else 0.0,
                "structure_in": structure_in,
                "reveal_at": reveal_at,
                "anchor_word": anchor["word"] if anchor else None,
            },
        }

        if mode == "B":
            pos = OVERLAY_POSITIONS[overlay_idx % len(OVERLAY_POSITIONS)]
            overlay_idx += 1
            beat["suggested_template"] = "broll_overlay_beat"
            beat["suggested_props"] = {
                "pos": pos,
                "kicker": "KEY FACT" if num_anchor else ("REVEAL" if reveal_anchor else "POINT"),
                "value": num_anchor["word"] if num_anchor else text[:22],
                "caption": text[:48],
                "timing_mode": timing_mode,
                "lead_sec": lead_sec,
                "sync_delay": round(max(0.0, reveal_at - structure_in), 3),
            }
        elif mode == "C":
            beat["suggested_template"] = "callout_card"

        beats.append(beat)
        prev_mode = mode

    counts = {m: sum(1 for b in beats if b["mode"] == m) for m in ("A", "B", "C")}
    plan = {
        "schema": "vpt.pacing_plan.v1",
        "fps": fps,
        "visual_lead_frames": lead_frames,
        "visual_lead_sec": lead_sec,
        "total_duration": round(total_duration, 3),
        "summary": {
            "total_beats": len(beats),
            "mode_counts": counts,
        },
        "beats": beats,
    }
    return plan


def validate_pacing_plan(
    plan: Dict[str, Any],
    max_a_sec: float = 8.0,
    min_c_sec: float = 2.5,
    max_c_sec: float = 9.0,
) -> List[str]:
    warnings: List[str] = []
    beats = plan.get("beats") or []
    if not beats:
        return ["Plan has 0 beats."]

    if beats[0].get("mode") != "A":
        warnings.append(f"Opening beat ({beats[0].get('id')}) is Mode {beats[0].get('mode')}; recommended Mode A to establish base visual.")
    if beats[-1].get("mode") != "A":
        warnings.append(f"Closing beat ({beats[-1].get('id')}) is Mode {beats[-1].get('mode')}; recommended Mode A for clean outro/CTA.")

    a_run = 0.0
    prev_end = 0.0
    prev_mode = None
    for b in beats:
        bid = b.get("id", "?")
        mode = b.get("mode", "A")
        start = float(b.get("start", 0.0))
        end = float(b.get("end", start))
        dur = max(0.0, end - start)

        if start < prev_end - 0.05:
            warnings.append(f"{bid}: overlaps previous beat ({start:.2f}s < {prev_end:.2f}s).")

        if mode == "A":
            a_run += dur
            if a_run > max_a_sec:
                warnings.append(f"{bid}: Mode A stretch reaches {a_run:.1f}s (> {max_a_sec:.1f}s limit) — insert Mode B or C.")
        else:
            a_run = 0.0

        if mode == "C":
            if dur < min_c_sec:
                warnings.append(f"{bid}: Mode C duration {dur:.1f}s is too brief (< {min_c_sec:.1f}s).")
            elif dur > max_c_sec:
                warnings.append(f"{bid}: Mode C duration {dur:.1f}s is too long (> {max_c_sec:.1f}s) — return to Mode A/B.")
            if prev_mode == "C":
                warnings.append(f"{bid}: consecutive Mode C beats without returning to Mode A/B (risk of slideshow feel).")

        prev_end = end
        prev_mode = mode

    return warnings


def render_markdown_table(plan: Dict[str, Any]) -> str:
    lines = [
        "# A/B/C Visual Pacing & Timing Plan",
        "",
        f"- **FPS:** {plan['fps']} | **Visual Lead:** {plan['visual_lead_frames']} frames ({plan['visual_lead_sec']}s) | **Duration:** {plan['total_duration']}s",
        f"- **Beats:** {plan['summary']['total_beats']} (Mode A: {plan['summary']['mode_counts']['A']}, Mode B: {plan['summary']['mode_counts']['B']}, Mode C: {plan['summary']['mode_counts']['C']})",
        "",
        "| Beat | Time | Mode | Timing | Structure In → Reveal | Text / Reason |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for b in plan["beats"]:
        t = b["timing"]
        t_str = f"{b['start']:.2f}–{b['end']:.2f}s"
        timing_str = f"`{t['timing_mode']}`" + (f" ({t['anchor_word']})" if t.get("anchor_word") else "")
        in_out = f"{t['structure_in']:.2f}s → {t['reveal_at']:.2f}s" if b["mode"] != "A" else "—"
        txt = b["text"].replace("|", "\\|")
        rsn = b["reason"].replace("|", "\\|")
        lines.append(f"| {b['id']} | {t_str} | **{b['mode']}** ({b['mode_label']}) | {timing_str} | {in_out} | {txt}<br><sub>{rsn}</sub> |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="video-pro-toolkit Module 7: A/B/C Pacing & Visual Timing Engine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_plan = sub.add_parser("plan", help="Generate A/B/C pacing plan from Whisper .words.json or .karaoke.json")
    p_plan.add_argument("--words", required=True, help="Path to Whisper .words.json or .karaoke.json")
    p_plan.add_argument("--fps", type=float, default=30.0, help="Target video FPS (default: 30)")
    p_plan.add_argument("--lead-frames", type=int, default=6, help="Frames to lead preparatory structure (default: 6)")
    p_plan.add_argument("--max-a-sec", type=float, default=8.0, help="Max continuous Mode A seconds before breaking (default: 8.0)")
    p_plan.add_argument("--out", required=True, help="Output pacing_plan.json path")
    p_plan.add_argument("--md-out", help="Optional Markdown summary table output path")

    p_val = sub.add_parser("validate", help="Validate a pacing_plan.json against A/B/C editorial rhythm rules")
    p_val.add_argument("--plan", required=True, help="Path to pacing_plan.json")
    p_val.add_argument("--max-a-sec", type=float, default=8.0)

    args = parser.parse_args()

    if args.cmd == "plan":
        segments, total_dur = _load_segments_from_json(Path(args.words))
        plan = build_pacing_plan(
            segments=segments,
            total_duration=total_dur,
            fps=args.fps,
            lead_frames=args.lead_frames,
            max_a_sec=args.max_a_sec,
        )
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Wrote pacing plan ({plan['summary']['total_beats']} beats) -> {out_path}")
        print(f"Mode counts: {plan['summary']['mode_counts']}")

        if args.md_out:
            md_path = Path(args.md_out)
            md_path.parent.mkdir(parents=True, exist_ok=True)
            md_path.write_text(render_markdown_table(plan), encoding="utf-8")
            print(f"Wrote markdown table -> {md_path}")

        warnings = validate_pacing_plan(plan, max_a_sec=args.max_a_sec)
        if warnings:
            print("Validation notes:")
            for w in warnings:
                print(f"  - {w}")
        else:
            print("Validation: PASS (0 warnings)")
        return 0

    if args.cmd == "validate":
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8-sig"))
        warnings = validate_pacing_plan(plan, max_a_sec=args.max_a_sec)
        if warnings:
            print(f"Validation found {len(warnings)} warning(s):")
            for w in warnings:
                print(f"  - {w}")
            return 1
        print("Validation: PASS (0 warnings)")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
