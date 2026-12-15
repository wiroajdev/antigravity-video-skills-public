---
name: tt-viral
description: Find outlier viral TikTok videos in the user's niche by ranking videos against each creator's own channel median views, analyzing Save/Share rates (and flagging possible boosted/Spark Ads), breaking down the 3-second hook (with faster-whisper transcription fallback via video-pro-toolkit), and handing off winning concepts to Antigravity video production skills. Use for "what's working on TikTok", "TikTok competitor research", "find viral TikToks", "TikTok swipe file", or Thai queries like "หาคลิปไวรัล TikTok", "วิเคราะห์ช่องคู่แข่ง TikTok", "แกะฮุค TikTok", "ช่วงนี้ TikTok อะไรกำลังมา".
---

# tt-viral

On TikTok, raw view counts are noisy and captions rarely explain why a video worked. This skill works in **two stages**:
1. **Stage 1 (Quantitative Filter):** Rank recent public videos by **multiple over each channel's own median views**, alongside **Save Rate**, **Share Rate**, and upload recency (to separate organic, replicable outliers from pinned old videos or Spark Ads).
2. **Stage 2 (3-Second Hook Breakdown):** Inspect the **Top 5 outliers** to extract what actually stopped the scroll in the first 3 seconds (on-screen text hook, spoken hook, visual pattern, and pacing) using `references/tt-hooks.json`—and if auto-subtitles are unavailable, use **`faster-whisper` (`video-pro-toolkit/scripts/whisper_sync.py`)** after user approval to transcribe the opening lines automatically.

## Prerequisites & Resources

- Outlier & engagement ranker: `scripts/tt_swipe.py` (Python 3 standard library only; use `python` on Windows or `python3`).
- Short-form hook library: `references/tt-hooks.json` (15 TikTok hook formulas with Thai & English patterns).
- Speech transcription engine (Stage 2 fallback): `C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\whisper_sync.py` (`faster-whisper`).
- Optional creator profile: check `C:\Users\wiroa\.gemini\config\shared\channel_voice.md` first, then `references/voice.md`. If neither is filled in, proceed normally without blocking.

## Stage 1: Collect Metadata & Rank Outliers

You need **at least 10 recent videos per channel** (recommended: 20–30 videos, because TikTok views fluctuate far more than YouTube).

### Step 1.1: Collect public metadata
Choose whichever method fits best:
1. **Fastest (`yt-dlp`, keep updated with `yt-dlp -U`):**
   Pull public profile metadata with a gentle rate limit to avoid TikTok throttling:
   ```powershell
   yt-dlp --flat-playlist --playlist-end 30 --sleep-requests 2 -J "https://www.tiktok.com/@ChannelHandle" | Out-File -Encoding utf8 tt_channel1.json
   ```
   *(Note: `yt-dlp` skips TikTok Photo Mode `/photo/` slideshows. Public listings only—never use cookies or logged-in credentials.)*
2. **Manual / Exported JSON:** Pass a JSON array or line-delimited JSON containing `channel`, `caption` (or `title`), `views`, and optional `likes`, `comments`, `shares`, `saves`, `duration`, `upload_date`, `url`.

### Step 1.2: Run `scripts/tt_swipe.py`
```powershell
python "C:\Users\wiroa\.gemini\config\skills\tt-viral\scripts\tt_swipe.py" tt_channel1.json tt_channel2.json --min 3.0 --top 10
```
Useful flags:
- `--min 3.0`: Minimum multiple over channel median (default `3.0`; lower to `2.0` for small samples or raise to `5.0` for mega-outliers).
- `--max-days 180`: Exclude old/pinned videos older than 180 days from ranking (optional).
- `--sort multiple|save|share|views`: Sort top outliers by multiple (default), save rate, share rate, or raw views.
- `--min-videos 10`: Minimum valid videos required per channel (default `10`).

### Step 1.3: Interpret the Quantitative Signals
- **Multiple over median** is the primary signal.
- **High Save Rate (`>= 1.0%`)** signals high-utility, educational, or reference content (most replicable).
- **High Share Rate (`>= 0.5%`)** signals relatable, emotional, or "send this to a friend" content.
- **`[CHECK: LOW ENG / AD?]` flag:** Heuristic warning that the video might have been boosted (Spark Ads / Promote). Always tell the user to verify before copying the concept.
- **`[OLD: YYYY-MM-DD]` flag:** Often a pinned video from months/years ago. Note its date clearly.

## Stage 2: Deep-Dive into the 3-Second Hook (Top 5 Only)

Captions on TikTok are often just `#fyp` hashtags. Do **not** rely on captions alone if you can inspect the actual opening:

1. **Check auto-captions / subtitles first (lightweight):**
   For each Top 5 URL, try pulling available subtitles without downloading the full video:
   ```powershell
   yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "th,en" --output "tmp_sub_%(id)s" "<VIDEO_URL>"
   ```
2. **If subtitles are unavailable (very common with Thai CapCut burned-in captions):**
   Ask the user whether they want to:
   - **(a) Auto-transcribe with `faster-whisper` (Recommended):** Download the Top 5 short clips to a temporary scratch folder (`yt-dlp -f "best[ext=mp4]/mp4"`), extract the first 10 seconds of audio (`ffmpeg -t 10`), and run **`video-pro-toolkit`'s `whisper_sync.py`** to get the exact spoken 3–5 second hook (plus optional frame capture at `0.5s` / `1.5s` to read burned-in on-screen text):
     ```powershell
     python "C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\scripts\whisper_sync.py" "<audio_or_mp4>" --lang th --model small --out-dir "<scratch_dir>"
     ```
   - **(b) Paste manually:** The user pastes the opening sentence + on-screen text of the Top 5 videos for analysis.
   - If only caption/metadata is available, explicitly state: *"Analysis below is based on caption + engagement metrics only; verify the first 3 seconds visually before filming."*
3. **Classify against `references/tt-hooks.json`:**
   - Read `references/tt-hooks.json` and semantically match each Top 5 video's **3-second hook** (or caption if video text is unavailable) to the closest of the 15 short-form hook formulas.
   - Always include the caveat that hook classification explains **scroll-stopping structure**, not the entire reason a video went viral (topic timing, audio/sound, retention, and visuals all contribute).

## Step 3: Output Format + Production Skill Handoff

Respond in the same language the user used (Thai if prompted in Thai). Include:

1. **Top 5 TikTok Outliers:** For each video, list:
   - Rank, `@handle`, Upload Date, Duration (sec), URL
   - Views vs. Channel Median + **Multiple** (e.g., `240,000 views | median 18,000 | 13.3x`)
   - Engagement Snapshot: Like %, Comment %, Share %, Save % + any flags (`[HIGH SAVE]`, `[HIGH SHARE]`, `[CHECK: LOW ENG / AD?]`, `[OLD]`)
   - **Hook Formula** (from `references/tt-hooks.json`) + 3-second breakdown (spoken hook + on-screen text, or caption note)
2. **The ONE Structural Pattern:** The single clearest pattern connecting these outliers (duration sweet spot, framing, tension, utility, or visual opening).
3. **Actionable This Week (Ready-to-Produce Blueprint):** Read `channel_voice.md` / `references/voice.md` (if filled in). Pick **1–2 concepts** the user can produce **this week** in vertical 9:16 format, and write a mini-blueprint for each:
   - **On-screen Text Hook (พาดหัวกลางจอ 3 วิแรก)**
   - **Spoken Opening Line (ประโยคพูดเปิดคลิป 3 วิแรก)**
   - **Body & Payoff Outline (โครงเรื่อง 30–60 วิ)**
4. **Recommended Production Skill Handoff (ต่อยอดสร้างคลิปทันที):** For each concept, recommend the best-matching installed Antigravity video production skill so the user can move straight from research to finished 9:16 MP4:
   - **Tech Comparison / Chip / AI Architecture Breakdown (9:16):** `tech-neon-breakdown-reel`
   - **3D Internal Physics / Electronic Cutaway (9:16):** `3d-tech-explainer-reel`
   - **Everyday Object / Mechanical Cutaway Diagram (9:16):** `cutaway-lab-reel`
   - **Epic AI/Tech Wars / Blockbuster Trailer (9:16):** `ww-marvel-epic`
   - **Thai Province / Geography / Local History Story (9:16):** `thai-geo-story-reel`
   - **GitHub Repo / Tool / Skill Tutorial (9:16):** `github-skill-tutorial-video`
   - **Gadget / Product Review (9:16):** `gadget-review-studio`
   - **Shopee Affiliate Product Ad (9:16):** `shopee-affiliate-video`
   - **Deep-Dive Documentary / Scandal (16:9):** `paul-kimmy-netflix-doc`
5. **Copy-Ready Swipe File Block:** Clean Markdown summary ready to paste into Notion/Notes.

## The Gate

Nothing here posts anything to TikTok. This skill researches and drafts; the user decides, produces, and posts.

End every run with this closing question:
- **Thai:** พร้อมเอาโครงฮุคนี้ไปส่งต่อสร้างคลิปด้วยสกิลที่แนะนำเลยไหม หรืออยากเจาะลึก/ปรับมุมไหนเพิ่มครับ?
- **English:** Ready to hand off this hook blueprint to a production skill, or want to tweak the angle?
