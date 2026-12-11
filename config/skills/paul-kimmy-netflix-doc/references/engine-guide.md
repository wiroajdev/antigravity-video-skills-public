# Engine Guide (Paul Kimmy Netflix-Style Pipeline)

## `netflix_engine.py`
- **World Space & Aspect Ratio:** `WW x WH` (`5000 x 4100` by default) rendered at `30 fps` in BGR (`cv2`) with PIL RGBA overlays. Set `ASPECT = "16:9"` (`1920x1080`) or `ASPECT = "9:16"` (`1080x1920`).
- **Cross-Platform Font Resolver:** `resolve_font(role)` automatically checks `assets/fonts/` first, then macOS and Linux font directories for Thai-capable and Latin fonts (`sans_bold`, `sans_reg`, `serif_bold`, `mono_bold`). Drop custom `.ttf`/`.otf` files into `assets/fonts/` to override.
- **Data Blocks to Edit Per Video:**
  - `THEME`: choose `"crime"`, `"scandal"`, `"news"`, `"history"`, or `"scam"` (sets accent colors and background tint while preserving the unified Netflix Studio dark obsidian DNA).
  - `BG_STYLE`: choose `"scene"` (dark-graded color photo with depth blur — recommended for unique per-video looks), `"map"`, `"spotlight"`, or `"grid"`.
  - `BG_MAP_PATH`: path to the story-specific background image or map (`story_bg.jpg`).
  - `IMG`: dictionary of asset paths.
  - `K`: camera keyframes `(t, cx, cy, zoom, rot)` — use pairs (quick ease move + slow cinematic drift).
  - `LETTERBOX`: list of `(t_start, t_end)` intervals where `2.39:1` cinema bars smoothly close in.
  - `CHAPTERS`: list of `(t_start, dur, label, title)` for full-screen Netflix-style chapter cards.
  - `LOWER_THIRDS`: list of `(t_start, dur, name, subtitle)` for frosted-glass nameplates.
  - `CHATS`: list of `(world_x, world_y, t_start, sender, text, is_right)` for animated message bubbles.
  - `LINES`, `ELLS`, `HIGHLIGHTS`, `TAGS`, `STAMPS`: precision-anchored annotations using `card_anchor(cd, u, v)`, `make_doc_tracked()`, `text_highlight_world()`, and `text_circle_world()`.
- **CLI Modes:**
  - `python3 netflix_engine.py stills t1,t2,...` → writes `stills.mp4` (and `stills_grid.jpg` contact sheet!) for fast visual QC.
  - `python3 netflix_engine.py full START_FRAME END_FRAME out.mp4` → renders a frame range (parallelize across CPU cores).

## `cctv_engine.py`
- **Insert Range:** `T0, T1` (frame-aligned seconds).
- **Modes:** `stills t1,t2,...` for QC, `full out.mp4` for the full insert.
- Renders dark surveillance/forensic scenes with `● REC` indicator, running `HH:MM:SS:FF` timecode, horizontal scanlines, subtle chromatic aberration, and target-lock reticles.

## `hybrid_splice.py` (Google Flow Veo Integration)
- Cross-platform (Windows/macOS/Linux) compositor that merges Google Flow Veo clips (saved in `output/01_for_tools/`) into the master render from `netflix_engine.py`.
- Automatically scales/center-crops to `1920x1080` or `1080x1920`, normalizes to `30 fps`, applies the **Unified Netflix Dark-Cinema Color Grade** (obsidian shadows, subtle cool desaturation, vignette, and optional `2.39:1` letterbox bars), and splices single or batch clips via `--manifest inserts.json`.

## `tts_gen.py` (Optional Free Auto-TTS)
- Generates Thai (`th-male` Niwat, `th-female` Premwadee) or English (`en-male` Andrew, `en-female` Aria) documentary voiceovers locally via Microsoft `edge-tts` and probes exact duration via `ffprobe`.

## `sound_bed.py` & `mix_and_mux.py`
- `sound_bed.py` reads `cues.json` (`duration`, `boom`, `riser`, `whoosh`, `chat`, `type`, `thud`, `cctv`, `tension`) and synthesizes a 48 kHz WAV with zero external audio downloads.
- `mix_and_mux.py` (Windows-native Python replacement for `mix_and_mux.sh`) sidechain-ducks `bed.wav` (and optional `--bgm`) under voiceover, normalizes to `-14 LUFS`, and outputs H.264/AAC 1080p MP4 (`CRF 24`, `+faststart`).
