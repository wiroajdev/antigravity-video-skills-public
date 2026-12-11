# WW Marvel-Style Visual, Prompt & Audio Reference Guide

Derived via `rea-video` frame-by-frame reverse engineering of *Avengers: Doomsday (30s Official Thai 9:16 Spot)*.

## 1. Unified Google Flow (Veo / Imagen) Prompt Suffixes by Color Preset

Append the matching suffix to EVERY `9:16` Veo / Imagen prompt in `output/01_for_tools/google_flow_prompts.md` so all AI clips share one cohesive Marvel blockbuster look:

### `doom_emerald` (Default — Ominous / Tech / Villain / Dark Epic)
> `vertical 9:16 cinema composition, shot on ARRI Alexa large format, anamorphic lens, shallow depth of field, low-key chiaroscuro lighting, intense volumetric emerald green backlight halo and atmospheric god rays, deep crushed obsidian shadows, crisp brushed metallic rim light, subtle horizontal green anamorphic lens flare, 24fps film cadence, no text, no subtitles, no watermark, no logos`

### `crimson_blast` (War / Rivalry / Urgent / Aggressive)
> `vertical 9:16 cinema composition, shot on ARRI Alexa large format, anamorphic lens, shallow depth of field, low-key dramatic chiaroscuro lighting, intense volumetric crimson-red and warm amber backlight halo, drifting glowing embers, deep crushed obsidian shadows, crisp metallic rim light, horizontal red-gold anamorphic lens flare, 24fps film cadence, no text, no subtitles, no watermark, no logos`

### `storm_cyan` (Heroic / Cosmic Power / Electric Climax)
> `vertical 9:16 cinema composition, shot on ARRI Alexa large format, anamorphic lens, shallow depth of field, low-key storm lighting, intense volumetric electric cyan-blue lightning backlight and misty rain haze, deep crushed obsidian shadows, cold chrome rim light, horizontal blue anamorphic lens flare, 24fps film cadence, no text, no subtitles, no watermark, no logos`

### `multiverse_void` (Sci-Fi Lore / Space / Multiverse / "What If...?")
> `vertical 9:16 cinema composition, shot on ARRI Alexa large format, anamorphic lens, shallow depth of field, low-key cosmic chiaroscuro lighting, volumetric arcane violet and ultraviolet backlight nebula mist, deep crushed obsidian shadows, iridescent prismatic lens refraction, horizontal violet anamorphic lens flare, 24fps film cadence, no text, no subtitles, no watermark, no logos`

## 2. 4-Act Vertical Pacing Map (Scalable to 30s / 45s / 60s / 90s)

| Act | % of Total | Shot Length | Visual & Audio Signature |
|---|---|---|---|
| **Act 1: Brand Hook & Setup** | 0–28% | 1.2–2.1s | Metallic `WW STUDIOS` volumetric opener → 0.6s dissolve into dark atmospheric hero/world setup → brief 0.6s fade-to-black reset |
| **Act 2: Intertitle & Escalation** | 28–45% | 0.4–0.7s | Pitch-black horizontal lens-flare Intertitle card → escalating tension shots + whip/cape wipe → hard silence drop to black |
| **Act 3: Iconic Reveal & 3-Beat** | 45–78% | 0.5–1.5s | Symmetrical center-weighted subject reveal with full backlight halo → tight macro/close-up cuts synced to 3-beat dramatic declaration |
| **Act 4: Climax Burst & 3D Title Slam** | 78–100% | 0.25–0.50s | Micro-cut adrenaline strobe burst (optional Elemental Color Spike) → 2.1s 3D Metallic Title Slam + Reverb Tail → 1.5s 4-Tier End Card |

## 3. Typography & 9:16 Safe Zones
- **Dialogue Subtitles:** Pure white `#FFFFFF` + 3px black stroke `#000000`, NO box, max 2 lines, centered at **`y = 68%`** (clears TikTok/Reels/Shorts bottom captions & right-side buttons).
- **Intertitle & End Card:** Wide geometric loopless Thai (`Kanit-Bold.ttf` via `thai_text.py`), vertical metallic silver-accent gradient, horizontal anamorphic lens flare + luminous dust particles on `#000000`.
- **Mandatory Windows Thai Rule:** ALWAYS render via `thai_text.draw_text()` / `thai_text.measure()` (`uharfbuzz` + `freetype-py`). NEVER use raw `PIL.ImageDraw.text()` or raw emojis (`🔥`, `⭐`, `✓`).
