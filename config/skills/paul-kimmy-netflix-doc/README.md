# Netflix-Style Documentary Pipeline by Paul Kimmy

Skill สำหรับสร้างวิดีโอสไตล์ Netflix ความละเอียด **1080p (30 fps)** แบบ **Hybrid (Google Flow Veo/Imagen + โค้ด Python & FFmpeg)** ครบวงจร — ตั้งแต่คิดหัวข้อ, เขียนสคริปต์เสียงพากย์, เจนช็อตภาพยนตร์จาก Google Flow, เรนเดอร์กราฟิกสืบสวน, ไปจนถึงมิกซ์เสียงมาตรฐาน YouTube (`-14 LUFS`)

> **By YouTube Channel: Paul Kimmy** | License: MIT

---

## จุดเด่นของ Skill นี้
- **รองรับ 2 สัดส่วน:** `16:9` (YouTube แนวนอน `1920x1080` พร้อมแถบ Letterbox `2.39:1`) และ `9:16` (YouTube Shorts / Reels / TikTok `1080x1920`)
- **รองรับ 2 ภาษา (`TH` / `EN`):** เลือกภาษาของเสียงพากย์ และภาษาของข้อความบนภาพแยกกันได้ (ไทยล้วน, อังกฤษล้วน, หรือสองภาษา)
- **ฝังฟอนต์ไทย `Kanit` มาในตัว:** แสดงผลภาษาไทยคมชัด ไม่มีสี่เหลี่ยม (`□`)
- **5 หมวดหมู่หลัก (ภายใต้ลายเซ็น Netflix Studio เดียวกันทั้งหมด):**
  1. ข่าวเด่นล่าสุด (Recent News & Investigations)
  2. คดีอาชญากรรม / ปริศนา (True Crime & Mysteries)
  3. ธุรกิจฉาว / การเงิน (Corporate & Financial Scandals)
  4. สารคดีประวัติศาสตร์ (Historical Documentaries)
  5. กลโกงไซเบอร์ สแกมเมอร์ และมิจฉาชีพแฝงตัว (Scams, Cyber Frauds & Social Deception — คอลเซ็นเตอร์/AI Deepfake, โรแมนซ์สแกม, มูลนิธิ/หลอกทำบุญ, สายมู/ลัทธิหลอกโอน, แอปเงินกู้เถื่อน, ฐานทัพสแกมเมอร์ชายแดน)
- **Quality-First Hybrid Pipeline:** ใช้ Google Flow (Veo/Imagen) สร้างช็อตภาพยนตร์ Cold Open, B-roll และฉากจำลองเหตุการณ์ในทุกหมวดหมู่ แล้วเกรดสีและตัดต่อผสานกับเอนจินกราฟิกด้วย `hybrid_splice.py` ให้ได้มาตรฐานภาพยนตร์ Netflix เดียวกันทั้งช่อง
- **Cinema Sound Design ในตัว:** สังเคราะห์เสียง Sub-bass boom, Riser, Analog tension pad, Chat ping, และ CCTV static ด้วย Python (`sound_bed.py`) โดยไม่ต้องดาวน์โหลดเสียงจากภายนอก

---

## ตัวอย่างภาพจากเอนจิน

### 16:9 Landscape (4 Themes)
![16:9 Preview](assets/previews/preview_16x9.jpg)

### 9:16 Vertical (Shorts / Reels)
![9:16 Preview](assets/previews/preview_9x16.jpg)

---

## วิธีใช้งาน (สำหรับผู้ชม)

1. **ดาวน์โหลด Skill:** โหลดไฟล์ `.zip` จากหน้า **Releases** (หรือกด `Code -> Download ZIP`)
2. **อัปโหลดเข้า AI Agent:** นำไฟล์ `.zip` แนบเข้า Gemini Task / Antigravity / AI Agent ที่รองรับ Python + FFmpeg แล้วพิมพ์ว่า:
   > *"ใช้ skill นี้ทำสารคดี"* หรือ *"use this skill"*
3. **ทำตาม 7 ขั้นตอนแบบ Interactive (ทีละขั้น):**
   - **Step 1 (Radar Scan):** ระบบค้นข่าวล่าสุดครบทั้ง 5 หมวด (หมวดละ 3 เรื่อง + เรื่องย่อสั้น) — เลือกเลขหมวดเพื่อเจาะลึก หรือเลือกเรื่องเลยแบบ Fast-Track
   - **Step 2 (Category Deep Dive):** ค้นเจาะลึกหมวดที่เลือก คัด 5 เรื่องเด็ดพร้อมปมหักมุมและความยาวที่แนะนำ
   - **Step 3 (Smart Plan & 3 Hooks):** อนุมัติสัดส่วน (`16:9`/`9:16`), ความยาว (60 วินาที–20 นาที), ภาษา และเลือก 1 ใน 3 Cold Open Hooks
   - **Step 4 (Script & Google Flow Web Guide):** รับสคริปต์คลีน + ไฟล์ Prompt พร้อมก๊อปวางบนเว็บ Google Flow (`labs.google/fx/tools/flow`) แล้วเซฟไฟล์ลง `output/01_for_tools/`
   - **Step 5 (Voiceover):** เลือกสร้างเสียงผ่าน Google AI Studio TTS (มี Voice Style Prompt ให้), Auto-TTS ฟรี (`tts_gen.py`), หรือใช้เสียงอัดเอง
   - **Step 6 (Visual QC Checkpoint):** ระบบจัดจังหวะภาพและส่งแผ่นตัวอย่าง `stills_grid.jpg` ให้ตรวจก่อนเรนเดอร์จริง
   - **Step 7 (Final 1080p Hybrid Render):** เกรดสีและตัดต่อรวมช็อต Google Flow ด้วย `hybrid_splice.py`, มิกซ์ซาวด์ `-14 LUFS` ด้วย `mix_and_mux.py` และส่งมอบไฟล์พร้อม `youtube_pack.md` ใน `output/03_final/`

---

## โครงสร้างไฟล์
- `SKILL.md` — คู่มือหลักและ Interactive Hybrid Workflow 7 ขั้นตอน
- `references/` — คู่มือสไตล์ (`netflix-style-guide.md`) และคู่มือเอนจิน (`engine-guide.md`)
- `scripts/` — `netflix_engine.py`, `cctv_engine.py`, `hybrid_splice.py`, `tts_gen.py`, `align_timing.py`, `sound_bed.py`, `mix_and_mux.py` (พร้อม `splice.sh`, `mix_and_mux.sh` สำหรับ bash)
- `assets/fonts/` — ฟอนต์ `Kanit-Bold.ttf` และ `Kanit-Regular.ttf`
- `LICENSE` — MIT License (Paul Kimmy)
