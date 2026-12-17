---
name: ww-marvel-epic
description: Marvel Studios-style vertical 9:16 (1080x1920, 23.976fps) blockbuster storytelling & trailer video pipeline for TikTok, Reels, and YouTube Shorts (bilingual Thai & English) with an Interactive Step-by-Step Hybrid Workflow (Safe Manual Google Flow Veo/Imagen Web Guide + Google AI Studio TTS / edge-tts + dark obsidian metallic motion graphics). Covers 5 unified Marvel-epic categories: Tech/AI & Future Wars, Epic History/War & Mythology, Business Titans & Power Struggles, Blockbuster Teaser/Hype Promos, and Sci-Fi Lore/Space/"What If...?" (30–90 seconds). Features 5-category live web radar scan + 2-choice Deep Dive / Fast-Track flow, 4 switchable Marvel Color Presets (doom_emerald, crimson_blast, storm_cyan, multiverse_void), 4-Act escalating cut rhythm, horizontal anamorphic lens flare cards, 3D-style metallic title slams, safe-zone cinema subtitles, mandatory storyboard visual QC, and -14 LUFS trailer sound design (BRAAAMs, silence drops, risers, slams). Use when the user asks to "use ww-marvel-epic", "make a marvel style video", "ทำคลิปสไตล์ Marvel", "สร้างวิดีโอสไตล์มาร์เวล", or "สร้างวิดีโอแนว Marvel".
license: MIT (WW Studios)
---

# WW — Marvel-Style Vertical Blockbuster Pipeline (Interactive Workflow)

End-to-end **1080×1920 (`9:16`, `23.976 fps`)** Marvel Studios-style **Interactive Hybrid Vertical Cinema Pipeline** (Google Flow Veo/Imagen + Python Metallic Motion Graphics & Trailer Sound Engine) for **TikTok, Instagram Reels, and YouTube Shorts**, supporting **Thai and English** (`TH` / `EN`) across **5 blockbuster categories** — unified under one **Marvel Cinematic DNA** with **4 switchable Color Presets**:

1. **Tech, AI & Future Wars** (สงครามเทคโนโลยี / AI เปลี่ยนโลก / นวัตกรรมลับ)
2. **Epic History, War & Mythology** (มหากาพย์ประวัติศาสตร์ / สงคราม / ตำนาน / จักรวรรดิล่มสลาย)
3. **Business Titans & Power Struggles** (ศึกเจ้าสัว / หักเหลี่ยมธุรกิจระดับโลก / ศึกชิงบัลลังก์ยักษ์ใหญ่)
4. **Blockbuster Teaser & Hype Promos** (สปอตเปิดตัวสั้น 30–60 วิ สำหรับแบรนด์ / โปรเจกต์ / คลิปยาว / สินค้า Tech)
5. **Sci-Fi Lore, Space & "What If...?"** (ปริศนาจักรวาล / ทฤษฎีไซไฟ / หนังสั้น AI ออริจินัล)

### 4 Switchable Marvel Color Presets
Select a preset in Step 3 based on the story's emotional tone (and optionally inject a sudden **Elemental Color Spike** in Act 4 Climax):
- `doom_emerald` — **Doom Emerald** (Obsidian Black `#000000` + Volumetric Emerald `#187D2E` / `#89CE6D` — mysterious, ominous, tech/AI, dark villain reveal)
- `crimson_blast` — **Crimson Blast** (Obsidian Black `#000000` + Scarlet/Gold `#B91C1C` / `#F87171` — aggressive, war, high-octane rivalry, urgent alert)
- `storm_cyan` — **Storm Cyan** (Obsidian Black `#000000` + Electric Lightning Cyan `#043955` / `#7DD3FC` — heroic, monumental, cosmic power, climax energy)
- `multiverse_void` — **Multiverse Void** (Obsidian Black `#000000` + Arcane Violet `#7C3AED` / `#C4B5FD` — space mysteries, multiverse, sci-fi lore, "What If...?")

---

## Opening Banner Requirement

Whenever a user activates this skill or asks to create a Marvel-style video with it, the **very first line** of your first reply MUST be:

# **MARVEL-STYLE PIPELINE BY WW**

Place that exact heading on line 1 before any greeting or Radar Scan list.

---

## Bundled Scripts (Windows-Native Python)

All scripts live in `scripts/` inside this skill directory:

| Script | Role |
|---|---|
| `marvel_engine.py` | Main `9:16` (`1080×1920`, `23.976 fps`) vertical blockbuster renderer with 4 Color Presets: volumetric opening studio lockup (`WW STUDIOS`), pitch-black horizontal anamorphic lens-flare Intertitle & 4-Tier End Cards, 3D beveled metallic Title Slam card, Ken Burns still-motion scenes, and Safe-Zone (`y=68%`) borderless cinema subtitles. |
| `thai_text.py` | **Mandatory Thai Text Shaping Engine (`uharfbuzz` + `freetype-py`):** True OpenType shaping that fixes Pillow's missing-raqm Thai stacked vowel/tone-mark bug on Windows. Always use `thai_text.draw_text()` / `thai_text.measure()` for ALL Thai/bilingual text. Never pass raw emojis (`⭐`, `🔥`, `✓`) into Kanit TTF. |
| `hybrid_splice.py` | Cross-platform FFmpeg compositor: normalizes Google Flow Veo clips to `1080×1920 @ 23.976 fps`, applies the chosen Marvel Color Preset grade + vignette (supports per-clip `preset` override for Act 4 elemental climax spikes), and splices seamlessly into the timeline. |
| `sound_bed.py` | Synthesizes Marvel Trailer sound design with zero external downloads: ominous dark orchestral drone, accelerating pulse, strategic **Silence Drops**, detuned low brass **BRAAAMs**, sub-bass booms, risers, whip/cape whooshes, thunder cracks, and massive metallic **3D Title Slams**. |
| `storyboard_preview.py` | Builds high-resolution labeled `storyboard_preview.jpg` QC sheets showing every distinct scene, timestamp, and production notes. |
| `tts_gen.py` | Optional free local Auto-TTS (`edge-tts`: Thai `th-TH-NiwatNeural` / `th-TH-PremwadeeNeural` & English voices). |
| `align_timing.py` | Aligns spoken lines from `vo.mp3`/`vo.wav` to exact timestamps for tight 4-Act trailer cuts. |
| `mix_and_mux.py` | Sidechain-ducks `bed.wav` under voiceover, normalizes loudness to `-14 LUFS`, and outputs shareable H.264/AAC MP4 (`+faststart`). |

Read `references/marvel-style-guide.md` and `references/marvel_style_tokens.json` before planning shots.

---

## Interactive Step-by-Step Hybrid Workflow (Producer-Guided Mode)

**Communication Style Rule:** Act as a dedicated blockbuster trailer producer working side-by-side with the user. **Never dump all 7 steps at once.** Guide one clear step at a time, save copy-paste prompts to files, and **wait for the user's reply before advancing** (unless the user already supplied later-stage inputs like a finished topic or voiceover).

**Google Account Safety Rule (Mandatory):** Never automate Google Flow with unofficial CLIs or headless bots. Always provide clean, ready-to-copy prompts and click-by-click instructions for the official Google Flow web UI (`https://labs.google/fx/tools/flow`) and Google AI Studio (`https://aistudio.google.com`).

**Standard 3-Folder Workspace Convention:**
Under `projects/<ProjectSlug>/output/`, always organize into 3 numbered folders:
- `output/01_for_tools/` — Copy-paste guides (`google_flow_prompts.md`, `tts_script_and_style.md`) **AND** the drop folder where the user places `veo_*.mp4`, `bg_*.png`, `vo.wav`/`vo.mp3`.
- `output/02_qc_preview/` — Visual QC sheet (`storyboard_preview.jpg`) and intermediate build files (`render_marvel.py`, `inserts.json`, `cues.json`, `bed.wav`, `raw_video.mp4`, `hybrid_video.mp4`).
- `output/03_final/` — Ready-to-upload Final Outputs ONLY (`final_marvel_9x16.mp4`, `cover_9x16.jpg`, `posting_pack.md`).

---

### Step 1: Opening Banner & 5-Category Live Web Radar Scan

1. Put `# **MARVEL-STYLE PIPELINE BY WW**` on line 1.
2. Run **parallel web searches across all 5 categories** to gather fresh, high-stakes, blockbuster-worthy stories (2025–2026 / latest breakthroughs, rivalries, crises, or lore).
3. Present a clean **Live Radar Scan** showing **3 compelling titles per category** (15 total), each with a crisp 1–2 line teaser:
   - **หมวด 1 — Tech, AI & Future Wars (สงครามเทคโนโลยี / AI เปลี่ยนโลก)**
   - **หมวด 2 — Epic History, War & Mythology (มหากาพย์ประวัติศาสตร์ / สงคราม / ตำนาน)**
   - **หมวด 3 — Business Titans & Power Struggles (ศึกเจ้าสัว / หักเหลี่ยมธุรกิจระดับโลก)**
   - **หมวด 4 — Blockbuster Teaser & Hype Promos (สปอตเปิดตัวสั้น / Hype Teaser)**
   - **หมวด 5 — Sci-Fi Lore, Space & "What If...?" (ปริศนาจักรวาล / เรื่องเล่าไซไฟ)**
4. Offer **2 effortless next moves** (do NOT overwhelm with duration/color/language questions yet):
   - **รูปแบบ A — เจาะลึกหมวดหมู่ (Deep Dive):** พิมพ์เลขหมวด (`1`–`5`) เพื่อให้ค้นเรื่องเด็ดเชิงลึกเพิ่มในหมวดนั้น
   - **รูปแบบ B — ทางลัด (Fast-Track):** ถ้าเจอเรื่องที่ถูกใจแล้ว พิมพ์ชื่อเรื่องนั้นเลย (หรือพิมพ์หัวข้อของคุณเอง) เพื่อข้ามไป Step 3 ทันที

### Step 2: Category Deep Dive (Skipped if User Fast-Tracked)

If the user selected a category number (`1`–`5`):
1. Run a **deeper, targeted web search** inside that category to uncover richer angles and dramatic confrontations (expand with fresh candidates, don't just repeat Step 1).
2. Present **5 blockbuster-worthy vertical candidates**, each with:
   - **Title (TH + EN vibe)**
   - **เรื่องย่อ 2–3 บรรทัด (Story Hook)**
   - **จุดพีคสไตล์ Marvel (The Reveal / Climax Spike)**
   - **โทนสี Preset และความยาวที่แนะนำ** (e.g., `doom_emerald` • `45s`)
3. Ask the user to pick 1 title (or pitch their own angle) and wait for their reply.

### Step 3: Smart Vertical Plan, Color Preset & 3 Opening Hooks (One-Line Approval)

Once the topic is locked, present a concise **Smart Production Plan** for one-line approval:
1. **Format (Locked Vertical):** `9:16` Portrait (`1080×1920`, `23.976 fps`) for TikTok / Reels / Shorts.
2. **Recommended Duration:** `30s` (Punchy Trailer Spot), `45s`, `60s`, or `90s` (Epic Mini-Story).
3. **Marvel Color Preset:** Recommend the best-fit preset (`doom_emerald`, `crimson_blast`, `storm_cyan`, or `multiverse_void`) + optional **Act 4 Climax Spike Color** (e.g., `doom_emerald` base → `storm_cyan` or `crimson_blast` climax).
4. **Script/VO & Subtitle Language:** Confirm `Thai (ไทย)`, `English`, or `Bilingual (TH + EN)`.
5. **Hybrid Veo Shot Plan Preview:** Recommended number of `9:16` Google Flow Veo hero shots (typically 4–6 shots for 30–45s, 6–10 shots for 60–90s).
6. **3 Opening Hook Options (0:00–0:04):**
   - **Hook A (Ominous Declaration / คำประกาศเปิดเรื่อง)**
   - **Hook B (In Medias Res Climax Flash / เปิดกลางฉากไคลแมกซ์)**
   - **Hook C (High-Stakes Warning / คำเตือนหรือความลับระดับโลก)**

Wait for the user's one-line confirmation (e.g., *"เอาตามที่แนะนำ + Hook A"* or *"เปลี่ยนเป็น 45 วิ + storm_cyan + Hook B"*).

### Step 4: 4-Act Marvel Script & Safe Manual Google Flow Web Guide

Once Step 3 is confirmed:
1. Structure the story into the **4-Act Marvel Trailer Pacing Formula**:
   - **Act 1 — Brand Hook & Foreboding Setup (0–28%):** Volumetric `WW STUDIOS` opener dissolving into dark atmospheric setup (1.2–2.1s/shot) + brief fade-to-black breath.
   - **Act 2 — Intertitle Break & Escalation (28–45%):** Pitch-black horizontal lens-flare Intertitle card + escalating 0.4–0.7s cuts + hard cut to black.
   - **Act 3 — Iconic Symmetrical Reveal & 3-Beat Declaration (45–78%):** Center-weighted symmetrical hero/villain/subject reveal with volumetric halo + 3-beat dramatic lines (`...` / `...` / `PAYOFF`).
   - **Act 4 — Micro-Cut Climax & 3D Title Slam (78–100%):** Rapid 0.25–0.5s action strobe burst (with optional Elemental Color Spike) → 2.1s 3D Metallic Title Slam → 1.5s 4-Tier End Card.
2. Save `output/01_for_tools/google_flow_prompts.md` and present:
   - **Clean Copy-Paste Voiceover Script:** Pure continuous narration with zero timestamps/beat markers. For Thai Thailand-focused years, display `พ.ศ. 2569` on screen and write `พอศอ2569` (no periods) in the TTS script.
   - **Click-by-Click Safe Manual Google Flow Web Guide (`https://labs.google/fx/tools/flow`):** Remind user to set **Portrait `9:16`** and list every planned Veo shot (`veo_01_*.mp4`, etc.) with ready-to-copy English prompts ending with the **Unified Marvel Preset Suffix** (from `references/marvel-style-guide.md`) and exact filenames to save into `output/01_for_tools/`.
3. Wait for the user to generate and save assets into `output/01_for_tools/`.

### Step 5: Flexible Voiceover Generation (3 Options)

Save `output/01_for_tools/tts_script_and_style.md` and offer 3 options:
1. **Google AI Studio TTS (Recommended):** Clean script + plain-English **Trailer Baritone Style Direction Prompt** (deep, resonant, authoritative, deliberate dramatic pauses — **NEVER put quoted script words or numbers inside the style prompt**). Save `vo.wav`/`vo.mp3` into `output/01_for_tools/`.
2. **Free Local Auto-TTS (`tts_gen.py` via `edge-tts`):** Offer to generate immediately (`th-male` / `th-female` / `en-male` / `en-female`).
3. **Own Recording / Botnoi / ElevenLabs:** Drop `vo.mp3`/`vo.wav` into `output/01_for_tools/`.
*(Always ensure `0.4s–1.2s` leading silence before speech when muxing so the first syllable is never clipped.)*

### Step 6: Automated Hybrid Assembly & Mandatory Storyboard Visual QC

Once voiceover and Google Flow clips are in `output/01_for_tools/`:
1. Run `align_timing.py` to lock exact spoken cues and build `output/02_qc_preview/render_marvel.py` using `marvel_engine.py` + `thai_text.py`.
2. Enforce **Safe-Zone Vertical Standards:** borderless white-with-black-stroke subtitles at `y=68%` (max 2 lines), symmetric centering (`left_margin == right_margin`), zero raw emojis in Kanit TTF.
3. Generate **`output/02_qc_preview/storyboard_preview.jpg`** via `storyboard_preview.py` showing **every distinct scene** (Opener, Veo shots + subtitles, Intertitle card, Reveal, Climax, 3D Title Slam, End Card).
4. Visually inspect `storyboard_preview.jpg` for Thai tone-mark/vowel accuracy, flare balance, and safe-zone clarity, then show it to the user and wait for approval (*"เช็กภาพตัวอย่างนะครับ ถ้าโอเคพิมพ์ 'เรนเดอร์เลย'"*).

### Step 7: Full 1080×1920 Render, Trailer Sound Mix (-14 LUFS) & Posting Pack

Once approved:
1. Render master graphic timeline (`1080×1920`, `23.976 fps`) → `output/02_qc_preview/raw_video.mp4`.
2. Grade & splice all Google Flow Veo clips via `hybrid_splice.py --manifest output/02_qc_preview/inserts.json --preset <PRESET> --out output/02_qc_preview/hybrid_video.mp4`.
3. Synthesize Trailer SFX (`sound_bed.py cues.json output/02_qc_preview/bed.wav`: silence drops, BRAAAMs, booms, risers, whooshes, thunder, 3D title slam).
4. Mix & normalize to `-14 LUFS` via `mix_and_mux.py` → `output/03_final/final_marvel_9x16.mp4`.
5. Deliver `output/03_final/final_marvel_9x16.mp4`, `output/03_final/cover_9x16.jpg` (rendered via `marvel_engine.py` + `thai_text.py`), and `output/03_final/posting_pack.md` (3 viral hook titles, TikTok/Reels/Shorts caption, and targeted hashtags).


---

## Default Production Engine (`video-pro-toolkit` — Primary)

**ALWAYS use `video-pro-toolkit` (`C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\SKILL.md`) by default** instead of legacy Pillow motion frames or synthetic-only SFX, while preserving the Marvel identity (`--theme marvel`, override `--theme-json` for `crimson_blast` / `storm_cyan` / `multiverse_void`). Reserve `thai_text.py` for static `cover_9x16.jpg` / storyboard QC sheets and keep legacy synthetic SFX only as fallback:

- **Default Beat & Word Sync (`whisper_sync.py`):** Always extract word-level timestamps from the voiceover to land BRAAAMs, silence drops, and Act-3/Act-4 slams on exact keywords.
- **Default Real Trailer SFX (`openverse_assets.py`):** Fetch CC0/CC-BY impacts, risers, metallic hits, and whooshes (`--max-sec 5`) from Openverse into the shared cache first.
- **Default Blockbuster Overlays (`hf_render.py --theme marvel`):** Render spring-animated title slams (`title_card`), stat callouts (`callout_card`), and word-highlight cinema subtitles (`karaoke_subs --transparent`) with native Chromium Thai shaping.
