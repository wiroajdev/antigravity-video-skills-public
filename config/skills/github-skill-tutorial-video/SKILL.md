---
name: github-skill-tutorial-video
description: End-to-end 9:16 (1080x1920) vertical Thai tutorial video pipeline for TikTok, Reels, and YouTube Shorts that turns any GitHub Repo URL or installed Local Skill into a Screen Studio-style educational video. Features Auto-First Quality-First workflow, Google AI Studio Gemini TTS (Primary->Secondary API key fallback, never downgrading to edge-tts), Audio-First Sync, Playwright HD GitHub/Terminal/Chat UI screen recording with stylized cursor & highlights, C2 Vibrant Cyber Indigo branding with Kanit HarfBuzz Thai rendering, Storyboard Visual QC, and -14 LUFS SFX muxing. Use when the user asks to "ทำคลิปสอนจาก GitHub", "ทำคลิปสอน Skill", "สร้างวิดีโอช่วยสอนแนวตั้ง", "ทำคลิป TikTok สอนใช้เครื่องมือ", or invokes "github-skill-tutorial-video".
---

# GitHub & Skill Vertical Tutorial Video Pipeline (`github-skill-tutorial-video`)

Turn any **GitHub Repository URL** (Mode A) or **Local Installed Skill** (Mode B) into a studio-grade **9:16 vertical Thai tutorial video (`1080×1920`, 30fps)** ready for TikTok, Reels, and YouTube Shorts.

---

## Core Design Principles (Mandatory)

1. **Auto-First, Quality-First:** Automate every stage end-to-end. However, **never sacrifice final video quality**. Whenever a repo lacks compelling demo footage or requires a private desktop GUI recording that cannot be cleanly automated, **pause and notify the user** with exact Google Flow prompts or a short screen-recording checklist.
2. **Audio-First Sync:** Always generate voiceover WAVs *before* recording screen scenes so every Playwright recording, zoom keyframe, and capsule subtitle locks to exact spoken durations.
3. **Google AI Studio Gemini TTS Only:** Always use `scripts/gemini_tts.py` (which loads `C:\Users\wiroa\.gemini\config\shared\gemini_tts.env` with `PRIMARY → SECONDARY` automatic fallback). **NEVER silently downgrade to `edge-tts`.** If both keys are exhausted, stop and notify the user.
4. **HarfBuzz Thai Rendering (Windows):** ALWAYS use `scripts/thai_text.py` (`uharfbuzz` + `freetype-py`) for all Thai text. NEVER use raw `PIL.ImageDraw.text()` or raw emojis (`⭐`, `✓`, `🔥`) in Kanit TTF fonts.
5. **Channel Branding Defaults (`references/style_tokens.json`):**
   - **Theme:** `c2_cyber_indigo` (**C2. Vibrant Cyber Indigo** — switchable to `c1_cobalt_navy`, `c3_aurora_blue`, `a_blue_purple`, `b_obsidian_emerald`)
   - **Font:** `Kanit` (`assets/fonts/Kanit-Bold.ttf` & `Kanit-Regular.ttf`)
   - **Voice:** `male_friendly_energetic` (Gemini TTS `Puck` — friendly, energetic, clear Thai male voice)
   - **Duration:** Auto-adaptive based on tool complexity (`60–150s`, or longer for deep workflows)
   - **Watermark:** None (`null`) by default

---

## Step-by-Step Production Workflow

### Stage 1: Research & Media Audit (Mode A vs Mode B)
- **Mode A (GitHub Repo URL):**
  - Fetch README, installation steps, usage commands, and demo media links (MP4, GIF, PNG) from the GitHub repo.
  - Check if the repo has high-impact demo video/GIF footage for the **Hook (first 4–6s)** and **Outro Showcase**.
- **Mode B (Local Installed Skill):**
  - Read the target skill's `SKILL.md` and `scripts/`.
  - Check for existing rendered outputs (videos, images, HTML docs) in the workspace to reuse as real Hook/Outro footage.
  - Decide narrative angle: **How-to Install & Use** (if public/shareable) or **Behind-the-Scenes AI Workflow** (if private custom skill).
- **Quality Gate #1 (Missing Demo Media):**
  - If the repo/skill has NO demo video/GIF and needs eye-catching visual proof for Hook/Outro, pause and tell the user what clip is needed + provide ready-to-paste **Google Flow** prompts so the user can supply the clip.

### Stage 2: Workspace & Dual-Script Storyboard (`storyboard.json`)
Create a clean project folder (e.g., `c:\DailyTalkWith_GemAntigravity\tutorial_projects\<project_slug>\` with subfolders `audio/`, `media/`, `output/`).
Write `storyboard.json` with **Dual Scripts** for every scene:
- **`subtitles` (On-Screen Capsule Text):** Short punchy Thai phrases (max ~24–32 chars per pill) with **exact English tech spellings** (`GitHub`, `Claude`, `Playwright`, `Terminal`).
- **`tts_text` (Spoken Script for Gemini TTS):** Natural conversational Thai with **Thai phonetic spellings** for English tool/repo names so TTS pronounces them smoothly (e.g., `กิตฮับ`, `คลอด`, `เลโม โอปัสการ์`). For Thai years, write `พอศอ2568` (no periods) in `tts_text` and `พ.ศ. 2568` in `subtitles`.

#### `storyboard.json` Schema
```json
{
  "theme": "c2_cyber_indigo",
  "accent_hex": "#38BDF8",
  "voice_preset": "male_friendly_energetic",
  "top_tag": "# AI ทำอะไรได้บ้าง",
  "headline_line1": "พาดหัวหลักบรรทัด 1 (สั้นกระแทกตา)",
  "headline_line2": "พาดหัวรองบรรทัด 2 (จุดขายสำคัญ)",
  "bottom_lines": [
    "สรุปจุดเด่นบรรทัดที่ 1",
    "สรุปขั้นตอนบรรทัดที่ 2",
    "สรุปผลลัพธ์บรรทัดที่ 3"
  ],
  "scenes": [
    {
      "id": "scene_01_hook",
      "media_path": "optional/path/to/demo.mp4",
      "tts_text": "ข้อความเสียงพากย์ภาษาไทยแบบคำอ่านลื่น ๆ...",
      "subtitles": ["ข้อความซับแคปซูลท่อน 1", "ข้อความซับแคปซูลท่อน 2"],
      "zoom_keyframes": [
        {"t": 0.0, "scale": 1.0, "cx": 0.5, "cy": 0.5},
        {"t": 2.5, "scale": 1.15, "cx": 0.5, "cy": 0.5}
      ]
    },
    {
      "id": "scene_02_github",
      "record": {
        "type": "github_scroll",
        "url": "https://github.com/owner/repo",
        "start_scroll_px": 0,
        "scroll_px": 1200,
        "highlight_text": "keyword in README"
      },
      "tts_text": "...",
      "subtitles": ["..."],
      "click_times": [1.0]
    },
    {
      "id": "scene_03_install",
      "record": {
        "type": "terminal_demo",
        "title": "Terminal — Install",
        "commands": [
          {"prompt": "$", "cmd": "git clone https://github.com/owner/repo", "output": ["Cloning into 'repo'...", "[OK] Ready!"]}
        ]
      },
      "tts_text": "...",
      "subtitles": ["..."],
      "zoom_keyframes": [
        {"t": 0.0, "scale": 1.0, "cx": 0.5, "cy": 0.5},
        {"t": 2.0, "scale": 1.25, "cx": 0.45, "cy": 0.4}
      ]
    },
    {
      "id": "scene_04_agent",
      "record": {
        "type": "chat_ui_demo",
        "app_title": "AI Coding Agent",
        "user_prompt": "ติดตั้งและรันเครื่องมือนี้ให้หน่อย",
        "agent_steps": ["อ่านเอกสารการติดตั้ง...", "รันคำสั่งและทดสอบผลลัพธ์..."],
        "agent_reply": "เรียบร้อยครับ พร้อมใช้งานทันที!"
      },
      "tts_text": "...",
      "subtitles": ["..."],
      "click_times": [2.2]
    }
  ]
}
```

### Stage 3: Audio-First Generation (Gemini TTS)
Run `scripts/gemini_tts.py` first to generate high-quality Thai voiceover WAVs and `audio_manifest.json`:
```powershell
python "C:\Users\wiroa\.gemini\config\skills\github-skill-tutorial-video\scripts\gemini_tts.py" `
  --storyboard "<project>/storyboard.json" `
  --out-dir "<project>/audio"
```

### Stage 4: Automated 16:9 Screen Recording (Synced to Audio)
Run `scripts/screen_recorder.py` to record all `github_scroll`, `terminal_demo`, and `chat_ui_demo` scenes to exact spoken durations:
```powershell
python "C:\Users\wiroa\.gemini\config\skills\github-skill-tutorial-video\scripts\screen_recorder.py" `
  --storyboard "<project>/storyboard.json" `
  --audio-manifest "<project>/audio/audio_manifest.json" `
  --out-dir "<project>/media"
```
- **Quality Gate #2:** If any scene requires a live private desktop GUI capture that cannot be recorded via Playwright, pause and ask the user for that short raw clip.

### Stage 5: Mandatory Storyboard Visual QC
Before full rendering, generate and inspect the Storyboard QC contact sheet with `read_file`:
```powershell
python "C:\Users\wiroa\.gemini\config\skills\github-skill-tutorial-video\scripts\tutorial_engine.py" `
  --storyboard "<project>/storyboard.json" `
  --audio-manifest "<project>/audio/audio_manifest.json" `
  --media-dir "<project>/media" `
  --qc-out "<project>/output/storyboard_qc.jpg"
```
Verify:
- Zero broken/overlapping Thai tone marks
- Zero clipped headlines, subtitles, or bottom summary lines
- Clean 16:9 viewport framing and contrast

### Stage 6: Final 9:16 Render + SFX + `-14 LUFS` Muxing
```powershell
python "C:\Users\wiroa\.gemini\config\skills\github-skill-tutorial-video\scripts\tutorial_engine.py" `
  --storyboard "<project>/storyboard.json" `
  --audio-manifest "<project>/audio/audio_manifest.json" `
  --media-dir "<project>/media" `
  --out "<project>/output/video_silent.mp4"

python "C:\Users\wiroa\.gemini\config\skills\github-skill-tutorial-video\scripts\sfx_and_mux.py" `
  --video "<project>/output/video_silent.mp4" `
  --audio-manifest "<project>/audio/audio_manifest.json" `
  --storyboard "<project>/storyboard.json" `
  --out "<project>/output/final_tutorial_9x16.mp4"
```
Deliver `final_tutorial_9x16.mp4` along with a ready-to-post **TikTok/Reels/Shorts Posting Pack** (title, caption, hashtags).


---

## Default Production Engine (`video-pro-toolkit` — Primary)

**ALWAYS use `video-pro-toolkit` (`C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\SKILL.md`) by default** instead of legacy Pillow motion frames or synthetic-only SFX, while preserving the C2 Vibrant Cyber Indigo identity (`--theme cyber_indigo`). Reserve `thai_text.py` for static covers/storyboard QC sheets and keep legacy synthetic SFX only as fallback:

- **Default Audio-First Word Sync (`whisper_sync.py`):** Always generate exact word-level timestamps & `.karaoke.json` from Gemini TTS so UI highlights, cursor moves, and captions lock to speech.
- **Default UI & Transition SFX (`openverse_assets.py`):** Fetch real CC0/CC-BY `whoosh`, `mouse click`, `keyboard`, and `notification pop` SFX (`--max-sec 3`) from Openverse into the shared cache first.
- **Default HTML/GSAP Title & Callout Cards (`hf_render.py --theme cyber_indigo`):** Render crisp hook/chapter cards (`title_card`), repo/command lower thirds (`lower_third --transparent`), and word-highlight captions (`karaoke_subs --transparent`) with native Chromium HarfBuzz Thai shaping.

---

## Optional Companion Visual Skills (Proactive Interactive Prompt — Mandatory)

**Never expect the user to remember these skill names.** During **Interactive Planning**, **ALWAYS proactively ask the user** if they want to add a zero-credit explainer insert beyond screen recording:

- **`tech-neon-breakdown-reel`:** *"แทรกซีนไดอะแกรม Dark-Neon อธิบายสถาปัตยกรรม/Data-Flow ของโค้ดหรือระบบ"* — with animated bus flows and bottom chapter pills (`①..⑦`).
- **`3d-tech-explainer-reel`:** *"แทรกซีน 3D Cutaway อธิบายหลักการทำงานเบื้องหลัง"* — for hardware/AI/science repos.
- Always include **"ไม่ต้องแทรกซีนเสริม (ใช้เฉพาะอัดหน้าจอหลัก)"**.
