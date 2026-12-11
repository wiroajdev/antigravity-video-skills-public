# Tech Neon Breakdown Visual System & Engine Reference

## 1. Canvas & Typography Constants
- Resolution: `1080 × 1920` (9:16 vertical), `30 fps`.
- Fonts: `IBM Plex Sans Thai` (400, 500, 600, 700) + `JetBrains Mono` (500, 700).
- Background: `#070B14` with `48px` grid (`rgba(148,163,184,0.048)`) and subtle center radial gradient (`0.11` alpha of active chapter accent color).
- Safe Margins: Horizontal `48px` (`x: 48..1032`), Top watermark `y: 56px`, Headline pill `y: 164..256px`, Stage `y: 310..1560px`, Bottom nav pills `y: 1656..1710px`, Technical footnote `y: 1736..1835px`.

## 2. Color-Coded Neon Entity Palette
| Role | Hex | Best Used For |
| --- | --- | --- |
| Primary Cyan | `#38BDF8` | CPU, Cache, Core Compute, Wi-Fi |
| Emerald Green | `#22C55E` | GPU, RAM, Memory Bandwidth, 5G |
| Electric Violet | `#A78BFA` | TPU, VRAM, AI/LLM, Neural Engines |
| Mint Teal | `#2DD4BF` | NPU, Hierarchy Comparison, Efficiency |
| Neon Magenta | `#EC4899` | DPU, Networking, Summary Stack |
| Warm Amber | `#F59E0B` | SSD, Storage, Intro Hook, Key Callouts |

## 3. Reusable Canvas2D Primitives
- **Glowing Hardware Card (`drawGlowRect`)**: `shadowColor = accent`, `shadowBlur = 16..22`, dark interior `#0B1220` or `rgba(15,23,42,0.88)`, `2.5–3.5px` neon border.
- **Glowing IC Chip (`drawChipIcon`)**: 4-sided metallic/tinted IC pins + glowing rounded square housing + inner die frame + animated internal pattern (concentric cache rings, bank strips, systolic/parallel matrix wave, NAND storage blocks).
- **Parallel Data Highway**: 6–12 horizontal/vertical faint neon tracks with animated bright data packets (`(globalT * speed + laneOffset) % 1`).
- **Dynamic Headline Keyword Highlighting**: Split headline string on tech acronyms (`/(Cache|VRAM|RAM|SSD|CPU|GPU|TPU|NPU|DPU|AI|5G|Wi-Fi)/g`), render matched tokens in their entity's signature neon color with `shadowBlur = 14`, and auto-fit font size (`42px -> 28px`) so text never overflows the pill.

## 4. Mandatory HyperFrames Timeline Registration
Always register both `window.__timelines[compositionId]` and `window.__hfSeek` so `npx hyperframes lint` passes with `0 error(s)` and rendering never stalls:

```js
const tl = {
  duration: () => META.totalDuration,
  seek: (t) => renderFrame(t),
  pause: () => {},
  play: () => {},
};
window.__timelines = window.__timelines || {};
window.__timelines['tech-neon-breakdown'] = tl;
window.__hfSeek = (t) => renderFrame(t);
window.addEventListener('hf-seek', (e) => {
  renderFrame(e?.detail?.time ?? e?.detail?.currentTime ?? 0);
});
```

## 5. Voice-First Timing Rule
- Never use `atempo > 1.0`.
- Place each natural `1.0x` Gemini TTS chapter WAV with `ffmpeg` `adelay` + `amix` + `apad=whole_dur=<totalDuration>`.
- Compute `sceneStart` / `sceneEnd` from real measured voice durations + `0.38s` gaps, save to `tmp/audio/timeline.json`, and inject `timeline.json` into `index.html`.
