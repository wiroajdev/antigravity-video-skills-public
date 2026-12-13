# Motion Pacing & Precision Visual Timing Guide

A universal visual-direction reference for **all video skills** (`paul-kimmy-netflix-doc`, `ww-marvel-epic`, `shopee-affiliate-video`, `gadget-review-studio`, `github-skill-tutorial-video`, `3d-tech-explainer-reel`, `cutaway-lab-reel`, `tech-neon-breakdown-reel`, `thai-geo-story-reel`, and any Talking-Head or hybrid project).

---

## 1. The A / B / C Visual Rhythm System

Whether the base visual is a **talking-head speaker**, **AI Veo/Flow footage**, **product B-roll**, or **screen recording**, alternate deliberately across 3 treatments instead of dumping graphics on every line:

| Mode | Name | Visual Behavior | When to Use |
| :--- | :--- | :--- | :--- |
| **A** | **Base Footage** | Clean base video/photo with zero extra graphics (only subtitles if enabled). | Opening hook, emotional/story beats, product hero shots, closing outro CTA. |
| **B** | **Transparent Overlay** | Base video stays visible; a single transparent HyperFrames card/stat/keyword sits on a safe edge (`broll_overlay_beat.html`). | Concrete figures, prices, specs, keywords, short callouts — **1 idea on screen at a time**, exits cleanly when the beat ends. |
| **C** | **Full-Frame Cover** | Opaque full-frame motion scene (comparison table, 3D cutaway, diagram, chart) covers base footage for **3–8 seconds**. | Multi-part explanations, comparisons (`vs`), step-by-step processes, data charts. |

### Editorial Rhythm Rules (Enforced by `pacing_planner.py`)
1. **Open on A, Close on A** — let the viewer connect with the opening visual and land cleanly on the closing CTA.
2. **Max Mode A stretch ≤ 8.0 seconds** — break longer stretches with a Mode B overlay or Mode C cover to prevent viewer drop-off.
3. **Mode C runs 3–8 seconds** — always return to Mode A or B between consecutive Mode C scenes so the video never feels like a flat slideshow.
4. **One idea per beat** — never stack multiple unrelated overlays simultaneously; clear the previous overlay before introducing the next.

---

## 2. The 3-Clock Precision Visual Timing Model

Pair `whisper_sync.py` (exact `wordStart` timestamps) with `pacing_planner.py` to time every visual element intentionally:

| Timing Mode | Offset vs Spoken Word | Use For |
| :--- | :--- | :--- |
| **`lead`** | **−6 frames** (`−0.20s` @ 30fps, `−0.25s` @ 24fps) | Preparatory structure: card frames, chart axes, callout rails, containers (prepares the viewer's eye without spoiling the answer). |
| **`sync`** | **Exact `wordStart`** (`audioNow`) | New key facts: numbers, percentages, prices (`฿299`), specs, final chart bar values. The value must be **readable and settled** on the spoken word — not just starting a slow fade. |
| **`withheld_reveal`** | **Gated until exact `wordStart`** | Punchlines, negations, withheld answers, plot twists (`แต่`, `ความลับ`, `คำตอบ`, `ผลลัพธ์`). Keep hidden/blurred until the revealing word is spoken. |

---

## 3. Motion Craft & Animation Principles (GSAP / HyperFrames)

- **No robotic `linear` UI motion:** Use `power3.out` for crisp entrances, `back.out(1.4–1.6)` for punchy stat/badge settles, and `power2.in` for brisk exits (`0.25–0.35s`).
- **Safe-Zone Edge Discipline (9:16):** Place Mode B overlays in `top-left`, `top-right`, `bottom-left`, or `bottom-right` with ≥ `128px` right margin (clears TikTok/Reels action icons) and ≥ `380px` bottom margin (clears captions/UI), keeping the center focal area unobstructed.
- **Thai Text Purity:** Always render via HyperFrames (`hf_render.py`, native Chromium HarfBuzz) for motion graphics, or `thai_text.py` for static Pillow frames. Never use raw `PIL.ImageDraw.text()` or unshaped Canvas text for Thai.
