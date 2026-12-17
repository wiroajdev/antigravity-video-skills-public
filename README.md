# Antigravity Video Skills — Public Edition (Thai AI Video & Content Suite)

- **GitHub Repository:** `https://github.com/wiroajdev/antigravity-video-skills-public`
- **เวอร์ชันนี้ปลอดภัยพร้อมแชร์:** ตัด API Key ส่วนตัวและพาธชื่อเครื่องเจ้าของเดิมออกทั้งหมดแล้ว มีตัวติดตั้งอัตโนมัติ (`install.bat` / `install.ps1`) สำหรับ Windows

---

## 1. ชุดนี้ทำอะไรได้บ้าง?

รวม **24 Skills** + **Global Rules** + **Thai HarfBuzz Renderer (`thai_text.py`)** สำหรับวิจัยเทรนด์ไวรัลและผลิตวิดีโอภาษาไทยระดับมืออาชีพบน **Google Antigravity**:

### สกิลวิจัยเทรนด์ & วิเคราะห์ความไวรัล (Pre-Production & Analytics)
- **`last30days`** — ค้นหาเทรนด์ & สัญญาณไวรัลรอบ 30 วันข้ามแพลตฟอร์ม (YouTube/Podcasts + Comments ผ่าน `yt-dlp`, Hacker News, Polymarket, GitHub, Patents, Jobs) แบบ Safe Mode (Zero-Login)
- **`yt-viral` / `tt-viral`** — หาคลิปไวรัล Outlier บน YouTube และ TikTok แกะสูตร Hook 3 วินาที
- **`yt-package` / `yt-retention`** — ลับชื่อคลิป + ข้อความหน้าปกเพิ่ม CTR และวิเคราะห์กราฟ Retention หาจุดคนดูหลุด

### สกิลผลิตวิดีโอ & คอนเทนต์
- **`shopee-affiliate-video`** — ทำคลิปโฆษณา Shopee Affiliate แนวตั้ง 9:16 (6 ธีม, ซับไทย, ป้ายราคา/รีวิว, CTA ตะกร้าส้ม)
- **`gadget-review-studio`** — ทำคลิปรีวิวแกดเจ็ต/สินค้าสมจริงสไตล์ FreshZ Clean Tech (16:9 & 9:16)
- **`paul-kimmy-netflix-doc`** — ทำสารคดีสไตล์ Netflix 1080p (Cold open, Chapter cards, Lower thirds, Sound design -14 LUFS)
- **`ww-marvel-epic`** — ทำคลิปเล่าเรื่อง/เทรลเลอร์แนวตั้งสไตล์ Marvel Studios 9:16
- **`github-skill-tutorial-video`** — ทำคลิปสอนใช้ GitHub Repo หรือ Skill แนวตั้งสไตล์ Screen Studio
- **`3d-tech-explainer-reel`** — คลิป 9:16 อธิบายเทคโนโลยี/แกดเจ็ตแบบ 3D Cutaway (Three.js WebGL + HyperFrames)
- **`cutaway-lab-reel`** — คลิป 9:16 ผ่ากลไกของใช้/อุปกรณ์สไตล์ Emerald Drafting Board (SVG/Canvas2D)
- **`tech-neon-breakdown-reel`** — คลิป 9:16 เทียบสเปก/ชิป/สถาปัตยกรรมเทคโนโลยีสไตล์ Dark-Neon
- **`thai-geo-story-reel`** — คลิป 9:16 แผนที่ไทยพิกัดจริง + ไดโอราม่าเล่าประวัติศาสตร์/ภูมิศาสตร์ไทย
- **`video-pro-toolkit`** — เอนจินกลางสำหรับทุกสกิลวิดีโอ (`faster-whisper` + Silero VAD ซิงก์ซับระดับคำ, Openverse SFX ฟรี, HyperFrames HTML/GSAP Motion Graphics, Audio Studio, และ Zero-Quota 2.5D Parallax `parallax_25d.py`)
- **`hyperframes` / `hyperframes-cli` / `hyperframes-registry`** — สร้างกราฟิกโมชันและซับคาราโอเกะไทย (Chromium HarfBuzz สระไม่ลอย)
- **`media-use`** — จัดการสื่อ, ตัดพื้นหลัง, เกรดสี, มิกซ์เสียง
- **`rea-video` / `reverse-any-video` / `reverse-engineer-anything` / `style-sampling` / `video-to-skill`** — แกะสไตล์วิดีโอตัวอย่างและเปลี่ยนคลิปสอนเป็น Skill

### กฎมาตรฐาน (Global Rules) ที่ติดตั้งให้ด้วย
1. **`thai-text-rendering.md`** — บังคับใช้ HarfBuzz (`thai_text.py`) แก้ปัญหาสระ/วรรณยุกต์ไทยลอยบน Windows และแนวทางสคริปต์ TTS ไทย
2. **`video-pro-toolkit-standard.md`** — ตั้ง `video-pro-toolkit` เป็นเอนจินมาตรฐานของทุกสกิลวิดีโอ
3. **`gemini-tts-api.md`** — แนวทางใช้ Google AI Studio Gemini TTS (Primary → Secondary fallback)
4. **`social-research-safety.md`** — กฎความปลอดภัยในการค้นหาข้อมูลโซเชียล (ไม่ล็อกอินบัญชีอัตโนมัติ)

---

## 2. สิ่งที่ต้องมีบนเครื่อง Windows ก่อนติดตั้ง
1. **Google Antigravity**
2. **Python 3.11 ขึ้นไป** — ดาวน์โหลดที่ [python.org](https://www.python.org/downloads/) *(อย่าลืมติ๊ก `Add python.exe to PATH`)*
3. **Node.js LTS** — ดาวน์โหลดที่ [nodejs.org](https://nodejs.org/) *(ใช้สำหรับ HyperFrames CLI)*

---

## 3. วิธีติดตั้ง (1 คลิกบน Windows)

### ขั้นที่ 1: ดาวน์โหลดชุดติดตั้ง
- กด **Code → Download ZIP** แล้วแตกไฟล์ หรือรันคำสั่ง:
  ```powershell
  git clone https://github.com/wiroajdev/antigravity-video-skills-public.git
  cd antigravity-video-skills-public
  ```

### ขั้นที่ 2: รันตัวติดตั้ง
- ดับเบิลคลิกไฟล์ **`install.bat`** *(หรือเปิด PowerShell แล้วรัน `powershell -ExecutionPolicy Bypass -File .\install.ps1`)*
- สคริปต์จะดำเนินการให้อัตโนมัติครบ 4 ขั้น:
  1. คัดลอก `skills/`, `rules/`, `shared/thai_text.py` ไปที่ `%USERPROFILE%\.gemini\config\`
  2. ปรับพาธในไฟล์ทั้งหมดให้ตรงกับชื่อ User ของเครื่องคุณอัตโนมัติ
  3. สร้างไฟล์ `%USERPROFILE%\.gemini\config\shared\gemini_tts.env` จากเทมเพลต
  4. ติดตั้งเครื่องมือที่จำเป็น (`faster-whisper` พร้อม Silero VAD, `uharfbuzz`, `freetype-py`, `pillow`, `requests`, `playwright`, `yt-dlp`, `FFmpeg`, `HyperFrames`)
  - *(หากต้องการลงเฉพาะไฟล์ Skill โดยยังไม่ติดตั้งโปรแกรมเสริม ให้รัน `.\install.ps1 -SkipDeps`)*

### ขั้นที่ 3: ใส่ Gemini API Key ของคุณเอง (สำหรับเสียงพากย์ TTS ฟรี)
1. ไปขอ API Key ฟรีที่ [Google AI Studio (aistudio.google.com/apikey)](https://aistudio.google.com/apikey)
2. เปิดไฟล์ `%USERPROFILE%\.gemini\config\shared\gemini_tts.env` ด้วย Notepad
3. วางคีย์ของคุณแทนที่ข้อความตัวอย่าง:
   ```env
   GEMINI_TTS_API_KEY_PRIMARY=AIzaSy...คีย์หลักของคุณ...
   GEMINI_TTS_API_KEY_SECONDARY=AIzaSy...คีย์สำรอง(ถ้ามี)...
   ```
4. บันทึกไฟล์แล้ว **ปิด-เปิด Antigravity ใหม่**

---

## 4. วิธีทดสอบว่าติดตั้งสำเร็จ
เปิด PowerShell แล้วรันเช็ก:
```powershell
ffmpeg -version
hyperframes --version
python -c "import faster_whisper, uharfbuzz, freetype; print('ALL OK!')"
```
จากนั้นลองพิมพ์ใน Antigravity เช่น:
- *"ทำคลิป Shopee Affiliate จากรูปสินค้านี้"*
- *"สร้างคลิปรีวิวแกดเจ็ตสไตล์ FreshZ"*

---

## 5. สำหรับเจ้าของ Repo: วิธี Push ขึ้น GitHub ครั้งแรก
```powershell
git init
git add .
git commit -m "Initial public release of Antigravity Video Skills"
git branch -M main
git remote add origin https://github.com/wiroajdev/antigravity-video-skills-public.git
git push -u origin main
```

---

## 6. แก้ปัญหาที่พบบ่อย (Troubleshooting)
- **รัน `npm` หรือ `hyperframes` ใน PowerShell แล้วติด Execution Policy:** ให้ใช้ `npm.cmd` หรือเรียกผ่าน `install.bat` (ซึ่งใส่ `-ExecutionPolicy Bypass` ให้แล้ว)
- **เสียงพากย์ Gemini TTS ติดโควตา (429):** ใส่ `GEMINI_TTS_API_KEY_SECONDARY` จากบัญชี Google AI Studio สำรอง ระบบจะสลับให้อัตโนมัติ
- **ภาษาไทยสระลอยในภาพนิ่ง:** ตรวจสอบว่าติดตั้ง `uharfbuzz` และ `freetype-py` ผ่านแล้ว และมีไฟล์ `%USERPROFILE%\.gemini\config\shared\thai_text.py`
