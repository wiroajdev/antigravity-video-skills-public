# Cutaway Lab Diagram Engine Reference

## 1. Canvas & Grid Constants (`1080×1920`)
- Background fill: `#0B1F1E` (deep emerald-slate).
- Outer architectural drafting border: inset `24px`, stroke `rgba(244, 240, 228, 0.35)`, with millimeter tick marks every `36px` along left/right edges.
- Drafting grid: minor lines every `45px` (`rgba(110, 210, 195, 0.07)`), major lines every `180px` (`rgba(110, 210, 195, 0.14)`).
- Watermark: `@yourhandle · ไขกลไกรอบตัว` top-left (`x: 44, y: 46`, `#F5B749` / `#F4F0E4`).
- 8-Segment Chapter Bar: centered top (`y: 54`, 8 rounded pills `36×6px` with `8px` gap; active segment `#F5B749`, completed `rgba(63, 224, 197, 0.7)`, upcoming `rgba(244, 240, 228, 0.2)`).
- Top-right chapter indicator: `บท {actIndex}/8` (`x: 1036, y: 46`). Never show `00:00` timestamps.

## 2. Smooth Macro Zoom + PiP Mini-Map
During Act 4–5 (mechanism close-up):
- Interpolate camera transform `(scale, tx, ty)` with `smoothstep` over `0.6s`:
  - Normal view: `scale = 1.0`, centered on main cutaway (`y: 140..1240`).
  - Macro zoom: `scale = 2.1..2.5`, focused on `(focusX, focusY)` inside a clipped stage rectangle `(44, 120, 992, 1140)`.
- Draw a **PiP Mini-Map** (`220×150px`) in the top-right corner of the stage (`x: 796, y: 144`) showing the full schematic at mini scale with an amber highlight rectangle indicating the zoomed region.

## 3. Bottom Telemetry HUD Modes (`y: 1400..1790`)
- **Mode A — Dual/Triple Live Metric Cards:** Rounded dark-teal glass cards (`rx: 16`, fill `rgba(14, 38, 36, 0.88)`, border `1.5px solid rgba(63, 224, 197, 0.28)`), bold tabular numeric readout (`52px`), unit label, and animated fill bar (`#F5B749` or `#3FE0C5`).
- **Mode B — Force / Balance Bars:** Stacked horizontal comparison bars (`แรงหลัก` in `#3FE0C5` vs `แรงต้าน` in `#F26464`) with real-time numeric readouts crossing at the trigger point.
- **Mode C — Real-Time Physics Line Graph:** Clean `X–Y` axes (`920×260px`) with dashed threshold line (`#F26464`), smooth live-drawn curve (`#3FE0C5` / `#F5B749`), and glowing endpoint dot.

## 4. Voice-First Timing JSON Schema
```json
{
  "topic": "ชักโครกตัดน้ำเองได้ยังไง",
  "voice": "Kore",
  "totalDuration": 46.8,
  "acts": [
    {
      "index": 1,
      "label": "คำถามเปิด",
      "narration": "เคยสงสัยไหมครับ ว่าทำไมน้ำในถังชักโครกถึงหยุดไหลพอดีทุกครั้ง?",
      "caption": "ทำไมน้ำในถังหยุดไหลพอดีทุกครั้ง?",
      "start": 0.30,
      "end": 5.42,
      "hudMode": "metrics"
    }
  ]
}
```
Always compute `start` and `end` from actual `ffprobe` measurements of natural `1.0x` Gemini 2.5 Flash TTS audio files. Never compress or speed up speech.
