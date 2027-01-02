---
trigger: always_on
description: Mandatory Video Pro Toolkit (Whisper, Openverse, HyperFrames) production standard across all existing, newly created, and newly installed video or motion-graphics skills.
---

# Global Rule: Video Pro Toolkit Standard (All Video & Motion Graphics Skills)

To guarantee consistent, pro-grade video quality across all current and future skills:

## 1. Default Engine for All Video & Motion Graphics Tasks
- **ALWAYS use `video-pro-toolkit` (`C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\SKILL.md`) as the default production engine** for any video, motion-graphics, or animated-overlay workflow:
  1. **Word-Level Sync & Subtitles (`scripts/whisper_sync.py`):** Default tool for transcribing voiceovers / talking-head clips into `.words.json`, `.karaoke.json`, `.srt`, and silence gaps.
  2. **Real SFX & Stock Media (`scripts/openverse_assets.py`):** Default primary source for CC0/PDM/BY sound effects and stock/archival images using the shared cache (`C:\Users\wiroa\.gemini\config\shared\video_assets_cache\`) + automatic `CREDITS.md`. Use synthetic Python SFX only as a fallback when offline or when no suitable match exists.
  3. **Motion Graphics & Animated Overlays (`scripts/hf_render.py` / HyperFrames):** Default primary renderer for animated title cards, chapter cards, lower thirds, callout/metric/price cards, and karaoke subtitle overlays (native Chromium HarfBuzz Thai shaping). Keep `thai_text.py` (Pillow + HarfBuzz) for static cover images (`cover_9x16.jpg`) and storyboard QC sheets.

## 2. Automatic Wiring for Any New Video or Graphics Skill
- **When creating a new video or motion-graphics Skill:**
  - Automatically add a **`Default Production Engine (video-pro-toolkit — Primary)`** section in its `SKILL.md` referencing `C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\SKILL.md`.
  - Assign a dedicated `--theme` preset (or custom `--theme-json` palette/font tokens) so the new Skill preserves its own brand identity while sharing the same pro engine.
  - Also follow `thai-text-rendering.md` by copying `thai_text.py` for static image fallbacks.
- **When installing or running a third-party video/graphics Skill:**
  - Automatically apply `video-pro-toolkit` for Thai subtitle sync, real SFX, and HTML/GSAP motion overlays unless the user explicitly asks to bypass it.

## 3. Proactive Companion Skill Discovery (Mandatory in Interactive Planning)
- **Never wait for the user to remember skill names.** During the interactive planning step (Step 1/2) of any video skill, **ALWAYS proactively inspect the user's product/topic and present concrete, tailored optional visual-insert choices** (using `ask_question` multi-select or a crisp numbered checklist in Thai) from the installed zero-credit HyperFrames companion skills:
  - **Spec / Chip / Architecture Comparison (`tech-neon-breakdown-reel`):** Offer concrete comparisons relevant to the item/topic (e.g., Bluetooth 5.4 vs 5.0, GaN 65W vs standard charger, OLED vs IPS, cyber/money flow).
  - **3D Internal Cutaway (`3d-tech-explainer-reel`):** Offer a Three.js 3D cutaway scene explaining invisible physics inside electronics/gadgets (ANC sound waves, battery ions, optical/mic sensors).
  - **Mechanical / Everyday Device Cutaway (`cutaway-lab-reel`):** Offer an Emerald Drafting Board cutaway + macro zoom PiP for home appliances, kitchen tools, or mechanical gear.
  - **Thailand Interactive Map & Diorama (`thai-geo-story-reel`):** Offer real Thailand province polygon pan/zoom + distance arcs for Thailand-focused documentaries or regional stories.
- Always include a **"ไม่ต้องแทรกซีนเสริม (ใช้เฉพาะรูปแบบหลักของสกิลนี้)"** option so the user stays in full control.

## 4. Thai Typography & Text Style Presets (32+ Google Fonts × 8 Effects)
- **Catalog & Preview Engine:** `C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\data\thai_google_fonts.json` + `scripts/font_catalog.py` (32+ Thai Google Fonts searchable by name/category/mood + 8 Signature Text Style Presets: `clean_tech`, `creator_condensed`, `viral_double_stroke`, `sports_impact_glow`, `brush_dramatic`, `editorial_serif`, `business_tricolor_hook`, `ecommerce_ribbon_sticker`).
- **Auto-Matched Sub-Variants (`ecommerce_ribbon_sticker`):** Contains 6 theme-matched color sub-variants (`red_yellow_hot`, `green_fresh`, `navy_blue_pro`, `orange_shopee`, `pink_beauty`, `gold_premium`) that the skill automatically selects to match the video's product/category theme (unless the user specifies one).
- **Interactive Planning (Step 2):** Always offer the **8 Signature Text Style Presets** (and link `data/presets_preview.png` if the user wants to compare). Users can freely mix-and-match any of the 32+ Thai Google Fonts with any Effect via `hf_render.py --font-preset <id> --google-font "<FontName>"`, or request on-demand font specimen previews via `font_catalog.py --search <keyword> --preview-out <png>`.

## 5. Automatic GitHub Backup & Sync (Mandatory After Any Skill/Rule Change)
- **Whenever any video skill, theme, font preset, script, or rule under `C:\Users\wiroa\.gemini\config\` is added or updated:**
  1. Run `C:\DailyTalkWith_GemAntigravity\Anti Gravity Video Skill Personal\sync_from_machine.ps1`, then `git add -A`, `git commit`, and `git push` to `antigravity-video-skills-personal`.
  2. Mirror all public video skills (excluding `html-doc-toc`, caches, `.env`, and any private keys/configs) + `rules/` into `C:\DailyTalkWith_GemAntigravity\Anti Gravity Video Skills Public\config\`, then `git add -A`, `git commit`, and `git push` to `antigravity-video-skills-public`.

## 6. Zero-Touch Live Style & Theme Catalog (Video & Image — Mandatory Opt-In Discovery)
- **Zero-Touch DNA Preservation:** NEVER overwrite or dilute an existing skill's native DNA (scripts, prompts, pacing, or default palette). Each skill MUST keep its own native style as **Option #1 (Default)** during Interactive Planning.
- **Live Discovery Before Interactive Step 1/2:** Before presenting style/theme choices in ANY video or image skill, run:
  `python C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\style_registry.py list --media <video|image|all> --format menu`
  - Present the skill's **Native Default DNA first**, plus **Top 2–3 matching themes** from the live catalog (so newly added video/image styles are ALWAYS recognized without Choice Overload), and link `C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\data\themes_preview.png` so the user can view all installed themes visually.
  - Also surface relevant reusable HyperFrames templates (`pros_cons_card`, `compare_table_4col`, `tier_hud_overlay`, etc.) and `presets_preview.png` (8 Text Style Presets × 34 Thai Google Fonts).
- **Dynamic Resolution:** `hf_render.py --theme <id>` keeps its built-in presets untouched and automatically falls back to `style_registry.resolve_theme(<id>)` for any newly registered theme.
- **Standard Intake for Any Future Video or Image Style:**
  1. Extract colors, fonts, layout/cards/HUD, animation/pacing, and audio loudness (`rea-video` / pixel inspection).
  1b. **Mandatory Font Match (before EVERY registration):** compare the actual text in the reference image against ALL fonts we currently have — re-read LIVE each time, never from memory, because new fonts are added every few days: `data/thai_google_fonts.json` (all fonts, currently 34+) + any `skills/*/data/*fonts*.json` + `skills/*/assets/fonts/`. Run `python scripts/font_match.py --list-sources` to see the current pool, then `python scripts/font_match.py --image <ref> --crop x0,y0,x1,y1 --text "<text in image>" --out <sheet.png>` (omit `--fonts` to compare against the WHOLE pool; narrow with `--category` only as a second pass), view the sheet, pick best + 2 alternates, and record `typography.font_match` (`method`, `best`, `alternates`, `detail`, `confidence`, `sheet`) and `font_display`/`font_body` in the spec. Save the sheet under `data/references/`. If no catalog font matches well, say so and propose adding the closest Google Font to the catalog. `style_registry.py register` warns when `font_match` is missing.
  2. Save/register via `style_registry.py register --file <spec.json> --name <slug> --media <video|image|both> --category <cat>` (auto-updates `data/themes_preview.png`).
  3. Sync & push both Personal and Public GitHub repos per Section 5.

## 7. Mandatory Channel Outro CTA (All Videos)
- **ALWAYS include the channel's signature closing CTA in EVERY video (unless the user explicitly asks to omit it):**
  - **On-screen closing text:** `"ทันโลก AI ทันทุกประเด็นสำคัญ กดติดตามช่องไว้เลยครับ"`
  - **Closing narration script (TTS-safe Thai):** `"ทันโลกเอไอ ทันทุกประเด็นสำคัญ กดติดตามช่องไว้เลยครับ"`
- Present it clearly in both the final narration beat and the closing outro card / subtitle overlay to maximize follower growth.

## 8. A/B/C Visual Pacing & 3-Clock Precision Timing (All Video Skills)
- **Universal Pacing Engine (`scripts/pacing_planner.py` + `templates/broll_overlay_beat.html` + `references/motion_pacing_and_timing.md`):** Apply deliberate **A / B / C rhythm** across both Talking-Head and Non-Talking-Head videos (AI Veo/Flow footage, product reviews, documentaries, explainers):
  - **Mode A (Base Footage):** Clean hero footage / speaker with zero graphic clutter; open on A, close on A, and never exceed **8 seconds** continuously without breaking momentum.
  - **Mode B (Transparent Overlay):** Edge-positioned HyperFrames overlay (`broll_overlay_beat.html`, 1 idea per beat, clears cleanly on beat exit) for numbers, prices, keywords, and callouts without blocking the focal subject.
  - **Mode C (Full-Frame Cover):** Opaque 3–8 second explainer/comparison/diagram scene; always return to A or B between consecutive Mode C scenes to avoid a flat slideshow feel.
- **3-Clock Precision Timing:** Pair `whisper_sync.py` word timestamps with:
  1. **Lead (`−6 frames` / `~0.20s` @ 30fps):** Card frames, rails, and chart axes enter early to prepare the viewer's eye.
  2. **Exact Sync (`wordStart`):** Key numbers, prices, and stats land and settle readable on the exact spoken word.
  3. **Withheld Reveal:** Punchlines, answers, and twists stay hidden/blurred until the revealing word is spoken.

## 9. Studio Voice Cleanup, FX & One-Command Audio Studio (Opt-In Upgrade)
- **Vocal Cleanup & FX (`scripts/voice_enhance.py`):** Use for user-recorded voiceovers/talking-head clips (`--preset podcast --denoise --lufs -14`) or creative sound design (`--preset radio|phone|cinema|warm`) powered by `noisereduce` + Spotify `pedalboard` on CPU.
- **One-Command Audio Studio (`scripts/audio_studio.py`):** Use whenever a workflow wants a single-command pass from script/manifest or user recording to trimmed lines, millisecond `vo_manifest.json`, Whisper `.words.json`/`.karaoke.json`/`.srt`, auto-ducked BGM + SFX, and `-14 LUFS` `master_audio.wav` (defaults to Gemini TTS; never silently downgrades to `edge-tts`).

## 10. Zero-Quota 2.5D Parallax Scene Engine (Opt-In B-Roll Upgrade)
- **True 3D Homography 2.5D Renderer (`scripts/parallax_25d.py`):** Use to turn flat news photos, historical images, documentary stills, or product photos into 30fps/60fps 2.5D parallax clips with **zero AI morphing** and **zero `image-generator` quota**:
  - **Premium multi-layer mode (`--layers-dir`):** Feed RGBA layers from MCP `gflow_decompose_image_layers` (1 request, 0 Veo credits).
  - **Local offline mode (`--single-image`):** Zero-quota 2-layer split (`rembg` if installed, else OpenCV GrabCut + Telea inpaint).
  - Supports 6 camera presets (`figure8_loop`, `push_in`, `pull_out`, `pan_drift`, `dolly_zoom`, `aerial_roll`), 3 depth intensities (`low`, `medium`, `high`), 3D atmospheric FX (`embers`, `fairy_motes`, `stars`, `rain`), and 4-keyframe `--qa-sheet` output.

## 11. Channel Content Framework — Dual-Track Strategy (4 Core Pillars + Tutorial/Review)
- **ALWAYS frame video planning, hooks, and scripts around the channel's Dual-Track Strategy** (unless the user explicitly requests otherwise), referencing `C:\Users\wiroa\.gemini\config\shared\channel_voice.md`:
  - **Track A — Mass Viral / Dilemma (4 Core Pillars):**
    1. **ปากท้อง / เงินในกระเป๋า** (ค่าไฟ, ค่าครองชีพ, ราคาสินค้า, สิทธิประโยชน์/ความเสี่ยงการเงิน)
    2. **อาชีพ / การหาเงินเพิ่ม** (เปิดธุรกิจตัวคนเดียวแบบ OPC, งานที่เสี่ยง/งานที่รอด, ใช้ AI ทุ่นแรงหาเงิน)
    3. **การเดินทาง / การใช้ชีวิต** (แท็กซี่ไร้คนขับ, โดรน/หุ่นยนต์, ร้านค้า/บริการยุคใหม่ในชีวิตประจำวัน)
    4. **ลูกหลาน / มิจฉาชีพ** (การศึกษา/การเรียนยุค AI, เตือนภัยกลโกง AI/ปลอมเสียง-ปลอมหน้า, ความปลอดภัยครอบครัว)
    - *Framing ("Dilemma-First, Survival-Second"):* Avoid heavy tech jargon; open with an everyday 2-sided Dilemma, back it with concrete numbers/visuals (Visual-First), give 1–2 practical survival takeaways, and close with a side-taking comment question + mandatory Outro CTA (Section 7).
  - **Track B — Deep Utility (Tutorial & Software/Tool Review):**
    - Hands-on tutorials and deep-dive reviews of specific interesting topics, AI tools, and software.
    - *Framing ("Proof-First / Result-First"):* Show the real outcome/demo on screen within the first 3 seconds before walking through steps or honest pros/cons to maximize Save Rate and channel authority, closing with the mandatory Outro CTA (Section 7).

## 12. Mandatory Automated Pre-Publish Quality Gate (`video_preflight_qc.py` — Hard Gate)
- **NEVER deliver any rendered 9:16 TikTok/Reels/Shorts MP4 to the user until `video_preflight_qc.py` passes with exit code `0` (`PASS`):**
  ```powershell
  python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\video_preflight_qc.py" "<final.mp4>" --out-dir "<project_dir>" --check-audio
  ```
- **What this Hard Gate enforces automatically (zero human forgetfulness):**
  1. **Frame 0 (`t=0.00s`) Anti-Fade-In Gate:** S01 overlay MUST be **100% opaque at `t=0.00s`** (NEVER apply `fade=t=in` to S01!). Visually inspect `qc_frame0_check.jpg` (`0.00s` vs `0.50s` vs `2.00s`) alongside the 10-scene storyboard.
  2. **Opening Speech Onset Gate (`<= 0.22s`):** For TikTok/Reels/Shorts, trim `lead_pad` to **`0.08–0.12s` max** so speech starts immediately without dead air (preventing `0:01` retention cliffs).
  3. **TTS English-Leak Gate (`--check-audio`):** Automatically audits the first 5s via Whisper so leaked English style instructions or misreads NEVER reach the user.
  4. **Cover Self-Containment Check:** Every line on `cover_9x16.jpg` MUST be 100% self-explanatory to a cold viewer who has not watched the video (no relative time words like `"เดือนก่อน"` or unexplained ratios).

## 13. Strictly Forward-Only Video Footage (NEVER Ping-Pong / Reverse Loop — Mandatory)
- **NEVER use `reverse` / ping-pong (`forward -> reverse -> forward`) looping to pad or stretch short AI/stock clips to fill scene duration.** Reversed motion (steam flowing backward, hands un-placing objects, people walking backward) immediately breaks cinematic realism and ruins viewer trust.
- **Approved Ways to Fill Scene Duration Cleanly (Forward-Only):**
  1. **Add more unique forward-only B-roll clips** (plan the shot count directly against audio duration: e.g., for 4s Google Flow clips at natural `0.85x–1.0x` forward speed, plan ~1 clip per `4.0–4.7s` of live footage).
  2. **Use gentle forward-only slow-motion (`0.80x–0.90x` max)** — never slow down so much that motion looks stuttery, and never reverse.
  3. **Alternate with Mode C Full-Frame Editorial Motion Graphics (`3–8s`)** (e.g., Sunlit Studio Editorial Prompt cards, real data tables, or charts) per Section 8 A/B/C Visual Pacing so live footage cuts stay brisk (`3–5s` per shot) and never repeat or reverse.

## 14. Adaptive 16:9-in-9:16 Framing & Zero Solid-Color Backgrounds (Mandatory)
- **NEVER use flat/solid-color backgrounds (e.g., solid black bars, solid emerald `#0B1F1E`, solid navy, or solid grid-only matte panels) behind framed footage or diagram inserts.**
- **ALWAYS use a heavily blurred + darkened scaled-to-fill moving copy of the footage itself (`framed_blur`) or relevant moving B-roll (`framed_bg`) as the background** behind framed video windows and overlaid diagram/step cards (consistent with all other scenes). If a subtle tint/grid is needed for a companion insert (like `cutaway-lab-reel`), apply it ONLY as a translucent scrim over the blurred moving footage — never an opaque solid-color wall.
- **Choose per-shot framing via `scripts/adaptive_frame.py` (see `references/motion_pacing_and_timing.md` Section 4):**
  - **`full` (Full-Frame `9:16`) — ใช้เต็มเฟรมเมื่อ:**
    1. ถ่ายมาเป็นแนวตั้งอยู่แล้ว (Native `9:16`)
    2. จุดสนใจมีจุดเดียวและอยู่กลางภาพ (เช่น หน้าคนพูด, สินค้า, มือที่กำลังทำ)
    3. ต้องการอารมณ์หรือความดื่มด่ำ (เช่น hook ช่วงเปิด `0–10s`, reaction, บรรยากาศ)
    4. Crop แล้วไม่เสียข้อมูลสำคัญ และภาพยังคมพอ
  - **`framed_blur` / `framed_bg` (Framed `16:9` / Partial Frame) — ใช้บางส่วนของเฟรมเมื่อ:**
    1. มีตัวหนังสือหรือรายละเอียด (เช่น หน้าจอคอม, กราฟ, โค้ด, สไลด์)
    2. ความกว้างคือเนื้อหา (เช่น คนสองคนคุยกัน, การเปรียบเทียบซ้าย–ขวา, วิวกว้าง)
    3. ต้องเห็นสองอย่างพร้อมกัน (เช่น หน้าผู้พูดกับหน้าจอ)
    4. Footage เป็นแค่หลักฐานประกอบ (เช่น ข่าว, โพสต์, หรือคลิปที่เรากำลังพูดถึง)
    - **`framed_blur` (Self-Blur BG):** วางกรอบคมชัดบนพื้นหลังเบลอ + ดรอปมืดจากคลิป/ภาพเดียวกัน (**never leave flat black bars or solid-color mats**, and **never self-blur a dark/black webpage into a dead black background — use `framed_bg` with bright moving real-world footage instead**).
    - **`framed_bg` (Meaningful Custom BG):** วางกรอบคมชัดบน B-Roll ที่มีความหมาย (`--bg <path>`, forward-only, blurred/dimmed, 100% watermark-free and title-card-free).
    - **Mandatory `2%` Side-Margin & Tight Text-Gap Layout (`1080×1920` — Locked 2026-12-26):**
      1. **Upper Framed Video Width = `96%` (`1036px` wide, `2%` / `22px` margin on left and right):** Expand framed `16:9` video/dashboard windows nearly edge-to-edge (`x = 22px`, `width = 1036px`) so UI text, charts, and product details are maximally legible on mobile.
      2. **Tight Frame-to-Text Spacing (`24–34px` gap):** Position the lower editorial headline/spec group tightly beneath the bottom edge of the framed video (`~24–34px` below the frame, backed by a clean dark gradient) — NEVER leave a wide `150–200px+` empty gap between the video frame and the lower text block.
- Alternate `full` ↔ `framed_blur`/`framed_bg` ↔ Mode C cards every `2–4s` for high retention while respecting TikTok safe zones (`y >= 248px` top clearance on real mobile devices).

## 15. Automatic Visual Graphic & B-Roll Selection Matrix (All Video Skills — Mandatory)
When planning or producing any video, **proactively select and mix the best-fit visual modules from `video-pro-toolkit` to match each script beat** (never wait for the user to name templates; present the chosen visual mix in the plan so the user can approve or adjust):
- **News / Policy / Report Proof Beat:** `news_highlighter` (2.5D article sheet + animated marker highlight + red pen circle; use `--transparent` over real B-roll or standalone).
- **Investigation / Multi-Factor Cause-Effect Beat:** `evidence_collage` (paper-cutout cards + pushpins + red yarn connectors).
- **Cost / Profit / Price Shock / Trend Data Beat:** `finance_chart_anim` (`bar_compare` for cost/price contrast, `line_trend` for growth/decline curves).
- **Geographic / Cross-Border / Seismic / Climate Beat:** `world_geo_map` (`dark_intel` for AI/Tech/Finance, `vox_parchment` for History/Editorial, `topo_relief` / `topo_dark` for Earthquakes/Borders/Energy/Terrain with real 4K 3D mountains + Natural Earth 50m borders).
- **Road-Level Route / Travel / Traffic / Infrastructure / Logistics Beat:** `satellite_route_map` + `satellite_route_fetch.py` (dark-graded Esri satellite tiles + real OSRM road geometry + tangent-rotating 2D cars + dynamic scale bar + Thai highway shields + tethered Polaroid callouts + elevation profile graph + `01/02/03` save-bait outro summary card).
- **Business Case Study / AI Workflow / Architecture Beat:** `workflow_pipeline` (step-by-step AI automation flow), `isometric_stack` (3D layered business/tech model), `case_study_kpi_flow` (Before → After AI + 3 KPI tiles + Save strip).
- **Web / App / Chat / AI Tool Demo Beat:** `screen_studio_3d` (3D tilted macOS browser or iPhone mockup + smooth keyframe zoom & click ripple).
- **Real Moving B-Roll & Unified Film Look:** Use `broll_fetcher.py --rank --trim-sec` (Pixabay 4K/HD watermark-free, Primary→Backup key failover) + `film_polish.py` (`vox_editorial`, `tech_cobalt`, `cinema_teal_orange`, `high_contrast_news` + smooth `xfade` transitions) to keep multi-source footage cohesive.

## 16. Zero-Flash Seams & Smooth Cut Transitions (Mandatory — Locked 2027-01-01)
- **NEVER use `ffmpeg -f concat -c copy` to join separately encoded sub-shots or scene clips.** Stream-copy concatenation of heterogeneous `libx264` chunks produces **1–3 frame garbage/flash glitches** at cut seams.
- **ALWAYS normalize every shot (`setpts=PTS-STARTPTS,fps=30,format=yuv420p`) and stitch via `filter_complex` re-encode** — using either smooth `xfade=transition=fade:duration=0.18` (subtle 5–6 frame cross-dissolve between B-roll shots) or clean frame-accurate `concat=n=N:v=1:a=0` inside `filter_complex` (single encode pass per scene, and single re-encoded/normalized final assembly).
- Visually inspect seam frames across consecutive cuts before delivery — zero flash frames, zero black blink frames, zero abrupt strobing cuts.





