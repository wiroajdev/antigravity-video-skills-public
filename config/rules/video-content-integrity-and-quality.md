# Global Rule: Video Content Integrity, Fact-First & Visual Quality Gates

Applies to all video scripts, storyboards, overlays, and renders across all workspaces and video skills.

## 1. Fact-First, Real-World Usage Verification & Zero Overclaim (Anti-Drama Standard)
- **Verify Real-World Practitioner Usage (Not Just Tool Existence):** Never hallucinate or invent tool-to-role pairings. Before claiming any tool is used for a specific role or business step (e.g., Role 1–4 in a One-Person Company workflow), verify that **real practitioners actually use that tool for that exact task in production today** — not merely that the tool exists.
- **Verify Every API & Automation Boundary:** Clearly distinguish:
  - **True Automated Execution (API / Agent / Script):** e.g., AI Agent (`Antigravity`, `Claude Code`), `n8n` / `Make`, `FFmpeg`, `Gemini TTS`, `Google Flow`.
  - **Human-Assisted / Semi-Automated Tools:** e.g., `CapCut` (no public headless editing API), TikTok/Shopee comment drafting & analytics review (platform API restrictions).
- **Inclusive Framing:** When naming commercial tools, frame them as examples (*"ตัวอย่างเครื่องมือ เช่น..."*) rather than implying only one vendor exists.
- **Transparent Simulations & Plain Thai:** Explicitly label hypothetical business numbers as simulations (*"โมเดลการเงินจำลอง"*) — never imply real personal earnings. Avoid unfamiliar corporate/marketing jargon (`ลีดใหม่`, `On-the-Job Training`); use clear, everyday Thai.

## 2. Short-Form Audio/Visual Clarity (Rule of 3 & Anti-Presentation)
- **Rule of 3 for Spoken Numbers:** In TikTok/Reels/Shorts voiceovers, speak at most **3 milestone numbers per scene** so viewers never feel like they are in a math class; place detailed line-item breakdowns visually on screen for viewers who want to pause and inspect.
- **Anti-Presentation Rule:** Never produce static text-boxes-on-flat-grid slides. Keep ~70% full-bleed realistic video/imagery + ~20% floating transparent overlays + ~10% brief (3–5s) full-screen diagrams.

## 3. Visual Asset Quality Gates
- **CC0 Pre-Review Gate:** Before using fetched CC0/BY stock images, present a **9:16-cropped visual contact sheet** for user approval; reject dated, low-res, or poorly cropped images.
- **Avoid Reverse Ping-Pong Loops:** Minimize or avoid forward-reverse ping-pong looping on short AI clips. Prefer **2 distinct forward-playing camera shots (Shot A → Shot B)** per 15–20s scene (with gentle slow-mo if needed) to preserve broadcast quality.
- **Clean PiP Placement:** Never place Picture-in-Picture reference cards over a subject's face or top/bottom text; position PiP in open negative space with clean margins.

## 4. TikTok Publishing, Cover 3:4 Safe Zone & Source Framing Standards
- **No Pinned Comments on TikTok:** TikTok no longer supports pinning comments. NEVER suggest a "Pinned Comment" (ปักหมุดคอมเมนต์) block in TikTok posting packs; place engagement/discussion questions directly at the end of the caption instead.
- **TikTok 9:16 Cover 3:4 Profile Grid Safe Zone:** TikTok crops `1080×1920` (9:16) covers to a centered `1080×1440` (3:4) thumbnail on the profile grid (trimming ~240px from top and ~240px from bottom). Keep ALL cover headlines, wordmarks, logos, and bottom cards strictly inside `y = 255px .. 1665px` so nothing is clipped on the profile grid.
- **16:9 Source Footage in 9:16 Reels:** Never crop a wide 16:9 UI/demo screen into a narrow vertical sliver that loses context. Use full-width 16:9 frames (paired with an editorial card or a 2-shot 16:9 cause-and-effect stack), preserve continuous visual transformation arcs, cleanly crop out third-party YouTuber/host PiP boxes, and place a clearly legible, high-contrast source channel credit above the bottom player bar (`bottom >= 220px`).
- **Anti-Slow-Open (0:00–0:03 Retention Guardrail):** Never open short-form videos with slow hypothetical setups (e.g., *"ลองจินตนาการดูครับ..."*) or sequel-dependent intros (*"ต่อจากอีพี 1..."*). Land the core topic, visual payoff, or hook within the first **3 seconds**—while keeping the *hook style* diverse and matched to each video's genre.
- **Genre-Matched Storytelling Variety (Opt-In Playbook):** Never force a single template onto every video. During planning, consult `C:\Users\wiroa\.gemini\config\skills\video-pro-toolkit\references\storytelling_playbook.md` and propose the formula that best fits the video's genre (Tech Demo Play-by-Play, Business Tension, Warm Editorial Story, or Opt-In 1-Word Comment Trigger).

## 5. Anti-Ad-Blindness, 0–10s Real-Footage & FYP-First Rules (Lesson Learned — EP 2 108-View Post-Mortem)
- **Zero Ad-Blindness Openers (KILL):** NEVER open 0–5s with course-ad / pain-point-question templates (e.g., *"...เหนื่อย/หมดแรงแล้วใช่ไหมครับ? → ลดจาก 3 ชม. เหลือ 30 นาที!"*) or narrow niche filters (e.g., *"ทำคลิปปักตะกร้า..."*, *"สาย Dev..."*) that make mass FYP viewers assume it is a paid ad and swipe away within 1.5s. Frame business/AI/OPC videos as **authoritative news/documentary phenomena or real-world case studies**, never as sales/course pitches.
- **0–10s Real-Footage Rule (Mandatory):** The first **0–10 seconds** MUST use **100% real-world footage** (real news/documentary clips, real streets/products, or authentic live screen recordings) — **NEVER AI-generated human portraits or generic AI clips** in 0–10s. Across the full video, keep **70–80% real footage** and cap AI-generated visuals at **<= 20–30%** (only for abstract/futuristic concepts where real footage does not exist).
- **No "Cover-Only Rescue" on Dead FYP Posts:** On TikTok, 95–98% of views come from auto-playing 0:00–0:03 FYP frames, not the Cover Page. If a published clip stops at `< 500 views` with `< 2%` likes due to hook/ad-blindness, **move on immediately** (do not waste time tweaking only the cover). Either build the next higher-leverage video or remake the entire 0–10s hook + real footage as a fresh upload.
