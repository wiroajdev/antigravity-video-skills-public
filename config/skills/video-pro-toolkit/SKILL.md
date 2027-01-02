---
name: video-pro-toolkit
description: >
  Shared video production upgrade toolkit used across all video skills
  (paul-kimmy-netflix-doc, ww-marvel-epic, shopee-affiliate-video,
  github-skill-tutorial-video, and future video skills). Provides 3 modular
  engines: (1) Whisper word-level audio/video sync (faster-whisper) for exact
  karaoke subtitles, silence detection, and SFX timing, (2) Openverse API
  fetcher with shared cache for free CC0/CC-BY real SFX and stock images (no
  API key required), and (3) HyperFrames HTML/CSS/GSAP themeable motion
  graphics renderer with native Chromium HarfBuzz Thai shaping and built-in
  brand themes (netflix, marvel, shopee, cyber_indigo, creator_cream). Use
  whenever any video skill needs exact word-level subtitle sync, real SFX /
  stock media, or pro-grade HTML/GSAP motion graphics overlays.
---

# Video Pro Toolkit (Shared Video Upgrade Engine)

A centralized, opt-in toolkit designed to elevate every video skill in this workspace **without breaking each skill's unique brand identity**. Each domain skill keeps its own script style, pacing, and color palette, and calls these 3 engines with its theme preset.

## Directory & Shared Paths
- **Scripts:** `C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\`
  - `whisper_sync.py` — Module 1: Word-level timestamps, `--script-file` Thai forced alignment, karaoke chunks, SRT, silence gaps
  - `openverse_assets.py` — Module 2: Free CC0/BY SFX & stock image fetcher with keyword relevance scoring + shared cache
  - `hf_render.py` — Module 3: Themeable HyperFrames HTML/GSAP renderer (`--props-file`, `--transparent` WebM/MOV alpha)
  - `sfx_mixer.py` — Module 4: One-command real SFX layer mixer (`bed.wav` + `cues.json` + Openverse SFX -> `bed_pro.wav`)
  - `vpt_runtime.py` — Module 5: Shared Python runtime (`FastClipCache` 4.5x faster sequential reader + `SubtitleTrack` `.karaoke.json` loader)
  - `style_registry.py` — Module 6: Zero-Touch Read-Only Style & Theme Catalog (`list`, `resolve`, `preview`, `register`) scanning all video & image themes/templates/fonts live without altering existing skills' DNA
  - `pacing_planner.py` — Module 7: A/B/C Visual Pacing & 3-Clock Precision Timing Engine (`plan`, `validate`) for Mode A (Base Footage) / Mode B (Transparent Overlay) / Mode C (Full-Frame Cover) with 6-frame lead, exact word-sync, and withheld reveals
  - `voice_enhance.py` — Module 8: Studio Vocal Cleanup (`noisereduce`) + Spotify `pedalboard` C++ FX Presets (`clean`, `podcast`, `cinema`, `warm`, `radio`, `phone`) + silence trim + `-14 LUFS` loudness normalization
  - `audio_studio.py` — Module 9: One-Command Audio Studio (Gemini TTS / Edge-TTS / User Recording -> Auto Silence Trim + 0.45s leading pad -> `vo_manifest.json` -> Whisper sync -> Voice Enhance/FX -> BGM Auto-Ducking + SFX -> `-14 LUFS` `master_audio.wav`)
  - `parallax_25d.py` — Module 10: Zero-Quota 2.5D Parallax Renderer (true 3D OpenCV homography, 6 camera presets, 3D particles, works with `gflow_decompose_image_layers` 0-credit RGBA layers or local `rembg`/GrabCut 2-layer split)
  - `adaptive_frame.py` — Module 11: Adaptive 16:9-in-9:16 Framing Helper (`auto` / `full` / `framed_blur` / `framed_bg`) — zero black bars, crisp bordered window over blurred self-background or meaningful custom B-roll
  - `satellite_route_fetch.py` — Module 12: Zero-API-Key Satellite Route Map Fetcher (Esri World Imagery stitched tiles + OSRM real road polylines + Open-Meteo elevation profile + optional Overpass rivers) feeding `templates/satellite_route_map.html`
  - `thai_text.py` — Mandatory HarfBuzz + FreeType Thai renderer for any Pillow/PIL fallback
- **Templates:** `C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\templates\`
  - `title_card.html`, `lower_third.html`, `callout_card.html`, `broll_overlay_beat.html`, `karaoke_subs.html`, `pros_cons_card.html`, `compare_table_4col.html`, `tier_hud_overlay.html`
- **References:** `C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\references\motion_pacing_and_timing.md`
- **Shared Asset Cache:** `C:\Users\wiroa\.gemini\config\shared\video_assets_cache\` (reused across all skills)

> **Windows PowerShell Note:** Invoke HyperFrames via `hyperframes.cmd` (or `hf_render.py`, which handles `.cmd` automatically) because PowerShell ExecutionPolicy blocks `.ps1` shims.
> **Thai Text Rule:** HyperFrames renders via Chromium HarfBuzz natively (100% accurate Thai vowels/tone marks + emojis). For any Pillow/PIL fallback image or storyboard, ALWAYS use `scripts/thai_text.py` (`thai_text.draw_text`) and NEVER raw `PIL.ImageDraw.text()`.

---

## Module 1 — `whisper_sync.py` (Word-Level Sync & Subtitles)

Run immediately after generating voiceover (Gemini TTS / edge-tts) or receiving a user's recorded voiceover / talking-head clip:

```powershell
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\whisper_sync.py" `
  "path\to\voiceover.wav" --out-dir ".\sync" --lang th --model base --script-file ".\clean_script.txt"
```

> **Thai Accuracy Tip:** Pass `--script-file` (1 clean subtitle line per row) to force-align 100% accurate Thai text onto Whisper's detected speech timestamps (eliminates Whisper Thai typos and mid-word splits while keeping fast CPU `base` speed).

**Outputs:**
1. `<name>.words.json` — Word-level `{word, start, end, probability}`, segments, and `silences[]` (ideal for auto-jump-cuts or placing `whoosh`/`pop` SFX on exact keywords).
2. `<name>.karaoke.json` — Mobile-safe grouped caption chunks ready for `karaoke_subs.html` or Python subtitle overlays.
3. `<name>.srt` — Standard SRT subtitle file.

---

## Module 2 — `openverse_assets.py` (Free Real SFX & Stock Images)

Zero API key required. Filters strictly to safe licenses (`cc0,pdm,by`), prefers `CC0`/`PDM` first, caches in `C:\Users\wiroa\.gemini\config\shared\video_assets_cache\`, and appends attribution to `CREDITS.md` in `--dest`.

```powershell
# Search without downloading
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\openverse_assets.py" `
  search audio "whoosh" --limit 5

# Fetch best short SFX (<= 4s) into shared cache + copy to project folder
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\openverse_assets.py" `
  fetch audio "deep whoosh" --max-sec 4 --dest ".\assets\sfx" --name sfx_whoosh

# Fetch stock/historical image
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\openverse_assets.py" `
  fetch image "server room dark" --dest ".\assets\images" --name bg_server
```

---

## Module 3 — `hf_render.py` (Themeable HyperFrames Motion Graphics)

Render pro-grade HTML/CSS/GSAP motion graphics (with spring physics, glassmorphism, and native Thai shaping) tailored to each video skill's theme preset:

| Preset (`--theme`) | Matching Skill | Visual Style |
| :--- | :--- | :--- |
| `netflix` | `paul-kimmy-netflix-doc` | Obsidian dark, crimson `#E50914`, glassmorphic |
| `marvel` | `ww-marvel-epic` | Deep void, emerald `#10B981` + gold metallic |
| `shopee` | `shopee-affiliate-video` | Vibrant Shopee orange `#EE4D2D` + gold pop |
| `cyber_indigo` | `github-skill-tutorial-video` | Cyber indigo `#6366F1` + cyan `#22D3EE` |
| `creator_cream` | Talking-head / creator style | Warm grid paper `#F5F2E9`, coral `#F05A28` & ink |
| `peak_picks` | `gadget-review-studio` / Top-N Roundups (all video skills) | Charcoal-navy `#1B1E26`, signal-orange `#F36815`, condensed caps HUD + Pros/Cons + 4-col compare |

**Examples:**

```powershell
# 1) Chapter / Hook Title Card (9:16)
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\hf_render.py" `
  --template title_card --theme netflix --aspect 9:16 --duration 3.5 `
  --props '{"badge":"CHAPTER 01","title":"เบื้องหลังดีลลับ","subtitle":"ข้อมูลจริง พ.ศ. 2569"}' `
  --output ".\renders\ch01_title.mp4"

# 2) Transparent Lower Third Overlay (.webm with alpha — use --props-file on Windows PowerShell!)
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\hf_render.py" `
  --template lower_third --theme cyber_indigo --aspect 9:16 --duration 4.0 --transparent `
  --props-file ".\props_lower_third.json" `
  --output ".\renders\lt_repo.webm"

# 3) Metric / Price / Gauge Callout Card
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\hf_render.py" `
  --template callout_card --theme shopee --aspect 9:16 --duration 3.0 `
  --props '{"label":"// FLASH SALE","pill":"ลด 50%","value":"฿299","percent":92,"note":"ส่งฟรี มีเก็บเงินปลายทาง"}' `
  --output ".\renders\price_card.mp4"

# 4) Word-Highlight Karaoke Subtitles from Whisper JSON (transparent overlay)
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\hf_render.py" `
  --template karaoke_subs --theme creator_cream --aspect 9:16 --transparent `
  --karaoke-json ".\sync\voiceover.karaoke.json" `
  --output ".\renders\karaoke_subs.webm"
```

You can also pass `--theme-json '{"accent":"#FF0055"}'` to override any color/font token per project, or pass a custom `.html` path to `--template`.

### Editorial Documentary Pack (Vox / Johnny Harris Style — Built-in Templates)
All 4 templates enforce TikTok `9:16` safe zones (`y >= 248px` top clearance, `x <= 940px` right clearance), native HarfBuzz Thai shaping, deterministic GSAP timelines, and support `--transparent` or `16:9` landscape:
- **`news_highlighter`** — Broadsheet/article sheet with 2.5D camera push-in, animated yellow/red marker highlighter sweeps (`highlights: [{text, at, color}]`), hand-drawn SVG red pen circle (`circle_text`, `circle_at`), and bottom editorial callout (`callout_text`, `callout_stat`). Supports `paper_tone: "cream" | "dark_slate"`, `handcrafted: true` (torn-paper edges + 8fps stop-motion boiling-line feel!), and optional `bg_image`.
- **`evidence_collage`** — Investigative paper-cutout board with 2–4 pinned cards (`cards: [{tag, stat, title, desc, image, dark, rot}]`), animated SVG red yarn connectors, floating relationship pills (`link_labels`), optional `handcrafted: true` (torn-paper cutouts + 8fps stop-motion boiling-line jitter), and gentle camera drift.
- **`finance_chart_anim`** — Animated financial & unit-economics data journalism card supporting `chart_type: "bar_compare"` (growing bars + `delta_badge` shock stamp) and `chart_type: "line_trend"` (animated SVG curve + shaded area + milestone nodes).
- **`world_geo_map`** — Real Natural Earth 50m world/regional documentary map (`map_style: "dark_intel" | "vox_parchment" | "topo_relief" | "topo_dark"`, where `topo_relief` & `topo_dark` render a bundled 4K 3D hillshaded mountain/elevation terrain raster aligned 1:1 with real country borders!), animated camera pan/zoom, pulsing radar pins (`pins: [{city|lat/lon, label, stat, sub}]`), curved route arcs with automatic Haversine distance (`km`), and floating city stat cards.
- **`satellite_route_map`** — 2D Top-Down Dark Satellite Route Documentary Map (road-level zoom `40 → 20 → 10 → 5 กม.`) powered by `scripts/satellite_route_fetch.py` (free Esri World Imagery stitched tiles + OSRM real road geometry + Open-Meteo elevation profile + optional Overpass rivers). Features smooth North-Up tracking Pan & Zoom, dynamic scale bar + `N` compass, glowing crimson congested routes (with bumper-to-bumper 2D cars) vs golden bypass routes (with glowing tangent-rotating hero car), Thai highway shields, tethered Polaroid photo callouts with white leader lines, animated elevation profile graph, stat overlays, and bottom-half `01/02/03` outro summary card.

### Business Case Study & 3D System Diagram Pack (High-LTV — Built-in Templates)
All 3 templates include crisp built-in SVG vector icons (zero raw emoji boxes), `9:16` TikTok safe zones + `16:9` landscape layout, `--transparent` support, and Frame-0 instant legibility:
- **`workflow_pipeline`** — Glassmorphic AI Automation / System Pipeline (2–4 nodes with glowing SVG data conduit, Lucide vector icons `bot|brain|database|zap|dollar|mail|chart|users|rocket|cpu`, per-step metric pills, and bottom ROI summary bar).
- **`isometric_stack`** — True CSS 3D Isometric floating architecture/business layers (2–4 translucent glowing plates levitating sequentially) paired with flat, mobile-sharp Thai legend spec cards.
- **`case_study_kpi_flow`** — Executive Before → After AI transformation card + 3 animated KPI impact tiles (`-79%`, `3 วิ`, `+38%`) + "Pause & Save" cheat-sheet footer bar.

### Screen-Studio 3D Tech / AI Demo Engine (Built-in Template)
- **`screen_studio_3d`** — 3D tilted macOS Browser or iPhone mockup (`device: "browser" | "phone"`) with keyframe smooth zoom (`focus_points: [{x, y, scale, at, click}]`), stylized macOS cursor + glowing click ripple, supports any screenshot/screen-recording via `media_src` (or built-in AI Agent dashboard mockup), plus `--transparent` overlay mode.

## Compositing Transparent Overlays with FFmpeg
```powershell
ffmpeg -y -i base_video.mp4 -c:v libvpx-vp9 -i overlay.webm `
  -filter_complex "[0:v][1:v]overlay=0:0:shortest=1" -c:a copy output.mp4
```

---

## Module 4 — `sfx_mixer.py` (One-Command Real SFX Layering)
Layer fetched Openverse SFX files directly onto `bed.wav` at exact `cues.json` timestamps (`boom`, `whoosh`, `slam`, `thunder`, `click`, `pop`) with automatic peak limiting:

```powershell
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\sfx_mixer.py" `
  --bed ".\bed.wav" --cues ".\cues.json" --sfx-dir ".\sfx" --out ".\bed_pro.wav"
```

## Module 5 — `vpt_runtime.py` (`FastClipCache` + `SubtitleTrack`)
Import directly inside any skill's `render_*.py` to avoid rewriting video readers and subtitle loaders:

```python
import sys
sys.path.insert(0, r"C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts")
from vpt_runtime import FastClipCache, SubtitleTrack

clips = FastClipCache(base_dir=GRADED_DIR, fps=23.976)
subs = SubtitleTrack.from_karaoke_json("sync/vo.karaoke.json")
frame = clips.get_frame_pil("v01_emerald.mp4", t)
caption = subs.text_at(t)
```

---

## Module 7 — `pacing_planner.py` (A/B/C Visual Pacing & 3-Clock Precision Timing)
Turn any Whisper `.words.json` or `.karaoke.json` into a structured **A / B / C pacing plan** (works for both Talking-Head and Non-Talking-Head / AI Footage / Product / Documentary videos) with **6-frame structural lead (`lead`)**, **exact word-sync (`sync`)**, and **punchline gating (`withheld_reveal`)**:

```powershell
# 1) Generate A/B/C pacing plan + readable Markdown breakdown
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\pacing_planner.py" plan `
  --words ".\sync\voiceover.words.json" --fps 30 --lead-frames 6 `
  --out ".\pacing_plan.json" --md-out ".\pacing_plan.md"

# 2) Validate any custom/edited pacing plan against rhythm rules (Mode A <= 8s, Mode C 3-8s, no back-to-back C)
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\pacing_planner.py" validate `
  --plan ".\pacing_plan.json"

# 3) Render a Mode B transparent edge overlay beat with 6-frame lead + word-sync reveal
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\hf_render.py" `
  --template broll_overlay_beat --theme cyber_indigo --aspect 9:16 --duration 3.2 --transparent `
  --props-file ".\beat_02_props.json" --output ".\renders\beat_02_overlay.webm"
```

Full visual-direction rules: `references/motion_pacing_and_timing.md`.

---

## Module 8 — `voice_enhance.py` (Studio Vocal Cleanup & Pedalboard FX)
Clean up user-recorded voiceovers (fan/AC noise reduction via `noisereduce`), apply CPU-fast Spotify `pedalboard` studio FX chains, trim dead silence, and normalize to `-14 LUFS`:

- **Presets:** `clean` (TTS default), `podcast` (user mic / talking-head / gadget review), `cinema` (deep narrator + subtle room), `warm` (storytelling), `radio` (walkie-talkie / dispatch), `phone` (telephone / wiretap), `none` (bypass FX).

```powershell
# Clean a user's mic recording for talking-head / gadget review
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\voice_enhance.py" `
  ".\my_mic.m4a" -o ".\voice_clean.wav" --preset podcast --denoise --trim-silence --lufs -14

# Apply radio/phone FX to a documentary clip
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\voice_enhance.py" `
  ".\dispatch.wav" -o ".\dispatch_radio.wav" --preset radio
```

---

## Module 9 — `audio_studio.py` (One-Command Audio Studio)
End-to-end audio production in a single command: synthesizes or ingests voiceover, auto-trims silence per line (preserving `0.45s` leading pad), applies studio vocal FX (including per-line overrides like `"fx": "radio"`), exports millisecond-accurate `vo_manifest.json`, runs `whisper_sync.py` (`.words.json`, `.karaoke.json`, `.srt`), mixes auto-ducked BGM + real/procedural SFX, and masters to `-14 LUFS` `master_audio.wav`.

```powershell
# 1) Script/Manifest -> Gemini TTS -> Auto-Trim -> vo_manifest.json -> Whisper -> Master WAV
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\audio_studio.py" `
  --manifest-in ".\lines.json" --out-dir ".\audio_out" `
  --engine gemini --voice Kore --lang th --preset clean --whisper --bgm ".\bgm.mp3"

# 2) User's own voice recording -> Denoise + Podcast FX + BGM Auto-Ducking + Whisper -> Master WAV
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\audio_studio.py" `
  --voice-file ".\my_voice.m4a" --out-dir ".\audio_out" `
  --preset podcast --denoise --whisper --bgm ".\bgm.mp3"
```

## Module 10 — `parallax_25d.py` (Zero-Quota 2.5D Parallax Scene Engine)
Turn any flat photo (news photo, historical photo, product shot, or illustration) into a crisp **30fps / 60fps true-3D-perspective 2.5D parallax MP4** with zero AI morphing and **zero `image-generator` quota**:

- **Recommended Layer Source (Premium, 0 Veo credits, 1 request):** Call MCP `gflow_decompose_image_layers` on the flat image -> pass the output folder to `--layers-dir`.
- **Fast Local Fallback (0 quota, offline):** Pass `--single-image` (uses `rembg` if installed, else OpenCV GrabCut + Telea inpaint for 2-layer product/portrait split).
- **Camera Presets (`--camera`):** `figure8_loop` (default seamless loop), `push_in`, `pull_out`, `pan_drift`, `dolly_zoom` (Hitchcock Vertigo), `aerial_roll`.
- **Depth Intensity (`--intensity`):** `low` (grounded portrait/news), `medium` (default Netflix-doc), `high` (dramatic 3D).
- **Atmospheric 3D FX (`--fx`):** `none`, `embers`, `fairy_motes`, `stars`, `rain`.

```powershell
# 1) Render from gflow_decompose_image_layers output folder (auto Z-depth, 0 Veo credits)
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\parallax_25d.py" `
  --layers-dir ".\decomposed_layers" --output ".\broll_25d.mp4" --qa-sheet ".\qa_25d.png" `
  --camera figure8_loop --intensity medium --fx embers --fps 30 --duration 5.0

# 2) Quick local 0-quota 2-layer split from a single product/portrait photo
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\parallax_25d.py" `
  --single-image ".\product.jpg" --output ".\product_25d.mp4" `
  --camera push_in --intensity low --aspect 9:16 --fps 30 --duration 4.0

# 3) Full custom scene_config.json (per-layer Z, bob/rot/Bezier flight)
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\parallax_25d.py" `
  --config ".\scene_config.json" --output ".\custom_25d.mp4"
```

---

## Module 11 — `broll_fetcher.py` (Real 4K/HD Watermark-Free B-Roll Video Fetcher & Auto-Ranker)
Fetches real moving footage (4K/1080p, watermark-free, Pixabay Commercial License) with shared local caching (`C:\Users\wiroa\.gemini\config\shared\video_assets_cache\broll_videos\`), automatic `CREDITS_BROLL.md`, OpenCV brightness + motion scoring (`--rank`), and best-window forward-only trimming (`--trim-sec`). Reads `PIXABAY_API_KEY` from env or `C:\Users\wiroa\.gemini\config\shared\.env`.

```powershell
# Fetch top 3 brightest, highest-motion 4K clips and trim best 4.5s forward-only window
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\broll_fetcher.py" `
  "shanghai skyline night" --count 3 --candidates 6 --rank --trim-sec 4.5 --out-dir ".\broll"
```

## Module 12 — `film_polish.py` (Cinematic Color Grading LUTs + Smooth Transitions + Grain)
Unifies multi-source real footage into a cohesive broadcast/documentary look (`vox_editorial`, `tech_cobalt`, `cinema_teal_orange`, `high_contrast_news`, `clean_neutral`) with subtle film grain, vignette, and smooth FFmpeg `xfade` camera transitions (`whip_left`, `whip_right`, `zoom_in`, `smooth_fade`, `flash_white`, `slide_up`, `wipe_left`):

```powershell
# 1) Grade a single clip
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\film_polish.py" grade `
  ".\raw.mp4" --look vox_editorial --grain 4 --vignette --output ".\graded.mp4"

# 2) Normalize, grade, and stitch multiple clips with smooth whip transitions (9:16)
python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\film_polish.py" stitch `
  ".\c1.mp4" ".\c2.mp4" ".\c3.mp4" --look tech_cobalt --transition whip_left --trans-dur 0.35 `
  --grain 4 --vignette --aspect 9:16 --output ".\polished_reel.mp4"
```

---

## Font Match Before Registering Styles (Mandatory)
Before style_registry.py register, run scripts/font_match.py to compare the reference image's text with ALL current fonts (catalog JSON + skills' assets/fonts) and record 	ypography.font_match. See rules/video-pro-toolkit-standard.md 6 step 1b.
