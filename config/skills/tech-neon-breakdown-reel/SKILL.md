---
name: tech-neon-breakdown-reel
description: Create 9:16 vertical Dark-Neon Tech Architecture Breakdown Reels (1080x1920, 30fps, 60-120s)
  explaining and comparing technology concepts, chips, protocols, AI systems, or software architectures
  from a short Thai or English topic (e.g., CPU vs GPU vs TPU vs NPU vs DPU, RAM vs SSD vs Cache vs VRAM,
  Wi-Fi vs 5G vs Bluetooth vs NFC, HTTP vs WebSocket vs gRPC). Features a crisp obsidian-navy grid canvas,
  color-coded glowing neon hardware/architecture diagrams, live animated data-flow & parallel bus simulations,
  dynamic top keyword-highlighted headline pills, bottom glowing chapter navigation pills (①..⑦), real
  technical spec footnotes, and Voice-First natural 1.0x Gemini 2.5 Flash TTS narration.
---

# Tech Neon Breakdown Reel (`tech-neon-breakdown-reel`)

Turn any technology topic — hardware chips, memory hierarchy, wireless protocols, cloud/networking, or AI architecture — into a crisp, authoritative **9:16 vertical animated Dark-Neon Tech Breakdown Reel (`1080×1920`, `30 fps`, `60–120s`)** for `@yourhandle`.

## Signature Dark-Neon Visual System
- **Canvas:** `1080×1920`, `30 fps`, rendered deterministically via HyperFrames (`tmp/project/index.html` using crisp Canvas2D + `IBM Plex Sans Thai` & `JetBrains Mono`).
- **Background:** Deep obsidian-navy `#070B14` with subtle `48px` architectural tech grid (`rgba(148,163,184,0.048)`) and an ambient radial glow that smoothly shifts to match the active chapter's signature neon color.
- **Color-Coded Tech Entity System:** Assign every core tech entity/concept its own distinct neon accent color that stays locked across icons, diagrams, inline headline keywords, and bottom chapter pills:
  - Cyan `#38BDF8` | Emerald `#22C55E` | Violet `#A78BFA` | Teal `#2DD4BF` | Magenta `#EC4899` | Amber `#F59E0B`
- **4-Zone Vertical Layout (Zero Overlap):**
  1. **Top Watermark (`y: 56px`):** Clean `@yourhandle` badge on top-left (never raw `00:00` timestamps).
  2. **Dynamic Top Headline Pill (`y: 164–256px`):** Dark translucent pill (`rgba(13,20,36,0.86)`) with bold Thai phrase synced to the active chapter and inline glowing color-coded keywords (e.g., `Cache`, `RAM`, `VRAM`, `SSD`, `CPU`, `GPU`, `AI`).
  3. **Hero Animated Architecture Stage (`y: 310–1560px`):** Custom vector/Canvas2D hardware & data-flow diagrams with neon outer glow (`shadowBlur`), IC pins, pulsing memory/compute grids, parallel bus highways, latency/bandwidth comparison bars, hierarchy pyramids, and stacked summary cards.
  4. **Bottom Chapter Pill Bar + Spec Footnote (`y: 1656–1840px`):**
     - Horizontal row of rounded chapter pills (`①ภาพรวม` `②...` `③...` `④...` `⑤...` `⑥เทียบ` `⑦สรุป`), with the active pill glowing in that chapter's exact neon accent color.
     - Muted grey real technical specs & citations underneath (`#64748B`, `22px`) for instant engineering credibility.

## Autonomous 7-Chapter Storytelling Blueprint
Given a short technology topic, autonomously verify accurate modern specs and write a tight, engaging 7-chapter script (~140–220 Thai words or equivalent English):
1. **Ch 1 — Overview Grid (`①ภาพรวม`):** Show all 3–5 glowing tech modules together with 1-line everyday roles and pose the core hook question (*"ต่างกันยังไง และทำไมต้องมีครบทุกตัว?"*).
2. **Ch 2–5 — Deep-Dive Animated Mechanism per Entity (`②..⑤`):** Dedicate one chapter per technology, always visualizing *how it actually works inside* (e.g., L1/L2/L3 core proximity, parallel CUDA/GDDR bus lanes, volatile power-off wipe, non-volatile NAND storage, systolic matrix pulse, packet routing) paired with 1–2 concrete real-world numbers.
3. **Ch 6 — Comparative Architecture / Hierarchy (`⑥เทียบ`):** Visual comparison pyramid, latency/bandwidth bars, or "Where does each live?" device map (PC / AI PC / Smartphone / Data Center).
4. **Ch 7 — Stacked Role Summary (`⑦สรุป`):** Clean vertical stack of color-coded glowing cards summarizing each technology's exact role in 1 punchy line.

## Mandatory Voice-First Audio Pipeline (Natural 1.0x Only)
1. **Gemini 2.5 Flash TTS Only:** Synthesize narration exclusively via `gemini-2.5-flash-preview-tts` using its default temperature (never set low `temperature` on Gemini TTS, which causes audio-EOS hangs; never use Kokoro or macOS `say`).
2. **One Single-Pass Voice & Native Thai Clarity:** Prefer **one single continuous TTS call** for the whole 7-chapter script (joined by blank lines, then aligned to exact chapter timestamps) so pitch, timbre, and tone stay 100% identical from start to finish. Write natural spoken Thai that Thai tech creators actually say (e.g., `ห้าจี` instead of `ไฟว์จี`, `เอ็น เอฟ ซี` with clear spacing, avoid awkward phonetic clusters like `แอลอีออดิโอ` or `แอ็กเซสพอยต์`) and explicitly instruct native Central Thai pronunciation (`ผู้บรรยายชาวไทยเจ้าของภาษา ชัดถ้อยชัดคำ`).
3. **Zero Speed-Up (`atempo > 1.0` Forbidden):** Keep voiceover at natural `1.0x` speed. Measure exact chapter timestamps, write `timeline.json` and `<script id="timing-data" type="application/json">{"durations":[...]}</script>`, and render HyperFrames AFTER voice timing is locked.
4. **Audio Mastering:** Mix the `1.0x` voiceover with a minimal dark-tech ambient synth bed (looped to full duration) + crisp subtle UI ping SFX at chapter transitions, mastered to `-15 LUFS` (`48 kHz stereo AAC`).
5. **Clean Captions:** Never include raw filenames (`.mp4`) or `#reel` / `#reels` / `#tiktok` hashtags in captions.

## Workflow & Verification
Read `references/visual-system.md` for exact color tokens, Canvas2D primitives, HyperFrames `window.__timelines` registration, and Voice-First timing assembly.
1. Draft the 7-chapter script + verified technical specs.
2. Synthesize all 7 voiceover WAVs at `1.0x` via Gemini 2.5 Flash TTS, measure exact durations with `ffprobe`, and write `tmp/audio/timeline.json` + `tmp/audio/voiceover_full.wav`.
3. Synthesize minimal dark-tech BGM + chapter transition pings (`tmp/audio/bgm.wav`) and master `tmp/audio/final_mix.wav` (`-15 LUFS`).
4. Build `tmp/project/index.html` registering `window.__timelines[id]` and `window.__hfSeek`, verify `0 error(s)` with `npx hyperframes lint`, render `1080×1920 @ 30fps`, mux audio, extract a multi-frame `storyboard.jpg`, and visually verify zero text clipping/overlap before delivery.

Use the watermark the user specifies in the request, or their own `VIDEO_HANDLE` setting when available. Apply that value to the watermark layer in the generated composition. Leave the watermark blank if the user supplies no value or requests a video without a watermark. `@yourhandle` is an example placeholder.

## Example prompt

Wi-Fi vs 5G vs Bluetooth vs NFC ต่างกันยังไง
