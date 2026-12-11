# Shopee Affiliate Video — Style & Conversion Guide

## 1. Platform Safe Zones (`9:16` — `1080 x 1920`)
Shopee Video, TikTok, IG Reels, and YouTube Shorts place UI buttons over the video edges. Always keep critical visuals inside the **Active Safe Canvas**:
- **Top Safe Margin:** `y >= 190 px` (clears status bar & platform tabs)
- **Bottom Safe Margin:** `y <= 1520 px` (clears caption text, username, and Shopee Orange Product Anchor Card)
- **Right Safe Margin:** `x <= 920 px` (clears Like / Comment / Share / Cart icons)
- **Left Margin:** `x >= 56 px`
- **Orange-Cart CTA Zone:** Place the animated CTA pill at `x = 64..760, y = 1360..1490` with a downward-left arrow pointing cleanly toward Shopee Video's bottom-left orange product link (`y ~ 1560+`).

## 2. Six Product Category Themes (`THEMES`)

| Theme Key | Category | Canvas / Mood | Primary Accent | Secondary Accent | Copy & Pacing Tone |
|---|---|---|---|---|---|
| `flash_sale` | Shopee Flash Sale | Crisp warm white / bright gradient | Shopee Orange `#EE4D2D` | Flash Yellow `#FFB800` | High-energy, urgent deal, big price slash |
| `tech_gadget` | Tech & Gadget | Deep obsidian `#0D1117` | Cyber Cyan `#38BDF8` | Electric Indigo `#6366F1` | Sleek, cinematic spec callouts, premium feel |
| `beauty_skincare` | Beauty & Skincare | Soft cream `#FDF6F3` | Rose Pink `#E11D48` / `#F472B6` | Warm Gold `#D97706` | Soft, glowing, clean texture & ingredient callouts |
| `home_lifestyle` | Home & Lifestyle | Warm linen `#F7F4EF` | Terracotta / Olive `#B45309` | Sage `#15803D` | Cozy, practical, everyday problem-solver |
| `viral_review` | Viral Review / ป้ายยา | Clean dark-slate `#141821` | TikTok/Shopee Coral `#FF3B5C` | Mint Cyan `#2DD4BF` | Relatable UGC chat bubbles, real-user voice |
| `health_care` | **Health & Care** (ผลิตภัณฑ์และอุปกรณ์ดูแลสุขภาพ: ทั่วไป / การแพทย์ / ผู้สูงอายุ) | Clean clinical white `#F4F9F9` | Medical Teal `#0D9488` | Trust Navy `#0F172A` | Calm, trustworthy, neutral, high-contrast large fonts for seniors & caregivers |

### Special Guidelines for `health_care`
- **Neutral & Inclusive:** Works seamlessly for daily wellness products, home medical devices (e.g., blood pressure monitors, oximeters, nebulizers), and elderly/senior care gear (e.g., grab bars, ergonomic cushions, walkers, non-slip mats).
- **Readability First:** Increase subtitle and feature-tag font size by ~10–15% with strong dark-navy `#0F172A` text on clean light surfaces or crisp white on deep teal/navy pills.
- **Compliance Safe Copy:** Avoid illegal cure/guarantee claims ("รักษาหายขาด", "การันตี 100%"). Emphasize usability, comfort, measurement convenience, safety features, certifications/standards (if provided by user), and ease of use for elderly family members.

## 3. High-Converting Beat Structure (30s Default)
- **0:00 – 0:03 | HOOK_SLAM:** Fast zoom-in on hero product photo + bold 2-line Hook headline + `pop`/`whoosh` SFX.
- **0:03 – 0:09 | PAIN_POINT:** Relatable problem statement with subtle camera drift + synced highlight subtitles.
- **0:09 – 0:19 | FEATURE_SHOWCASE:** Pan/zoom across 2–3 product angles with `Feature Callout Pins` (`card_anchor`) highlighting concrete benefits + `ding`/`pop` SFX.
- **0:19 – 0:24 | SOCIAL_PROOF:** Star rating badge (`4.9 ★ | ขายแล้ว 10K+`) + 1–2 customer review chat bubbles + `chat` SFX.
- **0:24 – 0:30 | OFFER_AND_CTA:** Strike-through price drop badge (`฿590 → ฿199`, `-66%`, `ส่งฟรี`) + animated **Orange-Cart CTA** pointing bottom-left + `cash`/`chime` SFX.

## 4. Bilingual Typography & Thai Wrapping Rules
- Bundled fonts in `assets/fonts/`: `Kanit-Bold.ttf` (headlines, prices, subtitles) and `Kanit-Regular.ttf` (descriptions, reviews).
- Keep on-screen Thai subtitle chunks short (**12–24 characters per line, max 2 lines**) so mobile viewers read them in under 1 second.
- Highlight 1–2 power words per subtitle chunk (e.g. `ลด 66%`, `ส่งฟรี`, `ใช้ง่ายมาก`, `ปลอดภัย`) using the theme's highlight color.
