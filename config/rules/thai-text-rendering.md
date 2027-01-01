---
trigger: always_on
description: Mandatory Windows Thai text rendering via HarfBuzz + FreeType (thai_text.py) and Thai media production standards across all projects and skills.
---

# Global Rule: Thai Text Rendering & Media Production (Windows)

## 1. Mandatory Thai Text Shaping (`uharfbuzz` + `freetype-py`)
- **NEVER use raw `PIL.ImageDraw.text()` (Pillow) to render Thai text on Windows.** Pillow on Windows lacks `libraqm` shaping and drops or overlaps stacked Thai vowels and tone marks (e.g., `ที่บ้าน` -> `ทีบ้าน`, `ชิ้น` -> `ชิน`, `เถื่อน` -> `เถือน`, `ดีเยี่ยม` -> `ดีเยียม`).
- **ALWAYS use the shared HarfBuzz + FreeType renderer:**
  - Canonical module path: `C:\Users\wiroa\.gemini\config\shared\thai_text.py`
  - Usage: add `C:\Users\wiroa\.gemini\config\shared` to `sys.path`, then call `thai_text.draw_text(img_rgba, pos, text, font_path, size_px, fill, anchor)` and `thai_text.measure(font_path, size_px, text)`.
- **When creating any new image/video Skill:** automatically copy `C:\Users\wiroa\.gemini\config\shared\thai_text.py` into that Skill's `scripts/` folder and mandate its use in `SKILL.md`.
- **No Raw Emoji in `Kanit` / Thai TTF Fonts:** Never pass raw emoji characters (`⭐`, `✓`, `🛒`, `🔥`) into Thai TTF fonts that lack emoji glyphs (they render as `□` boxes). Use clean typography (`•`, `[!]`) or draw vector icons/shapes instead.

## 2. Thai TTS & Vertical Video Best Practices
- **Thai Years (พ.ศ. vs ค.ศ.):** For Thailand-focused content in Thai, display years on screen as `พ.ศ. 2568` / `พ.ศ. 2569`, and in the **TTS voiceover script** write `พอศอ2568` / `พอศอ2569` (without periods) so TTS pronounces it smoothly without pausing. For international/foreign stories, keep Gregorian years (`2025`, `2026`).
- **Gemini TTS Style Direction Prompts:** Keep style prompts strictly about tone, pacing, and emotion in plain English — NEVER put quoted script words or numbers inside the style prompt (to prevent TTS from echoing/repeating quoted words).
- **Audio Leading Silence:** For **short-form vertical videos (TikTok/Reels/Shorts)**, keep leading silence to **`0.08s–0.12s` max** so speech begins immediately without triggering `0:01` swipe-aways (while still protecting the first syllable during AAC encode). For **long-form YouTube documentaries**, `0.4s–1.0s` is acceptable.
- **Symmetric Centering (`9:16`):** Keep vertical cards, chat boxes, and overlays symmetrically centered (`left_margin == right_margin`). For **upper/middle framed `16:9` video windows**, expand the frame to **96% of canvas width (`1036px` wide on `1080×1920`, leaving only `2%` / `22px` margin on left and right)** so UI details and footage fill the screen boldly, and pull the **lower editorial text block tightly up beneath the video frame (`24–34px` gap below the frame)** so there is never an empty dead gap between the video window and the text stack. Use large mobile-readable font sizes (`>= 26–38px` body/labels, `35–40px` subtitles).
- **TikTok Safe-Zone Pixel Guardrails (`1080×1920`, Verified on Live TikTok UI 2026-12-19):**
  - **Top Search Bar Clearance (`y >= 210px`):** NEVER place any top pill, header bar, episode badge, or headline above **`y = 210px`** — TikTok's `"Find related content | Search"` bar overlaps `y = 0..205px`!
  - **Cover 3:4 Profile-Grid Safe Zone (`y <= 1380px`):** On `cover_9x16.jpg`, place ALL text and value-prop strips inside **`y = 96..1380px`** so TikTok's 3:4 profile grid crop never slices off bottom info cards.
- **Horizontal Badge / Pill + Thai Text Vertical Alignment (Mandatory — Locked 2027-01-01):**
  - Whenever placing a date pill, step badge, or tag beside Thai text in HTML/CSS (e.g., Timeline rows, Spec rows, List items), **ALWAYS use `display: flex; align-items: center`** on single-line rows (NEVER `align-items: flex-start` with ad-hoc `margin-top` offsets that leave Thai text sitting visually higher than the badge).
  - Style every pill/badge with `display: inline-flex; align-items: center; justify-content: center; line-height: 1.1` and match the adjacent Thai label with balanced `line-height: 1.25` (zero vertical drift). Visually verify alignment on zoomed-in QC screenshots before finalizing.

