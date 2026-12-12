---
name: gadget-review-studio
description: >
  Automated realistic gadget & product review video pipeline modeled after high-production Thai tech
  reviews (default theme: FreshZ Clean Tech style) with an Interactive Hybrid Workflow (Google Flow
  Veo 3.1 realistic B-roll + Auto Gemini TTS API / Manual AI Studio / Own Audio + video-pro-toolkit
  HyperFrames motion graphics & Whisper sync). Users provide only product photos and product
  details; the skill automatically selects context-aware review environments (tech desk, kitchen,
  living room, outdoor, vanity), plans multi-angle camera variety (zoom-in, zoom-out, top-down
  unbox, macro slider, hands-on), generates shot-by-shot Google Flow prompts anchored to real
  product photos, synthesizes or aligns voiceover, composites Split Hero Titles, Feature Callout
  Pointers, Side-by-Side Spec/Variant Cards, Pill Badges, and Cream End Screens, runs Visual QC,
  and renders 1080p (16:9 YouTube or 9:16 Shorts/Reels/TikTok). Also supports importing new review
  style Theme Presets from any reference video using `rea-video`. Use when the user asks to
  "สร้างคลิปรีวิวแกดเจ็ต", "ทำคลิปรีวิวสินค้าแบบสมจริง", "รีวิวสินค้าสไตล์ FreshZ",
  "make a gadget review video", "use gadget-review-studio", or "เพิ่ม theme รีวิวจากคลิป".
license: MIT
---

# Gadget Review Studio (`gadget-review-studio`)

End-to-end realistic gadget & product review video production pipeline in **1080p** (`16:9` YouTube primary + `9:16` Shorts/Reels/TikTok), powered by **Google Flow (`Veo 3.1`)** for photorealistic B-roll and **`video-pro-toolkit` (HyperFrames + Whisper + Openverse SFX)** for razor-sharp Thai motion graphics, real-photo spec cards, and `-14 LUFS` cinema sound mixing.

---

## Default Production Engine (`video-pro-toolkit` — Primary)

Per global studio standards, this skill uses **`video-pro-toolkit`** (`C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\SKILL.md`) as its core production engine:
1. **Word-Level Sync & Subtitles (`whisper_sync.py`):** Forced-aligned Thai word timestamps (`.words.json`, `.karaoke.json`, `.srt`) so callouts, feature pointers, price pills, and SFX snap to speech.
2. **Real SFX (`openverse_assets.py` + `sfx_mixer.py`):** CC0/PDM/BY tech clicks, whooshes, pops, camera shutters, and risers cached in `C:\Users\wiroa\.gemini\config\shared\video_assets_cache\` with automatic `CREDITS.md`.
3. **HyperFrames Motion Graphics (`hf_render.py`):** Native Chromium HarfBuzz Thai shaping for all animated overlays using this skill's custom templates in `templates/` and theme tokens in `themes/<theme>.json` (default: `freshz_clean`).
4. **Static Image & QC Fallback (`scripts/thai_text.py`):** Mandatory `uharfbuzz` + `freetype-py` renderer for static thumbnails (`thumbnail_16x9.png` / `cover_9x16.png`) and Visual QC contact sheets (`stills_grid.jpg`). **NEVER use raw `PIL.ImageDraw.text()` for Thai text.**

---

## Directory Structure

```text
gadget-review-studio/
├── SKILL.md
├── themes/
│   ├── freshz_clean.json          # Default FreshZ Clean Thai Tech Review theme
│   └── environment_packs.json     # Context-aware review settings + camera moves
├── templates/                     # Custom HyperFrames HTML/CSS/GSAP templates
│   ├── split_hero_title.html      # BRAND [Product] MODEL + sub-title + waveform
│   ├── chapter_kinetic.html       # Giant semi-transparent UNBOX / DESIGN / VERDICT
│   ├── callout_pointer.html       # Clean white leader-line pointing to real button/part
│   ├── spec_compare_cards.html    # Side-by-side white rounded cards (colors/specs/vs)
│   ├── pill_badge_overlay.html    # Clean white pill lower-third + price/warranty badge
│   ├── outro_cream_card.html      # Warm cream end screen with socials & next-video slots
│   ├── pros_cons_card.html        # Peak Picks split product + Pros & Cons with orange highlight sweep
│   ├── compare_table_4col.html    # Peak Picks 4-column comparison table + Pause Here pill
│   └── tier_hud_overlay.html      # Peak Picks persistent transparent HUD (CTA, lower-third, tier tabs)
├── scripts/
│   ├── review_tts.py              # Auto Gemini TTS API (Primary->Secondary) + edge-tts
│   ├── review_assembler.py        # Multi-angle B-roll + photo Ken Burns + HF overlays + QC + 1080p render
│   ├── theme_importer.py          # Convert rea-video analysis into reusable themes/<name>.json
│   └── thai_text.py               # Mandatory HarfBuzz Thai renderer for static covers/QC
└── references/
    └── flow_prompt_guide.md       # Photorealistic Veo 3.1 Start-Frame & multi-angle prompt rules
```

---

## Standard Project Workspace Convention

For every product review project (e.g., `reviews/<ProductName>/`), read source photos & details from `input/` and organize outputs into 3 numbered folders under `output/`:
- `output/01_for_tools/` — Copy-paste `google_flow_prompts.md`, `tts_script_and_style.md`, `review_plan.json`, AND drop folder where the user saves downloaded Flow clips (`shot01_hero.mp4`, `shot02_unbox.mp4`, ...) and optional manual voiceover (`vo.wav`/`vo.mp3`).
- `output/02_qc_preview/` — `stills_grid.jpg` (Visual QC sheet), `sync/` (Whisper JSON/SRT), rendered HyperFrames overlays, `cues.json`, `bed_pro.wav`, and `raw_video.mp4`.
- `output/03_final/` — Clean ready-to-publish outputs ONLY: `final_review_1080p.mp4`, `thumbnail_16x9.png` (or `cover_9x16.png`), and `posting_pack.md` (titles, description, YouTube timestamps, hashtags).

---

## Interactive Step-by-Step Hybrid Workflow

**Communication Rule:** Guide the user cleanly step-by-step without dumping technical jargon. Wait for confirmation at key checkpoints before spending Flow credits or running final 1080p renders.
**Google Account Safety Rule (Mandatory):** Never automate Google Flow via headless bots or unofficial CLIs on the user's account. Always deliver ready-to-copy prompts and Start-Frame instructions for the official Google Flow web UI (`https://labs.google/fx/tools/flow`).

### Step 1: Minimal-Friction Product Intake
Ask the user only for:
1. **รูปสินค้าจริง (3–8 รูป):** มุมตรง, มุมข้าง/ปุ่มกด/พอร์ต, รูปกล่อง/อุปกรณ์ในกล่อง, รูปสีที่มี (ถ้ามี)
2. **รายละเอียดสินค้า:** ชื่อแบรนด์/รุ่น, จุดเด่นหลัก, สเปกสำคัญ, ราคา + การรับประกัน (ก๊อปจากเว็บหรือ Shopee มาวางได้เลย)

### Step 2: Smart Review Plan (Interactive Style, Environment, Format & Voice Selection)
Inspect the product photos & details, consult `themes/` (run `theme_importer.py --list` if needed) and `themes/environment_packs.json`, and present a concise **1-screen Interactive Plan** so the user can choose/confirm everything in one short reply:
1. **Review Style / Theme Preset (Interactive Choice — recommend 1 + list all installed options):**
   - `freshz_clean` — **FreshZ Clean Thai Tech Review** (Dark Rim Hero + Warm Wood Unbox + Bright Desk + White Pill Badges + Callout Pointers + Cream Outro)
   - `bright_minimal_prompt` — **Bright Minimal Apple-Style Studio (`Prompt` Font)** (Luminous Ice-White Studio + Pastel Sky-Cyan Aura + Frosted White Glass Spec Cards + `Prompt` Font + Bottom Thai Subtitles, no 9:16 end-screen clutter)
   - `fam_minimal_studio` — **FAM Space Minimalist Studio** (Matte White Desk + Pitch-Black Shadow Backdrop + Top-Down White Desk & Mini Succulent + Tiny Editorial Labels + Calm Cinematic Pacing)
   - `ctr_highspeed_neon` — **Consumer Tech Review High-Speed Neon** (Fast 2s Cuts + Dual Neon/RGB Glow + Dynamic Neon Screen Backdrop + Macro Tilts + Punchy Price/CTA)
   - `peak_picks_orange_roundup` — **Peak Picks Orange-Charcoal Ranking (Top-N Roundup)** (Charcoal-Navy `#1B1E26` + Signal-Orange `#F36815` + Persistent Tier HUD + Pros & Cons Highlight Sweep + 4-Column Compare Table — also available across all video skills via `video-pro-toolkit --theme peak_picks`)
   - *(Plus any custom themes added later via `rea-video`!)*
2. **Product Category & Dynamic Review Environments:** Auto-pick the matching Environment Pack (`tech_desk`, `kitchen_appliance`, `smart_home`, `outdoor_travel`, `health_beauty`) aligned with the chosen Style, with multi-angle camera blocking (Macro Dolly-In, Slow Pull-Out, Orbit Arc, Top-Down, Hands-on Close-up, Low-Angle Tilt).
3. **Format & Duration:**
   - **Aspect Ratio:** `16:9` (YouTube 1080p — default) or `9:16` (Shorts / TikTok / Reels).
   - **Length:** **Short Review (`60–90s`, 4–5 Flow clips)** or **Full Review (`2–4 min`, 6–10 Flow clips)**.
   - **Presenter Mode:** **Faceless Pro Review** (default — B-roll + Hands-on + Motion Graphics) or **Optional Talking Head** if the user supplies their own clips.
4. **Voiceover Option (ask per project):**
   - **Option A — Auto Gemini TTS API (Recommended):** Automatically call Google AI Studio TTS via `scripts/review_tts.py` using the configured Primary -> Secondary API keys in `C:\Users\wiroa\.gemini\config\shared\gemini_tts.env`.
   - **Option B — Manual Google AI Studio Web:** Output clean script + Style Direction Prompt for manual generation.
   - **Option C — Own Voiceover (`.wav`/`.mp3`)** or free `edge-tts`.

Ask the user to confirm or tweak in one short reply (e.g. *"เอาธีม fam_minimal_studio + 16:9 + 90 วิ + เสียง Option A"*).

### Step 3: Shot-by-Shot Google Flow Prompt Pack + Voiceover Generation
Once confirmed:
1. **Write the Thai Review Script:** Conversational, knowledgeable Thai tech-reviewer tone (FreshZ vibe: friendly, honest pros/cons, crisp pacing). Remember global rule: write Thai years as `พอศอ2569` in the TTS script and `พ.ศ. 2569` on screen.
2. **Generate `01_for_tools/google_flow_prompts.md`** following `references/flow_prompt_guide.md`:
   - Enforce the **60/40 Realism Split**:
     - **Google Flow (`Veo 3.1`)** handles realistic motion shots (Studio Hero Rim Light, Contextual Lifestyle Hands-on, Top-Down Unbox, Dolly-In/Pull-Out/Orbit). Every prompt MUST specify **which exact user product photo to upload as Start Frame / Ingredients** so the product geometry and logo stay 100% accurate, plus append `no text, no subtitles, no watermark, photorealistic commercial footage`.
     - **HyperFrames (`hf_render.py`)** handles real-photo close-up callouts (button pointers), side-by-side color/spec comparison cards, browser/spec sheets, and price/warranty badges — zero AI hallucination, 100% sharp Thai text, and saves Flow credits.
   - Remind user of Aspect Ratio (`16:9` or `9:16`), model (`Veo 3.1 - Lite` / `Fast`), and output count (`x1`) before generating.
3. **Generate Voiceover (if Option A selected):**
   - Run `python scripts/review_tts.py --script "output/01_for_tools/clean_script.txt" --out "output/01_for_tools/vo.wav" --voice Puck` (or chosen voice).
   - Run `whisper_sync.py` immediately to get exact word timestamps and segment durations so we know the exact target length of every scene!
4. Tell the user the exact filenames to save the downloaded Flow clips in `output/01_for_tools/` (e.g. `shot01_hero.mp4`, `shot02_unbox.mp4`, `shot03_desk.mp4`, ...) and wait until they confirm the files are ready.

### Step 4: Automated Assembly & Contact-Sheet Visual QC
Once the Flow clips and `vo.wav` are in `output/01_for_tools/`:
1. **Sync Audio:** Ensure `whisper_sync.py` has produced `.words.json`, `.karaoke.json`, and `.srt` in `output/02_qc_preview/sync/`.
2. **Render HyperFrames Overlays (`hf_render.py`):**
   - Render `split_hero_title.html`, `chapter_kinetic.html`, `callout_pointer.html`, `spec_compare_cards.html`, `pill_badge_overlay.html`, `karaoke_subs.html` (if enabled), and `outro_cream_card.html` with `--theme-json` pointing to `themes/<active_theme>.json`.
3. **Fetch & Mix Real SFX (`openverse_assets.py` + `sfx_mixer.py`):**
   - Pull real CC0/BY `whoosh`, `pop`, `tech click`, `camera shutter`, `riser` SFX, map them to exact scene/callout timestamps in `cues.json`, and mix with gentle background music ducked under voiceover at `-14 LUFS` (with `0.5s` leading silence pad so the first syllable is never clipped).
4. **Build Timeline & Visual QC (`review_assembler.py`):**
   - Configure `output/02_qc_preview/timeline.json` combining Flow clips (with multi-angle cuts, subtle zoom-in/zoom-out punches) + real product photo Ken Burns scenes + HyperFrames transparent `.webm` overlays.
   - Run `python scripts/review_assembler.py --timeline "output/02_qc_preview/timeline.json" --mode qc` to generate `output/02_qc_preview/stills_grid.jpg`.
   - Visually inspect `stills_grid.jpg` for Thai tone marks, safe margins, contrast, and product framing, then show it to the user for a quick OK.

### Step 5: Final 1080p Render, Thumbnail & Posting Pack
Once the user approves the QC sheet:
1. Run `python scripts/review_assembler.py --timeline "output/02_qc_preview/timeline.json" --mode render` to output `output/03_final/final_review_1080p.mp4` (H.264 High, CRF 19, `-14 LUFS` AAC, `+faststart`).
2. Generate `output/03_final/thumbnail_16x9.png` (or `cover_9x16.png`) using `thai_text.py`.
3. Write `output/03_final/posting_pack.md` with 3 YouTube/Short titles, SEO description, exact `00:00` Timestamps, and hashtags.

---

## Extending Styles: Add a New Theme Preset via `rea-video`

When the user shares a new reference review video URL/file and says *"เพิ่ม theme จากคลิปนี้"* or *"อยากได้สไตล์รีวิวแบบคลิปนี้"*:
1. Run `rea-video` (`survey` / `decompose` or keyframe visual inspection) on the reference video in a temporary scratch directory.
2. Extract: primary background color, rim/accent colors, card style, badge style, typography weight, pacing (average shot length), and chapter structure.
3. Run `python scripts/theme_importer.py --name "<theme_name>" --from-json "<extracted_spec.json>"` to save a validated `themes/<theme_name>.json`.
4. The new theme is immediately selectable in Step 2 of any future gadget review project!

---

## Optional Companion Visual Skills (Proactive Interactive Prompt — Mandatory)

**Never expect the user to remember these skill names.** During **Step 1/2 (Interactive Planning)**, after reading the product photos & specs, **ALWAYS proactively ask the user** (via `ask_question` multi-select or a clear Thai checklist) which zero-credit HyperFrames visual insert(s) they want to include — with concrete suggestions tailored to their actual product:

- **Spec / Chip / Protocol Comparison (`tech-neon-breakdown-reel`):** Suggest a concrete comparison from the product's specs (e.g., *"แทรกซีนกราฟ Dark-Neon เทียบสเปก [เช่น Bluetooth 5.4 vs 5.0 / GaN 65W vs หัวชาร์จธรรมดา / OLED vs IPS]"*) + single-pass natural Thai Gemini TTS phrasing (`ห้าจี`, `เอ็น เอฟ ซี`).
- **3D Internal Cutaway (`3d-tech-explainer-reel`):** Suggest a Three.js 3D cutaway for invisible internal tech (e.g., *"แทรกซีน 3D Cutaway อธิบายการทำงานภายใน [เช่น ระบบตัดเสียง ANC / แบตเตอรี่ / เซ็นเซอร์]"*).
- **Mechanical / Everyday Device Cutaway (`cutaway-lab-reel`):** Suggest an Emerald Drafting Board cutaway + macro zoom PiP for appliances/mechanical gadgets (e.g., *"แทรกภาพผ่ากลไกข้างใน [เช่น มอเตอร์ / ใบมีด / ไส้กรอง HEPA]"*).
- Always include a **"ไม่ต้องแทรกซีนเสริม (ใช้เฉพาะรีวิวหลัก)"** option.
