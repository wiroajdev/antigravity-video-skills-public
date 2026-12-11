---
name: 3d-tech-explainer-reel
description: Create 9:16 vertical 3D cutaway tech & science explainer Reels (1080x1920, 30fps) from a
  short Thai or English topic (e.g., ไมโครโฟนมือถือทำงานยังไง, How Wi-Fi works, แบตเตอรี่ลิเธียม). Autonomously
  writes a crisp narration script, builds a deterministic Three.js WebGL 3D cutaway scene with glowing
  physics particles, hairline callouts, live oscilloscope/waveform charts, kinetic blur-reveal captions
  with gold keyword highlights, and voiceover + minimal tech BGM, then renders a ready-to-post MP4.
---

# 3D Cutaway Tech & Science Explainer Reel

End-to-end autonomous pipeline that turns a short tech, hardware, or science topic (Thai or English, e.g. `ไมโครโฟนมือถือทำงานยังไง`, `How OLED screens work`, `แบตเตอรี่ลิเธียม`, `How Wi-Fi works`) into a finished **9:16 (`1080×1920`, `30 fps`, `20–45s`) MP4 Reel** in the dark-studio 3D cutaway engineering explainer aesthetic:

- **Backdrop:** Deep warm charcoal studio (`#0b0a08` → `#16110c`) with subtle floating dust bokeh and warm amber/copper rim lighting.
- **Top-Zone Kinetic Captions (top 10%–24%):** Short 3–6 word phrases synced to narration; inactive words stay muted grey (`#75706a`), active words blur-reveal into crisp white (`#f6f4f0`), and key technical terms highlight in **engineering gold** (`#f5c842`).
- **Center 3D Cutaway Stage (Three.js WebGL):** Deterministic `hf-seek` multi-act 3D scene with metallic copper/gold/slate/PCB PBR materials, animated cutaway cross-sections, and glowing **emerald-cyan (`#4df2b8`)** particle fields visualizing invisible physics (sound waves, electrons, ions, photons, airflow, or RF fields).
- **Technical HUD Overlays:** Hairline leader lines (`1px`) with tracked uppercase labels (`CAPACITOR`, `MEMBRANE`, `ANODE`), clean physics equations (`C = ε₀A / g`), micro-footnotes (`Not to scale`), and live glowing emerald oscilloscope/waveform graphs.
- **Audio:** Clear narration voiceover (Gemini 2.5 Flash TTS) ducked over a subtle dark-minimal tech pulse soundtrack (`scripts/generate_tech_bgm.py`), normalized to `-15 LUFS`.

## Prerequisites

- **HyperFrames CLI** (`npx hyperframes`) for deterministic 30fps WebGL/HTML rendering.
- **Three.js** (loaded via local vendor copy or ESM CDN inside the composition).
- **FFmpeg** (`ffmpeg`, `ffprobe`) for audio mixing, loudness normalization, and storyboard verification.
- **Python 3** (stdlib only) for `scripts/generate_tech_bgm.py`.

## Autonomous Workflow

When given a short topic (and optional language, duration, or handle), execute all 5 steps without asking unnecessary questions.

### Step 1: Write the 4-Act Explainer Script & Visual Blueprint

Structure the topic into **4 tight visual acts** (`20–40s` total, ~2.2–2.6 words/sec for natural pacing):
1. **Act 1 — Hook & Macro Reveal (0%–20%):** Show the everyday object or tiny chip in dramatic close-up; state the intriguing question ("How does a chip smaller than a grain of rice hear your voice?").
2. **Act 2 — Cutaway / Internal Anatomy (20%–50%):** Peel back the outer casing in 3D to expose the core mechanism (plates, layers, coils, chambers) with crisp uppercase callout labels and hairline leader lines.
3. **Act 3 — Invisible Physics in Motion (50%–80%):** Trigger glowing emerald-cyan (`#4df2b8`) particle waves/flows + mechanical micro-motion (flexing membrane, moving ions, oscillating field) + optional clean physics equation (`C = ε₀A / g`).
4. **Act 4 — Signal Output & Takeaway (80%–100%):** Show live oscilloscope/waveform panels or summed output signal proving how the physical effect becomes usable digital data, ending with a punchy one-line takeaway.

### Step 2: Generate Voiceover & Minimal Tech BGM

1. **Voiceover (`vo.wav` / `vo.mp3`) — REQUIRED (never skip):**
   - Always generate a real spoken narration track matching the script language (Thai or English).
   - Use `gemini-2.5-flash-preview-tts` with your own `GEMINI_API_KEY`. Synthesize the narration in one pass with one locked voice and style at the default temperature. If the API is unavailable, deliver the script and report the missing narration.
   - Keep speech speed natural (`1.0×`, never sped up); measure exact duration with `ffprobe` and set composition `data-duration` = `ceil(vo_duration + 2.0)`.
   - Build the timed caption phrase array (`CAPTIONS`) aligned to the voiceover timestamps, marking 1–2 technical keywords per phrase with `gold: true`.
2. **Background Tech Pulse (`bgm.wav`):**
   ```bash
   python3 <skill_dir>/scripts/generate_tech_bgm.py \
     --output reels/<topic-slug>-explainer/bgm.wav \
     --duration <DURATION> \
     --mood pulse \
     --seed 42
   ```
   - Supported `--mood`: `pulse`, `minimal`, `cinematic`.

### Step 3: Build the Deterministic HyperFrames + Three.js Composition

1. Copy `references/template.html` into `reels/<topic-slug>-explainer/index.html`.
2. Customize the `SCENE_CONFIG`, `CAPTIONS`, `CALLOUTS`, and Three.js `buildScene(scene)` / `updateScene(t, dur)` functions for the specific topic:
   - Use **pure deterministic functions of `t`** inside `updateScene(t)` (never `Math.random()` per frame, never `requestAnimationFrame` loops that ignore `hf-seek`).
   - Animate camera position/target smoothly across the 4 acts using eased interpolation (`smoothstep`).
   - Use PBR metallic/copper/gold/PCB materials (`MeshStandardMaterial`) with 3-point studio lighting (warm key, cool rim, soft fill).
   - Keep `window.__timelines[compId]` registered and bind `window.addEventListener("hf-seek", ...)` so HyperFrames captures every frame deterministically.
   - For complex custom 3D hardware shapes, you may also load a free CC0 `.glb` or Hyper3D `.glb` via `GLTFLoader`.

### Step 4: Lint, Render & Mix Audio

1. **Lint composition:**
   ```bash
   npx hyperframes lint reels/<topic-slug>-explainer
   ```
2. **Render silent 3D video (30 fps, 1080×1920):**
   ```bash
   npx hyperframes render reels/<topic-slug>-explainer \
     -o reels/<topic-slug>-explainer/video_silent.mp4 --fps 30
   ```
3. **Mix voiceover + ducked tech BGM and normalize to `-15 LUFS`:**
   ```bash
   ffmpeg -y -i reels/<topic-slug>-explainer/video_silent.mp4 \
     -i reels/<topic-slug>-explainer/vo.wav \
     -i reels/<topic-slug>-explainer/bgm.wav \
     -filter_complex "[1:a]adelay=500|500,volume=1.0[vo];[2:a]volume=0.16,afade=t=in:st=0:d=0.8,afade=t=out:st=<DUR-1.5>:d=1.5[bg];[vo][bg]amix=inputs=2:duration=longest:dropout_transition=2,loudnorm=I=-15:TP=-1.5:LRA=11[aout]" \
     -map 0:v:0 -map "[aout]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
     reels/<topic-slug>-explainer/<topic-slug>_explainer.mp4
   ```
   *(Always verify the final MP4 includes both the voiceover narration and ducked BGM — never deliver a music-only explainer unless the user explicitly asks for silent/music-only.)*

### Step 5: Verify Specs & Visual Quality

- Run `ffprobe` to verify `1080×1920`, `30 fps`, H.264 + AAC, and exact duration.
- Extract a 4×2 contact sheet (`storyboard.jpg`) via FFmpeg and visually inspect every act: check caption legibility & gold keyword contrast, 3D cutaway framing (nothing clipped behind top captions or bottom oscilloscope), glowing particle visibility, and smooth progression.
- Fix any visual or timing defect and re-render before delivering the final MP4.

## Quality Checklist

- [ ] Exact `1080×1920` (9:16), `30 fps`, H.264 + AAC 48kHz, normalized near `-15 LUFS`.
- [ ] Dark warm-charcoal studio backdrop with copper/gold/slate 3D cutaway model and glowing emerald-cyan (`#4df2b8`) physics particles.
- [ ] Top-zone kinetic blur-reveal captions with dimmed inactive words, bright white active words, and gold technical keywords.
- [ ] At least 2 technical HUD callout labels/formulas + live animated oscilloscope or signal graph in the finale act.
- [ ] 100% deterministic `hf-seek` rendering with zero jitter or blank WebGL frames.

## Example prompt

ใช้สกิล 3d-tech-explainer-reel ทำคลิปแนวตั้ง 9:16 อธิบายว่า ไมโครโฟนมือถือทำงานยังไง ความยาว 25 วินาที

## Creator Watermark

Use the watermark the user specifies in the request, or their own `VIDEO_HANDLE` setting when available. Set `CONFIG.handle` to that value in the copied template. Leave the watermark blank if the user supplies no value or requests a video without a watermark. `@yourhandle` is an example placeholder.
