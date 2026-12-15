---
name: yt-retention
description: Read a YouTube Studio audience-retention CSV export (optionally paired with an SRT/VTT transcript from Whisper) and pinpoint hook leaks, drop-off cliffs, and mid-video pacing slides, then recommend the single highest-impact fix. Use for "why do people stop watching", "my retention is bad", a pasted retention chart or CSV, "fix my pacing", or Thai queries like "วิเคราะห์กราฟคนดูหลุด", "วิเคราะห์ Retention YouTube", "ทำไมคนกดออก".
---

# yt-retention

The retention graph is the only honest feedback YouTube gives you. Almost nobody exports it.

```powershell
python "C:\Users\wiroa\.gemini\config\skills\yt-retention\scripts\retention.py" retention.csv --duration 600
python "C:\Users\wiroa\.gemini\config\skills\yt-retention\scripts\retention.py" retention.csv --duration 600 --transcript transcript.srt
```

**Getting the file:** YouTube Studio → Video → Analytics → Engagement → Audience retention chart → Download icon → **Audience retention (CSV)**.

*(Tip: If you need a `.srt` transcript for your video, generate one with `video-pro-toolkit/scripts/whisper_sync.py`.)*

## Three different problems

- **HOOK LEAK:** Percentage lost in the first 30 seconds. Under `25%` is healthy. Always fix this first—it is almost always the first 15 seconds of the script/hook, not the edit.
- **CLIFFS:** Single steep drops. A cliff is a specific moment: an un-signposted topic switch, a slow setup, or an off-topic tangent. With `--transcript`, the tool prints the exact line spoken at each cliff so the fix is immediately actionable.
- **SLIDE:** The steady bleed rate across the middle. A flat slide is a pacing issue—the fix is tighter cutting/visual pacing (A/B/C rhythm), not rewriting the core topic.

## What to hand back

Respond in the same language the user used (Thai if prompted in Thai):
1. Name the **single biggest leak** and **ONE concrete change** for the next video (not a list of 20 tweaks).
2. Only if the user asks, expand on the secondary cliffs/slides.
3. If the hook leak is healthy (`< 25%`) and the slide is flat, tell the user the video itself is working and the bottleneck is packaging—recommend running **`yt-package`** to test a new Title + Thumbnail pairing.

## The Gate

Nothing here publishes anything to YouTube. This skill analyzes and recommends; the user decides.

End every run with:
- **Thai:** พร้อมนำจุดแก้หลักนี้ไปใช้ในคลิปหน้าเลยไหม หรืออยากเจาะลึกช่วงกราฟจุดไหนเพิ่มครับ?
- **English:** Ship this fix in the next video, or dig deeper into another drop?
