---
name: yt-viral
description: Find what is actually working in the user's niche on YouTube (Long-form & Shorts) and rank videos by how far each video beat its own channel's median (outlier multiple), identify the title hook formula, and hand off winning concepts to Antigravity video production skills. Use for "what's working right now", "find viral videos in my niche", "why did this blow up", competitor research, swipe file, or Thai queries like "หาคลิปไวรัล", "วิเคราะห์ช่องคู่แข่ง YouTube", "ช่วงนี้อะไรกำลังมา".
---

# yt-viral

Raw view counts rank channel size, not ideas. This skill ranks videos by their **multiple over each channel's own median views**, which isolates which specific video concepts actually broke out.

## Prerequisites & Resources

- Outlier ranking script: `scripts/swipe.py` (Python 3 standard library only; use `python` on Windows or `python3`).
- 21 Hook Formulas reference: `references/hooks.json` (adapted from `Jakeschincariol/youtube-agent-skill`).
- Optional creator profile: check `C:\Users\wiroa\.gemini\config\shared\channel_voice.md` first, then `references/voice.md`. If neither is filled in, proceed normally without blocking—just tailor recommendations to the user's prompt.

## Step 1: Collect the Input

You need **at least 4 videos per channel** (otherwise a median is meaningless, and `scripts/swipe.py` will skip that channel and warn you).

> **Important (Long-form vs. Shorts):** Always separate `/videos` (Long-form) and `/shorts` into different runs/files. Shorts and Long-form have completely different view medians; mixing them skews the outlier multiple.

Choose whichever collection method fits best:
1. **Fastest (`yt-dlp`):** Pull public video listings directly from channel `/videos` or `/shorts` tabs:
   ```powershell
   yt-dlp --flat-playlist --playlist-end 50 -J "https://www.youtube.com/@ChannelHandle/videos" | Out-File -Encoding utf8 channel1.json
   ```
   *(You can pass one or multiple `yt-dlp` JSON files directly into `scripts/swipe.py`.)*
2. **Manual / Custom JSON:** Save a JSON array in this format:
   ```json
   [
     {"channel": "Channel Name", "title": "Video Title", "views": 412000, "url": "https://...", "duration": 613}
   ]
   ```

**Strict collection rule:** Read public listings only. Never use a logged-in session, cookies, or the user's account credentials.

## Step 2: Run the Outlier Ranker

Run from the skill folder (or pass the full path to `scripts/swipe.py`):
```powershell
python "C:\Users\wiroa\.gemini\config\skills\yt-viral\scripts\swipe.py" channel1.json channel2.json --min 2.0 --top 10
```
- Adjust `--min` if needed (e.g., `--min 1.5` for a smaller sample or `--min 3.0` for extreme outliers).
- Clean up temporary raw JSON files only if the user asks; otherwise keep the swipe dataset reusable in a scratch folder.

## Step 3: Read Output & Classify Formulas (Thai + English Support)

- The **multiple** is the primary signal. Always present the video's views alongside its channel median and multiple (e.g., `4.5x`).
- **Important caveat (MUST state to the user):** The formula label is a judgement about the **TITLE** matched against the 21 formulas in `references/hooks.json`—it is not a definitive claim about why the video succeeded (thumbnail, topic timing, and retention also drive views).
- **Thai / Non-English Titles Rule:** The regex matcher inside `scripts/swipe.py` is English-only and will label Thai titles as `unclassified`. Whenever a top video is in Thai (or marked `unclassified`):
  1. Read `references/hooks.json` directly.
  2. Semantically classify the title into the closest matching formula(s) from the 21 formulas based on `shape` and `example`.
  3. Briefly explain why the title fits that formula.

## Step 4: Present the Analysis + Production Skill Handoff

Respond in the same language the user used (Thai if prompted in Thai). Include:

1. **Top 5 Outliers:** For each video, list:
   - Rank, Channel Name, Video Title (with URL if available)
   - Views vs. Channel Median and **Multiple** (e.g., `180,000 views | median 35,000 | 5.1x`)
   - **Title Formula** (from the 21 formulas in `references/hooks.json`, noting the title-only caveat)
2. **The ONE Structural Pattern:** Identify the single strongest structural thing these top outliers share (format, framing, specificity, curiosity gap, or stake).
3. **The Harder Line (Actionable This Week):** Read `channel_voice.md` / `references/voice.md` if filled in. Pick **1–2 concepts** from the top 5 that the user can actually make this week, and draft a concrete adapted title idea (+ suggest running `yt-package` to pair & lint Title + Thumbnail before publishing).
4. **Recommended Production Skill Handoff (ต่อยอดสร้างคลิปทันที):** For each actionable concept, recommend the best-matching installed Antigravity video production skill so the user can jump straight into production:
   - **Documentary / News / Scandal / Mystery (16:9):** `paul-kimmy-netflix-doc`
   - **Epic AI/Tech Wars / Blockbuster Trailer (9:16):** `ww-marvel-epic`
   - **Tech Comparison / Chip / AI Architecture Breakdown (9:16):** `tech-neon-breakdown-reel`
   - **3D Internal Physics / Electronic Cutaway (9:16):** `3d-tech-explainer-reel`
   - **Everyday Object / Mechanical Cutaway Diagram (9:16):** `cutaway-lab-reel`
   - **Thai Province / Geography / Local History Story (9:16):** `thai-geo-story-reel`
   - **Gadget / Product Review (16:9 or 9:16):** `gadget-review-studio`
   - **Shopee Affiliate Product Ad (9:16):** `shopee-affiliate-video`
   - **GitHub Repo / Tool / Skill Tutorial (9:16):** `github-skill-tutorial-video`
5. **Copy-Ready Swipe File Block:** End with a clean Markdown block the user can copy straight into Notion/Notes.

## The Gate

Nothing here publishes anything to YouTube. This skill researches and drafts; the user decides and publishes.

End every run with this closing question (matching the conversation language):
- **Thai:** พร้อมเอาไอเดียนี้ไปลุยต่อเลยไหม (หรือจะส่งต่อไปสร้างคลิปด้วยสกิลที่แนะนำ / เช็กคู่ชื่อคลิป+ปกด้วย `yt-package`) หรืออยากปรับมุมไหนเพิ่มครับ?
- **English:** Ship it, hand off to a production skill / `yt-package`, or change it?
