---
name: shopee-affiliate-video
description: High-converting 1080p Shopee Affiliate product ad video pipeline in Python (bilingual Thai & English, vertical 9:16 primary + optional 16:9) with an Interactive Step-by-Step Hybrid Workflow (Google Flow Veo/Imagen + Google AI Studio TTS + motion-graphics engine). Turns product photos and product details/links into short ads (15–60s) with 6 category themes (Shopee Flash Sale, Tech & Gadget, Beauty & Skincare, Home & Lifestyle, Viral Review, and Health & Care including medical devices & senior care), Shopee Video/Reels/TikTok Safe Zones, optional HOOK_VIDEO_PATH intro clips from Google Flow, synced highlight subtitles, price/discount badges, review/social-proof cards, feature callout pins, orange-cart CTA overlays, flexible voiceover (Google AI Studio TTS, manual MP3/WAV, or free edge-tts Thai/EN), commercial SFX synthesis, 9:16 cover image, and full posting pack (hooks, captions, hashtags). Use ONLY when the user specifically asks to create a Shopee or product ad video, such as "ฉันต้องการสร้างวิดีโอ Shopee", "ฉันต้องการสร้างวิดีโอโฆษณาสินค้า", "ทำคลิป Shopee Affiliate", "ทำคลิปขายของ Shopee", "ทำคลิปป้ายยา", "make a Shopee Affiliate video", or "use shopee-affiliate-video".
license: MIT
---

# Shopee Affiliate Video Pipeline (Interactive Hybrid Workflow)

End-to-end 1080p commercial motion-graphics & Hybrid video pipeline in code for **Shopee Video, TikTok, IG/FB Reels, and YouTube Shorts**, supporting **Thai (`TH`), English (`EN`), and Bilingual (`TH + EN`)** across **6 product category themes**:

1. **Shopee Flash Sale (`flash_sale`)** — ส้ม `#EE4D2D` / ขาว / เหลือง โปรเดือด ปิดการขายไว
2. **Tech & Gadget (`tech_gadget`)** — ดำ / ฟ้าไซเบอร์ หรูพรีเมียมสไตล์ Netflix
3. **Beauty & Skincare (`beauty_skincare`)** — ครีม / ชมพู พาสเทลคลีนๆ
4. **Home & Lifestyle (`home_lifestyle`)** — มินิมอล อบอุ่น ของใช้ในบ้าน
5. **Viral Review / ป้ายยา (`viral_review`)** — สไตล์แชท/สตอรี่ เรียลๆ เหมือนเพื่อนป้ายยา
6. **Health & Care (`health_care`)** — **ผลิตภัณฑ์และอุปกรณ์ดูแลสุขภาพ** (ครอบคลุมที่สุด เป็นกลาง ใช้ได้ทั้งสินค้าทั่วไป อุปกรณ์การแพทย์ และสินค้าดูแลผู้สูงอายุ — โทนขาว-เขียวมิ้นต์ `#0D9488` / น้ำเงินเข้ม ฟอนต์ใหญ่คมชัด อ่านง่าย และคุมภาษาไม่โอ้อวดสรรพคุณเกินจริงตามกฎแพลตฟอร์ม)

## Prerequisites (First-Time Setup)

Requires Python 3.9+, `ffmpeg` / `ffprobe` on PATH, and packages from `requirements.txt`:

```powershell
pip install -r "C:\Users\wiroa\.gemini\config\skills\shopee-affiliate-video\requirements.txt"
```

## Bundled Scripts

All scripts live in `scripts/` inside this skill directory and are **100% Windows-native Python** (no `.sh` required):

| Script | Role |
|---|---|
| `shopee_engine.py` | Main 1080p (30 fps) commercial video renderer (`9:16` `1080x1920` default, or `16:9` `1920x1080`): 6 category themes, Shopee/Reels/TikTok Safe Zone guards, **optional `HOOK_VIDEO_PATH` intro clip support** (from Google Flow) with smooth crossfade into real product cards, continuous camera motion over product photos, synced highlight **Subtitles**, **Price & Discount Badge**, **Review & Social Proof Cards**, **Feature Callout Pins** (`card_anchor`), **Orange-Cart CTA Overlay**, Contact-Sheet QC (`stills`), and **9:16 Cover PNG** generator (`cover`). |
| `tts_gen.py` | Optional free Auto-TTS voiceover generator using Microsoft `edge-tts` (Thai `th-TH-PremwadeeNeural` / `th-TH-NiwatNeural` and English voices), plus automatic duration probe. |
| `align_timing.py` | Estimates exact sentence start times from any voiceover MP3/WAV (Thai character-cluster + English syllable weighting + `ffmpeg silencedetect`) so subtitles, price badges, pins, and CTA snap tightly to speech. |
| `ad_sound_bed.py` | Synthesizes commercial ad SFX (`pop`, `ding`, `whoosh`, `cash`, `chime`, `riser`, `thud`, `chat`) and optional upbeat/clean pulse bed from `cues.json` with zero external downloads. |
| `mix_and_mux.py` | Cross-platform Python FFmpeg mixer: sidechain-ducks SFX/BGM under voiceover, normalizes to `-14 LUFS`, and outputs a shareable H.264/AAC 1080p MP4 (`CRF 22`, `+faststart`). |

Read `references/style-guide.md` before planning shots and copywriting. Read `references/engine-guide.md` before editing `shopee_engine.py`.

---

## Interactive Step-by-Step Hybrid Workflow (Beginner-Friendly Mode)

**Communication Style Rule:** Treat the user as a non-technical creator who wants a smooth, guided, step-by-step experience. **Never dump all stages or technical jargon at once.** Ask one clear step at a time, give copy-paste prompts/instructions when external web tools are used, and wait for the user's reply before moving to the next step (unless the user already supplied later-stage inputs).

**Google Account Safety Rule (Mandatory):** Never automate Google Flow using unofficial CLIs or headless bots on the user's account. For Hybrid mode, **always provide ready-to-copy prompts and click-by-click instructions** so the user generates assets manually on the official Google Flow web UI (`labs.google/fx/tools/flow`) and Google AI Studio (`aistudio.google.com`) safely.

**Standard Workspace Folder Convention:**
When working in a product folder (e.g., `products/<ProductName>/`), automatically read photos & `product_details.md` from `input/` and organize all generated files into 3 numbered subfolders under `output/` (creating them automatically if missing):
- `output/01_for_tools/` — Intermediate outputs meant to feed external tools (`google_flow_prompt.md`, `tts_script_and_style.md`) AND the drop folder where the user saves downloaded external assets (`hook.mp4`, `bg.png`, `vo.wav`/`vo.mp3`).
- `output/02_qc_preview/` — Visual QC sheet (`stills_grid.jpg`) and intermediate build files (`render_ad.py`, `cues.json`, `bed.wav`, `raw_video.mp4`).
- `output/03_final/` — Clean, ready-to-post Final Outputs ONLY (`final_shopee_1080p.mp4`, `cover_9x16.png`, `posting_pack.md`).

### Step 1: Easy Product Intake (Minimal Friction)

When triggered (e.g. `"ฉันต้องการสร้างวิดีโอ Shopee"`, `"ฉันต้องการสร้างวิดีโอโฆษณาสินค้า"`, `"ทำคลิปป้ายยา"`), greet warmly and ask ONLY for:
1. **Product Photos (รูปสินค้าจริง):** 2–6 clean product images (front, detail/close-up, in-use, packaging/label) — uploaded in chat or placed in the project folder.
2. **Product Details / Shopee Info (ข้อมูลสินค้า):** product name, key benefits, normal price vs promo price, discount/voucher, rating & sold count (or copy-paste from Shopee).

Do NOT overwhelm the user with theme/duration/aspect technical questions yet — wait for the photos and details first.

### Step 2: Smart Product Analysis, Recommendations & 3 Hook Options

Inspect the uploaded product photos and product details, then present a concise **Smart Recommendation** so the user can approve or tweak in one short reply:
1. **Recommended Duration (with alternatives):** Analyze product price, complexity, number of key benefits, and photo count:
   - **`15s` (Flash Punch):** Impulse-buy / low-price items, 1–2 benefits, few photos, deal-driven.
   - **`30s` (Recommended Sweet Spot):** Most everyday products, skincare, home & lifestyle with 2–3 benefits + social proof.
   - **`45s–60s` (Deep Trust):** Higher-ticket items, spec-heavy gadgets, or **`health_care` / medical / senior care** items that need clear usage & safety explanation to build trust.
2. **Recommended Theme (1 of 6):** Pick the best-matching theme (`flash_sale`, `tech_gadget`, `beauty_skincare`, `home_lifestyle`, `viral_review`, or `health_care`) with a 1-line reason.
3. **Recommended Production Mode (80/20 Credit Strategy):**
   - **Fast Mode (0 Flow credits — Test Batch):** 100% `shopee_engine.py` motion graphics over real product photos (or optional static studio backdrop).
   - **Hybrid Mode (10–20 Flow credits — Winning Product):** 1 short 5s opening Hook clip from Google Flow (`HOOK_VIDEO_PATH`) + optional studio backdrop (`BG_IMAGE_PATH`) + `shopee_engine.py` real product cards & CTA.
4. **3 Distinct 3-Second Hook Options:**
   - **Hook A (Pain Point / ปัญหาที่เจอทุกวัน)**
   - **Hook B (Result / Curiosity / โชว์ผลลัพธ์ก่อน)**
   - **Hook C (Deal / Social Proof / โปรแรงหรือรีวิวแน่น)**

Ask the user to confirm in one line (e.g. *"เอาตามที่แนะนำ + Hook A"* or *"เปลี่ยนเป็น 45 วิ + แบบ Hybrid + Hook B"*). Wait for confirmation before Step 3.

### Step 3: Clean Script & Safe Manual Google Flow Guide (If Hybrid)

Once the user confirms Step 2, deliver:
1. **Clean Copy-Paste Voiceover Script** (pure spoken Thai/EN narration, no timestamps or stage directions) + brief Beat Sheet (`0–5s Hook` → `5–22s Features & Reviews` → `22–30s Price Drop & CTA`).
2. **If Hybrid Mode was chosen — Click-by-Click Google Flow Web Guide:**
   - Instruct the user to open `https://labs.google/fx/tools/flow`.
   - Recommend current active models: **`Veo 3.1 - Lite`** (primary, **10 credits/clip** at `x1`) or **`Omni 1.2 Flash`** *(note: adjust if Google Flow updates models)*.
   - **Credit-Saving Reminder:** Always remind the user to set aspect ratio to **`9:16` (Portrait)** and check the output count toggle (`x1` / `x2` / `x3` / `x4`) → set to **`x1` (10 credits)** or **`x2` (20 credits)** before clicking Generate.
   - **Mode Guidance by Category:**
     - *General / Skincare / Home / Gadget:* Use **Frames to Video (Image-to-Video)** with the real product photo as the start frame.
     - *Health & Care / Medical / Senior Care (`health_care`):* Generate a **warm lifestyle / usage-context shot** (avoid letting AI generate device screens/buttons/labels directly), then cut to real product photos in `shopee_engine.py`.
   - **Mandatory Prompt Suffix (always append):** `vertical 9:16, no text, no subtitles, no watermark, clean lower third area`
   - Tell the user the exact folder & filename to save the downloaded `.mp4` (e.g., `hook.mp4`, and optional `bg.png`) and ask them to reply once placed.

*(If Fast Mode was chosen, skip the Google Flow instructions and proceed directly to Step 4.)*

### Step 4: Voiceover Generation (Flexible TTS / Manual Audio)

Offer 3 clear options and wait for the user's choice or audio file:
1. **Google AI Studio TTS (Recommended for most natural Thai voice):**
   - Current recommended models: **`Gemini 3.8 Flash TTS`** (`gemini-3.8-flash-tts`, best for Voice Design & emotional tone control) or **`Gemini 3.8 Flash Lite TTS`** (`gemini-3.8-flash-lite-tts`, faster & cheaper) *(adaptable to newer TTS models over time)*.
   - Provide BOTH the **Clean Script** AND a ready-to-copy **Voice Style Direction Prompt** tailored to the chosen theme (e.g. warm/trustworthy for `health_care`, energetic promo for `flash_sale`, casual friend for `viral_review`). Ask the user to download the `.wav`/`.mp3` and place it in the project folder.
2. **Free Local Auto-TTS (`tts_gen.py` via Microsoft `edge-tts`):** Offer to generate immediately (`Premwadee` female or `Niwat` male).
3. **Own Recording / Botnoi / ElevenLabs:** User drops their `.mp3` or `.wav` file.

### Step 5: Automated Assembly & Contact-Sheet Visual QC

Once audio (`vo.mp3`/`vo.wav`) and visuals (real product photos + optional `hook.mp4` / `bg.png`) are ready:
1. **Exact Audio Alignment:** Run `align_timing.py` on the voiceover and sentence list to snap every subtitle chunk, pin, review card, price badge, and CTA to speech.
2. **Engine Configuration:** Configure a per-project copy `render_ad.py` based on `shopee_engine.py` with `THEME_NAME`, `ASPECT = "9:16"`, `HOOK_VIDEO_PATH` (if Hybrid, with `HOOK_VIDEO_DUR` & `HOOK_XFADE`), `BG_IMAGE_PATH` (if provided), `CARDS`, `K` camera keyframes, `CAPTIONS`, `PINS`, `REVIEWS`, `PRICE_BADGE`, and `CTA_OVERLAY`.
3. **Contact-Sheet Visual QC (Mandatory):**
   - Run `python render_ad.py stills t1,t2,t3,t4,t5,t6` to produce `stills_grid.jpg`.
   - Inspect `stills_grid.jpg` visually: verify Thai vowels/tone marks (`ิ ี ึ ื ุ ู ่ ้ ๊ ๋ ์`) never clip, no text enters the bottom 20% or right 15% Safe Zone, `HOOK_VIDEO_PATH` framing + subtitle contrast look crisp, and feature pins point cleanly without covering the product's focal point.
   - Present `stills_grid.jpg` to the user and ask for a quick OK (*"เช็กภาพตัวอย่างนะครับ ถ้าโอเคพิมพ์ 'เรนเดอร์เลย'"*).

### Step 6: Full 1080p Render, Cover & Ready-to-Post Pack Delivery

Once approved:
1. **Cover Image (`9:16`):** Run `python render_ad.py cover cover_9x16.png`.
2. **SFX, Mix & Final Render:**
   - Generate `cues.json` synced to hook pop, feature pin dings, review chat pings, price drop cash-register/whoosh, and CTA chime.
   - Run `python ad_sound_bed.py cues.json bed.wav`.
   - Run `python render_ad.py full 0 END_FRAME raw_video.mp4`.
   - Run `python mix_and_mux.py raw_video.mp4 vo.mp3 bed.wav final_shopee_1080p.mp4` (optionally adding `--bgm music.mp3`).
3. **Deliver Full Posting Pack:**
   - `final_shopee_1080p.mp4` + `cover_9x16.png`
   - 2 Caption options (short punchy + informative)
   - 8–12 targeted Thai + English hashtags
   - Pinned Comment CTA text (e.g., *"พิกัดของแท้กดตะกร้าส้มซ้ายล่างได้เลยครับ/ค่ะ..."*)

---

## Core Rules & Platform Compliance

- **Respect Shopee Video / Reels / TikTok Safe Zones:** Never place captions, price tags, or key specs in the bottom 20% (`y > 1536` on `1080x1920`) or right 15% (`x > 918`), except the intentional small CTA pointer aimed toward the bottom-left orange cart.
- **Health & Care Compliance (`health_care`):** Never make unverified medical cure claims ("รักษาหายขาด 100%", "การันตีหายป่วย"). Use factual, neutral, supportive phrasing ("ช่วยพยุง/บรรเทาความเมื่อยล้า", "ช่วยให้วัดค่าได้สะดวกที่บ้าน", "ออกแบบมาเพื่อช่วยดูแลผู้สูงอายุให้ปลอดภัยขึ้น", "อ่านคำเตือน/คำแนะนำก่อนใช้งาน"). Keep font sizes generous and contrast high for readability.
- **Product Authenticity:** Real product photos from Shopee must always be used for the product showcase, specs, labels, and pricing — never let AI fabricate product labels or digits.
- **Thai Typography Integrity:** Always use bundled `Kanit-Bold.ttf` / `Kanit-Regular.ttf` (with Thai line-wrapping that avoids orphan words) and visually inspect `stills_grid.jpg` before full render.
- **Delivery Standard:** H.264 (`yuv420p`, CRF 22, `+faststart`) + AAC 192k normalized to `-14 LUFS`.


---

## Default Production Engine (`video-pro-toolkit` — Primary)

**ALWAYS use `video-pro-toolkit` (`C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\SKILL.md`) by default** instead of legacy Pillow motion frames or synthetic-only SFX, while preserving the Shopee Affiliate identity (`--theme shopee`). Reserve `thai_text.py` for static `cover_9x16.jpg` / storyboard QC sheets and keep legacy synthetic SFX only as fallback:

- **Default Highlight Subtitles (`whisper_sync.py`):** Always run on voiceover (Gemini TTS / manual / edge-tts) to produce `.karaoke.json` so every highlighted keyword pops on the exact spoken syllable.
- **Default Commercial SFX (`openverse_assets.py`):** Fetch crisp CC0/CC-BY `pop`, `whoosh`, `cash register`, and `sparkle` SFX (`--max-sec 3`) from Openverse into the shared cache first.
- **Default Offer Overlays (`hf_render.py --theme shopee`):** Render spring-animated price/discount cards (`callout_card`), product title hooks (`title_card`), and karaoke captions (`karaoke_subs --transparent`) with native Chromium Thai shaping.

---

## Optional Companion Visual Skills (Proactive Interactive Prompt — Mandatory)

**Never expect the user to remember these skill names.** During **Interactive Planning (Step 1/2)**, when the product is in Tech/Gadget, Home & Lifestyle, or Health & Care, **ALWAYS proactively ask the user** whether they want to add a 3–8s zero-credit HyperFrames Feature-Proof insert tailored to the product:

- **`cutaway-lab-reel`:** *"แทรกซีนผ่ากลไกสินค้า (SVG/Canvas2D + ซูมมาโคร)"* — for home appliances, kitchen tools, or mechanical products.
- **`3d-tech-explainer-reel`:** *"แทรกซีน 3D Cutaway อธิบายเทคโนโลยีภายใน"* — for electronics, audio, chargers, or smart gadgets.
- **`tech-neon-breakdown-reel`:** *"แทรกซีนกราฟ Dark-Neon เทียบสเปก/รุ่น"* — for comparing product tiers or key specs.
- Always include **"ไม่ต้องแทรกซีนเสริม (ใช้เฉพาะคลิปขายของหลัก)"**.
