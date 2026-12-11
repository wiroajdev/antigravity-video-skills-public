# Paul Kimmy — Netflix-Style Hybrid Cinema Style Guide

## 1. Unified Studio DNA (Mandatory Across All 5 Categories)
Every video produced by this skill — regardless of category — must feel like it came from the **exact same Netflix-style film studio**:
- **Dark Cinematic World:** Continuous camera over a deep obsidian/charcoal canvas (`#0D0F12` / BGR `(18, 15, 13)`) with soft radial spotlight falloff and subtle vignette.
- **Disciplined Signature Palette:**
  - **Netflix Crimson (`#E50914`):** Primary studio signature across all categories — target locks, redacted bars, warning stamps, chapter dividers, and critical highlights.
  - **Forensic Cyan (`#38BDF8`):** Digital timelines, cyber/AI data callouts, chat timestamps, and satellite/map telemetry.
  - *(Avoid neon purple/magenta or loud gaming colors that break the grounded Netflix thriller look.)*
- **Cinematic Letterbox (`2.39:1`):** Smoothly animate top/bottom black bars (138 px each at 1080p) during the Cold Open, Hybrid Veo hero shots, dramatic twists, and CCTV inserts; open back to full `16:9` when inspecting documents or maps.
- **Depth & Glassmorphism:** Cards sit at shallow angles (`±1°–5°`) with soft dark drop shadows and thin `#2A303C` borders. Lower thirds use semi-transparent frosted dark panels (`rgba(15, 18, 24, 0.82)`) with a crisp `4px` crimson left accent bar.

## 1B. Hybrid Google Flow (Veo / Imagen) Cinematography Standards
Apply these rules to **every Google Flow Veo clip and Imagen still across all 5 categories** so live-action AI footage merges invisibly with `netflix_engine.py`:
- **Prompting Formula (Always Include):** `dark Netflix documentary cinematography, anamorphic lens, shallow depth of field, low-key moody obsidian shadows, desaturated cold slate and subtle teal highlights, fine 35mm film grain, slow deliberate camera movement, no text, no watermark, no logos`.
- **Where to Deploy Veo Clips (Quality-First):**
  - **Cold Open (0:00–0:20):** High-impact atmospheric establishing shot or dramatic silhouette hook (paired with `2.39:1` letterbox + sub-bass riser → Title Slam).
  - **Act Transitions & Dramatic Reenactments:** 4–8 second live cinematic beats illustrating tension, locations, environments, or anonymized silhouettes (never graphic violence).
  - **Climax & Epilogue:** Slow pull-back or atmospheric closing visual matching the final thesis.
- **Strict Division of Labor:** Never ask Veo to render Thai or English text, UI screens, or readable documents. Keep Veo purely visual/atmospheric, and render all typography, chat bubbles, redacted docs, maps, and lower thirds in `netflix_engine.py`.
- **Mandatory Post-Grade:** Pass every Google Flow Veo clip through `scripts/hybrid_splice.py` to normalize `30 fps`, apply matching dark-obsidian contrast/desaturation + vignette + optional `2.39:1` letterbox, and crossfade seamlessly into the timeline.

## 2. Beat Recipes
- **COLD_OPEN:** Letterbox `2.39:1`, slow push-in on key visual, stark quote or question, sub-bass riser → hard cut to **TITLE_SLAM** (`TITLE` in bold uppercase + sub-bass boom).
- **CHAPTER_CARD:** Full-screen dark fade (`0.6s`), `CHAPTER 01` in tracked mono/sans crimson, chapter title in bold white, thin horizontal rule expanding from center.
- **LOWER_THIRD:** Slides in from left with `ease_out`, holds `4.5s`, displays `NAME` (bold white) + `ROLE / CONTEXT` (muted gray/cyan).
- **CHAT_POPUP:** iMessage/social-style dark/blue bubbles popping in sequentially synced to voiceover quotes, with subtle UI click SFX.
- **REDACTED_REVEAL:** Typed intelligence/corporate document with black redaction bars; key phrases either highlight in crimson/amber or un-redact on the spoken trigger word.
- **GLOW_MAP:** Dark desaturated map with glowing cyan/crimson route arcs, pulsing location rings, and clean coordinate tags.
- **CCTV_INSERT:** Surveillance/bodycam reconstruction (`● REC`, live `HH:MM:SS:FF` timecode, subtle scanlines, vignette, chromatic edge) for unphotographed turning points.
- **FINALE_EPILOGUE:** Pull back across the evidence network, fade to black with a final thesis statement or unanswered question.

## 3. Category Surface Presets (Unified Studio Signature)
| Category | `THEME` | Primary Accent | Map / BG Mood | Signature Insert | Hybrid Google Flow (Veo) B-Roll Vibe |
|---|---|---|---|---|---|
| Recent News & Investigations | `"news"` | Crimson `#E50914` + Cyan `#38BDF8` | Dark slate + newsroom glass | Breaking headline + Chat/Social pop-ups | Night city aerials, dark server rooms, rain on glass |
| True Crime & Mysteries | `"crime"` | Crimson `#E50914` | Midnight obsidian + forensic grid | CCTV/Bodycam HUD + Redacted police report | Rainy alleys, silhouette figures, flickering streetlights |
| Corporate & Financial Scandals | `"scandal"` | Amber `#F59E0B` + Crimson `#E50914` | Deep charcoal + ticker grid | Leaked email/Slack pop-up + Stock/Metric drop | Glass skyscrapers at night, empty boardrooms, trading glow |
| Historical Documentaries | `"history"` | Warm Gold `#D4AF37` + Crimson `#E50914` | Sepia-dark archival slate | Archival dossier + Glowing campaign map | Atmospheric period architecture, candlelight shadows, misty landscapes |
| Scams, Cyber Frauds & Social Deception | `"scam"` | Crimson `#E50914` + Cyan `#38BDF8` | Deep obsidian + smartphone/signal web or dark border satellite map | Incoming Call Waveform HUD, Chat & Money-Drain Pop-up, Spot-the-Fake Page Card, Mule-Account Money Trail, Deepfake Glitch | Glowing phone at 2 AM in dark room, rows of scam-farm phones, rainy border compounds, silhouette charity/cult staging |

## 4. Bilingual Typography (TH + EN)
- **Headline / Display:** Bold geometric/grotesque sans (e.g., `Noto Sans Thai Bold` / `Sukhumvit Set` / `Arial Bold` / `DejaVu Sans Bold`).
- **Mono / Telemetry / Timestamps:** `Ayuthaya` / `FreeMono Bold` / `Courier New Bold` / `DejaVu Sans Mono`.
- Always test Thai tone marks and vowels (`ิ ี ึ ื ุ ู ่ ้ ๊ ๋ ์`) in contact-sheet stills before full rendering to ensure zero clipping or box glyphs.
