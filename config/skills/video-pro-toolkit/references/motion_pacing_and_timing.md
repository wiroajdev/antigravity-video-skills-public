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

---

## 4. Adaptive 16:9-in-9:16 Framing Standard (Zero Black Bars)

Modeled after proven editorial TikTok news/storytelling editing (e.g., `@kru.pbeeza`): never blindly center-crop wide `16:9` clips when cropping cuts off essential meaning (UI dashboards, headlines, graphs, wide interviews, left/right subjects), and **never leave flat black letterbox bars**.

Instead, choose the best framing **per shot** using `scripts/adaptive_frame.py`:

| Mode | When to Use | Visual Treatment (`1080×1920`) |
| :--- | :--- | :--- |
| **`full`** (Full-Frame `9:16`) | 1) ถ่ายมาเป็นแนวตั้งอยู่แล้ว 2) จุดสนใจมีจุดเดียวและอยู่กลางภาพ (หน้าคนพูด, สินค้า, มือที่กำลังทำ) 3) ต้องการอารมณ์/ความดื่มด่ำ (hook ช่วงเปิด, reaction, บรรยากาศ) 4) Crop แล้วไม่เสียข้อมูลสำคัญและภาพยังคมพอ | Scale-to-fill `1080×1920` center crop (+ optional light scrim `--fg-dim`). |
| **`framed_blur`** (Framed `16:9` + Self-Blur BG) | ใช้บางส่วนของเฟรมเมื่อ: 1) มีตัวหนังสือ/รายละเอียด (หน้าจอคอม, กราฟ, โค้ด, สไลด์) 2) ความกว้างคือเนื้อหา (คนสองคนคุยกัน, เปรียบเทียบซ้าย–ขวา, วิวกว้าง) 3) ต้องเห็นสองอย่างพร้อมกัน (หน้าผู้พูดกับหน้าจอ) 4) Footage เป็นหลักฐานประกอบ (ข่าว, โพสต์, คลิปที่พูดถึง) | Crisp full-width frame (`--frame-width 980`, `--border-px 4`, centered around `y = 900`) over a **heavily blurred + darkened scaled-to-fill copy of the exact same clip/image**. |
| **`framed_bg`** (Framed `16:9` + Meaningful Custom BG) | เหมือน `framed_blur` แต่ต้องการ **Background Video ที่มีความหมาย** เฉพาะด้านหลัง (เช่น มือพิมพ์แล็ปท็อป, ห้องเซิร์ฟเวอร์, ถนนในเมือง) | Same crisp framed foreground floating over `--bg <path>` (blurred + dimmed, strictly forward-only). |

### Rhythm & Safe-Zone Guidelines
- Alternate **`full` ↔ `framed_blur`/`framed_bg` ↔ Mode C graphic card** every **2–4 seconds** to keep visual momentum high.
- Keep framed windows and headline pills **below `y = 210px`** (clears TikTok's top Search bar) and above the bottom subtitle/CTA zone.
- When showing external news/UI/footage, include a small source credit label in the safe top-right corner (`y >= 215px`, `right >= 64px`).

```powershell
# Auto-detect (landscape -> framed_blur, vertical -> full)
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\adaptive_frame.py" `
  -i ".\clip_16x9.mp4" -o ".\out_9x16.mp4" --mode auto --preview-frame ".\preview.jpg"

# Framed 16:9 over a separate meaningful background video
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\adaptive_frame.py" `
  -i ".\news_ui.png" --bg ".\broll_typing.mp4" --loop-bg --duration 4.5 `
  --mode framed_bg -o ".\scene_ui.mp4"
```
