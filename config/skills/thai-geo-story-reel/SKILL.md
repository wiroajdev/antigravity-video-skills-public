---
name: thai-geo-story-reel
description: Create 9:16 vertical Thai Historical & Geographical Story Reels (1080x1920, 30fps, 45-95s)
  exploring the history, name origin, geography, boundary shifts, or local legends of any Thai Province
  (จังหวัด), District (อำเภอ/เขต), or Subdistrict (ตำบล/แขวง). Features authentic vintage parchment maps
  rendered from real 77-province Thailand GeoJSON boundaries, animated camera pan & zoom, drop pins with
  real Haversine straight-line distance arcs (km), an inset Thailand mini-map, two charming 2D Chibi Thai
  narrators flanking crisp white-bordered Thai subtitles, stylized historical diorama illustration scenes,
  and natural 1.0x single-pass Gemini 2.5 Flash TTS Thai storytelling narration.
---

# Thai Geo & History Story Reel (`thai-geo-story-reel`)

Turn any Thai **จังหวัด / อำเภอ / ตำบล** (with an optional question such as *"ทำไมถึงชื่อจังหวัดสุราษฎร์ธานี"*, or let the AI autonomously discover the most intriguing historical/geographical angle for that location) into a charming, authoritative **9:16 vertical animated Thai Historical-Geographical Story Reel (`1080×1920`, `30 fps`, `45–95s`)** with optional creator credit.

## Signature Vintage Map & Chibi Storytelling System
- **Canvas:** `1080×1920`, `30 fps`, deterministic HyperFrames Canvas2D composition (`Sarabun` / `IBM Plex Sans Thai` / `Prompt` crisp Thai typography).
- **Real Thailand GeoJSON Map Data:**
  - Obtain current province GeoJSON and verify local place names and coordinates using [the map reference](references/map-story-engine.md).
  - **Vintage Parchment Palette:**
    - Ocean / Gulf / Andaman Sea: `#89A4B3` (soft slate-cerulean) with subtle coastal waterlines
    - Neighboring / Base Land: `#D8CAA8` (warm vintage parchment) with crisp `#2B2824` borders (`1.5px`)
    - Highlighted Province(s): `#E5B94C` (warm ochre gold) or `#D9A74A`
    - Primary Focus Point / District / Island: `#B84437` (terracotta crimson)
    - Inset Thailand Mini-Map (top-right box): crisp `#2B2824` frame showing the whole silhouette of Thailand with a glowing red viewport box highlighting the zoomed region.
- **3 Scene Modes (Seamlessly Intercut Across 6–7 Story Acts):**
  1. **Title Hook Card (`Act 1`):** Warm vintage pastel scenic illustration of the location (bay/river/mountain/temple/old town) with subtle film grain, centered stacked title cards:
     - Top mustard-gold pill (`#E8C55A`, black border) for the location name (e.g., `สุราษฎร์ธานี`)
     - 1–2 crisp white-bordered question cards underneath (e.g., `ทำไมถึงชื่อจังหวัดสุราษฎร์ธานี` / `ทั้งที่เดิมชื่อ "เมืองไชยา" ?`)
  2. **Animated Vintage Map Scene (`Acts 2–3, 5–6`):** Smoothly interpolated camera pan/zoom (`centerLng, centerLat, zoom`) across real Thailand province polygons, animated red teardrop drop pins with bold white-halo Thai place labels (`เมืองไชยา`, `บ้านดอน`, `แม่น้ำตาปี`), animated dashed straight-line distance arcs with real Haversine km (`ระยะเส้นตรงโดยประมาณ · ห่างราว XX กม.`), and top-right inset mini-map.
  3. **Historical Diorama Scene (`Acts 4–5`):** Clean flat-vector storybook illustration for historical events (e.g., royal steamboat arriving at Ban Don pier in พ.ศ. 2458, ancient port & chedi, royal naming decree, river confluence) with top header badges (`บันทึกเล่าว่า...` white box + crimson highlight pill) and expressive Chibi Thai villagers/officials reacting to the story.
- **Two Charming 2D Chibi Thai Narrators (Persistent Foreground Hosts):**
  - Flanking left and right just above the subtitle box:
    - **Left Host:** Traditional Thai female narrator with topknot bun & gold hairpin (`เกี้ยว`), warm skin tone, cream blouse & patterned traditional sarong (`ผ้าถุง`).
    - **Right Host:** Traditional Thai male narrator in classic early-Rattanakosin / Rama VI style (`เสื้อราชปะแตน` or traditional woven sash & `โจงกระเบน`).
  - Both animate smoothly (gentle breathing bob, periodic eye blink, expressive mouth/hand gestures synced to active speaker energy) in crisp clean ink-line vector style.
- **Crisp Thai Subtitles & Branding:**
  - Single-line or compact 2-line white box (`#FFFFFF`) with sharp dark border (`2.5px #1E1B18`) and subtle drop shadow centered at `y ≈ 1465px` — synced phrase-by-phrase to the real spoken narration.
  - Clean subtle `@yourhandle` watermark near the bottom (`y ≈ 1815px`) plus tiny factual disclaimer (`ภาพประกอบและตำแหน่งโดยประมาณเพื่อการเล่าเรื่อง`). Never display raw `00:00` timestamps.

## Autonomous Research & 6-Act Storytelling Blueprint
Given a **Province / District / Subdistrict** (and optional user question):
1. **Verify Real History & Geography:** Confirm real dates (พ.ศ.), historical names, rivers/islands/borders, royal decrees or etymology, and exact latitude/longitude coordinates before drafting the script. Never fabricate historical facts.
2. **If no question is provided:** Autonomously pick the most fascinating, shareable angle for that exact place (e.g., *ทำไมถึงชื่อนี้?*, *ทำไมเขตแดนถึงเว้า/ยื่นแปลกตา?*, *อดีตเคยเป็นเมืองหลวง/เมืองท่าสำคัญยังไง?*, *ทำไมอำเภอนี้ถึงแยกตัวหรือย้ายจังหวัด?*).
3. **6-Act Narrative Arc (~120–175 Thai words, 45–80 seconds at natural 1.0x speech):**
   - **Act 1 — Hook Question:** Pique curiosity immediately on the vintage Title Card.
   - **Act 2 — Geographic Context:** Pan across the real Thailand map showing where the province/district sits and its neighbors.
   - **Act 3 — The Twist / Historical Clue:** Zoom in, drop pins, show real straight-line distance (km) or old town vs new town shift.
   - **Act 4 — Historical Turning Point (Diorama):** Switch to the vector historical illustration (`บันทึกเล่าว่า...`) depicting the key year/event.
   - **Act 5 — Name / Identity Meaning:** Unpack the exact etymology or administrative reason with clear visual callouts.
   - **Act 6 — Modern Legacy & Punchy Closing:** Zoom back out on the map summarizing what the name/place means today with a warm closing line.

## Mandatory Voice-First Audio Pipeline (Natural 1.0x Only)
1. **Gemini 2.5 Flash TTS Only:** Synthesize narration exclusively via `gemini-2.5-flash-preview-tts` using its default temperature (never set low `temperature`, never use Kokoro or macOS `say`).
2. **One Consistent Thai Voice + Mandatory Audio Health Check:** Lock **one single voice** (e.g., `Kore` or `Puck`) and **one identical warm Thai documentary-storyteller tone prompt** in a single continuous pass first. **Always run a 0.25s-window RMS health check on the generated WAV** to detect Gemini TTS audio-EOS hangs (long trailing silence/hiss `< -34 dB` or internal dead gaps `>= 3.2s` or active speech shorter than expected). Trim trailing dead air; if single-pass hangs or fails alignment, automatically fall back to **health-checked per-act synthesis** using the exact same locked voice and identical style prompt, trimmed cleanly and assembled sequentially with exact millisecond act timestamps (`0.00s` drift). Write natural spoken Thai with clear spacing around พ.ศ. numbers (e.g., `พุทธศักราช สองพันสี่ร้อยห้าสิบแปด` or `ปี พ.ศ. สองสี่ห้าแปด`) and Sanskrit/Pali etymology terms so pronunciation is crystal clear.
3. **Zero Speed-Up (`atempo > 1.0` Forbidden):** Keep voiceover at `1.0x` natural speed. Measure exact act/subtitle timings from the generated WAV, inject them into the HyperFrames HTML timeline, and render AFTER voice timing is locked.
4. **Audio Mastering:** Mix the `1.0x` narration with a gentle warm Thai-acoustic / soft lo-fi plucked background bed (`-22 dB` under voice) + subtle parchment/pin pop SFX at map pin drops, mastered to `-15 LUFS` (`48 kHz stereo AAC`).
5. **Clean Social Captions:** Never include `.mp4` filenames or `#reel`, `#reels`, `#tiktok`, `#ReelsTH`, `#TikTokTH`.

## Workflow & Verification
Read `references/map-story-engine.md` for GeoJSON embedding, Haversine distance calculation, Canvas2D map/chibi drawing primitives, and HyperFrames registration.
1. Research & verify real history + coordinates for the requested location.
2. Draft the 6-act Thai script + phrase-level subtitle cues.
3. Synthesize `1.0x` Gemini 2.5 Flash TTS narration, measure exact timing, mix warm acoustic BGM + subtle map-pin SFX (`-15 LUFS`).
4. Build `tmp/project/index.html` with embedded simplified GeoJSON polygons, register `window.__timelines` and `window.__hfSeek`, lint (`npx hyperframes lint`), render `1080×1920 @ 30fps`, mux audio, extract `storyboard.jpg`, and visually inspect every act before delivery.

Use the watermark the user specifies in the request, or their own `VIDEO_HANDLE` setting when available. Apply that value to the watermark layer in the generated composition. Leave the watermark blank if the user supplies no value or requests a video without a watermark. `@yourhandle` is an example placeholder.

## Example prompt

จังหวัดสุราษฎร์ธานี — ทำไมถึงชื่อจังหวัดสุราษฎร์ธานี
