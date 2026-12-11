# Google Flow (`Veo 3.1`) Photorealistic Gadget Review Prompt Guide

This guide guarantees that AI-generated B-roll clips look **100% indistinguishable from a real commercial tech review studio**, while keeping product geometry, logos, and buttons faithful to the user's real product photos.

---

## Core Rule: The 60/40 Realism Split

1. **Use Google Flow (`Veo 3.1`) for Motion, Lighting & Human Context (60%):**
   - Studio Hero Slider / Orbit shots with dramatic rim lighting
   - Top-Down Unboxing on a wooden/marble tabletop
   - Contextual Lifestyle Hands-on shots (hand pressing button, placing product on desk/kitchen counter, natural ambient environment)
   - **ALWAYS anchor Flow shots to the user's real product photo** using **Frames to Video (Start Frame)** or **Ingredients to Video**. Never generate the product from text alone.
2. **Use HyperFrames (`hf_render.py`) + Real Product Photos for Precision Details (40%):**
   - Button/port callout pointers (`callout_pointer.html`)
   - Side-by-side color variants or competitor comparison cards (`spec_compare_cards.html`)
   - Spec sheets, prices, warranty badges (`pill_badge_overlay.html`)
   - Why? AI video models blur tiny text, invent extra buttons, or warp ports. HyperFrames renders razor-sharp Thai typography over the real HD photo and cuts Flow credit cost in half.

---

## Multi-Angle Camera Variety Checklist

Never generate two consecutive shots with the same angle or zoom direction! Alternate across the review:

| Shot Role | Recommended Camera Move | Environment Zone | Reference Photo |
|---|---|---|---|
| **Shot 1 — Hook Hero** | `hero_pull_out` or `orbit_arc` | `hero_studio` (Dark + Rim Light) | Clean front 3/4 photo |
| **Shot 2 — Unbox** | `topdown_unbox` | `unbox_topdown` (Warm wood/stone) | Box or product top-view photo |
| **Shot 3 — Design Macro** | `macro_dolly_in` | `hero_studio` (Dramatic lighting) | Close-up texture / button photo |
| **Shot 4 — Real-World Use** | `ots_hands_on` | `lifestyle_hands` (Matched to category!) | Product in-use or angle photo |
| **Shot 5 — Low-Angle Showcase** | `low_angle_tilt` | `lifestyle_hands` or `hero_studio` | Alternate angle / second color |

---

## Mandatory Prompt Structure

```text
[Camera Move & Lens] of the exact [Product Name] from the reference image,
[Exact Action / Human Hand Interaction if any],
placed on [Environment Zone from environment_packs.json],
[Lighting: key light + rim accent color + natural shadows],
photorealistic commercial tech review footage, sharp focus on product, natural 24mm/50mm cinema lens bokeh,
[aspect_ratio: widescreen 16:9 OR vertical 9:16], no text, no subtitles, no watermark, no extra invented logos, clean framing
```

### Credit-Saving Reminder to Include in Every `google_flow_prompts.md`
- Open `https://labs.google/fx/tools/flow`
- Model: **`Veo 3.1 - Lite`** (or `Veo 3.1 - Fast`)
- Mode: **Frames to Video** (upload the specified product photo as Start Frame)
- Aspect Ratio: Match project (`16:9 Landscape` or `9:16 Portrait`)
- Output Count: Set to **`x1`** (saves credits; only bump to `x2` if retrying a tricky hand shot)
