# Engine Guide — `shopee-affiliate-video`

## 1. `scripts/shopee_engine.py`
1080p @ 30fps BGR (`cv2`) + PIL RGBA motion-graphics renderer designed for product photography.

### Core Config Variables (Edit per video or copy to `render_ad.py`)
- `ASPECT`: `"9:16"` (`1080x1920`, default) or `"16:9"` (`1920x1080`).
- `THEME_NAME`: `"flash_sale"` | `"tech_gadget"` | `"beauty_skincare"` | `"home_lifestyle"` | `"viral_review"` | `"health_care"`.
- `DUR`: Total duration in seconds (match `vo.mp3` duration + `0.4s` tail).
- `BG_IMAGE_PATH`: Optional custom background image (`None` uses the theme's clean studio gradient + soft radial spotlight).
- `HOOK_VIDEO_PATH`: Optional path to a 3–8s Google Flow intro clip (`.mp4`) for Hybrid Workflow (`None` disables). Automatically center-crops/fills `9:16` (or `16:9`) and overlays Thai subtitles cleanly on top.
- `HOOK_VIDEO_DUR`: Seconds to play the hook clip (`5.0` default; `None` uses the clip's full duration).
- `HOOK_XFADE`: Smooth eased crossfade duration in seconds (`0.45` default) transitioning from the hook video into the real product cards.
- `CARDS`: List of product photo cards placed in world space `(WW=3000, WH=3600)` via `make_product_card(path, ww, label=...)`.
- `K`: Camera keyframes `(t, cx, cy, zoom, rot)` — smooth cubic-eased pan/zoom between product photos.
- `PINS`: Feature callout pins anchored directly to product cards via `card_anchor(card, u, v)` (`u, v` in `[-0.5, +0.5]`):
  - `(t_start, t_end, world_xy, offset_xy, label_text)`
- `CAPTIONS`: Synced highlight subtitles inside Safe Zone:
  - `(t_start, t_end, text, highlight_word_or_None)`
- `SOCIAL_PROOF`: Star rating & sold-count pill:
  - `(t_start, t_end, rating_str, sold_str)` e.g. `(18.0, 24.0, "4.9", "ขายแล้ว 12.4พัน ชิ้น")`
- `REVIEWS`: Customer review chat bubbles:
  - `(t_start, t_end, author, quote, y_slot)` (`y_slot` = 0 or 1 for stacked bubbles)
- `PRICE_BADGE`: Animated strike-through price drop card:
  - `{"t_start": 23.0, "t_end": 30.0, "orig": "฿590", "promo": "฿199", "discount": "-66%", "tag": "ส่งฟรี + โค้ดลดเพิ่ม"}`
- `CTA_OVERLAY`: Bottom-left Safe Zone orange-cart pointer:
  - `{"t_start": 24.0, "t_end": 30.0, "text": "พิกัดของแท้ กดตะกร้าส้มซ้ายล่าง!", "sub": "โปรจำนวนจำกัด"}`
- `COVER_CONFIG`: Dictionary for generating the `9:16` cover PNG (`headline`, `subheadline`, `badge`, `price`, `hero_card_idx`).

### CLI Modes
```powershell
# 1. Render Contact Sheet QC (stills_grid.jpg + stills.mp4)
python shopee_engine.py stills 1.0,6.0,12.0,18.0,24.0,28.0

# 2. Render 9:16 Cover Image
python shopee_engine.py cover cover_9x16.png

# 3. Render Full Video (frame range or full)
python shopee_engine.py full 0 900 raw_video.mp4
```

## 2. `scripts/tts_gen.py` (Optional Auto-TTS)
Generates free Thai or English voiceover via `edge-tts`:
```powershell
python tts_gen.py --text-file script.txt --voice th-female --rate "+6%" --out vo.mp3
```
Voices: `th-female` (`th-TH-PremwadeeNeural`), `th-male` (`th-TH-NiwatNeural`), `en-female` (`en-US-JennyNeural`), `en-male` (`en-US-GuyNeural`), or any full Edge TTS voice name.

## 3. `scripts/align_timing.py`
Aligns Thai/English sentence list to voiceover audio using `ffmpeg silencedetect` + Thai character-cluster / English syllable weighting:
```powershell
python align_timing.py vo.mp3 "ประโยค 1|ประโยค 2|ประโยค 3"
```

## 4. `scripts/ad_sound_bed.py`
Synthesizes 48 kHz WAV commercial SFX + optional clean pulse bed from `cues.json`:
```json
{
  "duration": 30.0,
  "mood": "bright",
  "pop": [0.2, 9.5, 14.2],
  "whoosh": [3.0, 23.0],
  "ding": [10.0, 14.8],
  "chat": [19.2, 21.0],
  "cash": [23.4],
  "chime": [25.0],
  "riser": [[22.0, 23.2]]
}
```
Moods: `"bright"` (flash_sale/viral_review), `"sleek"` (tech_gadget), `"soft"` (beauty_skincare/home_lifestyle), `"calm"` (health_care), or `"none"` (SFX only, e.g., when using custom BGM).

## 5. `scripts/mix_and_mux.py`
Windows-native Python wrapper around `ffmpeg`:
```powershell
python mix_and_mux.py raw_video.mp4 vo.mp3 bed.wav final_shopee_1080p.mp4
# With optional custom background music:
python mix_and_mux.py raw_video.mp4 vo.mp3 bed.wav final_shopee_1080p.mp4 --bgm bgm.mp3 --bgm-db -18
```
Sidechain-ducks bed/BGM under voiceover, normalizes final audio to `-14 LUFS`, and encodes H.264 `yuv420p` (`CRF 22`, `-movflags +faststart`).
