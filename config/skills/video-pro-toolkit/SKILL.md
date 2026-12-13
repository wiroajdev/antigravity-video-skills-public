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

## Font Match Before Registering Styles (Mandatory)
Before style_registry.py register, run scripts/font_match.py to compare the reference image's text with ALL current fonts (catalog JSON + skills' assets/fonts) and record 	ypography.font_match. See rules/video-pro-toolkit-standard.md 6 step 1b.
