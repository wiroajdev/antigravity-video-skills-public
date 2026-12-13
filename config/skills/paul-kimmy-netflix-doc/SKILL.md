---
name: paul-kimmy-netflix-doc
description: Original Netflix-style 1080p hybrid cinematic documentary & storytelling pipeline for YouTube (bilingual Thai & English) with an Interactive Step-by-Step Hybrid Workflow (Safe Manual Google Flow Veo/Imagen Web Guide + Google AI Studio TTS / edge-tts + dark obsidian 2.5D investigative motion graphics). Covers 5 unified Netflix-studio categories: Recent News, True Crime & Mysteries, Corporate/Financial Scandals, Historical Documentaries, and Scams/Cyber Frauds & Social Deception (60 seconds to 20 minutes). Features 5-category live web radar scan + category deep dive, 3-folder workspace convention, 2.39:1 letterbox cold opens, chapter title cards, glassmorphic lower thirds, chat/social pop-ups, redacted document reveals, CCTV/bodycam inserts, glowing maps, visual QC checkpoint, and -14 LUFS cinema sound design. Use when the user asks to "use this skill", "make a netflix documentary", "make a paul kimmy documentary", "ทำสารคดีสไตล์ Netflix", or "turn my voiceover into a documentary".
license: MIT (Paul Kimmy YouTube Channel)
---

# Paul Kimmy — Netflix-Style Hybrid Cinema Pipeline (Interactive Workflow)

End-to-end 1080p Netflix-style **Interactive Hybrid Cinema & Documentary Production Pipeline** (Google Flow Veo/Imagen + Python Motion Graphics & Cinema Sound Engine), supporting **both Thai and English** (`TH` / `EN`) across **5 signature YouTube categories** — all unified under one cohesive **Netflix Studio Visual DNA**:

1. **Recent News & Investigations** (ข่าวเด่นล่าสุด / การสืบสวน)
2. **True Crime & Unsolved Mysteries** (คดีอาชญากรรม / ปริศนา)
3. **Corporate & Financial Scandals** (ธุรกิจฉาว / การเงิน)
4. **Historical Documentaries** (สารคดีประวัติศาสตร์)
5. **Scams, Cyber Frauds & Social Deception** (กลโกงไซเบอร์ สแกมเมอร์ และมิจฉาชีพแฝงตัว — คอลเซ็นเตอร์/AI Deepfake, โรแมนซ์สแกม/เชือดหมู, มูลนิธิ/หลอกทำบุญ, สายมู/ลัทธิหลอกโอน, แอปเงินกู้เถื่อน, ขบวนการหลอกออนไลน์, ฐานทัพสแกมเมอร์ชายแดน)

> **Studio Philosophy (Quality-First Hybrid):** Treat this skill as a **Netflix-style film studio**. Use **Google Flow (Veo / Imagen)** generously across **ALL 5 categories** wherever live cinematic footage, atmospheric B-roll, or dramatic reenactment elevates visual quality — then color-grade and splice those clips seamlessly with `netflix_engine.py`, `cctv_engine.py`, and `sound_bed.py` so every episode shares the exact same dark-obsidian, crimson-accented Netflix signature.

## Opening Banner Requirement

Whenever a user activates this skill, attaches this skill package, or asks to create a documentary with it, the **very first line** of your first reply MUST be:

# **NETFLIX-STYLE PIPELINE BY PAUL KIMMY**

Place that exact heading on line 1 before any greeting or Radar Scan list.

## Bundled Scripts (Windows-Native Python)

All scripts live in `scripts/` inside this skill directory:

| Script | Role |
|---|---|
| `netflix_engine.py` | Main 1080p (30 fps) cinematic documentary renderer (`16:9` `1920x1080` or `9:16` `1080x1920`): 5 unified themes (`news`, `crime`, `scandal`, `history`, `scam`), continuous camera keyframes, `2.39:1` letterbox mode, chapter title cards, glassmorphic lower thirds, chat bubble pop-ups, redacted document reveals, glowing map routes, evidence cards with precision anchors (`card_anchor`, `make_doc_tracked`, `text_highlight_world`, `text_circle_world`), and contact-sheet QC (`stills`). |
| `thai_text.py` | **Mandatory Thai Text Shaping Engine (`uharfbuzz` + `freetype-py`):** True OpenType shaping (`kern`, `mark`, `mkmk`, `ccmp`) that fixes Pillow's missing-raqm Thai stacked vowel/tone-mark bug on Windows (e.g., `เถื่อน`, `กู้`, `เบี้ยวหนี้`, `ตั้ง`, `ทั้ง`). Always use `thai_text.draw_text()` and `thai_text.measure()` for ALL Thai/bilingual on-screen text. |
| `storyboard_preview.py` | **Standard Labeled Storyboard QC Preview Builder:** Generates high-resolution, readable `storyboard_preview.jpg` sheets with top title/subtitle banner, labeled scene cards (`Scene N • Name` + exact timestamp range + high-res frame), and a bottom-right Production Summary / QC Notes panel. |
| `cctv_engine.py` | Dramatic reconstruction / surveillance / deepfake-glitch insert renderer: CCTV/bodycam HUD (`● REC`, live timecode, scanlines, chromatic aberration), digital timeline rewind, and glowing satellite/map target lock. |
| `hybrid_splice.py` | Cross-platform Hybrid compositor: normalizes Google Flow Veo clips to exact target resolution & `30 fps`, applies the **Unified Netflix Dark-Cinema Color Grade + Vignette + optional `2.39:1` Letterbox**, and splices single or batch clips (`--manifest`) seamlessly into the master timeline. |
| `tts_gen.py` | Optional free local Auto-TTS voiceover generator using Microsoft `edge-tts` (Thai `th-TH-NiwatNeural` / `th-TH-PremwadeeNeural` and English voices) with automatic duration probe. |
| `align_timing.py` | Estimates exact sentence start times from any voiceover MP3/WAV (Thai & English weighting + `ffmpeg silencedetect`) so every beat snaps tightly to speech. |
| `sound_bed.py` | Synthesizes cinematic sub-bass booms/risers, analog tension synth pad, pulse, chat/UI clicks, camera shutter, and CCTV static from `cues.json` with zero external downloads. |
| `mix_and_mux.py` | Cross-platform Python FFmpeg mixer: sidechain-ducks `bed.wav` (and optional `--bgm`) under voiceover, normalizes loudness to `-14 LUFS` (YouTube standard), and outputs a shareable H.264/AAC 1080p MP4 (`CRF 24`, `+faststart`). *(Legacy `splice.sh` and `mix_and_mux.sh` remain for bash compatibility.)* |

Read `references/netflix-style-guide.md` before planning shots. Read `references/engine-guide.md` before editing an engine.

---

## Interactive Step-by-Step Hybrid Workflow (Producer-Guided Mode)

**Communication Style Rule:** Treat the user as a creator working side-by-side with a dedicated Netflix executive producer. **Never dump all stages or technical jargon at once.** Guide one clear step at a time, save copy-paste prompts to files when external web tools are used, and **wait for the user's reply before advancing to the next step** (unless the user already supplied later-stage inputs like a topic or voiceover file).

**Google Account Safety Rule (Mandatory):** Never automate Google Flow using unofficial CLIs or headless bots on the user's account. For Hybrid video/image generation, **always write ready-to-copy prompts and click-by-click instructions** so the user generates assets manually and safely on the official Google Flow web UI (`https://labs.google/fx/tools/flow`) and Google AI Studio (`https://aistudio.google.com`), then saves them into the project's `output/01_for_tools/` folder.

**Standard 3-Folder Workspace Convention:**
When working in a project folder (e.g., `projects/<ProjectSlug>/`), automatically organize all files into 3 numbered subfolders under `output/` (creating them automatically if missing):
- `output/01_for_tools/` — Prompts & guides for external web tools (`google_flow_prompts.md`, `tts_script_and_style.md`) **AND** the drop folder where the user saves downloaded external assets (`veo_01_cold_open.mp4`, `veo_02_*.mp4`, `story_bg.png`, `vo.wav`/`vo.mp3`).
- `output/02_qc_preview/` — Visual QC sheet (`stills_grid.jpg`) and intermediate build files (`render_doc.py`, `inserts.json`, `cues.json`, `bed.wav`, `raw_video.mp4`, `hybrid_video.mp4`).
- `output/03_final/` — Clean, ready-to-upload Final Outputs ONLY (`final_netflix_1080p.mp4`, `youtube_pack.md`, and optional thumbnail/cover).

---

### Step 1: Opening Banner & 5-Category Live Radar Scan (Broad Web Search)

1. Put `# **NETFLIX-STYLE PIPELINE BY PAUL KIMMY**` on line 1.
2. Run **parallel web searches across all 5 categories** to gather fresh, real, high-retention stories (2025–2026 / latest developments).
   - For **Category 5 (Scams, Cyber Frauds & Social Deception)**, enforce the **Documentary-Scale Filter (Mandatory)**: only surface major syndicates, complex money trails, or deep psychological/faith/cult/call-center/romance/fake-charity cases worthy of a Netflix feature — never petty retail disputes.
3. Present a clean, scannable **Live Radar Scan** showing **3 compelling titles per category** (15 total), each with a **crisp 1–2 line teaser**:
   - **หมวด 1 — Recent News & Investigations (ข่าวเด่นล่าสุด / การสืบสวน)**
   - **หมวด 2 — True Crime & Mysteries (คดีอาชญากรรม / ปริศนา)**
   - **หมวด 3 — Corporate & Financial Scandals (ธุรกิจฉาว / การเงิน)**
   - **หมวด 4 — Historical Documentaries (สารคดีประวัติศาสตร์)**
   - **หมวด 5 — Scams, Cyber Frauds & Social Deception (กลโกงไซเบอร์ สแกมเมอร์ และมิจฉาชีพแฝงตัว)**
4. Offer the user **2 effortless next moves** (do NOT overwhelm with aspect/duration/language questions yet):
   - **เจาะลึกหมวดหมู่ (Deep Dive):** พิมพ์เลขหมวด (`1`–`5`) เพื่อให้ค้นข่าว/เคสเชิงลึกเพิ่มเติมในหมวดนั้น
   - **ทางลัด (Fast-Track):** ถ้าเจอเรื่องที่ถูกใจแล้ว พิมพ์เลือก **ชื่อเรื่องนั้นเลย** (หรือพิมพ์หัวข้อของคุณเอง) เพื่อข้ามไป Step 3 ทันที

### Step 2: Category Deep Dive (Skipped Automatically if User Fast-Tracked)

If the user selected a **category number (1–5)**:
1. Run a **deeper, targeted web search** within that chosen category to uncover richer angles, newer investigative leads, and dramatic twists (do not merely repeat Step 1 — expand with fresh, deeper candidates).
2. Present **5 Netflix-worthy documentary candidates** in that category, each with:
   - **Title (TH + EN vibe)**
   - **เรื่องย่อ 2–3 บรรทัด (Story Summary)**
   - **จุดหักมุม / ทำไมน่าทำสไตล์ Netflix (The Twist / Netflix Hook)**
   - **ความยาวที่แนะนำ (Recommended Duration)**
3. Ask the user to pick 1 title (or combine/propose their own angle) and wait for their reply.

### Step 3: Smart Format Recommendation & 3 Cold Open Hooks (One-Line Approval)

Once the topic is locked, analyze the story's depth and present a concise **Smart Production Plan** so the user can approve or tweak in one short reply:
1. **Recommended Aspect Ratio & Visual Style:**
   - `16:9` (YouTube Landscape `1920x1080`, default for full documentaries with `netflix` theme).
   - `9:16` (Shorts/Reels/TikTok `1080x1920`) — **Proactive Recommendation for Tech/Business News & Case Studies:** offer **`tech_biz_tricolor_reel`** (Full-Bleed 9:16 + Top-left location/topic pill + Gold Kicker + Tri-Color `Prompt` headline `#FACC15` / `#FFFFFF` / `#EF4444` + crisp mobile-first summary) alongside the classic dark `netflix` theme.
2. **Recommended Duration:** Suggest the ideal duration based on factual depth (`60s` Teaser/Short, `3 min`, `5 min`, `10 min`, `20 min`, or custom).
3. **Script/VO Language & On-Screen Visual Text Language:** Confirm `Thai (ไทย)`, `English`, or `Bilingual (TH + EN)` for on-screen text.
4. **Quality-First Hybrid Shot Plan Preview:** Briefly state how many Google Flow Veo hero shots are recommended for this duration (e.g., 2–3 shots for 60s–3m, 4–8 shots for 5–20m) — no credit cap, quality first.
5. **3 Distinct Cold Open Hook Options (0:00–0:20):**
   - **Hook A (In Medias Res / เปิดกลางจุดพีค)**
   - **Hook B (Stark Question / เปิดด้วยคำถามหรือความลับที่ช็อกคนดู)**
   - **Hook C (Forensic Evidence / เปิดด้วยแชทหลุด, สายเรียกเข้า, หรือหลักฐานชิ้นสำคัญ)**

Ask the user to confirm in one line (e.g., *"เอาตามที่แนะนำ + Hook A"* or *"เปลี่ยนเป็น 10 นาที + 16:9 + ภาษาไทย + Hook B"*). Wait for confirmation before Step 4.

### Step 4: Story Breakdown, Clean Script & Safe Manual Google Flow Web Guide

Once Step 3 is confirmed:
1. Research and verify the full factual timeline, key figures, dates, locations, and plot twists.
2. Save `output/01_for_tools/google_flow_prompts.md` and present:
   - **Story & Act Breakdown:** Cold Open → Act 1 (Setup) → Act 2 (Escalation & Twist) → Act 3 (Climax & Aftermath).
   - **Clean Copy-Paste Voiceover Script (No Beats):** Pure continuous narration in the chosen language inside a clean blockquote with **zero timestamps, zero beat markers, and zero stage directions**.
   - **Click-by-Click Safe Manual Google Flow Web Guide (`https://labs.google/fx/tools/flow`):**
     - Remind the user to set the aspect ratio (`16:9` Landscape or `9:16` Portrait) and select their preferred **Veo** video model (and **Imagen** for `story_bg.png`).
     - List every planned **Hero Veo Shot** (`veo_01_cold_open.mp4`, `veo_02_act1_broll.mp4`, `veo_03_act2_turn.mp4`, etc.) + **Custom Story Background** (`story_bg.png`), each with:
       - Exact role in the story & approximate timestamp
       - Ready-to-copy English cinematic prompt ending with the **Unified Netflix Studio Suffix**: `dark Netflix documentary cinematography, anamorphic lens, shallow depth of field, low-key obsidian shadows, desaturated cold slate and subtle teal highlights, fine 35mm film grain, slow deliberate camera movement, no text, no subtitles, no watermark, no logos`
       - Exact filename to save into `output/01_for_tools/`
3. Ask the user to generate the clips/background on Google Flow, save them into `output/01_for_tools/` (plus any real photos/screenshots they want included), and reply once ready.

### Step 5: Flexible Voiceover Generation (3 Options)

Save `output/01_for_tools/tts_script_and_style.md` and offer 3 clear options (wait for user's choice or file):
1. **Google AI Studio TTS (Recommended for most natural Netflix narration):**
   - Direct the user to `https://aistudio.google.com` with recommended Gemini Flash TTS models.
   - Provide BOTH the **Clean Script** AND a ready-to-copy **Netflix Documentary Voice Style Direction Prompt** (deep, calm, authoritative, suspenseful pacing with subtle pauses before reveals). **CRITICAL TTS Rule:** Keep the Style Direction Prompt strictly about tone, pacing, and emotion in plain English — NEVER include quoted script words, numbers, or pronunciation examples (e.g., `"2568"`) inside the Style Direction Prompt, as Gemini Flash TTS can accidentally echo/repeat quoted words twice. Ask the user to save `vo.wav` or `vo.mp3` into `output/01_for_tools/`.
2. **Free Local Auto-TTS (`tts_gen.py` via Microsoft `edge-tts`):** Offer to generate immediately (`th-male` Niwat / `th-female` Premwadee / `en-male` Andrew / `en-female` Aria).
3. **Own Recording / Botnoi / ElevenLabs:** User drops `vo.mp3` or `vo.wav` into `output/01_for_tools/`.

### Step 6: Automated Hybrid Assembly & Contact-Sheet Visual QC (Mandatory Checkpoint)

Once voiceover (`vo.mp3`/`vo.wav`) and Google Flow assets (`veo_*.mp4`, `story_bg.png`) are in `output/01_for_tools/`:
1. **Exact Audio Alignment:** Run `align_timing.py` (or `faster-whisper`) to snap every Cold Open drop, Hybrid Veo cut, Chapter Card, Lower Third, Chat Pop-up, Redacted Reveal, and CCTV Insert to exact spoken cues.
2. **Engine Setup (`output/02_qc_preview/render_doc.py`):**
   - Set `ASPECT`, `THEME` (`"news"`, `"crime"`, `"scandal"`, `"history"`, or `"scam"`), `BG_MAP_PATH` (never leave `None`), and `BG_STYLE` (`"scene"` or `"map"`).
   - Enforce **Precision Geometry & Zero-Drift Annotations:** use `card_anchor(cd, u, v)`, `make_doc_tracked()`, `text_highlight_world()`, `text_circle_world()`, and verify map coordinates on `map_grid.jpg`.
   - Render all on-screen Thai & bilingual text strictly through **`thai_text.py` (`uharfbuzz` + `freetype-py`)** using bundled `Kanit-Bold.ttf` / `Kanit-Regular.ttf` — NEVER use raw `PIL.ImageDraw.text()` for Thai text (to prevent overlapping/missing stacked vowels and tone marks like `เถื่อน`, `กู้`, `หนี้`).
   - **Mobile-First `9:16` Standard (TikTok / Reels / Shorts):** When `ASPECT == "9:16"`, use large mobile-readable typography (`74–92px` Top Hero Stats, `40–46px` full-width card/chat body), overlay kinetic hook text directly on top of Omni/Veo clips so no shot feels empty, and keep studio watermarks (`>=34px`) and End Card logos (`~920px`) bold and unmistakable on phone screens.
3. **Full-Scene Labeled Storyboard Visual QC (Mandatory Standard Format):**
   - Generate `output/02_qc_preview/storyboard_preview.jpg` using `storyboard_preview.py`, showing **EVERY SINGLE distinct scene/segment** (every Omni/Veo clip + every title slam, evidence card, chat pop-up, and end card — never omit scenes; the grid expands automatically to any number of rows with a Summary Notes panel).
   - Visually inspect `storyboard_preview.jpg` at full clarity for Thai tone-mark/vowel accuracy, alignment, safe-zone clearance, and lower-third readability.
   - Present `storyboard_preview.jpg` to the user and ask for a quick OK (*"เช็กภาพตัวอย่างนะครับ ถ้าโอเคพิมพ์ 'เรนเดอร์เลย'"*). Fix any feedback before Step 7.

### Step 7: Full 1080p Hybrid Render, Cinema Sound Mix & YouTube Pack Delivery

Once approved:
1. **Full Motion Render:** Run `python render_doc.py full 0 END_FRAME output/02_qc_preview/raw_video.mp4` (and custom `cctv_engine.py` insert if used).
2. **Hybrid Grading & Splicing:** Write `output/02_qc_preview/inserts.json` and run `python hybrid_splice.py --main output/02_qc_preview/raw_video.mp4 --manifest output/02_qc_preview/inserts.json --out output/02_qc_preview/hybrid_video.mp4` to normalize, apply the **Unified Netflix Dark-Cinema Color Grade + Vignette + `2.39:1` Letterbox**, and splice every Google Flow Veo clip seamlessly.
3. **Cinema Sound Design & Final Mux (`-14 LUFS`):**
   - Build `output/02_qc_preview/cues.json` synced to sub-bass booms, risers, chat pings, shutter clicks, and tension beds; synthesize with `python sound_bed.py cues.json output/02_qc_preview/bed.wav`.
   - Run `python mix_and_mux.py output/02_qc_preview/hybrid_video.mp4 output/01_for_tools/vo.mp3 output/02_qc_preview/bed.wav output/03_final/final_netflix_1080p.mp4`.
4. **Deliver Final YouTube Pack (`output/03_final/youtube_pack.md`):**
   - `output/03_final/final_netflix_1080p.mp4`
   - 3 high-CTR Title ideas (TH/EN), 1 Thumbnail visual concept, YouTube Chapters with exact timestamps, Description, and targeted hashtags.

---

## Core Rules

- **Unified Netflix Studio Signature:** Every video across all 5 categories must look like it belongs to the same premium Netflix-style studio — consistent dark obsidian base, disciplined `#E50914` crimson & `#38BDF8` forensic cyan accents, matched dark-cinematic color grading on all Google Flow Veo clips, and clean typography.
- **Hybrid Division of Labor:** Let **Google Flow (Veo)** own live cinematic immersion, atmosphere, and dramatic reenactments (with zero baked-in text), and let **`netflix_engine.py` / `cctv_engine.py`** own all crisp Thai/EN typography, evidence boards, chats, redacted documents, and glowing maps.
- **Account Safety:** Never run unofficial Google Flow automation bots — always empower the user with copy-paste prompts for the official web UI.
- Maintain continuous cinematic camera motion (no jarring jump cuts except intentional Cold Open title slams, Chapter Title drops, Hybrid Veo cuts, and CCTV insert transitions).
- Keep violence non-graphic: rely on silhouettes, CCTV HUDs, redacted text, audio cues, and atmospheric lighting.
- **Thai vs. International Year Convention (Mandatory):** For Thailand-focused documentaries in Thai, display all on-screen years in **Buddhist Era (`พ.ศ. 2568`, `พ.ศ. 2569`)**, and in the **TTS voiceover script** spell the prefix smoothly as **`พอศอ2568` / `พอศอ2569`** (without periods) so Thai TTS engines pronounce it fluently without pausing or stuttering on `"พ.ศ."`. For international/foreign-country stories, keep **Gregorian/CE years (`2025`, `2026`)** consistently across both script and visuals.
- **Strict Symmetric Centering (`9:16`):** Always center vertical cards, chat pop-ups, and overlay boxes symmetrically (`left_margin == right_margin`, e.g., `x0=64, x1=1016` on `1080px` width) so boxes never appear visually skewed to the left.
- Deliver shareable H.264/AAC MP4 at CRF 24 and `-14 LUFS`.


---

## Default Production Engine (`video-pro-toolkit` — Primary)

**ALWAYS use `video-pro-toolkit` (`C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\SKILL.md`) by default** instead of legacy Pillow motion frames or synthetic-only SFX, while preserving the Netflix Obsidian identity (`--theme netflix`). Reserve `thai_text.py` for static covers/storyboards and keep legacy Python SFX only as an offline fallback:

- **Default Subtitle & Scene Sync (`whisper_sync.py`):** Always run on the final voiceover to get word-level JSON/SRT and silence gaps for tight investigative cuts and SFX hits.
- **Default Real Cinema SFX & Archival Stock (`openverse_assets.py`):** Fetch CC0/CC-BY real Foley/cinema SFX (`"cinematic boom"`, `"camera shutter"`, `"paper rustle"`, `"police siren"`) and historical/documentary stock photos from Openverse first (shared cache + auto `CREDITS.md`).
- **Default Motion Overlays (`hf_render.py --theme netflix`):** Render HTML/CSS/GSAP chapter cards (`title_card`), glassmorphic source/speaker tags (`lower_third --transparent`), and metric reveals (`callout_card`) with native Chromium Thai shaping.

---

## Optional Companion Visual Skills (Proactive Interactive Prompt — Mandatory)

**Never expect the user to remember these skill names.** During **Interactive Story Planning**, **ALWAYS proactively ask the user** which specialized visual insert(s) match the episode's topic:

- **`thai-geo-story-reel` (`references/map-story-engine.md`):** *"แทรกฉากแผนที่ประเทศไทยพิกัดจริง (ซูมจังหวัด + ปักหมุด + เส้นวัดระยะทาง)"* — ideal for Thailand Historical, True Crime, or Recent News episodes (re-skinned to Netflix obsidian when needed).
- **`tech-neon-breakdown-reel`:** *"แทรกไดอะแกรม Dark-Neon อธิบายเส้นทางเงิน / ระบบไซเบอร์ / โครงสร้างคดี"* — ideal for Cyber Fraud, Scams, or Corporate/Financial Scandals.
- Always include **"ไม่ต้องแทรกซีนเสริม (ใช้เฉพาะรูปแบบสารคดีหลัก)"**.
