---
name: cutaway-lab-reel
description: Create 9:16 vertical Cutaway Lab Engineering Diagram Reels (1080x1920, 30fps, 35-65s) explaining
  how everyday objects and machines work inside from just a short Thai or English topic (e.g., เข็มน้ำมันรู้ได้ยังไง,
  หม้อหุงข้าวรู้ได้ยังไงว่าข้าวสุก, ชักโครกตัดน้ำเองได้ยังไง, เบรก ABS ทำงานยังไง). Features a distinctive
  Emerald-Slate architectural drafting board aesthetic with warm ivory cross-hatched SVG/Canvas cutaways,
  macro zoom-in with PiP mini-map, live telemetry cards & real-time physics graphs, 8-act autonomous storytelling,
  and Voice-First natural 1.0x Gemini 2.5 Flash TTS narration.
---

# Cutaway Lab Reel (`cutaway-lab-reel`)

Turn any short everyday-engineering question or device topic into a complete, publish-ready **9:16 vertical animated cutaway explainer Reel (`1080×1920`, `30 fps`, `35–65s`)** with a distinctive **Emerald-Slate Drafting Lab** identity for `@yourhandle`.

## Signature Visual Identity (Distinct from Classic Blue Blueprint)
- **Canvas:** `1080×1920`, `30 fps`, rendered deterministically via HyperFrames (`index.html` using crisp SVG + Canvas2D).
- **Palette — Emerald Architectural Drafting Board:**
  - Deep pine-slate background `#0B1F1E` with subtle drafting grid (`rgba(110, 210, 195, 0.08)` minor / `0.15` major) and architectural millimeter tick ruler framing the outer border.
  - Warm ivory technical line-art (`#F4F0E4`, `2.5–3.5px` strokes) with **45° diagonal cross-hatched cutaway walls**.
  - **Dual Functional Accents:**
    - Warm Amber-Coral (`#FF8C42` / `#F5B749`) for heat, fluid, electrical current, and highlighted hook headlines.
    - Mint-Cyan (`#3FE0C5`) for sensors, magnetic flux, motion vectors, and live telemetry curves.
    - Soft Coral-Red (`#F26464`) for opposing forces, warnings, or myth-bust `✕` markers.
- **Layout Zones (Zero Overlap):**
  - **Top Bar (`y: 36–88`):** Left `@yourhandle · ไขกลไกรอบตัว` | Center **8-segment animated chapter progress bar** | Right `บท 1/8` (never raw `00:00` timestamps).
  - **Main Cutaway Stage (`y: 120–1260`):** Full cross-section diagram with smooth physics animation, leader-line Thai labels, and **macro zoom-in (`scale 2.0–2.4x`) + top-right PiP mini-map** during mechanism close-up acts.
  - **Caption Strip (`y: 1290–1370`):** Concise Thai narration line (1 short phrase per beat, crisp white bold sans with dark pill backing).
  - **Bottom Live Telemetry Dashboard (`y: 1400–1780`):** Glassmorphic dark-teal cards (`rgba(15, 42, 40, 0.85)`, amber/mint left accent border) dynamically switching per act between:
    1. **2–3 Live Metric Cards** with real-time animated numbers + horizontal bar meters (e.g., `อุณหภูมิ °C`, `แรงดัน Bar`, `ความต้านทาน Ω`).
    2. **Force / Threshold Comparison Bars** (e.g., `แรงดูด 2.38 N` vs `สปริง 0.36 N`).
    3. **Real-Time Physics Line Chart** (`X–Y` curve drawing live with threshold dashed line & glowing cursor dot).

## Autonomous 8-Act Storytelling Blueprint
Given only a short user topic, autonomously research/verify the real physics and write an 8-act Thai script (concise, conversational, clear everyday language — ~110–170 words total):
1. **Act 1 — Hook Question & Live Mystery:** Bold stacked Thai title (`"___ รู้ได้ยังไง?"`) beside the animated full cutaway + moving telemetry.
2. **Act 2 — Counter-Intuitive Reveal:** Debunk the naive assumption (e.g., *"ไม่ได้ใช้กล้องหรือชิป AI"* with `✕` badge) and highlight the real physical hero part (`①`).
3. **Act 3 — Core Anatomy:** Clean leader-line labels pointing to 2–4 key internal components while they move in sync.
4. **Act 4 — Macro Zoom-In + PiP Mini-Map:** Smoothly zoom into the critical contact/valve/sensor mechanism while showing a tiny overview box in the top-right corner.
5. **Act 5 — Physics Threshold in Action:** Drive the main variable past its tipping point (boiling point, float level, pressure limit) while the bottom **Physics Graph / Force Bars** visibly cross the threshold line.
6. **Act 6 — System Output Reaction:** Zoom back out to show the whole machine reacting (switch snaps, gauge needle sweeps, valve shuts, flow reroutes).
7. **Act 7 — Clever Engineering Detail / Comparison:** Show the hidden real-world edge case (e.g., damping so a needle doesn't jitter, or side-by-side `แบบ 1` vs `แบบ 2`).
8. **Act 8 — Memorable Takeaway + Comment CTA:** Crisp 1-sentence conclusion + clean `① / ②` visual comparison prompting viewers to reply in comments.

## Mandatory Voice-First Audio Pipeline (Natural 1.0x Only)
1. **Gemini 2.5 Flash TTS Only:** Generate the entire 8-act narration in one continuous pass with `gemini-2.5-flash-preview-tts` at the default temperature.
2. **One Locked Voice & Tone:** Lock **one single voice** (default `Kore` or `Charon`) and **one identical tone/style prompt** (calm, curious, crystal-clear Thai documentary narrator) across all 8 acts.
3. **Zero Speed-Up (`atempo > 1.0` Forbidden):** Keep every voiceover segment at natural `1.0x` speed. Measure the full track with `ffprobe` and mark boundaries against the actual speech to build `ACT_TIMING = [{ start, end, dur }, ...]`, and feed those exact timestamps directly into `index.html` so every animation, zoom, graph, and subtitle locks 1:1 to the real voiceover.
4. **Sound Design & Mastering:** Mix the placed `1.0x` voiceover with subtle event-synced procedural mechanical foley (clicks, ticks, relays, liquid flow) + ultra-subtle lab ambient bed (`-28 dB`), normalized to `-15 LUFS` (`48 kHz stereo AAC`).

## Workflow & Verification
Read `references/diagram-engine.md` for the exact SVG/Canvas2D layout constants, zoom/PiP camera math, and Voice-First timing assembly pattern.
1. Write the 8-act script + telemetry specs (`acts.json`).
2. Synthesize one continuous narration track at `1.0x` with Gemini 2.5 Flash TTS, measure it with `ffprobe`, and build `timeline.json` from the aligned chapter boundaries.
3. Generate `index.html` (HyperFrames deterministic seek via `window.__hfSeek` / `hf-seek`) driven by `timeline.json`.
4. Render `1080×1920 @ 30fps` via `npx hyperframes render`, mux mastered audio (`-15 LUFS`), extract an 8-frame `storyboard.jpg`, and visually verify zero text clipping/overlap and clean readability before finalizing.

Use the watermark the user specifies in the request, or their own `VIDEO_HANDLE` setting when available. Apply that value to the watermark layer in the generated composition. Leave the watermark blank if the user supplies no value or requests a video without a watermark. `@yourhandle` is an example placeholder.

## Example prompt

ชักโครกตัดน้ำเองได้ยังไง
